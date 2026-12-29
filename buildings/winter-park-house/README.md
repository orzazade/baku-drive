# The stone house at the Winter Park, Füzuli street

Folder `winter-park-house/`, name `WinterParkHouse`. An extra house, not on the list of 24. Two houses that OpenStreetMap draws as one: on the corner of Səməd Vurğun street a tower of 17 by 32 m with a round-windowed turret in each corner, silver domes on the turrets and a great one on the square block behind them; beside it, across a narrow yard, a long house of 98 m with two rows of giant glazed arches over a walk with pairs of columns. Its middle part stands a little forward: four stacks of bow windows, a giant arch under an ornament, and a silver dome.

- Place: OpenStreetMap way 383798239, turn 341.0: the model's front (-y) looks to the south-south-east, to the park. It takes the place of that box. The outline covers the ring of the map by 0.86 (with the sign of the turn changed 0.15).
- Zero is the pavement; -8.9 in `at` is **estimated** from the land. The walls go down to -3.2 m.
- `Glazing` is every pane. No `Lamp`.
- `ground.json` holds the pavement before the house.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/WinterParkHouse.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/WinterParkHouse.glb hit=<dir>/WinterParkHouseHit.glb
      blender -b --factory-startup -P view.py -- <dir>/WinterParkHouse.glb <pictures> photo corner park drive front back air sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo`, `corner` and `park` stand where the car with the camera stood in 2019.

## Sizes and where they come from

- Eight street photographs were solved together with one set of sizes: middle error 2.5 pixels. The long house came out mirrored about its middle by itself, 97.5 m long; the map says 98.
- Tower: 16.6 m wide, 31.9 m deep, wall top 41.5 m, turrets 51.2 m, needle of the great dome 61.2 m; one floor 3.57 m, five arches of 3.09 m. Long house: eaves 30.1 m, middle 34.7 m, ornament 39.1 m, dome 44 m; one floor 2.86 m. Good to about 30 cm.
- The photographs put the whole house 5 m nearer to the road than the map does. It stands on the line of the map, because the road in the game comes from the same map.

## What is seen and what is guessed

- Seen: both fronts to the street, the west end, the upper west side of the tower, the roofs. The east side of the tower only at a very flat angle: the order of its windows is right, their widths are guessed.
- Guessed: the backs, the shops behind the columns, the lower west side of the tower, what stands in the yard between the two houses.

## Still wrong

- In 2019 the tall windows of the tower were pasted over with an advertisement for a coffee shop to come. The model has plain glass.
- The carved garlands between the arches are only a few round knobs, the lattice of the loggias a few dark squares.
- The air conditioners on the walls are left out.
