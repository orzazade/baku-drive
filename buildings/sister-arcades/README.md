# Sister house with rows of pointed arches, Bakikhanov avenue 2

Folder `sister-arcades/`, name `SisterArcades`: a five storey house of the 1950s, 64.5 m long, with the same parts as `../avenue-arcades/`: pointed arches in threes, tiny round balconies, loggias two floors high, iron balconies, red belt and red eave.

- Place: 40.386272, 49.825263, turn 164.6. x runs along the avenue to the west, y to the yard (south). It replaces the map house 203548022.
- Zero is the pavement. The height in `at` (45.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 191 m away). The game's land decides.
- Both houses are laid with `../kit/arcades.py`.
- `Glass` is a shop behind an arch, `Glazing` the rooms on the floors. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/SisterArcades.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SisterArcades.glb hit=<dir>/SisterArcadesHit.glb
      blender -b --factory-startup -P view.py -- <dir>/SisterArcades.glb <pictures> crossing street near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline 64.5 x 10.9 m: OpenStreetMap. Eave 19.2 m: read from the photographs by the readers (19.4 m). The map says four floors, the photographs show five.
- Rows: 19 of 3.40 m. The west end with arch, middle arch, arch, end of the house is seen on two photographs.
- Heights as at the sister house.

## Guesses

- The yard side and both ends: no photograph shows more than a strip of the west end.
- The east end of the front.
- Which loggias are glazed, which windows have bars, the air boxes, the roof and its chimneys.
- Left out: names, posters and awnings of the shops.
