# Ministry of Justice, Inshaatchilar avenue 1

Folder `justice-ministry/`, name `JusticeMinistry`: the honey-coloured stone house of the 1950s at the Huseyn Cavid park. Four floors, round topped windows on the last one. The middle of the front stands forward with three tall pointed windows over three doors, the name in gold, and pairs of small pointed windows; a dark carved edge runs under a red tin roof.

- Place: way 202512835 of OpenStreetMap, lat 40.374829, lon 49.818196, turn -5.5 (counted as in `../first-outlines.json`), x to the right of the front (east), y to the back (north). It replaces **this one map house and nothing else**.
- Zero is the pavement before the front. The height in `at` (84.3) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 400 m away). The game's land decides.
- The red stair reaches 3.8 m out from the front, over the pavement, not over the street.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/JusticeMinistry.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/JusticeMinistry.glb hit=<dir>/JusticeMinistryHit.glb
      blender -b --factory-startup -P view.py -- <dir>/JusticeMinistry.glb <pictures> park front near east above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline from OpenStreetMap: front 57.2 m; four wings round a yard that is open to the east.
- 16.5 m to the edge of the roof (task), floors and windows from one street photograph with the width of the front as measure. Ridge at 20.2 m.
- Middle part 16.1 m wide, its windows 4 m apart. Six bays in each wing of the front, 2.78 m apart: five are seen, the sixth stands behind a tree.

## Guesses

- How far the middle stands forward (55 cm): its edge is seen, not its depth.
- The left wing of the front (behind trees), the sides behind the first bays, the yard: built like the right wing.
- Three rows of little niches under the roof: the photograph shows a dark carved band, not its pattern.
- A plain gold disc stands where the coat of arms is. Which windows have a cooling box.
