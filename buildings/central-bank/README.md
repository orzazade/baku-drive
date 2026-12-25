# Old head office of the Central Bank, 90 Rashid Behbudov Street

A folded front of gold mirror glass between two black glass towers, a pointed back, a black canopy with the name, steps, and a low terrace round the back. Faces Heydar Aliyev Park.

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/bank/CentralBank.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/bank/CentralBank.glb hit=/tmp/bank/CentralBankHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/bank/CentralBank.glb /tmp/pictures street door corner back above far dusk park side rear flowers sky=<some .hdr>
```

`gpu=OPTIX` takes the corner shade from the graphics card and `quick` leaves it out, both for trials. Zero is the middle of the first outline on the forecourt; x to the right of the front
(the park), y to the back, z up. Place and turn of `first-outlines.json` stay (245.9, 957.9, -13.4; 71 degrees). Everything on the ground goes on 3 m below zero.

**54,339 triangles, 7 materials, 5 pictures, 4.2 MB, hull 264 triangles; a build takes about 4 s and 0.4 to 0.7 GB.** Two builds give the same file; `check.py` ends with 0 (30 checks).

## In what state it is built

As between 2012 and 2022: the name over the door is "Azərbaycan Respublikasının Mərkəzi Bankı" (until about 2009 it was "Milli Bank"). The newest photograph with a free licence, 3 September 2022,
shows one tower and a part of the front, unchanged. In 2026 the bank has its new tower on Heydar Aliyev Avenue; what the old house looks like since then was not seen.

## The first model had the wrong shape

It stretched the towers over the whole outline of the map and set them square to the street. The map itself has two parts: a tall one of glass, 46 m wide, and a low one with "2 floors", 68 m wide.
Five photographs from the front, the side and the back were solved together, 93 corners and pane lines, all within about 1.5 pixels: every wall but the middle of the front stands at 45 degrees.

| | First model | Measured and built |
| --- | --- | --- |
| Width of the bank | 66 m | 45.2 m |
| Towers | 14.6 x 29 m, square to the front | 9.3 x 9.3 m, corner to the front |
| Front | middle pushed forward | middle drawn back (y -19.2), two sharp folds in front of it (x 9.7, y -24.2) |
| Back | flat, y 24 | two walls that meet in a sharp corner at y 8.1 |
| Top of the towers | 60.15 m | 52.3 m |
| Top of front, upper storey | 51 m | 44.9 m, 48.8 m |

The photographs give the shape exactly, the size less so. It comes from the map (46 m), the statue, the fountain and the house of Ata Bank in the pictures (44 m), and from the storeys: two rows of
panes are one floor, 3.82 m. The middle was taken. All lengths may be 4 percent off.

## What is guessed

- The low part of the map round the back (x -34 to 34, y -3.2 to 26). Two photographs from behind see the gold glass down to about 2 m, so no house of two floors stands there. Built as a terrace
  1.7 m high over a garage, with a granite wall and a fence.
- The steps: a bus hides them on the only sharp photograph; one sees some dark treads left of it. Twelve steps, 19 m wide, between two low walls.
- The way in, under the canopy: gate, door, two pillars and the gold glass beside them are placed after one photograph at dusk.
- Which windows are light or stand open. On the photographs only each second row has windows; the rows between hide the floors. So it is here.

## Colour

Gold glass: sends back 62, 29 and 7 percent of the sky, with a brown orange behind it; windows with the light in the blind are yellower. In deep shade the folds glow red orange, because they mirror
each other. Lines: pale copper. Black glass: about 7 percent, a little blue. Granite of the steps nearly black.

## What lies round it (for the map, in metres of the model)

- In front: four lanes of Rashid Behbudov Street, one way, middle at y -65, bus stop at x 1, y -55; a pavement of stone slabs at y -52; trees between y -50 and -39 from x -44 to 47, thick round
  ones and dark conifers, with a gap in front of the door (x -10 to 8), a footpath in the gap.
- The map draws a drive at y -27. The steps of this model reach to y -31.6 and the canopy to y -33.6 (7.8 m clear): lead the drive past at y -35 or below.
- Parking left (x -44 to -18, y -40 to -15) and right (x 13 to 49, y -37 to -19). Lawn right of the bank, x 24 to 49, y -16 to -3. A lamp with two arms and a flagpole left of the front, about x -26, y -30.
- Trees on the left side, x -49 to -34, y -14 to 39; a big willow and conifers at the back right, x 16 to 34, y 2 to 20, stand so close that they hide the lower half of the back wall. They need
  holes in the terrace or stand just outside it.
- Right: drive with a gate at x 43, y 9. Behind: a wall 3 m high, painted all over in 2008, from (-36, 27) by (-35, 48), (0, 44) to (48, 31); two sheds at (-29, 45) and (-44, 45).
- Streets on the other sides: Fuzuli Street at x -68, Shamsi Badalbeyli Street at x 58, one lane of Suleyman Rustam Street behind, from (60, 32) by (16, 50) to (-60, 64).
- The park over the street: polished stone, the statue at (-9, -120), three fountains behind it at y -161, -191 and -221.
- Must not be there: the first model's wide towers, and any house on the low part of the outline.
