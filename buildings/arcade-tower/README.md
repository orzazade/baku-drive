# Long house over a tall arcade, Uzeyir Hajibeyli street

Folder `arcade-tower/`, name `ArcadeTower`: sand stone over the whole length of 72 m. Below sixteen shops with high green glass between grooved pillars and twisted columns, round arches, an overhang on beams; above fifteen floors with two bays of glass, grooved piers, stone balconies and open balconies behind white posts.

- Place: way 299634255 of OpenStreetMap, lat 40.376877, lon 49.85931, turn -17.7 (counted as in `../first-outlines.json`), x along the street (to the east), y to the back (north). It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (-25.9) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 172 m away). The game's land decides.
- The overhang reaches 1.6 m (its balconies 2.6 m) over the pavement, from 12.6 m up. The steps of the shops reach 0.9 m out. The middle of the street is 15 m before the front.
- Materials for the night: `Glass` are the shops and the high green glass over them (one hall behind both), `Glazing` are rooms of flats, the two bays of glass too. The names of the shops are left out: their dark strips are empty and not lit.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ArcadeTower.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ArcadeTower.glb hit=<dir>/ArcadeTowerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/ArcadeTower.glb <pictures> street walk near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline 72.6 by 24.3 m (map).
- Shop glass to 3.55 m, dark strip to 4.9 m, green glass to 9.4 m, top of the arches 11.8 m, top of the base 13 m: from street photographs, with people and doors as measure.
- Edge of the roof 58 m, wall on it 59.4 m, floor set back 61.5 m, highest point 64 m.

## Guesses

- The order of the parts along the front: the photographs show the west half from the pavement and parts of the east half against the sun. It is built the same from both ends.
- Fifteen floors above the base (three metres each); the top and the floor set back.
- The two short sides and the rear.
- Which shops have the doors. The name of the house and of the shops are not shown.
