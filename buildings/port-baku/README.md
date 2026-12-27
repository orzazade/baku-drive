# Port Baku: two glass towers, the round mall with flats on it, the shops between

Stands on Neftchilar Avenue, right opposite the Crescent City tower and mall. Made from code, three files that touch each other and are built and checked together:

| File | What is in it |
| --- | --- |
| `PortBakuTower1.glb` | the glass office tower of 2011 beside the mall |
| `PortBakuTower2.glb` | the taller glass office tower of 2022 at the east end |
| `PortBakuMall.glb` | the round mall with its roof garden, the three houses of flats on it, the low shops between the towers, the beige office house behind them |

`shape.py` holds all plans and heights as numbers, `towers.py` the two towers, `mall.py` the round mall and the garden, `flats.py` the flats, `shops.py` the shops and the
office house, `base.py` small parts they share, `textures.py` the pictures, `view.py` the eyes for the test pictures, `check.py` the proof, `lines.json` the outer lines it holds.
Shared code is in `../kit`. Sources and licences: `SOURCES.md`.

| | Triangles | Materials | Size | Hull | Build |
| --- | --- | --- | --- | --- | --- |
| `PortBakuTower1` | 141,387 | 6 | 9.8 MB | 84 triangles | 9 s, 0.5 GB |
| `PortBakuTower2` | 183,222 | 8 | 13.7 MB | 328 triangles | 10 s, 0.5 GB |
| `PortBakuMall` | 749,704 | 10 | 58.3 MB | 788 triangles | 57 s, 1.2 GB |

Measured on a Linux laptop with five threads. Two builds one after the other give the same files.

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/port-baku/PortBakuMall.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/port-baku/PortBakuMall.glb hit=/tmp/port-baku/PortBakuMallHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/port-baku/PortBakuMall.glb /tmp/pictures street door corner side above sky=<some .hdr>
```

The file name behind `out=` says which of the three is made. `gpu=OPTIX` takes the corner shade from the graphics card and `quick` leaves it out, both for trials.
Zero, place and turn are those of `first-outlines.json` for each file. Everything that touches the ground goes on 3.2 m below zero.

## Round 2 (27 December 2026)

**The model takes more room.** Tower 2 now has its low glass hall. It reaches 23 m further west than the model of round 1 (x -54.5 in the axes of the file, the first model of all had its paving
there to -51.3) and stays 4 m clear of the middle of the service road. The two loose columns, the steps and the canopy before the front are gone, so nothing stands there any more. Place, turn, zero and the
height over the street did not change. All other outlines are within 5 cm of round 1.

Laid beside a photograph of 2023 taken from the park (`p2023` in `view.py`) and the street photograph of 2024 (`p2024`), these were the five largest differences, all worked off:

1. **The hall at the foot of tower 2 was missing.** 50 m of tall glass, lit gold inside, under a light roof like a wing: 9 m high in the west, 13.6 m at the tower, bent round and down to the ground
   at the west end (`hall2()` in `towers.py`). It replaces the guessed glass canopy. Two light metal fins run up both sides of the narrow front, and the slanting top edge bows a little.
2. **Dead shops.** All shop windows are lit, with shelves, goods, large pictures and names. Along the avenue most bays have a framed picture, as at night in the photograph of the tower. The names and
   pictures are invented.
3. **Glass.** One pane in three of the towers was lighter or darker than its neighbours, now one in fifteen. The colour of the glass is nearly grey, the blue comes from the sky.
4. **Colour.** Canopy, columns, corner roof and office house are warmer.
5. **The edge of the roof garden.** The canopy ends in a thin lip, the columns at the corner are a third thinner, the light rods finer, and the trees that look over the rail have leaves.

Average colour, 0 to 255. The test sky is blue and the photograph of 2024 was taken under grey cloud, so the shaded stone looks bluer here than there; the stone itself was set by its own ratio of red to blue.

| | photograph | model |
| --- | --- | --- |
| glass of tower 2, from the park | 93 123 171 | 89 115 155 |
| stone of the flats, in the shade (2024) | 144 132 123, sky 224 224 228 | 85 90 101, sky 153 182 238 |
| roof at the corner (2024) | 100 90 84 | 70 71 76 |
| lit hall | 224 193 140 at dusk | 68 63 57 by day in the shade |

In the textures: canopy `CREAM` .62 .535 .43, corner roof `FASCIA` .60 .52 .42, office house .60 .50 .375 (linear), times the almost white pictures.

`ground.json` (written by `ground.py`) lays the paving, lawns, hedges and small trees round all three files. It is given in the metres of the city plan, turn 0, not in the axes of one file.

Still different: the hall ended about 7 m further west on the photograph than the road of the street map allows; the map won. The wall behind the hall and its north side are guessed. The hall glows by day only as
bright as a painted picture can.

## In what state it is built

March 2024, the newest photograph from close by: all houses finished, no scaffolding, no crane. The garden and the roofs are as in the air photograph of June 2019, tower 2 as in the
photograph of June 2023.

## What was wrong in the first models

| | First model | Built now |
| --- | --- | --- |
| `PortBakuMall` | one block, 135 m high, on the spot of the flats and the mall | round mall 15.9 m high, on it three houses of flats that climb in six steps to 120 m, 114 m and 108 m |
| Shops between the towers, office house | missing | part of `PortBakuMall`: shops 7.4 to 14 m, office house 57 m |
| `PortBakuTower1` | straight walls, 122 m | round north side upright, the other three sides bulge: 3.8 m out at 45 m, 3 m in at the top; 125 m |
| `PortBakuTower2` | straight walls, block and paving in one, 166 m | leaf-shaped plan, the front leans back 17 m, the top edge falls from 162 m at the front to 141.5 m in the north |

The outlines at the foot are those of the map. The old model of the mall had its box in another place, so its outer lines are not kept.

## Sizes

| | Published or on the map | Measured, and built |
| --- | --- | --- |
| Tower 1 | 120 m, 32 storeys | 122 to 130 m; 125 m to the edge, storeys of 4.2 m, panes 1.47 m wide |
| Tower 2 | 167 m, 36 storeys | 158 to 163 m; 162 m, storeys of 4.23 m |
| Flats | 135 m, 33 floors | 116 to 122 m above the pavement; floors of 3.2 m; 28, 26 and 24 floors of stone, 2 of glass, a glass house under the folded roof |
| Rim of the round canopy | | 15.4 to 15.9 m, 4.4 m out |
| Corner canopy of the shops | | 9.7 to 12.3 m, up to 8 m outside the map outline |
| Office house | 10 levels | 53 to 60 m; 57 m |

### How the sizes were found

- Tower heights: the camera of the photograph from the east (2023) was solved from the known houses of the skyline. The Crescent City tower (190.7 m) stands in the same picture and fits.
- Mall and lower flats: the camera of the street photograph (2024) was solved from the line of the canopy, the corner of tower 1, the end of the flats and the width of the avenue.
- Flats against tower 1: two photographs (from the bay and from the west-north-west) both give roofs at 0.95 of the height of tower 1.
- The air photograph of 2019 and the one from the bay are stretched upwards by about a tenth. They were used for plans, steps and counts, not for heights.

These sources do not agree better than 3 to 5 %. The numbers above lie in the middle.

## Decided here, because no photograph shows it

- **West end of the round mall** (left of the gold shop): shop fronts in the same manner, after the air photograph.
- **North sides**: plain stone with doors for goods.
- **Names and signs**: all invented. The sun sign in the hall is left out.
- **Backs of the shops**: gates for goods and some windows.

## What the map must change

Take away the map's own blocks for all six outlines named in `SOURCES.md`; they are in these files.

Within 60 m of the walls:

- **Avenue**: eight lanes, one way, about 29 m wide, asphalt; its middle runs 24 m south of the canopy at the entrance. Light stone kerb.
- **Before the round mall**: 8 to 12 m of light grey granite paving up to the canopy (under the canopy it is part of the model, 6 cm high). In the west a car park.
  A clipped hedge about 1 m high with bushes and small bare trees along the corner by the drum, tall curved steel lamps every 20 m.
- **Side street between mall and shops**: two lanes, 6 to 7 m, from the avenue to the back street. In its middle a green strip about 13 m wide at the avenue end with bushes; parked cars on both sides.
- **Before the shops**: a row of slanting parking bays along the whole front, between them short green strips with low hedges, then 3 m of paving. The bus stop stands at the avenue.
- **Before the corner canopy**: paving, a low hedge, steps down to the underpass between hall and corner.
- **Behind the shops, in the east**: a car park and a service lane (on the photograph of 2019 the building site of tower 2 is there).
- **Round tower 2**: 6 to 8 m of paving, then service lanes; lawn towards the avenue.
- **South of the avenue**: the park with lawns, ponds and trees.
- **Ground**: flat at the mall. Tower 2 stands 1.5 m higher than the mall and tower 1 0.4 m lower; the street falls gently between them.
- **Must not be there**: other houses inside the six outlines, trees under the canopies, anything on the 3 m before the entrance hall and the two forked columns.

## What differs from the photographs

- **Heights**: the steps and roofs of the flats agree with the street photograph within about 4 % of the picture, compared by eye side by side; the sources themselves do not agree better.
- **Air photograph of 2019**: its picture is stretched, so the houses look taller there than here.
- **Doors and shop windows**: number, width and height are read from the photograph in the south; along the two side streets they follow the same measure, not each single shop.
- **Drum with the light rods**: place and number of the rods are thrown with a fixed seed, only the look is the same. The screen inside is left out.
- **Garden**: ways, lawns, pool and pergola lie as in the air photograph, the single bushes do not.
- **Winter tree with lights** before the entrance, cars and people: not built.
- **Behind the glass** of the towers are painted rooms and lights, no real rooms.

## The proof

`check.py` holds its own heights and corners, read from the photographs and the map, not from `shape.py`. The outer lines in `lines.json` are measured on the finished model
and only guard it against later changes. It ends with 0 on all three files.

It must also fail on a wrong house. A copy of tower 1 with its top at 131 m and without the dark skin behind the glass gives:

```
FAIL footprint, top, 122 to 125 m: moved 5.5 cm (at most 5)
FAIL 62 open edges, 122.7 m, of 34,035 looked at
FAIL 156 of 119,929 looks at the house end on the back of a stone
FAIL 4 of 120,000 spots lie on two faces in one plane
FAIL highest point 131.14 m; from photographs 125
FAILED: 5 checks in 4 s          (exit 1)
```

The right one:

```
ok   0 open edges, 0.0 m, of 32,515 looked at
ok   0 of 119,392 looks at the house end on the back of a stone
ok   0 of 120,000 spots lie on two faces in one plane
ok   highest point 125.14 m; from photographs 125
ALL GOOD                         (exit 0)
```
