# West side: eight models from photos

Buildings of the west of Baku for Baku Drive, made in Blender by Python. Each is one GLB in metres. The front looks to −Y, zero is the middle of the map outline, and z = 0 is the highest ground near the front. Every foot goes 3 m below that.

Nothing here has been tried in Unreal.

| File | What it is | Map ways it replaces | Size in m (width, depth, height) | Triangles | Materials |
|---|---|---|---|---|---|
| `ScienceAcademy.glb` | Academy of Sciences, with the arcade and towers | 170047092 | 92.0 × 74.1 × 51.5 | 61,750 | 3 |
| `ScienceLibrary.glb` | The Academy's library | 299437655 | 95.0 × 67.8 × 30.7 | 9,906 | 3 |
| `BakuStateUniversity.glb` | Main building and both side wings | 219972007, 149637600, 149637604 | 181.0 × 83.5 × 20.9 | 16,490 | 4 |
| `BakuStateUniversity2.glb` | North pair of tower blocks | 149637602, 149637583 | 89.8 × 85.4 × 34.1 | 24,942 | 4 |
| `BakuStateUniversity3.glb` | South block with the round hall | 149637605, 373060087 | 86.0 × 47.5 × 36.9 | 24,791 | 4 |
| `BusTerminal.glb` | International bus terminal | 1514065916, 283564693, 283564687 | 245.3 × 78.7 × 33.3 | 25,313 | 3 |
| `QafqazHotel.glb` | Hotel, no name on it | 219114202 | 76.6 × 35.2 × 70.1 | 37,188 | 2 |
| `ChocolateTower.glb` | Block of flats with the brown and cream picture, no name on it | 977133720 | 34.7 × 51.0 × 67.9 | 16,736 | 2 |

Heights are above z = 0. The numbers come from `check.py`.

## Build, check, look

Run from this folder:

```
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- BusTerminal
python3 sites.py
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py -- BusTerminal
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P views.py -- BusGate
```

`sites.py` writes `places.json` for every GLB that is there. `python3 sites.py --corners BusTerminal` prints the outline and the ground height at each corner. `check.py` looks for faces that point inwards, faces without area, outlines that are not covered and roads that hit the model. It needs `target/city-try/city.json`. `views.py` renders into `views/`, and puts the photo beside the render in `target/compare/` when the photo is on disk.

`base.py` loads the shared kit from `../heritage/old.py`, `../north/kit.py` and `../places/stone.py`. Changing those changes these models too.

## Putting them in the city

- Use `places.json`: position, turn and the ways to take out.
- `ScienceAcademy` looks east, to the park with the fountain. The ground differs by about 3 m around it. The fountain and the park are not in the model.
- `BusTerminal` stands on a slope. The ground at its corners goes from 1.2 m below zero to 6.3 m above it. A service road runs under the roof at the back, between the columns, and must stay free. The deck roads at the bus bays stay the map's.
- `QafqazHotel`: the ground at the corners goes from 1.1 m below zero to 0.9 m above it.
- There is no `things.json`. No street furniture or paving was made.

## What is guessed

- `ScienceAcademy`: the rear, the roofs and the parts of the ground floor hidden by trees. Heights were measured from one photo.
- `ScienceLibrary`: the west side to the avenue, the back and the roofs. The good photo shows the east side.
- `BakuStateUniversity`, `2` and `3`: the backs, the rear of the north pair and the relief on the south block.
- `BusTerminal`: the roof on columns at the back, the open floor, and the number and places of the doors.
- `QafqazHotel`: the back and the left end.
- `ChocolateTower`: one useful photo. It shows one long side and one end. The other long side and the other end repeat them. That the end with the picture looks south is a guess, and so are the ground floor and the heights, which come from counting storeys. If it turns out to look north, turn the model by 180 degrees.

## Not built

- Architecture university (way 371620312): no photo of the house was found.
- Botanical garden gate (garden way 152322861): 25 photos of the garden, none with the gate.
- Metro entrances 20 Yanvar, Elmlər Akademiyası and İnşaatçılar: one photo shows a piece of stair wall, which is too little to build from.
