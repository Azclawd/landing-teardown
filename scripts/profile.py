#!/usr/bin/env python3
"""Check and render the saved profile.

  python3 profile.py status landing-teardown/profile.json    what is known, skipped or still to ask
  python3 profile.py render landing-teardown/profile.json    write profile.md next to it

profile.json is the source of truth. profile.md is always generated, so the two cannot drift.
"""
import sys
sys.dont_write_bytecode = True  # leave the skill folder as we found it
import argparse
from pathlib import Path

from _lib import load_json

# Onboarding order: (group, question, paths that answer it, required)
GROUPS = [
    ("product", "What is it, and what does it do for someone, in one line?", ["product.name", "product.offer"], True),
    ("audience", "Who exactly is this page for?", ["audience.who"], True),
    ("traffic", "Where do visitors come from, and what did they just click or search?",
     ["traffic.source", "traffic.temperature", "traffic.intent"], True),
    ("goal", "What is the one action the page should get?", ["goal.action", "goal.cta"], True),
    ("pricing", "What does it cost, and on what terms?", ["pricing.price"], False),
    ("proof", "What proof do you have: customers, numbers, logos, testimonials? 'None yet' is fine.",
     ["proof.numbers", "proof.testimonials", "proof.logos"], False),
    ("alternatives", "What would they use instead? Two or three.", ["alternatives"], False),
    ("brand", "What must stay the same: name, colours, fonts, tone?", ["brand.constraints"], False),
    ("stack", "What is the page built with?", ["stack"], False),
    ("baseline", "Current conversion rate and monthly visitors, if you know them?",
     ["baseline.conversion_rate", "baseline.monthly_visitors"], False),
    ("taste", "Two pages you love and one you hate, and why?", ["taste.love", "taste.hate"], False),
]


def dig(data, path):
    """Resolve 'proof.numbers[0].claim'. Returns None when any part is missing."""
    node = data
    for part in path.replace("[", ".").replace("]", "").split("."):
        if isinstance(node, list):
            if not part.isdigit() or int(part) >= len(node):
                return None
            node = node[int(part)]
        elif isinstance(node, dict):
            if part not in node:
                return None
            node = node[part]
        else:
            return None
    return node


def status(profile):
    """An empty list counts as an answer ('none yet'). A missing key does not."""
    skipped = set(profile.get("unknown", []))
    rows = []
    for name, question, paths, required in GROUPS:
        missing = [p for p in paths if dig(profile, p) in (None, "")]
        if not missing:
            state = "known"
        elif name in skipped:
            state = "blocked" if required else "skipped"
        else:
            state = "ask"
        rows.append({"group": name, "state": state, "required": required, "question": question, "missing": missing})
    return rows


def render(node, depth=0):
    out, pad = [], "  " * depth
    if isinstance(node, dict):
        for key, value in node.items():
            label = key.replace("_", " ").capitalize()
            if isinstance(value, (dict, list)) and value:
                out.append(f"{pad}- **{label}:**")
                out += render(value, depth + 1)
            else:
                shown = "none" if value in ([], {}, None, "") else value
                out.append(f"{pad}- **{label}:** {shown}")
    else:
        for value in node:
            if isinstance(value, dict):
                out.append(f"{pad}- " + "; ".join(f"{k.replace('_', ' ')}: {v}" for k, v in value.items()))
            else:
                out.append(f"{pad}- {value}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["status", "render"])
    ap.add_argument("profile")
    args = ap.parse_args()
    if args.command == "status" and not Path(args.profile).exists():
        print("No profile yet. Start onboarding with the first question:")
        print(f"  {GROUPS[0][1]}")
        raise SystemExit(2)
    profile = load_json(args.profile)
    rows = status(profile)
    if args.command == "status":
        done = sum(r["state"] in ("known", "skipped") for r in rows)
        print(f"{done} of {len(rows)} answered or skipped")
        for r in rows:
            print(f"  [{r['state']}] {r['group']}" + (f": {r['question']} (missing: {', '.join(r['missing'])})" if r["state"] in ("ask", "blocked") else ""))
        raise SystemExit(1 if any(r["state"] in ("ask", "blocked") and r["required"] for r in rows) else 0)
    skip = {"schema_version", "updated", "fictional", "unknown"}
    parts = ["# Landing page profile", "",
             f"Updated {profile.get('updated', 'on an unknown date')}. Generated from profile.json; edit that file or say \"update profile\"."]
    if profile.get("fictional"):
        parts += ["", "**Fictional example data.**"]
    for key, value in profile.items():
        if key in skip:
            continue
        parts += ["", f"## {key.capitalize()}", ""]
        parts += render(value) if isinstance(value, (dict, list)) else [str(value)]
    if profile.get("unknown"):
        parts += ["", "## Skipped", ""] + [f"- {x}" for x in profile["unknown"]]
    out = Path(args.profile).with_suffix(".md")
    out.write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
