# 28 May, from inside

Own pieces in May28.glb, the shared ones (tracks, tunnels, edges, gates, benches, signs) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-28may/build.py -- out=<dir>/May28.glb
    python3 metro-28may/may28_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-28may/check.py -- <dir>/Metro.glb,<dir>/May28.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/May28.glb out.jpg eye=43.4,0,1.2 to=60,0,1.2 wide=94 white=4600 glow=14 bright=.6 station=metro-28may/station.json table=metro/pieces.json,metro-28may/pieces.json

The platforms lie from x = 0 to 102. Escalators go up towards -x; at +x ten steps lead up to the way to Cəfər Cabbarlı.

| File | What it makes |
|---|---|
| may28.py | hall, platforms, low hall, steps and passage to Cəfər Cabbarlı |
| may28_top.py | hall on the station square, the four escalators, signs, screens, map on the wall |
| may28_print.py | the marble and the printed sheet |
| may28_station.py | station.json |

## Doors

`street` and `street 2` (both on the station square), `escalators top`, `escalators foot`, `platform`, `cabbarli`. The last one is the open end of a passage 2.9 m wide, 1.95 m above the platform, at x = 110.4, y = 5.65; the corridor of Cəfər Cabbarlı joins there. Until then one looks out of it into nothing.

## Escalators

Four lanes, 1.55 m apart, in the shared tunnel. They are made by metro/escalator.py with other numbers (`EscalatorFoot4`, `EscalatorMiddle4`). Upstairs they come out of a pit in the floor: `EscalatorOpen4` twice and `EscalatorHead4` have no vault, the pit belongs to `May28Top`.

## Sizes, and how they were read

The two doors at the end wall (2.05 m) give the metres of the picture of the steps; the lines of the floor carry them to the two pictures of the hall. The round stones in the floor give the lens (557 pixels to the radian on a picture 1200 wide), and so the lengths along the hall.

| What | Size | Read from |
|---|---|---|
| hall, wide at the foot / high | 6.7 / 4.3 m to the strip of light | picture 12, 1 and 5 |
| vault | round, radius 3.64 m, its middle 1.125 m over the floor | outline of the end wall, five points |
| wall | leans in by 30 cm at the top, edge at 2.65 m | pictures 1 and 12 |
| one bay | 8.1 m: pillar 5.0, passage 3.1 | feet of the pillars in pictures 1 (8.0) and 5 (7.3) |
| passages, per side | 8 | five ahead in picture 1, three in picture 5, taken as one place |
| net in floor and ceiling | cells of 1.35 m; strip 2.6 m wide | picture 1, floor 1.35, ceiling 1.33 |
| opening to the escalators | 5.0 by 3.3 m | picture 5 |
| low hall | 8.7 m long | picture 5 |
| steps at the end | 10, of 15 cm | counted; height of a step is a guess |
| platform | 102 m | page of the metro |
| rise | 38.7 m | 40 m is written for the second way in; fifteen pieces of 2.5 m come nearest |

Guesses: thickness of the pillars (2.7 m), width of the side platforms, all sizes of the hall upstairs (36.8 by 27.6 by 6.2 m, columns every 4.6 m), where its doors to the street are, the passage behind the opening to Cəfər Cabbarlı.

Upstairs follows picture 4: columns, striped arches, windows, ceiling, floor bands, two rows of gates at a right angle.

## Numbers

23 own pieces, 84,989 triangles, 9.9 MB, 9 materials, built in 24 s (sha256 56095cf2f3cfe33a…, the same with and without `keep=`). All kinds that stand in the station: 104,411 triangles; as laid 379,256 (limit 900,000). `MarbleGold` is a material of its own.

## What still differs from the photos

- The second way in (hall under a house, three escalators, 165 m of tunnel) is not built. Photos of its hall exist, its tunnel is on none.
- Upstairs there is no gallery and no curved wall on the right. The gates are the shared ones; the real ones are of steel with bars.
- The floor upstairs has weaker joints and more clouds than the real one.
- The veins of the marble are finer than the real ones, the slabs more alike.
- Cream stone behind the tracks (shared piece) where the real one is white-rose.
- The words on the yellow picture are ours.
