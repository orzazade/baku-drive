"""Build with Blender's bundled Python. Insert the parts at the wall plane."""
import masonry as m
from masonry import *
from surfaces import carving

parts={}
table=[]
def finish(name,of,role,w,h,**extra):
    part=data()
    p=part[0]
    assert name not in parts
    parts[name]=part
    table.append(dict(part=name,of=of,role=role,w=w,h=h,deep=.5 if name.endswith("Corner") else 0,
                      out=round(float(p[:,2].max()),6),**extra))
    m.tiles=False

def flower(x,y,z,r,n=8):
    for j in range(n):
        a=j*tau/n
        leaf(x,y,r*cos(a),r*sin(a),r*.31,z,r*.32,r*.09)
    stud(x,y,z,r*.29,r*.29,r*.42)

def fruit(x,y,z,r):
    stud(x,y,z,r,r*.94,r*.73,14)
    for j in (-1,0,1):
        leaf(x+j*r*.13,y+.55*r,j*.44*r,r*.83,.22*r,z+.002,r*.44)
    stem([(x+r*.9*cos(t),y+r*.83*sin(t)) for t in np.linspace(-1.2,1.2,9)],r*.08,z+.21*r,.22*r)

def scroll(x,y,z,r,side):
    pts=[(x+side*r*t*cos(10*t),y+r*t*sin(10*t)) for t in np.linspace(.195,1,23)]
    stem(pts,r*.125,z,.025)
    stud(x,y,z,r*.19,r*.19,.032,8)

def console(x,y,w,h,b,d,carve=True):
    steps=[(0,0),(0,.32),(.05,.43),(.14,.47),(.2,.44),(.27,.31),
           (.39,.34),(.5,.46),(.62,.75),(.68,.88),(.76,.94),(.83,.94),
           (.89,.83),(.89,1),(1,1),(1,0)]
    sweep([(x-w/2,y,0,1),(x+w/2,y,0,1)],[(a*h,b+t*d) for a,t in steps],True)
    if carve:
        for j in (-1,0,1):
            leaf(x+j*w*.26,y+.08*h,j*.03*w,.138*h,.149*w,b+.42*d,.1*d)
            leaf(x+j*w*.24,y+.68*h,j*.07*w,.2*h,.165*w,b+.875*d,.115*d)

def vine(x,y,z,r):
    for side in (-1,1):
        def p(t): return x+side*r*t,y+r*.17*sin(t*tau)
        stem([p(t) for t in np.linspace(.05,1,17)],.028*r,z,.04*r)
        for i in range(1,6):
            a,b=p(i/6)
            leaf(a,b,.16*r*side,(1 if i%2 else -1)*r*.18,.057*r,z,.069*r,.03*r)
        fruit(*p(.64),z+.011,r*.135)
    fruit(x,y,z,.2*r)

def trims():
    profile=[(0,0),(0,.083),(.015,.09),(.034,.09),(.044,.077),
             (.046,.06),(.084,.06),(.1,.074),(.12,.111),(.14,.119),
             (.158,.115),(.162,.101),(.185,.101),(.185,0)]
    for kind in ['Plain','Ears','Hood','Pediment','Arch','Key','Rich','Stalin']:
        key=kind=='Key'
        y=1.45 if key else 1.6
        if key:
            for side in (-1,1):
                sweep([(side*.65,a,side,0) for a in ([0,y] if side<0 else [y,0])],profile)
                ledge(side*.779,y-.11,.258,.11,.162)
            for j in range(13):
                a,b=j*pi/13,(j+1)*pi/13
                d=.177 if j==6 else .09+.012*(j%2)
                r=.948 if j==6 else .857
                ring(0,y,[(.65,0),(.65,d),(.663,d+.016),(.685,d+.016),(.698,d),
                     (r-.023,d),(r-.017,d+.012),(r,d+.012),(r,0)],3,a+.004,b-.004)
                for t,side in [(a+.004,1),(b-.004,-1)]:
                    p=[(rr*cos(t),y+rr*sin(t),zz) for rr,zz in [(.65,0),(r,0),(r,d),(.65,d)]]
                    face(*(p if side>0 else p[::-1]))
            flower(0,2.245,.177,.075)
            ring(0,y,[(.857,0),(.857,.083),(.87,.119),(.893,.124),(.902,.095),(.902,0)],32,0,pi)
        else:
            sweep([(-.65,0,-1,0),(-.65,y,-1,1),(.65,y,1,1),(.65,0,1,0)],profile,True)
        if kind=='Ears':
            for s in (-1,1):
                box(s*.785,1.526,.257,.273,0,.128)
                box(s*.785,1.554,.201,.217,.128,.142,.8)
                flower(s*.785,1.66,.142,.094)
        if kind in ['Hood','Rich','Stalin','Pediment','Arch']:
            rich=kind=='Rich'
            h=.315 if rich else .12 if kind=='Hood' else 0
            if h:
                box(0,1.785,1.67,h,0,.069,.83)
                for side in (-1,1): console(side*.746,1.785,.19,h,.068,.174)
                if rich: vine(0,1.935,.069,.585)
            ledge(0,1.785+h,1.985 if kind!='Stalin' else 1.792,.16 if kind!='Stalin' else .1,.268)
        if kind in ['Pediment','Arch']:
            path=[(-1,1.945,-.37,1),(0,2.319,0,1.063),(1,1.945,.37,1)]
            if kind=='Arch':
                path=[(t,1.945+.317*(1-t*t),.634*t,1) for t in np.linspace(-1,1,19)]
            prism([(a,b) for a,b,_,_ in path[::-1]],0,.064,.81)
            sweep(path,[(a*.115,d*.25) for a,d in mould[::2]+[mould[-1]]],True)
            flower(0,2.09,.064,.12)
            for s in (-1,1):
                for j in range(3): leaf(s*.09,2.066,s*(.51-.125*j),-.094+.066*j,.031,.064,.056)
        if kind=='Stalin':
            box(0,-.62,1.59,.62,0,.058)
            panel(0,-.555,1.47,.395,.058)
            ledge(0,-.68,1.68,.084,.127)
        of={'Rich':'hood','Stalin':'plain'}.get(kind,kind.lower())
        finish('Trim'+kind,of,'trim',1.3,2.1 if key else 1.6,top='round' if key else 'flat')
    for name,h in [('Sill',.132),('SillBrackets',.45)]:
        ledge(0,-.132,1.746,.132,.267)
        if h>.2:
            for s in (-1,1): console(.64*s,-h,.184,h-.132,0,.232)
        finish(name,'sill','sill',1.3,h)

def panel(x,y,w,h,z):
    box(x,y,w,h,z,z+.011,.77)
    sweep([(x-w/2,y,-1,-1),(x-w/2,y+h,-1,1),(x+w/2,y+h,1,1),
           (x+w/2,y,1,-1),(x-w/2,y,-1,-1)],
          [(0,z+.01),(0,z+.03),(.014,z+.044),(.03,z+.041),(.04,z)])

runs=[('Band','band',.17,.116),('BandWide','band',.326,.166),
      ('CorniceSmall','cornice',.3,.238),('Cornice','cornice',.6,.456),
      ('CorniceLarge','cornice',1,.73),('Dentil','dentil',.6,.473),
      ('Bracket','bracket',.9,.68),('BracketDeep','bracket',.9,1),
      ('Parapet','parapet',.9,.346),('Balustrade','balustrade',1,.31),
      ('Ledge','ledge',.12,.311),('Canopy','canopy',.24,1)]

def run(name,of,h,d,corner):
    m.tiles='horizontal'
    def strip(prof):
        rows=[[(x,y,z) for y,z in prof] for x in (-.5,.5)]
        if corner:
            rows=[rows[0],[(z,y,z) for y,z in prof],[(z,y,-.5) for y,z in prof]]
        for leg,(r,s) in enumerate(zip(rows,rows[1:])):
            for i in range(1,len(r)):
                pts=[r[i-1],s[i-1],s[i],r[i]]
                a,b=prof[i-1],prof[i]
                def map_uv(x,y,z):
                    if leg: x,z=-z,x
                    if abs(b[0]-a[0])>=abs(b[1]-a[1]):
                        return x+.5,.34-y*.32
                    return x+.5,.04+z*.09 if b[1]>a[1] else .7-z*.28
                face(*pts,tex=[map_uv(*p) for p in pts])
    def repeat(count,detail):
        for j in range(count):
            x=(j+.5)/count-.5
            start=len(m.verts)
            detail(x)
            if corner and x>0:
                for p in m.verts[start:]:
                    p[0],p[2]=p[2],-p[0]
    if of in ('band','cornice','ledge','canopy'):
        profile=mould
        if name=='BandWide':
            profile=[(0,0),(0,.6),(.08,.73),(.2,.73),(.2,.55),(.67,.55),(.67,.68),
                     (.71,.83),(.75,.88),(.81,.88),(.81,1),(.96,1),(1,.935),(1,0)]
        if name=='Ledge':
            profile=[(.5,0),(.5,.14),(.49,.3),(.35,.95),(.04,.96),(0,1),
                     (.42,1),(.81,.11),(.85,.1),(1,.1),(1,0)]
        if name=='Canopy':
            profile=[(0,0),(0,.15),(.1,.21),(.22,.25),(.29,.31),(.29,.9),
                     (.18,.91),(.18,.944),(.29,.95),(.29,1),(.91,1),(1,.98),(1,0)]
        prof=[(a*h,z*d) for a,z in profile]
        # Round over edges with extra samples on the eased bed moulding.
        if of=='cornice':
            eased=[prof[0]]
            for a,b,c in zip(prof,prof[1:],prof[2:]):
                for q in (a,c):
                    eased.append(tuple(.91*u+.09*v for u,v in zip(b,q)))
            prof=eased+[prof[-1]]
        strip(prof)
    if of in ('bracket','dentil'):
        low=.24 if of=='dentil' else .588
        strip([(0,0),(0,.071),(.02,.11),(.058,.12),(.07,.09),(.097,.09),(.11,.067),
               (low-.047,.067),(low-.029,.134),(low,.134)]+
              [(low+(h-low)*a,.134+(d-.134)*v) for a,v in mould[1:]])
        if of=='dentil':
            repeat(6,lambda x:box(x,.112,.099,.139,.067,.296))
        else:
            def bracket(x):
                console(x,.08,.18,.51,.067,d*.73,False)
                for j in (-1,0,1):
                    leaf(x+.049*j,.426,.012*j,.099,.034,.067+d*.637,.08*d)
                stud(x,.156,.067+d*.33,.063,.048,.047,8)
            repeat(2,bracket)
            if name=='BracketDeep':
                def coffer(x):
                    # A frame of stepped ribs under the deep soffit.
                    for a in (.18,.462): box(x,.539,.444,.05,a,a+.04,.85,True)
                    for a in (-.198,.198): box(x+a,.54,.048,.049,.22,.462,.85,True)
                    box(x,.561,.276,.029,.258,.423,.65,True)
                repeat(2,coffer)
                if corner:
                    coffer(.25)
    if of=='parapet':
        strip([(0,0),(0,.295),(.08,.295),(.124,.243),(.145,.218),(.69,.218),
               (.713,.241),(.743,.251),(.743,.279),(.781,.31),(.781,d),(.855,d),(.9,.198),(.9,0)])
        repeat(2,lambda x:panel(x,.214,.325,.394,.218))
    if of=='balustrade':
        strip([(0,0),(0,.291),(.1,.291),(.134,.237),(.165,.237),(.165,0), (0,0)])
        strip([(.818,0),(.818,.248),(.855,.248),(.871,.28),(.906,d),(.98,d),(1,.29),(1,0),(.818,0)])
        def spindle(x):
            lathe(x,.135,[(.165,.099),(.211,.099),(.229,.071),(.251,.078),(.27,.058),
                           (.361,.046),(.5,.083),(.544,.092),(.579,.089),(.651,.051),
                           (.704,.043),(.722,.065),(.747,.065),(.759,.08),(.818,.08)],8)
        repeat(2,spindle)
        if corner:
            box(.135,.165,.196,.653,.037,.233,back=True)
            for a in (.219,.711): box(.135,a,.221,.051,.0245,.2455,back=True)
    finish(name+('Corner' if corner else ''),of,'metre',1,h)

def posts():
    for name in ('Pilaster','Fluted','Column','Quoin'):
        m.tiles='vertical'
        if name=='Column':
            # The rear quarter of the engaged column is in the building.
            profile=[(.25*sin(t),.25*(cos(t)+sqrt(.5))) for t in np.linspace(-.75*pi,.75*pi,37)]
        elif name=='Quoin':
            # The joint lies halfway through a long block, so the stagger
            # continues across a one-metre boundary without a horizontal lid.
            for j in range(5):
                w=.5 if j%2==0 else .356
                a=max(0,j*.25-.125)
                path=[(-.25,a,0,1),(w-.25,a,0,1)]
                profile=[(0,.046),(.006,.046),(.025,.085),(.051,.096),
                         (.125,.096),(.199,.096),(.225,.085),(.244,.046),(.25,.046)]
                if j==0: profile=[(y-.125,z) for y,z in profile[4:]]
                if j==4: profile=profile[:5]
                sweep(path,profile)
                for x,sign in [(-.25,-1),(w-.25,1)]:
                    for (u,d),(v,e) in zip(profile,profile[1:]):
                        pts=[(x,a+u,0),(x,a+u,d),(x,a+v,e),(x,a+v,0)]
                        face(*(pts if sign<0 else pts[::-1]))
                if w==.5:
                    pts=[(.106,a,0),(.25,a,0),(.25,a,.046),(.106,a,.046)]
                    if j!=0: face(*pts)
                    if j!=4: face(*[(x,y+profile[-1][0],z) for x,y,z in pts[::-1]])
            finish(name,'quoin','metre',.5,1)
            continue
        else:
            profile=[(-.3,0),(-.3,.116),(-.284,.13),(-.255,.13),(-.247,.111)]
            if name=='Fluted':
                for j in range(7):
                    profile.extend([((j-3)*.068+.028*sin(t),.111-.028*cos(t))
                                    for t in np.linspace(-pi/2,pi/2,7)])
            profile+= [(-x,z) for x,z in profile[4::-1]]
        for (x,a),(u,b) in zip(profile,profile[1:]):
            face((x,0,a),(u,0,b),(u,1,b),(x,1,a))
        finish(name,name.lower(),'metre',.5 if name=='Column' else .6,1)
    box(0,0,.7,.225,0,.471)
    for y,w,h,z in [(.225,.676,.062,.45),(.287,.637,.085,.424),(.372,.68,.128,.475)]:
        ledge(0,y,w,h,z)
    finish('PostFoot','pilaster','metre',.7,.5)
    for name,h in [('CapPlain',.254),('CapIonic',.408),('CapLeaf',.523)]:
        ledge(0,0,.626,.073,.442)
        box(0,.073,.598,h-.168,0,.394,.85)
        ledge(0,h-.095,.75,.095,.504)
        if name=='CapIonic':
            for s in (-1,1):
                x=.247*s
                stud(x,.206,.367,.128,.123,.048,18)
                ring(x,.206,[(.1,.397),(.112,.44),(.127,.429),(.127,.365)],22)
                scroll(x,.206,.412,.096,s)
            for j in range(-1,2):
                stud(j*.072,.185,.394,.033,.063,.055)
        if name=='CapLeaf':
            for j in range(-3,4):
                x=j*.082
                leaf(x,.073,.018*j,.344-.016*abs(j),.073,.394,.098,-.005*j)
                for s in (-1,1):
                    for k in range(2):
                        leaf(x,.1+k*.063,.072*s,.097,.031,.405,.077,.013*s)
                leaf(x,.073,.016*j,.197,.055,.406,.115)
                # Curled tip and a central vein picked out by a second chisel cut.
                tip=.1*j
                stud(tip,.361-.013*abs(j),.423,.045,.049,.069,10)
                leaf(x,.098,.016*j,.185,.012,.465,.065)
            fruit(0,.288,.475,.086)
        finish(name,name[3:].lower(),'metre',.75,h)

def cartouche():
    # Shield with an empty field and a double rolled edge.
    shield=[(0,.058),(.18,.147),(.292,.306),(.317,.679),(.158,.687),(0,.761),
            (-.158,.687),(-.317,.679),(-.292,.306),(-.18,.147)]
    for i,(x,y) in enumerate(shield):
        a,b=shield[i-1]
        face((0,.41,.081),(a,b,.081),(x,y,.081),tone=.83)
        face((a,b,.081),(a,b,0),(x,y,0),(x,y,.081))
    path=[(x,y,x,y-.41) for x,y in reversed(shield+[shield[0]])]
    sweep(path,[(-.10,.081),(-.08,.113),(-.03,.133),(.03,.133),(.08,.105),(.09,.003)])
    for s in (-1,1):
        stud(s*.431,.62,0,.169,.152,.062,16)
        scroll(s*.429,.63,.046,.136,s)
        for j in range(5):
            leaf(s*.284,.195+j*.065,s*(.216-.021*j),.114,.051,.002,.092,.066*s)
        leaf(s*.037,.79,s*.436,-.052,.079,0,.11,s*.026)
    flower(0,.793,.003,.107)
    stud(0,.073,0,.068,.073,.11,12)

def lion():
    # Split mane, pinnae, brow planes, muzzle, whisker pads and chin.
    stud(0,.25,0,.211,.238,.064,24,.79)
    for i in range(24):
        a=tau*i/24
        r=.25 if i%2==0 else .237
        leaf(.088*cos(a),.25+.088*sin(a),(r-.088)*cos(a),(r-.088)*sin(a),
             .032,.003,.094,.017*cos(a),.86 if i%2 else 1)
    stud(0,.258,.038,.154,.155,.101,22)
    stud(0,.148,.063,.077,.071,.079,14)
    for s in (-1,1):
        stud(s*.14,.37,.046,.046,.056,.04,10,1,s*-.4)
        stud(s*.137,.368,.076,.025,.034,.019,9,.55)
        stud(.098*s,.23,.083,.058,.052,.044,10)
        stud(.059*s,.282,.115,.037,.018,.019,10,.38,s*.25)
        stud(.058*s,.28,.127,.017,.013,.015,9)
        leaf(.012*s,.287,.119*s,.048,.03,.109,.055,.009*s)
        leaf(.011*s,.305,.053*s,.095,.023,.087,.064,-s*.009)
        stud(.044*s,.175,.118,.052,.041,.056,13)
        leaf(.105*s,.22,.035*s,-.09,.026,.072,.052)
    stud(0,.251,.107,.041,.076,.069,13)
    stud(0,.212,.152,.045,.028,.038,11,.61)
    stud(0,.119,.128,.048,.024,.025)
    for side in [-1,1]:
        for j in range(3):
            leaf(side*(.109+.007*j),.245+j*.028,.074*side,-.094+.015*j,
                 .024,.06,.056,side*.016)
        stem([(side*x,y) for x,y in [(.021,.27),(.048,.262),(.074,.263),(.09,.279)]],
             .007,.128,.012)
        leaf(.006*side,.182,.033*side,-.038,.007,.145,.024)
    for s in (-1,1):
        stud(.024*s,.207,.178,.009,.007,.011,7,.35)
        for j in range(3):
            stud(s*(.046+.014*j),.167+.009*j,.17-.005*j,.004,.004,.005,6,.46)

def lattice():
    # Two superposed square outlines form an eight-point star with diamond ties.
    # Cap each bevel across its end so oblique views cannot see inside the joints.
    def bar(a,b,w=.022,rise=0):
        x,y=a
        u,v=b
        dx,dy=u-x,v-y
        l=hypot(dx,dy)
        x1,y1=-dy/l,dx/l
        sweep([(x,y,x1,y1),(u,v,x1,y1)],
              [(-w,0),(-w,.067+rise),(-w+.006,.079+rise),(w-.006,.079+rise),(w,.067+rise),(w,0)],True)
    for a in (0,pi/4):
        p=[(.347*cos(a+i*pi/2),.5+.347*sin(a+i*pi/2)) for i in range(4)]
        for i,pt in enumerate(p):
            bar(p[i-1],pt,.026 if a else .023,.009 if a else .004)
    ring(0,.5,[(.087,0),(.087,.084),(.1,.103),(.127,.103),(.135,.084),(.135,0)],8)
    for j in range(8):
        a=j*pi/4
        def p(r): return r*cos(a),.5+r*sin(a)
        bar(p(.115),p(.329),rise=-.003)
    for s in (-1,1):
        for t in (-1,1):
            def q(x,y): return s*x,.5+t*y
            bar(q(.34,0),q(.483,.144))
            bar(q(0,.34),q(.144,.483))
            bar(q(.245,.245),q(.483,.245))
            bar(q(.245,.245),q(.245,.483))
            bar(q(.25,.25),q(.48,.48),rise=.006)
            stud(*q(.245,.245),.073,.044,.044,.039,8)
        for a,b in [(s*.347,.5),(0,.5+s*.347)]:
            stud(a,b,.073,.045,.045,.039,8)
    box(0,0,1,.036,0,.088)
    box(0,.964,1,.036,0,.088)
    for s in (-1,1): box(.482*s,.036,.036,.928,0,.088)

def carvings():
    ring(0,.45,[(.322,.043),(.34,.087),(.361,.105),(.375,.103),(.382,.076),
                (.4,.076),(.412,.105),(.431,.112),(.45,.086),(.45,0)],48)
    stud(0,.45,0,.353,.353,.068,32,.76)
    for j in range(12):
        a=tau*j/12
        leaf(0,.45,.339*cos(a),.339*sin(a),.063,.055,.086,.027)
        stud(.276*cos(a+.264),.45+.276*sin(a+.264),.049,.024,.024,.047,7)
    flower(0,.45,.117,.135)
    finish('Medallion','medallion','more',.9,.9)
    lion()
    finish('Mask','mask','more',.5,.5)
    box(0,0,1.6,.8,0,.038)
    panel(0,.092,1.414,.616,.038)
    vine(0,.411,.049,.67)
    for s in (-1,1):
        leaf(s*.025,.507,s*.267,.114,.063,.049,.069,.034*s)
        leaf(s*.08,.485,s*.175,-.159,.053,.049,.07,-s*.039)
        for j in range(3):
            leaf(s*.314,.202,s*(.13+.047*j),.09-.041*j,.033,.049,.053,.026*s)
        scroll(s*.46,.55,.049,.132,s)
        leaf(s*.015,.205,s*.336,-.045,.055,.05,.077,-s*.05)
    finish('Relief','relief','more',1.6,.8)
    ring(0,.2,[(.145,0),(.153,.04),(.18,.069),(.2,.054),(.2,0)],28)
    stud(0,.2,0,.168,.168,.032,24)
    flower(0,.2,.029,.162,10)
    finish('Rosette','medallion','more',.4,.4)
    curve=lambda x:.111+.294*(x/.72)**2
    stem([(x,curve(x)) for x in np.linspace(-.72,.72,32)],.035,0,.045)
    for s in (-1,1):
        for j in range(10):
            x=(.06+j*.064)*s
            for t in (-1,1):
                leaf(x,curve(x),s*.113,.105*abs(x)+t*.092,.044,.005,.067,s*.022)
        flower(s*.72,.42,.001,.08)
        for j in range(2):
            leaf(.716*s,.391,(.059-.09*j)*s,-.21+.07*j,.026,.003,.049,.021*s)
        for x in [.22,.458]:
            stud(x*s,curve(x),.041,.053,.052,.054)
    fruit(0,.079,.012,.079)
    stud(0,.035,0,.033,.035,.042,12)
    finish('Garland','relief','more',1.6,.5)
    box(0,0,.8,1.2,0,.041)
    panel(0,.082,.636,1.036,.041)
    # Curved tip and floral infill of a buta.
    ctrl=[(.181,.95),(.048,1.064),(-.192,.903),(-.312,.376),(-.114,.105),
          (.267,.16),(.299,.511),(.029,.755),(.082,.908)]
    pts=[]
    for a,b,c in zip(ctrl,ctrl[1:]+ctrl[:1],ctrl[2:]+ctrl[:2]):
        for t in np.arange(6)/6:
            pts.append(tuple(.5*(1-t)**2*u+(.5+t-t*t)*v+.5*t*t*w for u,v,w in zip(a,b,c)))
    stem(pts+[pts[0]],.018,.052,.052)
    flower(-.016,.419,.053,.169)
    for s in (-1,1):
        leaf(-.066,.575,-.003+s*.068,.184,.042,.052,.063,.026)
    scroll(.156,.784,.052,.093,1)
    finish('ButaPanel','relief','more',.8,1.2)
    lattice()
    finish('Shebeke','relief','more',1,1)
    cartouche()
    finish('Cartouche','relief','more',1.2,.9)
    box(0,0,.496,.105,0,.496,back=True)
    lathe(0,.248,[(.105,.205),(.14,.205),(.16,.17),(.184,.17),(.214,.116),(.273,.079),
                   (.328,.091),(.369,.142),(.39,.145),(.409,.119),(.465,.181),(.576,.228),
                   (.65,.221),(.728,.168),(.759,.156),(.776,.197),(.799,.205),(.834,.202),
                   (.854,.173),(.867,.17),(.903,.126),(.924,.063),(.96,.068),(1,.043),(1,0)],20)
    for i in range(16):
        a=i*tau/16
        start=len(m.verts)
        leaf(0,.411,0,.315,.041,.115,.133)
        for p in m.verts[start:]:
            x,y,z=p
            p[:]=[x*cos(a)+z*sin(a),y,.248+z*cos(a)-x*sin(a)]
    finish('Urn','medallion','more',.496,1)
    for y,w,h in [(0,3,.45),(.45,2.29,.384),(.834,1.69,.375),(1.209,1.15,.391)]:
        box(0,y,w-.112,h-.113,0,.194,back=True)
        ledge(0,y+h-.113,w,.113,.287)
        face((w/2,y+h-.113,0),(-w/2,y+h-.113,0),(-w/2,y+h,0),(w/2,y+h,0))
    ring(0,.787,[(.359,.194),(.36,.256),(.385,.27),(.412,.258),(.425,.194)],32)
    flower(0,.787,.194,.346,12)
    for s in (-1,1):
        for j in range(4):
            leaf(s*.366,.466+j*.094,s*(.68-j*.126),-.31+j*.036,.064,.194,.082,.09*s)
        for x,y,r in [(1.217,.159,.112),(.892,.576,.103),(.639,.946,.084)]:
            flower(s*x,y,.195,r)
        scroll(.39*s,1.344,.194,.129,s)
    ledge(0,.003,3,.124,.306)
    finish('Gable','relief','more',3,1.6)

if __name__=='__main__':
    trims()
    for r in runs:
        for corner in (False,True): run(*r,corner)
    posts()
    carvings()
    save('Stone',parts,carving())
    Path('parts.json').write_text(json.dumps(table,indent=2)+'\n')
    print('STONE BUILT',len(parts),'parts',sum(len(a[-1]) for a in parts.values()),'triangles')
