# underpass

The ways under the street: stairs in the pavement, tiled passages, crossings, shops, the doors to the hall of the metro. One file, one mesh per piece, each at its origin.

    nice blender -b --factory-startup --python-exit-code 1 -P underpass/build.py -- out=<dir>/Underpass.glb
    nice blender -b --factory-startup --python-exit-code 1 -P underpass/check.py -- <dir>/Underpass.glb
    python3 underpass/all.py                       lays all 79 underpasses and 27 stations and says what does not close and which mouths found no room (no Blender, 30 s)
    python3 underpass/places.py                    the same as places.json, which the map program reads (30 s)
    nice blender -b --factory-startup -P underpass/string.py -- glb=<dir>/Underpass.glb out=<dir> net=Nərimanov views=entry,stairs,street

## For the map program

Read `places.json`; `places.py` writes it and says what is in it. x east, y north in metres from the first point of the net, z = 0 at its lowest stair, turn in degrees against the clock. Order: stretch by sx, sy along the piece's own axes, turn, move.
`z` of a mouth is the height of its street edge. `whole` in `lay.py` lays the pieces, `terrain.py` finds heights and places, `dressed` in `all.py` puts in names, signs, shops, roofs and rails.

A piece is named style + piece: `SandPassage`, `GreyTurn90`. Things that stand in it have no style.

### The rule in words

- Every piece ends in a flat upright cut with the same opening: 4.5 m wide, 2.5 m high, right-angled. So a piece may be **stretched along x and across**, and it still fits. Never stretch z.
- **Passage**: the length between two joints is cut into pieces of 4 m and pieces of 1 m (`Short`), all stretched by one factor. For the 4 m pieces it lies between .88 and 1.12; under half a metre one `Short` is squeezed. Width: 4 to 6 m from the 4.5 m piece, 6.5 m and more from `PassageWide` (8 m, columns).
- **Turn**: a bend of a way that keeps its width, up to 95 degrees. A wedge whose tip is the inner corner. Built for the angle b, wanted a: sx = sin(a/2)/sin(b/2), sy = cos(a/2)/cos(b/2), both times width/4.5. Exact for any angle.
- **Crossing**: round the point lie triangles with the side L in common: one `Arm` per way, and `Side` (or `SideSlim`) with a wall in the angles between. A triangle with two equal sides is the built one stretched in x and y. So three, four or five ways of any width and angle fit.
  L is the smallest one at which no two arms overlap.
- **Stairs** to the street: `Mouth`, `Flight1`, `Rest1`, `Flight2`, `Flight3`, `Front3` from the street down, 12.1 m. With less room they are squeezed down to .8 (treads 24 cm), then the landing goes, and at 8.5 m the **mouth moves outward**. `Net.moved` says by how much. With more room the passage goes on under the ceiling first.
  `FlightIn`, `FlightIn5`, `FlightIn2`, `FlightIn1`: ten, five, two steps and one between two depths under a ceiling.
- **Heights** (`floors`): all are whole steps of 15 cm. A mouth lies on the step nearest to its ground, a passage 4.5 m or a little more under the street above it. No piece slopes: the difference is covered steps, spread along a long passage, before the foot of a stair at its upper end. What is joined by a way too short for its steps goes down with its neighbour.
  The ground comes from the game (`ground` in street.json, a height every 5 m): a passage lies 3.6 m or more under the lowest street along it, and its covered steps keep earth over their roof. Only where that piece is missing it is an estimate between the mouths (`field`).
- **Places** (`choices`): the cutting lies where the map program itself says that there is room (`free` in street.json: it also knows car parks, corners and the famous buildings), on ground that is even to 65 cm over its corners. Without that answer it stays 60 cm from every road and 50 cm from every house, with its parapets where that works, else with the hole alone. First along its own way, then turned (straight at the point below, or with a bend, along the street), at most 15 m from its place on the map. Narrower and shorter cuttings come after the good ones; the shortest has its roof 3 m under the street.
  A mouth for which nothing fits is left out, its passage ends with `End`.
- **What is changed in the net first** (`tidy`, each change is noted): points in one spot are one; passages that cross get a crossing; a way that runs back over itself loses that point; points on a straight way go; a way that leaves a point beside another one (less than 40 degrees) begins further along its neighbour;
  points too near for their two joints become one; two stairs side by side get one mouth.
- When a net runs into itself, it is laid again .9, .8, .7 as wide.

`hole` in `pieces.json`: [x0, x1, y0, y1], the rectangle of ground that must be gone, in the piece's own axes, stretched with it. Together they are one rectangle per mouth. Nothing else reaches above the street but parapets, roofs, rails and signs.
`Glass` and `GreenGlass` are real see-through glass (22 and 50 percent of the pane is seen).
Walls under the ground are one sheet that looks inwards: from the earth one would see through them. The road above has to be closed.
`ramps`: people walk stairs as a slope. `lights`: every lamp, place in the piece, size, colour in kelvin, lumen. It shines down; `"up": true` marks the light that goes up between the beams (leave it out if lamps are dear, the ceiling gets darker then).

## How many can be laid

Laid on the ground of 28 Dec 2026, with the streets as wide as the game builds them. All 79 underpasses and all 20 stations that have a way under the ground close without a gap, with 310 mouths. 7 stations have none: one walks in from the street (İçərişəhər, Sahil, 28 May, Bakmil, Şah İsmayıl Xətai, Nizami, Xocəsən).
48 mouths are turned. Of those that moved half moved by less than 2.5 m, the furthest 15 m.
Eleven mouths are left out; `all.py` names them:

| net | mouth | why |
|---|---|---|
| u1132288129, u1358849636, u384682370, u497270528, u626012953 | n10557766674, n3755580904, n4495113740, n4888555282, n5910234480 | a road or a house on every place |
| u220915346 (two), u224648429, Dərnəgül | n2558478171, n3131694641, n6434248077, n5165707433 | the way to every free place is too short for the stairs |
| u1514065898, u765600694 | n13831808107, n7150389472 | every free place runs into the passages of the net |

To lay them again after the streets or the ground of the game changed: run its map maker with `UNDER=1`, then `tools/underpass_ground.py` of the game (writes street.json), then `places.py`, then `check.py`; places.json goes to `art/spans/UnderpassPlaces.json` there.
Three underpasses (u1432286066, u1432286070, u315157123, 9 mouths) are not in street.json. They are laid flat, and nobody has looked where their roads and houses are.
Doors to the hall stand 3 m before the point of the hall. Everything behind them belongs to `metro/`. `HallBehind` is a stopgap for behind the glass until there is a hall.
Escalators in the list are laid as stairs, `notes` says where.

## Sizes and looks

Read from the photos, a person 1.72 m, a door 2.1 m, a step 15 cm as the measure: way 4 to 6 m wide, 2.5 m under the beams, beams of white concrete every metre, 40 cm high; slabs 1.0 to 1.2 by .54 m; tiles 50 cm; parapet .9 m; wall over the opening about 2.8 m high with the name in two or three lines; a lamp above it,
small lamps along the steps, an iron grating at the foot.

| look | from | walls | floor | ceiling |
|---|---|---|---|---|
| Sand | Nəriman Nərimanov, Gənclik, İnşaatçılar | yellow sandstone with grey slabs, slanting niches with lit edges | yellow terrazzo with a dark way of tiles | beams |
| Grey | Neftçilər, Qara Qarayev, Əhmədli, Həzi Aslanov | grey stone, black foot and coping | grey terrazzo | beams |
| Pale | passages under the avenues (Commons) | pale marble, frames, carpets | cream tiles | flat panels, lamps lengthwise |

### Mouths

What the photos show of 17 stations with stairs in the pavement and of the avenues:

| kind | seen at | piece |
|---|---|---|
| open cutting, stone parapet, dark coping, name on the wall over the opening | 12 stations; the others are said to look like it | `Mouth`, flights, `Front` |
| the same with a slanting roof of green glass | Azadlıq prospekti | + `RoofGreen` |
| pointed glass roof between grey cheeks | Avtovağzal (small mouths) | + `RoofPoint` |
| iron rail with rings on the parapet | Nəsimi | + `RailIron` |
| long glass arch; glass halls | 8 Noyabr; Dərnəgül, Koroğlu | not built here, the halls have folders of their own |

Roofs and rail are built for a cutting of 11.1 m and stretched along x to the real one.

## check.py

Looks at the rim of every cut, at triangles, pictures and the table, for faces in one plane, lays all nets, and looks round from the inside of five whole nets and from the street at their mouths: 149,000 looks, each has to end on the front of a face. One or two of 30,000 slip past the edge of a post or a door; the check prints those as notes, three or more are wrong.
It holds places.json against street.json: roads, houses, the height of the middle of every street edge. `spoil=hole`, `shift`, `many`, `twin`, `turn`, `lay`, `road`, `house`, `height` break something on purpose; each ends with 1. It does not compare looks with the photos.

## Weak

- The street edge is right in its middle. Where the pavement falls along that edge, its ends are off by that fall.
- A mouth that moved takes its height from the slope measured at its old place, up to 14.5 m away.
- Which look an underpass has is a guess (`style`): no photo is tied to one of the 79. The same for the iron rails (`over`).
- Escalators are laid as stairs in nine places. The photo of the avenue by the boulevard shows one beside the stairs.
- The real landings lie in the middle, ours lies after the first ten steps. When there is no room it is missing: 49 of 311 stairs have none.
- The works of art and the pictures of Neftçilər, Gənclik (round niches), İnşaatçılar (pointed niches), Qara Qarayev (piano keys) and the glazed bricks of Ulduz are not built. These stations get the Sand or the Grey look.
- Crossings have a flat ceiling and rings in the floor; the photos show beams running through.
- Swing doors do not swing: they are one mesh.

