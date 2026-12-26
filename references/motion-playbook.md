# Motion and interaction

Motion earns its place by explaining something: cause and effect, sequence, where a thing came from, or that your action worked.

## Quality

What makes motion feel expensive:
- **It follows the hand.** While dragging there is no delay and no easing. Ease only on release.
- **One thing leads.** The eye should know where to look. Everything else supports it or stays still.
- **It has physical logic.** Light comes from the sun. Shadows point away. Heavy things start slowly.
- **It ends.** A clear final state, held.
- **Small distances.** 12 to 30px for entrances. Large slides feel like a slideshow.

What makes it feel cheap: everything fading up on scroll, bouncing, spinning, parallax on text, numbers counting to figures nobody asked about, effects that play again each time you scroll back.

## Timing

| Kind | Time | Easing |
|---|---|---|
| Response to a press or hover | 120 to 200ms | ease-out |
| Panel, tab, accordion | 250 to 400ms | `cubic-bezier(.2,.7,.2,1)` |
| A number or bar reaching a new value | 400 to 700ms | ease-out |
| Entrance on scroll, once | 500 to 700ms | `cubic-bezier(.2,.7,.2,1)` |
| Following a drag or scroll | Every frame | none |

Stagger by 40 to 80ms, over eight items at most.

## Budget for one page

- One signature
- Two or three supporting moments
- Quiet feedback on every control
- Nothing on the first screen that delays reading

## Interaction rules

- Show that it can be used. The headline can say it: "Drag the sun".
- Start in a state that already makes the point. Many people never touch it.
- Give every drag a keyboard route. A native `input type="range"` underneath does most of the work.
- Put the result into words as well as pictures, and update those words with the control. It helps everyone, and screen readers depend on it.
- Touch targets of 44px. Set `touch-action` so dragging does not fight scrolling.
- Never take over scrolling. Follow scroll position; do not replace it.
- If the visitor has set something, carry it forward. Roof settings go into the booking form.

## Autoplay

Prefer none. If the point needs it, play once, for under 5 seconds or with a visible pause button, and stop when the visitor touches anything or scrolls away.

## Always

- **Reduced motion:** same information, no movement. Check that nothing is left hidden.
- **No JavaScript:** the words, prices, phone number and form still work. Hide content with a class that JavaScript adds, never in the base CSS.
- **Cheap to run:** animate `transform`, `opacity`, `clip-path` or SVG attributes. Pause loops when off screen or when the tab is hidden.

## How to look at it

Stop the animation at a quarter, half and three quarters and take a picture of each. Each should look composed. Overlaps and flashes hide in the middle.
