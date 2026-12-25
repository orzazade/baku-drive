"""Make the Nizami kit and a four-sided example. Local coordinates x right, y inside, z up."""
import bpy, sys, random
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from palette import make, COLORS

W, G, H, CAP = 2.8, 4.4, 3.85, .86
A = W/2
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
out = ROOT/'target'
out.mkdir(exist_ok=True)
image,normal = make(out/'stone.png')
mats = []
for name,rough,metal in [('Stone',.79,0),('Glazing',.20,.28),('Hardware',.38,.54)]:
    m = bpy.data.materials.new('M_Nizami_'+name)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    tex=m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=image
    tex.location=(-380,260)
    m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    if name=='Stone':
        bump=m.node_tree.nodes.new('ShaderNodeNormalMap')
        bump.inputs['Strength'].default_value=.63
        bump.location=(-315,-220)
        n=m.node_tree.nodes.new('ShaderNodeTexImage')
        n.image=normal
        n.location=(-630,-220)
        m.node_tree.links.new(n.outputs[0],bump.inputs['Color'])
        m.node_tree.links.new(bump.outputs[0],bs.inputs['Normal'])
    mats.append(m)

m=bpy.data.materials.new('M_Nizami_ShopGlass')
m.use_nodes=True
m.surface_render_method='BLENDED'
bs=m.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value=(.16,.23,.24,1)
bs.inputs['Roughness'].default_value=.125
bs.inputs['Metallic'].default_value=.66
bs.inputs['Alpha'].default_value=.245
mats.append(m)

class Part:
    def __init__(self):
        self.points=[]
        self.faces=[]
        self.uv=[]
        self.slots=[]

    def face(self,k,p,uv=None):
        self.faces.append(tuple(range(len(self.points),len(self.points)+len(p))))
        self.points.extend(p)
        i=list(COLORS).index(k) if k!='pane' else 8
        if uv is None:
            uv=[(0,0),(1,0),(1,1),(0,1)][:len(p)]
        self.uv.extend([((i%4+.016+.968*u)/4,(i//4+.016+.968*v)/4) for u,v in uv])
        self.slots.append(3 if k=='pane' else 1 if k in ('glass','lace','shop','door','cafe') else 2 if k in ('iron','brass') else 0)

    def mesh(self,name):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.points,[],self.faces)
        used=sorted(set(self.slots))
        for i in used: mesh.materials.append(mats[i])
        mesh.polygons.foreach_set('material_index',[used.index(i) for i in self.slots])
        mesh.uv_layers.new().data.foreach_set('uv',[x for pair in self.uv for x in pair])
        mesh.update()
        assert not mesh.validate(),name
        return mesh

def panel(k,x,y,z,w,h,uv=None):
    part.face(k,[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],uv)

def box(k,x,y,z,w,d,h):
    # z is the bottom. Quads share a consistent CCW winding, including the underside.
    a,b=x-w/2,x+w/2
    c,e=y-d/2,y+d/2
    q=[(a,c,z),(b,c,z),(b,e,z),(a,e,z)]
    r=[(X,Y,z+h) for X,Y,_ in q]
    part.face(k,q[::-1])
    part.face(k,r)
    for j in range(4):
        t=(j+1)%4
        part.face(k,[q[j],q[t],r[t],r[j]])

def beam(k,p,q,r,sides=4):
    p,q=Vector(p),Vector(q)
    n=(q-p).normalized()
    a=n.orthogonal().normalized()*r
    b=n.cross(a)
    rim=[a*cos(i*2*pi/sides)+b*sin(i*2*pi/sides) for i in range(sides)]
    for j,t in enumerate(rim):
        u=rim[j-1]
        part.face(k,[tuple(p+u),tuple(p+t),tuple(q+t),tuple(q+u)])

def stroke(k,points,r):
    for a,b in zip(points,points[1:]): beam(k,a,b,r)

def relief(k,points,y,depth):
    # Convex path in the XZ plane.
    front=[(x,y,z) for x,z in points]
    back=[(x,y+depth,z) for x,z in points]
    part.face(k,front)
    part.face(k,back[::-1])
    for i in range(len(points)):
        part.face(k,[front[i],front[i-1],back[i-1],back[i]])

def band(z,h,depth,k='trim',width=W):
    box(k,0,-depth/2+.006,z,width,depth+.012,h)

def rosette(x,y,z,r,petals=8):
    # Cut a shallow flower in the moulding. Each petal has a raised centre vein.
    def point(t,d,depth):
        return (x+r*d*cos(t),y-depth*r,z+r*d*sin(t))
    for i in range(petals):
        t=2*pi*i/petals
        a,b,c,d=point(t,.12,0),point(t-.32,.71,0),point(t,1,.09),point(t+.32,.71,0)
        mid=point(t,.61,.31)
        for p,q in [(a,b),(b,c),(c,d),(d,a)]: part.face('trim',[p,q,mid])
    box('sand',x,y-r*.24,z-r*.116,r*.23,r*.17,r*.232)

def frieze():
    band(3.436,.251,.079,'sand')
    band(3.329,.05,.144)
    band(3.687,.064,.134)
    for i in range(5):
        x=(i-2)*.512
        rosette(x,-.078,3.556,.117)
        for sign in [-1,1]:
            # Paired acanthus leaves between flower heads.
            a=(x+sign*.115,-.076,3.5)
            b=(x+sign*.252,-.076,3.624)
            c=(x+sign*.214,-.076,3.49)
            d=(x+sign*.21,-.12,3.55)
            part.face('trim',[a,b,d] if sign<0 else [b,a,d])
            part.face('trim',[c,a,d] if sign<0 else [a,c,d])
    for i in range(20):
        box('trim',(i-9.5)*.134,-.118,3.743,.074,.042,.05)

def quoin():
    for i in range(12):
        box('trim',0,-.04,i*H/12,.656,.112,H/12-.014)
    for z,h,d in [(0,.136,.173),(3.691,.07,.15),(3.761,.088,.21)]:
        box('trim',0,-d/2,z,.708,d,h)

def upper(style):
    french=style=='French'
    pale=style in ('Lace','Ivory','French')
    frame='trim' if pale else 'wood'
    sill=.09 if french else .76
    top=3.03
    # A single continuous UV field across the four parts of the masonry reveal.
    def wall(l,r,b,t):
        uv=[(x/W+.5,z/H) for x,z in [(l,b),(r,b),(r,t),(l,t)]]
        panel('ashlar',(l+r)/2,0,b,r-l,t-b,uv)
    wall(-A,-.65,0,H)
    wall(.65,A,0,H)
    wall(-.65,.65,0,sill)
    wall(-.65,.65,top,H)
    for s in (-1,1):
        box('sand',s*.665,.102,sill,.045,.214,top-sill)
        box('trim',s*.725,-.041,sill,.148,.098,top-sill)
        box('sand',s*.799,-.024,sill,.03,.056,top-sill)
        box('trim',s*.662,-.087,sill,.037,.055,top-sill)
        box('trim',s*.726,-.072,2.92,.238,.158,.124)
        box('sand',s*.726,-.07,2.86,.188,.16,.055)
        box('trim',s*.726,-.085,2.72,.104,.107,.15)
        relief('sand',[(s*.726-.057,2.81),(s*.726,2.75),(s*.726+.057,2.81),(s*.726,2.87)],-.154,.035)
    box('sand',0,.105,top,1.32,.23,.08)
    box('wood',0,.218,sill-.01,1.34,.09,top-sill+.045)
    cloth=style in ('Lace','Blind')
    panel('lace' if cloth else 'glass',0,.169,sill+.058,1.18,top-sill-.11)
    if style=='Blind':
        for j in range(21):
            box('sand',0,.156,1.96+j*.05,1.18,.012,.035)
    for x in (-.603,0,.603):
        box(frame,x,.124,sill+.027,.061,.092,top-sill-.044)
    for z in (sill+.035,2.43,2.96): box(frame,0,.132,z,1.25,.093,.067)
    if french:
        box(frame,0,.102,.16,1.23,.06,.39)
        for x in (-.3,.3): box('wood',x,.062,.21,.47,.03,.27)
    else:
        box('sand',0,-.035,.24,1.27,.082,.39)
        box('trim',0,-.087,.3,1.14,.036,.28)
        for x in (-.61,.61): box('trim',x,-.103,.45,.122,.145,.26)
    box('trim',0,.014,sill-.089,1.78,.465,.098)
    box('trim',0,-.06,3.025,1.65,.14,.187)
    if style in ('Lace','Ivory','French'):
        for x in (-.727,.727): rosette(x,-.16,2.977,.093,6)
    if style=='Window':
        box('sand',0,-.106,3.204,1.7,.219,.077)
        box('trim',0,-.117,3.275,1.76,.254,.056)
    else:
        lintel()
    if style=='Lace':
        grille()
    band(.005,.057,.08,'sand')
    band(H-.132,.06,.093,'sand')
    band(H-.072,.072,.141)

def lintel():
    box('sand',0,-.094,3.21,1.79,.197,.055)
    box('trim',0,-.117,3.268,1.94,.254,.085)
    box('trim',0,-.156,3.358,2.02,.327,.066)
    relief('trim',[(-.085,2.934),(.085,2.934),(.146,3.277),(-.146,3.277)],-.213,.138)

def grille():
    for i in range(-4,5):
        box('iron',i*.133,-.02,.8,.013,.015,2.17)
    for z in (1.03,2.11,2.68): box('iron',0,-.033,z,1.29,.027,.018)
    for x in (-.4,0,.4):
        for sign in (-1,1):
            points=[]
            for j in range(16):
                t=j*.43
                r=.127-.006*j
                points.append((x+sign*(.068+r*cos(t)), -.048, 1.27+r*sin(t)))
            points.extend([(x,-.048,1.625),(x+sign*.16,-.048,2.1)])
            stroke('iron',points,.011)

def balcony(ornate):
    for z,w,d,h,k in [(-.19,4.83,1.13,.13,'sand'),(-.06,4.97,1.2,.075,'trim'),(.015,4.88,1.17,.035,'base')]:
        box(k,0,-d/2,z,w,d,h)
    if ornate:
        for x in (-1.96,1.96):
            # Curved console under the first-floor slab only.
            for j in range(8):
                d=.22+.8*(1-(j/8)**.55)
                box('trim',x,-d/2,-.27-j*.075,.302-j*.014,d,.082)
            beam('trim',(x-.18,-.827,-.38),(x+.18,-.827,-.38),.183,12)
            for sign in (-1,1):
                spiral=[(x+sign*.182,-.827+(.16-.009*j)*cos(.58*j),-.38+(.16-.009*j)*sin(.58*j)) for j in range(16)]
                stroke('sand',spiral,.026)
    # The lower railing swells out over the pavement, the upper rails are flat lattice.
    for x,y,dx,dy,count in [(-2.36,-1.106,4.72,0,12),(-2.36,-1.106,0,1.106,3),(2.36,-1.106,0,1.106,3)]:
        for z,b in [(.12,.038),(.84,.021),(1.01,.056)]:
            box('iron',x+dx/2,y+dy/2,z,dx+b,dy+b,b)
        for j in range(count+1):
            if dy and j==0: continue
            u,v=x+j*dx/count,y+j*dy/count
            if j%3==0 or j==count:
                box('iron',u,v,.05,.049,.049,1.01)
                box('iron',u,v,.92,.078,.078,.055)
                box('iron',u,v,1.075,.064,.064,.064)
        def rail(t,z):
            bulge=.15*sin(pi*(z-.124)/.74) if ornate and dx and z<.864 else 0
            return (x+t*dx/count,y+t*dy/count-bulge,z)
        for j in range(count):
            stroke('iron',[rail(j+.5+.21*cos(pi*i/5),.936+.069*sin(pi*i/5)) for i in range(11)],.014)
            if ornate:
                for sign in (-1,1):
                    scroll=[]
                    for i in range(16):
                        r=.218-.011*i
                        t=i*.455
                        scroll.append(rail(j+.5+sign*(.22+r*cos(t)),.345+r*sin(t)))
                    stroke('iron',[rail(j+.5,.857),rail(j+.5+sign*.37,.66)]+scroll,.017)
                stroke('iron',[rail(j+.5,.144),rail(j+.5,.39),rail(j+.5,.58),rail(j+.5,.86)],.015)
            else:
                # Mesh of diamonds, clipped at posts and welded visually to the rails.
                for sign in (-1,1):
                    for h in range(2):
                        start=j+h*.5 if sign==1 else j+1-h*.5
                        for row in range(3):
                            a=rail(start,.14+row*.234)
                            b=rail(start+sign*.5,.14+(row+1)*.234)
                            beam('iron',a,b,.012,3)
                            beam('iron',rail(start,.257+row*.234),rail(start+sign*.25,.374+row*.234),.011,3)
                            beam('iron',rail(start+sign*.25,.14+row*.234),rail(start+sign*.5,.257+row*.234),.011,3)

def lettering(word):
    # Hand-drawn capitals in a 4 by 6 grid. A dot over the I distinguishes KİTAB.
    paths={'K':['0006','0346','1340'],'İ':['0020','1016','0626','1718'],
           'T':['0646','2026','1030'],'A':['002640','1131'],'B':['00063645443303','3342413000'],
           'Ç':['4536160501103041','2029'],'Y':['062346','2320'],'E':['40000646','0333'],
           'V':['062046'],' ':[]}
    pitch=.25
    for i,ch in enumerate(word):
        for s in paths[ch]:
            p=[((i-(len(word)-1)/2)*pitch+(int(x)-2)*.039,-.191,2.457+(-1 if z=='9' else int(z))*.039) for x,z in zip(s[::2],s[1::2])]
            stroke('brass',p,.014)

def vestibule():
    # A dark double door with fielded walnut panels and a glazed transom.
    box('wood',0,.051,.073,2.044,.098,2.704)
    for x in (-.485,.485):
        for z,h in [(.215,.52),(.846,1.35)]:
            box('base',x,-.012,z,.781,.057,h)
            box('wood',x,-.05,z+.044,.692,.035,h-.088)
            box('wood',x,-.075,z+.11,.566,.044,h-.22)
        box('wood',x,-.067,2.284,.919,.116,.058)
        box('glass',x,-.024,2.37,.782,.027,.327)
        for i in range(-2,3): box('iron',x+i*.131,-.068,2.374,.014,.024,.332)
        rosette(x,-.107,1.579,.169)
        box('brass',x*.29,-.082,1.051,.061,.068,.226)
        box('brass',x*.29,-.13,1.094,.038,.074,.117)
    for x in (-.96,0,.96):
        box('wood',x,-.035,.075,.102,.163,2.68)
        box('sand',x,-.065,2.234,.179,.162,.08)
    box('base',0,-.163,0,2.06,.564,.09)
    box('iron',0,-.065,3.52,.483,.133,.277)
    # Enamel number plate.
    for x in (-.11,.113):
        box('trim',x,-.141,3.569,.016,.025,.178)
    for z in (3.569,3.654,3.731): box('trim',-.047,-.141,z,.13,.024,.016)
    box('trim',.009,-.141,3.57,.016,.025,.175)

def shop(kind):
    entry=kind in ('Books','Tea')
    paint='red' if kind in ('Tea','Cafe') else 'paint'
    panel('sand',0,.299,0,W,G)
    for side in (-1,1):
        box('sand',side*1.21,.124,0,.38,.285,3.52)
        for i in range(7):
            z=.36+i*.422
            box('trim',side*1.21,.01,z,.38,.145,.395)
            box('trim',side*1.21,-.054,z+.024,.38,.043,.348)
            box('sand',side*1.21,.001,z-.026,.38,.11,.027)
        box('base',side*1.21,-.018,0,.38,.256,.314)
        box('sand',side*1.21,-.069,.315,.38,.211,.066)
        box('trim',side*1.21,-.045,2.88,.38,.17,.15)
    # Segment arch and individual wedge stones.
    box('sand',0,.103,3.026,W,.218,1.36)
    box('sand',0,.166,2.736,2.055,.13,.309)
    def arch(i,r):
        a=(i/11-.5)*1.06
        return (r*sin(a),1.146+r*cos(a))
    for j in range(11):
        r=2.31 if j==5 else 2.239
        relief('trim',[arch(j+.022,2.014),arch(j+.978,2.014),arch(j+.978,r),arch(j+.022,r)],-.164 if j==5 else -.109,.23)
        a,b=arch(j,2.014),arch(j+1,2.014)
        part.face(paint,[(a[0],.063,2.76),(b[0],.063,2.76),(b[0],.063,b[1]),(a[0],.063,a[1])])
        part.face('glass',[(a[0]*.93,.058,2.77),(b[0]*.93,.058,2.77),(b[0]*.93,.058,b[1]-.06),(a[0]*.93,.058,a[1]-.06)])
    for i in range(2,11,2):
        x,z=arch(i,2.014)
        beam('brass',(0,.027,2.756),(x,.027,z-.032),.017)
    if kind=='Portal':
        vestibule()
    else:
        shop_window(kind,entry,paint)
    for z,h,d,k in [(3.906,.061,.139,'sand'),(3.97,.18,.22,'trim'),(4.15,.083,.29,'sand'),(4.233,.095,.356,'trim'),(4.328,.072,.241,'base')]:
        band(z,h,d,k)

def shop_window(kind,entry,paint):
    box(paint,0,.284,0,2.06,.025,2.785)
    panel('door' if entry else 'cafe' if kind=='Cafe' else 'shop',0,.265,.12,1.94,2.535)
    panel('pane',0,-.014,.104,1.947,2.577)
    for sign in (-1,1):
        box(paint,sign*.994,.128,.106,.061,.278,2.63)
    box(paint,0,.13,2.627,1.98,.283,.097)
    if kind=='Cafe':
        for j in range(18):
            x=-.853+.1*j
            h=.21+.017*(j%3)
            box('sand',x,.179,2.6-h,.099,.044,h)
        for x in (-.49,.46):
            beam('iron',(x,.136,1.94),(x,.136,2.64),.008)
            beam('brass',(x,.135,1.94),(x,.135,1.8),.099,12)
    if kind=='Display':
        for i in range(4):
            z=.81+i*.312
            box('wood',0,.169,z,1.89,.169,.03)
            for j in range(10):
                x=(j-4.5)*.175
                h=.181+.011*((5*j+3*i)%9)
                box(['paint','wood','red','sand','base'][(i+3*j)%5],x,.169,z+.03,.137,.145,h)
                box('wood',x-.053,.091,z+.038,.012,.008,h-.012)
                box('brass',x,.092,z+h*.85,.106,.016,.009)
    if kind=='Display':
        # Low tier of outward-facing books in the foreground of the case.
        for i,k in enumerate(('red','sand','paint','wood','red','trim','paint')):
            x=(i-3)*.188
            h=.232+.037*(i%3)
            box(k,x,.085,.47,.162,.043,h)
            box('brass',x,.058,.47+h*.74,.102,.012,.017)
            box('brass',x,.058,.47+h*.35,.039,.012,.045)
    if kind=='Cafe':
        for x in (-.41,.4):
            box('wood',x,.104,.726,.446,.046,.061)
            box('wood',x,.1,.467,.075,.037,.265)
        # The pinched outline of an armudu tea glass on the window.
        for sign in (-1,1):
            stroke('brass',[(sign*x,-.033,z) for x,z in ((.154,1.83),(.076,1.65),(.136,1.496),(.092,1.435),(0,1.435))],.014)
        box('brass',0,-.033,1.404,.433,.023,.02)
    for x in (-.975,0,.975) if entry else (-.973,-.68,.68,.973):
        box(paint,x,.02,.09,.073,.132,2.6)
        box('brass',x,-.054,.115,.013,.016,2.555)
    for z in (.076,2.654,2.743): box(paint,0,.01,z,2.074,.162,.077)
    box('brass',0,-.081,2.684,2.054,.025,.023)
    if entry:
        for s in (-1,1):
            box(paint,s*.49,.002,.14,.895,.161,.34)
            box('brass',s*.49,-.081,.165,.855,.014,.025)
            box('brass',s*.093,-.127,.916,.036,.046,.49)
            for z in (.93,1.37): box('brass',s*.093,-.061,z,.038,.143,.032)
        box('base',0,-.117,0,2.05,.512,.085)
        box(paint,0,-.094,2.37,2.065,.159,.433)
        for z in (2.396,2.776): box('brass',0,-.18,z,2.0,.022,.013)
        lettering('KİTAB' if kind=='Books' else 'ÇAY')
    else:
        box('base',0,-.024,0,2.04,.193,.402)
        box('sand',0,-.069,.397,2.06,.242,.073)
        for i in (-1,0,1):
            box(paint,.657*i,-.127,.061,.609,.022,.281)
        box('trim',0,.002,3.44,W,.095,.431)
        box('sand',0,-.038,3.506,1.72,.109,.294)
        box('trim',0,-.094,3.534,1.654,.036,.24)
def cornice():
    for z,h,d,k in [(0,.125,.19,'trim'),(.125,.18,.118,'sand'),(.305,.071,.26,'trim'),(.376,.227,.179,'sand'),(.603,.072,.41,'trim'),(.675,.07,.46,'sand'),(.745,.086,.532,'trim'),(.831,.029,.546,'slate')]:
        band(z,h,d,k)
    for i in range(7):
        x=(i-3)*.4
        box('trim',x,-.274,.389,.154,.257,.204)
        box('trim',x,-.294,.527,.204,.281,.076)
    for i in range(14): box('trim',(i-6.5)*.2,-.148,.198,.076,.082,.107)

def pipe():
    for i in range(3):
        z=i*H
        beam('base',(0,-.239,z),(0,-.239,z+H),.071,10)
        for h in (.41,2.98):
            beam('iron',(0,-.239,z+h),(0,-.239,z+h+.049),.082,10)
            box('iron',0,-.11,z+h,.039,.2,.04)
    stroke('base',[(0,-.239,0),(0,-.392,-.35),(0,-.392,-.5),(0,-.238,-.72),(0,-.238,-4.1),(0,-.37,-4.24)],.082)
    box('base',0,-.25,H*3,.23,.214,.19)

def ac():
    box('trim',0,-.226,0,.767,.394,.518)
    cx=-.079
    for j in range(24):
        a=j*pi/12
        b=(j+1)*pi/12
        def pt(t,r,y=-.429): return (cx+r*cos(t),y,.26+r*sin(t))
        part.face('iron',[(cx,-.429,.26),pt(a,.207),pt(b,.207)])
        for r in (.053,.096,.137,.177,.21):
            beam('base',pt(a,r,-.439),pt(b,r,-.439),.007,3)
        if j%3==0: beam('trim',pt(a,.018,-.443),pt(a,.213,-.443),.008,3)
    for x in (-.251,.25):
        box('iron',x,-.245,-.057,.046,.454,.059)
        beam('iron',(x,0,-.291),(x,-.384,-.048),.022)
    box('sand',.27,-.426,.086,.1,.015,.055)
    stroke('base',[(.36,-.263,.123),(.453,-.205,.102),(.449,-.1,-.11),(.527,-.03,-.186)],.019)

def planter():
    rng=random.Random(81)
    for x in (-1.76,-.61,.62,1.75):
        box('wood',x,-1.183,.825,.931,.229,.176)
        box('iron',x,-1.196,.973,.962,.25,.039)
        for j in range(70):
            u=x+rng.uniform(-.46,.46)
            y=rng.uniform(-1.35,-1.09)
            z=rng.uniform(.98,1.179)
            for dz,k,r in [(0,'leaf',.076),(.042,'red',.038)]:
                a=rng.uniform(0,pi)
                dx,dy=r*cos(a),r*sin(a)
                part.face(k,[(u-dx,y-dy,z+dz),(u,y,z+dz-r*1.61),(u+dx,y+dy,z+dz),(u,y-.035,z+dz+r)])
                if k=='red':
                    part.face(k,[(u-r,y-.01,z+.03),(u,y-r,z+.02),(u+r,y,z+.06),(u,y+r,z+.04)])

def chimney():
    box('sand',0,0,0,.74,.57,.724)
    box('trim',0,0,.71,.86,.658,.096)
    box('base',0,0,.806,.79,.594,.08)
    box('trim',0,0,.886,.907,.695,.075)

pieces={}
for key,fn in [('Window',upper),('Ivory',upper),('Blind',upper),('Portal',shop),('French',upper),('Lace',upper),('Books',shop),('Tea',shop),('Display',shop),('Cafe',shop),
               ('Balcony',lambda:balcony(True)),('Lattice',lambda:balcony(False)),
               ('Frieze',frieze),('Quoin',quoin),('Chimney',chimney),('Crown',cornice),('Drain',pipe),('Cooler',ac),('Boxwood',planter)]:
    part=Part()
    fn(key) if fn in (shop,upper) else fn()
    pieces[key]=part.mesh(key)
part=Part()
box('slate',0,0,0,W,W,.09)
pieces['Roof']=part.mesh('Roof')
# Return profiles bridge perpendicular courses around a 90 degree outside corner.
part=Part()
for name,z0 in [('Display',0),('Window',G),('Window',G+H),('Window',G+2*H),('Crown',G+3*H)]:
    mesh=pieces[name]
    keys=[k for k in COLORS]
    for f in mesh.polygons:
        if f.normal.y>-.9999: continue
        p=[mesh.vertices[i].co for i in f.vertices]
        if max(v.x for v in p)-min(v.x for v in p)<W-.001 or p[0].y>=-.05: continue
        u,v=mesh.uv_layers[0].data[f.loop_start].uv
        d=-p[0].y
        lo,hi=min(v.z for v in p),max(v.z for v in p)
        box(keys[int(v*4)*4+int(u*4)],d/2,-d/2,lo+z0,d,d,hi-lo)
pieces['Return']=part.mesh('Return')
def place(name,x=0,y=0,z=0,a=0):
    obj=bpy.data.objects.new(name,pieces[name])
    scene.collection.objects.link(obj)
    obj.location=(x,y,z)
    obj.rotation_euler.z=a
    return obj

def export(path,objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(ROOT/path),export_format='GLB',use_selection=True,export_cameras=False,export_lights=False)

kit=[place(k) for k in pieces]
export('Bays.glb',kit)
for o in kit: bpy.data.objects.remove(o,do_unlink=True)
rows= [('Display Books Display Portal Cafe Tea Cafe',0,0,0),
       ('Display Display Portal Cafe Tea',7*W,0,pi/2),
       ('Cafe Display Display Books Display Display Cafe',7*W,5*W,pi),
       ('Display Display Books Display Display',0,5*W,3*pi/2)]
for face,(row,x,y,a) in enumerate(rows):
    names=row.split()
    length=len(names)
    def put(k,i,z): return place(k,x+W*i*cos(a),y+W*i*sin(a),z,a)
    for j,name in enumerate(names):
        put(name,j+.5,0)
        for f in range(3):
            spans=([0,3] if f!=1 else [3]) if length==7 else [2]
            style='French' if j in spans else ('Window' if f==2 else ('Ivory','Lace','Blind','Ivory','Lace')[(j+face+f)%5])
            if (face==1 and j<2 or face==0 and j>=5) and f<2: style='Lace'
            put(style,j+.5,G+f*H)
            if f==0: put('Frieze',j+.5,G)
            if j in spans:
                put('Balcony' if f==0 else 'Lattice',j+1,G+f*H)
                if (j+f+face)%3==0: put('Boxwood',j+1,G+f*H)
        put('Crown',j+.5,G+H*3)
    for i in (.117,2 if length==5 else 5,length-.117):
        for f in range(3): put('Quoin',i,G+f*H)
    put('Return',length,0)
    put('Drain',2 if length==7 else 1,G)
    put('Cooler',5 if length==7 else 4,G+H+1.02)
    if face%2:
        for dz in (.34,.91): put('Cooler',2,G+H+dz)
    if face%2==0:
        for i in (1,3.5,6):
            place('Chimney',x+W*i*cos(a)-sin(a)*.72,y+W*i*sin(a)+cos(a)*.72,G+3*H+CAP,a)
for i in range(7):
    for j in range(5): place('Roof',(i+.5)*W,(j+.5)*W,G+H*3+CAP-.09)
export('House.glb',list(scene.objects))
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Nizami.blend'),compress=True)
print('Built',len(scene.objects),'placements,',len(pieces),'kit meshes')
