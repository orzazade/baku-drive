# Deniz Mall

The shopping centre with the eight white shells on the seafront promenade (Chapman Taylor, opened in March 2020; on the map "Dəniz Mall",
in older papers Caspian Waterfront). It is built the way it stood in **February to May 2024**, the newest photographs from close by; a view
from the hill of August 2025 shows no change.

| | |
| --- | --- |
| Files | `DenizMall.glb` (19.1 MB), `DenizMallHit.glb` (what cars bump into, 864 triangles) |
| Triangles, materials, pictures | 358,930, 9, 17 |
| Build | about 18 s with 5 threads, 0.7 GB |
| Size | 176 m from tip to tip, 38.7 m high at the tips, 43 m on the ridges, 70.9 m at the cap of the tower |
| Zero | the paving round the house |
| Replaces | OpenStreetMap way 732972138 |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=DenizMall.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P check.py -- DenizMall.glb hit=DenizMallHit.glb
blender -b --factory-startup -P view.py -- DenizMall.glb <folder> hill feb walk street door above samples=40
```

`shape.py` holds all sizes, `shells.py` the white shells, `fronts.py` the leaning glass and the white legs, `podium.py` the dark foot with its
arches, stairs and terrace, `tower.py` the glass bud with the red sheets and white sails, `hull.py` what cars bump into, `textures.py` makes the
pictures. Sources and licences: `SOURCES.md`.

## Where the first model was wrong

The place (`at` -431.8, -1305.3) and the turn (120) stay. The first model had its eight tips **22.4 degrees off**: where a tip should be it had a
valley. The outline on the map is an even star of eight; its tips point to compass 7.6, 52.6, 97.6 and so on (miss 0.6 m), and three photographs
say the same. The turn of 22.4 degrees is built into the model, so **the map keeps `turn` 120**.

| | first model | now |
| --- | --- | --- |
| Tips, from the middle | about 90 m | 88.2 m |
| Valleys, from the middle | | 63.7 m |
| Highest point | 67.2 m | 70.9 m |

The outer lines therefore differ from `first-outlines.json` by several metres. `check.py` holds the corners of the map outline instead, and the new
outer lines in `lines.json`.

## The four sides

The axes: x to the right of the front, y to the back. The land side looks to (0.38, -0.92), the open sea lies towards (-0.38, 0.92), the bay with
the stepped quay towards (0.92, 0.38), the promenade towards the old town on the other side.

- Four long dark metal slopes, one on each of these sides, each with a flat arch 100 m wide and 10 m high. Behind the arch are shop windows.
- Four corners with a stair of 10 m width up to the terrace doors at 9.6 m.
- The terrace lies at 12.5 m. On it stand eight leaning glass fronts and eight white legs that carry the shells.
- 39 red sun roofs of the restaurants on the side of the bay.

## Sizes and how they were found

The cameras of six photographs were solved together with the shape (mean miss 1 to 1.8 pixels of 1920). The scale comes from the map outline.
Two photographs carry their own position; they agree within 30 m. Heights are good to about 1.4 m. Written sources say "up to 70 m".

| | |
| --- | --- |
| Tips of the shells | 38.6 m above the paving |
| Valleys at the edge | 26 m |
| Terrace | 12.5 m |
| Arches | 100 m wide, crown 10 m, ends 4.4 m |
| Cap of the tower | 70.9 m |

## Decided here

- The **glass is closed**; the panes carry pictures of rooms and are half metal, so the engine mirrors the surroundings in them.
- Shop names, posters and lit signs are left out.
- The side towards the open sea and the terrace corners behind the shells are on no photograph from close by. They repeat the other sides, as the
  building does everywhere it can be seen.
- The pit with machines on the terrace corner towards the sea is seen from the hill only; its louvres are simplified.
- Two white posts in front of every shop arch, seen on two arches, stand in all four.

## What lies within 60 m

Metres in the axes of the model. Nothing of this is in the file.

- **Free room**: the house reaches 88.3 m from the middle at the tips and about 85 m at the corners of the foot. Keep a circle of 90 m free of trees,
  lamps and kerbs. The shells hang over the paving; cars fit under the arches as far as the shop windows, 63.6 m from the middle.
- **Ground**: flat at 0.0 all round, up to about 97 m from the middle. The model has no paving of its own; walls go 3.2 m below zero.
- **Paving**: pale grey stone slabs round the whole house. The walk on the map (way 186930645) runs round it about 97 m from the middle:
  (-52, -111), (-39, -102), (-56, -71), (-97, 24), (-91, 39), (29, 93), (49, 84), (114, -59).
- **Water**: about 2.1 m below the paving. The edge on the bay side runs from (114, -24) to (69, 90), then (79, 94), (66, 129). Between the walk and
  the water lies a quay with long steps, dark and pale by turns, going down to the water.
- **Land side** (y below -90): a pale paved square with a few small round lawns, then the road and a car park (way 1069072821).
  Lawn at (-36, -129) to (-29, -120).
- **Towards the old town**: the promenade, about 1.6 m lower than the paving here, with a white stone balustrade along the water.
- **Trees**: none within 100 m except a few young ones on the square on the land side.
- **Must not be there**: the grey block that the map draws from way 732972138, and any street over the quay.
