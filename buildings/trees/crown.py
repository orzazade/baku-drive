"""Crown of a tree on a picture, by numbers: colour in linear light, and how much background shows through.

blender -b --factory-startup -P crown.py -- [out=mask.jpg] picture.jpg@x0,y0,x1,y1[@dark[@white]] ...
x0..y1 = box round one crown, fractions from the top left. dark = what is darker than this (0..1, as on the screen) is tree; left
out, the best split between dark and light is found. white = x0,y0,x1,y1 of something pale in the sun beside it (paving, wall):
the colours are then also given as a share of it, which takes the exposure of the camera out.

Outline = the tree pixels with every gap closed that is narrower than a tenth of the crown. Sky = share of the outline that is not tree.
Middle = the same in the inner half of the outline."""
import sys
import numpy as np


def linear(p): return np.where(p<=.04045,p/12.92,((p+.055)/1.055)**2.4)
def light(c): return c@np.array([.2126,.7152,.0722])


def split(y):
    """Otsu: the border that parts dark from light best."""
    h,e = np.histogram(y,128,(0,1)); w = np.cumsum(h); m = np.cumsum(h*(e[:-1]+e[1:])/2); W,M = w[-1],m[-1]
    v = (M*w-m*W)**2/np.maximum(w*(W-w),1)
    return e[1+int(v.argmax())]


def spread(a,r):
    """Grow a mask by a disc of radius r."""
    out = np.zeros_like(a); h,w = a.shape
    for dy in range(-r,r+1):
        n = int((r*r-dy*dy)**.5); row = np.zeros_like(a)
        s = np.cumsum(np.pad(a,((0,0),(n+1,n))),1); hit = s[:,2*n+1:]-s[:,:-2*n-1]>0
        if dy>=0: row[dy:] = hit[:h-dy] if dy else hit
        else: row[:dy] = hit[-dy:]
        out |= row
    return out


def outline(tree,part=10):
    """Close the gaps and give the outline, and its inner half."""
    x = np.flatnonzero(tree.sum(0)>0); wide = x[-1]-x[0]+1 if len(x) else tree.shape[1]
    r = max(1,round(wide/part/2)); big = np.pad(tree,r+1)
    full = ~spread(~spread(big,r),r); full = full|big
    inner = full; k = 0
    while inner.sum()>full.sum()*.5 and k<200: inner = ~spread(~inner,1); k += 1
    c = slice(r+1,-r-1)
    return full[c,c],inner[c,c]


def numbers(p,tree):
    """p = picture in linear light, tree = mask."""
    full,inner = outline(tree); c = p[tree]; y = light(c); o = np.argsort(y); k = max(1,len(o)//3)
    return dict(sky=1-tree[full].mean(),middle=1-tree[inner].mean(),all=c.mean(0),sun=c[o[-k:]].mean(0),shade=c[o[:k]].mean(0),full=full)


def shrink(p,W=200):
    """Bring a cut-out to W points across, so that near and far pictures are measured alike."""
    h,w = p.shape[:2]; H = max(1,round(h*W/w))
    if w<=W: return p
    out = np.zeros((H,W,3)); n = np.zeros((H,W,1)); iy,ix = np.minimum(np.arange(h)*H//h,H-1),np.minimum(np.arange(w)*W//w,W-1)
    np.add.at(out,(iy[:,None],ix[None]),p); np.add.at(n,(iy[:,None],ix[None]),1)
    return out/n


def load(f):
    import bpy
    im = bpy.data.images.load(f); w,h = im.size
    p = np.empty(w*h*4,'f'); im.pixels.foreach_get(p); bpy.data.images.remove(im)
    return p.reshape(h,w,4)[::-1,:,:3].astype(float)


def cut(p,b):
    h,w = p.shape[:2]; x0,y0,x1,y1 = map(float,b.split(','))
    return p[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]


def text(n,white=None):
    t = lambda c:'%.3f %.3f %.3f'%tuple(c)
    s = f"sky {n['sky']:.2f} middle {n['middle']:.2f} | all {t(n['all'])} r/g {n['all'][0]/n['all'][1]:.2f} b/g {n['all'][2]/n['all'][1]:.2f} | sun {t(n['sun'])} | shade {t(n['shade'])}"
    if white is not None: s += ' | of white: all %.3f sun %.3f shade %.3f'%tuple(light(n[k])/white for k in ('all','sun','shade'))
    return s


if __name__=='__main__':
    args = sys.argv[sys.argv.index('--')+1:]; sheet = []
    for a in [a for a in args if not a.startswith('out=')]:
        f,b,*more = a.split('@'); full = load(f); p = shrink(linear(cut(full,b))); y = light(p); s = np.clip(y,0,1)**(1/2.2)
        dark = float(more[0]) if more and more[0] else split(s)
        n = numbers(p,s<dark); white = light(linear(cut(full,more[1])).reshape(-1,3).mean(0)) if len(more)>1 else None
        print(f"{f.split('/')[-1][:24]:24s} {b:20s} split {dark:.2f} {text(n,white)}")
        q = np.clip(p,0,1)**(1/2.2); m = q.copy(); m[n['full']&~(s<dark)] = (1,.1,.1); m[~n['full']] = (.9,.9,1); sheet += [q,m]
    for a in args:
        if a.startswith('out='):
            import bpy
            H = max(q.shape[0] for q in sheet); q = np.concatenate([np.pad(q,((0,H-q.shape[0]),(0,4),(0,0)),constant_values=1) for q in sheet],1)
            im = bpy.data.images.new('o',q.shape[1],H); im.pixels.foreach_set(np.dstack((q,np.ones(q.shape[:2])))[::-1].astype('f').ravel())
            im.filepath_raw = a[4:]; im.file_format = 'JPEG'; im.save()
