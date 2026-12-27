# Hospital tower, Hasan Aliyev avenue and Khan Shushinski street

Folder `hospital-tower/`, name `HospitalTower`: a hospital of eleven floors. White square tiles, a round corner of brown glass from the foot to the roof between two white pillars, two brown glass strips on the side street, a narrow strip of dark glass on the avenue with a white porch under it, brown bands and small windows in pairs.

- Place: 40.399016, 49.83546, turn 163.9: x runs along the avenue to the west, the front looks north to the avenue, the left side east to the street. It takes the place of map house 304127235.
- Zero is the pavement. The height in `at` (39.6) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 1287 m away). The game's land decides.
- The big sign at the round corner and the letters over the doors are a real name; both are left out and the glass goes on behind them.
- `Glazing` are the rooms on the floors, `Glass` the two entrances. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/HospitalTower.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/HospitalTower.glb hit=<dir>/HospitalTowerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/HospitalTower.glb <pictures> crossing avenue near above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- The outline is the map's, its corners made into one smooth curve.
- Eave 40 m (given, about) in eleven floors of 3.55 m, four rows of tiles to a floor: counted in the photos.
- Order and widths of the white and brown parts: from three photos, within about half a metre.

## Guesses

- Everything over about the seventh floor (the photos are cut there): the same goes on to a plain white edge. The back and the side to the green tower, the roof, the shape of the two porches, how the brown bands repeat.
