"""Seamless cut stone and cladding. All dimensions in metres, height fields in mm."""
from pathlib import Path
import json, subprocess
import numpy as np

sizes=dict(stone=4,rustic=4.2,plaster=4,brick=2,tile=2,granite=3.6,panel=6)
# Number of blocks, courses, mortar half-width, bevel, relief, colour variation, gloss.
cuts=dict(stone=(10,16,1.5,3,2,6,184),rustic=(7,12,4,16,16,8,200),
          brick=(8,26,4,3,4,13,202),tile=(20,20,1.6,2,1.9,8,84),
          granite=(6,4,2,3,3,5,49),panel=(2,2,10,10,12,6,191))

def byte(x):
    return np.clip(x,0,255).astype('uint8')

def encode(a,kind):
    code="""from PIL import Image
import sys
im=Image.frombytes('RGB',(2048,2048),sys.stdin.buffer.read())
im.save(sys.stdout.buffer,sys.argv[1],quality=95,subsampling=0)"""
    return subprocess.check_output(['/usr/bin/python3','-c',code,kind],input=byte(a).tobytes())

def maps(key,metres,seed):
    n=2048
    rng=np.random.default_rng(seed)
    u=(np.arange(n,dtype='f')+.5)/n
    v=u[:,None]
    def interp(a,k):
        t=u*k
        i=t.astype('i')
        t-=i
        return a[i]+(a[(i+1)%k]-a[i])*(t*t*(3-2*t))[:,None]
    def noise(k,l=None):
        l=l or k
        grid=rng.standard_normal((l,k),dtype='f')
        return interp(interp(grid,l).T,k).T
    def sat(a):
        return np.clip(a,0,1)
    grain=rng.standard_normal((n,n),dtype='f')
    clouds=noise(5)*.6+noise(13)*.55+noise(32)*.38+noise(79)*.27
    tooth=noise(320)+.6*noise(780)+.18*grain
    runoff=sat(noise(107,5)-.6)*sat(.35+noise(17,11))
    pores=sat((tooth-1.56)*1.8)
    base=232+clouds*6+grain*3+2*tooth-11*runoff-15*pores
    height=tooth*.08+.044*grain+.21*clouds-.38*pores
    rough=190+7*clouds+6*grain
    shade=251-11*pores
    if key=='plaster':
        patch=clouds+.26*noise(52)+.15*tooth
        flake=sat((-patch-1)*9)
        # Broken, tapering fissures through the lime skin.
        phase=noise(4)+.24*noise(19)+.061*noise(77)+.016*noise(315)+.005*tooth
        crack=sat(1.3-abs(phase)*145)*sat(noise(7)+.08)
        base+=4-18*flake-64*crack-7*sat(1-abs(patch+1)*6)
        height-=1.6*flake+1.3*crack
        shade-=35*crack+6*flake
    elif key=='carving':
        # Recesses use the smoke-stained strip. Clean arrises sample the centre.
        soot=sat((.15-np.minimum(v,1-v))*7)**2
        base-=soot*(29+10*clouds+16*runoff)+12*pores
        height-=pores*.27
        shade-=12*soot
    else:
        nx,ny,joint,bevel,depth,var,gloss=cuts[key]
        regular=key in ('granite','tile','panel')
        x=u*nx+(0 if regular else np.floor(v*ny)%2*.5)
        y=v*ny
        row=y.astype('i')%ny
        col=x.astype('i')%nx
        variation=rng.standard_normal((ny,nx),dtype='f')[row,col]
        dx=(.5-abs(x%1-.5))*metres*1000/nx
        dy=(.5-abs(y%1-.5))*metres*1000/ny
        dist=np.minimum(dx,dy)
        damage=0.22 if regular else (.66 if key=='stone' else 1.65)
        dist=dist+damage*(.55*tooth+noise(95)-2*pores)
        shoulder=sat((dist-joint)/bevel)
        grout=1-sat((dist-joint+1)*.67)
        bevel_mask=1-shoulder
        if key=='granite':
            mineral=noise(940)+.42*grain+.28*noise(254)
            base=232+4*clouds+mineral*12-43*sat((mineral-1)*3)
            height*=.12
        elif key=='tile':
            base=235+clouds*3+2*grain-6*runoff
            height=height*.13+.33*np.sin(x*np.pi)**2*np.sin(y*np.pi)**2
        elif key=='panel':
            base+=noise(105,5)*3-14*runoff-17*pores
            height+=noise(105,5)*.22-.3*pores
        elif key=='brick':
            base+=5*noise(230,480)-9*pores
            height+=.4*noise(127,193)
        elif key=='rustic':
            base+=3*noise(145,345)-8*runoff
            height+=.6*noise(67,82)
        rough=gloss+(rough-190)*(.5 if regular else 1)
        rough+=(203-rough)*grout
        height+=shoulder*(depth+variation*.29)
        base+=var*variation*shoulder-(35 if key=='stone' else 52)*grout-10*bevel_mask
        shade-=bevel_mask*(79 if key=='rustic' else 43)+grout*14
    # A sample one pixel across the border is taken from the opposite edge.
    def slope(axis):
        return (np.roll(height,1,axis)-np.roll(height,-1,axis))*(n/(2000*metres))
    x,y=slope(1),slope(0)
    if key=='carving':
        y=-y # glTF normal is OpenGL. External walls are DirectX.
    z=127.5/np.sqrt(1+x*x+y*y)
    return (np.stack([base+2,base,base-4],2),
            np.stack([128+z*x,128+z*y,128+z],2),
            np.stack([shade,rough,np.zeros_like(base)],2))

def carving():
    return [encode(a,'PNG') for a in maps('carving',3,570)]

if __name__=='__main__':
    for i,(k,m) in enumerate(sizes.items()):
        dest=Path('walls',k)
        dest.mkdir(exist_ok=True,parents=True)
        for label,a in zip(('color','normal','arm'),maps(k,m,113+i)):
            (dest/(label+'.jpg')).write_bytes(encode(a,'JPEG'))
        print(k,m,flush=True)
    Path('walls.json').write_text(json.dumps(sizes,indent=2)+'\n')
