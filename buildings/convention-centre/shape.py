"""The Baku Convention Centre as numbers: lines in plan with their heights, read from OpenStreetMap and from the solved photographs (README.md).
x to the right seen from the glass front, y to the back, z up, metres; zero is the paving in front of the main door."""
import numpy as np


def smooth(points, step=1.):
    """A curve through points of any size that never swings past them (monotone cubic), cut into even steps along the plan."""
    p = np.asarray(points, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]); h = np.diff(s); d = np.diff(p, axis=0)/h[:, None]; m = np.zeros_like(p); m[0], m[-1] = d[0], d[-1]
    a, b = d[:-1], d[1:]; w0, w1 = (2*h[1:] + h[:-1])[:, None], (h[1:] + 2*h[:-1])[:, None]; same = a*b > 0
    m[1:-1] = np.where(same, (w0 + w1)/np.where(same, w0/np.where(same, a, 1) + w1/np.where(same, b, 1), 1), 0)
    t = np.linspace(0, s[-1], int(s[-1]/step) + 2); i = np.clip(np.searchsorted(s, t, side='right') - 1, 0, len(h) - 1); H = h[i][:, None]; u = ((t - s[i])/h[i])[:, None]
    return (2*u**3 - 3*u**2 + 1)*p[i] + (u**3 - 2*u**2 + u)*H*m[i] + (3*u**2 - 2*u**3)*p[i + 1] + (u**3 - u**2)*H*m[i + 1]


# --- the glass mouth: its four corners, and how far its upper edge swells out in the middle
TL, TR, BL, BR = [np.array(p) for p in ((-31., -96.6, 19.6), (21.3, -95.4, 23.1), (-33.6, -76.7, 6.0), (24.9, -69.3, 5.8))]
SWELL = 2.75
FRONT = smooth([TL, (-19., -98.2, 20.6), (-5., -98.8, 21.6), (8., -98.1, 22.4), TR], 1.)

# --- side walls of the nose: foot line and upper edge, at the same y; the mouth cuts them off
NOSE = {1: dict(y=(-95.4, -78.4, -70., -60.), top=((21.3, 23.1), (26.8, 23.6), (29.7, 23.8), (32.9, 23.7)), low=((16.3, 5.8), (21.9, 5.8), (24.7, 5.8), (28., 5.8))),
        -1: dict(y=(-96.6, -84.8, -73.4, -56.5), top=((-31., 19.6), (-35.6, 21.), (-40.1, 22.2), (-46.7, 23.4)), low=((-25.9, 6.), (-30.4, 6.), (-34.9, 6.), (-41.5, 6.)))}

# --- the shell from the right side of the nose round the back to its left side: lower edge x, y, z and upper edge (the shoulder) x, y, z
RING = np.array([
    (31.3, -60., 18.4, 32.9, -60., 23.7), (38.2, -40., 18.6, 39.6, -40., 23.5), (45.6, -20., 19.2, 46.6, -20., 23.0), (52.2, -5., 19.9, 51.4, -5., 23.2), (54.6, 5., 19.9, 53.6, 5., 23.7), (58.2, 18., 18.5, 56.6, 18., 24.3), (62.7, 33., 16., 60.5, 32., 25.),
    (66.9, 50., 13.7, 63.8, 48., 25.4), (68.4, 58., 13.2, 64.9, 57., 25.4), (68.8, 68.7, 13.1, 65., 68., 25.2), (67.7, 77.5, 13.1, 63.2, 76., 24.9), (64.8, 83.6, 13.1, 60.3, 81.4, 24.9), (60.6, 87.2, 13.1, 56.6, 84.6, 25.), (54.8, 89.4, 13.1, 51.6, 86.3, 25.),
    (40.7, 91.2, 13.1, 39., 87.8, 25.4), (22., 92.8, 13.1, 21., 89.2, 26.1), (0., 94.6, 13.1, 0., 90.8, 26.7), (-20.4, 96.3, 13.1, -19.5, 92.3, 26.8), (-36., 97.6, 13.1, -34.5, 93.4, 26.4), (-47., 98.6, 13.1, -44.5, 94., 26.), (-54.6, 98.2, 13.1, -51., 93.4, 25.8),
    (-60., 95.9, 13.1, -56., 91.2, 25.6), (-63.8, 91.8, 13.1, -59.6, 87.6, 25.5), (-66.6, 84.6, 13.1, -62.2, 81.6, 25.5), (-67.8, 73.4, 13.1, -63.4, 72., 25.5), (-68.8, 50.9, 13.5, -64.2, 50.5, 25.6), (-68.1, 32., 15., -63.4, 32., 25.6), (-66.4, 18., 16.3, -61.7, 18., 25.5),
    (-64.7, 5., 17.3, -59.7, 5., 25.4), (-62.2, -8., 18., -57.5, -8., 25.2), (-58., -20., 17.6, -55.6, -20., 24.9), (-50.4, -40., 17.4, -51.3, -40., 24.1), (-45., -56.5, 17., -46.7, -56.5, 23.4)])
SHELL = smooth(RING[:, [3, 4, 5, 0, 1, 2]], .5); SHOULDER, EDGE = SHELL[:, :3], SHELL[:, 3:]
CROWN = np.array([-5., 20., 37.])
ROUND = (4., 3., 41.5)          # the disc in the middle of the roof: centre and radius

# --- the two wings with sun blades: outer line, height of its upper and lower edge, and the plinth wall behind and below (x, y)
WING = {1: smooth([(49., -63.6, 19.4, 12.), (50.4, -42., 20.1, 11.6), (51.9, -23., 20.5, 11.), (53.2, -8., 20.5, 10.7), (54.9, 5., 20., 10.4), (58.4, 18., 18.6, 10.1), (62.9, 33., 16.1, 10.), (67.1, 50., 13.8, 10.05), (67.6, 53., 13.5, 10.1)], .5),
        -1: smooth([(-63.4, -55.6, 18.4, 11.7), (-63., -44., 18.4, 11.5), (-61.6, -27., 18.5, 11.1), (-61.2, -15., 18.5, 10.9), (-62.4, -7., 18.1, 10.7), (-65., 5., 17.4, 10.6), (-66.7, 18., 16.4, 10.3), (-68.3, 32., 15.1, 10.1), (-69., 50., 13.7, 10.05), (-68.9, 53., 13.5, 10.1)], .5)}
PLINTH = {1: smooth([(43.8, -62.2), (45.6, -42.), (47.4, -23.), (49.3, -8.), (51.8, 5.), (56., 18.), (61., 33.), (65.8, 50.), (66.6, 53.)], .5), -1: smooth([(-58.4, -54.), (-57.8, -42.), (-57., -27.), (-57.3, -15.), (-59., -7.), (-62., 5.), (-64.2, 18.), (-66.3, 32.), (-67.6, 50.), (-67.6, 53.)], .5)}
INNER = {1: (28.4, -61.4), -1: (-43.6, -55.4)}          # where the plinth's front meets the nose
LOW = 5.8           # under side of nose and plinth
DECK = 7.5          # the paving behind, one storey above the front


def roof(x, y):
    """Height of the roof over any point inside the shoulder line: it climbs from the edge to the crown, fast on the right, slowly over the nose."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); d = np.stack([x - CROWN[0], y - CROWN[1]], -1); r = np.hypot(d[..., 0], d[..., 1]); a = np.arctan2(d[..., 1], d[..., 0])
    R = np.interp(a, _A, _R, period=2*np.pi); z = np.interp(a, _A, _Z, period=2*np.pi); p = np.interp(a, _A, _P, period=2*np.pi); q = np.interp(a, _A, _Q, period=2*np.pi); t = np.clip(1 - r/R, 0, 1); return z + (CROWN[2] - z)*(1 - (1 - t)**p)**q


LINE = np.concatenate([SHOULDER, smooth([(-46.7, -56.5, 23.4), (-40.1, -73.4, 22.2), (-35.6, -84.8, 21.), TL], .5)[1:-1], FRONT, smooth([TR, (26.8, -78.4, 23.6), (29.7, -70., 23.8), (32.9, -60., 23.7)], .5)[1:-1]])          # the whole edge of the roof, against the clock
_d = LINE[:, :2] - CROWN[:2]; _a = np.arctan2(_d[:, 1], _d[:, 0]); _o = np.argsort(_a); _A, _R, _Z = _a[_o], np.hypot(*_d[_o].T), LINE[_o, 2]
_P = np.interp(_A, np.radians([-180, -150, -115, -90, -75, -50, 0, 60, 90, 120, 180]), [2.1, 2., 1.6, 1.55, 1.7, 2.2, 2., 2.1, 2.4, 2.3, 2.1])
_Q = np.interp(_A, np.radians([-60, -20, 20, 55, 80]), [1., .72, .60, .75, 1.])          # below one: the shoulder is round, as on the right side at the back
if __name__ == '__main__': print('roof', roof([39, 12, -22, -38, 20], [20, 20, 20, 20, -8.4]).round(1), 'from photographs 33.3, 36.4, 35.9, 32.6, 35'); print('line', len(LINE), LINE.min(0).round(1), LINE.max(0).round(1))
