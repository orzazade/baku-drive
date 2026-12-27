# The old stone buildings between the lanes

Two inns, two mosques, two baths and the Khans' palace. Each has its own pictures inside and stands on the slope of the game: its zero is the street at its own point in `../old-city/place.json`.

    nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/BukharaInn.glb        (add gpu=OPTIX for a trial)
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <folder>/BukharaInn.glb hit=<folder>/BukharaInnHit.glb

| Name | What it is | Triangles | MB |
| --- | --- | --- | --- |
| `BukharaInn` | closed walls, deep pointed portal, eight-sided court with niches and a fountain | 126,022 | 8.5 |
| `SmallInn` | portal on nine steps to Asaf Zeynalli; five glazed arches to the lane behind, white tent over the court | 106,154 | 8.0 |
| `MurtuzaMosque` | low box of stone, high pointed niche with a carved door, flat dome, long stones along the street | 40,817 | 4.8 |
| `KhidirMosque` | tall block of old stones in many shades, round merlons, windows of pierced stone, door up ten steps | 88,085 | 7.1 |
| `KhansPalace` | long wing, portal with an open passage one can walk through, garden side with a tiled fountain | 174,260 | 11.4 |
| `KhansHouse` | the second wing to the north | 109,231 | 8.0 |
| `GasimbeyBath` | rough walls, terrace with eight stone domes, pointed door in a corner, steps and a pier with a gate | 233,425 | 12.9 |
| `UndergroundBath` | terrace with six plastered domes, a ditch under a steel frame that one enters from the lane | 208,628 | 14.7 |

`stones.py` has the parts they share, `inns.py`, `mosques.py`, `khans.py` and `baths.py` the buildings. `sizes.json` holds the outlines; `check.py ... measure` writes them again after a wall was moved on purpose.

## Ground

- `BukharaInn` needs a hole (`holes` in place.json): its court is level and the street climbs 0.7 m through it.
- No other one needs a hole. The ditch of the underground bath starts at the level of the lane in the east, and its floor follows the ground; the terrace is what stands high. The court before the bath of Gasim bey is the street itself.
- The floor of the passage in `KhansPalace` lies 5 cm over the ground of the game and climbs with it. The hull is open there.
- `MurtuzaMosque` stands 18 cm over the street, so that the street does not come through the floor of the niche.
- Outside the outlines of the map lie: the steps of `KhidirMosque` (1.6 m into the lane), the paved strip of `MurtuzaMosque` (2.3 m), the rail of the palace (1.3 m), its fountain, lamps and benches (up to 26 m behind the portal), the pier of the bath of Gasim bey (3.4 m).

## Sizes

Outlines: free map. Heights: counted in the photographs from the width of the front, doors and cars; likely right within half a metre.

| Name | Height over the street | From |
| --- | --- | --- |
| `BukharaInn` | wall 5.1, portal 5.7 | front 27 m wide |
| `SmallInn` | front 6.6, row of arches 3.4 | door, people |
| `MurtuzaMosque` | portal 5.4, wall 4.3, dome 6.3 | front 11.8 m wide |
| `KhidirMosque` | 6.0, with merlons 6.6 | wall 8.6 m wide, window |
| `KhansPalace` | wing 8.3, portal 10.3 | front 28.9 m wide |
| `GasimbeyBath` | wall 3.4, highest dome 5.4 | door |
| `UndergroundBath` | terrace 0.3 in the west, 2.6 in the east | photographs from the lane |

## Guesses

- `KhansHouse` as a whole: no photograph; stone and windows of the palace on the outline of the map.
- Backs of the mosques and the outer walls of both inns away from the lane; the wood behind the arches of `SmallInn`; what the shops show.
- Size and place of each dome: counted and placed by eye on the photographs, no plan of the domes.
- The two parts of the window front of `KhidirMosque` that the map shows 1.2 m apart are one flat wall in the photographs and here.
- The door carving, the oval with writing and the tiles are plain shapes of the right size and colour. Nothing on them can be read.

## Not there

- The glass over the ditch: only its steel frame. The kit has no clear glass that shows what lies below. The hull is closed there.
- The carved gravestones in the wall beside the Murtuza mosque: their place is not clear from the photographs.
- The trees of the palace garden.
- The Beyler mosque: no photograph that is surely of it was found on Wikimedia Commons, and the map gives a point without an outline. Lane houses stand there until there is one.
