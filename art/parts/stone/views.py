"""Cycles views of the reloaded GLB. Camera and exposure based on art/fronts/views.py."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
rows=json.loads((root/'parts.json').read_text())
table={r['part']:r for r in rows}
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(root/'Stone.glb'))
parts={o.name:o.data for o in s.objects}
assert set(parts)==set(table)
for o in list(s.objects):
    bpy.data.objects.remove(o,do_unlink=True)
s.render.engine='CYCLES'
s.cycles.samples=3
s.cycles.max_bounces=2
s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=95
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.25
sky=bpy.data.worlds.new('Sky')
s.world=sky
sky.use_nodes=True
bg=sky.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.76,.85,1.,1)
bg.inputs[1].default_value=.91

def put(label,data,p):
    o=bpy.data.objects.new(label,data)
    s.collection.objects.link(o)
    o.location=p
    return o
sun=bpy.data.lights.new('Sun','SUN')
sun.energy=4.2
sun.angle=.035
sun.color=(1.,.85,.68)
put('Sun',sun,(0,0,10)).rotation_euler=Vector((.81,.69,-.951)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Road')
eye=put('Road',cam,(0,0,0))
s.camera=eye
def mat(name,rgb):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*rgb,1)
    return m
def block(m,x,y,z,w,d,h):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2))
    ob=bpy.context.object
    ob.dimensions=(w,d,h)
    ob.data.materials.append(m)
    return ob
def shot(label,d,aim,span,width,height,side=.18):
    eye.location=(d*side,-d,1.4)
    eye.rotation_euler=(Vector(aim)-eye.location).to_track_quat('-Z','Y').to_euler()
    cam.lens=36*d/span
    s.render.resolution_x=width
    s.render.resolution_y=height
    s.render.filepath=str(root/'target'/(label+'.jpg'))
    bpy.ops.render.render(write_still=True)

grey=mat('Pavement',(.28,.255,.22))
ink=mat('Scale',(.048,.061,.074))
block(grey,0,0,-.159,52,10,.159)
block(mat('Road',(.087,.084,.079)),0,0,-.217,240,240,.063)
block(mat('Kerb',(.4,.393,.355)),0,-3,-.155,52,.18,.157)
def tint(m,rgb):
    tree=m.node_tree
    base=tree.nodes['Principled BSDF'].inputs[0]
    mul=tree.nodes.new('ShaderNodeMixRGB')
    mul.blend_type='MULTIPLY'
    mul.inputs[0].default_value=1
    mul.inputs[2].default_value=(*rgb,1)
    tree.links.new(base.links[0].from_socket,mul.inputs[1])
    tree.links.new(mul.outputs[0],base)

tint(bpy.data.materials['TintStone'],(.91,.734,.47))
def figure(x):
    for z,w,h in [(1.594,.113,.156),(1.448,.07,.093),(1.214,.225,.31),(.936,.176,.162)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=(x,-.22,z))
        o=bpy.context.object
        o.scale=(w,w*.74,h)
        o.data.materials.append(ink)
    for side in (-1,1):
        for a,y,z,w,d,h,angle in [(.226,-.22,.799,.085,.111,.612,.103),(.109,-.22,.037,.131,.153,.906,.053),(.129,-.266,0,.136,.25,.089,0)]:
            block(ink,x+side*a,y,z,w,d,h).rotation_euler.y=-side*angle

def piece(name,x,z,w=None,h=None,y=0,angle=0):
    o=put(name,parts[name],(x,y,z))
    o.rotation_euler.z=angle
    if w: o.scale.x=w/table[name]['w']
    if h: o.scale.z=h/table[name]['h']
    return o

if 'singles' in sys.argv:
    keep=set(s.objects)
    backdrop=mat('Slate',(.175,.188,.195))
    block(backdrop,0,1.16,0,16,1,6)
    figure(1.23)
    for k,r in table.items():
        o=piece(k,-.32,max(.14,1.03-r['h']/2) if r['role']!='trim' else .71 if k=='TrimStalin' else .07)
        if r['role']=='sill': o.location.z+=r['h']
        corner=k.endswith('Corner')
        if corner: o.rotation_euler.z=-math.pi/4
        if k=='Gable': o.location.x=-.65
        for d in (4,15):
            span=4.81 if k=='Gable' else 4.23 if r['role']=='trim' else 3.97
            shot(k+str(d),d,(-.4 if k=='Gable' else 0,-.1,1.19 if r['role']=='trim' else .982),span,416,300,.28 if d==4 else -.155)
        bpy.data.objects.remove(o,do_unlink=True)
    for o in set(s.objects)-keep: bpy.data.objects.remove(o,do_unlink=True)
    print('SINGLES OK',len(table)*2)

def wall_material(kind,rgb):
    m=mat(kind,rgb)
    tree=m.node_tree
    shader=tree.nodes['Principled BSDF']
    for tag in ['color','normal','arm']:
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(root/'walls'/kind/(tag+'.jpg')))
        if tag=='color':
            tree.links.new(tex.outputs[0],shader.inputs[0])
            tint(m,rgb)
        else:
            tex.image.colorspace_settings.name='Non-Color'
            sep=tree.nodes.new('ShaderNodeSeparateColor')
            tree.links.new(tex.outputs[0],sep.inputs[0])
            if tag=='arm':
                tree.links.new(sep.outputs[1],shader.inputs['Roughness'])
            else:
                inv=tree.nodes.new('ShaderNodeMath')
                inv.operation='SUBTRACT'
                inv.inputs[0].default_value=1
                tree.links.new(sep.outputs[1],inv.inputs[1])
                rgbnode=tree.nodes.new('ShaderNodeCombineColor')
                for j in range(3):
                    tree.links.new(inv.outputs[0] if j==1 else sep.outputs[j],rgbnode.inputs[j])
                nm=tree.nodes.new('ShaderNodeNormalMap')
                tree.links.new(rgbnode.outputs[0],nm.inputs['Color'])
                tree.links.new(nm.outputs[0],shader.inputs['Normal'])
    return m

def trial():
    sizes=json.loads((root/'walls.json').read_text())
    front=[wall_material('rustic',(.632,.493,.327)),wall_material('stone',(.82,.637,.411)),
           wall_material('stone',(.763,.665,.49))]
    shade=mat('Void',(.011,.015,.019))
    reveal=mat('Reveal',(.48,.36,.23))
    block(shade,0,.325,0,13.98,.19,10.8)
    def plane(i,points):
        mesh=bpy.data.meshes.new('Masonry')
        mesh.from_pydata(points,[],[list(range(len(points)))])
        mesh.materials.append(front[i])
        uv=mesh.uv_layers.new()
        for j,(x,y,z) in enumerate(points):
            uv.data[j].uv=((x+y)/sizes['rustic' if i==0 else 'stone'],z/sizes['rustic' if i==0 else 'stone'])
        put('Wall',mesh,(0,0,0))
    def bay(i,x,w,a,b,trim,sill):
        z=a+.82
        roundtop=trim=='TrimKey'
        h=2.1 if roundtop else 1.6
        l,r=x-.65,x+.65
        top=z+h
        def patch(u,v,c,d):
            plane(i,[(u,0,c),(v,0,c),(v,0,d),(u,0,d)])
        patch(x-w/2,l,a,b)
        patch(r,x+w/2,a,b)
        patch(l,r,a,z)
        patch(l,r,top,b)
        if roundtop:
            for j in range(32):
                def pt(t): return x-.65*math.cos(t),0,z+1.45+.65*math.sin(t)
                p,q=pt(j*math.pi/32),pt((j+1)*math.pi/32)
                arr=[p,q]
                if j!=15: arr.append((q[0],0,top))
                if j!=16: arr.append((p[0],0,top))
                plane(i,arr)
        for t in [l,r]: block(reveal,t,.116,z,.003,.231,h)
        block(reveal,x,.116,top-.002,1.3,.23,.002)
        piece(trim,x,z)
        piece(sill,x,z)
    for j in range(3):
        a=j*3.6
        for k in range(3):
            bay(int(j>0),-7+(k+.5)*7/3,7/3,a,a+3.6,
                'TrimKey' if j==0 else ('TrimArch' if k==1 else 'TrimPediment') if j==1 else 'TrimRich','SillBrackets')
            bay(2,(k+.5)*7/3,7/3,a,a+3.6,'TrimStalin' if j else 'TrimEars','Sill')
        for x in (-7,7):
            plane(0 if not j else 2,[(x,0,a),(x,5,a),(x,5,a+3.6),(x,0,a+3.6)])
    def course(k,z):
        # Each outer return takes half a metre from both wall runs.
        for sign in [-1,1]:
            piece(k+'Corner',7*sign,z,angle=0 if sign==1 else -math.pi/2)
            for j in range(7): piece(k,sign*(j+.5)*6.5/7,z,6.5/7)
            for j in range(4): piece(k,sign*7,z,y=j+1,angle=sign*math.pi/2)
    for z,k in [(0,'BandWide'),(3.35,'BandWide'),(7.16,'Band'),(10.06,'Band')]:
        course(k,z)
    for sign,k in [(-1,'Bracket'),(1,'BracketDeep')]:
        piece(k+'Corner',sign*7,10.23,angle=0 if sign==1 else -math.pi/2)
        for j in range(7): piece(k,sign*(j+.5)*6.5/7,10.23,6.5/7)
        for j in range(4): piece(k,sign*7,10.23,y=j+1,angle=sign*math.pi/2)
    for sign,k in [(-1,'Balustrade'),(1,'Parapet')]:
        piece(k+'Corner',sign*7,11.13,angle=0 if sign==1 else -math.pi/2)
        for j in range(7): piece(k,sign*(j+.5)*6.5/7,11.13,6.5/7)
        for j in range(4): piece(k,sign*7,11.13,y=j+1,angle=sign*math.pi/2)
    piece('Gable',-3.5,11.13,y=-.31)
    for x in [-6.729,-.235]: piece('Urn',x,12.13)
    for j in range(10):
        piece('Quoin',-6.805,j,.39)
    for x in [.155,2.333,4.667,6.75]:
        piece('PostFoot',x,3.68,.56)
        for j in range(5): piece('Fluted',x,4.18+j*1.095,.45,1.095)
        piece('CapPlain',x,9.655,.57,.342)
    for x in [-4.667,-2.333]:
        piece('Medallion',x,2.315,.675,.675)
        piece('Mask',x,5.44)
    for j in range(3): piece('Garland',1.1667+2.3333*j,6.46,1.54,.514)
    figure(.065)
    s.cycles.samples=7
    shot('WallNear',8,(0,0,4.53),18.23,1900,1460,.035)
    shot('WallFar',25,(0,0,5.96),21.8,1900,1350,.135)
    shot('Turn',8,(6,0,5.25),12.85,1200,1320,1.66)
    print('TRIAL OK',len(parts),'available, 14 m, 8 m / 25 m, side return')
if 'detail' in sys.argv:
    # Low-angle sidelight and a longer lens reveal the smaller relief work.
    s.cycles.samples=8
    support=block(mat('Stone ground',(.445,.354,.225)),0,.2,0,9,.4,4)
    for k in ['Mask','Relief','ButaPanel','CapLeaf','CapIonic','Medallion','Cartouche','Shebeke']:
        r=table[k]
        o=piece(k,0,1.4-r['h']/2)
        shot(k+'Detail',3,(0,-r['out']*.55,1.4),max(r['w']*1.4,r['h']*1.51),640,510,.19)
        bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.objects.remove(support,do_unlink=True)
    print('DETAIL OK 8')
if 'wall' in sys.argv: trial()
