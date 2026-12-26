#!/usr/bin/env python3
"""Heading order check for an HTML page.

  python3 check_headings.py page.html

Fails on: no H1, more than one H1, a first heading that is not H1, a skipped level, an empty heading.
One H1 and no skipped levels are this skill's house rule. WCAG treats them as good practice, not a pass/fail criterion.
"""
import sys
sys.dont_write_bytecode = True  # leave the skill folder as we found it
import argparse
from pathlib import Path

from _lib import FAIL, PASS, finish, parse_html, result


def headings_from(path):
    return parse_html(Path(path).read_text(encoding="utf-8", errors="replace"))["headings"]


def check(headings, label="heading order"):
    if not headings:
        return [result(label, FAIL, "no headings found")]
    bad = []
    ones = [h for h in headings if h["level"] == 1]
    if len(ones) != 1:
        bad.append(f"{len(ones)} H1 headings, expected 1")
    if headings[0]["level"] != 1:
        bad.append(f"first heading is H{headings[0]['level']}: \"{headings[0]['text']}\"")
    previous = headings[0]["level"]
    for h in headings:
        if not h["text"] and not h.get("hidden"):  # a panel not shown yet may be filled in by a script
            bad.append(f"empty H{h['level']}")
        if h["level"] > previous + 1:
            bad.append(f"jumps from H{previous} to H{h['level']}: \"{h['text']}\"")
        previous = h["level"]
    if bad:
        return [result(label, FAIL, f"{len(bad)} problems", bad)]
    return [result(label, PASS, f"{len(headings)} headings, one H1, no skipped levels")]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if not Path(args.file).exists():
        ap.error(f"file not found: {args.file}")
    finish(check(headings_from(args.file)), args.json)


if __name__ == "__main__":
    main()
