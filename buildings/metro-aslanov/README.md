# Həzi Aslanov, from inside

Own pieces in Aslan.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-aslanov/build.py -- out=<dir>/Aslan.glb
    python3 metro-aslanov/aslanov_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-aslanov/check.py -- <dir>/Metro.glb,<dir>/Aslan.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Aslan.glb out.jpg eye=27,.3,1.65 to=60,0,2.8 wide=84 white=4600 station=metro-aslanov/station.json table=metro/pieces.json,metro-aslanov/pieces.json

| What | Size |
|---|---|
| platform | 8.4 m wide, 114 m long |
| columns | 0.80 m square, two every 6 m, 4.7 m apart |
| long beams over them | 3.62 m over the floor |
| net of steel rods | lower knots at 3.66 m, upper ones at 4.12 m, one lamp in every lower knot |
| marble behind the track | up to 3.40 m, two grey bands at the top |
| halls | 7.5 m over the platform |

Every third bay has a plain white ceiling with beams instead of the net.

## Guessed

- How deep it lies: 12 m.
- The halls: no photo shows them. They are made of the stones of the platform.
- How often the net is broken by a plain bay.
- Which end has three escalators and which has two and stairs.
- Where the seats, the screens and the names stand.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
