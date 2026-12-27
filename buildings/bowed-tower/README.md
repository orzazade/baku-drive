# Cream tower with two round ends, Tabriz street

Folder `bowed-tower/`, name `BowedTower`: a neighbour of `../glassbase-tower`. Shops of grey tile and glass over a foot of red brown granite, twelve floors of flats with sunk balconies whose parapets bend out, angled bay windows on the long sides, the middle two floors higher under a red roof.

- Place: way 384858662 of OpenStreetMap, lat 40.385317, lon 49.851304, turn 44.0 (counted as in `../first-outlines.json`), x along the side to the yard (from Tabriz street to the south-east), y to Neymat Guliyev street. It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (8.6) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 58 m away). The game's land decides.
- The map draws a plain rectangle; the round ends lie inside it. The steps at the round end reach 1 m past it. The middle of Tabriz street is 19 m before the round end.
- Materials for the night: `Glass` are the shops, `Glazing` are rooms of flats (closed balconies too), `Lamp` are the empty lit plates over the two doors.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/BowedTower.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BowedTower.glb hit=<dir>/BowedTowerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/BowedTower.glb <pictures> street end near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline 36.2 by 20.2 m (map). One floor 3.05 m; shop floor with the strip for signs 4.5 m, measured against a parked van.
- Edge of the round ends 41.1 m, of the middle 44.2 m, top of the red roof 49.7 m. The photographs show twelve rows of windows on the round ends and one row more in the middle.
- No granite belt up to 8.6 m: on picture 1248140453729904 the first balcony hangs right over the signs of the shops. Granite is only at the foot and the steps.

## Guesses

- The side to Neymat Guliyev street and the middle part seen from there; the shape of the red roof (only its edge is seen).
- Which balconies are closed, where cooling boxes hang, the number of shop windows, the place of the steps (trees hide the foot).
- The small shop with a red roof at the foot of the yard side is not on the map and not built.
