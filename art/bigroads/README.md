# What stands on the big roads

Tall steel lamps, the crash rail and the concrete walls between the two directions of Baku's ring road and avenues, copied from street photos.
Lamps · rails and walls · ring road · ring road by the south hill · Moscow Avenue · Sumqayit road

All shapes are in [BigRoads.glb](BigRoads.glb) by name and lie over each other at the origin. Sizes, triangles and the points of light are in [bigroads.json](bigroads.json): metres, +X right, +Y behind, +Z up, the front looks to -Y, zero is the ground. Everything goes 0.3 to 0.5 m into the ground, so a slope leaves no gap.

| Shape | What it is | Triangles |
|---|---|---|
| LampRoadOne | 11 m, one arm of 1.35 m to the front. Ring road, Sumqayit road, outer side of Ziya Bunyadov Avenue | 146 |
| LampRoadTwo | 11 m, two flat ovals close to the pole. Shore road, airport end of Heydar Aliyev Avenue, middle of Ziya Bunyadov Avenue | 328 |
| LampRoadTee | 11 m, two arms of 1.5 m. Middle of the ring road at the south hill and of parts of the Sumqayit road | 208 |
| LampRoadFour | 9.6 m, dark, four bells and a crescent. Moscow Avenue | 1,204 |
| CrashRail | 4 m of steel rail, posts every 2 m, 0.75 m high, the face to the front | 108 |
| CrashRailEndA, CrashRailEndB | joins a rail at its +X end (A) or its -X end (B) and turns away from the road | 148 |
| CrashWall, CrashWallEnd | 4 m of concrete wall with two faces, 0.9 m high; the end slopes down over 2 m from x = 0 | 28 |
| MedianWall | 4 m of the 0.6 m wall that holds a filled strip. Its back is at y = 0 | 20 |
| MedianPaved, MedianGreen | the filling behind it, from y = 0 to 2 m; stretch it in Y to the width | 12 |

Which road has what, with the photo ids: [mapdata/bigroads.json](../../mapdata/bigroads.json). `tools/citygen/src/bigroads.rs` places it. Names that begin with Crash and Median are solid boxes in the game, Lamp is a solid post (`tools/unreal_city.py`).

Guessed: the heights of the lamps (10 to 12 m beside lorries on the photos), the ends of the rail and of the wall (no photo shows one from near), the back of the four-bell lamp.
No model yet: the noise wall on the ring road at y 1800 to 2100, the round bushes on Moscow Avenue, the stone and iron fences above the underpasses, the white rail on the sea side of the shore road.

## Build

From this folder, with Blender 5.3 and no pictures needed (the two grey patterns are made by the script):

```sh
for s in build check views; do /Applications/Blender.app/Contents/MacOS/Blender -b -t 4 --factory-startup --python-exit-code 1 -P $s.py || exit 1; done
```

`check` reads the file again: every shell closed, faces outward, few triangles, sizes as written. Photos: Mapillary, CC BY-SA 4.0, only looked at, none is in here.
