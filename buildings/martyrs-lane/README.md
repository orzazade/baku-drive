# martyrs-lane: the Alley of Martyrs and the other memorials

    B="flock /tmp/baku-build.lock nice blender -b --factory-startup --python-exit-code 1 -P"
    $B martyrs-lane/build.py -- out=<dir>/MartyrsLane.glb                    # all pieces, writes pieces.json
    $B martyrs-lane/build.py -- out=<file>.glb only=LaneWall,BenchWall       # some pieces, for a look
    $B martyrs-lane/check.py -- <dir>/MartyrsLane.glb again=<second>.glb     # must end with 0
    python3 martyrs-lane/spots.py                                            # writes places.json and ground.json
    nice blender -b --factory-startup -P martyrs-lane/view.py -- <file>.glb out=<dir> lanelong turk      # pictures, eyes in scenes.py

One mesh per piece at the origin: x to the right, y to the back, z up, the front looks to -y, the pivot is the middle of the foot on the ground.
`flame.py` tower and fire, `lane.py` the walk, `war.py` Turkish and British memorials, sign, torch, flags, `others.py` Khojaly, 20 January, Tesla, Dede Gorgud, `laid.py` paints and shade, `cut.py` cutting openings, `spots.py` places.

Out of respect the slabs carry no names, no portraits and no dates: plain dark stone and flowers.

## The pieces

Width, depth, height above the ground in metres. All together 1,218,953 triangles, 60.5 MB, 205 places.

| Piece | Size | Triangles | Places |
|---|---|---|---|
| `EternalFlame` | 10.9 x 10.9 x 20.7 | 108,812 | 1 |
| `EternalFlameFire` | 1.1 x 0.6 x 1.5 | 5,148 | 1 |
| `LaneWall` | 8.0 x 2.9 x 2.5 | 12,482 | 5 |
| `LaneWallClose` | 8.0 x 2.9 x 2.5 | 13,724 | 5 |
| `LaneWallGrass` | 8.0 x 2.9 x 2.5 | 20,762 | 5 |
| `LaneWallEnd` | 0.5 x 3.0 x 2.5 | 692 | 2 |
| `BenchWall` | 4.0 x 0.8 x 0.9 | 180 | 66 |
| `BenchEnd` | 0.4 x 0.8 x 0.9 | 72 | 4 |
| `LaneLamp` | 1.0 x 0.4 x 4.4 | 1,478 | 22 |
| `TerraceWall` | 4.0 x 0.5 x 1.0 | 32 | 25 |
| `TerracePier` | 1.1 x 0.7 x 1.0 | 264 | 27 |
| `LaneSteps` | 5.8 x 6.9 x 1.7 | 1,836 | 8 |
| `TurkishMemorial` | 8.9 x 5.2 x 7.0 | 7,010 | 1 |
| `TurkishWall` | 4.0 x 1.4 x 1.0 | 2,344 | 8 |
| `FlagTurkey` | 1.1 x 0.3 x 8.1 | 1,532 | 5 |
| `FlagAzerbaijan` | 1.1 x 0.3 x 8.1 | 1,544 | 6 |
| `BritishMemorial` | 3.0 x 0.7 x 2.1 | 43,264 | 1 |
| `AlleySign` | 6.9 x 1.7 x 3.1 | 41,428 | 1 |
| `TorchColumn` | 1.8 x 1.8 x 11.0 | 1,488 | 1 |
| `TorchFire` | 1.1 x 0.6 x 11.6 | 5,148 | 1 |
| `KhojalyMother` | 9.2 x 9.2 x 8.6 | 305,446 | 1 |
| `JanuaryGroup` | 4.5 x 3.8 x 5.8 | 282,632 | 1 |
| `JanuaryWall` | 6.0 x 0.6 x 3.9 | 366 | 6 |
| `TeslaMonument` | 12.7 x 4.7 x 5.1 | 164,170 | 1 |
| `GorgudBook` | 19.6 x 19.6 x 7.1 | 197,099 | 1 |

## How the pieces fit

| Piece | Repeats every | Goes with |
|---|---|---|
| `LaneWall`, `LaneWallClose`, `LaneWallGrass` | 8 m, in any order | one `LaneWallEnd` at each open end |
| `BenchWall` | 4 m | `BenchEnd` at each open end |
| `TerraceWall` | 4 m, also as chords round a bend | a `TerracePier` on every joint, it hides the angle |
| `TurkishWall` | 4 m | round the square of the Turkish memorial, three sides |
| `JanuaryWall` | 6 m, as chords | behind `JanuaryGroup`; it bends towards the group, so the fronts meet and only the backs open a little |
| `LaneSteps` | 6.94 m along the slope | 11 steps of 15 cm and a landing |
| `EternalFlameFire`, `TorchFire` | | same place and turn as `EternalFlame` and `TorchColumn`; material `Flame`, the game lights and moves it |

## How high each piece stands

- Everything takes the height of the ground at its own spot. Nothing is longer than 12 m along the slope; walls, steps and the tower go 3 m into the ground, the rest 1.5 m.
- The walk is close to level. In the photos the top of the slab wall and the foot of it run on in one line, so neighbours of `LaneWall*` stand at the same height. If the ground of the game falls under it, let the row keep the height of its middle and step at a joint, never tilt a piece.
- The bench wall opposite steps down by 2 to 4 cm from one 4 m piece to the next in some photos, towards the tower. 0 is fine too.
- `LaneSteps` has its pivot half way up: its low end lies 0.825 m below, its high end 0.825 m above. The front looks downhill. Flights that follow each other therefore stand 1.65 m apart. The four flights from the end of the walk rise 6.6 m up the hill (43 steps on the map, 44 here). The map says these steps go down; photos show that they go up from the walk.
- `TerraceWall` and `TerracePier` stand 1.0 m above the terrace, all at one height. The terrace is flat, and level with the end of the walk. Outside the wall the ground falls towards the sea.
- The slab wall stands 2.48 m above the walk, the hill behind it reaches to just under its coping.

## What stands within 60 m

- Tower: the terrace with its low wall, the end of the walk, the road to the funicular on the sea side, pines up the hill. Seen behind it on every photo from the walk: the three Flame Towers, about 600 m to the west and north-west.
- Walk: pines behind the slab wall, clipped cypresses behind the bench wall, lawns with single graves (not made).
- Turkish memorial: square with brown paving, ten flags, tall pines on three sides, the mosque about 60 m to the north.
- British memorial: under trees, beside the path that comes from the walk.
- Entrance: one round house of one storey at x -1300, y -1337 (not made), 18 steps.
- Khojaly: traffic island of 10 by 9 m between two one-way roads, blocks of nine and more storeys to the south.
- 20 January: in an oval of paving inside the big junction, wood of pines behind the red wall, roads on the east side.
- Dede Gorgud: middle of a round path in the park, tall narrow cypresses round it, a pond 30 m to the east.
- Tesla: small park, the bus stop and the street 30 m to the south, houses behind it.

## Which way they look

The tower, the walk and its walls are sure. Turkish memorial: the path on the map ends at its front and one photo was taken 37 m in front of it. 20 January: the sun in a photo of 30 October, 10:05, fits a front to the east. Dede Gorgud: the pond lies east of it on the map and stands on the left behind it in the photo, so the photo was taken from the north-north-west; that side is the front. British memorial, Khojaly and Tesla are likely only: the front looks to the path or the nearest road.

## Colours, measured

Means of the same spot, red/green/blue 0 to 255, in the photo and in the picture made beside it. Light differs from photo to photo; the paint was set so that the two agree within about 15; Khojaly and the slabs are brighter, the notes say why.

| Spot | Photo | Made |
|---|---|---|
| tower, stone in the sun | 183/156/118 and 207/190/160 (two photos) | 212/189/153, then painted 10 % darker |
| tower, stone in the shade | 143/107/69 | 152/131/105, then painted 10 % darker |
| walk, polished dark slab | 33/33/32 | 45/48/53 (more open sky in it, no trees) |
| walk, grass | 95/99/64 | 94/108/77 |
| 20 January, bronze | 105/100/93 | 103/102/95 |
| 20 January, red wall | 151/104/93 | 145/104/105 |
| Tesla, glass | 144/174/168 | 137/171/176 |
| Tesla, pale wall | 212/206/195 | 223/220/200 |
| Khojaly, dress of the mother | 56/58/78 (against the light) | 87/82/83 |
| Khojaly, front of the pedestal | 41/45/56 | 78/77/81: polished, it shows the open sky here and a street there |

## What still differs from the photos

- Tower: the pierced strips repeat one star; the real ones change from strip to strip. The stone is cleaner than the real one.
- Walk: the real wall carries graves with portraits; here every slab is empty, so it looks calmer than the place is. Upper half of the walk: only the bench wall and lamps, no photo shows its hill side clearly.
- Turkish memorial: the long text is thin bars, only its last two lines are words. No names on the wall.
- British memorial: the words of honour and the regiments can be read, the names of the fallen are thin bars on purpose.
- Khojaly: letters without serifs; the people on the relief are simpler, only one side has a relief because no photo shows the others.
- 20 January: faces are calmer than the real ones, the rock is rounder. The back was never seen in a photo; it is plain rock.
- Tesla: the glass is not see-through, the broken lines on it are straighter.
- Dede Gorgud: one photo from one side. The holes, the clumps of leaves and the old man's face stand where they do there; the many small figures are only hinted at, the back copies the front.
- Not seen from behind in any photo: British memorial, Tesla, Khojaly, 20 January, Dede Gorgud.

## Checks

Run on a Linux laptop on 26 December 2026: 25 pieces, 77,877 edges without a neighbour looked at, a second build compared byte for byte (sha256 begins 9c1db3a3fd52cbe1): `all right`, exit 0. With `spoil=end` (one end of a wall piece lifted by 3 cm in memory) it says `WRONG  LaneWall: ends do not meet, 3.0 cm apart` and three more lines, exit 1.

## Left out

- Crystal castle (6336, 5837), mugham instruments (-470, -172), clock at Sabunchu (10161, 7685): on the map, but no photo in Commons, in the Wikipedias or in web search that shows them.
- Single graves on the lawns, the round house at the entrance, the mosque.
