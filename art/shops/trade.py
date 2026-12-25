"""Shop-specific furniture in front of the painted rooms."""
from kit import (metal,stone,wood,shop_box as box,panel,face,turn,line,path,ink,iron,tin,
                 milk,gold,oak,pi,sin,cos)

def market():
    for x,c in ((-.99,metal('be342b')),(.949,metal('286692'))):
        box(c,x,0,.714,.662,1.986,.606,'uf')
        box(iron,x,0,.716,.662,.216,.026,'ub')
        panel('MiniRoom',x,.222,.691,.592,1.543,[(0,.1),(.5,.1),(.5,.82),(0,.82)])
        for s in (-1,1):
            box(milk,x+.309*s,.216,.728,.047,1.566,.095)
        box(c,x,1.764,.751,.663,.221,.064,'b')
        panel('MiniSign',x,1.782,.752,.622,.173)
        for i in range(5): box(tin,x,.027+i*.034,.736,.538,.014,.02,'b')
        line(ink,(x-.243,.845,.758),(x-.243,1.274,.758),.019,8)
        for y in (.85,1.27): box(tin,x-.243,y,.758,.021,.021,.074)

def flowers():
    for j,(x,z) in enumerate(((-.134,.458),(.325,.535),(.782,.411),(1.184,.542))):
        h=.391+.122*(j%2)
        turn(tin if j%2 else oak,x,0,z,[(0,.133),(h-.041,.174),(h,.191)],12)
        for i in range(11):
            a=i*2.4
            b=h+.18+.176*(.5+.5*sin(4*i+j))
            u,v=x+.138*sin(a),z+.126*cos(a)
            line(stone('47633d'),(x,h,z),(u,b,v),.013,4)
            turn(stone(['eeccac','ad2034','d8708d','e5934b'][(i//4+j)%4]),u,b-.052,v,[(0,.018),(.079,.068),(.111,.045)],5)

def tailor():
    box(oak,-.44,.746,-.023,1.358,.077,.352)
    box(ink,-.44,.823,-.125,.718,.052,.217)
    box(iron,-.213,.875,-.136,.152,.36,.165)
    box(ink,-.434,1.169,-.126,.566,.127,.166)
    box(ink,-.712,1.063,-.128,.117,.236,.168)
    box(gold,-.434,1.199,-.123,.556,.014,.008)
    line(tin,(-.716,.877,-.179),(-.716,1.068,-.179),.009,7)
    for i in range(20):
        def p(a): return (-.154+.128*cos(a*pi/10),1.192+.128*sin(a*pi/10),-.104)
        line(tin,p(i),p(i+1),.016,6)
        if i%4==0:line(tin,(-.154,1.192,-.104),p(i),.009)
    for i,c in enumerate(('963f33','d09860','8c9d90','e5d7b6')):
        turn(stone(c),-1.032,.819+i*.172,-.19,[(0,.062),(.022,.078),(.145,.075),(.165,.066)],9)

def books():
    for s in (-1,1):
        box(oak,-.735+s*.436,0,.591,.045,1.308,.347,'u')
    for j in range(4):
        y=.115+j*.295
        box(oak,-.735,y,.63,.864,.033,.386)
        for i in range(7):
            x=-1.087+i*.117
            c=stone(['a44232','d4b570','486581','473538','678475'][(i+j*3)%5])
            h=.158+.055*(.5+.5*cos(7*i+2*j))
            box(c,x,y+.033,.589,.107,h,.141)
            box(gold,x,y+h-.017,.591,.088,.009,.003)
            box(milk,x,y+.059,.592,.082,.024,.004)
    box(wood('65402b'),-.735,1.286,.632,.951,.072,.38)
    for i in range(4):box(oak,-.487,.438+.464*i,-.183,1.58,.04,.217)

def carpet():
    for s in (-1,1):
        x=s*.914
        line(oak,(x-.479,2.348,.285),(x+.479,2.348,.285),.034,10)
        for a in (-1,1):line(iron,(x+a*.409,2.348,0),(x+a*.409,2.348,.285),.019)
        for j in range(18):
            def point(m,y):
                return x+(m/18-.5)*.861,y,.314+.017*sin(m*.966)
            a,b=point(j,.412),point(j+1,.412)
            v=[a,b,point(j+1,2.352),point(j,2.352)]
            face('Ruby' if s<0 else 'Indigo',v,[(j/18,0),((j+1)/18,0),((j+1)/18,1),(j/18,1)])
            face(oak,[(u,h,z-.009) for u,h,z in v[::-1]])
            line(stone('e8d4aa'),a,(a[0],.315+.017*sin(j),a[2]),.009,4)
        for i in range(3):
            x0=x+(i-1)*.24
            turn(stone(['963533','c19a5d','375160'][i]),x0,0,.573,[(0,.109),(.497+i*.081,.109)],12)
            turn(ink,x0,.498+i*.081,.573,[(0,.051),(.003,.051)],10)

def roller(k,w,t):
    old=k=='Closed'
    bottom=.09 if old else 1.255
    for j in range(36):
        def edge(a,z):return bottom+(t-bottom)*a/36,z
        e=[edge(j,-.107),edge(j+.23,-.079),edge(j+.93,-.078),edge(j+1,-.107)]
        for (a,z),(b,q) in zip(e,e[1:]):
            v,u=(a-.09)/(t-.09),(b-.09)/(t-.09)
            face(k+'Room',[(-w/2,a,z),(w/2,a,z),(w/2,b,q),(-w/2,b,q)],[(0,v),(1,v),(1,u),(0,u)])
    for s in (-1,1):
        box(iron,s*(w/2-.045),.092,.062,.091,t-.095,.179)
        for j in range(8):
            box(tin,s*(w/2-.044),.21+.326*j,.072,.018,.018,.012)
    box(iron,0,bottom-.004,.037,w-.19,.088,.163)
    box(tin,0,bottom+.008,.069,.24,.077,.038)
    if old:
        box(metal('806043'),0,.089,.105,.083,.116,.046)
        path(iron,[(-1.49,3.415,.172),(-.68,3.147,.217),(.07,3.07,.231),(.955,3.239,.202),(1.49,3.39,.174)],.013)
        for x in (-1.31,1.31):
            box(iron,x,2.905,.234,.036,.493,.234,'b')
        return
    # Open workshop. A low red tool chest and stacked wheels sit behind the roller.
    box(metal('9c3226'),.713,.147,-.112,.893,.69,.288,'b')
    for j in range(5):
        box(iron,.713,.198+j*.121,-.093,.856,.098,.02,'b')
        box(tin,.713,.253+j*.121,-.079,.58,.018,.02,'b')
    box(oak,.713,.837,-.058,.982,.062,.342)
    for i in range(3):
        turn(metal(['e4ba47','a43b27','457182'][i]),.427+i*.176,.899,-.157,[(0,.071),(.169,.071),(.186,.041),(.231,.041)],9)
    for i in range(3):
        x=-.49+i*.113
        for j in range(14):
            def rim(a,r,u):return x+u,.449+r*cos(a*pi/7),-.208+r*.47*sin(a*pi/7)
            section=[(-.053,.185),(-.053,.295),(-.038,.317),(.037,.317),(.054,.284),(.054,.185)]
            for a,b in zip(section,section[1:]):
                face(stone('242426'),[rim(j,a[1],a[0]),rim(j+1,a[1],a[0]),rim(j+1,b[1],b[0]),rim(j,b[1],b[0])])
    for i in range(4):
        y=.014+i*.187
        for j in range(20):
            def p(a,r,h):return (-.991+r*sin(a*pi/10),y+h,.436+r*cos(a*pi/10))
            ring=[(.181,0),(.283,0),(.324,.037),(.324,.146),(.285,.179),(.181,.179),(.181,0)]
            for a,b in zip(ring,ring[1:]):
                face(stone('262523'),[p(j,*a),p(j+1,*a),p(j+1,*b),p(j,*b)])

def notary():
    dark=wood('57392a')
    for s in (-1,1):
        box(stone('d9c6a7'),s*1.217,0,.114,.223,2.711,.114,'ub')
        for y in (.14,2.548):box(stone('ae9d86'),s*1.217,y,.172,.301,.116,.172,'b')
    for i in range(7): line(iron,(-.124+.178*i,.956,.068),(-.124+.178*i,2.694,.068),.015)
    for y in (1.174,2.401): box(iron,.446,y,.092,1.227,.037,.033)
    for j in range(2):
        box(dark,-.64,.147+j*.501,.054,.78,.485,.112)
        box(oak,-.64,.187+j*.501,.075,.686,.389,.028)
    panel('NotarySign',.414,.433,.059,1.034,.339)
    for j in range(3):box(stone('cbb79a'),0,3.368+j*.058,.158+.063*j,2.43+j*.242,.057,.157+j*.063,'b')

def bank():
    c=metal('125965')
    box(c,0,.106,-.148,2.79,2.632,.25,'b')
    for x in (-1.306,0,1.306):
        box(tin,x,.104,.067,.087,2.632,.227)
    for x in (-.655,.655):
        box(ink,x,.212,.036,1.08,2.355,.211)
        box(tin,x,.26,.094,.936,1.638,.073)
        box(iron,x,1.124,.122,.687,.61,.038)
        panel('Screen',x,1.168,.125,.535,.497)
        for j in range(4):
            for s in (-1,1): box(milk,x+.301*s,1.21+j*.123,.138,.044,.033,.019)
        box(ink,x,.668,.137,.444,.081,.067)
        box(c,x+.223,.922,.171,.205,.075,.102)
        box(metal('93ce65'),x+.223,.955,.18,.166,.012,.017)
        box(iron,x-.172,.804,.32,.432,.102,.245)
        for i in range(3):
            for j in range(4):box(milk,x-.292+i*.097,.906,.297-j*.043,.075,.014,.037,'u')
        box(tin,x,1.921,.345,1.036,.094,.383)
        box(milk,x,2.038,.067,1.011,.402,.088)
        panel('BankSign',x,2.061,.069,.974,.351)
    box(milk,0,2.651,.581,2.881,.091,.58,'b')

def wedding():
    for idx,x in enumerate((-.834,-.014)):
        y=.239
        k=stone('f8f2e6' if idx else 'f0d8ba')
        box(milk,x,.214,-.028,.751,.052,.365)
        # Fabric folds radiate downwards from a narrow waist.
        profile=[(.038,.358),(.137,.337),(.412,.257),(.731,.163),(.902,.112),(1.078,.143),(1.183,.191),(1.222,.141)]
        if idx:
            profile=[(.038,.307),(.137,.27),(.412,.168),(.731,.175),(.902,.104),(1.078,.149),(1.183,.191),(1.222,.141)]
        for j in range(36):
            def p(a,h,r):
                ang=a*pi/18
                r+=cos(a*pi)*.024*max(0,1-h)
                return (x+r*cos(ang),y+h,-.173-r*.56*sin(ang))
            for a,b in zip(profile,profile[1:]):face(k,[p(j,*a),p(j+1,*a),p(j+1,*b),p(j,*b)])
        turn(stone('c79e79'),x,y+1.17,-.173,[(0,.112),(.094,.105),(.151,.055),(.249,.052)],12)
        turn(gold,x,y+.891,-.173,[(0,.119),(.028,.119)],16)
        for s in (-1,1):
            line(k,(x+s*.165,y+1.166,-.164),(x+s*.085,y+1.267,-.164),.026,8)
            line(gold,(x+s*.359,.231,-.009),(x+s*.359,2.714,-.009),.013)
