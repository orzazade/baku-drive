# Reading fronts from photos

One line of JSON per sheet. The sheet `target/walls/<wall>.jpg` shows a wall, or up to 24 m of a long one, in up to four photos, laid flat, with a ruler: metres from the left end of
the whole wall (below), metres up (left). The piece meant is `from` to `to` in the bundle's list; a little more is shown on both sides. Under the flat photos are up to three of them
as taken, with the piece drawn in red. The flat photos can be off from each other by a metre or two, sideways and in height: trust the sharpest and best placed one, use the others
for what a tree or a car hides, and look at the photos as taken to understand what you see. Things in front of the wall (cars, trees, people) look bent; they are not part of the wall.

Write what is really there. Where something is hidden, continue the rhythm of the windows you see. Never write a part you only wish for.

```json
{"wall": "180357182_1_0", "see": "good", "left": 0.0, "right": 17.4, "ground": 2.6, "eave": 14.1, "style": "oilboom",
 "skin": [["rustic", "#cdb98f", 2.6, 6.8], ["stone", "#d8c49c", 6.8, 14.1]],
 "open": [{"of": "win2", "x": [1.2, 3.4, 5.6], "z": 7.9, "w": 1.2, "h": 1.9, "frame": "brown", "top": "flat", "trim": "hood", "sill": 1, "bars": 0}],
 "bay": [{"of": "slant", "x": [10.4], "w": 3.2, "z": 6.9, "h": 6.2, "d": 0.9, "skin": "wood", "colour": "#7a5a48"}],
 "bal": [{"of": "iron", "x": [3.4], "z": 7.7, "w": 2.2, "d": 0.9, "colour": "#2b2b2b"}],
 "line": [{"of": "bracket", "z": 13.3, "h": 0.8, "d": 0.6, "colour": "#d8c49c"}],
 "post": [{"of": "pilaster", "x": [0.3, 17.1], "from": 6.8, "to": 13.3, "w": 0.6, "colour": "#d8c49c"}],
 "sign": [{"text": "APTEK", "x": 5.6, "z": 5.6, "w": 3.0, "h": 0.7, "back": "#ffffff", "ink": "#0a8f3c"}],
 "awn": [{"of": "flat", "x": 9.0, "z": 5.4, "w": 3.0, "d": 1.2, "colour": "#a03028"}],
 "more": [["cooler", 4.4, 8.0], ["dish", 9.0, 12.0]],
 "roof": {"of": "tin", "colour": "#7a4a3a"},
 "front": [["tree", 4.0, 3.5], ["hedge", 9.0, 1.5]],
 "note": "corner house, the ground floor is all shops"}
```

All `x` are the middle of the thing, all `z` its lower edge, all in metres on the ruler, all colours as they would be on a bright cloudy day (take shade and yellow light away).

| Field | Meaning and words |
|---|---|
| `see` | `good`: most of the wall is clear. `part`: you see enough for floors, windows and colours, and you filled the rest. `gone`: the photos clearly show this very place and there is no house, only a road, park or empty ground (say what in `note`). `no`: the photos do not show this wall. With `gone` and `no` write only `wall`, `see`, `note` |
| `left`, `right` | where the house on this wall really begins and ends on the ruler. When it goes past the piece, write the piece's `from` or `to`. When two different houses share the wall, write one line for each, both with this `wall` |
| `ground`, `eave` | where the pavement meets the wall, and where the wall ends at the roof. The ruler is often off by some metres here, so read it carefully: everything is measured from `ground` |
| `style` | `oilboom` (carved stone, before 1920), `stalin` (1930-1957), `soviet` (plain blocks after 1957), `new` (stone-clad towers and copies of old styles after 1995), `yard` (low plain houses), `oldcity`, `glass`, `other` |
| `skin` | bands of wall from low to high: material, colour, from, to. `stone` smooth blocks, `rustic` blocks with deep joints, `plaster`, `brick`, `tile` small ceramic tiles, `granite` polished slabs, `panel` concrete slabs, `glass`, `metal`, `wood` |
| `open.of` | `win1` one leaf, `win2` two, `win3` three or more, `wintall` with a small pane on top, `wide` long strip of glass, `small` under 0.8 m, `cellar` at the ground, `windoor` window and balcony door together, `door` wood, `doorsteel`, `doorglass`, `gate` for cars, `garage` roller, `passage` open way into the yard, `shop` big shop window, `shopdoor`, `shut` closed roller shutter, `blind` a niche in the shape of a window |
| `bay` | a piece of the wall that does not lie flat with the rest. `of`: `square` sticks out with straight sides, `slant` with slanted sides, `round` curved, `back` is set back into the house (loggia, open gallery, arcade, deep entrance). `x` middle, `w` width, `z` lower edge, `h` height, `d` how many metres it sticks out or lies back. `skin` and `colour` only when it is made of something else than the wall (a timber bay window: `wood`). Its windows, bands and columns go in `open`, `line` and `post` as always, at the place where you see them. Look at the photos as taken: shadows, brackets below and the roof line show what sticks out |
| `corner` | the end of the wall where the corner of the house is `round` or `cut` off: `[{"of": "round", "side": "right", "w": 2.5}]`, `w` how much of this wall it takes |
| `crown` | what rises above the eave: `[{"of": "tower", "x": 3.0, "w": 5.0, "h": 4.0, "shape": "eight", "cap": "dome", "cap_h": 3.5, "cap_colour": "#5d7f78", "win": {"of": "win1", "w": 0.9, "h": 1.8, "top": "round"}}]`. `of`: `tower` (a turret or drum; `shape` `square` `eight` `round`, `cap` `dome` `onion` `cone` `flat`), `gable` (a piece of front wall over the roof line; `shape` `point` `round` `step`), `teeth` (battlements along `w`), `floor` (a storey that stands back `d` metres; `win` with `"n"`: how many windows). `x` its middle, `w` and `h` without the cap, `skin` and `colour` when other than the wall |
| `open.frame` | `white`, `brown`, `dark`, `green`, `blue`, `grey` |
| `open.top` | `flat`, `round`, `segment` (shallow arch), `point` |
| `open.trim` | `none`, `plain` stone frame, `ears` frame with wider top corners, `hood` straight small roof, `pediment` triangle, `arch` curved small roof, `key` arch stones with a keystone |
| `bal.of` | `iron` open iron rail, `stone` baluster rail, `solid` closed low wall, `glazed` closed in with windows, `tin` clad with sheet metal, `wood` timber gallery, `glass`. `w` is one balcony; one that runs along many windows is one long balcony. `"round": 1` when its front is curved |
| `line.of` | things that run along the wall: `band`, `cornice`, `dentil` (small teeth), `bracket` (carved supports), `parapet`, `balustrade`, `canopy`, `ledge` tin strip. With `from` and `to` along the ruler when not over the whole wall |
| `post.of` | upright things: `pilaster`, `fluted`, `column`, `quoin` corner stones, `pipe` rain pipe. `cap`: `plain`, `ionic`, `leaf` when it has a carved head |
| `sign` | what is written, as written, with its colours. No text you can't read: then leave `text` empty. `"out": 1` when it sticks out from the wall like a flag |
| `awn.of` | `flat`, `barrel`, `stripe` |
| `more` | `cooler`, `dish`, `gas` yellow pipe, `lamp`, `flag`, `meter`, `cables`, `medallion`, `mask`, `relief` carved panel, `plaque`, `camera`, `statue`, `mosaic`, `mural`, `flowers` box of plants, `clock`, `dormer` window in the roof (its `z` at the eave) |
| `roof` | `flat`, `tin`, `tile`, `mansard`, `none` when you can't tell |
| `front` | what stands before the wall: `tree`, `palm`, `cypress`, `hedge`, `bench`, `lamp`, `kiosk`, `steps`, `fence`, `bollard`, `planter`, `cafe`; place on the ruler, metres out from the wall |

## Files
- `NEAR.md`, `COMMONS.md`: how to read sheets whose photos do not lie flat on the wall. Their walls are called `c<house>_<number>`.
- `sheets.jsonl`: every sheet, where its piece of wall is on the map, and the photos on it with their authors (Mapillary, CC BY-SA 4.0). Made by `tools/photocity`.
- `read/*.jsonl`: the readings. A later line for the same sheet does not replace an earlier one, so correct a line in place.
- `checked-*.jsonl`: a second look at readings whose photos have a weak place: does the photo show this house at all? `goes` means the reading was taken out.
- `missing.json`: houses that stand in Baku but not on the map, with their outline and a number of our own. Their readings: `read/m01.jsonl`. A house that needs its own model goes to `art/places` instead.
