# Handover

Profile used: offer, capabilities, prices, terms, proof, not-true list, brand constraints and taste.

Nobody was there to answer, so every decision below is a default. Open `studio.html` to change any of them.

## What changed
- The page opens inside a piano. The visitor presses the A, hears the wobble and turns the lever until it stops.
- "Now check yours" measures their own piano by microphone, by ear or by hand, and shows £75, or £75 plus £45.
- Prices, a map of the 20 miles, a playable ninety minutes, Ruth's words, four answers and a booking in four steps.
- Seven dead links became four that work. Nine statements that were untrue, untraceable or out of date are gone, and three more are held back until you confirm them.
- Your red, gold, name and logo are unchanged.

## Before you publish
1. **Connect the booking form.** Put your form address in `BOOKING_ENDPOINT` near the top of `site/page.js`. Until then it tells people to ring, and sends nothing.
2. **Confirm the phone number.** 01632 960 377 came from the old site and is not in your profile.
3. **Is a pitch raise £120 in total,** or is the second visit charged again? The page shows £75 and £45 separately until you say.
4. **If a piano isn't worth repairing, does the owner still pay £75?**
5. **Is the 20 miles by road or as the crow flies?** The map uses straight lines. Bridgnorth and Much Wenlock are about 17 that way, so both say "ask".
6. **What's your name, and is there a photo?** People want to know who is coming.
7. **Do you still sell pianos?** The old menu said so. It's left out.
8. Which days do you work? The form offers the next ten weekdays.
9. Put the site on an `https` address. Browsers only allow the microphone there. Change `img/share.jpg` in `index.html` to the full address too, so link previews work.
10. Try the sound and the microphone on a real phone beside a real piano. An iPhone on silent will not play the page's sound.

## Not checked
- Nobody has listened to it. The sound was measured: a string 24 cents flat beats at 6.0 a second, against 6.06 expected.
- The microphone was tested with recordings of the page's own sound at known pitches and read within 1 cent. It has not heard a real piano or a noisy room.
- Real phones, Safari and Firefox. Everything was tested in Chromium at six widths.
- The blind pass was done by the same writer, so it was not blind.
- References were read as text, not seen.
- How many people will book. Nothing here measures that.

## First thing to test
Not a split test, since your traffic isn't recorded. Ask three customers' relatives to open it on a phone, and watch whether they turn the lever without being told.
