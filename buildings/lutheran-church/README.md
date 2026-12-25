# Lutheran Church of the Saviour (Kirxa), 1899

28 May street. A gothic church of pale cut stone: a square tower with an eight-sided belfry and a zinc spire in front, two low side rooms, a hall with five windows on each
side, and a small choir behind. Built as it stands in July 2026: red tiles on all roofs, red dormers, cleaned stone, gilded leaves and finials, a gilded star on the spire.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/LutheranChurch.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/LutheranChurch.glb hit=<dir>/LutheranChurchHit.glb
    blender -b --factory-startup --python-exit-code 1 -P view.py -- <dir>/LutheranChurch.glb <pictures> front side street above door corner west back spire tower

`church.py` holds the parts (tower gallery belfry spire portal sides hall apse) and the hull for cars, `build.py` lays them, colours them and writes the file.

## Place and size

The place and the turn of the first model are right: (437.2, 794.2), turn -23.3, the door looks to 28 May street. x is right as seen from the street, y to the back, z up, all in metres.

| | first model | this one | from |
| --- | --- | --- | --- |
| width | 19.4 | 15.2 at the walls, 16.4 over the foot of the buttresses | eight photographs, solved together |
| front to back | -16.7 to 16.0 | -18.65 (lowest step) to 17.8 (hall), 20.4 (choir) | the same |
| top of the star | 44.9 | 45.0 | the same |

**The first outline was too wide by about 4 m and too short by about 4 m.** The outline in OpenStreetMap (way 285609946, 19.0 x 30.5 m) has the same fault; its middle is right within
a metre. The cameras of eight photographs were solved together with the main sizes (middle error 1.3 pixels). The scale comes from a Lada 2107 and people at the gate, from the
height of the steps and benches, and from the distance between the houses on the map; these agree within 3 %.

Other heights: string under the tower window 9.7, eaves of the hall 11.55, its ridge 17.3, cornice of the tower 19.0, foot of the belfry 21.1, tips of the belfry gables 31.0, end of the zinc 41 m.

## What is guessed

- The back gable with its round window and the choir: photographs show them only from inside. Width, height and windows of the choir may be off by a metre.
- The place of the two dormers on the west side (those on the east side are measured).
- The west side is built as the mirror of the east side; the photographs show only its front corner.

## Colour

Averaged in linear light. The stone was measured on a photograph of 2011 with a white car in the same light, because the ones of 2016 and 2026 were strongly coloured by whoever took them.

| | green to red | blue to red |
| --- | --- | --- |
| low front wall, against the white car | .86 | .69 |
| high front wall, against the white car | .77 | .54 |
| stone of the model, front in the sun | .82 to .85 | .62 to .67 |

Glass against stone: .35 in the photograph of 2011 (a white sky stands in it), .20 in the model, on purpose darker. The door is .05 of the stone in the photograph, nearly black; its glass
is somewhat brighter in the model when a bright sky stands in front of it.

## What still differs from the photographs

- The gilded tufts on the gables are one kind of leaf, turned and scaled; the real ones are square bunches of oak leaves, somewhat larger.
- The round tracery in the tower windows has fewer rings than the real one.
- The posters at the fence, cables, cameras and the climbing plant on the east wall are left out. The lamps and the two iron lanterns on the walls are built.

## What it replaces, and what stands around it within 60 m

Out goes OpenStreetMap way **285609946**. Nothing else. In metres of the model:

- **Free room:** 1.2 m round the walls; at the front x -3.2 to 3.2, y -18.7 to -43 stays open, the way from the gate to the door.
- **Front houses** (stay, not built here): two-storey neo-gothic houses of the parish, ways 285609947 (x -88 to -9) and 285609950 (x 8 to 55); their backs lie at y about -26, their fronts at the street, y about -38.
- **Fence and gate** between them, on the street line, y about -40 (the photographs give -43, the map -38.6): black iron bars on a low wall of ochre stone, two ochre gate posts 3 m
  high with small gables, middles at x -2.1 and 2.4, a black iron gate with curls between them.
- **Paving:** grey asphalt from the gate to the steps, 6 m wide; on the east side (x 8 to about 20, y -16 to 18) dark setts with white wavy lines.
- **Trees seen:** two old olive trees at the east wall (about x 11, y -9 and x 14, y 3), a plane tree and a white poplar at the street left and right of the gate (about x -8 and x 9, y -36),
  trees on both sides of the way (y -34 to -24), a row of tall poplars on the west side (x -14 to -24, y -10 to 15).
- **Also:** planters with low walls along the way, black lamp posts with two to four lanterns, benches on the east side.
- **Behind:** way 285609948, its south wall at y about 21.5, one metre behind the choir. West: 285609949. East: 452773921.

## Ground round the walls

0 is the paving at the lowest step. The walls go 3 m into the ground.

| x, y | height | |
| --- | --- | --- |
| 0, -19 (steps) | 0.00 | measured: four risers of 16 cm to the door sill at 0.64 |
| 8, -15 (east corner of the front) | 0.00 | measured: the ledge of the plinth runs level with the paving |
| 8.5, 0 (east wall) | 0.00 | measured, within 5 cm |
| 8.5, 17 (back corner, east) | 0.00 | measured, within 10 cm |
| 0, 20.6 (choir) | 0.0 | guessed |
| -8.5, 17 (back corner, west) | 0.0 | guessed |
| -8.5, 0 (west wall) | 0.0 | guessed |
| -8, -15 (west corner of the front) | 0.00 | measured |
| 0, -43 (pavement at the gate) | -0.7 | measured, within 15 cm; the way rises evenly to the steps |

## Numbers

386,164 triangles, 8 materials, 24.0 MB; the hull has 264 triangles. A build takes about 50 s, the check about 50 s. Two builds gave the same file.
The check ends with 0: no open edges, none of 211,454 looks ends on the back of a stone, no doubled faces, outer lines of the hull within 28 cm of the church. Built without the choir it fails, as it should.
