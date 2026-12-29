# Tea tin

From this directory, run

```
nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=TeaTin.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- TeaTin.glb
```

In Blender coordinates the closed tin spans 250 × 170 × 120 mm, front towards −Y. Place TeaTin at ground level. Preserve the relative transforms of the three meshes. Rotate TeaTinLid around local X from 0 to −106° to open it. Its origin lies on the back hinge. TeaTinLetter is a single folded sheet that can be picked up separately. Its four layers have thickness. The mission supplies the letter text.

PrintedTin uses one shared pair of 1024 × 1024 maps. The artwork, wear and dust are drawn in printwork.py. There are no external images.
