# Baku Yacht Club

A pier of 206 m from the seaside boulevard, at its end a round house of dark glass with two low wings, behind it a long arm that shelters the boats. The model shows it as photographed in **September 2014**, the newest photograph found
that shows more than a speck, with details from closer photographs of about 2011 and December 2010. Made from code: `shape.py` is the place as numbers, `club.py` builds it, `textures.py` the pictures, `view.py` the eyes for the test
pictures, `check.py` the proof, `lines.json` the outer lines it holds. Shared code is in `../kit`. Sources and licences: `SOURCES.md`.

| File | Triangles | Materials | MB | Build |
| --- | --- | --- | --- | --- |
| `YachtClub.glb` | 103,149 | 10 | 11.2 | 7 s |
| `YachtClubHit.glb` | 540 | | 0.04 | closed bodies: pier, head, arm, landing stages, houses, stair; under the decks it is closed, no boat fits through |

```
nice blender -b --factory-startup -P textures.py
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=/tmp/baku/YachtClub.glb
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- /tmp/baku/YachtClub.glb hit=/tmp/baku/YachtClubHit.glb
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P view.py -- /tmp/baku/YachtClub.glb /tmp/pictures p14 p12 n10 street pier front boats sea above top under sky=<some .hdr>
```

`gpu=OPTIX` and `quick` are for trials. Glass, concrete, rust and white paint borrow the pictures of `../bay-pier`.

## Not the house the old photographs show

Until about 2009 there stood a white house of three storeys with a red roof and a small round watch tower (photographs of 2005 and 2008). In March 2010 it was being rebuilt: a drum of dark glass round the old frame. By December 2010 the
drum was finished, by 2014 there was a new low hall at the south end as well. Most pictures on the web still show the white one. The model is the new one.

## Place

| | First guess | Now | From |
| --- | --- | --- | --- |
| at | -201.5, -887.7, -29.0 | -201.5, -887.7, **-24.6** | OpenStreetMap ways 299177305, 299177306 and 164613152 |
| turn | 180 | **0** | here x is east and y is north, so nothing has to be turned. The flat front with the stair looks to compass 277, along the pier to the shore |

- **Zero is the top of the deck, in the axis of the round house.** The deck lies **4.4 m above the water of the game** (-29.0). It was 2.45 m above the water in 2005 (measured against the house); the Caspian stood near -27.0 m then and has fallen
  since. If the game changes its water, leave the deck where it is.
- **The walkway meets the quay at x -228.3, between y 25.5 and y 44.4** (19 m wide), at height 0, so at -24.6 in the game. The kerb stands 14 cm above the deck. If the walk by the sea is higher there, a ramp of a few metres on the land side is
  the way; the model ends flush with the quay wall.
- Piles go down to -8.6: 4.2 m under the water.
- Replaces OpenStreetMap ways 299177305 and 299177306, and the pier way 164613152 if the map draws it.

## How the sizes were found

The camera of 2014 was solved: 948 m away on the hill in the west-north-west, 51.6 m above the deck, focal length 18,030 points. Eleven places in the picture fit to 6 points, most to 2. The outlines are those of the street map; it gives the
round house 14.35 m, the photographs 13.3 m for the glass. A second photograph from the promenade (about 2011) and a night picture from the north (2010) give the heights again; the values are the middle of all three.

| What | Size |
| --- | --- |
| Pier | 206 m long, 19 to 17 m wide |
| Arm behind the house | 290 m long, 5.4 m wide, in three straight parts |
| Landing stages | seven off the pier, 28 to 136 m long, 2.0 m under the deck. ESTIMATED: they lay about 0.9 m above the water in 2010 |
| Round house | 26.6 m across, 16.2 m high, mast to 25.4 m |
| Flat front | 14.2 m wide, with a niche of 9 m; landings of the stair at 4.5, 6.75, 9.0 and 11.55 m |
| Wings | 6.9 m high, two storeys, joined by a low ring behind the round house |
| Low hall | 3.75 m high, from the south wing to the south edge |

## Lamps

`Light` is the glass of all lamps: floods on the rim of the roof and along the rails of the wings, lamp posts on the pier, floods under the two light arches, small posts on the landing stages. It carries a weak light of its own
(`emissiveFactor`); the game sets its strength at night. In December 2010 the lamps were cold white to violet. The big white sail of lamps on the roof in that picture was for New Year and is left out.

## Colour

Compared as numbers in linear light with the photograph of about 2011 (from the promenade, even grey sky), the sky behind set to 1:

| | Photograph | Model |
| --- | --- | --- |
| Band at the edge of the roof | .17 .18 .31 | .16 .18 .28 |
| Glass, left | .06 .10 .15 | .05 .09 .12 |
| Glass, right | .04 .10 .15 | .07 .16 .22 |
| Cheek of the niche | .12 .12 .19 | .12 .15 .23 |

So the cladding is a real blue violet and not grey, and the glass is dark.

## What the map needs, within 60 m

Metres of the model (x east, y north). Forms from OpenStreetMap, looks from the photographs.

- **Water** all round the pier. Nothing else stands within 60 m of the house.
- **Quay** at x -228: a wall, on it a walk of pale smooth slabs with a stone balustrade of posts and steel rails (about 2011). Keep the balustrade open between y 25.5 and 44.4.
- **Walk by the sea** (way 1069072833 and its neighbours) runs from (-162, 236) towards (-230, 45) and on to the south; a service road ends at (-264, -307).
- **Trees** behind the walk: pines and planes from x -245 to the west.
- **Boats**: the model has three plain ones (a sailing boat, a motor boat of 12 m, a small one). In 2010 to 2014 some thirty lay there, two of them of 40 m, and two old white ships on the north side of the pier at about x -40 to -110. There is free room
  for more: between the landing stages, 8 m from each, water line at -4.4.

| Ground at the quay | Height above the deck | How sure |
| --- | --- | --- |
| (-229, 45) and (-229, 25), both sides of the walkway | 0 | the deck runs level onto the quay in 2014 |
| (-229, 70), (-229, 0), (-232, -40) | 0 to 0.5 | guess |
| (-245, 35), walk behind the balustrade | 0.5 to 2.5 | the photographer of 2011 stood 4 to 5 m above the deck with the eye |
| (-245, -20), (-250, 80) | 1 to 2.5 | guess |

## Left out, changed, guessed

- No names, no flags, no makes of boats, no New Year lights. The two old ships and the large yachts are not in the model.
- The back of the house, towards the open sea, is in no photograph of the new state. The glass drum and the bands of the wings simply go on; the low ring there follows the street map.
- The low hall is seen from the west only. Its east side follows the edge of the deck in the street map.
- Landing stages, timber fenders and piles follow 2005 and 2010. How the arm looks close by is not known.
- The two light arches of about 2011 are there in 2014 as well; lamp posts are those of 2005 to 2010.
- The inside of the glass is closed; the doors are shut.

## What still differs from the photographs

- Curtains, plants and tables behind the glass are only hinted at.
- The deck has more patches, puddles and parked cars in truth.
- The stair in the niche has small side flights on both sides in truth; the model has the one on the right.

## Proof

Checked with `check.py`: all checks pass, two builds give the same files.

A copy with piles that end 2.2 m under the water fails, as it should:

```
FAIL piles down to -6.60 m, at least 4 m under the water at -4.4
FAIL about 0 piles stand in the water (at least 150)
```
