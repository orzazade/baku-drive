"""What the rich houses of 1935 to 1958 have: columned balconies one above the other, deep eaves
with a railing, a gateway, arcades, roof turrets. Measures after photos, see SOURCES.md."""
from math import sin,cos,pi,tan
import mesh
from mesh import box,face,panel,line,finish
from bodies import (moved,turned,prism,round_corner,arches,ribbon,hole,rosette,carving,curve)

ash=finish('stone','e7cda1')
rim=finish('stone','fce5bf')
ochre=finish('stone','bb9c72')
clay=finish('stone','8d6748')
sand=finish('stone','c39c72')
shade=finish('stone','8f7a5f')
leaf=finish('stone','d3b384')
iron=finish('metal','2b2a29')
tin=finish('metal','8b9296')
white=finish('metal','f1f0e5')
timber=finish('wood','7a4b36')

def baluster(k,x,z,y,h,r=.05,n=6):
    turned(k,x,z,[(y+h*a,r*b) for a,b in [(0,.95),(.09,.95),(.13,.6),(.34,1.),(.62,.5),(.84,.62),(.89,.95),(1,.95)]],n)

def shaft(x,z,y,top,r,cap=.3,n=10):
    """A thin column: square foot, swelling shaft, spreading capital, square plate."""
    box(rim,x,y,z+r*1.5,r*3,.05,r*3)
    turned(rim,x,z,[(y+.05,r*1.4),(y+.09,r*1.4),(y+.12,r*1.02),(y+.5*(top-y),r),(top-cap-.03,r*.86),
                   (top-cap,r*1.15),(top-cap+.03,r*1.15),(top-cap+.05,r*.92),(top-.1,r*1.55),(top-.05,r*1.75)],n)
    box(rim,x,top-.05,z+r*1.9,r*3.8,.05,r*3.8)

# ---------------------------------------------------------------- balconies with columns
SIDE=1.36          # half the width of the box
FACE=1.08          # its front
ROOM=dict(w=1.9,b=.24,t=2.98)

def rail(look,y,x0,x1,z,posts,h=.84):
    """Stone railing between x0 and x1 along the plane z, with small piers at the posts."""
    t=.13
    box(ash,(x0+x1)/2,y,z,x1-x0,.09,t)
    box(rim,(x0+x1)/2,y+h-.1,z+.03,x1-x0,.1,t+.06)
    stops=[x0]+sum(([p-.065,p+.065] for p in posts),[])+[x1]
    for p in posts:
        box(rim,p,y+.09,z+.012,.13,h-.19,t+.024)
    for a,b in zip(stops[::2],stops[1::2]):
        w=b-a
        if look=='A':
            box(ash,(a+b)/2,y+.09,z-.045,w,h-.19,.06)
            carving((a+b)/2,y+h/2-.01,z-.045,w-.05,h-.27,clay,sand)
        else:
            m=max(1,round(w/.155))
            for j in range(m):
                baluster(rim,a+(j+.5)*w/m,z-t/2,y+.09,h-.19,.054)

def storey(look,floor,spring,top,plates,rail_h=.84):
    """Railing, columns and arches on three sides, between the floor and the beam."""
    s,f=SIDE,FACE
    p=.2
    corner=[(sx*(s-p/2),f) for sx in (-1,1)]
    seats=[-.415,.415]
    # Piers: at the corners, and flat ones against the house.
    for x,z in corner+[(sx*(s-p/2),.09) for sx in (-1,1)]:
        d=p if z>.5 else .09
        back='' if z>.5 else 'b'
        box(ash,x,floor,z,p,top-floor,d,back)
        if z>.5:
            box(rim,x,spring-.11,z+.025,p+.05,.11,d+.05)
            box(rim,x,floor+rail_h,z+.02,p+.04,.07,d+.04)
            if look=='B':
                for j in (-1,0,1):
                    box(rim,x+j*.055,floor+rail_h+.12,z+.014,.028,spring-floor-rail_h-.33,.014)
    rail(look,floor,-(s-p),s-p,f-.03,seats,rail_h)
    for sx in (-1,1):
        with moved(90*sx,x=sx*s):
            a,b=(-f+p,-.09) if sx>0 else (.09,f-p)
            rail(look,floor,a,b,-.03,[],rail_h)
    for x in seats:
        shaft(x,f-.095,floor+rail_h,spring,.056 if look=='A' else .068)
    r=.335
    holes=[(-.79,r,.43),(0,r,.43),(.79,r,.43)] if look=='A' else [(-.79,.32,.32),(0,.345,.345),(.79,.32,.32)]
    arches(ash,-(s-p),s-p,spring,top,f-.02,f-.18,holes,12)
    for c,r,h in holes:
        ribbon(rim,c,r,h,.05,spring,spring,f-.02,f+.012,12,.012)
        if look=='B':
            box(rim,c,spring+h-.02,f+.045,.09,.17,.075)
    side=[((f-p+.09)/2,.36,.45 if look=='A' else .36)]
    for sx in (-1,1):
        with moved(90*sx,x=sx*s):
            c,r,h=side[0]
            a,b=(-f+p,-.09) if sx>0 else (.09,f-p)
            c=-sx*c
            arches(ash,a,b,spring,top,-.02,-.18,[(c,r,h)],12)
            ribbon(rim,c,r,h,.05,spring,spring,-.02,.012,12,.012)
            if plates:
                carving(c,(plates[0]+plates[1])/2,-.02,.66,plates[1]-plates[0],clay,sand)
    if plates:
        for c in (-.79,0,.79):
            carving(c,(plates[0]+plates[1])/2,f-.02,.68,plates[1]-plates[0],clay,sand)

def slab(y,d=1.2,w=2.84):
    box(ash,0,y,d-.06,w-.12,.1,d-.06,'b')
    box(rim,0,y+.1,d,w,.09,d,'b')
    box(ochre,0,y+.19,d-.05,w-.1,.03,d-.05,'b')

def room(tools,i,floor=0.):
    """The wall behind: a wide window door, in the shade of the balcony."""
    wall,glazing=tools
    w,b,t=ROOM['w'],ROOM['b']+floor,ROOM['t']
    wall(3.7,w,b,t,i)
    glazing(w,b,t,i,-.25,timber if i%2 else white,4)
    for s in (-1,1):
        box(rim,s*(w/2+.05),b,.03,.1,t-b,.03,'b')
    box(rim,0,t,.05,w+.24,.1,.05,'b')

def console(y,top,deep,w=.24,k=rim):
    """A carved bracket in three curls, from the wall to `deep`."""
    h=top-y
    def curl(z0,z1,a,b,n=5):
        return [(a+(b-a)*(1-cos(pi/2*j/n)),z0+(z1-z0)*sin(pi/2*j/n)) for j in range(n+1)]
    pts=[(y,0)]+curl(.05,deep*.3,y,y+h*.36)+curl(deep*.34,deep*.64,y+h*.38,y+h*.62)+curl(deep*.7,deep,y+h*.64,y+h*.86)
    pts+=[(top,deep),(top,0)]
    prism(k,pts,-w/2,w/2,back=False)
    for s in (-1,1):
        for z,u,r in ((deep*.2,y+h*.5,h*.1),(deep*.48,y+h*.74,h*.09)):
            with moved(90*s,x=s*w/2):
                rosette(ochre,-s*z,u,0,r,.02,6)

def eyvan(tools,look,i):
    room(tools,i)
    slab(0)
    if look=='A': storey(look,.22,2.62,3.7,(3.18,3.62))
    else:
        storey(look,.22,2.78,3.7,None)
        box(rim,0,3.28,FACE+.03,2*SIDE-.4,.06,.05)
        for j in range(17):
            box(rim,(j-8)*.137,3.5,FACE+.03,.07,.1,.05)

def eyvan_top(tools,look,i):
    room(tools,i)
    slab(0)
    storey(look,.22,2.42 if look=='A' else 2.5,3.08,None)
    s,f=SIDE,FACE
    # Ceiling and eave in one: the profile runs out over the front, the ends are closed.
    box(ash,0,3.08,f+.03,2*s+.06,.1,f+.03,'b')
    if look=='A':
        eave=[(3.2,0),(3.2,1.24),(3.23,1.24),(3.23,1.285),(3.33,1.3),(3.36,1.3),(3.6,.1),(3.6,0)]
        prism(rim,[(3.18,0),(3.18,1.2),(3.21,1.24),(3.21,1.27),(3.32,1.27),(3.32,0)],-1.57,1.57,back=False)
        prism(tin,[(3.32,0),(3.32,1.3),(3.345,1.3),(3.62,.05),(3.62,0)],-1.595,1.595,back=False)
        for x in (-1.26,-.79,-.415,0,.415,.79,1.26):
            prism(rim,[(3.03,f-.03),(3.03,f+.03),(3.08,f+.07),(3.175,f+.15),(3.175,f-.03)],x-.045,x+.045)
        for sx in (-1,1):
            for z in (.22,.62,.98):
                with moved(90*sx,x=sx*s,z=z):
                    prism(rim,[(2.86,-.03),(2.86,.03),(2.95,.05),(3.05,.12),(3.13,.19),(3.175,.19),(3.175,-.03)],-.05,.05)
    else:
        prism(rim,[(3.18,0),(3.18,1.12),(3.26,1.15),(3.26,1.2),(3.33,1.25),(3.38,1.25),(3.38,0)],-1.49,1.49,back=False)
        for j in range(17):
            box(rim,(j-8)*.16,3.0,f+.05,.08,.075,.07)
        # A low stone wall with balls stands on it.
        for x in (-1.3,0,1.3):
            box(ash,x,3.38,1.13,.17,.2,.17)
            turned(rim,x,1.045,[(3.58,.03),(3.6,.075),(3.64,.085),(3.67,.05),(3.695,.012)],8)
        for a,b in ((-1.215,-.085),(.085,1.215)):
            box(ash,(a+b)/2,3.38,1.09,b-a,.15,.09)
        for sx in (-1,1):
            box(ash,sx*1.3,3.38,.96,.09,.15,.96,'b')

def foot_arch(tools,i):
    """A deep pointed arch in the wall; two big brackets carry the balcony of the next floor."""
    wall,glazing=tools
    r,b,spring,h=.93,.2,1.98,1.22
    hole('a',3.2,3.7,0,r,h,b,spring,.25,ash)
    glazing(2*r,b,spring+h,1,-.25,white,4)
    ribbon(ash,0,r,h,.17,spring,.05,-.001,.1,14)
    ribbon(rim,0,r,h,.05,spring,.05,.1,.15,14,.04)
    ribbon(rim,0,r,h,.045,spring,.05,-.001,.14,14,.18)
    for s in (-1,1):
        box(rim,s*(r+.115),0,.17,.29,.22,.17,'b')
    # Iron railing on a thin plate of stone.
    box(rim,0,.02,.36,2.02,.09,.36,'b')
    for y,h2 in ((.16,.03),(.98,.045)):
        box(iron,0,y,.33,1.92,h2,.035)
        for s in (-1,1): box(iron,s*.94,y,.295,.03,h2,.295,'b')
    for j in range(17):
        x=(j-8)*.1165
        box(iron,x,.19,.322,.018,.79,.018)
        if j%2: rosette(iron,x,.58,.323,.05,.014,4)
    for s in (-1,1):
        for z in (.09,.2): box(iron,s*.945,.19,z,.018,.79,.018)
    for s in (-1,1):
        with moved(x=s*1.3):
            box(rim,0,2.36,.16,.3,.1,.16,'b')
            turned(rim,0,.09,[(2.2,.02),(2.25,.07),(2.32,.06),(2.36,.085)],8)
            console(2.46,3.58,1.1)
            box(rim,0,3.58,1.13,.32,.12,1.13,'b')
    # The beam between them and the dark ceiling of the balcony above.
    box(ash,0,3.6,1.02,2.28,.1,.16)
    carving(0,3.42,.0,1.5,.2,clay,sand)

def foot_base(tools,i):
    """The box begins here: steps of stone grow out of the wall and carry it."""
    room(tools,i,.42)
    n=5
    for j in range(n):
        d=.22+.98*sin(pi/2*(j+1)/n)
        w=1.7+1.14*sin(pi/2*(j+1)/n)
        box([ash,rim][j%2],0,j*.095,d,w,.095,d,'b')
    for j in range(9):
        rosette(ochre,(j-4)*.29,.43,1.2,.04,.02,4)
    box(ochre,0,.475,1.15,2.74,.065,1.15,'b')
    storey('B',.54,2.78,3.7,None,.8)
    box(rim,0,3.28,FACE+.03,2*SIDE-.4,.06,.05)
    for j in range(17):
        box(rim,(j-8)*.137,3.5,FACE+.03,.07,.1,.05)

# ---------------------------------------------------------------- eaves with a railing
OUT=.41
def crown_profiles(look):
    """Closed (height, depth) loops, the same for the run and the corner."""
    if look=='B':
        return 2.4,[
            (ash,[(0,-.3),(0,.05),(1.0,.05),(1.0,-.3)]),
            (rim,[(0,.05),(0,.1),(.05,.13),(.09,.13),(.09,.05)]),
            (ochre,[(.58,.05),(.58,.11),(.63,.11),(.63,.05)]),
            (rim,[(1.0,-.3),(1.0,.8),(1.05,.82),(1.05,.88),(1.13,.89),(1.16,.93),(1.22,.97),(1.28,.98),(1.28,-.3)]),
            (tin,[(1.28,-.3),(1.28,1.0),(1.305,1.0),(1.36,.72),(1.36,-.3)]),
            (ash,[(1.36,.42),(1.36,.68),(1.47,.68),(1.47,.42)]),
            (rim,[(1.98,.41),(1.98,.69),(2.02,.71),(2.08,.71),(2.08,.41)])]
    return 1.95,[
            (ash,[(0,-.3),(0,.05),(.84,.05),(.84,-.3)]),
            (rim,[(.1,.05),(.1,.12),(.14,.15),(.2,.15),(.2,.05)]),
            (ash,[(.34,.05),(.34,.2),(.42,.24),(.46,.24),(.46,.05)]),
            (rim,[(.84,-.3),(.84,.8),(.88,.83),(.88,.9),(.98,.91),(1.02,.96),(1.09,.98),(1.09,-.3)]),
            (tin,[(1.09,-.3),(1.09,1.0),(1.115,1.0),(1.17,.7),(1.17,-.3)]),
            (ash,[(1.17,.36),(1.17,.62),(1.27,.62),(1.27,.36)]),
            (rim,[(1.6,.35),(1.6,.63),(1.64,.65),(1.69,.65),(1.69,.35)])]

PITCH={'B':(5,.19),'C':(8,.15)}      # brackets in a bay, width of one
def crown_bracket(look,x):
    if look=='B':
        w=PITCH['B'][1]
        pts=[(.12,.05),(.12,.12),(.2,.17),(.3,.18),(.36,.15),(.44,.19),(.53,.27),(.6,.28),(.66,.27),
             (.74,.4),(.8,.58),(.83,.68),(.88,.74),(.96,.76),(1.0,.76),(1.0,.05)]
        prism(rim,pts,x-w/2,x+w/2)
        box(rim,x,.64,.32,w+.05,.05,.27)
        for s in (-1,1):
            with moved(90*s,x=x+s*w/2):
                rosette(ochre,-s*.42,.88,0,.075,.018,6)
                rosette(ochre,-s*.13,.35,0,.05,.018,6)
    else:
        w=.15
        pts=[(.46,.05),(.46,.16),(.52,.2),(.6,.24),(.66,.4),(.7,.6),(.73,.74),(.77,.78),(.84,.78),(.84,.05)]
        prism(rim,pts,x-w/2,x+w/2)
        box(ash,x,.8,.8,w+.05,.04,.75)

def crown_field(look,x,w):
    """Between two brackets: a niche on the frieze and a sunk plate under the eave."""
    if look=='B':
        box(clay,x,.13,.062,w,.44,.012)
        arches(rim,x-w/2,x+w/2,.34,.57,.1,.062,[(x,w/2-.03,.2)],8)
        for s in (-1,1): box(rim,x+s*(w/2-.015),.13,.1,.03,.21,.038)
        rosette(sand,x,.36,.062,.09,.035,6,1.,.62)
        for s in (-1,1): rosette(sand,x+s*.11,.24,.062,.055,.03,3)
        rosette(sand,x,.18,.062,.04,.03,4)
        # Under the eave, looking down: a plate with a star.
        box(clay,x,.985,.7,w,.015,.42)
        for d in (.7,.31): box(sand,x,.965,d,w,.02,.03)
        with_star_down(sand,x,.985,.49,.09)
    else:
        rosette(rim,x,.27,.05,.055,.05,6)
        box(ochre,x,.825,.72,w-.04,.015,.5)
        with_star_down(rim,x,.825,.47,.07)

def with_star_down(k,x,y,z,r,n=6):
    p=[(x+r*(1 if j%2==0 else .47)*cos(pi*j/n),y,z+r*(1 if j%2==0 else .47)*sin(pi*j/n)) for j in range(2*n)]
    for j in range(2*n):
        a,b=p[j],p[(j+1)%(2*n)]
        face(k,[a,b,(x,y-.03,z)])
        face(k,[b,a,(x,y,z)])

def crown_post(look,x,high):
    if look=='B':
        box(rim,x,1.36,.72,.3,.12,.34)
        box(ash,x,1.48,.685,.24,.56,.27)
        box(rim,x,2.04,.73,.33,.07,.36)
        carving(x,1.76,.685,.17,.42,ochre,rim)
        turned(rim,x,.55,[(2.11,.07),(2.14,.06),(2.16,.11),(2.23,.145),(2.3,.125),(2.35,.06),(high,.012)],10)
    else:
        box(rim,x,1.17,.655,.26,.105,.31)
        box(ash,x,1.27,.62,.22,.36,.25)
        box(rim,x,1.63,.665,.28,.07,.33)
        # A bud of stone.
        turned(rim,x,.5,[(1.7,.06),(1.72,.045),(1.75,.09),(1.8,.1),(1.86,.075),(1.91,.04),(high,.01)],10)

def crown(look):
    high,parts=crown_profiles(look)
    for k,p in parts: prism(k,p,-1.6,1.6)
    n,w=PITCH[look]
    for j in range(n):
        x=(j+.5-n/2)*3.2/n
        crown_bracket(look,x)
    gap=3.2/n-w
    # The fields sit on the seams of the brackets; the outer two are halves of one.
    for j in range(1,n): crown_field(look,(j-n/2)*3.2/n,gap)
    for s in (-1,1): crown_half(look,s*(1.6-gap/4),gap/2,s)
    crown_post(look,0,high)
    y,h,z,r=(1.47,.51,.55,.05) if look=='B' else (1.27,.33,.49,.042)
    m=20 if look=='B' else 24
    for j in range(m):
        x=(j+.5-m/2)*3.2/m
        if abs(x)>.2: baluster(rim,x,z,y,h,r)

def crown_half(look,x,w,seam):
    # Half a field, closed on all sides. seam: on which side the next bay follows.
    if look=='B':
        box(clay,x,.13,.062,w,.44,.012)
        box(rim,x,.53,.1,w,.04,.038)
        box(clay,x,.985,.7,w,.015,.42)
        for d in (.7,.31): box(sand,x,.965,d,w,.02,.03)
        rosette(sand,x-seam*.01,.31,.062,.055,.035,4)
    else:
        box(ochre,x+seam*.01,.825,.72,w-.02,.015,.5)

def crown_corner(look):
    """From the end of a run round the corner to the end of the run in the other street.
    x=0 and z=-0.41 are the two joints; the walls meet at x=0.41, z=0."""
    high,parts=crown_profiles(look)
    for k,p in parts: round_corner(k,p,OUT)
    n,w=PITCH[look]
    first=1.6/n
    gap=3.2/n-w
    y,h,z,r=(1.47,.51,.55,.05) if look=='B' else (1.27,.33,.49,.042)
    step=.16 if look=='B' else 3.2/24
    def leg():
        crown_bracket(look,first)
        crown_half(look,gap/4,gap/2,-1)
        if look=='B':
            box(clay,.63,.985,.7,.38,.015,.2)
            box(sand,.63,.965,.7,.38,.02,.03)
        x=step/2
        while x<OUT+z-.2:
            baluster(rim,x,z,y,h,r)
            x+=step
    leg()
    with moved(flip=OUT): leg()
    # The corner post is square and stands on the mitre.
    if look=='B': shift,mid=OUT,.55
    else: shift,mid=OUT,.5
    with moved(x=shift+mid): crown_post(look,0,high)

# ---------------------------------------------------------------- gateway
def gate(tools):
    """Ground floor and first floor. The passage is 41 cm deep but narrows and darkens as 1.2 m would."""
    W,H=3.2,8.3
    r,h,spring=1.2,1.44,4.8
    # Wall in the two pictures of the kit: big stones below, the common ones above 4.6 m.
    A=W/2
    for s in (-1,1):
        a,b=(-A,-r) if s<0 else (r,A)
        for tile,y0,y1 in (('ground',0,4.6),('a',4.6,spring),('a',spring,H)):
            v0,span=(0,4.6) if tile=='ground' else (4.6,3.7)
            q=[(a,y0,0),(b,y0,0),(b,y1,0),(a,y1,0)]
            face(tile,q,[(x/W+.5,(y-v0)/span) for x,y,_ in q])
    n=20
    pts=[(x,spring+y) for x,y in curve(r,h,n)]
    for (x,y),(u,v) in zip(pts,pts[1:]):
        q=[(x,y,0),(u,v,0),(u,H,0),(x,H,0)]
        face('a',q,[(a/W+.5,(b-4.6)/3.7) for a,b,_ in q])
    # The vault, in rings: each is a little smaller, further back and darker.
    tint=['d8b98a','ab8f68','80694c','594937']
    rings=[(0,1.,0.),(-.12,1.,0.),(-.215,.93,.1),(-.305,.85,.2),(-.4,.76,.31)]
    def ring(z,s,g):
        o=[(x*s,spring*(1-.12*(1-s))+y*s) for x,y in curve(r,h,n)]
        return [(-r*s,g,z)]+[(x,y,z) for x,y in o]+[(r*s,g,z)]
    rs=[ring(*q) for q in rings]
    for j,(a,b) in enumerate(zip(rs,rs[1:])):
        k=finish('stone',tint[j])
        for p,q,u,v in zip(a,a[1:],b,b[1:]):
            face(k,[u,v,q,p])
        # Cobbles rise with the depth, as they do for the eye.
        face(finish('stone',['8b857c','6b665f','524e49','3a3734'][j]),[a[0],a[-1],b[-1],b[0]])
        if j:
            # Ribs of the vault.
            z,s,g=rings[j]
            y0=spring*(1-.12*(1-s))
            ribbon(finish('stone',['d2b487','a48a63','6f5d45'][j-1]),0,r*s-.055,h*s-.055,.055,y0,g,z-.02,z+.012,n)
    # Coffers between the ribs: slanting bars that cross.
    for j in (1,2,3):
        a,b=rs[j],rs[j+1]
        k=finish('stone',['c9ab7d','9c825d','6d5a43'][j-1])
        for m in range(1,n+1,2):
            for p,q in ((a[m],b[m+2] if m+2<len(b)-1 else None),(b[m],a[m+2] if m+2<len(a)-1 else None)):
                if q: bar(k,(*p[:2],p[2]+.012),(*q[:2],q[2]+.012),.018)
    # The last part of the passage is drawn on the back: rib after rib, each smaller and darker,
    # and at the far end the yard, a small bright arch with a tree in it.
    z,s,g=rings[-1]
    top=rs[-1]
    def smaller(q):
        return [(x*q,(g if i in (0,len(top)-1) else g+(y-g)*(q+(1-q)*.12)),z) for i,(x,y,_) in enumerate(top)]
    low=top
    for q,c,net in ((.965,'a88c64',None),(.8,'6b573f','b79a6e'),(.765,'8d7553',None),(.64,'44382a','78644a'),(.61,'5f4f3a',None),(.55,'2a221a',None)):
        old,low=low,smaller(q)
        k=finish('stone',c)
        for i in range(len(top)-1):
            face(k,[low[i],low[i+1],old[i+1],old[i]])
        if net:
            # The net of ribs with a dark stone flower in every eye.
            for i in range(1,len(top)-3,2):
                for a,b in ((old[i],low[i+2]),(low[i],old[i+2])):
                    bar(finish('stone',net),(*a[:2],z+.0145),(*b[:2],z+.0145),.03*q)
                a,b=old[i],low[i]
                rosette(clay,(a[0]+b[0])/2,(a[1]+b[1])/2,z+.002,.05*q,.012,4)
    sky=finish('stone','8b8674')
    for i in range(1,len(low)-2):
        face(sky,[low[0],low[i+1],low[i]])
    face(sky,[low[0],low[-1],low[-2]])
    green=finish('stone','3f4a33')
    for x,y,q,d in ((-.28,1.5,.3,2),(.05,1.9,.33,4),(.3,1.45,.27,6),(-.05,1.2,.28,8)):
        rosette(green,x*.9,y+.45,z+d*.0015,q*.9,.012,8,1.,.86)
    box(finish('stone','6d675b'),0,g+.001,z+.014,1.05,.5,.012)
    # Carved frame: flat stone, round moulding, a strip of leaves, an outer edge.
    ribbon(ash,0,r,h,.3,spring,.6,-.001,.09,n)
    ribbon(rim,0,r,h,.05,spring,.61,.09,.16,n,.0)
    ribbon(rim,0,r,h,.045,spring,.62,.09,.15,n,.25)
    ribbon(rim,0,r,h,.05,spring,.61,-.001,.19,n,.305)
    for s in (-1,1):
        x=s*(r+.18)
        for j in range(41):
            rosette(leaf,x-s*.03,.7+j*.099,.09,.056,.026,3 if j%2 else 4,1.3,.7)
        box(ash,s*(r+.1925),0,.2,.405,.5,.2,'b')
        box(rim,s*(r+.19),.5,.23,.4,.12,.23,'b')
        box(rim,s*(r+.19),spring-.13,.21,.4,.13,.12)
    way=curve(r+.15,(h+.15)*1.02,42)
    for i,(x,y) in enumerate(way[1:-1]):
        rosette(leaf,x,spring+y,.09,.056,.026,3 if i%2 else 4,1.2,.7)
    rosette(rim,0,spring+h+.17,.09,.12,.05,8,1.,.75)
    # Above the arch: a carved plate between two medallions.
    carving(0,7.5,0,1.5,.42,clay,sand)
    for s in (-1,1):
        rosette(rim,s*1.2,7.2,0,.2,.03,12,1.,.9)
        rosette(leaf,s*1.2,7.2,.012,.15,.04,8,1.,.74)
    # Iron leaves, one of them shows its star.
    z=-.05
    top=3.5
    for s in (-1,1):
        box(iron,s*(r-.03),.02,z,.05,top,.05)
        box(iron,s*.03,.02,z,.045,top-.1,.045)
        for y,t in ((.03,.34),(1.62,.05),(2.62,.05)):
            box(iron,s*.578,y,z-.004,1.05,t,.03)
        for j in range(1,9):
            x=s*(.05+j*.116)
            box(iron,x,.36,z-.01,.017,2.75,.017)
            for y in (.9,1.3,2.1): turned(iron,x,z-.018,[(y,.012),(y+.02,.026),(y+.045,.012)],6)
        rosette(iron,s*.57,1.14,z,.24,.05,4)
        rosette(iron,s*.57,.19,z-.004,.12,.03,8)
        for j in range(3):
            rosette(iron,s*(.22+.35*j),2.2,z,.09,.02,4)
    for y,t in ((3.08,.06),(3.44,.07)):
        box(iron,0,y,z+.006,2*r-.08,t,.04)
    for j in range(11):
        x=(j-5)*.195
        rosette(iron,x,3.29,z-.01,.1,.025,8)
    for x,y,q in ((0,3.72,.24),(-.27,3.6,.12),(.27,3.6,.12),(-.52,3.58,.09),(.52,3.58,.09)):
        rosette(iron,x,y,z-.01,q,.04,8,.8)

def bar(k,p,q,t):
    """A thin square bar between two points, closed."""
    import numpy as np
    p,q=np.array(p),np.array(q)
    v=(q-p)/np.linalg.norm(q-p)
    a=np.cross(v,[.0,.2,.98])
    a=a/np.linalg.norm(a)*t/2
    b=np.cross(v,a)
    c=[a+b,-a+b,-a-b,a-b]
    P=[tuple(p+i) for i in c]
    Q=[tuple(q+i) for i in c]
    for i in range(4):
        j=(i+1)%4
        face(k,[P[i],P[j],Q[j],Q[i]])
    face(k,P[::-1])
    face(k,Q)

# ---------------------------------------------------------------- arcades
def pier_round(s):
    """Half a column on the joint; the next bay brings the other half."""
    x0=s*1.6
    r=.27
    n=8
    levels=[(.34,.36),(.42,.36),(.47,.31),(.52,.33),(.56,.33),(.6,.28),(1.6,.275),(2.24,.245),(2.27,.28),(2.31,.28),(2.33,.25),(2.5,.36),(2.56,.38)]
    zc=-.02
    def p(j,l):
        a=pi*j/n
        return (x0-s*l[1]*sin(a),l[0],zc+l[1]*cos(a))
    for a,b in zip(levels,levels[1:]):
        for j in range(n):
            q=[p(j,a),p(j,b),p(j+1,b),p(j+1,a)]
            face(rim if a[0]<.6 or a[0]>2.2 else ash,q if s>0 else q[::-1])
    for l,up in ((levels[0],False),(levels[-1],True)):
        for j in range(1,n):
            q=[p(0,l),p(j,l),p(j+1,l)]
            face(rim,q if (s>0)!=up else q[::-1])
    for a,b in zip(levels,levels[1:]):
        q=[p(n,a),p(0,a),p(0,b),p(n,b)]
        face(rim,q if s<0 else q[::-1])
    half(rim,s,.42,0,.34,zc+.42,.38+zc+.42)
    half(rim,s,.42,2.56,.14,zc+.42,.38+zc+.42)

def half(k,s,w,y,h,z,d,extra=''):
    """A block against the joint."""
    box(k,s*(1.6-w/2),y,z,w,h,d,extra)

def pier_square(s):
    half(ash,s,.36,0,.5,.3,.7)
    half(rim,s,.38,.5,.08,.33,.73)
    y,j=.58,0
    while y<2.5:
        half(ash,s,.33 if j%2 else .345,y+.012,.296,.25 if j%2 else .265,.65,'')
        half(shade,s,.3,y,.012,.23,.63,'')
        y+=.308
        j+=1
    half(rim,s,.4,y,.06,.31,.71)
    half(rim,s,.44,y+.06,.09,.35,.75)
    return y+.15

def shop_behind(i,w,top,n):
    """The shop window of the kit behind the arch, 40 cm back."""
    b=.16
    panel('stock'+str(i),0,0,-.4,w,top)
    w-=.02      # the frame ends inside the piers
    k=[timber,iron][i%2]
    box(shade,0,0,-.33,w,b,.068)
    for x in (-w/2+.042,w/2-.042): box(k,x,b-.012,-.335,.08,top-b-.01,.06)
    for j in range(1,n):
        box(k,w*(j/n-.5),b-.016,-.345,.06,top-b-.01,.0475)
    box(k,0,2.62,-.33,w-.008,.09,.066)
    box(k,0,b-.008,-.33,w-.008,.07,.064)
    # The door: handle, kick plate.
    x=w/n/2 if n%2==0 else 0
    box(k,x,b-.02,-.325,w/n-.02,.42,.0705)
    line(finish('metal','e3b66b'),(x+w/n*.36,1.05,-.3),(x+w/n*.36,1.5,-.3),.018,8)

def arcade(look,i):
    W,G=3.2,4.6
    if look=='A':
        r,h,spring,f=1.22,1.42,2.7,.24
        for s in (-1,1): pier_round(s)
    else:
        r,h,f=1.22,1.22,.2
        for s in (-1,1): spring=pier_square(s)
    A=W/2
    uv=('ground',lambda x,y:(x/W+.5,y/G))
    arches(ash,-A,A,spring,G,f,-.399,[(0,r,h)],18,uv)
    shop_behind(i,W,G,3 if look=='A' else 4)
    # Dark ceiling over the walk is the soffit of the arch itself; its edge is carved.
    ribbon(rim,0,r,h,.13,spring,spring,f,f+.05,18,.03)
    ribbon(rim,0,r,h,.05,spring,spring,f,f+.09,18,.16)
    for k,y,t,d in ((ash,4.3,.08,f+.057),(rim,4.38,.07,f+.1),(ash,4.45,.09,f+.06),(rim,4.54,.06,f+.13)):
        prism(k,[(y,f),(y,d),(y+t,d),(y+t,f)],-A,A)
    if look=='A':
        for s in (-1,1): rosette(rim,s*1.22,3.96,f,.19,.02,12,1.,.92)
        for s in (-1,1): rosette(leaf,s*1.22,3.96,f+.006,.13,.045,8,1.,.72)
        for j in range(-6,7):
            x,y=curve(r+.12,h+.13,24)[j+12]
            rosette(ochre,x,spring+y,f+.05,.05,.03,4)
    else:
        prism(rim,[(spring+h-.06,f-.03),(spring+h-.06,f+.1),(spring+h+.34,f+.17),(spring+h+.34,f-.03)],-.11,.11)
        for j in range(20):
            box(rim,(j-9.5)*.16,4.28,f+.045,.08,.09,.055)
        for s in (-1,1):
            half(ash,s,.17,spring,4.28-spring,f+.05,.05)
            half(rim,s,.2,4.12,.12,f+.085,.035)
        for j in range(1,10):
            # Joints of the arch stones.
            a=pi*j/10
            if j==5: continue
            with moved(x=(r+.09)*cos(a),y=spring+(r+.09)*sin(a)):
                rosette(rim,0,0,f+.05,.055,.03,4)

# ---------------------------------------------------------------- turrets
def crest(x0,x1,y,z,n):
    """Lily-shaped teeth along the edge."""
    w=(x1-x0)/n
    pts=[(.0,-.42),(.0,.42),(.18,.42),(.3,.3),(.42,.46),(.62,.3),(.72,.12),(.86,0),(.72,-.12),(.62,-.3),(.42,-.46),(.3,-.3),(.18,-.42)]
    from bodies import triangles
    for j in range(n):
        c=x0+(j+.5)*w
        q=[(c+b*w,y+a*.62) for a,b in pts]
        for t in triangles(q):
            face(rim,[(*q[i],z) for i in t])
            face(rim,[(*q[i],z-.11) for i in t[::-1]])
        for (a,b),(d,e) in zip(q,q[1:]+q[:1]):
            face(rim,[(a,b,z),(a,b,z-.11),(d,e,z-.11),(d,e,z)])

def turret_square():
    """After the two towers of the house on Nizami street: open arches, a plate of stars, a flared edge with teeth."""
    s=2.1
    H1=.62
    box(ash,0,0,s+.12,2*s+.24,.5,2*s+.24)
    box(rim,0,.5,s+.18,2*s+.36,.12,2*s+.36)
    # Four corner piers, three arches on every side.
    t=.42
    spring,top=2.3,3.25
    for x in (-1,1):
        for z in (-1,1):
            box(ash,x*(s-t/2),H1,z*(s-t/2)+t/2,t,top-H1,t)
            box(rim,x*(s-t/2),H1,z*(s-t/2)+t/2+.04,t+.08,.16,t+.08)
            box(rim,x*(s-t/2),spring-.12,z*(s-t/2)+t/2+.03,t+.06,.12,t+.06)
    a=s-t
    holes=[(-1.12,.48,.62),(0,.48,.62),(1.12,.48,.62)]
    for turn in (0,90,180,270):
        with moved(turn):
            arches(ash,-a,a,spring,top,s-.05,s-.33,holes,12)
            for c,r,h in holes:
                ribbon(rim,c,r,h,.07,spring,spring,s-.05,s,12,.01)
            for c in (-.56,.56):
                shaft(c,s-.19,H1+.86,spring,.085,.34,12)
                box(rim,c,H1,s-.06,.24,.86,.26)
            for c,w in ((-1.18,1.0),(0,.88),(1.18,1.0)):
                box(ash,c,H1,s-.1,w,.1,.2)
                box(rim,c,H1+.72,s-.08,w,.1,.24)
                for j in range(5):
                    baluster(rim,c+(j-2)*w/5,s-.2,H1+.1,.62,.062)
    box(rim,0,top,s+.1,2*s+.2,.1,2*s+.2)
    # The solid head with a net of stars on each side.
    y=top+.1
    box(ash,0,y,s-.06,2*s-.12,1.25,2*s-.12)
    for turn in (0,90,180,270):
        with moved(turn):
            f=s-.06
            box(clay,0,y+.17,f+.012,2.9,.92,.012)
            for x in (-1.5,1.5): box(rim,x,y+.1,f+.05,.1,1.06,.05)
            for yy in (y+.1,y+1.06): box(rim,0,yy,f+.05,2.9,.1,.05)
            for i in range(9):
                for j in range(3):
                    x=(i-4)*.32
                    rosette(rim,x,y+.34+j*.29,f+.012,.155,.04,4,1.)
            for i in range(8):
                for j in range(2):
                    rosette(sand,(i-3.5)*.32,y+.485+j*.29,f+.012,.08,.03,4)
    # The edge leans out in steps, small teeth under it.
    y+=1.25
    for j,(o,h,k) in enumerate(((.02,.08,rim),(.1,.1,ash),(.2,.1,rim),(.28,.12,ash),(.34,.08,rim))):
        box(k,0,y,s-.06+o,2*(s-.06+o),h,2*(s-.06+o))
        y+=h
    for turn in (0,90,180,270):
        with moved(turn):
            for j in range(22):
                box(rim,(j-10.5)*.185,y-.4,s+.11,.09,.1,.05)
            e=s+.26
            crest(-e+.12,e-.12,y,e,11)
    # Corner spikes and the low roof behind the teeth.
    for x in (-1,1):
        for z in (-1,1):
            e=s+.17
            box(rim,x*e,y,z*e+.1,.2,.5,.2)
            turned(rim,x*e,z*e,[(y+.5,.12),(y+.54,.12),(y+.6,.07),(y+.98,.015)],8)
    e=s+.06
    apex=y+.55
    ring=[(-e,e),(e,e),(e,-e),(-e,-e)]
    for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]):
        face(tin,[(a,y,b),(c,y,d),(0,apex,0)])
        face(tin,[(c,y,d),(a,y,b),(0,y,0)])

def turret_eight():
    """After the bays of the Scientists' House: eight sides, columns at the corners, a wide eave, a low dome."""
    R=2.0                       # from the middle to a side
    e=R*tan(pi/8)
    def octo(k,r0,y0,r1,y1,caps='bt'):
        p=lambda j,r,y:(r/cos(pi/8)*sin(pi/8+j*pi/4),y,r/cos(pi/8)*cos(pi/8+j*pi/4))
        for j in range(8):
            face(k,[p(j-1,r0,y0),p(j,r0,y0),p(j,r1,y1),p(j-1,r1,y1)])
            if 't' in caps: face(k,[p(j-1,r1,y1),p(j,r1,y1),(0,y1,0)])
            if 'b' in caps: face(k,[p(j,r0,y0),p(j-1,r0,y0),(0,y0,0)])
    def stack(k,levels):
        for i,(a,b) in enumerate(zip(levels,levels[1:])):
            octo(k,a[1],a[0],b[1],b[0],('b' if i==0 else '')+('t' if i==len(levels)-2 else ''))
    stack(ash,[(0,2.12),(.42,2.12),(.42001,2.2),(.54,2.2),(.6,2.08)])
    floor=.6
    spring,top=2.55,3.5
    for j in range(8):
        with moved(45*j):
            # One side: railing with a carved plate, two arches on three columns.
            w=2*e
            box(ash,0,floor,R-.06,w-.3,.8,.16)
            carving(0,floor+.4,R-.06,w-.44,.58,clay,rim)
            box(rim,0,floor+.8,R,w-.22,.09,.28)
            m=.3
            arches(ash,-e+.12,e-.12,spring,top,R-.04,R-.3,[(-m,.24,.4),(m,.24,.4)],10)
            for c in (-m,m):
                ribbon(rim,c,.24,.4,.05,spring,spring,R-.04,R,10,.01)
            shaft(0,R-.17,floor+.89,spring,.055,.3,10)
            carving(0,top-.24,R-.04,w-.6,.3,clay,sand)
        with moved(45*j+22.5):
            q=R/cos(pi/8)
            box(ash,0,floor,q-.02,.3,top-floor,.3)
            turned(rim,0,q-.02,[(floor,.14),(floor+.16,.14),(floor+.2,.1),(spring-.4,.09),(spring-.36,.12),(spring-.3,.1),(spring-.05,.17),(spring,.17)],10)
            box(rim,0,spring,q+.1,.3,.12,.34)
    y=top
    stack(rim,[(y,2.06),(y+.1,2.06),(y+.18,2.16),(y+.26,2.16)])
    y+=.26
    # The eave: thin, wide, a dark board under it.
    stack(shade,[(y,2.1),(y+.12,2.52),(y+.13,2.52)])
    stack(rim,[(y+.13,2.5),(y+.15,2.62),(y+.3,2.66),(y+.36,2.6)])
    for j in range(8):
        with moved(45*j):
            for i in (-1,0,1):
                prism(rim,[(y-.12,2.05),(y-.12,2.2),(y+.02,2.24),(y+.13,2.44),(y+.13,2.05)],i*.5-.05,i*.5+.05)
    y+=.36
    stack(tin,[(y,2.68),(y+.035,2.68),(y+.3,1.9)])
    y+=.3
    stack(rim,[(y,1.72),(y+.3,1.72),(y+.34,1.8),(y+.42,1.8)])
    y+=.42
    dome=[(y+1.05*sin(a*pi/14),1.7*cos(a*pi/14)) for a in range(7)]
    stack(tin,dome)
    for j in range(8):
        with moved(45*j+22.5):
            for (a,b),(c,d) in zip(dome[:-1],dome[1:]):
                q=1/cos(pi/8)
                bar(tin,(0,a,b*q),(0,c,d*q),.05)
    y=dome[-1][0]
    turned(rim,0,0,[(y-.02,.42),(y+.08,.42),(y+.12,.26),(y+.2,.3),(y+.26,.12),(y+.34,.1),(y+.42,.15),(y+.5,.06),(y+.95,.012)],10)
    return R

def add_all(add,wall,glazing):
    """Every new piece with its place in the table. add(name, role, weight, how high, fn, *args)."""
    t=(wall,glazing)
    add('EyvanFoot','eyvan foot',3,3.7,foot_arch,t,0)
    add('EyvanFootB','eyvan foot',2,3.7,foot_base,t,2)
    add('Eyvan','eyvan',3,3.7,eyvan,t,'A',0)
    add('EyvanB','eyvan',2,3.7,eyvan,t,'B',1)
    add('EyvanTop','eyvan top',3,3.7,eyvan_top,t,'A',2)
    add('EyvanTopB','eyvan top',2,3.7,eyvan_top,t,'B',3)
    add('CrownB','top',2,2.4,crown,'B')
    add('CrownC','top',2,1.95,crown,'C')
    add('CrownCornerB','top corner',1,2.4,crown_corner,'B')
    add('CrownCornerC','top corner',1,1.95,crown_corner,'C')
    add('Gate','gate',1,8.3,gate,t)
    add('ArcadeA','arcade',2,4.6,arcade,'A',0)
    add('ArcadeB','arcade',2,4.6,arcade,'B',2)
    add('TurretA','turret',1,None,turret_square)
    add('TurretB','turret',1,None,turret_eight)
