# Athletes Village of the first European Games (Atletlər kəndi, 2015)

Heydar Aliyev avenue 205 to 231, across from the National Gymnastics Arena and beside the Olympic Stadium: thirteen blocks of flats in one group, pale plates over two storeys of stone, steep brown roofs, small domes. The map shows three outlines, each repeated to the centimetre, so there are three models:

| model | house | stands |
| --- | --- | --- |
| `VillageCorner` | 101 m long, round open corners, a great arch in the middle, two short wings behind | 4 times |
| `VillageCourt` | 76 m wide, 55 m deep, two wings round a yard | 5 times |
| `VillageTower` | 39 x 26 m, two storeys and fourteen more | 4 times |

**The year shown**: June 2015, the newest photographs found that show the houses near by. Without the purple fence, banners, flags, tent and scaffolding of the Games. Shops have no names.

    blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/VillageCourt.glb      (also VillageCorner.glb, VillageTower.glb)
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/VillageCourt.glb hit=<dir>/VillageCourtHit.glb
    blender -b --factory-startup -P view.py -- <dir>/VillageCorner.glb <pictures> v20 v21 v05 cfront kfront tfront sky=<some .hdr>

The name of the file says which house is built. `flats.py` holds the parts (windows, balconies, ledges, roofs, dome, round corner), `houses.py` the three houses as rows of pieces, `places.py` the thirteen places. Views that start with v show all thirteen and want the three files side by side. Plaster is the picture of `../oil-university`, stone of `../city-hall`, windows of `../hotel-tower`; nothing new is drawn here. Without `quick` the finer shade is made too.

## Places

Zero of each model: middle of the front wall, at the pavement. x along the front, y to the back. Metres from 40.37 N 49.8425 E, turn against the clock.

| place | model | x | y | turn | way on the map |
| --- | --- | --- | --- | --- | --- |
| VillageCorner1 | VillageCorner | 6137.17 | 5742.36 | -150.70 | 356876931 |
| VillageCorner2 | VillageCorner | 5846.48 | 5438.67 | 30.78 | 356876926 |
| VillageCorner3 | VillageCorner | 6195.89 | 5646.35 | 29.69 | 356876929 |
| VillageCorner4 | VillageCorner | 5786.70 | 5535.51 | -150.69 | 356876934 |
| VillageCourt1 | VillageCourt | 5828.35 | 5703.37 | -150.90 | 356876949 |
| VillageCourt2 | VillageCourt | 5996.59 | 5803.12 | -150.90 | 356876951 |
| VillageCourt3 | VillageCourt | 5954.18 | 5512.35 | 31.06 | 356876954 |
| VillageCourt4 | VillageCourt | 5963.29 | 5632.57 | 31.05 | 356876956 |
| VillageCourt5 | VillageCourt | 6076.72 | 5588.10 | 31.05 | 356876959 |
| VillageTower1 | VillageTower | 6105.10 | 5832.65 | -150.21 | 356876940 |
| VillageTower2 | VillageTower | 5879.39 | 5588.57 | 29.78 | 356876942 |
| VillageTower3 | VillageTower | 6049.60 | 5691.97 | 29.78 | 356876944 |
| VillageTower4 | VillageTower | 5915.47 | 5751.98 | -150.22 | 356876947 |

**What changed against the first guesses**: the ways and the pairing were right. The guesses gave the middle of each outline and a turn of the other sign or the other side; the turns above belong to the models here. The first z of each place (25.9 to 28.9) can stay; they are not checked, see "ground".

Which way the houses look:

- Corner and Court: follows from the outline (wings behind).
- Towers 1 and 3: seen in the photographs of 15 June 2015 (the dome stands near one long side). Tower 1 looks away from the avenue, tower 3 to it.
- Towers 2 and 4: **from the plan only**. Tower 2 is the mirror of tower 3 beside Court 4, in one line with its front; tower 4 stands in one line with the fronts of Court 1 and 2. They look like their neighbours. A tower turned by 180 degrees fills the same ground.

It is the right place, from two sources that do not know of each other:

- OpenStreetMap: thirteen houses "Heydər Əliyev prospekti 205" to "231", a pond of 13 x 12 m and a garden before the front of Court 4.
- News photographs of the opening of the village on 15 June 2015 and the tour of a sports federation: the same thirteen, the avenue, the metro entrance and the garden with its fountain before a Court. Three of these pictures were solved for where the camera stood with the thirteen outlines of the map: they fit to 3 to 4 pixels of 1340.

## How the sizes were found

Outlines: the map. Its line runs along the ledges; the walls stand .4 m behind it. The two ends of a Corner and the two wings of a Court differ by up to 1.9 m on the map; the models have both alike, in the middle between them.

| | m above the pavement |
| --- | --- |
| ledge over the two tall storeys | 9.0 |
| a storey over it | 3.55 |
| main ledge: Corner / Court / Tower | 37.4 / 40.95 / 58.7 |
| middle part of Corner and Court | one storey more |
| top of the dome without its spike: Corner / Court / Tower | 53.7 / 56.3 / 71.4 |

From photographs v20, v21, v05 (view.py), about .5 m for the ledges, 1 to 2 m for the domes. The rows of windows and balconies are counted and measured on straightened photographs.

- **Seen well**: front, one end and part of the yard side of Corner; front of Court; front, one end and part of the back of Tower.
- **Left out**: carved garlands between the storeys are plain plates with one bow; flutes on the flat pillars; tiles of the steep roofs (here smooth sheets with seams); aerials.
- **Guessed**: sides, wing ends and yard of Court (seen only aslant), the middle of the yard side of Corner over the great arch, flat roofs behind the steep edge. They go on with the same pieces.
- The great arch of Corner may be an open passage; the photographs show dark glass in it. Here it is glass, and shut for cars.
- With one level for the whole site the dome of Court 2 stands 1 m higher on the photographs than in the model and that of Court 3 half a metre lower: likely the ground, see below.

## Colour

Averages in linear light, photograph and picture of the model. The light differs from photograph to photograph (dust, clouds, sun), so the shares of red and blue against green count, not the brightness; the sky over the model is bluer than that of v21.

| | photograph | model |
| --- | --- | --- |
| wall, dusty evening sun (v21) | .60 .49 .30, red 1.24, blue .62 | .37 .34 .28, red 1.09, blue .84 |
| wall, sun and blue sky | .41 .37 .31, red 1.10, blue .84 | .39 .37 .33, red 1.05, blue .89 |
| wall under clouds | .25 .27 .23, red .94, blue .85 | |
| cut stone below, under clouds | .26 .24 .16, red 1.07, blue .67 | .27 .25 .20, red 1.10, blue .82 |
| roof (v21) | .31 .21 .14 | .24 .20 .18 |
| dome (v21) | .20 .12 .08 | .19 .14 .13 |

Between the yellow of the dusty evening pictures and the near white of the cloudy ones the middle was taken. The two storeys of cut stone are yellower than the wall, as measured on the garden side. Walls behind the balconies of Court are a little browner. Glass is painted darker and less green than the picture it comes from.

## What the map needs

It replaces the thirteen ways in the table. All in metres of the model named; nothing of this is in the models.

- **Free room**: ledges, bays and steps reach 1.2 m (Tower 1.6 m) over the wall. Everything else round the houses is yard.
- **Paving**: grey asphalt and pale slabs between the rows, service lanes on the map (ways 356878151 to 356878174). The yards behind the Corner houses are one flat asphalt field, 5 to 40 m from the wall.
- **Garden before Court 4** (way 356877642): x -22 to 22, y -102 to -25. In its axis a path of dark slabs with white diamonds and pale borders, 8 m wide; a round fountain at x 1, y -63 with a pale stone colonnade in a half circle behind it; a dark round gazebo on each side at about x -32 and 32, y -45 (their place is guessed). Lawn, clipped round bushes, spiral cypresses.
- **Pond** behind Tower 1 (way 356878150): x -30 to 37, y 35 to 79, not on any photograph.
- **Playgrounds** at Corner 4: tennis x -72 to -34, y -69 to -51; football x -60 to -36, y -128 to -85 (map only).
- **Trees seen** (places by eye): young planes in one row 6 to 8 m before the front of Court 3 to 5 and of Corner 2 and 3 on the avenue, 6 to 8 m high, one before every second group of windows; low bushes under them. A strip of trees along the avenue (way 356878175), y -21 to -14 of Court 3.
- **Lamps**: black posts with two curled arms, about 9 m high, every 25 to 30 m along the lanes and the avenue.
- Walls go 3 m below zero all round.

**Ground**, metres against the zero of the model, at eight points round each house (four corners, middle of each side): **0 at all eight, and all guessed**. The three solved photographs fit with one level for all houses they show, to about .8 m; pictures of the yards show flat asphalt up to the wall and one or two steps at doors. No heights were measured.

## Checks

| | triangles | materials | glb | hull | build |
| --- | --- | --- | --- | --- | --- |
| VillageCorner | 460,339 | 6 | 29.6 MB | 128 | 1 min 20 s |
| VillageCourt | 471,420 | 6 | 32.8 MB | 60 | 1 min 15 s |
| VillageTower | 233,578 | 6 | 16.6 MB | 60 | 40 s |

All three end with 0.

`check.py` compares with sizes that are not taken from the model: corners of the map, the three ledges, storeys with windows, place of the dome. A house built wrong on purpose fails: the tower with storeys of 3.30 m and without its steep roof ends with 1 and five times FAIL, among them "main ledge from 55.24 to 55.32 m, on the photographs 58.70".
