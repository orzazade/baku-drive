# Sounds of the city

65 sounds for Baku: 13 loops (stereo) and 52 short ones (mono). 44.1 kHz, 16 bit, FLAC. **Nobody who can hear has judged them.** They were chosen and checked by measuring and by looking at pictures of the sound only. Listen to each one before it goes into the game.

- `sounds.json`: for each sound length, channels, loudness, peak, `loop`, the recordings in it, and what code added (`made_by_code`, empty for none).
- `SOURCES.md`: title, author, address and licence of each recording.
- `sheet.png`: a picture of every sound. Time runs to the right, pitch upwards from 0 to 16 kHz (white marks on the left at 1, 2, 4 and 8 kHz), the red strip is the loudness.

## Build and check

    ./build.sh [folder for the pictures]     all sounds, sounds.json, SOURCES.md, sheet.png; about a minute
    ./check.sh                               ends with SOUNDS OK and 0, or names what is wrong and ends with 1
    ./cargo.sh test --release                tests of the measuring itself

The tool is in `tool/` (Rust). `cargo.sh` uses cargo when the machine has it, else the docker image `rust:1.94.1-bookworm`. Two builds on a Linux laptop give the same files bit by bit; the computer was not tried. `source/` holds only the stretches that are used. To take other stretches, change `from` and `seconds` in `source/sources.json`, download the recording as `<last part of the page address>__<file name>` and run `sound-tool cut . <folder>`.

## In the game

All loops have the same loudness (-23 LUFS), so that the game sets the levels. `city_night` is therefore not quieter as a file: a first guess is 8 dB below `city_day`; `wind_1` 6 dB below `wind_2`. Short ones all peak at -3 dBFS: a step needs far less than a car door. The `dog` sounds are already dull and have echo for the distance. Vary pitch by a few percent and never play the same variant twice in a row.

## What is there, and what the picture shows

| sound | what it is | does the picture look right? |
|---|---|---|
| `city_day` | two stretches of far traffic, a little air above | yes: even low rumble fading out by 5 kHz, no single tones left |
| `city_night` | darker rumble, two cars far away | yes: the same but darker, with two soft hills at 15 and 36 s |
| `sea` | water against a pier, under it a beach at Makhachkala, on the Caspian itself | yes: broad noise that swells every few seconds, with small splashes |
| `wind_1`, `wind_2` | steady wind with slow gusts; stronger wind that howls a little | yes: broad noise that swells; `wind_2` has a bright band near 700 Hz, the howl |
| `park` | leaves, sparrows, a pigeon at 9, 12 and 28 s | yes: short strokes at 3 to 10 kHz over soft noise, low curved lines for the pigeon |
| `crickets` | many crickets, near and far | yes: thin steady lines near 4 kHz and their double at 8 |
| `crowd` | people outdoors, also laid over themselves backwards so that words are covered | yes: a dense band from 200 Hz to 3 kHz, no voice stands out |
| `cafe` | talk (also covered) and cups and plates | yes: talk below 2 kHz, many short strokes of dishes above |
| `metro` | a station in Budapest with its escalator, a second escalator, people with a long echo | yes: steady hum lines at the bottom, soft noise above |
| `passage` | an underpass, a short echo, hum of lamps | yes: hum lines at 100, 200, 300 Hz, dull room above, a few soft steps |
| `fountain` | a fountain in a courtyard | yes: even broad noise |
| `rain` | rain on a hard surface, heavy rain under it | yes: even broad noise with fine drops |
| `step_stone_1..8` | leather shoe, slow walk | yes: one short broad stroke, the heel, some with the toe after it |
| `step_grass_1..6` | light steps on soft ground | yes: a soft broad brush of a third of a second, no hard hit |
| `step_run_1..8` | a runner, rather dull | yes: one stroke, mostly below 1.5 kHz |
| `gull_1..5` | herring gull; `gull_5` calls twice | yes: a stack of clear falling lines from 1 to 8 kHz |
| `crow_1..4` | crows in a housing estate; `crow_2` calls twice | yes: a rough band near 1.5 kHz with a weaker one above |
| `dog_1..4` | two to four barks, far away | yes: short dull strokes below 1.5 kHz with a tail |
| `cat_1..3` | meows | yes: a few bent parallel lines |
| `shout_1..6` | 1, 3, 5 a man, short yells; 2, 4, 6 a woman, gasps | yes: parallel lines of a voice for half a second; 2 is mostly breath |
| `phone_1..3` | a trill, four beeps, a buzz with a soft tone | yes: straight lines switched on and off |
| `door_car_1..3` | 1 and 2 open and shut, 3 | 1 and 2 yes: a click, a second later a low thud. 3: a click, then a rumble, see below |
| `lock_1..2` | a lock turns | yes: two or three sharp clicks |

## Made by code, not recorded

- all of it: `phone_1..3` (no free recording of a pocket telephone was found)
- a part: the two far cars in `city_night`; the hum of the lamps and the echo in `passage`; the echo on the people in `metro`; the echo and distance of `dog_*`
- only changed: slow gusts in `wind_1` and `wind_2` (louder and softer); `crickets` run 1/8 faster, as on a warm night

Everything else is recordings: cut, filtered, hiss lowered, and in most loops single tones pressed down so that nothing is recognised each time round.

## Not sure about

- Most recordings are from old film tapes: little above 6 to 8 kHz. Beside modern sounds they may seem dull.
- `crowd` and `cafe`: whether really no word can be understood. No number says that. The recordings are mostly in English. A person must listen.
- `shout_*`: whether they sound startled or silly. The men come from a yell and from a cattle drive.
- `step_grass`: the source says "light but quick steps on ground", not grass.
- `crow_*`: the source says crows, in Poznań, where both hooded crows and rooks live. Which it is, is not known.
- `gull_*` is a herring gull from Normandy; in Baku it is the closely related Caspian gull. The pigeon in `park` is not named as a dove.
- `door_car_3`: the source calls it "car door opening twice"; it may not hold a shut.
- `metro` is Budapest, not Baku.
- Many loops use the same stretch backwards on the other side. For water and wind the picture does not show it; the ear might.

## What the check looks at

Length, rate, channels, 16 bit, loudness (BS.1770-4, tested against known tones), true peak, the level step of 10 ms and of 2 s over the seam beside all steps inside, silence, one spot far too loud, a late beginning or an end not faded out, variants that are the same (likeness under any shift, below 0.9), rows in `SOURCES.md`, licences, sizes. One more for the seam: each sample is foretold from the 32 before it, and over the seam this must work as well as inside. That one is needed: a loop with 0.7 s cut off its end passed the level test and is 99 times over the usual miss here.
