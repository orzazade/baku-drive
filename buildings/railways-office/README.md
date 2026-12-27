# Head office of the Azerbaijan Railways (Dilarə Əliyeva 230)

Folder `railways-office/`, name `RailwaysOffice`: the big limestone house beside 28 May square with five giant arches before a deep hall, a crown of brackets, a fan of stone with the flag on its roof, and two lower wings.

- Place: way 2585316 of OpenStreetMap (the same outline stands there a second time as way 191695289). lat 40.379370, lon 49.855333, turn 70.3 (counted as in `../first-outlines.json`), x to the right of the front, y to the back.
- Zero is the pavement before the steps. The height in `at` (-18.4) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it. The game's land decides.
- The 19.8 m of the map are the wings. The middle is 25.9 m high, the fan 30.9 m, the tip of the flag pole about 35 m.

      nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/RailwaysOffice.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/RailwaysOffice.glb hit=<dir>/RailwaysOfficeHit.glb
      blender -b --factory-startup -P view.py -- <dir>/RailwaysOffice.glb <pictures> right left street arch top wing back above sky=<some .hdr>
      python3 ground.py [list]          ground.json; with `list` also the entry in first-outlines.json

`office.py` is the whole house. `check.py` takes `own=1` and `spoil=arch|crown|windows|foot`; each of the four makes it fail.

## Where the sizes come from

The cameras of the two photographs on Wikimapia were worked out from the plan of the map (corners of the wings) and 31 points in the pictures. What is left over: 1.5 picture points on average, about 25 cm on the house.
Then every window was read off in metres. The views `right` and `left` stand in the same spots.

| | measured | built |
| --- | --- | --- |
| giant arches: distance, width, point | 11.9, 8.1, 21.0 | 11.9, 8.12, 20.95 |
| arches begin to bend at | 14.6 | 14.5 |
| wings, middle | 19.3, 25.3 to 26 | 19.3, 25.9 |
| plinth of the wings | 2.2 | 2.1 |
| back wall of the hall behind the arches | 6.2 | 6.2 |
| tall block, from and to | -39.7, 33.1 | -39.6, 33.1 |
| rows of windows in the wings | 3.3, 7.3, 11.1, 14.95 | 3.35, 7.35, 11.1, 14.95 |

Outline: that of the map within 0.5 m; the front of the wings stands at y -22.8 (map -23.1). Balconies reach 0.95 m beyond the wall, 10 m above the pavement, over no road.

## Colour

Average in the picture, 0 to 255, wall in the sun: photograph of report.az 227 211 188; model in the test light 178 165 145, which the game shows about 1.3 times lighter: 231 214 188. In the shade: photograph 131 127 126, model 72 68 66 (the test
picture has no city that throws light back). The two photographs on Wikimapia are coloured by evening sun and by their maker. Texture: 0.515, 0.415, 0.292 of the light (linear) times the stone picture of City Hall.

## Guessed

- The back, the yard inside and its walls: plain rows of windows. The yard is known only from the map.
- Three of the five niches in the hall and the glass doors under them; the pictures show the middle of the hall only in parts.
- How far back the tall block reaches (about 22 m, read from its cornice at a flat angle).
- The reliefs: a star of twelve points in the round fields and in the fan. The real signs are too small in the pictures.
- Where the boxes of the air conditioners hang.

## Around it

`ground.json`: pavement on three sides, a bed before each wing, nine pines, a few bushes and palms, asphalt in the yard. The five pines before the right wing are measured. In the photographs a car park lies before the steps, behind it the
square with its crossings. No fence.

## Numbers

313,438 triangles, 7 materials, 8 pictures up to 2048 px, 21.6 MB; hull 240 triangles, arches open for cars. Build 40 s, check 20 s, ends with 0.
