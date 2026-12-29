# Xocəsən, from inside

Own pieces in Xocesen.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-xocesen/build.py -- out=<dir>/Xocesen.glb
    python3 metro-xocesen/xocesen_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-xocesen/check.py -- <dir>/Metro.glb,<dir>/Xocesen.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Xocesen.glb out.jpg eye=28,-1.5,1.65 to=60,.2,1.8 wide=84 white=4600 station=metro-xocesen/station.json table=metro/pieces.json,metro-xocesen/pieces.json

In the open. The platform lies from x = 0 to 144 at one side of the single track (y = -4.45), the wall at its back (y = 3.2). At x = 72 an opening leads to a room; from there two escalators and stairs go down 4.5 m in a round blue tube, 36 m of passage follow, the same tube goes up to the hall at the street. Platform, street and hall are level (z = 0), so `rise` is 0. The game has to leave room for the passage: it lies from y = 24 to 60, its ceiling 1.75 m under the ground.

The pieces have an outside too: grey panels, the white roof, the dark front of the hall with its slanting strips. No tunnel stands at the ends (`kind` is `open`): the track lies in gravel and ends at x = -18 and 162. The ground around is not built.

## Sizes, and how they were read

From the pictures (people, tiles of 1.2 by 0.6 m, seats) and the map (length and depth of the building, where the stairs begin and end).

| What | Size |
|---|---|
| platform | 144 m long, 6.2 m wide |
| pillars | one every 6 m |
| ceiling | 3.7 to 3.95 m |
| windows | from 2.46 to 3.52 m |
| roof over the track | 4.3 m wide, up to 5.4 m high, a bulge every 6 m |
| tube | 6 m wide |
| passage | 6 m wide, 2.75 m high |

## Guessed

- The hall at the street from inside: no picture shows it. Stone, floor and ceiling are those of the room at the platform. The real house is about 88 m long, here only the 17 m round the hall stand.
- Where the seats, the red boards and the names hang.
- Which way the track goes on behind the platform.
- The lines of light in the passage lie at random, as on the picture, but not in the same places.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
