# Academy of Sciences (Azərbaycan Milli Elmlər Akademiyası)

Folder `science-academy/`, name `ScienceAcademy`: the house Hüseyn Cavid prospekti 115, designed by Mikayil Useynov, finished in 1966. The place and the turn
in `first-outlines.json` belong to this house (OpenStreetMap way 170047092), not to the presidium in the Ismailiyya.
Shown as in the photographs of 2020 to 2024: limestone, red porphyry at the foot and in the great piers, coolers under some windows, no banners.
Made by code; no outside texture, no photo.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ScienceAcademy.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ScienceAcademy.glb hit=<dir>/ScienceAcademyHit.glb
    blender -b --factory-startup -P view.py -- <dir>/ScienceAcademy.glb <pictures> [fountain front university back street door corner side tower above]

`build.py` also takes `gpu=OPTIX` (faster, not for the finished file), `quick` (no soft shadows), `keep=1` (hidden faces stay), `heavy=30` (which part
costs most) and the names of parts (`front back returns sides towers bars roofs`). `academy.py` is the whole house, on top of `kit/mason.py` and `kit/gothic.py`.

## What stands here

- Two wide blocks, one to the park in front and one to the back, each with seven pairs of windows between flat pilasters. The park side has tall pointed windows
  over two storeys, the back short ones.
- Below them five great arches on six red piers with gilded capitals, and behind them a hall with three doors, pointed windows and half-round lights. The back has the same arches.
- Four corner towers with pointed windows, an iron rail, stone points and buds.
- Four lower bars at the corners, 22 m high, and beyond them two-storey ends.
- The name in letters on both sides of the arches, in Azerbaijani on the left and in English on the right.

## How the sizes were found

The cameras of four photographs (front, front from the fountain, two from the north-east) were worked out together from the corners of the towers and the windows.
What is left over is 1 to 2 picture points, 10 to 20 cm on the house. The scale comes from the depth of the house in OpenStreetMap (70.4 m).

Heights above the square before the steps, in m: terrace 1.2, floor at the doors 2.1, top of the arches 15.6, white ledge 17.3 (back 15.8), cornice of the blocks 37.2,
band of the towers 38.7, cornice of the towers 43.45, stone points 46.8. Low bars 24.8 in front, 23.3 at the back.
Width of the towers 48.5, depth over the towers 60.2, over the blocks 65.7, over the bars 70.4.

### Where it leaves the first model, and why

| | first model | now |
| --- | --- | --- |
| highest point | 51.52 | 46.8 (measured in two photographs) |
| outer lines, foot (low x, high x, low y, high y) | -46.0, 46.0, -38.18, 35.92 | -46.4, 46.4, -35.5, 35.5; the steps reach y -38.8 |
| steps in front | 34 m wide | 50 m wide at the top, as in the photograph from the fountain; they reach y -38.8 |
| the four low bars | one height to the end | 22 to 25 m high for the first 11 m, then two storeys |

Two photographs show sky behind the end of the high part of the bars, 30.4 m from the middle, while the map draws them to 43 and 48 m. So there must be something
lower behind the trees. No photograph shows it: the two storeys, their windows and the flat roof are a guess.

## Ground

Zero is the square before the steps. The photographs show the terrace 1.2 m and the floor 2.1 m above it. At the back the ground is taken as level with
the square; one photograph taken from the north-east, 100 m away, was taken 2.5 m below it, so the land falls to that side. The walls go 3 m into the ground.

## Colour

Shares of light sent back, averaged in linear light, red against green and blue against green:

| | red to green | blue to green |
| --- | --- | --- |
| wall, four photographs (cloudy, evening haze, two in the sun) | .97 to 1.15 | .80 to .97 |
| wall of the model, in the sun of the test pictures | 1.09 | .84 |
| porphyry of the piers, photograph under clouds | 1.25 | 1.18 |
| porphyry of the model | 1.34 | 1.21 |
| gilded capitals, photograph under clouds | 1.07 | .71 |
| gilded capitals of the model, in the sun | 1.21 | .57 |

The wall is 0.71 times as light as the white arches in the photograph; the model has the same ratio. Below ledges and sills there are streaks, under the band of the towers they are strongest, as in the photograph of the back.

## What the house replaces, and what stands around it within 60 m

OpenStreetMap: way 170047092 is this house. The map data lie about 3 m too far to the left and 1.3 m too far to the front in the axes of the model (add +3, +1.3 to compare).

In metres of the model, x right along the park front, y to the back, zero at the square:

- Free room: nothing at the steps (x -27 to 31, y above -41). Cars can drive on the square in front of them.
- Before the steps, y -41 to -58: paved square and road; OpenStreetMap has parked cars on asphalt from y -54 to -70 and a one-lane road along it at y -63.
- Beyond y -71: the park "Akademiya bağı", paths of pale stone slabs, benches, tall cypresses and pines 10 to 18 m, a round fountain about 13 m wide near x -25, y -100.
- Trees before the low bars, x 24 to 46 and x -20 to -42, y -38 to -50: cypresses and pines up to 20 m. They hide the two-storey ends, so please set them densely.
- Left and right: belts of pines from x -48 to -80 and x 47 to 74, y -49 to 46. Asphalt service road at x -83 and x 81, 5 m wide.
- In the right yard (x 32 to 80, y -10 to 10) an asphalt drive with a turning loop at x 32 to 38.
- Back: asphalt road at y 51.5, 5 m wide, then a wood from y 58 on.
- Lawn under the trees, paving of grey slabs 1.5 m wide along the walls.

## What still differs

- The ornament on the capitals is simpler, and the rail between the posts has straight bars only.
- The two long sides and the lower half of the back are hidden by trees in all photographs. They follow the upper storeys.
- The roof is a guess: three low houses and some vents. No photograph shows it.
- The hall behind the arches is 6.4 m deep in the model; the photographs allow 5 to 7.5 m.
- Some windows have white plastic frames in the photographs; here all are brown.

## Numbers

496,428 triangles, 6 materials, 35.5 MB; the hull for cars has 456 triangles. A build takes 110 s on the processor (5 threads, 1.0 GB), the check 17 s.
The check ends with 0: no open edges, none of 176,737 looks ends on the back of a stone, no doubled faces, outer lines of the hull within 55 cm of the house.
