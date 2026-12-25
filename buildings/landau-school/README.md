# The Landau School, West Town campus

230 Jafar Khandan street, between the flats of West Town and Elit Park, near the Dernegul metro. A long house of three floors, cream plaster with a wide grey band round the top,
dark window frames of stone, a stone gate with a hung roof in the middle; behind it a second, lower house. Built as in the school's own photograph, a winter afternoon,
put on its page on 23 February 2026 and still there in December 2026: **the state of winter 2025/26**. The name on the white board is changed to MƏKTƏB (school), the coat of arms to a plain shield with a book.

    blender -b --factory-startup -P textures.py
    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/LandauSchool.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/LandauSchool.glb hit=<dir>/LandauSchoolHit.glb
    blender -b --factory-startup --python-exit-code 1 -P view.py -- <dir>/LandauSchool.glb <pictures> photo street door corner back yard above sky=<some .hdr>

`school.py` holds the parts (front back ends roof second fence) and the hull for cars, `build.py` lays them, colours them and writes the file.

## Is it the right house?

- OpenStreetMap has the school grounds as way 1462754789 and a point "Landau School" on the same spot. The estate next to it is mapped as "West Town".
- The school's own list of campuses gives "West Town, Jafar Khandan street 230", and a flat seller gives the same address for the West Town estate, at the Dernegul metro.
- The camera of the photograph was solved with the front of way 1310833991 (66.6 m): 18 lines and points fit with a middle error of about 2 pixels of 3033. The fence on the left of the photograph then falls on
  the edge of the school grounds in the map to within 0.6 m, and the white sports hall behind the left end stands where the map has the pitch. No other house in the neighbourhood fits.

## Corrections to the first guess

- **The school is not blue and white.** Plaster warm cream, band grey-brown, gate of pale beige stone, windows and frames nearly black. Blue is only the coat of arms.
- **Front:** the main front is the south side of the southern house, way 1310833991. It looks to -y, to the yard.
- Place stays: at (1221.8, 5980.6), zero in the middle of both houses. **Turn -30.2** (the walls of the map; first guess -30.4).
- Size of the model x -39.95 to 36.96, y -45.8 to 27.2 with the fence and the steps. Front house x -30.9 to 35.7, y -20.7 to -2.25; second house x -38.0 to 25.3, y 7.3 to 27.0.
- Height: band 13.8 m, white board 14.2 m, hut on the roof 16.6 m (first guess 15.3).

## What is measured and what is guessed

Measured in the photograph, good to about 5 cm in height and 10 cm along the front: everything on the south front, the band and its plates, steps, side doors, rain pipes, the fence from the left end to x -1.
The top edge of the hut on the roof is seen, its depth is not.

Guessed, because no photograph shows it:

- **The whole second house** (only its outline is known): two floors, a hall in the west part, the same plaster.
- The back of the front house, and its two ends but for the pipes on the right one.
- The roof, flat with cooling machines, and the gate in the fence. The fence is seen only from the left end to x -1; the rest follows the edge of the grounds.

## Colour

Averages in linear light, red to green and blue to green:

| | photograph | model |
| --- | --- | --- |
| plaster in soft light | 1.16 .91 | 1.18 .90 |
| plaster in the low sun | 1.22 .82 | 1.15 .92 (whiter sun) |
| grey band in the sun | 1.30 .81 | 1.15 .93 |
| dark frames, against the plaster beside them | .20 as light | .22 |
| windows of the stairs, against the plaster | .12 to .17 | .07 |

The windows are on purpose a little darker. In the photograph they mirror a red house.

## What the map needs within 60 m

Metres of the model: x to the right along the front, y to the back. North is 30 degrees to the left of +y.

- Replaces OpenStreetMap ways **1310833990 and 1310833991**. The fence along the south side is in the model; a map fence there (way 1462754789, south edge) must go.
- Free room: nothing in the yard between fence and front, x -30 to 36, and nothing between the two houses, y -2 to 7.
- Yard (photograph): block paving, small stones 20 x 10 cm in a zigzag of grey and pale brown, average .21 .18 .16; coloured games painted on it (yellow, green, red, white). It reaches from the fence to
  0.9 m before the front, and round the right end.
- Lawn (photograph): a strip 0.9 m wide along the front between the main steps and the side doors, with a kerb of pale stone.
- Behind the left end: the pitch, x -78 to -44, y -17 to 3, under a white hall with a round roof, about 9 m high.
- Trees (photograph): a broad pine about 9 m high and a bare leafy tree about 8 m outside the fence near x -45 to -38, y -28 to -34; one clipped green bush in a pot at x 37, y -17. No trees in the yard.
- The other edges of the grounds: a fence like this one along way 1462754789 (guessed; at the right end the photograph shows a grey steel gate at y -7).
- Road before the fence: asphalt, 6 m wide, from (-47, -36) over (-11, -42) to (38, -60). Red and brown high houses of West Town stand south and east of it.

Ground height at the walls, zero is the paving before the main steps:

| place (x, y) | height | |
| --- | --- | --- |
| front, left part (-14.6, -20.8) | .18 | measured (lawn) |
| front, right part (13, -20.9) | .12 | measured (lawn) |
| front, right part (22, -20.9) | .09 | measured (lawn) |
| front, by the right door (30, -20.9) | .13 | measured (lawn) |
| foot of the steps at the right door (33, -23.4) | .0 | measured |
| fence, left end (-39.9, -24.5) | .1 | measured, rough |
| fence, middle (-6, -36) | .0 | measured |
| back of the front house (0, -2) | .0 | guessed |
| second house, north side (-6, 27) | .0 | guessed |

All walls go down to -3.2.

## What still differs

- The photograph shows wet marks on single plates, cables, cameras and small signs; only the signs are there, without writing.
- Curtains and rooms are painted, not the real ones.

## Numbers

- 235,669 triangles, 7 materials, 11 pictures, 15.0 MB. Hull: 228 triangles, 20 KB.
- Builds in about 11 seconds on the processor; the check takes 5 seconds and ends with 0.
- Two builds give the same file: sha256 of `LandauSchool.glb` begins with `9ebb562adf24e014`, of `LandauSchoolHit.glb` with `8147bb5cc8a3a147`.
- The check finds a planted mistake: built without the fence it ends with 1, the outline moved by 19 m.
