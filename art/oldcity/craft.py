"""Shared cutters. Coordinates are in exported metres, right/up/out."""
import sys, random, json
from pathlib import Path
from math import pi, tau, sin, cos, sqrt
import numpy as np
sys.path.append('../fronts')
import atlas, mesh
from mesh import box,face,line,path,panel,finish

# Each swatch has an eight pixel gutter. Keep the front kits' PNG and GLB codecs.
tiles='stone wood metal pane silk indigo rust screen curtain'.split()
for i,k in enumerate(tiles):
    atlas.rect[k]=(8+i%4*512,8+i//4*512,496,496)
for i in range(3):
    atlas.rect['sign'+str(i)]=(520,1032+160*i,432,138)

def maps():
    rng=np.random.default_rng(119)
    images=np.zeros((3,2048,2048,3),np.uint8)
    images[1,:]=[128,128,255]
    images[2,:]=[255,212,0]
    raw=atlas.helper('paint','Xalça','Çay evi','Hədiyyə')
    for k in tiles+['sign0','sign1','sign2']:
        ox,oy,w,h=atlas.rect[k]
        y,x=np.mgrid[:h,:w].astype('f')
        u,v=(x+.5)/w,1-(y+.5)/h
        def grit(nx,ny):
            a=rng.standard_normal((ny+1,nx+1),dtype='f')
            i,j=(u*nx).astype(int),(v*ny).astype(int)
            p,q=u*nx-i,v*ny-j
            return (a[j,i]*(1-p)+a[j,i+1]*p)*(1-q)+(a[j+1,i]*(1-p)+a[j+1,i+1]*p)*q
        grain=grit(298,304)
        ao,rough,metal=250,215,0
        # Same bedding, grain, shell pits and relief scale as QalaStone.
        holes=np.maximum(0,grit(94,110)-1.26)+np.maximum(0,grit(206,202)-.92)
        tone=grit(5,9)*6+grit(21,21)*5+grit(10,98)*2+grit(82,68)*6+grain*9-holes*52
        height=tone*.007-holes*.32+grain*.044
        ao=251-holes*61
        rough=215+grain*11
        color=np.repeat((233+tone)[:,:,None],3,2)
        if k in ('wood','metal'):
            patina=np.clip((grit(12,6)+grit(45,51)*.4+grain*.25-1.1)*3,0,1)
            tone=grain*5+grit(153,3)*14+grit(39,2)*9+patina*17
            if k=='metal': tone=tone*.26+grit(7,6)*9
            color=np.repeat((229+tone)[:,:,None],3,2)
            height=tone*.004
            rough,metal,ao=142+patina*56,183 if k=='metal' else 0,248
        elif k in ('pane','curtain'):
            curtain=(u<.07+.16*v**2)|(u>.87-.12*v**2) if k=='curtain' else u>.94
            sky=v>.52+np.floor(grit(5,1)*2)*.045+.12*u
            color=[25,26,26]+(grit(4,3)*4+v*14)[:,:,None]
            color[curtain]=[154,133,109]+(np.cos(u*123)*17+grain*5)[curtain,None]
            color+=(sky*.41+v*.2)[:,:,None]*[86,135,165]
            color*=1-(v**14*.41+(1-v)**12*.22)[:,:,None]
            height,rough,metal,ao=grain*.001,51+grain*2,45,244
        elif k in ('silk','indigo','rust','screen'):
            # Eight-point medallions, small hooks, stepped diamonds and guard stripes.
            pal=np.array([[143,35,32],[23,52,73],[234,201,146],[192,115,43],[56,115,112],[82,29,34]])
            if k=='indigo': pal=pal[[1,0,2,4,3,5]]
            if k=='rust': pal=pal[[3,5,2,0,1,4]]
            a,b=abs(u-.5),abs(v-.5)*1.75
            d=np.minimum(.5-a,.875-b)
            def star(a,b):
                return np.minimum(np.maximum(a,b),(a+b)*.7071)
            p,q=abs((u*10)%1-.5),abs((v*18)%1-.5)
            r=star(p,q)
            tile=np.select([r<.11,r<.2,r<.24,p+q>.76],[2,3,1,4],0)
            z=star(a,abs(b-.39)) if k=='rust' else star(a,abs((b+.245)%.49-.245))
            tile=np.select([z<.022,z<.057,z<.071,z<.112,z<.134,z<.174,z<.19,z<.21],
                           [1,2,3,0,2,1,4,5],tile)
            edge=np.floor(d*134).astype(int)
            tile=np.where(d<.113,np.array([1,2,5,3,1,1,4,2,0,2,4,1,1,3,2,1])[edge.clip(0,15)],tile)
            tile=np.where((d>.03)&(d<.09)&(r<.29),np.where(r<.14,0,2),tile)
            if k=='screen':
                a,b=abs(u*6%1-.5),abs(v*9%1-.5)
                r=star(a,b)
                tile=np.where(r<.31,0,np.where(a+b>.72,4,1))
                lattice=(abs(r-.31)<.032)|(abs(a+b-.72)<.032)|(np.maximum(a,b)>.477)
                tile=np.where(lattice,5,tile)
                pal=np.array([[154,42,35],[34,79,124],[222,171,70],[82,37,28],[37,123,101],[107,66,32]])
                height=lattice*.88
                rough=np.where(lattice,169,66)
            else:
                height=.08*grain+np.sin(x*2)*.052
            color=pal[tile]+(grain*7+grit(6,9)*5+np.cos(y*2.7)*5)[:,:,None]
            ao=249
        elif k.startswith('sign'):
            off=int(k[-1])*(432*138+536*704)*3
            color=np.frombuffer(raw,'uint8',w*h*3,off).reshape(h,w,3)+grain[:,:,None]*4
            height,ao,rough=grain*.009,240,155
        dy,dx=np.gradient(height)
        normal=127.5+127.5*mesh.unit(np.stack([-dx,dy,np.ones_like(dx)],2))
        shade=np.stack(np.broadcast_arrays(ao,rough,metal,x)[:3],2)
        for dest,src in zip(images,(color,normal,shade)):
            dest[oy-8:oy+h+8,ox-8:ox+w+8]=np.pad(src.clip(0,255),((8,8),(8,8),(0,0)),mode='edge')
    return [atlas.png(a) for a in images]

def save(name,parts,pics):
    import os
    try:
        os.chdir('target')
        mesh.save(name,parts,pics)
    finally:
        os.chdir('..')
    Path('target',name+'.glb').replace(name+'.glb')

rng=random.Random(784)
iron=finish('metal','312d29')
gold=finish('metal','e8b768')
copper=finish('metal','cd7645')
oak=finish('wood','79452b')
walnut=finish('wood','512f21')
trim=finish('wood','b17747')
blue=finish('wood','367392')
blue_trim=finish('wood','70a4af')
lime=finish('stone','eddbbe')
sand=finish('stone','d8c4a2')
shade=finish('stone','a69174')
dark=finish('stone','423930')
mortar=finish('stone','bdaf96')

def tint(k,v):
    return k[0],tuple(np.clip(np.array(k[1])*v,0,1))

def block(k,l,r,b,t,z,wear=.012,flush=''):
    """Bed and four chipped bevels. Suppress bevels where a stone continues across a seam."""
    w=min(wear,(r-l)*.13,(t-b)*.13)
    pts=[(l,b,0),(r,b,0),(r,t,0),(l,t,0)]
    face(mortar,pts)
    q=[]
    for x,y,_ in pts:
        inset=(x==l and 'l' in flush) or (x==r and 'r' in flush)
        q.append((x if inset else x+(1 if x==l else -1)*w*rng.uniform(.5,1.42),
                  y+(1 if y==b else -1)*w*(1 if inset else rng.uniform(.58,1.35)),
                  z if inset else z+rng.uniform(-.15,.15)*w))
    face(k,q)
    for i in range(4):
        if (i==0 and 'l' in flush) or (i==2 and 'r' in flush): continue
        face(tint(k,.84),[pts[i-1],pts[i],q[i],q[i-1]])

def turn(start,angle,x=0,z=0):
    c,s=cos(angle),sin(angle)
    for j in range(start,len(mesh.verts)):
        a,y,b=mesh.verts[j]
        mesh.verts[j]=(x+a*c+b*s,y,z+b*c-a*s)

def lathe(k,x,z,profile,n=12):
    # Profile goes up the outside, then down the inside of open vessels.
    for (y,r),(t,q) in zip(profile,profile[1:]):
        for j in range(n):
            a,b=tau*j/n,tau*(j+1)/n
            def pt(h,r,a): return x+r*cos(a),h,z-r*sin(a)
            face(k,[pt(y,r,a),pt(y,r,b),pt(t,q,b),pt(t,q,a)])

def ring(k,x,y,z,r,rod,n=12):
    path(k,[(x+cos(j*tau/n)*r,y+sin(j*tau/n)*r,z) for j in range(n+1)],rod,5)

def frame(k,x,y,z,w,h,r,d):
    for s in (-1,1):
        box(k,x+s*(w-r)/2,y,z,r,h,d,'b')
    for t in (y,y+h-r):
        box(k,x,t,z,w-2*r,r,d,'blr')

def head(w,spring,rise,n=16):
    return [(w*(j/n-.5),spring+rise*sqrt(max(0,1-(abs(2*j/n-1)**1.32)))) for j in range(n+1)]

def arch(w,b,spring,rise,band,z=.116,back=-.02):
    outer=head(w+band*2,spring,rise+band)
    inner=head(w,spring,rise)
    for j,(a,c) in enumerate(zip(inner,inner[1:])):
        p=[a,c,outer[j+1],outer[j]]
        k=tint(lime,rng.uniform(.83,1.02))
        f=z+(.027 if j in (7,8) else rng.uniform(-.008,.008))
        q=[(x,y,f) for x,y in p]
        face(k,q)
        for i in range(4):
            face(sand,[(*p[i-1],back),(*p[i],back),q[i],q[i-1]])
    for s in (-1,1):
        n=round((spring-b)/.31)
        for j in range(n):
            box(tint(lime,rng.uniform(.84,1)),s*(w+band)/2,b+j*(spring-b)/n,z+rng.uniform(-.009,.009),
                band,(spring-b)/n-.003,z-back,'b')
        box(lime,s*(w+band)/2,spring-.085,z+.028,band+.064,.08,z-back,'b')

def drape(tile,x,y,z,w,h,back=False):
    def point(u,v):
        return (x+(u-.5)*w,y+h*v+.012*sin(15*u)*(1-v),z+.022*sin(23*u+.6*v)+.015*cos(9*u+v))
    for i in range(20):
        u,v=i/20,(i+1)/20
        tex=[(u,0),(v,0),(v,1),(u,1)]
        pts=[point(*p) for p in tex]
        face(tile,pts,tex)
        if back: face(tile,pts[::-1],tex[::-1])
        a,b,c=point(u,0)
        line(lime,(a,b,c),(a+.005,b-rng.uniform(.032,.062),c+.004),.006,3)
