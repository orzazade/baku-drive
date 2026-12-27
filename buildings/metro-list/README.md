# metro-list

What is known about the 27 stations of the Baku metro, for those who build the insides. No models here.

- `stations.json`: names, lines, places, depth, hall, platform, entrances and the whole way in (`ways_in`), from the street to the platform.
- `underpasses.json`: ways under big roads that lead to no metro, as the same kind of net.
- `STATIONS.md`: what the photos show, station by station, with the page of every photo. At the end: what can be built and in which order.
- `check.py`: `python3 metro-list/check.py` must end with 0.

Do not edit the three lists by hand. `make.py` writes them from `facts.py` (numbers and texts), `photos.py` (photo pages), `looks.py` (descriptions, order) and what was fetched into `/tmp/baku-ref/metro-list`. That folder is not in the repo: without it `make.py` cannot run, `check.py` can.

## How sure is a number

`source`: a text or the map says so; `source` names it, the list of sources is at the top of `stations.json`. `photo`: read from a photo. `guess`: nobody says so; `how` tells how it was guessed. In the nets most depths and all lengths of escalators under a guessed depth are guesses.

## Where it comes from

Map: OpenStreetMap contributors, ODbL. Texts and photos: the metro's own site (today's pages and the old ones in the web archive), Wikipedia, Wikimedia Commons, president.az, soe.org.uk. The photos were only looked at and are not in the repo.

## For builders

- Works of art are drawn new, never copied. No portraits or statues of politicians, no faces and no names of real people.
- Materials are read from photos unless a source is named.
- Closed for works when the list was made (metro's site, 2026): the line Nizami to 28 May since 15 August, exit 3 of Nəriman Nərimanov since 20 July.
