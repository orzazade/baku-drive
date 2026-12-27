# Corner house of cream stone, Mardanov brothers and Najaf bey Vazirov streets

Folder `cypress-house/`, name `CypressHouse`: four floors of cut blocks, balconies of balusters, of pierced stone and of iron on brackets, arched windows on the top floor, a high arched niche in the middle of the long front, a deep cornice.

- Place: Place: way 382238763 of OpenStreetMap, lat 40.387408, lon 49.835307, turn 73.9 (counted as in `../first-outlines.json`), x along Mardanov brothers street (to the south), y to the back (east). It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (31.5) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 53 m away). The game's land decides.
- The short front with the door looks to Najaf bey Vazirov street: its name is on the sign at that corner in the photographs.
- Mardanov brothers street rises to the south; the model stands on a level pavement, its foot goes down to -3.3 m. The balconies reach 0.95 m out, from 3.6 m up.
- Materials for the night: `Glazing` are rooms, all of them. There is no `Glass` (no shop) and there are no lamps.
- `ground.json`: the pavement, the green strip and the row of cypresses before the long front.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/CypressHouse.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/CypressHouse.glb hit=<dir>/CypressHouseHit.glb
      blender -b --factory-startup -P view.py -- <dir>/CypressHouse.glb <pictures> crossing street near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline: OpenStreetMap, 34.3 x 13.6 m. Eave 15.9 m, four floors: read from the photographs by the readers.
- Ground floor 4 m, then 3.7 m each; windows 1.15 m wide; order of the rows from the crossing to the middle: read on 1363956513962667, 204686408134587 and 800620557523920.

## Guesses

- The south half of the long front is the north half turned over; the balcony and window at its end fit that (2930387703874802).
- Which windows have bars and where the air boxes hang.
- The rear, the south end and the roof with its chimneys.
