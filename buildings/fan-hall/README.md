# Dark fan hall, Azad Humbatov and Zaur Nudiraliyev streets

Folder `fan-hall/`, name `FanHall`: a hall of dark metal like an open fan: tall blind blades one behind the other, with upright strips of glass in the steps between them, a dark band and a smooth wall over each strip; the longest blade is one curved wall.

- Place: 40.406055, 49.860518, turn 0: x runs to the east, y to the north. It takes the place of map house 306880757.
- Zero is the pavement. The height in `at` (25.1) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 940 m away). The game's land decides.
- It was built instead of 379548941 (the low yellow prayer house): the two photos of that one show only a gate, a blue panel and a piece of wall, and its place could not be settled.
- Which walls are blind and which are glass follows from the photos: those of Azad Humbatov street show the west steps (blind faces in the shade, glass and narrow edges in the sun), those of Zaur Nudiraliyev street the east steps.
- `Glass` is one hall behind the strips. No lamps. In the photos of 2015 a fence of metal sheets and a row of spruces stand along the streets; the trees are in ground.json, the fence is left out.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/FanHall.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/FanHall.glb hit=<dir>/FanHallHit.glb
      blender -b --factory-startup -P view.py -- <dir>/FanHall.glb <pictures> west east south above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- The outline with its steps is the map's; the outer blade and the south-west end are made into smooth curves.
- Height 17.5 m: estimated from two photos, by the width of a blade (4 m on the map) against its height; good to about 2 m. Bars every 1.72 m: counted, eight fields over the trees.

## Guesses

- The south side and the door, the bottom three metres (behind trees), the roof, the joints of the metal plates; that all blades are equally high.
