# Four Seasons Hotel Baku

Folder `four-seasons/`, name `FourSeasons`. Neftçilər avenue 1, 2012. Nine floors of pale stone in the French style of 1900, green copper roofs, opposite the Old City. Everything is made by code; no outside texture, no photo.
Built as it stood in **2019** (race day of 28 April and a view from the Old City of 17 July are the newest near photographs). No hotel name anywhere.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/FourSeasons.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/FourSeasons.glb hit=<dir>/FourSeasonsHit.glb
    blender -b --factory-startup -P view.py -- <dir>/FourSeasons.glb <pictures> [street driver door corner windows dome gap wing back north above race metro square old_city]

`build.py` also takes `gpu=OPTIX` (faster, not for the finished file), `quick` (no soft shadows), `heavy=40` (which part costs most) and names of parts. `race`, `metro`, `square` and `old_city` are the cameras of four photographs, to lay beside them.
`house.py` is the house, `textures.py` paints the panes again. Stone and paving are the pictures of `city-hall/textures`.

## What stands here

x runs along the avenue, y to the back, zero is the pavement.

- Ground floor 11 m high, 1.1 m before the walls above. On the avenue nine open arches with a walk 5.3 m deep behind them, lanterns, tall glazed doors. The other sides have the same arches with glass in them. The hull leaves the nine arches (3.7 m wide) open and closes the wall behind the walk.
- Three round corner towers of 8.9 m, balconies round them on three heights, copper domes with three dormers, a stone lantern and a needle, tip at 49.4 m.
- Bays every 4.98 m, floors every 3.06 m, iron balconies, stone balustrades, a mansard of green copper with round dormers. A gable in the middle of the avenue and of the south front. On the west a tall wall with seven chimneys.
- North wing, seven rows of windows 3.52 m apart, joined to the house only at the back. Between them a gap 9 m wide, open to the avenue.
- Glass vault over the hall on the roof.

## How the sizes were found

Cameras and house were solved together from points in four photographs: race day 2019, metro square 2016, the square in June 2012, from the Old City 2019. Mean miss .5 to .8 pixels, the largest 5. The plan agrees with the street map within 30 cm on the avenue; the back wall is known to 2 m only.

Other than in the first model, because the photographs and the map show it:

| | first model | here |
| --- | --- | --- |
| roof | dark | old green copper: red is .67 of the green, blue .72 to 1.07 |
| top | 46.6 | 49.4, tips of the needles |
| plan | box, x -48.98 to 48.15, y -24.28 to 24.28 | x -47.82 to 48.15, y -24.08 to 22.02, with three round corners and the gap |
| gap before the north wing | none | x 19.7 to 27.4, y -22 to 13.4 |
| both corners at x -41 | square on the map | round, as photographed |

The place and the turn of the first model are right: [-635.1, -717.8, -19.4], turn -64.5. The long front looks at the avenue and the sea (east-south-east), the short front with two round corners at Azneft square, the back at the Old City.

## Colours

Light sent back (0 to 1), from sunlit walls in daylight photographs: stone about .57 .54 .41 at noon, redder later in the day (red to green 1.05 to 1.29, blue to green .61 to .82). Copper as in the table above.

## What stands and lies within 60 m

For the map. Zero is the pavement before the arches.

- **Ground:** falls to the south. About -.7 at 80 m before the avenue front, about -2.1 at 90 m south-south-west in Azneft square. All walls go down to -3.2.
- **Avenue side (y below -24):** pavement of grey patterned slabs, then Neftçilər avenue, smooth dark asphalt, several lanes, part of the race track. On race days fences and stands; leave them out.
- **At the south arches (x below -48):** a black iron fence, knee-high, with rings; behind it a clipped hedge and white tubs with plants. Then the open square.
- **Two stone booths** with a green dome stand under the arches of the avenue corners; they are part of the model.
- **Lamps:** black posts in the old style, about 9 m, each with two round white lamps, along the avenue and round the square.
- **South-east, across the paving:** the metro pavilion, a round stone arcade with a flat glass dome.
- **North, by the wing:** conifers and plane trees between the pavement and the avenue.
- **Back (y above 22):** a garden with palms on higher ground behind a retaining wall, then a street and the Old City wall.
- **Not there:** no canopy over the pavement, no parking before the front.

## What still differs

- Guessed: the north side, the end of the gap, the ground floor on the west and of the wing. No photograph of them.
- The back wall can stand up to 2 m further out.
- The rooms behind the panes are painted pictures.
- The small machines on the flat roof are only plain boxes.

## Numbers

1,092,166 triangles, 7 materials, 59.3 MB, hull 636 triangles. The build takes about 100 s on a Linux laptop (processor, 6 threads) and 1.6 GB of memory; the check 63 s. Two builds give the same file.
The file is close to the limit of 60 MB. To make it smaller: longer stones in `stones()`, a wider step between the bars in `iron()`.
