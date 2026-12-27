# Constitutional Court, by the old city wall

Folder `constitutional-court/`, one model `ConstitutionalCourt`: four storeys of cut stone, seven tall arched windows over a row of thirteen, a porch with three carved doors and a balcony. The south side bends with the lane along the old city wall.

    nice blender -b --factory-startup --python-exit-code 1 -P constitutional-court/build.py -- out=/tmp/ConstitutionalCourt.glb
    nice blender -b --factory-startup --python-exit-code 1 -P constitutional-court/check.py -- /tmp/ConstitutionalCourt.glb hit=/tmp/ConstitutionalCourtHit.glb

| | |
|---|---|
| Triangles | 69,164 (hull 60) |
| Materials | 5: `Stone`, `Paint` (frames, doors, letters, roof house), `Glass` (all panes and nothing else), `Pave`, `Dark` |
| File | 5.8 MB |

## Place

Zero of the model at x -503.98, y -100.77 in the map of the game, turn 73 (the front looks west, compass 253). x runs to the south, y to the back. Outline: OpenStreetMap, way 133641457; two notches in the walls to the neighbours are left out.
Zero height is the pavement before the front. **The lane at the side falls**: the door in the second piece of that side stands at -0.9 m. The walls go down to -3 m.

## Measured

Two photos, solved together with the outline: the front (4 pixels off in a picture 1500 wide) and the south corner (11 pixels in 1600).

- Front 32.6 m, side 25.4 m and after the bend 10.8 m
- Belt 4.6 m, second floor windows 6.45 to 8.9 m, broad ledge 11.25 m, arched windows 12.4 to 16.4 m, small windows 18.3 to 19.8 m, roof edge 21.75 m
- Middle and width of every window and door on the front, porch 15.4 m wide, and the windows of both pieces of the side
- Roof house 10 m wide, top at 26.2 m if it stands 4 m behind the front
- Colours (red, green, blue of 255): stone on the front 200, 181, 136 on a photo with strong colours, at the side in dull light 156, 156, 145. The model gives 202, 193, 177 and 173, 167, 155 under its own sky; stone on the corners .560, .470, .315 linear

## Guessed

- The walls to the neighbours, on no photo: plain stone. The one to the north mostly disappears behind the next house
- The roof apart from its house, and how deep that house is
- How far the porch stands out: 1.15 m

## What lies round it (`ground.json`)

Slabs before the front, two flower beds beside the door, the lane along the wall. Within 60 m: the old city wall with its round towers 12 m to the south, the double gate, the car park before the front.

## What still differs

- The two flags before the door are not in the model, nor the iron fence along the lane and the plants
- Carving of the doors and the head of the middle window is simpler
- White window frames of 2011 or dark ones of 2015: the dark ones are built
