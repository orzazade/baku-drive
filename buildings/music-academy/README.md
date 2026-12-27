# Baku Music Academy

The conservatory named after Uzeyir Hajibeyov on Shamsi Badalbeyli street: a tall middle with a porch of six eight-sided columns, two long wings, orange-beige plaster with white stucco. In front sits the composer in bronze.
Built as in 2018, painted yellow and white after the repair of 2009. The newest photograph has no date and looks the same. Without the cameras on the walls, cables, posters and people. The floodlights stay: they belong to the fronts.

| File | What it does |
| --- | --- |
| `build.py` | makes `MusicAcademy.glb` and `MusicAcademyHit.glb`; names of parts as words make only those (`wings block attic cornice rear stairs monument`) |
| `shape.py` | the solved numbers |
| `house.py` | walls, porch, reliefs, sides, courts, roofs, stairs, hull |
| `monument.py` | the seated composer, his chair and the granite block |
| `court.py` | the paved forecourt, steps to the street, beds, hedges, benches |
| `plan.py` | writes `ground.json`: paving round it, firs, planes |
| `textures.py` | makes `textures/`: slats, curtains and dark rooms behind the panes, the paving with its pink lines |
| `view.py` | pictures from the photographers' spots and from the street |
| `check.py` | the numbers for `kit/check.py` |

New in the kit for this house: `kit/strapwork.py` (woven bands, trellis panels, eight-sided columns with niche heads) and `kit/metalroof.py`.

Place and turn stay as in `first-outlines.json` (`at` 173.9, 810.7, -13.8, turn 164.8). The front looks to -y, over the forecourt to Shamsi Badalbeyli street; -x is Rashid Behbudov street, +x Suleyman Alasgarov street. The numbers below are in that frame, but the middle of the house lies at x 1.0.

## Round 2 (26 December 2026)

- **Walls** smooth: the lines between the blocks are 3 mm, shallow and light; the plaster picture has no lumps (that of `hilton/`). Less soot, fewer rain streaks. Lighter and less mustard.
- **Forecourt** in the model, after a photograph laid flat with its solved camera: small pale slabs, pink lines that cross at a slant every 2.95 m, a small diamond on each crossing, a pink field in a frame 8.6 by 9.8 m round the monument, a pink band along the top step, five steps of .15 down to the street (top edge y -46.1).
- **Green:** raised beds before both wings (.9 m) and left and right of the forecourt (.5 m) with yellow stone walls, clipped hedges, round dark bushes, roses; round bushes in the stepped beds; six benches. The firs are in `ground.json`.

Mean colours, 0 to 255:

| | photographs | texture | picture |
| --- | --- | --- | --- |
| Wall in the sun | 220 195 162; 212 179 133; 170 149 117 | 206 176 137 | 208 182 157 |
| Wall under cloud | 111 103 80 (dark photograph) | same | 181 166 153 (lighter exposure) |
| Paving | 168 165 165 | pale 172 167 161, pink 173 142 133 | 166 167 186 (under a blue sky) |

Round 1: texture 192 159 110, picture in the sun 181 156 124.

## Sizes

Four photographs of the front were solved together, a fifth of the left corner against their result. What they share agrees within 5 to 10 cm at the porch and about 30 cm at the ends of the wings. The scale is a mean of the photographs and the map: the photographs alone make the house 2 % larger, the map 1 % smaller. Zero is the paving of the forecourt at the foot of the stairs.

**What was wrong in the first model.** It stands 1 to 1.6 m too far left and about 2 m too far back, so that it runs into the six-storey house behind, and it is 5 m too high (23.6 m). Right is:

| | metres |
| --- | --- |
| Whole front | x -33.60 to 35.60, wings in the plane y -22.30, back wall y 22.80 |
| Middle block | x -12.30 to 14.30, front y -25.40 |
| Columns | middles 3.14 apart from x -6.85 to 8.85, y -25.74; .76 thick, floor 1.73, top 12.63 |
| Porch | side walls x -6.75 and 8.75, back wall y -22.30, ceiling 13.14 |
| Stairs | 13 steps of .133, lowest edge y -30.80, x -12.2 to 14.2 |
| Cornice all round | lip 14.12 to 14.31, .46 out |
| Storey over the porch | x -12.10 to 14.10, lip 18.21, edge 18.62 |
| Wings | woven band 9.39 to 10.18, eleven pointed windows 1.31 apart, four tall frames 3.88 apart |
| Left side | corner bay to y -19.08, then .60 further out, columns 3.28 apart |

The outline is that of the map (relation 5721786) within .4 m.

## Colour

Mean colour in linear light, red green blue.

| | photographs | model |
| --- | --- | --- |
| Yellow plaster | .69 .53 .35 (sun, pale); .40 .30 .18 (sun); .27 .15 .04 (cloud); .34 .18 .05 (shade) | .620 .432 .250 (round 1: .525 .345 .155) |
| White beside it | .70 .71 .72; .47 .56 .69; .34 .30 .23; .30 .35 .42 | .72 .705 .665 |
| Steps | .19 .16 .14; .05 .05 .07 | .085 .073 .066 |
| Baked-clay reliefs | .13 .08 .07; .14 .04 .01 | .165 .070 .042 |
| Granite of the monument | .21 .13 .11; .04 .03 .03 | .150 .078 .062 |

The cameras do not agree on the yellow; what counts is its share of the white beside it, on average .85 .55 .25. The model has .86 .61 .38, the light end of the photographs. In round 1 it had .73 .49 .23; rendered from the photographers' spots, sunlit yellow is .37 .27 .17 against .40 .30 .18 in the photograph.

## What stands and lies within 60 m

For the map, in metres of the model.

- **Replace** OSM relation 5721786 with its lines 220430311 (outline) and 384682355 (court). **Leave** 384682405, the six-storey house that touches our back wall (x -33.7 to 35.7, y 22.8 to 51.3), and 384682404, a travel agency at x 53 to 80, y -9 to 17.
- **The monument is part of the model** (middle x 1.10, y -37.20, steps out to 3 m). Do not set another one.
- **In the model since round 2:** the forecourt x -14.9 to 16.9, y -46.1 to -30.7 at height .05 with its steps down to -.70, and all beds. The ground of the map must stay below 0 there. `ground.json` has the rest.
- **Forecourt:** x -34 to 38.5, y -57 to -30.8 (way 384682365), pale slabs with bands of pink ones, colour about .38 .37 .35. Towards the street a flight of five steps goes down .75 m. Keep the paving free from x -20 to 22.
- **Beds:** before both wings, x -34 to -18.5 and 20.5 to 36, y -31 to -22.3, about .9 m above the forecourt, held by a yellow stone wall. The model brings them, planted. More green at x -34 to -13.5, y -48.6 to -39 (384682410) and x 12.3 to 38.8, y -47.7 to -22 (384682415).
- **Trees seen in photographs** (sideways measured, how far from the wall estimated, so good to about 2 m): dark firs in the beds before the wings, on the left at x -23, -18.5 and -16.5 (6.5 to 8.5 m high), on the right at x 19, 20.5, 22.5 and 26.5 (9.5 to 11 m), all about y -26. Round dark bushes in the beds beside the stairs, low hedges and roses along the front of the beds. Plane trees along Shamsi Badalbeyli street.
- **Things:** white lamps with three globes on black posts, 4.5 to 5 m high, at x -18, -14, 16 and 20, y about -33 (measured in the same way); wooden benches along the bed walls.
- **Streets:** Shamsi Badalbeyli street y -64, Rashid Behbudov street x -50 with a pavement at x -42 to -39, Suleyman Alasgarov street x 45. The Heydar Aliyev park begins at y -70.

Ground round the walls:

| x, y | height | |
| --- | --- | --- |
| 1, -31 foot of the stairs | 0 | measured (this is zero) |
| 1, -42 before the monument | 0 | measured within .2 |
| 2, -58 street before the forecourt | -.75 | estimated: five steps seen in a photograph |
| -22, -23 bed before the left wing | .9 | estimated from the bed walls, within .4 |
| 24, -23 bed before the right wing | .9 | estimated in the same way |
| -34, -23 left front corner | 0 | guessed |
| -34, 0 left side | 0 | guessed |
| -34, 22 left back corner | 0 | guessed |
| 36, -23 right front corner | 0 | guessed |
| 36, 0 right side | 0 | guessed |
| 19, 5 court | 0 | guessed |

All walls go 3 m deeper; the grey foot of the sides ends at 1.0, so the pavement may lie anywhere up to .8.

## What still differs

- **The left side** is seen in a photograph only as far as its second column and only above the first floor. Eleven bays of the same kind are guessed, and the lower windows with them. **The right side** is its mirror image, no photograph shows it.
- **The courts, the hall behind the middle, all roofs** are guessed inside the lines of the map. No photograph shows them, and air pictures were not allowed.
- The six reliefs have the outlines of the photographs, the masks and instruments are sculpted by eye and simpler. The two on the right side and at the end of the right wing are inventions of the same kind.
- The composer sits as in the photographs (papers on his lap, chin on his fist); his face is only like. The suit has fewer folds. The name on the block is written in today's spelling, the real one in the older Cyrillic letters, with the years below.
- The lamps with three globes are not in the model. The steps to the street run straight; in one photograph their ends sink into the pavement, which climbs to the right.
- How far the squares left and right reach is taken from the map and made even on both sides.
- The plates beside the doors carry marks, no text.
- The heads of the columns have plain niches; the fine leaf band on top is a row of small slanting leaves.
- Who drew the house is told differently: Sadig Dadashov with Mikayil Useynov in most sources, one of the two alone in others.

## Numbers

About 715,000 triangles, 10 materials, 38.8 MB. Hull: 396 triangles. A build takes about 50 s on the processor, the check 15 s.
`check.py` ends with 0 on it.
On a model without the storey over the porch and the monument (`build.py -- wings block cornice rear stairs`) it ends with 1 and names both.
