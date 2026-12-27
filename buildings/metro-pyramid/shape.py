"""Numbers of the glass pyramid of İçərişəhər, for build, textures, check and ground. Plain python with numpy.
Two sets of axes: those of metro-icherisheher/icher_top.py (x towards the street, y to the left of that way) and those of this model (x to the right of the front, y to the back)."""
import numpy as np

AT, TURN = (-916.28, -447.30), 63.3                      # place in the map of the game: middle of the outline 153520484
XF, XC, YA, YB, YC, HIGH, LOWZ, DX, NY = 14.5, -16.4, -30.8, 33.5, -1.7, 14.0, .45, 7.8, 4.4          # as in icher_top.py; build.py makes sure of it
X0, Y0 = (XF + XC)/2, (YA + YB)/2                        # the middle of the outline there
XE = XF + .8                                             # front of the kerb
SL = (HIGH - LOWZ)/(XF - XC)
model = lambda P: np.stack([np.asarray(P, float)[..., 1] - Y0, X0 - np.asarray(P, float)[..., 0], np.asarray(P, float)[..., 2]], -1)
turned = lambda N: np.stack([np.asarray(N, float)[..., 1], -np.asarray(N, float)[..., 0], np.asarray(N, float)[..., 2]], -1)
roof = lambda x: LOWZ + SL*(XF - np.asarray(x, float))
A, B, C = (np.array(p) for p in ((XF, YA), (XF, YB), (XC, YC)))

ATLAS = 2048
def _side(P): e = np.r_[C - P, 0.]; return dict(o=np.r_[P, 0.], u=e, v=np.array([0, 0, HIGH]))
# the panes: a plane each (corner, two sides) and its field in the picture (left, bottom, right, top in pixels). eye: from where the room behind was drawn, look: which way, tan: half its width
PANES = {'front': dict(o=np.array([XF, YA, LOWZ]), u=np.array([0, YB - YA, 0.]), v=np.array([XC - XF, 0, HIGH - LOWZ]), at=(0, 1152, 2048, 2048)),
         'left': dict(**_side(A), at=(0, 352, 2048, 752)), 'right': dict(**_side(B), at=(0, 752, 2048, 1152)),
         'door': dict(o=np.array([DX, -NY, 0.]), u=np.array([0, 2*NY, 0.]), v=np.array([0, 0, 3.4]), at=(0, 0, 911, 352)), 'dark': dict(at=(960, 0, 2048, 352))}


def outward(k):
    q = PANES[k]; n = np.cross(q['u'], q['v']); n = n/np.linalg.norm(n); m = q['o'] + (q['u'] + q['v'])/2; return n if k in ('front', 'door') and n[0] > 0 or k in ('left', 'right') and n@(m - [XF - 8, YC, 0]) > 0 else -n


def place(k, P):
    """Places in the picture for points P that lie on the pane k."""
    q = PANES[k]; a, b, c, d = np.array(q['at'], float); G = np.stack([q['u'], q['v']], 1); s = np.linalg.lstsq(G, (np.asarray(P, float) - q['o']).T, rcond=None)[0].T; s = np.clip(s, 0, 1); return np.stack([a + 1.5 + s[:, 0]*(c - a - 3), b + 1.5 + s[:, 1]*(d - b - 3)], 1)/ATLAS
