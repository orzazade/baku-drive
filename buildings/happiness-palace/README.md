# Palace of Happiness (Səadət Sarayı, house of Murtuza Mukhtarov)

Folder `happiness-palace/`, name `HappinessPalace`. Built in 1911 and 1912 by Józef Płoszko in the French Gothic taste, today the wedding palace of Baku.
Shown as in the photographs of August 2026: clean pale stone, zinc roofs, cream drainpipes, no banners. Made by code; no outside texture, no photo.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/HappinessPalace.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/HappinessPalace.glb hit=<dir>/HappinessPalaceHit.glb
    blender -b --factory-startup -P view.py -- <dir>/HappinessPalace.glb <pictures> [front left street door corner right wing back top above]

`build.py` also takes `gpu=OPTIX` (faster, not for the finished file), `quick` (no soft shadows), `keep=1` (hidden faces stay), `heavy=30` (which part
costs most) and the names of parts (`corner right left top`). `palace.py` holds the walls, bays, gables and wings, `front.py` the corner with the door,
the balcony, the knight and the two round bays, `tower.py` the tower, the roofs and the sides to the yards. The Gothic parts are in `kit/gothic.py`. `ground.py` writes `ground.json`.

## Round 2, 27 December 2026

The walls and heights were right already and stay. The five largest differences beside photographs of 2012 to August 2026, worst first:

1. **Stone.** Grey, with dark joints round every block. Now pale cream, nearly one tone, joints of 3.6 mm almost level with the wall and close to its colour.
2. **Windows.** Blue, all with the same curtains. Now dark rooms behind red-brown frames; pale blinds or curtains in some windows of the two bays (`textures.py`).
3. **Domes of the two bays.** Tall onions of bare zinc. Now a rounder, lower dome, an eight-sided pale neck under a small cornice and a little cap, as in the photograph of the front.
   The balusters round them are lower, the big tower is cream white instead of green grey.
4. **Door.** Dull red. Now brown oak, with two pale pots with clipped box beside it, and paler steps.
5. **Faces under the columns.** Bearded masks with horns. Now young faces in a wreath of flowers.

| Wall in the sun, picture values | Red, green, blue | Red less blue |
| --- | --- | --- |
| Photograph "Səadət sarayı" (front and left side) | 205 196 176 | 29 |
| the same, gable of the front | 166 153 125 | 41 |
| Model before | 148 141 131 | 17 |
| Model now | 167 156 133 | 34 |

Place, turn, zero, height and room are the same as before; the pots stand on the landing.
`ground.json` (written by `ground.py`): pavement along both wings, the small square with two beds, nine trees and bushes. **The pavement along the right wing is only .8 m wide** (really about 1.5 m),
because the street map draws the middle of Murtuza Muxtarov street too close to the wall.

## What stands here

- A corner front 8.4 m wide with the door, a carved balcony, a window with a six-pointed star and a gable with a knight on top.
- On both sides of it an eight-sided bay with a zinc dome, then the wings: gables with star windows, and open galleries with crossing arches between them.
- Behind the front an eight-sided tower with windows, a rail and an open lantern.
- The street sides are full stonework. The yard sides are plain walls with windows; nobody can see them from a street.

## How the sizes were found

The cameras of two photographs (the front and the left side) were worked out from points on the house. What is left over is 2 to 5 cm on the wall.
Heights above the paving, in m: sill of the door .78, ledge 7.76, gutter 17.85, tips of the wing gables 22.7 (stone flowers to 24.9), tip of the front
gable 24.4, knight 25.7 to 27.9, rail of the tower 29.9, tip 38.9, lightning rod 39.7.
The right wing is 41.6 m long (gable, three open bays, gable, three open bays, gable), the left wing 15.9 m (gable, two open bays, a narrow end).

The roofs come from the photograph of the left side, one from a neighbouring house, and the front view, which shows the two far gables of the right wing.
How deep the attic is and what stands on the flat roof behind it cannot be seen in any photograph.

### Where it leaves the first model, and why

| | first model | now |
| --- | --- | --- |
| top of the tower | 47.05 | 38.9, lightning rod 39.7 (measured in two photographs) |
| outer lines, foot (low x, high x, low y, high y) | -29.29, 29.43, -23.63, 20.84 | -30.77, 29.32, -23.48, 20.93 |
| end of the left wing | 13.3 m from the bend | 15.9 m (measured between the columns; OpenStreetMap also has it longer) |
| front before the door | one flat front with thick corner towers | front 8.4 m wide, turned 4.2 degrees, round bays from 7 m up only |

Place and turn of the whole house are those of the first model. The three corners at the yards are also its corners.

## Ground

Zero is the paving at the door. The five round steps reach 3.0 m before the front (to y -25.3) and lead up to 0.78 m. All photographs show the paving level
along both wings within what one can measure (0.1 m). The walls go 3 m into the ground. The far door in the right wing has two low steps.

## What the house replaces, and what stands around it within 60 m

OpenStreetMap: the ways **387070885** ("Bakı Səadət Sarayı") and **387070884** (the corner part, listed with 8 levels) are this one house. Take both out.
The map data lie about 3.7 m too far to the right in the axes of the model (add -3.7, -0.2 to compare).

In metres of the model, x right along the front, y to the back, zero at the paving:

- **Free room:** nothing may stand within 1.5 m of the street walls, and nothing at all before the steps (x -16 to -7, y above -27).
- **Street along the right wing** (Murtuza Muxtarov): wall to wall about 11 m, asphalt 6 to 7 m wide, one way, pavement of grey stone slabs about 1.5 m wide on
  both sides. The line in OpenStreetMap runs too close to the wall; its middle belongs 5.5 m or more in front of it.
- **Street along the left wing** (Əhməd Cavad): middle about 8 m before the wall, asphalt, cars park on the far side.
- **Before the front, y -34 and beyond:** where the streets meet, then a small square paved with pale stone slabs, with low stone walls about 0.5 m high round
  beds, clipped round bushes up to 2 m and plane trees of 6 to 10 m. The trees stand on the square, about 12 m from the left wing, none at the wall.
- **At the door:** two pale round stone planters; they are in the model since round 2.
- **Left end:** the next house (way 387070882) touches the wing; its corner in the map data overlaps it by about 3 m and has to be cut back to
  the wall x -30.8, y -8.2. **Right end:** way 217366429, touches at x 29.3, y 5.5.
- **Not there:** no fence or lawn at the walls, no posters, no scaffold.

## What still differs

- The faces under the columns are all the same one; the zinc of the roofs is a little darker than in the photographs taken in full sun.
- The low walls round the beds on the square and the tall street lamps with two globes are left to the map.
- The carved frieze, the bird-like dragons and the labyrinth fields have the pattern and depth of the real ones, not the same drawing.
- Sides to the yards, the flat roof behind and the depth of the attic are a guess. Small metal boxes on the attic roof are left out.
- Lamps, cameras and strip lights on the ledges are left out, but for the two lanterns at the door.

## Numbers

651,491 triangles, 8 materials, 39 MB; the hull for cars has 836 triangles. A build takes 77 s on the processor, the check 15 s.
The check ends with 0: no open edges, no look ends on the back of a stone, no doubled faces, outer lines of the hull within 18 cm of the house.
