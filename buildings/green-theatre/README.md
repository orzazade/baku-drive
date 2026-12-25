# Green Theatre (Yaşıl Teatr)

Open-air theatre on the slope of the upland park, built in the mid-1960s, rebuilt 2005 to 2007. The model shows it after the rebuilding, as photographed between
2007 and the Bi-2 concert of the 2010s, without loudspeakers, hired lamps, smoke and banners. No newer free photograph was found.

Laid from code. `shape.py` holds the plan, `hall.py` the parts, `textures.py` makes the boards, `view.py` holds the eyes for the test pictures, `check.py` the
numbers for the proof. The plain closed bodies come from `kit/bodies.py`. Sources: `SOURCES.md`.

| | |
| --- | --- |
| House | 163,660 triangles, 7 materials, 12 pictures up to 1024 px (nine from other folders), 16.2 MB |
| Hull for cars (`GreenTheatreHit.glb`) | 1,980 triangles, closed, thinnest part 0.55 m; walls, stage, tower, rows in steps, gallery |
| Build on a Linux laptop | About 8 s on the processor; two builds gave the same file |

```
nice blender -b --factory-startup -P textures.py
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/gt/GreenTheatre.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/gt/GreenTheatre.glb hit=/tmp/gt/GreenTheatreHit.glb
nice blender -b --factory-startup -P view.py -- /tmp/gt/GreenTheatre.glb /tmp/pictures concert stage terrace rows gallery arches tower seat street side above above2 sky=<some .hdr>
```

`gpu=OPTIX` and `quick` are for trials.

## How the sizes were found

The middle and the turn are those of the first model: x runs north, y west, up the hill, z up, metres. The stage lies towards the sea (-y), the gallery uphill (+y).
z = 0 is the paving between the stage and the first row.

The cameras of four photographs were solved together: two of 2004, by daylight, which show the whole plan, and two of the concert (mean error 2 to 3 pixels). The two
concert cameras were free and landed within half a metre of each other. Men on the stage (1.76 m) and the wall behind the stage on the street map gave the scale.

| | |
| --- | --- |
| Stage | floor .75 m; front edge a circle of 13 m; wood back to the arches |
| Arches | wall at y -35; middle arch 2.0 m wide, 7.5 m high; three smaller ones on each side; top in steps from 8.7 to 5.9 m |
| Tower | x 9.64 to 16.10, y -13.70 to -6.80, 10.25 m high |
| Lamp bridge | five frames from y -6.3 to -15.6, from x 16.7 to -12.6, chords at 10.35 and 12.5 m |
| Rows | circles round (1.5, -7); first row 17.2 m from it; 14 rows, a cross aisle, 5 rows; .85 m deep, .306 m high each |
| Gallery | along the curve of the street map; landing 5.81, floors 8.76 and 11.86 m |

### Where it leaves the first model, and why

- The first model was a box of 27 m. Nothing in the photographs is higher than 15 m.
- Outer lines: all heights x -34.82 to 32.76, y -39.30 to 33.09 (yard behind the arches, small roofs over the street doors); first model x -33.84 to 33.44, y -33.77 to 33.0. Tower, arches and landing at 5.5 to 6.5 m: x -34.82 to 32.76, y -35.97 to 31.86

### The street map

The theatre replaces OpenStreetMap way 280424602. Gallery and side walls follow its line; only the yard behind the arches (y -35.9 to -39.3) lies outside it.

## What was decided

- **Guesses:** the back of the gallery to the street, its doors and windows, the yard behind the arches, the number of rows (the photographs show a full house) and the lawns at the sides.
- The model has 1,317 seats. Books speak of 2,500; the rest sat on the gallery.
- The letters on the glass rails and the emblem on the lawn are left out.
- Colours were compared as numbers in linear light. Stone by daylight .58 .55 .50, gallery .55 .58 .59 in the sun, sunshade .05 .19 .16, glass rails .30 .41 .40.

## What still differs from the photographs

- The ribs of the arch wall are regular; the real ones change in width.
- The hoists, cables and small lamps in the bridge are left out.
- The gallery's seats and the people's boxes inside it are not modelled; one looks at a back wall with doors.
- The real side lawns have paths, small terraces and rails that no photograph shows whole.

## The proof

`check.py` ends with 0 on the finished build. The outer lines it asks for are the ones measured on this model and set down here; they guard against later slips, the first model has others (above).
A copy built on purpose without the rows and the tower (`build.py -- land stage bridge gallery`) fails.

## What the map needs within 60 m

- **Ground level: the theatre lies in a slope.** 0 before the stage, 5.5 m at the top of the side lawns, about 6 to 9 m on the street behind the gallery (y 40 and more). All feet go down to -3 m, so the
  land may lie lower or higher at every edge. If the land stays flat, the seat bank stands on it like a wall 6 m high.
- Land must be cut away inside the outline of the way, or it fills the bowl.
- Free room: nothing on the paving before the stage; the view from the rows over the arches to the sea.
- Behind the gallery: BMT-nin 50 illiyi küçəsi (y 40 to 60) and blocks of 9 and 12 storeys (x -9 to 21, y 58 to 80 and others).
- On both sides and behind the arches: dense park, dark pines and cypresses 8 to 14 m high, close to the walls. Footpaths with globe lamps.
- Towards the sea: Sona Vəlixan küçəsi winds down the slope; Ulduz palace at x -32 to 23, y -119 to -75.
- Must not be there: roofs or trees inside the bowl.
