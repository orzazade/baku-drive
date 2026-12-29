# The film camera

Makes films of the game in any size, with even time and soft motion, without a window on the screen. Two films are made with it: `trailer.py` (25 Dec 2026, all by day) and `night.py` (sunset, night, morning, wide as a cinema screen). `FILM=night` or `FILM=trailer` says which one, for `shots.py` and `cut.py`.

```
zsh -f tools/film/app.zsh                      # builds the program and a copy of the game for filming, target/film/BakuDrive.app
FILM=night python3 tools/film/shots.py         # writes every shot of night.py to target/film/shots/<name>.json
PROFILE=standard zsh -f tools/film/take.zsh <folder> target/film/shots/<name>.json ...
FILM=night python3 tools/film/cut.py <folder of the takes> <song.wav> <out folder> [height]
```

A take is a ProRes film and the car's own sound as `.wav`. `SIZE=3840x2160` is the picture; bigger works too, for a shot that is cropped later. ProRes `standard` needs about 75 MB for a second of 4K, `PROFILE=hevc` 25 with no difference to be seen in the finished film.

| File | What it does |
|---|---|
| `trailer.py`, `night.py` | a film: every shot (where the camera goes, where the car or the man goes, the hour), and at the end the cut list in bars of the music, the titles, music and hits |
| `seven.py` | the film "Seven" (`SEVEN.md`), in work |
| `shots.py` | the words a film is written in (`shot`, `ride`, `pass_by`, `along`) and the settings for fine pictures |
| `roads.py` | walks along a real street of the map, so a car keeps its lane |
| `take.zsh` | films shots |
| `cut.py` | cuts the takes together, the colours, the titles |
| `sound.py` | the mix: music, sea and wind, hits, the car |
| `cut.json` | written by `cut.py` for `sound.py` |

The camera itself is `unreal/Source/BakuDrive/BakuFilm.cpp`. It starts only with `-BakuFilm=`.

The blue Voge with its rider is one of the cast: `wears: "Voge"` with a `way` and `goes` like a car, `parked` without the rider. It leans by itself in bends. `follows=0` in a shot makes the camera go with the first one of the cast instead of the red car (`mode` `car` or `watch`), so a shot needs no red car: put it out of sight with `-BakuStart=`.

## Below the street

`metro.py` has a shot of each kind to copy from. In the JSON of a shot (`story=` in Python):

| Word | What it does |
|---|---|
| `metro: {from, to, at, does}` | the train from station `from` towards `to` does something at second `at`: `stops` (it stands), `opens`, `shuts` or `leaves`. The same in every take, also in slow motion |
| `wagon` | which one `follows='train'` means, 0 in front, 4 at the end |
| `crowd` | another number, other passengers |
| `room` | nobody stands closer to the camera than so many metres |
| `dark: [[second, 0..1], ...]` | how strong all lamps burn: train, tunnel, halls, signs |
| `under: false` | the camera stays in the city: for the station in the open |

- `follows='train'` with mode `car`: places are metres ahead, right and up from the middle of the wagon, on its floor. A wagon is 20 m long and 2.6 m wide. `follows='station'`: metres along the platform from its beginning, to the right, up from its floor. Mode `watch` stands in the city and looks at a place counted like that; `fly` takes the numbers of the map.
- `folk` works below too. With `on: "train"` or `on: "station"` their `at` and `sees` count like the camera's, and in a train they ride along.
- `folk` in the city may have `walks` (metres a second): the person walks straight from `at` over `sees` and on. At second 0 he is at `at`; above 1.9 he hurries. In the metro it does nothing.
- The red car stays up in the street. Nobody has to stand where the camera is.
- The log of a take (`BakuFilm: red of 28 May to ...`) says when this train stops, opens, shuts and leaves in the time of the shot, and where the platform lies.
- A shot below needs `warm=20`: the hall and the tunnel come first. The film waits up to a minute more for them and then says so.

## What we learned

- **Even time.** A packed game ignores Unreal's fixed time step. `t.OverrideFPS` works. The camera stops the film when two steps differ.
- **Soft motion.** Unreal's own blur smears the car as much as the houses. Here every picture is the mean of many small steps, added up in linear light: 32 steps for a car shot (16 of them with the shutter open), 12 for a slow flight.
- **Speed in bends.** Over 5 m/s² the car leaves its lane and hits a house. `shots.py` warns.
- **Loudness.** One gain for the whole film, to -14 LUFS, and a limiter. ffmpeg's `loudnorm` in one pass makes quiet parts loud and kills the drop.
- **Colour.** ffmpeg's `eq` turns 16 bit RGB purple. Use `curves`.

- **A car on the ground.** Under a low sun a car in its own shadow seems to float. It needs a dark patch under the belly and round each tyre (`BakuTyres.cpp`, now in the game too), and no pale smoke under it: `clear=True`.
- **Flat things throw shadows.** Painted lines lie 3 cm above the road. Up close and under a low sun each one gets a black edge, so they throw none.
- **Flags and cloth.** With the sun from the side every small fold throws a dark spot. With the sun behind the eye it looks like cloth.
- **Try it small first.** Any change of a start point or a line gets a small take of 35 s before the 4K one of 3 minutes. Two shots went wrong because we did not.
- **Fresh eyes at the end.** Somebody who has never seen the film finds what the maker no longer sees.

## The project's page on GitHub

The page is `share/README.md` with `share/pictures`. `tools/publish.zsh page "what changed"` sends both (`DRY=1` only shows what would go).

- `page.py` makes the map, the photos, the three small loops and the moving picture at the top. `stills.py` writes the shots for four of the photos.
- **A player with sound inside the page.** GitHub throws `<video>` away and does not play an mp4 that lies in the repo. Only a bare `https://github.com/user-attachments/assets/...` address on a line of its own becomes a player. The file has to go up through the website: open the editor of a new issue, drop the file, copy the address, post nothing. Up to 10 MB.
- `small.zsh` makes that small copy: 1280 wide, no grain (grain eats the bits), and no fade from black, because the player shows the first picture before anybody presses play.
- A stranger gets 404 on the bare address and still sees the film: the page signs the address anew for each visitor. So test the page, not the address.
- The full HD film lies on the release page as `baku-drive-trailer.mp4`.

## Music

"Ride The Wind" by Scott Buckley, CC BY 4.0, www.scottbuckley.com.au. It has 130 beats a minute, so a bar is 1.846 s, and its first bar starts at 1.32 s. The song is not in this repo. Whoever shows the trailer has to name it next to the film: `'Ride The Wind' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au`
