"""Modular quay, boulevard furniture and vessels. Water is supplied by the map."""
from mesh import *
from math import acos

def rail(m):
    # One whole post in the centre. Cut tubes meet at the seam without double posts.
    for z,w,d,h,k in [(-.30,.36,.36,.34,concrete),(.04,.40,.39,.12,stone),(.16,.345,.34,.87,shell),
                        (1.03,.39,.38,.046,stone),(1.076,.42,.41,.087,shell)]:
        m.box(k,0,0,z,w,d,h)
    m.loft(shell,[rect(0,0,1.163,.42,.41),rect(0,0,1.193,.33,.32)])
    for s in sides:
        x=s*.593
        for j in range(3):m.box([stone,concrete,shell][j],x,0,j*.097,.814,.305,.095)
        m.box(shell,x,0,.291,.814,.352,.065)
        for z,r in [(.51,.019),(.708,.019),(.919,.039)]:
            m.rod(zinc if z<.9 else iron,(s*.172,0,z),(s,0,z),r,12,cap=False)
            m.rod(zinc,(s*.173,0,z),(s*.21,0,z),r+.021,12)
            m.rod(steel,(s*.202,0,z),(s*.218,0,z),r+.009,12)

def wall(m):
    # Exposed face is y=0. Interrupted joints and progressively wetter courses.
    m.face(ash,(-2,.025,-3.5),(2,.025,-3.5),(2,.025,-.19),(-2,.025,-.19))
    for j in range(8):
        z=-3.5+j*.413
        cuts=[-2,-1,0,1,2] if j%2 else [-2,-1.5,-.5,.5,1.5,2]
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            a+=.004 if a>-2 else 0
            b-=.004 if b<2 else 0
            k=[concrete,stone,'0b4a793'][(j+i*2)%3] if j>=6 else ['0657056','0676959','0767866'][i%3]
            m.face(k,(a,0,z),(b,0,z),(b,0,z+.404),(a,0,z+.404))
            for x,s in [(a,1),(b,-1)]:
                if abs(x)<2:
                    f=[(x,0,z),(x,0,z+.404),(x,.025,z+.404),(x,.025,z)]
                    m.face(ash,*f[::s])
            m.face(concrete,(a,0,z+.404),(b,0,z+.404),(b,.025,z+.404),(a,.025,z+.404))
    for i in range(4):
        x=i-1.5
        m.loft(shell,[rect(x,.21,-.196,.998,.5),rect(x,.21,-.025,.998,.5),rect(x,.21,0,.984,.47)])
    # Broken tide line, lichen islands and trailing growth.
    rng=np.random.default_rng(56)
    for j in range(2):
        def edge(i):
            x=i/24-2
            z=-1.4+.024*sin(3*pi*x)+.031*sin(8*pi*x)
            y=-.002-j*.002
            return (x,y,z-rng.uniform(.10,.43)+j*.05),(x,y,z+rng.uniform(.018,.124)-j*.07)
        a,b=edge(0)
        for i in range(1,97):
            c,d=edge(i)
            m.face(['0667346','045593b','04b5638'][j+(i%5==0)],a,c,d,b)
            a,b=c,d

def steps(m):
    for i in range(12):
        y,z=-.36*i,-.15*i
        for j in range(4):
            x=(j-1.5)*1.5
            m.box([stone,concrete,shell][(i+2*j)%3] if i<9 else '06c7659',x,y-.18,z-.15,1.498,.36,.15)
        m.box(ash,0,y-.358,z-.037,6,.017,.024)
    for x in (-2.74,2.74):
        for i in (0,5,10):
            y=-.18-i*.36
            m.drum(zinc,x,y,-i*.15,.035,.923,12)
            m.drum(steel,x,y,-i*.15,.079,.038,16)
        m.line(zinc,[(x,-.18,.915),(x,-3.78,-.585),(x,-4,-.61),(x,-4.08,-.69),(x,-4.08,-1.65)],.044,12)

def bench(m):
    for x in (-.84,0,.84):
        m.profile(concrete,x,0,[(0,.191),(.045,.2),(.085,.184),(.26,.132),(.34,.166),(.365,.19)])
    # Cast terrazzo extrusion with curved return and softened seat edge.
    path=[(-.31,.38),(-.28,.353),(.241,.353),(.295,.396),(.38,.738),(.37,.776),(.284,.791),
          (.265,.776),(.19,.511),(.135,.463),(-.269,.471),(-.31,.45)]
    m.loft('0e1dcd1',[[(x,y,z) for y,z in path] for x in (-1.1,1.1)])
    for x in (-.552,0,.552):
        m.line(concrete,[(x,y,z) for y,z in path[6:11]],.003,5)

def pergola(m):
    for x in (-2.72,2.72):
        for y in (-1.27,1.27):
            m.box(iron,x,y,-.30,.172,.172,3.4)
            m.box(ash,x,y,0,.31,.31,.16)
            m.box(zinc,x,y,.16,.226,.226,.065)
            for a,b in [(-x/abs(x),0),(0,-y/abs(y))]:
                m.beam(iron,(x,y,2.39),(x+.56*a,y+.56*b,3.03),.088,.112)
        m.box(iron,x,0,3.065,.17,3.53,.15)
    for y in (-1.27,1.27):
        m.box(wood,0,y,2.966,6,.21,.22)
        m.box(oak,0,y,3.185,6,.23,.034)
    for i in range(33):
        m.box(wood if i%3 else oak,(i-16)*.181,0,3.211,.084,3.81,.15)

def bike(m):
    for y in (-.29,.29):m.box(iron,0,y,0,2.5,.088,.056)
    for j in range(5):
        x=(j-2)*.55
        for s in sides:
            xx=x+s*.052
            curve=[(xx,-.29,.055),(xx,-.275,.45)]
            curve+=[(xx,-.275*cos(pi*i/12),.45+.275*sin(pi*i/12)) for i in range(1,13)]
            m.line(zinc,curve+[(xx,.29,.055)],.019,8)
        m.box(iron,x,0,.714,.134,.047,.023)

def planter(m):
    m.profile(concrete,0,0,[(0,.64),(.075,.705),(.09,.704),(.15,.66),(.68,.88),(.7,.879),(.72,.835)],48)
    for z,r in [(.11,.683),(.64,.869),(.705,.886)]:m.drum(stone,0,0,z,r,.028,48)
    for i in range(36):
        a=tau*i/36
        m.rod(shell,(.684*cos(a),.684*sin(a),.201),(.843*cos(a),.843*sin(a),.59),.018,7,.029)
    a=circle(0,0,.716,.905,48)
    b=circle(0,0,.816,.905,48)
    c=circle(0,0,.824,.759,48)
    m.link(shell,a,b)
    m.link(shell,b,c)
    m.link(stone,c,circle(0,0,.724,.751,48))
    m.drum(soil,0,0,.718,.763,.019,48)

def cafe(m):
    m.profile(iron,0,0,[(0,.273),(.042,.256),(.122,.068),(.673,.045),(.721,.161)])
    m.drum(brass,0,0,.718,.50,.027,40)
    m.drum(cream,0,0,.745,.494,.027,40)
    def chair():
        for s in sides:
            m.line(iron,[(s*.221,-.224,.015),(s*.188,-.155,.437),(s*.19,.165,.437),(s*.218,.228,.015)],.018)
            m.line(iron,[(s*.19,.165,.42),(s*.19,.203,.69),(s*.19,.235,.846)],.016)
            for y in (-.224,.228):m.drum(iron,s*.22,y,0,.025,.038,8)
        for i in range(5):m.box(oak,0,(i-2)*.079,.442,.432,.074,.027)
        for i in range(3):m.box(wood if i==1 else oak,0,.21+.013*i,.652+i*.071,.436,.033,.064)
    for i in range(4):
        a=i*pi/2
        m.turned(-.83*sin(a),.83*cos(a),a,chair)

def parasol(m):
    m.profile(iron,0,0,[(0,.295),(.053,.296),(.091,.141),(.161,.075)])
    m.drum(wood,0,0,.157,.036,2.55)
    m.drum(brass,0,0,2.65,.062,.11)
    for j in range(12):
        a,b=j*tau/12,(j+1)*tau/12
        def p(t,r,h):return (r*cos(t),r*sin(t),h)
        m.rod(wood,p(a,.036,2.62),p(a,1.56,2.13),.016)
        m.rod(zinc,p(a,.036,1.95),p(a,.81,2.37),.012)
        k=cream if j%2 else '0be6546'
        for r,d,z,h in [(.026,.43,2.7,2.48),(.43,1.59,2.48,2.125),(1.59,1.59,2.125,1.996)]:
            q=[p(a,r,z),p(a,d,h),p(b,d,h),p(b,r,z)]
            m.face(k,*q)
            m.face(k,*q[::-1])
        m.rod(cream,p(a,1.59,1.996),p(b,1.59,1.996),.012)

def flag(m):
    m.profile(zinc,0,0,[(-.30,.154),(.12,.154),(.14,.102),(11.825,.044)])
    m.profile(brass,0,0,[(11.815,.05),(11.86,.081),(11.942,.075),(12,.018)],16)
    m.drum(steel,0,0,0,.235,.084)
    # Sample the crescent and eight-pointed star on the same wind surface as the cloth.
    def p(u,v):
        return (.055+3.48*u,.21*u*sin(10*u+v)+.098*sin(12*u-1.4*v)*u,
                11.77-1.75*v-.24*u+.095*u*sin(8*u+v))
    def cloth(k,q):
        m.face(k,*q)
        m.face(k,*q[::-1])
    for j,k in enumerate(['000a4ca','0ec2039','000985f']):
        for i in range(24):
            u=i/24
            cloth(k,[p(u,j/3),p(u,(j+1)/3),p(u+1/24,(j+1)/3),p(u+1/24,j/3)])
    def symbol(x,y,s):
        a,b,c=p(.5+x*.5,.5+y)
        return a,b+s*.009,c
    for s in sides:
        cut=(.15**2-.125**2+.048**2)/.096
        for i in range(32):
            def crescent(i):
                t=(i/32-.5)*2
                return symbol(-.055+.15*cos(pi+t*acos(-cut/.15)),.15*sin(pi+t*acos(-cut/.15)),s),symbol(-.007+.125*cos(pi+t*acos((.048-cut)/.125)),.125*sin(pi+t*acos((.048-cut)/.125)),s)
            a,b=crescent(i)
            c,d=crescent(i+1)
            patch=[a,c,d] if i==0 else [a,c,b] if i==31 else [a,c,d,b]
            m.face(cream,*patch[::s])
        def star(i):
            r=.083 if i%2==0 else .039
            return symbol(.148+r*cos(tau*i/16),r*sin(tau*i/16),s)
        for i in range(16):m.face(cream,*[symbol(.148,0,s),star(i),star(i+1)][::s])

def vessel(m,big):
    length,width=(40,9.4) if big else (7.4,2.56)
    def rim(z,scale):
        # Broad square transom to flared bow. Local -Y is forward.
        p=[(0,-.5),(.23,-.461),(.396,-.385),(.489,-.24),(.5,-.12),(.5,.375),(.465,.48),(.39,.5)]
        return [(x*width*scale,y*length*scale,z) for x,y in p+[(-x,y) for x,y in p[:0:-1]]]
    levels=[(-1.42,.90),(-.29,.98),(.28,.99),(1.94,1),(2.15,1)] if big else [(-.47,.67),(-.055,.89),(.24,.96),(.74,1),(.81,1)]
    for i,k in enumerate([rust,red,navy,iron] if big else [navy,green,white,navy]):
        m.link(k,rim(*levels[i]),rim(*levels[i+1]))
    m.face(iron,*rim(*levels[0])[::-1])
    m.face(ash if big else cream,*rim(*levels[-1]))
    if big:
        for i in range(4):
            y=-10.7+i*5.08
            m.box(iron,0,y,2.15,7.23,4.9,.37)
            m.box(rust,0,y,2.52,7.39,4.94,.12)
            for j in range(7):m.box('1ad6848',0,y+(j-3)*.661,2.64,7.28,.084,.091)
        for s in sides:
            for j in range(17):
                y=-12+1.86*j
                m.rod(iron,(s*4.31,y,2.15),(s*4.31,y,3.04),.041)
                for z in (2.56,3.04):
                    if j:m.rod(zinc,(s*4.31,y-1.86,z),(s*4.31,y,z),.028)
                for i in range(5):
                    yy=y+.36*i
                    x=s*4.7
                    if -4.5<yy<14.6:
                        w=.033+.016*(i%3)
                        z=.56+.54*sin(yy*7)
                        if z<.3:z=.3
                        m.face(rust,*[(x+s*.003,yy-w,1.941),(x-s*(1.94-z)*.028+.003*s,yy,z),
                                      (x+s*.003,yy+w,1.941)][::s])
            for y in (-4,1,6,11,14):
                m.line(iron,[(s*4.73,y+.565*cos(tau*i/20),1.24+.565*sin(tau*i/20)) for i in range(21)],.171)
                for d in sides:m.rod(rust,(s*4.64,y+d*.33,1.62),(s*4.3,y+.75*d,2.36),.044)
        m.box(shell,0,12.87,2.15,6.83,6.2,2.62)
        m.box(white,0,12.87,4.77,7.5,6.7,.20)
        m.box(glass,0,12.19,4.97,6.43,4.32,1.62)
        for i in range(9):
            for y in (10.01,14.37):m.box(white,(i-4)*.80,y,4.96,.087,.124,1.66)
        m.box(white,0,12.19,6.59,7.2,4.87,.23)
        m.drum(iron,1.97,16,2.15,.635,5.52)
        m.drum(red,1.97,16,6.63,.646,.56)
        m.drum(zinc,0,12,6.82,.108,4.73,12)
        for z,w in [(8.4,3.72),(10,2.51)]:m.box(white,0,12,z,w,.14,.108)
        for x in (-1,1):m.rod(iron,(x*3,12,6.82),(0,12,10),.027)
        for x in (-2,0,2):m.box(dark,x,9.743,3.42,1.04,.09,.793)
    else:
        m.loft(white,[rect(0,.06,.81,1.936,3.58),rect(0,.15,1.164,1.81,3.17)])
        m.loft(glass,[rect(0,.17,1.164,1.81,3.14),rect(0,.42,1.868,1.546,2.48)])
        m.box(white,0,.42,1.868,1.767,2.685,.105)
        for s in sides:
            for j in range(4):m.rod(white,(s*.91,-1.403+j*1.05,1.16),(s*.777,-.826+j*.832,1.87),.035)
            curve=rim(1.14,.938)
            for j in (1,2,3,4):
                x,y,z=curve[j]
                m.rod(zinc,(s*x,y,.81),(s*x,y,z),.017)
            m.line(steel,[(s*x,y,z) for x,y,z in curve[:5]],.023)
            m.box(navy,s*.47,3.42,.81,.514,.52,.47)
        m.drum(steel,0,.6,1.973,.03,.775,10)
        m.drum(bulb,0,.6,2.686,.053,.118,10)

pieces={'SeaRail':rail,'SeaWall':wall,'SeaSteps':steps,'BenchLong':bench,'Pergola':pergola,
        'BikeRack':bike,'PalmPlanter':planter,'Cafe':cafe,'CafeParasol':parasol,'FlagPole':flag,
        'Boat':lambda m:vessel(m,False),'Barge':lambda m:vessel(m,True)}
