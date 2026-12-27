# How the flags wave

Real cloth, simulated once in Blender and kept as pictures. The game only reads them back.

| | GREAT, in `FlagPole.glb` | SMALL, `FlagSmall*.glb` |
| --- | --- | --- |
| Cloth | 80 x 40 m, 129 x 65 points | 4 x 2 m, 65 x 33 points |
| Loop | 12 s, 120 frames | 7 s, 168 frames |
| `wave/<kind>_offset.exr` | 1572 x 670, half float, 4.19 MB | 938 x 420, half float, 1.61 MB |
| `wave/<kind>_normal.png` | 1572 x 670, 8 bit, 1.41 MB | 938 x 420, 8 bit, 0.62 MB |

`wave/<kind>_true.npz` is the simulated cloth itself, every fourth point, twice as often as the frames: only for the check.

## In the game

1. Import both pictures without sRGB, without mip maps, clamped, bilinear. `offset` as HDR (RGBA16F), `normal` as plain RGBA8. **Not** as a normal map: those keep two numbers of three, and these normals point to all sides.
2. Material: two-sided, "tangent space normal" off. Two Custom nodes with the two bodies of `wave.hlsl`. `UV1` is texture coordinate 1, `T` the time, `Phase` a number for each flag. For the small flags add the define `FLAG_SMALL` = 1.
3. OFFSET is in the axes of the model: transform it from local to world (this takes the scale and the turn of the flag along), then into World Position Offset. Take `T` from the Time node itself, so that motion blur is right.
4. NORMAL: transform from local to world, multiply with `TwoSidedSign`, into Normal. The fine creases of `flag_normal` can be laid on top.
5. Import the meshes with full-precision UVs: `UV1` is an address in the picture, not only a place for paint.
6. **Bounds.** The cloth moves up to 31 m (great) and 2.2 m (small, at 4 x 2 m) away from the still sheet. Give the mesh bounds that much larger, or the flag goes out when the still sheet is not in the picture. The same goes for "Max World Position Offset Displacement" and for Nanite.
7. A small flag moves faster than a large one. For another size than 4 m multiply `T` with the square root of 4 / width: 1.24 for 2.6 m, 0.8 for 6.4 m.

`places.json` says where the small flags stand. The front of the tax office (`tax-tower`) also shows the flag, but that is print on panes of glass. It stays as it is.

## What real flags do

Looked at, not copied. No film of the flag in Baku itself is free to fetch, only photographs; so its shape is from there, and the movement from other flags.

- **Upper corner, slope.** The cloth hangs from the upper corner at the pole. In a medium wind the upper edge falls 25 to 35 degrees below level, straight and tight, and slanting creases run from that corner down into the red (Baku, September 2026). In strong wind it stands nearly level (Baku, older photograph). The lower edge is loose and hangs in bows.
- **Free end.** It folds over: a third of the height lies over the rest, so the blue covers the red and one sees the back; then it opens again. The corners curl.
- **Waves** start weak near the pole, grow outwards and are strongest at the end. No two are alike. Measured in wind tunnels: they run at 0.6 to 1.1 times the speed of the wind, and one wave is about 1.9 times as long as the flag.
- **How long.** Cádiz, a large flag: a fold needs about 1 s from the middle to the end, 2.4 s from one opening to the next. A flag of about 1.5 m: 0.3 to 0.5 s. So the time grows with the length; 80 m gives about 5 to 7 s in a fresh wind.
- **When the wind drops**, the end sinks first, the flag gets narrow and shows many folds; with the next gust the slack runs out to the end and cracks there.

Sources: films on Wikimedia Commons `Bandera de Andalucía ondeando en Cádiz en 2017.webm`, `Bandera de México ondeante.webm`, `Bandera de la Victoria flameando.webm`, `Bandera de Navarra (2022) 02.webm`; photographs `Baku Flagpole, Azerbaijan (2026).jpg`, `Baku - Flagge Aserbaidschans.JPG`; numbers from https://arxiv.org/abs/2602.06237.

## How it is made

`cloth.py` runs the cloth of Blender: held along the pole, cloth against cloth, wind that swells, drops and turns, rough air that drifts by. Blender's wind only pushes square to the cloth. The pull of the air along the cloth is added as a second
weight that points down the wind and drops with it: with the true weight it makes the slope of 30 degrees and lets the flag sink when the wind drops. The threads are kept to their length by the solver.

**The loop.** The wind itself repeats after one loop. After some seconds the cloth then nearly repeats too. `bake.py` takes the start where the cloth comes closest to where it was one loop before, and leads the cloth over from the end into the start: over 3.5 s for GREAT (where the two are 3.2 m apart on average, of 80),
over 0.6 s for SMALL (4 cm, of 4 m). It is drawn moment by moment and keeps its threads at their length, so it does not shrink or melt on the way. Four winds were tried for GREAT and two for SMALL; taken is the one that closes well and shows the best folds.
The frames are not simply taken out: they are fitted so that the curve through four of them runs closest to all simulated moments, also between the frames. The same goes for the normals.
SMALL has 24 frames a second instead of 10 to 12: its corners flutter so fast that with fewer the threads stretched by 5 %.

```
B="nice blender -b -t 4 --factory-startup --python-exit-code 1 -P"
$B cloth.py -- great out=/tmp/baku/great.npz          # about 9 min
$B cloth.py -- small out=/tmp/baku/small.npz           # about 5 min
$B bake.py -- great /tmp/baku/great.npz
$B bake.py -- small /tmp/baku/small.npz
$B check_wave.py -- great=/tmp/baku/FlagPole.glb small=/tmp/baku/FlagSmall.glb      # must end with 0; with `old` it must end with 1
$B film.py -- great=/tmp/baku/FlagPole.glb /tmp/film && $B film.py -- join /tmp/film films/great.mp4
```

## Checked

`check_wave.py` ends with 0: GREAT is at most 4.1 cm from the simulation at any point, SMALL 0.8 cm; the longest thread is 1.029 and 1.037 of its length; the pole side does not move; the normals fit within 11 and 8 degrees, also half way
between two frames. From the last frame to the first the cloth moves less than in its fastest step elsewhere. It also runs the text of `wave.hlsl` itself (`kit/hlsl.py`, needs g++). With the old sine waves (`old`) it ends with 1: 31 m from the
simulation, threads 1.65 times too long, a jump at the end of the loop.

The slanting edges of the triangles do get longer (up to 1.39). That is the cloth going askew, as woven cloth does. Only the threads are judged.

`check_places.py` looks for each flag of `places.json` whether there is a pole and no old cloth.

## Not good yet

- The great flag is simulated with points 62 cm apart. The small creases of a real one, 20 to 50 cm wide, come only from the picture `flag_normal` and do not move.
- The loop of 12 s is short. Someone who looks for half a minute sees the big fold come back.
- The flags do not feel the pole or the house. Do not turn them into a wall.
- Nothing here was seen in Unreal. The code was run on the processor, the films are from Blender.
