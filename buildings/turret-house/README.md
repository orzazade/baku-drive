# House with a corner turret, Neftchilar avenue

Folder `turret-house/`, name `TurretHouse`: new house in old style: a foot of deeply grooved stone with high shop openings, balconies on scroll brackets, pairs of round columns on the top floor, a curved gable, a blue grey mansard roof, round turrets with dome, lantern and spire.

- Place: Place: way 467246409 of OpenStreetMap, lat 40.368803, lon 49.84084, turn -36.1 (counted as in `../first-outlines.json`), x along Neftchilar avenue (to the north-east), y to the back (north-west). It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (-14.8) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 246 m away). The game's land decides.
- The avenue's middle is 15 m before the front; Yusif Mammadaliyev street is 7 m beside the east side. The balconies reach 1 m out, from 5 m up; the turrets 0.6 m.
- Materials for the night: `Glass` are the shops (halls behind), `Glazing` are rooms. There are no lamps: none was seen on the house.
- `ground.json`: the pavement of dark small stones and four trees at the kerb.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/TurretHouse.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/TurretHouse.glb hit=<dir>/TurretHouseHit.glb
      blender -b --factory-startup -P view.py -- <dir>/TurretHouse.glb <pictures> avenue corner near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline: OpenStreetMap, 32.2 x 16 m. Five floors, eave 21.5 m: read from the photographs by the readers (the map says 3 floors, 9.7 m).
- Turret, dome, spire, dormers, pairs of columns, gable, the far second turret: seen on 1982843325207930; their sizes in proportion to the eave.
- Foot: grooved piers with a high base block, openings about 5 m high and deep in the wall, brackets and iron rails over them: seen on 168129198534719, 1732918670221455 and 1038605636669226.

## Guesses

- The number of bays (five on the avenue, two on the side) and the floors behind the trees, from the second to the third.
- The west side is the east side turned over. The rear is plain.
- The top 33.4 m of the spire.
- Company names in the shop windows are left out.
