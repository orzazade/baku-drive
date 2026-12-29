# City Point, Cəlil Məmmədquluzadə street 102A

Folder `city-point/`, name `CityPoint`. A business centre of cream, brown and orange stone frames that climb like stairs, with a green square at every crossing and a dark blue fin in every window. On top: two green drums, an orange tower between them, a blue glass box with orange louvres.

- Place: OpenStreetMap way 304128484, turn 345.5: the model's front (-y) is the short south end with the tower. It takes the place of that box. The outline covers the ring of the map by 0.86 (with the sign of the turn changed 0.57).
- Zero is the granite terrace at the doors; the height in `at` is **estimated** from the land. The street on the west side lies lower: the terrace goes down to -4 m.
- `Glazing` is every pane. No `Lamp`. Letters: CITY POINT on the west edge of the roof.
- `ground.json` holds the paved terrace round the house.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/CityPoint.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/CityPoint.glb hit=<dir>/CityPointHit.glb
      blender -b --factory-startup -P view.py -- <dir>/CityPoint.glb <pictures> photo east south entrance back air sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` and `east` stand where the two photographers stood.

## Sizes and where they come from

- Two photographs of the finished house (south-west and east) were solved together with one set of sizes: middle error 1.2 pixels, tower and drums within 3 to 4, but for the right edge of the east drum (8 pixels; the drum was made a little wider for it).
- The width, 26.4 m over the frames, is pinned to the map (26.0 m). From it: bays of 6.8 m (the first one 7.3 m), one floor 3.47 m, glass box 44.8 m, tower 49.5 m, drums from 26.5 to 45.6 m.
- The drums stand out 1.3 m past the frames. The map shows the same two round bulges.

## What is seen and what is guessed

- Seen: the west, south and east sides, the steps of the frames on both long sides, the canopy, the round green pavilion, the louvres.
- Guessed: the north end (a plain frame), the middle of the south end behind the tower, the ground floor behind the trees on the east side, the roof, the steps up to the door.

## Still wrong

- Which window is dark and which is bright is chance.
- The stone joints of the frames are only in the picture of the stone, not cut.
- The retaining wall with its columns and trees on the east side is not built: it belongs to the ground, not to the house.
