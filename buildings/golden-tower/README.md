# Tower with the bay of golden glass, Inshaatchilar avenue

Folder `golden-tower/`, name `GoldenTower`: a tower of flats of yellow stone with a round bay of golden glass, over a base of three high floors that curves round in front of the tower.

- Place: way 203436923 of OpenStreetMap, lat 40.383693, lon 49.824116, turn 73.8 (counted as in `../first-outlines.json`), x to the right of the front (south), y to the back (east). It replaces **this one map house and nothing else**.
- **The base is not on the map.** The map has only the tower; the photographs show the base in front of it. It stands up to 14 m before the tower's outline, on open ground: at least 6 m from the middle of the side street in the north and 13 m from the street in the west. If the game has trees or lamps on that spot (19 m to both sides, y -39 to -12), they have to go.
- Zero is the terrace before the base. The height in `at` (39.6) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 495 m away). The game's land decides.
- Materials for the night: `Glass` are the shops of the two lower floors, `Glazing` are rooms (the golden glass too, it has its colour in the corners of the faces), `Lamp` is the word on the roof edge. There is no picture on the glass.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GoldenTower.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GoldenTower.glb hit=<dir>/GoldenTowerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/GoldenTower.glb <pictures> avenue front near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Tower: outline from OpenStreetMap, both ends made even.
- Base 14.3 m, three floors, eleven pieces between pillars of about 5 m: from street photographs, with cars and people as measure.
- 15 floors of flats over the base, edge of the roof 62.3 m. The map says 16 levels; at least 14 are seen over the base.

## Guesses

- How far the base stands forward and how wide it is, the wall and steps of the terrace.
- The top: on one photograph the bay ends with a white framed drum; the set back floor and the red roof are free.
- The sides behind the first balconies and the rear.
- Boards and shop names are left out; the letters on the roof edge say MƏRKƏZ (centre) in place of a brand.
