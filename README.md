<a href="#the-film"><img src="pictures/top.webp" width="100%" alt="Baku Drive: a red sports car in the streets of Baku, the Crescent, the Heydar Aliyev Center, the Maiden Tower"></a>

<h1 align="center">Baku Drive</h1>

<p align="center">
Drive a car through the real streets of Baku.<br>
Free and open source, made with Unreal Engine 5.8.
</p>

<p align="center">
<a href="#play"><img alt="Play on a Mac with an Apple chip" src="https://img.shields.io/badge/Play-Mac%20with%20Apple%20chip-d6431e?style=for-the-badge"></a>
<a href="LICENSE"><img alt="Code: MIT" src="https://img.shields.io/badge/Code-MIT-2d6c7c?style=for-the-badge"></a>
<a href="CREDITS.md"><img alt="Models: CC BY 4.0" src="https://img.shields.io/badge/Models-CC%20BY%204.0-2d6c7c?style=for-the-badge"></a>
<a href="CREDITS.md"><img alt="Map: ODbL" src="https://img.shields.io/badge/Map-ODbL-2d6c7c?style=for-the-badge"></a>
</p>

<p align="center">
<a href="#the-film">Film</a> &nbsp;•&nbsp; <a href="#the-city">City</a> &nbsp;•&nbsp; <a href="#on-the-road">On the road</a> &nbsp;•&nbsp; <a href="#play">Play</a> &nbsp;•&nbsp; <a href="#change-it">Change it</a> &nbsp;•&nbsp; <a href="#help">Help</a> &nbsp;•&nbsp; <a href="#azərbaycanca">Azərbaycanca</a>
</p>

## The film

https://github.com/user-attachments/assets/1cbf54db-a8a4-4c38-8546-153213f6af3b

The player starts without sound, so turn it on. For a big screen there is a [full HD copy](https://github.com/orzazade/baku-drive/releases/download/v1/baku-drive-trailer.mp4) (74 MB).

<sub>In-engine footage, filmed with finer settings than the game uses while you play. Music: "Ride The Wind" by [Scott Buckley](https://www.scottbuckley.com.au), shortened, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).</sub>

## The city

The map covers Baku from Bayil to Dernegul and from the bus station to the Olympic Stadium, about 15 by 12 km, and the road to the airport. Thousands of house walls were copied from street photographs, window by window, and more than a hundred well-known buildings were modelled one by one.

<table>
<tr>
<td width="50%" align="center"><img src="pictures/funicular.jpg" alt="The funicular climbs to the Flame Towers"><br>Flame Towers and the funicular</td>
<td width="50%" align="center"><img src="pictures/heydar-aliyev-center.jpg" alt="The white waves of the Heydar Aliyev Center from the air"><br>Heydar Aliyev Center</td>
</tr>
<tr>
<td width="50%" align="center"><img src="pictures/old-city.jpg" alt="Roofs, balconies and minarets of the Old City"><br>Old City</td>
<td width="50%" align="center"><img src="pictures/crescent.jpg" alt="The Crescent hotel with the sun in its arch"><br>The Crescent</td>
</tr>
<tr>
<td width="50%" align="center"><img src="pictures/government-house.jpg" alt="Government House in the evening sun"><br>Government House</td>
<td width="50%" align="center"><img src="pictures/deniz-mall.jpg" alt="Deniz Mall on the boulevard, shaped like a flower"><br>Deniz Mall</td>
</tr>
<tr>
<td width="50%" align="center"><img src="pictures/heydar-mosque.jpg" alt="Heydar Mosque with its four minarets"><br>Heydar Mosque</td>
<td width="50%" align="center"><img src="pictures/maiden-tower.jpg" alt="The Maiden Tower above the roofs of the Old City"><br>Maiden Tower</td>
</tr>
</table>

This is all of it. Every line is a road:

![Map of the city in the game, from Bayil to the airport](pictures/map.png)

## On the road

<table>
<tr>
<td width="33%" align="center"><img src="pictures/drift.webp" alt="The car slides off the square through a hedge"><br>Slide</td>
<td width="33%" align="center"><img src="pictures/smash.webp" alt="Street lamps fly as the car hits them"><br>Knock things over</td>
<td width="33%" align="center"><img src="pictures/hill.webp" alt="The car drives between parked cars on a narrow hill road"><br>Squeeze through</td>
</tr>
</table>

Lamps, hedges, benches and young trees break. Other cars drive around you, and the small map shows the streets. There are no people and no night yet, and nothing to win.

## Play

You need a Mac with an Apple chip, macOS 14 or newer and 12 GB of free disk. The game uses about 20 GB of memory. So far it has only been tested on one Mac, an M4 Pro with 48 GB.

Open Terminal, paste this line and press Return:

```sh
curl -fsSL https://raw.githubusercontent.com/orzazade/baku-drive/main/play.sh | sh
```

It downloads about 8 GB, checks the files, puts the game in `~/Applications/BakuDrive` and starts it.

| Key | |
|---|---|
| <kbd>W</kbd> <kbd>S</kbd> or arrows | gas and brake |
| <kbd>A</kbd> <kbd>D</kbd> | steer: a tap is a small turn, a held key a sharp one |
| <kbd>Space</kbd> | handbrake; with <kbd>A</kbd> or <kbd>D</kbd> the car drifts |
| Mouse | look round, the wheel brings the camera nearer |
| <kbd>Tab</kbd> | other camera |
| <kbd>C</kbd> | look back |
| <kbd>R</kbd> | back to the road |
| <kbd>F11</kbd> | whole screen or window |
| <kbd>Cmd</kbd> <kbd>Q</kbd> | end |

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

## Azərbaycanca

Bakının həqiqi küçələrində maşın sürmək üçün pulsuz oyun. Kodu, xəritəsi və modelləri hamıya açıqdır. Mac kompüterində (Apple çipi ilə) Terminal proqramını açın və [yuxarıdakı sətri](#play) yazın. Tanıdığınız küçədə səhv görsəniz, [bizə yazın](https://github.com/orzazade/baku-drive/issues/new?template=street.yml).

## Licence

The code is under the [MIT licence](LICENSE), our models, textures and mixed sounds under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and the map data under [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). [CREDITS.md](CREDITS.md) names everyone whose work is in here, and says which files belong to Epic Games. The finished game has [its own short terms](GAME-LICENSE.md). This is an independent project.

Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere.
