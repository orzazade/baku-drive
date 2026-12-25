# Buta Palace

The hall for concerts and weddings "Buta Sarayı" on the Buta Palace road in the east of Baku. A front building of sandstone and dark blue glass with five stepped gates, a low hall behind it with small pointed windows, and a high block of glass over the stage. In the great gate hangs the buta, a drop with a bent tip.

    nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/ButaPalace.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <folder>/ButaPalace.glb hit=<folder>/ButaPalaceHit.glb

`palace.py` holds the whole place, `textures.py` draws the ashlar, `view.py` makes the pictures from the photographers' places.

## The right building?

- OpenStreetMap: way 186259702, "Buta Palace", on the road "Buta Palace yolu".
- The photograph on Wikipedia, "Buta Palace", taken 17 August 2013, carries a position 172 m west and 85 m south of this point. Solved for its camera, the outline on the map and the building in the picture lie on each other within a few pixels; the camera then stands just across the road, about 60 m from where the telephone put it.
- The pictures on the hall's own site, butapalace.az, show the same front with the same drop.

## Year

Built as on 17 August 2013, the only dated photograph. The undated pictures on the hall's own site show the same house. No newer photograph was found, so what changed since then is unknown.

## Place, for the map

The first guess was right: at **(15330.1, 7518.9)**, turn **0**. The point is the middle of the outline on the map; the front (-y) looks south. z = 0 is the paving before the front doors. The height 44.1 of the first guess was not checked; nothing in the photographs tells it.

## Sizes

| | metres | from |
|---|---|---|
| front building | 80 wide, 20 deep | map; depth solved from the photograph (map 22 to 23) |
| hall behind it | 64 wide, 76 long | map |
| glass, roof edge of the ends | 9.5, 10.4 | solved |
| roof edge of the middle | 12.3 | solved |
| slim frames | 10.94 and 12.82 | solved |
| side gates | 12.9 | solved |
| great gate | 15.95 | solved |
| hall, up to its roof edge | 9.35 | solved |
| block of glass | 36 by 15.5, top at 22.6 | solved, up to 4 either way: one photograph only, its depth and its height hang together |

All heights stand on the map's 80 m. The ground line is hidden behind shrubs in the photograph: .5 either way.

## What differs from the photographs

- The glass is closed and mirrors the sky; the rooms behind it do not show.
- The map says 4 storeys. The photographs show two rows of windows in the hall and glass without floors in front.
- The lawns, the tiered flower bed, the fence, the lamps and the trees are left to the map. The basin with its glass rail is in the model.
- The sun in the photograph is low and yellow, so the stone looks more golden there. The stone in the model is set for white sun.

Guessed, because no photograph shows it: the east side (made like the west side), the back with its two gates and the canopy, the doors in the hall's sides, the roof with its boxes, the bridge across the basin.

## What the map needs, in metres of the model

- Take away: 186259702 (this house) and the basin 1095249517.
- The basin stands on x 0 in the model, x -18.5 to 18.5, y -79 to -60. On the map it lies at x -22 to 15, y -77 to -61, and the three footways 1095249514, 1095249515 and 1095249516 run on x -4. Move them 4 m east or let them end at y -80 and y -59.
- Free room: x -42 to 42, y -51 to 50, and the basin.
- The small house 300994547 (x 30 to 43, y 73 to 82) stays.
- Asphalt: the oval drive 1095231354 (x -53 to 42, y -93 to -53) with a low clipped hedge on both edges and white arrows; the service roads 1095231356 (west), 1095231352 (east) and 1094618765 (north); parking 163741110 (x 60 to 151) and 300994531 (x -61 to -44, y -2 to 32).
- Paving: pale slabs from the front (y -48) to the drive.
- Lawn: inside the oval and between the house and the road (park 1095231351), with round yellow-green bushes 1 to 1.5 m high.
- Trees in the photographs (places judged by eye): cypresses and thujas 3 to 6 m high in the strip along the road, 4 to 8 m apart; two palms about 7 m high before the right side gate, near (20, -56); a tiered flower bed of rough stone left of the great gate, near (-14, -62), about 10 m wide.
- Fence of black bars, 1.6 m high, with stone posts along the road "Buta Palace yolu" (164698321). Lamps 8 m high on grey posts along the drive.
- Ground at the walls:

| x, y | height | |
|---|---|---|
| -40, -48 | 0 | solved, .5 either way |
| 0, -48 | 0 | solved, .5 either way |
| 40, -48 | 0 | solved, .5 either way |
| -40, -28 | 0 | solved, .5 either way |
| -32, 0 | 0 | solved, .5 either way |
| -32, 48 | 0 | guessed |
| 0, 48 | 0 | guessed |
| 32, 48 | 0 | guessed |
| 32, 0 | 0 | guessed |

The walls go down to -3.
