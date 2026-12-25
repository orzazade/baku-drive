# The Museum Centre (Muzey Mərkəzi)

Neftchilar avenue 123A, on the boulevard. Built 1960 and opened in 1961 as the Lenin Museum, architect Hasan Majidov. A square house of pale limestone on a high base: an open front with twelve columns,
half columns on the other sides, a wide cornice, brown granite stairs, a glass dome in the middle of the roof. **The state of 2011 to 2018**: without the letters and emblems of the Lenin Museum,
and without banners, flags, race stands and the shows before the stairs.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/MuseumCentre.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/MuseumCentre.glb hit=<dir>/MuseumCentreHit.glb
    blender -b --factory-startup --python-exit-code 1 -P view.py -- <dir>/MuseumCentre.glb <pictures> pool west east door lamp side back above top sky=<some .hdr>

`museum.py` holds the parts (plinth stairs lamps walls columns beam cornice roof dome) and the hull for cars, `build.py` lays them, colours them and writes the file.
Part names and `quick` behind `out=` build only these parts, or build without the shade. Stone and steps are the pictures of `../city-hall`, the glass those of `../state-university`.

## Place

| | |
| --- | --- |
| zero of the model | middle of the house, on the pavement at the foot of the stairs |
| place, metres from 40.37 N 49.8425 E | **(5.25, -28.15)** |
| turn | **-32.0** |
| front | looks to -y, south-east, to the fountain and the sea |

The house was not in `first-outlines.json`, so there is no first guess to correct. Two sources that do not depend on each other:

- OpenStreetMap way **25359715** (Muzey Mərkəzi): middle (5.3, -28.3), turn -32.1.
- A picture from space of 9 April 2018, laid on the map by the corners of the fountain and other fixed points: middle (5.2, -28.0), turn -31.9, roof about 53.5 x 44.2 m.

The outline in OpenStreetMap is 58.3 m long. That is 4 m too much: over the cornice the house is 54.3 m, over the walls 52.7 m.

## What is measured and what is guessed

Five photographs of 1961 to 2011 were solved together with one house; the lines fit to about 1 pixel in 1000. The picture from space gives the size, so all heights hang on it (good to about 2 %).

| | m |
| --- | --- |
| from column to column | 4.70 |
| length and depth over the cornice | 54.3 x 44.9 |
| floor of the open front | 1.95 (14 steps) |
| columns, top of the shaft / top of the capital | 14.3 / 15.9 |
| cornice / top of the wall | 20.0 / 21.45 |
| top of the dome (without its rod) | 26.85 |

- Front, west side and east side: from photographs. The lower windows of the sides stand partly behind trees.
- **The back (north-west) is on no photograph.** It is guessed: half columns and three rows of windows like the sides, no door.
- Roof: two yards, the block under the dome and the roof lights after the picture from space, .8 m to a pixel; their heights are guessed. Pipes and cooling machines are guessed.
- The shields over the three doors are plain; the photographs are too coarse to read them.

## Colour

Averages in linear light. Photograph of 17 March 2011, across the fountain, and the model through the same camera:

| | photograph | model |
| --- | --- | --- |
| frieze in the sun | .63 .51 .41 | .51 .45 .39 |
| wall in the shade | .30 .23 .18 | .31 .27 .24 |
| base | .34 .25 .18 | .39 .34 .28 |
| stairs | .22 .14 .11 | .17 .12 .11 |
| dome | .33 .31 .28 | .36 .39 .45 |

This photograph is warmer than the others: in those, pale stone has red to green .99 to 1.03 and blue to green .83 to .84. The model stands between them. The dome mirrors the sky, which was grey that day.
The glass of the windows is on purpose a little darker than on the photograph.

## What the map needs

Metres of the model: x to the right along the front, y to the back. North is 32 degrees to the left of +y. "Space" means seen on the picture from space, good to about 2 m.

- Replaces OpenStreetMap way **25359715**. The model holds the base, the stairs and the two lamps on the stairs.
- Free room: x -28 to 28, y -29 to 23.
- Pavement (space): wide and level before the stairs, down to the avenue (way 156764907); pale beige paving beside the front, x -57 to -40, y -27 to -12 and x 29 to 65, y -36 to -19.
- Lawn with trees (space, garden ways 25405353 and 25405469): left x -60 to -30, y -20 to 28; right x 40 to 78, y -18 to 27. Pines and leafy trees, about 8 to 14 m high (guessed), close enough to hide the lower windows of the sides.
- Road behind the house: ways 1415085014 and 290633714. The Marine Academy beside it is way 152192175.
- Across the avenue: the basin of the fountain, x -16 to 9, y -137 to -83 (way 25405287), a wall of white stone round it, and tree rows 286018708 and 1415516060.
  At its two corners next to the avenue stand **two more lamps of the same kind** as on the stairs, on pedestals about 1.5 m wide, near (-16, -81) and (9, -81), good to about 5 m. They are not in the model.
- Leave out: the race stand of April 2018, x -59 to 59, y -52 to -30. It stands there only for the race.

Ground height at the walls, zero is the foot of the stairs:

| place (x, y) | height | |
| --- | --- | --- |
| foot of the stairs, middle (0, -28.6) | .0 | measured |
| foot of the stairs, left (-20, -28.6) | .0 | measured, about .15 |
| foot of the stairs, right (20, -28.6) | .0 | measured, about .15 |
| front corner, left (-27, -23) | .0 | measured, about .15 |
| front corner, right (27, -23) | .0 | measured, about .15 |
| left side, middle (-27, 0) | .0 | guessed |
| right side, middle (27, 0) | .0 | guessed |
| back corners (-27, 22.5) and (27, 22.5) | .0 | guessed |

All walls go down to -3, so the ground may lie lower or a little higher.

## What still differs

- The capitals carry a net of leaves in the right rhythm, not each leaf of the real ones. The bases of the walls are smoother than the rough blocks of the photograph.
- The two flat fields at the ends of the front wall are plain.
- Curtains and rooms are painted, not the real ones.
- The globes of the lamps glow a little by day too. If the game has its own night light, it can switch the material `HeroLamp`.

## Numbers

- 704,959 triangles, 9 materials, 8 pictures, 34.8 MB. Hull: 1,328 triangles, 112 KB.
- Builds in about 70 seconds on the processor; the check takes 15 seconds and ends with 0.
- Two builds give the same file: sha256 of `MuseumCentre.glb` begins with `70132cf1ad022e57`, of `MuseumCentreHit.glb` with `5e37baad3d6bd6c0`.
- The check finds a planted mistake: built without the fifth column of the front it ends with 1, "column 5 is 0.00 m thick".
