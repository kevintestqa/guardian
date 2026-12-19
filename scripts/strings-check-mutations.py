#!/usr/bin/env python3
# Usage: scripts/strings-check-mutations.py <scratch-dir>   (from the repo root)
# Mutation check for scripts/strings-check.py: each plant must produce exactly the expected DRIFT count.
import json, sys, shutil, subprocess
from pathlib import Path
S = Path(sys.argv[1]); H0 = json.load(open("apps/hyrule/src/i18n/en.json")); L0 = json.load(open("apps/lorule/Lorule/Localizable.xcstrings"))
def lval(c, k, v=None, state=None):
    u = c["strings"][k]["localizations"]["en"]["stringUnit"]
    if v is not None: u["value"] = v
    if state: u["state"] = state
def edit(d, rel, old, new):
    p = d / rel; t = p.read_text(); assert t.count(old) == 1, (rel, old); p.write_text(t.replace(old, new))
plants = {  # name: (string-file mutation, source mutation, expected DRIFT lines)
 "text differs":         (lambda h, l: h.__setitem__("buy.fee", "Fees {amount}"), None, 1),
 "key missing lorule":   (lambda h, l: l["strings"].pop("review.done"), None, 3),  # en + en-XA + the Lorule call to a missing key
 "placeholders swapped": (lambda h, l: lval(l, "login.demoHint", "Demo: %2$@ / %1$@"), None, 1),
 "stray placeholder":    (lambda h, l: h.__setitem__("buy.available", "Available {cash}"), None, 3),  # call site + en-XA still says {amount} (2)
 "not translated":       (lambda h, l: lval(l, "review.total", state="needs_review"), None, 1),
 "hyrule wrong param":   (None, lambda d: edit(d, "hsrc/app/buy.tsx", "t('buy.fee', { amount:", "t('buy.fee', { fee:"), 1),
 "lorule missing arg":   (None, lambda d: edit(d, "lsrc/BuyView.swift", 'L("buy.price", asset.symbol, ', 'L("buy.price", '), 1),
 "lorule typo key":      (None, lambda d: edit(d, "lsrc/PortfolioView.swift", 'L("portfolio.assets")', 'L("portfolio.asset")'), 2),  # + unused key
 "app titles (allowed)": (lambda h, l: None, None, 0),
}
ok = True
for name, (mut, src_mut, want) in plants.items():
    d = S / name.replace(" ", "_"); shutil.copytree("apps/hyrule/src/i18n", d / "i18n")  # every language; en.json is rewritten below
    shutil.copytree("apps/hyrule/src", d / "hsrc"); shutil.copytree("apps/lorule/Lorule", d / "lsrc")
    h, l = json.loads(json.dumps(H0)), json.loads(json.dumps(L0))
    if mut: mut(h, l)
    if src_mut: src_mut(d)
    json.dump(h, open(d / "i18n/en.json", "w")); json.dump(l, open(d / "L.xcstrings", "w"))
    out = subprocess.run(["scripts/strings-check.py", str(d / "i18n"), str(d / "L.xcstrings"), str(d / "hsrc"), str(d / "lsrc")], capture_output=True, text=True).stdout
    got = out.count("DRIFT"); ok &= got == want
    print(f"{'✅' if got == want else '❌'} {name:22} expected {want} got {got}")
    for line in out.splitlines()[:-1]: print("     ", line[:120])
sys.exit(0 if ok else 1)
