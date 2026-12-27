# State Oil and Industry University (Azərbaycan Dövlət Neft və Sənaye Universiteti)

Azadliq avenue 34, between the avenue, Dilara Aliyeva street and the square before the railway station. A whole block that grew in three goes:

- the **long front on the avenue** (110 m), yellow brick and cut stone: two storeys of about 1900 with half columns and two carved doorways, two more storeys from the 1930s with round gables;
- the **station side** of the 1930s with its slanted corner tower, in its new coat: pale plaster, grey pilasters, the name in letters on the roof;
- the **flat block of the 1960s** on Dilara Aliyeva street; behind all of it three yards with low halls and a tall flue.

**The years shown**: station side as in November 2024 and June 2025, avenue and side street as in September 2016 (the newest pictures found of them), yards and roofs as in October 2014. No banners, no posters.

    blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ADNSU.glb
    blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/ADNSU.glb hit=<dir>/ADNSUHit.glb
    blender -b --factory-startup -P view.py -- <dir>/ADNSU.glb <pictures> j22 s16 aer street portal side above sky=<some .hdr>

`shape.py` holds every measure, `station.py` the station side and the tower, `old_house.py` the avenue, `yards.py` the side street, yards and roofs, `textures.py` draws brick and plaster.
Part names (`house.py`) and `quick` behind `out=` build only these parts, or build without the finer shade. Stone is the picture of `../city-hall`, windows those of `../hotel-tower`.

## Place

| | first guess | right |
| --- | --- | --- |
| place, metres from 40.37 N 49.8425 E | (528.0, 961.2) | **(528.0, 961.2)** |
| height | -15.1 | the pavement before the door on the station side, model x -59, y -56 |
| turn | -21.0 | **-68.88** |
| map | way 3983666 | **relation** 3983666 (outer way 200195770, yards 299628408, 299628409, 299628410) |

The front looks to -y, west-south-west, to the avenue. With -21.0 the front would stand askew to the avenue by 48 degrees. x runs along the avenue from the station to the south corner, y to the back.

It is the right house, from sources that do not depend on each other:

- OpenStreetMap: relation 3983666 bears the name of the university and the number 34; 5 levels.
- Photographs of 2022 to 2025 show that name in letters on this roof, next to the glass roof of the metro station 28 May; three of them carry a place in their data, 40.3783 to 40.3785 N, 49.848 E, which is this block.
- The picture from a high house on the other side shows the block with the railway station behind it, as on the map.

The porch with round columns that many pictures show under the same name is **another house**: way 219730875 across the avenue. It is not built here.

## How the sizes were found

The corners come from the map. Six photographs (2005 to 2025) were solved together with one house: lines fit to 2 to 5 pixels of 1920, about .1 to .3 m.

| | m above the station pavement |
| --- | --- |
| belt / top of the station side | 14.5 / 23.5 |
| ridge behind it | 24.7 |
| ledges of the old house | 3.8, 9.7, 14.2 |
| its eave / ridge / top of the gables | 20.0 / 21.0 / 22.5 |
| flat block on the side street | 16.5 |

- The photographs would like the front on the avenue 3 m further back than the map has it. The map was kept; so the bays of the station side are 4.26 m wide instead of the measured 4.0.
- **On no photograph**: the back to the square north-east (x -28 to 46, y 35 to 51) and the far end of the side street from y -10 on. They go on in the same dress. The gate for carts at x -7 is there because the map has a way through the house; how it looks is guessed, and it is shut.
- Yard walls and roofs: from one picture from above, 80 m high. What the roofs hide is guessed.

## Colour

Averages in linear light, photograph and model through the same camera. The light differs, so the shares count (red to green, blue to green):

| | photograph | model |
| --- | --- | --- |
| plaster in the shade, 2022 | .29 .32 .34 | .14 .16 .20 (darker sky) |
| pilaster to plaster | .54 | .73, set between 2022 (.54) and the faded grey of 2024 |
| glass, station side | .018 .037 .071 | .016 .027 .056 |
| brick to roof, from above | red 1.29, blue .61 | red 1.36, blue .60 |
| yard wall to roof, from above | red 1.20, blue .61 | red 1.20, blue .67 |

The windows are the picture of the hotel tower made darker (x .55 to .62) and less green.

## What the map needs

Metres of the model, x along the avenue, y to the back. What the model brings itself: all walls to 3 m under zero, door steps. No pavement.

- **Replaces**: relation 3983666 with its ways 200195770, 299628408 to 299628410. Way 1551222270 beside it (x -44 to 0, y 53 to 96) is a building ground, not part of the house.
- **Avenue**, y -67.7 to -72.5: pavement of grey stone, a row of plane trees near the kerb about every 8 m (seen 2016), black lamp posts with two arms between them. Carriageway: middle y -77.5, three lanes and a bus lane.
- **Station side**, x -60 to -78: paving of long grey slabs with single reddish and dark ones. A green bicycle path runs along at x -74 (y -66), -72 (y -36), -66 (y 5), -47 (y 38). Along the wall, about 3 m from it, from y -40 to -10 a bed with slim cypresses about 3 m high (11 seen in 2024), further on small red-leaved trees. A stair to the underpass with a grey granite wall and a brown rail at y about -46 to -34, 6 to 9 m from the wall. A round brown tub with a yellow tree by the door, two small lawns before the wide bay.
- **Side street**, x 59.7 to 70: pavement, some small trees by the old house (2016). Middle of the road x 73.5.
- **North-east**, y 51 to 74: paving, bicycle path from (-32, 50) to (70, 74), foot way 626026320.
- **Yards**: asphalt; one big tree at about (-14, 5), smaller ones at (30, 15).
- Free room: 4 m before the avenue front, 10 m and more before the station side.

Height of the ground round the walls, zero is the pavement before the station door:

| x, y | height | |
| --- | --- | --- |
| -59, -56 station door | 0 | measured (zero) |
| -58, -30 | 0 | measured within .2 |
| -55, -68 tower | 0 | measured within .2 |
| -29, -68 first doorway | -.3 | measured |
| 29, -68 second doorway | -1.2 | measured |
| 60, -68 south corner | -1.7 | measured |
| 60, -53 brown door | -1.6 | measured within .3 |
| 60, -20 | -1.4 | estimated from the photograph of the corner |
| 53, 68 round corner | -.7 | guessed |
| 20, 51 and -20, 36 back | 0 | guessed |
| -10, 0 yard | 0 | estimated from above |

If the terrain disagrees, keep the station door at zero: along the avenue the walls go down to -3.

## What differs from the photographs

- The emblem of the university on the wall and the white figure on its door leaves are left out; the name stays, in our own letters, and the leaves carry a plain pointed field.
- The leaf garlands between the half columns are left out; shield, crossed tools, flowers and scrolls over the doors are our own, after the picture.
- The top ledge of the old house is one line of tin with funnels; in the photograph it is bent and patched.
- Cables, street signs, cameras, bird spikes and the lamps on the ledges are left out. Air conditioners and open windows stand by chance.
- The block over the yard has one roof instead of two at different heights.

## Numbers

| triangles | materials | file | hull | time |
| --- | --- | --- | --- | --- |
| 314,896 | 7 | 20.7 MB | 248 | about 55 s |

Two builds give the same file, `check.py` ends with 0. With one roof slope left out and the side street 60 cm too high the check fails as it should: open edges, looks into the house, and the height of the flat roof.
