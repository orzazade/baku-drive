"""Draws the only picture of its own the caravanserai needs: the lettering of the board over the way in and the round number plate.
nice blender -b --factory-startup --python-exit-code 1 -P textures.py"""
import os, sys
import numpy as np
import bpy
here = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(here, 'textures')
W, H = 1024, 512
STROKES = {'K': [[(0, 0), (0, 1)], [(.62, 1), (0, .42)], [(.18, .58), (.66, 0)]], 'A': [[(0, 0), (.34, 1), (.68, 0)], [(.13, .36), (.55, .36)]], 'R': [[(0, 0), (0, 1), (.42, 1), (.60, .84), (.60, .66), (.42, .50), (0, .50)], [(.30, .50), (.64, 0)]],
    'V': [[(0, 1), (.34, 0), (.68, 1)]], 'N': [[(0, 0), (0, 1), (.62, 0), (.62, 1)]], 'S': [[(.60, .84), (.46, 1), (.16, 1), (.02, .84), (.02, .66), (.16, .53), (.46, .47), (.60, .34), (.60, .16), (.46, 0), (.16, 0), (.0, .16)]], '1': [[(.0, .74), (.26, 1), (.26, 0)]], '2': [[(.02, .78), (.16, 1), (.44, 1), (.58, .82), (.56, .60), (0, 0), (.62, 0)]]}
y, x = np.mgrid[:H, :W]; x, y = (x + .5)/W, (y + .5)/H/2                       # x 0..1, y 0..0.5, downwards


def word(text, x0, y0, high, thick):
    """How far each spot lies inside the strokes of a word, 0..1."""
    best = np.full(x.shape, 9.); u = x0
    for ch in text:
        for s in STROKES[ch]:
            for a, b in zip(s[:-1], s[1:]):
                p, q = np.array([u + a[0]*high, y0 - a[1]*high]), np.array([u + b[0]*high, y0 - b[1]*high]); d = q - p; t = np.clip(((x - p[0])*d[0] + (y - p[1])*d[1])/(d@d), 0, 1); best = np.minimum(best, np.hypot(x - p[0] - t*d[0], y - p[1] - t*d[1]))
        u += (.68 if ch in 'KAVRN' else .62 if ch != '1' else .30)*high + thick*2.6
    return np.clip((thick - best)*W/1.4 + .5, 0, 1), u


r = np.random.default_rng(4); grain = np.zeros((H, W))
for k in range(60): f, g = r.uniform(20, 240), r.uniform(.5, 5); grain += np.sin(y*f*6.28 + np.sin(x*g*6.28 + r.uniform(0, 6))*r.uniform(.2, 1.5) + r.uniform(0, 6))/60**.5
board = np.array([.235, .085, .030])*(1 + .16*grain[..., None]); ink, end = word('KARVANSARA', .05, .195, .098, .0100); ink = ink[..., None]; top = board*(1 - ink) + np.array([.62, .42, .18])*(1 + .08*grain[..., None])*ink
stone = np.array([.42, .36, .27])*(1 + .05*grain[..., None]); num, _ = word('12', .088, .412, .075, .0095); ring = np.clip(1.2 - np.abs(np.hypot(x - .125, y - .375) - .098)*W/3, 0, 1); num = np.maximum(num, ring)[..., None]
C = np.where((y < .25)[..., None], top, stone*(1 - .62*num)); print('word ends at', round(end, 3))
s = np.where(C <= .0031308, C*12.92, 1.055*np.clip(C, 0, 1)**(1/2.4) - .055); O = np.stack([np.ones((H, W)), np.where(y < .25, .5, .85), np.zeros((H, W))], 2)
for name, a in (('sign_color', s), ('sign_orm', O)):
    n = np.ones((H, W, 4), np.float32); n[..., :3] = np.clip(a, 0, 1); im = bpy.data.images.new(name, W, H); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(n[::-1].ravel()); im.file_format = 'JPEG'; im.filepath_raw = os.path.join(OUT, name + '.jpg'); im.save(quality=90)
