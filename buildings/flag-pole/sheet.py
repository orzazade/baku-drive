"""The waving of a flag as pictures: how the sheets are laid out, and how they are read back. wave.hlsl does the same arithmetic in the game.

A sheet holds all frames of a loop in rows, the first frame top left. A frame has a dot for each point of the cloth, u to the right (pole to free end), v upwards, and one more
dot all round that repeats the edge, so that smooth reading never takes from the next frame."""
import os
import numpy as np

here = os.path.dirname(os.path.abspath(__file__)); FOLDER = os.environ.get('WAVE', os.path.join(here, 'wave'))          # WAVE: another folder, for trials
# points along and up, frames, frames in a row of the sheet, seconds of a loop, size of the cloth in metres
KIND = {'great': dict(nu=129, nv=65, frames=120, cols=12, loop=12., L=80., H=40.), 'small': dict(nu=65, nv=33, frames=168, cols=14, loop=7., L=4., H=2.)}


def rows(k): return -(-k['frames']//k['cols'])


def pack(A, k):
    """Frames (n, nv, nu, 3), v upwards, to a sheet (height, width, 3), top row first."""
    w, h = k['nu'] + 2, k['nv'] + 2; S = np.zeros((rows(k)*h, k['cols']*w, 3), np.float32)
    for i, a in enumerate(A): r, c = divmod(i, k['cols']); S[r*h:r*h + h, c*w:c*w + w] = np.pad(a[::-1], ((1, 1), (1, 1), (0, 0)), 'edge')
    return S


def sample(S, uv):
    """SampleLevel(..., 0) of a smooth sampler: the four dots round the place, places 0..1, v downwards."""
    h, w = S.shape[:2]; x, y = uv[..., 0]*w - .5, uv[..., 1]*h - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, g = (x - i)[..., None], (y - j)[..., None]
    at = lambda a, b: S[np.clip(b, 0, h - 1), np.clip(a, 0, w - 1)]; return (at(i, j)*(1 - f) + at(i + 1, j)*f)*(1 - g) + (at(i, j + 1)*(1 - f) + at(i + 1, j + 1)*f)*g


def frame(S, uv1, i, k):
    """One frame at places on the cloth, uv1 as in TEXCOORD_1 of the game (v downwards, as glTF and Unreal count)."""
    i = i % k['frames']; c, r = i % k['cols'], i//k['cols']; w, h = k['nu'] + 2, k['nv'] + 2; d = np.array([k['cols']*w, rows(k)*h], float)
    return sample(S, (np.array([c*w, r*h]) + 1.5 + uv1*np.array([k['nu'] - 1, k['nv'] - 1]))/d)


def moment(T, phase, k):
    f = ((T/k['loop'] + phase) % 1.)*k['frames']; i = int(np.floor(f)); return i, f - i


def offset(S, uv1, T, phase, k):
    """Metres from the still shape: a smooth curve through four frames."""
    i, t = moment(T, phase, k); a, b, c, d = (frame(S, uv1, i + n, k) for n in (-1, 0, 1, 2)); return b + .5*t*(c - a + t*(2*a - 5*b + 4*c - d + t*(3*(b - c) + d - a)))


def normal(S, uv1, T, phase, k):
    """The front of the moved cloth, by the same curve as the offset, so that light and shape turn together."""
    i, t = moment(T, phase, k); a, b, c, d = (frame(S, uv1, i + n, k)*2 - 1 for n in (-1, 0, 1, 2)); n = b + .5*t*(c - a + t*(2*a - 5*b + 4*c - d + t*(3*(b - c) + d - a))); return n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)


def load(path):
    """A picture as it lies in the file, top row first, without any change of colour."""
    import bpy
    im = bpy.data.images.load(path, check_existing=False); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w*h*im.channels, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, im.channels)[::-1, :, :3].copy(); bpy.data.images.remove(im); return a


def save(path, S, exr):
    import bpy
    h, w = S.shape[:2]; im = bpy.data.images.new('sheet', w, h, alpha=False, float_buffer=exr); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([S[::-1], np.ones((h, w, 1), np.float32)], 2).astype(np.float32).ravel())
    sc = bpy.context.scene; sc.view_settings.view_transform = 'Raw'; g = sc.render.image_settings; g.file_format = 'OPEN_EXR' if exr else 'PNG'; g.color_mode = 'RGB'; g.color_depth = '16' if exr else '8'
    if exr: g.exr_codec = 'PIZ'
    else: g.compression = 100
    im.save_render(path, scene=sc); bpy.data.images.remove(im); return os.path.getsize(path)


def surface(P):
    """Normals of a grid (..., nv, nu, 3), v upwards, as an engine makes them from the triangles: each corner the sum of the faces round it."""
    a, b, c, d = P[..., :-1, :-1, :], P[..., :-1, 1:, :], P[..., 1:, 1:, :], P[..., 1:, :-1, :]; N = np.zeros_like(P); f = np.cross(b - a, c - a); g = np.cross(c - a, d - a)
    N[..., :-1, :-1, :] += f + g; N[..., :-1, 1:, :] += f; N[..., 1:, 1:, :] += f + g; N[..., 1:, :-1, :] += g; return N/np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12)


def still(kind):
    """The flat flag (nv, nu, 3) in the axes of its model, v upwards, and the matrix that turns the solver's axes (out, to the side, up) into them."""
    k = KIND[kind]; u, v = np.meshgrid(np.linspace(0, 1, k['nu']), np.linspace(0, 1, k['nv']))
    if kind == 'small': return np.stack([u*k['L'], 0*u, (v - 1)*k['H']], 2), np.eye(3)
    import shape, pole
    a = np.radians(shape.WIND); R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); o = np.array([*shape.POLE, shape.PLINTH + shape.FLAG_TOP]) + R@np.array([pole.thick(shape.FLAG_TOP - 20.) + .55, 0, 0])
    return np.stack([u*k['L'], 0*u, (v - 1)*k['H']], 2)@R.T + o, R


def flag(kind):
    """The still flag as a sheet without thickness, for glb.write. First place: the picture of the flag; second: the place on the cloth. Both 0..1 from the pole outwards and from the lower edge up."""
    k = KIND[kind]; P, R = still(kind); nu, nv = k['nu'], k['nv']; I = np.arange(nu*nv).reshape(nv, nu); a, b, c, d = I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]; F = np.stack([a, b, c, a, c, d], 2).reshape(-1, 3)
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); q = np.stack([u, v], 2).reshape(-1, 2); return dict(V=P.reshape(-1, 3), N=surface(P).reshape(-1, 3), F=F, UV=q, UV1=q, C=np.ones((nu*nv, 3)))
