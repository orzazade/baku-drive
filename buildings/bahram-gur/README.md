# Bahram Gur fountain

Bronze group before the lower station of the funicular: Bahram Gur, hero of a poem by Nizami, kills the dragon. Made in 1959 by Albert Mustafayev, Gorkhmaz Sujaddinov and Aslan Rustamov, repaired in December 2007. The model shows it as on photographs of February and April 2022, with water in the basin.

`group.py` sculpts the man, the dragon and the mound, `basin.py` lays the basin.

## Is it the right place?

- OpenStreetMap has the node 3648179395 "Bəhram Gur" and round it the round water way 133160752.
- A photograph of February 2022 (Wikimedia Commons, "4. Bakhram Gur") shows the group with the lower station of the funicular straight behind it. Another one there ("Dragon Slayer - panoramio") carries the place 40.3605, 49.8337, which is 7 m from the node.

## Where it goes

| | |
|---|---|
| Place | -751.7, -1060.4, -14.7 (the first guess; it is the middle of the basin on the map to within 0.3 m) |
| Turn | -116.1 (right: on the photograph from the square the man looks at us and the station stands behind him) |
| Zero | the paving round the basin |

The node on the map lies 1.8 m to the left of the middle of the basin. The group is set in the middle; the photographs show nothing against that.

## Size

- Basin 16.8 m across, from the map.
- Group 4.5 m over the paving. The sources do not agree: the Azerbaijani Wikipedia says 3.5 m, Wikidata and Commons say 4.6 m. On the photograph of February 2022 the distance to the station is known, and the statue comes out at about 4.7 m. So the larger number was taken.

## What the map needs

All in metres of the model: x to the right as seen from the square, y toward the station, heights over the paving.

- Take out way 133160752 (water) and node 3648179395. Leave a circle of 8.5 m free. Cut the ground out inside 7.9 m or keep it under -0.4: the model has its own water at 0.06.
- Paving: pale grey granite slabs, level, out to about 12 m on all sides (footway 626031800 runs along its edge). Seen.
- Behind it, y 12 to 14, a row of small clipped round bushes about 0.6 m high, one every 2.5 m, then parked cars and the street Şövkət Ələkbərova at y 22. Seen.
- To the right, x 12 to 24, a row of young trees 6 to 8 m high before the house with the loggias, two benches. Seen in April 2022.
- To the left, x -12 to -25, trees and bushes of the little park. Seen, the exact spots are guessed.
- Toward the square, y -12 to -20, open paving and lawn. Guessed.
- Water: the dragon spits a jet from its mouth, about (-0.2, -1.2, 2.5), straight up to 8 m or a little more. Small jets come from the ring of nozzles 2.4 m from the middle. The jets are not in the model; the game can make them.

| Spot (x, y) | Height | |
|---|---|---|
| (0, 8.6) toward the station | 0.0 | seen level |
| (6, 6) | 0.0 | seen level |
| (8.6, 0) | 0.0 | seen level |
| (6, -6) | 0.0 | guessed |
| (0, -8.6) toward the square | 0.0 | guessed |
| (-6, -6) | 0.0 | guessed |
| (-8.6, 0) | 0.0 | seen level |
| (-6, 6) | 0.0 | seen level |

The kerb goes down to -3.2.

## What differs from the photographs

- Sculpted by eye from four sides, not scanned. Pose, sizes and order of the parts fit; the single muscles, folds and scales do not.
- The dragon's body lies in fewer coils, and the mound is simpler.
- The face is not seen well on any photograph. It is made with a moustache and a cloth round the head.
- Kerb and nozzles: heights are guessed (kerb 0.16 m, nozzles 0.14 m over the water).
- Bronze in linear light: 0.05, 0.06, 0.07 on the chest and 0.10, 0.11, 0.13 on the leg. The photograph has 0.13, 0.14, 0.15 and 0.16, 0.17, 0.17, but that one was brightened by the telephone. In full sun the model is lighter.

## Numbers

- 170,958 triangles, 5 materials, 12 pictures, 7.2 MB. Hull: 300 triangles, 26 KB.
- Builds in about 10 seconds on the processor; the check takes 3 seconds and ends with 0.
- Two builds give the same file: sha256 of `BahramGur.glb` begins with `641ed35f79d1cf61`, of `BahramGurHit.glb` with `3b647add2b5e3f1b`.
- The check finds a planted mistake: without hands, head and sword it ends with 1.
