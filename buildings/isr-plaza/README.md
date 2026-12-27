# ISR Plaza (Nizami küçəsi 69)

Folder `isr-plaza/`, one model `IsrPlaza`. Office tower and hotel on Fountain Square, opened in 1998.

    nice blender -b --factory-startup --python-exit-code 1 -P isr-plaza/build.py -- out=/tmp/IsrPlaza.glb
    nice blender -b --factory-startup --python-exit-code 1 -P isr-plaza/check.py -- /tmp/IsrPlaza.glb hit=/tmp/IsrPlazaHit.glb

| | |
|---|---|
| Triangles | 54,158, hull 96 |
| Materials | 8: `Stone`, `Granite`, `White`, `Red`, `Pave`, `Glass` (all panes and nothing else), `Frame`, `Dark` |
| File | 5 MB, about 15 s to build |

## Place

OpenStreetMap way 153876703. Zero of the model at x -442.05, y 272.44 in the map of the game, turn -15 (the front looks to Nizami Street and Fountain Square, compass 165). x runs to the east, y to the yard behind.
Zero height is the pavement before the front door. The real height above the sea is not known here: take it from the land.

## Measured

Three photos were solved together (2.0, 2.5 and 3.5 pixels off), with the outline of OpenStreetMap, 41.8 by 25.7 m. Over the roof the three lines of sight pass within 1 m of each other.

- Granite foot 9.8 m, shaft of ten storeys of 3.63 m, head from 46.1 to 59.5 m, set-back storey to 62.8 m, box to 65.3 m, crown to 72.3 m
- Front: two blue bays of 10.7 m with two red round posts each, a deep slot of 5.3 m between them with a white bar and a window in every storey; the piers at the corners fold back by half a metre
- Head: three rows of deep windows, a bent window in the middle; three rows on the side and three round windows at each end
- West side: one bay of 14.3 m with three red posts; a duct near the front corner up to 39.3 m
- Crown: two halves with a rounded outer corner, red fields, a red disc, a notch between them to 69.1 m
- Colours (red, green, blue of 255): stone in the sun 222, 220, 207 on one photo and 237, 228, 225 on the other, in the shade 133, 119, 117. Colour on the corners .600, .490, .400 linear. Granite .330, .185, .125, red .150, .022, .040. Glass: base .105, .124, .136, roughness .06 to .13

## Guessed

- The ground floor: trees and stalls hide it. One photo close by shows polished pink-brown granite, pale blue window frames and a white curved roof; where the openings and the door stand is a guess. No shop is seen, so there is none
- The back and the east side: like the front and the west side
- How far the crown and the box go back (about 9 m on the photo from the south-west), dishes and masts in number and place

## What lies round it (`ground.json`)

Slabs on three sides, a yard with parked cars behind, two plane trees at the front corners. Within 60 m: the bank Nizami 67 with its tower of blue glass to the west, Fountain Square across Nizami Street to the south.

## What still differs

- The glass looks bluer on the photos. Here it keeps to the rule (blue at most 1.3 times red) and takes the blue from the sky
- The photos show street lamps, stalls and awnings before the foot
