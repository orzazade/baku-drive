# Kiosks of Baku

Which kinds there are and why in this order: `KINDS.md`. Where they stand: `places.json`. Sizes, triangles and materials: `pieces.json` (the build writes it).

    nice blender -b --factory-startup --python-exit-code 1 -P kiosks/build.py -- out=<folder>/KioskPress.glb
    nice blender -b --factory-startup --python-exit-code 1 -P kiosks/check.py -- <folder>/KioskPress.glb hit=<folder>/KioskPressHit.glb

The name of the file says which kind is built. One file holds all looks of a kind, each a mesh at the origin.

## Use

- Metres, up = +Z. Zero is the pavement in the middle of the front, the front looks to -Y, the kiosk stands behind it (y > 0). Awnings and wings reach in front of it.
- `<Name>Far` is the plain shape for far away. `<Name>Hit.glb` is the hull for cars, it includes the open wings.
- **Glass is a mesh of its own**: `<Look>Glass`, material `Glass`, see-through. Everything behind it is really there. Nanite cannot draw see-through things: draw this mesh without Nanite, or leave it out near by and nothing is missing but the shine.
- Multiply the corner colour in, as in street-life: it holds the paint, the dust and the shade.
- Night: `KioskSign` (name band), `KioskPoster` (light boxes), `KioskInside` (walls and shelves), `KioskGoodsInside` (goods behind glass) and `KioskLamp` (tubes and bulbs) are materials of their own. Only `KioskLamp` shines in the file; for the others take their own picture as light, about 0.5. `KioskGoods`, `KioskPrint` and the rest stay dark.
- All names, titles, shows and goods are invented.

## The kinds

### KioskPress: press kiosk with the scaled dome

| Look | What |
|---|---|
| `KioskPress` | open, papers on the left wing, posters on the right one, green awning, No. 118 |
| `KioskPressBulbs` | the other way round, bleached awning, string of bulbs, No. 47 |
| `KioskPressShut` | wings folded over the window with a lock, awning rolled in |
| `KioskPressFar` | far away |

- Follows [No. 118, 2016](https://www.flickr.com/photos/116188956@N05/26144022343/); the look with bulbs follows [Feb 2024](https://www.flickr.com/photos/bvohra/53527878824/); side wall and roof from [No. 233, 2017](https://www.flickr.com/photos/77742560@N06/36898535172/).
- Size against people of 1.75 m in three photos: body 5.0 x 2.5 m, edge of the roof 3.3 to 3.4 m, dome 4.7 m, spike 5.1 m. The photos agree within about 10 %.
- Colours, photo in the sun and our picture in the sun: dark metal 45, 40, 33 and 49, 44, 40 (paint `2f2a20`). Awning in the photos 49, 113, 97 to 98, 146, 117.
- The real band says "Kiosk Press"; ours says "Mətbuat Köşkü" in the same kind of handwriting (rule: no real names). To change it: `press()` in `art.py`.
- Guess: the back wall, the door in it and the meter box; no photo shows them.

### KioskPainters: painters' stands of Fountains Square

| Look | What |
|---|---|
| `KioskPainters` | hut open at its right end (+X), pictures on the street wall and on the closed end |
| `KioskPaintersLeft` | open at the left end (-X), other pictures |
| `KioskPaintersShut` | slats all round, lock |
| `PictureRack` | black folding rack with three canvases, stands between the huts |
| `KioskPaintersFar` | far away |

- Follows [the row on the square, Oct 2023](https://www.flickr.com/photos/28095414@N02/53410613089/). They stand in a row, see `row` in `places.json`.
- Zero is the middle of the wall of pictures, not of the open end: that wall looks to the walkers.
- Size against the two men in the photo: 1.52 x 1.42 m, 2.38 m high with the lattice, about 10 % unsure. The floor is longer than the hut.
- Colours: slats in the sun 96, 67, 58 in the photo (paint `93654f`).
- The sixteen pictures are drawn in `art.py` (`painting`): pomegranates, the Maiden Tower, horses, flowers, lanes of the Old City. One big face in the photo was left out on purpose.
- Guess: the lamps, the stool and the paints inside, the two cards. No sign, so no `KioskSign`.

### KioskHood: the old press kiosk under a green hood

| Look | What |
|---|---|
| `KioskHood` | twelve-sided green tent with yellow letters, white windows, full counter, bench with sweets, bulbs |
| `KioskHoodBarrel` | round hood with white letters, dark frames, bulbs, names of the papers on the board below, side door |
| `KioskHoodShut` | the first one with its shutters down |
| `KioskHoodFar` | far away (of the first one) |

- The first follows [the kiosk near Narimanov park, Nov 2025](https://commons.wikimedia.org/wiki/File:Baku_kiosk_near_Narimanov_Park.jpg), the second [No. 68, 2011](https://www.flickr.com/photos/53267244@N03/6437241535/).
- Size: the first against the fridge beside it (1.95 m), body 2.44 x 2.0 m, tent 3.4 m across, 3.1 m high; the second against the reader in front (1.75 m), body 2.9 x 1.7 m, hood 4.0 m wide, 2.95 m high.
- Colours: tent in the sun 70, 103, 93, its hanging edge 36, 89, 89, wall 27, 64, 49, frame 179, 168, 166 in the photo.
- Guess: sides, back, air conditioner, how deep they are. The green of the round hood: its photo is black and white.
- `KioskSign` is only the part of the hood with letters. The real letters are not lit from inside; a third of the light of the other signs is enough.

### KioskSweets: sweets kiosk of the Boulevard

| Look | What |
|---|---|
| `KioskSweets` | open cube of dark timber, corn, popcorn, cotton candy, fridge, windmills, balloons, bulbs |
| `KioskSweetsIce` | the same in cream paint with a trough of ice cream and wafer cones |
| `KioskSweetsShut` | the dark one with its shutters down |
| `KioskSweetsFar` | far away (of the first one) |

- Follows [the kiosk on the Boulevard, Apr 2025](https://www.flickr.com/photos/gmoscarda/54565833131/). The cream paint is taken from the wooden house in [a second photo, June 2025](https://www.flickr.com/photos/gmoscarda/54612562255/).
- Size: height against the people beside it (1.65 m assumed), 2.45 m. Width and depth, 2.7 x 2.5 m without the goods that hang outside, are estimates from the same photo.
- Guess: all colours (the photo is black and white), back, right side, floor, what stands on the shelves.
- The signs of the photo carry real brands; here they are plain words.

### KioskThings: what stands beside

`SnackRack` (crisps), `BalloonStand` (balloons, balls, windmills), `WaterStack` (packs of water). Hit boxes are in `pieces.json`. Fridge, ice chest and wooden plant boxes are in street-life.

## How it is made

`parts.py` has the bodies (on top of street-life's `shapes.py`), `art.py` draws the pictures and the handwriting, `looks.py` holds the materials and writes the file, one module for each kind (`press.py`, ...). `view.py` makes test pictures by day and night. `check.py` with `spoil=hole`, `foot`, `many`, `twin` or `in` breaks a mesh in memory and must then end with 1.

Map data: OpenStreetMap contributors, ODbL (places). Photos were only looked at and measured.
