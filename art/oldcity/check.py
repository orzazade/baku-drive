"""Measure shipped GLBs independently of the model builders."""
import json,re,runpy,struct,sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.append('../fronts')
from mesh import load,unit
from atlas import decode
from layout import layout
coverage=runpy.run_path('../fronts/check.py')['coverage']

def inspect(name,budget,validate):
    doc,parts,pics=load(name)
    assert len(parts)==len(doc['nodes']) and doc['scenes'][0]['nodes']==list(range(len(parts)))
    mat,=doc['materials']
    assert re.fullmatch('[A-Za-z]+',mat['name']) and mat.get('alphaMode','OPAQUE')=='OPAQUE'
    pbr=mat['pbrMetallicRoughness']
    assert [tex['index'] for tex in (pbr['baseColorTexture'],mat['normalTexture'],mat['occlusionTexture'],pbr['metallicRoughnessTexture'])]==[0,1,2,2]
    assert len(pics)==3
    for pic in pics:
        assert pic.startswith(b'\x89PNG\r\n\x1a\n') and struct.unpack_from('>II',pic,16)==(2048,2048)
        assert decode(pic).std()>2
    lines=['| Part | Width × height × depth (m) | Triangles | Slots |','|---|---|---:|---:|']
    for key,(p,n,t,c,i) in parts.items():
        assert re.fullmatch('[A-Za-z]+',key) and 300<=len(i)<=budget,(key,len(i))
        assert np.array_equal(np.unique(i),np.arange(len(p))),key
        assert all(np.isfinite(a).all() for a in (p,n,t,c)) and t.min()>=0 and t.max()<=1,key
        v=p[i]
        g=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
        assert np.linalg.norm(g,axis=1).min()>1e-9,key
        assert (unit(g)[:,None]*n[i]).sum(2).min()>.95,key
        validate(key,p.min(0),p.max(0),v)
        dims=' × '.join(f'{a:.3f}' for a in np.ptp(p,axis=0))
        lines.append(f'| {key} | {dims} | {len(i):,} | 1 |')
    Path('views/'+name+'.md').write_text('# '+name+'\n\n'+'\n'.join(lines)+'\n')
    print('CHECK OK',name,len(parts),'meshes,',sum(len(a[-1]) for a in parts.values()),'triangles, 1 opaque material, 3 embedded 2048 maps')
    return parts

def houses():
    table=json.loads(Path('OldCity.json').read_text())
    assert (table['kit'],table['bay'],table['floor'],table['ground'],table['floors'],table['out'],table['top'])==('OldCity',2.6,3.3,3.4,[2,3],.41,.46)
    assert Counter(p['role'] for p in table['pieces'])==dict(door=2,low=3,shop=3,window=4,balcony=4,corner=1,wall=1,top=1,hang=4)
    specs={p['part']:p for p in table['pieces']}
    def bay(key,low,hi,v):
        l,b,d=low
        r,t,z=hi
        spec=specs[key]
        role=spec['role']
        assert spec['weight']>0 and abs(z-spec['deep'])<1e-5 and 0<z<=1.3
        assert abs(b)<.0001 and l<=0<=r and r-l<=2.601 and -.405<d<=.001,(key,low,hi)
        if role in ('door','window','balcony','low','shop'):
            assert abs(d+(.4 if role=='shop' else .25))<1e-5
        if role=='hang': return
        height=3.4 if role in ('low','shop','door') else .46 if role=='top' else 3.3
        assert abs(t-height)<1e-5
        if role!='corner':
            assert abs(l+1.3)<1e-5 and abs(r-1.3)<1e-5
            coverage(v,2.6,height,key)
    parts=inspect('OldCity',3000,bay)
    assert set(parts)==set(specs)
    assert table['far']==dict(bays=4,floors=4)
    for tag in ('Color','Normal','Shade'):
        pic=Path('OldCity_Far_'+tag+'.png').read_bytes()
        assert struct.unpack_from('>II',pic,16)==(2048,2048)
        im=decode(pic)
        assert im.std()>2 and (im.max(2)>0).all()
        if tag=='Normal': assert np.abs(np.linalg.norm(im/127.5-1,axis=2)-1).max()<.016
    for far in (False,True):
        rows={}
        for k,x,y,sx in layout(table,far):
            if specs[k]['role'] not in ('corner','hang','top'):
                rows.setdefault(y,[]).append((k,x,sx))
        assert len(rows)==(4 if far else 3)
        for row in rows.values():
            assert abs(sum(s*2.6 for k,x,s in row)-(10.4 if far else 24))<1e-5
            assert all(a!=b and abs(x+1.3*s-u+1.3*t)<1e-5 for (a,x,s),(b,u,t) in zip(row,row[1:]))
    assert 4-2*max(p['deep'] for p in specs.values() if p['role'] in ('door','shop','low'))>2.6
    print('LAYOUT OK 24 × 4 m lane, 4 × 4 repeat, 3 far maps')

def rays(v,x,y):
    """Z intersections and outward signs at an X,Y sample."""
    a=v[:,0]
    ab,ac=v[:,1]-a,v[:,2]-a
    d=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
    ok=np.abs(d)>1e-9
    dx,dy=x-a[:,0],y-a[:,1]
    safe=np.where(ok,d,1)
    f=(dx*ac[:,1]-dy*ac[:,0])/safe
    g=(dy*ab[:,0]-dx*ab[:,1])/safe
    hit=ok&(f>=-1e-6)&(g>=-1e-6)&(f+g<=1.000001)
    return sorted(zip((a[:,2]+f*ab[:,2]+g*ac[:,2])[hit],d[hit]))

def walls():
    specs={q['name']:(q['length'],q['height']) for q in json.loads(Path('Wall.json').read_text())}
    assert specs==dict(WallRun=(4,8),WallRunB=(4,8),WallRunC=(4,8),WallEnd=(4,8),WallTower=(7,10))
    def validate(k,low,hi,v):
        w,h=specs[k]
        assert np.allclose(low[:2],[-w/2,-2]) and np.allclose(hi[:2],[w/2,h])
        if k.startswith('WallRun'):
            for x in (-1.9999,-1.5,-.5,.5,1.5,1.9999):
                for y in (-1.962,1.411,4.133,5.987):
                    a=rays(v,x,y)
                    assert a[0][1]<0<a[-1][1] and 1.74<a[-1][0]-a[0][0]<=1.801,(k,x,y,a)
                if abs(x)<1.99:
                    assert not rays(v,x,6.69) and rays(v,x+.24,6.69)
                    assert rays(v,x,7.82)
        if k=='WallTower':
            for x in (-2.6,-.096,2.6):
                a=rays(v,x,3.123)
                assert a[0][1]<0<a[-1][1]
    parts=inspect('Wall',20000,validate)
    assert set(parts)==set(specs)
    edges=[]
    for k in specs:
        if not k.startswith('WallRun'): continue
        p=parts[k][0]
        for side in (-2,2):
            edges.append(set(map(tuple,p[np.abs(p[:,0]-side)<1e-6,1:].round(5))))
    assert all(e==edges[0] for e in edges),[len(e) for e in edges]
    assert len({parts[k][0].tobytes() for k in specs if k.startswith('WallRun')})==3
    print('WALL OK matching course edges, 3 variants, open slits, 1.8 m body, 2 m skirts')

def places():
    placement,=json.loads(Path('places.json').read_text())
    assert placement==dict(name='Caravanserai',lat=40.36690575,lon=49.8373335,turn=270,replaces=[299450010])
    dims=dict(Caravanserai=(48.011,6.199,16.067),StoneArch=(3.8,4.259,1.65),
              Pots=(1.304,1.077,1.09),CarpetRack=(2.434,2.159,.714),Fountain=(1.573,2.105,.72))
    def validate(k,low,hi,v):
        assert np.allclose(hi-low,dims[k],atol=.003),(k,hi-low)
        if k!='Caravanserai':
            assert abs(low[1])<1e-6 and np.allclose((hi+low)[[0,2]],0,atol=.0001)
        else:
            # Check all nine surveyed roof corners, including the return into the yard.
            roof=v.reshape(-1,3)
            roof=roof[np.abs(roof[:,1]-4.544)<.001][:,[0,2]]
            for x,z in [(-23.924,-6.999),(-21.348,7.517),(3.581,7.704),(23.757,7.865),
                        (23.924,-5.962),(18.072,-6.132),(18.072,.255),(-13.597,-.263),(-14.807,-7.865)]:
                assert np.linalg.norm(roof-[x,z],axis=1).min()<.005
        if k in ('StoneArch','Caravanserai'):
            x=0 if k=='StoneArch' else 3.581
            w=1.49 if k=='StoneArch' else 1.32
            for offset in (-w,-.25,0,.25,w):
                for h in (.17,1.4,1.87):
                    assert not rays(v,x+offset,h),(k,offset,h)
            for sign in (-1,1):
                hits=rays(v,x+sign*1.787,1.43)
                assert hits[0][1]<0<hits[-1][1],(k,hits)
            assert rays(v,x,3.824)
    for name in dims:
        assert set(inspect(name,20000 if name=='Caravanserai' else 3000,validate))=={name}
    print('PLACES OK Multani footprint and placement, passage and pier rays, 4 centred lane props')

if __name__=='__main__':
    houses()
    walls()
    places()
