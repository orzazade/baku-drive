"""Old City bays, hangings and timber galleries."""
from craft import *
from far import bake

table=dict(kit='OldCity',bay=2.6,ground=3.4,floor=3.3,floors=[2,3],top=.46,out=.41,
           wall_rgb=[207,187,154],far=dict(bays=4,floors=4),pieces=[])
parts={}

def add(role,name,fn,weight=1):
    mesh.make_part()
    fn()
    if role=='hang':
        low=min(p[1] for p in mesh.verts)
        mesh.verts[:]=[(x,y-low,z) for x,y,z in mesh.verts]
    key='OldCity'+name
    parts[key]=mesh.data()
    print(key,len(mesh.indices))
    table['pieces'].append(dict(role=role,part=key,weight=weight,deep=round(float(parts[key][0][:,2].max()),6)))

def wall(H,w=0,b=0,t=0,rise=0,depth=.25):
    a=w/2
    ground=H==3.4
    phase=rng.uniform(-pi,pi)
    rows=13 if ground else 12
    levels=[H*j/rows+.027*sin(2.3*j) for j in range(rows)]+[H]
    for j,(y,h) in enumerate(zip(levels,levels[1:])):
        spans=[(-1.3,1.3,y,h)]
        if w and h>b and y<t:
            spans=[(-1.3,-a,y,h),(a,1.3,y,h)]
            if y<b: spans.append((-a,a,y,b))
            if h>t: spans.append((-a,a,t,h))
        for l,r,u,v in spans:
            n=max(1,round((r-l)/rng.uniform(.46,.65)))
            xs=[l]+[l+(r-l)*(i+rng.uniform(-.24,.24))/n for i in range(1,n)]+[r]
            for left,right in zip(xs,xs[1:]):
                tone=.895+.105*sin(left*3+phase+y*2)+rng.gauss(0,.075)
                if ground: tone-=.38*np.exp(-u*2.7)+.13*max(0,cos(8*left+phase))*np.exp(-u)
                if w and v<=b and abs(left)<a+.2: tone-=.13*np.exp((v-b)*4)
                block(tint(lime,tone),left,right,u,v,rng.uniform(.01,.024))
    if not w: return
    for s in (-1,1):
        q=[(s*a,b,0),(s*a,b,-depth),(s*a,t,-depth),(s*a,t,0)]
        face(shade,q[::-s])
    face(sand,[(-a,b,0),(a,b,0),(a,b,-depth),(-a,b,-depth)])
    if rise:
        curve=head(w,t-rise,rise)
        for (x,y),(xx,yy) in zip(curve,curve[1:]):
            p=[(x,y,0),(xx,yy,0),(xx,t,0),(x,t,0)]
            if abs(yy-t)<1e-6: p.pop(2)
            if abs(y-t)<1e-6: p.pop()
            face(sand,p)
            face(shade,[(x,y,-depth),(xx,yy,-depth),(xx,yy,0),(x,y,0)])
    else: face(shade,[(-a,t,-depth),(a,t,-depth),(a,t,0),(-a,t,0)])

def sill(w,b):
    box(shade,0,b-.111,.12,w+.16,.07,.12,'b')
    box(lime,0,b-.041,.167,w+.22,.041,.167,'b')

def portal(carved):
    w,b,s,r=(1.42,.15,2.13,.72) if carved else (1.32,.28,2.55,0)
    wall(3.4,w,b,s+r,r)
    panel(walnut,0,b,-.25,w,s+r-b)
    if carved:
        arch(w,b,s,r,.23)
    else:
        box(lime,0,s,.12,w+.55,.23,.12,'b')
        for sign in (-1,1): box(sand,sign*.745,b,.076,.17,s-b,.076,'b')
        box(shade,0,0,.562,1.99,.14,.562,'bu')
    box(sand,0,0,.32,1.83,b,.32,'bu')
    for j in range(12):
        x=(j-5.5)*w/12
        box(tint(oak,rng.uniform(.82,1.25)),x,b,-.197,w/12-.004,s+r-b,.053,'b')
    for sign in (-1,1):
        x=sign*w/4
        if carved:
            for y,h in ((.26,.55),(.88,.9),(1.85,.3)):
                frame(walnut,x,y,-.14,.615,h,.06,.061)
                frame(trim,x,y+.063,-.145,.49,h-.126,.019,.046)
                if h>.4:
                    for j in range(8):
                        a=j*pi/4
                        line(trim,(x,y+h/2,-.16),(x+.162*cos(a),y+h/2+.162*sin(a),-.16),.013)
                        line(walnut,(x+.162*cos(a),y+h/2+.162*sin(a),-.16),
                             (x+.162*cos(a+pi/4),y+h/2+.162*sin(a+pi/4),-.16),.023)
            for j in range(4):
                line(trim,(sign*.032,2.18,-.155),(sign*(.12+j*.155),2.77-j*.173,-.155),.016)
        else:
            for y in (.45,.92,1.72,2.29):
                box(iron,x,y,-.17,w*.49,.046,.028,'b')
                for j in range(5):
                    u=sign*(.085+.122*j)
                    line(gold,(u,y+.023,-.17),(u,y+.023,-.148),.018,6)
        box(iron,sign*.114,1.15,-.103,.072,.17,.094,'b')
        ring(gold,sign*.114,1.169,-.088,.069,.012)
    box(walnut,0,b,-.112,.061,s+r-b,.09,'b')

def window(i):
    w,b,t=[(1.22,.77,2.77),(1.1,.82,2.54),(1.32,.78,2.57),(1.18,.81,2.55),(.86,1.86,2.42),
           (.88,.77,2.25),(1.28,.74,2.31),(1.28,.16,2.55)][i]
    rise={0:.49,5:.46,6:.51}.get(i,0)
    if i==7: b=.842
    wall(3.4 if 4<=i<=6 else 3.3,w,b,t,rise)
    if rise: arch(w,b,t-rise,rise,.16 if i!=5 else .13)
    sill(w,b)
    if i in (5,6):
        panel(tint(sand,.56),0,b,-.25,w,t-b)
        for j in range(5):
            panel(tint(sand,.62+.035*j),0,b+.001+j*.2,-.247,w,.194)
        if i==6:
            for side in (-1,1):
                box(shade,.69*side,0,.405,.224,.368,.389,'bu')
                box(sand,.69*side,.272,.437,.3,.099,.432,'b')
            box(sand,0,.368,.478,2.08,.113,.478,'b')
            box(lime,0,.481,.484,2.1,.035,.484,'b')
        return
    k=[oak,walnut,trim,oak,iron,sand,sand,oak][i]
    panel('screen' if i==2 else 'pane' if i in (4,7) else 'curtain',0,b,-.25,w,t-b)
    frame(k,0,b,-.172,w,t-b,.066,.078)
    box(k,0,b,-.146,.061,t-b,.102,'b')
    box(k,0,t-.48,-.156,w-.1,.056,.093,'b')
    if i==0:
        for x,y in head(w,t-rise,rise,8)[1:-1]:
            line(k,(0,t-rise,-.15),(x,y,-.15),.016)
    if i==2:
        for j in range(1,9): box(walnut,0,b+j*(t-b)/9-.01,-.197,w,.022,.043,'b')
        for j in range(1,6): box(walnut,w*(j/6-.5),b,-.192,.022,t-b,.045,'b')
    if i==1:
        for s in (-1,1):
            x=s*.846
            frame(blue,x,b,.119,.553,t-b,.063,.078)
            for j in range(21): box(blue_trim if j%5==1 else blue,x,b+.065+j*.075,.102,.44,.067,.056,'blr')
            for y in (b+.19,t-.225): box(iron,x-s*.13,y,.132,.301,.04,.014,'b')
    if i==4:
        for j in range(-3,4): line(iron,(j*.116,b,-.041),(j*.116,t,-.041),.016,8)
        box(iron,0,b+.22,-.018,w,.041,.046)
    if i==7:
        box(k,0,.842,-.127,w,.56,.12,'b')
        for x in (-.313,.313): frame(trim,x,.892,-.10,.54,.45,.031,.026)

def plate(x,y,z,r):
    line(iron,(x,y,.012),(x,y,z),.022,8)
    for i in range(16):
        a,b=i*pi/8,(i+1)*pi/8
        def point(t,u,h): return x+r*u*cos(t),y+r*u*sin(t),z+r*h
        face(copper,[(x,y,z),point(a,.76,.17),point(b,.76,.17)])
        face(gold,[point(a,.76,.17),point(a,1,.24),point(b,1,.24),point(b,.76,.17)])

def shop(i):
    w=[1.04,1.88,1.49][i]
    wall(3.4,w,.094,2.73,.57,.4)
    arch(w,.094,2.16,.57,.135)
    panel('pane',0,.094,-.4,w,2.636)
    frame(oak,0,.094,-.301,w,2.636,.071,.099)
    box(walnut,0,2.071,-.25,w,.086,.15,'b')
    for x in [-w*.42,0,w*.42]:
        box(oak,x,.094,-.26,.069,2,.14,'b')
    for s in (-1,1):
        frame(trim,s*w/4,.114,-.229,w*.45,.56,.044,.076)
        box(gold,s*.074,.951,-.206,.021,.265,.064)
    box(sand,0,0,.25,w+.35,.094,.25,'bu')
    box(walnut,0,2.906,.11,1.29,.39,.11,'b')
    panel('sign'+str(i),0,2.916,.115,1.264,.37)
    if i==0:
        for x,y,w in [(-.907,2.081,.696),(.922,1.613,.552)]:
            line(walnut,(x-w/2,y,.119),(x+w/2,y,.119),.021,8)
            for sign in (-1,1):
                line(iron,(x+sign*w*.43,y,.011),(x+sign*w*.43,y,.13),.014)
        drape('silk',-.907,.47,.115,.692,1.611)
        drape('indigo',.922,.397,.108,.537,1.216)
        for x,y,r in [(.91,1.96,.27),(.71,2.42,.176),(1.1,2.38,.14),(-.917,2.427,.244)]:
            plate(x,y,.156,r)
    elif i==1:
        for j in range(9):
            x=(j-4)*.246
            k=finish('wood','456457') if j%2==0 else lime
            p=[(x-.123,2.396,.65),(x+.123,2.396,.65),(x+.123,2.87,.028),(x-.123,2.87,.028)]
            face(k,p); face(k,p[::-1])
            box(k,x,2.26,.657,.246,.14,.018,'lrt')
        for x in (-1,1): line(iron,(x,1.98,.01),(x,2.398,.65),.018)
        lathe(walnut,-.799,.365,[(0,.194),(.07,.21),(.13,.065),(.605,.05),(.65,.26),(.69,.26)])
        lathe(copper,-.799,.365,[(.69,.096),(.75,.078),(.822,.127),(.985,.129),(1.04,.07),(1.079,.116),(1.137,.021)])
        line(gold,(-.71,.85,.365),(-.57,.95,.365),.02)
    else:
        for sign in (-1,1):
            x=sign*1.019
            for j in range(4):
                y=.414+j*.423
                box(oak,x,y,.316,.487,.048,.316,'b')
                for u in (-.111,.111):
                    k=rng.choice([copper,blue_trim,trim,gold])
                    lathe(k,x+u,.171,[(y+.048,.052),(y+.14,.091),(y+.21,.041),(y+.265,.036),(y+.278,.049)],8)
            plate(x,2.31,.111,.195)

def bracket(x,k,y=.05,d=.94):
    # Concave knee, with a little projecting scroll at its foot.
    outline=[(.02,0),(.11,0),(.2,.08),(.2,.18),(.29,.3),(.46,.421),(.72,.49),(.94,.508),(.94,.608),(.02,.608)]
    for (a,b),(c,e) in zip(outline,outline[1:]):
        z,q=a*d,c*d
        face(k,[(x-.069,b+y,z),(x+.069,b+y,z),(x+.069,e+y,q),(x-.069,e+y,q)])
        for s in (-1,1):
            p=[(x+s*.069,b+y,z),(x+s*.069,e+y,q),(x+s*.069,.608+y,.02)]
            if c!=.02: face(k,p[::-s])
    for t in (0,.49):
        box(k,x,y+t,.187,.205,.081,.185,'b')

def gallery(i):
    window(7)
    k,r=[(oak,trim),(blue,blue_trim),(walnut,trim),(sand,lime)][i]
    for x in (-.897,0,.897): bracket(x,k)
    box(k,0,.654,1.022,2.328,.141,1.022,'b')
    box(r,0,.77,1.061,2.382,.072,1.061,'b')
    for j in range(12):
        box(k,(j-5.5)*.185,.621,.974,.162,.034,.974,'bt')
    if i<3:
        box(k,0,2.899,1.12,2.43,.167,1.12,'b')
        for y,z in [(2.877,1.144),(3.052,1.198)]:
            box(r,0,y,z,2.534,.064,z,'b')
        box(iron,0,3.113,1.235,2.59,.038,1.235,'b')
        for j in range(15):
            box(r,(j-7)*.162,2.807,1.105,.081,.088,.15,'bt')
    # Build three sides in their own local coordinates.
    for side in (0,1,-1):
        start=len(mesh.verts)
        w=2.256 if not side else 1
        n=(4 if not side else 2)
        if i<2:
            for j in range(n):
                x=w*((j+.5)/n-.5)
                box(k,x,.842,.01,w/n,.596,.068,'lrut')
                frame(r,x,.903,.038,w/n-.082,.452,.029,.028)
                box(k,x,.964,.047,w/n-.195,.33,.031,'b')
                u,v=j/n,(j+1)/n
                panel('curtain' if (i+side)%2 else 'pane',x,1.462,-.049,w/n,1.406,[(u,0),(v,0),(v,1),(u,1)])
                box(k,x,2.414,.032,w/n,.052,.091,'blr')
                box(r,x,2.484,.022,.031,.365,.067,'b')
                box(k,x,1.511,.017,.027,.904,.068,'b')
            for y in (1.374,1.463,2.798):
                box(r,0,y,.074,w+.013,.057,.134,'b')
        if i==2:
            box(r,0,1.597,.04,w,.087,.08)
            for j in range(2*n):
                x=w*((j+.5)/(2*n)-.5)
                lathe(k,x,0,[(.83,.045),(.95,.042),(1.02,.078),(1.21,.034),(1.46,.024),(1.54,.048),(1.61,.04)],6)
        if i<3:
            for j in range(n+1):
                x=w*(j/n-.5)
                if i==2 and j%2: continue
                box(k,x,.842,.057,.079,2.039,.114,'tu')
                box(r,x,2.639,.078,.134,.144,.149)
                if i==2:
                    for s in (-1,1):
                        if 0<=j+s<=n:
                            line(r,(x,2.462,0),(x+s*.32,2.893,0),.036)
        else:
            for y in (.90,1.635,1.772): box(iron,0,y,.024,w,.038,.048)
            for j in range(n*2+1):
                x=w*(j/(n*2)-.5)
                line(iron,(x,.841,0),(x,1.783,0),.016)
                if j<2*n:
                    r0=w/(n*4)
                    path(iron,[(x+r0+r0*.86*cos(l*pi/4),1.289+.296*sin(l*pi/4),.005) for l in range(9)],.012,4)
        turn(start,side*pi/2,side*1.128,.50 if side else 1.)

def corner():
    for j in range(12):
        w=.468 if j%2 else .338
        box(sand,0,.275*j,.074,w,.275,.074,'btu')
        for i in range(2):
            x=w*(i-.5)/2
            block(lime,x-w/4,x+w/4,j*.275,(j+1)*.275,.107,.022)
    for j in range(3):
        box(lime,0,j*.081,.132,.509+j*.022,.081,.132,'b')

def crown():
    for j in range(10):
        x=(j-4.5)*.26
        block(sand,x-.13,x+.13,.094,.37,.081)
        box(lime,x,0,.169,.26,.095,.169,'blr')
        box(lime,x,.369,.188,.26,.091,.188,'blr')
        box(shade,x,.104,.116,.124,.084,.112,'b')
    for x in (-.79,.79):
        box(sand,x,.182,.457,.204,.073,.457,'b')
        for s in (-1,1): box(lime,x+s*.083,.255,.457,.038,.091,.457,'bu')
        box(dark,x,.251,.159,.129,.084,.11,'b')

def lantern():
    k=finish('metal','1b1b1e')
    box(k,0,.01,.073,.112,.322,.073,'b')
    box(k,0,.219,.642,.046,.05,.642,'b')
    path(k,[(0,.077+.142*(j/12)**2,.053+j*.037) for j in range(13)],.018,6)
    path(k,[(0,.107+.086*cos(j*pi/9),.172+.086*sin(j*pi/9)) for j in range(17)],.012)
    z=.6
    lathe(k,0,z,[(.184,.029),(.292,.037),(.344,.123),(.381,.123)],6)
    lathe(finish('stone','e3e5dc'),0,z,[(.381,.103),(.718,.167)],6)
    for j in range(6):
        a=j*pi/3
        line(k,(.103*cos(a),.38,z+.103*sin(a)),(.167*cos(a),.727,z+.167*sin(a)),.012,6)
    lathe(k,0,z,[(.71,.199),(.746,.199),(.76,.171),(.816,.123),(.88,.038),(.921,.035),(.984,.005)],6)

def pendant():
    box(oak,0,.368,.097,.133,.379,.097,'b')
    box(oak,0,.661,.69,.116,.104,.69,'b')
    line(trim,(0,.389,.07),(0,.707,.516),.046,8)
    box(trim,0,.633,.712,.145,.149,.069)
    z=.56
    lathe(iron,0,z,[(0,.018),(.052,.048),(.095,.045),(.132,.122),(.152,.123)],8)
    lathe(finish('metal','ffda8b'),0,z,[(.15,.109),(.411,.144)],8)
    lathe(iron,0,z,[(.406,.18),(.44,.183),(.52,.059),(.55,.044),(.575,.026),(.592,.026),(.61,.037),(.684,.023)],8)
    for j in range(8):
        a=pi*j/4
        line(iron,(.109*cos(a),.15,z+.109*sin(a)),(.148*cos(a),.421,z+.148*sin(a)),.009)

def leaves(x,y,z,size):
    for j in range(7):
        a=j*2.4+rng.random()*.5
        h=size*rng.uniform(.53,1.3)
        k=finish('stone',rng.choice(['52602c','758339','43572a','879142','a29b4b']))
        def p(u,v,w):
            return (x+h*(u*cos(a)-v*sin(a)),y+h*(u*sin(a)+v*cos(a)),z+h*w)
        mid=p(.43,0,.25)
        pts=[p(0,0,0),p(.34,-.38,.1),p(.72,-.25,.11),p(1,0,-.01),p(.72,.25,.1),p(.34,.38,.16)]
        for i in range(6):
            q=[mid,pts[i-1],pts[i]]
            face(k,q); face(k,q[::-1])

def vine():
    for j in range(3):
        points=[((j-1)*i*.048+.041*sin(i+j),.16*i,.061+.021*cos(i)) for i in range(12)]
        points[0]=(0,.016,0)
        path(walnut,points,.013)
        for x,y,z in points[2:]: leaves(x,y,z,.142)

def pipe():
    k=finish('metal','c59644')
    path(k,[(-1.3,.405,.128),(-.282,.405,.128),(-.23,.345,.128),(-.23,.069,.128),(-.174,.032,.128),(1.3,.032,.128)],.032,10)
    for j in range(3):
        path(iron,[(1.297*(i/8-1),.72+.05*j-(.249-.018*j)*sin(i*pi/16),.076+j*.025) for i in range(17)],.009)
    for x in (-1.06,.51,1.05):
        y=.405 if x<0 else .032
        box(iron,x,y-.032,.146,.041,.064,.146,'b')
        line(k,(x-.064,y,.128),(x+.064,y,.128),.042 if y>.1 else .032,12)

if __name__=='__main__':
    add('door','Carved',lambda:portal(True))
    add('door','Studded',lambda:portal(False),2)
    for i,name in enumerate(['Arch','Shutters','Shebeke','Plain','Bars','Niche','Bench']):
        add('window' if i<4 else 'low',name,lambda:window(i),[3,3,1,5,4,1,1][i])
    for i,name in enumerate(['Carpets','Tea','Gifts']): add('shop',name,lambda:shop(i))
    for i,name in enumerate(['Walnut','Blue','Veranda','Iron']): add('balcony',name,lambda:gallery(i),[4,2,2,3][i])
    add('wall','Stone',lambda:wall(3.3))
    add('corner','Quoins',corner)
    add('top','Spouts',crown)
    add('hang','Lantern',lantern,5)
    add('hang','Bracket',pendant,2)
    add('hang','Vine',vine)
    add('hang','Gas',pipe,2)
    save('OldCity',parts,maps())
    Path('OldCity.json').write_text(json.dumps(table,indent=2)+'\n')
    bake('OldCity')
