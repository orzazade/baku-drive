# How to read a bundle of fronts

You read photos of real houses in Baku and write down exactly what is on each wall. Each house of a driving game is then built from your line, window by window. People
from Baku will look for their own street. Your task names a bundle number, `NN` below.

First read `mapdata/fronts/README.md`: the whole form, and every word you may use.

Your sheets: `target/bundles/NN.jsonl`, about 100 lines, neighbours next to each other. For every line open the picture `target/walls/<sheet>.jpg` with your picture viewer and look at it,
one sheet at a time, at full size. Then write one line of JSON (two when two houses share the piece) to `mapdata/fronts/read/NN.jsonl`, with `wall` = the sheet's name. A good example is
`mapdata/fronts/read/05.jsonl`.

## Reading well
1. First the photos as taken (bottom): which house is inside the red frame? If the frame sits half beside or behind the true wall, still read the house that really stands there, and set
   `left`, `right`, `ground`, `eave` where they are on the ruler.
2. Then the flat photos (top): `ground` where pavement meets wall, `eave` where the wall ends. Count the floors. Read the middle x of every window in one row, its sill height and size,
   from the yellow grid (5 m lines, 1 m ticks). Real windows are 0.9 to 1.6 m wide and 1.4 to 2.3 m high, floors are 2.8 to 4.5 m apart: if yours are not, you have misread the ruler.
3. One `open` entry per row and kind. Rows above each other nearly always share the same x. When the photo ends below the roof, use the photos as taken to count the floors above and go on
   with the same rhythm.
4. Shops: the real sign, as written, with its colours. Awnings, coolers, dishes, gas pipes, balconies one by one. They make a house recognisable.
5. Colours: Baku limestone in daylight is about #d9c7a2 clean, #b8a47c old, #8f7f63 sooty. Photos taken at dusk or through a car window look too dark or blue: correct that.
6. Neighbouring sheets often show the same long house: keep its floors, sills, eave and style the same on all of them.
7. `no` is a good answer when you cannot see the wall. Never invent a front. `gone` when the place is clearly empty today; a building site or scaffolding is not `gone`.

## Sheets that end in `_f`: a high house seen from far
Photos from 60 to 220 m away, taken over the roofs in front. Above, laid flat with the ruler, each photo on its own. Below, the same photos as taken, cut out around the house; four small
red crosses mark where the map has the corners of the wall (foot and roof, the height is a guess).
- Is it the right house? The crosses can be off by a few metres. The true wall stands at the same place between the crosses in all photos; a house nearer or farther away jumps from
  photo to photo. When the photos show different houses, or a nearer house covers the wall, write `no`. A monument, a bridge or a building site is `no` too.
- `see` is `part` at best. Read the floors you see, then carry the same rows down to the first floor behind the trees and roofs in front. Leave the ground floor plain, unless you see it.
- `ground` is 0.0 when you cannot see the foot of the wall. `eave` is what these sheets are best for: the map's height is a guess, the photo is right. Read it off the flat photo that fits best.
- Colours, balconies, glazed loggias and the roof edge make the house. No `front`, and signs only when they can be read.
- A whole block of flats is wide: 8 to 14 windows in a row are normal, one `open` entry per row.

Do not write a script that makes readings, and do not copy a line for another house. A script that only joins or checks your lines is fine. Write to the file every 5 to 10 sheets, so nothing
is lost.

## Checking
`zsh -f tools/readings.zsh mapdata/fronts/read/NN.jsonl` has to end with `READINGS OK`. Then open 10 of your sheets again, chosen by chance, compare with your lines and correct what is
wrong. If more than 2 of the 10 were clearly wrong, go through all again.

Write only in your own file. Commit only that file (`git add` it, then `git commit --only -m "data(fronts): read bundle NN from street photos" -- mapdata/fronts/read/NN.jsonl`), no AI credit in
the message.

## Report
How many good, part, no, gone; the 3 most beautiful or special houses (sheet name and why); what you saw often that the form has no word for. Keep it under 150 words.
