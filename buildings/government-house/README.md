# Government House of Baku

Laid stone by stone from code. `house.py` is the building, `textures.py` the pictures of the stone,
`view.py` the eyes for the test pictures, `check.py` its numbers for the proof. The shared code is in `../kit` (see its README). Sources and licences: `SOURCES.md`.

| | |
| --- | --- |
| House | 783,000 triangles, 6 materials, pictures up to 2048 px, 58.5 MB |
| Hull for cars (`GovernmentHouseHit.glb`) | 660 triangles, closed, stairs are ramps, nothing thinner than half a metre |
| Build on a Linux laptop | about 2 min 20 s, 1.3 GB of memory; the same file every time on one machine |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/house/GovernmentHouse.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/house/GovernmentHouse.glb hit=/tmp/house/GovernmentHouseHit.glb
nice blender -b --factory-startup --python-exit-code 1 -P view.py -- /tmp/house/GovernmentHouse.glb /tmp/pictures driver gate arcade back hill sky=<some .hdr>
```

The first command writes the house and the hull side by side. The second stops with 1 if anything is wrong. A trial build with
`gpu=OPTIX` takes the corner shade from the graphics card; the final file is always made on the processor.

## How the sizes were found

x runs along the avenue front, y to the back, z up, zero in the middle of the plan, metres. The cameras of four photographs were solved, and
`view.py` keeps them (`front`, `gate`, `tower`, `back`), so a render can lie next to its photograph. Floors, arches and windows were measured there.
How deep the galleries are, and which corner is open, follows from where the sky shows through both front towers.
The outer lines are those of the first model; `check.py` holds them to 5 cm.

## Colour

Sunlit stone, average, linear, red against green and blue against green:

| Photograph | Photo | Render |
| --- | --- | --- |
| Evening, front (terrace wall) | 1.40 / 0.68 | 1.38 / 0.70 |
| Noon, west (tower wall) | 1.17 / 0.82 | 1.26 / 0.75 |
| Back, from above (foot) | 1.30 / 0.70 | 1.33 / 0.70 |

The cameras do not agree on what white is, so the stone sits between them. `WARM` in `kit/mason.py` moves all stone at once.

## What still differs from the photographs

- The vaults in the open corners of the arcades are plain beams here.
- The top of the tribune has rounded steps in the photographs, a flat pyramid here.
- The east side was not compared with a photograph; it mirrors the west side.
- It has not been looked at in Unreal yet.
