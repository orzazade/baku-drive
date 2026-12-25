# Central Baku buildings

The geometry, glass reflections, stone courses, wear and tile patterns are original. The models use no photo pixels. The scripts reuse the Baku Drive mesh primitives in [promenade.py](../astra/promenade.py).

[OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0, supplied the outlines in the 23 December 2026 extract. [sites.py](sites.py) lists the ways and relations. The origin is the centre of the rotated footprint at ground level. The front faces local −Y in Blender and +Z in glTF. Heights, relief, statue poses, rooflines and the backs of buildings are estimates. City Hall has a 1.4 m chamfer at the rear service lane.

## Photographic references

The Commons links below show the façades. Sefer azeri, Ludvig14, Petar Milošević and Ismail Valiyev released their photographs under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Urek Meniashvili used [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Mapillary street photographs are CC BY-SA 4.0. Reference sheets and their individual credits stay in the local target folder.

- [Ismailiyya](https://commons.wikimedia.org/wiki/File:Ismailiyye_palace_main_fa%C3%A7ade%2C_Baku%2C_2015.jpg) by Sefer azeri
- [CityHall](https://commons.wikimedia.org/wiki/File:Mayoralty_of_Baku_main_fa%C3%A7ade%2C_2015.jpg) by Sefer azeri
- [Philharmonic](https://commons.wikimedia.org/wiki/File:Azerbaijan_State_Philharmonic_Hall_2016.jpg) by Sefer azeri
- [NizamiMuseum](https://commons.wikimedia.org/wiki/File:Nizami_Museum_of_Azerbaijan_Literature%2C_Baku%2C_2015.jpg) by Sefer azeri
- [OperaTheatre](https://commons.wikimedia.org/wiki/File:Azerbaijan_State_Academic_Opera_and_Ballet_Theatre_main_fa%C3%A7ade%2C_2015.jpg) by Sefer azeri
- [DramaTheatre](https://commons.wikimedia.org/wiki/File:Azerbaijan_State_Academic_Drama_Theatre_1.JPG) by Urek Meniashvili
- [ShirvanshahPalace](https://commons.wikimedia.org/wiki/File:Palace_of_Shirvanshahs_common.JPG) by Urek Meniashvili
- [MuhammadMosque](https://commons.wikimedia.org/wiki/File:M%C9%99h%C9%99mm%C9%99d_m%C9%99scidi.JPG) by Urek Meniashvili
- [JumaMosque](https://commons.wikimedia.org/wiki/File:Baku_JumaMosque_004_7609.jpg) by Ludvig14
- [SabunchuStation](https://commons.wikimedia.org/wiki/File:Baku_Railway_station_%28%D0%91%D0%B0%D0%BA%D1%83-%D0%9F%D0%B0%D1%81%D1%81%D0%B0%D0%B6%D0%B8%D1%80%D1%81%D0%BA%D0%B0%D1%8F%2C_2026_%D0%B3%29.jpg) by Petar Milošević
- [TazaPirMosque](https://commons.wikimedia.org/wiki/File:T%C9%99z%C9%99pir_m%C9%99scidi_cut.jpg) by Ismail Valiyev
- [Station hall](https://www.mapillary.com/app/?pKey=202077874859720) by geomapper69, Mapillary
- [Sabunchu turrets](https://www.mapillary.com/app/?pKey=3034632970104915) by geomapper69, Mapillary
- GuliyevHouse (Aghabala Guliyev's house, Mukhtarov 24): [corner](https://commons.wikimedia.org/wiki/File:Building_on_24_Murtuza_Mukhtarov_Street.jpg), [Mukhtarov side](https://commons.wikimedia.org/wiki/File:Building_on_24_Murtuza_Mukhtarov_Street_2.jpg), and "Ağabala Quliyevin evi (2024)" 1 to 8 by Rəcəb Yaxşı, Wikimedia Commons

## Placement notes

- The [opera house pin](https://mapcarta.com/N4432864367) falls on unnamed way 179120734. The literature museum occupies relation 2072749. Its roof leaves the mapped inner court open.
- The [Muhammad Mosque pin](https://mapcarta.com/N5004580825) falls in a gap in the dated building layer. The 12 m by 7.4 m wall and its angle are estimates from the gate photo and nearby lanes. A 12 m clearance removes the supplemental building at 40.365312, 49.834592. The other eleven placements use explicit building IDs and no clearance radius.
- The photo of the twin domes shows the Sabunchu building, now the Railway Museum, on way 195589273. The [Tiflis terminus](https://azerbaijan.travel/polish-walking-route/baku-railway-station-building) and modern hall share one mapped envelope, relation 3983639. The division between façades is estimated. The ten-storey block follows part 249192721.
- The street photographs were selected with the streetphotos executable used by tools/photos.zsh, with the output redirected to target/photo. No Mapillary view of Taza Pir was available within 170 m. Its reference is the Commons photo above.
- The map has no outline for the GuliyevHouse. The 22 m by 13 m outline in `sites.py` is an estimate: the photos are pinned at 40.371789, 49.830869, the ground there is empty on the map, and the walls keep 3 m from the middle of Mukhtarov, Tolstoy and Hazi Aslanov streets, as the houses next to them do. The two back walls are guessed.
