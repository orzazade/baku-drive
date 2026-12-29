# 20 Yanvar, from inside

Own pieces in Yanvar.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-yanvar/build.py -- out=<dir>/Yanvar.glb
    python3 metro-yanvar/yanvar_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-yanvar/check.py -- <dir>/Metro.glb,<dir>/Yanvar.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Yanvar.glb out.jpg eye=26,0,1.65 to=50,0,1.75 wide=84 white=4600 station=metro-yanvar/station.json table=metro/pieces.json,metro-yanvar/pieces.json

The platform lies from x = 0 to 102, between two rows of 22 columns. At x = 102 two escalators and stairs go up to a hall, at x = 0 stairs only. The names of that end have a 2.

## Sizes, and how they were read

From the metro's own pictures: the eye stands about 1.3 m high in the long view. Two pictures do not agree well, so take them as good to about 10 cm.

| What | Size |
|---|---|
| columns | eight sides, 0.78 m across at the foot, 0.64 m at the top, 4.5 m from one to the next, rows 4.6 m apart |
| white plate over the columns | 5.9 m wide, 4.1 m high, its middle 0.24 m deeper |
| lamps | two rows 1.56 m apart, one every 0.75 m |
| beams at the sides | every 1.5 m, lower edge at 4.5 m |
| wall behind the track | long marble bricks up to 3.3 m, a line of light over it |

## Works of art

The station is a memorial to the dead of 20 January 1990. In the real one words in green and red hang in the ceiling and a mosaic over the stairs. Here a plain star stands in the fields of the ceiling, and quiet arcs stand over the stairs. No words, no names and no picture is copied. The dark plates in the hall upstairs are empty on purpose.

## Guessed

- Which end has the escalators, how many there are (two), and that stairs run beside them.
- The halls upstairs. No photo shows them. They have the stones of the station.
- How deep it lies, 12 m: see metro-list. The hall is 7.5 m over the platform.
- The posters, the seats' places, the screens.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
