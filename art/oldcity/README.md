# Inside the walls

All the pieces · [Sources](SOURCES.md)

Use [OldCity.json](OldCity.json) to select a node in [OldCity.glb](OldCity.glb). Each bay starts on the wall face at floor level. In the GLB, X points right, Y up and Z out. Leave 41 cm behind the face for window and shop recesses. Multiply base colour by linear vertex colour and use the packed occlusion, roughness and metal channels. Repeat the far maps over four bays and four upper storeys.

The measurements include recesses. Use `deep` in the table for projection into the lane. Mount the lantern foot 3.5 to 4 m up. The lamps have solid glass and need a separate light after dark.

Both directions of the 24 × 4 m lane use the same JSON. The scale figure in the comparison sheet stands 1.75 m tall. Cameras sit at 1.4 m. Street paving and the backing shell belong to the preview.

Rebuild here with Blender 5.3 and the system Python with Pillow. The scripts share the front kits' GLB writer, PNG codec, layout and far bake.

```sh
zsh -f run.zsh build.py
zsh -f run.zsh wall.py
zsh -f run.zsh places.py
zsh -f run.zsh check.py
zsh -f run.zsh views.py OldCity
zsh -f run.zsh views.py Wall
zsh -f run.zsh views.py Places
/usr/bin/python3 -B sheets.py OldCity Wall Places
```

The checks reopen the GLBs and test transforms, bounds, triangle winding against exported normals, indices, images and materials. They also test outward coverage of each house bay. Small decorative surfaces still need visual inspection.

## Ramparts

[Wall.glb](Wall.glb) and [Wall.json](Wall.json) use the centre of the foot. Point +Z out of the city. The measured heights include a 2 m skirt below street level. The table gives the height above ground. The nominal 1.8 m section excludes foliage. The walk sits at 6.22 m. Join the left side of WallEnd to a run.

Alternate the three runs at 4 m centres. The 40 m bend turns 26° about the outside stone face, 0.896 m from the centreline. Set the second leg 3 mm higher where the two walks overlap to avoid a black triangle from coplanar surfaces. See the walk, outside, inside and scale views.

## Multani and street props

Place [Caravanserai.glb](Caravanserai.glb) with [places.json](places.json). The origin is the centre of the mapped bounding box at ground height. The west entrance sits 3.58 m south of centre at the footpath on Qüllə Street. The roof outline follows all nine vertices of the mapped building. The portal rises 4.742 m above the street. Allow for 1.457 m of stone below it. The roof height, courtyard doors and furnishings are estimates. The open passage needs separate collision on its sides.

Scale comparisons show the portal at 4 and 15 m and each prop at the same distances. All four props pivot at the centre of the base.

| File | Placement | Dimensions and triangles |
|---|---|---|
| [Caravanserai.glb](Caravanserai.glb) | Replace OSM way 299450010 | Building |
| [StoneArch.glb](StoneArch.glb) | 3 m clear passage with a 40 cm pier on each side | Arch |
| [Fountain.glb](Fountain.glb) | Place the centre 36 cm out from the wall | Fountain |
| [Pots.glb](Pots.glb) | Three jars in one group | Jars |
| [CarpetRack.glb](CarpetRack.glb) | Keep both feet clear of the traffic lane | Rack |
