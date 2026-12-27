# Stone house with loggias, Inshaatchilar avenue

Folder `loggia-house/`, name `LoggiaHouse`: two storeys of shops under arches, over them open loggias with baluster rails; two end blocks and a wide middle block stand forward on giant round columns, with round attic windows and a glass floor behind the edge.

- Place: Place: way 148789256 of OpenStreetMap, lat 40.385139, lon 49.823567, turn -70.0 (counted as in `../first-outlines.json`), x along the avenue (to the north), y to the back (west). It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (50.8) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 109 m away). The game's land decides.
- The forward blocks stand on the front line of the map; the arcade lies 2.2 m behind it. The roof edge reaches 1 m further out, over 22 m up. The near half of the avenue has its middle 15 m before the front.
- The hull is open between the giant columns: a car can touch them one by one.
- Materials for the night: `Glass` are the shops and the arches over them (halls behind), `Glazing` are rooms, the closed loggias and the glass floor. There are no lamps: none was seen on the house.
- The boards over the shops are plain and dark, without names.
- `ground.json`: the pavement and three trees at the kerb.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/LoggiaHouse.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/LoggiaHouse.glb hit=<dir>/LoggiaHouseHit.glb
      blender -b --factory-startup -P view.py -- <dir>/LoggiaHouse.glb <pictures> avenue end near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline: OpenStreetMap, 60.4 x 12.3 m.
- Edge 22 m, a glass floor behind it to 25.3 m: read from the photographs by the readers. Arcade 9.6 m, then four floors of 3.1 m: counted on 211481393896147.
- Three bays between an end block and the middle block, one opening in the end block, two high arches in the middle block: counted on 2615714315398563 and 1145140329295220. Their widths are in proportion.

## Guesses

- The south half is the north half turned over: trees hide it on every photograph.
- The ground floor of the middle block, with the way through to the yard in its middle (one dark high opening is seen there).
- The rear and the two ends.
- Which loggias are closed with glass; two on each side.
