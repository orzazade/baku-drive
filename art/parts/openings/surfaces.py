"""Build one shared set of 2K maps with gutters. Blender Python provides NumPy."""
from pathlib import Path
import sys, subprocess
import numpy as np
ART=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ART/'fronts'))
import mesh

# left, top, width, height in px
tiles={f'room{i}':(8+510*i,8,494,530) for i in range(4)}
tiles.update({f'stock{i}':(8+540*i,554,524,648) for i in range(3)})
tiles.update(room4=(1628,554,410,648), yard=(8,1218,640,810),
             wood=(664,1218,664,810),metal=(1344,1218,694,810))
mesh.rect.update(tiles)
mesh.rect['stone']=tiles['metal']

def pictures():
    maps=np.zeros((3,2048,2048,3),np.uint8)
    rng=np.random.default_rng(362)
    for key,(x,y,w,h) in tiles.items():
        v,u=np.mgrid[:h,:w].astype('f')
        u/=w
        v/=h
        def noise(cols,rows):
            f=rng.standard_normal((rows+1,cols+1),dtype='f')
            i,j=(u*cols).astype(int),(v*rows).astype(int)
            a,b=u*cols-i,v*rows-j
            return ((1-a)*f[j,i]+a*f[j,i+1])*(1-b)+((1-a)*f[j+1,i]+a*f[j+1,i+1])*b
        grit=rng.standard_normal((h,w),dtype='f')
        drip=noise(151,4)
        dust=noise(33,32)+grit*.6
        if key in ('wood','metal'):
            wood=key=='wood'
            wear=np.clip(-drip*.6-dust*.27-.38,0,1)*(.2+.8*v**4)
            shade=grit*4+noise(12,14)*4+dust*3+drip*3-wear*56
            if wood:
                fibres=u*710+noise(8,4)*3+drip
                shade+=noise(248,7)*11+np.sin(fibres)*4
            color=(233+shade[...,None])+wear[...,None]*[21,1,-14]
            height=shade*(.004 if wood else .0018)
            rough=(162 if wood else 116)+wear*55+dust*4
            metallic=0 if wood else 52
        else:
            raw=subprocess.check_output(['/usr/bin/python3','-B','rooms.py',key,str(w),str(h)])
            color=np.frombuffer(raw,np.uint8).reshape(h,w,3).astype('f')
            if key=='yard':
                color+=((grit*3+noise(26,21)*4+drip*2)[...,None])
                rough,metallic,height=216,0,dust*.013
            else:
                # The roof line, repeated windows across the street and sky are faint in the glass.
                sky=v<(.26+int(key[-1])*.026+.155*u+.028*np.floor(noise(7,1)*1.6))
                lite=sky*.34+(1-v)**2*.27
                lite-=.093*((u*5.7%1<.42)&(v*5.4%1<.59)&~sky)
                color+=(lite[...,None]*[65,90,117]+[6,12,17])
                color+=((grit+np.minimum(drip-.4,0)*2*v**3)[...,None])
                color*=(1-.39*np.maximum(abs(2*u-1),abs(2*v-1))**10)[...,None]
                rough,metallic,height=20+np.maximum(drip,0)*2,6,noise(3,2)*.13
        dy,dx=np.gradient(height)
        normals=mesh.unit(np.stack((-dx,dy,np.ones_like(dx)),2))*127.5+127.5
        orm=np.stack(np.broadcast_arrays(249+np.minimum(dust,0)*3,rough,metallic),2)
        for target,array in zip(maps,(color,normals,orm)):
            target[y-8:y+h+8,x-8:x+w+8]=np.pad(array.clip(0,255).astype('uint8'),((8,8),(8,8),(0,0)),mode='edge')
    return [subprocess.check_output(['/usr/bin/python3','-B',str(ART/'fronts'/'paint.py'),'encode','2048'],
                                    input=m.tobytes()) for m in maps]
