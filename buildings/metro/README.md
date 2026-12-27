# The metro from inside: shared parts, and Nizami station

`build.py` makes one file, Metro.glb, with one mesh per piece. `station.json` says where the pieces of Nizami stand, `pieces.json` what each piece is. Sources: SOURCES.md.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    python3 metro/nizami_station.py                      # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro/check.py -- <dir>/Metro.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb out.jpg eye=66.4,0,1.65 to=80,0,1.65 wide=66.7

`build.py` also takes `only=Name,Name`, `table=<file>` (instead of pieces.json) and `keep=<folder>`, which keeps the drawn pictures for the next build. The checksum of the file is the same with and without it.

x runs along the track, y to the left, z up, z = 0 is the floor of the platform. Nizami lies from x = 0 to 102, the escalators go up towards -x.

## Files

| File | What it makes |
|---|---|
| core.py | the ten materials and their pictures, bent sheets, lamps, the writer of the .glb |
| track.py | Track, Tunnel, TunnelMouth (and -Left), TunnelEnd, PlatformEdge, TrackWall, TrackWallStone |
| escalator.py | EscalatorFoot, EscalatorMiddle, EscalatorHead, EscalatorStep, Handrail, EscalatorTorch |
| furniture.py | gates, cash desk, machine, clock, benches, signs, map, pictures, bins, doors, booth, rails |
| posters.py | the sheet with everything printed: map of the lines, signs, screens, posters, the tall mosaic |
| scenes.py, mosaic.py | our 18 scenes, cut into stones of 14 mm; the panels with their names |
| nizami.py, nizami_ends.py, nizami_top.py | the station itself |
| nizami_station.py, nizami_goods.py | write station.json |
| stations.py, laying.py | help for the stations in their own folders |
| steel.py | steel tunnel, turnstiles, rails, cell and the speckled granite of the stations renewed since 2008 (Sahil, İçərişəhər) |
| linemap.py | map of the lines as straps on the wall behind the track, with the name over it |
| deep_check.py | what the checks of Sahil and İçərişəhər add: the way in against the map, art and light in their places, sharpness of pictures within reach |
| shallow.py, shallow_check.py | what the stations close under the street share: stairs, low hall, end walls for a narrow platform; where the check looks from |

## For the game

- **Lamps.** `lights` in pieces.json: middle, size, kelvin, lumen, and `look`, the way the light goes (down if it is missing). In the gold shells one light stands for five bulbs in a row (`lamps: 5`). The lamps themselves have the material `Lamp`.
- **Escalators.** The steps are not in the pieces. `escalators` in station.json gives start and lanes, `path` in pieces.json the line of the steps (x, z). One EscalatorStep every 40.5 cm along the path.
- **Doors.** `doors` in station.json: name, middle of the sill, `turn` (the way one looks when one walks from the street to the trains), width, height. `street` is the open middle doorway in the glass front; a passage under the street or stairs can be joined there. Then `escalators top`, `escalators foot`, `platform`.
- **People.** `hit` are boxes, `ramps` are what one walks up. On the slope the boxes between the lanes are steps of about one metre.
- **Both tracks.** Shared parts are made for the track at +y; for the other one they are turned by 180 degrees. Only the mouth of the tunnel needs a mirrored twin.
- **Another station**: its folder puts `metro/` on the path and uses `core.Part`. stations.py builds its file and helps with floors, walls and stairs, laying.py writes its station.json, check.py takes its numbers (`main(conf)`), view.py takes two files. `metro-28may/` shows how; for a station with stairs and one hall under one ceiling take `metro-genclik/` and shallow.py. Its .glb has only its own pieces.
- `Glass` is really see-through.

## Sizes, and how they were read

The end wall with the tall mosaic has two doors of 2.1 m. With them the photo of that wall gives metres; the long view of the hall gives the camera (1.65 m high, 911 pixels to the radian on a picture 1200 wide), and with it everything along the hall.

| What | Size | Read from |
|---|---|---|
| hall, wide / high | 7.5 / 4.52 m | end wall, against the doors |
| vault | half an ellipse over 1.5 m of upright wall | widths at four heights of the end wall |
| one bay | 6.1 m: pillar 3.55, passage 2.55 | feet of four pillars in the long view: 1/distance grows by the same step |
| arches | top of the opening 2.86, of its stone frame 3.12 m | view across the hall |
| mosaics | 2.45 m wide, from 0.47 to 2.82 m | the same |
| gold shells | 2.98 m long, 10 by 5 bulbs, from 3.41 m up | the same, and counted |
| line in the floor | corners at 0.81, 1.87, 3.12 m from the middle | long view, eleven corners |
| opening to the escalators | 4.87 by 2.92 m, corners cut 0.5 m | end wall at that side |
| low hall | 6.7 m wide, 8.5 m long, about | size of a step (1.0 m) at its far end |
| escalators | three, 2.06 m apart; about 49 m of slope, rise 23.7 m | the steps are numbered: from 275 to 280 the width of a step shrinks by a known share, which gives the lens (about 950 pixels to the radian), and that the distance to the top. An estimate from one photo |
| pillars, per side | 9 | 18 mosaics |
| platform | 102 m | page of the metro |

Guesses: thickness of the pillars (2.3 m), width of the side platforms (3.0 m), everything behind the track, the order inside the hall upstairs. Platforms and track of Nizami are on no free photo we found. metro-list/ has the same depth of 23.7 m.

## Numbers

64 pieces, 214,887 triangles, one file of 28.0 MB (limit 60), 10 materials, 22 pictures. The 61 kinds that stand in Nizami have 212,333 triangles (limit 900,000). Built in 70 to 74 s on a Linux laptop, 50 of them for the pictures. Two builds gave the same file: sha256 552d9ee7fcc60471… Checked in 34 s: all right.

| Piece | Triangles | Limit |
|---|---|---|
| NizamiBay | 52,676 | 60,000 |
| NizamiEndEscalators | 8,582 | 60,000 |
| NizamiEndPoet | 49,018 | 60,000 |
| NizamiSide | 820 | 20,000 |
| NizamiFoot | 5,050 | 30,000 |
| NizamiTop | 18,310 | 60,000 |
| NizamiPoet | 13 | 200 |
| EscalatorFoot | 7,366 | 30,000 |
| EscalatorMiddle | 784 | 8,000 |
| EscalatorHead | 7,278 | 30,000 |
| EscalatorStep | 2,710 | 3,000 |
| Tunnel | 9,202 | 16,000 |
| Track | 1,604 | 9,000 |
| TrackWallStone | 1,980 | 6,000 |
| PlatformEdge | 162 | 3,000 |
| Turnstile | 174 | 3,000 |
| NizamiPanel01 to 18 | 1,301 to 3,501 each | 4,000 |

All others are in pieces.json.

`map` in the station.json of Sahil and İçərişəhər says where the station lies in the city: latitude and longitude of x = 0, y = 0 and the compass bearing of +x (`Station.on_map` in laying.py).

`check.py` looks at limits, sizes, joints between the shared parts, faces in one plane, holes (from 48 places where people stand, 1,500 looks each), doors, walls to bump into. `spoil=hole|twin|many|cut|light|door|name` plants a mistake; the check must then end with 1.

## Colours, photo and picture

Mean of the same patch in both, from the seat of the photographer, lit only by the lamps in `lights`:

| Patch | Photo | Picture |
|---|---|---|
| white vault | #e1e0e6 | #c6c0c0 |
| stone of the arches | #e5d8d1 | #d8cfcb |
| gold shells | #a48364 | #a67444 |
| a mosaic, all of it | #b1a59f | #99948f |
| floor, light field | #88766f | #8e7f78 |
| floor, red field | #6e4c46 | #725550 |
| low hall, stone wall | #b9ae9f | #898586 |
| escalator, deck | #989b95 | #949ea7 |

## What still differs from the photos

- The mosaics are our own. They have fewer and larger forms than Abdullayev's, and more even colours.
- The gold shells: right in place, number and size, but the leaves between the bulbs are simpler, and a little browner.
- The slabs of the floor are more even in size than the real ones.
- Escalators: no numbers on the steps, no worn steel, no cameras on the vault. The orange wall one sees at the top is not built; we don't know what it is.
- Upstairs only the glass front with its lattice strips follows photos. Gates, desk and machines are usual ones for this metro, in an order we chose.
- Posters are inventions. Nothing on them exists.
