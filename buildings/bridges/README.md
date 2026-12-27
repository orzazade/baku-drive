# Bridges

Pieces for the flyovers and foot bridges of Baku, and a table of where they go. `build.py` makes `Bridges.glb` with 32 pieces, one mesh each, all at the origin.

    nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/Bridges.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <folder>/Bridges.glb [same=<second build>.glb]
    nice blender -b --factory-startup -P view.py -- <folder>/Bridges.glb out=<folder>          test pictures

`pieces.py` holds the shapes, `parts.py` the tools and the file writer, `textures.py` draws the pictures. `pieces.json` lists for each piece size, lowest and highest corner, triangles, hit boxes and what can be stretched.

## How the pieces fit

Metres, z up, x along the road (or along the way over a foot bridge).

- Two zero lines. For edges, parapets and undersides z = 0 is the road surface on the bridge. For pillars, abutments and foot bridges z = 0 is the street below; these go on 3 m below it (the slope 1 m).
- **Edge pieces:** y = 0 is the edge of the asphalt, the piece lies outside it, and the side one sees from the street looks to -y.
- **Parapets:** y = 0 is the same edge of the asphalt, but here -y is the driver's side, and the piece stands on the edge piece. So on the same side of a bridge the parapet is turned by 180 degrees against the edge.
- `EdgeWing` reaches 2.1 m in under the road and already has the slanting side of the box girder. Between two of them goes `BoxMiddle` (2 m wide; as many as fit, stretched a little sideways). The underside lies 1.60 m below the road.
- `EdgePanel` goes with `GirderBeam` (2 m wide, side by side), and `GirderCross` between the beams at each pillar. The underside lies 1.45 m below the road.
- The upper 10 to 24 cm of the deck itself (the asphalt slab) are not in the pieces.
- What repeats (`repeats` in the table) has open, flush ends. Stretching by 0.8 to 1.25 does no harm.
- **Pillars** are 6 m high, the top is the underside of the deck. To change the height by d, move every corner above `stretch[1]` up by d. No corner lies between `stretch[0]` and `stretch[1]`, so nothing bends. It works from 3 to 12 m. Widths 8, 12 and 16 m are across the road.
- **Abutments and foot bridge** stretch in the same way; corners inside the part move in proportion. Or sink the piece: the wall goes on below zero.
- `PillarSquare` is a single column. Put three to five in a row across the road.
- `AbutmentPier` stands at the corner where wall and bridge meet, `ParapetEnd` (grey) or `ParapetEndCream` on top of it. `ParapetRamp` ends a plain barrier.
- `ExpansionJoint` is 1 m long across the road and lies 1 cm above it. Turn it by 90 degrees.
- **Foot bridge:** `FootSpan` as often as needed, `FootSupport` between two spans (about every 30 m), `FootLanding` at the end (the way joins at its x = 0), `FootStair` at its far end or at a long side, `FootLift` beside it. Zero is the street for all of them, with 5.1 m of air. The stairs have 40 steps and are 13.2 m long.
- `PylonKoroglu` stands on the ground, the deck runs along x, its surface 9 m above zero and at most 10.4 m wide. Where the deck has another height, move the whole piece.

## Materials

Four, at most three in one piece: `BridgeConcrete`, `BridgeFacing` (painted concrete and metal plates), `BridgeStone`, `BridgeIron`. **The colour of the corners must be multiplied with the picture**: it carries the paint, the dirt at the foot and the shade below ledges. One can change it to give a bridge another colour.

`BridgeIron` is cut out (alpha mask at 0.5): the curls of the railings are holes in a picture on a closed slab of 3.5 cm, posts and rails are real bodies. With 500 triangles for 5 m there is no other way. In Unreal keep the thin bars at a distance (preserve coverage in the mip maps).

The glass is closed and shiny, with the far side of the bridge painted behind it.

## Which piece where

From photographs, for what is not in `places.json`:

| road | parapet | edge and underside | pillar |
|---|---|---|---|
| big junctions of 2006 to 2012 | `ParapetLace` | `EdgeWing`, `BoxMiddle` | `PillarFlare8`, `PillarFlare12` |
| avenues in the city, older flyovers | `ParapetLoops` or `ParapetStar` | `EdgeWing`, `BoxMiddle` | `PillarSquare` or `PillarFlare8` |
| avenues rebuilt in 2013 and 2014 | `ParapetLily` | `EdgePanel`, `GirderBeam` | `PillarRound12`, `PillarRound16` |
| ramps and motorways outside the centre | `ParapetPipe` | `EdgePanel`, `GirderBeam` | `PillarRound8` or `PillarWall`, with `SlopePaving` |
| foot bridges over big roads | the set `Foot...` | | |

The rows for pillars of rebuilt avenues and for ramps are LIKELY, the others were seen.

## places.json

47 entries: 12 `photo`, 19 `likely`, 16 `guess`. The ends are those of the bridge lines of OpenStreetMap (`osm` is the number of the line). `seen` names the parts that are really visible in the photo; the others of the same entry are chosen to match. `every` is an estimate from the photos, null = unknown. `colour` is the paint of the piece, not a measured value.

The pylon: its place follows from the lines. The ropes reach 160 m to both sides, and only between the avenue and the side road there is room for its feet. Error about 15 m along the bridge.

Not in the list, because no free photo was found: the long flyovers of Babək prospekti, those of Abbasqulu ağa Bakıxanov prospekti, Heydər Əliyev prospekti at 40.4397,49.9515, and the Şamaxı road. Not found either: from which year the flyovers at 20 Yanvar are (the photos are of 2008 and 2012).

Looked for photos in: Wikimedia Commons (by place and by category; the text search was closed most of the time), KartaView (nothing within 500 m of 20 of the places), Panoramax (nothing in this part of the city), Openverse (most searches refused), president.az.

## What differs from the photos

- The green glass glows in the real bridge, because light falls through it. Ours is darker when the sun is behind it. A little light of its own would help.
- The real foot bridge has a curved glass roof over the foot of its stairs, ours a square gate.
- The flower in `ParapetLily` has more leaves and thinner ones than the cast one, the knob on the posts is simpler.
- `EdgePanel`, `PillarRound`, `PillarWall`, `ParapetPipe` and `ExpansionJoint` follow common practice and small views, not a good close photo from Baku.
- The foot bridge in Neapol street (round grey tube, blue roof), the one with crossed green rings on the road to Zuğulba, and the steel arches near the stadium are of their own kind and not built.
- The flyover at Cavanşir street with its slanting pillars is not built: a newspaper reports that its removal has begun.
