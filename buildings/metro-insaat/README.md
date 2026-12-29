# İnşaatçılar, from inside

Own pieces in Insaat.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-insaat/build.py -- out=<dir>/Insaat.glb
    python3 metro-insaat/insaat_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-insaat/check.py -- <dir>/Metro.glb,<dir>/Insaat.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Insaat.glb out.jpg eye=30,0,1.65 to=55,0,1.7 wide=84 white=4600 station=metro-insaat/station.json table=metro/pieces.json,metro-insaat/pieces.json

The platform lies from x = 0 to 102, between two rows of columns. Stairs and two escalators go up at both ends, with a wall between them. The names of the end at x = 0 have a 2.

## Sizes, and how they were read

From the metro's own pictures. The eye stands about 1.4 m high in the long view.

| What | Size |
|---|---|
| columns | 0.54 m square at the foot, 0.86 m at the top, 3.6 m high, 6 m from one to the next, rows 4.7 m apart |
| recess in every bay | 4.7 by 2.9 m, corners of 0.8 m, 0.8 m deep |
| ball of wire | 0.72 m across, hangs 1.3 m under the recess |
| white crosses in the floor | 4.7 m long, 4.7 m wide, strips 0.13 m |
| wall behind the track | brown base to 0.62 m, pale marble to 2.3 m, a grey band of 0.28 m, white over it; a pier every 6 m |

## Where it lies

The place in metro-list was checked on 28 Dec 2026 before this was built. The four entrances stand in pairs on both sides of Abbas Mirzə Şərifzadə street, 265 m apart, and the platform lies under the street between them. The line drawn in OpenStreetMap runs 74 m farther west under houses. Its points lie 200 to 290 m apart there, so it is only rough. The place in the list stays.

## Guessed

- How deep it lies: 16 m; metro-list says why it was moved. The halls are 11.5 m over the platform.
- That both halls look like the one on the photo.
- The passages with pointed niches lie beyond the street door and are not built.
- The posters, the seats' places, the screens.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
