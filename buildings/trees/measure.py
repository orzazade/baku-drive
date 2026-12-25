"""Leaf colour of a picture by numbers, in linear light: mean, sunlit third, shaded third of the pixels that are leaves.
blender -b --factory-startup -P measure.py -- picture.jpg[@x0,y0,x1,y1] ...   (fractions, from the top left)"""
import bpy, sys
import numpy as np
for a in sys.argv[sys.argv.index('--')+1:]:
    f,_,b = a.partition('@')
    im = bpy.data.images.load(f); w,h = im.size
    p = np.empty(w*h*4,'f'); im.pixels.foreach_get(p); p = p.reshape(h,w,4)[::-1,:,:3]
    if b:
        x0,y0,x1,y1 = map(float,b.split(',')); p = p[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
    p = p.reshape(-1,3).astype(float)
    ok = (p[:,1]>=p[:,2]*1.02)&(p[:,1]>p[:,0]*.92)&(p.min(1)<.93)      # green or yellow-green, no sky, no wall
    share = ok.mean(); p = p[ok]
    lin = np.where(p<=.04045,p/12.92,((p+.055)/1.055)**2.4)
    y = lin@[.2126,.7152,.0722]; o = np.argsort(y); k = len(o)//3
    row = [lin[i].mean(0) for i in (o,o[-k:],o[:k])]
    t = lambda c:'%.3f %.3f %.3f  r/g %.2f b/g %.2f'%(*c,c[0]/c[1],c[2]/c[1])
    print(f"{f.split('/')[-1][:26]:26s} leaves {share:.2f} | all {t(row[0])} | sun {t(row[1])} | shade {t(row[2])} | sun:shade {row[1].sum()/row[2].sum():.1f}")
    bpy.data.images.remove(im)
