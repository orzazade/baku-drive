# traffic

Makes the lanes that the moving cars follow, out of the finished city: `tools/traffic/target/release/traffic target/city` writes `target/city/traffic.bin` and ends with TRAFFIC OK. `tools/unreal-city.zsh` runs it after the city is made. It takes 7 seconds.

- Every street from residential up gets its lanes, on the right-hand side, as many as the map says and the width allows (2.75 m each at least).
- A parked car that stands in a lane pushes the whole lane up to 1.3 m to the left. Where that is not enough the lane is left out.
- Between two rows of parked cars there is often room for one car only. Such a street goes one way from end to end: the way that leaves the most road to drive on.
- The map sometimes draws two roads on top of each other. Of two lanes that lie on each other against each other, or the same way for more than 60 m, the one of the smaller road goes. Where lanes only part or join, the cars look out for each other.
- At a crossing there is a curve from every lane to the ones it may take: left from the lane at the middle, right from the one at the kerb, straight on from any. Curves tighter than 3.2 m are left out.
- Lanes that lead nowhere are taken out again and again, so a car never has to turn round.
- For each curve the file lists the others that cross it. The game lets nobody in while one of them is taken (`BakuTraffic.cpp`).

- Where a small street joins a bigger one at a sharp angle, its lane ends early, so that nobody waits with the nose in the other lane.
- Traffic lights come from the city (`lights` in `city.json`, made by `tools/citygen/src/lights.rs`). The map marks them, and 25 crossings have them because street photos show them. A lane that leads to one says how far along its cars wait, and two numbers: when the round of 44 seconds begins, and how long green is. The lamps of the copy on the street carry the same two numbers in their colour, and their material (`changing` in `tools/unreal_city.py`) counts from the same clock as the cars. So nothing has to be told to the lamps while the game runs. One road has green for 22 seconds, the other for 14, amber takes 3, and one second is red for all.

How the cars behave is in the game: 60 of them within 430 m, new ones come only behind a house or so far off that they are a dot. Who has waited 7 seconds at a crossing squeezes past others that stand too; at a red light nobody does. Whoever stands 100 seconds is taken away while nobody looks, a wreck after 30. They blow the horn at the player who stands in their way, and drive round the player or a wreck when the other side is free and there is no kerb.

`cargo test --release` checks the side of the road, the parked car, the narrow street, two roads on top of each other, the sharp angle, the light and the dead end on small made-up streets. The run itself checks that every curve begins and ends at its lanes and no parked car stands in a lane.
