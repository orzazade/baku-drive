"""Draw a two-ink tea caddy lithograph. Pixel coordinates start at the bottom left."""
import numpy as np

RECT = dict(front=(8,8,625,269), end=(650,8,1016,269), lid=(8,288,625,698),
            metal=(650,288,1016,698), paper=(8,723,625,1015), seam=(650,723,1016,836),
            band=(650,859,1016,1015))


def noise(rng, height, width, scale):
    y,x=np.mgrid[:height,:width]/scale
    a=rng.standard_normal((int(y.max())+2,int(x.max())+2))
    i,j=y.astype(int),x.astype(int)
    u,v=x-j,y-i
    return ((1-u)*a[i,j]+u*a[i,j+1])*(1-v)+((1-u)*a[i+1,j]+u*a[i+1,j+1])*v


def ornament(x,y,wide):
    """Armudu glass with flared lip, a saucer, steam, and two sprays of tea."""
    r=np.hypot(x,y)
    ink=(abs(r-.765)<.018)|(abs(r-.814)<.006)
    phi=np.arctan2(y,x)
    ink |= (abs(r-.86)<.017)&(np.cos(phi*48)>.5)
    ax=abs(x)
    u=(y+.473)/.833
    wall=.225+.064*np.cos((u-.31)*6.19)+.101*u**5-.087*np.exp(-(u/.119)**2)
    ink |= (abs(ax-wall)<.014)&(u>0)&(u<1)
    ink |= (ax<wall-.028)&(u>.03)&(u<.835)&(abs(ax-wall+.075)>.015)&(y<.208)
    ink |= (abs(y-.352)<.011)&(ax<.295)
    ink |= (abs(y+.479)<.02)&(ax<.175)
    ink |= (abs(y+.548-.34*x*x)<.012)&(ax<.428)
    ink |= (abs(y+.581)<.012)&(ax<.211)
    ink |= (abs(x-.114*np.sin(18*y)-.035)<.011)&(y>.40)&(y<.683)
    ink |= (abs(x+.137-.071*np.sin(20*y))<.009)&(y>.41)&(y<.606)
    # A fine line through each leaf leaves the burgundy ground visible.
    def leaf(x0,y0,x1,y1,w):
        dx,dy=x1-x0,y1-y0
        t=((ax-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy)
        v=((y-y0)*dx-(ax-x0)*dy)/np.hypot(dx,dy)
        return (t>0)&(t<1)&(abs(v)<w*np.sin(np.pi*np.clip(t,0,1))**.83)&((abs(v)>.009)|(t>.83))
    if wide>1.25:
        ax=.90+(ax-.90)*1.07/(wide-1.14)
        for offset in (0.,):
            if offset+1.16>wide: break
            sy=-.414+1.42*(ax-1.005-offset)
            ink |= (abs(y-sy)<.016)&(sy>-.478)&(sy<.47)
            for i in range(4):
                xx=1.021+i*.142+offset
                yy=-.393+i*.202
                ink |= leaf(xx,yy,xx+.465,yy+.04+.036*i,.091)
                ink |= leaf(xx,yy,xx-.044,yy+.418,.093)
            ink |= leaf(1.506+offset,.303,1.844+offset,.627,.112)
            ink |= leaf(1.253+offset,-.138,1.854+offset,-.428,.118)
    return ink


def maps():
    rng=np.random.default_rng(731)
    canvas=np.zeros((1024,1024,3),np.uint8)
    orm=np.zeros_like(canvas)
    for part,(x0,y0,x1,y1) in RECT.items():
        h,w=y1-y0,x1-x0
        y,x=np.mgrid[:h,:w]
        u,v=x/w,y/h
        edge=np.minimum.reduce([x,y,w-1-x,h-1-y])
        grain=rng.normal(size=(h,w))
        patch=noise(rng,h,w,14)+.6*noise(rng,h,w,4)+.21*grain
        tint=noise(rng,h,w,54)
        rgb=np.full((h,w,3),[115.,13.,22.])
        rough=np.full((h,w),.334)
        metal=np.full((h,w),.39)
        if part=='paper':
            rgb[:]=[222,207,174]
            rgb-=np.exp(-edge[...,None]/9)*[23,34,44]
            rgb+=tint[...,None]*4
            metal[:]=0
            rough[:]=.83
        elif part in ('metal','seam'):
            rgb[:]=[159,141,104] if part=='metal' else [188,140,69]
            metal[:]=.89
            rough[:]=.39
            rgb+=rng.normal(size=(h,1,1))*4
        else:
            if part=='band':
                ink=(abs(v-.78)<.038)|(abs(v-.2)<.052)|((abs(v-.49)+abs(u*9%1-.5)*.29)<.113)
            else:
                ymid=.47 if part!='lid' else .5
                scale=h*(.424 if part!='lid' else .463)
                X,Y=(x-w*.5)/scale,(y-h*ymid)/scale
                ink=ornament(X,Y,w*.5/scale)
                e=np.minimum(np.minimum(x,w-x),np.minimum(y,(h*.939 if part!='lid' else h)-y))
                ink |= (abs(e-14)<2.1)|(abs(e-20)<.96)
                ink |= (abs(e-8)<1.6)&((x+y)%8<4)
                for sx in (1,-1):
                    for sy in (1,-1):
                        dx=X-sx*(w*.5/scale-.338)
                        dy=Y-sy*.714
                        ink |= (np.hypot(dx,dy)<.061+.014*np.cos(6*np.arctan2(dy,dx)))
            rgb[ink]=[224,173,77]
            metal[ink]=.77
            rough[ink]=.297
            scuff=(patch+.52*grain>1.9+.06*edge)|(rng.random((h,w))<.001)
            rgb[scuff]=[157,133,99]
            metal[scuff]=.86
        if part!='paper':
            rust=patch+.46*tint+2.2*np.exp(-edge/5.)
            if part in ('front','end'): rust+=1.78*np.exp(-y/24.)
            if part=='seam': rust+=.97
            q=np.clip((rust-2.43)*1.42,0,1)
            oxide=np.array([101,46,19])+np.clip(grain[...,None]*15,-19,27)
            rgb+=(oxide-rgb)*q[...,None]
            rough+=(.89-rough)*q
            metal*=1-q
        if part=='lid':
            dust=np.clip(.24+.086*tint+.041*patch+.044*grain+.16*np.exp(-edge/12),.03,.67)
            rgb+=dust[...,None]*([168,145,108]-rgb)
            rough+=dust*.73
            metal*=1-dust
        rgb+=(.72*tint+patch+grain)[...,None]*4
        colour=rgb.clip(0,255).astype('u1')
        packed=np.stack([.97-.22*np.exp(-edge/6),rough+.035*grain+.036*patch,metal],-1)
        for atlas,tile in ((canvas,colour),(orm,(packed.clip(0,1)*255).astype('u1'))):
            atlas[y0-6:y1+6,x0-6:x1+6]=np.pad(tile,((6,6),(6,6),(0,0)),mode='edge')
    return canvas,orm
