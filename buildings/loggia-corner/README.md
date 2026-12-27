# House with loggias, Neftchilar avenue 7

Folder `loggia-corner/`, name `LoggiaCorner`: six floors of yellow stone: an end block with a glazed bay and a high arched loggia, pairs of loggias with rounded iron balconies, arches on the fifth floor, thin columns on the sixth, two cornices with teeth, shops under a flat stone roof.

- Place: 40.364641, 49.835869, turn -43.9. x runs along the avenue to the north-east, y to the old town. It replaces the map house 152191287.
- Zero is the pavement. The height in `at` (-24.3) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 95 m away). The game's land decides.
- `Glass` are the shops, `Glazing` the rooms. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/LoggiaCorner.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/LoggiaCorner.glb hit=<dir>/LoggiaCornerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/LoggiaCorner.glb <pictures> crossing street near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline, an L of 40.3 x 48.7 m: OpenStreetMap. Eave 23.5 m and six floors: read from the photographs by the readers.
- The end block, 9.6 m wide, with the bay at the corner and the arched loggia beside it, the part behind it with a plain window and a pair of loggias, the rows of balconies: seen on three photographs, measured against the outline and the floor height.
- The long part stands 1 m behind the outline, so that the end block comes forward and the balconies end near the outline.

## Guesses

- How often window, pair of loggias, window repeats on the avenue (three times here): most of the front is behind trees. The right end.
- The whole side to the lane: the same parts again. The yard sides, the roof.
- The glass of the end block on the ground floor.
- Left out: names and signs of the shops, flags, the fence of the car race that one photograph shows.
