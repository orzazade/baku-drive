# Heydar Aliyev Palace (Heydər Əliyev Sarayı)

The great concert hall of Baku. Architects Vadim Shulgin, Boris Ginzburg and E. Melkhisedekov; opened in 1972 as the Lenin Palace, clad anew in 2007 and 2008. The model shows it as it stands since then: the front as in the
photographs of 2014 and 2017, the back as in November 2020. Newer pictures show no change. The flags and posters of those days are left out, the name on the roof stands.

    nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/palace/HeydarPalace.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/palace/HeydarPalace.glb hit=/tmp/palace/HeydarPalaceHit.glb
    nice blender -b -t 5 --factory-startup -P view.py -- /tmp/palace/HeydarPalace.glb /tmp/pictures street door corner back above left sky=<some .hdr>
    blender -b --factory-startup -P textures.py        (only when the pictures shall change)

`sizes.py` holds every measure, `palace.py` the parts, one function each. Slabs, bodies and the letters come from `kit/cladding.py`.

## What changed in round 2

Place, turn, zero and all heights are those of round 1.

- **Stone.** The slabs looked like a chequered cloth: each had its own shade and a dark joint. Now they are nearly alike (1 % from slab to slab, was 3 %), joints 4 mm. Cream .735 .670 .525 in the file (was .715 .665 .550).
- **Red fields.** They were dark wine red, on the photograph they are brick red. .380 .055 .020 in the file (was .330 .046 .020).
- **The back.** Slats fewer and further apart, paler, close to the front of the ribs; dark windows behind them (`../kit/darkpanes.py`). Before, the bands were one grey mass.
- **Doors.** Two posters on each porch, invented, with strips instead of writing. The lamps behind the great glass wall are a quarter as bright.
- **The ground.** `ground.py` writes `ground.json`: the pale square with its dark bands that fan out from the stairs, both parking places, the bed at the right corner, 22 trees.

Average colour in the picture, 0 to 255, photograph of September 2014 and the same view:

| | photograph | round 1 | now |
| --- | --- | --- | --- |
| frame in the sun | 245 240 227 | 221 217 206 | 230 223 206 |
| red in the sun | 154 72 51 | 122 58 47 | 135 63 48 |
| fin | 227 221 204 | 202 195 184 | 212 201 184 |
| stairs | 204 198 176 | 187 188 183 | 194 191 180 |

The model stays a little darker on purpose: the game makes sunlit walls lighter (ROUND2.md).

## Place, turn and outline: the first model was wrong

`first-outlines.json` has a box of 54 by 72 m with square pillars. The real house is a wedge. It is 57.1 m wide in front and 38 m at the back, and it leans: the back wall lies at 51 degrees. Two sources agree on this, the outline on OpenStreetMap
(way 211468839) and eight photographs solved together (SOURCES.md), which gave the slant of the side walls as 12.7 cm per metre each.

| | first model | this model |
| --- | --- | --- |
| place in the game | -83.8, 862.4 | -83.4, 863.6 |
| turn | -107.0 | -105.8 |
| height of the ground at the foot of the stairs | -8.9 | -8.9 |
| front frame (y) | -37.2 to -31 | -32.7 |
| width in front, at the back | 54.2, 54.2 | 57.1, 38.6 |
| highest edge | 22.8 | 24.7 (at the back), 19.4 in front, letters to 21.4 |
| all with stairs and terrace | x -27.1 to 27.1, y -37.2 to 34.9 | x -31.7 to 31.7, y -43.0 to 55.1 |

z = 0 is the paving at the foot of the front stairs. y runs to the back. The turn and the place follow from the map outline laid over the model; they are good to about half a degree and half a metre.

Sizes read from the photographs: 14 fins, 3.65 m apart, on a bow that comes 2 m forward in the middle; 15 red fields that hang down to 10.6 m; floor before the doors 1.91 m up, 13 steps; edge of the roof in front 19.42 m.
OpenStreetMap says 18 steps; the photographs show 13 and a low plinth.

## Ways on OpenStreetMap it replaces

211468839 (the palace) and 1069376148 (its front stairs). The terrace at the back lies on the first metres of footway 1069376149.

## What the map must change around it (60 m)

- Old house out: the first model and any box from way 211468839.
- In front (way 1069376155): one level, z = 0, from the foot of the stairs (y -43) to the street. Pale grey slabs of about 60 cm with darker bands that fan out from the stairs. Behind the road the paving goes on into the Heydar Aliyev park:
  polished red and brown granite, three fountains with three bowls each, obelisks with four globe lamps, gold lamps with three globes, the statue. None of it is in this model.
- An iron fence between stone posts runs along the park; a raised bed of polished stone with tall steel lamp masts stands to the right before the front (about x 38 to 50, y -50 to -60), beside the stairs and the moving stairs to the underpass (ways 384682367, 1334580497).
- Right side: a paved strip about 15 m wide and then Fuzuli street (x about 48 to 54). Left side: paving, parking (way 299464083, x -39 to -47), Shamsi Badalbeyli street (x about -51), bus stop at (-53.7, 16.6).
- The pavement on both sides must lie at z = 0. If it rises to the back, it may bury the terrace edge, which goes 3 m below zero.
- Behind: street, parking (way 299464085) and the Winter Park with dark lamps with two globes. Footways 1069376149 and 1069376150 must begin behind y = 58.
- Trees: planes along both streets, lawns only in the parks. The house of the men's gymnasium (way 222091542) stands left and the AF Mall tower behind it.

## What still differs from the photographs

- The dark bands of the square are laid every 4 m; on the photographs their number and width are only seen from far away.
- The joints of the ribs at the back stand out a little in reality, like steps. Here they are flat.
- The tall steel masts on the bed at the right corner and the low walls before the terrace at the back are not built.
- The hall behind the glass is painted: pillars, lamps and two curved stairs, not the real things.
- The inside of the four glass porches is dark; in the photographs one sees the fins through them.
- The left rear corner with its bowed granite wall is only on one picture from the air and one at night: its window and roof terrace are partly guessed.
- The low louvred house on the right is seen from two sides only; its back is guessed.
- The underside of the ribs at the back has no lamps; two are hinted at.

## Numbers

169,414 triangles, 9 materials, 13 pictures, 16.3 MB; what cars bump into has 220 triangles. Built in 14 to 16 s on a Linux laptop, two builds give the same file. `check.py` ends with 0, and refuses the house when its front is made 60 cm wider.
