# Heydar Aliyev Sports and Concert Complex (Heydər Əliyev adına İdman-Konsert Kompleksi)

The big round hall on Tbilisi avenue, begun in 1977, opened in 1989/90, and wrapped in its crown of white mesh for the European Games of 2015. Built as in the newest photographs that show it
whole: **April 2015**. Newer pictures (2023) show only the inside. Flags, fences and banners of those days are left out; the letters of the entrances stay.

    nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/HeydarSportsComplex.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/HeydarSportsComplex.glb hit=<dir>/HeydarSportsComplexHit.glb
    nice blender -b -t 5 --factory-startup -P view.py -- <dir>/HeydarSportsComplex.glb <pictures> gateD gateG avenue stairs street door legs house back above inside sky=<some .hdr>
    blender -b --factory-startup -P textures.py        (only when the picture of the mesh shall change)

`arena.py` holds the sizes and the parts, one function each: crown, drum, ground, gates, stairs, house.

## Is it the right building?

Yes. (1) OpenStreetMap: way 75093736 is a round outline 128 m across named "Heydər Əliyev İdman Kompleksi", the bus stop before it is called "H.Əliyev adına İdman Konsert Kompleksi".
(2) The photographs of president.az for "Heydar Aliyev Sports and Concert Complex": three of them, solved together, give a round crown whose feet, waist and points fit that circle, the training house stands
where the map has it, and the view from the avenue fits the bend of the avenue.

## Place, turn and size

| | first guess | this model |
| --- | --- | --- |
| place in the game | -1478.3, 2430.9, 56.9 | the same; x and y are the middle of the round hall within 0.3 m |
| turn | -41.6 | **+47.4** (within 2 degrees), **a quarter turn from the first guess** |
| front, -y | looked to compass 138, to the park | compass 227: entrance G, to Tbilisi avenue, where the flight of stairs comes up |

The turn is counted as in `first-outlines.json`: with 0, x points east; more turns the house with the clock seen from above. Here x points to compass 137, y to compass 47. (The message of the first
commit speaks of 6 degrees; that was a slip of the sign.) It comes from the straight walls of the training house on the map; they lie square to the entrances A and G, and the footpaths that end at entrances agree. z = 0 is the ring road at the feet of the crown.

| measured | metres | from |
| --- | --- | --- |
| feet of the crown, radius | 64.2 | OpenStreetMap; it sets the scale of everything else |
| rows of knots, radius / height | 60.2/29.5, 58.9/24.5, 58.3/19.8, 58.6/15.2, 59.4/10.6, 61.1/5.7, 64.2/0 | three photographs solved together (227 knots, 1.9 pixels beside on average) |
| points of the crown | 72 | the same: 72 fits best, 68 and 76 fit worse |
| entrances | 8, every 45 degrees, A to H with the clock seen from above, G in front | letters on two photographs, distance of the next one |
| canopy | 8.8 wide, front at radius 66.9, 3.28 to 5.36 high | both entrances solved together |
| top of the hall inside | 26.3 at radius 50 | two photographs |
| floor before the doors | 0.45, three steps | photograph, within 0.1 |

The eyes of the photographers come out 1.4 and 2.0 m over the ground, so the scale is right within about 3 %.

## What is guessed

- The roof: no free photograph from above. A flat cone of dark felt with seams, a ring over the steel ring that one sees inside, a low lantern, 16 small vents.
- The long training house: only its corner beside the crown is on photographs (tan plaster, rows of blue windows; a patchwork of white, brown and sand plates on the older one). Plan from the map, height 15 to 16 m measured at that corner, the
  other sides carried on in the same way.
- Entrances A, B, C, E, F, H: like D and G. How many steps the stairs to the avenue have in all (17 here; seven to eight are on the photograph).

## Colour

Averaged in linear light. In the pictures of `view.py` the sky is bluer than on the photographs, so compare the ratios.

| | photograph | model |
| --- | --- | --- |
| mesh before the hall, against the white canopy (entrance D) | .49, the canopy nearly burnt out | .65 |
| the same, red to blue against the canopy | 1.27 | 1.20 |
| points of the crown against the mesh below | .92 thin sky behind, .80 in full sun | .62 to .8 |
| glass over the canopy | .02 | .01, darker on purpose |

## What still differs from the photographs

- **The mesh is not see-through.** The game wants closed faces, so the steel and the hall behind it are painted into the cloth. Against a white sky the real points look like thin veils; here they are light grey cloth, as they look in full sun.
- The lamps on the bars are plain white dots; at night the real crown sparkles in colours.
- The name plates under the letters and the signs on the side walls are left out.

## What the map needs within 60 m

Out go the OpenStreetMap ways **75093736** (hall), **75096403** (training house), **307434845** and **307434846** (the two links between them). In metres of the model:

- **Paving** of grey granite slabs belongs to the model, up to radius 66.0, with a kerb.
- **Ring road** (way 75103682): dark asphalt from radius 66.2 to about 79.5, level, with a double white line in the middle and a white pomegranate in it before entrance D (the others were not photographed). Cars drive there. Keep it free; the canopies hang over its first 90 cm, 3.28 m up.
- **Stairs** in front (in the model): x -4.3 to 4.3, y -79.4 to -93.4, down to -2.55. The way goes on as a footpath to the avenue (ways 75103684, 630124073).
- **Footpaths** end at the ring road at entrance F (way 75103678), E (379539039, a drive), D (379538404), C (1220284458), H (75103685).
- **Lawn and trees** outside the ring road, x -60 to 140, y -140 to 80: a dense belt of dark conifers (cypress, pine, spruce) 8 to 13 m high on the slope to the avenue, on both sides of the stairs, from radius 82 to 115; clipped round bushes and one
  wide evergreen oak, 6 m high, right beside the stairs at (6, -86); grass below them.
- **Fence** along the avenue: iron between posts of pale stone with reddish fields, on a low wall. **Lamps** along the avenue: black, two hanging globes. On the ring road tall grey masts with two floodlights, one at (-6, -82).
- **Yard** between the ring road and the training house, x -82 to -66: asphalt.
- Nothing else stands within 60 m to the east; to the west, beyond the avenue, the hotel and business towers.

### Height of the ground round the walls

| place | height | |
| --- | --- | --- |
| before entrance G (0, -67) | 0.0 | measured, is the zero |
| before entrance D (47, 47) | 0.0 | measured |
| between G and F (30, -62) | 0.0 | measured, the paving runs level round the crown |
| ring road at (-20, -75) | 0.0 | measured, photograph of the ring road |
| foot of the stairs (0, -93) | -2.6 | guessed from the steps |
| Tbilisi avenue where the photographer stood (-88, -171) | -3.8 | measured, solved photograph, minus 1.6 m for the eye |
| entrance E (67, 0) and B (-47, 47) | 0 | guessed, the ring road looks level |
| front of the training house (-86, -56) | 0 | guessed |
| back of the training house (-105, 101) | 0 | guessed |

## Numbers

297,492 triangles, 10 materials, 7 pictures, 14.9 MB; what cars bump into has 1,608 triangles. Built in about 24 s on a Linux laptop. Two builds gave the same file (sha256 42218b1d9d0c..., hull 3675b14aef6b...).
`check.py` ends with 0: no open edges, none of 120,660 looks meets the back of a face, none of 120,000 spots lies on two faces in one plane. With points and first knots of the crown made 60 cm wider on purpose it ends with 1.
