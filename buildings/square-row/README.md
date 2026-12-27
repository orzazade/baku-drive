# Long cream house on the square, Suleyman Rahimov street

Folder `square-row/`, name `SquareRow`: a house of four floors, 67 m long: cleaned stone with thin joints, white window frames and bands, a heavy white cornice on small blocks, iron balconies that change place from floor to floor, doors, shutters and arched shops below.

- Place: 40.381073, 49.847303, turn -18.0: the front looks south to the square and Suleyman Rahimov street, x runs to the east, y to the north. It takes the place of map house 419643267.
- Zero is the pavement. The height in `at` (-2.0) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 152 m away). The game's land decides.
- Two photos carry the front: 1171386270000942 from the west end and 4316399985037760 from the east end. Three others show only neighbours across the street.
- The monument with the green shell in front is left out, and so are the names on the shops. The lawns, the two spruces and the plane tree are in ground.json.
- `Glazing` is the flats, `Glass` the shops and the lights over the doors. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/SquareRow.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SquareRow.glb hit=<dir>/SquareRowHit.glb
      blender -b --factory-startup -P view.py -- <dir>/SquareRow.glb <pictures> square east near back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- The outline is the map's, 67.3 x 13.6 m.
- Eave 16.4 m (from the list of the game). Floors at 4.6, 8.35 and 11.95 m, windows 1.1 m wide every 2.54 m: estimated from the two photos by the height of the people and the doors; 26 windows in a row.

## Guesses

- Which windows have a balcony in the middle of the front, where trees and the monument hide it; which are shops, doors or shutters there.
- The back, the east side, the roof with its chimneys and hatches, the inside of the shops. The west side stands against a low house.
