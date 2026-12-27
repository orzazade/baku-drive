# Brown block with white ribs, Koroglu Rahimov and Tabriz streets

Folder `white-ribs/`, name `WhiteRibs`: eight floors of flats over a row of shops. Seven stacks of brown loggias with dark upright rails stand between wide cream ribs, each with three thin brown grooves; the corners are orange brown with one row of windows.

- Place: 40.395777, 49.860678, turn 43.3: the front looks south-west to the crossing, x runs to the south-east, y to the north-east. It takes the place of map house 403218598.
- Zero is the pavement. The height in `at` (9.5) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 431 m away). The game's land decides.
- `Glazing` is the flats, `Glass` the shops. No lamps. The shop names are left out.
- Three pines and two cypresses stand in ground.json where the photo of 2018 shows trees; the exact spots are a guess.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/WhiteRibs.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WhiteRibs.glb hit=<dir>/WhiteRibsHit.glb
      blender -b --factory-startup -P view.py -- <dir>/WhiteRibs.glb <pictures> street near front back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline (31.9 by 21.9 m) from the map, eave 29.4 m from the list of the game.
- Eight floors over the shops and seven stacks: counted by the readers in the photos of the bare frame. That gives floors of 3.1 m.
- Ribs, grooves, loggias, the orange brown corner with its windows: photo 2960138420898855. It shows only the right end of the front (two loggias, three ribs, the corner). The widths there, spread over the whole front, fit seven stacks: loggia 2.15 m, rib 1.8 m, corner 2.05 m.

## Guesses

- The left end of the front is made like the right one.
- The short sides and the back. Only the bare frame is seen there.
- The shops (one dark strip and some glass are seen behind trees), the edge of the roof.
- The stair tower over the roof: the bare frame of 2015 has one at a corner; on the finished house it is not seen, so a low one stands at the back.
