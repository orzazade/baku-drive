# Memar Əcəmi, from inside

Own pieces in Acemi.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-acemi/build.py -- out=<dir>/Acemi.glb
    python3 metro-acemi/acemi_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-acemi/check.py -- <dir>/Metro.glb,<dir>/Acemi.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Acemi.glb out.jpg eye=25,0,1.65 to=50,0,1.75 wide=84 white=4600 station=metro-acemi/station.json table=metro/pieces.json,metro-acemi/pieces.json

The platform lies from x = 0 to 102, between two rows of 16 columns. Two escalators with stairs beside them go up at both ends. The names of the end at x = 0 have a 2.

## Sizes, and how they were read

From the metro's own pictures. The eye stands about 1.2 m high there; the distances come from the feet of the columns and the edges of the openings.

| What | Size |
|---|---|
| columns | 0.60 m square, corners cut away from 0.70 to 2.90 m, 6 m from one to the next, rows 5.5 m apart |
| white plate | 4.0 m high, 7.4 m wide at the columns, 6.0 m beside the openings |
| openings | eight sides, 3.0 m across, 0.8 m deep, a bronze star 0.4 m up in them |
| chandeliers | a cone of glass drops 0.96 m across, one in every opening |
| wall behind the track | tiles of 0.58 by 0.48 m up to 3.1 m, black base |
| white strips in the floor | from column to column; they cross and make a rhombus of 1.9 by 2.2 m in the middle of every bay |

The twigs in the bronze star are drawn by the code after the look of the real ones. They are no copy.

## Guessed

- Two escalators and stairs at each end. The metro's page says that exits 1 to 3 have an escalator.
- How deep it lies: 12.8 m; metro-list says why it was moved. The halls are 8.3 m over the platform.
- That both halls look like the one on the photo.
- The posters, the seats' places, the screens.

The way to the purple line is not built here: see `metro-acemi2`.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
