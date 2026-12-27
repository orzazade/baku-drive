"""Pavement fixtures, retail and rail entrances. All repeats run along X."""
from math import cos,sin,pi,tau
from geometry import Piece,rounded,circle,iron,black,trim,steel,brass

stone='be9e73'
granite='2d2d30'
dark='19191c'
glass='bbc9c7'
green='161c1c'

def stop():
    m=Piece('BusStop')
    frame='5f6466'
    for x in [-1.907,-.63,.63,1.907]:
        m.box(frame,x,.602,-.3,.078,.078,2.591,r=.008)
        m.box(iron,x,.602,0,.137,.136,.042,r=.013)
        m.box(glass,x,.603,.15,.026,.029,2.131)
    for z in [.148,1.041,2.224]:
        m.box(glass,0,.603,z,3.83,.03,.027)
    for x in (-1.907,1.907):
        m.box(frame,x,-.582,-.3,.071,.071,2.61,r=.008)
        for z in (.15,1.04,2.223):m.box(glass,x,.003,z,.028,1.18,.025)
    # Ventilated roof with a low gutter along the back.
    m.shell(frame,[[(x,y,2.32-.066*y+k) for x,y in rounded(4,1.4,.05)] for k in [-.046,.0338]])
    m.box(trim,0,-.678,2.335,3.97,.044,.033)
    m.box('424a4d',0,.676,2.226,3.976,.045,.094)
    for x in [-1.84,1.84]:
        m.tube(frame,(x,.61,1.96),(x,-.072,2.296),.022)
    for x in (-.76,.76):
        m.box(frame,x,.33,0,.068,.291,.432)
        m.box(iron,x,.33,0,.147,.37,.029)
    for i in range(5):m.box('755040',0,.156+i*.087,.425,2.31,.076,.042,r=.009)
    for z in (.661,.788):m.box('704c38',0,.54,z,2.31,.044,.109,r=.008)
    # The end poster faces along the pavement.
    before=len(m.verts)
    m.plate(frame,0,0,1.204,1.23,1.869,.091,r=.03)
    m.plate(iron,0,-.053,1.204,1.19,1.799,.026,art='Fruit')
    m.box('ffffff',0,-.069,2.083,1.144,.013,.022,'GlowLamp')
    for v in m.verts[before:]:v.x,v.y=1.914-v.y,v.x
    m.lamps.append([1.985,0,2.097])
    return m

def advert(big):
    m=Piece('Billboard' if big else 'LightBox')
    w,h,base=(6,3,4.2) if big else (3.7,2.3,2.5)
    r=.318 if big else .197
    top=base+h
    m.post('82868a',0,0,[(-.3,r),(.15,r),(base-.05,r),(base+.031,r*.95)],24)
    m.post('646569',0,0,[(0,r*1.39),(.073,r*1.39),(.094,r*1.19),(.24,r*1.084)],20)
    for a,b in circle(8):m.post(steel,r*1.263*a,r*1.263*b,[(.072,.022),(.115,.02)],6)
    m.box(iron,0,0,base-.155,w*.633,.348,.158)
    d=.5 if big else .299
    m.plate(iron if big else steel,0,0,base+h/2,w,h,d-.054,r=.07)
    m.plate('43515a',0,-d/2+.013,base+h/2,w-.098,h-.098,.034,r=.035,art='Ads')
    for i in range(6):
        m.box('828589',w*((i+.5)/6-.5),d/2-.015,base+.05,w/6-.022,.027,h-.1)
    for z in [base+.103,top-.143]:m.box('555857',0,d/2-.003,z,w-.133,.017,.048)
    # The other side carries a picture too, the right way round for who comes from there.
    outline=rounded(w-.098,h-.098,.035)
    m.shell('43515a',[[(-a,y,base+h/2+b) for a,b in outline] for y in [d/2-.004,d/2+.03]],print_name='AdsBack')
    if not big:
        for s in [-1,1]:
            m.box('ffffff',s*(w/2-.033),-d/2,base+.058,.017,.012,h-.116,'GlowLamp')
            m.lamps.append([s*(w/2-.033),-d/2-.01,base+h/2])
    else:
        for x in [-2.2,0,2.2]:
            m.tube(steel,(x,0,top-.03),(x,-.56,top+.14),.025)
            m.box(black,x,-.593,top+.089,.33,.21,.104,r=.029)
            m.box('ffffff',x,-.593,top+.078,.28,.172,.018,'GlowLamp')
            m.lamps.append([x,-.593,top+.078])
    return m

def kiosk():
    m=Piece('Kiosk')
    m.box(green,0,0,0,2.138,2.222,2.582,r=.044)
    for x in [-1.04,1.04]:
        for y in [-1.099,1.099]:
            m.box('1c302a',x,y,0,.12,.147,2.55,r=.018)
            for z in [.163,.879,2.208,2.409]:
                m.box('756746',x,y,z,.128,.157,.026,r=.016)
    for z in [.036,.242,.842,2.379,2.527]:
        m.box('273532',0,0,z,2.195,2.319,.066,r=.024)
    for i in range(5):
        x=.377*(i-2)
        m.plate('36453f',x,-1.119,.575,.35,.457,.024,r=.018)
        m.plate('1e2b28',x,-1.134,.575,.293,.402,.012,r=.011)
    m.plate('283436',0,-1.123,1.59,1.923,1.363,.049,'Lens')
    for s in (-1,1):
        m.plate(green,s*.668,-1.166,1.579,.555,1.253,.055,art='Papers')
        for z in [1.156,1.369,1.582,1.795,2.008]:
            m.box('746249',s*.668,-1.21,z,.57,.059,.015)
        m.box('2e3d38',s*.355,-1.181,.921,.047,.07,1.338)
        before=len(m.verts)
        m.plate(green,0,0,1.623,1.791,1.233,.03,r=.025,art='Town')
        for v in m.verts[before:]:v.x,v.y=s*(1.08-v.y),s*v.x
    m.plate('456264',0,-1.165,1.705,.656,.986,.036,'Lens',art='Shop')
    m.box('937e5a',0,-1.281,.907,1.953,.403,.062,r=.027)
    m.box('faf4d2',0,-1.219,2.202,1.785,.032,.04,'GlowLamp')
    m.lamps.append([0,-1.252,2.198])
    m.shell('143c32',[[(x,y,2.249+(y+1.46)*.446+v) for x,y in
                          [(-1.057,-1.51),(1.057,-1.51),(1.057,-1.089),(-1.057,-1.089)]] for v in [0,.048]])
    m.plate('143c32',0,-1.504,2.185,1.91,.125,.036,art='Awning')
    m.box('c1a061',0,-1.524,2.127,1.902,.008,.015)
    m.box('273c39',0,0,2.586,2.299,2.477,.092,r=.066)
    m.shell('23302e',[[(a,b,z) for a,b in rounded(w,d,r)] for w,d,r,z in
                         [(2.238,2.401,.06,2.667),(1.868,2.011,.195,2.823),
                          (1.212,1.352,.267,3.063),(.416,.473,.194,3.207)]])
    for a,b in [(-1,-1),(-1,1),(1,-1),(1,1)]:
        m.tube('545a4e',(a*1.071,b*1.182,2.681),(a*.118,b*.142,3.215),.018,6)
    m.post(brass,0,0,[(3.191,.221),(3.229,.194),(3.258,.064),(3.304,.086),(3.358,.044),(3.4,.009)],12)
    return m

def bollard():
    m=Piece('Bollard')
    m.post(dark,0,0,[(-.3,.062),(.001,.062),(.004,.101),(.042,.101),(.065,.082),(.128,.074),
           (.156,.079),(.188,.076),(.213,.059),(.587,.053),(.623,.064),(.651,.07),
           (.669,.061),(.693,.047),(.717,.054),(.741,.074),(.788,.079),(.822,.062),(.844,.032),(.85,.011)],16)
    for z,r in [(.151,.082),(.639,.072),(.685,.055)]:
        m.post('3a3d3c',0,0,[(z,r),(z+.014,r)],16)
    return m

def fence():
    m=Piece('FenceIron')
    c='16191c'
    for x in (-.965,.965):
        m.box(c,x,0,-.3,.068,.068,1.374,r=.009)
        m.box('27292a',x,0,1.065,.07,.07,.035,r=.007)
        m.box('303033',x,0,0,.07,.1,.083)
    for z in [.124,.886,1.002]:m.box(c,0,0,z,1.914,.044,.039)
    for x in [-.477,.477]:
        path=[(x+.156*a,0,.524+.156*b) for a,b in circle(25)]
        m.bend(c,path+[path[0]],.018,7,axis=(0,1,0))
        for a,b in circle(12):
            length=min(.457/max(abs(a),.001),.37/max(abs(b),.001))
            m.tube(c,(x+.143*a,0,.524+.143*b),(x+length*a,0,.524+length*b),.013,6)
    m.box(c,0,0,.137,.041,.049,.889)
    return m

def rail():
    m=Piece('RailTube')
    for x in (-.75,0,.75):
        m.post('d2d2ce',x,0,[(0,.053),(.025,.053),(.032,.024),(.354,.021)],16)
        for z in [.16,.353]:m.post('989994',x,0,[(z-.026,.024),(z+.02,.024)],12)
    for z in [.16,.353]:m.tube('e1e1e1',(-.9999,0,z),(.9999,0,z),.024,20)
    return m

def planter():
    m=Piece('PlanterStone')
    m.box('675842',0,0,0,1.996,.548,.093,'Stone',.008)
    m.box('887458',0,0,.088,1.996,.49,.444,'Stone')
    for s in (-1,1):
        for i,c in enumerate(['bda078','b79772','be9e73','b89772']):
            x=i*.5-.75
            m.box(c,x,s*.266,.083,.495,.062,.427,'Stone',.007)
            m.box('c2a47b',x,s*.248,.513,.499,.139,.087,'Stone',.011)
            for dx in [-.17,.073]:
                m.box('a48965',x+dx,s*.297,.397,.013,.003,.108,'Stone')
    m.box('524335',0,0,.525,1.994,.383,.023,'Stone')
    return m

def bin_orange():
    m=Piece('BinOrange')
    for s in [-1,1]:
        x=s*.204
        m.box('5b5651',x,0,-.3,.032,.038,.89,r=.006)
        m.box(iron,x,0,0,.082,.079,.025,r=.009)
        m.tube(iron,(s*.151,0,.51),(s*.229,0,.51),.032,12)
        m.tube(steel,(s*.224,0,.51),(s*.235,0,.51),.016,6)
    m.shell('b94b32',[[(a,b,z) for a,b in rounded(w,w,.02)] for w,z in
                     [(.257,.23),(.271,.27),(.344,.621),(.35,.645),(.333,.65),(.324,.628),(.25,.251)]],'Paint')
    m.box('482e27',0,0,.248,.248,.248,.012)
    m.plate('cc765b',-.026,-.161,.498,.106,.074,.009,'Paint',.016)
    m.plate('aa503a',-.047,-.169,.512,.049,.017,.009,'Paint')
    return m

def bin_yard():
    m=Piece('BinYard')
    c='414d48'
    for x in (-.436,.436):
        for y in (-.27,.27):
            m.tube('252727',(x-.037,y,.083),(x+.037,y,.083),.083,16)
            m.box(steel,x,y,.089,.081,.037,.123)
            m.tube(iron,(x-.048,y,.083),(x+.048,y,.083),.026,8)
    m.shell(c,[[(a,b,z) for a,b in rounded(w,d,.045)] for w,d,z in
               [(.979,.642,.175),(1.154,.796,.889),(1.2,.839,.909),(1.193,.832,.951),
                (1.134,.792,.958),(1.111,.752,.897),(.941,.612,.207)]])
    m.box('1b2120',0,0,.204,.931,.608,.015)
    for s in [-1,1]:
        m.tube(iron,(s*.58,.38,.978),(s*.58,-.405,1.05),.027)
        m.shell('46504d',[[(s*.294+x,y,.999-y*.096+z) for x,y in rounded(.58,.809,.035)] for z in [-.032,.016]])
        m.box(black,s*.294,-.264,1.026,.176,.045,.033,r=.01)
        m.tube(steel,(s*.5,.424,.956),(s*.5,-.424,.956),.019)
    for x in (-.412,-.208,0,.208,.412):
        m.tube('53605b',(x,-.324,.216),(x,-.402,.872),.019,6)
    m.tube('2a332f',(-.557,.403,1.059),(.557,.403,1.059),.041,16)
    return m

def pot():
    m=Piece('FlowerPot')
    m.post('afaa9b',0,0,[(0,.477),(.057,.477),(.093,.465),(.141,.541),(.226,.594),
              (.316,.618),(.391,.622),(.405,.59),(.437,.59),(.455,.618),(.616,.624),
              (.695,.625),(.738,.621),(.75,.583),(.735,.552),(.605,.528)],32,'Stone')
    m.post('685949',0,0,[(.598,.521),(.611,.531)],32,'Stone')
    m.post('82796b',0,0,[(.399,.596),(.441,.596)],32,'Stone')
    return m

def metro():
    m=Piece('MetroArch')
    # The first 1.1 m is the landing. The void behind needs a matching cut in the city.
    m.box(granite,0,-4.95,0,6,1.1,.25,'Stone')
    for i in range(6):
        m.box('39393c',i-2.5,-4.95,.246,.991,1.09,.009,'Stone')
    for x in [-2.75,2.75]:
        m.box(granite,x,.55,0,.5,9.9,.808,'Stone')
        m.box('515055',x,.55,.804,.519,9.88,.058,'Stone')
        for j in range(10):
            m.box('36363a',x,.55+(j-4.5)*.986,.043,.508,.979,.75,'Stone')
    # Inside faces of the cut and the far retaining wall stop the sky showing through.
    for x in [-2.59,2.59]:
        m.box('383637',x,.55,-2.06,.18,9.9,2.075,'Stone')
    m.box(granite,0,5.41,-2.05,5,.18,2.255,'Stone')
    for j in range(15):
        z=.25-.15*(j+1)
        y=-4.4+j*.346
        m.box('615f60',0,y+.173,z-.154,5,.346,.154,'Stone')
        m.box('d0c6ab',0,y+.313,z-.007,4.982,.055,.012,'Stone')
    m.box('3e3c40',0,3.145,-2.135,5,4.71,.135,'Stone')
    for x in (-2.45,2.45):
        m.tube('35363b',(x,-4.39,.034),(x,.81,-2.08),.069,8)
        m.tube(trim,(x,-4.38,1.099),(x,.84,-1.141),.035,8)
        for i in range(4):m.tube(steel,(x,-4.34+1.73*i,.19-.75*i),(x,-4.34+1.73*i,1.1-.75*i),.021,6)
    for i in range(9):
        y=-4.29+1.2*i
        rz=3.07-i*.077
        path=[(2.753*cos(a*pi/18),y+.4*sin(a*pi/18),.835+rz*sin(a*pi/18)) for a in range(19)]
        m.bend('646469',path,.098,8,axis=(0,1,0))
    for s in [-1,1]:
        for i in range(0,8,2):
            y=-4.29+1.2*i
            for t in [-1,1]:
                m.tube('83898a',(s*2.728,y+1.2+t*1.2,1.157),
                       (s*2.31,y+1.413-t*1.2,2.44-.041*(i+1-t)),.014,6)
        m.tube(steel,(s*2.32,-4.07,2.477),(s*2.32,5.51,2.147),.032,8)
    m.tube(steel,(0,-3.89,3.916),(0,5.71,3.3),.039,8)
    return m

def letter():
    m=Piece('MetroSign',False)
    shape=[(-.5,-.3),(-.314,-.3),(-.145,.001),(0,-.249),(.145,.001),(.314,-.3),
           (.5,-.3),(.146,.3),(0,.056),(-.146,.3)]
    m.plate('373335',0,-.056,2.11,1,.6,.058,outline=shape)
    m.plate('575052',0,-.088,2.11,1,.6,.009,outline=[(.978*x,.975*z) for x,z in shape])
    for x,z in [(-.37,1.871),(-.143,2.25),(0,2.033),(.143,2.25),(.37,1.871)]:
        m.tube(iron,(x,0,z),(x,-.034,z),.024,16)
        m.tube('766d68',(x,-.092,z),(x,-.096,z),.007,10)
    return m

def barrier():
    """An automatic barrier: the case with its motor, and the arm by itself, because it lifts. Both have their zero where the arm turns, the arm runs along +X, 4 m."""
    post,arm=Piece('BarrierPost'),Piece('BarrierArm')
    post.box('d9742b',0,0,-.95,.34,.3,1.02,r=.03)
    post.box('e8e6e0',0,0,-.02,.36,.32,.13,r=.03)
    post.box(dark,0,0,-1.3,.42,.38,.37)
    post.box('2a2c2e',.0,-.156,-.55,.2,.012,.32)
    post.box('ff5a30',0,0,.11,.09,.09,.07,'GlowLamp')
    arm.box('8d9194',0,-.185,-.09,.2,.06,.18,r=.01)
    for i in range(8):arm.box('c5202c' if i%2 else 'f1efe9',.25+i*.5,-.2,-.045,.5,.045,.09)
    arm.box(dark,-.22,-.185,-.07,.26,.07,.14)
    arm.box('c5202c',2.6,-.225,-.17,.34,.006,.34,r=.0)
    return [post,arm]

def pieces():
    return [stop(),advert(False),advert(True),kiosk(),bollard(),fence(),rail(),planter(),
            bin_orange(),bin_yard(),pot(),metro(),letter(),*barrier()]
