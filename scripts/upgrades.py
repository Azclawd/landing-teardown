#!/usr/bin/env python3
"""Check, rank and write up the upgrades.

  python3 upgrades.py check  run/work/upgrades.json
  python3 upgrades.py plan   run/work/upgrades.json --decisions run/work/decisions.json --out run/03-upgrade-plan.md

Each upgrade: id, title, kind, problem, evidence, proposal, why, impact, confidence, effort (1 to 5), preview.
kind is fix, content, component, motion or interaction. motion and interaction also need a "motion" block:
{"what", "trigger", "why", "reduced"}. do_first marks anything untrue, unsafe or broken.
"""
import sys
sys.dont_write_bytecode = True  # leave the skill folder as we found it
import argparse
from pathlib import Path

from _lib import FAIL, PASS, WARN, finish, load_json, result

KINDS = ("fix", "content", "component", "motion", "interaction")
NEEDED = ("id", "title", "kind", "problem", "evidence", "proposal", "why", "impact", "confidence", "effort")


def score(u):
    return round(u["impact"] * u["confidence"] / u["effort"], 1)


def ranked(data):
    return sorted(data["upgrades"], key=lambda u: (not u.get("do_first"), -score(u), -u["impact"]))


def check(data):
    bad, seen = [], set()
    ups = data.get("upgrades", [])
    if not ups:
        return [result("upgrades", FAIL, "none listed")]
    for u in ups:
        name = u.get("id", "unnamed")
        if name in seen:
            bad.append(f"{name} appears twice")
        seen.add(name)
        bad += [f"{name} has no {k}" for k in NEEDED if u.get(k) in (None, "")]
        bad += [f"{name} {k} must be a whole number from 1 to 5" for k in ("impact", "confidence", "effort")
                if u.get(k) is not None and (not isinstance(u[k], int) or not 1 <= u[k] <= 5)]
        if u.get("kind") not in KINDS:
            bad.append(f"{name} kind must be one of {', '.join(KINDS)}")
        if u.get("kind") in ("motion", "interaction"):
            m = u.get("motion") or {}
            bad += [f"{name} motion has no '{k}'" for k in ("what", "trigger", "why", "reduced") if not m.get(k)]
        if not u.get("preview") and u.get("kind") not in ("fix", "content"):
            bad.append(f"{name} has no live preview for the user to try")
    if bad:
        return [result("upgrades", FAIL, f"{len(bad)} problems", bad)]
    out = [result("upgrades", PASS, f"{len(ups)} upgrades, each with evidence and a reason")]
    if not any(u["kind"] == "interaction" for u in ups):
        out.append(result("signature moment", WARN, "nothing for the visitor to do; is there really no part of this product they could try?"))
    return out


def check_decisions(data, decisions):
    choices = decisions.get("choices", {})
    missing = [u["id"] for u in data["upgrades"] if choices.get(u["id"], {}).get("choice") not in ("yes", "change", "skip")]
    if missing:
        return result("decisions", FAIL, "not decided by the user: " + ", ".join(missing))
    waiting = [f"{k}: {v.get('note', 'no note')}" for k, v in choices.items() if v["choice"] == "change" and not v.get("resolved")]
    if waiting:
        return result("decisions", FAIL, "changes asked for and not yet made", waiting)
    made_by = decisions.get("decided_by")
    n = {c: sum(v["choice"] == c for v in choices.values()) for c in ("yes", "change", "skip")}
    text = f"{n['yes'] + n['change']} approved, {n['skip']} skipped"
    if made_by != "user":
        return result("decisions", WARN, text + ", but nobody was there to decide: these are defaults for the user to review")
    return result("decisions", PASS, text)


def plan(data, decisions):
    ch = decisions.get("choices", {})
    say = {"yes": "Yes", "change": "Yes, changed", "skip": "Skipped"}
    out = ["# Upgrade plan", "", f"Profile used: {data.get('profile_used', 'not stated')}", "",
           "Order: anything untrue, unsafe or broken, then impact x confidence / effort. The score orders the work. It does not predict a result."]
    for u in ranked(data):
        c = ch.get(u["id"], {})
        out += ["", f"## {u['id']}. {u['title']}", "",
                f"**{say.get(c.get('choice'), 'Undecided')}**{' (' + c['note'] + ')' if c.get('note') else ''}. {u['kind'].capitalize()}, " +
                ("do first" if u.get("do_first") else f"score {score(u)}") + ".", "",
                f"- **Now:** {u['problem']}", f"- **Evidence:** {u['evidence']}", f"- **Change:** {u['proposal']}", f"- **Why:** {u['why']}"]
        if u.get("component"):
            out.append(f"- **Built from:** {u['component']}")
        m = u.get("motion")
        if m:
            out.append(f"- **Motion:** {m['what']} {m['trigger']} {m['why']} With reduced motion: {m['reduced']}")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["check", "plan"])
    ap.add_argument("file")
    ap.add_argument("--decisions")
    ap.add_argument("--out")
    args = ap.parse_args()
    data = load_json(args.file)
    res = check(data)
    if args.command == "check" or res[0]["status"] == FAIL:
        finish(res)
    if not args.out:
        ap.error("plan needs --out")
    Path(args.out).write_text(plan(data, load_json(args.decisions) if args.decisions else {}), encoding="utf-8")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
