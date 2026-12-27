# The house of Ağabala Quliyev (Murtuza Muxtarov 24, 1899)

Folder `guliyev-house/`, name `GuliyevHouse`: the town house on the corner of Murtuza Muxtarov and Tolstoy streets, now the Union of Architects of Azerbaijan.
Shown as in the photographs of 2024 to September 2026: cleaned stone, white window frames, no coolers on the wall, no wires. The street sign and the marble plate at the
corner and the two brass plates at the door are there without their writing.
Made by code; no outside texture, no photo.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GuliyevHouse.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GuliyevHouse.glb hit=<dir>/GuliyevHouseHit.glb
    blender -b --factory-startup -P view.py -- <dir>/GuliyevHouse.glb <pictures> [corner long door south portal window tower street above yard]

`build.py` also takes `gpu=OPTIX` (faster, not for the finished file), `quick` (no soft shadows), `keep=1` (hidden faces stay), `heavy=30` (which part
costs most) and the names of parts (`low ledge high towers corbels entry portal roofs`). `ground.py` writes `ground.json`. `house.py` is the whole house, on top of the files in `kit/`.

## Round 2, 27 December 2026

Shape and sizes were right already and stay. The five largest differences beside photographs of 2023 to September 2026, worst first:

1. **Stone.** Grey, as under a cloud. Now light warm beige.
2. **Windows.** All had the same blue curtains. Now cream blinds on the ground floor, white curtains above, dark small lights in the arches, and thicker white frames (`textures.py`).
3. **Niches of the towers.** The rows of cells looked like flat scales. Now drops hang from every row and throw shadows.
4. **Front door.** The opening has the steps and points of the real one, richer iron in the light, darker brown wood.
5. **The foot.** The cellar windows were half as high as the real ones (now .52 m). The marble plate and the blue street sign are at the corner, without words. `ground.json` lays the narrow pavements.

| Wall, picture values | Red, green, blue | Red less blue |
| --- | --- | --- |
| Photograph "(2024) 4", in soft light | 216 203 184 | 32 |
| Photograph of September 2026, 03, half shade | 128 111 95 | 33 |
| Model before, half shade | 104 97 90 | 14 |
| Model now, half shade | 119 108 95 | 24 |
| Model now, in the sun | 147 131 109 | 38 |

Place, turn, zero, height and room are the same as before. **The posts with a chain at the kerb are left out on purpose:** the street map draws the middle of Murtuza Muxtarov street
1.3 m from the wall (see "What the house replaces"), so in the game they could stand where cars drive.

## What stands here

- Two storeys of limestone laid in even courses with a groove between them, and two corner towers with teeth on top.
- Below, pairs of narrow windows between thin columns under arches with eleven lobes; one wider window under each tower; carved squares below the sills.
- Between the storeys a ledge with a running wave and a row of beads; under the towers it rests on pairs of stepped brackets.
- Above, round windows between columns under a carved field. Over the tower windows a niche with six rows of stalactites and a fluted shell, in a frame of carved vines.
- In the middle of the long front the door, under an oriel on four curved brackets with hanging columns; the oriel has a green tiled roof of its own.
- On Tolstoy street a second door in a horseshoe arch, carved from the ground up, and a wooden balcony with an iron rail.
- Under the cornice a row of small arches, hanging brackets and two hanging columns.

## How the sizes were found

The cameras of three photographs (the corner in 2018 and 2023, the door from the front in 2024) were worked out together from ledges, sills, corners and window
edges. What is left over is 1 to 3 picture points, 1 to 4 cm on the house. Single windows, the doors and the oriel were then read off closer photographs. The scale comes
from the length of the long front in the first model, 22.1 m; with it the first door is 1.46 m wide and the courses 25.7 cm high.

Heights above the pavement at the corner, in m: foot 0.89, sills 1.95, top of the lower arches 4.36, ledge 5.60, upper sills 6.30, top of the upper arches 8.73, row of
small arches 10.06 to 10.36, main cornice 11.68, cornice of the towers 12.30, teeth 12.6. The towers are 3.45 m wide. The corner at the crossing has 86.7 degrees.

### Where it leaves the first model, and why

| | first model | now |
| --- | --- | --- |
| highest point | 13.51 | 12.65 (the first model had taller towers; the photographs put the teeth at 12.6) |
| outer lines, foot (low x, high x, low y, high y) | -7.63, 7.57, -11.81, 11.59 | -7.68, 6.53, -12.04, 10.89 |
| front on Tolstoy street | 13.4 m | 12.3 m, measured from the corner to the end of the second door's wall |

## What is a guess

- The north side (Həzi Aslanov street). One photograph shows that the tower there is like the other one; the rest of that side repeats the windows of the long front.
- The side to the yard: plain wall with plain windows. A drawn section of the house shows a gallery there; it is not modelled.
- The roof: flat, with four chimneys. One photograph shows the top of one chimney.

## Ground

Zero is the pavement at the corner. Along Tolstoy street it falls by about 0.45 m to the second door, whose step lies at -0.42. The walls go 3.5 m into the ground.

## What still differs from the photographs

- The stalactites have one kind of cell and one kind of drop in even rows; the real ones change between two sizes and carry small crosses and flowers.
- The brackets under the cornices are plain steps; the real ones have small carved leaves. Under the tower cornice a row of little arches hangs, here small blocks.
- The panel with writing between the brackets of the oriel is left out.

## What the house replaces, and what stands around it within 60 m

OpenStreetMap has no outline of this house, only the residential area 380444874 around it. Nothing has to be taken out by its number; houses the map makes up inside
that area must stay out of the outline above.

In metres of the model, x right as seen from Tolstoy street, y to the north, zero in the middle of the house:

- **Free room:** nothing within 1.2 m of the west, south and north walls up to 5 m height, nothing within 2 m above (oriel, balcony, cornices).
- **Murtuza Muxtarov street** (west): asphalt, one way, about 7 m wide; the map draws its middle at x -9, it belongs at about x -13. Pavement of small grey
  and white slabs 1.5 m wide along the wall, with low iron posts and a chain at the corner.
- **Tolstoy street** (south): narrow, one way, asphalt 4 to 5 m wide, middle at y -16.6; pavement about 1 m wide, falling to the east.
- **Həzi Aslanov street** (north): the map draws its middle at y 11.3, right on the wall; it belongs at about y 16.
- **East:** a yard and the next houses, two storeys high, from x 6 on.
- No trees and no lawn at the house. Wires cross both streets; they are left out.

## Numbers

704,975 triangles, 6 materials, 33 MB; the hull for cars has 72 triangles. A build takes 66 s on the processor, the check 11 s.
The check ends with 0: no open edges, none of 171,349 looks ends on the back of a stone, no doubled faces, outer lines of the hull within 29 cm of the house.
