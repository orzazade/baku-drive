# Central department store (Mərkəzi Univermaq, MUM), Azerbaijan Avenue

Folder `univermaq/`, one model `Univermaq`: the stone store with its carved doorway, white window bands between stone piers, red and yellow letters on the roof and glass shops round the foot.

    nice blender -b --factory-startup --python-exit-code 1 -P univermaq/build.py -- out=/tmp/Univermaq.glb
    nice blender -b --factory-startup --python-exit-code 1 -P univermaq/check.py -- /tmp/Univermaq.glb hit=/tmp/UnivermaqHit.glb

| | |
|---|---|
| Triangles | 114,670 (hull 72) |
| Materials | 9: `Stone`, `Granite`, `Paint`, `Cloth` (awnings), `Sign`, `Frame`, `Glass` (all panes and nothing else), `Pave`, `Dark` |
| File | 8.5 MB |

## Place

Zero of the model at x -679.41, y 127.39 in the map of the game, turn 71 (the front looks to Azerbaijan Avenue, compass 251). x runs to the south-east, y to the back. Outline: OpenStreetMap, way 153876708.
Zero height is the pavement before the door. **Nizami Street falls**: at the back end of that side the land lies at about -1.3 m, there a second row of shop glass comes out below the first. The walls go down to -3 m.

## Measured

Two photos, solved together with the outline: the front (3 pixels off in a picture 1920 wide) and the corner of Nizami Street (5 pixels).

- Front 33.8 m, which is 1.7 m wider than on OpenStreetMap: both photos say so. Sides 61.6 m
- Five bays of 6.44 m on the front, seven of 6.64 m on the side and an end part with small windows
- Window rows 6.16 to 9.8, 11.24 to 14.99 and 16.38 to 19.29 m, low windows 20.44 to 22.0 m, roof edge 24.6 m, letters up to 27.6 m
- Doorway 6.1 m wide, top of its arch 7.5 m, floor 0.68 m up with five steps of red granite
- Colours (red, green, blue of 255): stone in the sun 218, 204, 155 and 213, 198, 157, white fields 211, 207, 191. The model gives 192, 176, 157 under its own sky

## Guessed

- The side to Nigar Rafibeyli Street is built like the one to Nizami Street; the back is plain with small windows
- The green awnings are those of September 2026. The six names on them are invented, the photos show other ones
- Dolls and lights in the shop windows, air boxes, houses and masts on the roof
- Lower row of shops on Nizami Street: its height comes from the photo, its doors do not

## What lies round it (`ground.json`)

Slabs before the front and on both sides, a tar yard behind, six oleanders in tubs before the shops. Within 60 m: Azerbaijan Avenue, houses of four and five floors across Nizami Street and behind the yard.

## What still differs

- The carving round the door has the right parts in the right place, but its own pattern
- The big letters are wider than on the roof
- Curtains are more even on the photos
