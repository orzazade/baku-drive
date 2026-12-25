# Carousel on the seaside boulevard

The round marble pavilion with the merry-go-round in the park by the sea, near Sahil metro station. The model shows it as it was in September 2016.

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/baku/Carousel.glb
```

## The part that turns

The file holds two objects. `Carousel` is the house with its terrace. `CarouselTurn` is the floor with the horses, the car, the carriage, the poles, the drum, the upper floor and the ceiling. Both have their zero on the axis of the building, so the game only has to turn `CarouselTurn` about its upright axis.

It turns **against the clock seen from above**, because the horses look that way. In the photograph they also look to the right. Four turns a minute is a usual speed for such a carousel (a guess, nobody measured this one). Nothing of the house stands in its way, with 15 cm to spare; `check.py` looks at that.

The ten doors stand open, 2.4 m wide each, and one sees it turn through them.

## Place

| | |
| --- | --- |
| Zero | the axis, on the ground beside the terrace |
| Latitude, longitude | 40.3698479, 49.8463456 (middle of way 451796958, as in the first guess) |
| Height | -23.3 for zero, the first guess, not checked. The terrace lies 0.30 m above zero |
| Turn | **-13.4** (first guess -7.5) |

The turn comes from the houses behind the carousel in the photograph and is good to about 3 degrees. A second sign that it is right: with this turn the way in, which is only seen from the side in the photograph, falls into the gap that the street map has between the two lawns, and its ramp ends on footway 360229792.

## Is it the right one?

The boulevard has two carousels, both from the same maker.

- **This one**, way 451796958: baroque, white and green marble, painted panels. The photograph of 26 September 2016 has no place stored in it. So its background was tested against the houses of the street map: from a spot 21 m south of this way, looking 8 degrees west of north, the map has the corner house 152192129 to the left, 100 m away, with its long side running off to the right, then a gap with a high white house far behind, then the pale house with the tall roof (465973261). The photograph shows the same row at the same angles within 2 degrees.
- **The other one**, way 360221018, 520 m to the south-west: made like a castle, with battlements and coats of arms. Two photographs of 2009 and 2010 have their place stored and lie there. It is not built here.

A report of the boulevard office of 1 June 2023 also counts two carousels.

There is only one free photograph of this one. It shows a little less than half of it from very near and with 50 million dots. The building is round and repeats itself, so that was enough for everything one sees from outside.

## How the sizes were found

The photographer's spot was solved from 20 points on the piers, the cornice and the shells: 21.1 m from the axis, 0.75 m above the terrace. The number of bays was tried from 9 to 13; ten fit best, with 2.1 dots of error in a picture 1920 wide. One size has to be known for this: the piers stand 8.75 m from the axis, as at the carousel with the castle, which was solved from two photographs. The map has 8.92 m for the outer line. So all sizes may be wrong by about 2 parts in 100 together.

Read off the photograph, heights from the terrace: piers with their slab 2.97, crown of the arches 4.27, cornice 5.05 to 6.08, tips of the shells 6.50, tip of the cupola 11.48; opening of an arch 4.8 m; railing 13.75 m from the axis and 1.11 m high, one post every 1.97 m; edge of the terrace 14.6 m; ticket kiosk 11.9 m from the axis, 2.4 m across.

Colours were compared with the photograph on 22 spots, averages in linear light. The sky of the test picture is bluer than the grey sky of that day. With that taken out, the cream, the marble, the green, the brass yellow and the paving are within about 15 parts in 100. The glass is about a third darker than in the photograph, on purpose.

## What differs from the photograph, what is guessed

- The little pictures on the cornice are our own: castles, bridges, boats, villages. The real ones show Paris and other places.
- The glass is not see-through. It shows a sky with clouds, trees and a hint of the brass poles.
- All ten bays have their doors open. The photograph shows three bays, all three open.
- Bronze scrolls have fewer curls and leaves than the real ones. The mask in the middle of each cross is a plain knob.
- Coloured warning stripes on the glass, a red banner and hoses at the railing are left out.
- **Guessed:** the back half, taken from the front. The roof cannot be seen in the photograph; it is a cone of cream sheet metal as on the carousel with the castle, just low enough to stay hidden from the photographer. Awning and ramp at the way in: only the edge of the awning and two posts are seen, the rest follows the other carousel. Benches: one is seen, six are there.
- **Inside:** two floors, white horses with gold manes, a car, green winding feet on the poles and white panels with dark curls are in the photograph. Their number and order are guessed.

## What the map needs

All in metres of the model: x to the right, y to the back, seen from the front (looking about north).

**Goes away:** way 451796958 (the old round house).

**Free room:** a circle of 14.7 m round zero, and the ramp to the left: x from -17.2 to -14, y from -4.2 to -1.2. No trees, lamps or benches in there; the model brings its own benches. The lawns 360229793 and 360229794 are drawn too far in on the map, to 9 m from the axis. Cut them off at 14.7 m.

**Ground:**
- Lawn in front and to the left, up to the edge of the terrace (seen in the photograph).
- Lawn behind and to the left, y from 12 to 35 (map only).
- Paving of grey stone to the right, from the terrace outwards (seen at the right edge of the photograph), on to footways 249199833 and 360229773 at x 18 to 27.
- A strip of dark slate about 2.4 m wide, with pale kerbs, leads from the front of the terrace (x -0.5 to 2, y -14.7) to the south across the lawn. It is in the photograph, not on the map.
- Footway 360229792 runs round the left side at x -17 to -21. The ramp ends on it.
- A playground is at (17, 6) on the map.

**Trees in the photograph:** a dark cypress about 14 m high to the left behind the kiosk, near (-20, 14), and a smaller one, 9 m, near (-17, 15); bushes with reddish leaves in front of them, 4 m high, near (-14, 10); a plane tree with yellow leaves, 13 m, near (20, 9); further right a row of pines and cypresses, 10 to 12 m high, from (25, 12) to (32, 11); a small cedar, 2 m, near (-9, -13). The directions are measured in the picture, how far away they stand is guessed.

**Lamp:** a black post with two glass balls, 5 m high, near (17, 2), seen in the photograph.

**Height of the ground beside the terrace,** in metres above zero:

| Spot | x, y | Height | |
| --- | --- | --- | --- |
| Front | 0, -14.7 | 0.20 | measured in the photograph |
| Front left | -10.4, -10.4 | 0.25 | measured, the lawn almost touches the rim |
| Left, at the ramp | -17, -3 | 0.00 | guessed |
| Back left | -10.4, 10.4 | 0.10 | guessed |
| Back | 0, 14.7 | 0.10 | guessed |
| Back right | 10.4, 10.4 | 0.10 | guessed |
| Right | 14.7, 0 | 0.10 | guessed; the paving there is a little lower than the terrace |
| Front right | 10.4, -10.4 | 0.15 | measured, two courses of the wall show |

The wall of the terrace goes 3 m down, so any height from -2 to 0.28 is fine.

**At night:** the pearls and lanterns are a material of their own, `Bulb`. The game can make it shine.

## Files

| File | Triangles | Materials | MB |
| --- | --- | --- | --- |
| `Carousel.glb` | 749,650 | 10 | 29.7 |
| `CarouselHit.glb` | 1,188 | 1 | 0.10 |

`shape.py` sizes, `flatwork.py` tools for bending flat ornament on a circle, `house.py` pavilion and roof, `ride.py` the part that turns, `yard.py` terrace, railing, kiosk, awning, benches, `textures.py` makes the pictures, `view.py` test pictures (`p16` stands where the photographer stood), `lines.json` outer lines for the check. The hull has the pavilion as a solid body: cars and people do not get inside.

## Checks

Last run of 25 December 2026, ends with 0. `Carousel.glb` built twice, both times sha256 `6d5441e4501e…`.

```
ok   749,650 triangles (at most 1,500,000)
ok   10 materials (at most 10)
ok   10 pictures, the largest side 2048 (at most 2048)
ok   29.7 MB (at most 60)
ok   needs no extension
ok   0 triangles with two corners in one spot (Unreal hangs on them)
ok   footprint, all heights: moved 0.0 cm (at most 5)
ok   footprint, foot, -3 m: moved 0.0 cm (at most 5)
ok   footprint, arches, 3.4 to 4.4 m: moved 0.0 cm (at most 5)
ok   footprint, cornice, 5.4 to 6.3 m: moved 0.0 cm (at most 5)
ok   footprint, cupola, above 10.5 m: moved 0.0 cm (at most 5)
ok   0 open edges, 0.0 m, of 25,084 looked at
ok   0 of 125,608 looks at the house end on the back of a stone
ok   0 of 120,000 spots lie on two faces in one plane
ok   goes down to -3.00 m
ok   10 piers, 10 fit the photograph best
ok   20 painted panels, 18 degrees apart in the photograph
ok   top of the cornice at 6.08 m over the terrace, 6.08 in the photograph (within 0.10)
ok   top of the shells at 6.56 m over the terrace, 6.5 in the photograph (within 0.10)
ok   slab on the piers at 2.97 m over the terrace, 2.95 in the photograph (within 0.10)
ok   tip of the cupola at 11.48 m over the terrace, 11.48 in the photograph (within 0.15)
ok   the turning part has 115,126 corners in its own materials
ok   its middle lies 0.0 cm from the axis (at most 1)
ok   it turns freely: 0 spots of the house within 7.13 m of the axis between 0.45 and 5.64 m
ok   two objects, Carousel and CarouselTurn, both with their zero on the axis
ok   hull: 1,188 triangles (at most 3,000), 100 KB
ok   hull: 0 open edges
ok   hull: outer lines 3.5 cm from those of the house (at most 35)
ok   hull: the thinnest part is 0.57 m (at least 0.50)
ALL GOOD in 20 s
```

A mistake made on purpose, the turning floor 8.60 m wide instead of 6.95, so that it runs into the doors, and the cornice 30 cm too high (ends with 1):

```
FAIL 3 of 120,000 spots lie on two faces in one plane
FAIL top of the cornice at 6.38 m over the terrace, 6.08 in the photograph (within 0.10)
FAIL it turns freely: 76161 spots of the house within 8.78 m of the axis between 0.45 and 5.64 m
FAILED: 3 checks in 22 s
```
