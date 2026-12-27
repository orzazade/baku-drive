# underpass, second round: onto the real ground

Done on 26 Dec 2026; README.md says how, and which ten mouths found no room.

The first round lays every net flat, with the street at z = 0 everywhere. The city is not flat. Measured in the game's ground: at 55 of 96 nets the street at one stair lies more than 1 m above another, at 35 more than 2 m, at Memar Əcəmi-2 and 8 Noyabr 10 m. And 35 of the 321 mouths touch a road (10 of them stand on it), 21 a house.

`street.json` (made by the game's `tools/underpass_ground.py`): for every net `street` {point id: [height over the lowest stair of the net, slope to the east, slope to the north]}, `roads` [x1, y1, x2, y2, full width] and `houses` [ring], in metres from the first point of the net.

1. **Heights.** The street edge of each mouth lies within 7.5 cm of the ground there. The extra depth goes under the ceiling: new pieces with 1, 2 and 5 steps (each 30 cm long, 15 cm high) in the three looks, beside `FlightIn` with 10. A net with great differences may also step down inside a long passage, so that nobody walks 14 m down and up again: each passage at 4.5 to 6 m under the street above it, where that works.
2. **Room.** The cutting of a mouth stays 60 cm away from the edge of every road and 50 cm from every house. First slide it along its own way, then turn it along the pavement (stairs beside a street usually run along it), at most 15 m away. A mouth for which nothing fits is left out: its passage ends with `End`, and `all.py` names it.
3. **Known faults in the list:** the eleven places where stairs run back over their own passage. Put the points right in `metro-list` where the map or a photo says how it is.
4. `places.py` writes `places.json`, which the map program reads: `mouths` with the four corners of the ground that goes, `pieces` with x, y, z, turn, sx, sy. Give each mouth `z`, the height of its street edge. z = 0 is now the lowest stair of the net.
5. `check.py` as before, and new: no mouth on a road or in a house, every street edge on its ground. Plant one mistake of each kind.

Nothing else: no new looks, no polishing.
