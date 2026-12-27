# Long house with the shop arches, Nizami street

Folder `arch-row/`, name `ArchRow`: a house of the 1950s, 85 m long: tall round shop arches with stone frames in three steps, a glazed bay with a dark tin dome and three steps in one of them, four floors of rough brown stone with small stone balconies, a toothed ledge and a wide cornice.

- Place: 40.37532, 49.847337, turn -24.3: the front looks south to Nizami street, x runs to the east, y to the north. It takes the place of map house 176916821.
- Zero is the pavement. The height in `at` (-20.0) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 176 m away). The game's land decides.
- The zero is the middle of the map's corners, not of the house: the front runs from x = -21 to 63.7, the wing at the west end from -35.6 to -21.
- The east end carries the photos: from the right a small window, an arch, a small window, an arch, the bay, a big arch. The bay stands 1.5 m out on the pavement (its steps 2.4 m), 15 m from the street.
- The posters, the kiosk and the white pipes on the pavement are left out; the trees are in ground.json.
- `Glass` is the shops, `Glazing` the flats. No names, no lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ArchRow.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ArchRow.glb hit=<dir>/ArchRowHit.glb
      blender -b --factory-startup -P view.py -- <dir>/ArchRow.glb <pictures> street west bay back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- The outline is the map's: front 84.6 m, 12.2 m deep, wing 14.6 x 18.8 m.
- Eave 20.8 m (from the list of the game). Arches 4.8 to 5.8 m high, bay 4.4 m wide with its dome to 5.6 m, first windows at 7.1 m: estimated from two photos by the height of the people beside them.

## Guesses

- The middle and the west part of the foot: arches like those in the east, two house doors and one gate; which windows have a balcony; number of windows (28 in a row).
- The wing in the west with its gate, the back, the roof, the east wall behind the neighbour.
