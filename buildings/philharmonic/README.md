# Philharmonic hall (Müslüm Maqomayev adına Azərbaycan Dövlət Filarmoniyası)

Laid from code. `hall.py` is the building, `land.py` the ground of the game, `textures.py` paints plaster and granite, `view.py` holds the eyes
for the test pictures, `yard.py` terrace, steps and what stands round the hall, `check.py` its numbers for the proof. Walls, cornices, balustrades, scale roofs and garlands come from `kit/painted.py`, the
letters on the front from `kit/letters.py`. Sources: `SOURCES.md`.

| | |
| --- | --- |
| Hall | 1,094,000 triangles, 7 materials, 7 pictures up to 2048 px, 58.8 MB (60 is the most) |
| Hull for cars (`PhilharmonicHit.glb`) | 1,328 triangles, closed, thinnest part 0.52 m |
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

## Round 2, 26 December 2026

- **Yellow** much weaker, gold only where the photographs show gold, windows darker. Numbers under "Colour".
- **Ground of the game** in `land.py` (`land`). It lies up to 3 m lower than on the photographs (`photo`). The lines in the plaster now run on down into it
  on every wall; before, the plaster below the photographed street was plain and all of it had the dirt of the splash on it. The model holds no filler wall.
- **Terrace behind** (`yard.py`): the arcade used to hang 1.7 m over the ground. It now stands on a paved terrace, 5.9 m below the entrance, 7 m deep, on yellow
  walls with white bands and blind white arches. Low yellow wall, white posts with bowls, green railings, posts with lanterns and green awnings follow the photographs of 2014 and 2016, where the same things stand a storey higher along the drive.
  The terrace itself and its steps (x -6.4 to 0.6) are our answer to the lower ground, no photograph shows them.
- **Towards the park** a photograph of 2011 and two others show what was a guess before: square windows, white bands, arched windows below, and on the back of the
  open-air stage a brown wooden bay under a round gable with two little towers.
- **Entrance**: red steps from the porch down into the yard, two more steps round the pavilion, stone kerb of the flower bed, white bust, five flag poles.
- `ground.py` writes `ground.json`: paving, bed, cobbles, drive with waves, trees. The bed's kerb in the model follows the ground of `land.py`.
- The outline grew: to y 50.2 at the back (first model 53.9), to y -43.2 in front (two steps of the pavilion).

`view.py`: views that begin with `g_` stand 1.3 m over the ground of the game; the views of the photographs want `high=photo` beside them.

## Ground

`land.land` is the ground in the game, measured on 26 December 2026: about level to y -40, then falling to the back, -3.7 m at y 0, -6.8 at y 30, on the right side 1 m less. Behind y 30 the
slope is carried on (a guess). Walls go down to -6.5 m along the hall, -8.6 to -9.8 m round the garden storey and -11 m under the terrace.

## Colour

Warm yellow and white lime paint, dull gold scales. Middle colours, 0 to 255, and how strong the colour is (saturation):

| | Photograph | Texture | Test picture | Round 1, same place |
| --- | --- | --- | --- | --- |
| Yellow wall in the sun | 218 188 135, 38 % (Sept 2017); 226 202 147, 34 % (tower, 2017) | 208 176 115, 45 % | 192 168 123, 35 % (wing, rear); 197 169 120, 39 % (street) | 204 168 100, 50 % |
| Yellow wall in the shade | 145 118 76, 47 % and 128 108 74, 42 % (March 2021) | the same | 140 124 94, 32 % | 147 123 76, 48 % |
| Scales of the big dome | 83 78 62, 25 % (2021, shade); 176 159 125, 28 % (entrance dome, 2017) | 151 137 104, 31 % | 154 140 113, 26 % | not measured |

The test pictures have a blue sky for the shade, which takes some yellow away; the game adds about 5 points of saturation (60 % in the texture was seen as 65 %).

Most photographs are boosted (2013 and 2016 from the corner: 63 to 84 %). The quiet ones are 2017 and 2021; the paint was chosen between them. The newest picture by
day of the entrance dome is of September 2017, of the big dome of March 2021 (2024 has only pictures inside and at night): both dull, only ribs and lanterns shine.
`Y`, `W`, `SCALE` and `OLD` at the top of `hall.py` are the paints; everything follows them.

## What stands around the hall, within 60 m

For the map, in `ground.json`; in the model are only kerb, bust, poles, terrace and steps. Read from the photographs.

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

- The street lies lower in the game than in Baku, so all walls are 1 to 3 m taller at the foot, and the long door in the wall to Niyazi street too.
- The wall to the park is seen only in pieces between trees; spacing and number of its lower windows are a guess.
- The lyre, the vines and the garlands follow the photographs in place and size, but are drawn freely; the bust has no likeness.
- Curtains and rooms behind the glass are the painted ones of the kit; the doors stand closed. The flag poles carry no flags.
- Posters, cameras and cables are left out. The metal lanterns on the stepped stumps are simplified.
