# QA report

**Verdict: SHIP WITH NOTES**

## Notes

- **references**: 3 of 3 read as text only, so their look was not seen
  - Linear
  - The Piano Shop Bath, tuning page
  - Miller's Music, tuning page
- **decisions**: 9 approved, 0 skipped, but nobody was there to decide: these are defaults for the user to review
- **contact details**: not confirmed in profile.contact
  - 01632 960 377
- **blind pass**: 8 findings, 4 left open
  - [major] A stranger is coming to my house and the page never says who. No name, no face. (Needs a fact: your name and a photo)
  - [major] Do I still pay £75 to be told that? (Needs a fact from you)
  - [minor] Do you work Saturdays? Mornings? (Shows the next ten weekdays until you give your hours)
  - [minor] Any tuner could say this. (True and useful to a first-timer, so it stays)

## Not checked

- **unscored dimensions**: 1 not scored
  - performance: Measured from a local file, so there is no network cost to score. It is tiny: no images or scripts.
- **blind pass independence**: reviewed in the same conversation that built it

## Passed

- **files**: everything is there
- **profile**: complete
- **diagnosis evidence**: 11 scores, 8 quotes found on the page
- **assessment scores**: match diagnosis.json
- **upgrades**: 9 upgrades, each with evidence and a reason
- **approved upgrades**: 7 built, and nothing the user skipped
- **heading order**: 10 headings, one H1, no skipped levels
- **stock phrases**: none of 46 listed
- **main button**: "Book a tuning" appears 3 times
- **claims on the site**: 15 claims in use, all traced to the owner
- **interface readouts**: 15 readouts not treated as claims: example piano, form, hero reading, live reading, visitor's own reading, your setting
- **script errors**: none
- **sideways scroll**: none from 320 to 1920px
- **left invisible**: every block appears once reached
- **control names**: every control has a name
- **keyboard control**: 2 sliders and 0 tabs work by keyboard and say what changed
- **reduced motion hides nothing**: all content still shown
- **reduced motion is still**: nothing moves by itself
- **without JavaScript**: 91% of the wording is still readable
- **layout shift**: 0.005 while scrolling (limit 0.1)
- **page weight**: 26KB unpacked
- **contrast**: 81 pairs meet WCAG 2.2 AA
- **tap targets**: all at least 24x24px
- **form labels**: every field has one

## What this does not tell you

These checks cover honesty, consistency, access and whether the page works. They do not predict how many people will buy.
