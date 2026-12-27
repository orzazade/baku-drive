<a href="https://github.com/orzazade/baku-drive"><img src="https://raw.githubusercontent.com/orzazade/baku-drive/main/pictures/top.webp" width="100%" alt="The city of Baku Drive"></a>

# Baku Drive: the workshop for the models

**The game, its film and the download are here: [github.com/orzazade/baku-drive](https://github.com/orzazade/baku-drive).** This is the place where its buildings, bridges, cars, trees and street things are made.

## Why everything here is Python

There are no finished 3D files in this repo. Every model is a recipe: a small program that tells Blender where each wall, window and stone goes. Blender understands only Python, so the recipes are in Python. The game itself has none: it is C++, and the program that draws the map is Rust.

A recipe has two advantages over a finished file. A wrong window is one changed line, and the model is built again in a minute. And a helper can read how a house was measured, with the photos it was measured from in `SOURCES.md`.

<table>
<tr>
<td><img src="https://raw.githubusercontent.com/orzazade/baku-drive/main/pictures/heydar-aliyev-center.jpg" alt="Heydar Aliyev Center"></td>
<td><img src="https://raw.githubusercontent.com/orzazade/baku-drive/main/pictures/crescent.jpg" alt="The Crescent"></td>
</tr>
<tr>
<td><img src="https://raw.githubusercontent.com/orzazade/baku-drive/main/pictures/government-house.jpg" alt="Government House"></td>
<td><img src="https://raw.githubusercontent.com/orzazade/baku-drive/main/pictures/heydar-mosque.jpg" alt="Heydar Mosque"></td>
</tr>
</table>

## Build one

You need [Blender](https://www.blender.org) 5.3. Pick a folder and run its `build.py`:

    blender -b --factory-startup --python-exit-code 1 -P maiden-tower/build.py -- out=/tmp

You get a `.glb` file that any 3D program opens. Most folders have a `check.py`, which says whether it is good enough for the game: size, number of triangles, no holes, no flickering faces. `views.py` or `view.py` draws pictures of it.

## What is where

| Folder | What it makes |
|---|---|
| one folder for each building | the famous buildings, named after them |
| `cars`, `trees` | 25 kinds of cars, two of them police, the street trees |
| `voge-525dsx` | the motorcycle, a blue Voge 525DSX, with parts that move |
| `bridges`, `tunnels`, `road-walls`, `street-life`, `promenade` | pieces the map program lays along the roads: railings, pillars, tunnel fronts, walls, traffic lights, kiosks, the walk along the sea |
| `kit` | what all recipes share: writing files, checks, pictures |

Every folder has a `README.md` with the measures and a `SOURCES.md` with the photos.
