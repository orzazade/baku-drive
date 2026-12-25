# Baku State University

Three houses on Zahid Khalilov street: the main building of 1964 with its porch and stairs, the two blocks in the north that stand in an L (No. 1 of 1978 along the way, No. 2 of 1987 across it), and the block of 2008 in the south with its round hall.
Built as in the newest photographs: No. 2 as in January 2024, the end of No. 1 as in 2025; main building and southern block as in the newest pictures of the university's own site, which carry no date. Banners, flags, cameras, nets and the board with the stars at the gate are left out. The names on the porches are the names of the houses and stay.

| File | What it does |
| --- | --- |
| `build.py` | `out=<folder>/BakuStateUniversity.glb`, `BakuStateUniversity2.glb` or `BakuStateUniversity3.glb`: the name says which house; the hull is written beside it; names of parts as words make only those |
| `shape.py` | the solved numbers of all three |
| `main_house.py` | main building: `front porch stairs wings links hall` |
| `north_blocks.py` | No. 1 and No. 2: `no1 no2 porches` |
| `south_block.py` | block of 2008: `long_sides ends roof porch hall` |
| `textures.py` | makes `textures/`: dark rooms, blinds and curtains behind the panes. Stone and steps are those of `../city-hall/textures/` |
| `view.py` | pictures from the photographers' spots and from the street; names with 2 or 3 in front belong to the northern or southern houses |
| `check.py`, `lines.json` | the numbers for `kit/check.py`; the name of the .glb says which house |

New in the kit: `kit/blockhouse.py`, parts for big plain houses of sawn stone.

## Are these the right houses?

Yes. OpenStreetMap calls the ground "Bakı Dövlət Universiteti" (way 479865023) and the university's own photographs show the same houses with that name on them. Seen from the drone the main building, the southern block, the long house behind and the towers stand to each other as in the map; the Academy and the Central Library of Science are the neighbours in both.

## Place

| | at | turn | front |
| --- | --- | --- | --- |
| `BakuStateUniversity` | -2628.8, 340.2, 87.5 | -95.7 | -y, looks east to the promenade |
| `BakuStateUniversity2` | -2672.3, 512.9, **88.5** (guess was 90.1) | -5.8 | **the door of No. 2 is at +y, to the north**; No. 1 looks to +x and has its door on the yard side, -x |
| `BakuStateUniversity3` | -2590.6, 196.8, **90.5** (guess was 87.3) | -96.2 | -y, looks east |

Places and turns of the first guess are right. The heights are not: measured in photographs that show several houses, the zero of the northern blocks (court before the door of No. 2) lies 1.0 m over the forecourt of the main building (within .7) and the foot of the southern block 3.0 m over it (within .5). If the map gives the forecourt another height than 87.5, move all three together.

The map says 7 storeys for the big blocks. Photographs show nine rows of windows on No. 1 and No. 2 and ten on the southern block; the university says ten storeys for each.

## Sizes

Five photographs were solved with the outlines of the map. Mean error 2 pixels in pictures 700 to 1600 wide, that is about .2 m on the main building and .3 m on the blocks.

| Main building | metres |
| --- | --- |
| High front | x -34.1 to 34.6, fins in the plane y -35.52, back wall y -17.8, attic 23.3 |
| Bays | 13, middles 4.80 apart from x .26, fins .83 wide, windows 1.21 behind them |
| Ledge under the attic | 19.4 to 20.4, .70 out; slits in the attic 21.4 to 22.4 |
| Porch | front y -43.2, hollow by .59; x -9.7 to 10.7; ceiling 5.28, top 6.89; four pillars at y -39.7 |
| Stairs | 8 steps, lowest edge y -43.0, x -11.75 to 13.6, floor 1.10, doors 1.35 |
| Wings | x -91.1 to 89.1, eave 18.6, ridge 21.6, four rows of windows 3.55 apart |
| Links with red roofs | x -104 to -91 and 89 to 105.4, eave 15.6; open below up to 3.95 for people and cars |
| Hall behind | x -21.6 to 19, y -12.4 to 35.6, eave 18.2; stage house 20.9 |

| Northern blocks (zero is 1.0 higher) | |
| --- | --- |
| No. 1 | x 36.85 to 52.3, y -71.1 to 13.0, roof edge 36.55, rows 3.705 apart, highest window 34.65 |
| No. 2 | x -36.9 to 36.85, y -7.3 to 7.35, roof edge 37.5 |
| Porch of No. 2 | x 12.25 to 32.25, out to y 13.65, ceiling 4.3, top 5.9; floor 1.3, ten steps down to y 18.9 |

| Southern block (zero is 3.0 higher) | |
| --- | --- |
| Block | x -42.8 to 42.8, y -7.9 to 7.9, roof edge 37.9, ten rows, columns 2.74 apart |
| Porch | middle x 10.2, 17 wide, out to y -16.3; ceiling 6.35, top 8.15; steps to y -17.7 |
| Round hall | middle x .2, out to y 22, 7 high |

## Colour

Mean colour in linear light, red green blue.

| | photographs | model, colour of the stone itself |
| --- | --- | --- |
| Main building | .41 .39 .35 (cloud), .45 .44 .39 (fins, cloud), .65 .57 .42 (sun) | .48 .438 .358 |
| Its porch | .41 .35 .28 (cloud) | .50 .405 .305 |
| Red bricks of the porch | .37 .18 .15 | .25 .088 .062 |
| Steps | .10 .07 .08 (wet) | .105 .040 .038 |
| New stone in the north | .64 .60 .50 (sun), .40 .42 .42 (shade) | .60 .552 .455 |
| Southern block | .51 .40 .30 (sun) | .50 .418 .305 |
| Sheet metal roofs | .31 .34 .32 grey, .41 .11 .11 red | .25 .272 .27, .30 .062 .056 |

Rendered in our white afternoon sun a fin of the main building is .50 .48 .46, new stone .45 .43 .40. The photographs are yellower because of their evening light; the model stays paler on purpose.

## What the map needs within 60 m

In metres of the model named.

**Replace** OSM ways 219972007, 149637600, 149637604 (main), 149637602, 149637583 (north), 149637605, 373060087 (south).
**Leave** 149637586 (four storeys, touches the back of the right wing, main x 71 to 89, y -12 to 65) and 149637597 (touches the back of the left wing, x -92 to -74, y -13 to 64); 149637585 at x 35 to 53, y 54 to 99.

Main building:
- **Forecourt:** free paving x -50 to 50 from the wall to the promenade 299432674 (x -241 to 232, y -60 to -53). Grey concrete blocks with pinkish bands, colour about .25 .25 .25. Keep free x -13 to 15, y -60 to -43.
- **Beds:** clipped green along the front between the wall and a kerb at y -38.5, x -34 to -15 and 17 to 34, about 1.5 m high. The two sloping beds beside the stairs are in the model.
- **Things:** black lamps with two arms every 14.2 m from x -35 to 36 at y -53.8 (measured within 1 m); a big screen on a post near x -20, y -50.
- **Trees seen:** tall dark pines and cypresses before both wings (x -90 to -38 and 40 to 88, y -52 to -34), 8 to 15 m high; a thick wood of pines east of the promenade from y -62 on (299432705).
- **Yards:** service ways on both sides of the hall (1415342388, 1415342389) with trees (299437661, 299437663).
- Under both links the way through must stay open and paved.

Northern blocks:
- **Court before No. 2:** grey stone paving y 18.9 to 38, x -10 to 36, with a black oblong basin and one plane tree at about x 18, y 26, held by low walls of pale stone; beds with small cypresses and flowers x 30 to 52, y 14 to 36, falling to the north-east. Black lamps with one lantern.
- **Trees seen:** large planes at about x 25, y 26 and x 5, y 30; cypresses along the end of No. 1. East of No. 1 a strip of trees (299437666, x 53 to 77), then the promenade at x 80 to 84. Forest in the yard (299437659, x -41 to 28, y -82 to -14).
- Car park 375031954 at x -95 to -50. The gate to Bakhtiyar Vahabzade street stands at y 65; it is not part of the model.

Southern block:
- Red and grey paving before the porch, x -35 to 35, y -37 to -18; clipped hedges along the wall, y -11 to -8, outside x -1 to 21. Promenade at y -37 to -30.
- Behind it a garden with four lawns, red paths and slim cypresses (299432649, x -34 to 25, y 40 to 103), service way 373060077 at y 27 to 35; grass 373060091.

Ground round the walls, heights in the zero of each house:

| Main x, y | height | |
| --- | --- | --- |
| 1, -44 foot of the stairs | 0 | measured (zero) |
| -30, -38 and 30, -38 before the front | 0 | measured within .3 |
| -70, -32 left wing | 0 to 1 | estimated, trees hide the foot |
| 70, -31 right wing | 0 to .5 | estimated in the same way |
| -98, -22 under the left link | 2.5 | estimated between the two houses |
| 97, -21 under the right link | .8 | estimated |
| 22, 10 and -25, 10 yard | 0 | guessed |

| North x, y | height | |
| --- | --- | --- |
| 18, 20 foot of the steps of No. 2 | 0 | measured within .7 (zero) |
| 45, 14 end of No. 1 | -.3 | measured within .7 |
| 53, 13 corner | -1.5 | estimated from the eye of a photographer |
| 53, -30 east side | 0 | estimated |
| 53, -71 corner to the main building | .8 | guessed |
| 45, -72 south end | .8 | guessed |
| 28, -19 door of No. 1 in the yard | 0 to 1 | guessed; its steps reach down to 0 |
| -37, 0 west end | 0 | guessed |

| South x, y | height | |
| --- | --- | --- |
| 10, -18 foot of the steps | 0 | measured within .5 (zero) |
| -40, -8 and 40, -8 | 0 | measured within .5 |
| 43, 0 to the link | -.3 | estimated |
| 0, 23 round hall | 0 | estimated |
| 40, 8 and -40, 8 back corners | 0 | estimated from a photograph of the garden |
| -43, 0 south end | 0 | guessed |

Walls go 3 m deeper, in the north down to -4.5.

## What differs from the photographs

- **No. 1 is shown finished.** In April 2026 it stood under nets; about 2025 its end and the first three columns of the east side wore the new stone, the rest was still old. The model gives all of it the new dress. Its yard porch, new in the model, is a smaller copy of the one of No. 2; the old one was of sandstone with a hollow front.
- The south side and the west end of No. 2, the back of the main building and the inner sides of the yards are seen in no photograph near enough; windows go on in the same rhythm.
- The tall carved panel at the far end of the left wing is really there, about 5 by 9 m, but no picture shows what is on it. Sun, book and students are ours.
- The shields on the porches carry plain marks instead of the real emblem.
- Stage house and hall: outline of the map, roofs from the drone picture, windows of the back guessed.
- Air conditioners stand by chance, not where they hang.

## Numbers

| | triangles | materials | file | hull |
| --- | --- | --- | --- | --- |
| BakuStateUniversity | 311,145 | 8 | 20.0 MB | 336 |
| BakuStateUniversity2 | 430,708 | 6 | 30.2 MB | 204 |
| BakuStateUniversity3 | 238,512 | 7 | 16.7 MB | 196 |

Each was built twice and gave the same file, and `check.py` ends with 0 for all three. Given the model of No. 2 under the name of the block in the south, the check fails as it should: the outline is 54 m off.
