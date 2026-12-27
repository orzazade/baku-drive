"""Road control, sign posts and ironwork."""
from math import sin,cos,pi,tau
from geometry import Piece,circle,steel,iron,trim,black

def sign(art):
    m=Piece('Sign'+art)
    shape=None
    w=h=.7
    if art=='Directions':w,h=2.5,3
    elif art in ('Parking','OneWay','Crossing'):w=h=.6
    elif art=='BusStop':w,h=.6,.9
    elif art in ('Yield','WarnCrossing'):
        h=.7*3**.5/2
        shape=[(-.35,-h/2),(.35,-h/2),(0,h/2)]
        if art=='Yield':shape=[(-x,-z) for x,z in shape]
    elif art=='Priority':shape=[(.35,0),(0,.35),(-.35,0),(0,-.35)]
    elif art=='Stop':shape=[(.35*x/cos(pi/8),.35*z/cos(pi/8)) for x,z in circle(8,pi/8)]
    else:shape=[(.35*x,.35*z) for x,z in circle(48)]
    big=art=='Directions'
    center=4.5 if big else 3.25 if art=='BusStop' else 2.4
    m.plate('96989b',0,-.059,center,w,h,.021,'Paint',.035,art,shape)
    for x in (-.84,.84) if big else (0,):
        top=center+h*.31
        m.post('9ca1a3',x,0,[(-.3,.03),(.04,.03),(.14,.03),(top,.03),(top+.006,.025)],24)
        m.post('676866',x,0,[(0,.049),(.043,.048),(.06,.036)],20)
        for z in [center-h*.22,center+h*.22]:
            m.post(trim,x,0,[(z-.021,.035),(z+.021,.035)],16)
            m.box(steel,x,-.04,z-.021,.18,.021,.042)
            for s in (-1,1):m.tube(iron,(x+s*.062,-.033,z),(x+s*.062,-.022,z),.009,6)
    if art=='BusStop':
        m.post(black,0,0,[(0,.102),(.07,.102),(.113,.078),(.59,.052),(.61,.067),(.65,.064),(.676,.035)],16)
    if big:
        for z in [3.84,4.5,5.16]:m.box(steel,0,-.043,z-.031,2.32,.011,.062)
    return m

def hood(m,x,y,z,r):
    # Solid rolled half-shell with the lower corners cut back.
    rings=[]
    for i in range(13):
        a=i*pi/12
        rings.append([(x+u*cos(a),y-v,z+u*sin(a)) for u,v in
                      [(r,0),(r+.006,0),(r+.006,r*(.4+sin(a))),(r,r*(.4+sin(a)))]])
    m.shell(black,rings[::-1],'Paint')

def pedestrian(m,x,y,z,walk,c,mat):
    m.tube(c,(x,y,z+.054),(x,y-.005,z+.054),.018,12,mat=mat)
    def bar(a,b,r=.009):
        m.tube(c,(x+a[0],y,a[1]+z),(x+b[0],y,b[1]+z),r,6,mat=mat)
    bar((0,.029),(0,-.018),.018)
    for s in (-1,1):
        bar((s*.01,.026),(s*.036, .016*s-.003 if walk else -.015),.007)
        bar((s*.007,-.013),(s*(.046 if walk else .014),-.068),.011)

def head(m,x,y,z,state,walk=False,over=False):
    r=.15 if over else .1
    pitch=.245 if walk else r*2.62
    n=2 if walk else 3
    if over:
        m.plate('121214',x,y,z,1.2,.42,.174,'Paint',.037)
        m.plate('404548',x,y-.091,z,1.186,.406,.012,'Steel',.028)
        m.plate(black,x,y-.101,z,1.172,.392,.014,'Paint',.024)
    else:
        w,h=(.28,.55) if walk else (.238,1)
        m.plate('121214',x,y-.083,z,w,h,.06,'Paint',.026)
    for i in range(n):
        step=pitch*(i-(n-1)/2)
        a,b=x+(step if over else 0),z-(0 if over else step)
        # A light without a state changes in the game: each lamp has a material of its own, and is dark until that one shines.
        lit=not state or (state=='Red' and i==0) or (state=='Green' and i==n-1)
        mat='Glow'+(state or ['Red','Amber','Green'][i]) if lit else 'Lens'
        tint='ffffff' if state and lit else ('606060' if not state else ['352126','362e1c','17332e'][round(2*i/(n-1))])
        if walk:
            m.plate(iron,a,y-.122,b,.222,.222,.022,r=.013)
            m.plate('171a1b',a,y-.135,b,.2,.2,.009,'Lens',.009)
            pedestrian(m,a,y-.146,b,i==1,tint,mat)
        else:
            m.tube('101517',(a,y-.107,b),(a,y-.139,b),r+.016,20,mat='Paint')
            m.tube(tint,(a,y-.138,b),(a,y-.144,b),r,24,mat=mat)
            hood(m,a,y-.131,b,r+.007)
        if lit:m.lamps.append([a,y-.16,b])

def light(kind,state):
    m=Piece('Light'+kind+state)
    over=kind=='Arm'
    walk=kind=='Walk'
    h=6 if over else 2.82 if walk else 4.4
    w=.25 if over else .20
    c='121214'
    m.box(c,0,0,-.3,w,w,h+.275,'Paint',.021)
    m.box('292a2b',0,0,h-.03,w+.012,w+.012,.03,'Steel',.043)
    m.box('46332b',0,0,0,.4,.4,.047,r=.027)
    m.post('352e2a',0,0,[(.042,.184),(.071,.178),(.152,.14)],16)
    for x in [-.157,.157]:
        for y in [-.157,.157]:
            m.post('867468',x,y,[(.043,.02),(.071,.02),(.078,.016)],6)
    for z in [.173,1.25,h-.086]:m.box('282829',0,0,z,w+.006,w+.006,.022,r=.019)
    m.plate('414143',0,-w/2-.003,.723,.141,.361,.008,r=.009)
    m.plate('a39b82',-.013,-w/2-.003,1.456,.063,.044,.007)
    head(m,0,.08-w/2,2.5 if walk else 3.8,state,walk)
    if over:
        m.box(c,-2.51,0,5.83,5.02,.147,.14,'Paint',.023)
        m.tube(c,(0,0,4.95),(-1.61,0,5.9),.043,12)
        m.box(iron,-5,-.01,5.706,.098,.113,.211)
        head(m,-5,-.01,5.51,state,over=True)
    return m

def ironwork():
    # Cast iron worn by wheels is dull. As Steel a flat lid mirrored the low sun and was white.
    lid=Piece('ManholeLid',False)
    lid.post('353435',0,0,[(0,.458),(.002,.447)],32,'Stone')
    lid.post('5a554d',0,0,[(.001,.425),(.008,.425),(.01,.416),(.01,.403),(.006,.399)],64,'Stone')
    lid.post('27272a',0,0,[(.003,.398),(.005,.398)],48,'Stone')
    lid.post('45413c',0,0,[(.004,.39),(.007,.39),(.008,.38),(.008,.315),(.006,.31)],64,'Stone')
    lid.shell('797264',[[(x*r,y*r,z) for x,y in circle(64)] for z,r in
                         [(.005,.31),(.009,.31)]],print_name='Tread')
    for a,b in circle(18):
        lid.post('3b3732',a*.35,b*.35,[(.0075,.017),(.0085,.017)],10,'Stone')
        lid.post('6b6358',a*.35,b*.35,[(.008,.013),(.01,.011)],8,'Stone')
    drain=Piece('StreetDrain',False)
    drain.box('17191a',0,0,0,.4,.6,.003,r=.019,mat='Stone')
    for x in (-.184,0,.184):
        drain.box('454440',x,0,.002,.032,.588,.008,r=.006,mat='Stone')
    for i in range(10):
        drain.box('5a554d',0,-.281+i*.562/9,.0025,.389,.024,.0065,r=.006,mat='Stone')
    return [lid,drain]

def pieces():
    from geometry import regions
    return ([light('Post',''),light('Arm',''),light('Walk','Red'),light('Walk','Green')]
            +[sign(a) for a in list(regions)[:list(regions).index('Directions')+1]]+ironwork())
