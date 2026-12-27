# White hospital with the leaning tower, Heydar Aliyev avenue

Folder `sail-hospital/`, name `SailHospital`: a tower like a sail: its narrow front with three rows of windows leans back 24 m on 70 m of height, its roof falls ten metres to the back; on both sides low wings of white bands that widen upwards, with strips of blue glass, glass boxes that stick out, a tall dark glass entrance and a set back top floor; on the avenue a stone wall with fluted pilasters.

- Place: 40.411656, 49.899074, turn 142.7: the front looks north-west to the avenue, x runs to the south-west, y to the south-east. It takes the place of three map houses: 1063021330 (wing with the entrance), 1063021331 (tower) and 1063021332 (the other wing, which has the same bands in the photos).
- Zero is the pavement. The height in `at` (14.3) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 220 m away). The game's land decides.
- The zero of the model is a point in the forecourt behind the avenue, not the middle of the house.
- The stone wall (49 m) stands 61 m in front of the zero, 16 m from the line of the side road. In the photos of 2018 a piece of it before the tower is gone; here it ends beside the tower.
- `Glazing` is the rooms, `Glass` the hall behind the entrance. No names; the steel frame for letters on the wing's roof is left out. No lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/SailHospital.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SailHospital.glb hit=<dir>/SailHospitalHit.glb
      blender -b --factory-startup -P view.py -- <dir>/SailHospital.glb <pictures> corner avenue near above wall left back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- The outlines are the map's. The bands reach the outline at the eave and step back 0.8 m a floor below it, as in the photos.
- Heights are **measured in photo 818820328754634**: the place of the camera was worked out from six points of the map outline. That gives the top of the front at 71 m, the front there 27 m behind its foot, the roof at the back at about 60 m, floors of 3.5 m, edge of the wings at 15 to 16 m, their top floor at 19 m (the list of the game says 19). Good to about 3 m.
- Nineteen rows of windows in the front: counted.

## Guesses

- The stair block at the back: its height above the wing from the photo, its place on the back wing not sure.
- The far wing and the court, the back of the tower, the roofs, the north-east side of the tower (made like the south-west one), the inside of the entrance.
