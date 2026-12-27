# Very long block with salmon red balconies, Aliashraf Alizade street

Folder `salmon-row/`, name `SalmonRow`: six equal houses in one line of 132 m. Below thirty arches of pale stone, then a glazed floor behind a white rail under a red tiled canopy, then thirteen floors of flats: in every house one stack of wide balconies with a zigzag front between two stacks with a double round front. At the north-east end a beige wing stands round a corner of the court, with a round glass corner, dark lattice rails and shops below.

- Place: 40.39252, 49.858822, turn 312.4: the front looks south-east to the street, x runs to the north-east, y to the north-west. It takes the place of map house 392507986.
- Zero is the pavement. The height in `at` (-4.2) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 309 m away). The game's land decides.
- The zero is the middle of the map's outline points: it lies in the court, 4 m behind the long house. The long house runs from x -109.5 to 22.6, the wing from 6.2 to 51.2.
- The canopy ends 26.7 m in front of the zero; the line of the street runs at 38 to 41 m.
- `Glazing` is the flats, `Glass` the shops and the glazed floor. No lamps. The names over the arches are left out.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/SalmonRow.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SalmonRow.glb hit=<dir>/SalmonRowHit.glb
      blender -b --factory-startup -P view.py -- <dir>/SalmonRow.glb <pictures> street corner long back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline from the map. The arcade stands on the map line, the flats 2.8 m behind it, as in photo 1560856175076073.
- Eave 47.9 m from the list of the game (16 levels in the map): arcade 5.3 m, glazed floor and canopy to 9.5 m, floors of 3.0 m.
- The order of windows and balconies, the drain pipes at the joints, the zigzag stones over the arches, rail and canopy: counted in photo 1560856175076073. The six houses of 22 m are worked out from the stacks seen there.
- The wing: glass corner, windows and loggias of its front from photo 24353722174281083, the cut stones at its north corner from 1890382055155929.

## Guesses

- The number of arches (30) and their width (3.1 m), the depth of the balconies (1.15 m).
- The back of the long house: only red stacks between pink walls are seen from far (1123373674833989, 2014); how they are divided is a guess.
- The long north-east side of the wing, the walls to the court, all roofs. The wing is as high as the long house.
