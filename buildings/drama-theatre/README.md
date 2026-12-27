# Academic National Drama Theatre (Azərbaycan Dövlət Akademik Milli Dram Teatrı)

The state theatre of Azerbaijan on Fuzuli square, opened in 1960 and clad anew before 2011. The model shows it as it stands since then: the front as in photographs of 2011 to 2014,
the back as in October 2015. The newest pictures of the front (January 2024 at night, the sign in October 2025) show the same house. Posters and the stands between the doors are left out, the name stands.

    nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/theatre/DramaTheatre.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/theatre/DramaTheatre.glb hit=/tmp/theatre/DramaTheatreHit.glb
    nice blender -b -t 5 --factory-startup -P view.py -- /tmp/theatre/DramaTheatre.glb /tmp/pictures street door corner back above steps head sky=<some .hdr>

`sizes.py` holds every measure, `theatre.py` the parts, one function each. The walls come from `kit/finestone.py`, the carving from `kit/carve.py`, thin slabs and closed bodies from `kit/cladding.py`.

## Round 2, 26 December 2026

- **Stone** warm pinkish beige instead of grey-green in the shade; the wall behind the columns, always in the shade, a little redder still. Numbers under "Colour".
- **Heads of the columns**: three rows of pointed arches, each further out than the one below, a leaf in every arch, the stone between them cut 6 cm deep and dark.
- **Cornice**: the arches stand 8 cm out over a dark ground, the squares and their flowers 5 to 7 cm. The carved parapets are cut 6 cm deep.
- **Before the stairs**: two red strips on the steps (photographs of 2012 to 2017) and the stone kerbs of two beds. `ground.py` writes `ground.json`: paving over the whole
  width of the square, the bed with palms, one long lawn, paths, trees. The two lawns that lay before the front in the game go.
- Windows darker, as by day on the photographs.

`view.py`: views that begin with `g_` stand 1.3 m over the ground of the game.

## Colour

Middle colours, 0 to 255. The photograph of 2014 has a quiet white balance, the one of 2011 is taken warm: 120, 93, 73 comes from there.

| | Photograph | Texture | Test picture | Round 1, same place |
| --- | --- | --- | --- | --- |
| Pylons | 179 171 151 (May 2014, thin cloud) | 211 185 162 | 175 162 161 | 168 170 177 |
| Wall behind the columns, shade | 102 86 70 and 89 76 60 (May 2014); 121 96 70 (2011, warm) | 213 181 153 | 116 102 100 and 108 93 92 | 106 109 116 and 100 102 108 |

Our test sky is blue and turns the shade blue, the photographs were taken under cloud. What counts is the game: in its shade the stone of round 1 came out as 116 116 103, red to green
1.00 and blue to green .78 (in light), .90 and .94 of what the texture says. By that the shaded wall behind the columns comes to about 1.30 and .65; the photograph of 2014 has 1.43 and .66,
the pylons to 1.21 and .69 against 1.11 and .76. This is reckoned, not yet seen in the game.
`SAND` (walls), `TRIMS` (carving) and `ROSE` (behind the columns) at the top of `theatre.py` are the paints.

## Place, turn and outline: the first model was wrong

`first-outlines.json` has a porch that sticks out 7 m in front, as if the columns stood before the wall. In truth the front is flat and the columns stand in a hall sunk into it. Its middle lay 1.5 m to the side, and it had no stage tower.
Outline on OpenStreetMap (way 174900796) and seven photographs solved together (SOURCES.md) agree.

| | first model | this model |
| --- | --- | --- |
| place in the game | -981.1, 577.9 | -980.6, 579.4 |
| turn | -108.0 | -108.0 |
| height of the ground at the foot of the stairs | -5.3 | -5.3 |
| front wall (y) | -40.5 (the porch) | -33.1 |
| width | 39.2 (walls) | 38.3 |
| depth | 69.8, and 5.4 m more at the back | 65.2, and a part 24.6 m wide that stands out 4.9 m at the back |
| cornice, stage tower | 25.35 for both | 21.67, 28.6 |

z = 0 is the paving at the foot of the front stairs, y runs to the back. The turn is that of the front edge on the map. The place is good to about half a metre.

Sizes read from the photographs: six columns 4.12 m apart, the hall between them 27.4 m wide, 5.1 m deep, from 5.5 to 17.9 m above the paving; seven doors; ten steps of 15 cm.

## What differs from the photographs

- The gate to the yard with its stone arch, the iron gate with the masks, the porter's house, the low house of three floors and the garden with its pavilion at the back are not in the model. They stand on their own beside the theatre.
- The ground floor of the back and of the long sides below the terraces is only partly seen in any photograph. It is plain blocks, with the back door as in the photograph of the yard.
- The left long side is taken to be the mirror of the right one. The two photographs of it are too small to tell more.
- The six bronze heads are plain heads without a likeness. The masts and dishes on the roof are left out but for a few.
- The roof behind the cornice is seen from no photograph from above. Its slope comes from the outline on the map and from one far view.
- The leaves in the heads of the columns follow the photographs in rows and number, their small lines are drawn freely.
- Two low steps cross the square on the photographs. They are left out: in the game the square lies level at that height and would bury them.
- The upper edge of the stage tower has tall carved leaves in the photograph, here it is a plain moulding.
- Flat roofs, drains and lightning rods are simple.

## What must change on the map within 60 m

- Way 174900796 goes, the model stands in its place.
- The ground is not level. The square in front lies at 0 (-5.3 in the game) and rises to about 4.4 m on both long sides beside the terraces and to about 6 m at the yard gate behind (heights above the foot of the stairs). The walls go down to 3 m below 0 on all sides, so the ground may lie anywhere between.
- The square has to lie at 0 over its whole width. In the game it climbs to 0.6 at x 30, y -40, and buries up to three steps at the right end of the stairs.
- Fuzuli street in front lies about 3 m lower than the square.
- Right side: Fuzuli street runs 9 to 15 m beside the wall, three lawns between (ways 1510960850, 1510960851, 1510960852). Left side: a footway at 11 m (way 1445714285), Mirzaaga Aliyev street at 22 m. Square: way 1510960849.
- In front: the monument of Fuzuli on the square, magnolias and palms close to the stairs, lawns, black iron lamps.
- Behind: the yard with its gate at the back corners (-23.5, 46.3) and (23.6, 45.5) in the axes of the model, a garage (way 1069368467), the garden and the low house.

## Numbers

906,423 triangles, 7 materials, 8 pictures, 51.2 MB; what cars bump into has 396 triangles. Built in 60 s on a Linux laptop. `check.py` ends with 0; on the way it refused three builds of this round (open edges under the column heads, two faces in one plane).
