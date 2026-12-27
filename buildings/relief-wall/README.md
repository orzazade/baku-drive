# Relief wall on Rashid Behbudov street

Folder `relief-wall/`, nine models `ReliefWall1` … `ReliefWall9`: 293 m of wall along the west pavement. A low wall with small brown tiles; behind it stand pairs of sand-coloured concrete plates, a low one with a flag and a taller one with a coat of arms, 34 pairs in all.

**It replaces no map house.** The small houses behind it (-104551, -104668, -104707, -104794, -104879, -105038, -105086) stay.

It is cut in pieces because the street climbs about 13 m. The slope of 4.3 % is in the models; put the middle of each piece on the land.

| piece | lat, lon of its middle | turn | z (estimated) | pairs |
|---|---|---|---|---|
| 1 | 40.386371, 49.840481 | -106.1 | 16.4 | 4 |
| 2 | 40.386662, 49.840371 | -106.1 | 17.9 | 4 |
| 3 | 40.386953, 49.840262 | -106.1 | 19.3 | 4 |
| 4 | 40.387244, 49.840151 | -106.1 | 20.8 | 4 |
| 5 | 40.387535, 49.840041 | -106.1 | 22.2 | 4 |
| 6 | 40.387789, 49.839945 | -106.1 | 23.5 | 3 |
| 7 | 40.388042, 49.839844 | -108.0 | 24.7 | 4 |
| 8 | 40.388329, 49.839721 | -108.0 | 26.2 | 4 |
| 9 | 40.388581, 49.839614 | -108.0 | 27.5 | 3 |

- x runs up the street (north), y away from it (west), zero is the pavement at the front of the low wall. Turn counted as in `../first-outlines.json`.
- Line: way 382241097 of OpenStreetMap (barrier=wall), about 10 m west of the middle of the street. The first plate stands 2.6 m after the southern end; the wall bends once, between piece 6 and piece 7.
- The heights are **estimated**: a straight line through the land of open-meteo.com under the wall, shifted by what the other buildings of the list differ from it.

      ./run.sh <folder>                     builds and checks all nine; `run.sh <folder> measure` prints the outer lines for lines.json
      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ReliefWall3.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ReliefWall3.glb hit=<dir>/ReliefWall3Hit.glb
      blender -b --factory-startup -P view.py -- <dir>/ReliefWall3.glb <pictures> street near front back sky=<some .hdr>
      python3 ground.py list                the nine entries of ../first-outlines.json

## Sizes and where they come from

- One pair of plates repeats every 8.4 m: the joints of seven pairs in three photographs lie on one line of perspective, the width of the street gives the scale (about 5 % unsure).
- Low wall 1.15 m, low plate up to 4.3 m, tall plate up to 5.0 m: from people who stand before the wall.
- The left end of each plate stands about 30 cm further out than the right one, so every joint is a dark step.
- Two kinds of flag take turns: three folds hanging on the left, or the end fluttering on the right.

## Guesses

- The pictures inside the shields: the photographs do not show them clearly. Six of our own (tower, sun and waves, tree, mountains, ship, jug), not the arms of real towns.
- The back, the steel posts, and that the wall looks the same up to its northern end.
- ground.json is empty: the wall stands in the pavement.
