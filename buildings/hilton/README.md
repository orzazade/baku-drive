# Hilton Baku

Tower hotel on Azadliq Square, 2009 to 2011. A slab with a bent blue-grey glass front, cream strips at every floor, a round glass body that grows out of it towards the top, a cream foot of four floors and a round roof over the drive.
Built as it stands in the photographs of 2024 and 2026, without the hotel's name: the band with the square lattice windows runs on where it was.

| File | What it does |
| --- | --- |
| `build.py` | makes `HiltonBaku.glb` and `HiltonBakuHit.glb` |
| `shape.py` | the solved numbers: outline, heights, the round body |
| `tower.py` | every part of the hotel, and the hull |
| `plan.py` | writes `ground.json`: paving, drive, lawns and trees round it |
| `textures.py` | makes `textures/`: rooms behind the panes, cream cladding |
| `view.py` | pictures from the photographers' spots and from the street |
| `check.py` | the numbers for `kit/check.py` |

Place and turn stay as in `first-outlines.json` (`at` 598.9, 235.1, -13.2, turn 69). The front looks to +y in the file. In the code it looks to -y; everything is turned by half a turn at the end.

## Round 2 (26 December 2026)

- **Glass.** The panes were tinted strong blue. Now they are a dark, nearly grey mirror (blue 1.36 times red) that takes its colour from the sky, a little rougher (.06 to .07). Two rooms of 24 have a blind, before it was every third; so neighbours look alike.
- **Band.** Lattice windows all along it, in front (ten on the right instead of five) and at the back over the south block.
- **Foot.** The strip under the front and under the hall was plain and grey. The plinth now goes on down in level courses with upright joints, in the cream of the walls, to 3 m below zero. The cream is a little less yellow.
- **Planter** along the avenue before the south end: a low red-brown wall with a clipped hedge (`kit/clipped.py`).

Colour strength of the glass (saturation of the mean colour, same spots of view):

| | from the race track | from the sea | from the corner | from the street |
| --- | --- | --- | --- | --- |
| Round 1 | 50 % | 38 % | 23 % | 35 % |
| Round 2 | 16 % | 10 % | 21 % | 16 % |

Photographs: 1 % under a grey sky, 12 % from the square, 27 % from the sea, 60 to 63 % from the race track (one photograph, strongly coloured). Colour of the panes: 96 106 111 of 255 (round 1: 52 107 152).

## Shape

Seven photographs were solved together (cameras and sizes, about 600 marks, mean miss .2 to 1.1 pixels), with the map as a second witness:
2026 from the race track, 2024 and 2012 from the square, 2017 from the boulevard, 2019 from the Old City, one from the square with the north corner, one from the avenue at dusk. The south end comes from a photograph of the Park Bulvar mall with the hotel behind it.

**What was wrong in the first model.** It was 101.5 m high, 84.6 m long and 20 to 33 m deep, with a straight front. Right is:

| | metres |
| --- | --- |
| Length of the front | 87.2, bent like a flat S: 1.5 m in, then 4.7 m out towards the north |
| Depth | 20 to 24; the south block at the back stands 4.75 m further out (the map shows it too) |
| Cream foot | to 21.1, floors of 4.25 |
| Strips | 16, from 24.15 to 71.4, every 3.15 |
| Band with lattice windows | 74.2 to 78.35 |
| Edge of the roof | 82.5 |
| Round body | radius 10.5 at 24 m, 12.1 at 71 m, 12.5 at the top; the top is cut aslant, 95.5 in front, 91.5 at the back |
| Round house on top | 96.4 |
| Round roof over the drive | radius 13, open to 6.2 m for cars, top 12.9 |

## Colour

Round 1 took the glass from one strongly coloured photograph. Measured there: glass (10, 90, 165) in the sun of September 2026, (35, 75, 110) under a grey sky, from which came red .03, green .15, blue .32; now it is .118, .143, .160. Cladding (200, 190, 165) in the shade, (245, 220, 160) in evening sun.

## What stands and lies within 60 m

`ground.json` holds the lines of the paving, the drive, the lawns and the rows of trees, after OpenStreetMap (ODbL).

For the map. Zero is the pavement before the round roof.

- **Before the front (east-north-east):** a drive goes under the round roof, two lanes, dark asphalt with a paved island; it must stay open. Then the wide side street of the square, then Azadliq Square: grey block paving, lawns with a cream stone kerb, plane trees and low conifers.
- **South:** Neftçilər avenue, many lanes, part of the race track. Along the pavement a low red-brown planter wall with a clipped hedge (in the model), and trees. On race days stands and fences; leave them out.
- **North:** a side street, about 20 m wide, then old houses of four floors with domes on their corners.
- **Back (west-south-west):** a yard and an office house with a white roof edge, about 25 m high, close to the foot.
- **Lamps:** black posts in the old style, 8 to 9 m, each with two or three round white lamps, on the square and the avenue.
- **Ground:** level before the front. The first `at` puts the pavement at -13.2; the mall across the avenue stands at -24.4. By the photographs the difference is only 3 to 6 m, so one of the two heights is likely wrong.

## What still differs

- Guessed: the foot of the back and of the north end, the roof behind the edge. No photograph of them.
- The hall under the round roof is only seen at dusk from afar; doors and lamps there are my own.
- The panes mirror one general sky; in the photographs neighbour houses show in them.
- The real glass is a cool blue in full sun; ours is greyer on purpose, because the game's sky is very blue itself.
- No close photograph of the foot: the courses of the plinth are my own.
- No lamps on the edge of the roof, no steel arms for the window cleaners.

## Numbers

440,000 triangles, 8 materials, 29.2 MB, hull 344 triangles. The build takes about 25 s on a Linux laptop (processor, 6 threads) and 0.8 GB of memory; the check 16 s. Two builds give the same file.
Outer lines in the file, x then y: foot -42.8 to 46.5 and -14.2 to 15.6; with the round roof over the drive to 23.3. Highest point 99.2 (a thin mast).
