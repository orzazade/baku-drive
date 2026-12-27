# Office tower of dark green glass, Hasan Aliyev avenue

Folder `green-fins/`, name `GreenFins`: ten floors of green glass with thin dark level fins over a ground floor behind round posts. The front swings out in one wide soft curve between two flat parts, a band of brown stone carries the glass, the short sides are flat dark green.

- Place: 40.398835, 49.834925, turn 163.55: the front looks north to the avenue, x runs to the west, y to the south. It takes the place of map house 1203545660, next to `../hospital-tower` (4 m to the east).
- Zero is the pavement. The height in `at` (40.5) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 50 m away). The game's land decides.
- `Glazing` is the rooms on the floors, `Glass` the ground floor and the doors. No lamps, no names.
- The yellow wall with orange window frames behind the tower in the photos is taken for the neighbour in the south-west (map house 1184490708) and is not built here.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GreenFins.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GreenFins.glb hit=<dir>/GreenFinsHit.glb
      blender -b --factory-startup -P view.py -- <dir>/GreenFins.glb <pictures> street near avenue back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline (57.6 by 41.2 m) from the map. The curve reaches the map line, the flat parts lie 2.8 m behind it.
- Height 38 m and eleven floors: from the photos (the list of the game says so too; the map says 5 levels). Floors of 3.2 m with two rows of panes and two fins each: counted on the short side.
- The curve between two flat parts, the brown band under it, the dark underside and the posts: seen from the west in photos 466735954664893 and 1720581448134933. All photos are blurred, so the depth of the curve and of the fins is good to about 1 m and 0.2 m.

## Guesses

- The east part of the front: made like the west part. The doors, the way the ground floor is divided.
- The whole back, the roof and what stands on it.
