# Tower of flats with shops, neighbour of the two towers

One tower of 18 floors on a block of shops of two floors, in the White City near the metro station Khatai. Same design as the pair in `../huner-towers`, with its own windows, a higher roof
and its own shops. The model has no name and no signs.

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/raffle/RaffleTower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/raffle/RaffleTower.glb hit=/tmp/raffle/RaffleTowerHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/raffle/RaffleTower.glb /tmp/pictures street front north balcony top back terrace plan pa pb ps sky=<some .hdr>
```

`gpu=OPTIX` takes the corner shade from the graphics card and `quick` leaves it out, both for trials.
Tower, shops, garden pieces and the pictures on the surfaces come from `../huner-towers`; only what differs is in `place.py`. After a change in either folder, build and check both.
Zero is the middle of the tower on the pavement. x runs to the right of the front, y to the back, z up. The front (-y) looks south-west, to the main street. Walls go on 3 m below zero.

**173,660 triangles, 9 materials, 8 pictures, 12.7 MB, hull 132 triangles; a build takes about 13 s on 5 threads.** Two builds give the same file; `check.py` ends with 0 (24 checks).
With everything above 40 m lifted by 30 cm on purpose it ends with 1 (top, roof, doubled faces).

## Is it the right building?

Yes, from two sources that do not know each other:

1. OpenStreetMap: ways 669909287 (tower, 20 levels, 2021) and 1066553783 (block of two levels).
2. The pictures the builder of the neighbours took of their own two towers. This tower stands behind them. With the cameras solved on the neighbours alone, it lands within 2 m of its place on the map,
   turned by the same few degrees. A sales page with the tower's name shows the same design.

## Place

| | First guess | Measured | Use |
| --- | --- | --- | --- |
| Zero | 4167.2, 1399.7 | 4168.7, 1402.3 | 4168.7, 1402.3; height 1.2 m below the zero of `../huner-towers`, so 3.5 if that one stays at 4.7 (guess was 4.1) |
| Turn | 46.6 | 47.3 | 47.3 |

Turn is counted as in the other folders: the front looks to the compass angle 180 + turn. The first model had the right turn. The lines in `check.py` are our own.

## In what state it is built

Finished. No photo of the finished tower was found. The newest ones (published 2020) show it nearly done: windows partly in, roof box of bare brick, scaffold on the wall.
The missing parts are finished as on the neighbours, which are of the same design: brown fins, glass, rails, grey roof box. The roof of the shops follows the picture of the design.

## Sizes

| | Built | Compare |
| --- | --- | --- |
| Top of the roof | 69.4 m | measured 69.1 and 69.3 from two cameras; the 86 m of the map cannot be right |
| Box on the roof | 73.6 m, 73.9 with its kerb | height as on the neighbour, place measured |
| Storey | 3.22 m, 16 like that, then 2 high floors | measured between 3.22 and 3.28 |
| Shops | 10.3 m high, middle of the front 11.6 m | measured |
| Front | 55 m long, higher part 24.7 m | measured |

## Colour, as an average in linear light

| | Photo | Model, same camera |
| --- | --- | --- |
| Pale edge of the shops, in the sun | .522 .526 .501 | .531 .534 .573 |
| Same edge, in the shade | .232 .228 .224 | .113 .115 .145 |
| Balconies | .298 .313 .317 | .177 .176 .193 |
| North-west wall, in the shade | .270 .273 .270 | .090 .090 .109 |
| Dark stone, in the shade | .129 .141 .148 | .045 .051 .065 |
| Shop glass | .098 .118 .122 | .031 .041 .051 |

The tower is 200 m away in the photo, in haze: even the darkest spots there have about .08 to .10. Without the haze dark stone and glass agree. The shaded walls stay darker than in the photo,
which was brightened; in the sun the stone is equal.

## What is guessed or differs

- Seen in photos: the north-west side with every row of windows, the south-west end, the front of the shops, the north-west side of the shops up to y -1.
- The south-east side of the tower is the mirror image of the north-west side. The north-east end is like the south-west end.
- The north-east side of the shops follows the picture of the design (entrance under the tower, way to the garage). The south-east side is made up in the same manner.
- Tall openings on the two top floors are closed with glass. A rail stands on the edge of the shops as on the neighbours; the photos do not show one yet.
- Garden on the shops: round pavilion and lawns as in the picture of the design, places by eye.

## What the map needs, within 60 m (metres of the model: x, y)

- Take away ways 669909287 and 1066553783. Free room for this model: x -13 to 67, y -35 to 30.
- Main street in front (seen): pavement with black bollards, lamp posts, hedge strips at the kerb.
- Street on the north-west side, between this block and `../huner-towers` (seen): 50 m between the two houses at the main street, 32 m at the back (measured), hedge strips with young trees every 6 to 7 m along this wall, black lamp posts.
- North-east (seen only in the picture of the design): street with trees and parked cars. South-east: street, not seen.
- No lawn on the ground was seen.
- Ground at the walls, against zero:

| x, y | Height | |
| --- | --- | --- |
| -12, -32 | 0.0 | measured |
| 15, -33 | 0.0 | measured |
| 42, -34 | 0.0 | measured, less sure (200 m from the camera) |
| -12, -15 | 0.0 | measured |
| -12, 27 | 0.0 | guessed |
| 24, 27 | 0.0 | guessed |
| 61, 27 | 0.0 | guessed |
| 66, 20 | 0.0 | guessed |
