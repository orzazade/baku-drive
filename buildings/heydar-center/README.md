# Heydar Aliyev Center

One white skin on spline curves, built from code. `skin.py` is the skin with its folds and panels (`skin.json` holds its control points), `edges.py` the rims,
undersides and glass fronts, `plaza.py` the square, the first stairs and the hull, `textures.py` the pictures, `view.py` the eyes for the test pictures,
`check.py` its numbers for the proof. The shared code is in `../kit`; nothing was changed there. Sources and licences: `SOURCES.md`.

| | |
| --- | --- |
| Center with its square | 713,789 triangles, 6 materials, 14 pictures up to 2048 px, 25.6 MB |
| Hull for cars (`HeydarCenterHit.glb`) | 1,892 triangles, closed; square and walls are in it, the stairs are ramps |
| Build on a Linux laptop | 44 s, 1.1 GB of memory; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/center/HeydarCenter.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/center/HeydarCenter.glb hit=/tmp/center/HeydarCenterHit.glb
nice blender -b --factory-startup --python-exit-code 1 -P view.py -- /tmp/center/HeydarCenter.glb /tmp/pictures street door corner back above sky=<some .hdr>
```

The first command writes the building and the hull side by side. The second stops with 1 if anything is wrong. A trial build with `gpu=OPTIX` takes
the corner shade from the graphics card; the final file is always made on the processor.

## Shape

x runs along the first model's front, y to the back (north-east), z up, metres. Zero and the turn of -21 degrees are those of `first-outlines.json`.

The cameras of the photographs were solved together with the curves of the building, with the outline of OpenStreetMap as a check. `view.py` keeps the
cameras (`r08`, `e01`, `e03`, `r06`, `r07`, `r09`, `n00`, `e02`, `p13`, `p6`, `p5`, `p15`), so a render can lie next to its photograph; they stand on every
side of the building. The skin is two spline sheets that share a seam: W, the hall with the two arches in the west, and E, the rest with the peak, the wing
and the tongue. Seven fold lines are laid over them, four towards the square and three beside the tall front.

| Measured in the photographs | x, y, z | The skin passes |
| --- | --- | --- |
| Top of the peak | 47.2, 75.0, 71.9 | 18 cm away |
| Top of the great arch | -66.8, -51.9, 38.5 | 81 cm |
| Top of the small arch | -103.0, 0.0, 16.2 | 65 cm |
| Corner of the front over the wing | 89.7, -10.3, 25.4 | 1.1 m |

The photographs give 71.9 m above the square. The usual figure is 74 m; it probably counts from lower ground.

### Where it leaves the first model, and why

The first model has the right place, turn and height, but its plan and its waves are invented: a box of -96.87 to 96.75 by -71.04 to 64.64 m, closed
to a round heap. The photographs and OpenStreetMap show:

- The skin reaches from -106.4 to 96.8 in x and from -72.3 to 80.9 in y. The peak stands at the back edge, not over the middle.
- The west end is two open arches with a saddle between them, resting on one foot. The hall floats over a glass ground floor 5 m high.
- A court cuts deep into the south side. The tongue swings round it and ends near (-35, -73).
- The whole north-east is one upright glass front, from (88, 5) to (43, 78).

`check.py` holds the outer lines at six heights to 5 cm of the finished model, and the four measured spots to the photographs.

## Ground

- The square is flat at z = +.04 and goes on 3 m down as a wall. The skin meets it; there is no step to hang on.
- Put the map at z = 0 under and behind the building. South-west of the square the park falls by about 11 cm per metre.
- Two flights of the zigzag are built, from (-109, -71) to (-152, -95), 6.8 m down, with moving stairs and planted boxes; their walls go to -10 m. The rest of
  the way to the avenue is for the map.
- The grey wall from (-40, -105) to (14, -112) stands 1.8 m over the square. The ramp to the garage lies behind it and is not dug out.

## Colour

Average, linear, photograph `r08` (sun, from the square) against the render from the same spot:

| | Photo, red/green/blue | Render |
| --- | --- | --- |
| Skin in the sun | .74 .71 .71 | .78 .77 .81 |
| Skin in the shade | .52 .50 .51 | .46 .46 .49 |
| Paving in the sun | .78 .75 .82 | .84 .82 .85 |
| Great glass front | .05 .06 .06 | .08 .10 .12 |
| Grey wall | .27 .24 .24 | .27 .26 .27 |

The render has the bluer light of its sky picture. The white itself is .835 .805 .755 (`WHITE` in `skin.py`), with panels a little lighter and darker.

## What stands around it, within 60 m

For the map; none of it is in the model. Read from the photographs and OpenStreetMap.

- Square, south: white slabs, about 1.5 by 3 m, thin grey joints, clean and bright. No lamps and no trees on it.
- West and south-west: mown lawn on the slope, white stairs, low walls of grey board-marked concrete, planted boxes with clipped hedges and red, white and
  yellow flowers, long shallow water basins.
- North-west: lawn right up to the skin, a white path along it, then a two-lane road with kerbs.
- North-east, before the tall front: lawn, a low white ramp wall, white pavement at the crossing.
- East: lawn, a curved white path along the foot of the wing, groups of poplars and dark cypresses 20 to 40 m from the wall.
- South-east, along the avenue: a row of dark clipped cone bushes on a strip of grass, black lamp posts with several lanterns, white kerbs.
- Farther out: the letters "I love Baku", white with a red heart, on the lawn near (-278, -134), ground about 16 m lower; an office tower near (75, -211).
- Must not be there: grass or trees on the square, fences, parked cars near the skin, buildings within 60 m.

## Against the list in the brief

- The bars of the glass fronts are thin and dark, not white, and the panes are staggered: tall ones, low ones, no two columns alike.
- The skin does not run into the paving everywhere without a step. Along the tongue it ends in a low rounded lip, about 35 cm high.

## What still differs from the photographs

- The joints on the tongue run closer together than the real ones, and the real tip is a little lower and longer.
- Beside the entrance a thin white strip shows between the hall and the court glass; in reality the glass runs in behind the hall.
- The rim of the tall front swings a little where the front is low; the real one is one even curve.
- The three folds beside the tall front end more softly at the crest than the real ones.
- Behind the glass are painted rooms and a few lamps, no real floors. The lit view at night was not made.
- The lower half of the stairs, the basins and the letters are not built.
- Four of the photographs were taken in dim light or at night. They served for the shape only, not for the colour.
- It has not been looked at in Unreal yet.
