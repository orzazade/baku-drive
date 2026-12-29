# World Business Center, Səməd Vurğun street 43

Folder `world-business-center/`, name `WorldBusinessCenter`. A cream stone tower of 20 floors behind the Winter Park house: on every floor the wall swells out like a wave, each corner has a round balcony, and a round glass storey with a pale green dome stands on the roof.

- Place: OpenStreetMap way 383798228, turn 341.2: the model's front (-y) looks to the south-south-east. It takes the place of that box. The outline covers the ring of the map by 0.85 (with the sign of the turn changed 0.69; the house is almost square).
- Zero is the pavement of the street; -6.4 in `at` is **estimated** from the land. The walls go down to -3.2 m.
- `Glazing` is every pane. No `Lamp`. No letters: no photo shows the sign.
- `ground.json` holds the pavement along the street.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/WorldBusinessCenter.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WorldBusinessCenter.glb hit=<dir>/WorldBusinessCenterHit.glb
      blender -b --factory-startup -P view.py -- <dir>/WorldBusinessCenter.glb <pictures> photo corner street shop back air sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` and `street` stand where the car with the camera stood in 2019.

## Sizes and where they come from

- Five street photographs were solved together with one set of sizes: middle error 1.7 pixels. The cameras were known already from the Winter Park house, which stands in the same pictures.
- Wall 28.0 by 26.2 m, one floor 3.16 m, 19 stone bands, the highest at 68.7 m, needle of the dome 85 m. The wave comes 2 m out, the balconies about 2.1 m. The list said 64 m: that was the floors only.
- The photographs put the tower about 2 to 4 m from its place on the map and turned by 4 degrees. It stands on the line of the map, like the road.

## What is seen and what is guessed

- Seen: the upper eleven floors of the south and west walls, the whole edge of the east wall from top to bottom, the roof with the round storey, the violet box, the shop with brown posts and a pale sloping roof at the street (from the side, small).
- Guessed: the order of the windows on the east wall (taken from the south wall; two windows of it are seen), the north wall, the shaft under the violet box, the three lowest floors on the south and west sides, the doors of the shop.

## Still wrong

- The glass of the round storey looks a little taller than in the photo.
- The fine joints of the stone are only in the picture of the stone, not cut.
- The step in the roof edge on the west side is simpler than the real one.
