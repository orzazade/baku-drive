# Baku front kits

Each GLB contains one mesh per node at the origin. Select by the matching JSON part name. Coordinates are metres, X right, Y up, Z towards the road. A full bay includes the masonry. The shop picture sits 40 cm behind the face, other openings 25 cm. Move the bay origin 41 cm out from the existing shell and close the ends of a run. The table gives projection from the new face in `deep`. The three embedded maps and vertex colours feed one opaque material. Multiply the colour texture in linear light by COLOR_0. Use the normal and packed shade, roughness and metal maps as linear data. Wall RGB is 8-bit sRGB.

Choose one shop, door or low bay per ground slot. Stack window, balcony or wall bays starting at ground height. Keep balconies in vertical stacks. Avoid the same infill in neighbouring slots. Width scale is 0.88 to 1.12. Place top at the roofline, corner over the end pier and band, where present, at the foot of the first upper storey. Hang pieces start at their lowest point. Fit on clear masonry, shifting to a pier where necessary. The 4 × 4 far repeat uses upper storeys without signage. Repeat once per four bays horizontally and four storeys vertically.

Run `zsh -f make.zsh Soviet5` in this directory with the kit name to rebuild and inspect one kit. This uses Blender 5.3.1 and its Python with NumPy, plus the existing system Python with Pillow. Run `zsh -f run.zsh check.py Soviet5` for just the exported-file check. It checks dimensions, transforms, indexing, triangle orientation against normals, front planes, slots, images and two table layouts. It cannot infer the intended outside of every decorative surface. Review the contact sheets too.

Measured pieces give the bounds after reload. Comparison plates show the pieces at 4 and 15 m and a 24 m wide test frontage at 8 and 30 m. Eye height is 1.4 m. The figure is 1.75 m tall. The kerb, pavement, backing block and figure only appear in the test. The last three thumbnails on each road plate are the unlit far maps. See [photo credits](SOURCES.md).

The Tower table marks arched windows with `last: true`. Reserve them for the last floor. Keep a given stack's balcony footprint aligned. Continuous bands and roof edges deliberately repeat.

## Rich houses of 1935 to 1958 (kit Stalin)

`rich.py` makes the pieces, `bodies.py` the closed bodies they consist of. `high` in the table is the height of a piece where the role alone does not tell it.

| Role | Parts | How to lay them |
|---|---|---|
| `eyvan foot`, `eyvan`, `eyvan top` | `StalinEyvanFoot`, `StalinEyvan`, `StalinEyvanTop` and the same with `B` | Full bays, wall and window included. One column of the house: foot, any number of `eyvan`, top. Keep one look (`B` or not) in a column. The foot without `B` is an arch in the wall with brackets, the one with `B` grows out of the wall and may stand right above the ground floor. The other balconies stay out of the two bays beside it where that is possible. |
| `top` | `StalinCrown`, `StalinCrownB`, `StalinCrownC` | One crown for a whole house, never mixed: they do not meet each other. B and C are 2.4 and 1.95 m high, of which the railing is 1.0 and 0.8 m. |
| `top corner` | `StalinCrownCornerB`, `StalinCrownCornerC` | Origin: the end of the run, on the face. It fills the 41 cm to the corner and turns; its other joint is the plane 41 cm behind the face, where the run of the other street begins. Closed on both sides, so it also ends a run without a neighbour. Not stretched. At the left end the same piece: turned -90° about Y, origin at (left end - 0.41, roof, -0.41). |
| `gate` | `StalinGate` | One bay, ground floor and first floor (8.3 m). Nothing else in these two slots, no `band` on it. Not for driving through: the passage is drawn within 40 cm. |
| `arcade` | `StalinArcadeA`, `StalinArcadeB` | Ground bays in a row of three or more of one kind; half a pier on every joint. Their ends are closed. The shop picture is 40 cm behind the face, the front stands out up to 40 cm. |
| `turret` | `StalinTurretA`, `StalinTurretB` | Origin: the middle of the foot, on a flat roof. Foot 4.4 m square with its step, A four-sided, B eight-sided. Keep the middle 3 m or more behind the face, and set it on a base where the railing hides too much. |

`layout.rich(table, 'B')` is a front of 8 bays and 6 floors with all of it. `front.py` renders it on the graphics card from 8 and 30 m, `check.py` also looks for open bodies, bodies turned inside out, two faces in one plane and joints that are off by more than 1 mm. `plant.py` plants three such mistakes and must see each one refused.

On a Linux laptop there is no zsh, no Pillow and no Arial. There `python3.13 -B legion.py build.py Stalin` (Blender's own Python), then the same with `far.py` and `check.py`, makes the same shapes with plain stand-ins for shop signs and shelves. The file for the game comes from the computer.

## Catalogue

All pieces in one picture with measured dimensions in the tables below. The glass kit uses the research sheet’s range of 6 to 20 storeys. Its maintenance ledges and fittings are optional. Leave the main office elevations clear of domestic equipment.

| Kit | Placement | Measured parts | Inspections | Road comparison |
|---|---|---|---|---|
| Soviet5 | JSON | 26 | 4 and 15 m | 8 and 30 m |
| Tower | JSON | 24 | 4 and 15 m | 8 and 30 m |
| Stalin | [JSON](Stalin.json) | 38 | 4 and 15 m | 8 and 30 m |
| Yard | JSON | 25 | 4 and 15 m | 8 and 30 m |
| Soviet9 | JSON | 25 | 4 and 15 m | 8 and 30 m |
| Glass | JSON | 21 | 4 and 15 m | 8 and 30 m |

Each kit also has `_Far_Color.png`, `_Far_Normal.png` and `_Far_Shade.png` beside its GLB. After rebuilding all six, run `/usr/bin/python3 -B sheets.py all` to refresh the combined picture and `zsh -f run.zsh check.py` to verify all exports.
