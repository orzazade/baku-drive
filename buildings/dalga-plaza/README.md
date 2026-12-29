# Dalğa Plaza on Neftçilər avenue

Folder `dalga-plaza/`, name `DalgaPlaza`. An extra house, not on the list of 24: it stands wall to wall with the Sports Palace and everybody on Neftçilər avenue knows its columns. A glass house of 49 by 16 m in three steps, each with a cream cornice; the uppermost roof is arched in the middle. Before the front stand seven giant columns on high pedestals with an open beam on top, under the roof red columns with a red net, on the lowest cornice eight round bushes in pots. In each narrow end a tower of striped stone with eleven windows, on the south with balconies beside it. The back is one wall of dark blue glass.

- Place: OpenStreetMap way 152181029, turn 260.07: the model's front (-y) looks west to the avenue. It takes the place of that box.
- Zero is the road in front, as at `../sports-hall`; -23.9 in `at` is **estimated** from the land. The walls go down to -3.2 m.
- `Glazing` is every pane. No `Lamp`.
- `ground.json` holds the pavement before the house and the bushes in pots on it.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/DalgaPlaza.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/DalgaPlaza.glb hit=<dir>/DalgaPlazaHit.glb
      blender -b --factory-startup -P view.py -- <dir>/DalgaPlaza.glb <pictures> photo front north drive back hill sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` and `front` stand where the car with the camera stood in 2019, `north` where the photo from the north was taken, `back` and `hill` where the other two photos were taken.

## Sizes and where they come from

- Five photos (both ends, the front from close by, the back, the whole front from the hill) were solved together: 85 points, middle error 2 pixels. Length 49.4 m (the map says 49.7), depth 16.5 m (the map says 14.5; the photos of both ends show 16.5).
- Cornices at 29.3, 36.3 and 43.2 m, top of the arch 45.4 m, stone towers 43.8 m, one floor 3.38 m, columns 6.01 m apart, 1.6 m thick, their beam at 24.6 m. Good to about 30 cm.

## What is seen and what is guessed

- Seen: all four sides and the roof.
- Guessed: the lowest windows of the back, the door in the south foot, how deep the entrances go.

## Still wrong

- The stone frames in the lower glass: the photo from the hill and the two from the street put them up to 2 m apart; they stand in the middle between.
- The yard walls with steps and the flag poles on the south side are left out.
- On the glass plates stands only the name, not the sign above it.
- The glass is a little darker and bluer than in the evening photo.
