# Courtyard by Marriott, on the Winter Park

Folder `courtyard/`, name `Courtyard`. A pale stone front of 166 m to the park. At each end a square tower with stone balconies, a block with a round blue window on each side and a grey metal dome with a spire (71 m). Between them two wings with shop windows, a high round passage, pairs of giant half columns, iron balconies, an open gallery with round columns and stone dormers. In the middle a house of 47 m over nine round arches on thick columns, with half round bays, a hollow stepped cornice and a clock under a round gable. Letters on the canopy: COURTYARD BY MARRIOTT.

- Place: OpenStreetMap way 383798214, turn 19.84: x runs to the east, y to the north. The front to the park is the side at y = -23. It takes the place of that box.
- Zero is the pavement; the floor under the arches lies 0.6 m higher. The height in `at` (-7.9) is **estimated** from the land and the finished buildings. The game's land decides; the walls go down to -3.2 m.
- `Glazing` is every window. `Lamp` is the light under the canopy.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/Courtyard.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/Courtyard.glb hit=<dir>/CourtyardHit.glb
      blender -b --factory-startup -P view.py -- <dir>/Courtyard.glb <pictures> photo drive west east park back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` stands where the photographer of 2024 stood.

## Sizes and where they come from

- The whole length is the map's, and the streets at both ends agree with it. What lies between the ends was measured by solving eleven photos together. The map draws the middle 5 m further forward; the photos show it nearly in line with the towers, so the photos were taken.
- Arches 4.55 m apart, bays of the wings 7.2 m, storeys 4.1 to 4.4 m. Heights are good to about 10 %.

## What is seen and what is guessed

- The west wing is built as the mirror of the east one. In the photos its passage stands about 1.7 m further to the east.
- The wing along the east street follows the map; its front is guessed to be like the others.
- The courtyard side and the back have plain windows: no photo.
- The passages are closed by a glass wall 5 m inside. In 2019 a hoarding stood there.
- The shops below change their signs, so they have none. The trees in pots at the door are left out.

## What is still wrong

- The carving (shells, garlands, masks, the leaves of the column heads) is only blocks and bows. From a car it reads as carving, at the door it does not.
- The windows are darker than on a sunny day, when they show the blue sky.
- The dome is a little more angular than the real one.
