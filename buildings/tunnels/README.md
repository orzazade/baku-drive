# Road tunnels and pedestrian underpasses of Baku

82 pieces for the map program: tunnel fronts, inside walls, roofs with lamps, ramp walls, and the stairs down from the pavement. `places.json` says where they go, `pieces.json` holds the size of each one.

    blender -b --factory-startup --python-exit-code 1 -P tunnels/build.py -- out=<dir>/Tunnels.glb
    blender -b --factory-startup --python-exit-code 1 -P tunnels/check.py -- <dir>/Tunnels.glb
    blender -b --factory-startup -P tunnels/view.py -- <dir>/Tunnels.glb <folder for pictures> sky=<some .hdr> [film avenue junction fuzuli panels tiles steps]

`build.py` lays the pieces, `yard.py` holds the faces and writes the file, `textures.py` draws every picture. `view.py` puts whole tunnels together and is the best example of how to use the pieces.

## Which piece for which road

Baku has built most of its tunnels since 2014 in one way: grey cast panels with rows of small pyramids, beams across, and flat light strips along the road. Use that when `places.json` says nothing.

| Road | Front | Walls | Roof and light | Ramp |
|---|---|---|---|---|
| Any tunnel over 100 m | PortalConcrete | WallReliefA, B | CeilingBeams, 2 rows of LampsStrip, white | WingRelief, RampFoot |
| Short underpass, under 100 m | PortalConcrete | WallConcreteA, B, C | CeilingBeams, 2 rows of LampsSquare, white | WingConcrete |
| Main road of 2006 to 2010 | PortalStone | WallMetalA, B, C, D; WallColumns towards the other direction | CeilingBeams, 2 rows of LampsLong, yellow | WingRibbed, RampFoot, RampRail |
| Avenue with two directions in one tunnel | PortalStone twice with PortalGap | WallWarmA, B; MiddleFlared between | CeilingFlat, 3 rows of LampsSquare, yellow | WingRough, RampFoot, RampRail |

`WallPanel`, `WallTile`, `PortalMetal`, `HeightBar`, `JetFans`, `LaneSigns`, `MiddlePillars` and `MiddleWall` are common tunnel parts, but no free photograph shows them in Baku. Use them for variety only.

Pavements: `StairOpen` is the common entrance in the centre. `StairModern` has the glass roof. `StairSoviet` and `StairSovietOpen` suit the districts of the 1960s to 1980s.

## How to lay them

- Axes: x runs along the road, the front looks to -Y, z is up. Walls, fronts and ramps have zero on the road, roofs and lamps at the underside of the roof (5.2 m above the road), stairs on the pavement, `RampRail` on top of what carries it.
- Walls: The face lies at y = 0, at the edge of the opening. Kerb walk or barrier stand 0.75 m into the opening, `WallConcrete` 1.5 m, `WallColumns` 1.27 m. Road between the kerbs = opening less both.
- Order: Mix A, B, C as you like, so that no stain comes back every 5 m. `WallMetal` must go A B C D A from left to right as one looks at the wall, because each length ends in the paint the next one begins with. Its niche and exit go between D and A.
- Niches and exits: They take the place of one length, a niche every 50 m. Do not stretch them.
- Fronts: x = 0 is the middle of the opening, y = 0 the front, and they are 1 m deep: the first length starts at y = 1. Two fronts side by side: `PortalGap` closes what is between them. The twin fronts hold both openings.
- Kerb at the front: `EndWalk`, `EndBarrier` and `EndLedge` let it sink into the road, `Left` and `Right` as one looks at the wall. If the ramp has `RampFoot`, let it run on through the 1 m of the front (it is plain, it may be shortened to 0.2).
- Roofs: They reach 0.3 m into the walls on both sides and may be stretched across from 0.8 to 1.25.
- Lamps: Turn them with the road. `LampsLong` 0.9 m from each wall, `LampsSquare` a quarter of the width from each wall. On `CeilingFlat` set `LampsSquare` 0.14 m higher.
- `HeightBar` stands 8 m before the front, 4.5 m stay free under it.

### Ramp walls that change height

All pieces called `Wing` and `EndWing` are built 3.0 m high. For a height h between 0.5 and 6 m (the front needs up to 7.4 m, that works too):

    every corner with z > 0:                z += h(x) - 3.0
    on the upright faces of those corners:  v -= (h(x) - 3.0)/2.5      (v as in the file, counted from the top)

h(x) goes straight from the height at one end to the height at the other. Corners at z <= 0 stay. The picture then keeps its size. `wing()` in `view.py` does it.

### Stairs

The flight goes down to +x: 24 steps, 3.6 m deep, 8.8 m long and 2.5 m wide with its walls. Turn the piece so that +x points along `down` in `places.json` (degrees from north, clockwise). `at` is the top step, which is x = -4.2 in the piece. The pavement needs a hole from x -4.2 to 4.4 and y -1.25 to 1.25, else it covers the steps.

## Materials

At most three for each piece, shared by all. The vertex colour is dirt and paint: multiply it in.

- `Glow` is the face of the lamps, white. Give it the colour in `lamps` and as much light as you need.
- `GlowSign` is the green arrow and the red cross, coloured by the vertex colour.
- `Glass` is dark, shiny and closed. It may become see-through in the game.
- `wall_colour` is what one sees in daylight. The pieces have it already, it is there for a wall far away.

Pictures are 1024 px for 2.5 m, except `Fittings` and `Carving`, which are sheets of single things.

## places.json

14 stretches of road tunnel and 205 stairs. The road list keeps the 13 places of the map; the eighth is two tunnels side by side, Füzuli and Mirzəağa Əliyev, so it has two entries.

- 5 road tunnels are `photo`: the junction at Salamzadə street, the trunk road past the film studio, Ziya Bünyadov avenue under Nərimanov street, Füzuli street, the Olympic Stadium.
- 2 are `likely`: they belong to one of those five.
- 7 are `guess`: no free photograph found. They have the usual kind.
- The stairs come from OpenStreetMap, which knows where each flight starts and which way it goes, but not what it looks like. So `sure` is `likely` for the place and `kind_sure` is `guess` for the piece. One was seen from the road (`photo`), two more in photographs from close by.

`wall` names the first of a family, take the others in turn. `wall_left` is the wall on the driver's left when it differs. `width` is the real opening in metres where it is known.

OpenStreetMap has more long tunnels than the 13: Azadlıq avenue (305 m, 40.41137,49.83500 to 40.40867,49.83502), Həsən Əliyev street (133 m), Təbriz street (116 m) and the ring around Qələbə square (up to 221 m). They are not in the table. Those at Qələbə square have walls of glowing upright stone slabs, for which there is no piece yet.

## What still differs from the photographs

- The ramp walls of 2014 have a carved band under the cap, ours are plain there.
- The iron rail has fewer and simpler scrolls.
- The pictures beside the photographs were made in Blender. Nobody has seen the pieces in Unreal yet.
- The tunnel at Salamzadə street was photographed as a building site; signs and cables added later are not known.
