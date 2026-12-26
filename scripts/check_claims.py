#!/usr/bin/env python3
"""Every claim on the built site must trace to the saved profile.

  python3 check_claims.py --build run/built/build.json --ledger run/work/claims.json --profile landing-teardown/profile.json

How it works: elements on the page carry data-claim="C1 C4". check_build.py reads each block of visible text with its marks.
This script then checks that every mark resolves to evidence in the profile, that numbers match, that testimonials are word
for word, and that nothing the owner called untrue is on the page. Text with a number or a trust word and no mark fails.
Interface readouts (a clock, a slider value) use data-ui="reason". They are listed in the report, so they can't hide a claim.

What it cannot do: spot a plain sentence that is false but has no number or trust word. The blind pass covers that.
"""
import sys
sys.dont_write_bytecode = True  # leave the skill folder as we found it
import argparse
import re

from _lib import FAIL, PASS, WARN, finish, load_json, result, squash
from profile import dig

NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
PHONE = re.compile(r"[+()\d\s-]{9,}")
TRIGGER = re.compile(
    r"\d|[%£$€]|\btrusted by\b|\bloved by\b|\bused by\b|\bour customers\b|\bleading\b|\bfast(?:er|est)\b|\bthe best\b|#1\b|\bno\.? ?1\b"
    r"|\bguarante\w+|\bcertified\b|\bsecure\b|\bsecurity\b|\bencrypt\w*|\baward\w*|\brated\b|\bproven\b|\bdouble\b|\btriple\b"
    r"|\b(?:dozens?|hundred|thousand|million)s?\b|\bfree\b|\bunlimited\b|\bcheap(?:er|est)?\b|\blowest\b", re.I)


def numbers(text):
    return {n.replace(",", "").rstrip(".") for n in NUMBER.findall(text)}


def flat(v):
    if isinstance(v, dict):
        return " ".join(flat(x) for x in v.values())
    return " ".join(flat(x) for x in v) if isinstance(v, list) else str(v)


def check_ledger(ledger, profile):
    bad, claims, proof = [], {}, {}
    for c in ledger.get("claims", []):
        cid = c.get("id", "?")
        if cid in claims:
            bad.append(f"{cid} appears twice")
        claims[cid], found = c, []
        if c.get("status") not in ("supported", "gap", "rejected"):
            bad.append(f"{cid} has no valid status")
        for path in c.get("evidence", []):
            value = dig(profile, path)
            if value in (None, "", [], {}):
                bad.append(f"{cid} cites {path}, which is not in the profile")
            elif path.startswith("proof.not_true"):
                bad.append(f"{cid} cites something the owner says is not true")
            else:
                found.append(flat(value))
        proof[cid] = " ".join(found) + " " + c.get("derivation", "")
        if c.get("status") == "supported":
            if not found:
                bad.append(f"{cid} is marked supported with no evidence")
            loose = numbers(c.get("text", "")) - numbers(proof[cid])
            if loose:
                bad.append(f"{cid} has numbers its evidence does not contain: {', '.join(sorted(loose))}")
    return bad, claims, proof


def check(blocks, ledger, profile):
    bad, claims, proof = check_ledger(ledger, profile)
    refused = [squash(x) for x in dig(profile, "proof.not_true") or []]
    quotes = [squash(t["quote"]) for t in dig(profile, "proof.testimonials") or [] if t.get("permission")]
    used, ui, gaps, phones = set(), [], [], set()
    known = re.sub(r"\D", "", flat(profile.get("contact", {})))
    for b in blocks:
        text, ids = b["text"], b.get("claims", [])
        used.update(ids)
        short = text if len(text) < 90 else text[:87] + "..."
        bad += [f"\"{short}\" repeats \"{p}\", which the owner says is not true" for p in refused if p and p in squash(text)]
        if "[proof needed" in squash(text):
            gaps.append(short)
        for cid in ids:
            if cid not in claims:
                bad.append(f"\"{short}\" uses {cid}, which is not in the ledger")
            elif claims[cid].get("status") != "supported":
                bad.append(f"\"{short}\" ships {cid}, which is marked {claims[cid].get('status')}")
        if b.get("ui"):
            ui.append(b["ui"])
            continue
        if b.get("quote") and squash(text).strip("\"' ") not in " ".join(quotes):
            bad.append(f"\"{short}\" is not a testimonial the owner has permission to use, word for word")
        elif not ids and PHONE.fullmatch(text) or (text.endswith("?") and not NUMBER.search(text)):
            digits = re.sub(r"\D", "", text)
            if len(digits) > 8 and digits not in known:
                phones.add(text)
            continue  # A phone number or a plain question claims nothing.
        elif not ids and TRIGGER.search(text):
            bad.append(f"\"{short}\" makes a claim with no mark")
        elif ids and not b.get("quote"):
            loose = numbers(text) - numbers(" ".join(proof.get(c, "") + " " + claims.get(c, {}).get("text", "") for c in ids))
            if loose:
                bad.append(f"\"{short}\" has numbers its claims do not cover: {', '.join(sorted(loose))}")
    out = [result("claims on the site", FAIL, f"{len(bad)} problems", bad) if bad else
           result("claims on the site", PASS, f"{len(used)} claims in use, all traced to the owner")]
    if gaps:
        out.append(result("proof gaps", FAIL, "unfinished placeholders on the page", gaps))
    if phones:
        out.append(result("contact details", WARN, "not confirmed in profile.contact", sorted(phones)))
    if ui:
        kinds = sorted(set(ui))
        out.append(result("interface readouts", PASS, f"{len(ui)} readouts not treated as claims: {', '.join(kinds)}"))
    spare = [f"{k}: {c.get('text')}" for k, c in claims.items() if c.get("status") == "supported" and k not in used]
    if spare:
        out.append(result("unused proof", WARN, f"{len(spare)} true claims not used", spare))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--build", required=True)
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    finish(check(load_json(a.build)["blocks"], load_json(a.ledger), load_json(a.profile)), a.json)


if __name__ == "__main__":
    main()
