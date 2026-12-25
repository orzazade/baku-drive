# Baku Drive

Drive a car through the real streets of Baku. Made with Unreal Engine 5.8, free and open source.

![The funicular below the Flame Towers](pictures/funicular.jpg)

The map covers Baku from Bayil to Dernegul and from the bus station to the Olympic Stadium, about 15 by 12 km, and the road to the airport. Streets and houses stand where they stand in the city. Thousands of house walls were copied from street photographs, window by window, and more than a hundred well-known buildings were modelled one by one.

| | |
|---|---|
| ![A street with shops](pictures/street.jpg) | ![The Music Academy](pictures/music-academy.jpg) |

You can drive, drift, crash, knock over lamps and trees, and follow the streets on the small map. There are no people and no night yet, and nothing to win.

**Azərbaycanca:** Bakının həqiqi küçələrində maşın sürmək üçün pulsuz oyun. Kodu, xəritəsi və modelləri hamıya açıqdır. Mac kompüterində (Apple çipi ilə) Terminal proqramını açın və [aşağıdakı sətri](#play) yazın. Tanıdığınız küçədə səhv görsəniz, [bizə yazın](https://github.com/orzazade/baku-drive/issues/new?template=street.yml).

## Play

You need a Mac with an Apple chip, macOS 14 or newer and 12 GB of free disk. The game uses about 20 GB of memory. So far it has only been tested on one Mac, an M4 Pro with 48 GB.

Open Terminal, paste this line and press Return:

```sh
curl -fsSL https://raw.githubusercontent.com/orzazade/baku-drive/main/play.sh | sh
```

It downloads about 8 GB, checks the files, puts the game in `~/Applications/BakuDrive` and starts it.

| Key | |
|---|---|
| W, S or arrows | gas and brake |
| A, D | steer: a tap is a small turn, a held key a sharp one |
| Space | handbrake; with A or D the car drifts |
| Mouse | look round, the wheel brings the camera nearer |
| Tab | other camera |
| C | look back |
| R | back to the road |
| F11 | whole screen or window |
| Cmd+Q | end |

## Change it

You need [Unreal Engine 5.8](https://www.unrealengine.com/download) (free), Xcode and 20 GB of free disk.

```sh
git clone https://github.com/orzazade/baku-drive.git
cd baku-drive
zsh setup.zsh
```

The script downloads the finished city and the models, copies the example car from your own Unreal and builds the game code. Then open `unreal/BakuDrive.uproject`.

The city is big. In Unreal's editor a third of it already took 35 GB of memory, so on most Macs you will want to look at it in the finished game instead: `zsh -f tools/app.zsh` makes that (about 15 minutes, 26 GB of free disk), and after a change to the C++ code only, `zsh -f tools/app.zsh code` puts the new program into it in two minutes.

What each folder holds:

| Folder | |
|---|---|
| `mapdata` | the map: houses, streets, heights, and what was read from photographs |
| `mapdata/fronts` | house walls as text: colour, stone, windows, doors, balconies, signs. Useful without this game too |
| `mapdata/roads` | kerbs, lines and arrows of real streets |
| `tools/citygen` | turns the map into a city (Rust) |
| `buildings` | the well-known buildings, each built by its own Python script in Blender |
| `art` | windows, balconies, shops, trees, cars and lamps |
| `unreal` | the game: driving, traffic, crashes, sound (C++) |

To build the whole city from the map you also need [Rust](https://rustup.rs) and [Blender](https://www.blender.org), about 25 GB of free memory and close to an hour: `zsh -f tools/surfaces.zsh` (fetches the ground pictures from Poly Haven), then `zsh -f tools/heroes.zsh`, then `zsh -f tools/unreal-city.zsh`, then `zsh -f tools/app.zsh` for the finished game.

## Help

If you know Baku, you can help without writing code. Drive down a street you know and open an issue: the name of the street, what is wrong, and a photo you took yourself if you have one. Mistakes in the map itself are best corrected in [OpenStreetMap](https://www.openstreetmap.org), where they help everybody.

Please don't send anything taken from Google Maps, Street View or Yandex. Their terms don't allow it.

## Licence

The code is under the [MIT licence](LICENSE), our models, textures and mixed sounds under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and the map data under [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). [CREDITS.md](CREDITS.md) names everyone whose work is in here, and says which files belong to Epic Games. The finished game has [its own short terms](GAME-LICENSE.md). This is an independent project.

Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere.
