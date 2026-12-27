# Pair of red brick blocks, Samad Vurgun street

Folder `brick-pair/`, name `BrickPair`: two blocks of flats, one the mirror of the other, dark red brick over a foot of cream stone with shops, and the low row of shops that joins them.

- Place: Place: ways 382238773 (south block) and 382238774 (north block) of OpenStreetMap, middle at lat 40.386704, lon 49.837562, turn 73.6 (counted as in `../first-outlines.json`), x along Samad Vurgun street (to the south), y to the back (east). It replaces **these two map houses**.
- Zero is the pavement. The height in `at` (25.6) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 87 m away). The game's land decides.
- The low row between the blocks (16 m) is not on the map; all the photographs show it. It stands on the free ground between the two houses, 8 m deep, with an iron gate to the yard.
- The middle of the street is 11.5 m before the front. The balconies reach 0.85 m out, from 4.7 m up.
- Materials for the night: `Glass` are the shops (one hall behind), `Glazing` are rooms. There are no lamps: none was seen on the house.
- The green boards of the food market are plain, without the name.
- `ground.json`: the pavement before the shops.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/BrickPair.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BrickPair.glb hit=<dir>/BrickPairHit.glb
      blender -b --factory-startup -P view.py -- <dir>/BrickPair.glb <pictures> street near corner above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline: OpenStreetMap, each front 41.1 m, the outer sides 34 m.
- Foot 5.0 m, 14 floors, about 50 m: read from the photographs by the readers; 14 floors of 3.2 m give 49.8 m. The map says 16 floors.
- Order and width of the strips on the front (French windows 1.65 m, balconies 6.9 m, round corner 3.6 m): measured on 226549052144611 and 1287749968288658, with the height of a floor as the scale.

## Guesses

- The top: no photograph shows it. The cream band on the last floor and the edge are those of the sister house behind (seen on 908795136641858).
- The rear and the yard sides. The outer side of the north block is taken from the south one.
- How deep the low row is.
