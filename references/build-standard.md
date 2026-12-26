# Build standard

The site is the deliverable. The files around it exist so that it can be trusted.

## What good looks like

- **The first screen could only belong to this business.** Cover the logo and check.
- **Type does the heavy lifting.** One large headline that is really large, and clear steps down from it.
- **Sections differ in shape.** If three in a row are "heading, sentence, row of cards", redesign one.
- **Pictures explain.** Draw what the product does in SVG, canvas or HTML. If you have no photos, do not leave grey boxes or suggest stock. Ask for real ones and design something that works without them.
- **Details agree.** One radius for controls, one for containers. One icon set. Shadows from one light.
- **The end is as good as the start.** Forms, errors, empty states and the footer get the same care.

## Drawing scenes in code

Simple shapes can look rich if the light is right. Build it in layers: sky, distance, ground, subject, light. Tint the scene with one colour matrix so that dusk affects everything. Put things that emit light (windows, screens) above the tint. Add two or three small true details, such as the local roof shape or a cat in the window.

## Writing it

Start each section from the question the visitor has at that point. Headings make the argument on their own. Buttons say what happens. See `copy-patterns.md`.

## Marks the scripts read

- `data-upgrade="U3"` on the section or component that delivers an approved upgrade
- `data-claim="C4 C7"` on the element with a claim, or on its container
- `data-ui="calculator"` on interface readouts that show numbers but claim nothing. These are listed in the QA report, so it is not a place to hide a claim
- The owner's exact words from `goal.cta` on the main button

## Before you call it finished

- [ ] Real content everywhere, with no "lorem", no "your text here", and no `#` links except ones you list in the handover
- [ ] Every control works by mouse, touch and keyboard, and says what changed
- [ ] Form: labels, helpful errors, a clear end. If no backend is connected, never pretend it was sent. End with a summary to copy and the phone number or email, put the address to fill in at the top of the script, and say so in the handover
- [ ] 320 to 1920px wide with nothing cut off
- [ ] JavaScript off: still readable
- [ ] Reduced motion: complete and still
- [ ] The main subject stands apart from its background in **every** state and colour choice, not only the first
- [ ] No small persuasive extra that the owner never said, such as who it's good for or why. Scripts miss these
- [ ] Text over pictures readable in **every** state, not only the first
- [ ] Title, description, language, and a link preview image if there is one
- [ ] Old addresses redirect, if pages were removed

## Stack

Use theirs. For a small site with none, plain HTML, CSS and one or two script files is best: nothing to install and nothing to break. See `forge-core/component-stack.md` for React.
