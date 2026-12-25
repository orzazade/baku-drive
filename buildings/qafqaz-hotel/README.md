# Hotel on Tbilisi prospekti

Qafqaz Baku City Hotel and Residences: 16 floors in white panels and blue glass. On the left a tower with a round bay, two arched roofs, and a glass drum in a steel frame on top. In the middle a glass front in three curved tiers. On the right a white wall that climbs in three steps.
Built as in the hotel's own photographs. They carry no date; the pages showed them in 2026. The name boards, the shop signs and the adverts on the tower are left out.

| File | What it does |
| --- | --- |
| `build.py` | `out=<folder>/QafqazHotel.glb`, the hull is written beside it; words make only those parts: `glass_front ground_floor steps dark_rooms rear round_bay tower west portal crown` |
| `shape.py` | the solved numbers and the colours |
| `house.py` | the house |
| `textures.py` | makes `textures/`: 32 rooms behind blue glass and the smooth panel. Paving is that of `../city-hall/textures/` |
| `view.py` | pictures from the three photographers' spots (`D` day, `N` dusk, `E` dusk from the front left) and our own |
| `check.py`, `lines.json` | the numbers for `kit/check.py` |

## Is this the right house?

Yes. OpenStreetMap calls way 219114202 "Qafqaz Baku City Hotel & Residences", 16 levels. The hotel's photographs show that name beside the door and this house above it. The neighbours fit as well: the avenue in front, and on the left the two towers of flats that the map has as 217931812 and 217931816.

## Place

At **-2159.0, 2907.7**, turn **32.6**: the first guess is right. The front, -y, looks south-south-west to Tbilisi prospekti.
The zero is the floor before the entrance. The height of 73.5 is still the guess; no photograph gives a height above the sea. The street lies about .6 under the zero, so if the map has the street there, set the hotel .6 higher than the street.

## Sizes

Two large photographs were solved together with the outline of the map: mean error 1.8 pixels in pictures 4000 wide. The third one, 773 pixels wide, fits within 2.7.

| | metres |
| --- | --- |
| Outline | x -36.5 to 36.5, y -15.85 to 15.9; the back is at 13.4 for x over 30 |
| Floors | 3.39 high, white bands at 4.25 + 3.39 k |
| Tower | x -36.5 to -19.9; tops 53.4, 58.8 and 65.4, each step further back (y -15.85, -12.2, -8.3) |
| Round bay | x -32.8 to -23.65, bulges to y -17.6, top 49.2 |
| Arched roofs | tips 55.25 and 61.25, middle 57.4 and 63.45, front at y -15.95 and -12.95 |
| Steel frame, drum, mast | 70.6, 74.5, 80.75 |
| Glass, first tier | y -10.2 on the left, bent back to -3.3 at x 29.3, top 38.5 |
| second tier | y -8.35, to x 21.95, top 44.75 |
| third tier | y -7.1, flat, to x 10.5, top 58.7 |
| White wall | y -3.35; tops 59.4, 52.6, 45.7, steps at x 21.8 and 30 |
| Bay in the west | y -12.3 to 10.2, bulges to x -37.8, from 3.9 to 44.9 |

## Colour

Mean colour in linear light, red green blue, the same patches in photograph `D` and in the picture of the model from the same spot.

| | photograph | model |
| --- | --- | --- |
| White panels in the sun | .56 .57 .56 | .51 .55 .67 |
| Glass front, left, with its bands | .098 .144 .199 | .095 .130 .207 |
| the glass alone (darker half) | .014 .061 .128 | .017 .047 .112 |
| Glass front, right, darker half | .014 .037 .066 | .014 .034 .077 |
| Third tier, darker half | .003 .037 .107 | .020 .058 .140 |
| Round bay, darker half | .014 .041 .079 | .018 .047 .107 |
| Shops, darker half | .006 .012 .017 | .035 .049 .064 |

The sky of the test picture is bluer than that of the photograph; it colours the panels. The glass of the shops is lighter than in the photograph, where cars and trees darken it. At dusk the same glass turns turquoise in photograph `N`; the model keeps the blue of the day.

## What the map needs within 60 m

In metres of the model.

**Replace** OSM way 219114202.
**Leave** the towers of flats 217931812 (x -92 to -57, y -25 to 0) and 217931816 (the same x, y 20 to 45).

- **Avenue:** Tbilisi prospekti 211744873, y -26 to -48, with the side road 177644390 (y -47 to -32) and the link 75096414 (x 21 to 39, y -66 to -26). Dark asphalt. Cars stand at right angles to the shops, y about -17 to -22, x -18 to 34, straight on the asphalt.
- **Service roads:** 1416290101 (x -40 to 49, y -4 to 23) and 377582107 (x 15 to 60, y 30) behind the house, car park 304131094 (x 41 to 70, y -5 to 89).
- **Pavement:** the floor before the door and the shops with its steps belongs to the model; it ends at y -20.8 before the tower and 2.6 before the shops. Left of the tower pale slabs to x -45, then a low wall of dark stone, about 1.2 high, and flagpoles near x -50, y -10 (estimated from photograph `D`).
- **Keep free:** x -36 to -20, y -26 to -21 before the entrance, and the strip y -26 to -13 before the shops.
- **Grass:** the island in the avenue 307646418 (x -18 to 19, y -59 to -33), lawn, also 220010389 and 75096404.
- **Trees seen:** one big broad tree on the island, about 14 m high, right of the middle of the house (x about 5, y about -50, estimated); one clipped-looking bush 2 m high on the lawn, further left; one large tree at the right edge of photograph `E`, x about 40, y about -35. Two small trees in pots before the shops at the right end.

Ground round the walls, over the zero:

| x, y | height | |
| --- | --- | --- |
| -28, -16 before the door | 0 | measured (zero) |
| -28, -21.5 street before the entrance | -.6 | measured within .2 |
| 5, -16 street before the shops | -.6 | estimated, cars hide the kerb |
| 36.5, -3.4 right corner | -.1 | measured within .3 |
| -37, -14 left corner | -.3 | estimated from photograph `E` |
| -36.5, 0 west side | -.3 | guessed |
| -36.5, 16 | 0 | guessed |
| 0, 16 back | 0 | guessed |
| 36.5, 13 | 0 | guessed |

All walls go 3 m below the zero.

## What is guessed or differs

- **Back and east side:** no photograph. The same panels and windows as on the white wall in front.
- **West side:** seen only at a flat angle in photograph `E`: the long bay and the steps above it are measured, the windows above the bay and behind it are guessed.
- **Roof:** the terrace on the long part, its glass hall under a bent roof and the way they meet the tower follow two photographs taken up there; the length of the hall and the machines on the steps are ours. Tables and chairs are left out.
- **Canopies** are plates of grey-green paint, not clear glass: nothing in the model is see-through.
- The lamps on the piers do not shine.

## Numbers

| | triangles | materials | file | hull |
| --- | --- | --- | --- | --- |
| QafqazHotel | 206,482 | 7 | 15.6 MB | 980 |

Built twice, the same file both times, and `check.py` ends with 0. Given another house (`ScienceLibrary.glb`), the check fails as it should: the outline is 18 m off.
