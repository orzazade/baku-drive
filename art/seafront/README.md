# Seafront kit

Run from this folder using Blender 5.3 and the system Python with Pillow.

```sh
blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py
blender -b -t 3 --factory-startup --python-exit-code 1 -P check.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P preview.py
python3 sheets.py
```

The 4 m and 15 m views use a camera 1.4 m above grade, measured from the front edge. The third view fits the whole piece. The figure is 1.75 m tall. The overview contains renders only. Comparison sheets use local references when present.

[Bounds](sizes.py) are in metres with Blender Z up. In the GLBs, Y points up and +Z faces out. Each node starts at its own origin. Load the meshes separately. They overlap if you display the whole kit at once.

## Shore.glb

Repeat SeaRail every 2 m along X. Each section has one central stone pier. Repeat SeaWall every 4 m at the quay edge with the cap at zero and water at −1.4 m. SeaSteps starts at the same edge and descends toward the water. Leave a 6 m gap for it. The posts on the rail, pergola and flagpole have 30 cm below grade.

BenchLong, BikeRack, PalmPlanter and Pergola stand on the pavement. Place a palm separately in the planter. Cafe includes four chairs. CafeParasol fits its centre. FlagPole needs 3.54 m of room to the right. Boat and Barge face forward with their waterlines at zero. The Barge needs 1.42 m of water.

## Map check

The canonical list is [seafront.json](seafront.json). The relative symlink `landmarks.json` lets citygen read it by filename. Pass only one copy. The current validator also expects every landmark to replace a building. Keep empty replacement lists for freestanding objects. Never remove a nearby house to satisfy that check.

The checker prefers placements from the live city, then a private trial, then [the recorded projections](anchors.json) from the dated extract. To refresh the projections, run `zsh -f trial.zsh` after build.py and before check.py. It needs the map session's built citygen and Astra manifests. It writes projected anchors into `target/trial/city.json` before reporting the missing house replacements. The checker compares their positions and angles to the manifest, then casts rays along the existing `../../target/city/city.json` streets. For just the house replacements use `zsh -f trial.zsh buildings` and the generated `target/buildings-landmarks.json`.

FunicularCar and FunicularTrack share a point on the lower straight and face uphill. The railheads sit at zero with 0.328 m of sleepers and steel below. The map must provide the track bed, pitch and repetitions. The manifest places a single level example beneath the car. YachtClub includes piles down to the seabed at −33 m. For that building the camera height is relative to the deck.

## Measured sizes

[Model sheet](measurements.md) lists the reimported bounds, slots, triangle counts and clearance checks. Heights include buried posts, submerged hulls and pier supports. Water and ground in the studio views are for scale. Neither is exported with LittleVenice.

The placement list contains 11 sites. Six replace OSM buildings. Citygen currently exits 1 for the other five because ParachuteTower, LittleVenice, FunicularCar, FunicularTrack and BahramGur stand on open ground, rails or water. The map loader needs to allow an empty replacement list to use these five. The shore kit contains no placement rules. The city session handles repeats and water.
