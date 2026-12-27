# Grand Hayat, Tbilisi avenue

Folder `grand-hayat/`, ten models `GrandHayat1` … `GrandHayat10`: ten twisted towers of flats, 27 floors each. Blocks of five floors sit on a base of three, each block turned a little against the one below; long balconies with pale edges, a blank stone plate at one end of every side. `GrandHayat1` has the hall on the avenue with it. The numbers are those of the builder's site plan.

Each tower replaces **its own map house and nothing else**. All ten: turn -145.3 (counted as in `../first-outlines.json`), x to the north-west along the avenue, y away from it.

| model | way | east, north of tower 1 | z (estimated) |
|---|---|---|---|
| 1 | 377578060, lat 40.395901 lon 49.815350 | 0, 0 | 78.1 |
| 2 | 377578064 | 17.3, -58.7 | 78.1 |
| 3 | 587868517 | 51.7, -131.4 | 75.1 |
| 4 | 1066219493 | -4.5, -111.0 | 77.1 |
| 5 | 587868546 | -105.9, -113.8 | 86.1 |
| 6 | 377578063 | -138.6, -163.2 | 86.1 |
| 7 | 377578062 | -181.5, -117.8 | 84.0 |
| 8 | 888561767 | -157.2, -44.5 | 82.0 |
| 9 | 888561768 | -103.4, -37.7 | 82.1 |
| 10 | 377578061 | -43.3, -59.0 | 79.1 |

- Not part of it, they stay: the stepped white houses across the avenue (217841015, 217841016, 217931812, 217931814, 217931816 and their low links), the garages 377578065, the low houses 377577427 and 377577428, the filling station 219869539.
- The hall is not on the map. It fills x -61.3 to -18.4, y -21.0 to 20.4 of tower 1.
- Zero is the pavement. The heights are **estimated**: land of open-meteo.com, shifted by what the other buildings of the list differ from it. The game's land decides; every tower goes down 3.5 m.

      ./run.sh <folder>                     builds and checks all ten (30 s); `run.sh <folder> measure` prints the outer lines for lines.json
      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GrandHayat3.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GrandHayat3.glb hit=<dir>/GrandHayat3Hit.glb
      blender -b --factory-startup -P view.py -- <dir>/GrandHayat1.glb <pictures> avenue corner near up balcony back above far sky=<some .hdr>
      python3 ground.py [list]              ground.json and the ten entries of ../first-outlines.json

## Sizes and where they come from

- 24 floors of flats, numbers 4 to 27, on three floors of base: floor plans and site of the builder. The 51.6 m of the map are wrong.
- 88.6 m to the edge of the last block, 93 m with the roof houses. Two photographs solved together with the corners of the plan give about 89 m; 3.1 m from floor to floor, 13.2 m of base.
- A block is a square of 33.3 m, turned 4.4 degrees: floors 4-8, 14-18 and 24-27 with the clock, 9-13 and 19-23 against it (floor plans "type A" and "type B", the direction checked against the photographs). Inside it the walls stay straight, so a balcony grows from 0.3 to 2.7 m.
- The stone plate is 27 % of a side: at the left end of a side seen from outside on type A, at the right end on type B.
- Hall: 14.7 m high, solved from the photographs.

## Guesses

- The base of all towers but the first: no photograph shows it. It is built like that of tower 1, with stone plates at the ends and glass between. Tower 3 has a low part with an open terrace in the builder's plans, which is left out.
- The hall's two rear sides, its roof and the roof houses of the towers.
- Which window is a door and which is not; the plates of the walls behind the balconies.
- All ten begin with a block of type A (seen on three of them).
- The emblem over the name on the hall is left out, only the letters are there.
