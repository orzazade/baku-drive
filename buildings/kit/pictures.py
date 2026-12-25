"""Tools to make tiling pictures of stone, used by each building's textures.py. Everything runs in Blender with numpy."""
import bpy, os
import numpy as np

enc = lambda x: np.where(x <= .0031308, 12.92*x, 1.055*np.maximum(x, 1e-9)**(1/2.4) - .055)
grey = lambda a: a@np.array([.3, .59, .11])


def load(path):
    im = bpy.data.images.load(path); a = np.empty(im.size[0]*im.size[1]*4, np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)[..., :3].astype(np.float64)


def save(folder, name, a, q=92):
    a = np.clip(a, 0, 1); a = a[..., None].repeat(3, 2) if a.ndim == 2 else a; h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False); os.makedirs(folder, exist_ok=True)
    im.colorspace_settings.name = 'Non-Color'; p = np.ones((h, w, 4), np.float32); p[..., :3] = a; im.pixels.foreach_set(p.ravel()); im.file_format = 'JPEG'; im.filepath_raw = os.path.join(folder, name + '.jpg'); im.save(quality=q); print(name, w, h, os.path.getsize(im.filepath_raw)//1024, 'KB')


def band(n, lo, hi, seed, ax=1., ay=1.):
    """Tiling noise with waves between lo and hi per tile."""
    r = np.random.default_rng(seed); f = np.fft.fft2(r.normal(size=(n, n))); k = np.fft.fftfreq(n)*n; r2 = np.hypot(k[None]*ax, k[:, None]*ay)
    a = np.real(np.fft.ifft2(f*np.exp(-(r2/hi)**2)*(1 - np.exp(-(r2/lo)**2)))); return a/a.std()


def high(a, s):
    """Takes out what is wider than s waves per tile."""
    n = a.shape[0]; k = np.fft.fftfreq(n)*n; r2 = np.hypot(k[None], k[:, None]); return np.real(np.fft.ifft2(np.fft.fft2(a)*(1 - np.exp(-(r2/s)**2))))


def normal(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1))*k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0))*k; n = np.stack([-gx, -gy, np.ones_like(h)], 2); return n/np.linalg.norm(n, axis=2)[..., None]*.5 + .5


def orm(ao, rough, metal=0.): return np.stack([ao, rough, np.broadcast_to(metal, rough.shape)], 2)
