# How to read a bundle of Wikimedia houses

These are sharp photos of single houses in Baku, many from 2026. You write down exactly what is on each wall, and each house of a driving game is then built from your line, window by window. People
from Baku will look for their own street. Your task names a bundle number, `NN` below.

First read `mapdata/fronts/README.md`: the whole form, and every word you may use. Two or three finished lines in `mapdata/fronts/read/05.jsonl` show how much detail is wanted.

Your sheets: `target/cbundles/NN.jsonl`. For every line open `target/csheets/<sheet>.jpg` with your picture viewer, one at a time, at full size. The file names of the photos (`photos`) often name the
street and the house number.

## What is different here
- These photos have no ruler. The last picture of each sheet is a small map, north up: our house in red, its walls to a street in green with a number. `walls` in the bundle gives for each number its
  length in metres (`long`), the way it looks (`looks`) and the street in front of it. That length is your ruler: the wall runs from `left` 0 to `right` = `long`, left and right as you see it
  when you stand in front of it.
- Find out which wall each photo shows: by the street in the file name, by the shape of the house at its corner, by how many windows fit into the length. One window with its piece of wall
  is usually 2.5 to 4 m wide. If the photo shows two walls meeting at a corner, read both.
- A photo from the side makes the far end look narrow: count the windows and spread them evenly over the length unless the photo clearly shows otherwise.
- Heights: a door is 2.1 to 2.6 m high, a gate 3 to 4 m, a floor 2.8 to 4.5 m, a person 1.7 m. `ground` is 0. `map_high` is only a guess of the map.
- One line per wall you can see, with `"wall":"c<house>_<number>"` as given in `walls`. For a house of which no photo shows a street wall (inside, a detail, another house) write one line for its
  first wall with `"see":"no"`.
- If a wall in the map is much longer than the house in the photo, the map has several houses in one: give this house's own `left` and `right`.
- `good` if you see the whole wall from the pavement to the roof, else `part`.
- No faces, no number plates, no names of people.

Write each line to `mapdata/fronts/read/cNN.jsonl` at once, before the next sheet. If the file exists already, go on after its last line. After every 20 sheets and at the end run
`zsh -f tools/readings.zsh mapdata/fronts/read/cNN.jsonl`. It must end with READINGS OK; repair what it names. Do not commit, touch no other file: others work beside you.

When all are done answer in at most 8 lines: how many good, part and no, and what the form could not say.
