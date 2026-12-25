# Cathedral of the Holy Myrrhbearers

The Orthodox cathedral in Baku (Müqəddəs Mürdaşıyan Zənənlər Kafedralı), built in 1908 and 1909 by F. A. Verzhbitsky as an army church, given back to the parish in 1991 and
repaired by 2003. It is built as it stood in **2023**, the year of the newest free photographs of the outside. The free photographs of 2025 show only the inside.

| | |
| --- | --- |
| Files | `MyrrhbearersCathedral.glb` (28.2 MB), `MyrrhbearersCathedralHit.glb` (what cars bump into, 880 triangles) |
| Triangles, materials, pictures | 487,722, 6, 8 |
| Build | about 60 s with 5 threads |
| Size | 24.2 m wide with the side stairs, 48.8 m long, 32.5 m high to the tip of the cross on the tower, 29.0 m on the dome |
| Zero | the paving round the church, in the middle of the main hall |
| Place | **x -1824.3, y 2189.3** in metres of the map; **40.38971575 N, 49.82102035 E**, the middle of OpenStreetMap way 377851489 |
| Turn | **84.6** (the first guess was 84.5: right). The front looks to the west, at Eldar Ağayev street |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=MyrrhbearersCathedral.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P check.py -- MyrrhbearersCathedral.glb hit=MyrrhbearersCathedralHit.glb
blender -b --factory-startup -P view.py -- MyrrhbearersCathedral.glb <folder> street corner side back above p_front p_right sky=<some .hdr> samples=40 scale=.5
```

`shape.py` holds the sizes, `parts.py` windows, gables, corbels, onions and crosses, `hall.py` the main hall with porches and stairs, `towers.py` bell tower, dome, sacristies and
apse, `hull.py` the hull. The pictures of stone, step and window come from `government-house/textures`. Sources and licences: `SOURCES.md`.

## The map shows only half of it

Way 377851489 is a rectangle of 31.5 by 17.6 m. That is the **main hall** alone, and for the hall it is right to 10 cm: the photographs give 31.4 by 17.6 m.
The part under the dome, the two sacristies, the apse and all stairs are missing. Behind the hall the fence on the map (way 377851458) makes a bay as far as 26.1 m from the middle:
that is where the apse stands (it ends at 25.5 m).

So the box of the model is much longer than the rectangle on the map, and its zero is **not** the middle of the box:

| Lines, in the terms of `first-outlines.json` | x | y |
| --- | --- | --- |
| all heights | -12.07 to 12.08 | -23.00 to 25.77 |
| the walls (5 to 6 m) | -10.34 to 10.34 | -17.20 to 25.62 |
| the main cornice (10.2 to 10.5 m) | -9.73 to 9.73 | -16.59 to 22.56 |
| the bell tower (17.5 to 18.5 m) | -3.95 to 3.95 | -15.82 to 22.55 |
| the dome (21 to 24 m) | -4.38 to 4.38 | -16.07 to 22.97 |

## Shape

The cameras of five photographs (2003, 2016, 2018 and two of 2023) were solved together with the sizes below; the 31.5 m of the map give the scale. What is left over is 2 to 6
points of pictures 1900 to 2900 points high, about 3 to 10 cm on the front. The turn follows from the map and agrees with the houses behind the church in the photographs.

| | |
| --- | --- |
| Main hall | 31.4 by 17.6 m; rock-faced plinth 1.55 m, ledges at 4.5 and 8.5 m, cornice 9.9 to 10.45 m, ridge 14.0 m |
| Raised roof | over the first 6.4 m, on a gilt upright strip |
| Bell tower | over the front bay: square of 6.4 m to 14.5 m, eight-sided floor for the bells to 21.8 m, tent with gilt scales, small onion, cross to 32.5 m |
| Dome | behind the hall, axis 34.3 m from the front wall: two squares, eight-sided drum 7.1 m across, flat onion 8.6 m across, cross to 29.0 m |
| Sides | five windows, two small keel-shaped gables, one large gable over the side porch with its two flights of stairs |
| Front | porch with a steep gable, eight steps on three sides, a mosaic over the door |

## Decided here

- **Seen in one photograph only** (2003, from the south-east): the right side stairs with stone balusters, the sacristy with its blind door, the dome part from the side. Since then
  these may have changed. The left side of the hall is in the photographs of 2023, its stairs with iron rails too.
- **Guessed**: the back. The apse is hidden behind trees in every photograph; its place and depth follow the bay in the fence, its three windows are those of the sacristy again.
  The left sacristy repeats the right one.
- The plinth was painted white for some years. In 2023 it is bare stone again, and so it is here.
- The inside is not built. Doors are closed, bells hang in the tower.
- The pictures of saints are drawn as coloured fields without faces: over the door one sees gold, blue and red, as from the street. The two tablets beside the door have no letters.
- Candles, posters, flower pots and the notice cases are left out.

## Against the photographs

Colours were compared as means of patches in linear light, sun and shade apart:

| | photograph | model |
| --- | --- | --- |
| pier of the front in the sun (2023) | .66, .57, .42 | .52, .45, .36 |
| front wall in the shade (2018) | .239, .167, .086 | .156, .145, .130 |
| window panes in the shade (2018) | .045, .034, .020 | .026, .028, .035 |
| granite steps (2018) | .100, .079, .059 | .064, .061, .064 |

The photograph of 2023 is exposed brighter than the test picture; the shares of red, green and blue differ by at most 2 points of a hundred. The one of 2018 has a warm white balance; the test picture has a blue sky,
so its shade is greyer. What was matched there is the relation: the panes have a fifth of the brightness of the wall in both, the steps 0.42 (photograph 0.47).

What still differs: the frieze panels are plainer than in reality; the gilt scales are larger and fewer; the crosses of the real church hold small rays; the large gable at the side
has a painted icon which is only a dark field here.

## For the map

In metres of the model, x to the right of the front (south), y to the back (east).

- **Replaces** way 377851489.
- **Room.** Keep x -12.1 to 12.1, y -23.1 to 25.8 free. The nearest things on the map: the fence (way 377851458) at x -12.5 to 12.3, y 26.1; the one-storey house (377852035) at x -20 to -28,
  y 2.5 to 20; the two-storey house (377851482) at x -18 to -35, y -27 to -2; the long house to the south (377851501) from x 21, y -13 to -31.
- **Height**, all on the paving. *Measured* in the photographs of the front and the left: (0, -25) 0.0, (-6, -20) 0.0, (6, -20) 0.0, (12.5, -14) 0.0, (-13, -8) 0.0.
  *Guessed*, as level: (13, 5) 0.0, (-13, 12) 0.0, (0, 27) 0.0. The street in front lies higher or lower by an amount no photograph shows. The parts go 3 m into the ground.
- **Paving**: grey concrete blocks (linear about .16, .15, .14) in the whole yard before the church and along both sides; an asphalt path (way 377851462) at x -13, y -40 to 4.
- **Lawn**: none seen next to the walls. East of the fence bay lies the park (377851456, x 19 to 110, y -11 to 20).
- **Trees** seen in the photographs: full green leaf trees 6 to 9 m high behind the wall at the front right corner, about (17, -14) and (18, -8); trees at the left rear, about (-14, 24)
  (2003), which hide the apse. Their exact spots are guessed within 3 m.
- **Beside it**: a yellow plastered wall 2.2 m high with stone balls on its posts, to the right of the front from about (12, -18) towards the south; benches along the front, big flower pots at the porch.
- Shops, lamps and cars: none seen in the yard.

## Checks

`check.py` ends with 0 on the finished file: no open edge, no look at the back of a face, no doubled plane, 22 spots measured in the photographs within 60 cm.
Two builds gave the same two files, byte for byte.

A wrong model has to fail. In a copy the bell tower stands 1 m too far back and the back edge of the gable sheets is left out; the copy is built and checked the same way (exit 1):

```
FAIL footprint, the bell tower: moved 100.0 cm (at most 5)
FAIL footprint, the dome: moved 99.8 cm (at most 5)
FAIL 12 open edges, 1.9 m, of 97,324 looked at
FAIL tower, corner of the cornice: the model passes 90 cm from the measured spot (at most 30)
FAIL belfry, tip of the front gable: the model passes 93 cm from the measured spot (at most 50)
FAIL ball under the cross of the tower: the model passes 83 cm from the measured spot (at most 30)
FAIL tip of the cross of the tower: the model passes 94 cm from the measured spot (at most 30)
FAIL arm of the cross of the tower: the model passes 97 cm from the measured spot (at most 40)
FAILED: 8 checks in 16 s
```
