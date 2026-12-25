# A second look: what is not flat

The first readers wrote down every window of these walls, but their form had no words for what sticks out of a wall or lies back in it. So the houses come out as flat boards. You add only that.
People grew up in these streets: a timber bay window, an open gallery or a round corner is what they will know a house by. Your task names a bundle number, `NN` below.

Read in `mapdata/fronts/README.md` how a sheet works (the ruler, the photos as taken) and the rows `bay`, `corner`, `crown` and `more` of its table.

Your walls: `target/shapes/NN.jsonl`. For every line open its `jpg` with your picture viewer, one at a time. (Wikimedia sheets, walls called `c...`, have no ruler: read about them in `COMMONS.md`.) The line repeats what the first reader found: `left`, `right`, `ground`,
`eave`, their `note`, and `open`, the places of the windows, so your numbers fit theirs. `look_for` says why this wall is on the list: `flat`, its bays and set-backs are missing, or `roof`, only what rises above the eave is missing (a `bay` that is there already is given; do not repeat it). The note says more, but trust the photos more than the note.

Look for:
- pieces that stick out: timber or stone bay windows, middle and end parts that stand forward, stair towers, shops built on in front. Shadows on their side, supports below them and a bend in the roof line
  give them away; the photos as taken show it better than the flat ones.
- pieces that lie back: loggias, open galleries, arcades, deep entrances, setbacks. Only if it is more than 0.2 m.
- a `corner` of the house that is round or cut off.
- `crown`: towers, domes, gables, teeth and storeys that stand back, above the eave. The flat photos often cut them off: look at the photos as taken.
- `more`, only these words: `statue`, `mosaic`, `mural`, `flowers`, `clock`, `dormer`.

Depth: a balcony is about 1 m deep, a brick 0.25 m, a pilaster 0.15 m. A window that is in a bay has to lie in it whole.

Write one line per wall to `mapdata/fronts/shapes/NN.jsonl` at once, before the next picture:

```json
{"wall": "180357182_1_0", "bay": [{"of": "slant", "x": [10.4], "w": 3.2, "z": 6.9, "h": 6.2, "d": 0.9, "skin": "wood", "colour": "#7a5a48"}], "corner": [], "more": [["clock", 5.0, 13.0]]}
```

A wall that is flat after all gets only its name: `{"wall": "..."}`. Never write a shape you only guess. If the file exists already, go on after its last line. Every 25 walls and at the end run
`zsh -f tools/readings.zsh --shapes mapdata/fronts/shapes/NN.jsonl`. It must end with READINGS OK; repair what it names. Do not commit, touch no other file: others work beside you.

When all are done open five again at random and compare. Then answer in at most 6 lines: how many walls have a shape, how many are flat, and what the form could not say.
