# The office of the President (Prezident Administrasiyası, İstiqlaliyyət 19)

Folder `president-office/`, name `PresidentOffice`: the white marble house of 1978 to 1986 above the Old City, on a base of red-brown granite with terraces before it. Only what one sees from
public streets and squares, only from public photographs (SOURCES.md). Place and turn are those of `first-outlines.json` (OpenStreetMap way 152302601) and did not change.

**THE HEIGHT DID CHANGE: IN ITS OWN FILE THE WHOLE HOUSE NOW STANDS 8.45 M HIGHER THAN IN ROUND 1 (`LIFT` in `office.py`). THE PLACE STAYS AS IT IS, NOBODY HAS TO MOVE ANYTHING. The street before the
right corner has to lie at about -5.9 m of the model.** See "The height".

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/PresidentOffice.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/PresidentOffice.glb hit=<dir>/PresidentOfficeHit.glb
    blender -b --factory-startup -P view.py -- <dir>/PresidentOffice.glb <pictures> photo cross corner street door near side fins band hill above sky=<some .hdr>
    python3 ground.py                                        writes ground.json

`build.py` also takes `gpu=OPTIX` (faster, for trials), `keep=1` (hidden faces stay: 10 s instead of a minute), `quick`, `heavy=30` and the names of parts (`front back ends roofs yard`).
`check.py` takes `own=1` (only the checks of this house, 3 s) and `spoil=base|terraces|windows|poles|foot`, which breaks the house in memory: then it has to fail. `office.py` is the whole house;
its heights count from the zero of round 1, take 8.45 m more for the finished file. The view `photo` stands where the photographer of the picture on president.az stood.

## What changed in round 2

- **The base.** Two storeys of granite between flat piers, over them a plain band 2.7 m high that stands out 1.6 m, with the shallow relief of linked little houses in its lower half (one every 2.13 m) and
  a round sign with a star of our own. Three doors in granite frames under the sign, one double door at each end of the front.
- **The white part.** Ribs stand 1.15 m before the wall and 1.5 m before the panes (0.4 m in round 1). Windows 1.75 m wide with red-brown frames, a leaning slab under each, a gable over each window of the
  second row, half a bay with a plain strip and a dark slot beside the piers. The parapet lies 1 m, the honeycomb storey 2.3 m behind the piers.
- **The stone.** Own pictures of marble and granite; the marble is white, no longer grey-green.
- **The ground.** Four terraces, steps to the doors, walls to both sides, 1 m light posts, clipped bushes, three flag poles. Everything goes down to 4.65 m under the street, and the check looks at 3 m.
- The plain corner behind each front pier, with a lower top, and on the narrow sides a white ledge with tall fins before dark glass.

## How the sizes were found

The camera of the picture on president.az was worked out from piers, ribs, parapet and the rows of windows of round 1 (which three far photographs had given). What is left over: 2.6 picture points, 16 cm on
the house. It confirms the rows of windows, the parapet and the piers to about 10 cm. Six even rows, not seven: the brief counted one more. The ledge came out 0.6 to 0.9 m lower than in round 1, the
honeycomb windows 0.7 m lower.

| over the street at the right corner | m | in the file |
| --- | --- | --- |
| lowest terrace, third, second, upper | .85, 2.4, 3.45, 5.45 | -5.05, -3.50, -2.45, -0.45 |
| band of the base, from and to | 15.2, 17.9 | 9.30, 12.00 |
| top of the parapet, top of the piers | 59.3, 60.5 | 53.40, 54.60 |

Terraces: heights from Mapillary 299438331755206, by the scale of the piers beside them, good to half a metre. How far out they reach is taken from the lawns of OpenStreetMap.

### The height

In round 1 trees hid the foot, and the zero was put at the lowest white row. In truth the street lies 14.35 m under that zero. In the game the street beside the Philharmonic lies about 6.6 m under it
(`philharmonic/land.py` and the places of both houses), so most of the base would have been under the ground.

Measured in the game on 27 Dec 2026 (`target/look/inmodel.py` there): the street climbs from -6.15 m at the right corner to about 0 at the left one, 7 m on 92 m. The lift was 7.0 before that, now it is
8.45 (between 8.0 and 8.45 only this height passes every check: at the others one look in 237,000 slips through a seam). With that the lowest terrace begins where the street drops to its level (x 27.5), the third lies level with the street right of the steps, and the upper one meets the street at the left end, as in the
photograph from the Philharmonic. On the left the lower terraces lie inside the slope. `floors.json` (written by `ground.py`) tells the map maker where the land has to stay under the terraces and the steps; it
is copied to `mapdata/heroes/president-office-floors.json` by hand.

## Outer lines

| | first model | round 1 | now |
| --- | --- | --- | --- |
| white part (low x, high x, low y, high y) | -44.62, 44.58, -13.56, 13.44 | -44.25, 44.25, -13.27, 13.45 | -45.0, 45.0, -13.27, 13.45 |
| band of the base | | | ±46.0, front at y -14.87 (relief -14.93) |
| terraces | | steps to y -19.7 | ±46.86, y -44.46 to 6.75 |

Wider than the plan of the map by 0.4 m at each end: the photograph shows the plain corner standing out beyond the front pier. Way 219678381, the wing behind, begins at the back wall between x 14 and 39.

## Colour

Average in the picture, 0 to 255:

| | photograph (Mapillary 458…, sun) | model, same light from the left |
| --- | --- | --- |
| marble piers in the sun | 199 197 190 and 204 196 186 | 210 209 207 |
| marble in the shade | 145 135 138 | 89 93 104 (the test sky is blue and the city that throws light back is missing) |
| granite band | 119 91 89 | 123 91 90 |
| panes of the base | 148 128 127 | 115 109 116 |

The texture itself: marble about 222 218 209 on the corners times a picture of 0.92; granite 0.222, 0.094, 0.076 of the light (linear) times 0.80.

## Guessed, and what no photograph shows

- The back and the left narrow side: they repeat the front and the right side.
- The broad steps: trees hide them. The map has a gap between the two lawns (x -10.6 to 7.0), there they are.
- The left half of the terraces mirrors the right one. The lowest terrace on the left ends 1.9 m earlier, for the pavement.
- The fins of the narrow side are seen only at a flat angle; number and spacing are read off, the glass behind them is a guess.
- The number of flag poles: photographs show two, a third is likely.

## What still differs

- The panes of the base are darker than in the photograph, where they mirror a bright sky.
- The marble of the real house has brown runs under the honeycomb storey; ours has weaker ones.
- The flag on the pole over the sign is left out, the pole stands. Guards, fence and cameras are left out on purpose.
- The wing behind, with its stepped roof edge, belongs to another way of the map and is not built.

## Around it

`ground.json` brings the pavement, the granite at the foot of the steps, two beds and twelve conifers (five of them on terraces, with `up`). İstiqlaliyyət Street runs past at y -49 to -58, the side street
Niyazi from (47, -50) to (57, 31), close to the granite wall at x 46.9. Right of it the pink house, Venesiya Plaza (way 196291860), from x 50 on.

## Numbers

447,950 triangles, 7 materials, 11 pictures up to 2048 px, 37.3 MB; the hull for cars has 444 triangles. A build takes about 70 s on the processor (6 threads), the check 140 s.
The check ends with 0: no open edges, none of 235,746 looks ends on the back of a stone, no doubled faces, outer lines of the hull within 16 cm of the house. Each of the five `spoil=` runs ends with 1.
