# Shopping centre on Khatai avenue (Luxen Plaza)

Folder `khatai-mall/`, name `KhataiMall`: three round towers of white panels with square dark windows and strips of dark glass, each on a square white block of four floors, over a podium of black polished stone with white lines and red plates with white diamonds. Between the first two towers a curved front of glass; the stone under the second tower is pale and carries a light screen. OpenStreetMap calls the first tower "Luxen Plaza".

- Place: the middle of the first round tower, lat 40.390147, lon 49.860957, turn 132.8 (counted as in `../first-outlines.json`), x to the right of the front (south-west along the avenue), y to the back.
- It replaces **eleven map houses, all parts of this one complex**: 392507971, 392508008, 392508009 (first tower), 392507963, 392507968, 392507973, 392507959 (second), 392507966, 392507970, 392507975, 392507982 (third).
- **The 44 m of the map are too low**: ten rows of windows are seen over the podium of the second tower. 52 m to the edge of the round towers, 56 m to the dark crown.
- Zero is the pavement. The height in `at` (-8.8) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 350 m away). The game's land decides.
- Nothing stands nearer than 4 m to the edge of the avenue; the round part of the first tower hangs 3 m out over the pavement, 17.6 m up.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/KhataiMall.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/KhataiMall.glb hit=<dir>/KhataiMallHit.glb
      blender -b --factory-startup -P view.py -- <dir>/KhataiMall.glb <pictures> street snow front near loggia above sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Plan from OpenStreetMap: circles of 13.9 m radius, square blocks 44 x 24, 27 x 41 and 41 x 28 m.
- Podium 15 m, white block to 30 m, floors 3.3 m: from the photographs with the plan as measure (about 5 % unsure).

## Guesses

- The photographs show the first tower from the north and the side of the second. The third tower, the rear, the roofs and the low halls behind are built like them.
- The pattern of white and glass round the towers: seen on a third of each circle, repeated.
- The light screen shows plain squares of colour. All names of shops are left out.
