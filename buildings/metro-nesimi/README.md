# Nəsimi, from inside

Own pieces in Nesimi.glb, the shared ones (tracks, tunnels, escalators, clocks, posters) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-nesimi/build.py -- out=<dir>/Nesimi.glb
    python3 metro-nesimi/nesimi_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-nesimi/check.py -- <dir>/Metro.glb,<dir>/Nesimi.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Nesimi.glb out.jpg eye=29,0,1.65 to=55,0,1.7 wide=84 white=4600 station=metro-nesimi/station.json table=metro/pieces.json,metro-nesimi/pieces.json

The platform lies from x = 0 to 102, 15 m wide, with two rows of columns. At x = 102 two escalators and stairs go up, at x = 0 broad stairs. The names of that end have a 2.

## Sizes, and how they were read

The width of the platform (15 m) is written down (azwiki). The rest comes from the metro's own pictures: the columns are as far apart as eight times their width.

| What | Size |
|---|---|
| columns | 0.88 m across, 6 m from one to the next, rows 7.2 m apart; marble to 2.1 m, steel over it, a folded capital from 3.7 m |
| ceiling | 4.4 m over the columns, 4.9 m in the middle |
| star in the ceiling | 4.7 m from point to point, its lit flower 2 m |
| lines in the floor | eight in every bay, each passes 1.55 m from the middle of the star; 0.17 m wide |
| wall behind the track | five violet strips of 0.14 m, 0.6 m apart |

## Guessed

- Which end has the escalators, that there are two, and that stairs run beside them. One source says: one end escalators, the other marble stairs.
- The hall upstairs. No photo shows it. It has the stones of the station.
- How deep it lies: 15 m (ruwiki); the halls are 10.5 m over the platform.
- The exact net of lines in the floor. The real one is close to it, but not the same everywhere.
- The posters, the seats' places, the screens.

`tracks`, `waiting` and `benches`: see metro/README.md. The middle of the platform lies where metro-list has it.
