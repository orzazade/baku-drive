# 8 Noyabr, from inside

Own pieces in Noyabr.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-noyabr/build.py -- out=<dir>/Noyabr.glb
    python3 metro-noyabr/noyabr_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-noyabr/check.py -- <dir>/Metro.glb,<dir>/Noyabr.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Noyabr.glb out.jpg eye=70,4.6,1.65 to=110,3.5,1.9 wide=84 white=4600 station=metro-noyabr/station.json table=metro/pieces.json,metro-noyabr/pieces.json

The platform lies from x = 0 to 144. At each end one way (two escalators and stairs) goes up through the ceiling to an upper floor, from there three escalators lead to a hall. The names of the end at x = 0 have a 2.

## Sizes, and how they were read

From the pictures: people, the wall plates (1.2 by 0.9 m) and the steps give the scale.

| What | Size |
|---|---|
| platform | 12 m wide |
| dark slats | 3.75 m over the floor, 11.2 m wide, one every 12 cm |
| round lamps | 0.9 to 1.25 m across, thrown about at random |
| white ceiling over the tracks | 3.95 m |
| field of dark marble | 12 m long, floor to ceiling, two on each side |
| upper floor | 5.75 m over the platform, 17 m wide, 4.3 m high |
| hole in it | 6.4 m wide, glass rails |
| halls | 11.5 m over the platform |

## Guessed

- That the way up has two parts of the same height, and where the turnstiles stand: the pictures show them on both floors, here they are in the hall.
- How deep it lies: 16 m.
- How many ways up there are (one at each end; the pictures show more than one beside each other).
- Which triangles lie where in the floor; where each lamp hangs.
- The recess in the track wall at the dark marble is left out, so is the painted walkway beside the track.
- The map of the lines has no names on it, it is too small to read from the platform.
- The pictures in the frames are made up: mountains in mist. The real ones and the flags are left out.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
