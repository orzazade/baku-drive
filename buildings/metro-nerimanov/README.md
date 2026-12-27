# Nəriman Nərimanov, from inside

Own pieces in Nerimanov.glb, the shared ones (tracks, tunnels, edges, gates, signs) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-nerimanov/build.py -- out=<dir>/Nerimanov.glb
    python3 metro-nerimanov/nerimanov_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-nerimanov/check.py -- <dir>/Metro.glb,<dir>/Nerimanov.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Nerimanov.glb out.jpg eye=7.1,-.14,1.88 to=20,.2,4.2 wide=94 white=4400 glow=12 bright=1.15 station=metro-nerimanov/station.json table=metro/pieces.json,metro-nerimanov/pieces.json

The platform lies from x = 0 to 102. Stairs and a hall with turnstiles stand at both ends, because the map has them at both. The track at y = -5.65 goes towards Həzi Aslanov, the one at +5.65 towards İçərişəhər.

| File | What it makes |
|---|---|
| nerimanov.py | platform hall, columns, shells, wall behind the track with the name, seat |
| nerimanov_top.py | stairs with the mosaic, hall with the turnstiles, passage, signs |
| nerimanov_print.py | two marbles, the glaze, the printed sheet with the mosaic |
| nerimanov_station.py | station.json |
| ../metro/shallow.py | stairs, hall, end walls and granite that the stations close under the street share |

## Doors

At x = 102: `street`, `escalators top`, `escalators foot`, `platform`; at x = 0 the same with ` 2`. There are no escalators: the two names in the middle are the top and the foot of the stairs. `street` lies in the long side of the hall, the passages of underpass/ join there. Until then one looks out of it into nothing.

`NerimanovPassage` is in the file but not in station.json: six metres of the passage as it looks at this station, 5 m wide, to be put in the place of a passage of underpass/.

## Sizes, and how they were read

Picture 1 with the lens found for Gənclik (94 degrees wide). It gives everything as a share of the height of the eye. The platform was set to 8.4 m, as at Gənclik; then the eye is at 1.88 m and the rest follows. If the platform is wider, all of it grows with it.

| What | Size | Read from |
|---|---|---|
| columns | 55 cm across at the foot, 67 cm at the neck, neck at 4.15 m, joint at 2.15 m | picture 1 |
| capital | three rows of petals, dark plate 2.45 m wide | picture 1 |
| rows / from column to column | 3.9 m apart / 5.5 m, built 5.6 | picture 1 |
| ceiling | 5.3 m, flat to 3.84 m from the middle, ribbed strip half a metre wide | picture 1 |
| lamps | 24 cm with their ring, 1.0 m apart across, 0.93 along | picture 1 |
| shells | two to a bay | pictures 1, 5 |
| wall behind the track | white from 10 cm below the platform to 3.05 m, cornice to 3.3 m | pictures 1, 5 |
| letters | 25 cm high, 51 cm from one to the next | picture 5 |
| white lines | cross between each pair of columns, swing out to 3.2 m | picture 1 |
| stairs | three flights, two landings | picture 10 |

Guesses: the whole hall upstairs (no free photo shows it; the one of Gənclik in the stones of this passage); a second hall like the first; 17 columns in a row; twenty staves and petals to a column (about nine are seen at once); platform 102 m (the page of the metro says 100; our edge comes in six metres); 34 steps of 16 cm, split 11, 12, 11; the slope of the ceiling over the stairs; where the lamps behind the ribbed strip hang.

## Numbers

16 own pieces, 22,139 triangles, 6.9 MB, 10 materials, built in 17 s (sha256 ebee56383442f90e…). All kinds that stand in the station: 35,281 triangles; as laid 436,593 (limit 900,000). `MarbleWhite`, `MarbleFire` and `Glaze` are materials of its own; its granite is the one of shallow.py.

check.py names one thing it lets pass: the thin dark strips over the joints of the shared Tunnel look outward in Metro.glb, so one does not see them.

## What still differs from the photos

- The mosaic is ours: no portrait, no writing.
- The columns are yellow all over; some of the real ones look greener.
- Two glass doors in place of the real five, no kiosk beside them, no dirt grating in the passage.
- The orange in the stair marble comes in smaller patches, the ceiling over the stairs is higher.
- Rails, gates, track and platform edge are the shared ones.
- Exit 3 has been closed since 20 July 2026; nothing here shows that.
