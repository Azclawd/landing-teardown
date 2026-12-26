# Choosing the upgrades

## Find the signature moment first

The one thing people will describe to someone else: "there's a house, and you drag the sun".

Ask these in order and stop at the first strong answer:

1. **What does the product change?** Let the visitor cause that change. (Drag the time of day. Turn the roof. Tighten the schedule.)
2. **What does the customer secretly doubt?** Let them test it. (Switch to December.)
3. **What do they have to phone up to find out?** Let them work it out. (The price.)
4. **What happens that nobody sees?** Show it. (Two days on the roof.)
5. **What do they compare you with?** Put the two side by side under their thumb.

Test it with three questions:
- Swap in a competitor's name. Does it still work? Then it is decoration.
- Turn the sound of the idea off: describe it with no adjectives. Is there still an idea?
- Can someone get the point in five seconds without instructions? If not, simplify it.

The numbers behind it must be true or labelled as an example. An impressive simulator running on invented figures is a false claim you can drag.

**Some sites should not have one.** Emergency services, forms people must complete, pages for people in distress: make those fast, plain and calm. Say why you left it out.

## Then look for these

Go through the old site and match problems to upgrades. Do not add one because the library has it.

| What you find on the old site | What usually fixes it | Component |
|---|---|---|
| "Call for a price" on something with a formula | Let them price it | `live-calculator` |
| A claim that something is quick, easy or better | Show the thing happening | `product-playback`, `sticky-build` |
| A list of steps with a picture in the reader's head | Build the picture as they scroll | `sticky-build` |
| "Great service!" from Mr. T | Two to four real cases, same measurements | `morph-tabs` |
| A gallery of finished work | Before and after, under their control | `compare-slider` |
| Everything on offer in one long grid | Narrow it to people like them | `filter-grid` |
| A long enquiry form and "Submit" | Short steps that end in a booking | `guided-form` |
| A separate FAQ page | Four honest answers beside the decision | `smooth-accordion` |
| An input that is a direction, angle or time | A control shaped like the real thing | `drag-dial`, `state-scrubber` |
| A long page where people get lost | A header that knows where they are | `section-nav` |
| Eight menu items | Cut to what this visitor needs. Usually four | none |
| A welcome paragraph | Delete it | none |

## Rules

- **Five to nine upgrades.** Fewer looks timid. More, and nobody can approve them.
- **One signature, two or three supporting moments, the rest quiet.** If everything performs, nothing does.
- **At least one upgrade removes something.**
- **Every upgrade names its evidence:** words on the old page, a measurement, or something the owner said.
- **Every `motion` or `interaction` upgrade says what moves, what triggers it, why, and what happens with reduced motion.** If the "why" is "adds interest", drop it.
- **Order:** anything untrue, unsafe or broken first. The studio then follows the page from top to bottom.

## Using the library

`assets/components/` holds twelve working components with no dependencies. Open `index.html` to see them all. They are starting points. Copy one, set the six brand values, replace the sample content, and then **change its form to suit the subject**. The example site's sun is `state-scrubber` with the bars replaced by a house and a sky. Shipping a component as it comes is how sites start to look alike.

In React, use the equivalent named in `catalog.json`, and keep the behaviour: keyboard control, words that update, reduced motion.
