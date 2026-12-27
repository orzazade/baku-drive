# Statues

Nineteen figures of Baku in bronze and stone, each with its plinth and steps. One mesh per figure, set on its spot by `places.json`.

## Build

```
nice blender -b --factory-startup --python-exit-code 1 -P statues/build.py -- out=<dir>/Statues.glb [jobs=3]
nice blender -b --factory-startup --python-exit-code 1 -P statues/check.py -- <dir>/Statues.glb [again=<a second build>]
nice blender -b --factory-startup --python-exit-code 1 -P statues/see.py -- out=<dir> piece=NizamiStatue view=name:turn,away,eye,aim,wide
```

`only=A,B` builds a few; `fine=.7 quick=1` is a coarse trial. `pieces.json` is written by a full build only.

The figures are made with `kit/posed.py`: a posed body as a smooth distance field, head, hands, and cloth with folds that hang from the points that hold it, then marching cubes, smoothed and thinned. It is a new file beside `kit/figure.py`, because other buildings use that one and their figures must not change.

## Files

- `poets.py`, `poets2.py`, `poets3.py`, `suits.py`, `groups.py`, `people.py`: the figures. `stone.py`: plinths, steps, letters. `pack.py`: colours, shade, the file.
- `pieces.json`: size, triangles, materials, `hit` box. `places.json`: place, direction (degrees clockwise from north), `sure` = photo or likely, and why. `places.py` writes it.
- `ground.json`: paving, lawn and trees round the figures. `ground.py` writes it.
- Every mesh stands at the origin: x right, y back, z up, the front looks to -y. The foot goes 1.5 m into the ground, except the girls: 0.4 m for the one with the umbrella and 5 cm for the bench, which stands on paving.

## Pieces

| Piece | Height, m | Foot, m | Triangles | Looks | How sure |
|---|---|---|---|---|---|
| NizamiStatue | 15.18 | 12.7 x 12.7 | 337,866 | 73 | photo |
| FuzuliStatue | 12.03 | 5.6 x 5.6 | 321,092 | 78 | likely |
| NarimanovStatue | 17.51 | 13.0 x 13.0 | 266,232 | 90 | photo |
| KorogluStatue | 23.00 | 18.9 x 19.5 | 263,840 | 253 | likely |
| SabirStatue | 7.59 | 7.7 x 7.7 | 261,204 | 343 | photo |
| NatavanStatue | 5.93 | 3.1 x 3.1 | 289,590 | 330 | likely |
| LiberatedWoman | 13.24 | 6.7 x 6.7 | 237,976 | 175 | likely |
| JabbarliStatue | 9.83 | 6.6 x 5.6 | 199,680 | 253 | photo |
| NasimiStatue | 6.50 | 3.7 x 3.8 | 238,152 | 253 | photo |
| JavidGroup | 8.00 | 13.0 x 10.1 | 298,156 | 83 | photo |
| TaghiyevStatue | 2.22 | 1.0 x 1.2 | 101,562 | 95 | photo |
| NiyaziStatue | 4.35 | 4.4 x 3.6 | 100,012 | 197 | photo |
| MagomayevStatue | 2.39 | 1.4 x 2.3 | 57,060 | 325 | photo |
| AkhundovStatue | 6.19 | 3.5 x 4.1 | 223,976 | 187 | likely |
| PushkinStatue | 5.72 | 3.0 x 1.8 | 103,420 | 157 | photo |
| HuseynzadeStatue | 10.65 | 6.0 x 5.0 | 234,446 | 73 | likely |
| AlasgarStatue | 4.67 | 3.2 x 3.0 | 255,784 | 40 | likely |
| GirlOnBench | 1.28 | 1.6 x 0.9 | 45,636 | 245 | likely |
| GirlWithUmbrella | 2.16 | 1.2 x 1.0 | 50,972 | 160 | likely |

All together 3,886,656 triangles, 146.5 MB, about 6 minutes on a Linux laptop with `jobs=3`.

## What differs from the real ones

- Fuzuli stands. The first list had him seated; the photo shows him standing.
- Sizes: Koroglu (23 m), Fuzuli (12 m) and Nasimi (6.5 m) have a published height. All others are read from photos against doors, people and steps, so they can be 10 percent off.
- Heads are of the right kind (hat, beard, hair, age), but nobody will be recognised by the face alone.
- Koroglu's cloud and the arch of Javid are simpler than the real ones; the figures flying in the arch are only hinted at.
- Seen in one photo only, so the back is a guess: Koroglu, Akhundov, Natavan, the woman, the two girls. Of the girl with the umbrella no photo shows her below the waist: trousers and shoes are a guess.
- Direction `likely` in `places.json` means read from the map (she looks to the square or the street), not from a photo.

Left out, no usable photo found: Azimzade, the fisherman and the captain. Bahram Gur has his own folder.

Places, ground and trees come from OpenStreetMap: © OpenStreetMap contributors, ODbL.
