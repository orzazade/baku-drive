# The kit all buildings are made with

Each building has its own folder with `build.py`, `check.py`, `view.py`, `textures.py`; they put this folder on Python's path and hold only what is
special to that building. Government House must build to the same checksum after any change here.

`mason.py`, a stone yard in numpy:

- `wall` lays stones round openings, with drips below ledges. Worn edges up to 3.4 m, open joints with mortar behind them above that, up to the roof.
- `moulding`, `around`, `column`, `turned`, `boxes`, `window`, `slab`, `solid`, `rib`, `tube`, `mortar`, `under`: each part says where it looks, so none is inside out.
- `bury` takes away faces that lie wholly inside stone, `weld` joins equal corners.
- `hull_box`, `hull_ramp`, `hull_prism`, `write_hull` make the hull for cars.

`glb.py` shades the corners, gives smooth noise in space and writes the `.glb`. `pictures.py` has the tools for tiling pictures of stone.
`hlsl.py` runs the body of a material's function on the processor, to check it without the game.
`check.py` is the proof (limits, footprint, open edges, holes, twins, hull); a building calls `check.main` with its numbers and, if it needs, checks of its own.
`view.py` renders the test pictures; a building gives the eyes and, if it wants, the ground.

`relief.py` lays old, uneven masonry round any closed outline, straight or curved, leaning or not. Each stone is a small grid with worn edges,
lumps, hollows and its own shade; mortar joins them, so the skin is closed. The building says how each stone looks (`lay`, `LOOKS`).
`bend` lays the flat parts of `mason.py` (doors, slabs) on a round wall through `mason.warp`, `sweep` draws a profile along the wall, `lid` closes the top.

`curtain.py` hangs glass walls on any smooth surface, flat, bulging or hollow: `Wall` takes a level line for each height, `panes`, `uprights` and `ledges`
fill one row, `slot` and `niche` are dark lines and openings, `vent` an open pane. Glass is a closed, shiny panel; the room or blind behind it is painted
on an atlas of 24 rooms and 8 strips that the building makes. For flat houses: `block` (leaning body with windows and a roof edge), `clad` (one wall with
windows of any four corners), `shop`, `slab`, `railing`, `post` where two glass walls meet. `set_frame` turns a part that stands askew.

`lattice.py` hangs glass and plates on any smooth face cut along any curve (a crescent, a slope, an arch). A `Face` is a function (a, b) -> point, a direction outwards and
`inside(a, b)`, above zero where the face exists. `panes`, `panels`, `uprights` and `ledges` lay a grid on it and cut it at the curve, `sheet` is the dark skin
behind, `band` draws a profile along any line in plates with open joints (metal edges, white roof edges, parapets).

`ashlar.py` lays cut stone on flat or bent faces: a face is a function (u, v, depth) -> point, stones are cells on it. `Arch` is a pointed arch, `round_arch` cuts the
courses to it and sets its wedge stones, `soffit` is the face under it, `behind` and `sheet` put mortar behind the joints, `carved` cuts a relief from
a height function (`limbs` for animals, `writing` for a likeness of a line of script).
`ramparts.py` is for walls with teeth: `tooth` is one rounded tooth of three courses, `tunnel` joins the holes of the two sides of a wall so one looks through,
`grip` shifts the ends of the courses so that two pieces of wall interlock, `sag` keeps rows from running dead straight.

`finestone.py` lays smooth stone in rows of changing height with thin joints (`wall`, round holes and in any convex outline), the same on round
walls, domes and pyramids (`spun`; `body` is the plain closed core behind them), and makes niches: `stalactite` for the rows of small hanging niches, `vault` and `conch` for what closes them.
`check.main` takes `ground=` for a building with courts below zero: the land then hides what lies under it, and edges and doubled faces are looked at there too.

`carve.py` is carved stone for rich fronts, in the local axes of `mason.py`. Lines: `arc`, `gothic`, `ogee`, `foils`, `inset`. Cut from them: `plate` (a slab with holes
of any shape, closed all round), `edge` (a moulding along any line, open or closed), `rope`, `bars`, `arcade`, `tiles` (painted tiles), `billets`. Reliefs are pictures of
heights: draw with `leaf`, `ribbon`, `curl`, `mask`, `fruit`, `dome` and set them with `relief`; `capital` and `bumpy` wrap leaves round a column. It has its own dice.

`plaster.py` is for plastered houses: `sheet` is a wall with openings and stains below its ledges, `pier` a pilaster, `flare` its leafy foot or head,
`balustrade` a rail of slots, `tiled` and `ribbon` lay a pattern from a picture on a wall or under an arch.
`majolica.py` paints glazed tiles: `Tile` is a canvas with lines, flowers, leaves, curling stems, borders, stars and letters (also Ə, İ, Ü) that gives colour, relief and shine.
`figure.py` makes statues from soft clay shapes: `Clay` holds the lump, `egg`, `limb`, `bend`, `block` are its parts, `cloth` hangs folds round a line of rings,
`head`, `full_beard`, `hand` do what they say, `lay` puts the figure into the house.

`sculpt.py` carves from a height field: `Relief` is a grid over the wall; `blob`, `limb`, `leaf`, `fan`, `spiral`, `ring`, `plate`, `face` raise it, `cut` and `dent` lower it, `both` mirrors it,
`lay` puts it on the wall or, with `place`, round an arch. Only the figure stands out, there is no slab round it; hollows get dirt, edges light.
`brick.py` is a wall of single bricks with dark joints and rows of headers, cut round openings. `stucco.py` is plain plaster in small fields, so that weather can be painted on its corners: `wall`, `box`.
`moulding` in `mason.py` takes `mitre=-1` for two mouldings that meet at an outer corner (`mitre=True` is the inner corner, as before).

`gothic.py` is for French Gothic fronts, on top of `carve.py`: `blocks` is a wall of stones round any holes, `sheet` a closed plate with holes, `shaft` a thin column with leaves, `pinnacle`, `crockets`, `fleuron` and `corbel`
what the names say, `carved`, `vine` and `labyrinth` fields of relief, `swirl` and `trefoil_light` tracery, `terrace` round steps, `shingles` and `slates` diamond tiles of zinc on any flat or bent roof side. An example is `happiness-palace/`.
`moorish.py` is for striped Moorish fronts: `bulb` is the outline of a horseshoe opening with its neck, `reveal` its cut edge, `ring` the wedge stones in two colours, `strip` a raised band along
any line, `teeth` a stepped parapet with half teeth at the corners, `star` the bars in a round window, `scales` metal scales, `drainpipe` a pipe with its head.
`darkpanes.py` paints window pictures that are dark by day and mirror the sky (ROUND2.md, 4); single cells can be lit shops or a public hall. A building's `textures.py` calls `make()`. `cloths=` lets a building choose blinds and curtains by window (3 a pale blind all the way down, 4 white curtains drawn shut); without it chance decides, as before. `frost=` names windows of ground glass.

`folded.py` is for metal fronts of the 1970s: `fold` and `fascia` lay folded plates with dark diamonds, `panels` flat plates with open joints, `glasswall` tall panes behind thin posts, `window` a flat office window,
`letters` a sign of standing letters (also Ə, İ, Ğ).

`baroque.py` is carved ornament for houses of about 1900, made from soft clay and kept, so that each piece is made only once: `lion`, `satyr`, `dragon`, `keystone`, `bracket`, `modillion`, `acanthus`, `emblem`,
`cartouche`, `arms`, `lyre`, `garland`, `composite` and `flat_capital`. `put` lays one on a wall, turned, mirrored, scaled, with soot in the hollows; `FINE` makes all of them coarser.

`outline.py` is the plan of a house as a closed line: `walls` cuts it into straight walls that know their length, direction and corners, `on` gives the local axes for one of them, `offset` moves the line inwards for roofs and parapets.
`worn.py` gives flat stones an old face: while `faces(when)` is open, every stone `finestone.wall` lays at that height also gets rounded edges, lumps, pits and a knocked-off corner. For low courses one stands close to.

`painted.py` is for painted plaster houses with much white trim, drawn along any outline (points on the ground, outside to the right). `skin` is the one that matters: a wall as one closed sheet
from a profile of rows (how far out, height, colour), with any holes cut exactly; `rust`, `string`, `cornice` give the rows for grooved courses, bands and cornices, `side(a, b)` the local axes of one wall.
Also `deck`, `body`, `dentils`, `rail` and `balusters`, `pier`, `lattice`, `ionic`, `urn`, `bowl`, `rosette`; roofs of scales with `scales`, `gore`, `roof`; `swag`, `roses`, `wave` as heights for `carve.relief`.
`letters.py` writes a line of standing letters between two points: `writing`. It knows A to Z without G, W and X, and Ə, İ, Ü, Ö; more go into `GLYPH`.

`fonttext.py` writes closed letters in the typeface that comes with Blender, all Azerbaijani letters included: `write`. An example is `green-bazaar/`.
`barwork.py` has bars and plates on flat, round and bulging walls (`ribbon`, `plate`, `face` on `flat`, `tangent`, `wrapped`) and round walls and domes of single stones (`shell`). An example is `press-house/`.

`girih.py` draws star patterns as the old builders did (polygons side by side, straps from the middles of their sides) and cuts them in stone. `cells` gives the fields
of a pattern inside any outline, for eight, twelve or six points (`NETS`), with holes for signs; `carve` makes a relief of them, `fret` a pierced screen.
`mosque.py` has the bodies of stone mosques: plans (`rect`, `round_`, `fluted`, `bundle`, `pleats`) and a skin over them (`loft`, `shaft`, `stacked`, `turn`), arch lines
(`pointed`, `scalloped`, `offset`), what runs along them (`band`, `soffit`), `ribbed` domes, `bulb` finials, `crescent`, `crest` for battlements, and `copies` to set one piece many times.
`ring.py` is for round buildings: `turn` runs a closed profile round, `loft` joins any closed outlines into one body, `tubes` and `boxes` lay many bars at once, `hoop` and `pipe` are bars without joints
along a circle or any line, `cloth` is a thin closed sheet between two lines, `pillows` are air cushions. Used by `olympic-stadium/` and `gymnastics-arena/`.
`slats.py` hangs a coat of slats in front of a wall, round corners too: `profile` is the round-cornered line it follows, `screen` lays the slats with dark seams that change from storey to storey, `beams` are
many closed bars at once, `bush` is a small shrub for terraces. `twisted.py` is for towers that turn: `Body` gives points on the four sides at any height (for `lattice.Face`), `Curve` measures a soft
closed outline on the ground (`smooth` rounds it) for wavy glass houses.
`twist.py` is for glass walls that turn or swing out, so that no pane can be flat. `Ruled` is a wall that is straight at every height between two moving corners; `glaze` lays a fixed number of panes on it and
splits bent ones into two flat triangles; `weave` keeps the panes one width and lets new ones begin at the ends where the wall grows; both return the bars, `diagonals` lays them. `plates` covers any
four-cornered field with closed plates and open joints. An example is `cba-tower/`.
`way.py` is for low modern houses clad with plates. A `Way` is any line in plan, straight pieces or a smooth curve, with the outside to its right; `boxes` lays any number of closed boxes on it at once, given in
metres along the line, height and metres out, so one call makes plates, fins, louvres or window bars; `band` is a lying band of plates, `wall` the dark skin behind them. An example is `crescent-mall/`.
`cladding.py` is for big plain houses clad with stone slabs, in the axes of the game (x, y to the back, z up; `set_origin` moves them). `grid` cuts a face into cells and `clip`s them at any outline, `plates` turns cells into slabs with open
joints and worn edges, `body` is a closed prism from any outline that may taper or lean (put one behind every skin of plates), `sheet` a smooth bent skin, `box`, `boxes`, `beam`, `beams` what the names say.
`capitals` sets fat block letters without feet on a roof (H E Y D Ə R L İ I V S A; more go into `FAT`). An example is `heydar-palace/`.

`bodies.py` holds plain closed bodies: `box`, `turned` (in a turned frame), `bars`, `prism` over any outline, `upright` (a standing plate with notches for arches), `along`
(a profile on a line), `surface`. Each face finds its place in the picture from the world, so the joints of a tiled stone run on from body to body.

`palazzo.py` has the parts of plain stone palaces of about 1890, in the local axes of `mason.py`: `rustic` lays blocks with sunk joints round openings (`at` gives heights where a joint must be, so that courses meet at corners), `bands` and `ash` smoother walls, `column`, `pilaster`,
`reveal`, `glass`, `balusters`, `dentils`. Call `dress(stone, wood, iron, seed)` first; `PANES` says which window pictures are used. Example: `art-museum/`.

`hotel.py` is for plastered hotels and flats, on the walls of `painted.py`: `front` is a wall with rows of colour (`bands` draws the thin joints between them) and cells in it:
`window` (frame, reveal, bars, sill, a picture of a room), `french` (door with a small balcony). `bellied` is an iron rail whose bars swell out, along any line, `round_tiles`
an eave of clay tiles, `flat_roof` the roof behind a parapet, `side_view` a bracket or slat from its side view. Panes come from an atlas of 8 by 4 rooms that the building makes.

`clothes.py` dresses figures on the clay of `figure.py`, so that a statue is a list of poses: `person(feet, dress, L, R, face, more)` takes the feet, a function that lays the clothes, two arms (shoulder, elbow, wrist, way of the hand and palm, how closed it is; `HANG` for an arm that hangs) and the head.
Clothes: `trousers`, `coat` (any length, open or closed, or a cloak on the back only), `jacket`, `drape`, `sleeve`; heads: `wavy`, `smooth_hair`, `fur_hat`, `turban`. About 22,000 triangles each. Example: `national-library/figures.py`.

`strapwork.py` draws the stucco of the Baku houses of the 1930s and 40s: `band` (four straps that cross in a net of diamonds and run on as a long link), `trellis` (an upright panel of crossing straps), `shaft` (an eight-sided column: spreading foot, ring, head of two rows of niches under a carved plate), `loft` (a post that goes from square to eight-sided).
`metalroof.py` has `hip`, a low roof of sheet metal with raised seams over an oblong, and `slope` for a single side. Example of both: `music-academy/house.py`.

`blockhouse.py` is for big plain houses of sawn stone with rows of windows, 1950 to 2000. `dress` sets the stone, `facade` lays one straight wall round its windows and lets water run from the ledges, `win` makes a window (raised frame or plain edge, ledge, some sashes hanging open),
`band` a carved belt, `along` a moulding round corners. Small things: `pipe`, `cooler`, `rail`, `disc` (a shield), `signs` (heavy letters without feet, for porches), `drum` (a revolving door). `redroof` is a low roof with white three-cornered dormers, `porch` a flat roof over a door with a slanted or hollow front, `pillar`, `flight` and `terrace` (steps). Example: `state-university/`.

`lites.py` is for steel windows of many small panes in plain walls, in the local axes of `mason.py`: `window` hangs crooked little panes behind closed bars, `panes` and `steel` do each half alone,
`rim` is the cut edge of an opening of any outline, `flat` a face of any outline, `architrave` a stepped frame, `ledge` a moulding that turns round both ends of a wall. Example: `harbour-halls/hall.py`.

`panelled.py` is for houses clad with square panels, with glass between, 2000 to 2020. `panels` lays a wall in straight rows and columns with dark joints round its windows (`blockhouse.win`); the joints have a material of their own, which `joints_out` takes away before the shade is worked out and `joints_in` adds to the stone afterwards.
`bay` is one field of glass between two points with frames, a room behind it and now and then an open sash, `arc` a flat curve, `rail` a railing along a line. Look at `qafqaz-hotel/`. Behind windows that can stand open, put a `blockhouse.back`.
`clipped.py` is green for raised beds and planters, where the map cannot plant: `hedge` along any line, `ball` (clipped bush), `shrub` (large, loose), `cover` (low green over soil), each a dark closed body with small leaves on it,
and `low_wall`, the edge of a bed in blocks with a coping, that goes down below the ground and may climb with a street. Material `HeroLeaf`, colour on the corners, no picture.
A new file here needs a name that no building's folder uses: `kit/` comes first on the path, and a `place.py` in it once took the place of three others, a `yard.py` that of four. `tools/heroes.zsh` in baku-drive stops when that happens.

`bays.py` is for offices and shops with rows of windows that are not all alike, on the lines of `way.py`: `panes` lays many panes at once, each with its own room, `divide` cuts a length into bays by dice, `field` is a wall
closed round its windows with frames and sills, `rods` long thin bars, `loop` a closed outline whose first corner is mitred too, `core` the dark body inside a house, `holed` a wall with holes only, `sheet` glass between given bars, `run` a moulding along the line or round the whole house (`univermaq/`). First used by `landmark/`. Stone houses of 1890 to 1950: `blocks` rough cut stone, `head`, `hoop` and `fan` round arches with their glass, `balusters`, `lace` iron rails, `pediment`, `prism` any flat plate, `words` letters on a wall.

`onmap.py` turns metres of a model into the `ground.json` of ROUND2.md; its numbers for a degree are the ones of the game (0.25 % off already puts a tree 2 m wrong 800 m from the zero). Examples: `hilton/plan.py`, `philharmonic/ground.py`.

`printed.py`, posters and lit signs (for `textures.py`, and one step after the build):
`Page` is a sheet to draw on: `rect`, `disc`, `ring`, `poly`, `line`, `fade`, and `text` in the fonts that come with Blender (all Azerbaijani letters). `glowing` lets one material of a finished .glb shine
in the colours of its own picture. First used by the Carpet Museum and 28 Mall.

`plot.py`: `write` does the same as `place.write`, with place and turn from first-outlines.json, and counts the 80 m from the box of the building. Plain python3, no Blender.

`surround.py`: `write` is `plot.write` for buildings without a box or an entry in first-outlines.json, with trees that stand on a raised court (`up`); `show` lays a finished ground.json with the trees of `trees/` under the model in the test pictures. Used by `airport-terminal/`, `little-venice/`, `park-bulvar/`.
