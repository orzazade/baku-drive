# Balconies and wall fittings

[Balconies.glb](Balconies.glb) contains 58 independent meshes. [parts.json](parts.json) lists their sizes in metres. [Sizes.md](Sizes.md) includes triangle and material counts measured after export.

## Fit a balcony

Place each piece at the centre of its width on the wall. The bottom of the slab is at height zero. In the GLB, X runs right, Y up and Z towards the road.

1. Choose a family. Iron uses BalScroll, BalPlain or BalFan. Stone uses BalBaluster. Solid uses BalPanel or BalPlaster. Glazed uses BalWhite or BalBrown. The others are BalTin, BalWood and BalGlass.
2. For width W, put the left End at X = −(W − 0.15)/2. Mirror it in X for the right side and reverse winding if baking the transform. The pair consumes 0.30 m.
3. Divide the remaining length L = W − 0.30 into equal runs. Use N = max(1, round(L)) copies of Mid, each scaled in X by L/N. Centre copy i at L × ((i + 0.5)/N − 0.5), starting with i = 0. White, Brown and Tin also accept BMid with the same End. Mix the looks on long runs.
4. The top of each Foot meets the underside of the slab. Place the support at slab height minus its h. Scroll and Baluster take stone consoles. Plain and Fan take iron brackets.
5. Multiply the projection of all pieces, including supports, by the requested depth divided by 0.9. The trial uses 0.6, 0.9 and 1.5 m depths. Each panel shows the same four-storey wall with a different set of balconies.

The 1 m awnings and SignBox fit the same way using their own End widths. The face of SignBlade measures 0.7 m square and sits 0.16 m off the wall. The listing includes the bracket. The sign field and the standalone washing line lack separate reader vocabulary. Their local keys are `sign` and `washing`.

Gas and Cables run horizontally. GasDown and Pipe run vertically. GasBend turns from the left to the top. Its inlet is 0.033 m above the bottom and the outlet is 0.117 m right of centre. Gas has its axis 0.084 m above the bottom. PipeTop sits above the last Pipe and PipeFoot below the first.

The catalogue and shop wall use separate example colours for stone, iron, cloth, paint and signs. A loader that supplies one colour to every Tint slot will colour the slab and rail alike. Individual cuts stay open where the next copy joins.

## Rebuild

Run `zsh -f run.zsh` here on the project Mac. It uses Blender's bundled Python and NumPy, the front kit's mesh and PNG helpers, Blender Cycles and the system Python with Pillow. Use `zsh -f run.zsh check` to inspect just the saved kit. The comparison sheets use the local photo cache listed in [SOURCES.md](SOURCES.md).
