# İçərişəhər, from inside, with the glass pyramid

The station was Bakı Soveti until 2007; this is its state after the rebuilding. Own pieces in Icherisheher.glb, the shared ones (tracks, tunnels, clocks, bins, SOS post, steps) in Metro.glb of `metro/`. `station.json` says where both stand.

    nice blender -b --factory-startup --python-exit-code 1 -P metro/build.py -- out=<dir>/Metro.glb
    nice blender -b --factory-startup --python-exit-code 1 -P metro-icherisheher/build.py -- out=<dir>/Icherisheher.glb
    python3 metro-icherisheher/icher_station.py                 # writes station.json
    nice blender -b --factory-startup --python-exit-code 1 -P metro-icherisheher/check.py -- <dir>/Metro.glb,<dir>/Icherisheher.glb
    nice blender -b --factory-startup -P metro/view.py -- <dir>/Metro.glb,<dir>/Icherisheher.glb out.jpg eye=54.58,0,1.156 to=64.53,-0.17,2.16 wide=84 white=4700 bright=1.5 station=metro-icherisheher/station.json table=metro/pieces.json,metro-icherisheher/pieces.json

The platforms lie from x = 0 to 102, the hall between the pillars from 31.2 to 81.2. The escalators go up towards -x, the piece of fortress stands at +x.

| File | What it makes |
|---|---|
| icher.py | hall, platforms, fortress at the end, wall behind the track, edge, low hall |
| icher_top.py | tunnel with three lanes, hall under the glass, glass pyramid, porch, signs, benches, gates |
| icher_print.py | split stone, punched bronze, and the printed sheet: eight views of old Baku, carpet under the porch, boards |
| icher_station.py | station.json |
| ../metro/steel.py | steel tunnel, turnstiles, rails, cell, steel and granite pictures, shared with Sahil |

## The pyramid on the map

`IcherTop`, `IcherGlass` and `IcherPorch` have the same origin: the end of the landing of the escalators, x towards the front door, y to the left of that. They can stand on the map without the rest of the station.

- The front edge of the glass is x = 14.5, the kerb ends at x = 15.3 (door `street`, node 5158426525, 40.36592 49.831541). x points to compass bearing 243 degrees.
- Corners, from the building outline 153520484: (14.5, -30.8), (14.5, 33.5) and the tip (-16.4, -1.7), 14 m high.
- The ground outside must be level with the floor at the front edge. The kerb there ends at zero, the feet of the two other walls reach 0.3 m below it.
- `Glass` is only see-through here. From the street the real panes mirror the sky so strongly that by day one hardly sees through them. The game's glass has to do that.

## Doors

`platform`, `escalators top`, `escalators foot`, and `street`: the front door of the pyramid. Four of its eight leaves stand open.

## Place on the map

`map` in station.json: latitude and longitude of x = 0, y = 0, and the compass bearing of +x (63 degrees). With it the front door lies on its node of the map. Through that door one looks straight at the escalators (metro page, picture 7), so they go down to the north-east, towards Sahil. metro-list had guessed the other way and is corrected. The platform then lies 5 m from the track that OpenStreetMap draws, which nobody had aimed at.

## Sizes, and how they were read

One photo of the hall was measured with 24 points (1.5 pixels stay on a picture 2528 wide), a second one from another place with 32 points for the height of the lamps (4 pixels stay). Photos alone give no metres. The scale was set so that the hall is about as wide as Sahil's, built in the same year, which has doors to measure by. With it the lamps come out 1.23 m wide; two usual ceiling panels of 60 cm make 1.20 m.

| What | Size | Read from |
|---|---|---|
| hall between the pillars | 6.34 m wide, crown 4.69 m | the two photos |
| one bay | 5.91 m: pillar 3.40, passage 2.51 | the same |
| pillars, per side | 8 | metro-list: 16 pictures; the photos show 4 to 5 at a time |
| foot of split stone, black band, top of the openings | 0.74, 1.72, 2.54 m | the same |
| vault | round, radius 3.40 m, begins at 3.15 m over a leaning band | outline at the end wall |
| strip of lamps | 1.84 m wide, 4.03 m high, a lamp of 1.2 by 1.2 m every 3.33 m | the two photos |
| frames in the floor | 1.98 by 1.95 m at the pillars, grey stripes of 1.66 m at the passages | the same |
| fortress | wall 2.66 m, towers 3.0 m high, 1.22 m wide | the same |
| pyramid | triangle 64.4 by 47 by 42 m, 14 m high | OpenStreetMap |
| split stone gate | 10 m wide, 6.5 m high, 7.7 m behind | two very wide photos, by eye |

## Guessed

- The scale of the hall (see above); it could be 5 % off.
- How long the plain platform is at both ends (31 and 21 m).
- Rise 43.7 m (a depth of 45 m is written).
- Low hall between hall and escalators, 7.2 m: one photo shows its last metre. We continued bronze vault, band and stone.
- The gates in the passages: one photo shows one pair, we set one pair there and one leaf at each end door.
- The small names between the niches, and the pictures' order.
- The map of the lines: its left part (the photo begins at Koroğlu), its size, that it hangs behind both tracks and where along them. The photo shows it near one end of the platform, on wall without niches.
- Upstairs: depth of the gate, places of turnstiles, cell, counters and columns, everything at the two upright glass walls.
- Thickness of the pillars, following Sahil and Nizami.

## Numbers

33 own pieces, 214,945 triangles, 24.1 MB, 10 materials, built in 49 s (sha256 aee63730ab543204…). All kinds that stand in the station: 230,185 triangles; as laid 625,897 (limit 900,000). A bay has 21,000 (limit 60,000). check.py: 90,000 looks, all right, ends with 0; with `spoil=hole` it ends with 1, and so it does with the five mistakes that only this check knows: `round`, `blank`, `niche`, `lamp`, `blur` (see the head of check.py).

Mean colour of the same patch, from the seat of the photographer:

| Patch | Photo | Picture |
|---|---|---|
| bronze vault | #5b4e3f | #503d2e |
| leaning band | #aba5a9 | #7d7a79 |
| split stone and marble | #907148 | #846f58 |
| platform floor | #c4c5cb | #ada9a4 |
| gate upstairs | #91b7bb (green light) | #a09684 |

## What still differs from the photos

- Hall (metro page, picture 1): the real bronze sheets are dented and mirror the lamps in waves; ours are even. The black floor has brighter grains, visible joints, and mirrors less. The strip of lamps is brighter underneath. The real pictures are photographs on tiles; ours are eight drawn views, much simpler, without writing. At 1.5 m one sees that they are drawings: this is the weakest close look of the station.
- Fortress (Commons, 2014 and 2018): the real letters are an ornamental script, ours are plain.
- Wall behind the track (report.az, 2022 or later): the real letters of the name are an ornamental script, ours are plain; the names on the map are larger there.
- Platform (Commons, 2017 and 2018): the real vault is smoother and mirrors the lamps with a blue shine. The real floor is dull, not polished. The end wall there is pale with a small window over the tunnel; ours is the shared tunnel mouth.
- Escalators (picture 2): the strips of the ring are stronger, the steel mirrors more. No camera, no dark pipe along the side.
- Upstairs (pictures 4 and 5): the real girders near the door are far bigger, with slanting legs. Missing: plants, ladder, white counters, loose rails before the escalators. The name is ornamental and set in an arc.
- Street (pictures 6, 7, 10, 11): the pattern under the porch has finer stars and a broad grey border, the picture in its middle has lions and a bull; ours has only wall and battlements. The glass mirrors the sky (see above). The glass triangles beside the door are greener.
