# Blue glass office tower, crossing of Inshaatchilar avenue

Folder `blue-office/`, name `BlueOffice`: a wide face of blue panes, many pushed open, between strips of light stone with a dark groove, eight windows under a slanting white roof edge, a foot of brown stone with shops and wide steps.

- Place: Place: way 211266568 of OpenStreetMap, lat 40.384144, lon 49.822905, turn -5.4 (counted as in `../first-outlines.json`), x along the front to the square (to the east), y to the back (north). It replaces **this one map house and nothing else**.
- Zero is the pavement. The height in `at` (54.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 93 m away). The game's land decides.
- Azad Mirzayev street runs before the front, its middle about 25 m away. The steps reach 2.2 m before the foot. The avenue is on the east side, more than 15 m away.
- Materials for the night: `Glass` are the shops, `Glazing` are rooms (the panes pushed open too). There are no lamps: none was seen on the house.
- The orange band over the shops is plain. The sign board and all names are left out.
- `ground.json`: the pavement before the steps and three trees at the avenue.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/BlueOffice.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BlueOffice.glb hit=<dir>/BlueOfficeHit.glb
      blender -b --factory-startup -P view.py -- <dir>/BlueOffice.glb <pictures> square avenue near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline: OpenStreetMap, 32.4 m wide, 17.7 m deep, with the yard cut into the rear. The foot stands 0.35 to 0.55 m further out.
- About 55 m high: read from the photographs by the readers (the map says 11 floors, 35 m). Foot 9 m, 13 floors of blue glass and the row of eight windows, 3.12 m each: counted on 2879437195655574.
- Strips at the ends of the front (stone 1.9 m, groove 1.15 m) and the parts of the east side: in proportion from 2879437195655574 and 466802027715381.

## Guesses

- The west side is the east side turned over. The rear.
- The foot behind cars, trees and boards: seven equal shop windows.
- On the photographs a low brown house joins the foot on the west. It is outside this map outline and left out.
- Which panes are open.
