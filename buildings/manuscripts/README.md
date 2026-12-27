# Institute of Manuscripts, once the school of Taghiyev for girls (Əlyazmalar İnstitutu, İstiqlaliyyət küçəsi 26)

Folder `manuscripts/`, model `Manuscripts`: the school that Haji Zeynalabdin Taghiyev gave to the city, opened in 1901. Everything is made by code, no photo in it.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/Manuscripts.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/Manuscripts.glb hit=<dir>/ManuscriptsHit.glb
    blender -b --factory-startup -P view.py -- <dir>/Manuscripts.glb <pictures> M N R L door upper top above ... sky=<some .hdr>

`build.py` also takes `gpu=OPTIX` and names of parts for trials (mid wings flanks court lines top roofs). `shape.py` holds the measures, `house.py` the house, `garden.py` the beds and hedges before it (with `kit/clipped.py`), `plan.py` writes `ground.json`. M, N and R (S: M with the sun behind the house) in `view.py` are the cameras of three photographs.
The stone, paving and window pictures are those of `city-hall/textures/`.

| | |
| --- | --- |
| Files | `Manuscripts.glb` (45.5 MB), `ManuscriptsHit.glb` (what cars bump into, 408 triangles) |
| Size | about 922,000 triangles, 7 materials, 8 pictures of at most 2048 pixels |
| Test | `check.py` ends with 0; without the flanks it ends with 1 |

## Round 2 (26 December 2026)

- **Stripes.** They were there but drowned: the honey courses were only a little darker than the grey ones, and single stones differed more than the courses did. Now the courses differ as in the photographs and the stones of one course hardly at all.
- **Flat stones.** Edges and joints 3 mm, joints nearly level with the face and lighter, no stone stands out more than a millimetre. Less soot and fewer rain streaks.
- **Beds.** Before both wings a raised bed behind a low stone wall with large evergreens, clipped balls and low cover; along the street two rows of clipped hedge with a block at each end, one large ball in the right one. Built into the model, because it stands on built ground.
- **The kerb is closer than the map says.** Two solved photographs (2015, 2026) put the kerb before the door at y -30.5 to -31.5, not -40.5: the pavement before the middle is only 4 to 5 m deep. The hedges stand after the photographs, y -30 to -28, from x -26.9 to -2.7 and 8.7 to 23.6. Where the game's kerb lies further out, paving is left between hedge and kerb.

Colour of a course, honey divided by grey (red, green, blue; linear):

| Photograph 2026, shade | Photograph 2010, shade | Texture | Picture, sun | Picture, shade | Round 1, sun |
| --- | --- | --- | --- | --- | --- |
| .92 .78 .70 | .95 .71 .46 | .94 .76 .60 | .92 .78 .64 | .92 .78 .65 | .91 .82 .74 |

Whole wall, 0 to 255: photograph in low sun (2015) 177 167 127, photograph in shade 119 117 113 and 120 115 104; texture 176 162 140 (round 1: 179 168 151); picture in sun 177 167 155 (the test sky is bluer than Baku's), against the light 75 73 76 (exposed darker).

## Which year

August 2026, the newest photographs. The carving round the door was looked at in photographs of September 2024, the left flank in one of 2015.
Left out: the four gold name boards beside the door, the street plates, the cameras. The dark plaque at the right corner of the middle stays, without a face or writing.

## What stands here

- Two floors of stone in light and ochre stripes on a grey foot. The light courses are 27 cm high, the ochre ones 20 cm.
- The middle, 15.5 m wide, stands 3.5 m before the wings and is higher. Horseshoe windows in pairs with a small column between them, under one raised line; a row of small niches; a row of small stone vaults with hanging drops; a carved band; a parapet of teeth.
- The door under a flat pointed arch in a square field full of carving, dark wood with slanted panes. Over it a balcony with an iron rail.
- Each wing has six windows on a floor. Upper ones have flat pointed arches and a carved panel below, lower ones carved shoulders in the corners.
- The stripes run round both front corners for 7 m. After that the flanks are plain, with windows in threes.
- Over the right wing a later floor, set back, with a low zinc roof.
- Air conditioners and rain pipes stand where the photographs show them on the front; on the flanks by chance.

## Place

Zero is the threshold of the door. The place, turn and front of the first guess are right: 40.36815201, 49.83319952, turn 148.1. The outline follows OSM way 153876684 within 0.2 m. Three photographs were solved together on it; 6.7 pixels of 1920 are left over.

**Please check the height.** The first guess puts this house 3.1 m below the University of Economics. A photograph of the lane between them (2011) gives **2.1 to 2.2 m**.

Heights above zero in m, from the photographs. Middle: ledge of the foot 1.76, lower windows 2.67 to 4.56, upper windows 6.93 to 9.61, niches 10.8, vaults 11.3 to 11.95, cornice 13.0, teeth 13.74, corner posts 14.0.
Wings: ledge 1.45, lower windows 2.2 to 4.2, upper windows 6.7 to 9.0, cornice 10.8. The later floor ends at 14.0.

## Colours

Averages in linear light, red/green and blue/green:

| | Photograph 2015 | Photograph 2026, against the light | Model |
| --- | --- | --- | --- |
| Striped wall (round 1) | 1.02 to 1.03, 0.97 to 1.01 | 1.03 to 1.05, 0.84 to 0.94 | 1.07, 0.94 |
| Grey foot (round 1) | 0.98, 1.06 | 0.89, 1.02 | 1.03, 0.98 |

The right corner in evening light (2026) is warmer: 1.12 to 1.16, 0.69 to 0.77. Single stripes in the photographs: light stone 1.01 to 1.08, 0.93 to 0.98; ochre 1.12 to 1.18, 0.91 to 0.94.

## What the map needs within 60 m

Metres of the model: x to the right of the front, y to the back; +y is compass 148.

- Replaces OSM way 153876684. Neighbours: 152110144 (University of Economics) to the right, 153876715 (presidium of the academy) to the left, 217366428 across the street.
- Free room: 1 m round the walls for the balcony, sills and rain pipes.
- `ground.json` holds the paving and the one tree at the right corner. The hedges and bushes before the front are in the model: plant nothing at y -30 to -23.
- Before the front smooth light paving to a kerb, by the map at about y -40.5, by the photographs at -31; the middle of Istiglaliyyat street is at y -47. A cycle way (1447551310) runs along the kerb at y -38 to -40, a footway at y -38 (626013447), the far pavement at y -50.
- Black lamps with gold rings, two arms and white globes along the kerb, one at about x -6. A grey pole with a camera at the right corner.
- Right side: the lane to the old wall, light slabs, flights of two or three low steps going up to the back, lantern lamps, benches, the white obelisk (footway 1502627898, x 36 to 37).
- Left side: the garden with the statue of Sabir, with lawn and old trees, between this house and way 153876715.
- Service way 1136381877 passes behind the house from (-23, 26) to (42, 42).

Ground at the walls, above the threshold of the door:

| x, y | Height | How known |
| --- | --- | --- |
| 0, -27 (door) | 0.0 | photographs |
| -7, -27 | -0.1 | measured, photographs 2015 and 2026 |
| 8, -27 | 0.07 | measured, photographs 2026 |
| -28, -23 (left front corner) | -1.75 | measured, photograph 2015 |
| 28, -23 (right front corner) | 0.2 | measured to 0.1, photographs 2026 and 2011 |
| -28, -15 (left flank) | -1.3 | measured to 0.3, photograph 2015 |
| 28, -13 (lane) | 0.9 | measured to 0.3, photograph 2026 |
| -28, 16 (left flank, end) | -0.8 | measured to 0.5, photograph 2015 |
| 28, 27 (back, right) | 2.0 | guessed, the lane goes on rising |
| 0, 15 (yard) | 0.5 | guessed |

The walls go down to -5.5, so lower ground shows wall and no gap.

## What differs from the photographs

- Guessed, because no photograph shows them: the yards, the back, the roofs behind the parapet, the number of windows at the far end of the flanks.
- The carved bands repeat three drawings of a flower with stems; the real ones have more kinds and end in letters round the door.
- The small arched cellar windows in the foot of the left wing are missing; the bushes hide most of them.
- The two or three low steps at the right corner, up to the lane, are left to the map: their height against the pavement is not known.
- The crack and the patches of new plaster on the front are left out.
- The brackets of the balcony are plainer than the real ones.
