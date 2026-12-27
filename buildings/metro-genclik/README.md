# Gənclik, from inside

Own pieces in Genclik.glb, the shared ones (tracks, tunnels, edges, gates, signs) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-genclik/build.py -- out=<dir>/Genclik.glb
    python3 metro-genclik/genclik_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-genclik/check.py -- <dir>/Metro.glb,<dir>/Genclik.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Genclik.glb out.jpg eye=7.9,0,1.26 to=20,0,1.26 wide=94 white=4400 glow=12 bright=1.15 station=metro-genclik/station.json table=metro/pieces.json,metro-genclik/pieces.json

The platform lies from x = 0 to 102. Stairs and a hall with turnstiles stand at both ends, because the map has exits at both; the photos show one hall, so the second is the same one turned round.

| File | What it makes |
|---|---|
| genclik.py | platform hall, columns, wall behind the track with the name, seat |
| genclik_top.py | stairs, hall with the turnstiles and its stone pictures, passage, signs |
| genclik_print.py | the two stones and the printed sheet |
| genclik_station.py | station.json |
| ../metro/shallow.py | stairs, hall, end walls and granite that the stations close under the street share |

## Doors

At x = 102: `street`, `escalators top`, `escalators foot`, `platform`; at x = 0 the same with ` 2`. There are no escalators: the two names in the middle are the top and the foot of the stairs. `street` lies in the long side of the hall, the passages of underpass/ join there. Until then one looks out of it into nothing.

`GenclikPassage` is in the file but not in station.json: six metres of the passage as it looks at this station, 5 m wide, to be put in the place of a passage of underpass/.

## Sizes, and how they were read

Pictures 1 and 8 were set against each other: the columns, the edge of the platform and the plates under the name (40 cm) give the metres, the rows of columns the lens.

| What | Size | Read from |
|---|---|---|
| columns | eight-sided, 64 cm across | pictures 1, 8 |
| rows / from column to column | 3.9 m apart / 5.8 m (5.5 to 5.8) | picture 1 |
| capital | begins at 2.66 m, plate at 3.4 m, 1.4 m wide | pictures 1, 8 |
| ceiling | 5.3 m, funnel 2.8 m wide at the top | picture 1 |
| platform, wall behind the track | 8.4 m wide, wall 7.55 m from the middle | pictures 1, 8 |
| stone of the wall / cornice | up to 3.13 / 3.36 m | picture 8 |
| floor bands | at 1.44, 2.03, 2.72, 2.88 m; 47 cm across at each column | picture 1 |
| hall upstairs | pillars 60 cm, rows 6.5 m apart, every 3.5 m, hall 17 m wide | picture 2 |

Guesses: 16 columns in a row; platform 102 m (the page of the metro says 100; our edge comes in six metres); the hall upstairs lies 5.44 m over the platform (34 steps, as metro-list guesses); its length of 22 m, height of 2.9 m, the place and width of its door to the passages; the second hall; a row of hidden lamps behind the cornice, which the bright vault over the tracks asks for.

## Numbers

16 own pieces, 22,854 triangles, 7.1 MB, 10 materials, built in 18 s (sha256 093fb062bbf4706c…). All kinds that stand in the station: 34,828 triangles; as laid 419,368 (limit 900,000). `MarbleRose` and `MarbleGrey` are materials of its own; its granite is the one of shallow.py.

check.py names one thing it lets pass: the thin dark strips over the joints of the shared Tunnel look outward in Metro.glb, so one does not see them.

## What still differs from the photos

- The gates are the shared white ones; the real ones are of steel.
- No pipes and cables under the ceiling upstairs.
- The figures upstairs are ours and simpler; the stone behind them has fewer rusty bands.
- The swirls in the wall stone are weaker, the grey of the columns has fewer veins.
- The seats have the right place but a plain shape.
- No advertisement over the stairs; posters are ours.
