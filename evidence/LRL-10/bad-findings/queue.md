# Sage run: dry-run (framework-test)

## ✅ VALID · 1 item(s) awaiting review · 9 finding(s) rejected

Sages are advisory: nothing here affects a release gate. A human decides each item.

## Triage queue

| Severity | Domain | Checkpoint | Rule | Apps | Parity | Title | Reports |
|---|---|---|---|---|---|---|---|
| low | framework-test | portfolio_fresh | `DRY-EVIDENCE-SEEN` | hyrule | no | Valid finding | 1 |

## Rejected findings

- **unparseable finding**: line 10 is not valid JSON: Expecting property name enclosed in double quotes
- **No oracle rule**: $.oracle_rule: required
- **Made-up rule**: oracle_rule 'DRY-NOT-A-RULE' isn't in this Sage's oracle
- **Wrong domain**: domain 'security' is outside this Sage's domain 'framework-test'
- **Escapes the bundle**: evidence path '../oracle.json' points outside the evidence bundle
- **Missing evidence**: evidence path 'screenshots/nope.png' doesn't exist in the bundle
- **Unknown checkpoint**: checkpoint 'admin_panel' isn't a known checkpoint
- **Extra field**: $.gate_override: not allowed
- **Bad severity**: $.severity: 'blocker' not one of ['critical', 'high', 'medium', 'low', 'info']
