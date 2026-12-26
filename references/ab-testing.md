# A/B plan

A test plan nobody can run is decoration. Start with the arithmetic.

## 1. Can they test at all?

```
python3 SKILL/scripts/sample_size.py --baseline 0.03 --lift 0.2 0.5 1.0 --monthly-visitors 12000
```

| Result | Do this |
|---|---|
| A +20% lift is detectable within 8 weeks | Plan three normal tests |
| Only a lift between +20% and +50% is | Test whole-section changes, and say plainly that smaller wins will be missed |
| Only +50% or more is | Test big differences only: whole hero, whole offer. No button colours |
| Nothing within 8 weeks | Say so first. Give the low-traffic route below, and keep the tests for when traffic grows |
| No baseline known | Give the thresholds as a table and make measuring the baseline step one |

Never shorten a test, raise the significance level or promise a bigger lift to make the dates fit.

## Do not test a broken page

If the current page is untrue, unsafe or cannot take a conversion, replace it whatever the traffic. It is not a fair control, and its baseline means nothing for the new page.

## Low-traffic route

1. Ship the new page if it fixes things that are untrue or broken. Honesty and access do not need a test.
2. Watch five people from the audience use it. Ask the three five-second questions.
3. Test the ad instead of the page. Click-through often gives an answer sooner because there are more impressions than clicks.
4. Compare before and after over at least four full weeks each, and call it what it is: a comparison that season, spend and luck can distort.

## 2. The first three tests

Order by how much a result would teach you, not by ease:

1. **Hero message** (usually): the shipped hero against one variant
2. **Offer or price framing**
3. **Proof or objection placement**

One at a time unless traffic is very high.

For each, write:

- **Hypothesis:** because {evidence}, we think {change} will {effect} for {audience}
- **Variants:** exact copy
- **Primary metric:** one, as close to money as volume allows, defined precisely
- **Guardrail metrics:** two or three that must not get worse, such as trial activation, refunds, support contacts, page speed
- **Sample size:** from the script, with weeks
- **Stop rule:** what result ends each variant, decided before you start
- **If it is flat:** what you will do. "Keep the simpler one" is a fine answer

## 3. Stop rules

- Do not stop because it looks good on day three. Checking daily and stopping early produces false winners.
- Run whole weeks, at least two.
- Stop early only for harm: something is broken, or a guardrail passes the limit you set beforehand.
- Significant but below the lift you said would matter? Treat it as flat.

## 4. Caution to include

Say this in the plan, in your own words: 5% significance means that if there were no real difference, about 1 test in 20 would still look like a winner. Winning lifts are usually smaller when measured again.
