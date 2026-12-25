# Academic National Drama Theatre (Azərbaycan Dövlət Akademik Milli Dram Teatrı)

The state theatre of Azerbaijan on Fuzuli square, opened in 1960 and clad anew before 2011. The model shows it as it stands since then: the front as in photographs of 2011 to 2014,
the back as in October 2015. The newest pictures of the front (January 2024 at night, the sign in October 2025) show the same house. Posters and the stands between the doors are left out, the name stands.

    nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/theatre/DramaTheatre.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/theatre/DramaTheatre.glb hit=/tmp/theatre/DramaTheatreHit.glb
    nice blender -b -t 5 --factory-startup -P view.py -- /tmp/theatre/DramaTheatre.glb /tmp/pictures street door corner back above steps head sky=<some .hdr>

`sizes.py` holds every measure, `theatre.py` the parts, one function each. The walls come from `kit/finestone.py`, the carving from `kit/carve.py`, thin slabs and closed bodies from `kit/cladding.py`.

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
- The upper edge of the stage tower has tall carved leaves in the photograph, here it is a plain moulding.
- Flat roofs, drains and lightning rods are simple.

## What must change on the map within 60 m

- Way 174900796 goes, the model stands in its place.
- The ground is not level. The square in front lies at 0 (-5.3 in the game) and rises to about 4.4 m on both long sides beside the terraces and to about 6 m at the yard gate behind (heights above the foot of the stairs). The walls go down to 3 m below 0 on all sides, so the ground may lie anywhere between.
- Two more low steps of 15 cm run across the square before the stairs. Fuzuli street in front lies about 3 m lower than the square.
- Right side: Fuzuli street runs 9 to 15 m beside the wall, three lawns between (ways 1510960850, 1510960851, 1510960852). Left side: a footway at 11 m (way 1445714285), Mirzaaga Aliyev street at 22 m. Square: way 1510960849.
- In front: the monument of Fuzuli on the square, magnolias and palms close to the stairs, lawns, black iron lamps.
- Behind: the yard with its gate at the back corners (-23.5, 46.3) and (23.6, 45.5) in the axes of the model, a garage (way 1069368467), the garden and the low house.

## Numbers

727,805 triangles, 7 materials, 8 pictures, 45.3 MB; what cars bump into has 372 triangles. Built in 51 to 53 s on a Linux laptop, two builds give the same file. `check.py` ends with 0, and refuses the house when its front is made 60 cm wider.
