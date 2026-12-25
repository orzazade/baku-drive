# Palace of the Shirvanshahs (Şirvanşahlar sarayı)

The whole group from code, stone by stone: residence, Divankhana, tomb of the Shirvanshahs, mosque with its minaret, mausoleum of Seyid Yahya Bakuvi, the
gate of Murad, the baths, the courts and the walls round them. `palace.py` holds tomb, mosque, gates and low walls, `residence.py` the main palace,
`divankhana.py` the pavilion and its court, `grounds.py` terraces, paving, outer walls, mausoleum and baths, `parts.py` the pieces they share, `levels.py`
the heights, `hull.py` what cars bump into, `view.py` the eyes for the test pictures. The stone, vaults and stalactites come from `../kit/finestone.py`.

| | |
| --- | --- |
| Palace | 1,167,469 triangles, 7 materials, pictures up to 2048 px, 56.2 MB |
| Hull for cars (`ShirvanshahPalaceHit.glb`) | 2,256 triangles, 123 closed bodies. No car fits through a gate or an arch here (the widest is 1.95 m), so none is open |
| Build on a Linux laptop | 74 to 84 s, 1.6 GB of memory; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/palace/ShirvanshahPalace.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/palace/ShirvanshahPalace.glb hit=/tmp/palace/ShirvanshahPalaceHit.glb
nice blender -b --factory-startup --python-exit-code 1 -P view.py -- /tmp/palace/ShirvanshahPalace.glb /tmp/pictures street door corner back above sky=<some .hdr>
```

Names of parts after `out=` build only those (`tomb`, `mosque`, `murad`, `residence`, ...). `gpu=OPTIX` takes the corner shade from the graphics card for a
trial; the final file is made on the processor.

## What to take out of the map

The model stands for these OpenStreetMap ways; the game must not raise them again:

| Way | What it is |
| --- | --- |
| 299450006 | the wall round the palace |
| 299450008 | the grounds of the palace |
| 1311487151 | drawn as a house, but it is the narrow wing with galleries round the court of the Divankhana |
| 1311487140 | residence |
| 1311487144 | Divankhana |
| 299450764 | tomb of the Shirvanshahs |
| 299450765 | mosque |
| 1311487147 | remains of the Keyqubad mosque; the mausoleum stands beside them |

Inside the wall the model has its own paving, pool and lawn, so these must go too: footways 165508074, 177287593 and 299450763 (as far as they run inside),
the pool 299450759 and the grass 299450760.

## Place and levels

Origin, axes and turn are those of the first model in `first-outlines.json`: x east, y north, z up, metres, at (-789, -421.4, 7.8), turn 0.
Zero is the paving of the upper court. **The ground is not flat, and most of the palace lies below zero.** The heights come from a section drawing with
a scale bar and from six photographs whose cameras were solved with the plan; they agree to about 0.4 m.

| Place | Height |
| --- | --- |
| Upper court, court of the Divankhana | 0 |
| Paved corner north of the residence | +2.2 |
| Garden in the east / south court | -1.5 / -2.4 |
| Way under the terrace wall | -5.0 to -6.3 |
| Lower court with tomb and mosque | -7.0 |
| Ledge before the baths / their floor | -10.0 / -12.3 |

The land outside, for the map (`levels.py` has 23 points of it; `levels.height(x, y)` fills in between):

| Place | Height |
| --- | --- |
| Lane in the east, before the gate of Murad | -1.6 |
| North-east corner / north of the Divankhana | +1.6 to +2.0 / -0.6 to +1.4 |
| Lane along the terrace wall, from north to south | -1.9, -3.6, -4.8 |
| North gate / north-west corner | -5.8 / -7.9 |
| West of the baths | -9.4 |
| South lane, west to east | -8.0, -7.4, -6.8, -5.6, -4.2 |

Every wall goes on at least 3 m below these heights, so the land may be up to 3 m lower than given. It must not be higher than the courts.

## Where it leaves the first model, and why

The first model raised everything the map calls a building from one flat floor. Photographs, plan and section show:

- Its box was 79 x 79 m. The baths reach 26 m further west, the garden wall 15 m further east: x -65.3 to 54.9, y -44.9 to 41.7.
- Its top was 23.5 m on flat ground. Now the minaret ends at +15.2, 22.2 m over the lower court (known size: 22 m), and the residence at +9.7.
- Way 1311487151 was a closed block. It is one storey high (+4.1), with arches to the court.
- The corners of the residence's southern towers follow the measured plan, up to 0.9 m from the map. The hall of the mosque stands 1.1 m further
  east in the west wall. Elsewhere the walls stand on the lines of the map: the middle distance is 3.1 cm at the residence, 0.8 at the Divankhana,
  2.5 at the tomb, 2.2 at the mosque, and 64, 95, 91 and 74 % of each outline lie within 5 cm. `check.py` measures this again each time.

## Sizes

| | |
| --- | --- |
| Residence | parapet +9.7, portal +13.1 and 8.15 m wide, dome 8.0 m across |
| Divankhana | arcade 5.7 m over a 1.75 m floor, portal 11.2 m, dome 6.6 m across |
| Tomb | portal 8.3 m over the court, dome 6.7 m across, eight ribs |
| Mosque | 8.2 and 6.6 m high, domes 5.4 and 4.2 m across; shaft of the minaret 3.1 m, balcony 4.0 m |
| Gate of Murad | 8.35 m high, 4.05 m wide, two walls fall away behind it |
| Mausoleum | eight sides of 1.85 m, tip 9.3 m over the south court |

## Colour

Average of the same wall in photograph 279 (afternoon sun from the west) and in the render from the same spot, sRGB, then linear red against green and green against blue:

| Place | Photograph | Render |
| --- | --- | --- |
| Tomb, wall | 189 177 150 (1.16, 1.44) | 180 165 138 (1.21, 1.49) |
| Tomb, dome | 196 184 162 (1.16, 1.32) | 206 188 157 (1.22, 1.51) |
| Mosque, wall | 186 159 119 (1.41, 1.88) | 184 158 120 (1.40, 1.83) |
| Mosque, dome | 205 188 164 (1.21, 1.35) | 199 184 160 (1.19, 1.35) |
| Wall over the baths | 191 162 117 (1.44, 2.02) | 179 150 108 (1.48, 2.02) |
| Shaft of the minaret | 150 135 116 (1.25, 1.39) | 163 147 122 (1.26, 1.50) |

Six shades of stone sit in `parts.py` (`GOLD` to `NEW`), `TINT` shifts them for each kind of wall, `1.64` in `build.py` moves all stone at once.

## What stands around the palace, within 60 m

For the map; none of it is in the model. Read from the photographs and OpenStreetMap.

- North and west, the lane along the terrace wall: dark grey cobbles (about #6F6A64) with bands and kerbs of pale stone. Cars park close to the wall.
- Beyond that lane a garden: lawn, date palms, clipped round bushes, a path of pale and pink slabs, a low black iron fence between stone posts with ball
  tops. Black iron lamps with white globes, on posts and on brackets on the wall. Dark bins.
- North of the residence: pale stone slabs up to the wall, then cobbles.
- East, before the gate of Murad: cobbles with pale bands, parked cars, two- and three-storey houses of the same yellow stone across the lane; broad stone
  steps lead down to the south-east.
- South and west: narrow lanes with stone slabs, houses close to the wall, large trees that hang over the wall of the baths.
- Inside the walls, for whoever plants trees: two tall cypresses between tomb and mosque (about x -19, y -5), a row of full trees along the terrace (x -10,
  y 0 to 14), a palm, bushes, benches and a bed of red flowers in the east garden (x 45 to 53, y -15 to -5), one large tree by the south wall (x 8, y -36).
- Must not be there: high kerbs, asphalt, modern street lamps, traffic signs right at the walls, lawn against the outer walls, any other building inside
  the wall.

## What still differs

- The Divankhana's and the tomb's carving is of the right kind and density, but it is not the real pattern or the real text. The writing says nothing.
- The stalactites are rows of simple niches. The real ones are deeper, and hang in clusters.
- The door in the gate of Murad is a darker brown than in the photographs.
- The outside stair over the baths is narrower and more even than the real one, which is a broad block of worn stone.
- The low step in the paved corner north of the residence is missing.
- The baths are about right in size and layout; every wall there was not measured. The wooden stair down to them is missing.
- The land around was read from photographs (about 0.5 m). The map's own heights may differ; see "Place and levels".
