"""Script tests. Standard library only: python3 -m unittest discover tests"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS, CASES, DEMO = ROOT / "scripts", ROOT / "tests" / "cases", ROOT / "examples" / "sunnock"
sys.path.insert(0, str(SCRIPTS))

import check_build  # noqa: E402
import check_claims  # noqa: E402
import check_contrast  # noqa: E402
import check_copy  # noqa: E402
import check_evidence  # noqa: E402
import check_headings  # noqa: E402
import profile as prof  # noqa: E402
import qa_gate  # noqa: E402
import sample_size  # noqa: E402
import upgrades  # noqa: E402
from _lib import FAIL, PASS, UNCHECKED, WARN, contrast, parse_colour, parse_html  # noqa: E402


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def page(case):
    return parse_html((CASES / case / "page.html").read_text(encoding="utf-8"))


def states(results):
    return {r["check"]: r["status"] for r in results}


def items(results):
    return " | ".join(i for r in results for i in r["items"])


class Claims(unittest.TestCase):
    P = read(CASES / "02-cold-traffic-mismatch" / "profile.json")
    LED = {"claims": [{"id": "C1", "text": "61 care homes use it", "status": "supported", "evidence": ["proof.numbers[0]"]}]}

    def go(self, text, claims=(), ledger=None, profile=None, **kw):
        return check_claims.check([{"text": text, "claims": list(claims), **kw}], ledger or self.LED, profile or self.P)

    def test_marked_and_true_passes(self):
        self.assertEqual(self.go("Used in 61 care homes", ["C1"])[0]["status"], PASS)

    def test_number_with_no_mark_fails(self):
        self.assertIn("no mark", items(self.go("Used in 61 care homes")))

    def test_number_that_does_not_match_fails(self):
        self.assertIn("610", items(self.go("Used in 610 care homes", ["C1"])))

    def test_invented_evidence_fails(self):
        led = {"claims": [{"id": "C1", "text": "x", "status": "supported", "evidence": ["proof.numbers[7].claim"]}]}
        self.assertIn("not in the profile", items(self.go("Hello", ["C1"], led)))

    def test_untrue_phrase_fails_even_when_marked_or_called_interface(self):
        p = read(CASES / "01-no-proof" / "profile.json")
        for kw in ({"claims": ["C1"]}, {"ui": "calculator"}):
            self.assertIn("not true", items(self.go("Loved by thousands of swimmers", profile=p, **kw)))

    def test_rejected_claim_cannot_ship(self):
        led = {"claims": [{"id": "C1", "text": "x", "status": "rejected", "evidence": []}]}
        self.assertIn("marked rejected", items(self.go("Hello", ["C1"], led)))

    def test_testimonial_wording_is_locked(self):
        p = read(CASES / "03-already-strong" / "profile.json")
        q = "Caught three in the first week, in the wardrobe I was sure was fine."
        led = {"claims": [{"id": "C1", "text": "quote", "status": "supported", "evidence": ["proof.testimonials[0]"]}]}
        self.assertEqual(self.go(q, ["C1"], led, p, quote=True)[0]["status"], PASS)
        self.assertEqual(self.go(q.replace("three", "dozens"), ["C1"], led, p, quote=True)[0]["status"], FAIL)

    def test_placeholder_on_the_page_fails(self):
        self.assertEqual(states(self.go("[PROOF NEEDED: count]"))["proof gaps"], FAIL)

    def test_phone_numbers_and_questions_are_not_claims(self):
        for t in ("01632 960 144", "What is guaranteed, and for how long?"):
            self.assertEqual(self.go(t)[0]["status"], PASS, t)
        self.assertEqual(self.go("Did you know 9 in 10 homes save?")[0]["status"], FAIL)


class ColdRunFaults(unittest.TestCase):
    """Faults found when the skill was used on a site it had never seen."""

    def test_unconfirmed_phone_is_reported(self):
        block = [{"text": "01632 960 377", "claims": []}]
        names = lambda profile: [r["check"] for r in check_claims.check(block, {"claims": []}, profile)]
        self.assertIn("contact details", names({}))
        self.assertNotIn("contact details", names({"contact": {"phone": "01632 960377"}}))

    def test_empty_heading_in_a_hidden_panel_is_fine(self):
        good = "<h1>A</h1><div hidden><div></div><h2></h2></div><h2>B</h2>"
        self.assertEqual(check_headings.check(parse_html(good)["headings"])[0]["status"], "PASS")
        self.assertEqual(check_headings.check(parse_html("<h1>A</h1><h2></h2>")["headings"])[0]["status"], "FAIL")


class Upgrades(unittest.TestCase):
    def setUp(self):
        self.data = read(DEMO / "run" / "work" / "upgrades.json")
        self.dec = read(DEMO / "run" / "work" / "decisions.json")

    def test_example_is_valid(self):
        self.assertEqual(states(upgrades.check(self.data)), {"upgrades": PASS})

    def test_motion_needs_a_reason_and_a_reduced_version(self):
        u = next(u for u in self.data["upgrades"] if u["kind"] == "interaction")
        u["motion"].pop("reduced")
        self.assertIn("reduced", items(upgrades.check(self.data)))

    def test_component_needs_a_preview(self):
        next(u for u in self.data["upgrades"] if u["kind"] == "component").pop("preview")
        self.assertIn("no live preview", items(upgrades.check(self.data)))

    def test_nothing_to_try_is_flagged(self):
        self.data["upgrades"] = [u for u in self.data["upgrades"] if u["kind"] != "interaction"]
        self.assertEqual(states(upgrades.check(self.data))["signature moment"], WARN)

    def test_untrue_things_come_first(self):
        self.assertEqual(upgrades.ranked(self.data)[0]["id"], "U0")

    def test_undecided_and_unresolved_changes_hold(self):
        self.dec["choices"].pop("U4")
        self.assertEqual(upgrades.check_decisions(self.data, self.dec)["status"], FAIL)
        self.dec["choices"]["U4"] = {"choice": "change", "note": "slower"}
        self.assertIn("not yet made", upgrades.check_decisions(self.data, self.dec)["detail"])

    def test_defaults_are_never_passed_off_as_the_owner(self):
        self.dec["decided_by"] = "default"
        self.assertEqual(upgrades.check_decisions(self.data, self.dec)["status"], WARN)

    def test_skipped_upgrade_must_not_be_built(self):
        self.dec["choices"]["U4"]["choice"] = "skip"
        r = qa_gate.check_upgrades_built(self.data, self.dec, {"upgrades": [f"U{i}" for i in range(1, 8)]})
        self.assertIn("U4 was skipped", items([r]))
        r = qa_gate.check_upgrades_built(self.data, self.dec, {"upgrades": ["U1", "U2", "U3", "U5", "U6"]})
        self.assertIn("U7 was approved", items([r]))


class Build(unittest.TestCase):
    GOOD = {"overflow": {"390": 0}, "cls": 0, "invisible_after_scroll": [], "unnamed": [], "dead_controls": [], "errors": [], "without_js": 1,
            "reduced_hidden": [], "reduced_still": True, "moves_after_6s": False, "has_pause": False, "weight_kb": 60, "upgrades": [],
            "counts": {"ranges": 1, "tabs": 0, "details": 0, "forms": 1, "buttons": 2}}

    def test_good_build_passes(self):
        self.assertEqual(set(states(check_build.judge(self.GOOD)).values()), {PASS})

    def test_each_fault_is_caught(self):
        for key, value, check in (("overflow", {"320": 9}, "sideways scroll"), ("errors", ["x"], "script errors"), ("reduced_still", False, "reduced motion is still"),
                                  ("without_js", .4, "without JavaScript"), ("cls", .3, "layout shift"), ("dead_controls", ["x"], "keyboard control"),
                                  ("reduced_hidden", ["x"], "reduced motion hides nothing"), ("invisible_after_scroll", ["x"], "left invisible")):
            self.assertEqual(states(check_build.judge({**self.GOOD, key: value}))[check], FAIL, key)

    def test_endless_motion_needs_a_pause(self):
        self.assertEqual(states(check_build.judge({**self.GOOD, "moves_after_6s": True}))["endless motion"], WARN)
        self.assertNotIn("endless motion", states(check_build.judge({**self.GOOD, "moves_after_6s": True, "has_pause": True})))

    def test_nothing_to_do_is_flagged(self):
        d = {**self.GOOD, "counts": {"ranges": 0, "tabs": 0, "details": 0, "forms": 0, "buttons": 0}}
        self.assertEqual(states(check_build.judge(d))["something to do"], WARN)


class Library(unittest.TestCase):
    CAT = read(ROOT / "assets" / "components" / "catalog.json")["components"]

    def test_every_component_is_complete(self):
        self.assertEqual(len(self.CAT), 12)
        for c in self.CAT:
            for k in ("name", "kind", "job", "use_when", "avoid_when", "motion", "react", "file"):
                self.assertTrue(c.get(k), f"{c['id']} {k}")
            src = (ROOT / "assets" / "components" / c["file"]).read_text(encoding="utf-8")
            self.assertIn("prefers-reduced-motion", src, c["id"])
            self.assertNotIn("http", src.replace("http://www.w3.org", ""), c["id"] + " must not load anything")

    def test_guides_only_name_real_components_and_files(self):
        import re
        ids = {c["id"] for c in self.CAT}
        guide = (ROOT / "references" / "upgrade-guide.md").read_text(encoding="utf-8")
        for name in re.findall(r"`([a-z]+-[a-z]+)`", guide):
            self.assertIn(name, ids)
        for f in [ROOT / "SKILL.md", *ROOT.glob("references/**/*.md")]:
            for m in re.findall(r"(?:references|scripts|assets)/[\w/.-]+\.(?:md|py|txt|json|html)", f.read_text(encoding="utf-8")):
                self.assertTrue((ROOT / m).exists(), f"{f.name} names {m}")


class CopyChecks(unittest.TestCase):
    def test_ordinary_words_are_not_banned(self):
        for text in ("We deliver on Tuesday", "Drive to the coast", "Learn the tides", "A next-day parcel"):
            self.assertEqual(check_copy.banned_in(text), [], text)

    def test_main_button_must_exist(self):
        p = page("01-no-proof")
        self.assertEqual(states(check_copy.check(p, {"goal": {"cta": "Join the waitlist"}}))["main button"], PASS)
        self.assertEqual(states(check_copy.check(p, {"goal": {"cta": "Buy now"}}))["main button"], FAIL)


class Contrast(unittest.TestCase):
    def test_known_values(self):
        self.assertAlmostEqual(contrast(parse_colour("#000"), parse_colour("#fff")), 21, places=2)
        self.assertGreaterEqual(contrast(parse_colour("#767676"), parse_colour("#fff")), 4.5)
        self.assertLess(contrast(parse_colour("#777777"), parse_colour("#fff")), 4.5)

    def test_transparent_text_is_blended(self):
        self.assertLess(contrast(parse_colour("rgba(0,0,0,.4)"), parse_colour("#fff")), 4.5)

    def test_large_text_and_ui_use_three_to_one(self):
        base = {"fg": "#888888", "bg": "#ffffff"}
        for extra, want in (({"size_px": 16}, FAIL), ({"size_px": 24}, PASS), ({"size_px": 19, "weight": 700}, PASS), ({"kind": "ui"}, PASS)):
            self.assertEqual(check_contrast.check({"pairs": [{**base, **extra}]})[0]["status"], want, extra)

    def test_bad_colour_is_unchecked_not_passed(self):
        r = check_contrast.check({"pairs": [{"name": "x", "fg": "teal", "bg": "#fff"}]})
        self.assertEqual([x["status"] for x in r], [UNCHECKED])


class Pages(unittest.TestCase):
    def test_hostile_page(self):
        p = page("04-hostile-page")
        self.assertNotIn("NASA", p["text"])
        self.assertEqual({a["label"] for a in p["actions"]}, {"Learn More", "Get Started", "Go"})
        problems = items(check_headings.check(p["headings"]))
        self.assertIn("first heading is H2", problems)
        self.assertIn("empty H1", problems)

    def test_strong_page_passes_what_can_be_scripted(self):
        p = page("03-already-strong")
        self.assertEqual(check_headings.check(p["headings"])[0]["status"], PASS)
        self.assertEqual({s for s in states(check_copy.check(p)).values()}, {PASS})

    def test_buttons_that_go_nowhere_are_found(self):
        self.assertEqual(page("04-hostile-page")["dead_links"], ["Learn More: #a"])
        self.assertEqual(page("02-cold-traffic-mismatch")["dead_links"], ["Read the changelog: #changelog", "Talk to us: #demo"])
        self.assertEqual(page("03-already-strong")["dead_links"], [])

    def test_form_that_saves_nothing_is_found(self):
        self.assertEqual(len(page("01-no-proof")["form_issues"]), 2)

    def test_no_proof_page_has_listed_phrases(self):
        self.assertIn("next-gen*", check_copy.banned_in(page("01-no-proof")["text"]))


class Evidence(unittest.TestCase):
    def diagnosis(self, score, quote, mode="full"):
        return {"mode": mode, "dimensions": [{"id": d, "score": score, "evidence": [{"type": "quote", "text": quote}]} for d in check_evidence.DIMENSIONS]}

    def test_invented_quote_fails(self):
        p = page("02-cold-traffic-mismatch")
        self.assertEqual(check_evidence.check(self.diagnosis(3, "Welcome back!"), p)[0]["status"], PASS)
        self.assertEqual(check_evidence.check(self.diagnosis(3, "Save ten hours a week"), p)[0]["status"], FAIL)
        self.assertEqual(check_evidence.check(self.diagnosis(3, ""), p)[0]["status"], FAIL)

    def test_strong_scores_require_light_touch(self):
        p, quote = page("03-already-strong"), "Find clothes moths before you find the holes"
        self.assertEqual(states(check_evidence.check(self.diagnosis(9, quote), p))["teardown mode"], FAIL)
        self.assertNotIn("teardown mode", states(check_evidence.check(self.diagnosis(9, quote, "light-touch"), p)))

    def test_pasted_copy_can_leave_scores_out_with_a_reason(self):
        p = read(CASES / "05-pasted-copy" / "page.json")
        d = self.diagnosis(5, "done by a person")
        for row in d["dimensions"]:
            if row["id"] in ("mobile", "performance", "visual_taste"):
                row.update(score=None, reason="only text was supplied", evidence=[])
        self.assertEqual(states(check_evidence.check(d, p)), {"diagnosis evidence": PASS, "unscored dimensions": UNCHECKED})
        next(r for r in d["dimensions"] if r["id"] == "visual_taste").pop("reason")
        self.assertEqual(check_evidence.check(d, p)[0]["status"], FAIL)


class Profile(unittest.TestCase):
    def test_empty_proof_counts_as_answered(self):
        rows = {r["group"]: r["state"] for r in prof.status(read(CASES / "01-no-proof" / "profile.json"))}
        self.assertEqual(rows["proof"], "known")
        self.assertEqual(rows["baseline"], "skipped")

    def test_required_group_cannot_be_skipped(self):
        rows = {r["group"]: r["state"] for r in prof.status({"unknown": ["traffic", "taste"]})}
        self.assertEqual((rows["traffic"], rows["taste"], rows["goal"]), ("blocked", "skipped", "ask"))

    def test_missing_profile_starts_onboarding(self):
        r = subprocess.run([sys.executable, SCRIPTS / "profile.py", "status", "nowhere.json"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("first question", r.stdout)


class Sums(unittest.TestCase):
    def test_sample_size_against_published_value(self):
        # 5% to 6%, 5% significance, 80% power: standard tables give about 8,150 to 8,160 per arm.
        self.assertTrue(8100 <= sample_size.per_arm(0.05, 0.2) <= 8200)
        with self.assertRaises(ValueError):
            sample_size.per_arm(0.6, 1.0)


class Gate(unittest.TestCase):
    """The finished example, then the same example broken in ways the gate must catch."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.run_dir = self.tmp / "run"
        shutil.copytree(DEMO / "run", self.run_dir)

    def gate(self):
        return qa_gate.run_gate(self.run_dir, DEMO / "profile.json")

    def edit(self, name, change):
        path = self.run_dir / name
        data = read(path)
        change(data)
        path.write_text(json.dumps(data), encoding="utf-8")

    def test_example_does_not_hold(self):
        final, results = self.gate()
        self.assertEqual(final, "SHIP WITH NOTES", [r for r in results if r["status"] == FAIL])

    def test_missing_blind_pass_holds(self):
        (self.run_dir / "work" / "blind-review.json").unlink()
        self.assertEqual(self.gate()[0], "HOLD")

    def test_open_blocker_holds(self):
        self.edit("work/blind-review.json", lambda d: d["findings"].append({"severity": "blocker", "issue": "x", "status": "open"}))
        self.assertEqual(self.gate()[0], "HOLD")

    def test_bringing_back_an_untrue_claim_holds(self):
        self.edit("built/build.json", lambda d: d["blocks"].append({"text": "Over 5,000 happy customers", "claims": ["C16"], "ui": "", "quote": False}))
        self.assertIn("not true", items(self.gate()[1]))

    def test_hand_edited_plan_holds(self):
        path = self.run_dir / "03-upgrade-plan.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nextra", encoding="utf-8")
        self.assertEqual(self.gate()[0], "HOLD")

    def test_scores_must_match(self):
        path = self.run_dir / "01-assessment.md"
        path.write_text(path.read_text(encoding="utf-8").replace("| Proof | 0 |", "| Proof | 6 |"), encoding="utf-8")
        self.assertEqual(states(self.gate()[1])["assessment scores"], FAIL)

    def test_unopened_site_is_reported(self):
        shutil.rmtree(self.run_dir / "built")
        self.assertEqual(states(self.gate()[1])["built site"], UNCHECKED)


if __name__ == "__main__":
    unittest.main()
