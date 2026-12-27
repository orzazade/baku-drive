# Honey stone house with three gables, beside the underpass

Folder `honey-row/`, name `HoneyRow`: four floors of honey coloured stone. Round shop arches below, six stacks of stone balconies with iron rails, and between them three narrow recesses on half round columns, each under a carved triangle gable with a round eye. Arched hoods over the windows of the second floor, flat gables over those of the top one, a low dark roof.

- Place: 40.399946, 49.874908, turn 230.6: the front looks north-east to the street, x runs to the north-west, y to the south-west. It takes the place of map house 404630932.
- Zero is the pavement. The height in `at` (20.2) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 165 m away). The game's land decides.
- A service lane of the map runs about 3 m behind the back wall: nothing sticks out there more than 0.3 m, only the roof edge (0.5 m) at 14.4 m.
- `Glazing` is the flats, `Glass` the shops. No lamps, no shop names.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/HoneyRow.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/HoneyRow.glb hit=<dir>/HoneyRowHit.glb
      blender -b --factory-startup -P view.py -- <dir>/HoneyRow.glb <pictures> street near front back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline (45.9 by 12.2 m) from the map, eave 14.4 m from the list of the game.
- The order along the front, from both ends to the middle: pair of windows, balcony, recess, balcony, window, balcony, recess in the middle. Counted in photos 304073681314422, 372156300743242 and 507930430199820; the widths from their shares there (4.0, 4.2, 2.9, 2.0 m) add up to the length of the map.
- Heights of floors, hoods, gables and ledges by their shares of the eave in photo 507930430199820.

## Guesses

- The back and the two ends (a piece of the north-west end is seen: plain stone). The shape of the roof and its chimneys: only the edge and a few stacks are seen.
- The pattern of the iron rails is simplified, and where the air conditioners hang.
