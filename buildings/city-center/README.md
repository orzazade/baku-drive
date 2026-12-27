# "Monolit" house, City Center (Istiglaliyyat and Azerbaijan Avenue)

Folder `city-center/`, one model `CityCenter`. OpenStreetMap calls way 211461712 "City Center / Monolit": it is not a modern shopping centre but the big stone house of 1941 with six columns on Azerbaijan Avenue, shops on the ground floor and flats above.

    nice blender -b --factory-startup --python-exit-code 1 -P city-center/build.py -- out=/tmp/CityCenter.glb
    nice blender -b --factory-startup --python-exit-code 1 -P city-center/check.py -- /tmp/CityCenter.glb hit=/tmp/CityCenterHit.glb

| | |
|---|---|
| Triangles | 264,528 (hull 192) |
| Materials | 5: `Stone`, `Paint`, `Glass` (all panes and nothing else), `Pave`, `Dark` |
| File | 19.2 MB |

## Place

Zero of the model at x -716.66, y -80.50 in the map of the game, turn -110 (the front looks to Azerbaijan Avenue, compass 70). x runs to the north, y to the back.
Zero height is the pavement before the porch. **Istiglaliyyat Street climbs**: the pavement along that side rises from 0.45 m at the front corner to 5.8 m at the back end (`land` in `shape.py`, read from the photo). The walls go down to -3 m, so the land may lie lower, but the shop doors on that side stand at these heights.

## Measured

Two photos, solved with the outline of OpenStreetMap: the front from across the avenue (3 pixels off in a picture 1920 wide) and the side to Istiglaliyyat Street (3 pixels).

- Front 48 m, side 80.6 m, north side 77.6 m, a court behind that is open to the back
- Middle of the front 28 m wide, 1.1 m before the wings, roof edge 26.0 m; wings and tall blocks 24.0 m; low part on the street 20.7 m
- Six columns 3.27 m apart, galleries at 9.8, 13.2, 16.3 and 19.2 m; porch with three arches 2.2 m wide and seven steps
- Storeys 3.15 m. The floors of the middle lie half a storey higher than those of the wings, as on the photo
- Street side: twelve windows 3.15 m apart in the low part, white arches in the top row, balconies at six of them
- Colours (red, green, blue of 255): plaster in dull light 199, 191, 172 and 215, 207, 181, in low sun 224, 182, 157, dark field 95, 87, 73. Colour on the corners .545, .470, .345 linear, trim .640, .560, .400. Glass: base .098, .104, .108, roughness .06 to .13

## Guessed

- The back end of the street side: only the edge of the second tall block is on a photo. It is taken as 29.8 m long, with two groups of balconies
- North side and court: plain windows in the same rows
- Shops: glass fronts as on the photo, all names invented. The bank and shop names on the photos are not used
- Roofs, air boxes in place and number

## What lies round it (`ground.json`)

Slabs on the three street sides, a tar court. Plane trees on the avenue, acacias on Istiglaliyyat Street. Within 60 m: Sabir park and the Academy of Sciences across the street, the literature museum's park across the avenue, houses of ten floors to the west.

## What still differs

- The heads of the columns are simple leaves and scrolls
- The memorial plates beside the porch are left out
- Trees hide the ground floor on both photos; the order of doors and windows there is loose
