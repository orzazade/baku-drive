# The men's gymnasium (Kişi gimnaziyasının binası), Füzuli street

Folder `mens-gymnasium/`, name `MensGymnasium`. A long stone house of 1911-1912 on the corner of Füzuli and Səməd Vurğun streets. In the front a block of rough stone with pairs of windows and a smooth way in with three doors; on it eight giant columns, tall windows with carved pieces, a heavy beam and a gable with shells. The corner has no windows: a false window under a small gable, two wreaths with the years 1911 and 1912. The west side has four rows of windows and the great windows of the stairs, one with a round head.

- Place: OpenStreetMap way 222091534, turn 18.46: x runs along the front to the right, y to the back. The front looks to the south. It takes the place of that box.
- Zero is the pavement before the front. Səməd Vurğun street climbs about 1.7 m to the north end of the west side; the game's land decides, the walls go down to -3.2 m. The height in `at` (-7.9) is **estimated** from the land and the finished buildings.
- `Glazing` is every window. No `Lamp`.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/MensGymnasium.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/MensGymnasium.glb hit=<dir>/MensGymnasiumHit.glb
      blender -b --factory-startup -P view.py -- <dir>/MensGymnasium.glb <pictures> photo front corner west stairs east back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` and `front` stand where the photographers of 2014 and 2021 stood.

## Sizes and where they come from

- Lengths are the map's. Windows, columns, ledges and the gable were measured by solving four photos together (about 330 points, middle error 2.5 pixels in pictures 1600 to 4000 wide). They are good to about 20 cm; at the far north end of the west side to about 50 cm.
- The map draws the front as one line. The photos show the columned block 1.65 m before the corner and the right wing, so the model does too.

## What is seen and what is guessed

- The right wing stands behind trees. Its first three windows are seen, the other eight go on in the same step.
- The right end, the courtyard sides and the roof are guessed: plain windows, low metal roof. No photo.
- The west side is clear in one photo of 2019 against the sun. The door at its north end is a guess from a dark opening.

## What is still wrong

- The carving (shields, scrolls, garlands, the gable) is made of round and flat pieces. From a car it reads as carving, at the door it does not.
- The real stone has dark streaks under the ledges and is uneven in colour. The model is cleaner.
- The windows of the stairs are a little too small against the photo.
- The lamps and cables on the wall are left out.
