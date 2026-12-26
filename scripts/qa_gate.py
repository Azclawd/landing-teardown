#!/usr/bin/env python3
"""Run every check on a finished rebuild and give the verdict.

  python3 qa_gate.py --run landing-teardown/runs/<slug> --profile landing-teardown/profile.json

Run capture_page.py on site/index.html into <run>/built, and check_build.py into the same folder, before this.
HOLD: a check failed, something is missing, or the blind pass is missing or has an open blocker.
SHIP WITH NOTES: nothing failed, but a person should look at something. SHIP: nothing left to say.
The script sets the verdict. Fix the cause and run it again; do not argue with it in prose.
"""
import sys
sys.dont_write_bytecode = True  # leave the skill folder as we found it
import argparse
import json
from pathlib import Path

import check_build
import check_claims
import check_contrast
import check_copy
import check_evidence
import check_headings
import fact_check
import upgrades
from _lib import FAIL, PASS, UNCHECKED, WARN, load_json, parse_html, result
from profile import status as profile_status

FILES = {
    "01-assessment.md": ["five-second test", "what dates it", "keep", "reference patterns"],
    "02-fact-check.md": ["what the new site says"],
    "03-upgrade-plan.md": ["change:"],
    "04-handover.md": ["what changed", "before you publish", "not checked"],
}
WORK = ["brand.json", "diagnosis.json", "references.json", "directions.json", "upgrades.json", "decisions.json", "claims.json"]


def check_files(run):
    bad = []
    for name, needles in FILES.items():
        path = run / name
        if not path.exists():
            bad.append(f"{name} is missing")
            continue
        text = path.read_text(encoding="utf-8").lower()
        bad += [f"{name} has no \"{n}\" part" for n in needles if n not in text]
        if "profile used:" not in text:
            bad.append(f"{name} does not say which profile facts it used")
    bad += [f"work/{n} is missing" for n in WORK if not (run / "work" / n).exists()]
    bad += [f"{n} is missing" for n in ("studio.html", "site/index.html", "capture/page.json") if not (run / n).exists()]
    return result("files", FAIL if bad else PASS, f"{len(bad)} problems" if bad else "everything is there", bad)


def check_references(data):
    refs = data.get("references", [])
    bad = [f"{r.get('name', 'unnamed')}: needs a url or file, a route and patterns" for r in refs
           if not ((r.get("url") or r.get("file")) and r.get("route") and r.get("patterns"))]
    if bad:
        return result("references", FAIL, f"{len(bad)} incomplete", bad)
    if len(refs) < 3:
        return result("references", UNCHECKED, f"{len(refs)} of at least 3 seen: {data.get('reason', 'no reason given')}")
    text_only = [r["name"] for r in refs if r["route"] == "web-text"]
    if text_only:
        return result("references", WARN, f"{len(text_only)} of {len(refs)} read as text only, so their look was not seen", text_only)
    return result("references", PASS, f"{len(refs)} pages opened and seen")


def check_upgrades_built(ups, decisions, built):
    choice = {k: v.get("choice") for k, v in decisions.get("choices", {}).items()}
    on_page, bad = set(built.get("upgrades", [])), []
    for u in ups["upgrades"]:
        if u["kind"] in ("fix", "content"):
            continue  # Wording and removals are covered by the claim checks.
        if choice.get(u["id"]) in ("yes", "change") and u["id"] not in on_page:
            bad.append(f"{u['id']} was approved but nothing on the page is marked data-upgrade=\"{u['id']}\"")
        if choice.get(u["id"]) == "skip" and u["id"] in on_page:
            bad.append(f"{u['id']} was skipped but is on the page")
    return result("approved upgrades", FAIL if bad else PASS, f"{len(bad)} mismatches" if bad else f"{len(on_page)} built, and nothing the user skipped", bad)


def check_report(run, diagnosis):
    text = (run / "01-assessment.md").read_text(encoding="utf-8").lower()
    wrong = [f"{d['id'].replace('_', ' ')}: {d['score']} in diagnosis.json" for d in diagnosis.get("dimensions", [])
             if isinstance(d.get("score"), int) and f"| {d['id'].replace('_', ' ')} | {d['score']} |" not in text]
    return result("assessment scores", FAIL if wrong else PASS, "do not match diagnosis.json" if wrong else "match diagnosis.json", wrong)


def check_blind(path):
    if not path.exists():
        return [result("blind pass", FAIL, "work/blind-review.json is missing")]
    data, out = load_json(path), []
    found = data.get("findings", [])
    left = [f for f in found if f.get("status") != "fixed"]
    show = lambda f: f"[{f.get('severity')}] {f.get('issue')}" + (f" ({f['resolution']})" if f.get("resolution") else "")
    if any(f.get("severity") not in ("blocker", "major", "minor") for f in found):
        out.append(result("blind pass", FAIL, "a finding has no valid severity"))
    elif any(f["severity"] == "blocker" for f in left):
        out.append(result("blind pass", FAIL, "open blocker", [show(f) for f in left]))
    elif left:
        out.append(result("blind pass", WARN, f"{len(found)} findings, {len(left)} left open", [show(f) for f in left]))
    else:
        out.append(result("blind pass", PASS, f"{len(found)} findings, all fixed"))
    if data.get("reviewer") != "separate-context":
        out.append(result("blind pass independence", UNCHECKED, "reviewed in the same conversation that built it"))
    return out


def check_measured(path):
    if not path.exists():
        return [result("contrast and tap targets", UNCHECKED, "capture_page.py did not measure the new site")]
    data = load_json(path)
    out = check_contrast.check(data, "contrast")
    small = [f"{v}: {t}" for v in ("desktop", "mobile") for t in data[v]["small_targets"]]
    out.append(result("tap targets", WARN if small else PASS, f"{len(small)} under 24x24px; check the WCAG 2.5.8 spacing exception" if small else "all at least 24x24px", small))
    missing = data["desktop"]["unlabelled_fields"]
    out.append(result("form labels", FAIL if missing else PASS, f"{missing} fields with no label" if missing else "every field has one"))
    return out


def verdict(results):
    states = {r["status"] for r in results}
    return "HOLD" if FAIL in states else "SHIP WITH NOTES" if states & {WARN, UNCHECKED} else "SHIP"


def run_gate(run, profile_path):
    run, work, prof = Path(run), Path(run) / "work", load_json(profile_path)
    res = [check_files(run)]
    rows = profile_status(prof)
    todo = [r["group"] for r in rows if r["state"] in ("ask", "blocked")]
    must = [r["group"] for r in rows if r["state"] in ("ask", "blocked") and r["required"]]
    res.append(result("profile", FAIL if must else WARN if todo else PASS, "unanswered: " + ", ".join(todo) if todo else "complete"))
    has = lambda *n: all((work / x).exists() for x in n)
    if has("diagnosis.json") and (run / "capture" / "page.json").exists():
        diag = load_json(work / "diagnosis.json")
        res += check_evidence.check(diag, load_json(run / "capture" / "page.json"))
        if (run / "01-assessment.md").exists():
            res.append(check_report(run, diag))
    if has("references.json"):
        res.append(check_references(load_json(work / "references.json")))
    build = run / "built" / "build.json"
    d = load_json(build) if build.exists() else None
    if has("upgrades.json"):
        ups = load_json(work / "upgrades.json")
        res += upgrades.check(ups)
        if has("decisions.json") and res[-1]["status"] != FAIL:
            dec = load_json(work / "decisions.json")
            res.append(upgrades.check_decisions(ups, dec))
            plan = run / "03-upgrade-plan.md"
            if plan.exists() and plan.read_text(encoding="utf-8") != upgrades.plan(ups, dec):
                res.append(result("upgrade plan file", FAIL, "does not match upgrades.json and decisions.json; run upgrades.py plan again"))
            if d:
                res.append(check_upgrades_built(ups, dec, d))
    site = run / "site" / "index.html"
    if site.exists():
        page = parse_html(site.read_text(encoding="utf-8"))
        res += check_headings.check(page["headings"])
        res += check_copy.check(page, prof)
        if page["dead_links"]:
            res.append(result("links", WARN, f"{len(page['dead_links'])} go nowhere yet", page["dead_links"]))
    if has("claims.json"):
        led = load_json(work / "claims.json")
        fc = run / "02-fact-check.md"
        if fc.exists() and fc.read_text(encoding="utf-8") != fact_check.render(led, prof):
            res.append(result("fact-check file", FAIL, "does not match claims.json; run fact_check.py again"))
        if d:
            res += check_claims.check(d["blocks"], led, prof)
    if d:
        res += check_build.judge(d)
    else:
        res.append(result("built site", UNCHECKED, "check_build.py has not opened it in a browser"))
    res += check_measured(run / "built" / "measured.json")
    res += check_blind(work / "blind-review.json")
    return verdict(res), res


def report(final, results):
    out = ["# QA report", "", f"**Verdict: {final}**", ""]
    for state, title in ((FAIL, "Must fix"), (WARN, "Notes"), (UNCHECKED, "Not checked"), (PASS, "Passed")):
        rows = [r for r in results if r["status"] == state]
        if rows:
            out += [f"## {title}", ""]
            for r in rows:
                out.append(f"- **{r['check']}**: {r['detail']}")
                out += [f"  - {i}" for i in r["items"]]
            out.append("")
    out += ["## What this does not tell you", "", "These checks cover honesty, consistency, access and whether the page works. They do not predict how many people will buy."]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not Path(a.run).is_dir():
        ap.error(f"no such run folder: {a.run}")
    final, results = run_gate(a.run, a.profile)
    (Path(a.run) / "qa-report.md").write_text(report(final, results), encoding="utf-8")
    if a.json:
        print(json.dumps({"verdict": final, "results": results}, indent=2, ensure_ascii=False))
    else:
        for r in results:
            print(f"[{r['status']}] {r['check']}: {r['detail']}")
            for i in r["items"]:
                print(f"    - {i}")
        print(f"\nVERDICT: {final}")
    raise SystemExit(1 if final == "HOLD" else 0)


if __name__ == "__main__":
    main()
