# Metro train

The purple train of the Baku metro, 81-765.B / 81-766.B ("Moskva" family, in Baku since 2018), outside and inside. This kind was chosen because it is new, runs on the lines today, and has
the most and best photos: from the front, from both sides, under the floor, in the saloon and in the cab. The other new one (81-760.B, white, grey and magenta) has far fewer.

    nice blender -b --factory-startup --python-exit-code 1 -P metro-train/build.py -- out=<dir>/MetroTrain.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-train/check.py -- <dir>/MetroTrain.glb
    nice blender -b --factory-startup -P metro-train/view.py -- <dir>/MetroTrain.glb <picture.jpg> eye=... to=... place=station cars=3

## Pieces

| Piece | Triangles | Size in m (length × width × height) |
|---|---|---|
| `HeadCar` | 221,076 | 20.57 × 3.00 × 3.50 |
| `MiddleCar` | 189,422 | 20.04 × 2.73 × 3.50 |
| `Bogie` | 9,474 | 3.24 × 2.88 × 0.73 |
| `Wheels` | 4,504 | 0.92 × 2.20 × 0.92 |
| `DoorLeft` | 1,092 | 0.82 × 0.09 × 2.08 |
| `DoorRight` | 1,092 | 0.82 × 0.09 × 2.08 |

- Axes: x along the train, the cab looks to +x; y to the left; z = 0 on top of the rail. The middle of a car, half way between its bogies, is x = 0.
- A train: `HeadCar` at 0, a `MiddleCar` every 20.04 m behind it, at the end a `HeadCar` turned by 180 degrees. Baku runs five cars. Half of the bellows belongs to each car; the ends fit corner on corner.
- `places.json`: doors, bogies, wheels, couplings, where people sit, stand and hold on, the driver's eye. A door is given shut; it opens as in the photos, first 6 cm outwards (`out`), then
  0.70 m along the outside of the wall (`slide`). `turn` 180 puts the same leaf into the other wall.
- `pieces.json`: size, triangles, materials, `hit` (boxes; the doorways are free, each leaf has its own box) and `lights` (every ceiling lamp with size, kelvin and lumen).

## Materials

`Paint`, `Plastic`, `Steel`, `Dark`, `Floor`, `Seat`, `Signs`, `Screen`, `Lamp`, `Glass`. Colours lie in the corners of the triangles (linear) and multiply the picture.

- `Glass` is one see-through sheet, seen from both sides. `Lamp` is the ceiling. `Screen` shines in the colours of its picture: displays, the strips beside the doors, the lamps of the nose.
- Head lamps: white in the picture. For the last car the game can paint the fields `LIT['white']` in signs.py red.
- Only what hangs under the car has shade painted into its corners.

## How it is made

`skin.py` cuts a wall with all its stripes, windows, doors and joints out of one bent sheet in one go: outlines lie one over the other, the last one decides. So there are no gaps and no faces on top of each
other, and every stripe has a sharp edge from any distance. `sizes.py` has the numbers, `shell.py` the outside, `saloon.py` the inside, `under.py` what is under the floor, `doors.py` the leaves, `signs.py` all
print and all displays, `look.py` materials and file.

The number of the cars (0481, 0482) is ours. The works' mark on the nose is a small bird of our own. The map and the lines over the doors are drawn by us from the names of the stations.

## Sizes

Known: see SOURCES.md. Measured on two side views, straightened with the four wheels: doors every 4.65 m, leaves 0.83 m, windows 1.44 × 0.88 m, the pale stripe from 1.97 to 2.07 m, 0.9 m between two bodies.
Thirteen corners of the finished model fall within 8 pixels of the same corners on a photo 1280 pixels wide.

## What still differs from the photos

- The paint is calmer: on the photos the doors and the nose throw back the red and blue light of the station more like a mirror.
- The ceiling between the lamps has slots, but not the small holes of the real panels.
- The driver's cab has desk, displays, gauges, buttons, phone, lever, brake valve, chair, switch cupboard and side doors. Missing: the drawer, the small boxes on the walls, the pedals; the chair is squarer than the real one.
- The bogies have frame, springs, axle boxes and motors in rough form; pipes and cables are few.
- The boxes on the roof are LIKELY only: few photos show the roof, none from straight above.
- The grain of the floor is finer than on the photos, and nothing is dirty or worn.
- No advertising. The posters with the rules and the stickers are our own drawings in the same places.

## The old train (81-717), not built

Fifteen free photos were looked at. None shows a blue one of Baku well: one small dark front at Bakmil (2014), and a green car of an older kind (2013). The 81-717 on the photos since 2017 were rebuilt with a new nose and
painted purple, or grey, white and magenta. Good to work from: "81-717M at Bakmil metro station.jpg" (front and side, purple) and "81-717 interior in Baku.jpg" (wood-coloured walls, cream benches), both on Wikimedia Commons, CC BY 4.0.
