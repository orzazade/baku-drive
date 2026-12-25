# What fills the yards

Tin garages, washing lines, an old playground, the domino table, garden fence, the yellow gas pipe and the transformer house, for the yards between the Soviet blocks and the low quarters.
A whole yard · garages near, far, roofs · washing near, far · playground near, far · seats near, far, table · fence and tyres · gas pipe · transformer house

All shapes are in [Yards.glb](Yards.glb) by name and lie over each other at the origin. Exact bounds and triangles are in [yards.json](yards.json): metres, +X right, +Y behind, +Z up, the front looks to -Y, zero is the ground. Posts and walls go 0.3 m into the ground, so a slope leaves no gap.

| Shape | What it is, width x depth x height | Triangles |
|---|---|---|
| YardGarageA | rusty brown, roof falls to the back, barred holes in the doors, 3.3 x 6.2 x 2.3 | 576 |
| YardGarageB | faded green, low ridge, 3.3 x 6.2 x 2.5 | 476 |
| YardGarageC | faded blue-grey, flat, boards and stones on the roof, 3.3 x 6.2 x 2.3, stove pipe to 2.8 | 620 |
| YardLine, YardLineEmpty | T-posts 5 m apart, four lines along X, with and without washing, 5.1 x 1.3 x 2.0 | 2,464 / 296 |
| YardSwing | two seats on rods, 3.3 x 1.6 x 2.2 | 524 |
| YardSlide | ladder behind, comes down to the front, 0.6 x 3.8 x 2.3 | 520 |
| YardClimber | rainbow ladder along X, 2.75 x 0.9 x 1.9 | 728 |
| YardSand | wooden sandbox with corner seats, 2.0 x 2.0 x 0.3 | 302 |
| YardGazebo | tin roof, table, two benches, a game of domino, 2.6 x 2.6 x 2.6 | 808 |
| YardBench | three planks on concrete feet, 1.8 x 0.4 x 0.45 | 76 |
| YardBeater | carpet frame, 2.6 x 0.3 x 1.9 | 236 |
| YardFenceLow | 2.0 m of garden fence, 0.6 high | 204 |
| YardTyre | half a painted tyre, 0.64 x 0.2 x 0.31 | 528 |
| GasPipeRun | 4.0 m of pipe, its middle at 2.4 m, one post in the middle | 176 |
| GasPipeGate | 5.0 m long: up and over a gateway, 4.2 m clear and 4.15 m high | 656 |
| YardTransformer | sawn stone, red tin roof, double door in front, small door at +X, 3.2 x 4.5 x 3.2 | 576 |
| YardWoodpile | building boards, 3.0 x 1.2 x 0.55 | 444 |

Placing: garages every 3.3 m along X. Fence every 2.0 m, pipe every 4.0 m. A gate takes 5.0 m, so the next pipe stands 4.5 m from its middle. Put the pipe 0.1 m in front of a wall.

Seen on photos of Baku: the garages, the pipe on yellow posts with a pale band, the pipe over a gate, the transformer house (sawn stone, not red brick), the board pile, the swing in a yard of nine-storey blocks, washing on balconies and walls.
Guessed, no near photo found: the T-posts, carpet frame, sandbox, gazebo, climber, fence and tyre are the common Soviet kind; the sizes of all pieces.

## Build

From this folder, with Blender 5.3 and nothing else. The five pictures are painted by the script.

```sh
for s in build check views; do nice /Applications/Blender.app/Contents/MacOS/Blender -b -t 4 --factory-startup --python-exit-code 1 -P $s.py || exit 1; done
```

`check` reads the file again: names, sizes, foot at zero, pipes and fence that meet end to end, closed shells, faces outward, triangles, materials and pictures within the brief. `views.py -- Yard Play` renders only those.

Photos: Mapillary and Wikimedia Commons, only looked at, none is in here.
