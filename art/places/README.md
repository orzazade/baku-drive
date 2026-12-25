# Central Baku landmarks

Overview of all twelve buildings · [Placements](places.json) · [References and estimates](SOURCES.md)

Each file contains a single mesh and node named after the file stem. The frame is centred on the ground footprint. Dimensions include steps, cornices and towers. The table gives measurements after glTF reimport in Blender 5.3.1.

| File | Width × depth × height (m) | Triangles | Materials |
|---|---|---:|---:|
| [Ismailiyya.glb](Ismailiyya.glb) | 42.97 × 58.37 × 26.47 | 42,317 | 3 |
| [CityHall.glb](CityHall.glb) | 79.05 × 68.67 × 38.06 | 34,751 | 3 |
| [Philharmonic.glb](Philharmonic.glb) | 63.60 × 97.47 × 26.54 | 43,008 | 3 |
| [NizamiMuseum.glb](NizamiMuseum.glb) | 46.67 × 47.29 × 20.44 | 22,326 | 4 |
| [OperaTheatre.glb](OperaTheatre.glb) | 34.63 × 57.66 × 22.67 | 19,694 | 3 |
| [DramaTheatre.glb](DramaTheatre.glb) | 40.05 × 76.33 × 25.35 | 20,610 | 3 |
| [ShirvanshahPalace.glb](ShirvanshahPalace.glb) | 78.95 × 78.78 × 23.48 | 39,507 | 2 |
| [MuhammadMosque.glb](MuhammadMosque.glb) | 12.44 × 8.82 × 18.90 | 6,399 | 2 |
| [JumaMosque.glb](JumaMosque.glb) | 22.65 × 22.48 × 21.57 | 21,273 | 3 |
| [SabunchuStation.glb](SabunchuStation.glb) | 47.56 × 16.31 × 21.93 | 21,098 | 3 |
| [StationHall.glb](StationHall.glb) | 134.28 × 53.12 × 34.81 | 30,873 | 3 |
| [TazaPirMosque.glb](TazaPirMosque.glb) | 28.57 × 30.76 × 32.99 | 44,803 | 4 |
| [GuliyevHouse.glb](GuliyevHouse.glb) | 16.12 × 23.93 × 13.51 | 52,965 | 3 |

## Rebuild and inspect

From this directory, with the repository's citygen release binary, the dated source files and the generated city available, run

```sh
blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py
zsh -f trial.zsh
blender -b -t 3 --factory-startup --python-exit-code 1 -P check.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P views.py
python3 -B sheets.py
```

Append `-- CityHall Ismailiyya` to a build or render command to process just those pieces. The four shared 1024 px images are embedded in the GLBs. Ashlar and plaster repeat every 5 m. Vertex colours tint the stone and darken its foot. The glass is opaque.

The private city in `target/city` supplies the ground heights and rotations. The checker casts rays along the shared city's roads, including both sides of a car and the edges of each lane at three heights. It repeats the test at a fixed height on slopes. It also compares the foot vertices against every surveyed corner and checks winding against the imported normals and exterior rays.

The Near and Street pictures in views use a 1.4 m eye height at 4 m and 15 m from the entry plane, with a 1.75 m figure. Plain filenames show the whole building. With local photo references in `target/photo/<name>.jpg`, run `python3 -B sheets.py --compare` to rebuild the private comparison strips. These photographs stay out of git.

## City integration

The private trial gives citygen a copy of the placement list named `landmarks.json`. The shared build needs to pass [places.json](places.json) and accept that filename in Landmark selection. The Unreal import loop needs to resolve these twelve meshes in `art/places`. Check ground contact on Istiglaliyyat and the palace lanes after loading the city. The previews use level paving.
