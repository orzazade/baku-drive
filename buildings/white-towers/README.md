# White towers of offices and flats, Babek avenue

Folder `white-towers/`, name `WhiteTowers`: a long white house of thirteen floors over a glass foot of two storeys. Both ends are towers with round and flat strips of blue glass up the whole height and six top floors of blue ribbons between white bands; in the middle a block steps out over a porch on six pairs of round columns, which curves out over the door.

- Place: 40.388561, 49.872301, turn 178.64: the front looks north to the avenue, x runs to the west, y to the south. It takes the place of map house 299020456.
- Zero is the pavement. The height in `at` (-12.5) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 640 m away). The game's land decides.
- `Glazing` is the rooms on the floors, `Glass` the shops of the foot and the doors. No lamps. The letters on the porch and the signs in the shop windows are left out.
- The curve of the porch ends 29.4 m in front of the zero; the line of the side road runs at 33 m.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/WhiteTowers.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WhiteTowers.glb hit=<dir>/WhiteTowersHit.glb
      blender -b --factory-startup -P view.py -- <dir>/WhiteTowers.glb <pictures> west east porch back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline (84.4 by 37.4 m, recess at the back 34 by 18 m) from the map; the eave at 50.4 m is the number in the list of the game.
- Counted in the photos: seven floors with windows and six with ribbons at the narrow end, the lower back part two floors lower, two storeys of glass below. That gives floors of 3.2 m and a foot of 8 m.
- Widths of the strips and panels on the narrow end by their share of its width in photo 876830136228569; on the long front from the slanted views, good to about 1 m.

## Guesses

- The west end: made like the east one, which the photos show.
- The whole back, the recess and its windows, the roofs and the blocks on them.
- The two halves of the long front are the same; only the east half is clear in the photos.
