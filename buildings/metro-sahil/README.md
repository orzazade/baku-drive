# Sahil, from inside

Own pieces in Sahil.glb, the shared ones (tracks, tunnels, clocks, bins, posters, steps) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-sahil/build.py -- out=<dir>/Sahil.glb
    python3 metro-sahil/sahil_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-sahil/check.py -- <dir>/Metro.glb,<dir>/Sahil.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Sahil.glb out.jpg eye=58.31,0.116,1.438 to=68.31,0.646,2.95 wide=82.9 white=4600 bright=.3 station=metro-sahil/station.json table=metro/pieces.json,metro-sahil/pieces.json

The platforms lie from x = 0 to 102, the hall between the pillars from 54.2 to 80.4. The escalators go up towards -x.

| File | What it makes |
|---|---|
| sahil.py | hall, platforms, wall behind the track, edge, low hall |
| sahil_top.py | steel tunnel with four lanes, round hall, way to the street, signs, screens, seats |
| sahil_print.py | cream stone, brown marble, granite, steel and the printed sheet with the band of knots |
| sahil_station.py | station.json |
| ../metro/steel.py | steel tunnel, turnstiles, rails and cell that the stations renewed in the 2010s share |

## Doors

`platform`, `escalators top`, `escalators foot`, `street` (the way in, "1 (in)" on the map, open end of `SahilWay`) and `street 2` (the way out, open end of `SahilWayOut`). The game puts the door of the house there. Until then one looks out into nothing.

## Place on the map

`map` in station.json: latitude and longitude of x = 0, y = 0, and the compass bearing of +x (24.5 degrees). With it both street doors lie on the two entrances of OpenStreetMap, 51.6 m apart. The hall upstairs is level with the street.

The escalators go down to the north-east, towards 28 May: in the photo of the turnstiles the card readers look at us, so we stand at the way in; the way out is opposite, the escalators to the right. metro-list had guessed the other way and is corrected. The platform comes out about 55 m beside the track that OpenStreetMap draws, and turned 10 to 17 degrees against it: the round hall need not stand square to its doors, and the drawn track is rough. For the game the street doors count; its tunnel has to be bent.

## Escalators

Four lanes, 1.56 m apart. `SahilArrive` is as long as two pieces of slope: in it the vault rises 1.2 m over the slope and ends at the back wall of the niche, 3.1 m behind the round wall. From there up the lanes lie open in the floor of the hall. The steps are the shared `EscalatorStep`.

## Sizes, and how they were read

Three photos of the hall were set against each other: 60 corners, one camera for each, the lens of two of them known from the camera's own data. The rest that stays is 2.4 pixels on a picture 1280 wide. The doors in the end wall, taken as 2.05 m, give the metres.

| What | Size | Read from |
|---|---|---|
| hall between the pillars | 6.14 m wide, crown 4.37 m | the three photos |
| one bay | 6.52 m: pillar 3.74, passage 2.78 | the same |
| pillars, per side | 4, the last one runs into the end wall | counted |
| cornice | 2.27 to 2.57 m, stands out 21 cm | the same |
| vault | round, radius 3.92 m | outline of the end wall, ten points in two photos |
| strips of light | 1.14 m at the crown, 40 cm at 1.30 m to each side; on the wall they run down to 84 and 72 cm | end wall |
| arch of granite | 3.78 m wide, 87 cm high | end wall |
| from the pillars to the edge / to the wall behind the track | 3.13 / 6.15 m | two photos of the platform |
| cornice behind the track | 2.15 to 2.48 m | the same |
| strip for the blind | 26 to 56 cm from the edge | the same |
| round hall | 15.4 m across, band of knots from 2.58 to 2.99 m, niche 7 m wide and 3.1 m deep | photo of the escalators, 26 points; 7 pixels stay |
| plain platform beyond the pillars | 21.7 m at one end, 54.2 m at the other | width of the tunnel wall in two photos (about 20 and at least 49) |

## Guessed

- Rise 38.7 m (40 is written).
- Low hall: 8 m long, its first metre. One photo shows its far half.
- Round hall: height of the dome (5.35 m), place of the turnstiles on their arc.
- The ways to the street, 17.8 m long. A photo of June 2018 shows the first metres of the way in: frame of steel, cream walls over the granite foot, white ceiling with round lamps, high windows and a ticket machine in a wall behind. How wide that lobby is, the passage from there to the door, and the whole lobby of the way out are guessed. The lit name over the door is from 2008.
- Thickness of the pillars (2.85 m), following Nizami.

## Numbers

36 own pieces, 52,485 triangles, 11.2 MB, 10 materials, built in 36 s (sha256 73019a2da264da1d…). All kinds that stand in the station: 67,812 triangles; as laid 395,873 (limit 900,000). check.py: 79,500 looks, all right, ends with 0; with `spoil=hole` it ends with 1, and so it does with the five mistakes that only this check knows: `swap`, `round`, `dark`, `knots`, `blur` (see the head of check.py).

Mean colour of the same patch, from the seat of the photographer:

| Patch | Photo | Picture |
|---|---|---|
| vault of the hall | #757b78 | #6b7268 |
| vault over the track | #5e624c | #505851 |
| dome | #cdcfd1 | #c3c8cb |
| wall upstairs | #c4bfb3 | #a2998d |
| granite foot | #4b381f | #473221 |

## What still differs from the photos

- Hall (metro page, picture 1): the real vault is thin metal and mirrors the light at the far end; ours is dull. The floor mirrors more sharply. We have posters where that photo has none (the pictures of June 2018 have them).
- Platform (Commons, June 2018): the real veins in the brown marble are longer and straighter. The tunnel has a round dark opening with a frame; the real wall is white, with a steel door beside it.
- Platform again: the real band of light is cut into fields that shine unevenly, ours is one even band.
- Foot of the escalators (picture 3): ours is much darker. The real steel has a seam every metre with small round heads, and mirrors warm and violet light. This is the weakest view of the station.
- Head of the escalators (metro page, picture 8): the real walls upstairs have large plates with joints one hardly sees. The heads are rounder, their sides are mirrors, and chains hang between the rails.
- Low hall (picture 3): the steel is smoother than ours and mirrors the violet light of the lanes. No screws on the seams.
- Round hall (picture 4, a very wide lens): our ring of light is a little smaller and hangs on four rods; the band there looks plain, in picture 8 it has knots, and we took those.
- The screens show our own picture. Posters are the shared inventions.
