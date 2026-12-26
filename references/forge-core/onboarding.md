# Onboarding engine

The profile is what makes the output theirs. Ask once, save it, and use it visibly in every later step.

## First run

Starts by itself when `profile.py status` finds no profile. Open with one line, then the first question:

> Before I touch the site I need about ten quick answers. I'll save them, so this only happens once. Say "skip" to anything.

**Look before you ask.** Fill in what you can first, and ask the user to confirm it instead of making them type it:

1. `.agents/product-marketing.md` or `.claude/product-marketing.md`, a context file other marketing skills write
2. The page itself, and the repo's README and `package.json` if there is one
3. Anything they already said in this conversation

Something the page claims is not yet true. Take the product name and price from the page as a draft to confirm. Never take proof from it: ask.

## Questions

Ask in this order. Use a question card with options where the interface has one, up to three related questions at a time. Show progress as "3 of 11".

| # | Group | Ask | Default if skipped |
|---|---|---|---|
| 1 | product | What is it, and what does it do for someone, in one line? | Required |
| 2 | audience | Who exactly is this page for? Role, size, situation. | Required |
| 3 | traffic | Where do visitors come from, and what did they just click or search? | Required |
| 4 | goal | What is the one action the page should get? What happens right after? | Required |
| 5 | pricing | What does it cost, and on what terms? | "Price not shown" becomes a finding |
| 6 | proof | What proof do you have? Customers, numbers, logos, quotes. "None yet" is fine. | Treated as none |
| 7 | alternatives | What would they use instead? Two or three, including "do nothing". | Use the status quo |
| 8 | brand | What would a regular customer be upset to see go? | Name and logo |
| 9 | stack | What is the page built with? | Read it from the repo, else plain HTML |
| 10 | baseline | Conversion rate and monthly visitors, if you know them? | A/B plan gives thresholds, not dates |
| 11 | taste | Two sites you love, one you hate, and why? Any kind of site. | Pick from the category |

A full set is 11 groups. Most people answer 7 to 9, because the page or repo fills the rest.

With question 4, confirm the contact details: phone, email, hours, and who the customer will meet. Save them in `contact`.

## Branches

- **Cold ad:** ask for the exact ad headline or search term. Message match cannot be scored without it.
- **Warm referral or existing users:** ask what they were told before arriving. Skip the category explanation in the hero.
- **Several sources:** ask which one matters most. Write for that one and note the others.
- **"None yet" on proof:** ask one follow-up only: "Is there anything a visitor could check for themselves? A demo, a sample, your name, a guarantee you would honour?"
- **Gives a number:** ask where it comes from and over what period. Save the source with it.
- **Gives a testimonial:** ask whether they have permission to publish it, and with what name.
- **More than one goal:** ask which they would keep if they could only have one. The other becomes the secondary action.
- **Product connects to an account, inbox, bank or files:** ask exactly what it can see and change, what it stores, and how to disconnect. Save the answers in `product.access`. Visitors stop at the sign-in without them.
- **Product acts on its own (sends, posts, pays, deletes):** ask when, how often, and whether anything can happen before the user approves it.
- **Free trial:** ask what happens the day after it ends.
- **Asks for "modern" or "premium":** ask which site gives them that feeling. The word means something different to everyone.
- **Can the product be tried, worked out or shown changing?** Ask for the real figures behind it. This is where the signature moment comes from.
- **Vague audience ("small businesses"):** ask for the last person who signed up, or the one they most want.
- **Page says something they did not:** ask directly, "The page says 10,000 customers. Is that right?" If not, add it to `proof.not_true` so a script keeps it out of the copy.

Never ask a question whose answer would not change the output.

## Skips

"Skip" on an optional group adds its name to `unknown` in the profile and is never asked again. A required group cannot be skipped. If someone truly does not know, take their best guess and record it as a guess.

## Save

Write `landing-teardown/profile.json` in the shape shown in `references/file-formats.md`, then:

```
python3 SKILL/scripts/profile.py render landing-teardown/profile.json
```

Then look for answers that cannot both be true, and ask about them once. Examples: a 2% conversion rate on a page nobody converts on, a product that sends texts but only collects an email address, or a goal the page has no working route to.

Read the profile back in three lines and ask for corrections once. Then start the pipeline in the same turn.

## Later runs

Load the profile and do not re-ask. Every deliverable has a line starting `Profile used:` naming the facts that shaped it, and the QA gate fails without it.

Raise a profile item again only if the page contradicts it, or if it is more than six months old and is a number.

## "Update profile"

1. Show the group names with one-line values.
2. Ask which to change. Ask only those questions.
3. Save, set `updated`, run `render`.
4. Say which finished runs used the old value. Do not redo them unless asked.
