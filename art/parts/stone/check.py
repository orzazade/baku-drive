"""Read the finished GLB, catalog and JPEGs. No build-time objects or expected meshes."""
import re,sys,subprocess
from masonry import load,unit,np,Path,json

def decode(raw,fmt):
    code="""import io,sys
from PIL import Image
im=Image.open(io.BytesIO(sys.stdin.buffer.read()))
assert im.format==sys.argv[1] and im.size==(2048,2048) and im.mode=='RGB'
sys.stdout.buffer.write(im.tobytes())"""
    pixels=subprocess.check_output(['/usr/bin/python3','-c',code,fmt],input=raw)
    return np.frombuffer(pixels,dtype=np.uint8).reshape(2048,2048,3)

def close(a,b):
    assert np.allclose(a,b,rtol=0,atol=.00001),(name,a,b)

def edge(k,axis,value):
    p,n,t,c,idx=parts[k]
    mask=np.abs(p[:,axis]-value)<1.e-6
    assert mask.any() and not mask[idx].all(axis=1).any(),(k,'missing end or cap')
    # Express the return in the frame of the next straight piece.
    order={0:[1,2],1:[0,2],2:[1,0]}[axis]
    if axis==2: n=np.column_stack((-n[:,2],n[:,1],n[:,0]))
    verts=np.column_stack((p[:,order],n,t-np.round(t),c))
    data=set()
    for tri in idx[mask[idx].sum(1)==2]:
        a,b=tri[mask[tri]]
        data.add(tuple(sorted(tuple(np.rint(verts[j]*10000).astype(int)) for j in (a,b))))
    assert data,k
    return data

def fits(k,p):
    # Sample all triangle edges as well as vertices. A chord cuts at most
    # 0.6 mm off the analytic semicircle on the thirteen wedge stones.
    pts=np.concatenate([p,(p+np.roll(p,1,axis=1))*.5]).reshape(-1,3)
    x,y,z=pts.T
    if k=='TrimKey':
        r=np.hypot(x,np.maximum(0,y-1.45))
        assert r.min()>=.64935,(k,'arched clear radius',r.min())
        assert (abs(r-.65)<.00002).sum()>100
    else:
        mask=(y>1.e-5)&(y<1.59999)
        assert abs(x[mask]).min()>=.64999,k
        for sign in (-1,1):
            assert ((abs(x-sign*.65)<.00001)&(abs(y)<.00001)).any()
        assert ((abs(y-1.6)<.00001)&(abs(x)<.001)).any()

spec={}
def entry(k,of,role,w,h):
    spec[k]=(of,role,w,h)
for k in ['Plain','Ears','Hood','Pediment','Arch','Key','Rich','Stalin']:
    entry('Trim'+k,dict(Rich='hood',Stalin='plain').get(k,k.lower()),'trim',1.3,2.1 if k=='Key' else 1.6)
for k,h in [('Sill',.132),('SillBrackets',.45)]:
    entry(k,'sill','sill',1.3,h)
lines=dict(Band=.17,BandWide=.326,CorniceSmall=.3,Cornice=.6,CorniceLarge=1,Dentil=.6,
           Bracket=.9,BracketDeep=.9,Parapet=.9,Balustrade=1,Ledge=.12,Canopy=.24)
for k,h in lines.items():
    for suffix in ('','Corner'):
        entry(k+suffix,re.match('[A-Z][a-z]+',k)[0].lower(),'metre',1,h)
columns=dict(Pilaster=.6,Fluted=.6,Column=.5,Quoin=.5)
for k,w in columns.items(): entry(k,k.lower(),'metre',w,1)
entry('PostFoot','pilaster','metre',.7,.5)
for k,h in [('Plain',.254),('Ionic',.408),('Leaf',.523)]: entry('Cap'+k,k.lower(),'metre',.75,h)
for k,w,h in [('Medallion',.9,.9),('Mask',.5,.5),('Relief',1.6,.8),('Rosette',.4,.4),
              ('Garland',1.6,.5),('ButaPanel',.8,1.2),('Shebeke',1,1),('Cartouche',1.2,.9),
              ('Urn',.496,1),('Gable',3,1.6)]:
    entry(k,'mask' if k=='Mask' else 'medallion' if k in ('Medallion','Rosette','Urn') else 'relief','more',w,h)

doc,parts,images=load('Stone')
table=json.loads(Path('parts.json').read_text())
assert len(table)==len(parts)==len(doc['nodes'])==52
assert set(spec)==set(parts)=={r['part'] for r in table}
assert sorted(doc['scenes'][0]['nodes'])==list(range(52))
mat,=doc['materials']
assert mat['name']=='TintStone' and mat.get('alphaMode','OPAQUE')=='OPAQUE'
assert len(images)==3 and doc['textures']==[{'source':j} for j in range(3)]
base=mat['pbrMetallicRoughness']
assert base['baseColorTexture']['index']==0 and mat['normalTexture']['index']==1
assert base['metallicRoughnessTexture']['index']==mat['occlusionTexture']['index']==2
for row in table:
    name=row['part']
    assert name.isascii() and name.isalpha()
    of,role,w,h=spec[name]
    assert (row['of'],row['role'],row['w'],row['h'])==spec[name],name
    p,n,t,c,i=parts[name]
    assert len(p)==len(n)==len(t)==len(c) and np.isfinite(np.column_stack((p,n,t,c))).all()
    assert np.array_equal(np.unique(i),np.arange(len(p))),name
    close(np.linalg.norm(n,axis=1),1)
    a,b,d=p[i].transpose(1,0,2)
    normals=np.cross(b-a,d-a)
    assert np.linalg.norm(normals,axis=1).min()>1e-10,name
    assert (n[i]*unit(normals)[:,None,:]).sum(2).min()>.12,(name,'winding')
    # The most exposed cut face must look outwards, even if all normals are reversed.
    front=p[i].mean(1)[:,2]
    assert (normals[front.argmax(),2]>0 or
            (normals[front>front.max()-.005,2]>0).any()),(name,'front')
    a,b,d=t[i].transpose(1,0,2)
    area=(b-a)[:,0]*(d-a)[:,1]-(d-a)[:,0]*(b-a)[:,1]
    assert abs(area).min()>1.e-11,(name,'UV collapse')
    assert 12<=len(i)<(2500 if name.startswith('Cap') else 3001)
    if of in ('cornice','dentil','bracket'): assert 60<=len(i)<=600,name
    left,low,back=p.min(0)
    right,top,out=p.max(0)
    corner=name.endswith('Corner')
    close([back,out],[-row['deep'],row['out']])
    close(back,-.5 if corner else 0)
    if role=='trim':
        assert row['top']==('round' if name=='TrimKey' else 'flat')
        fits(name,p[i])
        for sx,sy in [(.75,.75),(.75,1.35),(1.35,.75),(1.35,1.35)]:
            scale=np.array([sx,sy,1.])
            scaled=p[i]*scale
            a,b,d=scaled.transpose(1,0,2)
            assert (np.cross(b-a,d-a)[:,None,:]*(n[i]/scale)).sum(2).min()>0,name
            # Include midpoints because a straight jamb has only end vertices.
            x,y,z=((scaled+np.roll(scaled,1,axis=1))*.5).reshape(-1,3).T
            if name=='TrimKey':
                clear=np.hypot(x/sx,np.maximum(0,y/sy-1.45))
                assert .64935<clear.min()<.65001,name
            else:
                close(abs(x[(y>0)&(y<1.599*sy)]).min(),.65*sx)
        close([left+right,low],[0,-.68 if name=='TrimStalin' else 0])
    else:
        close([low,top],[-h,0] if role=='sill' else [0,h])
        if corner: close([left,right],[-.5,out])
        elif role=='sill': close([left,right],[-.873,.873])
        else: close([left,right],[-w*.5,w*.5])
    if name in lines:
        e=edge(name,0,-.5)
        assert e==edge(name,0,.5)==edge(name+'Corner',0,-.5)==edge(name+'Corner',2,-.5),name
    if name in columns: assert edge(name,1,0)==edge(name,1,1),name
    if name=='Canopy': close(out,1)
print('GEOMETRY OK',len(parts),'parts,',sum(len(r[-1]) for r in parts.values()),
      'triangles, 12 straight and corner profiles, 4 shafts, 8 clear openings, 32 stretch cases, one TintStone')
for j,raw in enumerate(images):
    a=decode(raw,'PNG')
    if j==0: assert 205<a.mean()<246 and a.std()>5
    if j==1: assert a[:,:,2].mean()>226
    if j==2: assert not a[:,:,2].any()
spans=json.loads(Path('walls.json').read_text())
assert spans==dict(stone=4,rustic=4.2,plaster=4,brick=2,tile=2,granite=3.6,panel=6)
for name in spans:
    rows=dict(stone=16,rustic=12,brick=26,tile=20,granite=4,panel=2).get(name)
    for tag in ('color','normal','arm'):
        a=decode(Path('walls',name,tag+'.jpg').read_bytes(),'JPEG')
        if tag=='color':
            assert 205<a.mean()<245 and a.std()>4,name
            if rows:
                light=a.mean((1,2))
                for j in range(rows):
                    center=round(2048*j/rows)
                    assert light[center]<light.mean()-9,(name,j,'course')
        elif tag=='normal':
            assert a[:,:,2].mean()>222
            if rows:
                # The top edge of each course falls towards the mortar above it.
                g=a[:,:,1].mean(1)
                assert g[:10].min()<118 and g[-10:].max()>138,(name,'green')
        else:
            assert a[:,:,2].mean()<3 and a[:,:,0].mean()>190
        # Compare wrapped neighbours to the same joint one course in.
        for axis,count in enumerate([rows,dict(stone=10,rustic=7,brick=8,tile=20,granite=6,panel=2).get(name)]):
            tile=a.swapaxes(0,axis).astype('f')
            def delta(j): return abs(tile[j]-tile[j-1]).mean()
            indices=[round(2048*j/count) for j in range(1,count)] if count else range(4,2048,55)
            assert delta(0)<max(delta(j) for j in indices)*2.5+6,(name,tag,axis)
print('SURFACES OK 3 embedded maps and 21 wall JPEGs, 2048 square, 7 repeats, DirectX walls')
