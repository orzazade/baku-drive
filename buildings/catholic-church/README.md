# Catholic Church of the Immaculate Conception

The Catholic church in Baku (Müqəddəs Məryəm Katolik Kilsəsi) on the corner of Nobel avenue, built from 2005 to 2007 by Paolo Ruggiero. It is built as it stood in **2024**,
the year of the newest free photograph of the outside (September 2024). The front to the court was last photographed in January 2023, the statue and the board with the name with it.

| | |
| --- | --- |
| Files | `CatholicChurch.glb` (16.0 MB), `CatholicChurchHit.glb` (what cars bump into, 276 triangles) |
| Triangles, materials, pictures | 305,303, 5, 6 |
| Build | about 45 s with 5 threads |
| Size | with the low houses 90.8 by 72.8 m; the tower 33.2 m high, with its cross 36.9 m; the ridge of the church 16.8 m |
| Zero | the paving of the court, in the middle of the outline on the map |
| Place | **x 2911.5, y 1133.4** in metres of the map; **40.38020702 N, 49.87678107 E**, the middle of OpenStreetMap way 286020253 |
| Turn | **81.4** (the first guess was **-8.6**, a quarter turn off). The front looks to the west, at İzzət Orucov street |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=CatholicChurch.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P check.py -- CatholicChurch.glb hit=CatholicChurchHit.glb
blender -b --factory-startup -P view.py -- CatholicChurch.glb <folder> court street side rear north above p_street p_far sky=<some .hdr> samples=40 scale=.5
```

`shape.py` holds the sizes, `church.py` all walls, roofs and the tower, `statue.py` the stone woman, `hull.py` the hull. The pictures of stone and concrete come from
`government-house/textures`. Sources and licences: `SOURCES.md`.

## Place and turn

- **Turn.** The first guess of -8.6 makes the long side to the avenue the front. The front is the west side: there lie the court, the glass gable, the door and the statue, which
  looks the same way. The walls on the map run 8.6 degrees off east, so the turn is 81.4. In the photograph of September 2024 four towers behind the church stand where the map has them
  with this turn.
- **Place** is right. The outline on the map holds the whole parish: the church in its south arm, a long low house by the street behind, and two more arms round two courts.
  The church is only the lower fifth of it. In metres of the model **the middle of the church roof is at x 40.1**, its front edge at y 0.
- **Outline.** The south arm on the map begins 36.4 m before the glass gable: this part is the paved **court**, with the covered walk on its left side. It is open, not a house.
  The tower on the map (way 355444365) is drawn as 14 by 15 m; in the photographs it is 3.8 by 7.6 m. Its height on the map (7 levels) does not fit either: 33.2 m.

| Lines, in the terms of `first-outlines.json` | x | y |
| --- | --- | --- |
| all heights | -44.85 to 46.00 | -36.42 to 36.45 |
| the walls (4.8 to 5.4 m) | -44.80 to 45.70 | -36.40 to 36.40 |
| the large roof (7.5 to 14 m) | 30.60 to 45.60 | -9.75 to 29.30 |
| the tower (20 to 30 m) | 30.65 to 34.45 | -9.75 to -2.20 |

## Shape

The cameras of seven photographs (2017, two of 2019, 2021, 2023, 2024 and one of 2012 from far) were solved together with the sizes below. What is left over is 4 points of pictures
1900 points wide, 2 to 15 cm on the church. The scale follows from the outline on the map and agrees with the height of the photographers' eyes (1.7 to 1.9 m).

| | |
| --- | --- |
| Large roof | two sloping planes of stone from 7.0 m to the ridge at 16.8 m, 11.7 m wide, 23.6 m long, three open joints at 6.2, 11.7 and 17.1 m |
| Glass gable | 0.6 m behind the edge of the roof, white grid of 0.98 by 1.6 m, stained glass behind it; sloping white panels between glass and roof |
| Rear gable | stone, with a cross of narrow glass slots 7.7 m high |
| Right side | a beam at 6.0 to 6.7 m on stone columns, narrow windows behind them |
| Block | 7.7 by 8.3 m, 6.9 m high, without a window to the court; the statue on it is 5.2 m high with its foot |
| Tower | 3.8 by 7.6 m, stands on pillars, its body from 6.1 to 33.2 m; 30 rows of slots on three sides, ten open floors to the back; iron cross to 36.9 m |
| Walk | wall and ribbed concrete roof 27 m long and 4 m deep on the left of the court, with a band of mosaic figures |

## Decided here

- **Guessed**: everything north of the church. No free photograph shows the long house, the two arms and their courts; one sees only that nothing there is higher than the trees by the avenue
  (about 6 m). They follow the outline on the map, two storeys, plain stone, windows in even rows. The left side of the church and of the tower repeat the right side.
- The **board with the name** of the church (gold letters on dark red, seen in 2023) is built. It names the church, not a shop. The three flag poles of 2012 are gone in 2021 and left out.
- The inside is dark. The stained glass is a loose pattern of coloured pieces, not the real picture, and the mosaic under the walk is one of standing figures without faces.
- Notices, a cabinet and cables on the wall of the walk are left out.

## Against the photographs

Colours were compared as means of patches in linear light:

| | photograph | model |
| --- | --- | --- |
| large roof in the sun (2024) | .606, .531, .472 | .456, .409, .379 |
| tower, right side in the sun (2024) | .755, .609, .442 | .455, .375, .268 |
| wall of the rear house in the sun (2024) | .600, .470, .300 | .479, .393, .277 |
| block, right side in the sun (2024) | .453, .361, .233 | .465, .361, .241 |
| glass gable (2017) | .050, .111, .141 | .052, .068, .085 |

The photograph of 2024 is exposed bright; the stone was kept darker and a little less yellow on purpose, because pale stone comes out too yellow and too clean in the game.
The same goes for the glass: darker and less green than in the photograph. The slabs at the top of the tower and near the ground are stained by rain, as in the photographs.

What still differs: the statue has softer folds and a plainer face; the stained glass shows loose pieces instead of the real picture, the mosaic simple figures; the real stone is
warmer and has more and larger stains under the edges of the walls; the sheet doors are darker brown than the paler ones of 2017.

## For the map

In metres of the model, x to the right of the front (south), y to the back (east).

- **Replaces** ways 286020253 and 355444365 (the tower).
- **Room.** Keep x -45 to 46, y -36.5 to 36.5 free. The two courts between the arms (x -35 to -15 and -4 to 25, open to the west) are empty and need ground, and so does the church court.
  A car can drive into the church court (x 35 to 45, y -36 to -9); under the walk it is 5.6 m high.
- **Height**, all on the paving. *Measured* in the photographs from the court: (38, -9) 0.0, (45, -9) 0.0, (33, -11) 0.0, (39, -30) 0.0. *Guessed*, as level: (47, 12) 0.0, (46, 37) 0.0,
  (-45, 20) 0.0, (0, 37) 0.0. In the photograph of 2024 the pavement by the avenue lies 0.3 to 0.4 m lower near (53, 45). The parts go 3 m into the ground.
- **Paving**: the whole court, x 30.7 to 45, y -36 to 0: pinkish cream blocks of 10 by 20 cm (linear about .37, .31, .36 in the shade), a low curb at x 45.
- **Garden** right of the court and church, x 46 to 53: lawn, a clipped yellow-green hedge 0.8 m high along the curb (x 46.5, y -36 to -9), behind it dark junipers 3 to 4 m high at
  about (49, -14), (49, -8), (50, 5), (50, 12), (50, 20), and grey-green olive trees 3 to 5 m high in a loose row at x 50 to 52, y -30 to 45 (2021 and 2024; spots within 3 m).
- **Fence** at x 53, y -40 to 45, then along the avenue behind (y 45): black iron bars between posts, 1.9 m high, on a cream stone foot 0.4 m high, with round ornaments. It is not part of the model.
- **Behind** (east, along the avenue): the same olive trees at y 39 to 44, then the pavement and Nobel avenue. Lamp posts 9 m high with one arm on the pavement, every 30 m.
- **Lawn** on the map to the north-west (way 1066742988): x -44 to 1.5, y -35 to -11.

## Checks

`check.py` ends with 0 on the finished file: no open edge, no look at the back of a face, no doubled plane, 24 spots measured in the photographs within 19 cm.
Two builds gave the same two files, byte for byte.

A wrong model has to fail. In a copy the tower stands 1 m too far back and its roof is left out; the copy is built and checked the same way (exit 1):

```
FAIL footprint, the large roof: moved 55.0 cm (at most 5)
FAIL footprint, the tower: moved 100.2 cm (at most 5)
FAIL 178 open edges, 105.8 m, of 56,298 looked at
FAIL 178 of 88,943 looks at the house end on the back of a stone
FAIL 2 of 120,000 spots lie on two faces in one plane
FAIL tower, front left: the model passes 900 cm from the measured spot (at most 30)
FAIL tower, front right: the model passes 900 cm from the measured spot (at most 40)
FAIL walk, free edge of the roof: the model passes 32 cm from the measured spot (at most 30)
FAILED: 8 checks in 6 s
```
