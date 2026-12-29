# Demirchi Tower, Xocalı prospekti 37

Folder `demirchi-tower/`, name `DemirchiTower`. An office tower of 25 floors and 107.6 m, all glass: two strips of pale turquoise glass, a blue strip between them that folds in and out, and big pink plates that turn out of the strips like open doors, one above the other and round the corners. Below it a dark glass hall further back, with a steel canopy before the turning door.

- Place: OpenStreetMap way 389885584 ("Dəmirçi Plaza"), turn 350: the model's front (-y) looks south, to the avenue. It takes the place of that box. The outline covers the ring of the map by 0.96 (with the sign of the turn changed 0.69: the tower is almost a rectangle).
- Zero is the pavement before the door; -26.9 in `at` is **estimated** from the land. The walls go down to -4 m.
- `Glazing` is every pane, the pink ones too; `Lamp` is the lights under the white soffit and over the door.
- `ground.json` holds the forecourt. The two stone beds with small cypresses belong to the model.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/DemirchiTower.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/DemirchiTower.glb hit=<dir>/DemirchiTowerHit.glb
      blender -b --factory-startup -P view.py -- <dir>/DemirchiTower.glb <pictures> photo left street door back air sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`street`, `photo` and `left` stand where the three photographers stood.

## Sizes and where they come from

- Two photographs were solved together with one set of sizes (middle error 2.6 pixels), the third fits them. Width and depth of the map (44 x 29 m) both fit.
- Height 107.6 m. The list said 91 m; Wikipedia's list of tall buildings in Azerbaijan gives 107 m and 25 floors for a "Demirci Plaza Tower", most likely this one.
- One floor 4.15 m, two rows of glass; the glass body starts 8 m above the pavement; a pink plate stands out 0.8 m at its free edge.

## What is seen and what is guessed

- Seen: the front, the canopy, the hall, the edges of both short sides with the plates that go round the corners.
- Guessed: the back (the same plates, mirrored), the rear half of the short sides, the low part behind the tower (outline from the map, height not known), the box on the roof, the panes of the short sides.

## Still wrong

- The real glass lets you see the floors and curtains behind it; here it is a closed skin.
- No letters on the door: the photographs show only a part of the name.
- The three steps between the stone beds are left out; the forecourt is flat.
- The photographs are from about 2012 to 2014. Signs put up later are not known.
