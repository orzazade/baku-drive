# Baku State Circus (Bakı Dövlət Sirki)

Folder `baku-circus/`, model `BakuCircus`. Opened in 1967, architects Ənvər Ismayılov and F. Leontyeva. A round hall of pale concrete with 40 ribs and a low metal roof, on a terrace above Səməd Vurğun street.
Everything is made by code, no photo in it.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/BakuCircus.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/BakuCircus.glb hit=<dir>/BakuCircusHit.glb
    blender -b --factory-startup -P view.py -- <dir>/BakuCircus.glb <pictures> front corner panel door south back above sky=<some .hdr>

`build.py` also takes `gpu=OPTIX` and `quick` for trials, and `walls` or `roof` for one part. `shape.py` holds the measures, `circus.py` the parts. `textures.py` makes the concrete; paving and window pictures from `city-hall/textures/`.

## Which year

As in the newest picture of the front that could be found. It has no date. The bare concrete and the metal roof put it after the light blue paint of older pictures: 2011 or later. Works that began in October 2022 are reported for the inside only; whether the front was changed since is not known.
Left out: the posters in the second row of windows, the flagpoles before the doors, an air conditioner, the ticket hall with its clown and its sign.

## What stands here

- 40 bays of 9 degrees. Ribs 0.42 m thick from the ground to 10.6 m, a steel mast on each. Above the windows a plain round band, 3.9 m high; in every second bay nine small openings, five with a pierced screen.
- The five bays of the front: a deep porch with glass doors, above it two rows of windows over sloped sills, the upper row with white curtains.
- On both sides of them a wall of hollow blocks with rings, in white, pink and yellow stripes, before glass bricks.
- Then six bays on each side with dark glass from the ground to the band, in blue frames.
- The roof: sheets of metal with standing seams, eight half-round hoods in a ring near the top, small ones near the edge, a mast.

## How the sizes were found

The camera of the front picture was worked out from the ribs, the band and the roof (820 pixels wide, 0.85 pixels left over), with the radius of the street map as the scale; the length of a parked car agrees.
The number of bays is the weakest point: from 34 to 42 all round, the points fit equally well. With 40 the car has its right length and the picture its right distance from the street.
Heights above the terrace in m: underside of the porch 2.93, windows 3.92 to 5.68 and 6.64 to 8.26, band 8.26 to 12.14, openings 10.48 to 11.06, rail 12.56, masts 15.0, roof 26.2, hoods to about 27.4, mast 30.5. The picture is small: each height is good to about 0.15 m.

Zero is the terrace before the doors. Place and turn agree with the street map (centre within 0.3 m, front to compass 257; the footpath 383794306 leads straight to the doors). Compared with the first model:

| | first model | here |
| --- | --- | --- |
| radius over the ribs | 31.09 m | 31.1 m (map 30.3 to 30.6, a polygon through the wall) |
| radius of the high band | | 30.17 m |
| top | 30.5 m | mast 30.5 m; the roof itself ends at 26.6 m |
| porch | | floor to 31.4 m |

## Colours

Averaged in linear light on the front picture and on a render from the same spot (test sun 33 degrees high):

| | photograph (red, green, blue) | model |
| --- | --- | --- |
| concrete band, in the sun | .60 .65 .71 | .47 .48 .53 |
| roof | .45 .52 .62 | .32 .35 .47 |
| tall glass with its frames | .016 .029 .055 | .028 .040 .074 |
| wall of ring blocks | .34 .34 .33 | .22 .21 .22 |

The photograph is the brighter one by a third and has more contrast. Next to the wall the roof is .74 as bright in the model, .80 in the photograph; the glass .08 against .04. The concrete is a little warmer than in the front picture, towards the picture of 2011, which shows it brown-grey. Brown runs of rain come down from the edge of the roof and the openings.

## What the map needs within 60 m

Metres of the model: x right of the front, y to the back; +y is compass 77, +x compass 167.

- Replaces way 95198493. Keep a ring of 32 m free.
- **The terrace.** The house stands on it, about 6.4 m above Səməd Vurğun street (from the camera height in the front picture, to 1 m). It falls away from the house: the parked cars at y -35 stand about 0.9 m lower than the doors, the top of the edge about 2 m. Its edge is the kerb way 383794300: from (-30, -38) over (-16, -45), (-6, -47), (4, -46), (14, -44) to (30, -34) and (49, -56). Asphalt on top, cars park along the edge.
  The edge is a wall of yellow-brown stone blocks, on the front side painted white with small windows in it, a low white parapet and a blue pipe rail on top.
- Between the terrace and the street the pedestrian area 383794317, y -47 to -62, paved. On the right side (x 14 to 40, y -45) a stair along the wall goes up to the terrace, and in the wall is the old ticket hall, about 10 m wide and 3.5 m high (older picture).
- The street before it is way 383794316 (one way), y -63 to -75; the grass 383794337 behind it at y -68 to -73.
- Round the back runs way 169414865 at 38 to 41 m from the middle, from (37, -23) to (41, 63), and 379543141 along y 65.
- Low buildings of one floor touch the circus: way 383794320 behind it (x -30 to 24, y 30 to 61) and way 383794323 on the left (x -45 to -25, y 8 to 24). They are not in this model.
- Neighbours seen behind it in the picture: two blocks of nine floors on the right, ways 379543150 (49, 23) and 379543154 (72, 0), yellow-brown plaster; grey towers on the left.
- Trees: wood 383794341 left of the terrace, from (-72, -55) to (-30, -38); wood 383794334 behind y 60; dark conifers at the left edge of the terrace, at about (-45, -20) (front picture, to 5 m). None before the front.

Ground at the walls, above zero:

| x, y | Height | How known |
| --- | --- | --- |
| 0, -31 (doors) | 0.0 | front picture |
| -14, -28 and 14, -28 (ring walls) | 0.0 | front picture |
| -25, -19 and 25, -19 | 0.0 | front picture, to 0.2 m |
| 0, -35 (parked cars) | -0.9 | front picture, to 0.4 m |
| 0, -46 (edge of the terrace) | -2.2 | front picture, to 0.7 m |
| -15, -83 (street) | -6.4 | front picture, to 1 m |
| 31, 0 (right side) | 0.0 | older picture from the south, to 0.5 m |
| -31, 0 (left side) | 0.0 | guessed |
| 22, 22 and -22, 22 | 0.0 | guessed |
| 0, 31 (back) | 0.0 | guessed; if the hill rises there, let it cover the wall |

The walls go 4 m below zero.

## What differs from the photographs

- **The back is guessed.** No picture shows bays 10 to 30: here plain wall with two rows of windows in every second bay, a gate for lorries in the middle and four small doors.
- The number of glass bays on each side (six) is counted on the right side only as far as the picture goes; the rest is taken to be the same on both sides.
- Rows and stripes of the ring blocks follow the picture of 2011 on the right; the left wall is its mirror. In the front picture the pink is almost gone; the model has it a little stronger.
- The pierced screens have fewer holes. The lamps under the porch are plain boxes, the doors plain glass doors.
- The small hoods at the edge of the roof: three are seen in the two pictures, the fourth is guessed from the other side.
