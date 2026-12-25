"""The plain hull for cars: the dark foot with its four open arches, the stairs as ramps, the glass body, the shells, the bud."""
import numpy as np
import mason, podium
import shape as S
from shape import out


def prism(P, z0, z1, k): q = out(np.array([(*p, 0.) for p in P]), k); mason.hull_prism([tuple(p[:2]) for p in q], z0, z1)


def build():
    f = S.ARCH_Y
    for k in range(0, 8, 2):
        prism([(-30, 30), (30, 30), (S.SHOP_Y, S.SHOP_Y), (-S.SHOP_Y, S.SHOP_Y)], -3.2, S.DECK, k)                                   # the body behind the shops
        for s in (1, -1): prism([(s*S.ARCH_X, S.SHOP_Y - 1), (s*(S.SHOP_Y - 1 - podium.DIAG), S.SHOP_Y - 1), (s*podium.X_F, f), (s*S.ARCH_X, f)], -3.2, [11.7, 11.7, 4.4, 4.4], k)   # the slopes beside the arch
        for a, b in ((-40, -15), (-15, 15), (15, 40)): z = float(min(podium.arch(a), podium.arch(b))); prism([(a, S.SHOP_Y), (b, S.SHOP_Y), (b, S.ARCH_Y), (a, S.ARCH_Y)], z, z + 1.6, k)       # hood: a car fits under it
        prism([(-S.STAIR, 78), (S.STAIR, 78), (S.STAIR, 96.), (-S.STAIR, 96.)], -3.2, [9.6, 9.6, .1, .1], k + 1)
    for k in range(8):
        y0 = S.GLASS_Y; prism([(-19, 20), (19, 20), (24, y0), (-24, y0)], S.DECK, 29., k)
        x = np.array([-S.X_V, -17., -8., 0, 8., 17., S.X_V]); prism([(-8, 14), (8, 14), *[(a, float(S.edge_y(a))) for a in x[::-1]]], 29., 36., k)
    for z0, z1, r in ((36., 47., 16.), (47., 60., 13.), (60., 65., 9.), (65., S.CAP_TOP + S.LIFT[1], 3.4)): a = np.arange(12)*np.pi/6; mason.hull_prism(list(zip(r*np.cos(a), r*np.sin(a))), z0, z1)
