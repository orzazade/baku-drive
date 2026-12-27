"""Who walks through Baku: which parts of the City Sample wardrobe each of them wears, and in which colours (linear)."""
import os

def rgb(h): return tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
SKIN = dict(light=rgb('d3a78c'), olive=rgb('c4987b'), tan=rgb('b38769'))
BLACK, COAL, GREY, NAVY, DENIM, PALE, WHITE, SAND, OLIVE, WINE, BROWN = (rgb(x) for x in ('17181b', '2b2d31', '6b6e73', '1d2638', '33455f', '9fb0c4', 'dcdad4', 'b39d7c', '4a4c38', '5a2028', '3d2a1e'))
HAIR = dict(black=rgb('15110f'), dark=rgb('2a1c14'), brown=rgb('4a3020'), grey=rgb('8a8782'))
# How many pictures of a clip there are for a second of it.
CLIPS = dict(stands=5, walks=16, hurries=16, waits=5, runs=20, chats=5, tells=14, calls=5, sips=5, scolds=14)
LONGEST = 8     # s, of somebody who stands
MAN = dict(stands='MTN_N_Idle', walks='MTN_N_Walk_F', hurries='MTN_N_WalkQuickly_F', waits='MTU_Phone_LookAt_A', runs='MF_Unarmed_Jog_Fwd', chats='MTN_N_Idle_C', tells='FTN_BlockReact_A', calls='MTN_Phone_Talk_A', sips='MTN_Cup_Hold_A', scolds='FTN_N_BlockReact_Angry')
WOMAN = dict(stands='FTN_N_Idle_Base', walks='FTN_N_Walk_F', hurries='FTN_N_Walk_F_Quickly', waits='FTN_CellPhoneIdle_1', runs='MF_Unarmed_Jog_Fwd', chats='FTN_N_Idle_VarC', tells='FTN_BlockReact_A', calls='MTN_Phone_Talk_A', sips='FTN_CupIdle_1', scolds='FTN_N_BlockReact_Angry')
# What somebody holds, in which movement: a telephone, a paper cup, a shopping bag. The hand that is higher holds it, a bag hangs in the left one.
HOLDS = dict(waits='Phone', calls='Phone', sips='Cup', walks='Bag', stands='Bag')

def man(name, face, hair, top, bottom, shoes, colours, size='nrw', **more):
    p = f'm_tal_{size}_'; return dict(name=name, body=p + 'body', top=p + top, bottom=p + bottom, shoes=p + shoes, face=face, hair=hair, colours=dict(zip(('top', 'bottom', 'shoes', 'hair'), colours)), clips=dict(MAN, **more.pop('clips', {})), **more)
def woman(name, face, hair, top, bottom, shoes, colours, size='nrw', **more):
    p = f'f_tal_{size}_'; return dict(name=name, body=p + 'body', top=p + top, bottom=p + bottom, shoes=p + shoes, face=face, hair=hair, colours=dict(zip(('top', 'bottom', 'shoes', 'hair'), colours)), clips=dict(WOMAN, **more.pop('clips', {})), **more)
FRINGE, BACK, LOSS, FADE = 'Hair_M_SideSweptFringe_Mesh_LOD5', 'Hair_S_PulledBack_Helmet_LOD5', 'Hair_S_HairLoss_Helmet_LOD5', 'Hair_S_CurlyFade_Helmet_LOD5'
BEARD, WAVY = 'Beard_S_Full_Helmet_LOD5', 'Mustache_L_Wavy_Helmet_LOD5'
TAIL, UPDO, BOB, PIXIE = 'Hair_S_LowPonytail_Helmet_LOD5', 'Hair_S_Updo_Helmet_LOD5', 'Hair_M_BobCurly_Helmet_LOD5', 'Hair_S_Pixie_Mesh_LOD5'
H = HAIR
FIGURES = [
    man('Driver', 'm_003_nrw_FaceMesh', [FADE], 'crewneck_blazer', 'jeansLong_belt', 'loafers', (COAL, DENIM, BROWN, H['black']), player=True, changes=False),
    man('Rashad', 'm_003_nrw_FaceMesh', [FADE], 'buttonDown', 'slacks_belt', 'loafers', (WHITE, BLACK, BLACK, H['black'])),
    man('Elnur', 'm_004_nrw_FaceMesh', [FADE], 'crewneck', 'jeans_belt', 'loafers', (COAL, DENIM, BLACK, H['dark'])),
    man('Tural', 'm_002_nrw_FaceMesh', [FADE, BEARD], 'buttonOpen', 'jeansLong_belt', 'loafers', (OLIVE, COAL, BROWN, H['black']), clips=dict(walks='MTU_N_Walk_F_VarB')),
    man('Kamran', 'm_005_nrw_FaceMesh', [FADE], 'buttonDown_tie_blazer', 'slacks_belt', 'oxfords', (NAVY, NAVY, BLACK, H['black']), changes=False),
    man('Vagif', 'm_006_nrw_FaceMesh', [LOSS], 'buttonDown_blazer', 'slacks_belt', 'oxfords', (GREY, COAL, BLACK, H['grey']), size='ovw', changes=False, clips=dict(walks='MTU_N_Walk_F_VarE', stands='MTU_N_Idle_B')),
    man('Eldar', 'm_006_nrw_FaceMesh', [LOSS, WAVY], 'crewneck', 'slacks_belt', 'loafers', (WINE, BLACK, BLACK, H['grey']), size='ovw', clips=dict(stands='MTU_N_Idle_D')),
    man('Murad', 'm_004_nrw_FaceMesh', [FRINGE], 'turtleneck', 'slacks_belt', 'loafers', (BLACK, GREY, BLACK, H['dark']), clips=dict(walks='MTU_N_Walk_F_VarB', waits='MTU_Phone_Talk_A')),
    man('Samir', 'm_005_nrw_FaceMesh', [FADE], 'crewneck_blazer', 'jeans_belt', 'loafers', (SAND, DENIM, BROWN, H['black']), clips=dict(waits='MTU_Phone_Talk_A')),
    man('Nazim', 'm_002_nrw_FaceMesh', [LOSS, WAVY], 'buttonDown', 'jeansLong_belt', 'oxfords', (PALE, NAVY, BLACK, H['dark']), size='ovw'),
    woman('Leyla', 'f_003_nrw_FaceMesh', [TAIL], 'scoopneck_blazer', 'slacks_belt', 'loafers', (BLACK, BLACK, BLACK, H['dark'])),
    woman('Aysel', 'f_004_nrw_FaceMesh', [UPDO], 'buttonDown', 'jeans', 'dressFlats', (WHITE, DENIM, SAND, H['black'])),
    woman('Nigar', 'f_005_nrw_FaceMesh', [BOB], 'scoopneck_croppedJacket', 'jeans', 'loafers', (WINE, COAL, BLACK, H['brown']), clips=dict(walks='FTN_N_Walk_F_VarA')),
    woman('Sevda', 'f_002_nrw_FaceMesh', [PIXIE], 'turtleneck', 'skirt', 'dressFlats', (GREY, BLACK, BLACK, H['dark']), clips=dict(stands='FTN_N_Idle_VarB')),
    woman('Gunel', 'f_006_nrw_FaceMesh', [TAIL], 'buttonOpen', 'jeans', 'dressFlats', (SAND, DENIM, BROWN, H['brown']), clips=dict(walks='FTN_N_Walk_F_VarA')),
    woman('Rena', 'f_004_nrw_FaceMesh', [UPDO], 'scoopneck_blazer', 'skirt', 'loafers', (NAVY, NAVY, BLACK, H['grey']), size='ovw', clips=dict(stands='FTN_N_Idle_VarB')),
    woman('Zahra', 'f_003_nrw_FaceMesh', [BOB], 'turtleneck', 'slacks_belt', 'loafers', (OLIVE, BLACK, BLACK, H['dark']), size='ovw'),
]

# The skin a face gets, and with it the hands: the faces of the City Sample come from the whole world, these walk through Baku.
FACE_SKIN = dict(m_002='light', m_003='light', m_004='olive', m_005='olive', m_006='tan', f_002='light', f_003='light', f_004='olive', f_005='olive', f_006='light')

class Face:
    """One picture with all the faces side by side, an eye, and a white spot for everything that has only a colour. In Epic's FaceColorAtlas stand 4 x 4 faces: women 1 to 6 from
    the upper left, men 1 to 6 from the third row on."""
    size, cols, rows = 2048, 4, 4
    white = (1 - 1 / 64, 1 / 64)
    def __init__(self): self.cells = {}
    def _put(self, i, u):
        import numpy as np      # Unreal's own python, which only wants the names, has none
        u = np.clip(u, .002, .998); return np.stack([(i % self.cols + u[..., 0]) / self.cols, 1 - (i // self.cols + 1 - u[..., 1]) / self.rows], -1)
    def place(self, uv, part, spec):
        name = part.name[:5]; i = self.cells.setdefault(name, len(self.cells)); assert i < self.cols * (self.rows - 1), 'too many faces'
        out = self._put(i, uv)
        for k, m in enumerate(part.mats):
            if 'eye' in m.lower(): out[part.mat == k] = self._put(self.cols * (self.rows - 1), uv[part.mat == k])
        return out
    def sheet(self, src, out):
        import bpy, numpy as np
        im = bpy.data.images.load(os.path.join(src, 'FaceColorAtlas.png')); n = im.size[0]; px = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(n, n, 4)[::-1, :, :3]
        c, f = self.size // self.cols, n // self.size; px = px[:c * 4 * f, :c * 4 * f].reshape(c * 4, f, c * 4, f, 3).mean((1, 3)); sheet = np.ones((self.size, self.size, 4), np.float32)
        y, x = np.mgrid[0:c, 0:c] / c + .5 / c
        for name, i in self.cells.items():
            j = int(name[2:5]) - 1 + (8 if name[0] == 'm' else 0); face = px[j // 4 * c:(j // 4 + 1) * c, j % 4 * c:(j % 4 + 1) * c].copy()
            want = np.array([v ** (1 / 2.2) for v in SKIN[FACE_SKIN[name]]]); face *= want / face[int(c * .3):int(c * .8), int(c * .3):int(c * .7)].reshape(-1, 3).mean(0)
            # Brows: at this distance the City Sample leaves them out, and a face without them is a mask.
            for side in (-1, 1):
                a = (np.abs(x - .5) - .045) / .155; thick = (.0105 if name[0] == 'm' else .0065) * np.sqrt(np.clip(1 - a, 0, 1)); mid = .347 - .008 * np.sin(np.clip(a, 0, 1) * 2.6) + .010 * np.clip(a, 0, 1)
                hit = np.clip(1.6 - np.abs(y - mid) / np.maximum(thick, 1e-4), 0, 1) * (a > 0) * (a < 1) * ((x - .5) * side > 0); face = face * (1 - .8 * hit[..., None]) + np.array([.10, .07, .05]) * .8 * hit[..., None]
            r, q = i // self.cols, i % self.cols; sheet[r * c:(r + 1) * c, q * c:(q + 1) * c, :3] = np.clip(face, 0, 1)
        d = np.hypot(x - .5, y - .5); eye = np.where(d[..., None] < .075, .02, np.where(d[..., None] < .17, np.array([.22, .13, .07]), np.array([.80, .76, .73]))); sheet[-c:, :c, :3] = eye
        o = bpy.data.images.new('Faces', self.size, self.size); o.pixels.foreach_set(sheet[::-1].ravel()); o.file_format = 'PNG'; o.filepath_raw = os.path.join(out, 'Faces.png'); o.save()
FACE = Face()
