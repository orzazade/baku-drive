"""One-metre fronts, 15 cm left returns and separate consoles."""
from kit import *
import kit

styles={'Scroll':'iron','Plain':'iron','Fan':'iron','Baluster':'stone','Panel':'solid',
        'Plaster':'solid','White':'glazed','Brown':'glazed','Tin':'tin','Wood':'wood','Glass':'glass'}

def linen(x,y,z,w,h,code,shirt=False):
    # A folded hem and pinned shoulders. Both sides undulate with the same folds.
    m=fixed(code,'cloth')
    def point(i,j,k):
        u,v=i/12,j/4
        sleeve=shirt and i in (0,1,11,12)
        return (x+(u-.5)*w*(1+.055*v),
                y-h*v*(.36 if sleeve else 1)+.017*sin(8*u)*v-.017*sin(pi*u),
                z+.016*sin(19*u+.83*v)+v*v*.047+.004*k)
    for i in range(12):
        for j in range(4):
            for k in (0,1):
                q=[point(i,j,k),point(i,j+1,k),point(i+1,j+1,k),point(i+1,j,k)]
                face(m if j!=3 else shade(m,.87),q if k else q[::-1])
        for j in (0,4):
            q=[point(i,j,0),point(i,j,1),point(i+1,j,1),point(i+1,j,0)]
            face(m,q if not j else q[::-1])
    for i in (0,12):
        for j in range(4):
            q=[point(i,j,0),point(i,j+1,0),point(i,j+1,1),point(i,j,1)]
            face(m,q if not i else q[::-1])
    for s in (-1,1):
        box(fixed('b99562'),x+s*w*.32,y-.046,z+.027,.017,.078,.055)

def railing(style,side=False,variant=0):
    def bar(m,y,z,h,d):
        box(m,0,y,z,1,h,d,'lr')
    def pickets(n):
        return [(i+.5)/n-.5 for i in range(n)]
    if style in ('Plain','Scroll','Fan'):
        z=.789 if style=='Fan' else .834
        for y,h,d in [(.226,.032,.037),(1.055,.028,.038),(1.165,.036,.06),(1.201,.013,.05)]:
            bar(iron,y,z+d/2,h,d)
        for x in pickets(2):
            box(iron,x,.15,z+.017,.034,1.02,.034)
            for y in (.177,.996,1.111):
                lathe(iron,x,z,[(y,.035),(y+.011,.04),(y+.026,.028),(y+.041,.028)],8)
        if style=='Plain':
            for x in pickets(8):
                line(iron,(x,.254,z),(x,1.167,z),.011,8)
                lathe(iron,x,z,[(.73,.013),(.768,.023),(.794,.021),(.806,.013)],6)
        if style=='Fan':
            for x in pickets(8):
                tube(iron,[(x,.252,z),(x,.36,.855),(x,.5,.886),(x,.61,.871),
                           (x,.91,z),(x,1.17,z)],.012,6)
            for s in (-1,1):
                for x in (-.25,0,.25):
                    tube(iron,[(x,.323,.84),(x+s*.093,.51,.88),(x+s*.096,.634,.856),
                               (x,.933,z)],.011,5)
        if style=='Scroll':
            for x in (-.25,.25):
                for s in (-1,1):
                    # Paired C scrolls, with rolled tips and a diamond boss.
                    for signum in (-1,1):
                        pts=[(x+s*.021,.656,z+.002),(x+s*.18,.656+.109*signum,z+.002)]
                        for j in range(19):
                            a=-.78+j*.349
                            r=.125-.0054*j
                            pts.append((x+s*(.116+r*cos(a)),.656+signum*(.267+r*sin(a)),z+.002))
                        tube(iron,pts,.011,5)
                    tube(iron,[(x,.485,z+.021),(x+s*.089,.656,z+.021),(x,.827,z+.021)],.013,4)
                line(iron,(x,.656,z+.009),(x,.656,z+.044),.042,8)
            for x in pickets(8):
                line(iron,(x,1.077,z),(x,1.17,z),.01)
    if style in ('Baluster','Wood'):
        wood=style=='Wood'
        m=paint if wood else stone
        bar(m,.15,.875,.1,.111)
        bar(m,.24,.882,.036,.125)
        for x in pickets(5 if wood else 4):
            lathe(m,x,.818,[(.268,.059),(.307,.057),(.32,.069),(.342,.069),(.36,.05),
                            (.42,.073),(.49,.079),(.536,.071),(.59,.056),(.74,.034),
                            (.878,.029),(.936,.038),(.954,.054),(.967,.054),(.99,.04),
                            (1.021,.057),(1.04,.057)],8 if wood else 12)
        for y,h,d in [(1.03,.028,.111),(1.058,.061,.128),(1.119,.03,.144),(1.149,.021,.12)]:
            bar(m,y,.818+d/2,h,d)
        if wood:
            for y,h,d in [(2.546,.093,.11),(2.639,.028,.146),(2.667,.047,.133)]:
                bar(m,y,.818+d/2,h,d)
            for x in pickets(8):
                box(paint,x,2.608,.895,.058,.046,.086)
            for s in (-1,1):
                x=s*.473
                box(paint,x,.155,.858,.054,2.415,.08, 'l' if s<0 else 'r')
                for y in (.28,1.17,2.027,2.107,2.449):
                    box(shade(paint,.77),s*.464,y,.879,.072,.044,.122,'l' if s<0 else 'r')
                arch=[]
                for j in range(17):
                    a=j*pi/32
                    arch.append((s*.454*cos(a),2.11+.424*sin(a),.818))
                # Stopped at the lintel. A row of pierced spandrel rosettes follows the arc.
                tube(paint,arch,.037,7,'a')
                for i in range(4):
                    a=.2+i*.23
                    X=s*.417*cos(a)
                    bottom=2.128+.422*sin(a+.21)
                    if bottom<2.529: box(paint,X,bottom,.839,.026,2.56-bottom,.042)
                for y,r in [(2.422,.063),(2.291,.032)]:
                    x=s*(.378 if r>.04 else .409)
                    tube(paint,[(x+r*cos(j*pi/8),y+r*sin(j*pi/8),.85) for j in range(17)],.012,5)
    if style in ('Panel','Plaster','White','Brown','Tin'):
        tin=style=='Tin'
        bar(stone,.16,.839 if tin else .866,.885,.083)
        if tin: bar(shade(iron,.63),.166,.845,.872,.009)
        if tin:
            for x in pickets(16):
                # Trapezoidal pressed ribs with a weathered folded edge.
                for y in (.267,.934):
                    line(steel,(x,y,.862),(x,y,.879),.009,6)
                box(iron,x,.172,.867,.024,.87,.029)
            bar(iron,1.045,.881,.055,.095)
            bar(iron,.175,.878,.037,.089)
            bar(iron,2.514,.842,.062,.079)
            if not side:
                box(iron,0,1.092,.813,.039,1.443,.04)
                bar(black,2.247,.818,.009,.009)
                for x,w,h,col,shirt in ([(-.216,.452,.667,'ccd4d2',True),(.248,.321,.818,'6c8998',False)] if not variant
                    else [(-.299,.273,.65,'d6ad80',False),(.108,.465,.574,'99493c',True),(.391,.104,.366,'e6deca',False)]):
                    linen(x,2.251,.813,w,h,col,shirt)
        if style in ('Panel','Plaster'):
            bar(stone,1.045,.883,.074,.124)
            bar(shade(stone,.74),1.119,.89,.023,.141)
            if style=='Panel':
                # Narrow cast flutes and inset rail on a prefabricated panel.
                bar(iron,1.211,.846,.033,.047)
                for x in (-.333,0,.333):
                    line(iron,(x,1.14,.824),(x,1.216,.824),.016,10)
                for x in pickets(20):
                    line(shade(stone,.92),(x,.225,.866),(x,1.005,.866),.012,7)
            else:
                for y,h in [(.217,.048),(.961,.045),(1.006,.018)]:
                    bar(stone,y,.888,h,.041)
                for x in pickets(6):
                    lathe(stone,x,.86,[(.258,.023),(.276,.032),(.302,.032),(.327,.023),
                                          (.896,.023),(.923,.032),(.944,.032),(.966,.021)],8)
        if style in ('White','Brown'):
            brown=style=='Brown'
            m=fixed('7b4a32','wood') if brown else white
            glass=finish('Window',tile='blind' if variant else 'net')
            bar(m,1.045,.892,.056,.126)
            bar(m,1.101,.858,1.474,.061)
            for y,h in [(1.112,.039),(2.162,.046),(2.512,.052)]:
                bar(m,y,.876,h,.052)
            for x in pickets(3 if brown else 2):
                w=1/(3 if brown else 2)
                for y,h in [(1.156,.999),(2.213,.292)]:
                    box(black,x,y,.861,w-.045,h,.012)
                    box(glass,x,y+.009,.864,w-.064,h-.018,.007,'f')
                    for a in (y+.006,y+h-.006):
                        line(m,(x-w/2+.015,a,.869),(x+w/2-.015,a,.869),.008,7)
                    for s in (-1,1):
                        X=x+s*(w/2-.03)
                        line(m,(X,y,.868),(X,y+h,.868),.006,6)
                    l,r=x-w/2+.032,x+w/2-.032
                    u,v=x+.5-w/2,x+.5+w/2
                    low,high=(1,.25) if y<2 else (.24,0)
                    face(glass,[(l,y+.009,.864),(r,y+.009,.864),(r,y+h-.009,.864),(l,y+h-.009,.864)],
                         [(u,low),(v,low),(v,high),(u,high)])
                    for s in (-1,1):
                        box(m,x+s*(w/2-.016),y,.873,.026,h,.02)
                for y in (1.18,2.045):
                    box(m,x-w/2+.029,y,.884,.018,.073,.029)
                box(m,x+w/2-.034,1.572,.894,.016,.118,.027)
            if brown:
                for x in pickets(10):
                    box(m,x,.222,.875,.092,.802,.017)
    if style=='Glass':
        bar(iron,.17,.851,.094,.077)
        bar(iron,1.202,.845,.041,.069)
        for x in pickets(2):
            box(finish('Window',tile='sky'),x,.273,.825,.476,.909,.014)
            for s in (-1,1):
                for y in (.341,1.091):
                    line(iron,(x+s*.212,y,.763),(x+s*.212,y,.841),.023,12)
                    line(black,(x+s*.212,y,.84),(x+s*.212,y,.847),.011,8)
            box(iron,x,.153,.841,.034,1.071,.078)
            for y in (.31,1.064):
                box(iron,x,y,.791,.465,.039,.034)

def balcony(style,end=False,variant=0):
    start()
    m=paint if style=='Wood' else stone
    w=.15 if end else 1
    def strip(k,y,z,h,d):
        box(k,0,y,z,w,h,d,'r' if end else 'lr')
    strip(shade(stone,.81),0,.849,.054,.849)
    strip(m,.054,.881,.065,.881)
    strip(stone,.119,.9,.041,.9)
    strip(shade(m,.67),.059,.887,.012,.017)
    tall=style in ('Tin','White','Brown','Wood')
    if tall:
        top=2.8 if style=='Wood' else 2.7
        strip(m,top-.13,.856,.093,.856)
        strip(iron,top-.037,.9,.037,.9)
        strip(shade(iron,.68),top-.083,.891,.049,.045)
    if not end:
        railing(style,False,variant)
    else:
        # Turn the same pattern through 90 degrees. The outer corner pier
        # closes all front runs and hides the stopped ends of the side rail.
        begin=len(kit.faces)
        railing(style,True,variant)
        redirect(begin,lambda x,y,z: ((.82-z)*.89,y,(x+.5)*.778))
        pier={'Scroll':iron,'Plain':iron,'Fan':iron,'Tin':iron,'Glass':iron,
              'Wood':paint,'White':white,'Brown':fixed('7b4a32','wood')}.get(style,stone)
        h=max(q[1] for _,poly,_ in kit.faces for q in poly)
        if tall: h=2.67 if style=='Wood' else 2.57
        box(pier,0,.16,.898,.15,h-.16,.149)
        for y in (.195,h-.094):
            box(shade(pier,.74),0,y,.9,.146,.052,.156)
        if style=='Tin': box(iron,0,1.086,.051,.047,1.483,.051)
    prefix='Bal'+style+('B' if variant else '')
    finish_part(prefix+('End' if end else 'Mid'),styles[style],'end' if end else 'metre')

def console(style):
    start()
    if style in ('Scroll','Baluster'):
        # Carved volute with a scalloped leaf down the centre and beaded cheeks.
        box(stone,0,0,.097,.233,.62,.097)
        box(stone,0,.621,.77,.302,.081,.77)
        box(stone,0,.585,.729,.277,.037,.729)
        for j in range(19):
            t=j/18
            z=.078+.534*t
            y=.065+.39*(t**.45)
            if j:
                profile(stone,0,.216,[(last,prev),(.604,prev),(.604,z),(y,z)])
            last,prev=y,z
        for s in (-1,1):
            pts=[]
            for j in range(40):
                a=-1.2+j*.245
                r=.149-.0033*j
                pts.append((s*.115,.457+r*sin(a),.575+r*cos(a)))
            tube(stone,pts,.018,7)
            line(stone,(s*.104,.466,.562),(s*.137,.466,.562),.042,12)
            for j in range(4):
                tube(stone,[(s*(.026+.021*j),.039+.347*t**.48,.086+.435*t) for t in [i/11 for i in range(12)]],.017,6)
    else:
        box(iron,0,0,.041,.089,.624,.041)
        box(iron,0,.578,.78,.087,.046,.78)
        tube(iron,[(0,.05,.031),(0,.491,.646),(0,.585,.729)],.024,8)
        for s in (-1,1):
            pts=[]
            for j in range(29):
                a=.93+j*.253
                r=.132-j*.0038
                pts.append((0,.409+s*(.035+r*sin(a)),.31+s*(.144+r*cos(a))))
            tube(iron,pts,.014,6)
            line(iron,(0,.41,.31),(0,.409+s*.141,.31+s*.219),.016)
        for y in (.065,.543):
            line(iron,(0,y,.033),(0,y,.062),.023,8)
    finish_part('Bal'+style+'Foot',styles[style],'foot')

def build():
    for style in styles:
        balcony(style)
        if style in ('White','Brown','Tin'): balcony(style,variant=1)
        balcony(style,True)
        if style in ('Scroll','Plain','Fan','Baluster'): console(style)
