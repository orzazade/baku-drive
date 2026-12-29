"""Period road cars, field vehicles and a dropside lorry. Measurements in metres."""
from functools import partial
import numpy as np
from models import Modern, shape, doors, fittings, deep, lens, basis_from, ribbon
from soviet import BOX
from heavy import Lorry
from wheels import wheel


BAR=.011                                                    # half the width between quarter-light and window


def quarter_bar(c,y):
    """The thin upright chrome bar between the quarter-light and the window of the front door."""
    n=len(c.bag.items)
    ribbon(c.bag,c.cab,c.side(np.array([y,y]),np.array([c.v0-.004,c.v1])),'chrome',.016,.007)
    c.bag.mirror(n)


def rectangle(face, left, bottom, right, top, material, radius=.012):
    pts = [(face,left,bottom), (face,right,bottom), (face,right,top), (face,left,top)]
    return ('lamp', pts, material, dict(round=radius, closed=left != 0))


def round_light(x, z, radius, tile='ribbed', face='f'):
    return ('lamp', None, lens(tile), dict(oval=(x,z,radius,radius), face=face))


def ring(c, x, z, radius, tile='chrome'):
    n = len(c.bag.items)
    p, normal = c.on('f', x, z)
    c.bag.put(p, basis_from(normal))
    c.bag.turned(tile, [(radius+.014,-.034),(radius+.014,.012),(radius+.008,.02),
                        (radius,.017),(radius,-.02)], 36)
    c.bag.put()
    c.bag.mirror(n)


# Bare shell, wheel centres, screen stations, waist, roof rail, tyre, lamp and grille.
SALOONS = {
    'FirstSaloon': (3.86,1.61,1.44,-1.32,1.104,-.83,-.33,.80,1.21,.905,.672,.575,.288,.586,.694,.438,'10-WD-601'),
    'BroadSaloon': (4.51,1.80,1.49,-1.47,1.33,-1.005,-.54,.893,1.509,.947,.776,.659,.32,.667,.747,.526,'10-QV-424'),
    'CrownSaloon': (4.58,1.80,1.62,-1.46,1.24,-.92,-.51,.712,1.445,1.045,.757,.628,.35,.673,.854,.529,'10-WV-521'),
    'NarrowSaloon': (3.99,1.55,1.48,-1.284,1.116,-.794,-.342,.725,1.238,.946,.656,.563,.302,.538,.717,.386,'10-QA-412'),
    'RearMini': (3.51,1.57,1.40,-1.113,1.047,-.735,-.31,.626,1.08,.895,.655,.542,.286,.575,.685,.0,'10-QZ-968'),
}


def saloon(name):
    L,W,H,ya,yb,foot,head,back,end,z,belt,rail,R,x,f,grille,plate = SALOONS[name]
    first, broad, crown, narrow, mini = [name==n for n in SALOONS]
    h,w = L/2,W/2
    arch = R+.038
    bumper = f-.26 if crown else f-.238
    nose = z-(.112 if crown else .06)
    tail = z-(.118 if crown else .06 if mini else .022)
    top = [(-h,nose),(-h+.39,z-.027),(ya,z),(foot,z+.012),(0,z),(yb,z+.014),(h,tail)]
    roof = [(head-.16,H-.14),(head,H-.065),((head+back)/2,H),(back,H-.052),(back+.21,H-.128)]
    box = dict(BOX)
    if broad or crown or mini:
        box.update(plan=dict(cf=.31,bf=.065,nf=2.45 if crown else 3.48,cr=.32,br=.054,nr=2.6 if crown else 3.38),
                   bonnet=(.072 if crown else .031,.027),screen=(.103,.088),rear=(.1,.094))
    if crown:
        box.update(tuck=[.14,.105,.078,.048,.021,.006,0,.028,.113],
                   nose=[.11,.082,.056,.036,.021,.012,0,.035,.108],
                   tail=[.134,.09,.065,.04,.019,.002,0,.023,.084])
    if broad:
        box.update(plan=dict(cf=.262,bf=.058,nf=3.81,cr=.292,br=.04,nr=3.37),
                   tuck=[.103,.058,.017,.005,.021,.011,.0,.017,.068])
    if mini:
        box.update(plan=dict(cf=.365,bf=.054,nf=2.42,cr=.308,br=.045,nr=2.74))
    if crown:
        roof=[(-.681,1.404),(-.51,1.506),(-.16,1.595),(.204,1.62),(.506,1.603),(.712,1.557),(.965,1.401)]
    def wings(p):
        x,y,u = p.T
        side = np.clip((x/w-.58)*3,0,1)
        if crown:
            x += side*(.041*np.exp(-((y-ya)/.85)**2)+.033*np.exp(-((y-yb)/.78)**2))
            u += side*np.clip((u-.72)/.214,0,1)*(.094*np.exp(-((y+h)/.91)**2)+.063*np.exp(-((y-h)/.70)**2))
        if broad or first:
            x -= side*(.024 if broad else .011)*np.exp(-((u-.628-.013*y)/.127)**2)
        if mini:
            u += side*np.clip((u-.635)/.204,0,1)*.038*np.exp(-((y-ya)/.591)**2)
        if crown:
            # The crown of the front wing rolls back into a shallow waist above the doors.
            x -= side*.039*np.exp(-((y-.111)/.836)**2-((u-.687)/.265)**2)
            u += np.clip((u-.751)/.201,0,1)*np.exp(-((y-ya)/.658)**2)*.026*np.exp(-(x/.255)**2)
        if narrow:
            u += side*np.clip((u-.7)/.20,0,1)*.078*np.exp(-((y-h)/.80)**2)
        return p
    k=shape((L,W,H),(ya,yb),foot,head,back,end,belt,rail,top,roof,
            sill=.222,under=(.267,.26),mods=[wings],**box)
    a,b,d,e=foot+.207,head-.012,back-.08,end-.31
    post=.348 if mini else .216
    vent=b+.054
    panes=[[(a,0),(b,.935),(vent-BAR,.94),(vent-BAR,0)],[(vent+BAR,0),(vent+BAR,1),(post-.047,1),(post-.047,0)],
           [(post+.043,0),(post+.043,1),(d,1),(e,0)]]
    g=dict(z=(z+.055,H-.116),side=panes,round=[[.023,.010,.005,.005],[.005,.005,.023,.023],[.023]*4],mask=.011,frame=.038,post=post,
           split=None if mini else post,post_tile='paint',outline=[(a,0),(b,1),(d,1),(e,0)],
           front=(belt-.039,rail-.05,.078,.613,.052),rear=(belt-.076,rail-.054,.132,.61,.055),
           cabin=dict(rows=(-.022,.70 if not mini else .59),dash=a+.04,back=end-.155,wheel=(.33 if W<1.7 else .37,-.369)))
    seams=doors(a-.052,post,e+.045,.282,arch,yb)
    handles=[(post-.125,z-.11)]
    if mini:
        seams=[seams[0],seams[1],[('s',a-.007,.282),('s',post+.02,.282)]]
    else:
        handles.append((e-.114,z-.11))
    cuts=[]
    if not mini:
        cuts.append(rectangle('f',0,f-.114,grille,f+.098,deep('grid',.046),.026 if crown else .012))
    if narrow:
        cuts.append(rectangle('f',x-.121,f-.077,x+.121,f+.077,lens('ribbed')))
    else:
        cuts.append(round_light(x,f,.094 if crown or broad else .086))
    if crown or mini:
        cuts.append(round_light(x,f-.158,.039,'amber'))
    else:
        cuts.append(rectangle('f',x-.066,f-.176,x+.074,f-.13,lens('amber')))
    t=tail-.139
    if mini:
        cuts.append(round_light(.584,t,.069,'redribs','r'))
        cuts.append(rectangle('s',.792,.704,1.174,.836,deep('slotted',.016),.035))
        cuts.append(rectangle('r',.292,t-.085,.453,t+.046,deep('slotted',.024)))
    elif broad or crown:
        cuts.append(rectangle('r',w-.265,t-.13,w-.124,t+.099,lens('tailold'),.029))
    else:
        cuts.append(rectangle('r',w-.303,t-.062,w-.094,t+.053,lens('tailold')))
    lid=.26 if mini else w-.333
    cuts.append(('gap',[('r',0,t-.153),('r',lid,t-.15),('r',lid+.008,t+.074),
                        ('t',w-.203,h-.117),('b',end-.09,1)],None,dict(closed=False,round=.022)))
    def details(c):
        quarter_bar(c,vent)
        c.drip()
        for front in (True,False):
            c.bumper(bumper,.105 if broad or crown else .082,.072,'chrome',front,.325,
                     'rubber' if broad else None,posts=.426 if first or crown else None)
        # Bright boot escutcheon and keyway, separate from the number plate.
        p,n=c.on('r',.0001,t+.089)
        c.bag.put(p,basis_from(n))
        c.bag.turned('chrome',[(.024,.017),(.024,.029),(.017,.035),(0,.035)],20)
        c.bag.box('gap',(0,0,.035),(.003,.017,.002),.0008)
        c.bag.put()
        if first or narrow:
            half=.701 if first else .682
            for level in (t-.065,t+.057):
                c.strip([('r',w-.307,level),('r',half,level)],'chrome',.008,.007)
            if first:
                c.strip([('s',-.969,.787),('s',.147,.777),('s',.722,.789)],'satin',.009,.006)
        if broad or crown:
            c.strip([('r',w-.26,t-.137),('r',w-.269,t+.105),('r',w-.123,t+.105)],'chrome',.012,.009,bend=False)
            c.strip([('f',.0002,f+.122),('f',.437,f+.123),('f',x,f+.119)],'chrome',.013,.009)
        if not narrow: ring(c,x,f,.094 if crown or broad else .086)
        if grille:
            if crown or broad:
                c.uprights(f-.109,f+.093,np.linspace(.02-grille,grille-.02,19 if crown else 29),
                           'chrome',.024 if crown else .010,.031,-.003)
            else:
                c.slats(0,f-.097,f+.083,grille-.004,7 if first else 5,'chrome',.021,.013)
            for level in (f-.115,f+.101):
                c.strip([('f',.0002,level),('f',grille,level)],'chrome',.013,.008)
        if mini:
            c.strip([('s',.795,.69),('s',.71,.771),('s',.81,.848),('s',1.171,.85)],'TINT',.035,.041)
            c.strip([('f',.0002,f),('f',.475,f)],'chrome',.024,.013)
            for y in np.linspace(1.21,1.52,6):
                c.strip([('t',.045,y),('t',.419,y)],'trim',.018,.005)
        if crown or narrow:
            c.strip([('s',-h+.26,z-.091),('s',0,z-.132),('s',h-.24,z-.062)],'chrome',.014,.009)
        c.strip([('s',ya+.35,.31),('s',0,.304),('s',yb-.36,.31)],'chrome',.02,.008)
        c.strip([('r',.0002,t+.083),('r',.146,t+.083)],'chrome',.021,.025)
        c.flaps()
    k.update(tyre=(R,.165 if W<1.7 else .194,.177 if R<.31 else .203),rims='steel_cap',
             paint='faded',floor=.221,arch=arch,flare=.012,roof_edge=(.699,.69,.699),brow=.75,
             cowl=.985,cowl_tile='paint',glass=g,doors=seams,cuts=cuts,
             creases=[([(-h+.09,z-.145),(0,z-.152),(.61 if mini else h-.07,z-.105)],.013,.041,.02)],
             bonnet=[('t',0,-h+.105),('t',w*.55,-h+.116),('t',w*.765,-h+.255),('t',w*.792,ya),('b',foot+.12,1)],
             fit=[fittings(plate,bumper,t-.021,handles,(a+.12,z+.069,dict(tile='chrome',size=(.069,.032,.048))),
                           handle='flap',handle_tile='chrome',belt='chrome',yf=.13,rear_tilt=0,front_tilt=0,
                           pipes=[(-.38,.238,.023)],extra=(details,))])
    return k


MODELS={name:(Modern,partial(saloon,name)) for name in SALOONS}


class Canvas(Modern):
    def roofline(self):
        super().roofline()
        # The canopy, its rear curtain and the straps above the windows are dark cloth.
        self.glass_regions[-1] = ((self.cab.S*.5,.97), dict(tile='bolster'))
        self.glass_regions.append(((self.cab.S-.06,.055),dict(tile='bolster')))


def utility(van):
    from heavy import middle_gap, steps
    if van:
        L,W,H,ya,yb,R = 4.14,1.94,2.04,-1.19,1.11,.374
        foot,head,back,end,z,belt,rail = -1.887,-1.685,1.85,1.971,1.299,.90,.824
        x,f,bumper,plate = .635,.928,.557,'10-QT-452'
        a,b,d,e = -1.61,-1.49,-.807,-.785
        side=[[(a,0),(b,1),(-1.2355-BAR,1),(-1.2355-BAR,0)],[(-1.2355+BAR,0),(-1.2355+BAR,1),(d,1),(e,0)]]
        rows=(-1.026,)
    else:
        L,W,H,ya,yb,R = 3.704,1.785,2.015,-1.198,1.182,.392
        foot,head,back,end,z,belt,rail = -.737,-.514,1.62,1.733,1.26,.804,.748
        x,f,bumper,plate = .579,.946,.578,'10-WO-469'
        a,b,d,e = -.489,-.39,1.454,1.482
        side=[[(a,0),(b,1),(.164,1),(.164,0)],[(.252,0),(.252,1),(.849,1),(.849,0)],
              [(.99,0),(.99,1),(d,1),(e,0)]]
        rows=(.061,.765)
    h=L/2
    top=[(-h,z-.083),(-h+.306,z-.026),(0,z),(h-.24,z),(h,z-.026)]
    roof=[(head-.17,H-.128),(head,H-.064),(head+.39,H-.008),
          ((head+back)/2,H),(back-.39,H-.008),(back,H-.064),(back+.17,H-.128)]
    body=dict(BOX)
    body.update(plan=dict(cf=.226,bf=.061,nf=3.2,cr=.16,br=.031,nr=3.75),
                bonnet=(.038,.015),screen=(.115,.071),rear=(.094,.033))
    if not van:
        body.update(tuck=[.09,.055,.026,.01,0,.022,.135,.16,.175],edge=(.012,.008))
        belt=.722
    k=shape((L,W,H),(ya,yb),foot,head,back,end,belt,rail,top,roof,sill=.426,under=(.468,.47),**body)
    g=dict(z=(z+.057,H-.155),side=side,round=[[.048,.048,.006,.006],[.006,.006,.048,.048]] if van else .048,mask=.014,frame=.052,post=-1.17 if van else .208,
           split=None if van else .208,post_tile='paint',outline=[(a,0),(b,1),(d,1),(e,0)],
           front=(belt-.075,rail-.056,.083,.619,.058),rear=(belt-.179,rail-.136,.176,.57,.05),
           cabin=dict(rows=rows,dash=a+.038,back=-.607 if van else 1.474,wheel=(.414,rows[0]-.34)))
    cuts=[round_light(x,f,.101),round_light(x,f-.173 if van else f+.156,.047,'amber'),
          rectangle('r',.659,.699,.781,.902,lens('tailold'))]
    if van:
        cuts.extend([('lamp',[('f',0,.704),('f',.431,.704),('f',.36,.982),('f',0,.982)],
                      deep('grid',.044),dict(closed=False,round=.033)),
                     rectangle('f',.049,1.102,.383,1.171,deep('slotted',.023)),
                     ('gap',[('b',-.638,1),('s',-.638,.523),('s',.57,.523),('b',.57,1)],None,dict(closed=False,round=.055))])
        for y0,y1 in ((-.55,.46),(.716,1.756)):
            cuts.append(('fine',[('s',y0,.928),('s',y1,.928),('s',y1,1.141),('s',y0,1.141)],dict(tile='paint',sink=.012,uv=Modern.plain_uv),dict(round=.059)))
        seams=[[('b',a-.049,1),('s',a-.049,.947),('a',0,.64)],[('b',e+.068,1),('s',e+.068,.489)],
               [('s',e+.068,.489),('a',1,.489)]]
        handles=[(-.866,1.13),(.377,1.209)]
        k.update(cab_cuts=[('fine',[('b',y,.117),('b',y,.565),('b',y+.99,.565),('b',y+.99,.117)],True,.068)
                           for y in (-.57,.714)])
    else:
        for lev in (.756,.912):
            cuts.append(rectangle('f',0,lev,.412,lev+.11,deep('grid',.043),.036))
        seams=[[('b',a-.046,1),('s',a-.046,.507)],[('b',.208,1),('s',.208,.507)],
               [('b',.94,1),('s',.941,.803),('a',2,.676)],
               [('s',a-.046,.507),('s',.211,.507),('a',2,.507)]]
        handles=[(.098,1.051),(.817,1.051)]
        k.update(bonnet=[('t',0,-h+.132),('t',.408,-h+.135),('t',.56,-h+.244),('t',.56,ya),('b',foot+.1,1)])
    def details(c):
        b=c.bag
        if van: quarter_bar(c,-1.2355)
        for front in (True,False):
            c.bumper(bumper,.139,.084,'trim',front,.239,out=.027)
        ring(c,x,f,.101,'trim')
        if van:
            middle_gap(c)
            for sign in (-1,1):
                for height in (.736,1.119):
                    p,n=c.on('r',.788,height)
                    b.box('steel',(sign*p[0],p[1]+.009,p[2]),(.114,.033,.046),.009)
                    b.box('satin',(sign*p[0],p[1]+.026,p[2]),(.022,.017,.066),.007)
            c.slats(0,.731,.94,.36,6,'trim',.019,.014)
            c.uprights(.716,.945,np.linspace(-.329,.329,9),'steel',.009,.017,.005)
            c.drip('steel',y=(-1.49,1.677))
            c.strip([('s',-1.779,1.194),('s',0,1.194),('s',1.93,1.194)],'TINT',.033,.018)
            c.strip([('r',.125,.998),('r',.302,.998)],'trim',.037,.037,both=False)
            steps(-.663,.587,.398)(c)
        else:
            n=len(b.items)
            for yy in (-1.398,-.963):
                p,N=c.on('s',yy,1.072)
                b.box('trim',p+N*.008,(.014,.044,.121),.006)
                b.box('satin',p+N*.021,(.024,.061,.023),.005)
            b.mirror(n)
            for lev in (.783,.94): c.slats(0,lev,lev+.053,.39,2,'trim',.024,.016)
            steps(-.695,.705,.409)(c)
            # A tail-mounted spare is not a seventh contact patch.
            b.put((.123,h+.117,1.055),basis_from((0,1,0)))
            b.turned('rubber',[(.202,-.116),(.36,-.113),(.389,-.074),(.392,.07),(.362,.11),(.212,.115),(.203,.091)],52)
            b.turned('steelrim',[(.21,.098),(.168,.04),(.073,.042),(.042,.081),(0,.081)],36)
            b.put()
            b.box('trim',(.123,h-.015,1.055),(.43,.12,.32),.027)
            b.box('steel',(-.47,h+.054,1.005),(.244,.159,.419),.041)
            for slope in (-1,1):
                b.tube('trim',[(-.56,h+.14,1+slope*.154),(-.39,h+.14,1-slope*.154)],.009)
            c.plate(plate,h+.121,.565,0,False,-.355)
            n=len(b.items)
            for y in (-.518,.236):
                for level in (.647,1.013):
                    p,N=c.on('s',y,level)
                    b.box('steel',p+N*.013,(.034,.084,.035),.006)
            for y in np.linspace(.914,1.562,6):
                p,N=c.on('s',y,1.168)
                b.box('trim',p+N*.014,(.046,.03,.081),.006)
            b.mirror(n)
        # Exposed ladder frame and axle housings below the tall floor.
        for side in (-1,1):
            b.box('under',(side*.47,0,.397),(.115,L-.45,.157),.019)
        for y in (ya,yb):
            b.box('under',(0,y,R),(W-.481,.171,.139),.035)
            b.blob('steel',(0,y,R),(.148,.149,.148),n=(14,9))
        c.flaps()
    k.update(tyre=(R,.218,.209),rims='steel' if van else 'steel_black',arch=R+.061,flare=.041,
             paint='faded',floor=.426,roof_edge=(.702,.685,.695),glass=g,doors=seams,cuts=cuts,
             fit=[fittings(plate,bumper,.843 if van else None,handles,(a+.103,z+.138,dict(tile='trim',size=(.091,.05,.119))),
                           handle='flap',handle_tile='trim',belt='rubber',yf=.119,rear_tilt=0,front_tilt=0,
                           pipes=[(-.43,.416,.032)],extra=(details,))])
    return k


MODELS.update(CanvasFour=(Canvas,partial(utility,False)),ForwardVan=(Modern,partial(utility,True)))


class Dropside(Lorry):
    def floor(self):
        b=self.bag
        b.box('under',(0,0,.777),(1.28,2.67,.49),.042)
        b.box('under',(0,.744,.673),(1.87,1.163,.327),.048)
        b.box('under',(0,-1.203,.696),(1.86,.317,.245),.039)


def farm():
    plate='10-WG-553'
    k=shape((2.7,2.07,2.22),(-.512,3.188),-.022,.175,1.094,1.244,.902,.791,
            [(-1.35,1.304),(-1.16,1.40),(-.45,1.458),(0,1.491),(.833,1.476),(1.35,1.457)],
            [(-.074,2.001),(.22,2.158),(.681,2.22),(1.097,2.167),(1.279,2.084)],
            sill=.508,under=(.527,.553),plan=dict(cf=.368,bf=.085,nf=3.1,cr=.172,br=.031,nr=4.1),
            nose=[.086,.027,.009,0,.004,.026,.044,.086,.118],
            tuck=[.086,.048,.021,.008,0,.021,.094,.148,.173],
            bonnet=(.069,.015),screen=(.112,.085),rear=(.085,.042),edge=(.022,.026))
    def bed(c):
        b=c.bag
        quarter_bar(c,.4805)
        c.bumper(.62,.157,.096,'trim',True,.27,out=.023)
        for y in np.linspace(-.573,-.112,10):
            c.strip([('s',y,1.153),('s',y-.012,1.246)],'steelrim',.017,.012,lift=-.012)
        ring(c,.766,.942,.113)
        c.uprights(.809,1.249,np.linspace(-.526,.526,19),'steelrim',.032,.034,-.006)
        for level in (.789,1.27):
            c.strip([('f',.0002,level),('f',.578,level)],'steelrim',.043,.016)
        c.drip('steel')
        # Frame rails, crossmembers, fuel tank, differential, springs and twin wheels.
        y0,y1,axle=1.455,4.838,c.yb
        mid=(y0+y1)/2
        n=len(b.items)
        b.box('steel',(.429,2.01,.809),(.104,5.55,.231),.013)
        b.box('trim',(.726,.676,.509),(.648,1.15,.109),.025)
        b.box('rubber',(.904,axle+.556,.592),(.472,.045,.736),.009)
        b.box('steel',(.493,axle,.631),(.092,1.56,.093),.014)
        wheel(b,axle,1.115,.478,.23,.27,'truck',.25,0)
        wheel(b,axle,.865,.478,.23,.27,'steel_black',.25,1)
        b.mirror(n)
        b.box('steel',(0,axle,.478),(1.61,.148,.151),.057)
        b.blob('under',(0,axle,.478),(.212,.216,.208))
        b.box('steel',(.811,2,.758),(.417,.868,.439),.068)
        for y in np.linspace(y0,y1,7):
            b.box('under',(0,y,.997),(2.26,.067,.092),.007)
        b.box('wood',(0,mid,1.083),(2.324,y1-y0,.086),.007)
        for x in np.linspace(-1.08,1.08,13):
            b.box('gap',(x,mid,1.126),(.004,y1-y0,.003),.001)
        for level in range(5):
            z=1.19+level*.129
            for s in (-1,1):
                b.box('wood',(s*1.146,mid,z),(.057,y1-y0,.124),.006)
            for y in (y0,y1):
                b.box('wood',(0,y,z),(2.24,.061,.124),.006)
        n=len(b.items)
        for y in np.linspace(y0,y1,5):
            b.box('steel',(1.184,y,1.436),(.024,.08,.718),.005)
            b.box('trim',(1.181,y,1.105),(.052,.149,.058),.012)
            for z in (1.207,1.68):
                b.box('satin',(1.20,y,z),(.016,.018,.018),.007)
        for x in (.309,1.018):
            b.box('steel',(x,y1+.039,1.434),(.078,.028,.695),.006)
            b.box('trim',(x,y1+.056,1.109),(.158,.046,.062),.012)
            b.tube('satin',[(x-.064,y1+.082,1.109),(x+.064,y1+.082,1.109)],.014,10)
            for z in (1.247,1.63):
                b.box('satin',(x,y1+.057,z),(.016,.015,.016),.005)
        b.box('trim',(.863,y1-.03,.836),(.443,.132,.196),.016)
        for x,tile in ((.775,'redribs'),(.95,'amber')):
            c.bowl(np.array([x,y1+.044,.837]),.074,(0,1,0),lens=tile)
        b.mirror(n)
        b.box('trim',(0,y1-.046,.754),(.615,.085,.29),.012)
        c.plate(plate,y1+.006,.784,front=False)
        b.tube('steel',[(-.58,.5,.55),(-.58,2.19,.55),(-.538,axle,.719),(-.582,y1-.19,.596)],.042)
        c.pipe(-.582,.596,.048,y1+.03)
    g=dict(z=(1.533,2.011),side=[[(.143,0),(.274,1),(.4805-BAR,1),(.4805-BAR,0)],[(.4805+BAR,0),(.4805+BAR,1),(.995,1),(.995,0)]],
           outline=[(.143,0),(.274,1),(.995,1),(.995,0)],post=.48,round=[[.03,.03,.006,.006],[.006,.006,.03,.03]],split=None,post_tile='paint',
           front=(.794,.701,.09,.616,.057),rear=(.553,.539,.2,.549,.038),
           cabin=dict(rows=(.793,),back=1.12,dash=.106,wheel=(.459,.394)))
    k.update(tyre=(.478,.239,.27),rims='truck',arch=.546,arches=1,floor=.525,flare=.053,
             paint='faded',roof_edge=(.706,.701,.709),glass=g,spans=(1.08,1.79,.53),
             doors=[[('b',.076,1),('s',.069,1.23),('s',.101,.623)],[('b',1.084,1),('s',1.092,.623)],
                    [('s',.101,.623),('s',1.092,.623)]],
             bonnet=[('t',0,-1.106),('t',.478,-1.093),('t',.67,-.968),('t',.691,-.49),('b',.035,1)],
             cuts=[rectangle('f',0,.793,.566,1.264,deep('grid',.065),.052),
                   round_light(.766,.942,.113),round_light(.753,1.174,.064,'amber'),
                   rectangle('s',-.606,1.143,-.079,1.26,deep('slotted',.023),.019)],
             fit=[fittings(plate,.62,None,[(.972,1.331)],(.181,1.622,dict(size=(.096,.045,.17),foot=.146,tile='trim')),
                           yf=.124,handle='flap',handle_tile='steel',extra=(bed,))])
    return k


MODELS['FarmLorry']=(Dropside,farm)
