# Cabinet of Ministers, Lermontov street

Folder `cabinet-of-ministers/`, name `CabinetMinisters`: the 180 m long government house above the old town. Two wings of light stone meet in a round corner with open loggias. In each wing stands a higher block between two tall strips of stair glass: the main door in the south wing, a gate for cars in the north wing. At the north end a tower with an open arcade of seven arches on every side. Red metal roofs with wide eaves.

- Place: OpenStreetMap way 152317190, turn 289.66: x runs along the south wing to the south, y to the back (east, towards the old town). It takes the place of that box.
- Zero is the sill of the main door. The height in `at` (23.0) is **estimated**: land of open-meteo.com, shifted by what the finished buildings round it differ from it. The game's land decides.
- The street falls to the north. In the photo the pavement is about 3 m lower at the tower than at the main door. The walls go down to -7.4 m, with plain blocks and steps, so the land may run over them where it likes.
- `Glazing` is every window. No shops, no lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/CabinetMinisters.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/CabinetMinisters.glb hit=<dir>/CabinetMinistersHit.glb
      blender -b --factory-startup -P view.py -- <dir>/CabinetMinisters.glb <pictures> photo drive corner tower back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` stands where the photographer stood, on the hill across the street.

## Sizes and where they come from

- Outline from the map. All heights and the places of the windows from one photo of the whole front (2010), its camera solved from the corners of the map outline. The marks fit within about 9 of 1600 pixels, so a height can be wrong by half a metre.
- Wall top of the wings 19.9 m, of the blocks 24.2 m, arcade of the tower to 29.4 m, its balustrade 31 m. The list of the game said 17 m.
- Counted in the photo: windows of every stretch, five bays and ten gallery openings in a block, seven arches of the tower, three arches in the corner.

## Still wrong, or guessed

- Only one free photo shows the front, from above and from 2010. A second one from the street would help: details near the ground are seen through bare trees.
- Over the main door there are letters. They cannot be read in the photo, so there are none here.
- Colour: the photo is from a phone and bluish. The stone is warmed by eye.
- The back is plain rows of windows, guessed. Air conditioners and dishes on the roof are left out.
- The low wing with a second gate at the south end is another house of the map and is not here.
