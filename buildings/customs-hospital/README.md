# Mərkəzi Gömrük Hospitalı (Central Customs Hospital), Kazım Kazımzadə street 118

Folder `customs-hospital/`, name `CustomsHospital`. A warm grey stone tower whose walls stand forward and back, with long thin slots of windows; before it a low front part that curves inwards, with six round windows and the name in golden letters on a pale band.

- Place: OpenStreetMap way 219973450, turn 84.9: the model's front (-y) looks west, to the street. It takes the place of that box. The outline covers the ring of the map by 0.91 (with the sign of the turn changed 0.04). The map does not draw the curved front part.
- Zero is the forecourt before the stairs; 79.1 in `at` is **estimated** from the land. The street lies about 1 m lower: the walls go down to -4 m.
- `Glazing` is every pane. `Lamp` is the light at night, as in the night photographs: a line in every slot of the front, behind the letters, and four small lights that shine up the curved wall.
- Letters: MƏRKƏZİ GÖMRÜK HOSPİTALI on the band, DÖVLƏT GÖMRÜK KOMİTƏSİ, MƏRKƏZİ HOSPİTAL on the stone beside the stairs.
- `ground.json` holds the forecourt.

      nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/CustomsHospital.glb
      nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/CustomsHospital.glb hit=<dir>/CustomsHospitalHit.glb
      blender -b --factory-startup -P view.py -- <dir>/CustomsHospital.glb <pictures> photo left street door back air sky=<some .hdr>
      python3 ground.py [list]          ground.json and the entry of ../first-outlines.json

`photo` stands where the photographer stood by day.

## Sizes and where they come from

- A day and a night photograph were solved together with one set of sizes: middle error 0.8 pixels (the pictures are only 500 pixels wide). Every upright edge was then found from both.
- The width, 39.2 m, is the one of the map. With it the doors are 2.2 m high, which is right for a door.
- One floor of the tower 4.37 m, high band 9.6 to 11.4 m, end of the wall 36.7 m, top of the roof edge 39.1 m. The list said 26 m: that was the number of floors only.
- Why the front looks west: the photographs need 20 m of free ground before the house and an alley with a long house on the right; only the west side has both.

## What is seen and what is guessed

- Seen: the front up to the fourth row of windows, the left corner with the roof edge, the south side with its columns (steeply from the side), the stairs, the stone with the name.
- Guessed: the top row of small windows, the north side and the back, the roof, the height of the part that stands out at the back (its outline is on the map).

## Still wrong

- The letters on the real house are wider and lean a little; here they are the letters of the shared kit.
- The round windows sit deep in the real wall; here they have a pale ring and little depth.
- The ramp, the iron gate and the lamp post on the south side are not built.
