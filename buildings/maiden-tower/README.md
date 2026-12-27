# Maiden Tower (Qız Qalası)

Laid stone by stone from code. `tower.py` is the building, `textures.py` the pictures of the stone, `view.py` the eyes for the test pictures,
`around.py` what is built round the tower, `../old-city/tower_ground.py` writes `ground.json`
(lawns, paving, trees for the map), `check.py` its numbers for the proof. The shared code is in `../kit`; the old masonry comes from `kit/relief.py`. Sources and licences: `SOURCES.md`.

| | |
| --- | --- |
| Tower | 1,164,000 triangles, 9 materials, pictures up to 2048 px, 54.7 MB |
| Hull for cars (`MaidenTowerHit.glb`) | 2,164 triangles, closed; steps are ramps; the stairs are a ramp, the rock shelf is in it |
| Build on a Linux laptop | about 65 s. It lays 1,483,000 triangles; what lies buried and slivers go |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/tower/MaidenTower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/tower/MaidenTower.glb hit=/tmp/tower/MaidenTowerHit.glb
nice blender -b --factory-startup --python-exit-code 1 -P view.py -- /tmp/tower/MaidenTower.glb /tmp/pictures street door sea spur above back sky=<some .hdr>
```

The first command writes the tower and the hull side by side. The second stops with 1 if anything is wrong. A trial build with `gpu=OPTIX` takes
the corner shade from the graphics card; the final file is always made on the processor.

## How the sizes were found

x runs along the spur, y to the back (north-east), z up, metres. Zero is the middle of the round tower, on the ground at the door.

The cameras of four photographs were solved together with the main sizes, and `view.py` keeps them (`p229`, `p209`, `p230`, `p215`), so a render can
lie next to its photograph. A drawing of the plan gave the outline; it puts the door at -158.9 degrees, the cameras say -158.6.

| | |
| --- | --- |
| Tower | 16.5 m across at the ground, 15.6 m at 2.2 m, 15.0 m at the top; 28 m high (both known sizes) |
| Ribs | from 12.3 m; from 15.4 m on the front of the spur; 29 pairs, .27 m high and 8.6 cm out, .17 m high and 7.5 cm back |
| Spur | square foot up to 15.4 m, round above, top at 26.4 m |
| Door, inscription | sill at 2.8 m, slabs at 14.7 m |
| Old walls | along the spur 9.9 m, middle bastion 7.35 m, end wall 8.9 m, wall by the stairs 5.95 m |

### Where it leaves the first model, and why

`first-outlines.json` has a spur that narrows evenly to a tip at x = 18.8, and a tower 16.6 m thick up to the top. The photographs and the plan show:

- The spur is not in the middle. Its back runs off the tower as a straight tangent, its front leaves at y = -0.55, bends, and ends in two corners at
  (20.1, -2.2) and (21.6, 2.0).
- The tower is wide only at its foot. At 1 m the radius is .48 m less than in the first model, higher up .55 to .66 m less. `check.py` holds every
  height to 5 cm of these differences.
- Old walls reach out to x = 30 behind and beyond the spur. The first model had none.

The turn of 16.7 degrees and the place stay: they agree with OpenStreetMap.

## Ground

The game's own ground, metres over zero, is in `around.land()`: at y -25: 0.2 (x -20), -0.6 (x 0), -1.2 (x 20); at y -5: 0.9, 0.0, -0.4; at y 15: 1.5, 0.6, 0.3.
East of x = 20 nobody has read it; there it falls on, a quarter flatter (-1.4 at the lamp). The things below stand on it, and go on 3 m deeper. **If the ground at
(37, -20) or (45, -5) lies more than 30 cm from -1.4 and -0.6, change `land()`; everything moves with it.** Stones have relief down to -2 m, plain wall below.

## What stands round it (`around.py`)

| Thing | Where | Size |
| --- | --- | --- |
| Way to the tower, between two pale kerbs | (36.9, -20.6) to (18.2, -14.8) | 3 m wide, level at -0.80; steps up from the pavement, five more go on down in the ground |
| Low dark wall with a pale cap, a bed of flowers behind it, three steps through it | (37.8, -18.8), (41.5, -16.7), (49, 7.2) | .4 m thick, .42 to .62 m high; bed 1.35 m wide |
| White planters with clipped bushes | five along the pavement | 1.15 m across, .56 m high |
| White lamp with one globe over six | (42.9, -20.9) | 7 m high to the tip |
| Benches, white posts | along the low wall | 1.6 m; .9 m high |
| Broad steps along the old north wall, a level way above them | from (.6, 10.7) to the north-west | 3.7 m wide |
| Round wall of rough stone with roll and cap, earth on top | across the lane, round end at (4.2, 18.5) | top at +3.0 |

Lawns, paving, lane and 37 trees and bushes are in `ground.json`: olives and flowering bushes on the sea side, tall dark planes in the small park behind.

## Colour

What counts is how much light the stone itself throws back, not how it looks in one picture. It was measured on photographs taken in different light (Commons "Qiz qalasi.jpg" in the morning,
2019 view of the square, a view from the garden, the Hajinski house beside it) against white things in the same sun: white cloth, the white lamp post, the painted house.

| Place | Photographs (red, green, blue, linear) | File |
| --- | --- | --- |
| Round wall, 1 to 12 m | .33 .25 .19 | .336 .260 .181 |
| Ribs, 13 to 26 m | .27 .205 .155 | .280 .217 .154 |

`check.py` works these out from the file (picture times corner colour, by area) and fails when one is more than 12 % off. No sun and no sky is in it, so it holds in every light. In round 2 the stone
threw back only .06 to .11: that is why the tower stood in the game like a dark brick chimney. `DAY` in `build.py` moves all stone at once.

## Round 3, 27 Dec 2026

- Colour by the table above. Differences from stone to stone are half of what they were; upright joints on the ribs are closed, so the long level shadow lines count and not single bricks.
- The third bastion: the wall by the stairs ends round, 5 m across (photograph from the north, about 2017).
- More slipped, eaten and lost stones between 7 and 12 m; courses at the foot more uneven in height; small tufts of green in the joints.
- Stairs steeper and closer to the door.
- `ground.json` new, in the metres of the game: setts and slabs instead of one smooth sheet, 23 trees instead of 37, only where photographs show some, nothing over the sunken court of `../old-bazaar`.

## Round 2, 26 Dec 2026

- Stone cut flat: lumps and rounded edges a quarter to a tenth of before, in the shape and in the normal picture. Age shows in the joints and in single eaten stones.
- Ribs thinner, sharp and shorter stones, uneven by up to 5 cm, broken in places; the dark line under each is real shadow. Lichen darkens them.
- Dark grey-brown instead of cream. Front of the spur lighter, with old mortar; low on it the outer skin has fallen off under a ragged edge. Two spots of pale
  new stone on the round part, the courses under the top ochre.
- Steps, low wall, bed, planters, lamp, benches, round wall, and `ground.json`.

## What stands around the tower, within 60 m

Read from the photographs and OpenStreetMap; `ground.json` holds what the map needs of it.

- Door side: pale beige rock and stone paving, laid flat, bare up to the wall; average colour of the paving in the sun #E9DDCC. A carved stone figure, sitting, some metres to the right of the door.
- Behind (north-east): a lane of grey cobbles (half in shade, average #949A90) with a pale stone kerb and a strip of gravel along the walls. Stone steps climb beside the wall
  by the door, next to a low round wall of rough stone. Black lamp posts with one lantern.
- Sea side: lawn up to the rock shelf, paths of pale slabs, a low stone edge at the pavement. Crape myrtle and hibiscus in flower, olive trees, a yucca,
  benches of wood and iron, short round pale posts, black bins, floodlights in the grass.
- City side: tall dark trees behind the wall by the stairs. Low excavated walls behind an iron fence.
- Farther out: the Hajinski house about 52 m east, ruins of a church about 24 m west and 48 m south, the site of the old bazaar about 49 m west,
  domes of a bath house to the north-west, Neftchilar avenue to the south.
- Must not be there: grass or trees on the paving at the door, cars right at the foot, or a building in the garden between the tower and the avenue.
  The only thing seen there is a small ticket kiosk with a grey dome.

## What still differs from the photographs

- The inscription is a likeness of the Kufic line and cannot be read.
- Mortar patches lie where photographs show them; on the north and east their places are free.
- The tufts in the joints stand at free places. Photographs show a few, not where each one is.
- Round 3 has not been looked at in Unreal yet.
- The big lamp stands on the tower's side of the street; on the photographs it is across the road.
- The game's ground is smooth: the steps in the north climb to a level way, where the real ones lead to a higher street.
