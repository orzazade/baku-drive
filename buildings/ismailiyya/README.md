# Ismailiyya palace (İsmailiyyə sarayı)

Laid stone by stone from code. `palace.py` is the building, `sizes.py` its main sizes, `textures.py` paints the tile pictures, `view.py` holds the eyes
for the test pictures, `check.py` its numbers for the proof. Carving, ropes, tracery and tiles come from `kit/carve.py`. Sources: `SOURCES.md`.

| | |
| --- | --- |
| Palace, beds, steps and statue | 1,032,000 triangles, 10 materials, 54 MB |
| Hull for cars (`IsmailiyyaHit.glb`) | 568 triangles, closed, thinnest part 0.54 m |
| Build on a Linux laptop | about 100 s on the processor; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/ism/Ismailiyya.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/ism/Ismailiyya.glb hit=/tmp/ism/IsmailiyyaHit.glb
nice blender -b --factory-startup -P view.py -- /tmp/ism/Ismailiyya.glb /tmp/pictures left right street door near ribbon side gallery back above sky=<some .hdr>
```

The first command writes the palace and the hull side by side. The second stops with 1 if anything is wrong. `gpu=OPTIX`, `quick` and `keep=1` are for trials.

## Round 2, 27 December 2026

This is the house the brief calls "Academy, Istiglaliyyat Street": the presidium of the Academy of Sciences. The Academy's main building on Hüseyn Cavid Avenue is `science-academy`.
The shape was right already and stays. The five largest differences beside photographs of 2015 to 2024, worst first:

1. **Stone.** Grey-green blocks like cushions with open joints. Now warm beige limestone cut flat, a few orange and grey blocks among the plain ones, joints of 3.6 mm nearly in the tone of the stone.
2. **Windows.** Milky, all with the same blue curtains. Now dark rooms, a few curtains upstairs, frosted glass and thick brown frames on the ground floor (`textures.py`). Posts and tracery are yellow cream, not stone.
3. **Round windows.** A brown cross stood behind them. Now three small lobes in each of the four large ones, a thin ring in the middle, no cross.
4. **The street before the house was empty.** Now two clipped hedges in stone kerbs, and in the court to the right the round grey steps with a bronze scholar on red granite (`court.py`).
5. **The name over the windows** was thin dark metal. Now broad pale gold letters; the tiles mirror less, so their red stays red.

| Wall in the sun, picture values | Red, green, blue | Red less blue |
| --- | --- | --- |
| Photograph of 30 October 2017 | 143 127 106 | 37 |
| Photograph of 25 September 2018 | 136 123 97 | 39 |
| Model before | 166 156 133 | 33 |
| Model now | 159 146 123 | 36 |

**More room.** To the street: the beds reach y -34.3 (the house ends at -29.65), 7.7 m before the middle line of the street map's carriageway; x -19.6 to -5.2 and 7.4 to 20.4, the door stays free.
To the right: the round steps reach x 35.8 (the house ends at 22.1), in the court where no car drives. Both are in the hull. Place, turn, zero and height over the street are the same.

`ground.json` (written by `ground.py`): pavement, court, three lawns of Sabir park, 14 trees.

## How the sizes were found

x runs to the right along the street front, y to the back, z up, metres; the middle and the turn are those of the first model.
The cameras of three photographs (from the left above, twice, and from the right corner) were solved together with the main sizes; `view.py` keeps them
as `left`, `left2`, `right`, so a render can lie next to its photograph. Everything else was measured in photographs taken straight on.

| | |
| --- | --- |
| Ground floor | front line y = -29.05 at the corner parts, -28.60 in the middle; ledge at 8.42 m |
| Corner parts | 10.8 m wide, upper wall .33 m behind the ground floor |
| Middle | seven columns 3.93 m apart, six ogee windows, round windows at 18.1 m |
| Roof | cornice 20.95 to 21.68 m, stone lace to 23.6 m, piers 23.95 m |
| Highest points | gables about 29.5 m, spires about 27.4 m |

### Where it leaves the first model, and why

- The first model had pilasters 0.6 m deep in front of the corner parts (y = -29.6). The photographs show none: the ground floor is one flat wall there,
  so the foot of the front lies at -29.05 (plinth -29.15).
- The first model ended at 26.47 m. The solved cameras put the gable tips at 29.5 m and the spires at 27.4 m.
- Ledge, twisted corner shafts and gutter boxes reach further out than the old box, all above 8 m; at the foot nothing does.
- The back walls follow the old outline to 0.1 m.

## Ground

The pavement is flat at the door. The street falls to the left, towards the park; walls and steps go 3 m below zero, so the ground may fall that far.

## Colour

Shell limestone, warm beige above the ledge, a little greyer below. The numbers are in "Round 2". The photographs differ more from each other than from the render: evening sun gives gold,
open shade grey. The two rows of three factors behind `up` in `build.py` move all stone, below and above the ledge.

## What stands around the palace, within 60 m

For the map. The hedges with their kerbs, the statue and its steps are in the model since round 2; pavement, lawns and trees are in `ground.json`. Read from the photographs and OpenStreetMap.

- Front: pavement of pale grey stone slabs, 6 to 8 m wide, average colour in the sun #BDB6AC. On it, along the kerb, clipped green hedges about 1 m high in
  low stone beds, with small round trees (olive and laurel, 3 to 4 m) between them; none stands before the door. Then Istiqlaliyyat street, dark asphalt.
- Black iron street lamps with two arms and white globes, about 7 m high, at the kerb, one near each corner.
- Left: a service road along the side at about x = -26 with parked cars and a barrier; behind it Sabir park with tall trees (up to 15 m) and lawns.
  At the back left, steps lead up from about (-26, 27) to (-25, 47).
- Back left: the wall of the old town with a round tower, about 9 to 12 m high, touches the bare brick end of the palace. The model's wall is only plain
  field stone and brick there.
- Right: a small court paved with grey slabs, open to the street, with a seated bronze statue on a block of red-brown granite (about 2 m) on two or three
  round grey steps; a low hedge. The neighbour, the Institute of Manuscripts, starts at about x = 34.
- Yard at the back: asphalt, no lawn.
- Must not be there: trees or lamps closer than 3 m to the front wall, grass at the foot of the walls, flags drawn into the wall (the flag poles at the
  door are left out).

## What still differs

- The bronze is a plain seated figure, no portrait and without the name on the block; its place is measured from one photograph, to about 1 m.
- The flag poles at the door and the boxes of the air conditioners on the ground floor are left out.
- The trees in the beds are olives of the shared set, fuller than the clipped ones there.
- The tile fields follow the pattern of the photographs, but the scrolls are drawn freely.
- The plain back walls to the yard are guessed: no photograph shows them near.
