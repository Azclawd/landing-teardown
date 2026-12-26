# Component stack rules

Default stack: **shadcn/ui** on **Radix** or **Base UI**, **Tailwind CSS**, **Lucide** icons, **Motion** for animation. If the profile names another stack, keep theirs and use these names only as a description of behaviour.

## Order of choice

1. Something made for this business. The signature moment is always this.
2. A component from `assets/components/`, reshaped to suit the subject.
3. shadcn/ui when there is behaviour to get right: `Accordion`, `Dialog`, `Tabs`, `Sheet`, `Form`, `Slider`.
4. One effects library, for one moment.

Check whether the project already uses Radix or Base UI and stay with it. Do not mix them.

## One effects library at most

| Library | Choose it when | Examples |
|---|---|---|
| [Magic UI](https://magicui.design) (default) | A quiet touch: a list that fills in, a product frame | `Animated List`, `Blur Fade`, `Safari`, `Number Ticker`, `Marquee` |
| [Aceternity UI](https://ui.aceternity.com) | One section is the centrepiece | `Container Scroll Animation`, `Sticky Scroll Reveal`, `Compare`, `Timeline` |
| [React Bits](https://reactbits.dev) | The brand is playful and the page is short | One text or background effect |

Zero is a good number. Component names change, so check the library's current docs before writing an install command.

**Every effect is justified in one line:** what the visitor understands because of it. "Shows the sequence stopping when the invoice is paid" passes. "Adds visual interest" does not. If you cannot write the line, cut the effect.

## Not allowed

- Two effects visible on one screen
- Anything moving behind text
- Animated gradients, particles, beams or meteors as decoration
- A number ticker on a number not in the claim ledger
- A logo marquee for fewer than eight logos, or for logos without permission
- Hero content hidden until JavaScript runs
- Carousels for testimonials

## Layout defaults

- Text column 60 to 70 characters. Page 1120 to 1200px.
- Spacing on a 4px base. Section gaps 96 to 128px on desktop, 64 to 80px on mobile. Vary them: equal gaps everywhere flatten the page.
- Type: at most two families and five sizes on the page. Headline 48 to 72px on desktop, 34 to 42px on mobile.
- One accent colour, used mainly for the primary action.
- Radius: pick one value for controls and one for containers.

## Accessibility floor

WCAG 2.2 AA: 4.5:1 for text, 3:1 for large text and UI parts, targets at least 24 by 24px. Aim for 44px on primary buttons. Visible focus. Real labels, not placeholders. Check with `check_contrast.py`.

## Motion

For each animation give: what moves, what triggers it, how long, easing, why, and the reduced-motion version.

- 150 to 250ms for feedback, 300 to 600ms for entrances
- Animate `transform` and `opacity` only
- Play once. Anything that loops for more than 5 seconds needs a pause control
- With `prefers-reduced-motion: reduce`, show the finished state at once

## Performance floor

Hero text is real text in the first HTML response. The largest image has a width, a height and a priority hint. Effects load after the hero. Targets: LCP within 2.5s, INP within 200ms, CLS under 0.1, measured on a phone.
