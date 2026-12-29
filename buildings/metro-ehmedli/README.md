# Əhmədli, from inside

Own pieces in Ehmed.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-ehmedli/build.py -- out=<dir>/Ehmed.glb
    python3 metro-ehmedli/ehmedli_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-ehmedli/check.py -- <dir>/Metro.glb,<dir>/Ehmed.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Ehmed.glb out.jpg eye=27,.3,1.65 to=60,0,2.6 wide=84 white=4600 station=metro-ehmedli/station.json table=metro/pieces.json,metro-ehmedli/pieces.json

The platform lies from x = 0 to 102, sixteen bays of 6 m between two end pieces of 3 m. At both ends broad stairs go up to a hall. The names of the end at x = 0 have a 2.

## Sizes, and how they were read

From the metro's own pictures: the seats, the turnstiles, the wall plates and the station plates give the scale.

| What | Size |
|---|---|
| platform | 8.4 m wide |
| columns | 0.72 m square, two every 6 m, 4.7 m apart |
| long beams over them | 3.55 m over the floor |
| white strips in the floor | 0.15 m wide, they cross every 6 m |
| marble behind the track | up to 2.95 m; the chain on it has links of 2 m |
| halls | 5.5 m over the platform |

## Guessed

- How deep it lies: 10 m.
- Where exactly the strips in the floor bend.
- That both halls look alike.
- Where the seats, the screens and the names stand.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
