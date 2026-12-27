# Tower of flats on a glass base, Tabriz street

Folder `glassbase-tower/`, name `GlassbaseTower`: a dark glass hall under a belt of grey metal, a low strip and tall windows over it, a broad sand coloured belt, and fourteen floors of flats with round corner loggias. A cream garden wall with a fence and a terrace stands towards the crossing.

- Place: way 384858671 of OpenStreetMap, lat 40.385174, lon 49.850478, turn -59.7 (counted as in `../first-outlines.json`), x along Tabriz street to the north-east, y to the back. It replaces **this one map house and nothing else**.
- Zero is the pavement at the crossing (south corner). **The street falls about 3 m along the house to the north-east**: the glass of the hall goes down to -3 m, the walls to -6.6 m. If the game's land is flat there, less of the hall shows; nothing breaks. The height in `at` (21.6) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 119 m away). The game's land decides.
- Nothing stands over a road. The sand belt reaches 75 cm over the pavement, 10 m up.
- Materials for the night: `Glass` is the hall, `Glazing` are rooms.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GlassbaseTower.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GlassbaseTower.glb hit=<dir>/GlassbaseTowerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/GlassbaseTower.glb <pictures> crossing near street above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline from OpenStreetMap.
- Heights from street photographs, with the height of one floor (3.1 m) and of cars as measure: terrace 3.7 m, sand belt 10.0 to 11.45 m.
- Edge of the roof 54.9 m. The map says 9 levels, that is too low: ten floors of flats are seen over the base and the photographs cut off the rest.

## Guesses

- **Fourteen floors of flats**: more than ten, the top is on no photograph. So the roof, its low wall and the lift house are free.
- How far the tower reaches along Tabriz street and to the back; the sides to the yard.
- Which loggias are closed with glass, where the cooling boxes hang, the places of the doors.
- The one-storey hall behind the far end (way 384858663) stays a map house. On a photograph its round end belongs to this base.
