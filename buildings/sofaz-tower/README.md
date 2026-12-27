# SOFAZ Tower

The head office of the State Oil Fund on Heydar Aliyev Avenue, opened on 29 December 2014, 140 m south-west of the Central Bank. Made from code. `shape.py` is the form as
numbers, `tower.py` the glass shaft, the pillars, beams and drum, `podium.py` the round podium with the porch, `textures.py` the pictures, `view.py` the eyes for the test
pictures, `check.py` the proof, `lines.json` the outer lines it holds. Shared code is in `../kit`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `SofazTower.glb` | 82,376 | 10 | 6.2 | 5 to 6 s, under 0.5 GB |
| `SofazTowerHit.glb` | 524 | | 0.1 | closed bodies; the porch is open up to its door |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/sofaz/SofazTower.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/sofaz/SofazTower.glb hit=/tmp/sofaz/SofazTowerHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/sofaz/SofazTower.glb /tmp/pictures street door corner back above top sky=<some .hdr>
```

`quick` leaves the corner shade out, for trials. Two builds gave the same file. Zero, place and turn are those of `first-outlines.json`. Everything that touches the ground goes on
3 m below zero.

## It is one tower, not two

The order speaks of two glass bodies side by side. The photographs show **one square glass shaft** between four free-standing white pillars, on a round podium. The two dark glass bodies one
sees next to it in the drone picture of June 2026 are other houses on the far side of the avenue.

| | Known | First model | Now |
| --- | --- | --- | --- |
| Top of the drum | 117 m | | 117.0 m |
| Tip of the mast | 140 m | 119 m | 132.1 m (measured twice, see below) |
| Podium, radius | 27.5 m on the map | 27.9 m | 27.9 m |
| Shaft | 26.6 by 29.3 m on the map | 26.6 by 28.2 m | 26.6 by 28.2 m |
| Pillars, outer lines | | ±17.1 by ±18.0 m | ±17.4 by ±18.4 m |
| Upper edge of pillars and beams | | | 112.1 m |

The foot is that of the first model. The pillars stand 30 to 40 cm further out, because the photographs show 1.6 m of free air between them and the shaft; so the outer lines of the first model
are left there by more than 5 cm. The landing before the porch ends where the first model ended (y -32.3); the two flagpoles stand at y -35.

### How the sizes were found

The cameras of two of the photographs that gave the Central Bank also show this tower. They were solved again with the points of both houses together: average miss 1.2 pixels, worst 2.8 (0.4 m).
From them come all heights, the pillars and the porch. The mast ends at 132.1 m there, and at about 131 m in a third photograph; the 140 m in the press may count from the lowest basement.
In the photographs this tower stands about 3 m nearer to the avenue, seen from the bank, than on the map. That can be the map or the bank; the place was left as it was.

## Shape and glass

- Shaft: 12 panes on each side, storeys of 4 m, the two on top taller. Corners cut in by half a metre. Two skins: behind the blue-green outer glass a pale green wall with dark windows two
  panes wide, in the picture of the panes, not see-through.
- Between 57 and 61 m an open storey for machines: dark louvres between grey posts, white ledges above and below; on the long sides glass in the middle.
- Four white pillars, 1.44 by 3.6 m, on the diagonals, held by ten dark arms each. From their tops beams run level to a round drum of two steps with the mast.
- Podium: three bands of cream stone, the middle one with a carved chain of long eight-cornered links, bands of glass between them, a hall with 7.5 m of glass at the ground.
- Porch: 5.7 m wide, 9.65 m high, deep, with a bronze door of two leaves and golden stars, in a recess with glass on both sides.

## Colour

Linear red / green / blue in the photographs: podium stone in full sun .87 / .81 / .62, pillars under cloud .66 / .65 / .63, glass under cloud .08 / .10 / .12, glass under blue sky
.14 / .30 / .48. The stone was set by the first, the white by the second, the glass between the last two.

## What the map must do, within 60 m

- Take away: the plain houses of OpenStreetMap ways 357399626 (podium) and 357399578 (shaft).
- Drive: a road of dark asphalt leaves the avenue's side lane at (45, -58), passes the porch at y -42 to -45 and comes back at (-30, -61). Between it and the porch pale square slabs.
- Lawns with low flower beds and clipped shrubs right and left of the porch and along the foot of the glass; the two flagpoles (12, -35.6) and (15.2, -35.2) stand in the right one. Their flags are in flag-pole/places.json.
- Small white lamp posts, 3 m, with flat round heads along the drive; black polished low walls and a grey metal fence with a gate at the right end of the drive.
- Along the avenue: a clipped hedge, 0.8 m, dark cypresses 6 to 10 m in front of the right half of the podium, black street lamps with two bells.
- Older photographs show a wall of cream stone with dark red fields along the avenue, 2 m high, to the right of the drive. In the newest ones a hedge stands there. Use the hedge.
- Right of the podium, x 32 to 45, a road with grey walls goes down to a garage. It is not in the model: no photograph shows its mouth.
- Must not be there: trees in front of the porch, cars on the landing, a second glass tower.

## What is guessed

- The back of the podium: seen only from the side; the bands run round it.
- The roof of the shaft inside its edge, and the deck of the podium with its narrow beds.
- The inner face of the pillars' lowest metres, behind the edge of the podium.

## What still differs

- The gold writing on the door cheek is left out; the emblem over the door is three stars.
- The mast's small aerials are fewer.
- In strong sun the real glass shows the pale window frames a little more clearly.

## Proof

The last run of `check.py` ends with ALL GOOD (25 checks, 5 s). A copy without the lower white ledge, with one louvre storey open and the drum 1 m lower is refused: four checks fail
(340 looks through the hole, drum at 115.99 m).
