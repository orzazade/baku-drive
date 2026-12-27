# Ajdarbey Mosque (Əjdərbəy məscidi, also Göy məscid)

Folder `ajdarbey-mosque/`, name `AjdarbeyMosque`: the limestone mosque on Səməd Vurğun street with its tall dome, half dome, round minaret, lower wing, the halls behind and the carved wall to the street.

- Place: way 382238776 of OpenStreetMap (and its part 382238762, the dome): the map houses it replaces. lat 40.385967, lon 49.837918, turn 95.1 (counted as in `../first-outlines.json`), x to the right of the front (south), y to the back (east). The front looks on Səməd Vurğun street.
- Zero is the pavement at the street wall. The height in `at` (29.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it. The game's land decides.
- The 13 m of the map are the ring under the dome. Measured: cube 9.7 m (teeth 10.5), top of the dome 20.3 m, tip of the minaret 27.6 m.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/AjdarbeyMosque.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/AjdarbeyMosque.glb hit=<dir>/AjdarbeyMosqueHit.glb
      blender -b --factory-startup -P view.py -- <dir>/AjdarbeyMosque.glb <pictures> southwest northwest wall portal balcony ring above back sky=<some .hdr>
      python3 ground.py [list]          ground.json; with `list` also the entry in first-outlines.json

## Sizes

Four photographs were taken together: where each camera stood and the sizes of the house were solved at once (least squares), with the outline of the map as the measure. The points lie 0.1 to 0.4 m from where the solution puts them. The radius of the ring came out as 6.04 m; the map has 6.0.

- Cube 15.8 x 13.8 m, wing 8.1 x 9.9 m and 0.75 m lower. The map draws both as one strip 26 x 12.6 m; the photographs show the step between them.
- Ring: wall 5.62 m radius, 14 windows; 28 rings and 7 medallions over them, counted from their spacing. Half dome: radius 4.5 m, top 8.9 m. Minaret: base 3.44 m wide and 10 m high, balcony at 21.9 m.
- Street wall 56.7 m long, 2.55 m high, 3.1 m beside the portal. It stands on the fence line of the map, over 6 m from the middle of the nearest lane, and is in the hull.

## Guesses

- The halls behind (y over -6): only the outline is known, and a green hipped roof and a gate at the south drive. Their windows, the flat roof and the 4.9 and 5.7 m are guesses. East side of the cube too.
- The land climbs a little along the south drive in the photographs; the model stands level, with walls 3.5 m into the ground.
- The band on the dome is an **ornament** of upright strokes in the rhythm of the real script, no readable words. The knots on the wing and the minaret are simplified.
- The round green sign says only "MƏRASİM ZALI"; picture and telephone number are left out.
- The terrace behind the north wall (light roof, brown slats) is rough.

`mosque_house.py` holds the house. New there and of use elsewhere: `shell` (round walls and domes of single stones), `ribbon` and `plate` (bars and plates on flat, round or bulging walls).
