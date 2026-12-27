# Long house with two gates, Azerbaijan avenue

Folder `twin-gates/`, name `TwinGates`: a five storey house of the 1950s, 146 m long: shops between round columns with carved heads, two gates two floors high, rows of balconies, carved stone ones on the third floor, round arches on the fourth, a deep cornice on brackets.

- Place: 40.374029, 49.832191, turn -108.3. x runs along the avenue to the north, y to the yard (west). It replaces the map house 222090628.
- Zero is the pavement. The height in `at` (-4.3) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 166 m away). The game's land decides.
- **Two streets of the map run through the house**, at x = -28.2 and x = 33.5. Both gates are open: 5.2 m wide and 7.9 m high at the avenue, 4.4 m wide and 4.5 m high at the yard. The hull keeps them free up to 5.2 m.
- `Glass` are the shops, `Glazing` the rooms. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/TwinGates.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/TwinGates.glb hit=<dir>/TwinGatesHit.glb
      blender -b --factory-startup -P view.py -- <dir>/TwinGates.glb <pictures> crossing street near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline 146.2 x 16.8 m with a wing of 15.4 x 18.6 m at the north end: OpenStreetMap. Five floors, eave 19.6 m: read from the photographs by the readers.
- The south end with its five rows, the first rows of the long front next to it, the shops with columns, one gate and what stands beside it: seen on the photographs.
- Places of the gates: where the two streets of the map cross the outline.

## Guesses

- The second gate looks like the first: only one is seen on the photographs.
- The order of the rows in the middle of the front (trees). The north end, the yard, the roof.
- The inner arch of the gates: on the photograph it is a smaller dark arch behind; made wide enough for a car.
- Left out: signs and posters, the lattice in the gate, the advertising board, the house's own steps to the shops.
