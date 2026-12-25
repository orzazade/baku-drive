# Streets read from photos

Every line here says what really lies on 36 m of a street in Baku: where the kerbs are, the painted lines, crossings, arrows, paving, trees and posts. The game builds that stretch from it.
The photos are from Mapillary (CC BY-SA 4.0); who took them is in `sheets.jsonl`.

## The sheet
`target/over/<sheet>.jpg`. On top the street from straight above, put together from several photos. Below it one or two of those photos as they were taken.

- `s` runs to the right: metres along the street, from 0. The first photo below looks that way (to the right).
- `o` runs down: metres beside the middle of the map's street. Above the middle is minus and is the LEFT side when you look along `s`. Below is plus, the RIGHT side.
- Blue dashes: where the map thinks the edges of the road are. It is often wrong, you are here to correct it. Red: the map's house walls.
- Only flat things on the ground are right. Everything that stands up (cars, people, posts, trees, walls) is smeared away from the camera: a post touches the ground at the end of the smear
  that is nearest to the camera, and that end is its true place.
- Seams between photos may shift a line by some centimetres. Dark empty parts were not photographed.

## The line: one JSON object per sheet, in `read/NN.jsonl`
`{"road":"25403253_0","see":"good", ...}`. Leave out what you cannot see. A guess is worse than nothing. Metres with one decimal.

| key | what |
|---|---|
| `road` | the sheet's name |
| `see` | `good`: most of the road can be read. `part`: some of it. `no`: nothing is sure, then nothing else is needed |
| `left`, `right` | `o` where the road ends and the kerb begins, on each side. A list when it changes along the piece, evenly spread from `s`=0 to the end: `[at 0, in the middle, at the end]`, two to five numbers |
| `road_is` | `asphalt` `setts` (small stone blocks) `slabs` `concrete` `earth` |
| `tone` | the colour of the dry road, `"#8a8784"` |
| `worn` | 0 new and black, 1 used, 2 cracks and patches, 3 broken |
| `lines` | painted lines along the street, each `{"of","o","from","to","colour","dash"}` |
| `zebra` | `[{"s":[10.2,13.8],"o":[-5.1,5.4],"colour":"white"}]`, also `"yellow"` when the stripes between the white ones are painted |
| `stop` | stop lines across a lane: `[{"s":8.9,"o":[0.2,5.3]}]` |
| `arrow` | `[{"of":"ahead","s":18.0,"o":-1.0,"way":1}]`. `of`: `ahead` `left` `right` `aheadleft` `aheadright` `uturn` `bus` `bike` `text`. `way`: 1 points along `s`, -1 against it |
| `hatch` | painted areas nobody drives on: `[{"s":[0,8],"o":[-1,1.5],"colour":"white"}]`; yellow boxes on crossings too |
| `patch` | mended pieces of asphalt that show clearly: `[{"s":[3,9],"o":[1,3.5],"tone":"#5c5a58"}]`, at most 6 |
| `lid` | manholes and drains: `[["round",21.5,2.4],["drain",7,5.1]]` with `s`, `o`. `round` `square` `drain` |
| `hump` | speed humps across the road: `[{"s":12.5,"of":"black-yellow"}]` or `"asphalt"` |
| `walk` | the pavements, `{"side","w","of","colour","kerb","kerb_is"}`, one per side |
| `strip` | what else lies along the street: `{"o":[-7.5,-5.6],"of":"grass"}`. `grass` `hedge` `earth` `flowers` `island` `tiles` `rail` (an iron railing) `track` (train or tram rails) `wall` |
| `stand` | what stands on the ground here: `[["tree",4.5,6.1],["lamp",20,-6.3]]` with `s`, `o`. `tree` `palm` `pine` `bush` `lamp` `sign` `light` (traffic light) `post` (short posts against parking) `bin` `bench` `planter` `kiosk` `pole` (wires) `stop` (bus stop) `barrier` |
| `parked` | how cars park: `[{"side":"right","how":"along"}]`. `along` `slant` `across` `onwalk` |
| `note` | only what matters and fits nowhere else, at most 20 words |

`lines`: `of` is `dash`, `solid`, `double`, or `edge` (the line beside the kerb). `o` is one number or a list from `s`=0 to the end, like `left`. Without `from` and `to` it runs the whole piece. `dash` is
`[painted, gap]` in metres, for example `[2.9,3.6]`; add `"first":4.2` for the `s` where one dash begins. `colour`: `white` or `yellow`.

`walk`: `of` is `granite` (big smooth plates) `slab` (concrete plates) `brick` (small blocks) `check` (two colours like a chess board) `waves` `hexagon` `setts` `tar` `earth` `concrete`.
`colour` is a hex colour, two of them in a list when it has a pattern. `kerb` is its colour: `grey` `white` `yellow` `black-white` `black-yellow` `red-white`. `kerb_is` its height: `flat`, `low`
(up to 8 cm), `normal` (about 15), `high` (over 22).

## A good line
```json
{"road":"926192530_4","see":"good","left":[-8.0,-6.9,-4.8],"right":[4.8,5.6,7.8],"road_is":"asphalt","tone":"#706d6a","worn":1,"lines":[{"of":"dash","o":[-2.7,-2.0,0.4],"colour":"white","dash":[4.4,7.6],"first":7.0},{"of":"dash","o":[0.4,1.3,3.6],"colour":"white","dash":[4.4,7.6],"first":7.0},{"of":"edge","o":[4.2,5.2,7.6],"colour":"yellow"}],"arrow":[{"of":"ahead","s":21,"o":-3.3,"way":1},{"of":"ahead","s":21,"o":-0.4,"way":1},{"of":"ahead","s":21,"o":3.2,"way":1}],"walk":[{"side":"right","w":4.5,"of":"check","colour":["#cfcbb0","#a3a28c"],"kerb":"grey","kerb_is":"normal"}],"strip":[{"o":[-12,-8.5],"of":"grass"}],"stand":[["lamp",3.5,5.9]]}
```
It says: the road bends to the right of the map's line, has four lanes with arrows, a yellow line along the right kerb, a tiled pavement on the right with one lamp, and a green strip on the left.

## Which lamp a street has
`lamps.json`: 172 streets outside the old town, one photo each, read by eye on 25 Dec 2026. `old` is the black lamp with gold bands and bells, `plain` a grey steel one, `pole` a concrete or wooden pole with wires. 86 of
258 photos showed no lamp and are left out. A street keeps its own reading, inside 1.8 km of the old town it has the black lamp, all others follow the five nearest readings of their size of street (`tools/citygen/src/lamps.rs`).
The old mix put the black lamp everywhere; in the photos it stands on a bit over half of the streets.
