# Dərnəgül, from inside

Own pieces in Dernegul.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-dernegul/build.py -- out=<dir>/Dernegul.glb
    python3 metro-dernegul/dernegul_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-dernegul/check.py -- <dir>/Metro.glb,<dir>/Dernegul.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Dernegul.glb out.jpg eye=30,2.5,1.65 to=48,-1,2.4 wide=84 white=4600 station=metro-dernegul/station.json table=metro/pieces.json,metro-dernegul/pieces.json

The platform lies from x = 0 to 102 under one vault that also spans both tracks. At x = 102 three escalators go up, at x = 0 broad stairs. The names of that end have a 2.

## Sizes, and how they were read

From the metro's own pictures: the benches (seat at 0.45 m), the steps and people give the scale.

| What | Size |
|---|---|
| platform | 12 m wide |
| vault | 18.7 m wide, begins at 2.5 m, 7.2 m high in the middle |
| shields | 3.7 m long, stand 0.14 m out of the vault, two beside each other |
| square lamps | 1.8 by 2.1 m, one every 8.5 m |
| garlands on the wall | hang from post to post, 8.5 m, 1.1 m deep |
| rosettes in the floor | 4.8 m across, one every 17 m, a bench on each |
| bench | 2.4 m long, sides of cast iron 1.6 m high |

## Guessed

- Which end has the three escalators.
- How deep it lies: 14 m; the halls are 9.5 m over the platform.
- That the hall at the other end looks like the one on the photo.
- How the lines in the floor lead from one rosette to the next.
- The flags in the ticket windows on the photo are left out.
- The posters, the screens' pictures.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
