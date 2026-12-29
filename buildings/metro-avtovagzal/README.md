# Avtovağzal, from inside

Own pieces in Avto.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-avtovagzal/build.py -- out=<dir>/Avto.glb
    python3 metro-avtovagzal/avtovagzal_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-avtovagzal/check.py -- <dir>/Metro.glb,<dir>/Avto.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Avto.glb out.jpg eye=62,4.4,1.65 to=100,1.5,2.2 wide=84 white=4600 station=metro-avtovagzal/station.json table=metro/pieces.json,metro-avtovagzal/pieces.json

The platform lies from x = 0 to 144 under one vault that also spans both tracks. At both ends three escalators go up to a hall. The names of the end at x = 0 have a 2.

## Sizes, and how they were read

From the pictures: people, the train (3.7 m high) and the wall plates (0.6 m) give the scale.

| What | Size |
|---|---|
| platform | 12 m wide |
| vault | 18.7 m wide, begins at 2.9 m, 6.6 m high in the middle |
| chess board | hangs at 5.9 m, 8.25 m wide; a square measures 0.75 m from corner to corner |
| grey bows in the floor | 2.3 m wide, one every 12 m, bent this way and that |
| fields of brown marble | 1.8 m wide, one every 6 m |
| halls | 9.5 m over the platform, 22 by 17 m |

## Guessed

- How deep it lies: 14 m.
- Which squares of the chess board carry the pattern and which are lit; the pattern itself is drawn anew.
- That both halls look alike. The passages with the moving walkways and the glass pyramids at the street are not built here.
- The opening to the escalators has round corners on the photo, here it is square.
- The pictures on the black stands: the purple line with its four stations.


`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
