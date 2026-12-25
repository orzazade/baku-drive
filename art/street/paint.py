"""Original plate artwork. Run with system Python and Pillow before Blender."""
from pathlib import Path
from math import pi, sin, cos, hypot
from random import Random
import json
from PIL import Image, ImageDraw, ImageFont, ImageChops

out = Path(__file__).parent / 'target'
out.mkdir(exist_ok=True)
red, blue, white, black = '#c81e28', '#005aaa', '#f0f0ee', '#171c21'
atlas = Image.new('RGB',(2048,2048),white)
regions = {}

def tile(name, im, x, y, w, h):
    assert 8<=x and x+w<=2040 and 8<=y and y+h<=2040
    for left,top,width,height in regions.values():
        assert x+w+14<=left or left+width+14<=x or y+h+14<=top or top+height+14<=y,name
    # Extend the edge colours into the gutter for distant mip levels.
    im = im.resize((w,h),Image.Resampling.LANCZOS)
    atlas.paste(im,(x,y))
    for i in range(1,8):
        atlas.paste(im.crop((0,0,w,1)),(x,y-i))
        atlas.paste(im.crop((0,h-1,w,h)),(x,y+h+i-1))
        atlas.paste(im.crop((0,0,1,h)),(x-i,y))
        atlas.paste(im.crop((w-1,0,w,h)),(x+w+i-1,y))
    regions[name] = [x,y,w,h]

def label(im,txt,rect,ink=white):
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',240)
    l,t,r,b=font.getbbox(txt)
    m=Image.new('L',(r-l,b-t))
    ImageDraw.Draw(m).text((-l,-t),txt,255,font=font)
    x,y,w,h=rect
    im.paste(ink,(x,y,x+w,y+h),m.resize((w,h),Image.Resampling.LANCZOS))

def arrow(d,x,y,a,b,w,head):
    u,v=(a-x)/hypot(a-x,b-y),(b-y)/hypot(a-x,b-y)
    d.line((x,y,a-u*head*.75,b-v*head*.75),white,w)
    d.polygon([(a,b)]+[(a-u*head+s*v*.81*head,b-v*head-s*u*.81*head) for s in [-1,1]],white)

def walker(d,ox,oy,s):
    def path(points,w):
        d.line([(ox+s*x,oy+s*y) for x,y in points],black,int(s*w),joint='curve')
    d.ellipse((ox-68*s,oy,ox+15*s,oy+83*s),black)
    path([(0,100),(42,258)],76)
    path([(44,242),(-10,323),(-110,427)],49)
    path([(30,239),(70,337),(162,404)],48)
    path([(-2,122),(-76,205),(-151,228)],34)
    path([(4,117),(115,161),(121,257)],36)

def sign(name):
    im=Image.new('RGB',(1000,1000),white)
    d=ImageDraw.Draw(im)
    def disc(p,c):d.ellipse((p,p,999-p,999-p),c)
    def frame():
        d.rounded_rectangle((23,23,976,976),43,blue)
    if name in ('NoStopping','NoParking','NoEntry'):
        disc(9,red)
        if name=='NoEntry':d.rectangle((163,406,837,594),white)
        else:
            disc(92,blue)
            d.line((190,190,810,810),red,91)
            if name=='NoStopping':d.line((190,810,810,190),red,91)
    elif name in ('Parking','OneWay'):
        frame()
        if name=='Parking':label(im,'P',(249,134,547,732))
        else:arrow(d,500,868,500,111,207,365)
    elif name in ('Crossing','WarnCrossing','Yield'):
        if name=='Crossing':
            frame()
            d.polygon([(500,81),(943,870),(57,870)],white)
            y=772
        else:
            for p,c in [(11,red),(129,white)]:
                pts=[(500,p),(1000-p*.86,1000-p/2),(p*.86,1000-p/2)]
                if name=='Yield':pts=[(x,1000-y) for x,y in pts]
                d.polygon(pts,c)
            y=838
        if name!='Yield':
            walker(d,492,y-432,1)
            for x in range(235,800,115):
                d.polygon([(x,y),(x+70,y),(x+81,y+45),(x-16,y+45)],black)
    elif name=='Stop':
        for r,c in [(535,red),(520,white),(478,red)]:
            d.polygon([(500+r*cos(i*pi/4+pi/8),500+r*sin(i*pi/4+pi/8)) for i in range(8)],c)
        label(im,'STOP',(110,333,780,334))
    elif name=='Priority':
        for r,c in [(492,black),(468,white),(365,black),(344,'#fab914')]:
            d.polygon([(500-r,500),(500,500-r),(500+r,500),(500,500+r)],c)
    elif name=='BusStop':
        frame()
        d.rectangle((98,75,902,739),white)
        label(im,'BUS',(274,129,452,116),black)
        d.rounded_rectangle((156,269,844,597),55,black)
        for i in range(5):d.rectangle((192+132*i,309,300+132*i,425),white)
        d.rectangle((190,449,299,548),white)
        for x in (321,686):d.ellipse((x-68,525,x+68,661),black)
    else:
        disc(12,blue)
        if name=='KeepRight':arrow(d,270,265,756,751,143,305)
        elif name=='PassEither':
            for s in (-1,1):arrow(d,500,235,500+s*323,692,111,227)
        else:
            x={'Left':684,'StraightLeft':594,'StraightRight':406}.get(name,500)
            d.line((x,858,x,446),white,128)
            if name!='Left':arrow(d,x,615,x,114,128,262)
            if name!='Straight':
                side=1 if name=='StraightRight' else -1
                arrow(d,x-side*60,551 if name!='Left' else 449,(140 if side<0 else 860),551 if name!='Left' else 449,128,202)
    return im

names='NoStopping NoEntry Parking Crossing Stop StraightRight Yield Straight Priority StraightLeft OneWay NoParking Left PassEither KeepRight WarnCrossing BusStop'.split()
for i,n in enumerate(names):
    tile(n,sign(n),12+336*(i%6),12+336*(i//6),312,312)
board=Image.new('RGB',(1800,2160),blue)
d=ImageDraw.Draw(board)
d.rounded_rectangle((18,18,1781,2141),61,outline=white,width=20)
for i,(word,w) in enumerate([('Bulvar',584),('28 May',652),('İçərişəhər',947),('Hava limanı',1156)]):
    y=295+i*519
    label(board,word,(369,y-100,w,226 if i in (1,2) else 187))
    dx,dy=[(0,-85),(85,0),(-85,0),(60,-60)][i]
    arrow(d,197-dx,y-dy,197+dx,y+dy,34,83)
    if i<3:d.line((54,y+259,1745,y+259),white,5)
tile('Directions',board,12,1029,800,960)
lid=Image.new('RGB',(768,768),'#756d61')
d=ImageDraw.Draw(lid)
for i in range(-9,10):
    for j in range(-10,11):
        x,y=384+i*48+24*(j%2),384+j*42
        if hypot(x-384,y-384)<351:
            d.ellipse((x-21,y-21,x+21,y+21),'#958775')
            d.ellipse((x-20,y-20,x+20,y+19),'#443f39')
            d.ellipse((x-17,y-16,x+17,y+19),'#514d47')
tile('Tread',lid,842,1029,384,384)

# Rain tails and fine aggregate shared by powder coat, stone and galvanised metal.
rng=Random(186)
def grain(size,base,dev):
    im=Image.new('L',size)
    im.putdata([max(0,min(255,round(rng.gauss(base,dev)))) for _ in range(size[0]*size[1])])
    return im.resize((1024,1024),Image.Resampling.BICUBIC)
wear=grain((1024,1024),246,8)
for size,dev in [((93,71),7),((439,9),6),((23,18),7)]:
    wear=ImageChops.add(wear,grain(size,128,dev),offset=-128)
wear.convert('RGB').save(out/'Patina.png')
def finish():
    sheet=ImageChops.multiply(atlas,Image.blend(Image.new('L',atlas.size,255),wear.resize(atlas.size),.48).convert('RGB'))
    sheet.save(out/'Lettering.png')
    (out/'regions.json').write_text(json.dumps(regions))


# Clear areas are cut out. A pair of broad reflections, dust and the rim
# describe the sphere against both paving and sky.
glass=Image.new('RGBA',(1024,1024),(210,218,217,0))
d=ImageDraw.Draw(glass)
for x in (94,618):
    d.ellipse((x,172,x+112,647),(207,221,225,255))
    d.ellipse((x+19,159,x+128,596),(210,218,217,0))
    d.ellipse((x+34,254,x+46,310),(255,255,247,255))
    d.ellipse((x+315,348,x+327,592),(188,205,212,255))
for y,col in [(0,'#bdc8cc'),(943,'#b2a78f')]:d.rectangle((0,y,1024,y+81),col)
# Reflected skyline below the clear band. Broken uprights keep the glass readable at grazing angles.
d.rectangle((0,799,1024,988),'#abb5b5')
for i in range(38):
    x=27*i
    d.rectangle((x,rng.randrange(691,801),x+27,809),rng.choice(['#abb5b5','#bfc9c6','#9faeac']))
for x in range(0,1024,128):
    d.polygon([(x+18,140),(x+6,393),(x+12,734),(x+24,817),(x+16,381)],'#c8d7d8')
glass.save(out/'Globe.png')

# The single print atlas also serves the kiosk, bus shelter and roadside displays.
# Draw lettering and fruit at twice the final size for clean edges.
def fruit():
    im=Image.new('RGB',(800,1200),'#f2dbad')
    d=ImageDraw.Draw(im)
    d.ellipse((72,97,728,753),'#eca747')
    d.polygon([(398,413),(302,298),(403,326),(460,245),(511,342),(608,328),(522,465)],'#ac2436')
    d.ellipse((106,372,692,937),'#ae2036')
    d.ellipse((149,394,684,908),'#d43439')
    d.ellipse((183,441,650,871),'#ffdb99')
    for i in range(110):
        x=rng.randint(211,622);y=rng.randint(469,840)
        if hypot(x-419,(y-655)*1.09)>202:continue
        r=rng.randint(13,26)
        d.ellipse((x-r,y-r,x+r,y+r),rng.choice(['#c3333a','#851f39','#e75742']),outline='#efb575',width=4)
        d.ellipse((x-r*.55,y-r*.61,x-r*.1,y-r*.25),'#ffd4a8')
    for points in [[(390,367),(209,356),(96,197),(246,211)],[(470,318),(558,168),(719,139),(641,282)]]:
        d.polygon(points,'#145646')
    label(im,'Nar bağı',(103,953,593,146),'#962138')
    label(im,'TƏZƏ ŞİRƏ',(244,1129,312,41),'#145646')
    return im

def seafront():
    im=Image.new('RGB',(1440,720),'#0b4759')
    d=ImageDraw.Draw(im)
    d.ellipse((817,59,1283,525),'#ef975c')
    d.polygon([(570,431),(883,78),(848,399)],'#f8dfbe')
    d.polygon([(907,102),(888,402),(1174,428)],'#e4bf8a')
    d.polygon([(493,444),(1256,444),(1169,520),(618,520)],'#842f31')
    for i in range(8):
        for j in range(11):
            x=j*160-(i%2)*73
            d.pieslice((x,494+i*33,x+163,602+i*33),180,360,['#196977','#288e95','#0a455b'][i%3])
    label(im,'Xəzər',(64,117,511,170),'#f8dfbe')
    label(im,'YELKƏN MƏKTƏBİ',(69,331,495,58),'#f8dfbe')
    return im

def papers():
    im=Image.new('RGB',(720,800),'#213136')
    d=ImageDraw.Draw(im)
    for row in range(6):
        for col in range(9):
            x=col*80+rng.randrange(5); y=row*131+9
            c=rng.choice(['#d8b777','#9c3431','#7f9f9e','#5f7952','#ede5c9','#d37e48'])
            d.rectangle((x,y,x+74,y+123),c)
            d.rectangle((x+6,y+8,x+67,y+19),'#f6e2be')
            d.rectangle((x+6,y+27,x+67,y+75),'#424945')
            d.ellipse((x+18,y+29,x+56,y+68),c)
            for j in range(4):d.line((x+7,y+83+j*8,x+64,y+83+j*8),'#574642',3)
        d.rectangle((0,y+115,720,y+125),'#121e1c')
    return im

def window():
    im=Image.new('RGB',(452,660),'#152829')
    d=ImageDraw.Draw(im)
    for y in (52,184,316,448):
        for x in range(0,450,36):
            h=rng.randint(48,90)
            c=rng.choice(['#7e6244','#314846','#3a5151','#975940','#72633d'])
            d.rounded_rectangle((x,y+110-h,x+31,y+110),6,c)
            d.rectangle((x+4,y+88-h/2,x+27,y+98-h/2),'#bbb39d')
        d.rectangle((0,y+110,452,y+123),'#0d191b')
    d.rectangle((0,595,452,660),'#111e20')
    d.polygon([(0,0),(289,0),(48,660),(0,660)],'#31494a')
    d.polygon([(318,0),(336,0),(101,660),(82,660)],'#53716b')
    return im

def old_town():
    im=Image.new('RGB',(770,560),'#8eaeae')
    d=ImageDraw.Draw(im)
    d.ellipse((45,27,311,293),'#e2dcbc')
    for i in range(23):
        x=i*36
        d.rectangle((x,rng.randint(217,343),x+39,424),'#547477')
    for i in range(11):
        x=i*76
        d.rectangle((x,342,x+79,560),'#23434b')
        d.rectangle((x+7,301,x+40,344),'#23434b')
        d.arc((x+4,379,x+68,506),180,360,'#788c88',6)
    for x,y,w in [(504,103,141),(559,146,163)]:
        d.rectangle((x,y,x+w,350),'#28474d')
        for r in range(y,341,14):d.rectangle((x,r,x+w,r+4),'#6e898a')
    label(im,'İçərişəhər',(121,396,528,133),'#e2dcbc')
    return im

# A second landscape painting keeps the illuminated board distinct from the sailboats.
def orchards():
    im=Image.new('RGB',(1200,740),'#e8c696')
    art=fruit().crop((0,0,800,941))
    im.paste(art.resize((626,740)),(0,0))
    label(im,'Nar bağı',(663,238,485,143),'#922635')
    label(im,'TƏZƏ ŞİRƏ',(715,442,373,57),'#13544e')
    return im

tile('Shop',window(),1680,1440,242,198)
tile('Town',old_town(),845,1433,374,286)
fascia=Image.new('RGB',(940,112),'#143c32')
label(fascia,'MƏTBUAT',(170,8,600,92),'#ffe9b1')
tile('Awning',fascia,846,1860,386,65)
tile('Fruit',fruit(),1250,1029,400,600)
tile('Papers',papers(),1673,1029,348,392)
tile('Orchard',orchards(),1250,1652,768,384)
# Large roadside board needs more pixels than the kiosk fascia.
seafront().resize((2048,2048),Image.Resampling.LANCZOS).save(out/'Sea.png')
finish()
