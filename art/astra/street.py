"""Fit the inexpensive elevations to candidate citygen walls. Writes only to ignored target/.
The city is a read-only input. Map-derived output stays local and separate from the original kit.
"""
from pathlib import Path
import json,struct,sys,math
import numpy as np
import bpy
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from far import wall_uv,surface,save,W,Z
from preview import shot,s,args,light,material,block
from mathutils import Vector
city=root.parents[1]/'target/city'
out=root/'target'
out.mkdir(exist_ok=True)

def walls(path):
    # citygen stores unshared A0 B0 B1, A0 B1 A1 triangles and vertical UVs in floors.
    with path.open('rb') as f:
        f.seek(12)
        length,tag=struct.unpack('<I4s',f.read(8))
        assert tag==b'JSON'
        doc=json.loads(f.read(length))
        binary=f.tell()+8
        def read(ix,n):
            a=doc['accessors'][ix]
            view=doc['bufferViews'][a['bufferView']]
            assert a['componentType']==5126 and 'byteStride' not in view
            f.seek(binary+view.get('byteOffset',0)+a.get('byteOffset',0))
            return np.frombuffer(f.read(a['count']*4*n),dtype='<f4').reshape(-1,n)
        for node in doc['nodes']:
            if not node['name'].startswith('houses_'): continue
            data=doc['meshes'][node['mesh']]['primitives'][0]['attributes']
            p=read(data['POSITION'],3)+np.array(node['translation'])
            uv=read(data['TEXCOORD_0'],2)
            starts=np.flatnonzero((uv[:,1]<0)&(uv[:,0]==0))
            for j in starts[starts+5<len(p)]:
                levels=uv[j+2,1]
                if levels not in (3,4) or uv[j+1,0]<2 or uv[j+1,1]!=uv[j,1]: continue
                if not (np.array_equal(p[j],p[j+3]) and np.array_equal(p[j+2],p[j+4])): continue
                x,z,y=p[j]
                a,_,b=p[j+1]
                top=p[j+2,1]
                ground=top-(top-z)*levels/(levels-uv[j,1])
                yield np.array([x,-y]),np.array([a,-b]),ground,top,int(levels),z

def candidates():
    streets=json.loads((city/'city.json').read_text())['streets']
    samples=np.array([p for r in streets if r['name']=='Nizami Street' for p in r['line']])
    assert len(samples)>5,'Nizami missing from city.json'
    for tile in sorted(city.glob('tile_*.glb')):
        for a,b,ground,top,floors,foot in walls(tile):
            mid=(a+b)/2
            length=np.linalg.norm(b-a)
            if length<5.1: continue
            direction=(b-a)/length
            normal=np.array([direction[1],-direction[0]])
            delta=samples[:,:2]-mid
            distances=np.sum(delta*delta,axis=1)
            k=np.argmin(distances)
            distance=math.sqrt(distances[k])
            if not 4<distance<22 or delta[k]@normal<distance*.88: continue
            if abs(samples[k,2]-ground)>1.35: continue
            yield tile.stem,a,b,ground,top,floors,foot,normal,samples[k]

def project(matches,img):
    vertices,uv=[],[]
    for key,a,b,g,t,n,foot,norm,road in matches:
        count=round(np.linalg.norm(b-a)/W)
        # Split long walls at a pier, keep pairs of balconies together.
        i=0
        while i<count:
            left=count-i
            width=5 if left>7 and left%7 in (1,2,3,5) else min(7,left)
            begin={2:8,3:0,4:9,5:8,6:0,7:0}[width]
            x,y=a+(b-a)*i/count+norm*.038
            u,v=a+(b-a)*(i+width)/count+norm*.038
            def span(bottom,top,low,high):
                vertices.extend([(x,y,bottom),(u,v,bottom),(u,v,top),(x,y,top)])
                uv.extend(wall_uv(begin+.012,begin+width-.012,low,high))
            span(foot,g,.04,.12)
            if n==4:
                span(g,t,0,Z)
            else:
                cut=4.4+3.85
                join=g+(t-g)*cut/(Z-3.85)
                span(g,join,0,cut)
                span(join,t,cut+3.85,Z)
            i+=width
    return surface('Nizami_Trial',vertices,uv,img)

def close_wall(match):
    # A removable detail layer for one wall. Existing city collision stays authoritative.
    key,a,b,g,t,n,foot,norm,road=match
    bpy.ops.import_scene.gltf(filepath=str(root/'Bays.glb'))
    originals=list(bpy.context.selected_objects)
    parts={o.data.name:o.data for o in originals}
    for o in originals: bpy.data.objects.remove(o,do_unlink=True)
    count=round(np.linalg.norm(b-a)/W)
    step=(b-a)/count
    sx=np.linalg.norm(step)/W
    sz=(t-g)/(Z-(4-n)*3.85)
    built=[]
    def put(name,slot,z):
        point=a+step*slot+norm*.315
        obj=bpy.data.objects.new(name,parts[name])
        obj.location=(*point,g+z*sz)
        obj.rotation_euler.z=math.atan2(step[1],step[0])
        obj.scale=(sx,1,sz)
        s.collection.objects.link(obj)
        built.append(obj)
    shutter=material('Closed',(.085,.101,.094))
    layout=['Display','Books','Display','Closed','Cafe','Tea','Cafe','Closed','Display','Books','Display','Display','Closed']
    for i in range(count):
        shop=layout[i%len(layout)]
        put('Display' if shop=='Closed' else shop,i+.5,0)
        if shop=='Closed':
            point=a+step*(i+.5)+norm*.416
            for k in range(25):
                bar=block(shutter,*point,g+(.464+k*.087)*sz,1.928*sx,.063,.091*sz)
                bar.rotation_euler=(.19,0,math.atan2(step[1],step[0]))
                built.append(bar)
        for level in range(n-1):
            height=4.4+level*3.85
            balcony=(i%4==(2 if level==1 else 1) and i+1<count)
            put('French' if balcony else 'Lace' if (i+level)%3==0 else 'Window',i+.5,height)
            if level==0: put('Frieze',i+.5,height)
            if balcony:
                put('Balcony' if level==0 else 'Lattice',i+1,height)
                if (i+level)%5==1: put('Boxwood',i+1,height)
        put('Crown',i+.5,4.4+(n-1)*3.85)
        if i>0 and i%4==0: put('Cooler',i,9.17)
    # A narrow plinth reaches the original foundation on sloping roads.
    center=(a+b)*.5+norm*.164
    bpy.ops.mesh.primitive_cube_add(size=1,location=(*center,(g+foot)*.5))
    plinth=bpy.context.object
    plinth.dimensions=(count*sx*W,.372,g-foot)
    plinth.rotation_euler.z=math.atan2(step[1],step[0])
    plinth.data.materials.append(material('Foot',(.16,.128,.092)))
    built.append(plinth)
    bpy.ops.object.select_all(action='DESELECT')
    for o in built: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'Detail_Trial.glb'),export_format='GLB',use_selection=True)
    print('NEAR WALL',key,count,'bays',len(built),'placements',sum(len(o.data.loop_triangles) for o in built),'triangles')
    return built

def compare(match,overlay):
    key,a,b,g,t,n,foot,norm,road=match
    mid=(a+b)/2
    p=road.copy()
    p[2]+=1.42
    direction=(b-a)/np.linalg.norm(b-a)
    target=mid+direction*11
    aim=(*target,g+4.4)
    light.rotation_euler=Vector((-.8,.85,-1.24)).to_track_quat('-Z','Y').to_euler()
    s.view_settings.exposure=.6
    args.append('draft')
    detail=close_wall(match)
    bpy.ops.import_scene.gltf(filepath=str(city/(key+'.glb')))
    s.cycles.samples=5
    for grey in [True,False]:
        overlay.hide_render=grey
        for o in detail: o.hide_render=grey
        shot('street_grey' if grey else 'street',p,aim,22,1200,760)

if __name__=='__main__':
    matches=list(candidates())
    assert matches
    bpy.ops.import_scene.gltf(filepath=str(root/'House_Far.glb'))
    far=bpy.context.selected_objects[0]
    img=next(node.image for node in far.data.materials[0].node_tree.nodes if node.type=='TEX_IMAGE')
    bpy.data.objects.remove(far,do_unlink=True)
    overlay=project(matches,img)
    save(overlay,out/'Nizami_Trial.glb')
    total=sum(np.linalg.norm(m[1]-m[2]) for m in matches)
    links=[]
    lat=math.radians(40.37)
    ky=111132.954-559.822*math.cos(2*lat)+1.175*math.cos(4*lat)
    kx=111412.84*math.cos(lat)-93.5*math.cos(3*lat)
    for i,(key,a,b,g,t,n,foot,norm,p) in enumerate(matches):
        coord=f'{40.37+p[1]/ky:.6f}%2C{49.8425+p[0]/kx:.6f}'
        heading=round(math.degrees(math.atan2(-norm[0],-norm[1])))%360
        url='https://www.google.com/maps/@?api=1&map_action=pano&viewpoint='+coord+'&heading='+str(heading)
        links.append(f'{i}. {key} · {n} levels · {np.linalg.norm(b-a):.1f} m · [Map](https://www.google.com/maps/search/?api=1&query={coord}) · [Street View]({url})')
        print(i,key,'width',round(np.linalg.norm(b-a),1),'base difference',round(g-p[2],2),'eye',np.round(p,2),'distance',round(np.linalg.norm((a+b)/2-p[:2]),1))
    (out/'lookups.md').write_text('# Nizami Street filming points\n\n© OpenStreetMap contributors and Overture Maps Foundation, ODbL. Heights: 3D-GloBFP, Che et al. 2024, CC BY 4.0. Links request nearby panoramas if available.\n\n'+'\n'.join(links)+'\n')
    print(f'STREET FIT OK — {len(matches)} candidate walls, {total:.1f} m')
    if '--' in sys.argv:
        chosen=int(sys.argv[-1])
        assert 0<=chosen<len(matches)
        overlay.hide_render=True
        other=project(matches[:chosen]+matches[chosen+1:],img)
        compare(matches[chosen],other)
