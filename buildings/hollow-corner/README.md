# House with a hollow corner, Inshaatchilar avenue

Folder `hollow-corner/`, name `HollowCorner`: on the same crossing as `../golden-tower`. A house of the 1950s of yellow stone: the corner is curved inwards; a cafe porch with four pillars, open balconies between tall piers, three pointed arches, a gallery with small columns, a red brown cornice; a high side to the avenue and a long lower wing along Basti Bagirova street with balconies.

- Place: way 203436906 of OpenStreetMap, lat 40.384216, lon 49.823997, turn -17.2 (counted as in `../first-outlines.json`), x along Basti Bagirova street (to the east), y to the back (north). It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (47.6) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 59 m away). The game's land decides.
- The porch stands 0.85 m before the hollow front, balconies 1.15 m before the walls (from 7.4 m up), the cornice 0.9 m. The middle of Basti Bagirova street is 12 m from the long side or more.
- Materials for the night: `Glass` are the shops and the door of the cafe, `Glazing` are rooms of flats, `Lamp` is the word over the door.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/HollowCorner.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/HollowCorner.glb hit=<dir>/HollowCornerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/HollowCorner.glb <pictures> corner near wing above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline (map); the curve goes through its three points: 15 m long, 1.66 m deep.
- Smooth stone to 7.6 m, grooved above, one floor 3.3 m, edge of the roof 22 m at the corner and on the avenue, 18.5 m on the long wing: from street photographs, with people and cars as measure.

## Guesses

- The side to the avenue behind the trees, the far half of the long wing, the number and place of the shops.
- The rear with plain windows, the roofs and chimneys.
- Which balconies have iron rails and which have panels.
- The sign says KAFE in place of the name.
