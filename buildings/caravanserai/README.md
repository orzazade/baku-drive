# Multani caravanserai (Multanı karvansarayı)

A low stone inn round a court, from the 15th century, in the old city beside the Maiden Tower. House number 12; today a restaurant called Karvansara.
Laid stone by stone from code. `yard.py` is the building, `textures.py` paints the lettering of the board, `view.py` holds the eyes for the test pictures, `check.py` its
numbers for the proof. Stones, copings and doors come from `../shirvanshah-palace/parts.py`, the pictures of the stone from its `textures/`. Sources: `SOURCES.md`.

| | |
| --- | --- |
| House | 450,266 triangles, 6 materials, 20.2 MB |
| Hull for cars (`CaravanseraiHit.glb`) | 152 triangles, closed, thinnest part 1.57 m |
| Build on a Linux laptop | about 24 s on the processor; two builds gave the same file |

```
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/cara/Caravanserai.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/cara/Caravanserai.glb hit=/tmp/cara/CaravanseraiHit.glb
nice blender -b --factory-startup -P view.py -- /tmp/cara/Caravanserai.glb /tmp/pictures straight portal left lane street door corner back court yard above sky=<some .hdr>
```

The first command writes the house and the hull side by side. The second stops with 1 if anything is wrong. `gpu=OPTIX` and `quick` are for trials.

## Which of the two it is

Two caravanserais stand face to face across the lane. The place in `first-outlines.json` is that of the Multani one (OpenStreetMap way 299450010). The Bukhara one,
number 11, stands opposite: its court has eight sides and a fountain, and it is **not** in this model. Neither has two storeys towards the lane.

## What the photographs say

- One storey, 4.1 m high. No domes to be seen: a flat roof behind a low coping. We let the backs of the vaults show as very low humps, and three chimneys stand on it.
- The portal is low and broad, not tall: 5.2 m wide, 4.42 m high, with a pointed arch in a sunk field and a second, smaller arch behind it.
- Below about 1.5 m the stones are the old ones, grey and eaten away. Above them lie smoother, warmer ones from later repairs. Black soot in the vault, dark copings.
- The court has pointed niches 2.4 m wide, one every 3.35 m, on stepped shelves, and corners cut off at a slant.

## How the sizes were found

x runs to the right along the lane, y to the back, z up, metres; the middle and the turn are those of the first model.
The cameras of four photographs were solved together with the points of the portal; `view.py` keeps them as `straight`, `portal`, `left`, `lane`. No photograph gives a sure
length. The scale comes from the portal, taken as 5.2 m wide; a chair and a person in the pictures agree with that. So all sizes may be off by some 5 %.

| | |
| --- | --- |
| Portal | middle x = 3.60, front y = -9.50, from x = 1.00 to 6.20, coping 4.42 m |
| Its arch | 3.36 m between the sides, foot 1.90 m, tip 3.67 m, 1.62 m deep |
| Way in | 2.16 m wide, tip 3.10 m, straight through to the court |
| Wings | left to x = -0.83 (slanted corner), right to x = 8.30, 4.31 m high |
| Long wall | y = -7.97, 4.10 m high, slits 0.13 by 0.57 m at 2.31 m |

### Where it leaves the first model, and why

- The portal and its two wings stand up to 1.53 m further out than the first outline (y = -9.50, the first model ended at -8.17 at 1 m height). All four cameras show this.
- The court is closed at the back by a wall with sunk arches. The first model left it open there.
- All other walls keep the old outline within 5 cm.

## What still differs

- The board has plain letters; the real one has curved letters and a small picture.
- The real old stones have lost corners as big as a hand and wide open joints. Ours are rounded and pitted, but whole.
- The real vaults are blacker with soot, in patches.

**Not known:** the back, the two ends and most of the roof. No free photograph shows them. They are plain walls of the same stone with a few slits. The number of niches in the
court comes from the length of the first outline.

## Ground

Flat at z = 0 all round. The walls go on 3 m below it. The floor of the court and of the way in lies at 0.05 m, so the map must not lay paving over the court higher than that.
A car fits through the way in (2.16 m wide, 3.1 m high in the middle), and the hull leaves it open.

## Colour

Measured at the same ten spots in four photographs and in renders from the same cameras, in linear light. The four photographs differ a lot among themselves (one is an
evening, one was brightened), so the walls were set to their average.
Our wall round the arch against the photographs (red, green, blue), mean of the four: 0.95, 0.88, 0.83; our left post 1.08, 1.00, 0.89 (1 is the same). Old stones low down and
copings are a little lighter than the darkest ones in the pictures, which also stand under trees.

## Around it, within 60 m (for the map)

| Where | What |
| --- | --- |
| The lane in front (y from -9.5 to about -25) | small dark grey setts, about 20 by 10 cm, in rows along the lane, worn and shiny; pale dust in the joints. No kerb, no pavement: the setts reach the walls |
| Opposite | the Bukhara caravanserai, number 11, with a portal much like this one |
| Between the portal and the right wing | one big fig tree, about 6 m high; it hangs over the right side of the portal |
| At the slanted corner of the left wing | a small tree 3.5 m high, and a bench with a carpet over it under the long wall |
| Beside the portal | a black litter bin on a post on the left (x = 0.6), a wooden tub with a clipped bush on the right (x = 7) |
| On the long wall to the right | an iron lantern on a bracket, 3 m up; an information post in the lane |
| In the court | tables and chairs, red umbrellas, carpets, rope curtains in the niches, roses in pink tubs, samovars. The eight-sided stone stand is in the model |
| To the south | the Maiden Tower and the open square round it |
| Behind and at both ends | houses of three to four storeys in the same yellow stone, close to the walls; grey boxes of air coolers and pipes on them |
| **Must not be there** | lawns, steps, railings, parked rows of cars in front of the portal, round domes on the roof |
