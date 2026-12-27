# Old railway station of 1884 (Tiflis station)

The long Moorish front on the station square, stone by stone, as it stands today: restored and clean. `station.py` holds the whole house, `build.py` writes it,
`check.py` proves it, `view.py` holds the eyes for the test pictures. The horseshoe windows, striped arches, stepped teeth and drain pipes come from
`../kit/moorish.py`.

| | |
| --- | --- |
| Station | 643,030 triangles, 9 materials, pictures up to 2048 px, 36.6 MB |
| Hull for cars (`RailwayStationHit.glb`) | 192 triangles. All doors are shut, so nothing is open |
| Build on a Linux laptop | 60 s, 1.0 GB of memory; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/rs/RailwayStation.glb
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P check.py -- /tmp/rs/RailwayStation.glb hit=/tmp/rs/RailwayStationHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/rs/RailwayStation.glb /tmp/pictures street door corner back above sky=<some .hdr>
```

For a trial add `quick` (no shade in the corners) or names of parts (`wings`, `left`, `right`, `middle`, `porch`, `annex`, `chimneys`).

## Read this first: the place in the game is another house

`RailwayStation` in `../first-outlines.json` (at 468.6, 1089.9, turn -18, 47 m long) is not this building. That spot belongs to the **Sabunchu station of
1926**, the electric railway's house, today the railway museum (OpenStreetMap ways 195589273 and 405712555). The station of 1884, which the list describes, stands
200 m further along the square, on the other side of the main hall. In the game it is five plain boxes.

| | |
| --- | --- |
| Place of this model | `at` 672.1, 1134.5 on the map, `turn` -47.1. The front looks south-east. The height was not measured: the neighbours stand at -13.8 and -14.3, put the front door on the square |
| Take out of the map | ways 249188770, 1374974685, 1374974686, 1374974687, 1374974688 |
| Origin | middle of the plan at the height of the square; x to the right of the front, y to the back |
| The old spot | needs its own model of the Sabunchu station, or the first model stays there under another name. It must not get this one |

Because the first outline is another house, its lines (47.6 x 16.3 m) do not apply. The right ones, from the map and from two photographs of 2016 and 2024
whose eyes were solved on the corners of the house:

| | |
| --- | --- |
| Length, depth | 87.1 m; 22.9 m with the end pavilions, 3 m more at the porch |
| Pavilions | outer 15 m at each end |
| Middle block | 23.2 m wide, two corner towers inside it, 5.3 m each |
| Wings | cornice 11.2 m, teeth 12.35 m |
| Pavilions | cornice 13.7 m, corner teeth 15.2 m; raised bay 15.1 m and 16.6 m |
| Tower heads, big dome | 17.2 m; 23.1 m without the mast |
| Big doors | 8.6 m |

Two photographs agree within 0.2 m on most points, within 0.35 m on the dome.

**Who built it.** The railway's own history and the newspapers give 1883-1884 and an architect Vasilyev. For the name Bruni, which one also hears, no source
was found. Nothing here depends on it.

## What changed in round 2

Place, turn, zero and heights are as before.

- **Glass.** The windows were pale grey-green and blue. On the photograph of 2024 they are nearly black, so the red-brown frames stand out. Now they do here too (`../kit/darkpanes.py`).
- **The foot.** It was dark grey stone, as before the repair. Since 2017 it is sand-coloured like the wall.
- **Stone.** A little warmer, a third less stained.
- **Life.** Names over two shop doors (TELEFON EVİ, ƏTİR DÜNYASI, invented), five boxes of air conditioners at the foot of the wings, green in both planters. All where the photograph of 2024 has such things. `life()` in `station.py`.
- **The ground.** `ground.py` writes `ground.json`: pavement at the wall, the square laid anew in autumn 2024, seven beds (outlines by OpenStreetMap), 29 trees.

Average colour in the picture, 0 to 255, pavilion in the sun: photograph 218 208 194, round 1 176 167 159. The telephone lifts bright stone, so only the tint was followed.

What still differs: the scales of the big dome are finer and duller on the photograph. The low white walls round the new beds and the real, thinner young trees are not there.

## Colours, measured

Light is counted from 0 to 1 (linear). The photograph of 2024 is a telephone picture that brightens stone, so the relations count more than the numbers.

| | Photograph 2024 | Model, same eye and same sun |
| --- | --- | --- |
| Wing, sunlit wall | .507 .457 .408 | .324 .290 .259 |
| Cornice | .561 .507 .438 | .322 .285 .252 |
| Porch | .607 .522 .441 | .474 .406 .340 |
| Dome, metal scales | .480 .508 .580 | .417 .427 .471 |
| Big door | .052 .046 .048 | .051 .044 .046 |

The tint is the same (red to blue 1.24 against 1.25 on the wall, 1.28 on both cornices); the model is about a third darker in this light, as the telephone lifts bright stone.
The colours in the file: light stone .665 .585 .470, sand stone .470 .382 .280, foot .400 .345 .270.

## Around it, up to 60 m

From photographs of 2014, 2016, 2024, 2025 and 2026.

- **Before the front** 4 to 6 m of flat pavement, grey and beige slabs in stripes and herringbone (.38, .32, .27), then a low kerb of grey stone.
- **The square** is wide asphalt (.30, .28, .28) with white lines and a yellow line for the buses. City buses stand there, purple and red. By 2026 a part of it
  is planted: young trees, clipped hedges, low white walls that serve as benches. The newest pictures show it, the older ones a plain car park.
- **At the steps** are two stone planters with low shrubs. They and their plants belong to the model.
- **At the left end** (south-west) the main hall of 1977 touches the house, its grey metal corner stands 9 m further back. See `../station-hall/`.
- **At the right end** (north-east) a passage with a roof leads to the platforms.
- **Behind** lie the platforms, about 4.3 m higher than the square, pale paving, tracks, masts and wires. The back of the model stands on that height; if the game has
  no platforms there, the ground must be raised, else you look at a plain stone foot 4.3 m high.
- **Lamps**: tall grey masts along the square, small floodlights at the foot of the wall.
- **Must not be there**: no house on the square within 60 m of the front, no lawn right at the wall, no second row of trees before the door.

## Left out or guessed

- Flags, wires and real shop names are left out.
- A metal porch at the north-east annex is on photographs of 2016 and gone on the one of 2026. Left out.
- The back is seen only from far away and at a slant. Its rhythm follows the front, simpler; the size of its windows is LIKELY, not measured.
- The stair at the north-east end is on two photographs; its landing at platform height is measured to about 0.3 m.
- The room pictures behind the panes are painted, no window is see-through.
