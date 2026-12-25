# Ganjlik Mall

Gənclik Mall at the Ganjlik metro station, opened in 2015, beside the Tofiq Bahramov stadium. The model shows the house as it stood in the photographs of 2015 and 2016.

    nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GanjlikMall.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/GanjlikMall.glb hit=<dir>/GanjlikMallHit.glb

Metres. x to the right seen from Fətəli Xan Xoyski avenue, y to the back, z up; zero is the pavement at the right front corner.

92,000 triangles, 10 materials, 17 pictures, 9.0 MB, hull 584 triangles, 9 s to build on a Linux laptop.

## Place, turn, height

Checked against OpenStreetMap way 674677959 and six photographs whose cameras were solved (mean error 1 to 3 pixels).

- Place and turn of the first model are right: the front (−y) looks at the avenue, the right corner stands at the bus station, the stadium is behind it to the right.
- Height: the first model has 28.2 m. The outer edge of the white wing is 29.2 m high at the right front corner, dips to about 26 m near x 31 and rises to about 27.5 m at the left corner.
- Other heights: corner walls 23.3 and 22.4, glass box 22.6, stone block 21.4, terraces 12.1, side walls 22.2 in front falling to 19.9.
- OpenStreetMap draws the notch at the left front corner only roughly. The walls meet at (−78.1, −42.6), not at (−85.5, −38.9).

## What comes from photographs and what does not

- Front, both corners, right side and the left side as far back as x −96, y −8: from photographs.
- Back: no free photograph found. Shipping doors on the ground floor, plain stone and ribbed sheets above. Kept simple.
- Roof: not seen from above in any photograph. The vault over the hall is known from pictures of the inside; its place, the machines and the hatches are chosen.
- Left out: advertising sheets, shop signs, the letters of the name, the logo (the round sign on the glass box has a made-up pattern). The posters in the corner windows are blank pale panes.

Colours, averaged in linear light on lit parts, photograph: stone .38/.29/.21, pale glass at the side .63/.68/.70 (sky in it), grey box .29/.34/.41, red gate .23/.08/.03, columns in the sun .71/.72/.75, wing from below .23/.26/.35.

## What the map must know within 60 m (metres of the model)

It replaces way 674677959 and nothing else.

- **Front**: pavement from the wall (y −63) to the avenue. The avenue (ways 1048569765, 1548247018, 1548247017) runs from (−142, −83) over (−7, −86) to (89, −90). A bus stop stands at (58, −79).
- **Free**: under the wing nothing may stand between y −71 and −62 along the whole front, nor round the two corner porches (x 78 to 97 and −97 to −78, y −73 to −40). Trees and lamps stay out.
- **Level**: 0 along the front and the right side. At the left corner the street lies 1.9 m lower; the model has four steps down there, from (−93, −58) outwards. The road on the left (ways 1067672610, 1415417702, 1067672607) passes at x −108 at that level.
- **Right**: bus lanes (ways 899600535, 1552336824 to 826) run at x 98 to 101 from y −63 to 30, with stops at (98, −45), (98, −22), (98, 4) and (98, 30). The wing hangs over the kerb there, at 27 m.
- **Back**: car park way 1503654847 (x −31 to 68, y 66 to 117) and the service road 307032313 along y 116 to 122, falling back to the house at (66, 136). Ground level 0 in the model.
- **Paving**: grey slabs in front and at the right, asphalt at the back and left.
- **Green**: a strip of lawn on the left (way 1067672606, x −125 to −97, y −76 to −2) and trees at x −103 to −84, y 50 to 82. No trees within 20 m of the front.

## Files

`shape.py` measures, `skin.py` walls, panes and plates, `walls.py` the four sides, `porch.py` the two corners, `wing.py` the white wing with its columns, `roof.py`, `hull.py`, `textures.py` makes `textures/`, `view.py` pictures from the places of the photographers.
