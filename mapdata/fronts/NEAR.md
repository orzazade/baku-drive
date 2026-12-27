# How to read a bundle of photos as they were taken

These are street photos of houses on the big streets of Baku. You write down exactly what is on each wall, and each house of a driving game is then built from your line, window by window.
People from Baku will look for their own street. Your task names a bundle number, `NN` below.

First read `mapdata/fronts/README.md`: the whole form, and every word you may use. Two or three finished lines in `mapdata/fronts/read/c07.jsonl` show how much detail is wanted.

Your houses: `target/nbundles/NN.jsonl`, one a line. For every line open `target/nsheets/<sheet>.jpg` with your picture viewer, one at a time, at full size.

## What is on a sheet
- Up to five photos, each with a number in its corner, taken from a car or on foot. The last picture is a small map, north up: our house in red and green, the numbers at its green walls are the walls of the
  bundle's line (`nth`), and an orange dot with a number shows where that photo was taken and which wall it looks at.
- The red frame in a photo is where the map thinks the wall is. **It is only a hint**: it can be 15 m off, too high, too small or on the house next to it. Find our house by eye: where the camera stands, which
  way it looks, the corners, gaps and side streets of the map, the neighbours. The photos of one sheet must agree with each other.
- **A whole drive can lie 100 m off along its street**: then the frames look right and every photo shows another house. `known` in the bundle names famous buildings near our house and how far they stand
  from its middle, in metres east and north. If one of them is in a photo, it must stand where the map says; if it does not, the photo does not count. `fit` in `photos` says how well the camera's place is known:
  0.5 and more is good, below 0.4 look twice. `around` (when it is there) names houses near by that were read from safe photos: how far they stand from our house, style, height in metres, signs, a note.
  Find one or two of them in the photos before you trust the frame. A big striking house (five floors and more, a tower) needs such a proof, or it stays `no`. Side streets, gaps and corners of the map must be in the photo too, at the right distance.
- `walls` in the bundle gives for each number its length in metres (`long`), the way it looks (`looks`) and the street in front of it. That length is your ruler: the wall runs from `left` 0 to `right` = `long`,
  left and right as you see it when you stand in front of it. One window with its piece of wall is usually 2.5 to 4 m wide: count the windows and see if they fit into the length.
- A photo from the side makes the far end look narrow: spread the windows evenly unless the photo clearly shows otherwise.
- Heights: a door is 2.1 to 2.6 m high, a gate 3 to 4 m, a floor 2.8 to 4.5 m, a person 1.7 m, a car 1.5 m. `ground` is 0. `map_high` is only a guess of the map.

## What to write
- One line per wall you can see, with `"wall":"c<house>_<number>"` as given in `walls`. `good` if you see the whole wall from the pavement to the roof, else `part`: then go on with the rhythm you see.
- If you see less than about a third of a wall, or can't be sure that it is our house, write no line for that wall. A wrong house is worse than a guessed one: people know their street.
- If no wall of the house can be read, one line for its first wall with `"see":"no"` and a `note` why. Say in the note when the photos show a much bigger or another house than the map has there.
- `gone` only if a photo of 2023 or later (`year` in `photos`) clearly shows the spot empty. An older photo proves nothing: somebody may have built there since.
- A garden wall, fence or hoarding before the house is not the house.
- If a wall in the map is much longer than the house in the photo, the map has several houses in one: one line for each, each with its own `left` and `right`.
- No faces, no number plates, no names of people.

Write each line to `mapdata/fronts/read/nNN.jsonl` at once, before the next sheet. If the file exists already, go on after its last line. After every 20 houses and at the end run
`zsh -f tools/readings.zsh mapdata/fronts/read/nNN.jsonl`. It must end with READINGS OK; repair what it names. Do not commit, touch no other file: others work beside you.

When all are done answer in at most 8 lines: how many walls good and part, how many houses no, which houses are well known or stand out and need a model of their own, and which houses the map has wrong
(number of the house and what the photos show).
