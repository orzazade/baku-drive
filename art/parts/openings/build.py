"""Hole inserts in final glTF space. X across, Y up, Z towards the street."""
from math import sin,cos,pi,sqrt
import json,struct
from pathlib import Path
import numpy as np
from catalogue import catalogue
from surfaces import pictures,mesh
from mesh import finish,face,box,panel,line,path

iron=finish('metal','333334')
rubber=finish('metal','1e2021')
nickel=finish('metal','b8b4a9')
brass=finish('metal','c69653')
wall=finish('stone','ffffff')
colours=dict(white='f2eee2',brown='895235',dark='453d39',green='396250',grey='9b9e9b',blue='396b87')

def tone(k,f):
    return k[0],tuple(min(1,x*f) for x in k[1])

def contour(w,h,top,inset,z,x=0,y=0):
    a=w/2-inset
    def pt(u,v):return (x+u,y+v,z)
    p=[pt(-a,inset),pt(a,inset)]
    if top=='flat':return p+[pt(a,h-inset),pt(-a,h-inset)]
    if top=='point':
        # Two circular arcs meeting at a cusp.
        return p+[pt(a*(2*cos(t)-1),h-w*.86602540378+2*a*sin(t))
                  for t in np.linspace(0,pi/3,10)]+[
                      pt(-a*(2*cos(t)-1),h-w*.86602540378+2*a*sin(t))
                      for t in np.linspace(pi/3,0,10)[1:]]
    rise=.26 if top=='segment' else w*.5
    return p+[pt(a*cos(t),h-rise+(rise-inset)*sin(t)) for t in np.linspace(0,pi,17)]

def band(k,outer,inner):
    for i in range(len(outer)):
        face(k,[outer[i-1],outer[i],inner[i],inner[i-1]])

def profile(k,w,h,top,steps,x=0,y=0):
    prev=None
    for inset,z,f in steps:
        current=contour(w,h,top,inset,z,x,y)
        if prev:band(tone(k,f),prev,current)
        prev=current

def reveal(w,h,top,depth):
    edge=contour(w,h,top,0,0)
    band(wall,edge,contour(w,h,top,0,-depth))
    if top!='flat':
        # Each half fans from its top corner. At the crown only one point touches the lintel.
        for i in range(2,len(edge)-1):
            corner=(w/2 if i<2+(len(edge)-3)//2 else -w/2,h,0)
            triangle=[edge[i+1],edge[i],corner]
            face(wall,triangle,[(.5+x/w,(h-y)/w) for x,y,_ in triangle])

def back(k,w,h,top,z,mirror=False):
    rim=contour(w,h,top,0,z)
    if top=='flat':
        face(k,rim,[(1,0),(0,0),(0,1),(1,1)] if mirror else None)
    else:
        for i in range(len(rim)):
            pts=[(0,h*.46,z),rim[i-1],rim[i]]
            face(k,pts,[(.5+(-x if mirror else x)/w,y/h) for x,y,_ in pts])

def plaque(k,x,y,w,h,z,depth=.026):
    # Raised and fielded panel with a narrow raised bead, a rebate and a bevel.
    profile(k,w,h,'flat',[(0,z,1),(.009,z+depth,.89),(.021,z+depth,1.5),
            (.036,z+.006,.49),(.049,z+.006,.73),(.070,z+depth,1.15)],x,y)
    panel(k,x,y+.07,z+depth,w-.14,h-.14)

def pull(x,y,z,length,k=brass):
    for b in [y,y+length]:
        box(k,x,b-.022,z+.047,.046,.044,.047,'b')
        line(k,(x,b,z+.046),(x,b,z+.094),.017,7)
    line(k,(x,y-.021,z+.09),(x,y+length+.021,z+.09),.014,8)
    for b in [y-.021,y+length+.021]:
        box(k,x,b-.012,z+.107,.036,.024,.034)

def hinges(x,y,z,k):
    for pos in (y,y+.11):
        line(k,(x,pos,z),(x,pos+.092,z),.011,6)
    box(k,x,y+.092,z+.013,.024,.018,.027)

def crossbar(k,l,r,y,s=.058,z=-.161):
    box(k,(l+r)/2,y-s/2,z,r-l,s,z+.23,'blr')
    box(tone(k,1.13),(l+r)/2,y-s*.32,z+.009,r-l,s*.22,.009,'blr')

def mullion(k,x,b,t,s=.065,z=-.153):
    box(k,x,b,z,s,t-b,z+.23,'btu')
    box(tone(k,1.19),x-s*.25,b,z+.009,s*.21,t-b,.009,'btu')
    box(tone(k,.39),x+s*.19,b,z+.002,.007,t-b,.002,'btu')

def fan(k,w,h,top,s):
    spring=h-{'round':w/2,'segment':.26,'point':w*.86602540378}[top]
    crossbar(k,-w/2+s,w/2-s,spring,.068)
    arc=contour(w,h,top,s,-.2)[2:]
    for j in ([4,8,12] if top!='point' else [5,9,13]):
        line(k,(0,spring,-.2),arc[j],.015,5)
    return spring-.034

def casing(k,w,h,top,s):
    profile(k,w,h,top,[(0,-.18,1),(.008,-.168,1.22),
        (.32*s,-.168,1),(.36*s,-.175,.43),(.43*s,-.175,.6),
        (.48*s,-.16,1.19),(.86*s,-.16,1),(.94*s,-.18,.85),
        (s,-.183,.23),(s,-.23,.41)])

def window(k,w,h,top,kind,frame,b):
    old=frame in ('brown','green')
    s=.061 if old else .082 if frame=='white' else .052
    if kind=='wide':s=.036
    if kind in ('cellar','small'):s=.052
    casing(k,w,h,top,s)
    l,r=-w/2+s,w/2-s
    t=h-s
    if top!='flat':
        t=fan(k,w,h,top,s)
    elif kind=='wintall' or (kind in ('win1','win2','win3') and old and not b):
        y=h-(.47 if kind=='wintall' else .37)
        crossbar(k,l,r,y)
        if old or b:
            for x in [-w*.167,w*.167] if kind=='wintall' and old else [0]:
                mullion(k,x,y+.029,t,.038,-.169)
        t=y-.029
    cuts=[]
    if kind in ('win2','wintall'):cuts=[w*.084 if b and not old else 0]
    if kind=='win3': cuts=[-w*(.186 if b else .137),w*(.19 if b else .137)]
    if kind=='wide':cuts=[0]
    if kind=='windoor':
        x=.205
        cuts=[x]
        mullion(k,-.365,.785,t,.05)
        box(k,(l+x)/2,s,-.20,x-l,.73-s,.03,'blru')
        crossbar(k,l,r,.75,.082)
        box(k,(x+r)/2,s,-.195,r-x,.55-s,.035,'blru')
        plaque(k,(x+r)/2,s+.021,r-x-.09,.55-s-.048,-.195,.017)
        crossbar(k,x,r,.57)
    for x in cuts:
        mullion(k,x,s,t,.056 if old else .079 if frame=='white' else .046)
    if old and b and kind in ('win1','win2','win3','wintall'):
        for a,c in zip([l]+cuts,cuts+[r]):
            crossbar(k,a,c,t*.62,.031,-.184)
    # Rebated sash and rubber glazing bead, even on a single light.
    start=cuts[-1]+.032 if cuts else l
    y=.603 if kind=='windoor' else s
    profile(k,r-start,t-y,'flat',[(0,-.226,1),(0,-.182,.55),(.011,-.173,1.18),
            (.026,-.173,.98),(.034,-.196,.32),(.034,-.229,.25)],(r+start)/2,y)
    for level in [y+.02,t-.126]:
        line(nickel,(r+.012,level,-.158),(r+.012,level+.099,-.158),.011,6)
        box(k,r+.012,level+.019,-.143,.029,.013,.03)
    x=start-.02
    mid=(t+y)*.5
    box(tone(k,.79),x,mid-.028,-.134,.035,.078,.03,'b')
    box(k,x,mid-.092,-.109,.021,.116,.026)
    if kind=='cellar':
        for i in range(7):line(iron,((i-3)*.115,0,-.052),((i-3)*.115,h,-.052),.013,5)
        for a in (.107,h-.107):box(iron,0,a,-.033,w,.023,.026,'lr')
    if kind=='wide':
        crossbar(k,l,r,h*.75,.041,-.138)
    else:
        box(tone(k,1.25),0,.002,.047,w,.018,.207,'blru')
        box(tone(k,.85),0,0,.052,w,.012,.009,'blu')
        for x in [l+.075,r-.075]:
            box(nickel,x,.032,-.148,.058,.012,.018,'b')

def entrance(k,w,h,top,steel):
    if top=='round':fan(k,w,h,top,.086)
    t=h-(w/2+.03 if top=='round' else .094)
    casing(k,w,h,top,.085)
    n=1 if steel else 2
    a=(w-.17)/n
    for i in range(n):
        x=(i-(n-1)/2)*a
        box(k,x,.028,-.196,a-.009,t-.028,.034,'b')
        for y,hh in ((.124,.57),(.776,.227),(1.115,t-1.21)):
            plaque(k,x,y,a-.143,hh,-.196)
        if not steel:
            centre=(1.115+t-.095)/2
            for s in (-1,1):
                path(tone(k,1.4),[(x,centre-.327,-.16),(x+s*.119,centre,-.16),
                                    (x,centre+.327,-.16)],.016,5)
            for j in range(8):
                theta=pi*j/4
                line(brass,(x,centre,-.14),(x+.068*cos(theta),centre+.068*sin(theta),-.161),.012,4)
            pull(x+(.5*a-.063)*(1-2*i),1.02,-.196,.208)
        else:
            line(brass,(0,1.49,-.171),(0,1.49,-.144),.017,10)
            box(rubber,0,1.48,-.14,.02,.02,.004,'b')
            box(nickel,a/2-.07,.97,-.163,.052,.202,.035,'b')
            box(nickel,a/2-.126,1.096,-.106,.155,.022,.067)
            for y in [1.012,1.253]:
                line(nickel,(a/2-.07,y,-.196),(a/2-.07,y,-.149),.022,10)
                box(rubber,a/2-.07,y-.009,-.147,.005,.018,.002,'b')
        for b in (.237,t-.397):hinges(x+(-1 if i==0 else 1)*(a/2-.015),b,-.18,iron)
        box(brass if not steel else iron,x,.04,-.185,a-.047,.046,.014,'b')
    box(iron,0,0,-.148,w,.028,.082,'bulr')

def grating(name,w,h):
    for side in [-1,1]:
        box(iron,side*(w/2-.018),0,.051,.036,h,.051)
    for y in (0,h-.036):box(iron,0,y,.051,w-.072,.036,.051,'lr')
    if name=='BarsFan':
        cx,cy=-.61,.042
        for j in range(1,18):
            a=j*pi/36
            r=min(1.225/cos(a),1.525/sin(a))
            line(iron,(cx+.077*cos(a),cy+.077*sin(a),.033),(cx+r*cos(a),cy+r*sin(a),.033),.012,5)
        for r in (.079,.317,.854):
            path(iron,[(cx+r*cos(j*pi/26),cy+r*sin(j*pi/26),.048) for j in range(14)],.013,5)
    else:
        for j in range(-4,5):
            x=.135*j
            if name=='BarsBelly':
                path(iron,[(x,y,z) for y,z in [(.029,.029),(.066,.14),(.153,.219),(.28,.23),(.42,.196),(.61,.068),(.76,.037),(1.57,.037)]],.012,4)
            else:line(iron,(x,.035,.036),(x,h-.035,.036),.012,5)
        for y in (.29,1.244,.806):
            z=.248 if name=='BarsBelly' and y<.3 else .057
            box(iron,0,y,z,w-.071,.026,.019)
            if name=='BarsBelly' and y<.3:
                for side in (-1,1):box(iron,side*.603,y,z,.021,.026,z-.036)
        if name=='BarsScroll':
            for j in range(-3,4,2):
                for side in [-1,1]:
                    x=j*.135
                    pts=[(x,.815,.067)]
                    for i in range(10):
                        a=i*.64
                        r=.103-i*.008
                        pts.append((x+side*(.028-r*cos(a)),.815+side*(.211+r*1.64*sin(a)),.067))
                    path(iron,pts,.012,4)
        else:
            for i in range(-4,5):
                for y in [.806,1.244]:
                    box(brass if name=='BarsBelly' else iron,i*.135,y-.012,.066,.037,.052,.032)

def gate(k,w,h,wrought):
    for side in [-1,1]:
        x=side*w*.25
        if wrought:
            for j in range(-5,6):
                a=x+.118*j
                line(iron,(a,.17,-.17),(a,h-.08,-.17),.015,4)
                if j in (-4,0,4):
                    path(iron,[(a+.091*cos(i*pi/4),1.58+.221*sin(i*pi/4),-.147) for i in range(9)],.014,4)
                if j%2:box(brass,a,2.319,-.123,.046,.057,.033,'b')
            box(k,x,.026,-.128,w/2-.07,.52,.033,'b')
            plaque(k,x,.071,w/2-.17,.423,-.128)
        else:
            box(k,x,.025,-.193,w/2-.014,h-.05,.037,'b')
            for j in range(-4,5):
                a=x+.138*j
                box(tone(k,.87),a,.092,-.176,.029,h-.186,.017,'btu')
                box(tone(k,1.2),a,.092,-.172,.014,h-.186,.004,'btu')
            for y in [.139,h-.198]:
                for j in range(-3,4):
                    box(iron,x+.17*j,y,-.181,.02,.02,.012,'b')
        for u in [x-w/4+.041,x+w/4-.041]:
            box(k,u,.025,-.119,.068,h-.05,.086,'b')
        for y in [.044,.536,2.312,h-.113]:
            box(k,x,y,-.131,w*.5-.147,.062,.073,'blr')
        for y in [.281,1.141,2.315]:hinges(x+side*(w/4-.057),y,-.111,iron)
    pull(.072,1.048,-.125,.179,nickel)
    box(iron,0,1.093,-.092,.283,.044,.04)
    box(brass,0,1.043,-.057,.065,.07,.043)

def shutter(k,w,h,blind):
    z=.042 if blind else -.159
    b=.793 if blind else .047
    t=h-.148
    for s in [-1,1]:
        box(k,s*(w/2-.032),0,z+.018,.064,h,.083,'lr' if not blind else '')
        box(tone(k,.52),s*(w/2-.048),0,z+.023,.011,h,.005,'b')
    box(k,0,t,z+.041,w-.128,h-t,.108,'lr' if blind else 'blrt')
    box(tone(k,.46),0,t+.017,z+.043,w-.128,.014,.003,'blr')
    box(k,0,b-.045,z+.012,w-.128,.047,.044,'lr')
    count=round((t-b)/(.043 if blind else .061))
    a=w/2-.064
    for j in range(count):
        y=b+(t-b)*j/count
        r=(t-b)/count
        pts=[(0,-.012,.45),(.10,-.012,.38),(.19,0,.87),(.84,.003,1),(.94,0,1.21),(1,-.012,.7)]
        for (f,p,_),(g,q,c) in zip(pts,pts[1:]):
            face(tone(k,c*(.87+.13*j/count)),[(-a,y+f*r,z+p),(a,y+f*r,z+p),(a,y+g*r,z+q),(-a,y+g*r,z+q)])
    if not blind:
        for s in [-1,1]:
            box(iron,s*.52,.108,z+.013,.172,.052,.024,'b')
            box(nickel,s*.52,.138,z+.041,.134,.014,.028,'b')
        box(iron,0,.023,z+.022,.069,.069,.02,'b')

def passage(w,h,top):
    # The actual return is shallow. A dark second step and courses break up its edge.
    k=finish('stone','635549')
    profile(k,w,h,top,[(0,-.116,1),(.012,-.13,.82),(.029,-.13,.96),(.042,-.16,.62),
                      (.042,-.189,.52),(.053,-.193,.62),(.053,-.23,.29)])
    t=h-(w/2 if top=='round' else .06)
    for side in [-1,1]:
        for j in range(10):
            y=.062+j*(t-.062)/10
            box(tone(k,.46+.18*(j%3)),side*(w/2-.05),y,-.152,.018,(t-.062)/10-.009,.07,'br' if side>0 else 'bl')
        for b in [1.54,1.68]:
            line(iron,(side*1.411,b,-.225),(side*1.411,b,-.032),.025,8)
            box(nickel,side*1.423,b-.032,-.039,.082,.064,.015)
        box(iron,side*1.412,.047,-.105,.066,t-.094,.083)
        for b in [.158,1.28,t-.237]:
            box(tone(k,1.5),side*1.412,b,-.099,.075,.045,.098)
    box(iron,0,h-.182,-.127,.366,.113,.084)
    box(finish('metal','edbd79'),0,h-.159,-.111,.289,.059,.019,'b')

def store(k,w,h,top,kind,look):
    door=kind!='shop'
    casing(k,w,h,top,.077)
    if top!='flat':t=fan(k,w,h,top,.077)
    else:
        t=h-(.474 if door else .374)
        crossbar(k,-w/2+.077,w/2-.077,t,.069)
    if door:
        if kind=='doorglass':mullion(k,0,.074,t-.035,.095)
        n=2 if kind=='doorglass' else 1
        a=(w-.154)/n
        for i in range(n):
            x=a*(i-(n-1)/2)
            profile(k,a-.045,t-.113,'flat',[(0,-.23,1),(0,-.16,.94),(.009,-.149,1.42),(.043,-.149,.94),
                    (.051,-.17,.53),(.058,-.17,.33),(.058,-.229,.44)],x,.077)
            box(nickel,x,.127,-.173,a-.127,.137,.057,'b')
            side=1 if i==0 else -1
            pull(x+side*(a/2-.122),.904,-.204,.589,nickel)
            for y in (.331,t-.414):hinges(x-side*(a/2-.04),y,-.141,nickel)
            if kind=='shopdoor':
                box(iron,x,.117,-.171,a-.118,.012,.059,'b')
                for u in [-.29,-.125,.125,.29]:
                    line(iron,(x+u,.151,-.173),(x+u,.151,-.168),.007,6)
                box(nickel,x,t-.129,-.145,.242,.048,.085,'b')
                box(iron,x,t-.115,-.122,.159,.021,.024,'b')
                box(nickel,x+side*(a/2-.062),.828,-.13,.032,.086,.022,'b')
                box(rubber,x+side*(a/2-.062),.854,-.127,.006,.025,.004,'b')
            for y in (1.356,1.389):
                panel(finish('metal','bfbeb4'),x,y,-.224,a-.166,.012)
    else:
        box(finish('stone','766d63'),0,.036,-.131,w-.122,.269,.099,'bulr')
        box(nickel,0,.302,-.112,w-.122,.032,.118,'blr')
        box(rubber,0,.061,-.129,w-.122,.017,.004,'blr')
        for x in (-.657,.657):
            box(iron,x,.08,-.127,.011,.22,.005,'b')
        if look==1:
            for x in [-.47,.47]:mullion(k,x,.335,t-.035,.041,-.181)
        elif look==2:
            for x in [-.78,.78]:mullion(k,x,.335,t-.035,.048,-.18)
        # Edge gaskets under a slim folded metal stop.
        profile(k,w-.154,t-.37,'flat',[(0,-.23,1),(0,-.197,.62),(.012,-.182,1.41),
            (.037,-.182,1),(.044,-.193,.45),(.049,-.193,.32),(.049,-.23,.23)],0,.335)
        for side in (-1,1):
            for y in [.41,t-.19]:
                box(nickel,side*(w/2-.091),y,-.144,.04,.083,.026,'b')
        if top=='flat':
            for x in (-.72,0,.72):
                box(iron,x,h-.245,-.188,.081,.066,.042,'b')
                box(brass,x,h-.255,-.182,.058,.011,.038,'b')

def make(row):
    name,kind,w,h,frame,top,role=[row[k] for k in ('part','of','w','h','frame','top','role')]
    old=frame in ('brown','green') and kind not in ('gate','doorsteel','shut','blind')
    k=finish('wood' if old else 'metal',colours[frame])
    b=name.endswith('B')
    look='ABC'.find(name[-1]) if name[-1] in 'ABC' else 2
    glazed=role=='window' or kind in ('shop','shopdoor','doorglass')
    slots={}
    if role not in ('bars','blind'):
        mesh.make_part()
        reveal(w,h,top,.116 if kind=='passage' else .18 if glazed or kind in ('door','doorsteel') else .23)
        slots['TintWall']=mesh.data()
    mesh.make_part()
    if kind=='door' and top=='round':
        back('room3',w,h,top,-.23)
        slots['GlowPane']=mesh.data()
        mesh.make_part()
    elif glazed:
        i=(['white','brown','dark','green','grey'].index(frame)+
           ['win1','win2','win3','windoor','small','wintall','wide','cellar'].index(kind)*2+2*b)%5 if role=='window' else 3
        if kind=='cellar':i=3
        if top!='flat':i=(i+{'round':1,'point':2,'segment':0}[top])%5
        if kind=='wintall' and top=='round':i=1 if frame=='dark' else 4
        if kind=='windoor' and frame=='white':i=3 if not b else 0
        if kind=='win2' and frame=='white' and top=='flat':i=1 if not b else 4
        if kind=='win3' and frame=='white':i=3 if not b else 4
        back('stock'+str(look) if kind=='shop' else 'room'+str(i),w,h,top,-.23,b and role=='window')
        slots['GlowPane']=mesh.data()
        mesh.make_part()
    elif role not in ('bars','blind'):
        back('yard' if kind=='passage' or (kind=='gate' and frame=='dark') else rubber,w,h,top,-.23)
    if role=='window':window(k,w,h,top,kind,frame,b)
    elif role=='bars':grating(name,w,h)
    elif kind in ('door','doorsteel'):entrance(k,w,h,top,kind=='doorsteel')
    elif kind=='gate':gate(k,w,h,frame=='dark')
    elif kind in ('shut','garage','blind'):shutter(k,w,h,kind=='blind')
    elif kind=='passage':passage(w,h,top)
    else:store(k,w,h,top,kind,look)
    # Road spray dulls the foot of the metalwork. Keep upper frames clean.
    if role in ('door','shop') and kind!='passage':
        for j,(x,y,z) in enumerate(mesh.verts):
            f=max(0,1-y/.63)**2
            mesh.colors[j]=tuple(c*(1-f*d) for c,d in zip(mesh.colors[j],(.28,.36,.42)))
    slots['OpeningFinish']=mesh.data()
    p=np.concatenate([data[0] for data in slots.values()])
    row.update(deep=round(max(0.,-float(p[:,2].min())),5),out=round(max(0.,float(p[:,2].max())),5))
    return slots

def write(rows,parts):
    # Use the front kit encoder, then combine the primitives of each insert under one node.
    slots=['OpeningFinish','TintWall','GlowPane']
    mesh.save('target/Openings',{name+slot:data for name,group in parts.items()
                                 for slot,data in group.items()},pictures())
    raw=Path('target/Openings.glb').read_bytes()
    length=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+length])
    binary=raw[20+length:]
    doc['materials']=[dict(doc['materials'][0],name=k) for k in slots]
    primitives=iter([m['primitives'][0] for m in doc['meshes']])
    doc['meshes'],doc['nodes']=[],[]
    for i,(name,group) in enumerate(parts.items()):
        prim=[dict(next(primitives),material=slots.index(slot)) for slot in group]
        doc['meshes'].append(dict(name=name,primitives=prim))
        doc['nodes'].append(dict(name=name,mesh=i))
    doc['scenes'][0]['nodes']=list(range(len(parts)))
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    Path('Openings.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(j)+len(binary),len(j),b'JSON')+j+binary)
    Path('parts.json').write_text('[\n  '+',\n  '.join(json.dumps(r) for r in rows)+'\n]\n')

if __name__=='__main__':
    rows=list(catalogue())
    parts={r['part']:make(r) for r in rows}
    assert len(parts)==len(rows)==82
    write(rows,parts)
    print('BUILT',len(parts),'openings')
