"""Air conditioning, dishes, services, lights, memorial, flag and laundry."""
from kit import *
import kit
from balcony import linen

def cooler(y,old):
    coat=fixed('cfbd91') if old else white
    rim=fixed('937d5e') if old else steel
    box(coat,0,y+.041,.432,.864,.573,.366)
    box(rim,0,y+.022,.438,.87,.03,.377)
    box(coat,0,y+.609,.441,.878,.026,.389)
    # Fan well, blades, wire guard and stamped grille.
    x,h=-.133,y+.328
    line(black,(x,h,.43),(x,h,.439),.253,24)
    for j in range(7):
        a=j*tau/7
        tube(rim,[(x+r*cos(a+r*2),h+r*sin(a+r*2),.446) for r in (.036,.14,.203)], [.022,.048,.027],4)
    for r in (.068,.15,.232):
        tube(rim,[(x+r*cos(j*pi/10),h+r*sin(j*pi/10),.49) for j in range(21)],.005,3,'')
    for j in range(8):
        a=j*pi/4
        line(coat,(x,h,.495),(x+.255*cos(a),h+.255*sin(a),.482),.005,4)
    line(coat,(x,h,.465),(x,h,.505),.048,16)
    for j in range(11):
        box(rim,.28,y+.103+.037*j,.439,.203,.015,.009)
    for j in range(7):
        box(rim,-.433,y+.106+.059*j,.364,.008,.021,.231)
    box(rim,.28,y+.524,.444,.204,.049,.016)
    tube(rim,[(.41,y+.165,.245),(.475,y+.165,.245),(.496,y+.142,.184),(.496,y+.108,.065),(.496,y+.114,0)],.017,7)
    for x in (-.314,.314):
        box(black,x,y,.441,.056,.032,.441)
        box(black,x,y-.218,.031,.056,.503,.031)
        line(rim,(x,y-.2,.018),(x,y+.009,.335),.017)
        for z in (.107,.365):
            line(black,(x,y+.015,z),(x,y+.057,z),.016,8)

def cooling():
    for key in ('New','Old','Pair'):
        start()
        old=key=='Old'
        y=.45 if old else .218
        if old:
            for i in range(15):
                h=.262+.188*cos(7*i)
                box(fixed('9a8068' if i%2 else 'b09676','stone'),(i-7)*.022,.45-h,.002,.022,h,.002)
        cooler(y,old)
        if key=='Pair':
            cooler(y+.838,False)
            for x in (-.315,.315):
                box(black,x,0,.049,.061,1.464,.049)
        # Centre the asymmetric refrigerant elbow in the declared bounding box.
        centre=(max(p[0] for _,poly,_ in kit.faces for p in poly)+min(p[0] for _,poly,_ in kit.faces for p in poly))/2
        redirect(0,lambda x,y,z:(x-centre,y,z))
        finish_part('Cooler'+key,'cooler')

def dish(r):
    start()
    box(black,0,0,.034,.138,.286,.034)
    tube(steel,[(0,.102,.018),(0,.102,.316),(0,r+.123,.316)],.029,10)
    # Spun parabolic shell, rolled rim and low-noise block on its arm.
    def p(j,t,back=0):
        a=j*tau/32
        u,v=r*t*cos(a),r*t*sin(a)
        return (u,r+.101+.951*v,.366-.308*v+r*.16*t*t-back)
    for j in range(32):
        for b in (0,.02):
            for k in range(4):
                f=[p(j,k/4,b),p(j,(k+1)/4,b),p(j+1,(k+1)/4,b)]
                if k: f.append(p(j+1,k/4,b))
                face(steel if b else white,f[::-1] if b else f)
        face(steel,[p(j,1),p(j,1,.02),p(j+1,1,.02),p(j+1,1)])
    tube(steel,[(0,.138,.316),(0,.112,.5+r*.55),(0,r+.028,.382+r*1.2)],.019)
    line(black,(0,r+.026,.355+r*1.2),(0,r+.056,.452+r*1.2),.039,10)
    line(white,(0,r+.056,.35+r*1.2),(0,r+.056,.382+r*1.2),.043,10)
    finish_part('DishSmall' if r==.3 else 'DishLarge','dish')

def services():
    gas=fixed('edb62c')
    for up in (False,True):
        start()
        def pt(t): return (0,t,.108) if up else (t,.084,.108)
        line(gas,pt(0 if up else -.5),pt(1 if up else .5),.033,16,'')
        for t in (-.31,.31):
            t+=.5 if up else 0
            x,y,z=pt(t)
            line(black,pt(t-.018),pt(t+.018),.042,12)
            box(black,x,y-(.02 if up else .084),.08,.084 if up else .039,.04 if up else .099,.08)
            line(steel,(x,y,.14),(x,y,.158),.012,6)
        finish_part('GasDown' if up else 'Gas','gas')
    start()
    tube(gas,[(-.146,.033,.108)]+[(-.121+.242*sin(i*pi/24),.275-.242*cos(i*pi/24),.108) for i in range(13)]+[(.121,.324,.108)],.033,16,'')
    box(black,0,.034,.081,.044,.064,.081)
    redirect(0,lambda x,y,z:(x-.004,y,z))
    finish_part('GasBend','gas')
    start()
    for j in range(4):
        tube(black if j!=2 else fixed('66594b'),[(i/24-.5,.216-(.102+.027*j)*(sin(pi*i/24)**2 if 2<i<22 else 0),.05+j*.018) for i in range(25)],.009,5,'')
    for x in (-.443,.443):
        box(steel,x,.163,.117,.026,.099,.117)
    start_y=min(p[1] for _,poly,_ in kit.faces for p in poly)
    redirect(0,lambda x,y,z:(x,y-start_y,z))
    finish_part('Cables','cables')
    start()
    line(iron,(0,0,.099),(0,1,.099),.054,20,'')
    for y,r,h in [(.825,.061,.132),(.808,.065,.017),(.948,.066,.018),(.35,.063,.036)]:
        line(iron,(0,y,.099),(0,y+h,.099),r,20)
    box(iron,0,.336,.076,.056,.061,.076)
    for x in (-.069,.069):
        box(iron,x,.347,.113,.028,.04,.045)
        line(steel,(x,.368,.104),(x,.368,.13),.011,6)
    finish_part('Pipe','pipe','metre')
    start()
    funnel=[(0,.054),(.076,.054),(.091,.071),(.103,.071),(.235,.098),(.276,.098),(.29,.099)]
    tube(iron,[(0,y,.099) for y,r in funnel],[r for y,r in funnel],20,'b')
    box(iron,0,.219,.204,.246,.084,.204)
    box(iron,0,.294,.213,.263,.021,.213)
    finish_part('PipeTop','pipe','end')
    start()
    tube(iron,[(0,.337,.099),(0,.244,.099),(0,.165,.108),(0,.117,.167),
               (0,.081,.263),(0,.054,.376)],.054,16,'')
    line(iron,(0,.269,.099),(0,.313,.099),.063,16)
    box(iron,0,.26,.071,.073,.061,.071)
    # Cut the outlet square and roll its open rim.
    line(iron,(0,.054,.369),(0,.054,.399),.054,16,'')
    line(black,(0,.054,.345),(0,.054,.362),.05,16)
    base=min(p[1] for _,poly,_ in kit.faces for p in poly)
    redirect(0,lambda x,y,z:(x,y-base,z))
    finish_part('PipeFoot','pipe','foot')

def lights():
    glass=finish('GlowLamp','f8e7c0')
    start()
    box(black,0,0,.042,.138,.361,.042)
    tube(black,[(0,.309,.02),(0,.485,.16),(0,.534,.332),(0,.502,.526),(0,.423,.61)],.024,8)
    tube(black,[(0,.065,.026),(0,.358,.316),(0,.397,.3),(0,.416,.255),(0,.366,.218)],.017,7)
    lathe(black,0,.604,[(.016,.024),(.047,.044),(.089,.048),(.12,.112),(.143,.112)],8)
    lathe(glass,0,.604,[(.133,.091),(.362,.138)],8)
    lathe(black,0,.604,[(.351,.151),(.379,.154),(.436,.05),(.448,.038)],8)
    for j in range(8):
        a=j*pi/4
        line(black,(.095*cos(a),.121,.604+.095*sin(a)),(.14*cos(a),.363,.604+.14*sin(a)),.008,7)
    finish_part('LampLantern','lamp')
    start()
    box(black,0,0,.052,.127,.274,.052)
    tube(black,[(0,.162,.03),(0,.334,.183),(0,.348,.39),(0,.312,.46)],.024,10)
    lathe(black,0,.46,[(.175,.186),(.198,.186),(.244,.119),(.304,.076),(.317,.05)],20)
    lathe(glass,0,.46,[(.102,.045),(.118,.101),(.151,.137),(.175,.146)],20)
    for j in range(6):
        a=j*pi/3
        line(steel,(.145*cos(a),.173,.46+.145*sin(a)),(.055*cos(a),.099,.46+.055*sin(a)),.005,6)
    finish_part('LampShade','lamp')

def flag():
    start()
    box(steel,0,0,.057,.127,.217,.057)
    line(steel,(0,.089,.022),(0,1.144,1.143),.019,12)
    line(brass,(0,1.139,1.134),(0,1.189,1.19),.031,12)
    m=fixed('ffffff','flag')
    def p(u,v,k):
        return (1.224*u+.018*sin(v*7)*u,.992-.426*v-.27*u+.05*u*sin(10*u+v*2)+.097,
                1.091-.452*v+.114*sin(10*u-v)*u+.004*k)
    for i in range(24):
        for j in range(10):
            uv=[(i/24,j/10),(i/24,(j+1)/10),((i+1)/24,(j+1)/10),((i+1)/24,j/10)]
            for k in (0,1):
                t=uv if k else uv[::-1]
                face(m,[p(u,v,k) for u,v in t],t)
    centre=(max(p[0] for _,poly,_ in kit.faces for p in poly)-.0635)/2
    redirect(0,lambda x,y,z:(x-centre,y,z))
    finish_part('Flag','flag')

def small():
    start()
    box(steel,0,.235,.187,.453,.61,.187)
    box(fixed('91918a'),0,.258,.204,.432,.552,.026)
    box(black,0,.562,.213,.265,.154,.022)
    box(fixed('62787f'),0,.575,.215,.241,.123,.009)
    for x in (-.097,0,.097):
        box(black,x,.599,.222,.039,.073,.009)
        tube(black,[(x,.244,.083),(x,.098,.089),(x*.65,.045,.076),(x*.44,.032,.036),(x*.44,.032,0)],.014,7)
    for y in (.33,.69):
        box(steel,-.205,y,.219,.032,.075,.041)
    box(black,.165,.437,.224,.036,.069,.039)
    box(steel,0,0,.06,.182,.086,.06)
    finish_part('Meter','meter')
    start()
    box(black,0,0,.055,.129,.189,.055)
    tube(steel,[(0,.087,.03),(0,.088,.223),(0,.214,.275)],.028,10)
    line(white,(0,.282,.162),(0,.218,.526),.085,16)
    line(black,(0,.218,.515),(0,.212,.55),.077,16)
    line(fixed('334550'),(0,.211,.548),(0,.209,.564),.045,16)
    box(white,0,.339,.579,.191,.024,.395)
    tube(black,[(0,.114,.02),(.057,.074,.116),(.066,.069,.209),(0,.23,.206)],.009)
    finish_part('Camera','camera')
    start()
    marble=fixed('565354','stone')
    box(marble,0,0,.047,.576,.76,.047)
    box(shade(marble,.68),0,.022,.063,.532,.716,.022)
    for x in (-.243,.243):
        for y in (.052,.708):
            line(brass,(x,y,.062),(x,y,.078),.011,10)
    for s in (-1,1):
        path=[(s*.171*sin(j*.154),.412-.171*cos(j*.154),.069) for j in range(17)]
        tube(brass,path,.006,5)
        for j,(x,y,z) in enumerate(path[:-1]):
            for k in (-1,1):
                a=j*.154+k*.703
                tube(brass,[(x+s*t*cos(a),y+t*sin(a),z+.003+.004*sin(t*54)) for t in (0,.027,.056)],
                     [.002,.013,.001],5)
    for y,w in ((.123,.242),(.151,.314),(.642,.285)):
        box(brass,0,y,.071,w,.006,.01)
    finish_part('Plaque','plaque')
    start()
    for x in (-1.17,1.17):
        box(black,x,.738,.039,.06,.246,.039)
        line(steel,(x,.926,.023),(x,.926,.443),.015)
        line(black,(x,.787,.022),(x,.926,.377),.011)
    tube(black,[(i*.0975,.926-.082*(1-(i/12)**2),.421) for i in range(-12,13)],.006)
    for x,w,h,c,shirt in [(-.881,.407,.65,'e5e0ce',False),(-.36,.55,.598,'6c8fa7',True),
                           (.203,.462,.832,'b96548',False),(.786,.574,.687,'e7dccb',True)]:
        linen(x,.846+.082*(x/1.17)**2,.421,w,h,c,shirt)
    base=min(p[1] for _,poly,_ in kit.faces for p in poly)
    redirect(0,lambda x,y,z:(x,y-base,z))
    finish_part('Washing','washing')

def build():
    cooling()
    dish(.3)
    dish(.49)
    services()
    lights()
    flag()
    small()
