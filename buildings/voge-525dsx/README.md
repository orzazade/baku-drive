# Voge 525DSX

The motorcycle of Baku Drive, built from code. It is the European Voge 525DSX (in Italy "Valico 525DSX") of 2023/24 in silver and blue, with gold spoked rims and a gold fork.

    blender -b --factory-startup --python-exit-code 1 -P voge-525dsx/build.py -- out=/tmp/Voge525DSX.glb
    blender -b --factory-startup --python-exit-code 1 -P voge-525dsx/check.py -- /tmp/Voge525DSX.glb hit=/tmp/Voge525DSXHit.glb far=/tmp/Voge525DSXFar.glb

The build takes about 35 s and writes three files side by side, and `parts.json` into this folder.

| File | What | Triangles | Size |
|---|---|---|---|
| `Voge525DSX.glb` | the bike, 17 parts with their own pivots | 567,895 | 22.9 MB |
| `Voge525DSXFar.glb` | the same parts, for far away | 38,695 | 2.5 MB |
| `Voge525DSXHit.glb` | 6 closed convex pieces | 184 | 0.02 MB |

Metres, real size, zero on the ground in the middle between the wheels, nose to −Y in Blender, upright. +X is the left side of the bike. In glTF a point (x, y, z) becomes (x, z, −y).

## Files

| File | What it makes |
|---|---|
| `build.py` | puts the parts together, writes the files and `parts.json`; `fast=1` only the near bike, `far=1` only the far one and the hull |
| `body.py` | fairing, tank, seat, rack, windscreen, lamps, nose, plate |
| `front.py` | bars, fork, mirrors, hand guards, levers, mudguard, front brakes |
| `engine.py` | engine, exhaust, radiator |
| `chassis.py` | frame, swingarm, shock, chain, stands, pedals |
| `wheels.py` | tyres, rims, spokes, discs |
| `paint.py` | materials, instrument, letters, plate |
| `mesh.py` | shared helpers for the shapes |
| `photo.py` | the four cameras used to measure on photos |
| `check.py` | the gate, must end with 0 |
| `views.py` | pictures of the finished file, on the graphics card |

## Moving parts

`parts.json` has parent, pivot, axis and range of each part, the wheel travel, tyre radii, lamp materials and places, and the places for hands, feet, seat and knees of two people. Angles are in degrees.

| Part | Hangs on | Moves |
|---|---|---|
| `Body` | | |
| `Bars` | `Body` | turns ±34 round the steering axis, 26.3 from upright; only ±22 when the fork is fully in |
| `Throttle`, `FrontLever`, `ClutchLever` | `Bars` | turn 70, 5.5, 5.5 |
| `ForkLower` | `Bars` | slides 59 mm out, 115 mm in, together the 174 mm of the maker |
| `FrontWheel` | `ForkLower` | rolls |
| `Swingarm` | `Body` | turns −3.5 to 9.5 |
| `RearWheel` | `Swingarm` | rolls |
| `Chain`, `ChainRun` | `Swingarm` | the same loop twice: every link modelled for standing still, and a band whose picture runs along u |
| `ShockBody`, `ShockSpring`, `ShockRod` | `Body`, `Body`, `Swingarm` | body and rod point at each other, the spring is squeezed |
| `SideStand` | `Body` | drawn folded, 94.4 is down; the bike then leans 8.2 to the left |
| `BrakePedal`, `GearPedal` | `Body` | turn 9 and ±5 |

Show `Chain` or `ChainRun`, never both.

Lamps with their own materials: `LowBeam`, `HighBeam`, `DayLight`, `FogLight`, `TailLight`, `BrakeLight`, `PlateLight`, `IndicatorFrontLeft`, `IndicatorFrontRight`, `IndicatorRearLeft`, `IndicatorRearRight`, `InstrumentScreen`.

## Sizes

| | Maker | Model | |
|---|---|---|---|
| wheelbase | 1,450 mm | 1,450 | 0.0 % |
| length, without the plate | 2,215 mm | 2,228 | +0.6 % |
| width, over the bar ends | 840 mm | 843 | +0.4 % |
| height | 1,365 mm | 1,373 | +0.6 % |
| seat | 815 mm | 814 | −0.1 % |
| front tyre 110/80 R19 | 659 mm across (from the tyre size) | 653 | −0.9 % |
| rear tyre 150/70 R17 | 642 mm across (from the tyre size) | 637 | −0.8 % |
| ground clearance | 200 mm (Repaire des Motards) | 207 | printed, not judged |

The maker does not say where the 840 mm are measured. On the photos the bar ends are 830 to 840 mm apart, the hand guards about 885 and the mirrors about 943, so the bar ends are taken.

Other numbers used: fork 41 mm, front travel 174 mm, front discs 298 mm, rear disc 240 mm, rims 2.50×19 and 4.25×17, 494 cc, 520 chain with 15 and 43 teeth.

The sources do not agree everywhere:

- The Italian sheet is the main source. The Slovak manual of June 2023 has the same outer sizes and wheelbase.
- The Chinese DS525X page says 2,170 × 820 × 1,380 mm and wheelbase 1,456. That is another version.
- The sheet on moto.it with engine KE500 and 140 mm fork travel is another version too and was not used.

Measured on the photos, because nobody publishes it: steering angle 26.3 degrees, trail about 96 mm, fork legs about 202 mm apart, tyre radii 326.5 and 318.5 mm.

## Year and paint

Silver and blue is the colour most shops and tests show. It is called "Avio Blue" in Italy and "Klein blue" on Voge's own site, it was there from the start, and it was still listed in 2026. "Black Knight" came in 2025.

Blue is RGB 0, 74, 152 and silver 178, 180, 184 (sRGB), under a clear coat. They were set against studio photos in neutral light, where the blue reads 45, 102, 182 in full light and 4, 67, 137 in shade. All graphics are shapes of their own; no picture from the net is used.

The European bike differs from the one on the Chinese studio photos: hand guards, round amber reflectors at the foot of the fork, silver peg plates, centre stand. The model has the European parts.

## Plate

One plate, at the back only, in two lines: `10-W` over `525`, with the flag over the framed AZ. No real plate has a W, so it belongs to nobody. `paint.py` adds the W to the letters of `cars/atlas.py` while it runs; the file of the cars is not changed.

## Guesses

- how far the bars, levers, pedals, throttle and swingarm turn, and how the fork's travel is split
- the shape and angle of the side stand
- where the rider and passenger sit and hold on
- what the instrument shows
- everything the photos do not show: under the tank, behind the engine, the inside of the lamps

Left out on purpose: the brand names on tyres, brakes and fork. The tyre carries the invented name ABSHERON TOUR.

## What the check allows

- Each size within 1 percent, the tyres within 1.5.
- Up to 0.05 percent of the looks from all sides may meet the back of a face (now 0.047, small slivers).
- Gaps up to 2.5 mm count as touching when it looks for loose parts.
- A touch within 3 cm of a turning axis counts as the joint. Cuts that are there at rest are not reported.
- The chain against wheel and body, and the parts of the shock, are not tested against each other.
- Open edges are listed, not judged.

## Still different from the photos

- The creases and the hollow in the silver side panel are softer.
- In white studio light the blue is a little more violet.
- The engine bay has fewer cables and small parts.
- The inside of the headlamp is simpler.

A photo from close by would settle the year and blue, the plate holder and rear indicators, and the stickers.

## Sources

The photos were used for measuring only and are not in the repo.

- Voge Italy, sheet of the Valico 525DSX Euro 5+: https://vogeitaly.it/wp-content/uploads/VALICO-525DSX-EURO-5.pdf
- Slovak owner's manual, June 2023: https://disk.cpilot.cz/gorex/2023/12/Manu%C3%A1l%20k%20obsluze%20Voge%20525%20DSX@AYxiVR78WRDjLiO1qpMq.pdf
- Voge Global, DS525X: https://www.vogeglobal.com/ds525x
- Le Repaire des Motards: https://www.lerepairedesmotards.com/technique/fiches/tech-voge-525-dsx.php
- moto.it, colours and price list: https://www.moto.it/listino/voge/valico-525dsx/valico-525dsx-2023-26/IeN8D1
- Voge Motorcycles, DS525X of 2025: https://www.vogemotorcycles.com/index.php/model/2025-voge-ds525x-my25-1958
- Chain kit, 520 with 15 and 43 teeth: https://www.ebay.de/itm/267079275217
