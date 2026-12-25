# Credits

## Map

| What | From | Licence |
|---|---|---|
| Streets, houses, trees, crossings, names | © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) | ODbL |
| Outlines of houses that OpenStreetMap lacks | © OpenStreetMap contributors, Overture Maps Foundation ([overturemaps.org](https://overturemaps.org)), Microsoft Global ML Building Footprints | ODbL |
| Heights of houses, seen from space; changed by us with heights measured in photographs | 3D-GloBFP, Che et al. 2024, [doi.org/10.5281/zenodo.11391077](https://doi.org/10.5281/zenodo.11391077) | CC BY 4.0 |
| Height of the ground | NASA Shuttle Radar Topography Mission (2013), SRTM GL1, distributed by OpenTopography, [doi.org/10.5069/G9445JDF](https://doi.org/10.5069/G9445JDF) | public domain |
| Lamps, signs and poles found by Mapillary (`mapdata/source/mapillary-*.gz`) | [Mapillary](https://www.mapillary.com) | CC BY-SA 4.0 |
| What we read from street photographs: colours, windows, doors, signs, lines on the road | Photographs on Mapillary, CC BY-SA 4.0. The photographers are named beside each reading in `mapdata/fronts/sheets.jsonl` and `mapdata/roads/sheets.jsonl` | ODbL |
| Places of the houses of one new quarter (`art/westtown`) | Traced from Esri World Imagery (Esri, Vantor), which Esri allows for making vector data | ODbL |
| Some house walls | Photographs on Wikimedia Commons, listed in `mapdata/fronts/commons.jsonl` | ODbL |

No photograph is part of the game. They were looked at to write down what stands there.

The map data in `mapdata` and the city made from it are under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). If you change the data and publish the result, share it under the same licence and name the sources above.

## Pictures and sounds

| What | From | Licence |
|---|---|---|
| Asphalt, stone and earth | [Poly Haven](https://polyhaven.com) | CC0 |
| Crashes, breaking glass and wood, engines, tyres | Independent.nu, rubberduck and domasx2 on [OpenGameArt](https://opengameart.org), Joseph Sardin on [BigSoundBank](https://bigsoundbank.com) | CC0 |
| Letters on signs | Fira Sans, Mozilla and others | SIL Open Font License |

The `SOURCES.md` files in `art` and `buildings` list the photographs each model was compared with.

## Engine

Baku Drive uses Unreal® Engine. Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere. Unreal® Engine, Copyright 1998 – 2026, Epic Games, Inc. All rights reserved.

The example car, its wheels and its controls come from Unreal's vehicle template. The template's pictures and models are not in this project, only inside the finished game; `setup.zsh` copies them from your own Unreal. The files in `unreal/Source` that begin with "Copyright Epic Games" started as template code. Epic lets anyone pass on its templates, changed or not, but they stay under the [Unreal Engine licence](https://www.unrealengine.com/eula/unreal), so the MIT licence covers only our changes in them.

The finished game has [terms of its own](GAME-LICENSE.md).
