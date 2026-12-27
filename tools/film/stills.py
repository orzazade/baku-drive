"""Photos of famous places for the project's page: python3 tools/film/stills.py writes target/film/shots/g_<name>.json, tools/film/take.zsh films them (a fifth of a second each)."""
import json, os
import shots
from shots import RISE, SET, shot
def still(name, eye, to, wide, sun): shot('g_' + name, 0.2, [[0, *eye, *to, wide], [1, *eye, *to, wide]], sun=sun, warm=14)
still('government', (772, 278, -10.5), (863, 421, 10), 74, SET)
still('oldcity', (-340, -666, 17), (-764, -389, 10), 48, RISE)
still('deniz', (-600, -1500, -21), (-432, -1305, -8), 62, RISE)
still('funicular', (-668, -1030, 16), (-1200, -1180, 66), 56, RISE)
if __name__ == '__main__':
    os.makedirs(shots.OUT, exist_ok=True)
    for name, s in shots.SHOTS.items():
        if name.startswith('g_'): json.dump(s, open('%s/%s.json' % (shots.OUT, name), 'w'), indent=1); print(name, end=' ')
