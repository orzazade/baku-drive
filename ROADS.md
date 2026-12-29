# Roads: what was repaired and what is left

Measured by `tools/citygen/src/bin/roads.rs` in the finished city. How it measures is in [README.md](README.md), how many of each fault may be left is in `tools/citygen/roads-limits.json`.

"After" is the map w22 of 28 December 2026, the last one with CITY OK. What changed after it (stairs that fit, rails, walls over tunnels) was measured in w23 or in a short run and is marked.

| | before | after |
|---|---|---|
| fast roads at 120 km/h: bumps | 689 | 429 |
| fast roads: leans too much | 392 | 60 |
| fast roads: step over 5 cm | 64 | 48 |
| something in a lane | 1257 | 867 |
| lane leans, all roads | 770 | 545 |
| step, all roads | 1618 | 1508 |
| rails and walls off their line, 95 of 100 | 6.1 cm * | 0.9 cm |
| rails and walls: turns over 3 degrees | 186 * | 22 (w23) |
| rails and walls: rows under 30 m | 14 * | 1 |
| rails and walls: crossing each other | 7 * | 1 (w23) |
| kerbs of the middle strip off their line, 95 of 100 | 9.5 cm * | 2.4 cm |
| kerbs of the middle strip: turns over 3 degrees | 2251 * | 96 |
| bus shelters nearer than 1.5 m to a lane | 44 * | 0 |
| ways under the street that stand, of 99 | 87 | 89 (w23) |
| doors into metro halls, of 47 | 47 | 47 (w23) |

\* measured in w18, the last map before the separators were laid anew.

## Later

These come from the road check, not from driving in the game: whether a car gets stuck at one of them has not been tried. All but the small streets moved aside were there before, as many or more. Places are metres east and north, as the road check prints them.

| What | How many | Where |
|---|---|---|
| Step of 10 to 21 cm across a lane of a fast road | 8 | 21 cm at -4238 -2833 and 20 cm at -4219 -2807 (ring road at the sea), 19 at 2573 5809, 16 at -4114 -496, 13 at 47 1366 and -3421 4790, 11 at -1681 3977, 10 at 2062 1778 |
| Step of 5 to 10 cm on a fast road | 40 | mostly where a slip road or a side street meets it |
| Something in a lane, mostly a house or a wall | 867 | 763 houses or walls; 89 on avenues, 493 in streets, 285 in yards; on fast roads 6 motorway, 8 trunk, 28 primary |
| Bump at 120 km/h | 429 | 75 on motorways, 74 on trunk roads, 280 on primary roads |
| Lean over 6 % where it is straight, or 10 % in a bend | 60 | 13 motorway, 22 trunk, 25 primary |
| Corner over 3 degrees in the kerb of the middle strip | 96 | the four looked at are forks, where the road really parts |
| Two outer rails cross at a fork | 1 | -4813 -4072, at the edge of the map |
| Small street moved aside for a flyover or a way down | 74 | none over 2 m, 22 over 1 m (25 before) |
| Way under the street not laid | 10 of 99 | one has no room for its stair (-626 -868), through four a road runs below the ground |
| No asphalt in a corner of a junction | 4811 | most in yards and small streets |

The step at -4238 -2833: making the slip road as high as the ring for as long as its edge lies on it did not cure it, and two other ramps got 21 and 22 % steep. That was taken out again. The cause is not known yet.
