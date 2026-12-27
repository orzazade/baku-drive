"""Places read off two studio photographs of the real bike (README, sources), turned into metres.
Axes: x to the bike's left, y to the back, z up; zero on the ground under the middle between the wheels.
R: right side, L: left side, both 1920 x 1080. w: how far out from the middle the thing lies, because the camera stood only seven metres away."""
import numpy as np

BASE = 1.450
CAM_R = dict(cx=1060., cz=128., D=7.2, k=622.6, mid=1000.5, ground=987., s=-1)
CAM_L = dict(cx=620., cz=250., D=7.0, k=617.8, mid=920.6, ground=1014., s=1)
# front and rear studio photo: picture = centre + k * offset / depth; found from eight heights known from the side, 3 px left over
CAM_F = dict(cx=957., cy=232.1, k=4196., D=6.7, cz=1.1605, s=-1)
CAM_B = dict(cx=950., cy=299.5, k=4606., D=6.9, cz=1.0164, s=1)


def _place(p, w, c):
    p = np.asarray(p, float).reshape(-1, 2); w = np.broadcast_to(np.asarray(w, float), (len(p),))
    for_x = c['cx'] + (p[:, 0] - c['cx']) * (1 - w / c['D']); for_z = c['cz'] + (p[:, 1] - c['cz']) * (1 - w / c['D'])
    return np.stack([(for_x - c['mid']) / c['k'] * c['s'], (c['ground'] - for_z) / c['k']], -1)


def trace(p, w, c):
    if not callable(w): return _place(p, w, c)
    q = _place(p, .15, c)
    for _ in range(5): q = _place(p, w(q), c)
    return q


def R(p, w=0.): return trace(p, w, CAM_R)
def L(p, w=0.): return trace(p, w, CAM_L)
def R1(x, z, w=0.): return R([(x, z)], w)[0]
def L1(x, z, w=0.): return L([(x, z)], w)[0]


def F(p, y=0.):
    """Front photo: (pixels from the middle, height in pixels) of things that lie at y, as (x, z)."""
    p = np.asarray(p, float).reshape(-1, 2); d = (CAM_F['D'] + np.broadcast_to(np.asarray(y, float), (len(p),))) / CAM_F['k']; return np.stack([p[:, 0] * d, CAM_F['cz'] + (CAM_F['cy'] - p[:, 1]) * d], -1)


def homography(a, b):
    """The picture plane of one photo laid on that of another: least squares over matching points."""
    A = []
    for (x, y), (u, v) in zip(a, b): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y, -u], [0, 0, 0, x, y, 1, -v * x, -v * y, -v]]
    A = np.array(A, float); s = np.linalg.norm(A, axis=1, keepdims=True); H = np.linalg.svd(A / s)[2][-1].reshape(3, 3)
    def f(p):
        q = np.c_[np.asarray(p, float), np.ones(len(p))] @ H.T
        return q[:, :2] / q[:, 2:]
    return f


# The big sign on the right fairing, traced on a straight close-up (crop at 1.5 times from 640, 60) and laid on the side view.
_a = [(470, 565), (985, 680), (925, 770), (1135, 905), (1075, 980), (1010, 1048), (845, 1225), (412, 795), (425, 888), (535, 905), (505, 995), (463, 1085), (480, 1158)]
_b = [(145, 800), (520, 970), (470, 1008), (545, 1082), (490, 1115), (455, 1135), (350, 1210), (62, 905), (62, 960), (160, 995), (110, 1035), (45, 1065), (45, 1110)]
_h = homography(_a, [(1150 + x / 3.8, 300 + y / 3.8) for x, y in _b])
SIGN_R = [_h(p) for p in (
    [(470, 565), (640, 595), (900, 628), (945, 638), (980, 660), (987, 680), (975, 705), (925, 770), (792, 752), (820, 712), (822, 700), (812, 691), (610, 662), (482, 588)],
    [(480, 682), (590, 700), (550, 765), (515, 820), (520, 835), (565, 843), (535, 907), (425, 888), (412, 795)],
    [(565, 855), (668, 853), (900, 892), (1135, 907), (1075, 982), (890, 970), (670, 937), (636, 933), (624, 960), (655, 985), (885, 1025), (1000, 1035), (1012, 1050), (985, 1085), (920, 1195), (880, 1222), (840, 1225),
     (640, 1190), (480, 1157), (463, 1085), (650, 1122), (765, 1142), (785, 1130), (803, 1095), (795, 1078), (655, 1053), (560, 1032), (515, 1015), (505, 990), (515, 960)])]
FIVE = [(.06, 0), (1, 0), (.95, .25), (.32, .25), (.29, .39), (.93, .39), (1, .47), (.92, .94), (.84, 1), (0, 1), (.04, .75), (.66, .75), (.70, .62), (.08, .62), (0, .54)]
TWO = [(.06, 0), (.94, 0), (1, .08), (.93, .54), (.85, .62), (.32, .62), (.28, .75), (.95, .75), (.90, 1), (0, 1), (.07, .47), (.16, .38), (.68, .38), (.71, .25), (.02, .25)]


def in_box(shape, tl, tr, br, bl):
    u, v = np.array(shape, float).T[:, :, None]; tl, tr, br, bl = (np.array(p, float) for p in (tl, tr, br, bl))
    return (1 - v) * ((1 - u) * tl + u * tr) + v * ((1 - u) * bl + u * br)


NUMBER_R = [_h(in_box(s, *b)) for s, b in ((FIVE, ((622, 748), (786, 770), (745, 842), (577, 824))), (TWO, ((792, 772), (945, 793), (903, 868), (747, 845))), (FIVE, ((957, 795), (1168, 805), (1100, 882), (899, 868))))]
_l = lambda p: np.asarray(p, float) / 5 + [600, 480]
SIGN_L = [_l(p) for p in (
    [(178, 455), (250, 445), (440, 380), (660, 302), (690, 303), (700, 320), (640, 350), (440, 428), (290, 488), (240, 498)],
    [(235, 512), (355, 478), (312, 605), (390, 592), (365, 650), (250, 665), (202, 640)],
    [(395, 585), (440, 562), (530, 535), (830, 425), (830, 482), (560, 580), (540, 592), (530, 615), (560, 622), (790, 538), (812, 535), (817, 555), (765, 685), (725, 710), (560, 770), (450, 808), (395, 815), (358, 770), (440, 765),
     (545, 730), (640, 697), (655, 680), (668, 645), (655, 635), (580, 662), (480, 697), (380, 726), (358, 720), (355, 700)])]
NUMBER_L = [_l(in_box(s, *b)) for s, b in ((FIVE, ((428, 503), (560, 455), (545, 498), (412, 545))), (TWO, ((572, 450), (690, 408), (676, 450), (557, 494))), (FIVE, ((702, 404), (832, 362), (826, 398), (688, 446))))]
