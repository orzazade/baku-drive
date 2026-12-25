# Heydar Mosque (Heydər məscidi)

The mosque of 2014 by the ring road in the north: four fluted minarets, the great ribbed dome, the tall portal over its stairs, the small hall with its own
dome, the terrace they stand on. `building.py` puts everything in its place, `parts.py` holds the pieces (piers, arches, windows, screens, balconies),
`textures.py` makes the pictures, `hull.py` what cars bump into, `view.py` the eyes for the test pictures. Star patterns come from `../kit/girih.py`,
lofted and turned stone from `../kit/mosque.py`.

| | |
| --- | --- |
| Mosque | 911,509 triangles, 10 materials, pictures up to 2048 px, 58.2 MB |
| Hull for cars (`HeydarMosqueHit.glb`) | 2,408 triangles. The stairs are a ramp, the arches over the terrace are open |
| Build on a Linux laptop | 2 min 11 s to 2 min 35 s on the processor, 1.4 GB of memory; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/heydar/out/HeydarMosque.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/heydar/out/HeydarMosque.glb hit=/tmp/heydar/out/HeydarMosqueHit.glb
nice blender -b -t 5 --factory-startup -P view.py -- /tmp/heydar/out/HeydarMosque.glb /tmp/pictures photo street door porch hall corner back side above sky=<some .hdr>
```

Names of parts after `out=` build only those (`terrace stairs porch portal towers body dome hall`). `gpu=OPTIX` takes the corner shade from the graphics
card for a trial; the final file is made on the processor.

## Place and levels

Place and turn of the first model stay (`first-outlines.json`). The front looks to -y. The axis of the mosque (portal, great dome) is at x = -18, the small hall
stands to the right of it. The map is right about where the mosque stands.

**The ground is not flat.** Zero is the square before the stairs. Everything that touches the ground goes on 3.2 m below zero as a wall. The land outside must be:

| Place | Height |
| --- | --- |
| Square before the front (y below -13), as far as the pools | 0 |
| Left side, x below -40, from the front to y = 13 | 0, rising to about +1 towards the back |
| Right side, x above 36, up to y = 9 | 0 |
| Behind the mosque, y above 21: road and pavement | about +4.4, level with the terrace |
| Terrace round the mosque (part of the model) | +4.2 |

The height behind is estimated from photographs of the road, not measured. The slope between square and road lies left and right of the terrace.

## Where it leaves the first model, and why

The sizes come from one photograph solved as a camera (`Haydar_Mescidi.jpg` on Commons, 15 marks on the four minarets, mean error 2.2 px, eye 1.6 m over the
square), with the 72 m the president's office gives for the minarets as a check: solved are 71 m over the terrace, 75.3 m over the square.

| | First model | Now |
| --- | --- | --- |
| Minarets, distance across / along | 28.6 / 27.1 m | 32.0 / 26.0 m |
| Right end of the small hall | 35.6 to 36.1 | 32.4 (cornice 32.8) |
| Portal over the square | - | 24.2 m |
| Main cornice over the square | - | 18.1 m |
| Great dome / small dome, top over the square | - | 49.1 / 37 m |
| Half-round apse on the left | there | gone: no photograph shows one |
| Stairs, two stone houses beside them, two escalators with glass hoods | - | there |

Outer lines now (low x, high x, low y, high y): all heights -39.76, 35.56, -36.33, 20.56; walls at 9 to 12 m -36.69, 32.77, -21.42, 20.07; minarets at 57 to
60 m -36.0, 0.0, -12.2, 17.8.

## What to take out of the map

The model stands for these OpenStreetMap ways; the game must not raise them again:

| Way | What it is |
| --- | --- |
| 387570161 | the mosque |
| 387570160 | the great dome, drawn as a part of six levels |
| 1312434907, 1312434909 | parts of the building |

## What stands around it, within 60 m (for the map)

- Square: large, very pale, almost white stone slabs in front and on the left, colour (.62, .60, .55) in linear light. No lawn against the walls.
- Two shallow pools with turquoise floors, pale stone rims and a narrow strip of grass: one before the stairs, about 31 x 16 m (OSM 387570150), one on the
  left, about 17 x 31 m (OSM 387570151).
- Behind: a road of dark asphalt that climbs along the back, grey kerb, pavement of small grey-blue stones, a low wall of pale stone (OSM 1312434908). A
  ramp comes down from it to the square between low balustrades of pierced stone, like the one on the terrace.
- Fence round the grounds: OSM 387570149. Black lamp posts with two curled arms and bell-shaped lamps along the road and round the square.
- Towards the city lawns with olive trees. To the right, across a roundabout with a grass island, the four-storey mourning house in the same pale stone.
- Must not be there: trees or hedges against the terrace, parked cars on the square, houses closer than the road.

## Colour

Compared by numbers, sRGB and in brackets red over green and green over blue in linear light:

| Place | Photograph | Render |
| --- | --- | --- |
| Shaft of a minaret, grey sky | 121 114 98 (1.14, 1.35) | 166 157 144 (1.13, 1.16) |
| Terrace wall, grey sky | 144 132 107 (1.22, 1.55) | 183 172 152 (1.14, 1.32) |
| Stairs, grey sky | 113 101 81 (1.25, 1.47) | 146 138 124 (1.12, 1.25) |
| Sunlit wall / terrace in the light of the game | (1.21 to 1.28, 1.53 to 1.70) | 209 189 153 (1.26, 1.59) |

The first three were rendered under a blue sky, the photograph was taken under a grey one, so there the render is a little cooler.

The stone is warm and even, a few courses greyer, a few yellower; dust lies on what looks up, soot in the corners, dark runs under the balconies.

## Writing

Only the sign over the door can be read in the photographs: "HEYDƏR MƏSCİDİ". It is there. The carved bands with Arabic letters round the portal cannot be read from any photograph
we may use, so they are plain bands of leaves, on purpose. Please do not add writing there.

## What still differs

- The inside is not built: dark glass and a closed door.
- The carving is our own drawing in the same places and of the same kind (stars of eight and twelve points, leaves), not a copy line for line.
- The back and the left side are seen in few photographs; their windows follow the rhythm of the front.
- The real portal has more layers of small stalactites under its arch; ours has a scalloped edge and a carved underside.
