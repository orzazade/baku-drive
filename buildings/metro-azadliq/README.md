# Azadlıq prospekti, from inside

Own pieces in Azadliq.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-azadliq/build.py -- out=<dir>/Azadliq.glb
    python3 metro-azadliq/azadliq_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-azadliq/check.py -- <dir>/Metro.glb,<dir>/Azadliq.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Azadliq.glb out.jpg eye=34,2.5,1.65 to=55,-1,3 wide=84 white=4600 station=metro-azadliq/station.json table=metro/pieces.json,metro-azadliq/pieces.json

The platform lies from x = 0 to 102 under one vault that also spans both tracks. At x = 102 three escalators go up, at x = 0 broad stairs. The names of that end have a 2.

## Sizes, and how they were read

From the metro's own pictures: people and the steps (15 cm) give the scale. There are no benches: none is on a photo.

| What | Size |
|---|---|
| platform | 12 m wide |
| vault | 18.7 m wide, begins at 2.4 m, 7.4 m high in the middle |
| lamps | six, one every 17 m, 5.4 m across, their ball hangs 4.6 m over the floor |
| figures in the floor | one every 17 m; circle 2.9 m, stars 2.6 m, bands of 0.10 to 0.17 m |
| hall upstairs | round sun of 7.5 m in the floor, hanging squares of 0.84 m |

## Works of art

The hall upstairs has reliefs of old Baku. Here a plate of green bronze shows houses, domes and battlements drawn by chance in the code. It copies no work and shows no real place.

## Guessed

- Which end has the three escalators. One source says that the station has three.
- How deep it lies: 14 m (ruwiki); the halls are 9.5 m over the platform.
- That the hall at the other end looks like the one on the photo.
- How the figures in the floor follow each other. The photos show one and a half of them.
- The posters, the places of the stands with screens.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
