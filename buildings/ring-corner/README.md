# Yellow flats at the ring road crossing, Asad Ahmadov street

Folder `ring-corner/`, name `RingCorner`: a long house of fourteen floors, yellow plaster with round terracotta balconies, a slanted end to the crossing with a rounded corner and two storeys of blue glass, a deep blind strip with small stair windows, and a block four floors higher at the north end.

- Place: 40.38969, 49.78659, turn -92.3: the front looks east to the yard and Asad Ahmadov street, x runs to the north, y to the west (the ring road). It takes the place of map house 375701332.
- Zero is the pavement. The height in `at` (157.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 1406 m away). The game's land decides.
- The zero is far from any other house of the list, so its height is less sure than usual.
- The low car wash and the garden walls in front of it are not built.
- `Glazing` is the flats and the upper storey of blue glass, `Glass` the shops under it. No names, no lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/RingCorner.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/RingCorner.glb hit=<dir>/RingCornerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/RingCorner.glb <pictures> street crossing near ring sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- The outline is the map's, 72 m along the ring road, the block 19.3 x 40 m; the bays, the strip and the round corner inside it are from the photos.
- Eave of the long house 45.6 m, with its edge 46.5 m; block 58.2 m, with its edge 59.1 m: from the list of the game (46 and 58 m) and the floors counted in the photos, 3.15 m each. The map says 12 levels, the photos show more.

## Guesses

- The long side to the ring road and the north side (no photo; same kinds of windows and balconies), which balconies are glazed, the place of the coolers, the roofs, the ground floor on the yard behind the walls.
