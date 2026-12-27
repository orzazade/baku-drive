# Central Bank of Azerbaijan

The head office of the Central Bank on Heydar Aliyev Avenue 167, by Coop Himmelb(l)au, with its portal, paved island, gatehouses, rear hall, fence and garage ramp. Made from
code, as it stood in **June 2026**: finished, opened on 3 June 2026, no cranes and no scaffolding. `shape.py` is the form as numbers, `tower.py` the glass and the roof,
`grounds.py` the portal and all that stands on the ground, `textures.py` the pictures, `view.py` the eyes for the test pictures, `check.py` the proof, `lines.json` the
outer lines it holds. New in `../kit`: `twist.py`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `CBATower.glb` | 112,241 | 9 | 10.8 | 8 to 17 s, 0.5 GB |
| `CBATowerHit.glb` | 760 | | 0.1 | closed bodies; one can drive under the roofs of the gatehouses |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/cba/CBATower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/cba/CBATower.glb hit=/tmp/cba/CBATowerHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/cba/CBATower.glb /tmp/pictures street door corner back above sky=<some .hdr>
```

`quick` leaves the corner shade out, for trials. Two builds gave the same file. Zero, place and turn are those of `first-outlines.json`. Everything that touches the ground
goes on 3 m below zero. The code thinks in the axes of the architects' site plan (x along the avenue to the north-east, y away from it); `shape.to_model` turns them.

## The outline of the map was rough

There was no first model, only the outline of OpenStreetMap (way 1513911772). It is a drawing after a satellite picture and up to about 8 m off at single corners. The right corners, in
model axes at the ground, are `shape.to_model(shape.FOOT)`; the glass is 67 m wide at the foot and 46 by 26 m at the top.

| | Known | Model |
| --- | --- | --- |
| Top, at the back | 163.8 m | 163.7 m |
| Top, at the front | | 150.7 m |
| Floor to floor | 35 floors | 4.28 m, first line at 0.68 m |
| Walls stand upright from | | 119.6 m |

### How the sizes were found

The architects' site plan, elevation and section gave the first numbers. Then the cameras of five photographs were solved together with the form (corners of the roof, floor height,
the curve of the walls): two of the architects' street photographs, one from far east on the avenue, one from the air, one from a drone 1 km away. Every floor line on the front
corner was used from the ground to the roof. Average miss 1.3, 1.7 and 2.4 pixels in the street photographs (1400 to 1800 pixels wide), 2 and 3 in the two others.

## Shape and glass

- The plan at the top is a rectangle with a step at each front corner. Below 120 m each corner swings out on the same curve to a heart-shaped foot. Between the two halves of the
  back an upright flat wing fills the gap, widest at the ground and gone at 120 m.
- Panes keep one width, 1.5 m. Where a wall grows, new ones begin at its ends. Where a pane would be bent it is two flat triangles with a bar between them: the lowest 15 to 16 floors.
- Three floors of the front (18, 22, 31) have six vents with a slanting bar.
- Roof of pale plates, sloping to the avenue, with a slot where the cleaning machine lies folded. Small lamp brackets on the corners at floors 9, 19, 29 and at the top.
- Glass is closed and shiny, no see-through material. Behind the panes offices, round columns and, in the top floors, the open frame are painted.
- The portal is 17 m high, 8 m wide, leans back with the glass, and has a tall window, a dark stepped ceiling, a revolving door and two side doors.

## Colour

Linear red / green / blue, photograph under a half-cloudy sky, picture under another half-cloudy sky. What the glass mirrors differs, so only the order counts.

| | Photograph | Render |
| --- | --- | --- |
| Front glass, high | .23 / .41 / .57 | .18 / .30 / .48 |
| Front glass, middle | .12 / .18 / .24 | .16 / .25 / .40 |

Portal plates in full sun in the photographs: .58 / .60 / .63. Paving in full sun: .63.

## What the map must do, within 60 m

Numbers in plan axes; `shape.to_model` turns them into model axes.

- Take away: the plain house of OpenStreetMap way 1513911772 and every house, wall or tree of the old building site inside x -95 to 110, y -46 to 155.
- **Open the ground for the garage ramp**: the road falls from (97, 52) in a bend to its mouth at x 47, y 80 to 95, 4.7 m deep. If the ground stays closed only its low walls look out.
- Ground at zero is the ring road round the paved island: pale tan slabs, 8 to 10 m wide. The island itself (0.12 m high) is in the model.
- Lawns left, right and behind the ring road, short and green, with straight pale kerbs and paths. In the lawns some low grey boxes for air and stairs, 1 to 2.5 m; not built.
- Two service roads of asphalt from the avenue to the gatehouses, with lift gates. Gatehouse west: x -88 to -61, y -18 to 2. Gatehouse east: x 60 to 102, y -18 to 18.
- Between fence (y -46) and kerb of the avenue (y -57): a clipped hedge, 0.8 m, and a loose row of pines and young cypresses, 5 to 9 m, then a pale pavement.
- Along the avenue: black street lamps with two bells and gold rings, small flags on them. The middle of the carriageway is at y -72.
- East of the east gatehouse stands an old yellow stone house of three floors with a brown roof; it stays.
- Must not be there: cranes, scaffolding, building huts, trees on the paved island, cars on the island.

## What is guessed

- The back below 20 m and the rear hall: seen only from above and during construction (2023 to 2025). The number of machines on its roof is right in kind, not counted.
- The end of the ramp behind its mouth is a dark wall after 5 m.
- The three poles are bare: their flags are `FlagSmall.glb` (flag-pole/places.json).

## What still differs

- In the photographs the glass is a little darker and more blue-green low down on the narrow front corner.
- The metal of the manat sign is plain white; the real one has brushed bands.
- Real vents stand open by a hand; here only the bar shows.

## Proof

The last run of `check.py` ends with ALL GOOD (22 checks, 5 s). A copy with the floor lines 0.3 m higher, the roof 1 m lower and one wall left out is refused: six checks fail
(roof line moved 61 cm, glass 32 cm off the measured corner, 603 looks through the missing wall).
