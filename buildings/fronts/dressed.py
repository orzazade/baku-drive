"""Sawn stone, bowed parapets, arches and moulded column profiles."""
from math import sin,cos,pi
from mesh import box,face,panel,line,path,finish

ash=finish('stone','e7cda1')
rim=finish('stone','fce5bf')
ochre=finish('stone','bb9c72')
iron=finish('metal','57483b')

def moulding(w,y,h,d,k):
    box(k,0,y,d,w,h,d,'blr')

def post(x,z,levels,n=10,k=rim,half=False):
    def pt(i,p):
        y,r=p
        a=pi*i/n if half else 2*pi*i/n
        return (x+r*cos(a),y,z+r*sin(a))
    for a,b in zip(levels,levels[1:]):
        for j in range(n):
            face(k,[pt(j,a),pt(j,b),pt(j+1,b),pt(j+1,a)])

def bow(i,solid=True):
    # Chords along two closed arcs, with square cheeks returning to the wall.
    def sweep(k,y,h,r,thick):
        def p(t,top,back):
            a=(t/16-.5)*1.8
            return ((1.62+r-thick*back)*sin(a),y+top*h,
                    (1.62+r-thick*back)*cos(a)-.434)
        for j in range(16):
            a,b,c,d=p(j,0,0),p(j+1,0,0),p(j+1,1,0),p(j,1,0)
            u,v,w,q=p(j,0,1),p(j+1,0,1),p(j+1,1,1),p(j,1,1)
            face(k,[a,b,c,d])
            face(k,[v,u,q,w])
            face(k,[d,c,w,q])
            face(k,[u,v,b,a])
        for j in (0,16):
            a,b=p(j,0,0),p(j,0,1)
            x,y,z=a
            m,n,q=b
            f=[a,(x,y+h,z),(x,y+h,0),(x,y,0)]
            g=[b,(m,y+h,q),(m,y+h,0),(m,y,0)]
            face(k,f if j==0 else f[::-1])
            face(k,g[::-1] if j==0 else g)
            v=[f[1],g[1],g[2],f[2]]
            u=[f[0],g[0],g[3],f[3]]
            face(k,v if j==0 else v[::-1])
            face(k,u if j==16 else u[::-1])
    sweep(ochre,0,.087,.029,.236)
    sweep(rim,.087,.079,.071,.278)
    # Slab between the arc's inner edge and the building.
    def point(i,y,front):
        a=(i/16-.5)*1.8
        return (1.413*sin(a),y,(1.413*cos(a)-.434)*front)
    for j in range(16):
        for y in (0,.166):
            v=[point(j,y,1),point(j+1,y,1),point(j+1,y,0),point(j,y,0)]
            face(ash,v if y else v[::-1])
    if solid:
        sweep(ash,.166,.862,0,.138)
        if i!=1: sweep(ochre,.234,.045,.018,.06)
        if i==2:
            for j in range(-5,6):
                a=j*.151
                line(rim,(1.62*sin(a),.303,1.62*cos(a)-.434),(1.62*sin(a),.983,1.62*cos(a)-.434),.024,6)
    else:
        for j in range(-7,8):
            a=j*.119
            post(1.55*sin(a),1.55*cos(a)-.434,[(.166,.075),(.24,.075),(.28,.042),(.47,.07),(.76,.032),(.91,.07),(1.028,.07)],6)
        for s in (-1,1):
            for j in range(3):
                post(s*1.21,.092+j*.157,[(.166,.059),(.412,.052),(.83,.034),(1.028,.068)],6)
    sweep(ochre,1.028,.043,.022,.176)
    sweep(rim,1.071,.072,.05,.218)

def arch(w,t,rich=False):
    r=w/2
    spring=t-r
    n=18
    def pos(j,rad,z):
        a=pi*(1-j/n)
        return (rad*cos(a),spring+rad*sin(a),z)
    for j in range(n):
        a,b=pos(j,r,0),pos(j+1,r,0)
        # Fill the shoulders above the semicircle, with a matching curved soffit.
        v=[a,b,(b[0],t,0),(a[0],t,0)]
        if j==n//2: v=v[:3]
        if j==n//2-1: v=[v[0],v[1],v[3]]
        face(ash,v)
        face(ochre,[a,pos(j,r,-.246),pos(j+1,r,-.246),b])
        for d,e,z,k in [(r,r+.147,.103,ash),(r-.035,r,.146,rim),(r+.147,r+.204,.135,rim)]:
            a,b,c,f=pos(j,d,z),pos(j+1,d,z),pos(j+1,e,z),pos(j,e,z)
            face(k,[a,b,c,f])
            face(k,[a,pos(j,d,0),pos(j+1,d,0),b])
            face(k,[c,pos(j+1,e,0),pos(j,e,0),f])
        if j%3==0:
            line(iron,(0,spring,-.121),pos(j,r,-.121),.022)
    box(iron,0,spring,-.105,w,.045,.048)
    for s in (-1,1):
        box(rim,s*(r+.066),spring-.084,.177,.316,.095,.177,'b')
    box(rim,0,t-.076,.177,.194,.271,.177,'b')

def band(w):
    for y,h,d,k in [(0,.054,.244,ochre),(.054,.051,.265,rim),(.105,.122,.146,ash),(.227,.041,.198,rim)]:
        moulding(w,y,h,d,k)
    for j in range(29):
        box(rim,(j-14)*w/29,.119,.166,.042,.089,.02,'b')

def crown(w,h):
    for y,t,d,k in [(0,.08,.125,ash),(.08,.09,.189,rim),(.17,.22,.151,ochre),(.39,.087,.272,rim),
                    (.477,.139,.342,ash),(.616,.08,.465,rim),(.696,h-.746,.346,ash),(h-.05,.05,.412,iron)]:
        moulding(w,y,t,d,k)
    for j in range(16):
        x=(j-7.5)*w/16
        box(ash,x,.17,.248,.114,.22,.097,'b')
        box(rim,x,.33,.284,.154,.06,.039,'b')

def corner(h):
    post(0,0,[(0,.195),(.142,.195),(.166,.17),(.213,.17),(.244,.136),
              (h-.388,.136),(h-.351,.159),(h-.30,.159),(h-.234,.197),(h-.169,.197),
              (h-.123,.182),(h-.071,.22),(h,.22)],14,half=True)

def star(x,y,z,r):
    # Eight-point relief. Four small facets per point catch light from either side.
    def p(a,size,d):
        return (x+r*size*cos(a),y+r*size*sin(a),z+d)
    for j in range(8):
        a=j*pi/4
        pts=[p(a,.12,0),p(a-.394,.46,0),p(a,1,.006),p(a+.394,.46,0)]
        tip=p(a,.53,.034)
        for k in range(4):
            face(rim,[pts[k-1],pts[k],tip])

def surround(w,b,t):
    r=w/2
    for j in range(11):
        a=(j+.5)*pi/11
        star((r+.076)*cos(a),t-r+(r+.076)*sin(a),.105,.066)
    for s in (-1,1):
        x=s*(r+.256)
        y=t-r
        post(x,0,[(b,.149),(b+.13,.149),(b+.202,.093),(y-.25,.088),
                  (y-.191,.127),(y-.132,.127),(y-.063,.159),(y,.159)],10,half=True)
        box(ochre,x,y-.184,.137,.232,.116,.063)
        star(x,y-.128,.138,.061)
        for j in range(5):
            star(s*(r+.062),b+.17+j*(y-b-.32)/5,.084,.064)

def gallery(i):
    black=finish('metal','242425')
    for y,w,h,z,k in [(0,2.4,.091,.98,ochre),(.091,2.56,.093,1.106,ash),(.184,2.62,.052,1.146,rim)]:
        box(k,0,y,z,w,h,z,'b')
    for s in (-1,1):
        x=s*1.137
        for y in (.26,1.08,1.197):
            box(black,x,y,1.077,.041,.044,1.077,'b')
        for j in range(7):
            box(black,x,.236,.087+j*.16,.021,.968,.021)
        # Carved cheeks stay above the storey datum.
        box(ochre,x,.236,.51,.22,.107,.51,'b')
        for j in range(4):
            box(ash,x,.343+.088*j,.38-.073*j,.186,.088,.38-.073*j,'b')
        star(x,.29,.512,.052)
    for y in (.26,1.08,1.197):
        box(black,0,y,1.105,2.322,.046,.062)
    for j in range(13):
        x=(j-6)*.19
        if i==1:
            post(x,1.063,[(.236,.071),(.4,.071),(.444,.046),(.82,.058),(.99,.035),(1.081,.069)],6)
        else:
            box(black,x,.236,1.07,.021,.969,.021)
            if j==12: continue
            if i==0:
                path(black,[(x+.095+.09*cos(a*pi/6),.769+.228*sin(a*pi/6),1.089) for a in range(13)],.011,3)
            else:
                path(black,[(x,.67,1.091),(x+.095,.984,1.091),(x+.19,.67,1.091),(x+.095,.359,1.091),(x,.67,1.091)],.012,4)

def rustication(w,h,opening):
    for s in (-1,1):
        span=(w-opening)/2
        for j in range(11):
            y=h*j/11
            x=s*(w/2-span/2)
            box(ash,x,y,.051,span,h/11-.017,.051,'b')
            box(rim,x,y+.034,.082,span-.042,h/11-.084,.031,'b')

def heavy(w,h):
    crown(w,h)
    moulding(w,.637,.081,.642,rim)
    moulding(w,.718,.056,.704,ochre)
    for j in range(7):
        x=(j-3)*w/7
        for i in range(5):
            box(ash,x,.175+.09*i,.28+.065*i,.172,.09,.145)
        star(x,.402,.416,.076)
        star(x,.921,.353,.127)
