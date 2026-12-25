# Seven more famous places

Buildings of Baku for Baku Drive, made in Blender by Python after photos: the Heydar Mosque, the Palace of Happiness, the president's office, the oil fund tower, the Pearl cafe, the Eastern Bazaar and the Green Theatre. Each model is one GLB in metres. The front looks to −Y, zero is the middle of the map outline, and z = 0 is the highest ground near the front.

Nothing here has been tried in Unreal. views/All.jpg shows all seven.

| File | What it is | Map ways it replaces | Size in m (width, depth, height) | Triangles | Materials |
|---|---|---|---|---|---|
| `HeydarMosque.glb` | Mosque with four minarets, on its raised square with two pools | 387570161, 387570160 | 166.4 × 145.0 × 75.2 | 71,293 | 4 |
| `HappinessPalace.glb` | Gothic town palace with a lantern on the roof | 387070885, 387070884 | 58.7 × 44.5 × 47.0 | 33,375 | 4 |
| `PresidentOffice.glb` | White office block on a foot of red granite | 152302601 | 94.5 × 34.3 × 53.0 | 56,150 | 2 |
| `SofazTower.glb` | Glass tower between four white posts, no name on it | 357399626 | 55.8 × 60.2 × 119.0 | 20,632 | 2 |
| `MirvariCafe.glb` | White concrete shell of eight petals on the boulevard | 318180621 | 23.4 × 25.9 × 9.1 | 7,344 | 2 |
| `ShargBazaar.glb` | Market under eight white ribbed domes, with its name on the gate | 384863335 | 103.0 × 107.3 × 30.0 | 40,513 | 3 |
| `GreenTheatre.glb` | Open-air theatre: bowl of green seats, stage and lattice bridge | 280424602 | 67.3 × 66.8 × 27.2 | 64,326 | 3 |

Heights are above z = 0. The numbers come from `check.py`.

## Build, check, look

Run from this folder:

```
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- SofazTower
python3 sites.py
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py -- SofazTower
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P views.py -- SofazEast
```

`sites.py` writes `places.json` for every GLB that is there. `python3 sites.py --corners SofazTower` prints the outline and the ground height at each corner. `check.py` without names checks all seven. It looks for faces that point inwards, faces without area, outlines that are not covered and roads that hit the model. `views.py` renders into `views/`, and puts the photo beside the render in `target/compare/` when the photo is on disk.

`base.py` loads the shared kit from `../north/kit.py` and `../places/stone.py`. Changing those changes these models too. It adds arched walls with real openings, arch rims and bars, turned shafts, cornices, smooth glass and a carved star pattern.

## Putting them in the city

- Use `places.json`: position, turn and the ways to take out.
- `HeydarMosque` brings its whole square, far over the map's outline of the house. Its grass bank falls to 9 m below zero, because the ground drops to the south and west. Behind it the ground rises about 5 m to the road.
- `PresidentOffice` stands on a steep slope. Its foot goes 11 m below zero instead of 3 m.
- `GreenTheatre` lies on a hill that rises 19 m from the stage to the top row. The seats follow that slope just above the radar's ground, so do not flatten the ground there. If the game's ground is higher than the radar's, grass will show between the seats.
- `ShargBazaar` leaves its rear yard open, because the map has service roads in it.
- `HappinessPalace` leaves way 387070882 to the map. It is mostly the neighbour's house.
- The mosque ground and the square come from a radar flight in 2000, before the mosque was built. Look at them in the game first.

## What is guessed

- `HeydarMosque`: heights were measured from one round photo (minarets 75 m, dome 48 m). Published numbers of 95 m and 55 m do not fit it. The back, the rear wing and the north terrace are guesses. The wall to the upper road is lower than in photos, because the game's ground is lower there.
- `HappinessPalace`: the rear and the yard sides. The statue on the gable was left out.
- `PresidentOffice`: the back and the roof. Windows were counted, heights follow from a storey of 2.95 m.
- `SofazTower`: height. The posts end at 110 m as the photos measure; 140 m is published. The gate and the side away from the avenue are partly guessed. The map draws the glass block smaller than photos show it.
- `MirvariCafe`: height (about 9 m), the room under the shell, and where the steps are. The tips and feet of the petals are the map's own points.
- `ShargBazaar`: the domes were placed by lines of sight from street photos of 2015. The photo positions are off by up to 50 m, so a dome may stand a few metres wrong. The white panels follow one photo from the renewal of 2022. The arcade along the street, the rear halls and the glass roof are guesses. The name is in plain letters, not in the drawn letters of the real gate.
- `GreenTheatre`: the wall below the stage on the sea side, the street side of the white house, the number of rows and the size of the stage.

## Not built

- The Huseyniyya mosque (way 152815646). Commons and Panoramax had no photo of it, and in the nine street photos of 2015 a billboard and a fence hide the plot. The map's own house stays.
- People, lamps, trees, stage sound boxes and company names.
