# National Library on Khagani street

The library named after M. F. Akhundov, by the architect Mikayil Useynov, opened in 1960: a tall block with three great arches, open arcades with fifteen statues, light limestone in small blocks.
Built as in photographs of January 2026, without the flag, the ATM box, the kiosk, the billboard and the spotlights. The words over the arches, "Milli Kitabxana" (National Library), stay: it is a public house, no shop.

| File | What it does |
| --- | --- |
| `build.py` | makes `NationalLibrary.glb` and `NationalLibraryHit.glb`; names of parts as words make only those (`middle left right rear tops`) |
| `shape.py` | the solved numbers |
| `house.py` | walls, arcades, porch, stairs, roofs, hull |
| `figures.py` | the fifteen statues (their clothes are in `kit/clothes.py`) |
| `textures.py` | makes `textures/`: blinds, curtains and dark rooms behind the panes |
| `view.py` | pictures from the photographers' spots and from the street |
| `check.py` | the numbers for `kit/check.py` |

Place and turn stay as in `first-outlines.json` (`at` 292.0, 463.8, -15.1, turn -24.1). The front looks to -y, to Khagani street; +x is Rashid Behbudov street, +y Nizami street.

## Sizes

Two photographs of 2026 (front, crossing) and one of the 1960s from a roof were solved together; what they share agrees within 20 to 30 cm. Zero is the pavement before the stairs.

**What was wrong in the first model.** It is a plain block of one height, 26.1 m. Right is:

| | metres |
| --- | --- |
| Tall block | x 5.54 to 39.12, y -30.22 to -12.40, lip of the cornice 23.99, edge of the roof 24.55 |
| Great arches | middles x 14.86, 22.27, 29.63; 5.70 wide, tip 17.05; the wall stands .62 behind the corner piers |
| Porch | floor 2.10, back wall y -24.80 |
| Stairs | 14 steps, lowest edge y -35.10 (the first model: -37.4), x 6.3 to 38.75 |
| Wings and pavilions | plane of the front y -29.08, lip 18.54, edge of the roof 19.19 |
| Left arcade | seven arches, 4.02 apart, floor of the arcade 7.87, tips 15.64 |
| Left end | x -28.40 to -22.70, 1.1 m further forward |
| Pavilions on the right | out to x 48.18 (the map: 46.8); front one y -29.08 to -15.43, back one y 14.95 to 28.60 |

Where the back pavilion begins is the least certain number: the photographs alone give y 11.3, the map 15.8. With 14.95 it is as deep as the front one, and the photographs fit almost as well.

## Colour

Mean colour in linear light, red green blue. All photographs were taken under a white or pale blue sky; a white car in them comes out bluish (.37 .42 .47), so the stone is a little warmer than it reads.

| | photograph | model |
| --- | --- | --- |
| Limestone | .30 .31 .31; .32 .32 .31; .50 .49 .46 | .44 .39 .32 on average, blocks from grey to ochre |
| Its ochre blocks | .44 .39 .29 | .43 .34 .20, one in sixteen |
| White rings of the arches | 1.3 to 1.5 times the wall | .60 .57 .49 |
| Statues (cement) | .16 .18 .20 in the shade; .32 .33 .34 | .215 .222 .220 |
| Granite foot | .041 .020 .020 | .086 .031 .023 |

## What stands and lies within 60 m

For the map, in metres of the model.

- **Replace** OSM way 177428532. **Leave** 286020256 (row with the Song Theatre, five storeys, x -94 to -28, y -34 to 7; it touches our left end), 179120750 (Youth Theatre, x below -49, y 1 to 30; it touches the back wing) and 172754961, 172754960 across Rashid Behbudov street.
- **Streets:** Khagani street y -46 (its kerb at about y -37), Rashid Behbudov street x 66, Nizami street y 42 to 44, for people on foot, laid with paving stones. A car park x 50 to 58, y 30 to 54. Sahil garden begins south of y -55.
- **Free room:** the stairs reach to y -35.1, the pavement needs 2 m more. Nothing may stand between x 6 and 39 there. Cars can climb the stairs as far as the porch in the hull; if they shall not, set posts.
- **Paving:** grey concrete slabs on the pavements of Khagani and Rashid Behbudov street, 10 to 18 m wide at the crossing.
- **Trees seen in the photographs** (bare in January, small leaves in summer). Measured to about 2 m: on the pavement of Khagani street at x -4, 7, 38 and 47, y -37, with more of the same row to the left; on Rashid Behbudov street at (54, -25) and (48, -4), with more up to the back pavilion (these guessed). A dark conifer, 9 m high, at (51, -15), low evergreen bushes behind it.
- **Things:** black street lamps with one or two bell shaped heads, about 7 m high, one at (35, -37), one at (47, 0). The kerb of the crossing is at (58, -36), a black iron rail with gold tips stands along it, a kiosk with a brown tin roof behind it at about (50, -36). Between the side wing and the street stands the bronze monument of the singer Rashid Behbudov with open arms, on a red granite block; its exact spot is unknown.

Ground round the walls:

| x, y | height | |
| --- | --- | --- |
| 22, -36 foot of the stairs | 0 | measured (this is zero) |
| 28, -55 street before the front | -.25 | measured (from the photographer's eye) |
| 48, -30 corner of the pavilion | 0 | measured |
| 79, -57 crossing | -1.1 | measured (from the photographer's eye) |
| 48, -16 | 0 | guessed |
| 40, 0 side wing | 0 | guessed |
| 48, 28 back corner | 0 | guessed |
| 20, 33 Nizami street | 0 | guessed |
| -25, -31 left end | 0 | measured within .3 |
| -10, 0 court | 0 | guessed |

All walls go 3 m deeper, so the land may differ by that much.

## What still differs

- **No photograph** shows the side on Nizami street or the court. The side wing's order goes on there, with a door in the middle; two arches without statues close the back pavilion. The outline is the map's.
- The roofs are seen only in the photograph of the 1960s and at a flat angle; the slopes over the hall in the middle are guessed, their dark metal too.
- The statues are sculpted by eye: posture, clothes, hats, beards and what they hold are right, the faces are only like. The plates under them carry marks, no readable names.
- The carving of the capitals shows the zigzag with curls of the photographs, but coarser: 3 cm a step.
- Behind the middle side arch and the last one the photographs show arched windows; the doors under them are guessed.
- The dark spots under the pipes and the cables are left out.

## Numbers

1,212,815 triangles, 7 materials, 58.6 MB. Hull: 192 triangles, 17 KB. A build takes about 3.5 minutes on the processor, the check 40 s.
Two builds on a Linux laptop gave the same file (sha256 491086d7a461...; hull f6d23d2bef7a...). `check.py` ends with 0 on it.
On a model without the right side (`build.py -- middle left rear tops`) it ends with 1: the outline has moved 9.4 m, 6,733 edges are open, only 7 of the 15 statues stand.
