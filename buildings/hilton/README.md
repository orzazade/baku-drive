# Hilton Baku

Tower hotel on Azadliq Square, 2009 to 2011. A slab with a bent blue glass front, cream strips at every floor, a round glass body that grows out of it towards the top, a cream foot of four floors and a round roof over the drive.
Built as it stands in the photographs of 2024 and 2026, without the hotel's name: plain cream panels stand where it was.

| File | What it does |
| --- | --- |
| `build.py` | makes `HiltonBaku.glb` and `HiltonBakuHit.glb` |
| `shape.py` | the solved numbers: outline, heights, the round body |
| `tower.py` | every part of the hotel, and the hull |
| `textures.py` | makes `textures/`: rooms behind the panes, cream cladding |
| `view.py` | pictures from the photographers' spots and from the street |
| `check.py` | the numbers for `kit/check.py` |

Place and turn stay as in `first-outlines.json` (`at` 598.9, 235.1, -13.2, turn 69). The front looks to +y in the file. In the code it looks to -y; everything is turned by half a turn at the end.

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

Measured in the photographs: glass (10, 90, 165) in the sun of September 2026, (35, 75, 110) under a grey sky, so the share of the sky it sends back is red .03, green .15, blue .32. Cladding (200, 190, 165) in the shade, (245, 220, 160) in evening sun.

## What stands and lies within 60 m

For the map. Zero is the pavement before the round roof.

- **Before the front (east-north-east):** a drive goes under the round roof, two lanes, dark asphalt with a paved island; it must stay open. Then the wide side street of the square, then Azadliq Square: grey block paving, lawns with a cream stone kerb, plane trees and low conifers.
- **South:** Neftçilər avenue, many lanes, part of the race track. Along the pavement a low red-brown planter wall with a clipped hedge, and trees. On race days stands and fences; leave them out.
- **North:** a side street, about 20 m wide, then old houses of four floors with domes on their corners.
- **Back (west-south-west):** a yard and an office house with a white roof edge, about 25 m high, close to the foot.
- **Lamps:** black posts in the old style, 8 to 9 m, each with two or three round white lamps, on the square and the avenue.
- **Ground:** level before the front. The first `at` puts the pavement at -13.2; the mall across the avenue stands at -24.4. By the photographs the difference is only 3 to 6 m, so one of the two heights is likely wrong.

## What still differs

- Guessed: the foot of the back and of the north end, the roof behind the edge. No photograph of them.
- The hall under the round roof is only seen at dusk from afar; doors and lamps there are my own.
- The panes mirror one general sky; in the photographs neighbour houses show in them.
- No lamps on the edge of the roof, no steel arms for the window cleaners.

## Numbers

373,227 triangles, 7 materials, 24.8 MB, hull 332 triangles. The build takes about 25 s on a Linux laptop (processor, 6 threads) and 0.8 GB of memory; the check 16 s. Two builds give the same file.
Outer lines in the file, x then y: foot -42.8 to 46.5 and -14.2 to 15.6; with the round roof over the drive to 23.3. Highest point 99.2 (a thin mast).
