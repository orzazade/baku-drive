# The office of the President (Prezident Administrasiyası, İstiqlaliyyət 19)

Folder `president-office/`, name `PresidentOffice`: the white marble block of 1978 above the Old City, twelve storeys, 88.5 m long. Only what one sees from
public streets and squares is modelled. Place and turn are those of `first-outlines.json` (OpenStreetMap way 152302601).
Shown as in the photographs of 2010 to 2020. No later photograph with a free licence shows the house close by, and none of them shows a change.
Made by code; no outside texture, no photo.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/PresidentOffice.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/PresidentOffice.glb hit=<dir>/PresidentOfficeHit.glb
    blender -b --factory-startup -P view.py -- <dir>/PresidentOffice.glb <pictures> [gate oldcity azneft | street door corner near hill above]

`build.py` also takes `gpu=OPTIX` (faster, not for the finished file), `quick` (no soft shadows), `keep=1` (hidden faces stay), `heavy=30` (which part
costs most) and the names of parts (`front back ends roofs`). `office.py` is the whole house, on top of `kit/mason.py` and `kit/gothic.py`.
The views `gate`, `oldcity` and `azneft` stand where the photographers stood, far below the house; call them apart from the others, they put the land 31 m lower.

## What stands here

- One long block between plain end piers. A third pier divides the front: twenty windows across on the left of it, four on the right.
- Between the piers thin ribs run up the whole height, single ones and pairs with a dark slot between them. Behind them lie nine rows of windows with red-brown
  frames and reddish blinds; the third row from below is twice as high.
- A white ledge, over it a storey with six-sided and pointed windows one above the other, each pair in a border of small knobs, then a parapet of marble slabs
  that stands out on stepped stones.
- The narrow sides have three windows across, the side to the hill has the same ribs and in the middle a tower for stairs and lifts.
- On the flat roof four low houses with zinc roofs and three masts.

## How the sizes were found

The cameras of three photographs were worked out together from the ribs, the piers and the ledges: from the double gate of the Old City (240 m away), from a roof in
the Old City (320 m) and from Azneft square (470 m). What is left over is 1 to 2 picture points, 15 to 40 cm on the house. The scale comes from the length of the
house in the first model, 88.5 m, which agrees with OpenStreetMap.

Heights above the ground at the front, in m: tops of the even rows of windows 4.75, 8.25, then 17.7 to 35.1 every 3.49; the tall row 10.0 to 14.0; white ledge 37.4;
parapet 42.5 to 45.2; piers 46.15. Pairs of windows stand 6.15 m apart, the third pier begins 27.2 m right of the middle.

### Where it leaves the first model, and why

| | first model | now |
| --- | --- | --- |
| highest point | 53.05 | piers 46.2, masts 53.0 (three photographs) |
| outer lines, foot (low x, high x, low y, high y) | -44.62, 44.58, -13.56, 13.44 | -44.25, 44.25, -13.27, 13.45; the steps reach y -19.7 |
| roof | one flat box | low houses set back from the edge, as seen from the Old City |

## What is a guess

- The entrance. Trees hide the foot of the front in every photograph. The map has a path between two lawns that ends at x -1; there the model has a flat roof on four
  piers, five steps and three pairs of glass doors.
- The side to the hill and the left narrow side. They repeat the front and the right side in a simpler form; the plan of the stair tower is that of the map.
- The two lowest rows of windows are only half visible in the photographs.

## Ground

Zero is the paving before the entrance. The street falls towards the Old City; the walls go down to 11 m below zero, so the land may fall by up to 8 m along the
house without a gap.

## Colour

Shares of light sent back, averaged in linear light, red against green and blue against green:

| | red to green | blue to green |
| --- | --- | --- |
| piers, photograph from the double gate | .98 | .95 |
| ribs, same photograph | 1.03 | .91 |
| piers, second photograph | 1.01 | .96 |
| piers of the model, same view as the first | 1.01 | .94 |
| windows, two photographs | 1.11 and 1.12 | .87 and .93 |
| windows of the model, front, from the double gate | 1.27 to 1.30 | .90 to .92 |

The marble is almost white with a breath of yellow, darker streaks under the ledge and the parapet. The windows look reddish from afar because of the blinds; the model
has them in every row below the ledge.

## What the house replaces, and what stands around it within 60 m

OpenStreetMap: way **152302601** is this house; take it out. Way 219678381 (four levels), the wing behind, stays: it is not part
of this model. It touches the back wall between x 14 and 39 from y 6 on and has to begin outside the stair tower (x -5.8 to 14.6, y to 13.5).
The map data lie about 4.3 m too far to the left in the axes of the model (add +4.3, -0.25 to compare).

In metres of the model, x right along the front, y to the back, zero at the entrance:

- **Free room:** nothing within 1.5 m of the walls; before the entrance (x -10 to 8) nothing down to y -21, there are the steps and the roof over the door.
- **Paving:** a strip of pale stone slabs about 6 m wide along the front (y -13 to -19), and the path from the entrance down to the street (x -11 to 6).
- **Lawn:** two pieces before the front, x 8 to 44 and x -47 to -11, both from y -25 to -43, clipped short, sloping down to the street.
- **Trees:** a close row of pines and planes 10 to 14 m high between lawn and street (y -39 to -46); from the Old City they hide the five lowest rows of windows.
  None at the wall.
- **Street** (İstiqlaliyyət): along the row of trees, from (-64, -43) to (41, -50), asphalt, about 8 m lower than the entrance at the right end.
- **Right:** the office house Venesiya Plaza (way 196291860), from x 56 on; a passage about 12 m wide lies between.
- **Left and behind:** the park on the hill, x -54 to -9, y 31 to 99, trees up to 12 m; the ground climbs there.
- A fence and guards stand around the house. They are left out on purpose.

## Numbers

125,351 triangles, 6 materials, 14.7 MB; the hull for cars has 252 triangles. A build takes 22 s on the processor (5 threads), the check 10 s.
The check ends with 0: no open edges, none of 199,771 looks ends on the back of a stone, no doubled faces, outer lines of the hull within 16 cm of the house.
