"""Shared with roofs. Use the front kit's single-primitive writer and coordinate system."""
import json, re, struct, subprocess, sys
from pathlib import Path
from math import pi, sin, cos
import numpy as np
fronts=Path(__file__).resolve().parents[1]/'fronts'
sys.path.append(str(fronts))
import mesh
from mesh import face, box, panel, line, path, finish

def shop_box(k,x,y,z,w,h,d,omit=''):
    """Counters and shelves attached to the display back have no rear face."""
    if abs(z-d+.4)<1e-6: omit+='b'
    box(k,x,y,z,w,h,d,omit)

def metal(rgb): return finish('metal',rgb)
def wood(rgb): return finish('wood',rgb)
def stone(rgb): return finish('stone',rgb)
iron, tin, milk, gold, ink=map(metal,['403d39','a4a6a2','f4efe3','e6b55e','232729'])
oak=wood('996040')

def turn(k,x,y,z,profile,n=12):
    """Closed lathe. Profile is a list of (height,radius), bottom to top."""
    for i in range(n):
        a,b=i*2*pi/n,(i+1)*2*pi/n
        def p(j,t):
            h,r=profile[j]
            return x+r*sin(t),y+h,z+r*cos(t)
        for j in range(len(profile)-1):
            face(k,[p(j,a),p(j,b),p(j+1,b),p(j+1,a)])
        face(k,[(x,y+profile[-1][0],z),p(-1,a),p(-1,b)])
        if y+profile[0][0]>0: face(k,[(x,y+profile[0][0],z),p(0,b),p(0,a)])

class Atlas:
    def __init__(self,n):
        self.n=n
        self.maps=np.zeros((3,n,n,3),dtype='uint8')
        self.rng=np.random.default_rng(5162)
        self.used=[]
    def tile(self,key,x,y,w,h,kind,paint=None):
        assert min(x,y)>=8 and max(x+w,y+h)<=self.n-8
        for l,b,r,t in self.used: assert x+w+16<=l or x>=r+16 or y+h+16<=b or y>=t+16,key
        self.used.append((x,y,x+w,y+h))
        scale=2048/self.n
        mesh.rect[key]=tuple(a*scale for a in (x,y,w,h))
        v,u=np.mgrid[0:h,0:w].astype('f')
        v/=h
        u/=w
        def field(nx,ny):
            m=self.rng.standard_normal((ny+1,nx+1),dtype='f')
            i,j=(u*nx).astype(int),(v*ny).astype(int)
            a,b=u*nx-i,v*ny-j
            return ((1-a)*m[j,i]+a*m[j,i+1])*(1-b)+((1-a)*m[j+1,i]+a*m[j+1,i+1])*b
        grain=self.rng.standard_normal((h,w),dtype='f')
        streak=field(95,3)
        pits=field(52,61)
        shade=grain*2+pits*2+field(11,8)*3
        height=shade*.003
        rough,metallic=157,20
        if kind in ('wall','stone','brick','wood','metal','tin'):
            shade+=grain*3+streak*3+np.minimum(0,pits-1)*4
            if kind=='wood':
                shade+=field(120,5)*15
            if kind in ('wall','brick'):
                rows=12 if kind=='wall' else 24
                row=v*rows
                col=u*(5 if kind=='wall' else 13)+.5*np.floor(row)
                d=np.minimum(np.abs(row-row.round())*h/rows,np.abs(col-col.round())*w/(5 if kind=='wall' else 13))
                joint=np.clip(1.9-d+grain*.28,0,1)
                shade+=self.rng.normal(0,7,(rows+1,30))[row.astype(int),col.astype(int)]
                shade-=joint*58+np.maximum(streak+1,0)*10*(.3+v**5)+v**9*47
                shade+=np.exp(-abs(d-2))*12
            if kind in ('metal','tin'):
                rough,metallic=115,135
                shade+=np.minimum(0,field(17,33)+.83+grain*.19)*33
            else: rough,metallic=205,0
            height=shade*(.002 if kind=='metal' else .007)
        if kind=='glass':
            rough,metallic=53,44
            shade*=.46
        if kind=='sign':
            rough,metallic=105,61
            shade+=np.minimum(0,streak-.3)*8*v**4
        color=(236 if paint is None else paint)+shade[...,None]
        if kind=='glass':
            sky=v<(.27+np.floor(field(6,1)*2)*.042+u*.15)
            color+=(sky*.26+(1-v)*.24)[...,None]*[67,93,112]
            color-=((u*6%1<.4)&(v*6%1<.61)&~sky)[...,None]*[8,9,10]
            color*=1-.46*((2*u-1)**10+(2*v-1)**10)[...,None]
        dy,dx=np.gradient(height)
        normal=np.stack((-dx,dy,np.ones_like(dx)),2)
        normal=127.5+127.5*mesh.unit(normal)
        orm=np.stack(np.broadcast_arrays(246+np.minimum(shade,0)*.65,rough+shade*.4,metallic),2)
        for dst,a in zip(self.maps,(color,normal,orm)):
            dst[y-8:y+h+8,x-8:x+w+8]=np.pad(np.clip(a,0,255).astype('uint8'),((8,8),(8,8),(0,0)),mode='edge')
    def images(self):
        return [subprocess.check_output(['/usr/bin/python3','-B',str(fronts/'paint.py'),'encode',str(self.n)],input=a.tobytes()) for a in self.maps]

def reload_kit(name,expected,resolution):
    doc,parts,pics=mesh.load(name)
    table=json.loads(Path(name.lower()+'.json').read_text())
    assert list(parts)==[r['part'] for r in table['pieces']]==expected
    assert doc['scenes'][0]['nodes']==list(range(len(expected)))
    mat,=doc['materials']
    assert mat.get('alphaMode','OPAQUE')=='OPAQUE' and re.fullmatch('[a-zA-Z]+',mat['name'])
    assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
    assert mat['normalTexture']['index']==1 and mat['occlusionTexture']['index']==mat['pbrMetallicRoughness']['metallicRoughnessTexture']['index']==2
    assert len(pics)==3
    for raw in pics:
        assert raw[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>II',raw,16)==(resolution,resolution)
    rows=['| Part | Width × height × depth (m) | Triangles |','|---|---|---:|']
    for key,(p,n,t,c,idx) in parts.items():
        assert re.fullmatch('[A-Za-z]+',key) and 300<=len(idx)<=3000,(key,len(idx))
        assert np.array_equal(np.unique(idx),np.arange(len(p))),key
        assert all(np.isfinite(a).all() for a in (p,n,t,c)) and 0<=t.min()<=t.max()<=1,key
        v=p[idx]
        cross=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
        assert np.min(np.linalg.norm(cross,axis=1))>1e-9,key
        assert (mesh.unit(cross)[:,None,:]*n[idx]).sum(2).min()>.94,key
        assert abs(p[:,1].min())<1e-5,key
        dims=' × '.join(f'{d:.3f}' for d in np.ptp(p,axis=0))
        rows.append(f'| {key} | {dims} | {len(idx)} |')
    Path('views/Measurements.md').write_text('# '+name+' after import\n\nOne opaque material per mesh.\n\n'+'\n'.join(rows)+'\n')
    return table,parts
