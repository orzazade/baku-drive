# Palace house with a gate arch, Heydar Aliyev avenue

Folder `gate-palace/`, name `GatePalace`: a new house in the old style round a yard: eight floors, nine in the middle over the gate, shops, a row of round arched windows, pairs of open loggias with stone rails, pilasters, cornices on brackets, glazed corner bays.

- Place: 40.398565, 49.875619, turn 141.9. x runs along the avenue to the south-west, y to the yard (south-east). It replaces the map house 1063722180.
- Zero is the pavement. The height in `at` (19.3) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 753 m away). The game's land decides.
- The gate is open: 6.2 m wide, 8.0 m high in the middle, x from -2.7 to 3.5. The map has a service road through it at x = -1. The hull keeps it free up to 6.8 m.
- `Glass` are the shops, `Glazing` the rooms and the bays. No lamps.
- The neighbour across the avenue, way 1063722183, is not built: the photographs show it only as a bare shell behind nets.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GatePalace.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GatePalace.glb hit=<dir>/GatePalaceHit.glb
      blender -b --factory-startup -P view.py -- <dir>/GatePalace.glb <pictures> crossing street near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline, a U: front 92 m, with the corner bays 105 m, wings 37 and 29 m: OpenStreetMap. The photographs show one front on the avenue; the 45.9 and 42.3 m of the readers are other sides.
- Eave 28.6 m, gate 6 m wide and 8 m high: read from the photographs by the readers. The middle part has one floor more: 31.8 m.
- 26 rows of 3.54 m: loggias 2, windows 3, loggias 2, window 1, middle part 10, and the same back: counted on the two photographs of 2017 that show the whole front.

## Guesses

- Both sides, the yard, the roof: no photograph after the house was finished.
- How far the parts stand before each other (0.35 and 0.8 m).
- The left corner bay is the right one turned over.
- Left out: signs and posters of the shops, statues or reliefs that the photographs do not show clearly.
