# landing-teardown

**A Claude skill that takes a dated website and rebuilds it with you, one approved upgrade at a time.**

![A solar installer's 2014 website beside its rebuild](demo/before-after.png)

Ask Claude to "make my site modern" and you get a nicer skin on the same page. This skill works out what your site should *do*, builds it, and lets you try each part before it goes in.

[Watch the 41-second film](demo/landing-teardown-16x9.mp4)

## How it works

1. **Assess.** It opens your site in a real browser, scores it on twelve things with quotes and measurements, and lists what gives away its age.
2. **Fact-check.** Every claim on the old site comes back to you: true, not true, or not sure. Nothing unconfirmed goes on the new one.
3. **Find the brand.** It separates what is really yours from what your template came with, looks at sites you love, and shows three directions.
4. **Pick the upgrades.** Components, motion and interactivity, chosen because of what they explain. It starts with one signature moment that only your business could have.
5. **Walk you through them.** In the upgrade studio you try each one live and say **yes**, **change it** or **skip**.
6. **Build.** The whole site, in your stack, for phone and desktop.
7. **Prove it.** Scripts open it in a browser and try to break it. A reviewer who hasn't seen the work tries to pick it apart.

![The upgrade studio, where you try each change live](demo/studio.png)

## Install

**Claude Code**, in one line:

```
git clone https://github.com/Azclawd/landing-teardown ~/.claude/skills/landing-teardown
```

Then start a new session.

**Claude app.** Download [`landing-teardown.skill`](https://github.com/Azclawd/landing-teardown/raw/main/landing-teardown.skill) and add it as a skill. If your account belongs to an organisation, it may need to allow that.

Needs Python 3.11 or later. [Playwright](https://playwright.dev/python/) is strongly recommended: without it, the browser checks and brand reading are reported as not done.

## Try it

```
My website looks ancient. Bring it into 2026: https://your-site.com
```
```
Here's our homepage. Give people something to do on it, and check everything it says is true.
```
```
Rebuild SKILL/examples/sunnock/before/index.html. Use the profile next to it.
```

The first run asks up to 11 short questions, once. Say "update profile" to change an answer.

## See it

| | |
|---|---|
| [`examples/sunnock`](examples/sunnock) | A fictional solar installer, 2014 to now. The old site, the [rebuilt site](examples/sunnock/run/site), the [studio](examples/sunnock/run/studio.html) and every document in between |
| [`examples/tindlewick`](examples/tindlewick) | A fictional piano tuner, 2009 to now, rebuilt by a separate Claude that had only this skill, the old page and the profile. Turn the lever until the string stops wobbling |
| [`assets/components`](assets/components) | Twelve working components with no dependencies |

Download the repo and open the HTML files to use them. GitHub shows only their code.

![A piano tuner's 2009 website beside its rebuild](demo/before-after-piano.png)

## What's in the box

- **Twelve components:** state scrubber, live calculator, sticky build, morphing tabs, compare slider, guided form, accordion, drag dial, product playback, filter grid, section-aware header, safe reveal. Each works by keyboard and with reduced motion, and each names its shadcn/ui, Magic UI, Aceternity or Motion equivalent for React.
- **Guides** on choosing upgrades, motion, brand direction, copy and objections, and the signs of a generic AI design.
- **Checks** for script errors, six screen widths, keyboard control, reduced motion, JavaScript off, layout shift, contrast (including text over pictures), claims, and whether anything you skipped crept in.

## Who it's for

Owners, freelancers and small agencies with a real business behind a tired site.

**Not for** people who want invented testimonials or numbers. It takes them out. It also won't promise more sales, because nobody can measure that before launch.

## Honest limits

- It draws with code. If you need photography, it will ask you for real photos.
- In the Claude app, the workspace may not be able to reach your site. Claude then reads it with its browser or web tools and works from a copy.
- Forms are built and checked but not connected to your systems. The handover tells you what to connect.
- Browser tests run in Chromium. Check Safari and Firefox yourself.
- The scripts catch numbers and trust words. A plain sentence that's wrong needs the reviewer, or you.
- Results depend on the model, and two runs will differ.

## Tests

```
python3 -m unittest discover tests
```

50 script tests, plus three full live runs: the two examples and one real public page. Test reports for [Sunnock](examples/sunnock/run/qa-report.md) and [Tindlewick](examples/tindlewick/run/qa-report.md) are included, with what is still open.

MIT licence. Example companies are fictional.
