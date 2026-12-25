# The hotel on the boulevard, Baku White City, 2015

4C Khagani Rustamov street, on the sea side of the street, before the park of the boulevard. A long white house of five high floors along the street and four wings that reach to the sea. White
stone panels, blue-green glass, pillars of carved stone, on top a glass storey under a sharp dark roof. Built as in the photographs of 2015 to 2017 and the newest pictures of the hotel
itself (trees grown, same walls): **the walls are the same in all of them**. All names of the hotel are left out.

    blender -b --factory-startup -P textures.py
    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/WhiteCityHotel.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WhiteCityHotel.glb hit=<dir>/WhiteCityHotelHit.glb
    blender -b --factory-startup --python-exit-code 1 -P view.py -- <dir>/WhiteCityHotel.glb <pictures> sea seaeast court hall street door garden corner back above

`hotel.py` holds the parts (cores tops wings street screens halls court porches) and the hull for cars, `build.py` lays them, colours them and writes the file.

## Place and size: the first model stands on another house

**The first model (1893.4, 2121.0, turn -143.7, 137 m high) is on OpenStreetMap way 249004049. That is another hotel, a tower of 33 floors on another street, 2.2 km away.** The hotel of this
address is way **355493536**. So nothing of the first outline could be kept. Right numbers for the map:

| | |
| --- | --- |
| at | **(3494.6, 591.0)** |
| turn | **5.15** (counted as in `first-outlines.json`: the x axis of the model points 5.15 degrees south of east) |
| -y looks to | the sea and the park; the entrance court opens to this side |
| +y looks to | Khagani Rustamov street, with two more entrances |
| size | x -102.8 to 101.9, y -54.3 to 60.8 (glass roof over the street door), 22.5 m high |

The tower at (1893.4, 2121.0) should stay in the map as a plain house, or get a model of its own.

| wing, from the left | x | end to the sea, y | glass storey begins at y |
| --- | --- | --- | --- |
| first | -102.3 to -80.3 | -25.1 | -3.5 |
| second | -44.0 to -22.1 | -36.3 | -8.7 |
| third | 16.2 to 38.9 | -46.2 | -17.0 |
| fourth | 77.5 to 101.4 | -54.2 | -25.5 |

Walls to the courts y 31.6, to the street y 54.8. Heights: sills 6.75 and every 3.22 m above, white ends of the wings 17.3, dark roof 20.1, corner and middle houses 20.6, fences round the
machines 21.6 to 22.5. The cameras of four photographs were solved with the outline of the map (middle error about 0.9 pixel, on 1700 to 3800 pixels). The wings came out 2 to 4 m wider than on the
map; widths and heights are good to about 3 %, windows to about 0.3 m.

## What is guessed

- The walls between the wings at the back of the two garden courts, and the depth of the two low halls there.
- The east wall of the fourth wing: seen only at a sharp angle; made like the west wall of the first. The outline of the map has a small step there (6 m at its south end) that no photograph shows.
- What stands on the roofs behind the dark fences, and the doors of the street side west of the middle.
- The rooms of the ground floor behind the glass.

## Colour

Averaged in linear light, each against the white stone in the same picture (red, green, blue).

| | photograph | model |
| --- | --- | --- |
| white stone, sun | 1.00 1.00 1.00 of itself, neutral | neutral (.66 .65 .615 before the dust) |
| windows, sun, entrance court | .14 .34 .45 | .09 .16 .23 |
| windows, cloudy, street | .06 .19 .30 | .12 .26 .37 |
| pale green panels of the glass storey, cloudy | .36 .57 .62 | .43 .57 .62 |
| carved pillars, sun | .79 .81 .79 | .90 .91 .93 |

The windows lie between the two photographs, in the sun on purpose darker than the hotel's own picture, which looks brightened (its white is .86 of full white, .46 to .67 in the others).

## What still differs from the photographs

- The glass roofs over the entrances let no light through; under them it is darker than in reality.
- The two tones of the glass storey are more even than the real ones.
- Sunshades, flags, tables, the metal sculpture before the door, the white arches and orange frames in the garden, and all lettering are left out.

## What it replaces, and what stands around it within 60 m

Out goes way **355493536**, nothing else. In metres of the model:

- **Street side:** way 756368039 (y 61 to 63, from x -87 to 75) is the lane before the doors; it passes under the front edge of the glass roofs, 4.75 m high (x 43 to 67 and -43.5 to -4, out to y 60.8). Then
  a strip of grass 3 m wide with a clipped hedge and red flowers, then Khagani Rustamov street (way 355301693, y 75). Sidewalk at the wall: beige slabs, y 55 to 59.
- **Entrance court**, x -22 to 16, y -34 to 24: large grey slabs with bands of small dark stones and beige edges. Cars come up way 355493533 from (-1, -61) and turn round the loop 1414799810 (x -8.7 to 7.5,
  y -33 to -8.5); the bed with the black basin in the middle of the loop is in the model, also the two long beds at x -20.9 to -15.4 and 10 to 15 (y -33.5 to -6.4). Free room 1 m round them.
- **Drive** from the south, y -75 to -34: asphalt 7 m wide, white rough walls 1 m high on both sides, it climbs about 3 m.
- **Garden court left**, x -80 to -44, y -60 to -14: terrace of the dining hall, wood and beige slabs, white sunshades, low red bushes and grasses; low wall at y -60.
- **Garden court right**, x 39 to 77, y -62 to -34: beige slabs, a hedge, four slim cypresses.
- **Way 355493532** ends at the east wall (101.4, -10): yard door. Keep x 101.5 to 118 free, asphalt.
- **West side**, x -125 to -103: lawn that falls to the west, path at the wall.
- **Park** south of y -65 (way 355301699): lawn, falling to the sea wall at about y -120 to -200.
- **Trees seen in photographs** (within 5 m): olive trees 5 m high in rows on both sides of the drive, x -20 to -8 and 7 to 18, y -60 to -40; eight young trees 6 m high along the two arms of the court, x -13 and 7, y -4 to -30;
  cypresses 7 m high at (46, -38), (54, -38), (62, -38), (69, -38); plane trees 9 to 12 m high in the park at (75, -80), (18, -95), (-35, -98), (-75, -100); round small trees along the street at y 64, every 6 m from x 35 to -45;
  thin tall trees at (91, 57), (87, 57), (83, 57), (79, 57).
- **Lamps:** high grey masts with two arms on the street at y 69, every 35 m; in the park masts with four thin arms.

### Height of the ground round the walls

| place | height | |
| --- | --- | --- |
| entrance court (-3, 0) | 0.0 | the zero, set by the solved photographs |
| end of the third wing (27, -47) | -0.1 | measured, photograph from the west |
| end of the fourth wing (90, -55) | -0.4 | measured, photographs from west and east agree within 0.8 m |
| west wall (-103, 5) | -1.3 | measured, photograph from the west |
| street, middle door (-3, 57) | 0.0 | measured, photograph of the street side, within 0.5 m |
| street, east corner (101, 57) | 0.0 | the same photograph |
| street, west corner (-102, 57) | -0.3 | guessed |
| end of the first wing (-91, -26) | -0.6 | guessed between west wall and court |
| sea wall south of the hotel | about -4 to -5 | from the height of the solved cameras there, rough |

All walls go down to -3.4, so the ground may fall up to 3 m at any side.

## Numbers

419,802 triangles, 8 materials, 28.9 MB; hull 432 triangles, with the entrance court, the lane under the glass roofs and the garden courts free to drive on. A build takes about 20 s.
Two builds gave the same file (sha256 89bf79926437..., hull 0a54cef05703...). `check.py` ends with 0. Built without the wings on purpose it ends with 1.
