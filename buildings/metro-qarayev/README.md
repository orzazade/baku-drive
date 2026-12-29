# Qara Qarayev, from inside

Own pieces in Qarayev.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-qarayev/build.py -- out=<dir>/Qarayev.glb
    python3 metro-qarayev/qarayev_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-qarayev/check.py -- <dir>/Metro.glb,<dir>/Qarayev.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Qarayev.glb out.jpg eye=27,.3,1.65 to=60,0,2.6 wide=84 white=4600 station=metro-qarayev/station.json table=metro/pieces.json,metro-qarayev/pieces.json

The platform lies from x = 0 to 102, sixteen bays of 6 m between two end pieces of 3 m. At both ends broad stairs go up to a hall. The names of the end at x = 0 have a 2.

## Sizes, and how they were read

From the metro's own pictures: the seats, the wall plates and the turnstiles give the scale.

| What | Size |
|---|---|
| platform | 8.4 m wide |
| columns | 0.76 m across, 20 golden tubes and four steel strips each, two every 6 m, 4.4 m apart |
| white slab over the middle | 3.9 m high, 5.9 m wide |
| bright band | 2.1 m wide, its net has fields of 0.75 by 0.7 m |
| marble behind the track | up to 2.7 m |
| halls | 5.5 m over the platform |

## Guessed

- How deep it lies: 10 m.
- The net of brass: the picture shows rings, spokes and small bars; how many there are in a field is simplified.
- That both halls look alike, and where the two treble clefs lie. The wavy lines in the floor at the sides of the hall are left out.
- The panel with notes over the stairs is a work of art on no picture we have: left out.
- Where the seats, the screens and the names stand.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
