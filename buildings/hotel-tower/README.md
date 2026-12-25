# Hotel tower on Babek Avenue

A tower of 33 floors shaped like two sails that meet in a right angle at the north corner. Between them, to the south, a glass core with stepped bays stands on a round hall.
Built 2008 to 2015 for another hotel company, empty for years, open since the end of 2022. The model has no hotel name and no sign.

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/hotel/HotelTower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/hotel/HotelTower.glb hit=/tmp/hotel/HotelTowerHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/hotel/HotelTower.glb /tmp/pictures street far door close corner south hall balconies above sky=<some .hdr>
```

`gpu=OPTIX` takes the corner shade from the graphics card and `quick` leaves it out, both for trials. `textures.py` makes the pictures in `textures/`.
Zero is the middle of the square of 54 m under the tower, on the drive in front of the entrance. x runs to the right of the front, y to the back, z up. The front (-y) looks north-east.
Walls go on 3 m below zero.

**276,488 triangles, 8 materials, 5 pictures, 20.4 MB, hull 528 triangles; a build takes about 20 s on 5 threads.** Two builds give the same file; `check.py` ends with 0 (27 checks).
With the top 30 cm too high on purpose it ends with 1 (mast, head and one doubled face).

## Is it the right building?

Yes, from two sources that do not know each other:

1. OpenStreetMap: way 249004049, a hotel of 33 floors at Babek Avenue 3, with the name of the earlier tower project as its second name.
2. The builder's and the hotel's own pictures. Six cameras were solved on them. With the tower on its place, the trunk road, the railway, two turning circles, the police headquarters and
   the culture centre of the map all fall on the same things in the pictures (mean error about 1.5 pixels).

## Place

| | First guess | Measured | Kept |
| --- | --- | --- | --- |
| Middle | 1893.4, 2121.0 | the same within 0.5 m | 1893.4, 2121.0, -15.2 |
| Turn | -143.7 | -142.7 (between -142.4 and -143.0) | -143.7; one degree is less than the map can show |

The first model stood right but was a plain block. The outline on the map is not right: it is drawn 2 to 5 m too far south-west. The lines in `check.py` are therefore our own.

## In what state it is built

As in the pictures of 2022 to 2024: finished, open, balcony lights off, day. The pictures of 2015 were used for windows only.

## Sizes

| | Built | Compare |
| --- | --- | --- |
| Tip of the sails | 134.6 m | measured 134.5; the map says 130 |
| Top of the mast | 145.2 m | measured |
| Stone foot | 55 x 55 m, 13.4 m high | measured |
| Widest place of a sail | 53.5 m at a height of 55 m | measured |
| Depth of a sail | 23.6 m | measured |
| Storey | 3.73 m, 28 like that | counted and measured |

## Colour, as an average in linear light

| | Photo | Model, same camera |
| --- | --- | --- |
| North-west wall with glass, grey sky, 2015 | .121 .146 .128 | .105 .127 .145 |
| Lower north-east wall, warm evening sun | .115 .101 .060 | .090 .091 .085 |

The evening sun of the second photo is yellower than any light in the test pictures, so only its brightness is compared. Glass was made darker than in the photo on purpose.

## What is guessed or differs

- Each floor has its own row of windows, read from the photos: exact on the north-east, within one window on the north-west.
- The walls of the wings behind the balconies are seen from one side only. The other wing is its mirror image.
- Inside there is no hotel, only dark rooms, curtains and some lamps on the glass.
- The rooms on the lower floors look lit from below on the evening pictures. That is left out.
- The canopy boards, the doors and the furniture on balconies are simple shapes.

## What the map needs, within 60 m (metres of the model: x, y)

- **Take away** the ways 249004049, 373755972 and 373755986. All three are in this model, the round south hall too. Way 1218093279, a separate low glass pavilion
  to the north (about x 61, y -67), is not in it and stays.
- **Free room**: x -32 to 45, y -52 to 32. Nothing of the first block may stick out.
- **Drive**: pale paving from the front to the turning circle, middle at x -20, y -61, radius 22. In the circle a ring of lawn, in the lawn a round stepped basin of black stone, radius 9, 2 m high. Not in the model.
- **North** (x 22 to 52, y -72 to -42): white planters in steps, stairs, low hedges.
- **South-east side** (x -39 to -31, y -17 to 7): two ramps with white walls down to the garage.
- **South-west** (y over 35): lawn with a few young trees, then a footway, then the trunk road about 60 m from the middle.
- **Trees**: small, under 5 m, only in the planters and on the south lawn. No tree stands within 8 m of the walls.

Height of the ground at the walls (0 = the drive at the entrance):

| Spot | x, y | Height | |
| --- | --- | --- | --- |
| Entrance, front | 11, -33 | 0.0 | measured |
| North corner | 27, -27 | 0.0 | measured |
| Middle of the north-west side | 27, 0 | 0.0 | measured |
| West corner | 27, 27 | 0.0 | guessed |
| Round hall, west end | 1, 28 | 0.0 | guessed |
| Round hall, middle | -20, 20 | 0.0 | measured |
| Round hall, south-east end | -28, -1 | 0.0 | guessed |
| East corner | -27, -27 | 0.0 | measured |

The photos show the court level within about 0.3 m on the sides marked as measured. The ramps on the south-east side go down to about -3 m, outside the walls (guessed).
