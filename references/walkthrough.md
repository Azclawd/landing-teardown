# The walkthrough

The owner sees each upgrade working, on their own brand, and decides. This is what makes the result theirs, and it catches wrong guesses while they are cheap.

## Previews

For each upgrade, make `previews/u3.html`: a small working page with their words, their colours, and only that upgrade. Build it well enough to become the real section, since most will be used as they are. Take `before` pictures from the capture.

Wording, removals and fixes need no preview. A before picture is enough.

If nobody is there to decide, go straight to the site and point the previews at it. If the build is small, you can make the whole page first and point each preview at its section (`site/index.html#roof`), as the example does. Everything stays provisional until it is approved.

## The studio

`build_studio.py` writes one page with four parts:

1. **Facts.** Every claim from the old site, with True, Not true or Not sure
2. **Look.** Three directions, shown in their own type and colour
3. **Upgrades.** One at a time: now, the upgrade, why it's worth it, a live preview, and Yes, Change it or Skip
4. **Done.** A block of text to paste back into the chat

Send it with one line: "Try each one, then paste the last page back here."

## In a chat instead

If they can't open the page, or prefer to talk, take the same path:

- Facts first, as a numbered list they can answer in one message
- Then the direction, with a picture of each
- Then one upgrade per message: a picture of the preview, two sentences on what it does and why, and a question with three answers: yes, change, skip

Recommend one answer each time, and give the reason. Someone who says "you decide" has decided: record `"yes"` with the note "left to us".

## Recording it

`work/decisions.json`:

```json
{"decided_by": "user", "direction": "D2",
 "choices": {"U1": {"choice": "yes"}, "U2": {"choice": "change", "note": "less purple", "resolved": "Now amber"}, "U3": {"choice": "skip", "note": "not our style"}}}
```

- A `change` needs `resolved`, saying what you did, after you have shown it again. The gate holds until then.
- `Not sure` on a fact counts as not true until proven.
- Do not argue with a skip. If it removes the signature moment, say what the page loses, once, and offer another.
