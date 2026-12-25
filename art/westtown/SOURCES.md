# Sources

Pictures were only looked at. They lie in `target/westtown/` (not in git), none is used as a texture.

## Where things stand

- **Satellite picture**, Esri World Imagery, taken 12 October 2025 (WorldView-2, 0.5 m): all houses, school, gate, kindergarten, sports tent, square, wall. Its own error against the globe is given as 8.5 m, but it lies on the OpenStreetMap streets, and the four slabs agree with the map within 1.7 m.
- It looks from the side. Every roof was moved back to its foot by 0.384 m to the south-west and 0.073 m to the north-west for each metre of height.
- **OpenStreetMap** (`osm.json`): way numbers, roads, the barrier nodes.
- **The builder's plan** (`plan.jpg`), fitted with least squares (turn, scale, shift, lean of the roofs), 13 shapes: rest error 3.2 m (largest 7.7) against OpenStreetMap, 2.2 m (largest 4.1) against our places.
- OpenStreetMap against our places: 4.1 m, largest 8.8 m. The slabs are 0.6 to 1.7 m apart. The largest are the second pair and the third tower, where the satellite picture shows open paving on the map's shape. The satellite picture won.
- Check: the camera of the builder's drone photo was found from 12 points of our houses. They land 8 pixels from the photo on average, one is 26 off (a slab is about 280 wide).

## What it looks like

| What | From |
|---|---|
| Colours, floors, balconies, high parts of all houses | Drone photo on westtown.az (building news), photos in flat ads on yox.la, bina.az, yeniemlak.az, arenda.az |
| Yard houses: 4 red floors, 9 cream, red bays; windows on the door side, balconies behind | the same photos |
| Road towers: 4 cream floors, 11 with red balcony backs, tall windows on floors 2 to 4 and the top two | ad photo from the metro square, drone photo |
| Tower size 35.5 x 19.6 m, doors in the middle of the yard side | Floor plan of house 17 on westtown.az |
| Heights: 3.15 m a floor | Shadow of the third tower in the satellite picture (53.6 m), lean of the roofs |
| Landau School, long wing with the entrance | Photo on landauschool.com |
| School roofs and rear wing, gate, kindergarten | Drone photo (before the finish), satellite |
| Gazebos, planters, lamps, slide, playground, steps | Ad photos from the yards and balconies |

The builder's drawings show the yard houses the other way round (red above, pale below), a basketball court and no tent. The photos won. Only the general layout was cross-checked with the drawings; no house has its look from them alone.

## Guessed

- Barriers: the place of the main one is a map node right under the arch. That there are two arms, their length (4.6 m) and the post side are guessed; no photo shows them.
- Door side of the first single house and of pair 1. The door side of slabs 1 and 2 is read from the drone photo only.
- Narrow sides of the towers, back of the school, insides of the kindergarten court.
- Height of the gate (6.7 m), kindergarten (7.4 m), tent (8.4 m) and ramp roof (3 m); what the ramp roof covers.
- Benches, inner-road lamps, air conditioners, single trees in the strip by the main road (the strip is real, the trees are spread by chance).
- Second yard furnished like the first, only the planters at its edge are seen.
- Height of the walls.
