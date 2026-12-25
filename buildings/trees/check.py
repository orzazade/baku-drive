"""Read the finished Trees.glb back from the disk and measure everything the game relies on. Ends with 0 only when all is right.

blender -b --factory-startup --python-exit-code 1 -P check.py -- [glb=Trees.glb] [same=Other.glb]
same = a second build, which must be the same file byte for byte.
"""
import sys, json, struct
import numpy as np
from pathlib import Path

root = Path(__file__).resolve().parent
args = dict(a.split('=',1) for a in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []))
asset = Path(args.get('glb',root/'Trees.glb'))
side = asset.with_suffix('.json')
sheet = json.loads((side if side.exists() else root/'trees.json').read_text())

# Height, width, trunk at 1 m of the set the game was planted with, and the most triangles.
BIG,SMALL,BUSH,HEDGE = 300_000,150_000,60_000,80_000
want = {
    'EldarPineA': (9.8,6.8,.368,BIG), 'EldarPineB': (7.6,5.4,.375,BIG), 'EldarPineC': (11.6,7.8,.396,BIG),
    'OliveA': (4.25,4,.536,SMALL), 'OliveB': (4.95,4,.371,SMALL),
    'PlaneA': (12.5,9,.578,BIG), 'PlaneBare': (12.403,8.393,.578,BIG), 'PlaneB': (14.4,9,.582,BIG),
    'MulberryA': (6,6,.58,SMALL), 'MulberryBare': (5.874,5.455,.58,SMALL), 'AcaciaA': (8,7,.354,BIG),
    'CypressA': (9,1.6,.19,SMALL), 'CypressB': (6,1.2,.142,SMALL), 'PalmA': (7,4.5,.371,SMALL), 'PalmB': (4,3.7,.316,SMALL),
    'BushRound': (1.2,1.2,0,BUSH), 'BushCloud': (1.6,1.55,.118,BUSH), 'HedgePiece': (.9,2,0,HEDGE),
    'Oleander': (2.2,2.05,0,BUSH), 'TreePit': (.15,1.2,0,BUSH),
}
SETTING = {'EldarPineA':'boulevard','EldarPineB':'hill','EldarPineC':'park','OliveA':'yard','OliveB':'park','PlaneA':'street','PlaneBare':'street',
    'PlaneB':'park','MulberryA':'yard','MulberryBare':'yard','AcaciaA':'street','CypressA':'park','CypressB':'park','PalmA':'boulevard',
    'PalmB':'boulevard','BushRound':'park','BushCloud':'street','HedgePiece':'street','Oleander':'boulevard','TreePit':'street'}
LIMED = {'PlaneA','PlaneBare','MulberryA','MulberryBare','AcaciaA'}
KEYS = ['height_m','crown_width_m','depth_m','trunk_width_at_1m_m','best','triangles']
bad = []
def need(ok,*text):
    if not ok: bad.append(' '.join(map(str,text))); print('WRONG',bad[-1],flush=True)

data = asset.read_bytes()
magic,version,total,size,kind = struct.unpack('<4sIII4s',data[:20])
need((magic,version,total,kind)==(b'glTF',2,len(data),b'JSON'),'file head')
doc = json.loads(data[20:20+size]); blob = data[28+size:]
need(len(data)<=80e6,'file is',len(data)/1e6,'MB, at most 80')
need('extensionsRequired' not in doc and 'extensionsUsed' not in doc,'extensions')
need([n['name'] for n in doc['nodes']]==list(want)==list(sheet),'names of the 20 pieces',{n['name'] for n in doc['nodes']}^set(want))
need([m['name'] for m in doc['materials']]==['Bark','Leaves'],'materials')
for m in doc['materials']:
    need(m.get('alphaMode','OPAQUE')=='OPAQUE' and 'baseColorTexture' in m['pbrMetallicRoughness'],m['name'],'opaque with a picture')
    need(m.get('doubleSided',False)==(m['name']=='Leaves'),m['name'],'sides')
need(len(doc['images'])==3 and all('bufferView' in i and 'uri' not in i for i in doc['images']),'three pictures inside the file')
for im in doc['images']:
    v = doc['bufferViews'][im['bufferView']]; d = blob[v['byteOffset']:v['byteOffset']+v['byteLength']]
    k = 2; w = h = 0
    while d[:2]==b'\xff\xd8' and k<len(d):       # size from the JPEG head
        if d[k+1] in (0xC0,0xC1,0xC2): h,w = struct.unpack('>HH',d[k+5:k+9]); break
        k += 2+struct.unpack('>H',d[k+2:k+4])[0]
    need(w==h and w in (1024,2048),im['name'],w,h); print(im['name'],w,h,len(d)//1000,'kB')

def read(i):
    a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]
    t = {5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]; n = dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']]
    q = np.frombuffer(blob,t,a['count']*n,v['byteOffset']+a.get('byteOffset',0)).reshape(-1,n)
    return q/float(np.iinfo(t).max) if a.get('normalized') else q

wood = {}
for node in doc['nodes']:
    name = node['name']
    if name not in want: continue
    mesh = doc['meshes'][node['mesh']]; row = sheet[name]; H,W,T,most = want[name]
    need(set(node)=={'name','mesh'} and mesh['name']==name,name,'node without any move')
    need(list(row)==KEYS and row['best']==SETTING[name],name,'keys of trees.json')
    need([p['material'] for p in mesh['primitives']]==([0] if name.endswith('Bare') else [0,1]),name,'Bark, then Leaves')
    allp,tris = [],0
    for p in mesh['primitives']:
        at = p['attributes']; leafy = p['material']==1
        need(set(at)=={'POSITION','NORMAL','TEXCOORD_0','COLOR_0'},name,'attributes')
        P,N,C,U = (read(at[k]).astype(float) for k in ('POSITION','NORMAL','COLOR_0','TEXCOORD_0')); F = read(p['indices']).reshape(-1,3).astype(int)
        P = np.stack((P[:,0],-P[:,2],P[:,1]),1); N = np.stack((N[:,0],-N[:,2],N[:,1]),1); U = np.stack((U[:,0],1-U[:,1]),1)
        need(all(np.isfinite(a).all() for a in (P,N,C,U)) and F.max()<len(P),name,'numbers')
        need(np.allclose(np.linalg.norm(N,axis=1),1,atol=1e-3),name,'normals of length 1')
        need(np.ptp(C[:,1])>.04 and np.allclose(C[:,3],1),name,'vertex colours vary')
        used = np.zeros(len(P),bool); used[F] = True
        need(used.mean()>.995,name,'points without a triangle',1-used.mean())
        c = np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); area = np.linalg.norm(c,axis=1)/2
        need((area>1e-9).all(),name,'triangles of no size',int((area<=1e-9).sum()))
        agree = (c*N[F].sum(1)).sum(1)>0
        need(agree.mean()>(.93 if leafy else .985),name,'Leaves' if leafy else 'Bark','sides turned out',round(agree.mean(),4))
        if leafy:
            edge = np.linalg.norm(P[F]-P[np.roll(F,1,1)],axis=2).max(1)
            if not name.startswith(('Palm','TreePit')):
                need(edge.max()<.26,name,'a leaf longer than 25 cm',edge.max())
                need(np.ptp(np.log(C[:,1]+.02))>.7,name,'leaves all of one colour')
            need((np.floor(U[F].min(1)[:,0]*4+1e-6)==np.floor(U[F].max(1)[:,0]*4-1e-6)).all(),name,'a leaf over the edge of its picture')
        else:
            wood[name] = (P,F)
            lime = (U[F][:,:,0].min(1)>.5)&(U[F][:,:,0].max(1)<.75)
            if name in LIMED: need(lime.any() and abs(P[F[lime]][:,:,2].max()-1.2)<.002,name,'whitewash to 1.2 m')
            elif name!='TreePit': need(not lime.any(),name,'whitewash where none belongs')
        allp.append(P); tris += len(F)
    A = np.concatenate(allp)
    need(tris==row['triangles']<=most,name,tris,'triangles, at most',most)
    lo,hi = A.min(0),A.max(0)
    need(abs(lo[2]+(0 if name=='TreePit' else .4))<.005,name,'lowest point',lo[2])
    foot = wood[name][0]; foot = foot[np.abs(foot[:,2])<.05][:,:2]
    need(np.linalg.norm((foot.min(0)+foot.max(0))/2)<.09,name,'pivot in the middle of the foot',(foot.min(0)+foot.max(0))/2)
    for k,(is_,was) in dict(height=(hi[2],H),width=(hi[0]-lo[0],W)).items():
        need(abs(is_/was-1)<=.10,name,k,round(is_,3),'was',was)
    need(np.allclose((hi[2],hi[0]-lo[0],hi[1]-lo[1]),[row[k] for k in KEYS[:3]],atol=.002),name,'sizes in trees.json')
    need(abs(row['trunk_width_at_1m_m']-T)<=.15*T,name,'trunk',row['trunk_width_at_1m_m'],'was',T)
    if T and name!='BushCloud':       # width of the slice through the trunk alone: all that hangs together with its lowest point
        P,F = wood[name]; on = np.zeros(len(P),bool); on[P[:,2]<lo[2]+.001] = True; was = 0
        while on.sum()!=was:
            was = on.sum(); on[F[on[F].any(1)]] = True
        F = F[on[F].all(1)]; q = P[F]; z = q[:,:,2]-1
        cut = []
        for a,b in ((0,1),(1,2),(2,0)):
            m = z[:,a]*z[:,b]<0; t = z[m,a]/(z[m,a]-z[m,b]); cut.append(q[m,a]+(q[m,b]-q[m,a])*t[:,None])
        cut = np.concatenate(cut)
        need(abs(np.ptp(cut[:,0])-row['trunk_width_at_1m_m'])<.02,name,'trunk measured',np.ptp(cut[:,0]),'written',row['trunk_width_at_1m_m'])
    if name=='HedgePiece': need(abs(hi[0]-1)<.002 and abs(lo[0]+1)<.002 and abs(hi[1]-lo[1]-.6)<.002,name,'2.00 by 0.60 m')
    print(f'{name:13s} {tris:7d} triangles  {hi[2]:6.2f} high {hi[0]-lo[0]:5.2f} wide {hi[1]-lo[1]:5.2f} deep  trunk {row["trunk_width_at_1m_m"]:.3f}')
for family in ('Plane','Mulberry'):
    a,b = wood[family+'A'],wood[family+'Bare']
    need(all(np.array_equal(x,y) for x,y in zip(a,b)),family,'winter tree is the same wood')
if 'same' in args: need(Path(args['same']).read_bytes()==data,'two builds are not the same file')
print(f'{len(data)/1e6:.1f} MB, {sum(r["triangles"] for r in sheet.values())} triangles')
if bad:
    print('FAIL',len(bad),'things are wrong'); sys.exit(1)
print('PASS',len(want),'pieces read back and checked'+(', two builds give the same file' if 'same' in args else ''))
