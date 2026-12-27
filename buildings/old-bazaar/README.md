# The old bazaar west of the Maiden Tower

One model, `OldBazaar`: the sunken court with its pointed arches and carved graves, the bath house of Haji Bani with its domes, the ruins in front of them, the cafe terrace, the ticket booth with the grey dome, the stairs, and the blank stone house at the north-east. It stands in `Bazar Square`.

    nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=OldBazaar.glb
    nice blender -b --factory-startup --python-exit-code 1 -P check.py -- OldBazaar.glb hit=OldBazaarHit.glb

x east, y north. The model's zero is (-490, -408) in the metres of the game and lies at the height of the Maiden Tower's zero, 17.7 m under the game's zero. No turn. The place in degrees is in `../old-city/place.json`.

**The game must cut a hole.** The court lies 1.1 m and the path 1.3 m under the tower's zero, the street in the north 4 to 5 m over the court. `holes` in `place.json` is the outline to cut out of the ground. Without it the ground covers the court.

## Sizes

| What | Size | From |
| --- | --- | --- |
| Court | 17.4 m x 13.8 m, 11 arches south-west, 9 north-west | outline of OpenStreetMap, arches counted in photographs |
| Walk behind the arches | 2.05 m deep, 4.4 m from court to roof | estimated against people in photographs |
| Portal of the bath | 4.4 m wide, 5.6 m high | camera places worked out from three photographs taken on the tower, right to about 0.3 m |
| Domes of the bath | 13, the largest 2.75 m in radius | the same three photographs |
| Blank house | OpenStreetMap w1416581099, 7.5 m over the court | outline from the map, height estimated |

## Guessed

- The height of the ground. The game's height is used where the model meets it.
- The patterns on the graves and hanging stones: they are drawn, not copied. The rams and standing stones have the right number and place, their shapes are simple.
- The north ends of the ruins (few photographs), and what stands behind the ivy between bath and arcade.
- The inside of the bath: the door is shut.

## What still differs from the photographs

- The real gravel is less even and has leaves on it.
- The wall behind the arches carries about 14 stones here. The real number changes from year to year.
- The real terrace has other furniture every summer.
