"""The hull cars bump into: the house, the free columns, the two porches with their pillars and the steps at the left corner."""
import numpy as np
import mason, cladding as cl
import shape as S


def solid(line, z0, z1):
    for t in cl.ears(line): mason.hull_prism([tuple(line[i]) for i in t], z0, z1)


def build():
    solid([(S.STONE_L, S.FRONT), (S.BOX[1], S.FRONT), (S.BOX[1], S.GLASS_Y), (S.KX - 1.9, S.GLASS_Y), (S.KX - 1.9, S.KY), (S.KX, S.KY), (S.KX, S.IY), (S.RIGHT, S.IY), (S.RIGHT, S.BACK), (-10.6, 62.4), (-55.7, 33.8), (-95.6, 23.7), (S.LEFT, S.JY), (S.JX, S.JY)], -3.2, 20.)
    for i in (0, 1, 2, 3, 4, 5, 20, 21): mason.hull_prism([(S.COLS[i] + .62*np.cos(a), S.COL_Y + .62*np.sin(a)) for a in np.arange(8)*np.pi/4], -3.2, 24.)
    g = [(84.1, -53.1), (91.5, -45.7), (91.6, -40.6), (78.5, -40.6), (78.5, -54.1)]; solid(g, -3.2, 11.); solid([(-x, y - 1.7) for x, y in g], -3.2, 11.)
    for c in ((93.05, -54.7), (-91.7, -56.4)): mason.hull_prism([(c[0] + .62*np.cos(a), c[1] + .62*np.sin(a)) for a in np.arange(8)*np.pi/4], -3.2, 11.)
    for s in (1, -1): dy = 0 if s > 0 else -1.7; xf = 95.2 if s > 0 else 94.; solid([(s*78.5, -56.7 + dy), (s*xf, -56.7 + dy), (s*xf, -41. + dy), (s*78.5, -41. + dy)], 10.95, 13.)
    w = [(-94.4, S.WING_OUT), (94.6, S.WING_OUT), (94.6, -62.9), (-94.4, -62.9)]; mason.hull_box(S.WING_L, S.WING_R, S.WING_OUT, -62.9, 25.6, 27.2); mason.hull_box(95.2, S.WING_R, -62.9, -37.8, 27.2, 28.6); mason.hull_box(S.WING_L, -95.2, -62.9, -39.6, 25.8, 27.6)
    d, o = np.array([1, 1])/2**.5, np.array([1, -1])/2**.5; at = lambda v, u: ((d*v + o*u)[0]*-1, (d*v + o*u)[1] - 1.7)          # the left corner stands on steps
    solid([(-78.2, -58.4), (-93.4, -58.4), (-93.4, -42.7), (-78.2, -42.7)], -3.2, 0.)
    for k in range(4): solid([at(20.8, 101. + k), at(36.2, 101. + k), at(36.2, 106.4 + k), at(20.8, 106.4 + k)], -3.2, -.16 - .475*k)
    mason.hull_box(S.RIGHT, 96.8, 43.5, 62., 11.2, 17.4)
