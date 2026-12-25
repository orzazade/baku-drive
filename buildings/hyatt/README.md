# Hyatt block on Bakikhanov street

Three plastered houses in one line between İzmir street and a garden with a pool: the hotel in the south (A), a long house (B) and a shorter one (C, the "third tower") joined to B by a narrow house. They are one ensemble with one low part between them, so they are one file.
Built as in the photographs taken after the hotel was renamed in 2016. The newest ones carry no date, so the year is somewhere between 2016 and now. The hotel's name is left out: a clock sits on the little tower, where one was before the name came.

| File | What it does |
| --- | --- |
| `build.py` | makes `HyattRegency.glb` and `HyattRegencyHit.glb`; names of parts as words make only those (`a b c link annex join`) |
| `shape.py` | the solved numbers |
| `house.py` | the three houses, terrace, entrance roof, low wing at the pool, hull |
| `textures.py` | makes `textures/`: rooms behind the panes |
| `view.py` | pictures from the photographers' spots and from the street |
| `check.py` | the numbers for `kit/check.py` |

Place and turn stay as in `first-outlines.json` (`at` -1551.9, 2015.0, 48.4, turn 77.3). The front looks to -y, to İzmir street in the west; the garden and the pool lie on +y.

## Sizes

Five photographs were solved together (garden, from above, entrance, pool, yard), with the map as a second witness. Zero is the paving under the entrance roof.

**What was wrong in the first model.** One house of 172 m, 28 m high, with a tower of 40 m, standing 2 to 3 m too close to the street. Right is:

| | metres |
| --- | --- |
| A | x 30.2 to 82.6, y -8.1 to 13.95, nine storeys, edge of the roof 32.2, little tower 38.45 |
| B | x -38.4 to 19.0, y -8.4 to 14.8, seven storeys, edge of the roof 28.75 |
| C | x -86.6 to -50.7, y -8.7 to 14.8, 28.75 |
| between C and B | a narrow house, set back 6 m from the street, 27.6 |
| between B and A | one storey, 4.6; above it 11 m of open sky |
| Terrace of A | to y 19.5, floor at .15, with four round balconies to 20.85 |
| Low wing at the pool | x -41.0 to 19.8, to y 18.35, eave 4.5 |
| Entrance roof | half a square on its corner: 20.3 m along the wall, tip at y -17.9, 3.55 free, top 4.56 |

The map has the ends of the line 1 to 2 m away from these numbers. The photographs were followed.

## Colour

Mean colour in linear light, red green blue.

| | photograph | model |
| --- | --- | --- |
| A, fields | .90 .77 .57 in full sun; .46 .42 .36 in the shade | .600 .490 .315 |
| A, bands and corners | .92 .80 .71 in full sun; .48 .46 .42 in the shade | .625 .535 .420 |
| A, frames | .31 .19 .09 in the shade | .420 .285 .125 |
| B and C, walls and pale field | .41 .29 .20; .43 .33 .16 | .595 .455 .245; .625 .515 .385 |
| Panes by day | .06 to .11 dark; grey nets up to .25 | nets .22 .25 .24, bare panes .01 to .02 and the sky in them |

The garden photograph is an HDR picture with too much yellow; its colours were not used.

## What stands and lies within 60 m

For the map, in metres of the model.

- **Replace** OSM way 148789253 (the whole line) and 148789252 (A). **Leave** 1102709212 (house at the pool, four storeys, x -88 to -57, y 23 to 51) and 282644276 (low wings with tile edges round garden and court, x -54 to 84, y 40 to 74; its corner at the pool is at x 18.7, y 37.5).
- **Street side:** a drive runs along the front between y -10 and -16 (ways 1415122607 to 1415122609 and 1102708668) and passes the tip of the entrance roof. Red-brown block paving, 23 m wide in front of the entrance; grey slabs under the roof. İzmir street lies at y -30 and -40, two carriageways, asphalt.
- **Free room:** the area under the entrance roof is grey paving for bags and guests; four steel posts stop cars. Keep x 55 to 85, y -30 to -17 free of trees.
- **Planting on the street:** a raised lawn with a red kerb south-west of the entrance (about x 82, y -20), clipped cones of cypress 3 to 4 m high, two old pines and an olive tree, green iron lamps with one hanging lantern at (79, -16) and (82, -18). A row of trees along y -36.
- **Garden behind A (one storey lower):** lawn from the wall to y 40, x 20 to 84. A gazebo with a grey shingle roof at (71, 28), a curved pergola from (52, 19) to (55, 34), four green umbrellas round (49, 28), a light path at y 25. Trees: a big pine at (36, 26), a plane at (34, 34), one at (64, 36), a palm at (65, 22), roses round the gazebo, clipped balls along the terrace. South of A tall trees along x 87 to 100, up to the third storey.
- **Pool court behind B:** pale stone slabs with bands of dark grey, about 5 m apart. The pool: x -36 to -3, y 29.5 to 44, blue tiles, steps in its middle on the garden side of the court. White umbrellas and dark loungers.
- **Pines** stand between B and A in the garden, up to the fifth storey.

Ground round the walls:

| x, y | height | |
| --- | --- | --- |
| 68, -10 entrance | 0 | measured (this is zero) |
| 78, -16 drive | -.05 to 0 | measured |
| 84, -8 south-west corner of A | 0 | measured |
| 56, 19 foot of the terrace | -3.9 | measured |
| 82, 19 | -3.9 | measured |
| 0, 19 pool court | 0 | measured |
| -38, 19 pool court | 0 | measured |
| 25, -8 between A and B | 0 | guessed |
| -10, -9 entrance of B | 0 | guessed |
| -68, -9 entrance of C | 0 | guessed |
| -88, 3 north end | 0 | guessed |

Between the court (0) and the garden (-3.9) lies a wall or a bank at about x 20. All walls go 3 m deeper, so the land may differ by that much.

## What still differs

- **No photograph** shows the street fronts of B and C, or the north end of C. They are built like their garden sides, with a ruled ground floor as on A and a small porch each. The roofs are seen only at a flat angle; air machines and lift houses on B and C are guessed.
- The scoops in the middle of the street front of A: one of them has an opening near the top in the photograph; here all are closed.
- On the low wing the text plates, the bar's shutters and cables are left out.
- The panes of the great window mirror a bright sky in the photographs; here they are darker, on purpose.
- The luggage carts and the street sign at the entrance are left out.

## Numbers

610,605 triangles, 7 materials, 31.8 MB. Hull: 468 triangles, 40 KB. A build takes about 30 s on the processor, the check 15 s.
Two builds on a Linux laptop gave the same file (sha256 a6e73c70e9d7...; hull 3cd0bd255021...). `check.py` ends with 0 on it.
On a model without the narrow house and the low connecting part (`build.py -- a b c annex`) it ends with 1 and names both.
