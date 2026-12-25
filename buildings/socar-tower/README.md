# SOCAR Tower

The twisted tower of the state oil company on Heydar Aliyev Avenue, with its low building, canopies and forecourt. Made from code. `shape.py` is the form as numbers,
`tower.py` the glass sails, the walls and the crown, `podium.py` what stands at the foot, `textures.py` the pictures, `view.py` the eyes for the test pictures,
`check.py` the proof, `lines.json` the outer lines it holds. Shared code is in `../kit`; nothing in it was changed. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `SocarTower.glb` | 344,325 | 9 | 25.1 | 24 s, 0.8 GB |
| `SocarTowerHit.glb` | 960 | | 0.1 | closed bodies; one can drive under the canopies and under the white frame's front edge |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/socar/SocarTower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/socar/SocarTower.glb hit=/tmp/socar/SocarTowerHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/socar/SocarTower.glb /tmp/pictures street close corner back above sky=<some .hdr>
```

`quick` leaves the corner shade out, for trials. Two builds gave the same file. Zero is as in `first-outlines.json`: the middle of the tower on the map, x to the right
of the front, y to the back, z up. Place and turn stay. Everything that touches the ground goes on 3 m below zero.

## The first model was wrong

Place and turn are kept. The plan is not, so the outer lines are more than 5 cm off and `check.py` holds the measured ones.

| | First model | Measured |
| --- | --- | --- |
| Form | two equal bodies, half a turn apart at every height, with a cleft in the middle of the front | one wide glass sail in front; the cleft is on the right side, from the ground to about 120 m; above that a second step opens at the back left |
| Outline at 31 m | 48 by 38 m | 46 by 49 m |
| Outline at the waist, 105 m | 44 by 42 m | 37 by 38 m |
| Outline at 146 m | 37 by 43 m | 33 by 35 m |
| Top | 209.1 m, flat | tip of the back sail 208.6 m, tip of the front sail 194 m; the cleaning machine reaches 211 m |
| Low building | none | 20 to 28 m high in front, 11 m at its tail, 55 by 118 m, bent round the left side |

### How the sizes were found

The cameras of three photographs were solved together with the plan of the tower at 14 heights: the front in 2016, the right front corner in 2019, the back in 2019 from
the rail yard 1.3 km away. The outline of the low building in OpenStreetMap and the known 209 m are the ruler. Average miss: 0.4 to 1 pixel in the two near photographs
(958 and 533 pixels wide), 2 to 3 pixels in the far one (0.3 m). The photograph of 2019 was straightened by its maker, so its middle lies far below the picture; without
that the low building lands 250 pixels off. Storeys: 4.65 m up to line 28, 4.57 m above.

## Shape and glass

- Panes 1.80 m wide. Up to line 28 each storey has one tall pane and three closed ones; above it stand ten pale ledges, 0.62 m deep, all round.
- Both sails run on 1.25 m past the walls behind them, with dark brackets on the back.
- Storeys 9 to 11 are darker on part of the front, as in 2016.
- The crown: front sail as a slanting blade, pointed back sail with a white tip, a grey metal house, the cleaning machine as it stood in 2019 and in June 2026.
- Glass is closed and shiny, no see-through material. Behind each pane a blind is painted, drawn to a different depth.

## Colour

Linear red / green / blue, front of the tower in morning sun, photograph of 2016. The white band of the low building is the yardstick.

| | Photograph | Render |
| --- | --- | --- |
| Front glass, low | .16 / .31 / .36 | .13 / .27 / .34 |
| Front glass, high | .07 / .18 / .25 | .11 / .23 / .33 |
| White plates | .85 / .90 / .90 | .74 / .78 / .83 |

## What the map must do, within 60 m

- Take away: the plain house of OpenStreetMap way 357399623 (the low building, now part of this file) and 357399633 (the tower).
- Grass: a wide lawn with low mounds in front and to the right, up to the wall along the avenue. A mound 1 to 1.5 m high lies right in front of the canopies, y -40 to -52.
- Paving: pale grey slabs. The model brings the piece under the canopies (x -22 to 37, y -37 to the tower); a path of the same stone leads from there to the avenue and to the
  door of the low building at x -36, y -36.
- Service road: from the right (x 100, y -37) to x 24, y -38, past the canopies; another one behind the tower at y 72 to 78. Lift gates at (91, -37), (91, 76) and (-84, -98).
- The six brown cubes on the right are in the model (x 43 to 73, y -52 to 34). The first three were measured, the other three stand on in the same row.
- Low grey walls and white sign posts between lawn and path; slim young trees, 5 to 7 m, in loose rows on the lawn; no old trees.
- Along the avenue: a beige stone wall, 1.2 m, with posts and stone urns, and the black street lamps with two bells.
- Must not be there: no trees, cars or houses in the bend between tower and low building; no fence, no scaffolding.

## What is guessed

- The outer side and the tail of the low building: no photograph after 2013 shows them. Its height at the tail comes from the sky seen over the bridge.
- The left wall of the tower (seen only along its surface, from the rail yard): it mirrors the sky there, so it is glass like the right wall.
- Doors under the canopies, back of the crown.

## What still differs

- High up the glass is a little brighter and bluer than in the photograph, low down a little darker.
- The real white plates have finer joints; the trays of the canopies are a little rounder.
- The grey frame that stood at the upper end of the cleft in 2019 was scaffolding and is left out.

## Proof

The last run of `check.py` ends with ALL GOOD (21 checks, 9 s). A copy with the storeys 0.3 m lower and the tip 1 m higher is refused: the outer
lines of the crown moved 36 cm, one spot lies on two faces.
