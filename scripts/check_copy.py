#!/usr/bin/env python3
"""Stock phrases, the main button, and shouting.

  python3 check_copy.py page.html
  python3 check_copy.py page.html --profile landing-teardown/profile.json
"""
import sys
sys.dont_write_bytecode = True  # leave the skill folder as we found it
import argparse
import re
from pathlib import Path

from _lib import FAIL, PASS, WARN, finish, load_json, parse_html, result, squash
from profile import dig

LIST = Path(__file__).with_name("banned_phrases.txt")


def patterns():
    out = []
    for line in LIST.read_text(encoding="utf-8").splitlines():
        p = line.strip()
        if p and not p.startswith("#"):
            out.append((p, re.compile(r"\b" + re.escape(squash(p.rstrip("*"))) + (r"\w*" if p.endswith("*") else r"\b"))))
    return out


def banned_in(text):
    body = squash(text)
    return [p for p, rx in patterns() if rx.search(body)]


def check(page, profile=None):
    hits = banned_in(page["title"] + "\n" + page["text"])
    out = [result("stock phrases", FAIL if hits else PASS, f"{len(hits)} found" if hits else f"none of {len(patterns())} listed", hits)]
    want = dig(profile or {}, "goal.cta")
    if want:
        n = sum(squash(a["label"]) == squash(want) for a in page["actions"])
        out.append(result("main button", PASS if n else FAIL, f"\"{want}\" appears {n} times" if n else f"no button says \"{want}\""))
    h1 = [h["text"] for h in page["headings"] if h["level"] == 1]
    if h1 and len(h1[0].split()) > 12:
        out.append(result("headline length", WARN, f"{len(h1[0].split())} words"))
    shouts = page["text"].count("!")
    if shouts > 1:
        out.append(result("exclamation marks", WARN, f"{shouts} on the page"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page")
    ap.add_argument("--profile")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not Path(a.page).exists():
        ap.error(f"file not found: {a.page}")
    finish(check(parse_html(Path(a.page).read_text(encoding="utf-8", errors="replace")), load_json(a.profile) if a.profile else None), a.json)


if __name__ == "__main__":
    main()
