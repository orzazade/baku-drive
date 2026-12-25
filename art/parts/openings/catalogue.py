"""The reader's vocabulary and nominal hole sizes. A look is the final letter."""
def catalogue():
    def group(kind, w, h, colours, looks='', top='flat', role='window'):
        for frame in colours.split():
            for look in looks or ['']:
                name = kind.capitalize()+frame.capitalize()+('' if top=='flat' else top.capitalize())+look
                yield dict(part=name, of=kind, frame=frame, top=top, role=role, w=w, h=h)

    standard = 'white brown dark'
    for kind,w,h,colours in [
        ('win1',.7,1.5,standard), ('win2',1.3,1.6,standard+' green'), ('win3',1.9,1.6,standard),
        ('wintall',1.3,2.3,standard), ('wide',1.5,1.5,'dark grey'), ('small',.6,.6,'white brown'),
        ('windoor',2.,2.3,'white brown')]:
        yield from group(kind,w,h,colours,'AB')
    yield from group('cellar',.9,.55,'dark')
    yield from group('win2',1.3,2.1,standard,top='round')
    yield from group('wintall',1.3,2.6,standard,top='round')
    yield from group('win2',1.3,1.8,'white brown',top='segment')
    yield from group('win2',1.2,2.2,'brown dark',top='point')
    for k,w,h,c,t in [
        ('door',1.5,2.7,'brown green','flat'),('door',1.6,3.,'brown','round'),
        ('doorsteel',1.1,2.2,'grey brown','flat'),('doorglass',1.8,2.6,'dark','flat'),
        ('gate',2.8,2.8,'green blue brown dark','flat'),('garage',2.8,2.5,'grey','flat'),
        ('passage',3.,3.6,'dark','round'), ('passage',3.,3.6,'dark','flat')]:
        yield from group(k,w,h,c,top=t,role='door')
    yield from group('shop',2.4,2.7,'dark white brown','ABC',role='shop')
    yield from group('shop',2.4,3.2,'dark',top='round',role='shop')
    yield from group('shopdoor',1.1,2.7,'dark white',role='shop')
    yield from group('shut',2.4,2.7,'grey brown',role='shop')
    for style in ['Plain','Scroll','Fan','Belly']:
        yield dict(part='Bars'+style, of='bars', frame='dark', top='flat', role='bars', w=1.3,h=1.6)
    yield from group('blind',1.3,1.6,'white brown',role='blind')
