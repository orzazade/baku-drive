# Baku Convention Centre (Bakı Konqres Mərkəzi)

Heydar Aliyev Avenue, beside the Heydar Aliyev Center. Opened in 2015. The steel shell with its glass mouth, the two wings behind sun blades, the stone feet, and the paving with lawns that climbs one storey round the house.

    nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ConventionCentre.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ConventionCentre.glb hit=<dir>/ConventionCentreHit.glb

| | |
|---|---|
| Triangles, materials | 334,000, 9 |
| File | 30.5 MB, 16 pictures up to 2048 px, all computed |
| Hull | 988 triangles |
| Build | about 25 s on a Linux laptop, two builds give the same file |

## State shown
June 2016: most photographs on Wikimedia Commons are from that month. The gallery of the centre itself (2018, 2019) and a photograph of August 2020 show the same house. Banners, flags, event signs and the letters over the porch are left out.

## Place, turn, height
- Place and turn of the first model are right: the outline of OpenStreetMap (way 399442046) lies within 0.1 to 1 m of its box. The front is the glass mouth, y = -99.
- **The height of the first model was wrong: 27.5 m. The crown of the roof is 37 m** above the square in front (uncertain by half a metre). Four cameras were solved from corners the photographs share: from the avenue, from close by, in the evening from the left, and from a tower 440 m away; mean error 1 to 2 pixels. So the outer lines of the first model above 20 m do not apply; `check.py` holds the new ones.
- Corners of the glass mouth: upper (-31, -96.6, 19.6) and (21.3, -95.4, 23.1), lower (-33.6, -76.7, 6.0) and (24.9, -69.3, 5.8).
- The paving at the back lies at 7.5 m. The shell starts at 13.1 m there and its upper edge is 25 to 26.8 m high. The blade wings reach 20.5 m on the right and 18.5 m on the left and run down to 13.5 m.

## What was seen, what was decided
- The skin changes its colour with the side: green beside the glass, rose along the sides, violet to teal at the back. Compared in linear light with the photographs: nose .16/.23/.22, roof .24/.27/.30, back .09/.09/.17 to .08/.14/.20, stone .29/.30/.27.
- The solar panels on the roof stand in the columns one sees from the tower, 48 of them.
- The back is known from one photograph over the lawn. The three slanted doors are where it shows them.
- Not in any photograph, so decided here: the small doors in the left and right side walls are left out; the round disc in the roof lies 0.7 m lower; the pit with stairs in the back paving (about x -14 to 7, y 93 to 115, a parapet two metres high) is left out, because half of it lies outside the paving that belongs to the model.
- One can drive under the house between the stone feet and the side walls at the right (x 41 to 60, y -60 to -24): the drive is open in the hull.

## The map within 60 m, in metres of the model
Zero is the paving of the square in front of the porch.

- **Replaces** in OpenStreetMap: building 399442046; lawns 626380612, 626380613 and the parts of 626380610 and 626380611 inside x < 93; retaining walls 626381377 to 626381386 and 626381454; walls 1415766257 and 1415766258; the upper footway 1415766254 where it lies inside the model.
- **Belongs to the model**: the upper paving at 7.5 m with its walls (x -84.6 to 80, y -45 to 108, falling to 4.9 m at the left front), five sloping lawns at the right (x 58 to 93, y -78 to 94), the stairs between them. Nothing of the map may stand in there.
- **Ground**: flat at 0 for y < -45 from x -110 to 58. The service road (ways 1416382770, 771, 773) passes in front of the porch at y about -87, level. On the right the pavement of Khatai avenue climbs from 0 at y -80 to 4.4 at y 94. On the left Tabriz street (x -103 to -122) climbs from 0 at y -50 to 7.4 at y 108. At the back the lawns (ways 626380606, 607, 609) start at 7.4 at y 108.
- **Paving**: pale stone (linear .62/.57/.52) on the square, x -84 to 57, y -125 to -45. Lawn .21/.25/.055.
- **Trees**: none within 30 m of the front. Young trees along Tabriz street at x -81 to -84 from y 93 on, and in the park south of y -130.
- **Free**: the overhanging mouth reaches y -99 at 20 m height and is open below; lamps and trees stay out of x -40 to 30, y -105 to -65.
- Lamps along the avenue x 90 to 92 and the bus stop at (-89, 71) come from the map.
