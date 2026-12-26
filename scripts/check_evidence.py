#!/usr/bin/env python3
"""Diagnosis check: all twelve scores present, and every quoted line really is on the page.

  python3 check_evidence.py --diagnosis work/diagnosis.json --page capture/page.json
"""
import sys
sys.dont_write_bytecode = True  # leave the skill folder as we found it
import argparse

from _lib import FAIL, PASS, UNCHECKED, WARN, finish, load_json, result, squash

DIMENSIONS = ["message_match", "headline_specificity", "hierarchy", "proof", "objections", "cta_friction", "mobile",
              "accessibility", "performance", "visual_taste", "engagement", "currency"]
KINDS = {"quote", "measurement", "observation"}


def suggested_mode(scores):
    """Strong pages get light edits. Average 8 or more with nothing under 6."""
    return "light-touch" if scores and sum(scores) / len(scores) >= 8 and min(scores) >= 6 else "full"


def check(diagnosis, page):
    bad, open_, quotes = [], [], 0
    rows = {d.get("id"): d for d in diagnosis.get("dimensions", [])}
    haystack = squash(" ".join([page.get("title", ""), page.get("text", "")]
                               + [f.get("name", "") for f in page.get("fields", [])]))
    scores = []
    for name in DIMENSIONS:
        d = rows.get(name)
        if d is None:
            bad.append(f"{name} is missing")
            continue
        score = d.get("score")
        if score is None:
            if d.get("reason"):
                open_.append(f"{name}: {d['reason']}")
            else:
                bad.append(f"{name} has no score and no reason")
            continue
        if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 10:
            bad.append(f"{name} score must be a whole number from 0 to 10")
            continue
        scores.append(score)
        if not d.get("evidence"):
            bad.append(f"{name} is scored with no evidence")
        for e in d.get("evidence", []):
            if e.get("type") not in KINDS:
                bad.append(f"{name} has evidence of unknown type '{e.get('type')}'")
            elif e["type"] == "quote":
                quotes += 1
                if not squash(e["text"]) or squash(e["text"]) not in haystack:
                    bad.append(f"{name} quotes text that is not on the page: \"{e['text']}\"")
    out = []
    if bad:
        out.append(result("diagnosis evidence", FAIL, f"{len(bad)} problems", bad))
    else:
        out.append(result("diagnosis evidence", PASS, f"{len(scores)} scores, {quotes} quotes found on the page"))
    if open_:
        out.append(result("unscored dimensions", UNCHECKED, f"{len(open_)} not scored", open_))
    want = suggested_mode(scores)
    if diagnosis.get("mode") != want:
        reason = diagnosis.get("mode_reason")
        out.append(result("teardown mode", WARN if reason else FAIL,
                          f"scores point to '{want}', run used '{diagnosis.get('mode')}'" + (f": {reason}" if reason else "")))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--diagnosis", required=True)
    ap.add_argument("--page", required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    finish(check(load_json(args.diagnosis), load_json(args.page)), args.json)


if __name__ == "__main__":
    main()
