# The Old City (İçərişəhər)

What all its models share, where they stand, and the plan of the work.

| File | What it is |
| --- | --- |
| `SURVEY.md` | every named place, what we have, what is wrong, and the order of the work |
| `place.json` (from `place.py`) | for the map maker: where every model stands, what it replaces, what must go |
| `land.py` | degrees to metres of the game and back; the height of the game's ground as far as it was read |
| `lane.py` | parts of a lane: cut stone, plaster, rough walls, windows, doors, balconies, iron, domes, carpets, lamps, pots |
| `house.py` | whole houses on their outline: `town`, `bay` (the glazed wooden balcony), `walls`, `roof` |
| `textures.py`, `textures/` | rooms and lit shops behind the glass, eight carpets, all drawn by the script |
| `scene.py` | test pictures of everything in `place.json` together, from chosen places |

## place.json

- `models`: `name` (the .glb), `folder`, `lat`, `lon`, `turn` (degrees against the clock, seen from above), `z` (the game's height of the model's zero; -17.7 for all round the tower), `over_street` (the same zero over the street at
  the model's own place; negative: under it), `replaces` (outlines of the free map that go), `holes` (outlines to cut out of the ground).
- `clear`: circles in which something has to go: `what` (`outline`, `guessed house`, `shop`, `tree`, `hedge`), `lat`, `lon`, `radius` in metres, `why`. The trees of `maiden-tower/ground.json` stay.

`land.py` knows 14 heights that were read in the game. Between them and by the avenue the ground is a guess: when a model of the square floats or sinks, the game's own height is right, not this file.

## plan.json

Which house of `../lane-houses` stands where, 808 pieces; `plan.py` writes it from the free map (see its head).

- `folder`, `kit`, `models`: what to build. `kit` holds the pictures for all of them.
- `inside`: the ground the plan covers. Every guessed house in it goes, and every outline a piece names in `plot`; what stands there now comes from the plan or from `place.json`.
- `houses`: `lat`, `lon` is the middle of the front, at the foot. Take the street's height there. `turn` as in `place.json` (degrees with the clock). `stretch`: along the front and in depth, at most 8 %. `tone`: factor on the colour of `HeroStone`, `HeroRough`, `HeroCoat`.
- `street`: 1 to 10, the order in SURVEY.md, so the lanes can be taken in one by one.
- `from`: `map` stands on an outline of the free map (`plot`; a large outline holds several houses). `guess`: the map is blank there, but shows the lane; houses stand along it because photographs show closed rows. `wall`: a yard wall or a room over the lane that closes a gap.
- `empty`: outlines that stay empty: sheds under 22 m2, or nobody can see them.
- A few plots inside have a model of their own or get one (`OWN` in `plan.py`); the plan leaves them free.

## Test pictures

    blender -b --factory-startup -P scene.py -- glbs=<folder of the .glb> out=<folder> sky=<a .hdr> osm=<json of outlines> square sea northeast
    ... "name@((x, y, height), (x, y, height), degrees, (width, height))"          any other place

Outlines: OpenStreetMap, (c) OpenStreetMap contributors, ODbL. Neither the map data nor the sky is in the repo.

## Ten largest differences, part 2, 28 Dec 2026

The ten lanes and the eight old stone buildings, laid beside photographs. The first seven were fixed.

1. Lanes were empty or had boxes. 808 pieces close them in rows.
2. The same house stood beside itself. More types, rare ones stay rare; 77 still stand within 19 m of a twin.
3. Walls were too clean. Dirt from the lane, long runs and blotches.
4. Doors and shop windows hung in the air on slopes. Walls go down, sills and pots follow the ground.
5. The old stone buildings were missing. Eight models.
6. The stones of the Khidir mosque were too gay. Shares and shades set against the photographs.
7. The arches of the small inn were narrow and dark. Wide, with a fan of small panes.
8. **Left:** wires, signs, washing, cars, people. Part 3.
9. **Left:** the lanes are flat and plain in these pictures. Their paving belongs to the game's map.
10. **Left:** real houses were built onto over and over. Ours are each of one piece.

## Ten largest differences, part 1, 27 Dec 2026

Pictures from the same places in morning light, laid beside photographs. The first eight were found and fixed on that day, the last two are left.

1. The tower was four times too dark. Now as light as measured.
2. Its ribs read as single bricks. Upright joints closed, level shadows kept.
3. Its old wall ended in a square corner. The third bastion is there.
4. A smooth sheet and a crowd of trees lay round it. Setts, slabs, lawns and 23 trees are in `maiden-tower/ground.json`, the kerbs in `TowerGarden`. The game's map has to lay them; the pictures made here show a plain ground.
5. Nothing stood west of it. The sunken bazaar, the bath, the ruins.
6. Boxes stood round the square. Seven models after photographs.
7. The stone of the new houses was a patchwork of light and dark blocks. Calmer (`even` in `build.py`), more rain under the cornices, the inn warmer.
8. Lit shops were as gay as sweets, the blue tiles of the Hajinski house nearly grey. Shops warm, tiles larger and blue.
9. **Left:** life. Real walls carry signs, wires, meters, goods and people. Part 3.
10. **Left:** carving. Capitals, heads and leaf work on the Hajinski house and the corner house are plain blocks here.
