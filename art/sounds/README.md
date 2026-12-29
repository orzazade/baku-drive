# Sounds of breaking and crashing

Real recordings, mixed by `tools/sounds.py` into `unreal/Content/Sounds` (46 short sounds of 10 kinds, the car and the other cars; not in git). All sources are CC0: free for everything, no name needed. Looked up 25 Dec 2026.

| Files in `source/` | From | Licence as written there |
|---|---|---|
| `crack*`, `impactwood*` | "35 wooden cracks/hits/destructions", Independent.nu, https://opengameart.org/content/35-wooden-crackshitsdestructions | CC0 |
| `wood_*`, `metal_hit_*`, `metal_sheet_*`, `metal_falling_*`, `metal_slam_*` | "100 CC0 metal and wood SFX", rubberduck, https://opengameart.org/content/100-cc0-metal-and-wood-sfx | CC0 |
| `glass_*`, `slam_*` | "100 CC0 SFX", rubberduck, https://opengameart.org/content/100-cc0-sfx | CC0 |
| `0148` glass burst, `0387` a mirror explodes, `0771` broken glass, `1121` broken Christmas ball, `1299`, `1300`, `1301` twigs, `1771` to `1778` falling steel bars | Joseph Sardin, https://bigsoundbank.com (the number is the number of the sound) | "License CC0 (public domain): Free and royalty-free" |
| `engine1` to `engine5` | "Racing car engine sound loops", domasx2, https://opengameart.org/content/racing-car-engine-sound-loops | CC0 |
| `0534` AC Cobra 427, its idle; `2368` to `2371` screeching tires | Joseph Sardin, https://bigsoundbank.com | CC0 |
| `headon` the hit of a car crash, from 2.06 s on ("Head-On Car Crash 01"; made by a computer, not recorded; the maker chose it by ear) | SFXMint, https://sfxmint.com/sounds/car-crash-01 | CC0 |
| `2987` a car passes with 50 km/h; `0257`, `0258`, `0260`, `3506` car horns | Joseph Sardin, https://bigsoundbank.com | CC0 |

Nobody who can hear has judged them yet when this was written. The engine is the idle of a real V8 and five loops at rising speed, mixed and stretched to what the motor does (`BakuCarSound.cpp`); only wind and road are made from numbers. The kinds: tree, bush, lamp, sign, plank, box, stone, glass, bump (car against a wall, soft), crash (hard).

The other cars (`BakuTrafficSound.cpp`): two seconds of the car that passes, round and round, for each of the five nearest ones; louder and higher with their speed, softer with the distance, left and right, higher when it comes and lower when it goes. Each car has its own horn.

## Sounds of the city

Ten long sounds that repeat without a seam (streets by day and by night, sea, wind, park, crickets, people, tea house, fountain, underpass) and short ones (steps, gulls, crows, cats, dogs, car doors, telephones). They come from the open repo `baku-buildings`, folder `sounds`; its `SOURCES.md` names every recording with its author and licence (CC0 1.0 or Public Domain Mark 1.0). `python3 tools/sounds.py city` puts them into `unreal/Content/Sounds`, `BakuAir.cpp` plays them, each as loud as the place asks for.
