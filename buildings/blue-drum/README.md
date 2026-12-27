# Round tower of blue glass, Alasgar Gayibov street

Folder `blue-drum/`, name `BlueDrum`: a tower of two round halves with a fold between them: blue mirror glass between double beige bands on every floor, dark blind walls with small windows where the halves meet, a low annex of beige plates with a black belt along the street.

- Place: 40.416677, 49.8792, turn 90: the front looks west to Alasgar Gayibov street, x runs to the south, y to the east. It takes the place of map house 306451030.
- Zero is the pavement. The height in `at` (24.1) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 1250 m away). The game's land decides.
- The annex (33 x 18.5 m) is not on the map; the photos show it between the tower and the street, along the pavement. Its front stands 11 m from the line of the street and clear of the service drive in the north.
- No name is on it. Built finished: in 2015 a fence of metal sheets and an excavator stood in front.
- `Glazing` is the offices, `Glass` the halls behind the ground floor and in the annex. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/BlueDrum.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BlueDrum.glb hit=<dir>/BlueDrumHit.glb
      blender -b --factory-startup -P view.py -- <dir>/BlueDrum.glb <pictures> street near south back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- The outline is the map's: 44 m through both halves, 40 m along the street; each half is drawn as a circle of 20 m radius.
- Height 50.1 m: **estimated**. The map says 16 levels; the photos show eleven floors and are cut off above. Thirteen floors of 3.2 m over a foot of 6.6 m give about 49 m.
- Annex 5.4 m high: estimated against a parked car.

## Guesses

- The number of floors above the edge of the photos and the parapet, the lift house, the half away from the street (made like the street half, with a blind dark and a beige stretch, of which the photos show the north one), the south fold, the back entrance.
