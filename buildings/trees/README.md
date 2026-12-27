# Baku street planting

Twenty-two plants for the streets of the game, grown by code: real leaves and needles of triangles, no cut-out pictures. They take the place of the first set: same mesh names, same pivot, same `trees.json`. The sizes are those of the first set too, except the pines: see "The pines and the photos".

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
| EldarPineA | Eldar pine, umbrella | 9.8 × 8.2 | 0.42 | 291,632 | 14.0 | boulevard |
| EldarPineB | Eldar pine, young, low and full | 7.6 × 6 | 0.39 | 245,268 | 11.9 | hill |
| EldarPineC | Eldar pine, old, tall, leaning | 12.8 × 8.6 | 0.45 | 318,638 | 15.2 | park |
| EldarPineD | Clipped conifer of the avenues, dark cone | 10.6 × 3.7 | 0.31 | 266,448 | 13.4 | street |
| OliveA | Old olive | 4.25 × 4 | 0.47 | 94,926 | 6.1 | yard |
| OliveB | Young olive | 4.95 × 4 | 0.37 | 91,606 | 6.0 | park |
| PlaneA | Street plane, whitewashed | 12.5 × 9 | 0.57 | 277,674 | 13.5 | street |
| PlaneBare | The same in winter | 12.495 × 8.998 | 0.57 | 56,058 | 0.0 | street |
| PlaneB | Park plane | 14.4 × 9 | 0.57 | 264,277 | 12.8 | park |
| MulberryA | Mulberry, cut back, whitewashed | 6 × 6 | 0.58 | 139,652 | 6.9 | yard |
| MulberryBare | The same in winter | 6 × 5.993 | 0.58 | 42,452 | 0.0 | yard |
| AcaciaA | Robinia, whitewashed | 8 × 7 | 0.33 | 180,773 | 11.6 | street |
| CypressA | Cypress | 9 × 1.6 | 0.19 | 65,896 | 3.3 | park |
| CypressB | Small cypress | 6 × 1.2 | 0.13 | 39,956 | 1.8 | park |
| CypressC | Broad cypress of the parks | 8.4 × 3.3 | 0.26 | 190,168 | 9.9 | park |
| PalmA | Fan palm, tall | 7 × 4.5 | 0.37 | 16,048 | 0.6 | boulevard |
| PalmB | Fan palm, low | 4 × 3.7 | 0.32 | 13,464 | 0.5 | boulevard |
| BushRound | Clipped ball | 1.2 × 1.2 | 0.00 | 22,730 | 1.5 | park |
| BushCloud | Two stems with clipped caps | 1.6 × 1.55 | 0.11 | 19,248 | 1.3 | street |
| HedgePiece | 2 m of clipped hedge | 0.9 × 2 | 0.00 | 24,020 | 1.6 | street |
| Oleander | Oleander in flower | 2.2 × 2.05 | 0.00 | 31,442 | 2.2 | boulevard |
| TreePit | Stone rim with soil | 0.15 × 1.2 | 0.00 | 1,438 | 0.1 | street |

`trees.json` has the same numbers for the game. "MB" is without the pictures (2.6 MB); the whole file is 137.0 MB.

## How they grow

- Branches (`grow.py`): the crown is a cloud of points in clumps with gaps between them. Branches grow towards the nearest points until each has a twig close by. No branch turns back on itself.
- Thickness: at every fork the cross-sections of the children add up to that of the parent. Along a branch a little more is lost for each twig that was shed. Olive limbs are thinner than the rule wants: old trunks were cut back.
- Leaves: each kind is one small drawing of 2 to 18 triangles. Every single leaf is bent, folded, twisted, stretched and coloured by its own chance. The plane leaf has five lobes and is 10 to 22 cm wide. The robinia leaf is a stalk with nine leaflets.
- A pine crown is a heap of 80 to 110 cushions. Each has a closed, crumpled, nearly black body (`pad` in `grow.py`), and three big bodies shut the middle. The needles stand on the outside of the bodies: tufts of 20, 9 to 20 cm long, one tuft in every 10 cm of air before any place gets a second one. Four needles share the two points they stand on, which saves half of the file.
- Pines take their colour from one small spot of the leaf picture (`NEEDLE` in `build.py`), and light and dark come from the vertex colours. A needle that runs over the whole height of the picture gets, from far, the mean of the whole picture, petals and palm leaves too.
- Leaves inside the crown are darker and yellower (pines: darker only); a few are dead. Bare grey twigs stand inside.
- Pines, cypress, bushes and hedge have a dark closed body behind the leaves, so no light shines through.

## Rebuild and check

```sh
blender -b --factory-startup --python-exit-code 1 -P build.py                      # Trees.glb, trees.json, about 20 s
blender -b --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/t/Trees.glb
blender -b --factory-startup --python-exit-code 1 -P check.py -- same=/tmp/t/Trees.glb
blender -b --factory-startup -P look.py -- PlaneA OliveB                           # pictures from 3, 15 and 60 m in target/
blender -b --factory-startup -P views.py -- street                                 # drive past 60 trees
blender -b --factory-startup -P measure.py -- a.jpg b.jpg@0,.2,1,.8                # leaf colour by numbers
blender -b --factory-startup -P crown.py -- a.jpg@x0,y0,x1,y1@@x0,y0,x1,y1         # crown: colour against the paving, share of sky
blender -b --factory-startup -P look.py -- real=1 thin=.1 views=60,150,400 EldarPineA   # far look with nine of ten needles gone
```

`build.py -- only=PlaneA tries=8 out=/tmp/x.glb` grows eight different plane trees; put the best seed in the list at the end of the file. That is also how to get more variants.

`check.py` reads the file back and fails on: size and triangle limits, a missing or renamed piece, height or width more than 10 % and trunk more than 15 % off the wanted sizes, wrong materials, a picture outside the file, see-through leaves, sides turned out, points without a triangle, leaves longer than 25 cm, leaves of one colour, wrong whitewash, a hedge that does not fit its neighbour, a pine crown that is too bright, too red or lets sky through (from two sides, whole and with nine of ten needles gone; about 12 s for the four). On the pines of before it ends with 1.

## The pines and the photos

All measured with `crown.py`. Sky = share of the crown's outline that is not tree (gaps narrower than a tenth of the crown count as inside); middle = the same in the inner half. The colours are brightness as a share of the pale paving beside the tree, which takes the exposure of the camera out; sun and shade = the brightest and the darkest third of the crown. "-" = no paving in the light beside it, or not to be seen. Photos: `SOURCES.md`.

| Tree on the photo | Light | Sky | Middle | All | Sun | Shade | Red/green | Crown wide/high | Bare trunk, share of the height |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bilajari park, right row, near | thin cloud | .02 | .01 | .063 | .122 | .021 | .97 | - | .37 |
| Bilajari park, right row, far | thin cloud | .02 | .00 | .071 | .138 | .023 | .98 | - | - |
| Bilajari park, left row | thin cloud, shade side | .01 | .00 | .029 | .054 | .011 | .98 | - | - |
| Neftçilər prospekti from above, row on the right | sun | .01 | .01 | .047 | .117 | .004 | .91 | - | - |
| The same, cone before the museum | sun | .10 | .04 | .063 | .160 | .005 | 1.06 | .41 | .05 |
| The same, cone at the lower left | sun | .04 | .00 | .042 | .108 | .002 | 1.00 | .47 | - |
| Azneft square, tall pine | cloud | .02 | .00 | .082 | .189 | .021 | 1.07 | 1.0 | .51 |
| Azneft square, clipped cone | cloud | .02 | .01 | .062 | .135 | .020 | 1.20 | .46 | 0 |
| Median with pines, 1st | against the sun | .03 | .00 | - | - | - | .73 | - | - |
| Median, 2nd | against the sun | .04 | .01 | - | - | - | .78 | .8 | .45 |
| Median, 3rd | against the sun | .11 | .03 | - | - | - | .94 | 1.0 | .46 |
| Big umbrella on a median | against the sun | .02 | .00 | - | - | - | .85 | - | - |
| Its left neighbour, bent | against the sun | .07 | .00 | - | - | - | .73 | - | - |
| Broad fir-like one at the monument | against the sun | .07 | .00 | - | - | - | .74 | .75 | .14 |
| Lone umbrella outside the town | evening | .28 | .14 | - | - | - | 1.15 | 2.0 | .26 |
| **Range without the last one** | | **.01-.11** | **.00-.04** | **.03-.08** | **.05-.19** | **.002-.023** | **.73-1.20** | **.4-1.0** | **0-.51** |

Ours at 15 m in the sun of the game, sun from the front, before and now:

| | Sky | Middle | All | Sun | Shade | Red/green | Crown wide/high | Bare trunk |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A before | .14 | .08 | .159 | .297 | .049 | .85 | 1.26 | .45 |
| A now | .04 | .00 | .044 | .110 | .004 | .95 | 1.67 | .50 |
| B before | .15 | .09 | .171 | .321 | .051 | .85 | 1.00 | .29 |
| B now | .02 | .00 | .065 | .150 | .008 | .92 | .92 | .16 |
| C before | .19 | .12 | .170 | .312 | .054 | .85 | 1.18 | .43 |
| C now | .06 | .01 | .040 | .101 | .004 | .93 | 1.34 | .50 |
| D now (new) | .00 | .00 | .076 | .156 | .017 | .92 | .44 | .21 |

From far, drawn as small as on a 1080 screen (all / sky): A .060/.03 at 60 m, .066/.04 at 150 m, .071/.02 at 400 m; B .065/.03, .063/.01, .071/.01; C .053/.06, .056/.06, .057/.04; D .076/.00, .070/.00, .072/.00. With nine of ten needles gone and every leaf in the mean colour of the picture: A .060/.07 at 60 m and .087/.04 at 400 m, B .059/.05 and .069/.03, C .054/.09 and .065/.06, D .071/.01 and .083/.00. The pines of before lost their crown in that test (sky .42 to .45 at 60 m).

New sizes, for the map (the crown stands off the foot because the trunks lean; x to the right, from the middle of the foot):

| | Height | Width | Depth | Trunk at 1 m | Crown from, x |
|---|---:|---:|---:|---:|---:|
| EldarPineA | 9.8 (as before) | 8.2 (was 6.8, +21 %) | 7.6 (was 7.0) | .42 (was .39) | 4.9 m, -2.6 to 5.6 |
| EldarPineB | 7.6 (as before) | 6.0 (was 5.4, +11 %) | 5.8 (was 6.0) | .39 (was .38) | 1.2 m, -2.5 to 3.4 |
| EldarPineC | 12.8 (was 11.6, +10 %) | 8.6 (was 7.8, +10 %) | 7.6 (was 7.0) | .45 (was .42) | 6.4 m, -6.8 to 1.8 |
| EldarPineD | 10.6 (new) | 3.7 | 3.6 | .31 | 2.3 m, -1.7 to 2.0 |

Guessed: the metres (no photo has a measure beside a tree; only shares of the height are measured, by hand, within about 10 %), the trunk of D, the bare 2 to 3 m of D (the cones on the photos reach the ground or hide their foot; the task gives the number), and the paving of the photos, which may be paler than the grey ground of `look.py`: then ours are still darker than the photos by up to a third. The two photos of the task that stand for Highland Park and for the old house at 40.37263 49.85098 were not seen: the first number shows another place, the second has no number. How the game itself thins out the trees was not tested, there is no Unreal here.

## Decided by taste

- Leaves are at the upper end of their real size, and needles are wider than real ones (2 cm at the foot, running to a point). A pine has about a million needles; here it has about 200,000, and the bodies stand for the rest.
- Robinia leaflets are about a third larger and there are nine instead of 13 to 17, for the same reason.
- The mulberry has eight "fists" with long rods, as after two or three summers without a cut.
- Colours were matched by numbers in linear light, see `SOURCES.md`.
