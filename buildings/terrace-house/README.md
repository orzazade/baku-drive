# Corner house on a terrace wall, Bakikhanov avenue and Murtuza Mukhtarov street

Folder `terrace-house/`, name `TerraceHouse`: a house of the 1950s, five floors on a terrace of rough stone 5 m over the street: rough blocks on two floors, smooth ones above, a large balcony round the corner with a small red tin roof, iron balconies, a red eave.

- Place: 40.386436, 49.826184, turn 165. x runs along the avenue to the west, y to the back (south). It replaces the map house 203548018. The terrace wall stands up to 6.3 m outside the outline on the street and 4.2 m on the avenue; it stays 8 m from the middle of both roads.
- Zero is the pavement. The height in `at` (41.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 252 m away). The game's land decides.
- On the west and on the south it touches the neighbours 203548020 and 203548010: those two walls are blank.
- `Glazing` are the rooms. No shop, no lamps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/TerraceHouse.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/TerraceHouse.glb hit=<dir>/TerraceHouseHit.glb
      blender -b --factory-startup -P view.py -- <dir>/TerraceHouse.glb <pictures> crossing street near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline 14.7 x 14.1 m: OpenStreetMap. Terrace about 5 m, eave 23 m: read from the photographs by the readers. The map says eight floors; the photographs show five over the terrace.
- Three upright rows of windows to the street and four to the avenue, the large balcony on both sides of the corner at the third floor, the round corner of the wall and the stairs at its south end: seen on two photographs.

## Guesses

- How far the wall stands from the house (4 m to the avenue, 6 m to the street): the wall hides it.
- The two streets rise to the south; the model stands level. The stairs go up beside the street wall, their length is a guess.
- The ground floor behind the wall, the two west rows of the avenue side (branches), the roof.
- Left out: the advertising board before the wall, dishes, cables.
