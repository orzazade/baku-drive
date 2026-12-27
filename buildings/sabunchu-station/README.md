# Sabunchu station of 1926 (the electric railway station)

Architect Nikolai Bayev, opened on 6 July 1926. Today the railway museum, shops and offices. Name in the game: `SabunchuStation`.

- The museum front is as in December 2023, the front to the street and the close details as in April 2021. No scaffolding.
- Right house: the photographs carry its name, the big gate carries "1926", and a marble plate by the door tells of the opening. The station of 1884 is
  `railway-station/`, 200 m on; the glass hall to the right is the 28 May station.

## Round 2, 26 Dec 2026

- **Stones lie flat.** Sawn blocks: joint 1.8 mm drawn in and .7 mm deep (it was 5 and 6), a hair darker than the stone (.78, was .62), blocks differ by colour, seven tones with grey and olive
  among them, as `Sabunçu vağzalının binası (11).jpg` shows from close by. The rough pale stone had a net of puffed-up cells: its picture is new, twelve low rows with torn lying cracks, pits and
  chisel marks, and its skin swells 9 mm instead of 30.
- **Less yellow**, table below. Tops above 14 m are browned less than before.
- **Ground floor beside the tower**: pale smooth facing, five lit shop windows with red granite under them, door with steps, boards; on the street side a stall. Air conditioners where the
  photographs of 2019 and 2022 have them. All names and pictures are invented (`shops.py`; the material `HeroLit` glows a little). `street.py` hangs them, and sets the round advertising column of 2023.
- **`ground.json`**, made by `ground.py`. The newest map and the photographs of 2022 and 2023 show no road on the south side any more: a walkers' square with four beds of clipped bushes. The kiosk
  and the granite walls of the way down (2019) are gone too, so they are not built.

Screen numbers (red, green, blue), red minus blue in brackets:

| | Photograph | Before | Now | Colour in the file, linear |
| --- | --- | --- | --- | --- |
| Sawn stone, sun | no photograph with true colours: 163, 145, 121 (42) in 2019 under thin cloud; ROUND2.md asks for 35 to 60 | 199, 176, 151 (48) | 190, 173, 153 (37) | .450 .341 .226 (was .512 .370 .235) |
| Sawn stone, grey light, 2023 | 178, 162, 144 (34) | 142, 132, 124 (18) | 135, 127, 120 (15) | the same |
| Rough stone, sun | 207, 207, 201 in 2022, a very cold picture | 216, 202, 185 (31) | 209, 196, 177 (32) | .552 .480 .365 (was .640 .560 .445) |
| Rough stone, grey light, 2023 | 189, 175, 159 (30) | 157, 150, 145 (12) | 153, 147, 140 (13) | the same |

The test sky is bluer and darker in grey light than the day of 2023; the step from sawn to rough stone is the one of the photograph.

## Read this first: the outline in the list is only a third of the house

| | In `first-outlines.json` | Measured |
| --- | --- | --- |
| Which part | OSM way 195589273: the museum, right part of the south side | the museum and OSM way 405712555, the rest of the house |
| Size | 47 x 14 m | 75.6 m along the square, 48 m along the street |
| Height | another station's | gate 20.6 m, street gate 21.3 m, clock tower 34.8 m |

- Place and turn **stay as they are**: `at` 468.6, 1089.9, -14.3 and `turn` -18. So the zero point lies in the museum, not in the middle of the house.
- x runs to the right along the square, y to the back, z up. The front with the big gate looks to -y, the street front to -x. The clock tower stands at the
  corner of both, x -52.15 to -45.95, y -7.2 to -1.0. z = 0 is the pavement at its foot.
- Way 405712555 also covers two-storey yellow houses round the yard (north side y 34 to 41 up to x 40, east side x 32 to 40). They are **not** in this
  model. The map takes both ways out and puts plain houses there: x -41 to 40.5, y 34.3 to 41, and x 32 to 40.5, y 16 to 34, about 8 m high.

## Building

    nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/SabunchuStation.glb
    nice blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py -- <SabunchuStation.glb> hit=<SabunchuStationHit.glb>

`stones.py`: the two stones, windows, rails, mouldings. `carving.py`: the carved work. `station.py`: the house and the hull. `view.py`: pictures.
`textures.py`: the picture of the rough stone. `shops.py`: windows, boards and posters. `street.py`: what hangs on the walls and stands before them. `ground.py`: the map round it. 1,440,882 triangles, 8 materials, 13 pictures, 56.6 MB; hull 288 triangles. Full build on a Linux laptop: 53 s, 1.7 GB (shade on the processor, so
that every build gives the same file; `quick gpu=OPTIX` is for trials only).

## Sizes

Five photographs (2013, 2016 twice, 2019, 2023) had their cameras solved together, tied to the ends of the outlines on the map. The corners fit to about
2 pixels of 1920. All sizes in metres.

| What | |
| --- | --- |
| Clock tower | 6.2 square, balcony at 19, clocks at 26.6, dome from 31.7 |
| Gate on the square | middle at x -8.5, 13.4 wide, top 20.55; arch 6.7 wide, tip at 13.8 |
| Domed towers on the square | middles at x -28.7 and 11.7, 4.2 wide, domes to 21, tips to 22 |
| Gate to the street | middle at y 20.6, 10.9 wide, 1.5 before the wall, top 21.3; arch 5.7 wide, tip at 16.8 |
| Small domed towers on the street | middles at y 6.7 and 34.2, 3.1 wide |
| Parapets | 15.85 on the square, 16.1 on the street |
| Doors | 4.4 above the pavement, up two pairs of stairs |

North end: the map has it at y 40.6, the photographs at 41.3 to 41.7. Built at 41.3.

## Colours, measured in round 1

The model's numbers here are those before round 2.

Middle values of the same spots on the photograph of 16 April 2019 (thin cloud) and on a picture of the model from the same eye, linear, sky and sun of the
test scene. What counts is the tint (green and blue against red), as the light differs.

| | Photograph: red, g/r, b/r | Model: red, g/r, b/r |
| --- | --- | --- |
| Golden stone, wing | .376, .80, .56 | .429, .79, .58 |
| Golden stone, gate | .392, .72, .46 | .451, .74, .50 |
| Rough white stone, low | .445, .90, .70 | .591, .90, .78 |
| Rough white stone, tower | .423, .98, .87 | .497, .91, .80 |

The domes and all stone above 14 m are browner than the rest, as on the photograph. Its tops are more orange still (g/r .49); that photograph is a strongly
coloured one, the one of 2023 has .77 there, so the model stays between them. In shade the test sky makes the model bluer than the grey day of 2023.

## Around it, up to 60 m

All in the axes of the model. `ground.json` counts; this list is from the photographs of 2016 and 2019. Places of small things are read from one photograph: about 1 m off is possible.

- **Ground.** It climbs to the north, about 2.7 cm on every metre: -0.4 before the big stairs, 0 at the clock tower, +0.6 at the street gate, +0.9 at the
  north end, about -0.9 at the road south of the square (y -37). The walls go down to -3, so any ground between fits.
- **Square** (x -60 to beyond 45, y -7 to about -37): grey stone setts with lighter stripes, no lawn at the wall. A step of one kerb runs along y -24.
  Before the museum a strip of grey pavers up to the wall.
- **Roads.** Asphalt with dashed white lines along the south side (y -37 and beyond) and along the west side (kerb at x -61 to -65). The corner at the clock
  tower is rounded, with a zebra crossing from about (-66, 3) to (-66, -10) and a traffic light at (-63.6, 0). The square lies one kerb above the road.
- **Way down to the underpass** (2019, gone in 2022): walls of dark granite, 1 m high, from (-52.5, -18) by (-48.5, -26) to (-39, -28), black fence. Black kiosk with a dome at about (-29, -19).
- **Lamps**: black posts with gold, two arms with round globes, at (-56.6, -25.7) and (-58.4, 4.7), more along both roads.
- **Round advertising columns**: (-22.4, -13) and one more on the square. Statue of Cəfər Cabbarlı on a red granite base about 45 to 50 m south of the gate.
- **Trees**: a row before the street front near x -58, at about y 8, 14 and 25, 6 to 8 m high; a plane tree at the right end of the museum, about (26, -10).
- **Must not be there**: cars or parking on the square, a lawn, anything on the stairs: the flights to the street run from y 6 to 35, x -56.7 to -53.5.
- **To the right** (x over 25): the low glass hall of the 28 May station, brown stone and a white roof.

## Left out or guessed

- Left out: wires, lamps on the wall, writing on the glass.
- **Seen on no photograph:** the walls to the yard (plain stone with rows of windows), the low hall behind the museum (its outline from the map, 6.2 m high) and
  most of the roofs (sheet metal, grey-green, light grey over the museum, as on two pictures from afar).
- The north half of the street front and its stairs are the mirror of the south half. Trees hide it on every photograph; a picture of 1930 agrees.
- The carved bands follow the drawing of the real ones (rings with palm fans, winding stems with flowers), not every leaf. The lion heads are simpler.
- The rooms behind the panes are painted. The museum has brown film behind its glass, so there one sees no room.
- The clocks say 9:18. On the photographs each says something else.
