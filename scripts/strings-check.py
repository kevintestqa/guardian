#!/usr/bin/env python3
"""Check that Hyrule's and Lorule's string files agree (Nabooru, LRL-12).

Usage: scripts/strings-check.py [hyrule-i18n-dir lorule-xcstrings [hyrule-src lorule-src]]

Each app keeps its own strings, the way a real rewrite does: Hyrule in src/i18n/<lang>.json with
{name} placeholders, Lorule in Localizable.xcstrings with %@ / %1$@. They drift apart unless something
checks them. For every language either app has, this exits 1 unless:
  - both apps have the language and the same keys,
  - each string says the same thing in both apps (placeholders compared by position, using the order
    of Hyrule's English string),
  - no string uses a placeholder its English string doesn't have,
  - every Lorule string is marked translated,
  - every call in the code (Hyrule t('key', {…}), Lorule L("key", …)) uses a key that exists and passes
    exactly the placeholders its string has, and every key is used somewhere,
  - the generated pseudo-language files (scripts/pseudo.py) are up to date (real apps only).
Keys allowed to differ: login.title (the app titles, the one parity difference D6 allows).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_TO_DIFFER = {"login.title"}
NAMED = re.compile(r"\{(\w+)\}")
PRINTF = re.compile(r"%(?:(\d+)\$)?@")


def hyrule_strings(i18n_dir):
    return {p.stem: json.loads(p.read_text()) for p in sorted(Path(i18n_dir).glob("*.json"))}


def lorule_strings(xcstrings):
    catalog = json.loads(Path(xcstrings).read_text())
    langs, states = {}, []
    for key, entry in catalog["strings"].items():
        for lang, loc in entry.get("localizations", {}).items():
            unit = loc["stringUnit"]
            langs.setdefault(lang, {})[key] = unit["value"]
            if unit["state"] != "translated":
                states.append(f"lorule {lang} {key}: state is {unit['state']!r}")
    return langs, states


def from_named(text, order):
    """Hyrule text → '{1} ...' positional form, positions taken from the English string's names."""
    return NAMED.sub(lambda m: "{%d}" % (order.index(m.group(1)) + 1) if m.group(1) in order else m.group(0), text)


def from_printf(text):
    counter = iter(range(1, 100))
    return PRINTF.sub(lambda m: "{%s}" % (m.group(1) or next(counter)), text)


def call_args(src, start):
    """Split what follows src[start] up to the call's closing ')' at top-level commas (empty parts dropped)."""
    depth, quote, args, cur, i = 0, None, [], "", start
    while i < len(src):
        c = src[i]
        if quote:
            cur += c
            if c == "\\":
                cur += src[i + 1]; i += 1
            elif c == quote:
                quote = None
        elif c in "'\"`":
            quote = c; cur += c
        elif c in "([{":
            depth += 1; cur += c
        elif c in ")]}":
            if depth == 0:
                return [a.strip() for a in args + [cur] if a.strip()]
            depth -= 1; cur += c
        elif c == "," and depth == 0:
            args.append(cur); cur = ""
        else:
            cur += c
        i += 1
    raise ValueError("unclosed call")


def code_calls(root, pattern, glob):
    for path in sorted(Path(root).rglob(glob)):
        src = path.read_text()
        for m in pattern.finditer(src):
            yield f"{path.name}:{src.count(chr(10), 0, m.start()) + 1}", m.group(1), call_args(src, m.end())  # m.end() is just past the key


HYRULE_CALL = re.compile(r"\bt\('([\w.]+)'")
LORULE_CALL = re.compile(r'\bL\("([\w.]+)"')


def check_calls(hyrule_src, lorule_src, h_en, l_en):
    errors, used = [], {"hyrule": set(), "lorule": set()}
    for where, key, args in code_calls(hyrule_src, HYRULE_CALL, "*.ts*"):
        used["hyrule"].add(key)
        if key not in h_en:
            errors.append(f"hyrule {where}: key {key} isn't in en.json"); continue
        passed = set()
        if args:
            body = args[0].strip()[1:-1]  # the object literal's inside
            passed = {a.split(":")[0].strip() for a in call_args(body + ")", 0)}
        wanted = set(NAMED.findall(h_en[key]))
        if passed != wanted:
            errors.append(f"hyrule {where}: {key} passes {sorted(passed)}, its string has {sorted(wanted)}")
    for where, key, args in code_calls(lorule_src, LORULE_CALL, "*.swift"):
        used["lorule"].add(key)
        if key not in l_en:
            errors.append(f"lorule {where}: key {key} isn't in Localizable.xcstrings"); continue
        wanted = len(set(re.findall(r"\{(\d+)\}", from_printf(l_en[key]))))
        if len(args) != wanted:
            errors.append(f"lorule {where}: {key} passes {len(args)} argument(s), its string has {wanted}")
    for app, strings in (("hyrule", h_en), ("lorule", l_en)):
        errors += [f"{app}: key {k} is never used in the code" for k in sorted(set(strings) - used[app])]
    return errors


def check(i18n_dir, xcstrings, hyrule_src=None, lorule_src=None):
    hyrule = hyrule_strings(i18n_dir)
    lorule, errors = lorule_strings(xcstrings)
    if "en" not in hyrule:
        return [f"hyrule has no en.json in {i18n_dir}"], hyrule, lorule
    english_order = {k: NAMED.findall(v) for k, v in hyrule["en"].items()}

    for lang in sorted(set(hyrule) | set(lorule)):
        if lang not in hyrule or lang not in lorule:
            errors.append(f"{lang}: only in {'hyrule' if lang in hyrule else 'lorule'}")
            continue
        h, l = hyrule[lang], lorule[lang]
        errors += [f"{lang} {k}: missing in lorule" for k in sorted(set(h) - set(l))]
        errors += [f"{lang} {k}: missing in hyrule" for k in sorted(set(l) - set(h))]
        for key in sorted(set(h) & set(l)):
            order = english_order.get(key, [])
            stray = [n for n in NAMED.findall(h[key]) if n not in order]
            if stray:
                errors.append(f"{lang} {key}: hyrule placeholder {{{stray[0]}}} isn't in the English string")
            if key in ALLOWED_TO_DIFFER:
                continue
            hn, ln = from_named(h[key], order), from_printf(l[key])
            if hn != ln:
                errors.append(f"{lang} {key}: hyrule {h[key]!r} vs lorule {l[key]!r}")
    if hyrule_src and lorule_src and "en" in lorule:
        errors += check_calls(hyrule_src, lorule_src, hyrule["en"], lorule["en"])
    return errors, hyrule, lorule


def main():
    i18n_dir = sys.argv[1] if len(sys.argv) > 1 else ROOT / "apps/hyrule/src/i18n"
    xcstrings = sys.argv[2] if len(sys.argv) > 2 else ROOT / "apps/lorule/Lorule/Localizable.xcstrings"
    if len(sys.argv) > 4:
        sources = sys.argv[3], sys.argv[4]
    elif len(sys.argv) > 1:
        sources = ()  # string files only: for testing the checker on planted copies
    else:
        sources = ROOT / "apps/hyrule/src", ROOT / "apps/lorule/Lorule"
    errors, hyrule, lorule = check(i18n_dir, xcstrings, *sources)
    if len(sys.argv) <= 1:
        sys.path.insert(0, str(ROOT / "scripts"))
        import pseudo
        errors += [f"pseudo: {p.relative_to(ROOT)} is stale, run scripts/pseudo.py" for p in pseudo.stale_outputs()]
    langs = sorted(set(hyrule) | set(lorule))
    keys = len(hyrule.get("en", {}))
    for e in errors:
        print("DRIFT", e)
    print(f"{'FAIL' if errors else 'OK'}: {len(langs)} language(s) {', '.join(langs)} · {keys} keys · {len(errors)} problem(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
