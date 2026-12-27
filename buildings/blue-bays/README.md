# Trade centre with blue round bays, Ziya Bunyadov avenue

Folder `blue-bays/`, name `BlueBays`: five half round bays of deep blue glass with light bars, between strips of white tile; a cream band and a wine red edge on top of each. At the east end a wide curved wall of blue grey glass stands in a wine red frame over a dark stone portal; an arched white screen looks over its edge.

- Place: 40.427397, 49.887021, turn 180.3: the front looks north to the avenue, x runs to the west, y to the south. It takes the place of map house 686051613.
- Zero is the pavement. The height in `at` (32.1) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 1359 m away). The game's land decides.
- The front has three depths: entrance 4.3 m, first bay 6.6 m and long part 9.9 m before the zero; the bays stand out to 11.7 m, the line of the side road runs at 19 m.
- `Glazing` is the halls behind the bays, `Glass` the shops and the entrance. No lamps. The name on the portal is left out: its panel is empty.
- The low black shop in front of the west end in the photos is a neighbour and is not built.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/BlueBays.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BlueBays.glb hit=<dir>/BlueBaysHit.glb
      blender -b --factory-startup -P view.py -- <dir>/BlueBays.glb <pictures> street near west back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline (54.3 by 23.9 m, 15 m wide step at the east end) from the map.
- Height 16 m: from the photos (15.5 to 16.5 m; the map gives 3 levels). Five rows of glass from 3.0 to 13.2 m, cream band to 14.3 m, wine red edge to 15.2 m: by their shares in photos 944166126123900 and 312026883766791.
- Order from the east: curved wall, tile return, the wide first bay down to the ground, a second return with a dark red corner, then four narrower bays over set back shops: counted in photo 944166126123900.

## Guesses

- The width of the four bays (5 m) and the tile between them (1.9 m): they fill the length of the map, in the photos they are seen from the side.
- The front of the first bay's wall (6.6 m) is not in the map; it comes from the tiles of the returns.
- The back, the east end, the roofs, the windows of the west end below the black shop.
