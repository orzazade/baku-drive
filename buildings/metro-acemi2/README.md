# Memar Əcəmi-2, from inside

Own pieces in Acemi2.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-acemi2/build.py -- out=<dir>/Acemi2.glb
    python3 metro-acemi2/acemi2_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-acemi2/check.py -- <dir>/Metro.glb,<dir>/Acemi2.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Acemi2.glb out.jpg eye=66,2,1.65 to=90,-.5,2.9 wide=84 white=4600 station=metro-acemi2/station.json table=metro/pieces.json,metro-acemi2/pieces.json

The platform lies from x = 0 to 144. Over it lies a middle floor, 5.9 m up, with three holes in it. Two ways (two escalators and stairs each) go up through the outer holes. At both ends of the middle floor three escalators go up to a landing and three more to the hall. The names of the end at x = 0 have a 2.

Doors in `station.json`: `escalators foot` and `escalators top` belong to the last flight before the hall, `run foot 1` to `run top 4` to the others.

## Sizes, and how they were read

From the pictures of the opening. People, steps (15 cm) and rails (1.05 m) give the scale.

| What | Size |
|---|---|
| platform | 12 m wide, 144 m long; a line of light 0.45 m from its edge |
| ceiling | 5.0 m over the platform, 4.4 m over the tracks, lines of light every 1.5 m |
| middle floor | 18.7 m wide, ceiling at 3.4 m, roof windows 6.4 m wide and 7.4 m up |
| holes | 6 m wide; the one in the middle is 21 m long |
| rails | 1.05 m high, posts every 1.5 m, four waved bars |

## Guessed

- How the flights lie. The photos show stairs and escalators that cross a high open space on several levels, not their place. The real station has 17 escalators, this one 16.
- How deep it lies: 31.3 m; metro-list says why. Because of it the long flights go on beyond the ends of the platform; the halls stand where metro-list has them, to 3 m.
- The roof windows. In the real station daylight comes in there. Here lamps do it.
- The wave on the wall is drawn by the code after the look of the real one.
- The posters, the benches' places, the screens.

The way to the green line (`metro-acemi`) is not built: in the game the two stations do not meet.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
