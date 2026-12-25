"""Avenue castings, station globe, wall bracket and the back streets."""
from math import sin,cos,pi
from geometry import Piece,rounded,circle,steel,trim,iron,black

blue='1e2128'
gold='4f4436'  # weathered bronze: the lamps of the avenues are dark all over (photos of 2016 at SOCAR and Azersu)
warm='fff4d5'

def globe(m,y,z,r):
    # Cylindrical highlight mask lets the bulb show through without alpha blending.
    sides=12 if r>.2 else 20
    rings=[]
    for j in range(-5,6):
        a=j*pi/10.5
        neck=1-.41*min(1,j/3) if j>0 and r>.2 else 1
        rings.append([(r*x*cos(a)*neck,y+r*b*cos(a)*neck,z+r*sin(a)) for x,b in circle(sides)])
    m.face(rings[0][::-1],'bebeb9','Globe')
    m.face(rings[-1],'bebeb9','Globe')
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(sides):
            m.face([a[i-1],a[i],b[i],b[i-1]],'d9dfdf','Globe',
                   [(u/sides,v/10) for u,v in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]])
    m.post(warm,0,y,[(z-r*.48,.032),(z-.02,.068),(z+.034,.062),(z+.084,.026)],12,'GlowLamp')
    m.lamps.append([0,y,z])

def avenue(twin):
    m=Piece('LampTwin' if twin else 'LampOne')
    h=9.5 if twin else 7.5
    m.box('89847a',0,0,0,.75,.75,.105,'Paint',.02)
    m.post(blue,0,0,[(-.3,.132),(.099,.132),(.111,.365),(.232,.365),(.343,.26),
                     (.365,.272),(.396,.261),(.412,.228),(1.504,.169),(1.54,.19),
                     (1.596,.192),(1.648,.15)],8,'Paint')
    for i,(x,y) in enumerate(circle(8)):
        m.tube('343842',(.225*x,.225*y,.412),(.165*x,.165*y,1.51),.012,6)
    m.post(gold,0,0,[(1.63,.134),(1.67,.148),(1.775,.149),(1.8,.116),(1.827,.154),
                     (1.86,.149),(1.91,.122),(1.94,.136),(2.037,.152),(2.109,.13),
                     (2.125,.151),(2.156,.147),(2.193,.103),(2.25,.085)],12,'Paint')
    for x,y in circle(10):
        m.tube('bd9653',(.132*x,.132*y,1.929),(.15*x,.15*y,2.034),.017,5,.023,'Paint')
    for z,r in [(1.64,.15),(1.88,.144),(2.18,.128),(h-1.37,.087),(h-.98,.084)]:
        m.post('927043',0,0,[(z,r),(z+.021,r)],10)
    m.post(blue,0,0,[(2.24,.085),(h-.98,.062),(h-.93,.077),(h-.89,.05),
                     (h-.38,.049),(h-.31,.074),(h-.259,.041),(h-.171,.064),(h-.12,.038),(h,.009)],12,'Paint')
    for s in ([-1,1] if twin else [-1]):
        y=s*(.675 if twin else .9)
        arch=[(.03,-.94),(.25,-.686),(.45,-.471),(.64,-.33),(.82,-.286),
              (1,-.3),(1.117,-.371),(1.164,-.493),(1.133,-.587),(1.045,-.638),
              (.95,-.631),(.908,-.574),(.931,-.511),(1,-.52)]
        m.bend(blue,[(0,a*y,h+z) for a,z in arch],.023,7)
        brace=[(.035,-1.28),(.105,-1.145),(.176,-.91),(.184,-.778),(.127,-.755),(.102,-.814)]
        m.bend('393941',[(0,s*a,h+z) for a,z in brace],.014,6)
        m.tube(blue,(0,y,h-.632),(0,y,h-.825),.025,8)
        m.post(gold,0,y,[(h-.769,.051),(h-.731,.051)],10)
        if twin:
            globe(m,y,h-1.105,.225)
            m.post(blue,0,y,[(h-1.092,.237),(h-1.055,.237),(h-1.029,.202),(h-.926,.181),(h-.851,.094),(h-.8,.036)],12,'Paint')
        else:
            m.post(blue,0,y,[(h-1.087,.25),(h-1.041,.247),(h-1.008,.197),
                             (h-.918,.155),(h-.872,.114),(h-.853,.055),(h-.804,.035)],20,'Paint')
            m.post('c9c5b5',0,y,[(h-1.113,.244),(h-1.082,.251)],20)
            m.post(warm,0,y,[(h-1.254,.076),(h-1.209,.172),(h-1.111,.217)],20,'GlowLamp')
            m.lamps.append([0,y,h-1.206])
    return m

def ball():
    m=Piece('LampBall')
    m.post('ebe8e1',0,0,[(-.3,.035),(.03,.035),(.19,.035),(2.61,.035),(2.632,.061),(2.66,.061)],20,'Paint')
    m.post('756053',0,0,[(2.599,.036),(2.615,.037)],20)
    m.post('373635',0,0,[(2.643,.089),(2.662,.092),(2.677,.077)],24)
    m.post(trim,0,0,[(2.66,.033),(2.748,.029)],16)
    globe(m,0,2.815,.185)
    return m

def wall():
    m=Piece('LampWall',False)
    c='19191c'
    m.plate(c,0,-.025,3.54,.21,.56,.05,r=.044)
    for z in (3.34,3.74):
        for x in (-.065,.065):m.tube(steel,(x,-.047,z),(x,-.067,z),.013,6)
    m.box(c,0,-.426,3.661,.063,.822,.065,r=.012)
    scroll=[(.035,3.31),(.126,3.39),(.25,3.493),(.44,3.604),(.56,3.633),(.67,3.61),
            (.718,3.543),(.705,3.478),(.649,3.437),(.595,3.459),(.588,3.514),(.62,3.536)]
    m.bend(c,[(0,-y,z) for y,z in scroll],.018)
    m.post(c,0,-.8,[(3.713,.047),(3.8,.057),(3.825,.136),(3.86,.143)],12)
    m.post(warm,0,-.8,[(3.85,.126),(4.243,.192)],6,'GlowLamp')
    for x,y in circle(6):
        m.tube(c,(.132*x,-.8+.132*y,3.846),(.196*x,-.8+.196*y,4.25),.012,8)
    m.post(c,0,-.8,[(4.223,.208),(4.255,.217),(4.277,.182),(4.317,.11),
                     (4.361,.065),(4.378,.074),(4.396,.058),(4.416,.029),(4.445,.043),(4.513,.006)],12)
    m.lamps.append([0,-.8,4.052])
    return m

def pole(wood):
    m=Piece('PoleWood' if wood else 'PoleConcrete')
    if wood:
        m.post('2d2621',0,0,[(-.3,.106),(.16,.104),(2.15,.102),(7.99,.083),(8,.079)],14,'Stone')
        m.box('8c8a84',0,.196,-.3,.2,.2,2.29,'Stone',.015)
        for z in [.43,1.684,1.761]:
            for k in range(3):m.box('453932',0,.098,z+k*.014,.225,.412,.011,r=.052)
    else:
        m.shell('8c8a84',[[(a,b,z) for a,b in rounded(w,w,.012,1)]
                             for z,w in [(-.3,.25),(.23,.25),(7.96,.17),(8,.16)]],'Stone')
        for z in [1.1,1.9,5.7]:m.box('5c5954',0,0,z,.259-z*.01,.259-z*.01,.045,r=.025)
    for z in [7.095,7.692]:
        m.box('4d4844',0,0,z,.09,1.21,.075)
        for y in (-.53,-.3,.32,.54):
            m.post(iron,0,y,[(z+.065,.016),(z+.228,.016)],6)
            m.post('e1e1dc',0,y,[(z+.109,.047),(z+.139,.047),(z+.16,.026),
                                   (z+.172,.045),(z+.19,.045),(z+.218,.021)],8,'Stone')
    m.tube(steel,(0,0,6.16),(0,-1.03,6.59),.032)
    m.tube(steel,(0,0,5.89),(0,-.67,6.44),.022)
    m.box('606568',0,-1.126,6.525,.245,.49,.103,r=.069)
    m.box(warm,0,-1.155,6.487,.191,.317,.042,'GlowLamp',.049)
    m.lamps.append([0,-1.155,6.487])
    m.bend('161617',[(.118,.21,7.77),(.141,.17,6.8),(.136,0,4.52)]+
           [(.135,-.19+.19*cos(i*.35),4.2+.29*sin(i*.35)) for i in range(23)],.012,6)
    return m

def cabinet():
    m=Piece('JunctionBox')
    m.post('706f70',0,0,[(-.3,.055),(1.591,.055),(1.608,.05)],12)
    m.box('7d7d7a',0,-.191,.65,.5,.3,.9,r=.013)
    m.box('555452',0,-.19,1.549,.514,.323,.024,r=.014)
    m.plate(iron,0,-.344,1.1,.46,.833,.014,r=.014)
    m.plate('908f89',0,-.354,1.1,.447,.819,.019,r=.008)
    m.tube(iron,(.171,-.36,1.108),(.171,-.388,1.108),.02)
    for z in (.78,1.28):m.box(steel,-.223,-.36,z,.024,.029,.107)
    for i in range(6):
        m.box('464646',0,-.366,1.29+i*.026,.267,.009,.011)
    for i in range(4):
        x=(i-1.5)*.101
        m.bend(black,[(x,-.21,.66),(x,-.21,.52),(x*.7,-.163,.425),(x*.4,-.08,.346),(x*.24,-.043,.22)],.014,7,axis=(1,0,0))
    return m

def wire(name,lines):
    """10 m of wire along x from its pole, half a metre deep in the middle; the map stretches it. lines: where it is tied across the pole, thickness, how deep, how much lower."""
    m=Piece(name,False)
    for y,r,deep,z in lines:
        m.bend('1d1d1e',[(10*i/14,y,z-deep*(1-(i/7-1)**2)) for i in range(15)],r,5,axis=(0,1,0))
    return m

def wires():
    return [wire('WireSpan',[(-.53,.008,.47,0),(-.3,.008,.5,0),(.32,.008,.52,0),(.54,.008,.49,0)]),
            wire('WireCable',[(.11,.021,.5,0),(.13,.009,.66,-.09),(.12,.007,.93,-.21)]),
            wire('WireDrop',[(0,.01,.5,0),(.05,.007,.68,-.03)])]

def pieces():
    return [avenue(False),avenue(True),ball(),wall(),pole(True),pole(False),cabinet()]+wires()
