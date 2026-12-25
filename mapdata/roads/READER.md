# How to read a bundle of streets

You look at streets of Baku from straight above, put together from real photos, and write down what lies on them. A driving game then builds each stretch from your line. People from Baku
will look for their own street. Your task names a bundle number, `NN` below.

First read `mapdata/roads/README.md`: the sheet, the form and every word you may use.

Your sheets: `target/roadbundles/NN.jsonl`, about 100 lines, neighbours next to each other, each with the street's name, its length (`long`) and the map's road width (`map_wide`). For every line open
`target/over/<sheet>.jpg` with your picture viewer and look at it, one sheet at a time, at full size. Then write one line of JSON to `mapdata/roads/read/NN.jsonl`. Write it at once, before the next
sheet, so nothing is lost if you are stopped. If the file exists already, go on after its last line.

## Reading well
1. First the photo below: what kind of street is it, how many lanes, are there painted lines at all, what is the pavement made of, how do cars park? Many side streets have no lines: then leave `lines` out.
2. Then from above: the kerbs first. A kerb is a long thin line where asphalt meets pavement. Parked cars often hide it: the wheels nearest to the pavement stand 0.2 to 0.5 m from it, so you may
   work it out. If you cannot tell within 0.7 m, leave that side out.
3. Read every place from the yellow grid: a line every 5 m, a tick every metre. Lanes are 2.7 to 3.8 m wide, painted dashes 1 to 6 m long, arrows 3 to 5 m, zebra stripes 2.5 to 6 m long, round lids
   0.6 to 0.8 m. If yours are far from that, you have misread the ruler, or the sheet is stretched: then write `"see":"part"` and say so in `note`.
4. `clear` in the bundle says how well the photos agree (1 is best). Below 0.5 expect smears: write only what you are sure of.
5. Two halves of a sheet that do not meet come from two photos. Take the one that is sharper.
6. Colours: of the dry thing itself in daylight, not of its shadow. Asphalt in Baku is a warm grey.
7. Put only things into `stand` whose foot you can see. The foot is the end of the smear nearest to the camera, for posts and trees usually a small round spot.
8. No faces, no number plates, no names of people.
9. Roadworks and building sites were only there in the photo year: leave out `road_is`, `tone` and `worn`, and say it in `note`. We build the finished street.

After every 20 sheets and at the end run `tools/readings.zsh --roads mapdata/roads/read/NN.jsonl`. It must end with READINGS OK; repair what it names. Do not commit, touch no other file: others work
beside you.

When all are done answer in at most 8 lines: how many good, part and no, and what the form could not say.
