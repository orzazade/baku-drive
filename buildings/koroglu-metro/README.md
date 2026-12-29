# Koroglu metro station

The entrance hall of the metro station Koroğlu, on the square at the end of Heydar Aliyev avenue: half a pyramid of green glass, with its forecourt and the first strip of the bus stands. `build.py` makes `KorogluMetro.glb` and the plain hull `KorogluMetroHit.glb`.

    nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/KorogluMetro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <folder>/KorogluMetro.glb hit=<folder>/KorogluMetroHit.glb

`hall.py` holds all sizes and parts, `textures.py` draws the picture behind the glass, `view.py` makes the pictures from the photographers' places.

## The right building?

- OpenStreetMap: way 356885127 is named "Koroğlu stansiyasını vestibülü" (entrance hall of Koroğlu station), a triangle with sides of 45.4, 48.1 and 61.1 m.
- president.az, 30 December 2011, article 4072: the opening after the rebuilding, with photographs of the same glass hall, its name over the door, and "20 metres high".
- Wikimedia Commons, category "Koroğlu (Baku Metro)": the hall from five more sides. All of them show the same triangle.

## Year

The hall as in the newest photographs of it that could be used: 3 May 2015 (Commons), with details from December 2011 and 2012. A photograph of 2018 shows only the park. In May 2024 a new bus terminal was announced for this square. Whether it stands now is unknown, and nothing of it is in the model.

## Place, turn, size

Seven photographs were solved together (places of the cameras and corners of the hall); points fall within about 8 pixels of 1300, but for one point of a far canopy.

| | first guess | measured |
|---|---|---|
| place | 40.42090883, 49.91803491 | the same |
| turn | -72.5 | **-72.5, right** |
| glass walls | | two, 46.0 m each (granite foot 46.4 m), meeting at 84 degrees |
| foot of the roof | | 62 m, looks north-west to the avenue |
| top of the glass | | 20.25 m (president.az: 20 m) |
| granite foot | | 1.30 m |
| rows of the glass | | 3.4, 5.85, 8.25, 10.7, 13.1, 15.3, 17.4 m; every 2.77 m along the wall |
| canopies | | one on each wall, 18.0 to 29.5 m from the high corner, standing out 5.75 m, 4.78 to 5.58 m high |

The x axis runs along the wall that looks to the bus stands. In the model the high corner stands at (-23.2, -20.3), the two low ones at (22.8, -20.3) and (-18.4, 25.5). There is no single front: the two walls with doors look south-east (-y) and south-west (-x), the sloping roof looks to the avenue.

## Guessed

- The doors: photographs show four panes on each side of the notch, their frames are partly guessed.
- What stands behind the glass is a drawn picture; it does not move when one walks past.
- The second flower bed: a mirror of the one in the photographs. Bushes and benches are roughly in place.
- **The bus stop.** OpenStreetMap gives the lane and the platform points, no photograph shows it near. The raised strip and its two shelters are of my own shape.
- The lamps: shape after the photographs, places partly guessed.

## Colours, against the photographs

Averages in linear light, each divided by the light paving in the same picture. The photographs have a white sky, the test pictures a blue one, so the glass reflects differently.

| | photo | model |
|---|---|---|
| glass near the ground, December 2011 | .36 | .55 |
| glass near the top, December 2011 (mirrors the sky) | .90 | .68 |
| glass at the high corner, in fog | .29 | .12 |
| granite foot, December 2011 | .81 | .93 |
| granite foot, in fog | .57 | .36 |
| dark paving, December 2011 | .27 | .35 |
| canopy, December 2011 | .27 | .27 |

Green against red in the glass: 1.3 to 2.2 in the photographs, 1.4 to 1.7 here under a blue sky. The strongest greens come from photographs with raised colours, so the model stays below them.

## What differs from the photographs

- The glass is closed and shiny with a picture inside, not see-through. Against low sun the real hall glows green, the model stays dark.
- The line "Bakı Metropoliteni" beside the name and the emblem of the metro are left out: a plain green round sign with a red letter stands there. The name of the station stays.
- The real paving rises and falls by about 15 cm along the walls, the model is level.
- The cream wall of sheets on the east side and the row of conifers before it (2011 to 2012), the underpass steps, banners, people and buses are left out.

## What the map needs (within 60 m)

All numbers in metres of the model: x along the wall to the bus stands, y to the back.

- **Take out:** way 356885127 (the hall). The paving of the model replaces way 1508524792 (square) and the lawn 1508524824.
- **Paving, in the model:** dark blocks inside (-84.5, 18.5), (-74.9, 24.6), (-64.3, 31.1), (-49.1, 35.9), (-34.8, 37.3), (-23.8, 35.5), (-16.5, 32.5), (-4.3, 27.0), (4.7, 18.3), (45.1, -26.7), (-7.9, -74.8), (-70.6, -5.5), (-78.9, -12.3); its top is z = 0. Light granite before the walls. The kerb is 14 cm wide.
- **Bus stop, in the model:** a strip 3.8 m wide beside the lane from (30.4, -56.5) to (-4.3, -89.4), top at .15 m. The lane (ways 1508524815, 1554416713) and the ground between strip and square belong to the map.
- **Free room:** keep trees and cars out of the paving, and 8 m of the entrances free.
- **Roads round it:** ways 164670750, 1549285413, 1508524822 round the square; the avenue (1270685985, 1270685988) begins 58 m north-west of the middle. Buses stood along the north-west side in 2015.
- **Trees:** none on the square. A row of about ten slim conifers, 3 to 4 m high, stood in the lawn before the east wall in 2012: add them there if wished.
- **Not built, for the map:** underpass steps near (-73, -3) (way 356897375), the car park 356897374, the Gymnastics Arena 337131956 to the south-east.
- **Hull:** the hall, canopies on their posts, stone block, shelters, lamps, mast, benches, and the paving itself as ground. Flower beds (12 cm high) and the low lamps round them are not in it.

Ground height, z = 0 is the paving of the model:

| where | x, y | height | |
|---|---|---|---|
| high corner | -23, -20 | 0.0 | measured |
| entrance to the south-west | -21, 3 | +.3 | measured |
| corner to the avenue, west | -18, 26 | +.15 | measured |
| corner to the bus stands | 23, -20 | -.1 | measured |
| entrance to the south-east | 1, -20 | +.25 | guessed, as the other one |
| square, 50 m west | -77, 6 | 0 | from the height of a camera, 20 cm sure |
| behind the roof, middle | 6, 6 | 0 | guessed |
| bus strip | 10, -73 | 0 | guessed |
| far side of the avenue | 96, 71 | -1.8 | from the height of a camera, half a metre sure |
| park hill beyond the avenue | 69, 75 | +5 | from the height of a camera, half a metre sure |

The height above the sea (28.0 in the list) was not measured.

## Numbers

28,934 triangles, 8 materials, 4.3 MB; hull 304 triangles. Two builds give the same file. The materials: glass of the hall, panes of the doors, granite, light paving, dark paving, concrete, metal (also wood of the benches), green.

## Stairs in the paving

Two stairs to the passages come up in the square. `WELLS` in `hall.py` holds the corners of their openings, from `underpass/places.json`; laid anew there, they have to be read anew here. The paving is only .9 m thick and nothing reaches deeper than 1.1 m, for the passages run below.
