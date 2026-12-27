# House with a hotel and a market, Jeyhun Hajibeyli street

Folder `hotel-flats/`, name `HotelFlats`: sixteen floors over the corner of Jeyhun Hajibeyli and Eldar Tagizade streets. Sand stone with round half columns and high shop glass below, a floor of grooved stone, pink flats with cream balconies above, a white canopy on round columns at the corner of the market.

- Place: way 135542559 of OpenStreetMap, lat 40.386383, lon 49.847555, turn -107.5 (counted as in `../first-outlines.json`), x along the short street front (north), y to the back (west). It replaces **this one map house and nothing else**.
- Before the front: pavement and canopy 4.3 m deep, on 10 m of the front a low wall (1 m). The middle of the street is 13 m before the house. Balconies stand out 1.35 m, from 5 m up.
- Zero is the pavement under the canopy. The height in `at` (32.7) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 355 m away). The game's land decides.
- The real street climbs along the front: after the two steps in the model come about eight more to the lane of the hotel. They are left out, because the land data show no such climb. The foot goes down to -3.2 m.
- Materials for the night: `Glass` are the shops and the market, `Glazing` are rooms, `Lamp` are the word on the canopy and the small lamps under it. The word HOTEL is brown and not lit, as in the photographs.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/HotelFlats.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/HotelFlats.glb hit=<dir>/HotelFlatsHit.glb
      blender -b --factory-startup -P view.py -- <dir>/HotelFlats.glb <pictures> street near hotel lane above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline from OpenStreetMap: 20.2 by 50.4 m. 16 floors (map).
- Shop floor 5.2 m, stone floor 3.7 m, one floor of flats 3.1 m: from street photographs with cars and doors as measure. Edge of the roof 52.3 m, wall on it 53.8 m, little houses on the roof 55.7 m.

## Guesses

- Everything over the sixth floor: the photographs do not show it. The flats go on as below.
- The top: cornice, wall and the two little houses on the roof.
- The rear, and the long side to the south behind the market glass (repeated from the side of the hotel).
- How many windows and balconies stand in a row: the photographs show about half of the side of the hotel.
- Which corner has the canopy: read from the photographs (street climbs to the north, sign of the hotel at the far end).
- The words MARKET and HOTEL stand in place of the names.
