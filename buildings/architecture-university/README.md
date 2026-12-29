# Architecture and Construction University, Ayna Sultanova street 11

Folder `architecture-university/`, name `ArchitectureUniversity`. A slab of eleven floors, 104 m long, on a low stone base: pale plates as high as the house before a dark wall, two windows and a dark fin between every pair, a pale band on top and 46 thin fins along the roof edge.

- Place: OpenStreetMap way 371620312, turn 263.3: the model's front (-y) is the long side that looks east, to the garden. It takes the place of that box. The outline covers the ring of the map by 0.76 (with the sign of the turn changed 0.11): the map does not draw the low base, which goes on 13 m past the north end.
- Zero is the pavement on the garden side; 92.1 in `at` is **estimated** from the land. The land rises to the west and falls to the north: the walls go down to -6 m.
- `Glazing` is every pane. No `Lamp`. No letters: the name stands on the gate, not on the house.
- `ground.json` holds the pavement along the garden side.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ArchitectureUniversity.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ArchitectureUniversity.glb hit=<dir>/ArchitectureUniversityHit.glb
      blender -b --factory-startup -P view.py -- <dir>/ArchitectureUniversity.glb <pictures> photo corner street door back air sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` and `corner` stand where the two photographers stood.

## Sizes and where they come from

- Two photographs were solved together with one set of sizes: middle error 1.2 pixels. The length, 104.3 m, is the one of the map; the rest follows from it.
- From plate to plate 6.17 m, a plate 2.95 m wide, one floor 3.52 m, foot of the slab 9.8 m, roof 55.1 m, top of the fins 58.4 m. The list said 43 m: that was the number of floors only.

## What is seen and what is guessed

- Seen: the long east side, the north end, the roof fins, the mast, the north half of the base with its windows, the lower stone wall beside it.
- Guessed: the west side (built like the east side, with the plates standing further out: only their edge is seen), the two towers for stairs and lifts at the back (their outline is on the map, the height is not known), the south end, the hall with the doors in the middle of the base (trees stand before it), the box on the roof.

## Still wrong

- The base has plain stone; the real one is patchy.
- The folds of the north end are simpler than the real ones.
- The garden with its hedges and steps is not built: it belongs to the ground.
