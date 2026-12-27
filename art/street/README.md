# Baku streets

Overview · [Sizes and triangle counts](Dimensions.md) · Photo comparisons · [Credits](SOURCES.md)

Load individual meshes from [Street.glb](Street.glb) by name. They overlap at the origin. [street.json](street.json) uses metres in Blender axes, +X right, +Y behind the object, +Z up. Convert a point to glTF with (x, z, −y). The front faces glTF +Z. Bounds include overhangs and buried posts. Height starts at the road. Each entry in lamps gives a point for a light. The file contains no light nodes. Use solid for collision eligibility and fit the collider to the base. A bounding box around a whole traffic arm would close the lane.

Place one red or green variant per signal. The arm reaches 5 m left from the right kerb with 5.3 m clear under the housing. The large direction board uses two posts, with the lower edge 3 m above the road. The lid has a 620 mm tread, an 850 mm frame and a narrow asphalt repair around it.

The twin avenue lamp is 9.5 m high. Place its bells across the street axis, at −Y and +Y. The single bell and utility lamps reach toward −Y. Glass globes have cut-out reflections around a visible bulb. Put LampWall against a wall at Y = 0, with the origin at its foot. For the two utility poles, run wires along X between the insulators. The kit includes the loose cable loops on each pole. Wire spans depend on street placement.

FenceIron, PlanterStone and RailTube repeat every 2 m along X. The planter leaves a 1 mm joint. Put the rail on its cap at z = 0.60 m. The bin between two posts belongs beside the planter at 28 May. Place the billboard, light box and kiosk with their faces toward −Y. The bus shelter opens toward −Y, with the 1.2 × 1.8 m poster on the end.

MetroSign is the dark wall letter at 28 May. Its origin sits on the wall at floor level. MetroArch is the Sahil stair entrance. The opening faces −Y. Cut the pavement between x = ±2.5 m and y = −4.4 to +5.5 m, measured from the centre of the footprint. The first landing is 0.25 m above pavement. Fifteen steps descend along +Y to −2 m. Keep the side walls solid. The stair view shows the opening with a temporary pavement. Scalloped paving belongs to the city ground layer. The arch and the bus shelter have open frames. This keeps the view through both structures clear.

Details shows the post, sign lettering, twin lamp, gold collar, lid, three adjoining fence spans, kiosk and stairwell. The aerial view and close-ups use separate cameras.

## Rebuild

From this directory, run the following with Pillow and Blender 5.3.1 installed.

```sh
python3 paint.py; python3 ads.py
for script in build check views; do
  /Applications/Blender.app/Contents/MacOS/Blender -b -t 4 --factory-startup --python-exit-code 1 -P "$script.py" || exit 1
done
python3 sheets.py
```

The check reloads the GLB, welds normal and UV seams for the topology test, and checks each connected shell for outward winding. The comparisons show a 1.75 m figure in daylight, with a camera 1.4 m high. Framing fits the near view and keeps its lens at 15 m. The sheets use cached Mapillary photos or reuse the cropped column in the checked-in sheets if the cache is absent. Render files and intermediate textures stay in target.
