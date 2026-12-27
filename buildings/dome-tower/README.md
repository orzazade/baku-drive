# Tower with a round corner and a red dome, Nizami and Mirza Ibrahimov streets

Folder `dome-tower/`, name `DomeTower`: flats of sand stone: a round corner with broad windows under a red dome, two storeys of arches, a row of stone balconies on scroll brackets, panels of red brick, arched windows and balconies in upright strips.

- Place: Place: way 153876681 of OpenStreetMap, lat 40.371955, lon 49.835667, turn -18.7 (counted as in `../first-outlines.json`), x along Nizami street (to the east), y to the back (north). It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (-9.3) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 47 m away). The game's land decides.
- The round corner is the south-east one: seen from the square in the south and from the east. The glass tower `teal-tower/` stands across Mirza Ibrahimov street.
- The middle of Nizami street (for walkers here) is about 11 m before the front, that of Mirza Ibrahimov street 11 m beside the east front. The row of balconies reaches 1.1 m out, 7 m up.
- Materials for the night: `Glass` are the shops in the arches, `Glazing` are rooms. There are no lamps: none was seen on the house.
- `ground.json`: the pavement on both streets and three trees.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/DomeTower.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/DomeTower.glb hit=<dir>/DomeTowerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/DomeTower.glb <pictures> square corner near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline: OpenStreetMap, 38 x 38 m with the yard cut into the rear. The round corner stands 0.5 m further out.
- Edge about 36 m, dome about 40 m, 12 floors: read from the photographs by the readers and in the map. Two high storeys (7.4 m) and nine floors of 3.08 m.
- Round corner (radius 3.9 m, broad windows of 2.6 m, brick panels on the three lowest floors), dome with round windows, brackets over the arches: seen on 5768915879845690, 1130015850845640 and 4190045934362613.

## Guesses

- The order of the strips on both fronts: branches hide them. Small windows with a balcony, broad arched windows with brick, pairs of narrow windows and balconies are seen, their places are not.
- The arches below: one is seen; a house stands before the rest.
- Gables and the set back floor on the roof: only a corner of them is seen.
- The rear and the yard.
- The picture 139056961600951 of the list does not show this house.
