# White palace round a courtyard, Izmir street

Folder `white-palace/`, name `WhitePalace`: a high glass hall under a terrace with balusters, three round bays with golden panels, four wide bays of three windows between grooved piers, eight floors of flats, big arches and five curved gables on top. The two sides next to the front are built as rich as the front.

- Place: way 1068315063 of OpenStreetMap, lat 40.387392, lon 49.823242, turn -102.8 (counted as in `../first-outlines.json`), x along Izmir street (to the north), y to the back (west). It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (62.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 118 m away). The game's land decides.
- The terrace reaches 2 m (3.6 m at the round bays) over the pavement, from 7.2 m up. The service road before the front is 8 m away, the one on the north side 8.5 m.
- Materials for the night: `Glass` is the high hall on the ground floor, `Glazing` are rooms of flats. There are no lamps: none was seen.
- The map leaves a gap of 3 m in the north side, near its west end; the photographs show that side closed, so the ring is closed.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/WhitePalace.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WhitePalace.glb hit=<dir>/WhitePalaceHit.glb
      blender -b --factory-startup -P view.py -- <dir>/WhitePalace.glb <pictures> street front near top above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline 68.4 by 69.7 m, courtyard 40 by 37 m (map).
- Terrace 8 m, top of the round bays 18.2 m (smooth stone below, grooved above), edge of the roof 35.4 m, gables 37.7 m: from street photographs, one floor 3.3 m.

## Guesses

- **The ground floor**: in 2019 a building fence stood before it and only bare pillars were seen. Glass, doors and white pillars there are free.
- The south side (only the corner is seen), the rear and the courtyard with plain rows of windows.
- The pattern of the iron rails and of the small tiles beside the top windows.
- The name of the house is not shown. The flags are left out.
