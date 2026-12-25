# Building a Baku Drive kit

Start with the current model brief. Each helper owns a separate folder under art.
Run Blender from that folder and resolve input and output paths relative to your own script.

## Start small

1. Make one piece. Match a photo at driver height before making variants.
2. Use [promenade.py](promenade.py) for the small Object builder. It has face, box, tube, lathe and finish.
   Import the class from this folder. Keep the new geometry, names, textures and exports in your folder.
   Other build scripts can clear Blender on import or run an entire export.
3. Use one mesh per item. Merge its small details into that mesh. Bake positions directly into the vertices.
   Use metres, Z up, front towards −Y. The GLB exporter maps that to +Y up and +Z facing out.
   Centre a prop at ground level. For a bay use the middle of the bare wall at the floor.
4. Give the object and mesh the same unique letters-only name. Keep translation and rotation zero and scale one.
   Use the same name every time. Dots and spaces can change Unreal's material slot names.
5. Put all the independent pieces at zero. Export those selected meshes to one GLB.
   A separate preview script can place copies for the camera. Overlap in the raw kit is intentional.
   See the export loop in [build.py](build.py) and the [Nizami sizes](README.md).
6. Give citygen the width and floor height in metres. The original bays are 2.8 m wide.
   Shop height is 4.4 m, upper floor 3.85 m, top edge 0.86 m. Keep rails and sills outside the wall.

## Surfaces

- [palette.py](palette.py) paints a 4 by 4 atlas of 512 px swatches. Pad each edge and inset UVs.
  Convert sRGB paint values to linear before assigning Blender colour pixels.
- [landmarks.py](landmarks.py) adds pores and chips to stone. Differentiate the height field,
  normalise (−dx, −dy, 1), then map from −1…1 to 0…1. Use Non-Color and a tangent Normal Map node.
  Keep swatch borders out of the gradient. Save and pack the images before GLB export.
- Use square 1024, 2048 or 4096 px images. Our 1536 px maps needed stretching on import.
  Both Old City landmarks now use 2048 px colour and relief. Check dimensions again after reimport.
- Use opaque panes with a dark interior or painted reflection. The loader drops BLEND panes.
  Share textures across pieces. Keep at most four slots per piece. Check the current brief for MASK and glow.
- For larger curtain walls, [skyline.py](skyline.py) assigns one UV tile per quad and batches surfaces
  into glass, trim and stone. Write a complete GLB in a staging folder and replace its destination atomically.

## Checks before handoff

Run these from the new kit folder, substituting its script names.

```sh
blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py
blender -b -t 3 --factory-startup --python-exit-code 1 -P check.py
blender -b -t 4 --factory-startup --python-exit-code 1 -P preview.py
```

- Reopen the GLB in a fresh scene. Check names, node transforms, bounds, UVs, texture dimensions,
  triangle counts, material slots, winding, loose vertices and zero-area faces. Inspect both sides.
  See [check.py](check.py) for repeat widths and [check_skyline.py](check_skyline.py) for road rays.
- Render adjacent repeats and corners. Match the driver's eye height and compare against real photos.
  Check the uphill and downhill ends. A single level sill can leave doors hanging over the pavement.
- Test service lanes too. The first mall and university walls blocked access roads. Check both sides of
  a car at several heights. For openings, test both clearance and the solid piers surrounding them.
- Record references, author, licence and estimates in your own SOURCES.md. Keep credentials and photos out of git.
- Write down the GLB and placement filenames, measurements, a preview and the weak spots. Materials, collision and performance are judged in the actual game.
