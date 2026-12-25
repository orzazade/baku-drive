# Baku openings

Select a node from [Openings.glb](Openings.glb) by matching the reader's `of`, `frame` and `top` to [parts.json](parts.json). Each node has one mesh. Measurements lists every name, size, depth, projection, material count and triangle count after reload.

Place the origin at the middle of the hole's lower edge on the wall face. X goes right, Y up and Z towards the street. Scale X and Y by the measured size divided by the nominal size. Leave Z unchanged. The shell should end at the rectangular hole. Each insert includes its own returns and backing. Adding returns to the wall too causes overlapping faces. The top corners of arches and the reveals take the building colour through `TintWall`. The frame colour is fixed. Use linear vertex colour and the three embedded maps. `GlowPane` marks opaque glazed areas for night lighting.

The 49 window inserts include A and B room alternatives for each ordinary flat window. The 13 doors include the gates and yard passages. The 14 shop parts include the entrances and shutters. Shop A shows clothes, B groceries and C a café. The round shop uses the café. Bars and blinds overlay a window at the same origin and scale. They need no extra hole.

Run `zsh -f make.zsh` here to rebuild, reload and render. This uses Blender 5.3, its bundled Python and NumPy, and system Python with Pillow. Run `zsh -f run.zsh check.py` to check the exported file alone. The checker verifies winding against normals, front coverage and reveal orientation. Inspect small hardware by eye.

All 82 parts are shown with a 1.75 m figure. The paired views use a 1.4 m camera 4 m and 15 m from the wall. The 12 m trial wall has 15 stretched openings on three floors at 6 m and 20 m. The wall, pavement and figures only appear in the renders. See [photo credits](SOURCES.md).
