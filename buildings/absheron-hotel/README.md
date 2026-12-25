# Absheron Hotel

The hotel on the inland corner of Azadliq Square (Reardon Smith, opened in 2012, on the map "Marriott Abşeron Otel"). It is built the way it stood in
**March 2024**, the newest photograph from close by; one of 2012 shows the whole front, another of 2012 the corner at the back by night.

| | |
| --- | --- |
| Files | `AbsheronHotel.glb` (14.1 MB), `AbsheronHotelHit.glb` (what cars bump into, 1,444 triangles) |
| Triangles, materials, pictures | 174,212, 7, 11 |
| Build | about 25 s with 5 threads |
| Size | tower 84 m wide, 58 m deep with the roof, roof edge 90.3 m, plant house 95.5 m; the foot reaches 72 m out towards the square |
| Zero | the pavement |
| Replaces | OpenStreetMap way 153128834 |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=AbsheronHotel.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P check.py -- AbsheronHotel.glb hit=AbsheronHotelHit.glb
blender -b --factory-startup -P view.py -- AbsheronHotel.glb <folder> avenue corner square street door sea lane above samples=40
```

`shape.py` holds the sizes, `tower.py` the glass fronts, the stone and the round ends with their balconies, `roof.py` the roof with its open beams,
`foot.py` the stone body, the glass hall, the shops and the doors, `hull.py` what cars bump into, `textures.py` makes the pictures.
Sources and licences: `SOURCES.md`.

## Where the first model was wrong

Place (`at` 1191.9, 495.1) and turn (-19) are right and stay. The front looks to **-x** (compass 251, Azadliq Square), not to -y.

| | first model | now |
| --- | --- | --- |
| Foot | only the outline of the tower | a glass hall to x -48.6 and low shops to x -71.8 in front of the tower, as in the photographs. The map has only the tower |
| Height | 84 m | top balcony and terrace 84.1 m, roof 90.3 m, plant house 95.5 m |
| Roof | the same outline to the top | the roof covers only the half towards the square (x -30.2 to 2.5); behind it lies an open terrace |

The tower fits the map outline (1.5 m off on average, 3.3 m at most; the map draws the round ends squarer than they are). The foot does not fit `first-outlines.json`, so
`check.py` holds the map outline, the solved photographs and the new outer lines in `lines.json`.

## Sizes and how they were found

The cameras of two photographs, one from the avenue in the south-west (2024) and one from the far side of the square (2012), were solved together
with the shape (mean miss 3.2 of 4158 and 2.0 of 1920 pixels). A third camera, at the back corner by night, was then found from the balconies
(mean miss 3.7 of 2048 pixels). The width comes from the map outline: 84.4 m from tip to tip.
With this width the roof edge comes out at 90 m, about 3 m either way. The "84 m" of the map fits the balcony under the roof.

| | |
| --- | --- |
| Floors | 18 balconies on each round end, 3.72 m apart, the lowest at 19.6 m, the highest at 84.1 m |
| Big glass front | 30.1 m wide, 22.9 to 88.9 m high, 2.3 m in front of the stone beside it |
| Second balcony from the top | 1.3 m wider than the others |
| Roof | reaches 4.9 m over the front; open beams before the glass, closed over the round ends. The two photographs that show its tip disagree by some metres on how far it goes back; the model lies between them |
| Glass front to the lane | ends at the terrace, 85 m |
| Glass foot at the back corner | behind the stone (from x -21) round glass on two floors between pale slabs at 8.75 and 14.25 m |
| Glass hall | 9.1 to 17.3 m, bent front 55 m long, canopy at 18.1 m |
| Shops on the avenue | 37 m long, 4.7 m high, five openings |

## Decided here

- The name on the front, the hotel's sign, shop names and the canvas over the terrace are left out. The steel posts of the canvas stand.
- The rails are of clear glass in reality. No see-through is allowed, so they are closed greenish panes.
- **No photograph** shows the inland side, the middle of the side to the lane and the inland wing. The inland end repeats the end on the avenue,
  the inland wing the one on the avenue without shops. The foot towards the lane has plain stone with windows, glass doors and two garage gates.
- The glass wall of the top storey stands upright, 1.2 m behind the balcony's edge; in the photograph it leans out a little.
- The way in under the hall is behind trees in the photographs: glass doors, four round pillars and a flat glass canopy are built there.
- The machines on the roof are only seen from far away (two flat-topped boxes, one over the other).

## What lies within 60 m

Metres in the axes of the model. Nothing of this is in the file.

- **Free room**: the foot covers x -71.8 to 27, y -42.3 to 42.3, low walls with planting to y -47.5 and 47.5 between x -20 and 20.5 (inland wing from x -62). Between y -18 and 18 the forecourt is open from x -72 to -44: cars
  may drive in up to the doors. The canopy over the hall reaches x -48.6 at 17 m height, the roof x -30.2 at 89 m.
- **Ground**: flat at 0.0 all round; walls go 3.2 m below zero. The model has no pavement.
- **Pavement**: small grey paving stones, about 6 m wide towards the avenue (y -42 to -48 before the shops, -47.5 to -52 along the planting) and along the square; red-brown slabs in stripes.
  In the forecourt smooth grey slabs.
- **Streets**: the avenue in the south-west, from y -48 on (-52 at the back corner), dark asphalt with white lines; Rixard Zorge street behind the house, middle from (42, -46) to
  (47, 50); the lane at the back door, x 28 to 35; Zarifa Aliyeva street inland, middle from (-20, 57) to (41, 62).
- **Low wall**: a grey stone wall 1 m high with planting behind it on the corner of the square, about (-88, -78).
- **Trees**: five small bare-stemmed ones on the pavement before the shops, y about -46, 8 m apart from x -70; dark pines on the square north-west of the
  forecourt, x -75 to -95, y 15 to 45, about 12 m high.
- **Must not be there**: the grey block of way 153128834; the lawn (way 25402484) and the basin (way 299453898) where they reach under the foot,
  that is east of x -73. They are older than the house.
