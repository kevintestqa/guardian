#!/usr/bin/env python3
"""Recompute contract/boundaries.json (LRL-31) and contract/locales.json (D12) from SPEC.md and fixtures.json.

Usage: scripts/boundaries-check.py [contract-dir]

An independent reference implementation of the spec's validation, math and formatting,
using Python's unbounded ints (so overflow rows have a clear right answer). Every
expected value in the table must equal what the spec says, or this exits 1. Run it
before the Mirror, so a wrong row can never be blamed on an app.
"""
import json
import re
import sys
from pathlib import Path

MICROS = 1_000_000
AMOUNT_RE = re.compile(r"\d+(\.\d{1,2})?", re.ASCII)
KEYPAD = set("0123456789.")


def usd(cents):
    return f"${cents // 100:,}.{cents % 100:02d}"


def qty(micros):
    whole, frac = divmod(micros, MICROS)
    frac = f"{frac:06d}".rstrip("0")
    return f"{whole}.{frac}" if frac else str(whole)


def fee(amount_cents, rules):
    return max(rules["minFeeCents"], (amount_cents + 50) // 100)


def buy_screen(text, asset, cash, rules):
    """What the Buy screen must show for typed text: (expect, absent)."""
    disabled = {"buy_review_button": "Review order [disabled]"}
    if text == "":
        return disabled, ["buy_error_text", "buy_estimate_text", "buy_fee_text"]

    def error(msg):
        return {"buy_error_text": msg, **disabled}, ["buy_estimate_text", "buy_fee_text"]

    if not AMOUNT_RE.fullmatch(text):
        return error("Enter a valid amount.")
    whole, _, frac = text.partition(".")
    amount = int(whole) * 100 + int(frac.ljust(2, "0"))
    if amount < rules["minBuyCents"]:
        return error(f"Minimum buy is {usd(rules['minBuyCents'])}.")
    f = fee(amount, rules)
    if amount + f > cash:
        return error(f"Not enough cash. Available {usd(cash)}.")
    q = amount * MICROS // asset["priceCents"]
    return {
        "buy_estimate_text": f"You get {qty(q)} {asset['symbol']}",
        "buy_fee_text": f"Fee {usd(f)}",
        "buy_review_button": "Review order",
    }, ["buy_error_text"]


def locale_buy_screen(text, sep, asset, cash, rules):
    """D12: only the region's decimal separator is accepted; it then reads like '.'."""
    if sep != "." and "." in text:
        return buy_screen("x", asset, cash, rules)  # any non-matching input: "Enter a valid amount."
    return buy_screen(text.replace(sep, "."), asset, cash, rules)


def portfolio(cash, assets, holdings):
    values = {a["symbol"]: holdings[a["symbol"]] * a["priceCents"] // MICROS for a in assets}
    expect = {
        "portfolio_total_text": usd(cash + sum(values.values())),
        "portfolio_cash_text": f"Cash {usd(cash)}",
    }
    for a in assets:
        s = a["symbol"]
        expect[f"asset_qty_{s}"] = f"{qty(holdings[s])} {s}"
        expect[f"asset_value_{s}"] = usd(values[s])
    return expect, []


def edge_purchase(edge, fixtures):
    """Expected checkpoints for the fresh-launch cash-edge purchase, by name."""
    rules, assets = fixtures["rules"], fixtures["assets"]
    asset = next(a for a in assets if a["symbol"] == edge["asset"])
    cash = fixtures["cashCents"]
    holdings = {a["symbol"]: a["holdingMicros"] for a in assets}

    whole, _, frac = edge["input"].partition(".")
    amount = int(whole) * 100 + int(frac.ljust(2, "0"))
    f = fee(amount, rules)
    q = amount * MICROS // asset["priceCents"]
    review = {
        "review_asset_text": f"{asset['name']} ({asset['symbol']})",
        "review_amount_text": usd(amount),
        "review_fee_text": usd(f),
        "review_total_text": usd(amount + f),
        "review_qty_text": f"{qty(q)} {asset['symbol']}",
        "review_confirm_button": "Confirm purchase",
    }
    order_id = rules["orderIdPrefix"] + "1".zfill(rules["orderIdDigits"])
    complete = {"order_success_text": "Purchase complete", "order_id_text": order_id, "order_done_button": "Done"}

    cash -= amount + f
    holdings[asset["symbol"]] += q
    follow, follow_absent = buy_screen(edge["followUpInput"], asset, cash, rules)
    follow = {"buy_cash_text": f"Available {usd(cash)}", **follow}
    return {
        "edge_review": (review, []),
        "edge_order_complete": (complete, ["review_confirm_button"]),
        "edge_portfolio_zero_cash": portfolio(cash, assets, holdings),
        "edge_buy_with_zero_cash": (follow, follow_absent),
    }, cash


def compare(name, got, want, problems):
    """The table may list a subset of the spec's IDs, but every value it lists must be right."""
    exp, absent = got.get("expect", {}), set(got.get("absent", []))
    want_exp, want_absent = want
    for k, v in exp.items():
        if k not in want_exp:
            problems.append(f"{name}: expects {k}={v!r}, but the spec hides it")
        elif want_exp[k] != v:
            problems.append(f"{name}: {k} is {v!r}, spec says {want_exp[k]!r}")
    for k in absent:
        if k in want_exp:
            problems.append(f"{name}: lists {k} as absent, but the spec shows {want_exp[k]!r}")
    for k in want_absent:
        if k not in absent:
            problems.append(f"{name}: should list {k} as absent")


def main(contract):
    fixtures = json.loads((contract / "fixtures.json").read_text())
    table = json.loads((contract / "boundaries.json").read_text())
    rules, assets = fixtures["rules"], {a["symbol"]: a for a in fixtures["assets"]}
    problems, seen = [], set()

    print("| Row | Asset | Input | Result |")
    print("|---|---|---|---|")
    for row in table["rows"]:
        name = row["name"]
        before = len(problems)
        if name in seen:
            problems.append(f"{name}: duplicate row name")
        seen.add(name)
        if row["asset"] not in assets:
            problems.append(f"{name}: unknown asset {row['asset']}")
            continue
        if set(row["input"]) - KEYPAD:
            problems.append(f"{name}: {row['input']!r} can't be typed on the decimal keypad")
        compare(name, row, buy_screen(row["input"], assets[row["asset"]], fixtures["cashCents"], rules), problems)
        mark = "✅" if len(problems) == before else "❌"
        print(f"| {name} | {row['asset']} | `{row['input']}` | {mark} |")

    edge = table["cashEdgePurchase"]
    want, cash_after = edge_purchase(edge, fixtures)
    if cash_after != 0:
        problems.append(f"cashEdgePurchase: leaves {usd(cash_after)}, not $0.00")
    for cp in edge["checkpoints"]:
        before = len(problems)
        if cp["name"] not in want:
            problems.append(f"{cp['name']}: unknown edge checkpoint")
        else:
            compare(cp["name"], cp, want[cp["name"]], problems)
        mark = "✅" if len(problems) == before else "❌"
        print(f"| {cp['name']} | {edge['asset']} | `{edge['input']}` → `{edge['followUpInput']}` | {mark} |")

    locales = json.loads((contract / "locales.json").read_text())["locales"]
    locale_rows = 0
    for loc in locales:
        sep = loc["decimalSeparator"]
        args = loc["launchArguments"]
        if args[args.index("-AppleLocale") + 1] != loc["name"]:
            problems.append(f"{loc['name']}: -AppleLocale doesn't match the locale name")
        for row in loc["rows"]:
            name = row["name"]
            before = len(problems)
            locale_rows += 1
            if name in seen:
                problems.append(f"{name}: duplicate row name")
            seen.add(name)
            if not name.startswith(loc["name"] + "_"):
                problems.append(f"{name}: row names start with their locale")
            if set(row["input"]) - set("0123456789" + sep):
                problems.append(f"{name}: {row['input']!r} can't be typed on the {loc['name']} decimal keypad")
            want = locale_buy_screen(row["input"], sep, assets[row["asset"]], fixtures["cashCents"], rules)
            compare(name, row, want, problems)
            mark = "✅" if len(problems) == before else "❌"
            print(f"| {name} | {row['asset']} | `{row['input']}` | {mark} |")

    for p in problems:
        print(f"❌ {p}", file=sys.stderr)
    total = len(table["rows"]) + len(edge["checkpoints"]) + locale_rows
    print(f"\n{total - len({p.split(':')[0] for p in problems})}/{total} rows match the spec")
    return 1 if problems else 0


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "contract"
    sys.exit(main(root))
