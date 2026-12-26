# Evidence discipline

One invented number can cost the user their credibility, and in many places breaks advertising law. So claims start in a ledger, get settled with the owner, and only then go on the site.

## What counts as a claim

Anything a visitor could ask "says who?" about: numbers, customers, comparisons, speed, security, awards, guarantees, prices, terms, quotes, and what the product does.

## The ledger

`work/claims.json`. One entry per claim:

| Field | Meaning |
|---|---|
| `id` | `C1`, `C2` and so on |
| `text` | The claim, as narrowly as the evidence supports it |
| `status` | `supported`, `gap` or `rejected` |
| `evidence` | Paths into profile.json, such as `proof.numbers[0].claim` |
| `derivation` | The working, if you calculated something: `19 x 12 = 228` |
| `limit` | What the evidence does not show |

- **supported:** the profile says it. A script resolves the path.
- **gap:** it would help and is probably true, but there is no evidence. Stays off the site. It goes in the fact-check and in your questions to the owner.
- **rejected:** the page says it and the user says it is untrue, or nobody can back it up. Listed in the fact-check, kept off the site.

The old page is never evidence. It is what you are checking.

## Asking about the old site

Copy each claim exactly, with a question that a busy person can answer: not "please substantiate" but "Your job records should settle this." Group them so they can be answered in one go. "Not sure" means not true until proven.

Look for these especially: "No.1", "leading", customer counts, percentages saved, "guaranteed", "lifetime", awards with no year, accreditations that may have lapsed, prices, staff numbers, "family run since", and testimonials nobody can trace.

## Marking the page

Put the ID on the element: `<p data-claim="C6 C7">`. A container can carry it for everything inside.

The script flags any line with a number, currency, or a trust word and no marker. It cannot spot a plain sentence that states something false, so mark every capability too. The blind pass looks for the ones you missed.

## Keep the claim as small as the proof

| You have | You can say | You cannot say |
|---|---|---|
| 23 pilot users | "23 studios used it in a closed pilot" | "Trusted by studios everywhere" |
| Median 9 days to payment, no earlier figure | "Median 9 days from first follow-up to payment" | "Get paid faster" |
| One quote | The quote, word for word | "Customers say" |
| Nothing | How it works, the price, the terms, who made it | Anything about results |

Do not fix wording in a testimonial. Shorten it only with the person's agreement.

## Comparisons

Naming a competitor needs evidence for both halves of the sentence. If you only have your side, describe your side.

## Examples and samples

You can show an invented sample of the product working, such as a message or an invoice, if it is labelled as an example on the page and claims no result. "Example message" beside a sample email is fine. A sample dashboard showing "+38% revenue" is an invented result.

## Fair inferences

If a line follows directly from a recorded fact, cite the fact and put the reasoning in `derivation`. If it needs a second assumption, ask.

## Facts about the page, and common knowledge

What the new page itself does goes in `site_facts` in the profile, and is cited from there. For general knowledge that anyone can look up ("a piano has 88 keys"), add it to `site_facts` with a link to the source. Do not type a bare number into `derivation` to get past the script: that field is for sums.

## Gaps

A gap never appears on the page. Design the section so it works without it, and ask. If the page needs many missing facts, it is resting on proof that does not exist, so rewrite it to need less.
