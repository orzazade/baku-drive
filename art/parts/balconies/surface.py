"""Shared, original colour, normal and ORM maps. All tiles repeat at their edges."""
from pathlib import Path
import subprocess
import numpy as np

# Two columns of four swatches. Curtain panes are double height.
tiles=dict(stone=(0,0,512,512), metal=(512,0,256,512), wood=(768,0,256,512),
           cloth=(0,512,256,512), net=(256,512,256,512), blind=(512,512,256,512),
           sky=(768,512,256,256), flag=(768,768,256,256))

def maps():
    rng=np.random.default_rng(148)
    atlas=np.zeros((3,1024,1024,3),np.uint8)
    for name,(x,y,w,h) in tiles.items():
        w-=16
        h-=16
        v,u=np.mgrid[0:h,0:w]/np.array([h-1,w-1])[:,None,None]
        def noise(nx,ny):
            a=rng.standard_normal((ny,nx))
            i,j=(u*nx).astype(int),(v*ny).astype(int)
            f,g=u*nx-i,v*ny-j
            def row(k): return a[k%ny,i%nx]*(1-f)+a[k%ny,(i+1)%nx]*f
            return row(j)*(1-g)+row(j+1)*g
        grain=noise(w-1,h-1)
        dust=noise(7,9)*3+noise(45,36)*2+grain*3
        tone=241+dust
        rough=178+dust
        metal=0
        relief=grain*.018
        if name=='stone':
            pits=np.minimum(0,grain+1.05)*23
            streak=np.maximum(0,noise(82,4)+.28)*np.maximum(0,noise(11,3)+.65)
            tone+=pits+noise(135,168)*4-streak*9
            relief+=(tone-235)*.006
            rough+=22
        if name=='wood':
            fibre=noise(139,6)*8+noise(70,2)*7+6*np.sin(533*u+noise(6,4)*4)
            tone+=fibre-6
            relief+=fibre*.006
            rough-=42
        if name=='cloth':
            tone-=5+7*np.sin(2*np.pi*86*u)*np.cos(2*np.pi*158*v)+7*noise(26,2)
            relief+=(tone-230)*.003
        if name=='metal':
            tone+=noise(95,4)*3-5
            rough-=77
            metal=106
        rgb=np.repeat(tone[:,:,None],3,2)
        if name in ('net','blind','sky'):
            a=1-v
            rgb=[25,30,33]+(dust*.32+a*19)[:,:,None]
            fold=13*np.cos(69*u+1.4*np.sin(v*5))+9*np.sin(114*u)
            if name=='net':
                mask=(u<.26+.18*a*a)|(u>.82-.11*a)
                rgb[mask]=[124,108,93]+(fold+grain*6)[mask,None]
                # Pots, stems and leaves on the inner sill.
                for j in range(8):
                    dx=u-.59+.12*np.cos(j*2.4)
                    dy=a-.175-.085*np.sin(j*3.2)
                    rgb[(dx*dx*4+dy*dy)<.0026]=[37,53+j*3,38]
                rgb[(abs(u-.59)<.06+.26*a)&(a<.13)]=[108,64,48]
            if name=='blind':
                mask=v<.63+.017*u
                rgb[mask]=[137,131,114]+(np.cos(v*204)*16+dust)[mask,None]
            if name=='sky': rgb[:]=[34,70,81]
            roof=.43+.044*np.floor(u*3)+.012*np.sin(6*u)
            rgb+=((a>roof)*.36+a*.24)[:,:,None]*[80,116,153]
            rgb[(a<roof)&((u*5+.13*v)%1<.49)&((a*7)%1<.69)]-=[11,12,12]
            rgb*=(1-.29*(v**18+a**10)-.18*(2*u-1)**10)[:,:,None]
            relief*=.04
            rough=22+grain*2
            metal=11
        if name=='flag':
            rgb=np.array([[0,181,226],[239,51,64],[80,158,47]])[(v*2.999).astype(int)]
            X,Y=(u-.45)*2,v-.5
            crescent=(X**2+Y**2<.132**2)&((X-.033)**2+Y**2>.111**2)
            X-=.177
            theta=np.arctan2(Y,X)
            star=np.hypot(X,Y)<.038/(np.cos(theta%(np.pi/4)-np.pi/8)-1.32*abs(np.sin(theta%(np.pi/4)-np.pi/8)))
            rgb[star|crescent]=252
            rgb=rgb*(.98+grain*.015)[:,:,None]
        dy,dx=np.gradient(relief)
        N=np.stack([-dx,dy,np.ones_like(dx)],2)
        N=127.5+127.5*N/np.linalg.norm(N,axis=2,keepdims=True)
        orm=np.stack(np.broadcast_arrays(250,rough,metal,u)[:3],2)
        for dst,pic in zip(atlas,(rgb,N,orm)):
            dst[y:y+h+16,x:x+w+16]=np.pad(np.clip(pic,0,255),((8,8),(8,8),(0,0)),mode='edge')
    return [subprocess.check_output(['/usr/bin/python3','-B','../../fronts/paint.py','encode','1024'],input=a.tobytes()) for a in atlas]
