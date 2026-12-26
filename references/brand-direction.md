# Brand and direction

The owner has customers who know this brand. The job is to make it look like itself, this year.

## 1. Separate the brand from its year

`work/brand.json` measures colours, fonts, corners and logo. Measurement cannot tell you which of them matter. Sort everything into two lists:

| Usually the brand | Usually the year |
|---|---|
| The logo's shape and its main colour | Gloss, bevels, reflections, drop shadows |
| One or two colours that also appear on vans, signs, packaging | Default blue links, stock green or orange buttons |
| The name and how people say it | Pattern backgrounds, tinted boxes, header bars on everything |
| How they talk when they are not writing a website | "Welcome to our website", exclamation marks, capital letters |
| A fact only they have: a place, a method, a stubborn opinion | Verdana, Trebuchet, Lobster, whatever the template came with |

Look for the thing in the logo that could become the idea. A half-sun can rise. A key can turn. A river can run down the page. That is worth more than any trend.

Ask the owner: "What would a regular customer be upset to see go?" Keep that.

If the logo is only a poor image file, say so. Redraw it as a vector only if it is simple enough to match exactly, and show the two together.

## 2. Read the references properly

For each site they love, find out **why**, in their words. Then open it and work out which mechanism causes that feeling:

| They say | Look at |
|---|---|
| "Clean" | How few sizes, colours and edges there are |
| "Premium" | Type size against empty space, how slowly things move, how little it explains |
| "Fun" | What responds, how quickly, and the wording |
| "Trustworthy" | Specific facts, real photos, prices, names |
| "Modern" | Usually type scale and density, seldom effects |

Take the mechanism and leave the look. Record both in `work/references.json`.

## 3. Write three directions

They differ in how far the brand moves, not in colour:

1. **Tidy:** same brand, cleaned and readable. Low risk, easily forgotten.
2. **Evolve:** the brand's own idea, made the centre of the site. Usually the one to recommend.
3. **Leap:** the boldest version that customers would still recognise.

Each has a name, a real headline in its own type, five colours at most, one font family or two, a corner radius, and one honest sentence on what is good and bad about it. `build_studio.py` refuses any that fail contrast.

If all three could belong to a competitor, start again from the fact only they have.

## 4. Type and colour, chosen and not defaulted

- Take the accent from the brand. Adjust its lightness until text on it passes 4.5:1.
- Use neutrals tinted slightly towards the brand's main colour.
- One family is often enough. Pick it for how the business talks, then check the £, the figures and the letter shapes in the business's own name.
- Before settling, read `generic-ai-tells.md`. If your choices match a list there, ask what in this brand made you choose them. If the answer is nothing, choose again.
