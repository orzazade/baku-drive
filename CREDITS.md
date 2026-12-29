# Credits

## Map

| What | From | Licence |
|---|---|---|
| Streets, houses, trees, crossings, names | © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) | ODbL |
| Outlines of houses that OpenStreetMap lacks | © OpenStreetMap contributors, Overture Maps Foundation ([overturemaps.org](https://overturemaps.org)), Microsoft Global ML Building Footprints | ODbL |
| Heights of houses, seen from space; changed by us with heights measured in photographs | 3D-GloBFP, Che et al. 2024, [doi.org/10.5281/zenodo.11391077](https://doi.org/10.5281/zenodo.11391077) | CC BY 4.0 |
| Height of the ground | NASA Shuttle Radar Topography Mission (2013), SRTM GL1, distributed by OpenTopography, [doi.org/10.5069/G9445JDF](https://doi.org/10.5069/G9445JDF) | public domain |
| Places and heights of the trees | High Resolution Canopy Height Maps v2, Meta and World Resources Institute ([registry](https://registry.opendata.aws/dataforgood-fb-forestsv2/)); changed: single trees read out of them, shifted to fit the streets | CC BY 4.0 |
| How green the ground is, which trees keep their leaves | Contains modified Copernicus Sentinel data 2026 | [Copernicus terms](https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice), free with this line |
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
| Crashes, breaking glass and wood, tyres, horns, passing cars | Independent.nu, rubberduck and domasx2 on [OpenGameArt](https://opengameart.org), Joseph Sardin on [BigSoundBank](https://bigsoundbank.com) | CC0 |
| The city: streets, sea, wind, parks, cafes, fountains, steps, doors, cats and dogs | USC Cinema / Sunset Editorial collection on [archive.org](https://archive.org) and others, each file named in `buildings/sounds/SOURCES.md` | CC0; some birds, the Caspian Sea and the underpass from the [radio aporee](https://aporee.org/maps/) sound map: public domain |
| The engine of your car, only in the finished game | [Sonniss GDC 2024 Game Audio Bundle](https://sonniss.com/gameaudiogdc/) | for use in games, not to be passed on as sound files |
| Music of the films | "Uprising" and "Ride The Wind" by [Scott Buckley](https://www.scottbuckley.com.au), shortened | CC BY 4.0 |
| Letters on signs | Fira Sans, Mozilla and others | SIL Open Font License |

The `SOURCES.md` files in `art` and `buildings` list the photographs each model was compared with.

## Driving

How the car drives comes from [ArcadeCarPhysics](https://github.com/SergeyMakeev/ArcadeCarPhysics) by Sergey Makeev, with changes of ours, under the MIT licence:

> Copyright (c) 2018 Sergey Makeev
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software
> without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
> persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR
> PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
> OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

How the motorcycle rides comes from [Project Ride](https://github.com/yousif-mohamed1/Project-Ride), with changes of ours, under the MIT licence:

> Copyright (c) 2026 sushi
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## Engine

Baku Drive uses Unreal® Engine. Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere. Unreal® Engine, Copyright 1998 – 2026, Epic Games, Inc. All rights reserved.

The example car, its wheels and its controls come from Unreal's vehicle template. The template's pictures and models are not in this project, only inside the finished game; `setup.zsh` copies them from your own Unreal. The finished game also holds people from Epic's City Sample Crowds, the way the player walks from the Game Animation Sample, and the numbers of seven cars from City Sample Vehicles. Those packs are free for use with Unreal, and nothing of them is in this project. The files in `unreal/Source` that begin with "Copyright Epic Games" started as template code. Epic lets anyone pass on its templates, changed or not, but they stay under the [Unreal Engine licence](https://www.unrealengine.com/eula/unreal), so the MIT licence covers only our changes in them.

The finished game has [terms of its own](GAME-LICENSE.md).
