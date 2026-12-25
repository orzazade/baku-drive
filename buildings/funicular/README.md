# The funicular of Baku

Two glass stations, two cars and a track up the hill from the boulevard to the Alley of Martyrs. Opened in 1960, built anew and opened again on 23 May 2012. The model shows it as it stands since then.

| File | What it is | Triangles |
|---|---|---|
| FunicularLower | lower station: front arch, glass hall, steps, stone walls | 77,954 |
| FunicularUpper | upper station: one roof over three arms, cafe, hall, mouth for the cars | 110,640 |
| FunicularLine | the whole line in one piece: track, passing loop, two cars, stairs, gates | 267,748 |
| FunicularCar | one car; two of them run | 3,132 |
| FunicularTrack | 6 m of track, to be laid one after the other | 3,180 |
| FunicularWalk | 6 m of stairs with a rail beside the track, an extra | 472 |

`build.py` and `check.py` read from the name of the file which piece is meant. All pieces come from the same code: `shell.py` (roof net), `parts.py` (glass and stone walls, steps), `rails.py`, `lower.py`, `upper.py`, `car.py`.

## Is it the right place?

- OpenStreetMap has the station ways 153134223 and 153134123, the line between them, its passing loop and a covered part.
- The photographs of the steel builders (gig.at) and of the engineer (tlorenz.at) are named "Baku Funicular" and show the same two stations with the Flame Towers behind them.
- The cameras of six photographs were solved. Together with the outlines of the map they fit to about 4 pixels at both stations. Pictures are 1920 pixels wide.

## Where it goes

| Piece | Place (x, y, z) | Turn | Remark |
|---|---|---|---|
| FunicularLower | -799.3, -1082.5, **-13.05** | -116.1 | zero is the floor at the doors. The first guess, -13.7, would sink the steps: they go down 1.65 m to the square at -14.7 |
| FunicularUpper | -1189.4, -1279.6, 66.0 | -116.1 | zero is the terrace. The front (-y) looks down the hill |
| FunicularLine | -806.3, -1085.9, -11.75 | 63.9 | -y looks uphill, zero is the top of the rails at the lower mouth |
| FunicularTrack | see below | 63.9 | the same for single pieces |
| FunicularCar | on the rails | 63.9 | same zero as the track |

They take the place of the ways 153134223 (lower) and 153134123 (upper).

### The line in one piece

`FunicularLine` is all the game needs between the stations; the single pieces below are for other uses.

- Height of the rails over zero, s metres flat on the map from the lower mouth: 0.066 s + 0.0002965 s², up to 403.3 m and 74.85 m. The point s lies at y = -s. The climb is 4 degrees below and 17 degrees above.
- Everything is laid flat and then bent along this curve, so there are no gaps between the pieces.
- Passing loop from s 175 to 235. The tracks part between 175 and 187 and join between 223 and 235; between those they lie 2.8 m apart. They are one again before the gate at 236, whose opening would be too narrow for two. Bed the game must leave: 0.40 m under the rails, 3.0 m to each side of the middle. In the loop the model itself needs 2.8 m to each side.
- Cars stand at s 14 and s 388. The single `FunicularCar` leans for 10.5 degrees; at 4 and at 17 degrees its posts would be out of the upright by 6 degrees, which one sees. In the line each car therefore has its own lean and its posts stand upright.
- Gates of pale stone at s 236 (it looks down) and s 342 (it looks up). Free opening 5.4 m wide and 4.2 m high over the rails, 1 m thick, 10 m wide outside, top 7.1 m over the rails, foot 3.6 m under them. The upper one is built after a photograph of 2013, the lower one was not seen on any and is made alike. Real openings look about 1 m narrower. Two side walls slope away from each gate, 3.2 m long, x 4.5 to 5.1 on both sides; the earth may cover them.
- Between the gates nothing hides the track: the game puts its streets there.
- Stairs with rail on the +x side, x 1.4 to 2.6, from s 7.4 to 60 and from 343 to 403. The first 7.4 m are the stairs of the lower station itself. The stairs of the station were made to follow the new climb, so `FunicularLower` has changed a little and must be built again.
- The hull has the track, the stairs, the cars and the gates.

### Single track pieces


- One piece is 6.000 m long and 2.78 m wide. It lies flat in the model; tilt it with the hill.
- Rails leave the lower station at (-806.3, -1085.9), top of the rails -11.75. They enter the upper one at (-1167.5, -1265.3), top 63.10. Between them lie 403.3 m on the map, 74.85 m up: 10.5 degrees on average.
- The whole piece may be tilted as steeply as the hill asks; nothing in it depends on the tilt. The line itself needs 10.5 degrees on average. Two neighbours should differ by at most 3 degrees; then the gap at the top of the rail stays under 1 cm.
- Passing loop on the map: from (-963.6, -1162.6) to (-1017.2, -1189.0). That is 175 m to 235 m from the lower mouth, pieces 30 to 40. There lie two tracks, 2.8 m from middle to middle. A car is 2.45 m wide, so they pass with 35 cm between them.
- Covered part on the map: from (-1018.5, -1189.5) to (-1111.6, -1239.6), 236 m to 342 m from the lower mouth. It has a plain gate of pale stone at both ends.
- The car is built leaning: its posts, ends and seats stand upright when the track climbs 10.5 degrees. Tilt it with the track. Two cars, one goes up while the other comes down, 2.5 to 3 m/s.
- `FunicularWalk` is an extra: stairs with a steel rail that run on both sides of the track near the stations. Same zero, same tilt. Put its middle 1.95 m beside the middle of the track. The rail is on its +x side; for the other side of the track mirror it.

## What the map needs

All in metres of the model (x, y), heights over its zero.

### Lower station

- Leave free: x -13.3 to 13.3, y -20.3 to 15.1. Take out way 153134223 and everything else in this field.
- Before the steps (y below -20.2) paving of pale granite, light grey, level at -1.65. The Bahram Gur fountain stands there.
- Left of the steps (x -30 to -9) a lawn, near the building about 0.5 m under the floor, with a bed of flowers at the foot of the arch and one round clipped bush at (-9, -21). Seen on photographs of 2012.
- Right of the station (x 10 to 25, y -12 to 5) thick bamboo or tall bushes, 3 to 4 m. Seen.
- Behind it on both sides tall pines and cypresses, 8 to 14 m, x beyond 12 and y beyond 12. Seen.
- The restaurant with the brown roof to the right belongs to another way and is not in the model.

| Spot (x, y) | Height | |
|---|---|---|
| foot of the steps (0, -20) | -1.65 | measured |
| foot of the steps, left (-8, -20) | -1.6 | measured, rough |
| foot of the steps, right (9, -20) | -1.6 | measured, rough |
| left wall, front end (-10.5, -13) | -0.6 | measured, rough |
| right wall, front end (10.5, -13) | -0.3 | guessed |
| left wall, back end (-10.5, 7) | 5.2 | guessed from the top of the wall |
| right wall, back end (10.5, 7) | 5.2 | guessed from the top of the wall |
| beside the track (0, 14) | 2.0 | from the climb of the rails |
| beside the walls of the track (-6, 14), (6, 14) | 6.3 | guessed |

### Upper station

- Leave free: x -20.3 to 27.4, y -29.7 to 16.8. Take out way 153134123.
- Terrace all round on the hill side (y over 1, x -35 to 40): large pale grey slabs, level at 0. Seen.
- Toward the lane, on the middle line of the station, stands a memorial of pale stone with a star (y about 25, guessed), and low stone walls. They are not in the model.
- The slope falls between the two arms, down to the track: grass, low juniper and bushes, pines at the sides. Seen from the track.
- The stone walls beside the mouth end at x -13.5 and x 23. The terrace edge should meet them there.

| Spot (x, y) | Height | |
|---|---|---|
| foot of the cafe arch (-13, 16) and (-16, 2) | 0.0 | measured |
| foot of the hall arch (24.6, 4.4) and (18.9, 13.8) | 0.0 | measured |
| before the door (3, 12) | 0.0 | measured |
| behind the left wall (-9, -22) | -0.3 | guessed |
| behind the right wall (17, -22) | 0.6 | guessed |
| before the mouth, beside the track (0, -27) and (6.5, -27) | -3.2 | measured, rough |
| foot of the left wall (-10, -27) | -3.0 | guessed |
| foot of the right wall (18, -27) | -2.2 | guessed |

The walls at the mouth go down to -7, everything else to -3.4.

## How it was measured

- Lower station: three photographs of 2012, the cameras solved with the posts of the glass front. Feet of the front arch 14.98 m apart, its top 10.8 m over the floor and 6.1 m before the feet. The back arch stands on walls 5.9 m high.
- Upper station: three photographs solved together, all six feet and three tops. The arm down the hill is seen on one photograph from the track only, so its arch may be wrong by about 1 m.
- The net: knots and bars were let go like a net of threads and then lifted until the line against the sky fits the photographs. 1100 knots with those on the edge; the steel builders write 816.
- Rails: about 1.2 m apart, estimated from the width of the car. No source gives it.
- Rooms behind the glass are painted. The panes of the roof are closed plates, grey from above and sky blue from below.
- Colours were compared by numbers in linear light, on photographs and pictures from the same spot. Glass is 30 to 45 % darker than on the photographs, on purpose. Roof from outside 0.16, 0.17, 0.21 (photograph 0.24, 0.28, 0.29), cafe panes 0.024, 0.046, 0.050 (photograph 0.036, 0.074, 0.075).

## What differs from the photographs

- The triangles of the roof are the same size as the real ones but do not lie bar for bar in the same place.
- The company sign on the glass and the names and numbers on the cars are left out.
- The blue edges of the cars are from photographs of 2015 and 2016. In the first years the cars were all black.
- The inside of the stations, with stairs beside the car and glass rails, is not built.
- The stone walls to both sides of the upper mouth are simplified: on the photograph the right one bends twice.

## Numbers

| Piece | Materials | Pictures | Size | Hull triangles | sha256 begins with |
|---|---|---|---|---|---|
| FunicularLower | 6 | 7 | 6.0 MB | 288 | `a250f63c58f5dea3` |
| FunicularUpper | 6 | 7 | 7.4 MB | 484 | `ab91bfbdf44b8f41` |
| FunicularLine | 5 | 5 | 12.6 MB | 696 | `92d272c0e2b58fe1` |
| FunicularCar | 4 | 2 | 0.3 MB | 12 | `3c9451eed24747e9` |
| FunicularTrack | 3 | 3 | 0.5 MB | 12 | `81ea464cae4152d8` |
| FunicularWalk | 2 | 3 | 0.4 MB | 24 | `232d3f0900c3aa51` |

- Two builds of each piece give the same file. The line builds in 15 to 30 seconds on the processor, the others in under 10.
- `check.py` ends with 0 for all six. With one row of roof panes or one gate left out on purpose it ends with 1.
- The memorial and the restaurant are not built.
