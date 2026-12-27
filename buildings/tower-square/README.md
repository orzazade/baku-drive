# The houses round the square of the Maiden Tower

Seven models, one file each. `build.py` lays the one whose name the output file has:

    nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=CornerHouse.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- CornerHouse.glb hit=CornerHouseHit.glb

The game's `tools/heroes.zsh` has to call this folder once for each name. Place, zero and what each one replaces: `../old-city/place.json`. All have x to the east, y to the north, no turn; their height counts from the Maiden Tower's zero
(17.7 m under the game's), so `z` is the same for all. The shared parts are `../old-city/lane.py` (stones, windows, doors, iron) and `../old-city/house.py` (whole houses).

| Name | What it is | Triangles | MB | Photographs used |
| --- | --- | --- | --- | --- |
| `CornerHouse` | Two storeys at the corner behind the bath, 4 windows to the square, 6 to the lane, fluted piers, gables over the windows; the plain house behind it | 84,291 | 7.4 | front and corner, several years |
| `GasimbeyInn` | Low inn of Gasim bey: blank walls, portal with two carpets, domes, chimneys, terrace; yard with the open pavilion under a metal dome | 112,270 | 8.4 | front, yard, pavilion |
| `MadrasaMosque` | Stone cube with a low dome and an arched door; the three-storey house with wooden bays behind it | 90,756 | 7.4 | mosque; house only from the tower's top |
| `TowerGarages` | Low row by the avenue: red gates, four small shops | 27,034 | 4.0 | front from the avenue |
| `CourtRow` | Seven houses north and west of the bazaar: five storeys with a stone bay, the blunt cream house, the cafe under vines, plastered houses | 258,160 | 17.7 | from the tower's top and across the court |
| `HajinskiHouse` | The house of 1912 east of the tower: gable, round bay, corner tower with an open lantern | 198,031 | 13.1 | main front |
| `TowerGarden` | Small things on the game's own ground: kerbs of the lawns, floodlights, lamps with three globes and with one lantern, flower beds, sitting stone figure, board by the door, benches, bins, racks with carpets | 96,132 | 9.5 | garden, door side |

`CourtRow` is over the 15 MB of one house because it is seven houses in one file.

Night: `HeroLamp` (lamps) and the lit cells of `HeroPane` (shop windows, the top row of `pane_color.jpg`) are the parts that glow.

## Sizes

Outlines are those of OpenStreetMap. Number and place of the windows on the fronts named above are counted on photographs. Heights are estimated from people, doors and the known 28 m of the tower in the same picture, right to about half a metre.
`sizes.json` keeps the outer lines of each finished model, `check.py` fails when they move.

## Guessed

- `CornerHouse`: the north wall and the plain house in the west.
- `GasimbeyInn`: place of the domes on the roof, the back; the glass roof is simpler than the real one.
- `MadrasaMosque`: where exactly the mosque stands (about 1 m), all sides of the three-storey house.
- `TowerGarages`: the back wall. The shops have no names; the real ones do.
- `CourtRow`: all fronts that do not look at the court; the two plastered houses in the west.
- `TowerGarden`: the exact place of each lamp, floodlight and bench (about 3 m); the carpet racks change every day. It follows the heights in `../old-city/land.py`; where the game's ground differs, a thing floats or sinks.
- `HajinskiHouse`: the fronts to the lane and to the avenue follow the style of the main front, their windows are not counted. The carved heads and the pictures on the blue tiles are left out.

## Still different

- Real walls carry wires, meters, more air conditioners and signs.
- The street in front of the inn is rougher; ground is the map's work (`../maiden-tower/ground.json`).
- The carved gate ruin beside the mosque (photographed about 2012) is not built: its place is not sure.
