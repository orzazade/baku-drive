# Curved glass tower of a bank, Pushkin street

Folder `bank-tower/`, name `BankTower`: the tower of Nikoil Bank at the station square. Pale green glass with a band at each floor and a round front to the crossing, a blue band over the second floor, a flat roof of green glass over a terrace with steps, a dark stone back that ends higher.

- Place: way 385592318 of OpenStreetMap, lat 40.379438, lon 49.851968, turn 49.7 (counted as in `../first-outlines.json`), x along the side to the square (south-east), y to the back (north-east). It replaces **this one map house and nothing else**.
- The terrace reaches 3 m and the glass roof 2.6 m before the outline of the map (steps 4.8 m). The nearest street of the map is 11 m further.
- Zero is the pavement. The height in `at` (-16.1) is **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it (the nearest is 221 m away). The game's land decides.
- Materials for the night: `Glass` are the rooms of the bank on the ground floor, `Glazing` are rooms (the closed bands between the floors too), `Lamp` are the word and the small lamps under the glass roof. There is no picture on the glass.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/BankTower.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BankTower.glb hit=<dir>/BankTowerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/BankTower.glb <pictures> crossing near above back sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

## Sizes and where they come from

- Outline from OpenStreetMap, the corners of the round front drawn as one curve.
- 16 floors (map). One floor 3.3 m, glass roof at 4.95 m, blue band at 8.3 to 8.95 m: from street photographs with people and cars as measure. Edge of the glass 55.7 m, dark back 59.8 m.

## Guesses

- The top: no photograph shows it. So how high the dark back rises, the edge of the roof and the machines are free, and so is the length of the curved steel bars at the left corner (only their lower end is seen).
- The rear with its windows and balconies.
- Where the steps lie on the terrace, to within a few metres.
- The sign says BANK in place of the brand.
