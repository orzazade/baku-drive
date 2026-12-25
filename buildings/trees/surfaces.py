"""The three pictures of the set, drawn from formulas and fixed seeds: bark colour, bark relief, leaves. No outside pictures.

Bark, four quarters side by side, each 1.5 m round and 6 m tall, repeating upwards:
  0 cracked plates (pine; tinted for olive, mulberry, robinia, cypress), 1 flaking plane, 2 whitewash, 3 palm trunk.
Leaves, four quarters, stalk end at the bottom:
  0 leaf with side veins, 1 needles and scales, 2 pleats of a palm fan, 3 below a petal, above a plane leaf with five main veins.
"""
import bpy
import numpy as np
import tempfile
from pathlib import Path


def drawings():
    rng = np.random.default_rng(510)
    H,W = 2048,512
    y,x = np.mgrid[0:H,0:W].astype('f')
    y = (y+.5)/H; x = (x+.5)/W

    def grain(nx,ny,x=x,y=y):
        """Smooth noise, nx cells round and ny cells up, repeating both ways."""
        a = rng.standard_normal((ny,nx),dtype='f')
        i,j = np.floor(nx*x).astype(int),np.floor(ny*y).astype(int)
        s,t = nx*x-i,ny*y-j
        s,t = s*s*(3-2*s),t*t*(3-2*t)
        i,j,ii,jj = i%nx,j%ny,(i+1)%nx,(j+1)%ny
        return ((1-s)*a[j,i]+s*a[j,ii])*(1-t)+((1-s)*a[jj,i]+s*a[jj,ii])*t

    def plates(nx,ny,x,y):
        """Cells round random points: distance to the border, own number, and place inside the cell."""
        px,py = rng.random((ny,nx),dtype='f'),rng.random((ny,nx),dtype='f')
        tone = rng.random((ny,nx),dtype='f')
        i,j = np.floor(nx*x).astype(int),np.floor(ny*y).astype(int)
        one = np.full(x.shape,9.,'f'); two = one.copy(); own = one.copy(); up = one.copy()
        for dj in (-1,0,1):
            for di in (-1,0,1):
                a,b = i+di,j+dj
                dx = a+px[b%ny,a%nx]-nx*x; dy = b+py[b%ny,a%nx]-ny*y
                d = np.sqrt(dx*dx+dy*dy)
                near = d<one
                two = np.where(near,one,np.minimum(two,d))
                own = np.where(near,tone[b%ny,a%nx],own); up = np.where(near,dy,up)
                one = np.where(near,d,one)
        return two-one,own,up

    mix = lambda a,b,t: a+(b-a)*np.clip(t,0,1)[...,None]
    rgb = lambda *c: np.array(c,'f')
    fine = grain(256,900); mid = grain(60,150); wide = grain(7,22)
    bend = x+.016*grain(9,40)+.006*grain(30,120)
    lift = y+.0022*grain(20,60)+.0008*grain(60,200)
    # 0 Long cracks run up the stem, some deep, some closing again; between them scales lie over one another.
    crack,own,up = plates(17,13,bend+.010*grain(26,60),lift+.004*grain(12,30))
    long_ = np.abs(grain(26,24,bend,lift)+.35*grain(60,70,bend,lift))
    small,own2,up2 = plates(40,80,bend+.006*fine,lift)
    open_ = np.clip(.62+.55*grain(12,26),0,1.2)
    deep = np.maximum(np.exp(-crack*8)*open_,np.exp(-long_*11)*np.clip(.55+.5*grain(9,20),0,1))
    scale = np.exp(-small*11)*np.clip(.5+.5*grain(16,50),0,1)
    height = 1-deep*.95-.22*scale+.16*np.clip(up2,-.6,.6)+.06*fine+.10*mid
    bark0 = mix(rgb(134,120,107),rgb(170,156,141),own2*.8+.22*wide+.15*mid)
    bark0 = mix(bark0,rgb(156,114,86),(own-.70)*1.2+.32*mid-.1)
    bark0 = mix(bark0,rgb(96,76,63),scale*.55)
    bark0 = mix(bark0,rgb(62,45,36),deep*1.1-.08)*(1+.10*fine+.06*mid)[...,None]
    # 1 Plane: grey-brown old skin comes off in flakes and leaves olive, then cream.
    f1,o1,_ = plates(9,30,x+.03*grain(12,45)+.008*grain(50,190),y+.005*grain(12,45)+.0016*grain(50,190))
    f2,o2,_ = plates(20,66,x+.018*grain(26,90),y+.003*grain(26,90))
    age = .62*o1+.30*o2+.13*wide+.05*grain(3,7)
    steps = [(.30,(188,179,152)),(.42,(170,163,136)),(.58,(150,145,124)),(.76,(138,130,115)),(9,(124,115,103))]
    bark1 = np.empty((H,W,3),'f'); layer = np.zeros((H,W),'f'); low = -9.
    for k,(top,c) in enumerate(steps):
        m = (age>=low)&(age<top); bark1[m] = c; layer[m] = k; low = top
    # The margin of a flake stands up a little and is dark below.
    rim = np.zeros((H,W),'f')
    for s in (1,2,3):
        rim += (layer<np.roll(layer,-s,0))*(.5/s)+(layer<np.roll(layer,s,1))*(.3/s)
    bark1 = bark1*(1-.30*np.clip(rim,0,1)+.035*fine+.045*mid+.03*grain(120,60))[...,None]
    pores = np.exp(-60*np.abs(grain(90,380)-1.7))
    bark1 *= (1-.25*pores)[...,None]
    relief1 = layer*.24+.05*fine+.05*mid
    # 2 Lime wash over old bark: brush strokes, thin places, grey rain streaks.
    thin = np.clip((deep-.75)*2.6,0,1)*.35+np.clip(grain(26,70)+.7*grain(80,260)-2.0,0,1)*.8
    white = (232+5*grain(70,14)+4*fine+5*wide)[...,None]*rgb(1,.985,.945)
    white = mix(white,rgb(148,136,118),thin)*(1-.07*np.clip(grain(40,6),0,2))[...,None]
    relief2 = height*.10+.05*mid+.03*fine
    # 3 Fan palm: rings of old leaf feet, crossed, with fibre between them.
    a,b = (x*9+y*46)%1,(x*9-y*46)%1
    edge = np.minimum.reduce([a,b,1-a,1-b])
    fibre = grain(200,120)
    relief3 = 1.1*np.clip(edge/.2,0,1)+.5*(a+b)/2+.15*fibre
    bark3 = mix(rgb(82,66,50),rgb(151,131,106),np.clip(edge/.16,0,1)*(.65+.3*grain(18,92)))*(1+.10*fibre+.05*fine)[...,None]
    colour = np.hstack((bark0,bark1,white,bark3))
    bumps = []
    for h,k in ((height,5.),(relief1,2.2),(relief2,5.),(relief3,4.)):
        dx = (np.roll(h,-1,1)-np.roll(h,1,1))*.5; dy = (np.roll(h,-1,0)-np.roll(h,1,0))*.5
        n = np.stack((-k*dx,-k*dy,np.ones_like(dx)),2)
        bumps.append(127.5*(1+n/np.linalg.norm(n,axis=2,keepdims=True)))
    # ---- leaves: almost white, the colour comes from each leaf
    N,M = 1024,256
    v,u = np.mgrid[0:N,0:M].astype('f')
    v = (v+.5)/N; s = (u+.5)/(M/2)-1
    q = np.abs(s)
    spots = 5*grain(19,52,s*.5+.5,v)+3*grain(90,250,s*.5+.5,v)
    ribs = (v-.42*q+.09*q*q)*9
    vein = np.exp(-22*np.abs(ribs-np.round(ribs)))
    side = 206+spots-10*np.cos(ribs*6.283)+20*vein*(1-.5*q)+30*np.exp(-26*q)-10*q*q
    pin = 208+30*(v-.5)+13*np.cos(37*s)+8*np.sin(83*s+4*v)+spots
    fan = 205+34*np.cos(18.85*s)+10*np.cos(75*s)+spots
    w = (v*2)%1
    petal = 200+40*w+spots+12*np.cos(40*s)*w
    star = 205+spots
    X,Y = s*.52,(w-.012)/.976
    for ax,ay,l in ((0,1,1),(.44,.64,.8),(-.44,.64,.8),(.5,.14,.5),(-.5,.14,.5)):
        d = np.hypot(ax,ay); along = (X*ax+Y*ay)/d; off = np.abs(X*ay-Y*ax)/d
        star = np.maximum(star,205+spots+(along>0)*(38*np.exp(-off*75)))
        r = (along-off*1.1)*11
        star = np.maximum(star,205+spots+(along>0)*(off<.2)*14*np.exp(-16*np.abs(r-np.round(r))))
    sheet = np.hstack((side,pin,fan,np.where(v<.5,petal,star)))
    return colour,np.hstack(bumps),np.repeat(sheet[...,None],3,2)*rgb(1,1,.97)


def encoded(name,pixels,quality=93):
    """The picture as JPEG bytes; row 0 of `pixels` is the lowest row of the picture."""
    h,w = pixels.shape[:2]
    im = bpy.data.images.new(name,w,h,alpha=False)
    im.colorspace_settings.name = 'sRGB'
    full = np.ones((h,w,4),'f'); full[...,:3] = np.round(np.clip(pixels,0,255))/255
    im.pixels.foreach_set(full.ravel())
    with tempfile.TemporaryDirectory() as d:
        im.filepath_raw = str(Path(d)/(name+'.jpg')); im.file_format = 'JPEG'
        im.save(quality=quality)
        data = (Path(d)/(name+'.jpg')).read_bytes()
    bpy.data.images.remove(im)
    return data


def pictures():
    colour,bump,leaf = drawings()
    return [('Bark',encoded('Bark',colour,90)),('BarkRelief',encoded('BarkRelief',bump,86)),('Leaf',encoded('Leaf',leaf))]


if __name__=='__main__':
    out = Path(__file__).resolve().parent/'target'; out.mkdir(exist_ok=True)
    for name,data in pictures():
        (out/(name+'.jpg')).write_bytes(data); print(name,len(data))
