"""Finding validation: schema, oracle citation, evidence paths, and known checkpoints.

Implements the subset of JSON Schema that contract/sage-finding.schema.json uses, so the framework
needs nothing beyond the Python standard library.
"""
import json
import re
from pathlib import Path


def check_schema(value, schema: dict, path: str = "$") -> list[str]:
    errors = []
    t = schema.get("type")
    py = {"object": dict, "array": list, "string": str, "boolean": bool}
    # bool is a subclass of int in Python, so reject it explicitly unless a boolean is expected.
    if t and (not isinstance(value, py[t]) or (isinstance(value, bool) and t != "boolean")):
        return [f"{path}: expected {t}"]

    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not one of {schema['enum']}")
    if t == "string":
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{path}: shorter than {schema['minLength']}")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errors.append(f"{path}: longer than {schema['maxLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: doesn't match {schema['pattern']}")
    if t == "array":
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{path}: needs at least {schema['minItems']} item(s)")
        if schema.get("uniqueItems") and len({json.dumps(v, sort_keys=True) for v in value}) != len(value):
            errors.append(f"{path}: items must be unique")
        for i, item in enumerate(value):
            errors += check_schema(item, schema.get("items", {}), f"{path}[{i}]")
    if t == "object":
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}.{key}: required")
        if schema.get("additionalProperties") is False:
            errors += [f"{path}.{k}: not allowed" for k in value if k not in props]
        for key, sub in props.items():
            if key in value:
                errors += check_schema(value[key], sub, f"{path}.{key}")
    return errors


class Validator:
    def __init__(self, schema: dict, oracle: dict, sage: str, domain: str, bundle_root: Path, checkpoints: list[str]):
        self.schema = schema
        self.rules = {r["id"] for r in oracle["rules"]}
        self.sage = sage
        self.domain = domain
        self.bundle_root = bundle_root.resolve()
        self.checkpoints = set(checkpoints) | {"global"}

    def check(self, finding) -> list[str]:
        """Returns the reasons a finding is rejected (empty list = accepted)."""
        if not isinstance(finding, dict):
            return ["finding is not a JSON object"]
        errors = check_schema(finding, self.schema)
        if errors:
            return errors

        # Semantic checks the schema can't express.
        if finding["sage"] != self.sage:
            errors.append(f"sage {finding['sage']!r} doesn't match the running Sage {self.sage!r}")
        if finding["domain"] != self.domain:
            errors.append(f"domain {finding['domain']!r} is outside this Sage's domain {self.domain!r}")
        if finding["oracle_rule"] not in self.rules:
            errors.append(f"oracle_rule {finding['oracle_rule']!r} isn't in this Sage's oracle")
        if finding["checkpoint"] not in self.checkpoints:
            errors.append(f"checkpoint {finding['checkpoint']!r} isn't a known checkpoint")
        for ev in finding["evidence"]:
            target = (self.bundle_root / ev["path"]).resolve()
            if not target.is_relative_to(self.bundle_root):
                errors.append(f"evidence path {ev['path']!r} points outside the evidence bundle")
            elif not target.is_file():
                errors.append(f"evidence path {ev['path']!r} doesn't exist in the bundle")
        return errors
