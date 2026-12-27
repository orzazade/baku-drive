# Old sooty stone house, Khatai avenue and Neymat Guliyev street

Folder `sooty-house/`, name `SootyHouse`: a house of 1900 to 1915, black with soot: a heavy ground floor of low arches, two high floors with windows in pairs, each pair under a small round gable, iron balconies, corner blocks with a large round gable between short towers.

- Place: 40.384825, 49.85339, turn -46.7. x runs along the avenue to the north-east, y to the back. It replaces the map house 384863338.
- Zero is the pavement. The height in `at` (-5.4) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 94 m away). The game's land decides.
- A long U: two wings 13.7 m deep with a yard of 7.3 m between them, open to the north-east.
- `Glass` are the shops, `Glazing` the rooms. No lamps. The soot is laid on the corner colours in `build.py`.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/SootyHouse.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SootyHouse.glb hit=<dir>/SootyHouseHit.glb
      blender -b --factory-startup -P view.py -- <dir>/SootyHouse.glb <pictures> crossing street near above side sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline 94.7 x 34.7 m: OpenStreetMap. Three floors, eave 13.4 m: read from the photographs by the readers.
- A bay is about 3.9 m: 24 on the avenue, 9 on the side street. Low arches, belts, pairs of windows, round gables and the two kinds of balconies: seen on the photographs.

## Guesses

- The order of the bays on the avenue: trees and cars cover much of it. The gate in the middle; one photograph shows a dark gateway, not where it stands.
- The large round gables of the corner blocks: described by the readers, no photograph shows the top of the corner.
- Which openings have shutters, shop glass or red doors, which bays have balconies.
- The whole yard, the north-west side, the roof.
- Left out: shop signs and names, the memorial board at the corner, dishes, awnings, the closed tin balcony on the side street.
