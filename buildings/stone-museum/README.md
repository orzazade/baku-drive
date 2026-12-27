# Museum of Stone (Daş Salnamə)

The old power station of Bayil, two halls of rough yellow limestone side by side, a museum since June 2015. A turbine of the station stands on a block of stone before it and belongs to the model. The front is as in the newest photograph,
**April 2019**; the sides towards the sea and the south-west as in pictures of **2014 and 2015**, nothing newer was found. Made from code: `shape.py` holds the numbers, `hall.py` builds the halls, `machine.py` the turbine and the fenced yard, `garden.py` what is built in the garden (round 2), `ground.py` writes `ground.json`,
`textures.py` the pictures, `view.py` the eyes for the test pictures, `check.py` the proof, `lines.json` the outer lines it holds. Shared code is in `../kit`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB |
| --- | --- | --- | --- |
| `StoneMuseum.glb` | 143,929 | 10 | 12.9 |
| `StoneMuseumHit.glb` | 544 | 1 | 0.05 |

```
nice blender -b --factory-startup -P textures.py
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/baku/StoneMuseum.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/baku/StoneMuseum.glb hit=/tmp/baku/StoneMuseumHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/baku/StoneMuseum.glb /tmp/pictures p19 p15 sea west door above sky=<some .hdr>
```

## Round 2, 26 Dec 2026: the garden

Only the ground is new; halls and turbine are those of round 1 (`check.py`: walls from 10 to 12 m, capitals, gables and turbine moved 0.0 cm).

- **`ground.json`**: 22 areas, 57 trees. Pale slabs, the terrace of brown boards before the door, the board walk on the north-east side, ten lawns, the delivery road, olives, umbrella pines, oleanders, clipped bushes
  of the second bed. Outlines of lawns, paths and road and most trees are OpenStreetMap's (ODbL); boards, the second bed and what grows in the beds are read off the photograph of 2019 with its solved camera.
- **In the model** (`garden.py`, outlines in `garden_beds.py`): stone kerbs round the three beds nearest to the house and along the board walk, bushes clipped round in two of them, two benches of brown
  boards, three lamps with a cone for a head, a clipped hedge on the sea side. They are in the hull.
- **The ground falls** from the walls to about .55 m below zero at y -58: only so do the beds of the photograph lie where the street map has them. Kerbs go 3 m down, benches .8 m, bushes half a
  metre, so they hold on ground that follows the street.

| Screen numbers, red green blue | Photograph 2019, cloud | In `ground.json` or model | Test picture, same eye |
| --- | --- | --- | --- |
| Pale slabs | 220, 222, 217 | 186, 184, 177 | 215, 225, 252 (blue test sky) |
| Boards before the door | 181, 161, 132 | 156, 136, 114 | |
| Board walk, older | 194, 183, 164 | 162, 148, 132 | |
| Smooth stone of the foot, not changed | 176, 164, 137 | | 174, 158, 141 |

## The right house?

- **OpenStreetMap**: way 1082401221 carries the Wikipedia article and the picture folder of the Stone Chronicle Museum.
- **Photographs**: the one of 2019 shows the museum's name at the door, the one of 2015 comes from the opening. Both show two halls, the right one 11 m further forward: exactly the L of the way (46.2 by 32.5 m, step of 11.0 m). The camera places worked out
  from them fit that outline within 1 %.

## Place

| Name | lat | lon | Height | Turn |
| --- | --- | --- | --- | --- |
| `StoneMuseum` | 40.34014598 | 49.84125124 | -17.3 | 148.45 |

Zero is the middle of the way's outline, as in the first guess. The turn was 149 there; the long side of the way lies at 148.45. The front with the door looks north-west, away from the sea. x runs to the south-west, y to the sea. The height is the
first guess for the paving at the door and was not checked.

## How the sizes were found

The two photographs of the front were solved together: two cameras and about 45 sizes from 61 points, which then fit within 1.4 pixels on average (pictures of 3840 and 1920 pixels). The scale comes from the street map. The sea side and the south-west side were
measured by stretching the architects' pictures onto the known corners; those numbers are good to about 0.3 m, the front to about 0.1 m.

| Size, metres | Photographs | Model |
| --- | --- | --- |
| Ridge of the left and right gable | 25.01 and 25.07 | 25.01 |
| Ends of the raised coping | 23.29 | 23.29 |
| Capitals of the corner piers | 17.3 to 18.0 | 17.30 to 17.95 |
| Round windows, middle and opening | 21.62, 0.69 | 21.62, 0.69 |
| Door niche, wide and high | 3.40 by 8.57 | 3.40 by 8.57 |
| Turbine block | 5.6 by 18.6, 6.1 high | 5.85 by 18.6, 6.1 high |

## Colours

Averages in linear light. The photograph of 2019 is strongly coloured, that of 2015 much paler, and the pictures of 2014 are nearly white. The stone lies between the first two.

| | 2019 | 2015 | Model, eye of 2019 |
| --- | --- | --- | --- |
| Rough wall, red/green and blue/green | 1.35, 0.51 | 1.08, 0.78 | 1.11, 0.86 |
| The same against a grey thing in the picture | 1.38, 0.50 | 1.10, 0.76 | 1.18, 0.65 |
| Rough wall : smooth stone round the windows, green | 0.88 | | 0.84 |
| Glass : rough wall, green | 0.09 | 0.14 | 0.23 |
| Turbine : rough wall, green | 0.26 | 0.06 | 0.10 |

## What the map needs, within 60 m

Since round 2 most of this is in `ground.json`; lamps, benches and the hedge are in the model.

Metres of the model: x to the right as seen from the square before the door, y to the sea.

- **Replaces** OpenStreetMap way 1082401221. **The turbine block is not on the map**; it stands at x -17.2 to -9.3, y -35.7 to -15.9. Footway 1592369727 is drawn straight through it (y about -20): lead it round the front, y -38 or less.
- **Free room**: x -23.8 to 24.0, y -36 to 16.9 without trees and lamps, except the corner x -23.8 to -17.5, y below -5.5, where lawn may come up to 0.5 m from the walls.
- **Before the door** (x -9 to 24, y -35 to -16.8): a terrace of brown boards along the wall, about 8 m deep, then large pale grey slabs. Pale slabs also run round the front of the block.
- **North-east side** (x below -23.8): a strip of brown boards about 3 m wide, then lawn.
- **South-west side** (x 24 to 31): a grey road for deliveries (way 1416285799) and parked cars; beyond it the three tall lattice masts. The timber and sheet metal events hall behind it is another building (way 358729462).
- **Sea side** (y 17 to 21): pale paving, a low clipped hedge, then lawn; at about (-5, 30) a mound of flat brown stones with bare grey trunks set in it. A black and red steam locomotive on a piece of track and a red gantry mast stand further towards the sea.
- **Trees seen in 2019**: small olives with round heads at (-7.6, -44), (-6, -49), (-1.4, -54) and (-0.8, -65), under them a long bed of round clipped shrubs; umbrella pines, 5 m high, at (-32, -33) and (-22, -33); lawn from (-19, -43) to (-20, -11). In 2015 willows stood
  on the lawn north of the block, and old pines 12 m high at the right, about (15 to 25, -45 to -60).
- Lamps 6 m high, dark blue-grey, with a cone-shaped head on a short arm; benches of brown boards on dark feet.
- **Must not be there**: the pictures and the writing on the door panel and in the arch above it, the stage frame of 2019 before the door, the black poster stands.

Ground at the walls, above zero:

| Place (x, y) | Height | How known |
| --- | --- | --- |
| (11, -17), door | 0 | measured, 2019 |
| (23, -17), front, right corner | 0 | measured, 2019 |
| (-1.5, -17), front, step between the halls | 0 | guess: the slabs look level |
| (-13, -36), door of the turbine block | -0.15 | measured, 2015 and 2019 |
| (-16, -17), block, end towards the hall | 0 | guess, plants hide it |
| (-23, -5), corner of the left hall | 0 | guess, plants hide it |
| (-23, 13), north-east side | 0.15 | measured to 0.3, 2015 |
| (-16, 17), brown door towards the sea | -0.1 | measured to 0.3, 2014 |
| (17, 17), sea side of the right hall | -0.2 | measured to 0.3, 2014 |
| (24, 0), south-west side | 0 | guess, earth heaps hide it in 2014 |

The foot of the model goes 3 m down everywhere.

## Guesses and decisions

- The big picture in the arch and the panel of the door are plain pale plaster here. A picture of stone carvings hangs in both photographs of the front.
- The south-west side has five arched windows. Trees hide the fourth, but the room inside shows an even row. Of the ten small windows below, one is open in the picture of 2014 and four panels are walled up; the hidden ones were made like those.
- The small square windows on the sea side of the left hall: two are seen, between branches. Whether there are more is not known.
- The rooms behind the fence are plain boxes and ducts. Only their tops are seen in the photographs.
- The back of the turbine (towards the right hall) is in no photograph found; it mirrors the side that is.
- The raised glass strips on the roofs are dark glass with painted sky and braces in it, not see-through.

## What still differs from the photographs

- Garden: no flowers in the lawn with the pines, no thin young trees on the slabs (bare in the photograph, any tree of the map would hide the door), no round pool at about (-22, 57), no litter bins, no bollards at the road.
  The four olives on the sea lawns are a guess. What stood there for an event in 2019 (stage, black frames, platforms) is left out on purpose.
- In 2015 one looks through the arches out of the windows behind them. The model has closed dark glass.
- The turbine has fewer pipes, flanges and bolts than the real one, and no maker's plate.
- The net of the metal stair is a picture on a plain body; in the evening one could look into the real one.
- Some panes of the roof strips stand open in 2014 and 2015; here all are shut.

## Proof

Last run of 26 December 2026 (round 2), ends with 0.

```
ok   143,929 triangles (at most 1,500,000)
ok   10 materials (at most 10)
ok   14 pictures, the largest side 2048 (at most 2048)
ok   12.9 MB (at most 60)
ok   needs no extension
ok   0 triangles with two corners in one spot (Unreal hangs on them)
ok   footprint, all heights: moved 0.0 cm (at most 5)
ok   footprint, foot, -3 m: moved 0.0 cm (at most 5)
ok   footprint, walls, 10 to 12 m: moved 0.0 cm (at most 5)
ok   footprint, capitals, 17.3 to 17.9 m: moved 0.0 cm (at most 5)
ok   footprint, gables, above 21 m: moved 0.0 cm (at most 5)
ok   footprint, turbine, 6.5 to 9 m: moved 0.0 cm (at most 5)
ok   0 open edges, 0.0 m, of 3,414 looked at
ok   0 of 133,386 looks at the house end on the back of a stone
ok   0 of 120,000 spots lie on two faces in one plane
ok   goes down to -3.00 m
ok   walls 46.40 by 32.59 m, the street map has 46.2 by 32.5 (within 0.35 and 0.2)
ok   gables to 25.01 and 25.01 m, 25.01 and 25.07 in the photograph of 2019 (within 0.15)
ok   ridge of the left gable at -11.55, -11.52 in the photograph (within 0.35)
ok   ridge of the right gable at 11.35, 11.65 in the photograph (within 0.35)
ok   arched windows: 3 in the north-east, 5 in the south-west, 6 towards the sea; 3, 5 and 6 in the photographs
ok   turbine to 9.75 m, 9.0 and its hooks 9.6 in the photographs (within 0.3)
ok   block 5.85 m wide, its front at -35.70; 5.6 and -35.5 in the photographs (within 0.4)
ok   hull: 544 triangles (at most 3,000), 46 KB
ok   hull: 0 open edges
ok   hull: outer lines 48.1 cm from those of the house (at most 80)
ok   hull: the thinnest part is 0.54 m (at least 0.50)
ALL GOOD in 4 s
```

A mistake made on purpose in round 1, the foot only 1 m deep and the right gable 0.75 m off its middle (ends with 1):

```
FAIL footprint, foot, -3 m: moved 3572.0 cm (at most 5)
FAIL footprint, capitals, 17.3 to 17.9 m: moved 5.0 cm (at most 5)
FAIL footprint, gables, above 21 m: moved 75.0 cm (at most 5)
FAIL 1 open edges, 1.0 m, of 3,443 looked at
FAIL goes down to -1.00 m
FAIL ridge of the right gable at 10.60, 11.65 in the photograph (within 0.35)
FAILED: 6 checks in 4 s
```
