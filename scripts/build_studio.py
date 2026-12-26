#!/usr/bin/env python3
"""Build the upgrade studio: one page where the user confirms facts, picks a direction and tries each upgrade live.

  python3 build_studio.py --run landing-teardown/runs/<slug> --profile landing-teardown/profile.json

Reads work/upgrades.json, work/directions.json and work/claims.json. Writes studio.html in the run folder.
Preview and screenshot paths are relative to the run folder. The page ends with a block of text to paste into the chat.
"""
import sys
sys.dont_write_bytecode = True  # leave the skill folder as we found it
import argparse
import json
from pathlib import Path

from _lib import FAIL, contrast, load_json, parse_colour
from profile import dig
from upgrades import check


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--profile", required=True)
    a = ap.parse_args()
    run, profile = Path(a.run), load_json(a.profile)
    ups = load_json(run / "work" / "upgrades.json")
    res = check(ups)[0]
    if res["status"] == FAIL:
        raise SystemExit("Fix upgrades.json first:\n  " + "\n  ".join(res["items"] or [res["detail"]]))
    dirs = load_json(run / "work" / "directions.json")
    claims = load_json(run / "work" / "claims.json").get("claims", []) if (run / "work" / "claims.json").exists() else []
    missing = [f"{u['id']}: {u[k]}" for u in ups["upgrades"] for k in ("preview", "before")
               if u.get(k) and "://" not in u[k] and not (run / u[k].split("#")[0].split("?")[0]).exists()]
    if missing:
        raise SystemExit("These files do not exist:\n  " + "\n  ".join(missing))
    weak = []
    for d in dirs["directions"]:
        for name, fg, bg in (("text", d["ink"], d["bg"]), ("button", d["on_accent"], d["accent"])):
            r = contrast(parse_colour(fg), parse_colour(bg))
            if r < 4.5:
                weak.append(f"{d['name']} {name}: {r:.2f}:1")
    if weak:
        raise SystemExit("These directions fail contrast. Fix them before showing them:\n  " + "\n  ".join(weak))
    pick = next((d for d in dirs["directions"] if d["id"] == dirs.get("recommended")), dirs["directions"][0])
    keep = ("id", "title", "kind", "problem", "proposal", "why", "preview", "before", "before_at", "before_fit", "do_first")
    # Told in page order, with anything untrue or broken first. The written plan ranks by score instead.
    order = sorted(ups["upgrades"], key=lambda u: not u.get("do_first"))
    data = {"site": dig(profile, "product.name"), "cta": dig(profile, "goal.cta"), "accent": pick["accent"], "on_accent": pick["on_accent"],
            "brand_note": dirs["brand_note"], "directions": dirs["directions"],
            "facts": [{"id": c["id"], "claim": c["on_old_site"], "note": c.get("question") or c.get("reason", "")} for c in claims if c.get("on_old_site")],
            "upgrades": [{k: u[k] for k in keep if u.get(k)} for u in order]}
    page = (Path(__file__).parent.parent / "assets" / "studio.html").read_text(encoding="utf-8")
    page = page.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    (run / "studio.html").write_text(page, encoding="utf-8")
    print(f"Wrote {run / 'studio.html'}: {len(data['facts'])} facts, {len(data['directions'])} directions, {len(data['upgrades'])} upgrades")


if __name__ == "__main__":
    main()
