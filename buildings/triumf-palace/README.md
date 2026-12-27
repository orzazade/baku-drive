# Triumf Palace, house A, corner of Tabriz and Neymat Guliyev streets

Folder `triumf-palace/`, name `TriumfPalace`: the corner house of a new group of eight towers of flats. Two floors of dark glass between red brown stone pillars under a heavy cornice, three yellow floors, eight cream ones with white pilasters, four with tall round topped windows; glass corners with small red turrets, a steep red roof.

- Place: way 1211928757 of OpenStreetMap, lat 40.385767, lon 49.851651, turn 130.5 (counted as in `../first-outlines.json`), x to the right of the front (south-west along Tabriz street), y to the back. It replaces **this one map house and nothing else**.
- **The 33 m of the map are too low.** The seller names 18 floors, the photographs show 2 + 3 + 8 + 4 and the roof floor: 61.0 m to the edge of the roof, 70 m to the points of the turrets.
- Zero is the pavement. The height in `at` (2.6) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it. The game's land decides.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/TriumfPalace.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/TriumfPalace.glb hit=<dir>/TriumfPalaceHit.glb
      blender -b --factory-startup -P view.py -- <dir>/TriumfPalace.glb <pictures> cross front near mid top sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline 32.0 x 26.5 m from OpenStreetMap. The podium stands 0.7 m out from it, its cornice 1.1 m.
- Floor to floor 3.4 m (the seller names rooms 3.1 m high), podium 10 m.
- Order of windows, balconies and arches from photographs of the finished houses of the same group (2022 to 2024) and of this one half finished (July 2025).

## Guesses

- The upper floors of this very house: in July 2025 they were not finished, they are built like its finished neighbours.
- Which side has two tall arches (here the longer one) and which has one; the rear is built like the front.
- The long podium that joins this house to the next ones is left out: only its part under the house is there.

The seven other houses have the same design. Houses B to H stand in OpenStreetMap at 10 floors or not at all; `tower.py` could build them with other places.
