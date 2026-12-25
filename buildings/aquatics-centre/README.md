# Baku Aquatics Centre

The swimming hall by the sea in Bayil (Su İdmanı Sarayı, Pujol Arquitectura, opened April 2015). It is built as it stood in **2015**: the newest free photographs of the
outside are from early 2015 to August 2015. Changes since then are unknown.

| | |
| --- | --- |
| Files | `AquaticsCentre.glb` (15.5 MB), `AquaticsCentreHit.glb` (what cars bump into, 2,896 triangles) |
| Triangles, materials, pictures | 190,702, 10, 19 |
| Build | about 8 s with 5 threads |
| Size | terrace 192.8 by 118.6 m, with the stairs 142.8 m deep, 33.8 m high |
| Zero | the paving round the hall |
| Place | **x -628.9, y -3898.8** in metres of the map, the same as before; **40.334889 N, 49.835095 E**, the middle of the hall |
| Turn | **-74.8** (the first model has -83.0). The front looks at the sea, to the east-south-east |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=AquaticsCentre.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P check.py -- AquaticsCentre.glb hit=AquaticsCentreHit.glb
blender -b --factory-startup -P view.py -- AquaticsCentre.glb <folder> street near end above p_day sky=<some .hdr> samples=40 scale=.5
```

`shape.py` holds the sizes, `skin.py` roof, skylight, glass and entrance boxes, `base.py` terrace, ground floor, stairs, rails, letters and the hull, `textures.py` makes the
pictures. Sources and licences: `SOURCES.md`.

## What was wrong with the first model

- **Turn.** The outline in OpenStreetMap (way 355136732) is an ellipse of 192.7 by 118.5 m, true to half a metre. Its long axis points 15.2 degrees east of north; the first
  model stands 8 degrees off.
- **Place** is right: `at` is within half a metre of the middle of the ellipse.
- **Outline.** What the map shows is the edge of the **terrace**, not of the roof. The stairs stand 12 m outside it and are missing on the map.
- **Height.** 36.0 m; two photographs give 33 to 34.5 m. Built: 33.8 m.

So the new model does not fit the lines in `first-outlines.json`. The checks hold it to its own.

## Shape

The cameras of two photographs of the sea side (by day from the north-east, at dusk from the front) were solved together with the ellipse of the map. What is left over is
about 2 to 5 points of 1280 and 2000, which is 0.3 to 0.6 m on the hall. A sign before the hall shows the plan, true to scale: it gives the glass oval, the skylight and the stairs.

| | |
| --- | --- |
| Terrace | ellipse 192.8 by 118.6 m, floor 4.95 m above the paving, on round columns every 15 m, some in pairs |
| Ground floor | clay-coloured slabs in straight rows, 8 to 10 m behind the edge of the terrace, with dark glazed parts |
| Glass | ellipse 172.6 by 93.4 m, panes 1.30 m wide, joints stepped from pane to pane, lines drawn through at the storeys (3.9 m) |
| Roof edge | ellipse 188 by 108 m; 25.6 m high in the middle of the sides, 6.2 m at the four tips |
| Skylight | 24 m wide, sunk 1.4 m between the two halves of the roof, solar cells in the glass |
| Metal | sheets across the hall, a rib every 0.6 m |
| Stairs | the same on both sides: two short flights to the north-east, one flight and a ramp of 65 m to the south-west, the way in (11 m wide, 3.55 m high) under the landing |

## Decided here

- Entrance letters **A** (hill side) and **B** (sea side) are kept; they are no names. The lamps behind the glass (pictures at night) are not built: by day the glass is a dark mirror.
- Which parts of the ground floor are glass is read from the photographs for the sea side north-east of the stairs. The rest repeats it and is a guess, and so are the grey doors.
- The hill side follows one night picture and the plan on the sign, which show the same stairs mirrored.
- The rails are closed panes in the mean colour one sees through them, as in the other buildings.
- The flag poles, the info boards and the lamps belong to the map.

## What still differs from the photographs

- The roof edge passes up to 0.6 m from the photograph near the north-east quarter; the real edge is no exact ellipse.
- The glass reflects as flat panes with small tilts; in the photograph some panes bend the picture much more.
- The steps of the long ramp are built as an even slope.

## For the map

In metres of the model, x along the hall to the north-east, y to the back (hill side).

- **Replaces** way 355136732. Nothing else stands there.
- **Room.** Keep x -97 to 97, y -72 to 72 free. A car fits under the edge of the terrace between the columns (4.0 m high) and through the way in under the stairs.
- **Height**, all points on the paving. The photograph at dusk shows the front level within 0.3 m from x -40 to 60. *Measured*: (-20, -70) 0.0, (2, -71) 0.0, (22, -70) 0.0, (60, -46) 0.0.
  *Guessed*, as level: (96, 0) 0.0, (0, 71) 0.0, (-60, 46) 0.0, (-96, 0) 0.0. The parts go 3 m into the ground.
- **Paving** all round, 15 to 40 m wide: sand-coloured resin-bound gravel, linear colour about (.36, .28, .175), with bands of pale grey concrete 1.2 m wide and round iron lids.
- **Lawn** with rows of white petunias directly before the columns at the ends and on the sea side north-east of the stairs, about y -62 to -75; beyond it paving again.
- **Before it** (sea side): paved square, low curbs, bollard lamps 0.8 m high; parking (ways 669534917 at x 45 to 91, y -45 to -103 and 669534882 at x -47 to -169, y -22 to -107); the road
  (way 358729444) at y -116.
- **Behind** (hill side): a paved square with a row of about ten white flag poles, 12 m high, before the stairs near x -20 to -60, y 85; parking (669534998 and 669534879); the road (588778576) at y 95.
- **Trees** seen in the photographs: young ones, 3 to 6 m high, tied to stakes: umbrella pines, slim cypresses and leafless saplings, in loose rows on the sea side at y -85 to -110. No tree touches the hall.
- **Lamps**: dark poles 6 m high with one flat arm, sometimes two; near the hall thin poles with a glowing tube, 4.5 m high, every 10 m before the ground floor.
- Must not be there: the steel frame of 2015 at the stairs, the fence of mesh, banners.

## Checks

`check.py` ends with 0 on the finished file: no open edge, no look at the back of a face, no doubled plane, 16 spots measured in the photographs and on the map within 1 to 56 cm.
Two builds gave the same two files, byte for byte.

A wrong model has to fail. With the skylight 2 m too narrow on each side and the plated edge of the roof left out, the same check ended with 1:

```
FAIL footprint, the edge of the roof: moved 13.2 cm (at most 5)
FAIL 19129 open edges, 48970.2 m, of 47,160 looked at
FAIL 6895 of 171,705 looks at the house end on the back of a stone
FAIL 14 of 120,000 spots lie on two faces in one plane
FAIL far edge of the slot at x 63: the model passes 72 cm from the measured spot (at most 60)
FAILED: 5 checks in 8 s
```
