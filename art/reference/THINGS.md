# What stands in the streets of central Baku

Sheets for the 3D artist. Researched 2026-12-24 for the playable box (lat 40.355-40.385, lon 49.820-49.865).

**Photos.** Each sheet names a folder in `target/reference/`. File names are Mapillary photo numbers. Every folder has a `CREDITS.txt`. Licence CC BY-SA 4.0. The photos are for looking at, not for use as textures.

**Counts** come from `mapdata/source/mapillary-things-2026-12-24.json.gz`. A count is how many things the photo robot recognised in the box. It is not a street census: one thing can be listed twice, and streets without photos give nothing. "Merged" means points of the same kind closer than 4 m were joined. 81% of the things were last seen in 2014-2015, 17% in 2019 or later.

**How a size was got**
- *standard*: a public norm (GOST road signs, GOST lids). Baku follows the old Soviet norms. The norms are quoted from memory, not looked up again.
- *measured*: read in a photo from the horizon rule (camera held at about 1.5 m, or 1.3 m in a car) or against a person of 1.75 m or a sign of known size. Expect an error of 10-15%.
- *guess*: looks right, not measured.

**Colours** are sRGB. "Sampled" was read from the photo named. Most 2015 photos are winter photos under cloud, so sampled values are 10-25% darker than sunlit paint. "Use" is the suggested base colour, a judgement.

---

# A. Street things

## A1. Avenue lamp, one arm

- **Where:** the main black lamp of the old streets: Nizami side streets, Azadliq avenue, 28 May street, Bulbul avenue. All street lamps together: 3,264 recognised, 2,468 merged. The data does not split them by type. Middle gap to the next lamp 11 m, because both sides of a street are counted; along one kerb use 25-30 m (guess).
- **Shape:** an old-Europe lamp in cast iron. Eight-sided foot that gets narrower, a fat gold collar, a thin round shaft, one or two thin gold rings higher up. On top one swan-neck arm with a scroll, holding a bell lamp that hangs down.
- **Sizes:** whole lamp 7.5 m (measured, 244291120817449). Foot plate 0.75 m wide, foot 1.65 m high, gold collar from 1.65 to 2.25 m, shaft 0.17 m thick at the collar (measured, 159927006059679). Arm reach 0.9 m, bell 0.5 m wide and 0.45 m high (guess).
- **Colours:** black-blue paint, sampled 33,36,46, use 30,33,40. Gold, sampled 120,102,83 to 170,149,121, use 165,130,70. Some lamps are dark green-black: use 28,42,42.
- **Material:** painted cast iron, half gloss. Gold is paint, not metal shine.
- **Wear:** gold rubbed brown on the high points, chips on the foot with grey under them, dust in the grooves, paper scraps glued at 1.5 m.
- **Photos** `lamp-one-arm/`: `244291120817449` whole lamp with swan-neck. `159927006059679` best foot and gold collar. `1086293118531456` green-black version in a row by the kerb. `463947078171822` lamp with two bells on short arms at different heights.
- **Must have:** the gold collar at chest-to-head height. Foot stands on a small stone plinth at the kerb edge.
- **Leave out:** glued adverts with phone numbers.

## A2. Avenue lamp, two arms

- **Where:** wide avenues and their middle strips: Heydar Aliyev park side, Neftchilar avenue, Istiglaliyyat, Rashid Behbudov. Counted inside the 3,264 of A1.
- **Shape:** same foot and gold collar as A1. Two scroll arms, one each side, each with a hanging clear globe under a dark cap. The seaside version has a flat cross-bar with four such lamps.
- **Sizes:** about 8 m high (measured, 3008842472671130 and 1793918967443519, both wide lens, so weak). Span over both lamps 1.8 m, globe 0.45 m (guess, from the shaft width).
- **Colours:** as A1. Globe clear glass with a white bulb, by day use 200,205,205, see-through.
- **Wear:** globes dusty at the bottom, one in ten missing or cloudy (guess).
- **Photos** `lamp-two-arms/`: `304394387859381` clean view of the head. `1345285725857571` heads against a house corner. `3008842472671130` whole lamp with its foot. `1793918967443519` lamp in open space.
- **Must have:** the double scroll with the globe hanging, not standing.
- **Leave out:** cameras and boxes strapped on, except on one lamp in ten.

## A3. Modern grey avenue lamp

- **Where:** new wide roads: Heydar Aliyev avenue, the Central Park side, Bakikhanov end. Added because it is the main lamp there.
- **Shape:** plain round steel pole, slightly narrower at the top, bent softly at the top into a short arm with one small flat head. Some lean over the road.
- **Sizes:** 9-10 m high (measured 8.8 m in 4012412108846542, wide lens). Pole 0.18 m at the foot, 0.09 m at the top. Arm 1.2 m, head 0.6 x 0.25 m (guess).
- **Colours:** use 105,112,120 (sampled in shade 57,63,82, in light 139,145,150).
- **Wear:** nearly clean. Dust on the lowest 0.5 m.
- **Photos** `lamp-modern-grey/`: `4012412108846542` whole lamp. `501530497754200` row plus thick pole at the right. `509287583558640` pole on a paved island.
- **Must have:** clear contrast with A1: new roads have these, old streets do not.
- **Leave out:** nothing special.

## A4. Ball lamp on a white post

- **Where:** round the 28 May station and its stairs. Seen in 2 photos there. Not seen anywhere else, so do not spread it. A related type with three balls on a sandstone pillar stands on the square south of there.
- **Shape:** thin straight white tube, small collar, one clear see-through ball with the bulb visible in it.
- **Sizes:** 3.0 m to the top of the ball, ball 0.37 m, post 0.07 m (measured, 520507695644326).
- **Colours:** post use 235,232,225 (sampled in light 250,246,241). Ball clear, light grey 190,190,185 edge.
- **Wear:** rust drips under the collar, yellow dust at the bottom of the ball, scratched paint near the ground.
- **Photos** `lamp-ball-white-post/`: `520507695644326` whole lamp in a planter. `223770712882410` ball and collar close. `177122234275956` the three-ball stone pillar.
- **Must have:** ball see-through, not milk white.
- **Leave out:** nothing special.

## A5. Old City wall lantern

- **Where:** inside the old walls, on house corners. 185 lamps recognised in the Old City area (rough outline). Also a few on Istiglaliyyat street.
- **Shape:** black iron bracket with a scroll under it, fixed to the wall. On its end stands a six-sided glass lantern, wider at the top, with a small crown and point.
- **Sizes:** lantern 0.8 m high with its point, 0.4 m wide at the top. Reach from the wall 0.8 m. Lantern foot 3.5-4 m above ground (guess from door heights in 508269830299362).
- **Colours:** iron use 25,25,28. Glass pale 205,210,205. Light at night warm, use 255,190,110.
- **Wear:** iron clean, dark run line of 0.3-0.5 m on the stone below the bracket. A thin cable runs along the wall to it.
- **Photos** `lamp-old-city-wall/`: `508269830299362` typical street use. `4148610378776190` lantern against the sky. `1170721485625750` lanterns along a sunny wall. `1667592218432166` a different type: small hanging iron lamp in a narrow lane.
- **Must have:** standing lantern on a scroll, against yellow stone.
- **Leave out:** shop boards beside it.

## A6. Traffic light on a post

- **Where:** each signalled crossing. 140 upright vehicle lights recognised, 127 merged. The open map has 124 signal points in the box.
- **Shape:** heavy square black post, open to the front, with the lights set **flush in the post itself**. No separate box on a pole. Three lenses at the top, a walkers' light often on the side at half height. Round top, wide foot plate.
- **Sizes:** 4.4 m high (measured, 530777121608243). Post 0.17-0.20 m wide. Lens group 1.0 m high, lens 0.2-0.3 m (standard: 200 or 300 mm). Foot plate 0.4 m.
- **Colours:** post use 18,18,20 (sampled 12,12,14). Foot rusty brown, sampled 38,28,24. Lights: green leans to blue-green, use 0,230,160. Red 255,50,40. Yellow 255,180,30.
- **Wear:** foot plate rusty and dusty, paint gone at the bolts, stickers at hand height.
- **Photos** `traffic-light-post/`: `530777121608243` whole post with foot. `803498867247089` side box close. `1417750259530222` 2025, lit for walkers. `459946878410144` two posts with a billboard between. `171720141499805` lit red, with a small red number box (seconds left) under the lights.
- **Must have:** the thick black one-piece post. This is one of the strongest Baku marks at a crossing.
- **Leave out:** yellow-painted boxes, wire-hung lights.

## A7. Traffic light on a long arm

- **Where:** wide roads. 19 lying lights recognised. Upright lights on arms are in the 140 of A6.
- **Shape, two types:** (1) old centre: thick black square post with a straight black arm and a **lying** three-lens box at its end. (2) new roads: grey round post that curves over into a long arm, with an upright box at the end and a second set on the post.
- **Sizes:** underside of the box at least 5 m above the road (standard). Arm 4-6 m (guess). Post 0.25 m (guess).
- **Colours:** type 1 as A6. Type 2 grey use 120,128,132, box black.
- **Photos** `traffic-light-arm/`: `1106830256459883` type 1 from the side. `374093707184697` type 1, angled arm in the centre. `665479492629049` type 1 lit green, 2025. `501530497754200` type 2 whole.
- **Must have:** lying box in the old centre.
- **Leave out:** nothing special.

## A8. Walkers' light

- **Where:** 47 recognised, 46 merged, all but 4 in the streets away from the sea.
- **Shape:** two square lenses, one above the other, in a black box. Either in the black post (A6) at 2.2-2.9 m or on its side.
- **Sizes:** box 0.55 x 0.28 m, lenses 200 mm (standard). Middle at 2.5 m (guess).
- **Colours:** walking man use 60,255,190, standing man 255,60,50.
- **Photos** `walkers-light/`: `140206764744987` green man lit, close. `1417750259530222` green man in the post, 2025. `803498867247089` box from the side. `815500389046355` how post and sign share a corner.
- **Must have:** black, same post as the car light.
- **Leave out:** push buttons: not seen.

## A9. Sign posts and the 14 most common faces

- **Post:** round grey steel tube, 0.06-0.08 m (guess). One or two signs, one above the other. Lower edge 2-2.5 m above ground (standard: 2-4 m in towns). In narrow streets signs sit on lamps or walls.
- **Sizes (standard, GOST 10807 / R 52290):** small streets: round 600 mm, triangle side 700 mm, square 600 mm. Wide roads: 700 mm round, 900 mm triangle, 700 mm square. Measured 0.67 m in 4624482224235177. One on a wide street measured 0.9 m (371575717490426).
- **Colours:** blue sampled 12,88,171 in light, use 0,90,170. Red use 200,30,40. White 240,240,238. Yellow 250,185,20. Back of the sign plain grey 150,152,155 with two clamps.
- **Wear:** older red fades to pink-orange. Some posts lean 3-5 degrees. Backs carry stickers.

| # | Face | Count in the box | What it looks like |
|---|---|---|---|
| 1 | No stopping | 358 | blue disc, red ring, red X |
| 2 | No entry | 160 | red disc, white bar |
| 3 | Parking | 111, plus 44 in other parking groups | blue square, white P, often a small white plate below |
| 4 | Walkers' crossing | 66 | blue square, white triangle, black man |
| 5 | Straight or right | 56 | blue disc, white forked arrow |
| 5 | Stop | 56 | red octagon. Only its back was seen here, so check the word before you paint it |
| 7 | Straight only | 43 | blue disc, white arrow up |
| 8 | Give way | 41 | white triangle on its point, red edge |
| 9 | One way | 37 | blue square, white arrow up. A long blue bar with a side arrow also occurs |
| 9 | Straight or left | 37 | blue disc, white forked arrow |
| 11 | No parking | 30 | blue disc, red ring, one red slash |
| 11 | Main road | 30 | yellow diamond, white edge |
| 13 | Left only | 27 | blue disc, white arrow left |
| 14 | Underpass or stairs | 23 | blue square, white stairs with a man |

  Next in line: pass on either side 20, warning of a crossing 12, two-way traffic 12, limit 50 only 3. 60 more signs were seen but not named by the robot.
- **Photos** `sign-posts/`: `371575717490426` no stopping, close, two triangles behind. `771757082468569` main road with straight-or-left under it. `1186521775144263` parking. `4624482224235177` no stopping with a tow plate. `707455075333751` a pack of signs, 2025. `313132403524815` parking with arrow plate. `463947078171822` no entry, front and back. `297553445173399` walkers' crossing. `259052259301002` forked arrow over give-way at the Old City gate.
- **Must have:** no-stopping signs everywhere. They are more than one in five of all named signs, with cars parked right under them.
- **Leave out:** speed-limit signs in numbers: they are rare here.

## A10. Direction signs

- **Where:** 141 recognised, 21 more as big direction boards. Two families.
- **Road boards:** big blue board, city goals in white, some boards partly green. On one thick post at the side or on an arm over the road.
- **Walkers' finger posts:** dark blue-black round post with 2-4 narrow boards, rounded end, white text and arrow, name in Azerbaijani with small English under it. Mostly round Fountain Square and Nizami street.
- **Sizes:** road board about 2.5 x 3 m, lower edge 3-4 m (guess). Finger post 3 m high, post 0.1 m, boards 0.9 x 0.18 m (guess from people beside them).
- **Colours:** board blue 0,90,170, green 0,130,85, text 240,240,240. Finger post use 28,42,62.
- **Photos** `direction-signs/`: `328136728929214` big blue and green board. `186530123342843` board on a new road, 2019. `899297623963354` finger post, whole. `2991399521185743` finger board close, readable.
- **Must have:** Azerbaijani letters: Ə ə, ğ, ı, ş, ç, ö, ü. Real words seen: "MƏRKƏZ", "DƏNİZKƏNARI MİLLİ PARK", "FƏVVARƏLƏR MEYDANI", "20 YANVAR", "BADAMDAR".
- **Leave out:** company names on private pointers.

## A11. Bus stop

- **Where:** 110 stops in the open map inside the box.
- **Parts:** (1) sign: tall blue board with a white field, black bus and the word BUS, on a grey tube in a black cast foot. (2) shelter where the pavement is wide: glass back and side, thin grey posts, slightly sloping flat roof, one lit advert panel at the end. (3) yellow zigzag paint on the road.
- **Sizes:** sign 0.6 x 0.9 m (standard), top at 3.7 m (measured, 303939471267393). Shelter 4 m long, 1.4 m deep, 2.4 m high (measured against the person, depth guess). Advert panel 1.2 x 1.8 m (standard poster).
- **Colours:** sign blue sampled 12,88,171. Shelter metal 95,100,102. Glass clear, a little green. Zigzag yellow use 200,165,60.
- **Wear:** dusty glass, worn zigzag, route papers taped to the post.
- **Photos** `bus-stop/`: `303939471267393` everything in one view, 2019. `1145140329295220` dark green shelter with bin and people. `1260774512177250` sign alone, sharp, 2025. `293223635576740` sign on a tree-lined pavement.
- **Must have:** red city buses (use 190,25,35, black window band, from 2016 on), white older ones.
- **Leave out:** advert text, route numbers of real lines.

## A12. Advert light box, poster column, big board

- **Where:** 1,185 adverts recognised, 1,125 merged. That number also holds shop posters. 97 banners.
- **Three street types:**
  1. Lit board on one short thick leg: panel 3.7 x 2.3 m, lower edge 2.5 m (guess, 459946878410144). Grey frame.
  2. Big board on a grey round column: panel about 6 x 3-4 m, lower edge 4-5 m, column 0.6-0.7 m (guess, 949814273996754 and 1106830256459883). Dark box 0.5 m thick. Back is bare grey panels.
  3. **Round poster column:** slatted dark wood base, lit glass drum, pointed metal hat. 4.3 m high, 1.6 m wide, base 1.3 m (measured, 297373761958586).
- **Colours:** frame grey 130,134,138. Column base wood 75,35,30. Hat 70,65,65.
- **Wear:** torn notes on the legs, dust at the lower edge.
- **Photos** `advert-boards/`: `459946878410144` type 1. `949814273996754` type 2, 2025. `1106830256459883` back of a type 2 and a column close. `297373761958586` type 3, daylight. `496327201518954` type 3 on a tree-lined pavement.
- **Must have:** type 3. It is on the walking streets and by the sea.
- **Leave out:** all real brands. Paint made-up posters.

## A13. Bollards and flexible posts

- **Where:** pavement edges at crossings and bus stops, lane splits on new roads. Not in the robot's list, so no count. Seen in a handful of the photos.
- **Types:** (1) black cast iron, round, ringed, ball-like top: 0.85 m high, 0.15 m thick (measured, 303939471267393). (2) short steel tube with a flat bright top: 0.6 m high, 0.12 m (guess, 303099868100769). (3) orange plastic lane post with white bands, faded to brown-red: 0.75 m high, 0.08 m, round foot 0.2 m (standard).
- **Chains:** not seen. Use separate bollards, no chain between them.
- **Colours:** iron 25,25,28. Steel 150,152,155. Plastic new 215,80,40, old 105,50,40.
- **Wear:** plastic ones lean, some are missing with only the foot left.
- **Photos** `bollards/`: `303939471267393` type 1. `4624482224235177` type 1 at a corner. `303099868100769` type 2. `1186521775144263` type 3, close. `1941556532675903` a row of old type 3.
- **Must have:** rows with one missing.
- **Leave out:** chains.

## A14. Iron fence, low street rail, tube rail

- **Where:** iron fences between pavement and road at crossings and bus stops, and along parks. The robot does not list fences: no count. Seen often at big crossings.
- **Types:**
  1. Street fence, black flat iron: square posts, panels with **circles and rays** or a ring with spokes, top rail. 1.1 m high, panel 2 m (measured, 282581393457846).
  2. Park fence: plain upright bars, 1.1 m high, bar gap 0.12 m, dark green-black (measured height, 173931334598244).
  3. Bridge rail: heavy cast iron with Greek key and wheels, 1.3 m (guess).
  4. **Steel tube rail on planters:** two round tubes, 0.04-0.05 m thick, white or bare steel, 0.35-0.4 m high, standing on the planter edge (measured, 520507695644326).
- **Colours:** iron use 22,25,28 (sampled 10,14,21 in shade). Park fence 25,50,48. Tube 225,225,225.
- **Wear:** dust on flat faces, bent panels, rust at the welds, the tube bent and scratched.
- **Photos** `fences-and-rails/`: `282581393457846` type 1 with rays. `654398532081282` type 1 with ring, close, sunlit. `173931334598244` type 2. `941166149989345` type 3. `520507695644326` type 4.
- **Must have:** the ring-and-spokes panel.
- **Leave out:** barbed wire.

## A15. Planters

- **Types:**
  1. **Yellow stone box** built from slabs with a flat cap: 28 May type 4.5 m long, 0.6 m high (measured, 520507695644326). High type with small columns: 2.5 x 1.5 m, 1.0 m high (measured, 3939387116141456).
  2. Round stone-chip concrete bowl with a groove: 1.25 m wide, 0.75 m high (measured, 1151160028684410). A round clipped bush in it.
  3. Square grey tub with sloped sides, 0.8 m wide, 0.6 m high (guess).
  4. Seaside: long dark wood planter with pale stone-chip end pieces, same family as the oval bin.
- **Colours:** stone sampled 154,123,88, use 190,158,115. Wet or dirty 103,88,66. Chip concrete use 175,170,155.
- **Wear:** brown water runs under the cap, dark lowest 10 cm, broken corners, cigarette ends in the soil.
- **Photos** `planters/`: named above, plus `277414544055426` type 3 and `2783722198607586` type 4.
- **Must have:** type 1 in the yellow local stone.
- **Leave out:** flowers in winter: mostly bare soil or small evergreen bushes.

## A16. Bins

- **Where:** 510 recognised, 490 merged. About half near the sea (251), half in the streets (237). Middle gap 18 m.
- **Types:**
  1. **Orange-red square steel bucket** that hangs between two short posts and tips, wider at the top: 0.35 m wide, 0.42 m high, top at 0.65 m (measured, 520507695644326). Used at 28 May and in side streets.
  2. **Oval seaside bin:** two pale stone-chip side shells, dark red-brown wood slats, black roof: 1.1 m high, 0.9 m wide (measured, 1141206249679071).
  3. Black-grey metal box or round bin on walking streets, 0.9 m high (guess).
  4. Yard container: open steel box with lids, dark grey-green, 1.1 m high, 1.2 m wide (guess from a man, 117699070339741). Only one seen, mostly hidden. Weak.
  5. Small grey concrete urn on a side street, 0.6 m high (guess, 2280562185407360).
- **Colours:** type 1 sampled 123,68,52 and 177,117,113 (faded), use 185,75,50 with pink-faded patches. Type 2 shell use 225,218,195, wood 125,65,50.
- **Wear:** type 1 dented, paint faded to pink, rust at the bottom edge, stain on the paving below.
- **Photos** `bins/`: `1351178545250394` type 1 close. `520507695644326` type 1 whole. `771886327033711` type 1 set on the ground by a tree. `1808176816009028` type 2 in sun. `1141206249679071` type 2 beside a walking man, used for its size. `1145140329295220` type 3 at a bus stop. `117699070339741` type 4. `2280562185407360` type 5.
- **Must have:** type 1 in streets, type 2 by the sea. Never the other way round.
- **Leave out:** big heaps of rubbish: not seen in the centre.

## A17. Benches

- **Where:** 688 recognised, 627 merged: 453 in streets and squares, 216 near the sea.
- **Types:** (1) park bench: curled black cast iron legs and arms, dark red-brown slats, curved back. (2) simpler version, thin curved legs, no arms. (3) seaside: long white stone-chip seat on round feet. (4) Nizami street: design bench, steel ring in the middle, slatted wings to both sides.
- **Sizes:** type 1 and 2: 1.8 m long, seat 0.45 m, back 0.85 m (standard furniture, length guess). Type 3: 2.2 m (guess). Type 4: 2.6 m long, 1.0 m high (guess).
- **Colours:** wood use 95,50,42 (sampled in shade 34,22,28). Iron 28,35,35.
- **Wear:** varnish gone on the front slat, white scratches, paint thick in the scrolls.
- **Photos** `benches/`: `942225203218826` type 2 close. `1342533852813496` type 1 from the side. `300788178094737` type 1 in a park row. `782409315811076` type 3. `955943611636669` type 4.
- **Must have:** type 1.
- **Leave out:** benches on narrow streets: they stand in parks and squares.

## A18. Light poles with cables

- **Where:** low-house quarters: north-west of the box (lat 40.376-40.385, lon 49.826-49.838) and the streets north of the station. 431 recognised as cable poles, but the robot also counts seaside lamps there, so treat the number as too high. All poles of any kind: 6,659.
- **Types:** (1) dark, tarred round wood, tied with wire to a short square concrete stump. (2) square grey concrete, narrower at the top. (3) reused steel pipe.
- **Sizes:** 7.5-8.5 m above ground, wood 0.2 m thick, stump 1.5-2.5 m high, 0.2 m square, concrete 0.17 m at the top and 0.25 m at the foot (standard Soviet pole 9.5 m long, less the part in the ground).
- **Cables:** 4-6 thin lines on white cup insulators, plus thick black bundles that sag 0.5-1 m, and single wires to each house at 4-6 m. Small lamps hang on a wire over the middle of the street in some lanes.
- **Colours:** wood 45,38,33. Concrete 140,138,132. Cable 20,20,20. Insulator 225,225,220.
- **Wear:** poles lean 2-8 degrees, wire bands, torn paper, cable loops left hanging.
- **Photos** `poles-and-cables/`: `458947878545766` wood on concrete stump, close. `4520751117939621` pole and wires at a corner. `624875732246514` row along a lane. `315079656644964` hanging street lamps, pipes, dishes. `523742895301111` old pole with many cross-arms.
- **Must have:** the wood pole wired to a concrete stump, and the messy web over the lane.
- **Leave out:** cables over the main avenues. There the sky is clean, except a few single lines.

## A19. Junction box

- **Where:** 106 recognised, 104 merged.
- **Types:** (1) grey steel cabinet hung on a pole: 0.9 m high, 0.5 m wide, 0.3 m deep, lower edge 0.65 m above ground (measured, 1314989378901613). (2) grey-white electric box on a house wall, 0.6-0.8 m, at 1.8-2.5 m, with a fan of cables out of its bottom.
- **Colours:** sampled 78,77,81, use 125,125,122. Wall type 165,163,155.
- **Wear:** tag scribbles, torn stickers, rust along the lower edge, dents.
- **Photos** `junction-box/`: `1314989378901613` type 1. `458947878545766` type 2 with cable mess. `3751711791623652` type 2 on a yard wall.
- **Must have:** cables coming out of the bottom in the open.
- **Leave out:** readable phone numbers.

## A20. Manhole lids and street drain

- **Where:** lids 329 recognised, 297 merged: 220 in streets, 61 in the Old City. Drains 26. Real numbers are surely higher, they are hard to see.
- **Lids:** round cast iron with a grid of small squares or rings, in a broad round frame. Lid 0.6-0.65 m, frame 0.85 m (standard GOST 3634; measured 0.87 m in 1418578055160321). Old City and new paving also have square lids 0.8 x 0.8 m.
- **Drains:** (1) single grate at the kerb, about 0.4 x 0.6 m, 8-10 bars (measured width, length guess). (2) long line drain along the avenue, 0.3 m wide.
- **Colours:** iron worn by tyres use 120,112,102 (sampled 132,122,111), in the holes 45,42,40.
- **Wear:** rubbed bright in the wheel line. Asphalt round it patched darker, cracked, 1-3 cm lower or higher.
- **Photos** `manholes-and-drains/`: `1418578055160321` lid close. `840893559857978` grate at a kerb with yellow line. `1070093226817806` line drain. `259052259301002` square lid in stone paving. `4148610378776190` round lid in cobbles.
- **Must have:** dark repair patch round the lid.
- **Leave out:** writing on lids: not readable in the photos.

## A21. Kiosk

- **Where:** metro exits and squares. No count in the data, the open map lists none. Seen at 4 places.
- **Shape:** black-green metal and glass box in old style, corner posts, small dome or hipped roof with a point, a dark green awning over the window. Racks with papers and snacks stand outside.
- **Sizes:** 2.2 m wide, 2.2-2.5 m deep, wall 2.6 m, top of the dome 3.4 m (measured height, 490193635451758, others guess).
- **Colours:** frame use 22,28,28. Awning 20,60,50. Lit pictures of old Baku in the side panels, cyan-grey.
- **Wear:** dusty roof, scratched lower panels, a water bottle crate beside the door.
- **Photos** `kiosk/`: `548648839854203` front (photo is tilted). `491725905346300` window and racks. `490193635451758` whole outline with dome, right edge.
- **Must have:** dome with point.
- **Leave out:** product brands, newspaper names.

## A22. Glass arch metro entrance

- **Where:** at the walking street by Sahil station (lat 40.3738, lon 49.8424). Two arches seen there. Not seen at other stations in the box.
- **Shape:** a glass tube cut open at both ends, over the stairs. 8-9 round steel ribs, curved clear glass between them, thin X rods for strength. It leans, higher at the mouth. Dark granite base and platform one step up.
- **Sizes:** mouth about 6 m wide (measured against people, 496528108158650), 4 m high, 10-12 m long (guess). Rib 0.2 m thick. Granite base 0.8 m high. Platform step 0.25 m.
- **Colours:** rib use 100,100,105 (sampled 86,79,86). Glass nearly clear, a little grey-green, dusty. Granite 45,45,48.
- **Wear:** dust and hand marks up to 1.8 m.
- **Photos** `metro-arch/`: `496528108158650` mouth with people. `484570749549070` from the side, with the fish-scale paving.
- **Must have:** round ribs, and the fish-scale paving round it.
- **Leave out:** people's faces.

## A23. Metro "M" sign

- **Seen once,** as a flat dark letter M of about 1 m on the pale stone pillar of the big 28 May entrance roof: `target/photos/may28.jpg` (already in the repo, its author is not noted). Two bent legs with a pointed middle, no ring round it.
- A free-standing red M on a post was **not seen** in these photos. The one "metro" point in the data had no usable photo. Do not invent one: use the wall letter.
- The 28 May roof itself: a wide upside-down stone wedge, use 190,178,155.

## A24. Taxi signs

- **Where:** in front of stations and along the square. No count of roof signs.
- **Types on the roof:** (1) small white box with red letters, whole width of a hand, common on older silver saloons and estates. (2) small yellow box or wedge. Size 0.35-0.5 m wide, 0.12 m high (guess).
- **Taxi cars:** any car with a roof box. Dark purple London-type cabs (use 60,45,65), seen 2015. White or yellow small cars, such as the boxy yellow saloon in 171720141499805.
- A sign for a taxi rank was **not seen**.
- **Photos** `taxi/`: `833190600967817` type 1 on a silver estate car. `1186521775144263` type 2 on a white saloon. `2329920470477506` type 1 from close above, 2019. `490193635451758` purple cab. `171720141499805` yellow taxi with a black-on-yellow roof sign.
- **Must have:** older cars with a stuck-on roof box.
- **Leave out:** firm names and phone numbers.


---

# B. House fronts

How many of each: not counted from photos. The house list in `mapdata/` holds floor numbers and is the better source.

**Shared by all old fronts**
- **Stone:** Absheron limestone, sawn, in warm yellow-grey. Fine front blocks 0.5-0.6 x 0.25-0.3 m (guess). Rough side and yard walls: 0.39 x 0.19 m blocks (standard), open joints.
- **Air coolers:** white box 0.8 x 0.55 x 0.3 m (standard), on two brackets, a white pipe and a rust-brown drip line of 1-3 m under it. Old window units stick 0.4 m out of the window. On lived-in fronts put one unit for each one or two windows. In a few shop streets the ground unit has its own stone box with a small grille (460038068443231).
- **Down pipes:** round, 0.12 m, pale zinc or white, bent foot at the pavement.
- **Dirt:** dark grey under ledges, balconies and window sills, in long tongues. Darkest band is the lowest 0.5-1 m, with splash dirt. Sunny flat walls stay pale. Under the roof edge runs a dark band.

## B1. Soviet stone house, 4-5 floors

- **Where:** Bulbul and Azadliq side streets, streets round 28 May, Rashid Behbudov.
- **Sizes:** bay 3.0-3.4 m, floor 3.1-3.3 m, window 1.3 x 1.6 m, sill at 0.9 m (guess, checked roughly against the small 4x4 in 2190872541406592). Ground floor with shops 3.8-4.2 m.
- **Balcony:** thin concrete or stone slab 2.4-3 m long, 0.9-1.1 m deep, thin iron rail with diamonds or bars, one stack in each second or third bay. Closed in by the owners: white plastic windows, older wood frames, sheet metal painted grey, each floor different. About half are closed on side streets, few on main streets (by eye).
- **Ground floor:** shops with arches or flat glass, sign band over each, steps of 2-4 treads because of the slope. Barred basement windows 0.9 x 0.4 m at the pavement.
- **Top:** thin stone ledge, or a row of small blocks like teeth. Low slope tin roof, mostly unseen. Aerials.
- **Hangs on the wall:** coolers, dishes 0.6-1.2 m on balcony corners, washing under the balcony rail, black cables under the ledge, plastic roof sheets over top balconies.
- **Colours:** stone sampled 116,102,86 under cloud, use 190,168,135. Repainted fronts pale yellow 215,195,150. Closed balcony grey 150,152,150.
- **Photos** `house-soviet-stone/`: `371575717490426` main-street front with arches, long row. `333615204762467` side street full of closed balconies and dishes. `313462723509406` sheet-metal balconies over shops. `2190872541406592` clean 2025 front with rails and coolers. `957681981672196` back row with every balcony different.
- **Must have:** no two closed balconies the same.
- **Leave out:** shop names.

## B2. Soviet flats, 9 floors

- **Where:** few in the box, mostly at the north edge (lat above 40.383). The type seen most is grey concrete with yellow end parts. **True Soviet panels with open joints between plates were hardly seen, so this sheet is about the grey type.**
- **Sizes:** bay 3.0-3.6 m, floor 2.8-3.0 m (standard), window 1.5 x 1.5 m (measured against floor height, 209074474058326). 9-10 floors, 27-30 m high.
- **Balcony:** long, 5.5 m, with **rounded ends**, solid concrete front 1.1 m high (measured). About two of three closed with white frames in many small panes (by eye).
- **Ground floor:** flats or small shops built out by 2-4 m, iron grilles, bank machine, half-basement.
- **Top:** flat, small lift houses, aerials.
- **Hangs:** coolers beside most windows, dishes, washing in colours along the balconies, cables hanging free from floor to floor.
- **Colours:** grey sampled 147,148,153, use 158,158,160. Yellow plaster sampled 194,174,151, use 215,190,140.
- **Dirt:** dark run lines from each balcony edge, patches of lighter repair, dark top edge.
- **Photos** `house-soviet-9/`: `209074474058326` whole front, best photo. `114187520708339` rounded corner balconies close, with shop floor. `3830688083896407` long row on a wide road, 2025.
- **Must have:** rounded balcony fronts, washing.
- **Leave out:** bright new cladding.

## B3. New beige tower, 12-20 floors

- **Where:** everywhere above the older houses. The skyline mark of Baku after the Flame Towers.
- **Sizes:** floor 3.2-3.3 m, bay 3.6-4 m, window 1.6 x 1.7 m, often to the floor at balconies (guess). Tower 22-28 m wide, 45-70 m high.
- **Balcony:** half-round or shallow curved, 3-4 m wide, 1.2 m deep, stacked on all floors like ribs. White or beige solid front or stone posts. Mostly open on dear towers, partly glazed on others.
- **Ground floor:** 1-3 floors of big arches or glass for shops, a wider base than the tower. Some stand empty.
- **Top:** steps back over 2-4 floors, small dome, red tin roof, or a curved crown.
- **Hangs:** coolers in or beside the balconies in neat lines. No gas pipes, few dishes.
- **Colours:** stone face sampled 148,124,95 to 174,149,117, use 205,180,140. White type use 215,215,212, with grey-blue glass strips 60,95,130. Red roof 130,45,50.
- **Dirt:** little. Light grey run lines under the balcony edges, dust on ledges.
- **Unfinished ones:** raw grey concrete frame with red-brown block walls and a yellow crane. Seen often in 2015, a few still in 2025.
- **Photos** `house-new-tower/`: `223770712882410` stacked round balconies. `807546653491971` same tower whole, with cars for scale (photo tint is green). `1417420661984158` white curved type. `767853960762008` towers with red roof and stepped top. `949814273996754` half-round balconies, 2025.
- **Must have:** curved balconies in a stack, in beige.
- **Leave out:** glass curtain walls (that is B6).

## B4. Low yard house, 1-2 floors

- **Where:** north-west quarter (lat 40.376-40.385, lon 49.826-49.838), and north of the station.
- **Sizes:** old street type: ground floor 3.8-4.2 m, window 1.1 x 2.2 m, sill 0.9 m, bay 2.6-3 m (guess against the walker in 315079656644964). Self-built type: floor 2.7-3 m, doors 0.9 x 2 m, window 1 x 1.2 m.
- **Upper floor:** wooden or sheet-metal glazed box hanging 1-1.5 m over the pavement, on iron struts. Grey-white, pale blue or dark brown wood.
- **Ground floor:** doors straight on the street, 1-5 steps, steel garage door, iron window bars, corner shop with awning.
- **Top:** flat tar roof with a low wall, or grey wavy sheets sticking out 0.3-0.5 m. Water tanks, dishes, chimneys.
- **Pipes:** **yellow or grey gas pipe**, 0.05-0.1 m, outside along the wall at 2.5-4 m, going up and over each gate like a square arch. Yellow gas meter box 0.35 m by the door. Loops of black cable.
- **Colours:** whitewash use 205,200,188 with bare patches 130,105,80. Yellow plaster 200,170,110. Pale green 175,205,180. Blue door 60,120,175. Bare block wall sampled 117,98,74, use 165,140,105. Gas pipe sampled 144,117,71, use 205,165,50.
- **Dirt:** the dirtiest type. Plaster has fallen off up to 1-1.5 m, black damp at the bottom, scribbles, torn paper.
- **Photos** `house-yard/`: `296239418624600` whitewash, blue door, pipe, tower behind. `4520751117939621` corner with hanging glazed boxes. `173194864674653` bare block side wall and wooden boxes. `315079656644964` old stone street type with pipes and dishes. `3751711791623652` garage doors and awnings. `318073739863791` yellow pipe over a lane.
- **Must have:** outside gas pipe with its arch over the gate, and the hanging glazed box.
- **Leave out:** ruins with no roof. People live here.

## B5. Stalin-time and older rich stone, 4-7 floors

- **Where:** Nizami, Neftchilar avenue, Istiglaliyyat, 28 May street, round Fountain Square. The older oil-boom houses (2-4 floors, before 1920) share these parts, with more carving.
- **Sizes:** floor 3.8-4.2 m, ground floor 4.5-5 m, bay 3.6-3.8 m (measured, weak, 2009226705881803). Window 1.2 x 2.2 m. Shop opening 1.4 x 2.9 m (measured against a man, 297373761958586).
- **Balcony:** thick stone slab on two carved brackets, 2-3 m long, 1 m deep, black iron rail with curls or a fat stone post rail. Mostly open. Some top floors have a row of arches as a deep gallery.
- **Ground floor:** deep grooved stone, arches or tall flat shop windows, steps, dark wood doors. Blue house number plate, round or oblong, at 3 m.
- **Top:** heavy ledge 0.6-0.8 m out with small blocks under it, stone rail, corner towers. Some have a grey tin mansard roof with small windows.
- **Hangs:** coolers, one for each second window on side streets, few on the cleaned main fronts.
- **Colours:** sampled 151,142,134 to 174,166,155 under cloud, sunlit use 214,196,160. Cleaned fronts paler: 225,210,180. Iron 30,30,32.
- **Dirt:** many main fronts were cleaned, so only soft grey in the carving. Uncleaned ones are brown-black under each ledge.
- **Photos** `house-stalin/`: `484489409462729` straight front with grooves, rails and shops. `484570749549070` rich front with galleries. `466760801102799` long street view. `297373761958586` shop floor with people. `2009226705881803` plain corner house. `1186521775144263` balcony row in sun.
- **Must have:** grooved ground floor, carved brackets, black rails.
- **Leave out:** portraits on fronts.

## B6. Glass office

- **Where:** single buildings on wide roads and squares.
- **Sizes:** floor 3.8-4 m (guess). Glass pane 1.4 x 1.8 m (guess). Metal plate 1.4 x 0.9 m (measured against the guard, 522404022112698). 6-20 floors.
- **Front:** flat glass wall in blue or green, broad white or grey metal bands between groups of floors, grey metal plates on the closed parts. Entrance roof of glass on white posts.
- **Ground floor:** stone or metal base 4-6 m high, garage door, small square planters, barrier at the car park.
- **Top:** straight edge, or the metal band folds over.
- **Hangs:** nothing.
- **Colours:** blue glass sampled 33,61,84. Green glass use 95,165,165. Metal plate use 178,175,172. Band 225,226,226.
- **Dirt:** thin dust, rain marks. It mirrors the beige houses: make it reflect.
- **Photos** `house-glass/`: `1417420661984158` blue glass with white bands. `486847522553872` green glass and grey plates. `522404022112698` base with plates and garage, close. `1070093226817806` dark box office across the avenue.
- **Must have:** beige houses mirrored in it.
- **Leave out:** company names.

---

# C. Parked cars

**How it was counted.** By eye, once, by one reader, in two photo sets spread over the box. 2019 or later: 164 cars in 35 photos. 2014-2015: 155 cars in 24 photos (one of them, with 5 cars, is from 2017). Cars too far away to name were left out. The photos could not always show if a car stood or drove, so **both are in the count**, perhaps one in four of the newer set was moving (by eye). Read each share as plus or minus 5 points.

| # | Kind, in shape words | 2019-2026 | 2014-2015 | Length |
|---|---|---|---|---|
| 1 | Modern mid-size saloon, smooth, high boot | 86 = 52% | 68 = 44% | 4.5-4.8 m |
| 2 | Modern crossover, tall and rounded | 24 = 15% | 17 = 11% | 4.4-4.7 m |
| 3 | Big square off-roader, spare wheel or high bonnet | 13 = 8% | 9 = 6% | 4.8-5.0 m |
| 4 | Van, minibus, small truck, pick-up | 9 = 5% | 11 = 7% | 4.8-6 m |
| 5 | Boxy German saloon or estate of the 1980s-90s | 8 = 5% | 14 = 9% | 4.4-4.8 m |
| 6 | Small hatchback or small people carrier | 8 = 5% | 10 = 6% | 3.6-4.2 m |
| 7 | Rounder big German saloon, about 1996-2009, round lamps | 7 = 4% | 14 = 9% | 4.8 m |
| 8 | Boxy Soviet saloon or estate | 4 = 2% | 7 = 5% | 4.1 m |
| 9 | Cheap small saloon of the 1990s-2000s | 4 = 2% | 4 = 3% | 4.3-4.5 m |
| 10 | Small boxy Soviet 4x4 | 1 = 1% | 1 = 1% | 3.7 m |

- **For the game:** the boxy Soviet car is rarer than people think in the centre. In the yard streets use two or three times its share. For the feeling of Baku, put one Soviet car and one old German saloon in each row of ten.
- **Colours (by eye, not counted one by one):** white about 40%, black and very dark about 30%, silver and grey about 25%, the rest 5%: dark red, dark blue, light blue. Use white 232,232,228, black 22,23,26, silver 165,167,168, dark red 95,25,32, Soviet blue 80,140,160. White is stronger in the newer photos.
- **Dirt:** fine yellow-grey dust, thick on the lower doors, the back and the wheel arches in winter 2015 (use 150,138,118 at 20-40%). In summer mostly clean and shiny. Old cars: dull paint, one door in another tone, rust at the arches.
- **How they stand:**
  - Along the kerb: most streets. Right under no-stopping signs too.
  - At an angle, front to the kerb, 45-60 degrees: Azadliq side, wide old streets (911340176107998, 238820581351627).
  - Two wheels or the front on the pavement: narrow streets and yards. Common in the yard quarter, not seen on the cleaned main streets.
  - Second row beside the parked cars: seen on 28 May and Bulbul side streets.
  - Loose crowd on squares, rows with no lines: 28 May square.
- **Distance:** along the kerb 0.4-0.8 m between bumpers. At an angle 0.5-0.7 m between sides. Wheels 0.1-0.3 m from the kerb (all guess, by eye). A free gap of one car in each 8-10 places.
- **Photos** `parked-cars/`: `911340176107998` old cars at an angle. `313462723509406` second row, dust. `4520751117939621` yard mix with a tiny blue car. `1603071863219500` 1990s cars along a kerb. `220582579516045` newer row, 2019. `29033854616294744` Old City square, newest. `2190872541406592` white boxy 4x4, 2025. `4050750361680076` crowd on the square from above.
- **Must have:** white, white, black, silver, white. And dark back windows.
- **Leave out:** badges, plates, taxi firm names.

---

# D. Trees near roads

**Limits.** Kinds are judged from bark, shape and leaf in photos. No list with kinds exists: the open map has 556 trees in the box, almost none with a kind. The order is by eye, not counted. Heights and crowns are guesses against lamps (7.5 m) and floors, except where "measured" is said.

| # | Kind | Height | Crown | Trunk | In the photos |
|---|---|---|---|---|---|
| 1 | Plane tree | 12-18 m, young 7-9 m | 7-10 m | 0.3-0.6 m, patchy cream, grey and brown | bare Dec-Mar with small hanging balls, full green May-July |
| 2 | Eldar pine | 8-12 m | 6-8 m, flat cloud on top | 0.3-0.4 m, leaning, bare up to 3-4 m, red-grey | green all year, dark |
| 3 | Dark-barked street tree with feather leaves, dry bunches in winter. Ash or tree-of-heaven, kind not sure | 7-12 m | 5-8 m | 0.3 m, first fork at 3.3 m (measured, 1391316891235986), nearly black | bare in winter with brown bunches, light green in summer |
| 4 | Cut-back tree with knobs, wide low branches. Mulberry or elm, kind not sure | 5-8 m | 6-9 m | 0.35-0.5 m, black-brown, often **whitewashed to 1 m** | bare in winter |
| 5 | Cypress and dark cedar-like evergreens | 8-14 m | 1.5-5 m | hidden or 0.3 m | green all year, nearly black |
| 6 | Olive and evergreen oak-like small trees | 4-6 m | 3-5 m | several thin stems | grey-green all year |

Also seen: low magnolias, palms in squares, thin white poplars, pink oleander on road strips (2025), ivy up old trunks.

- **Colours:** plane bark cream 200,185,150, grey 130,114,92 (sampled), brown 110,85,62. Plane leaf sampled 76,86,45, use 95,125,50. Pine use 45,62,42. Black bark 48,42,38. Olive leaf 120,130,100. Whitewash 215,212,200.
- **Foot of the tree:**
  - Main streets: square pit 1.2-1.4 m with a dark stone edge 0.15-0.2 m high, bare soil (466760801102799).
  - Older streets: hole in the paving, flush, brown soil, sunken (1391316891235986).
  - Middle strips: pale sandy soil with small young shrubs, stone kerb (311543320474760).
  - Parks: grass and a low clipped hedge 0.4-0.6 m.
- **Spacing:** 5-8 m in a row on the pavement, 1 m from the kerb (guess).
- **Photos** `trees/`: `253743549769720` plane row with bark. `466760801102799` plane and its pit. `558173635172080` planes in summer. `311543320474760` pines on a strip. `525174751838808` umbrella pine. `1391316891235986` dark street tree. `303110841374580` its winter bunches. `171041504828012` feather-leaf tree in summer. `2953612264916079` cut-back trees with whitewash. `955943611636669` dark evergreen row on Nizami. `2140144473251246` small many-stem trees at the sea.
- **Must have:** plane trees with patchy bark in the centre, leaning pines on road strips.
- **Leave out:** neat round crowns all the same size.

---

# What was not found or is weak

- **Not seen:** chains between bollards, a free-standing metro M, a taxi rank sign, the front face of a stop sign, push buttons at crossings.
- **Weak:** yard rubbish container (one, half hidden), Soviet panel house with open joints, two-arm lamp height (wide lens), all sizes marked guess.
- **Old photos:** kiosks, orange bins, poster columns and purple cabs were seen in 2015 photos (poster column also 2019). Whether they still stand in 2026 is unknown.
