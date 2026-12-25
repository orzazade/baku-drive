# Philharmonic hall (Müslüm Maqomayev adına Azərbaycan Dövlət Filarmoniyası)

Laid from code. `hall.py` is the building, `land.py` the fall of the streets round it, `textures.py` paints plaster and granite, `view.py` holds the eyes
for the test pictures, `check.py` its numbers for the proof. Walls, cornices, balustrades, scale roofs and garlands come from `kit/painted.py`, the
letters on the front from `kit/letters.py`. Sources: `SOURCES.md`.

| | |
| --- | --- |
| Hall | 1,086,000 triangles, 7 materials, 7 pictures up to 2048 px, 57.6 MB |
| Hull for cars (`PhilharmonicHit.glb`) | 1,180 triangles, closed, thinnest part 0.52 m |
| Build on a Linux laptop | about 95 s on the processor; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/ph/Philharmonic.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/ph/Philharmonic.glb hit=/tmp/ph/PhilharmonicHit.glb
nice blender -b --factory-startup -P view.py -- /tmp/ph/Philharmonic.glb /tmp/pictures corner front entrance rear rear2 garden street door wall above above2 sky=<some .hdr>
```

The first command writes the hall and the hull side by side. The second stops with 1 if anything is wrong. `gpu=OPTIX`, `quick` and `keep=1` are for trials.

## How the sizes were found

x runs to the right along the front, y to the back, z up, metres; the middle and the turn are those of the first model. z = 0 is the paving at the entrance.
The cameras of seven photographs were solved together with the main sizes; `view.py` keeps them (`corner`, `corner2`, `front`, `garden`, `rear`, `rear2`,
`park`; `entrance` by eye), so a render can lie next to its photograph. Heights in `hall.py` count from .35 m below the paving (`LIFT`).

| | |
| --- | --- |
| Hall | oval, middle at x 2.1; ground floor wall 13.8 x 10.5 m (half axes) round y -15.3; ledge at 6.85 m, upper cornice at 12.7 m |
| Towers | 4.46 m wide, middles 14.57 m to each side at y -12.6; top of the golden cones 35.1 m |
| Dome | foot 13.6 m, lantern to 22.4 m |
| Wings | street side x = 31.9 at y -11.5, leaning in 3 cm for each metre; top 15 m |
| Entrance pavilion | eight sides, middle (-22.5, -37.3), 7.6 m wide on a granite platform 11.2 m wide |
| Summer garden | floor at 0.8 m, raised part before the hall at 2.6 m, front wall to the lower street at y 43 and 43.95 |

### Where it leaves the first model, and why

- The first model was 26.5 m high. The solved cameras put the tips of the towers at 35.1 m.
- The first model carried on to y 53.9 with a row of posts. The photographs show the garden storey ending with its arcade at y 43 to 44, then a drive.
- The front of the round apse lies at y -28.6 (first model -27.6): it is a part of a ten-sided figure, and the solved front photograph puts it there.
- The left side reaches x -32.2 (first model -31.9): ledge of the entrance house, 5 m above the paving.
- The pavilion is smaller than its outline on the map: the outline is the granite platform. People at its doors in the photograph give the scale.

## Ground

`land.py` gives the paving the walls were fitted to: level at the entrance, then falling to the back: -0.9 m at y -12, -2.1 at y 18, -4.6 at y 38,
-5.0 at y 43, -6.1 at y 60. Before y -11 it falls only towards Niyazi street (x 8 to 30). Walls go down to -6.5 m along the hall and -8.6 m round
the garden storey, steps to -3 m, so the streets may lie up to about 3 m lower. The fall on the park side (x < -32) is a guess; the photographs show no foot there.

## Colour

Warm yellow and white lime paint. Yellow walls, linear, red against green and blue against green:

| Photograph | Photo | Render |
| --- | --- | --- |
| 042, rear, thin cloud, long street wall | 1.76 / 0.27 | 1.53 / 0.35 |
| 042, same, wing | 1.69 / 0.31 | 1.54 / 0.33 |
| 016, corner in full sun, tower wall | 1.61 / 0.08 | 1.67 / 0.28 |
| 041, front in sun, tower wall | 1.57 / 0.18 | 1.66 / 0.29 |

016 and 041 are strongly boosted: their blue is nearly gone. `Y` and `W` at the top of `hall.py` are the two paints; all walls follow them.

## What stands around the hall, within 60 m

For the map; none of it is in the model. Read from the photographs.

- Entrance yard: grey stone slabs, level, about #8C8A8D in the shade. Between the pavilion and the round front a lawn with low clipped hedges, a few round bushes
  about 2 m high and a white bust on a pillar; five or six flag poles before the apse.
- Before the oval front, along the street: a strip of lawn with horse chestnuts, 6 to 9 m high, thick round crowns; the right half of the oval stands free.
- Niyazi street (right side): asphalt at the front corner, dark stone cobbles further down, a pavement of beige-grey slabs 3 to 4 m wide right at the wall.
  Black iron lamps with two bent arms and white globes, about 8 m high, at the kerb: one at the front corner, more down the street (their distance was not measured).
- Rear: before the arcade a bed with low yellow walls, white posts with bowls, green iron railings, two fan palms, a tall cypress and round bushes. Next to it
  a gate with yellow and white piers, black lanterns and green iron leaves; behind it a drive with black and white paving in a wave pattern, cars parked on it.
- Left side: the park of the governor's garden, tall old trees close to the wall, paths of pale slabs.
- Must not be there: trees nearer than 2 m to the street wall of the right wing.

## What still differs

- The wall to the park and the back of the open-air stage are guessed: only a photograph of about 1912 shows them, and parts of the house were rebuilt since.
- The lyre, the vines and the garlands follow the photographs in place and size, but are drawn freely.
- Curtains and rooms behind the glass are the painted ones of the kit; the doors stand closed.
- Awnings, posters, cameras and cables are left out. The metal lanterns on the stepped stumps are simplified.
