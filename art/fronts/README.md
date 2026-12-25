# Baku front kits

Each GLB contains one mesh per node at the origin. Select by the matching JSON part name. Coordinates are metres, X right, Y up, Z towards the road. A full bay includes the masonry. The shop picture sits 40 cm behind the face, other openings 25 cm. Move the bay origin 41 cm out from the existing shell and close the ends of a run. The table gives projection from the new face in `deep`. The three embedded maps and vertex colours feed one opaque material. Multiply the colour texture in linear light by COLOR_0. Use the normal and packed shade, roughness and metal maps as linear data. Wall RGB is 8-bit sRGB.

Choose one shop, door or low bay per ground slot. Stack window, balcony or wall bays starting at ground height. Keep balconies in vertical stacks. Avoid the same infill in neighbouring slots. Width scale is 0.88 to 1.12. Place top at the roofline, corner over the end pier and band, where present, at the foot of the first upper storey. Hang pieces start at their lowest point. Fit on clear masonry, shifting to a pier where necessary. The 4 × 4 far repeat uses upper storeys without signage. Repeat once per four bays horizontally and four storeys vertically.

Run `zsh -f make.zsh Soviet5` in this directory with the kit name to rebuild and inspect one kit. This uses Blender 5.3.1 and its Python with NumPy, plus the existing system Python with Pillow. Run `zsh -f run.zsh check.py Soviet5` for just the exported-file check. It checks dimensions, transforms, indexing, triangle orientation against normals, front planes, slots, images and two table layouts. It cannot infer the intended outside of every decorative surface. Review the contact sheets too.

Measured pieces give the bounds after reload. Comparison plates show the pieces at 4 and 15 m and a 24 m wide test frontage at 8 and 30 m. Eye height is 1.4 m. The figure is 1.75 m tall. The kerb, pavement, backing block and figure only appear in the test. The last three thumbnails on each road plate are the unlit far maps. See [photo credits](SOURCES.md).

The Tower table marks arched windows with `last: true`. Reserve them for the last floor. Keep a given stack's balcony footprint aligned. Continuous bands and roof edges deliberately repeat.

## Catalogue

All pieces in one picture with measured dimensions in the tables below. The glass kit uses the research sheet’s range of 6 to 20 storeys. Its maintenance ledges and fittings are optional. Leave the main office elevations clear of domestic equipment.

| Kit | Placement | Measured parts | Inspections | Road comparison |
|---|---|---|---|---|
| [Soviet5](Soviet5.glb) | [JSON](Soviet5.json) | 26 | 4 and 15 m | 8 and 30 m |
| [Tower](Tower.glb) | [JSON](Tower.json) | 24 | 4 and 15 m | 8 and 30 m |
| [Stalin](Stalin.glb) | [JSON](Stalin.json) | 23 | 4 and 15 m | 8 and 30 m |
| [Yard](Yard.glb) | [JSON](Yard.json) | 25 | 4 and 15 m | 8 and 30 m |
| [Soviet9](Soviet9.glb) | [JSON](Soviet9.json) | 25 | 4 and 15 m | 8 and 30 m |
| [Glass](Glass.glb) | [JSON](Glass.json) | 21 | 4 and 15 m | 8 and 30 m |

Each kit also has `_Far_Color.png`, `_Far_Normal.png` and `_Far_Shade.png` beside its GLB. After rebuilding all six, run `/usr/bin/python3 -B sheets.py all` to refresh the combined picture and `zsh -f run.zsh check.py` to verify all exports.
