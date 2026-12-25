# Property Tower, State Service on Property Issues, Heydar Aliyev Avenue

A square glass tower that turns by a quarter on its way up, a red window frame round one corner, a low house with a soft wavy outline, a small round house, a covered garage ramp and
the edge of the pool. Opened 30 March 2023.

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/property/PropertyTower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/property/PropertyTower.glb hit=/tmp/property/PropertyTowerHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/property/PropertyTower.glb /tmp/pictures drone avenue street close corner back above red sky=<some .hdr>
```

`gpu=OPTIX` takes the corner shade from the graphics card and `quick` leaves it out, both for trials. Zero is the middle of the tower on the forecourt; x to the right of the front (the
avenue), y to the back, z up. Place and turn of `first-outlines.json` stay (4233.4, 4447.5, 17.5; -36.4 degrees). Everything on the ground goes on 3 m below zero.

**76,333 triangles, 7 materials, 5 pictures, 6.3 MB, hull 708 triangles; a build takes about 4 s and 0.4 to 0.7 GB.** Two builds give the same file; `check.py` ends with 0 (25 checks).

## In what state it is built

As on the photographs of the opening, 30 March 2023: finished, no crane, no scaffolding. No newer photograph with a free licence was found.

## The known height is wrong, the shape too

There was no first model, only outlines from OpenStreetMap. Two photographs of the same day, one from a drone in front and one from the avenue, were solved together with the
square of the map as scale. 25 corners fit within 1.1 pixels.

| | Said | Measured and built |
| --- | --- | --- |
| Top of the glass | map 126 m, opening speech 125 m, Council on Tall Buildings 114.3 m | 114.1 m, built 114.3 m |
| Top of the machine house | | 116.6 m |
| Turn | "2.6 degrees a floor, about 90 in all" | 84.6 degrees, with the clock seen from above, even from foot to top |
| Plan | 26.2 x 28.9 m | the same at the foot, 26.8 x 27.0 m at the top |
| Low house | one floor | roof at 5.2 m; its outline was traced from the drone and lies within 1 to 3 m of the map, except the tongue to the right, which ends at x 39 and not at 47 |
| Red frame | | 61.4 to 68.2 m, two floors, from the middle of the front round the right corner |

The 125 m may count the floors below the ground.

## What is guessed

- Back and left side of the tower: the same glass; the louvres of the 26th row there are placed like those in front.
- The back of the low house behind the tower: a smooth line between the two ends one can see, from the map.
- Which panes stand without a blind, floor by floor, follows the drone photograph roughly.

## Colour

Glass: grey green to sea green with pale blinds behind most panes; sends back about 27, 38 and 39 percent of the sky. Thin grey metal lines. Fascia of the low house white (0.66), its
roof pale stone. Frame: crimson (0.43, 0.017, 0.04).

## What lies round it (for the map, in metres of the model)

- The avenue runs along the front, its near kerb at y -64. Two mouths lead in from it: x -18 to -6 and x 2 to 12.
- y -62 to -43: three beds of grass with dark pines and shrubs: x -46 to -20 (rounded right end), x -13 to 2 (trees close together, a red low hedge in front), x 10 to 46.
- The yard: dark grey asphalt from x -44 to 20, y -43 to 34, white arrows, eight white parking bays at y -41, x -40 to -20.
- The pool (part of this model: rim 32 cm high and still turquoise water): from the wavy house to x 44, y -42 to 27.6. No road there.
- Left border at x -45: a white kerb and a clipped dark hedge from y -42 to 52. Right border at x 49: paving 4 m wide, a fence with a row of small trees, then the petrol station
  with green roofs (from x 57).
- Back, y 34 to 45: a long low house, one floor, dark grey front, brick red flat roof, x -39 to 47 (not in this model).
- Left of the hedge, 40 to 45 m further: the oval glass house with five floors.
- Must not be there: any tree or lamp inside the yard, the two low bodies the map draws right of x 40.
