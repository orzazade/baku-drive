# Azerbaijan National Museum of Art, both houses (Azərbaycan Milli İncəsənət Muzeyi)

Folder `art-museum/`, two models: `ArtMuseum1`, the former palace of De Bur (plan of 1888, finished 1895, credited to Nikolai von der Nonne), with the glass hall that joins the houses; `ArtMuseum2`, the former Mariinsky school for girls beside it.
Everything is made by code, no photo in it.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ArtMuseum1.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ArtMuseum1.glb hit=<dir>/ArtMuseum1Hit.glb
    blender -b --factory-startup -P view.py -- <dir>/ArtMuseum1.glb <pictures> front corner street door ... sky=<some .hdr>

The file name says which house is made. `build.py` also takes `gpu=OPTIX` and `quick` for trials, and names of parts (palace: lines front flanks parapets dome roof link; school: walls lines gable upper roofs steps pipes).
`shape.py` holds the measures of both houses, `palace.py` is the first, `school.py` the second. The stone, paving and window pictures are those of `city-hall/textures/`.

The task list has Niyazi street 9 and 11. The plates on the walls in the photographs say **11** (palace) and **13** (school), and so does the street map.

## Which year

- Palace: as after the works of 2010 to 2016. The front from photographs of 2013 and 2015, the garden side from September 2016. The boards with pictures that stood before it then are left out.
- School: September 2018, the newest photograph with a date that shows it well. The flags, the notice board before it and the police plates are left out.
- Air conditioners seen in 2013 are gone in 2015 and left out.

## What stands here

- Palace: two high floors of pale limestone round a court. Rough ground floor; ledges; corner parts and middle with pairs of columns and an arched window between small columns; leaves in frames and hanging brackets under the cornice;
  stone balusters over the corners and iron points between posts. Two porches with three columns at each front corner and a balcony on top. Over the middle a broken gable with a blank coat of arms and two resting women, behind it a
  four-sided zinc dome with scales and a flagpole. On the garden side a winter garden with arched windows on four square pillars.
- Glass hall: dark glass between the houses, a flat roof, a terrace of dark granite with six steps to the street.
- School: three floors, 42 m wide, rough blocks below, lined walls above, flat double strips between the windows. The middle is a floor higher with three tall arched windows, small gables over the top windows, a balcony over the door
  and a flat gable. Posts with thin iron rails all round the roof.

## How the sizes were found

The cameras of the photographs were worked out from points on the houses. Palace: 3.1 pixels are left over of 3840 (one photograph, the front straight on). School: 7.1 of 3840 (two photographs).
Heights above zero in m, palace: plinth 1.63, ledge 6.41, windows of the main floor 7.11 to 9.48, columns 7.34 to 10.76, cornice 12.17, rail 13.13, gable about 14.2 with the figures, scales of the dome end at 17.2, top of the pole 23.83.
School: ledges 5.05, 10.59 and 12.22 (middle), cornice 16.36, posts 17.69; middle 19.07 and 20.47, tip of the gable 21.46.

Zero of each model: the palace at the pavement before the middle of the front; the school at the threshold of its door.

Place, turn and front agree with the street map within 0.3 m. Different from the first model, because photographs and map show it:

| | first model | here |
| --- | --- | --- |
| palace, width at the foot | 32.4 m | 31.7 m, map 31.7, photograph 31.68. x -16.16 to 15.52 |
| palace, porches | to y -27.05, all steps left out | columns to -27.05, steps to -28.0 |
| palace, garden side | flat | winter garden to x -20.9, y -13.1 to -3.9 |
| glass hall | missing | x 15.3 to 34.5, y -7 to 8, top 12.75; terrace and steps to y -22.8 |
| school, middle part | to y -30.22 | -29.1, the bay with the door -29.6 (photographs: 1.43 and 1.94 m before the wings) |
| school, front corners | straight flanks | 0.3 m wider over the first 8.3 m, as the photographs show |
| **height between the two zeros** | school 6.3 m above the palace | **about 1.9 m**, to 0.5 m (photograph with both houses: the ledges of the school seen over the glass hall) |

Please check the last line on the map: with 6.3 m the glass hall does not meet the school. In the model of the palace the hall ends at x 34.45, where the flank of the school stands.

## Colours

Light sent back, 0 to 1, averaged in linear light. Stone, red to green 1.19 in the model, 1.19 (garden side, dull day, 2016) and 1.21 (front, 2015) in the photographs; blue to green .72 against .80 and .68.
The photograph of 2013 is far too yellow and was used for shapes only. The stone is lighter and warmer where it is new (2016), greyer below ledges; the model lies between.
Windows are dark, a third of the wall in the photographs of 2016; a few rooms have curtains or blinds. The glass hall is a dark grey mirror without green. Zinc: grey with little blue. Frames dark red-brown, the door of the school red-brown.

## What the map needs within 60 m

All in metres of ArtMuseum1 (x right of the front, y to the back; +y is compass 207). ArtMuseum2 has x' = x - 56 and y' = y - 1.7, turned by 0.2 degrees.

- Replaces the buildings of relation 3977156 (ways 211461711 and 299176527) and way 152110152. The glass hall is not on the street map; keep x 15 to 35, y -23 to 8 free of anything else.
- Before the palace, y -28 to -40: smooth dark pavement; two broad pines at (-7.5, -30) and (-13, -29.5), about 9 m high (photograph 2013, to 1 m), behind a stone wall 1 m high that runs from x -20 to -4 at y -40; a stone box with flowers at (-3, -40);
  a blue spruce, 9 m, at about (16, -33) (photograph 2015, to 3 m); to its right a lawn behind a low wall from x 11, y -30.
- Before the school, y -29 to -38: lawns behind walls of yellow stone, 0.5 to 0.9 m, open before the door (x 51 to 57); a blue spruce at (50, -36), 7 m, a small fir at (64, -35), small pointed bushes 1.5 m before the wall at x 36, 40, 45, 61 and 73
  (photograph 2013, to 1 m).
- Pavement along the street at y -44, x -75 to 67; Niyazi street at y -52, small cobbles in the middle, asphalt beside it, climbing to the right. Lamps: black posts with gold rings and two white globes at (-11, -32) and (50, -39).
- Garden side (x under -21): a terrace of grey slabs from x -21 to -33 along the whole house, then a wall of yellow stone about 3 m high down to the governor's garden (way 224648423). The fountain (way 299176525), 11 m across, at (-51, -13);
  steps on both sides of it at (-38, -5) and (-41, -21); two square tubs with round bushes on the wall at (-33, -10) and (-33, 2); lamps with two globes at (-34, -22) and (-34, 14). Lawns and plane trees west and south of it.
- Behind: a lane at y 37 to 40 (way 370820239), a fence round the yard (way 1070432511). To the right of the school a carved iron gate at (80, -20) and palms behind it.

Ground at the walls. Palace, above its zero:

| x, y | Height | How known |
| --- | --- | --- |
| -16, -24 (front, garden corner) | 0.1 | photograph 2013 |
| -2, -24 and 2, -24 (middle) | 0.0 | photograph 2013 |
| 11, -24 | 0.3 | photograph 2013 |
| 15.5, -24 (front, corner to the school) | 0.5 | photograph 2013 |
| 25, -9 (terrace of the glass hall) | 1.0 | photograph 2013, to 0.4 m |
| -17, -8 (under the winter garden) | 0.4 | guessed; the boards of 2016 hide the foot |
| -16.5, 23 (back, garden corner) | 0.8 | guessed |
| 15, 24 (back) | 1.5 | guessed |

School, above the threshold of its door, in its own metres:

| x, y | Height | How known |
| --- | --- | --- |
| -22.8, -27.7 (left front corner) | -1.1 | photograph 2013 |
| -14, -27.7 | -0.1 | photograph 2013 (a raised bed) |
| -1.9, -33 (foot of the steps) | -0.9 | photograph 2013 |
| 6.5, -29 | 0.2 | photograph 2013 |
| 10.5, -29 | 0.6 | photograph 2013 |
| 16, -28 | 0.8 | photograph 2013 |
| 19.5, -27 (right front corner) | 0.9 | photograph 2018 |
| 19.5, -6 | 1.5 | guessed |
| -22.8, 30 and 22.8, 30 (back) | 2.0 | guessed |

The walls of both models go 4 m below zero, so lower ground shows wall and no gap.

## What differs from the photographs

- Guessed, because no photograph shows them: backs of both houses, the court of the palace, the yard side of the school, the roofs, the depth of the glass hall. The roof of the palace with chimneys and round hoods follows one photograph from the garden.
- The windows of the long flanks of the school stand evenly; in truth they come in groups of two to four with small steps in the wall between them.
- The women on the gable are simpler than the statues; the carved strips of the winter garden are sparser than the real ones.
- The scales of the dome end in a point, the real ones are rounder. The doors of the palace have no glass fields.
- The numbers, the name boards and the lamps on the walls are left out.
