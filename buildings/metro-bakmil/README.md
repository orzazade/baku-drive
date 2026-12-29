# Bakmil, from inside

Own pieces in Bakmil.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-bakmil/build.py -- out=<dir>/Bakmil.glb
    python3 metro-bakmil/bakmil_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-bakmil/check.py -- <dir>/Metro.glb,<dir>/Bakmil.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Bakmil.glb out.jpg eye=8,.3,1.65 to=60,-1.6,2.3 wide=84 white=4600 station=metro-bakmil/station.json table=metro/pieces.json,metro-bakmil/pieces.json

The whole house is here, outside too: the platform, the hall beside it, the front with its heavy stone frame and the two outer stairs. The ground, the yard of the depot and the street are the game's. The street before the house lies 3.5 m under the platform (`street` in `station.json`, with the feet of the stairs); the walls go down to 4 m, so that no gap shows where the ground falls.

| What | Size |
|---|---|
| platform | 5 m wide, 102 m long, on one side of one track |
| pillars | 1 m wide, one every 6 m, windows of 5 by 3.35 m between them |
| beams over the platform | 3.84 m over the floor, ceiling 4.30 m |
| pipe at the edge | 0.80 m thick |
| clear roof over the track | from 5.5 m at the house to 4.8 m at the posts |
| hall | 7 m wide, 66 m long, 3.95 m high |
| front | 9.5 m high, 10.7 m within the frame |
| outer stairs | 2.6 m wide, 20 steps of 17.5 cm with a landing half way |

`Glass` is clear: one sees the yard and the street through it. The check looks through it as well. Its list `OPEN` names the places where one may look out into the open.

## Guessed

- The height over the street: 3.5 m, read from the steps on a photo.
- What lies behind the green glass walls: closed rooms.
- Where the turnstiles stand along the hall, and which two doors to the platform are open.
- The back and the ends of the house: no photo shows them.
- The feet of the stairs lie about 3 m nearer to the doors than the two points on the map.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
