#!/usr/bin/env python3
"""Write the fact-check people read from the claim ledger.

  python3 fact_check.py run/work/claims.json --profile landing-teardown/profile.json --out run/02-fact-check.md
"""
import sys
sys.dont_write_bytecode = True  # leave the skill folder as we found it
import argparse
from pathlib import Path

from _lib import load_json
from profile import dig


def show(value):
    if isinstance(value, dict):
        return str(value.get("claim") or value.get("quote") or "; ".join(str(v) for v in value.values()))
    return ", ".join(map(str, value)) if isinstance(value, list) else str(value)


def render(ledger, profile):
    c = ledger["claims"]
    cell = lambda t: str(t).replace("|", "\\|").replace("\n", " ")
    out = ["# Fact-check", "", f"Profile used: {ledger.get('profile_used', 'claims confirmed by the owner')}", "",
           "Every claim on the old site, and every claim on the new one."]
    old = [x for x in c if x.get("on_old_site")]
    if old:
        out += ["", "## What the old site said", "", "| Claim | Verdict | Why | What happens |", "|---|---|---|---|"]
        out += [f"| {cell(x['on_old_site'])} | {({'supported': 'True', 'gap': 'Not proven', 'rejected': 'Remove'})[x['status']]} | {cell(x.get('reason', ''))} | {cell(x.get('action', ''))} |" for x in old]
    out += ["", "## What the new site says", "", "| | Claim | Where it comes from |", "|---|---|---|"]
    for x in c:
        if x["status"] == "supported":
            src = "; ".join(show(dig(profile, p)) for p in x.get("evidence", []))
            out.append(f"| {x['id']} | {cell(x['text'])} | {cell(src)}{'. ' + cell(x['derivation']) if x.get('derivation') else ''} |")
    gaps = [x for x in c if x["status"] == "gap"]
    if gaps:
        out += ["", "## Still needs proof", ""] + [f"- {x['text']}" for x in gaps]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ledger")
    ap.add_argument("--profile", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    Path(a.out).write_text(render(load_json(a.ledger), load_json(a.profile)), encoding="utf-8")
    print(f"Wrote {a.out}")


if __name__ == "__main__":
    main()
