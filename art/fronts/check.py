"""Reload and measure the GLB and all three far maps, independent of the build script."""
import json,sys,struct,re
from pathlib import Path
import numpy as np
from mesh import load,unit
from atlas import decode
from layout import layout

sheet={'Soviet5':(3,3,2.9,4,5),'Tower':(3.3,4.5,3.2,12,20),'Stalin':(3.2,4.6,3.7,4,7),
       'Yard':(2.8,3.2,3.2,1,2),'Soviet9':(3,2.8,2.8,9,9),'Glass':(3,4.5,3.6,6,20)}
def coverage(v,w,h,key):
    # Project only outward-facing triangles. A flipped wall, missing transom or
    # unclosed reveal leaves the backing block visible through this sample grid.
    width,height=191,223
    pts=v[:,:,:2]*[width/w,height/h]+[width*.5-.5,-.5]
    a=pts[:,0]
    ab,ac=pts[:,1]-a,pts[:,2]-a
    area=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
    lo=np.maximum(0,np.ceil(pts.min(1)).astype(int))
    hi=np.minimum([width-1,height-1],np.floor(pts.max(1)).astype(int))
    hit=np.zeros((height,width),bool)
    for j in np.flatnonzero((area>1e-10)&(hi>=lo).all(1)):
        l,b=lo[j]
        r,t=hi[j]+1
        crop=hit[b:t,l:r]
        if crop.all(): continue
        dx=np.arange(l,r)[None,:]-a[j,0]
        dy=np.arange(b,t)[:,None]-a[j,1]
        u=(dx*ac[j,1]-dy*ac[j,0])/area[j]
        f=(dy*ab[j,0]-dx*ab[j,1])/area[j]
        crop|=(u>=-1e-6)&(f>=-1e-6)&(u+f<=1.000001)
    assert hit.all(),(key,'open or inward wall',np.argwhere(~hit)[:3])

def check(name):
    doc,parts,pics=load(name)
    table=json.loads(Path(name+'.json').read_text())
    w,g,h,a,b=sheet[name]
    assert (table['bay'],table['ground'],table['floor'],*table['floors'])==(w,g,h,a,b)
    assert table['kit']==name and table['far']=={'bays':4,'floors':4}
    assert len(parts)==len(table['pieces'])==len(doc['nodes'])
    assert set(parts)=={p['part'] for p in table['pieces']}
    assert len(pics)==3 and len(doc['materials'])==1
    for m in doc['materials']:
        assert re.fullmatch('[A-Za-z]+',m['name']) and m.get('alphaMode','OPAQUE')=='OPAQUE'
        assert m['normalTexture']['index']==1 and m['occlusionTexture']['index']==2
        assert m['pbrMetallicRoughness']['metallicRoughnessTexture']['index']==2
    for tag in ('Color','Normal','Shade'):
        data=Path(name+'_Far_'+tag+'.png').read_bytes()
        pics.append(data)
        im=decode(data)
        assert im.std()>2 and (im.max(2)>0).all(),tag
        if tag=='Normal':
            assert np.abs(np.linalg.norm(im/127.5-1,axis=2)-1).max()<.016
    for raw in pics:
        assert raw[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>II',raw,16)==(2048,2048)
    for role,lo,hi in [('door',1,2),('low',1,2),('shop',3,3),('window',3,5),('balcony',3,6),
                       ('corner',1,1),('wall',1,1),('top',1,1),('band',0,1),('hang',4,6)]:
        assert lo<=sum(p['role']==role for p in table['pieces'])<=hi,role
    rows=['| Mesh | Role | Width × height × depth (m) | Projects (m) | Triangles | Slots |',
          '|---|---|---|---:|---:|---:|']
    total=0
    for spec in table['pieces']:
        key,role=spec['part'],spec['role']
        assert re.fullmatch('[A-Za-z]+',key) and spec['weight']>0
        p,n,t,c,idx=parts[key]
        assert 300<=len(idx)<=3000,(key,len(idx))
        assert np.array_equal(np.unique(idx),np.arange(len(p))),key
        assert all(np.isfinite(v).all() for v in (p,n,t,c)) and t.min()>=0 and t.max()<=1,key
        v=p[idx]
        geom=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
        assert np.min(np.linalg.norm(geom,axis=1))>1e-9,key
        assert np.min((unit(geom)[:,None,:]*n[idx]).sum(2))>.95,key
        # Large planes in the wall or the back of an opening must look into the road.
        flat=np.ptp(v[:,:,2],axis=1)<1e-6
        for z in (0,-.25,-.4):
            mask=flat&(abs(v[:,0,2]-z)<1e-6)&(abs(geom[:,2])>.18)
            assert (geom[mask,2]>0).all(),(key,z)
        l,y,back=p.min(0)
        r,top,deep=p.max(0)
        assert abs(y)<.0001 and abs(deep-spec['deep'])<.0001 and deep<=1.3001,(key,y,deep)
        assert back+table['out']>.004 and back<=.001,(key,back)
        if role in ('window','low','balcony','door','top','wall','shop','band'):
            assert abs(l+w/2)<1e-4 and abs(r-w/2)<1e-4,(key,l,r)
        if role in ('window','low','balcony','door','shop'):
            assert abs(back+(.4 if role=='shop' else .25))<1e-4,(key,back)
        if role not in ('hang','band'):
            expected=g if role in ('door','low','shop') else table['top'] if role=='top' else h
            assert abs(top-expected)<1e-4,(key,top,expected)
            if role!='corner': coverage(v,w,expected,key)
        assert l<=0<=r and r-l<=w+.001,key
        total+=len(idx)
        dims=' × '.join('%.3f'%v for v in p.max(0)-p.min(0))
        rows.append(f'| {key} | {role} | {dims} | {deep:.3f} | {len(idx):,} | 1 |')
    for far in (False,True):
        placements=list(layout(table,far))
        assert all(k in parts for k,*_ in placements)
        assert len({(key,x,y) for key,x,y,sx in placements})==len(placements)
        roles={p['part']:p['role'] for p in table['pieces']}
        levels={}
        for key,x,y,sx in placements:
            if roles[key] in ('window','door','shop','balcony','low','wall'):
                levels.setdefault(y,[]).append((key,x,sx))
        assert len(levels)==(4 if far else b if b<=7 else a)
        for row in levels.values():
            assert abs(sum(sx*w for key,x,sx in row)-(4*w if far else 24))<1e-5
            assert all(p[0]!=q[0] for p,q in zip(row,row[1:]+(row[:1] if far else [])))
        assert all(x+(parts[k][0][:,0]*sx).max()<=(2*w if far else 12.1)+.001 for k,x,y,sx in placements)
    Path('views/'+name+'.md').write_text('# '+name+'\n\n'+'\n'.join(rows)+'\n')
    print('CHECK OK',name,len(parts),'parts,',total,'triangles, 1 material, 3 embedded + 3 far maps, 24 m and 4 × 4 layouts')
if __name__=='__main__':
    for name in sys.argv[1:] or sheet:
        check(name)
