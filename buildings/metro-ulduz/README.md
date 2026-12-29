# Ulduz, from inside

Own pieces in Ulduz.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-ulduz/build.py -- out=<dir>/Ulduz.glb
    python3 metro-ulduz/ulduz_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-ulduz/check.py -- <dir>/Metro.glb,<dir>/Ulduz.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Ulduz.glb out.jpg eye=27,.6,1.65 to=60,0,2.6 wide=84 white=4600 station=metro-ulduz/station.json table=metro/pieces.json,metro-ulduz/pieces.json

The platform lies from x = 0 to 102, sixteen bays of 6 m between two end pieces of 3 m. At both ends broad stairs go up to a hall. The names of the end at x = 0 have a 2.

## Sizes, and how they were read

From the metro's own pictures: the train on an old picture (3.7 m high), the seats and the turnstiles give the scale.

| What | Size |
|---|---|
| platform | 8.4 m wide |
| columns | twelve sides, 0.62 m across, two every 6 m, 4.6 m apart |
| honeycomb | 5.9 m wide, nine rows; a fold is 0.7 m long, one every metre, its ridge 4.1 m high |
| marble behind the track | up to 2.9 m, a strip of brass on top |
| halls | 6.3 m over the platform |

## Guessed

- How deep it lies: 10.8 m (0.8 m more than first listed, so that the trains can climb).
- How many rows of folds there are, and which tubes are warm and which cold.
- That both halls look alike.
- The copper reliefs on the stairs are works of art on no picture we have: left out.
- Where the seats, the screens and the names stand.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
