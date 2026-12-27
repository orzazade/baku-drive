# Long house with rows of pointed arches, Inshaatchilar avenue 38

Folder `avenue-arcades/`, name `AvenueArcades`: a five storey house of the 1950s, 67 m long: shops behind pointed arches in threes, a door between the threes, tiny round balconies, loggias two floors high, iron balconies, red belt and red eave.

- Place: 40.384597, 49.823909, turn 110.3. x runs along the avenue to the south, y to the yard (east). It replaces the map house 203436913.
- Zero is the pavement. The height in `at` (47.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 43 m away). The game's land decides.
- Its sister round the corner is `../sister-arcades/`; both are laid with `../kit/arcades.py`.
- `Glass` is a shop behind an arch, `Glazing` the rooms on the floors. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/AvenueArcades.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/AvenueArcades.glb hit=<dir>/AvenueArcadesHit.glb
      blender -b --factory-startup -P view.py -- <dir>/AvenueArcades.glb <pictures> crossing street near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline 67.3 x 11.9 m: OpenStreetMap. Eave 19.2 m: read from the photographs by the readers.
- Rows: 19 of 3.54 m, five groups of arch, middle arch, arch and door. The order is seen on the photographs, the number is the length of the house divided by the width of an arch and its pier.
- Arches 2.45 m wide and 3.8 m high, belt under the third floor at 8.0 to 8.4 m, upper floors 3.45 m: measured against the outline.

## Guesses

- The yard side and both ends: no photograph. Plain windows and five rows of balconies.
- The middle of the front stands behind trees; it repeats what is seen at both ends.
- Which loggias are glazed, which windows have bars, the air boxes, the roof and its chimneys.
- Left out: names and signs of the shops, awnings, lamps on the wall.
