"""Orthographic texture transfer from the exported triangles. No lights or cast shadows."""
import json,sys
from pathlib import Path
import numpy as np
from atlas import decode,png
from mesh import load,unit
from layout import layout

def bake(name):
    table=json.loads(Path(name+'.json').read_text())
    _,parts,pics=load(name)
    size=2048
    depth=np.full((size,size),-1.,np.float32)
    ids=np.zeros((size,size),int)
    uvs=np.empty((size,size,2),np.float32)
    normals,tints=[],[]
    for key,x,y,s in layout(table,True):
        points,n,uv,c,idx=parts[key]
        p=(points+[x,y,0])*[512/table['bay'],-512/table['floor'],1]+[1023.5,2047.5,0]
        tri=p[idx]
        ab,ac=tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
        det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
        lo=np.maximum(0,np.ceil(tri[:,:,:2].min(1)).astype(int))
        hi=np.minimum(size-1,np.floor(tri[:,:,:2].max(1)).astype(int))
        for i in np.flatnonzero((det<-.00001)&(hi>=lo).all(1)):
            l,t=lo[i]
            r,b=hi[i]+1
            a=tri[i,0]
            dx=np.arange(l,r)[None,:]-a[0]
            dy=np.arange(t,b)[:,None]-a[1]
            f=(dx*ac[i,1]-dy*ac[i,0])/det[i]
            g=(dy*ab[i,0]-dx*ab[i,1])/det[i]
            z=a[2]+ab[i,2]*f+ac[i,2]*g
            old=depth[t:b,l:r]
            hit=(f>=-1e-7)&(g>=-1e-7)&(f+g<=1.0000001)&(z>old)
            if not hit.any(): continue
            old[hit]=z[hit]
            u,v,w=uv[idx[i]]
            uvs[t:b,l:r][hit]=u+(v-u)*f[hit,None]+(w-u)*g[hit,None]
            ids[t:b,l:r][hit]=len(normals)
            normals.append(n[idx[i,0]])
            tints.append(c[idx[i,0]])
    assert depth.min()>-.5,('holes in elevation',(depth<-.5).sum())
    tx,ty=np.clip((uvs*2048).astype(int),0,2047).transpose(2,0,1)
    color,normal,shade=[decode(pic)[ty,tx].astype('f') for pic in pics]
    color*=np.array(tints)[ids]**(1/2.2)
    # Macro slopes and contact darkening use periodic neighbours across all four borders.
    normal=normal/127.5-1
    normal[:,:,:2]+=np.array(normals)[ids][:,:,:2]
    for axis,sign in ((0,-1),(1,1)):
        prev=np.roll(depth,1,axis)
        nxt=np.roll(depth,-1,axis)
        normal[:,:,1-axis]+=sign*np.clip((prev-nxt)*14,-.58,.58)
        for dist,k in ((2,.15),(8,.086),(25,.045)):
            for direction in (-1,1):
                shade[:,:,0]*=1-k*np.clip((np.roll(depth,direction*dist,axis)-depth)*11,0,1)
    normal=127.5+127.5*unit(normal)
    for tag,img in zip(('Color','Normal','Shade'),(color,normal,shade)):
        Path(name+'_Far_'+tag+'.png').write_bytes(png(np.clip(img,0,255)))
    print('FAR OK',name,'2048 square, all pixels covered, 4 x 4')
if __name__=='__main__':
    bake(sys.argv[1])
