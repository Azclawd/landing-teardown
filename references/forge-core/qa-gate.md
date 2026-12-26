# QA gate

Two passes in this order. Scripts catch what can be counted. A fresh reader catches what cannot.

## Pass 1: scripts

`qa_gate.py` runs them all. Run one alone while fixing:

| Script | Checks |
|---|---|
| `check_evidence.py` | Twelve scores, and every quote really is on the old page |
| `upgrades.py check` | Every upgrade has evidence, a reason, a preview, and a reduced-motion plan |
| `check_build.py` | Opens the site: errors, six widths, keyboard, reduced motion, no JavaScript, layout shift, invisible blocks |
| `check_claims.py` | Every claim on the page traces to the owner, and untrue ones are gone |
| `check_contrast.py` | WCAG 2.2 AA, including text over pictures, measured from pixels |
| `check_copy.py`, `check_headings.py` | Stock phrases, main button, heading order |
| `qa_gate.py` | All of the above, plus: approved upgrades are there and skipped ones are not |

Fix the cause. Do not remove a claim's mark, relabel a claim as `data-ui`, or widen a ledger entry to get past a check.

## Pass 2: blind and adversarial

The reviewer must not know how the copy was made. Use a subagent or a new conversation. Give it **only** the finished site or its screenshots, and the audience, traffic and goal. Not the diagnosis, the ledger, the reasoning or any hint of what you think is weak.

Prompt:

> You are {audience}. You just clicked "{ad or link}" and landed on this page. You are busy, slightly sceptical, and have been let down by tools like this before.
>
> Read it top to bottom as that person. Then:
> 1. Say in one sentence what this is and what happens if you press the button.
> 2. Say where you would leave, and the exact words that made you want to.
> 3. List every statement you do not believe or would want proof for. Quote it.
> 4. List what you still need to know before pressing the button.
> 5. Point out anything any competitor could also say.
> 6. Try every control. Say where it was unclear, awkward, or taught you nothing.
> 7. Say what looks unfinished, clumsy or generic.
>
> Give each finding a severity. blocker: you would leave, or it looks untrue. major: you would hesitate. minor: it grates. Do not be polite, and do not praise.

Save the findings to `work/blind-review.json` as given. Do not change a severity: the reviewer sets it, not the writer. Then fix blockers and majors, mark them `fixed` with what changed, and leave the rest `open` with a reason. After fixing a blocker, run the pass again with a new reviewer, up to three rounds. This reviewer is told not to be satisfied, so expect findings every time. What matters is whether they are new facts you can act on.

**When a finding needs a fact, not better words,** ask the user for the fact. Add the answer to the profile and the ledger, then rewrite. If nobody can answer, leave a blocker open and let the verdict be HOLD. An unanswered major can stay open, listed as a question in your reply. Rewording around a missing fact only hides it.

If a separate context is not possible, do it yourself, set `reviewer` to `same-context`, and the gate reports it as unchecked. You wrote the copy, so you are not blind.

## Verdict

| Verdict | Means |
|---|---|
| **SHIP** | Nothing failed, nothing left to say |
| **SHIP WITH NOTES** | Nothing failed. A person needs to look at a gap, a warning or an unchecked item |
| **HOLD** | A check failed, a file is missing, or the blind pass is missing or has an open blocker |

SHIP WITH NOTES is the normal result for a real page. Always say what was not checked, in the same message as the verdict.
