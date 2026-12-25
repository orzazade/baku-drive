# Azersu Tower

The tower of the water company on Heydar Aliyev Avenue, with the low hall round its foot. Made from code. `shape.py` is the form as numbers, `tower.py` the glass skins,
slats, end walls and roof, `hall.py` the hall, `textures.py` the pictures, `view.py` the eyes for the test pictures, `check.py` the proof, `lines.json` the outer lines it
holds. Shared code is in `../kit`; nothing in it was changed. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `AzersuTower.glb` | 193,159 | 8 | 14.5 | 14 to 21 s, 0.6 GB |
| `AzersuTowerHit.glb` | 268 | | 0.02 | two closed bodies, tower and hall |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/azersu/AzersuTower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/azersu/AzersuTower.glb hit=/tmp/azersu/AzersuTowerHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/azersu/AzersuTower.glb /tmp/pictures street close corner back above crown sky=<some .hdr>
```

`quick` leaves the corner shade out, for trials. Two builds gave the same file. Zero is as in `first-outlines.json`: the middle of the tower on the map, x to the right of
the front, y to the back, z up. Place and turn stay. Everything that touches the ground goes on 3 m below zero.

## The first model was wrong

Place, turn and height are kept. The plan is not, so the outer lines are more than 5 cm off and `check.py` holds the measured ones.

| | First model | Measured |
| --- | --- | --- |
| Tower at the ground | x -22.9 to 22.9, y -14.2 to 14.2 | x -13.0 to 24.4; 13 m deep at the left end, 27 m at the right end |
| Tower at its widest | the same box | x -25.1 to 25.7, y -12.7 to 12.7, 50 m up |
| Left edge | straight | swings out up to 50 m and then back in to the peak |
| Top | flat | slants from the peak on the left, 124.2 m, to 105.3 m on the right |
| Hall | none | x -27.7 to 43.3, y -29.1 to 31.1, 4.6 m high on the left, 12.9 m on the right |

### How the sizes were found

The camera of the front photograph (2016) was solved together with the edges of the tower; average miss 1 to 3 pixels of 814. The rail yard photograph (2019) has its place
written in the file and gives the back. Both together give a peak of 130 m. The known height is 124 m, so everything was made 4.6 percent smaller, which also fits the width
on the map better. If a survey ever says 130 m, set `K = 1.` in `shape.py`.

## Shape and glass

- Front and back are the same: a glass skin like a drop, round it a wave of grey slats, four to a storey, and to the right a second glass skin 0.85 m further back.
- 28 storeys of 4.67 m. Panes 1.63 m wide; each storey has one tall pane and two narrow ones.
- White bars on the drop: one level, one rising, one falling in each group, every storey one pane further to the left.
- Both skins run on past the end walls, 2.6 m on the left and 2.4 m on the right, held by dark brackets. Left end wall: silver plates. Right end wall: glass.
- The roof lies 3 m below the glass edge. The arm of the cleaners stands out over the right side, as in 2019.
- Glass is closed and shiny, no see-through material. Behind each pane a blind is painted, drawn to a different depth.

## Colour

Linear red / green / blue, rail yard photograph of 2019. A pane sends back about .27 / .37 / .43 of the sky, as measured there (glass .116 / .198 / .285 under a sky of
.394 / .510 / .631). The photograph of 2016 was made much bluer by its maker and was used for the shape only.

## What the map must do, within 60 m

- Take away: the plain house of OpenStreetMap ways 357399630 (tower) and 1378968133 (hall).
- In front, y -46 to -120: a park with lawns and pale paths, OpenStreetMap way 1063366779. A pale footway runs all round the hall (way 1063366780); the model brings its first
  2.9 m. The paths 1378968127 to 1378968135 lead from it to the avenue.
- Service road on the right: from (94, -80) over (71, 15) to (48, 128). Another one on the left, x -40 to -54, with a lift gate at (-45, -23).
- The street Ələsgər Qayıbov passes on the left at x -54. Rows of pines and cypresses stand along it.
- Along the avenue: a beige stone wall with stone urns and the black street lamps with two bells, as in front of SOCAR Tower.
- Must not be there: the plain white wall and the yellow hedge right in front of the hall. They stood there in 2016, before the park was made.

## What is guessed

- The back half of the hall and its doors: the outline is from the map, the heights are those of the front half.
- The right end wall is known from one photograph taken from the air in June 2026.

## What still differs

- The real glass is a little greener; the first storeys show the white wall that stood there, not our lawn.
- The fascia of the hall is really one smooth curve; here it is made of flat pieces about 2 m long.

## Proof

The last run of `check.py` ends with ALL GOOD (22 checks, 4 s). A copy made 0.4 percent bigger (`K = .958`) is refused: the outer lines moved 11 to 104 cm.
