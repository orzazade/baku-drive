# House with the blue bay, Bakikhanov avenue

Folder `blue-bay/`, name `BlueBay`: the house of a bank: two high panes of glass between piers of cream stone, a curved bay of blue metal slats that rises over the roof, a blue belt and a glass top floor under a wavy white roof edge.

- Place: Place: way 282647521 of OpenStreetMap, lat 40.387019, lon 49.829694, turn 163.8 (counted as in `../first-outlines.json`), x along the avenue (to the west), y to the back (south). It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (31.6) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 481 m away). The game's land decides.
- A pedestrian strip lies before the front, the near lanes of the avenue are more than 20 m away. The bay reaches 2 m out from 11 m up, its canopy 1.7 m from 2.45 m up.
- The house next to it on the east (way 282647530) stands in the notch of the outline. The wall there has no windows.
- Materials for the night: `Glass` are the doors and the shops at the foot, `Glazing` are rooms: the high panes, the glass behind the slats, the top floor. There are no lamps.
- Name, sign and the two posters of the bank are left out: the panes are plain glass, the bay is plain.
- `ground.json`: the pavement before the front.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/BlueBay.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BlueBay.glb hit=<dir>/BlueBayHit.glb
      blender -b --factory-startup -P view.py -- <dir>/BlueBay.glb <pictures> avenue front near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline: OpenStreetMap, 25.9 m wide, 30 m deep.
- Eave 16.6 m: read from the photographs by the readers. Shop 3.2 m, high panes to 12.2 m, cream ledge, blue belt to 14.4 m, bay to 18.5 m: in proportion from 815404579408972 and 164817318882285.
- Widths on the front (pier 1.35 m, pane 6.7 m, bay 9.7 m): in proportion from 441277856968148.

## Guesses

- The ground floor: cars hide it. Doors under the bay, shop glass beside it.
- The west side, the rear and the roof: plain, no photograph.
- How far the top floor stands back (1.5 m).
