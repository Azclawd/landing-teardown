#!/usr/bin/env python3
"""WCAG 2.2 AA contrast check.

  python3 check_contrast.py pairs.json                colour pairs you are planning
  python3 check_contrast.py capture/measured.json     colour pairs measured on a rendered page
  python3 check_contrast.py --pair "#767676" "#fff"   one pair

Input file: {"pairs": [{"name", "fg", "bg", "size_px", "weight", "kind"}]}, kind is "text" or "ui".
AA needs 4.5:1 for text, 3:1 for large text (24px, or 18.66px bold) and 3:1 for UI parts.
"""
import sys
sys.dont_write_bytecode = True  # leave the skill folder as we found it
import argparse

from _lib import FAIL, PASS, UNCHECKED, contrast, finish, load_json, parse_colour, result


def needed(pair):
    if pair.get("kind") == "ui":
        return 3.0
    size, weight = float(pair.get("size_px", 16)), int(pair.get("weight", 400))
    return 3.0 if size >= 24 or (size >= 18.66 and weight >= 700) else 4.5


def check(data, label="contrast"):
    pairs = data.get("pairs", [])
    if not pairs:
        return [result(label, UNCHECKED, "no colour pairs supplied")]
    bad, unread = [], []
    for p in pairs:
        try:
            # Compare unrounded: 4.499 is a fail, even though it prints as 4.50.
            ratio, need = contrast(parse_colour(p["fg"]), parse_colour(p["bg"])), needed(p)
        except (KeyError, ValueError) as err:
            unread.append(f"{p.get('name', 'unnamed pair')}: {err}")
            continue
        if ratio < need:
            bad.append(f"{p.get('name', 'pair')}: {p['fg']} on {p['bg']} is {ratio:.2f}:1, needs {need}:1")
    out = []
    if bad:
        out.append(result(label, FAIL, f"{len(bad)} of {len(pairs)} pairs below WCAG 2.2 AA", bad))
    elif len(unread) < len(pairs):
        out.append(result(label, PASS, f"{len(pairs) - len(unread)} pairs meet WCAG 2.2 AA"))
    if unread:
        out.append(result(label + " (unreadable)", UNCHECKED, f"{len(unread)} pairs could not be read", unread))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--pair", nargs=2, metavar=("FG", "BG"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.pair:
        try:
            print(f"{contrast(parse_colour(args.pair[0]), parse_colour(args.pair[1])):.2f}:1")
        except ValueError as err:
            ap.error(str(err))
        return
    if not args.file:
        ap.error("give a file or --pair")
    finish(check(load_json(args.file)), args.json)


if __name__ == "__main__":
    main()
