# Baku street planting

Twenty plants for the streets of the game, grown by code: real leaves and needles of triangles, no cut-out pictures. They take the place of the first set one for one: same mesh names, same size, same pivot, same `trees.json`.

## Use

- `Trees.glb` has one mesh per plant, all at the origin. Metres, +Y up, +Z to the front. The pivot is the middle of the foot at grade; everything goes 40 cm into the ground for slopes. TreePit stands on the ground, its rim is 15 cm high.
- Two materials, `Bark` and `Leaves`. Multiply the vertex colour in. Leaves is opaque and two-sided. The three pictures (bark colour and relief 2048, leaves 1024) are inside.
- HedgePiece repeats every 2 m along X.
- The winter trees are the wood of PlaneA and MulberryA. In the file they point to the same data, so they cost nothing on disk.
- PlaneA, MulberryA and AcaciaA are whitewashed to 1.2 m.

Two settings in Unreal are worth a try. Neither was tested here, there is no Unreal on the build machine:

- Nanite "Preserve Area" on the meshes. Nanite thins out far leaves; without it crowns can look bald from a distance.
- Shading model "Two Sided Foliage" on `Leaves`, with half the leaf colour as subsurface colour. The file cannot carry this. The leaf colours are a little lighter than real ones to make up for the light that does not come through.

## What each one weighs

| Piece | What | Height × width (m) | Trunk at 1 m (m) | Triangles | MB in the file | Best |
|---|---|---:|---:|---:|---:|---|
| EldarPineA | Eldar pine, umbrella | 9.8 × 6.8 | 0.37 | 198,112 | 9.9 | boulevard |
| EldarPineB | Eldar pine, low and full | 7.6 × 5.4 | 0.39 | 165,598 | 8.3 | hill |
| EldarPineC | Eldar pine, tall, leaning | 11.6 × 7.8 | 0.42 | 203,526 | 10.1 | park |
| OliveA | Old olive | 4.25 × 4 | 0.47 | 74,381 | 4.6 | yard |
| OliveB | Young olive | 4.95 × 4 | 0.37 | 71,061 | 4.5 | park |
| PlaneA | Street plane, whitewashed | 12.5 × 9 | 0.57 | 184,299 | 8.6 | street |
| PlaneBare | The same in winter | 12.495 × 8.998 | 0.57 | 52,323 | 0.0 | street |
| PlaneB | Park plane | 14.4 × 9 | 0.57 | 185,827 | 8.7 | park |
| MulberryA | Mulberry, cut back, whitewashed | 6 × 6 | 0.58 | 84,977 | 3.6 | yard |
| MulberryBare | The same in winter | 6 × 5.993 | 0.58 | 36,377 | 0.0 | yard |
| AcaciaA | Robinia, whitewashed | 8 × 7 | 0.33 | 94,748 | 5.7 | street |
| CypressA | Cypress | 9 × 1.6 | 0.19 | 65,896 | 3.3 | park |
| CypressB | Small cypress | 6 × 1.2 | 0.13 | 39,956 | 1.8 | park |
| PalmA | Fan palm, tall | 7 × 4.5 | 0.37 | 16,048 | 0.6 | boulevard |
| PalmB | Fan palm, low | 4 × 3.7 | 0.32 | 13,464 | 0.5 | boulevard |
| BushRound | Clipped ball | 1.2 × 1.2 | 0.00 | 22,730 | 1.5 | park |
| BushCloud | Two stems with clipped caps | 1.6 × 1.55 | 0.11 | 19,248 | 1.3 | street |
| HedgePiece | 2 m of clipped hedge | 0.9 × 2 | 0.00 | 24,020 | 1.6 | street |
| Oleander | Oleander in flower | 2.2 × 2.05 | 0.00 | 31,442 | 2.2 | boulevard |
| TreePit | Stone rim with soil | 0.15 × 1.2 | 0.00 | 1,438 | 0.1 | street |

`trees.json` has the same numbers for the game. "MB" is without the pictures (2.6 MB); the whole file is 79.4 MB.

## How they grow

- Branches (`grow.py`): the crown is a cloud of points in clumps with gaps between them. Branches grow towards the nearest points until each has a twig close by. No branch turns back on itself.
- Thickness: at every fork the cross-sections of the children add up to that of the parent. Along a branch a little more is lost for each twig that was shed. Olive limbs are thinner than the rule wants: old trunks were cut back.
- Leaves: each kind is one small drawing of 2 to 18 triangles. Every single leaf is bent, folded, twisted, stretched and coloured by its own chance. The plane leaf has five lobes and is 10 to 22 cm wide. The robinia leaf is a stalk with nine leaflets.
- Pine needles are 10 to 19 cm long, in round tufts of 80 at the ends of short shoots. Four needles share the two points they stand on, which saves half of the file.
- Leaves inside the crown are darker and yellower; a few are dead. Bare grey twigs stand inside.
- Cypress, bushes and hedge have a dark closed body behind the leaves, so no light shines through.

## Rebuild and check

```sh
blender -b --factory-startup --python-exit-code 1 -P build.py                      # Trees.glb, trees.json, about 20 s
blender -b --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/t/Trees.glb
blender -b --factory-startup --python-exit-code 1 -P check.py -- same=/tmp/t/Trees.glb
blender -b --factory-startup -P look.py -- PlaneA OliveB                           # pictures from 3, 15 and 60 m in target/
blender -b --factory-startup -P views.py -- street                                 # drive past 60 trees
blender -b --factory-startup -P measure.py -- a.jpg b.jpg@0,.2,1,.8                # leaf colour by numbers
```

`build.py -- only=PlaneA tries=8 out=/tmp/x.glb` grows eight different plane trees; put the best seed in the list at the end of the file. That is also how to get more variants.

`check.py` reads the file back and fails on: size and triangle limits, a missing or renamed piece, height or width more than 10 % and trunk more than 15 % off the first set, wrong materials, a picture outside the file, see-through leaves, sides turned out, points without a triangle, leaves longer than 25 cm, leaves of one colour, wrong whitewash, a hedge that does not fit its neighbour.

## Decided by taste

- Leaves are at the upper end of their real size, and needles are wider than real ones (1.3 cm at the foot, running to a point). A pine has about a million needles; here it has about 160,000.
- Robinia leaflets are about a third larger and there are nine instead of 13 to 17, for the same reason.
- The mulberry has eight "fists" with long rods, as after two or three summers without a cut.
- Colours were matched by numbers in linear light, see `SOURCES.md`.
