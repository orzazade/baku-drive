"""Street fleet hardware. All offsets are from the car's own skin or glass."""
import numpy as np
from shapes import basis_from


def rear_glass(c, wiper):
    b = c.bag
    x0, x1, lower, upper = c.screens['rear']
    # The brake light sits inside the glass just below the roof moulding.
    p, normal, _, _ = c.spot(c.cab, c.rear_at(0, upper-.032))
    b.put(p - normal*.032, basis_from(normal))
    b.box('trim', (0,0,-.011), (.311,.04,.044), .009)
    b.box('redled', (0,0,.012), (.272,.022,.008), .003)
    b.put()
    if not wiper: return
    x = np.linspace(.018, min(x0*.91, .54), 13)
    q = c.rear_at(x, lower+np.linspace(.062,.083,len(x)))
    P,N = c.cab.at(*q.T), c.cab.normal(*q.T)
    b.sweep('rubber', P+N*.006, [(-.006,0),(.006,0),(.004,.009),(-.004,.009)], N)
    b.sweep('trim', P+N*.016, [(-.008,-.003),(.008,-.003),(.006,.005),(-.006,.005)], N)
    pivot, n, _, _ = c.spot(c.cab,c.rear_at(.012,lower-.012))
    b.put(pivot,basis_from(n))
    b.turned('trim',[(.025,-.012),(.027,.026),(.015,.036),(0,.036)],16)
    b.put()
    b.tube('trim',[pivot+n*.029,P[2]+N[2]*.034,P[6]+N[6]*.024],.011,8)


def release(c, x, z, tile='satin'):
    b=c.bag
    p,n=c.on('r',x,z)
    b.put(p,basis_from(n))
    b.box('rubber',(0,0,.004),(.206,.058,.021),.010)
    b.box(tile,(0,.016,.017),(.192,.029,.037),.012)
    for side in (-1,1):
        b.box('white',(side*.062,-.001,.018),(.032,.007,.012),.002)
    b.put()


def instrument(c):
    b = c.bag
    layout = c.k['glass'].get('cabin',{})
    y,z = layout.get('dash',-.75), c.k['glass']['z'][0]-.036
    police = c.name.startswith('Police')
    b.box('trim',(0,y,z),(.205,.108,.114),.014)
    b.box('lcd',(0,y+.056,z),(.162,.007,.071),.003)
    for i in range(4):
        b.box('satin',(-.061+.038*i,y+.06,z-.045),(.023,.008,.009),.002)
    if police:
        b.tube('trim',[(.094,y,z),(.131,y+.137,z-.046),(.128,y+.18,z-.111)],.006)
        b.box('rubber',(.128,y+.185,z-.125),(.047,.036,.093),.012)
    if c.name=='LondonTaxi':
        w=c.k['house']['belt']-.114
        b.box('sideglass',(0,.247,1.244),(2*w,.012,.597),.005)
        for height in (.953,1.532): b.box('trim',(0,.247,height),(2*w,.043,.037),.009)
        for x in (-w,0,w): b.box('trim',(x,.247,1.244),(.028,.034,.614),.009)


def street(c):
    name,b=c.name,c.bag
    # Pressed opening at the bottom of the windscreen, with a short blank section for the chassis number.
    if name in ('ModernSaloon','PoliceSaloon','ExecutiveSaloon','SmallSaloon','BudgetSaloon','Crossover','PoliceCrossover'):
        n=len(b.items)
        for slot in np.linspace(.125,.437,14):
            p,N,_,_=c.spot(c.cab,c.front_at(slot,.038))
            b.put(p,basis_from(N))
            b.box('gap',(0,0,.002),(.009,.026,.005),.002)
            b.put()
        b.mirror(n)
        if name in ('ModernSaloon','SmallSaloon','ExecutiveSaloon'):
            c.strip([('s',c.ya+.439,.262),('s',0,.251),('s',c.yb-.462,.277)],'satin',.013,.009)
    if name in ('ModernSaloon','PoliceSaloon','SmallSaloon','ExecutiveSaloon','BudgetSaloon','BigSaloon'):
        if name!='PoliceSaloon':
            level = dict(ModernSaloon=.929,SmallSaloon=.927,ExecutiveSaloon=.844,BudgetSaloon=.898,BigSaloon=.801)[name]
            release(c,0,level,'chrome' if name in ('ModernSaloon','ExecutiveSaloon') else 'trim')
        low = .391 if name in ('ModernSaloon','PoliceSaloon') else .379
        c.strip([('r',.463,low),('r',.62,low+.013),('r',c.w*.796,low+.028)],'redribs',.026,.007)
        if name in ('ExecutiveSaloon','ModernSaloon','PoliceSaloon'):
            c.strip([('r',.0002,low-.038),('r',.429,low-.038),('r',.623,low-.01)],'satin',.012,.009)
        elif name=='BudgetSaloon':
            c.strip([('r',.0002,.46),('r',.58,.461),('s',c.y1-.372,.491)],'clad',.052,.012)
        elif name=='SmallSaloon':
            c.strip([('s',-.62,.311),('s',.173,.305),('s',.819,.353)],'TINT',.031,.012)
    if name in ('Crossover','PoliceCrossover','SmallCrossover','Hatchback','CityHatch',
                'FamilyVan','BigOffroader','Offroader','Van','WhiteTaxi','LondonTaxi',
                'SovietEstate','SovietOffroader'):
        if name=='Offroader': release(c,.512,1.004,'trim')
        elif name=='PoliceCrossover': release(c,.39,.796,'trim')
        else:
            level=dict(Crossover=.892,SmallCrossover=.849,Hatchback=.812,CityHatch=.804,
                       FamilyVan=.865,BigOffroader=1.016,Van=.854,WhiteTaxi=.873,LondonTaxi=.812,
                       SovietEstate=.772,SovietOffroader=.823)[name]
            release(c,0,level,'trim' if name in ('Van','CityHatch','SovietEstate','SovietOffroader') else 'satin')
    if 'rear' in c.screens and name not in ('CityBus','Pickup','SovietSaloon','SovietSaloonOld'):
        rear_glass(c, name not in ('ModernSaloon','PoliceSaloon','SmallSaloon','ExecutiveSaloon','BudgetSaloon','BigSaloon'))
    if name in ('PoliceCrossover','PoliceSaloon','WhiteTaxi','LondonTaxi'): instrument(c)
    if name in ('Van','DeliveryVan','SmallLorry'):
        low,high,width=dict(Van=(.66,.740,.398),DeliveryVan=(.765,.866,.451),
                            SmallLorry=(.717,.783,.426))[name]
        c.slats(0,low,high,width,3,'satin',.018,.009)
        c.strip([('f',.0002,high+.028),('f',width-.021,high+.014),
                 ('f',width+.028,high+.003)],'chrome',.015,.008)
    if name=='Pickup':
        release(c,0,1.002,'trim')
        c.strip([('r',.0002,.721),('r',.62,.721)],'satin',.014,.007)
    if name=='DeliveryVan':
        release(c,.164,1.055,'trim')
    if name=='SmallLorry':
        c.pipe(-.56,.37,.031,4.305)
        b.box('steel',(-.56,3.88,.41),(.151,.44,.125),.034)
        b.tube('steel',[(-.56,3.69,.41),(-.56,3.47,.435),(-.4,3.41,.534)],.029,10)
    if name=='CityHatch':
        from skin import oval
        loop=oval((.50,.675),.109,.096,40,0,2.2)
        c.strip([('f',*v) for v in loop],'satin',.014,.011,bend=False,closed=True)
        c.strip([('s',c.ya+.375,.526),('s',.04,.518),('s',c.yb-.373,.552)],'clad',.049,.012)
        c.strip([('f',.0002,.671),('f',.246,.669),('f',.317,.659)],'satin',.012,.007)
    if name=='LondonTaxi':
        from classics import ring
        ring(c,.60,.715,.099)
        c.strip([('f',.0002,.343),('f',.665,.346),('s',-1.879,.37)],'trim',.121,.029)
        c.strip([('f',.29,.403),('f',.655,.406),('s',-1.879,.43)],'chrome',.011,.018)
    if name=='WhiteTaxi':
        c.strip([('r',.0002,.959),('r',.44,.959),('r',.55,.95)],'satin',.022,.009)
    if name=='BigOffroader':
        c.strip([('r',.0003,1.068),('r',.305,1.064),('r',.58,1.052)],'chrome',.032,.014)
    if name=='SmallCrossover':
        c.strip([('r',.0003,.955),('r',.28,.955),('r',.538,.943)],'piano',.064,.011)
        c.strip([('f',.552,.738),('f',.717,.753),('f',.748,.714)],'trim',.017,.012)
    if name=='Hatchback':
        c.strip([('f',.455,.70),('f',.634,.749),('s',-1.77,.77)],'drl',.012,.007,lift=-.009)
    if name in ('Offroader','Pickup','FamilyVan'):
        y,level,corner = dict(Offroader=(-2.02,.875,.785),Pickup=(-2.34,.845,.794),
                              FamilyVan=(-1.98,.79,.747))[name]
        c.strip([('f',corner,level-.043),('f',corner+.023,level+.02),('s',y,level+.056)],
                'amber',.036,.012,lift=-.012)
        if name=='Offroader':
            c.strip([('f',.487,.941),('f',.686,.949),('f',.77,.949)],'chrome',.013,.009,lift=-.007)
    if name in ('Offroader','Pickup','WhiteTaxi','CityBus'):
        x,z,r=dict(Offroader=(-.578,.341,.032),Pickup=(-.639,.342,.037),
                   WhiteTaxi=(-.51,.228,.022),CityBus=(-.76,.284,.052))[name]
        c.pipe(x,z,r,c.y1+.008)
        b.tube('steel',[(x,c.y1-.19,z),(x,c.y1-.37,z+.025),(x,c.y1-.413,z+.142)],r*.89,12)


def pressing(c):
    """Broad concave door section, rounded arch shoulders and paired bonnet ridges."""
    long = c.name in ('ModernSaloon','ExecutiveSaloon','PoliceSaloon')
    suv = c.name in ('Crossover','PoliceCrossover','SmallCrossover','BigOffroader')
    def curve(P):
        x,y,z = P.T
        edge = np.clip((x/c.w-.52)/.37,0,1)
        edge *= edge*(3-2*edge)
        back = np.exp(-((y-c.yb)/.658)**2)
        front = np.exp(-((y-c.ya)/.588)**2)
        span = np.clip(1-(y/(c.yb+.196))**2,0,1)
        waist = .61+.047*y+(.128 if suv else 0)
        # Keep the belt edge fixed so that it meets the glazing.
        x += edge*((front+back)*.016*np.exp(-((z-waist-.15)/.195)**2)
                   - (.031 if long else .024)*span**2*np.exp(-((z-waist)/.186)**2))
        top = np.clip((z-c.top(y)+.126)/.12,0,1)
        hood = np.exp(-((y-c.ya-.018)/.559)**4)*top**2
        ridge = .484+.158*(y-c.ya)
        z += hood*(.021*np.exp(-((x-ridge)/.088)**2)-.008*np.exp(-((x-ridge+.123)/.106)**2))
        return P
    return curve
