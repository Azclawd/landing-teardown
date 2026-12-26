# File formats

Scripts read these, so keep the field names. Complete versions are in `examples/sunnock/`.

## profile.json
Groups: `product`, `audience`, `traffic`, `goal`, `pricing`, `proof`, `alternatives`, `brand`, `stack`, `baseline`, `taste`, `unknown`.
- `proof.numbers[]` `{claim, source}`; `proof.testimonials[]` `{quote, name, permission}`; `proof.logos[]`
- Fields the script looks for: `product.name`, `product.offer`, `audience.who`, `traffic.source`, `traffic.temperature`, `traffic.intent`, `goal.action`, `goal.cta`, `pricing.price`, `proof.numbers`, `proof.testimonials`, `proof.logos`, `alternatives`, `brand.constraints`, `stack`, `baseline.conversion_rate`, `baseline.monthly_visitors`, `taste.love`, `taste.hate`. Add any others you find useful
- `[]` means "asked, and there is none". A missing key means "not asked yet"
- `proof.not_true[]`: short phrases that must never appear on the new site
- `goal.cta`: exact words for the main button
- `contact`: `{phone, email, hours, people[]}`. Confirm these with the owner. A phone number on the old site may be out of date
- `site_facts[]`: true things about the new page itself, such as "The sound stays on your device" or "The example house is a 4.3 kWp worked example". You wrote the code, so you are the source
- `product.access[]`: what it can see, change and store, if it connects to anything
- `unknown[]`: groups the user skipped

## capture/page.json
Written by `capture_page.py`. For a screenshot or pasted copy, write it yourself: `{"title", "headings": [{"level", "text"}], "actions": [{"label", "href"}], "fields": [], "images": [], "text", "source", "unchecked": []}`

## work/diagnosis.json
```json
{"mode": "full", "five_second": {"understood": "", "must_understand": "", "gap": ""},
 "dimensions": [{"id": "message_match", "score": 2, "evidence": [{"type": "quote", "text": "exact words"}], "why": ""}]}
```
Twelve ids: `message_match`, `headline_specificity`, `hierarchy`, `proof`, `objections`, `cta_friction`, `mobile`, `accessibility`, `performance`, `visual_taste`, `engagement`, `currency`. Evidence `type` is `quote` (checked against the page), `measurement` or `observation`. If it can't be scored: `"score": null, "reason": ""`.

## work/references.json
```json
{"references": [{"name": "", "url": "", "route": "web-visual", "seen": "2026-12-26", "patterns": {"structure": "", "motion": "", "proof": ""}, "take": "", "leave": ""}],
 "habit_to_break": "", "reason": "only if fewer than three"}
```
`route` is `mcp`, `web-visual`, `web-text` or `screenshot`.

## work/directions.json
```json
{"brand_note": "", "recommended": "D2", "directions": [{"id": "D2", "name": "", "why": "", "sample": "a real headline",
  "bg": "#0a4c96", "ink": "#ffffff", "accent": "#ffb21a", "on_accent": "#0b1f3a", "palette": ["#0b1f3a"], "font": "'DM Sans',sans-serif", "weight": 700, "tracking": "-.03em", "radius": "12px"}]}
```

## work/upgrades.json
```json
{"profile_used": "", "upgrades": [{"id": "U1", "title": "", "kind": "interaction", "problem": "", "evidence": "", "proposal": "", "why": "",
  "impact": 5, "confidence": 4, "effort": 3, "do_first": false, "component": "state-scrubber",
  "motion": {"what": "", "trigger": "", "why": "", "reduced": ""},
  "preview": "previews/u1.html", "before": "capture/desktop.png", "before_at": "50% 80%"}]}
```
`kind`: `fix`, `content`, `component`, `motion`, `interaction`. The last two need `motion`. All but `fix` and `content` need `preview`. Paths are relative to the run folder.

| | 1 | 3 | 5 |
|---|---|---|---|
| Impact | Few would notice | Changes a section most people reach | Decides whether they stay |
| Confidence | A hunch | A known pattern that suits this site | Measured, or plainly broken or untrue |
| Effort | Minutes | A day | A week or more |

## work/decisions.json
See `walkthrough.md`. `decided_by` is `user` or `default`.

## work/claims.json
```json
{"profile_used": "", "claims": [
 {"id": "C1", "on_old_site": "Over 5,000 happy customers!", "question": "", "text": "", "status": "rejected", "evidence": [], "reason": "", "action": ""},
 {"id": "C2", "text": "214 homes fitted since 2019", "status": "supported", "evidence": ["proof.numbers[0]"], "derivation": ""}]}
```
`status`: `supported`, `gap` or `rejected`. `evidence` is a path into profile.json.

## work/blind-review.json
```json
{"reviewer": "separate-context", "findings": [{"severity": "major", "quote": "", "issue": "", "status": "fixed", "resolution": ""}]}
```

## What the written files must contain
Each has a line starting `Profile used:`.
- **01-assessment.md:** five-second test, what dates it, keep, reference patterns, and one row per score starting `| Message match | 1 |`
- **02-fact-check.md** and **03-upgrade-plan.md:** written by scripts. Do not edit by hand
- **04-handover.md:** what changed, before you publish, not checked
