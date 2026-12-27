# Police headquarters of the city, Yusif Safarov street

Folder `police-hq/`, name `PoliceHQ`: grey stone and dark glass towers at the ends and in the curved middle, white fields of windows between them, a strip of glass under the roof. The yard is open to the rear. A low sand coloured wall with dark iron plates and a row of trees stands before it.

- Place: way 373756005 of OpenStreetMap, lat 40.386933, lon 49.862448, turn -99.6 (counted as in `../first-outlines.json`), x to the right of the front (north), y to the back (west). It replaces **this one map house and nothing else**.
- The wall with the fence stands 10.7 m before the front, on the plot, 20 m and more from the streets of the map.
- Zero is the yard. The height in `at` (-15.9) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 312 m away). The game's land decides.
- Materials for the night: `Glass` is the lobby, `Glazing` are rooms, `Lamp` are the name over the entrance and the lamps. There is no picture on the glass.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/PoliceHQ.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/PoliceHQ.glb hit=<dir>/PoliceHQHit.glb
      blender -b --factory-startup -P view.py -- <dir>/PoliceHQ.glb <pictures> street near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline from OpenStreetMap: front 61.4 m, depth 31.6 m.
- 19.6 m to the edge of the end towers (task; the map's 11.9 m is too low), five floors, the middle 20.3 m. Widths of glass, stone and fields from street photographs, with the front as measure.

## Guesses

- The entrance: trees hide it. Only the shining letters over it are seen, not what they say in full. Lobby, columns and flat roof are free.
- How far the wall stands from the house, and that it opens before the entrance.
- The rear and the yard are white fields like the front; the left side is the right one turned round.
- The emblem is a plain round shield, as asked.
