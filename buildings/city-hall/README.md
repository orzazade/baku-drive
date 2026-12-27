# Baku City Hall (Bakı Şəhər İcra Hakimiyyəti, the old Duma)

Folder `city-hall/`, name `CityHall`. İstiqlaliyyət street 4, 1900 to 1904, architect Józef Gosławski. Everything is made by code; no outside texture, no photo.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/CityHall.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/CityHall.glb hit=<dir>/CityHallHit.glb
    blender -b --factory-startup -P view.py -- <dir>/CityHall.glb <pictures> [street driver door under windows wing corner tower lantern side back behind above]

`build.py` also takes `gpu=OPTIX` (faster, not for the finished file), `quick` (no soft shadows), `heavy=40` (which part costs most), and names of parts (front porch tower sides back lines roofs).
`hall.py` is the house, `garden.py` the beds and the railing, `ground.py` writes `ground.json`, `textures.py` paints the pictures again. The carving (lions, satyrs, dragons, arms, capitals, garlands) is in `kit/baroque.py`.

## Round 2, 26 Dec 2026

- **The roof is blue-grey.** Its colour was neutral (red, green and blue alike) and the game's warm sun made it beige; the test pictures did not show it, because their deep blue sky lies on every
  flat thing. Now the sheets themselves are blue-grey, the fish scales stand out more, and the low roofs over the side wings are a little greener, as seen from above. The walls are as they were.
- **The garden strip** (`garden.py`, after the photographs of September 2024): a stone kerb, a clipped hedge .56 m high at the street, a second one .84 m high behind it, round bushes
  between, loose evergreens at the wall. Conifers and small trees come from `ground.json`.
- **The black railing and the old plane trees stand across the street**, not before the garden: `Baku City Hall building 15.jpg` shows it. The railing is built at y -58.35, from x -17.6 to 46; its
  bars go on .9 m below zero, if the street lies lower there. The plane trees are in `ground.json`.
- Hedges and railing are in the hull. `check.py` holds the house by its walls from 3 to 5 m, which are those of round 1 to the centimetre.

| Roof, screen numbers | Red, green, blue | Blue against red |
| --- | --- | --- |
| Photograph 2024 (`202409 (5)`), evening | 154, 165, 169 | +15 |
| Photograph `Building of The Executive Power`, light cloud | 160, 185, 197 | +37 |
| Before, test picture | 141, 150, 176 | +35, all of it from the sky |
| Now, test picture | 152, 161, 181 | +29 |
| Colour of the sheets, linear (times the picture, about .60) | .575 .632 .705, was .735 .735 .73 | |

## What stands here

- Three floors of pale limestone. Ground floor of blocks with sunk joints, above it a ledge with small teeth.
- Red brick only between the windows of the two upper floors: on the front, on the sides of the middle part and on the four corner pavilions. The long sides and the back are plain stone.
- The middle part stands 4.1 m before the wings. Before it the porch, 6.3 m deep and 8.1 m wide, on two floors: open arches to the street and to both sides. People walk through under it.
  Above the arches a round balcony on each of the three sides, and a second, taller arch with columns, winged dragons in the corners and the city arms with three flames beside it.
- On the porch the tower: clocks on four sides, an open lantern with eight sides, a zinc dome, a flagpole (its flag is `FlagSmall.glb`, flag-pole/places.json).
- First floor windows with columns, a curved gable and carved arms; one plate has the year 1870, the year of the law that gave the towns their councils. Lions' heads and satyrs carry the main cornice.
- Steep zinc roofs with scales and round windows, a dormer with arms on each corner pavilion, a rail of balusters along the wings.

The task list said vases on the roof. No photograph shows any: there are low blocks with garlands instead.

## How the sizes were found

The cameras of the photographs were worked out from points on the house; a few pixels are left over. The plan that comes out agrees with the street map within 10 cm.
Heights in m: window sills 3.30, joints end at 6.28, ledge 7.0 to 7.74, columns 8.7 to 11.9, second floor windows 14.0 to 16.44, cornice top 18.6, rail 19.97, roof of the wings 23.6, of the corners 25.05,
of the middle 26.1, clock 22.88, lantern 27 to 32.4, top of the dome 37.5, flagpole about 42.

Other than in the first model, because the photographs and the map show it:

| | first model | here |
| --- | --- | --- |
| porch, how far out (y) | about 2.5 m before the middle part, to -36.4 | 6.3 m before it, wall at -38.83; closed box there, open arches here |
| backs of the wings (y) | 26.4 right, 32.3 left | 25.2 right, 31.0 left |
| middle part (y) | -33.83 | -32.54, from the photographs |

The foot of the long sides stands where it stood, at x -39.80 and 39.80.
The hull leaves the three arches of the porch open; a car fits through the one to the street (3.3 m wide).

## Colours

Measured as light sent back (0 to 1), from sunlit walls in daylight photographs. Stone .735 .625 .465: red to green 1.18 and blue to green .74 in the model, 1.12 to 1.18 and .73 to .74 in the photograph.
Brick is .39 to .44 of the red, .15 to .21 of the green and .16 to .22 of the blue of the stone beside it in the test pictures, .46 .18 .17 in the photograph of 2024. It is dark red, the roof blue-grey (round 2), wooden frames red-brown, clock faces pale green-blue. The rough band round the feet of the porch (1.9 to 2.6 m) is grey with soot.

## What stands and lies within 60 m

For the map. Zero is the pavement at the front. x runs right along the front, y to the back.

- **Front:** between the wings and the street a bed 6 to 10 m deep with a low stone edge; the hedges reach to the kerb at y -39, there is no pavement before them (2024).
  The bed stops at the porch. Under the porch and to both sides of it flat grey paving.
- **y -40.5 to -57.5:** İstiqlaliyyət street, smooth dark asphalt, three lanes one way, white dashes. No parked cars in the newer photographs.
- **Beyond the street:** pavement with a black iron rail along the kerb and tall plane trees; they hide the upper floors from there.
- **Lamps:** black iron posts about 7 m high in the old style, each with two round white lamps hanging from curled arms; one before each wing, near the kerb.
- **Right (x 41 to 52):** pavement with a strip of dull red paving, then a side street with parked cars. Beyond it trees and the park with palms at the metro station; behind it the Old City wall.
- **Left (x -41 to -48):** a narrow service road, then a stone house of about the same height.
- **Back:** a yard between the wings, plain asphalt. No photograph of it.
- **Not there:** no steps up to the porch, no fence before the garden, no statues, no vases.

## What still differs

- The two iron lamps before the wings are not in the model (street furniture of the map). The seams of the low roofs over the side wings are missing; one sees them only from above.
- The back and the court are a guess: plain stone, three rows of windows, as the map outlines them.
- The carved arms over the first floor windows are of six kinds, taken from the photographs; which one hangs over which window is not known everywhere.
- The rooms behind the panes are painted pictures.

## Numbers

1,246,535 triangles, 9 materials, 54.8 MB, hull 276 triangles. The build takes about 85 s on a Linux laptop (processor, 6 threads) and 1.5 GB of memory; the check 18 s.
