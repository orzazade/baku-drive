# Park Bulvar

Shopping mall on the boulevard, 2010. White stone walls with dark lines, four curved metal roofs, a glass egg at each end, a glass vault between white fins on the avenue side, curved terraces on the sea side.
Built as it stands in the photographs of 2012 to 2017, without its name and without shop names: a plain pale board stands where the letters were.

| File | What it does |
| --- | --- |
| `build.py` | makes `ParkBulvar.glb` and `ParkBulvarHit.glb` |
| `shape.py` | the solved numbers: eggs, sections of the roofs, fins |
| `mall.py` | every part of the mall, and the hull |
| `textures.py` | makes `textures/`: rooms behind the panes, green and pale panes, white slabs |
| `view.py` | pictures from the photographers' spots and from the street |
| `check.py` | the numbers for `kit/check.py` |

Place and turn stay as in `first-outlines.json` (`at` 629.2, 90.4, -24.4, turn -23.4). In the file x runs along the building to the east-north-east, +y looks to the avenue, -y to the sea.

## Shape

Three photographs were solved together: 2012 from the avenue, one from the garden in the south-west, 2017 from 680 m away. The map gave the length and the round end in the south-east.

**What was wrong in the first model.** It was a box of 148.6 x 60.4 m and 30 m high with the same front on both sides. Right is:

| | metres |
| --- | --- |
| Length and depth | 163.8 x 65.2 by the map; the walls stand at 32 from the middle, the terraces reach 34.3 |
| Glass eggs | middle at (67.1, 13.4) and (-67.1, -13.4), radius 11.6 at the foot, top 25.6 |
| Big fins | 28.0 high, on the avenue at x 33 and -9.7, on the sea side at -33 and -4 |
| Curved roofs | 25.3 at the fins, 20 to 22 at the free ends |
| White walls | courses of 2.42 from 2.6 up; four of them (12.3) under the long roofs, five (14.7) under the short ones |
| Glass vault on the avenue | 27 wide, from 11.3 to 25.3 |
| Terraces on the sea side | floors at 11.05 and 16.0, 28 wide |

The house is nearly the same after half a turn, so the hidden half of a pair is taken from its twin. The ends differ: the south-east roof is short and stands on a round body with a wide terrace (map and the avenue photograph), the north-west one is long and stands on a sharp body that leans outwards.

## Colour

Measured in the photographs. From the garden, sun from the front: white stone (209, 220, 224), roof (172, 191, 194), glass of the eggs (94, 143, 166) and (78, 139, 161), its brightest panes (210, 240, 249), terrace edges (144, 176, 183), dark glass beside the egg (39, 77, 86). From the avenue, against the sun: roof (225, 219, 215) where it shines, vault (149, 179, 190), white fin in the shade (63, 72, 86).

## What stands and lies within 60 m

For the map. Zero is the paving round the house.

- **North (avenue side):** paving about 8 m wide before the wall, then a long parking lot with two rows of cars under pines and plane trees, then a pavement and Neftçilər avenue, many lanes wide. The way in under the vault needs a free paved court, about 30 m wide.
- **South (sea side):** a raised lawn with a low wall of rough stone along the house, cone-shaped conifers in a row, then grey block paving, beds of red, white and violet flowers with grey stone kerbs, weeping conifers, plane trees, wooden benches, waste bins. The promenade and the sea lie about 100 m from the house.
- **West:** a wide paved court before the glass door at the foot of the egg, a row of clipped cypresses at the corner of the white wall.
- **East:** by the map a round edge; I found no photograph. Grey paving and trees are a safe choice.
- **Lamps:** black posts in the old style, about 8 m, three round lamps each, on the avenue and along the garden.
- **Ground:** level all round the house; the first `at` puts it at -24.4 and the Hilton across the avenue at -13.2. By the photographs the Hilton stands only 3 to 6 m higher, so one of the two heights is likely wrong.

## What still differs

- Guessed, because no photograph shows it: the south-east round body, the east door, the flat roof in the middle with its machines, the left part of the sea side.
- The photographs show the frame inside the eggs through the clear panes; here the panes are closed.
- No letters, no parasols and curtains of the restaurants on the sea-side terraces, no lamps in the ground.

## Numbers

390,031 triangles, 7 materials, 27.3 MB, hull 464 triangles. The build takes about 20 s on a Linux laptop (processor, 6 threads) and 0.8 GB of memory; the check 11 s. Two builds give the same file.
Outer lines in the file, x then y: foot -80.1 to 81.5 and -32.0 to 35.0; with the roofs -85.5 to 81.5 and -34.9 to 35.3. Highest point 28.0.
