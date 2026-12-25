"""The hull cars bump into: the glass hall, the porch, the raised paving with its lawns, and the house above it."""
import numpy as np
import mason, cladding as cl
import shape as S, ground


def solid(line, z0, z1):
    """Any outline as upright three-cornered posts."""
    p = np.asarray(line, float)
    for t in cl.ears(p[:, :2]): mason.hull_prism([tuple(p[i][:2]) for i in t], z0, [p[i][2] for i in t] if z1 is None else z1)


def build():
    solid(ground.RIM, -3.2, None)
    for p in ground.LAWNS.values(): solid(p, -3.2, None)
    for a in ((88., 12.4, 3.1), (88., 25.6, 3.1), (72., 26.6, 7.5), (69.2, 13.4, 7.5)), ((89., 31.4, 3.4), (89., 40.6, 3.4), (77., 40.6, 7.5), (75.2, 34.4, 7.5)): solid(a, -3.2, None)
    solid([(-46., -73.8), (-37.6, -75.3), (24.7, -67.4), (38., -66.), (40.6, -22.9), (-44.2, -22.9), (-44.2, -44.9)], -3.2, 5.8)          # hall and stone feet
    mason.hull_box(-17.2, 1.3, -77.9, -70., -3.2, 5.6)          # porch
    e = S.EDGE[::12]; e = e[np.abs(e[:, 1]) < 200]; house = [(49., -63.6), (51.9, -23.)] + [tuple(p[:2]) for p in e if p[1] > 0] + [(-61.6, -27.), (-63.6, -56.)]; solid([(24.9, -69.3)] + house + [(-33.6, -76.7)], 5.9, 20.)
    for a, b in zip(np.linspace(0, 1, 6)[:-1], np.linspace(0, 1, 6)[1:]):          # the glass mouth leans out, in five steps
        L, R = [np.array(p) + (np.array(q) - p)*(a + b)/2 for p, q in ((S.BL, S.TL), (S.BR, S.TR))]; solid([L[:2], R[:2], (24.9, -62.), (-33.6, -62.)], L[2]*0 + 5.9 + 14*a, 5.9 + 14*b)
    solid([tuple(p[:2]) for p in S.FRONT[::max(1, len(S.FRONT)//8)]] + [tuple(S.TR[:2]), (21.3, -90.), (-31., -90.)], 19.6, 22.6)          # the lip over the mouth
