# Maiden Tower (Qız Qalası)

Laid stone by stone from code. `tower.py` is the building, `textures.py` the pictures of the stone, `view.py` the eyes for the test pictures,
`check.py` its numbers for the proof. The shared code is in `../kit`; the old masonry comes from `kit/relief.py`. Sources and licences: `SOURCES.md`.

| | |
| --- | --- |
| Tower | 1,496,000 triangles, 7 materials, pictures up to 2048 px, 58.3 MB |
| Hull for cars (`MaidenTowerHit.glb`) | 1,824 triangles, closed; the stairs are a ramp, the rock shelf is in it |
| Build on a Linux laptop | about 47 s, 1.7 GB of memory; two builds gave the same file. It lays 1,498,000 triangles; slivers go when equal corners are joined |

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
| Ribs | from 12.3 m; from 15.4 m on the front of the spur; 29 pairs, .24 m out and .20 m back |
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

The site falls from the door to the sea and to the lane behind. Two photographs do not agree how far: the foot of the end wall is about 1 m below the
door by one, 3.4 m by the other. Spur and old walls therefore have real stones down to -4 m and go on as plain wall to -6 m. The round tower has stones
down to -3 m. The ground may lie anywhere between.

## Colour

Stone, average, linear, red against green and blue against green:

| Photograph | Photo | Render |
| --- | --- | --- |
| Sea side, sun, front of the spur | 1.17 / 0.76 | 1.27 / 0.63 |
| Sea side, sun, end wall | 1.17 / 0.74 | 1.34 / 0.59 |
| Sea side, shade, end of the spur | 1.25 / 0.83 | 1.32 / 0.65 |
| Door side, cloud, ribs | 1.30 / 0.65 | 1.25 / 0.70 |
| Door side, cloud, wall | 1.37 / 0.58 | 1.21 / 0.71 |
| Back, sun, end wall | 1.13 / 0.64 | 1.32 / 0.59 |

The sun in `view.py` is a little yellow (1, .96, .89); under a white one the sunlit numbers are about 1.25 / 0.65.

Photographs in the sun give 1.13 to 1.27 / 0.56 to 0.83, two warm ones under cloud 1.30 to 1.42 / 0.51 to 0.65. The stone sits between them. `TAN` to `SAND` in `tower.py` are the six shades; `1.60` in `build.py` moves all stone at once.

## What stands around the tower, within 60 m

For the map; none of it is in the model. Read from the photographs and OpenStreetMap.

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
- Mortar patches lie where one photograph shows them; on the other sides their places are free.
- The third bastion, at the far end of the wall by the stairs, is missing.
- No moss and no plants grow in the joints.
- Single stones that have slipped or broken through are fewer than on the real wall at 8 to 11 m.
- The stairs start closer to the left of the door in the photograph and are a little steeper.
- It has not been looked at in Unreal yet.
