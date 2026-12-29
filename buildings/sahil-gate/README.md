# House over the metro station Sahil, with its two gates

Folder `sahil-gate/`, name `SahilHouse`: the corner house of Bulbul avenue and Uzeyir Hajibeyli street. Shops with fluted pilasters and arches below, flats of beige limestone with bays and iron balconies above, a dark roof floor. Two porches of cream marble lead from the pavement to the shut glass doors of the metro: way in on the avenue, way out on Hajibeyli street.

- **Zero** is the middle of the way in, on the pavement, in the plane of the wall. x runs along the avenue to the north, y to the back. Lat 40.3717614, lon 49.84465, turn -113.293 (counted as in `../first-outlines.json`).

| | way in | way out |
|---|---|---|
| middle of the opening, in the wall | 40.3717614, 49.8446500 (x 0, y 0) | 40.3719809, 49.8440810 (x 41.5, y 34.75) |
| a spot 3 m before it, for the player | 40.3717721, 49.8446825 | 40.3720058, 49.8440670 |
| the shut doors, 6.5 m inside | 40.3717383, 49.8445797 | 40.3719272, 49.8441112 |
| one walks in towards | 246.7 degrees | 156.7 degrees |

- The points 40.371772, 49.844453 and 40.371861, 49.844190 are the doors of the round hall in the **yard**, 15 m behind the street wall. The street gates are the two entrances of OpenStreetMap: node 5158432039 lies within 0.2 m of the way out, node 11760387618 within 4 m of the way in.
- The opening is 4.4 m wide and 3.7 m high. The hit shape is open too, so a player can walk 6.5 m in, up to the doors.
- **Replaces only a part of relation 3793136**: the house beside the avenue and the piece on Hajibeyli street up to 47.4 m from the avenue. The older, lower houses further west in the same outline stay. The low quarter circle in the yard (way 1415213873) is the hall of the metro and stays as well.
- The height in `at` (-17.5) is **estimated** and the weak spot here: the land of open-meteo.com says -19 before the way in and -14 before the way out, in steps of 90 m. The model has both gates on one level. The game's land decides; if it climbs between the gates, the land has to be made level round the house, or one gate sinks in. The foot goes down to -3.2 m.
- Before the front: pavement 4.3 m (estimated). Over it stand out: the round signs with the M 1.2 m, from 3.2 m up; the balcony on the cut corner 1.3 m, from 4.1 m up; the round glass fronts of the stairs 1 m, from 4.3 m up; bays and balconies up to 1.5 m, from 8.8 m up.
- Materials for the night: `Lamp` are the names, the round signs and the lamps in the porches, `Hall` is the picture of the hall behind the metro doors, `HeroPane` are shops and rooms. In the shade the porches are dark: a warm light at 3.9 m, 3 m inside, helps.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/SahilHouse.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SahilHouse.glb hit=<dir>/SahilHouseHit.glb
      blender -b --factory-startup -P view.py -- <dir>/SahilHouse.glb <pictures> driver gate porch corner out above south yard sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

459,000 triangles, 10 materials, 33 MB; about 15 s to build. `check.py` also walks into both gates, looks for the hall, the name (also whether it is mirrored) and the round sign, and counts windows and balconies on every floor; `spoil=` breaks one of them and the check has to fail.

## How high, and how that is known

**41 m to the main cornice, 47 m to the edge of the flat roof, 49 m with the lift houses; all give or take 3 m.** Three photographs were fitted together (two of 2020 with a telephone, one of about 2013), with the lengths of the map as measure.

- The photographs alone do not fix the scale. It was set so that the neighbour to the south gets the length it has on the map (49.3 m, map 49.4); then the capitals of the shop pilasters are at 8.6 m and one floor is about 3.55 m. This house then comes out 60.6 m long (map 61), which was not used for the fit.
- The number of floors is counted. Nine floors of 3.55 m over the ledge of the shops (9.35 m) give 41.3 m for the main cornice. Read straight from the photograph of 2013, taken from far away, it comes out higher, up to 44 m.
- Reports of 2014 speak of a block of flats of many floors with a trade centre on the first three.
- Shops 9.35 m over two floors; over them nine floors of 3.55 m in the south half (counted) and seven of 4.56 m in the north half (the lower ones measured, their number guessed); then the roof floor with arched windows.

## Seen on photographs

- The porch: May 2019. Cream marble, brown granite, two posters, letters BAKI METROPOLİTENİ / "SAHİL" STANSİYASI over four glass doors with four panes above them.
- The front to the avenue up to about the sixth floor: November 2020. The upper floors and the south gable: about 2013.
- The street side with the way out: one photograph of 2014, from the side.

## Older look, on purpose

- **SAHİL over the opening**: red letters on a white band are on a picture from the time the house was built. In 2020 there are only grey panes over the opening and no name to the street. The name stands here so that a player sees that this is a metro.
- **The round sign with the M** on a bracket: on the photograph of about 2013, and lit on one of 2008. On those of 2019 and 2020 the place where it hung is not in the picture or hidden.

## Guesses

- Which bays Hajibeyli street has over the shops, and their order; the pilasters there. The way out stands on the point of the map; the photograph of 2014 agrees to about 3 m.
- The yard sides, the west end, the roof with its lift houses.
- The line where this house ends in the west (y 47.4): the outline changes its depth there.
- That the way out has the same porch as the way in.
- Names of the shops, posters: invented. The goods in the windows are the same shelves everywhere, whatever the name says.
