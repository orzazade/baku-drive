"""Independent measurements and cut-plane checks on the binary glTF."""
from collections import Counter,defaultdict
from pathlib import Path
import json,re,struct
import numpy as np

def read():
    raw=Path('Balconies.glb').read_bytes()
    magic,v,total,size,tag=struct.unpack_from('<4sIII4s',raw)
    assert (magic,v,total,tag)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+size])
    assert struct.unpack_from('<I4s',raw,20+size)==(doc['buffers'][0]['byteLength'],b'BIN\0')
    def block(i):
        b=doc['bufferViews'][i]
        start=size+28+b['byteOffset']
        return raw[start:start+b['byteLength']]
    def get(i):
        a=doc['accessors'][i]
        return np.frombuffer(block(a['bufferView']),{5123:'<u2',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
    assert len(doc['images'])==len(doc['textures'])==3
    for image in doc['images']:
        data=block(image['bufferView'])
        assert data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>II',data,16)==(1024,1024)
    for mat in doc['materials']:
        assert mat['name'].isalpha() and mat.get('alphaMode','OPAQUE')=='OPAQUE'
        assert mat['normalTexture']['index']==1 and mat['occlusionTexture']['index']==2
        assert mat['pbrMetallicRoughness']['metallicRoughnessTexture']['index']==2
    assert len(doc['nodes'])==len(doc['meshes'])==58
    assert doc['scenes']==[dict(nodes=list(range(58)))]
    for j,node in enumerate(doc['nodes']):
        m=doc['meshes'][j]
        key=m['name']
        assert node==dict(mesh=j,name=key) and re.fullmatch('[A-Za-z]+',key)
        assert 1<=len(m['primitives'])<=4
        groups={}
        for prim in m['primitives']:
            mat=doc['materials'][prim['material']]['name']
            assert mat not in groups
            groups[mat]=tuple(get(prim['attributes'][a]) for a in ('POSITION','NORMAL','TEXCOORD_0','COLOR_0'))+(get(prim['indices']).reshape(-1,3),)
        yield key,groups

def measure(key,group):
    count=0
    for mat,(p,n,uv,c,idx) in group.items():
        assert np.array_equal(np.unique(idx),np.arange(len(p))),key
        assert all(np.isfinite(a).all() and len(a)==len(p) for a in (p,n,uv,c)),key
        assert 0<=uv.min() and uv.max()<=1 and 0<=c.min() and c.max()<=1,key
        t=p[idx].astype(float)
        v=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        area=np.linalg.norm(v,axis=1)
        assert area.min()>1e-10,(key,area.min())
        dot=(v[:,None,:]*n[idx]).sum(2)/area[:,None]
        assert dot.min()>.05,(key,mat,dot.min(),t[dot.min(1).argmin()])
        assert np.max(abs(np.linalg.norm(n,axis=1)-1))<1e-5
        assert not (abs(t[:,:,2])<1e-7).all(1).any(),(key,'back inside wall')
        # Check each closed shell independently of its exported normals. Cut faces
        # and intentional open runs are checked by their edge profiles below.
        check_shells(key,t)
        count+=len(idx)
    lo=600 if key.startswith('Bal') else 500 if key.startswith(('Sign','Lamp')) else 60
    assert lo<=count<=3000,(key,count)
    return count

def check_shells(key,t):
    edges=defaultdict(list)
    ids=np.unique(np.round(t.reshape(-1,3),6),axis=0,return_inverse=True)[1].reshape(-1,3)
    for j,(a,b,c) in enumerate(ids):
        for x,y in ((a,b),(b,c),(c,a)):
            edges[min(x,y),max(x,y)].append((j,x<y))
    links=defaultdict(list)
    opened=set()
    for pairs in edges.values():
        if len(pairs)!=2:
            opened.update(i for i,_ in pairs)
            continue
        (a,sa),(b,sb)=pairs
        assert sa!=sb,(key,'edge winding',t[[a,b]])
        links[a].append(b)
        links[b].append(a)
    unseen=set(range(len(t)))
    while unseen:
        component=[unseen.pop()]
        for j in component:
            for k in links[j]:
                if k in unseen:
                    unseen.remove(k)
                    component.append(k)
        if opened.isdisjoint(component):
            tri=t[component]
            vol=(tri[:,0]*np.cross(tri[:,1],tri[:,2])).sum()
            assert vol>0,(key,'inside out',vol,tri[0])

def seam(key,group,axis):
    ends=[]
    values=np.concatenate([v[0][:,axis] for v in group.values()])
    assert np.allclose([values.min(),values.max()],[0,1] if axis else [-.5,.5],atol=1e-6),key
    for at in ((0,1) if axis else (-.5,.5)):
        section=Counter()
        for m,(p,n,uv,c,idx) in group.items():
            on=abs(p[:,axis]-at)<1e-6
            assert not on[idx].all(1).any(),(key,'end cap',at)
            for a,b in zip(idx.T,np.roll(idx.T,-1,axis=0)):
                for i,j in zip(a[on[a]&on[b]],b[on[a]&on[b]]):
                    def point(k):
                        return tuple(np.rint(np.r_[np.delete(p[k],axis),n[k],c[k]]*1e5).astype(int))
                    section[m,tuple(sorted((point(i),point(j))))]+=1
        assert section,(key,at)
        ends.append(section)
    assert ends[0]==ends[1],(key,'cut mismatch',list((ends[0]-ends[1]).keys())[:1],list((ends[1]-ends[0]).keys())[:1])

def check_contract(rows,parts):
    by_name={row['part']:row for row in rows}
    kinds={'Scroll':'iron','Plain':'iron','Fan':'iron','Baluster':'stone','Panel':'solid',
           'Plaster':'solid','White':'glazed','Brown':'glazed','Tin':'tin','Wood':'wood','Glass':'glass'}
    def expect(key,kind,role):
        r=by_name[key]
        assert (r['of'],r['role'])==(kind,role),key
        return r
    for family,kind in kinds.items():
        prefix='Bal'+family
        mid=expect(prefix+'Mid',kind,'metre')
        end=expect(prefix+'End',kind,'end')
        assert end['h']==mid['h'] and end['w']==.15
        if kind in ('iron','stone'): expect(prefix+'Foot',kind,'foot')
        if kind in ('glazed','tin'):
            other=expect(prefix+'BMid',kind,'metre')
            assert all(mid[k]==other[k] for k in ['w','h','out'])
        # The right-hand slab cut on the left end must continue the mid's
        # entire underside, including its inset drip edge, up to the rail.
        def slab(key,x):
            pos=parts[key]['TintStone'][0]
            sel=pos[(abs(pos[:,0]-x)<1e-6)&(pos[:,1]<.15)]
            return {tuple(v) for v in np.round(sel[:,1:],5)}
        a=slab(prefix+'Mid',-.5)
        assert a and a==slab(prefix+'End',.075),prefix
        for width,depth in [(1.2,.6),(1.5,.6),(3.2,.9),(7,1.5),(12,1.5)]:
            run=width-2*end['w']
            n=round(run)
            assert .75<=run/n<=1.35
            span=mid['w']*run/n
            centres=[-width/2+.075]+[span*(i+.5-n/2) for i in range(n)]+[width/2-.075]
            sizes=[end['w']]+[span]*n+[end['w']]
            assert np.allclose(np.diff(centres),[(a+b)/2 for a,b in zip(sizes,sizes[1:])])
            assert abs(mid['out']*depth/.9-end['out']*depth/.9)<1e-6
    for style in ('Flat','Barrel','Stripe'):
        a=expect('Awn'+style+'Mid',style.lower(),'metre')
        b=expect('Awn'+style+'End',style.lower(),'end')
        assert a['h']==b['h']
    for key in ('Gas','GasDown','GasBend'): expect(key,'gas','more')
    for key in ('CoolerNew','CoolerPair','CoolerOld'): expect(key,'cooler','more')
    for key,d in [('DishSmall',.6),('DishLarge',.98)]: assert expect(key,'dish','more')['w']==d
    for key in ('LampLantern','LampShade'): expect(key,'lamp','more')
    for key in ('Flag','Meter','Cables','Camera','Plaque','Washing'): expect(key,key.lower(),'more')
    for suffix,role in [('','metre'),('Top','end'),('Foot','foot')]: expect('Pipe'+suffix,'pipe',role)
    for suffix,role in [('Box','metre'),('End','end'),('Blade','sign'),('Plaque','sign')]: expect('Sign'+suffix,'sign',role)

def check():
    rows=json.loads(Path('parts.json').read_text())
    parts=dict(read())
    assert list(parts)==[r['part'] for r in rows] and len(parts)==58
    assert Counter(r['of'] for r in rows)==dict(iron=9,stone=3,solid=4,glazed=6,tin=3,wood=2,glass=2,
        flat=2,barrel=2,stripe=2,sign=4,cooler=3,dish=2,gas=3,lamp=2,flag=1,meter=1,cables=1,
        camera=1,plaque=1,washing=1,pipe=3)
    check_contract(rows,parts)
    total=tiles=0
    lines=['| Piece | Width × height × projection in m | Triangles | Slots |','|---|---|---:|---:|']
    for row in rows:
        key=row['part']
        g=parts[key]
        p=np.vstack([a[0] for a in g.values()])
        l,y,z=p.min(0)
        r,t,d=p.max(0)
        assert np.allclose([l+r,y,z,r-l,t,d],[0,0,0,row['w'],row['h'],row['out']],atol=1e-5),(key,l,r,y,z,t,d)
        assert row['deep']==0
        if key.startswith('Bal'):
            if key.endswith('End'): assert row['w']<=.15 and row['role']=='end'
            if not key.endswith('Foot'): assert row['out']==.9 and 'TintStone' in g
            if row['of'] in ('glazed','tin','wood'): assert row['h']==(2.8 if row['of']=='wood' else 2.7)
        if key.startswith('Awn'): assert row['out']==1.2 and 'TintCloth' in g
        if key.startswith('Pipe'): assert 'TintMetal' in g
        if key in ('SignBox','SignEnd'): assert row['h']==.7 and row['out']==.12 and 'TintSign' in g
        if key=='SignBlade': assert row['h']==.7 and 'TintSign' in g
        if key=='SignPlaque': assert (row['w'],row['h'])==(.5,.35)
        if key=='Washing': assert row['w']==2.4
        count=measure(key,g)
        total+=count
        if row['role']=='metre' or key in ('Cables','Gas','GasDown'):
            seam(key,g,int(key in ('Pipe','GasDown')))
            tiles+=1
        lines.append(f"| {key} | {row['w']} × {row['h']} × {row['out']} | {count} | {len(g)} |")
    assert tiles==22,tiles
    Path('Sizes.md').write_text('# Measured after reloading Balconies.glb\n\n'+'\n'.join(lines)+'\n')
    print('CHECK OK',len(parts),'parts,',total,'triangles,',tiles,'matching pairs of open cuts, 3 maps')
if __name__=='__main__': check()
