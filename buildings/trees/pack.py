"""Write the .glb by hand: one mesh and one node per plant, two materials, three pictures inside.
Whole numbers for colours (8 bit) and leaf picture places (16 bit) keep the file a third smaller than Blender's own export.
Axes: Blender x right, y back, z up -> glTF x right, y up, z to the viewer."""
import json, struct
import numpy as np


def write(path,plants,pictures):
    """plants = [(name, bark, leaves or None)], each a tuple of points, normals, colours, picture places, triangles."""
    blob = bytearray(); views,accs,meshes,nodes = [],[],[],[]
    def view(data,target=None):
        while len(blob)%4: blob.append(0)
        v = dict(buffer=0,byteOffset=len(blob),byteLength=len(data))
        if target: v['target'] = target
        blob.extend(data); views.append(v)
        return len(views)-1
    def acc(a,kind,code,norm=False,box=False,target=34962):
        e = dict(bufferView=view(a.tobytes(),target),componentType=code,count=len(a) if kind!='SCALAR' else a.size,type=kind)
        if norm: e['normalized'] = True
        if box: e['min'],e['max'] = [float(x) for x in a.min(0)],[float(x) for x in a.max(0)]
        accs.append(e)
        return len(accs)-1
    turn = lambda a: np.stack((a[:,0],a[:,2],-a[:,1]),1).astype('<f4')
    seen = {}
    for name,*parts in plants:
        prims = []
        for m,part in enumerate(parts):
            if part is None: continue
            if id(part[0]) in seen:           # a winter tree points to the wood of its summer tree, it costs nothing
                prims.append(seen[id(part[0])]); continue
            p,n,c,t,f = part
            t = np.stack((t[:,0],1-t[:,1]),1)
            c = np.hstack((np.round(np.clip(c,0,1)*255),np.full((len(c),1),255))).astype('u1')
            n = n/np.linalg.norm(n,axis=1,keepdims=True)
            at = dict(POSITION=acc(turn(p),'VEC3',5126,box=True),NORMAL=acc(turn(n),'VEC3',5126))
            if m: at['TEXCOORD_0'] = acc(np.round(np.clip(t,0,1)*65535).astype('<u2'),'VEC2',5123,norm=True)
            else: at['TEXCOORD_0'] = acc(t.astype('<f4'),'VEC2',5126)
            at['COLOR_0'] = acc(c,'VEC4',5121,norm=True)
            prims.append(dict(attributes=at,indices=acc(f.astype('<u2' if len(p)<65536 else '<u4').ravel(),'SCALAR',5123 if len(p)<65536 else 5125,target=34963),material=m))
            seen[id(part[0])] = prims[-1]
        meshes.append(dict(name=name,primitives=prims)); nodes.append(dict(name=name,mesh=len(meshes)-1))
    images = [dict(name=k,mimeType='image/jpeg',bufferView=view(data)) for k,data in pictures]
    while len(blob)%4: blob.append(0)
    doc = dict(asset=dict(version='2.0',generator='baku trees'),scene=0,scenes=[dict(name='Trees',nodes=list(range(len(nodes))))],
        nodes=nodes,meshes=meshes,
        materials=[dict(name='Bark',normalTexture=dict(index=1),pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.88)),
                   dict(name='Leaves',doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=2),metallicFactor=0,roughnessFactor=.62))],
        textures=[dict(sampler=0,source=k) for k in range(3)],images=images,
        samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)],
        accessors=accs,bufferViews=views,buffers=[dict(byteLength=len(blob))])
    js = json.dumps(doc,separators=(',',':')).encode(); js += b' '*(-len(js)%4)
    with open(path,'wb') as out:
        out.write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(blob)))
        out.write(struct.pack('<I4s',len(js),b'JSON')+js)
        out.write(struct.pack('<I4s',len(blob),b'BIN\0')+blob)
