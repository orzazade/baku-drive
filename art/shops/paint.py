"""Paint the opaque rooms, lettering and pavement displays at atlas resolution."""
import random,sys,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from catalogue import shops
from displays import goods,rug

def label(d,x,y,text,face,size,width,c):
    while True:
        font=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+face+'.ttf',size)
        if any(bytes(font.getmask(ch))==bytes(font.getmask('\u0378')) for ch in text if not ch.isascii()) and face!='Arial Bold':
            face='Arial Bold'
            continue
        l,t,r,b=d.textbbox((0,0),text,font=font)
        if r-l<=width: break
        size-=1
    d.text((x-(r+l)/2,y-(t+b)/2),text,font=font,fill=c)

def board(k,i):
    a,b,f,bg,c,*_=shops[k]
    bg,c='#'+bg,'#'+c
    im=Image.new('RGB',(624,144),bg)
    d=ImageDraw.Draw(im)
    if k in ('Bread','Barber','Tea','Gold','Carpet','Notary'):
        d.rectangle((6,6,617,137),outline=c,width=2)
        for x in (24,600):
            d.polygon([(x-7,72),(x,59),(x+7,72),(x,85)],c)
    if k in ('Money','Phone','Butcher'):
        d.rectangle((0,97,623,144),c)
    if k=='Chemist':
        for x in (65,559):
            d.rectangle((x-36,44,x+36,68),c)
            d.rectangle((x-12,20,x+12,92),c)
    label(d,312,53,a,f,82,410 if k=='Chemist' else 536,c)
    label(d,312,115,b,'Arial Bold',31,520,bg if k in ('Money','Phone','Butcher') else c)
    return im

def room(k,i):
    r=random.Random(i+867)
    im=Image.new('RGB',(560,560),'#211e20')
    d=ImageDraw.Draw(im)
    glow=Image.new('RGB',im.size)
    g=ImageDraw.Draw(glow)
    # Shop lights and receding ceiling
    d.polygon([(0,0),(560,0),(496,92),(64,92)],'#353130')
    for x in [84,280,476]:
        if i in (0,1,5,6):
            d.line((x,0,x,80),'#110f0e',3)
            d.polygon([(x-35,94),(x-9,64),(x+9,64),(x+35,94)],'#855939')
            d.ellipse((x-32,90,x+32,101),'#ffeaba')
        else: d.rectangle((x-63,54,x+63,61),'#f6f4e9')
        g.ellipse((x-44,61,x+44,146),'#ffa843' if i in (0,1,6) else '#a69c81')
    if i>=10:
        goods(k,d,r)
    elif k in ('Money','Barber','Tea'):
        for x in (45,297):
            d.rounded_rectangle((x,131,x+212,414),28,'#432d22',outline='#a9824a',width=5)
            d.rounded_rectangle((x+13,145,x+199,396),24,'#556164' if k=='Barber' else '#22282a')
            for j in range(6):
                if k=='Money': d.rectangle((x+18+30*j,148,x+24+30*j,393),'#777770')
                if k=='Tea': d.line((x+19+j*29,148,x+19+j*29,396),'#684337',4)
            if k=='Barber':
                d.rounded_rectangle((x+28,316,x+184,463),17,'#4e231a',outline='#c28d66',width=4)
                d.rectangle((x+92,462,x+124,508),'#797b7d')
            else: d.rectangle((x,370,x+212,386),'#956337')
    elif k in ('Butcher','Doner'):
        for y in range(101,481,35):
            for x in range(0,560,70):
                d.rectangle((x,y,x+68,y+33),r.choice(['#a29e93','#929289','#a19c87']))
        d.rectangle((0,116,560,127),'#424142')
        for x in range(30,555,76):
            d.arc((x,104,x+19,175),0,200,'#292525',4)
            if k=='Butcher':
                h=r.randint(249,340)
                d.polygon([(x+6,167),(x+16,167),(x+22,209),(x+36,h-20),(x+20,h),(x-20,h-5),(x-14,225)],'#9b3b2f',outline='#e4ba93',width=6)
                d.line((x+12,185,x+1,h-37,x+18,h-27),'#e3a98b',5)
        d.rectangle((0,347,560,455),'#615c53')
    else:
        for j in range(5):
            y=173+74*j
            d.rectangle((4,y-67,555,y),'#4b3d34' if k!='Chemist' else '#678586')
            x=6
            while x<535:
                h=r.randint(32,58)
                w=r.randint(15,39)
                if k=='Bread':
                    w=74
                    for m in range(3):
                        a=y-20*m
                        d.ellipse((x,a-25,x+w,a),r.choice(['#d89b57','#c78149','#e1a657']),outline='#915124',width=2)
                        d.arc((x+9,a-21,x+w-8,a-4),185,355,'#f4cb82',3)
                elif k=='Fruit':
                    w=90
                    c=r.choice(['#c54621','#8da234','#de8621'])
                    for _ in range(29):
                        a,b=x+r.randrange(78),y-r.randrange(12,54)
                        d.ellipse((a,b,a+15,b+15),c,outline='#643b21')
                    d.rectangle((x,y-17,x+w-3,y),'#b07b42')
                elif k=='Gold':
                    w=88
                    d.polygon([(x+5,y-49),(x+42,y-64),(x+78,y-49),(x+61,y),(x+18,y)],'#21191b')
                    d.arc((x+18,y-94,x+65,y-14),0,180,'#ffda7b',3)
                    d.ellipse((x+38,y-17,x+46,y-9),'#fff8ce')
                else:
                    c=r.choice(['#c3dae0','#dfa851','#587381','#b84537','#d0c5ab'])
                    d.rectangle((x,y-h,x+w-2,y),'#dedacb' if k=='Chemist' else c)
                    d.rectangle((x,y-h+5,x+w-2,y-h+11),c if k=='Chemist' else '#211f22')
                    if k=='Phone': d.rounded_rectangle((x+3,y-h+12,x+w-5,y-2),3,'#252834',outline='#c4b9a5')
                x+=w+1
            d.rectangle((0,y,560,y+8),'#2a2420')
            d.line((0,y,560,y),'#cead75',2)
    if k in ('Tyres','Closed'): return im
    return ImageChops.add(im,glow.filter(ImageFilter.GaussianBlur(38)))

def extra(k):
    im=Image.new('RGB',(240,416),'#151d23')
    d=ImageDraw.Draw(im)
    if k in ('Ruby','Indigo'):
        rug(d,0,0,239,415,k=='Indigo')
    elif k=='Screen':
        d.rectangle((0,0,240,416),'#20697c')
        d.ellipse((48,56,192,198),outline='#9ddad9',width=9)
        d.line((91,162,91,125,104,110,136,110,149,125,149,162),'#f4eacb',7)
        for x in (114,127):d.line((x,91,x,162),'#f4eacb',6)
        label(d,120,259,'Kartı daxil edin','Arial Bold',28,226,'#e3f7db')
        for j in range(3):d.rectangle((34,312+j*25,207,324+j*25),'#60b4b9')
    elif k=='Rates':
        d.rectangle((0,0,240,52),'#ffc748')
        label(d,120,26,'ALIŞ    SATIŞ','Arial Bold',26,218,'#1a2536')
        for i,s in enumerate(['USD   1.69   1.70','EUR   1.83   1.88','RUB   0.02   0.03','TRY   0.04   0.05','GBP   2.14   2.19']):
            label(d,120,90+i*66,s,'Arial Bold',24,229,'#e6dc7e' if i%2 else '#85ea9b')
    elif k.startswith('Door'):
        j=int(k[-1])
        for i in range(20 if j==0 else 0):
            x=i*13
            d.line((x,123+int(33*math.sin(i)),x,370),'#384144',8)
        if j%2:
            d.rectangle((0,0,240,122),'#303d42')
            for x in range(0,240,49):
                d.rectangle((x,8,x+31,62),'#465252')
                d.rectangle((x,69,x+31,104),'#414e56')
        else:
            d.polygon([(0,0),(240,0),(240,108),(0,226)],'#3a4e5c')
            d.polygon([(0,110),(82,72),(143,80),(240,43),(240,74),(0,169)],'#52616a')
        if j in (1,3):
            for x in range(0,240,30):
                d.rectangle((x,175,x+18,410),'#48352d' if j==1 else '#293943')
        if j in (2,4,5):
            for y in range(192,384,32):
                for x in range(9,218,33):
                    d.rectangle((x,y,x+23,y+24),['#475455','#473936','#2d4148'][j%3])
        if j in (2,3,4):
            d.rectangle((58,142,182,184),['#22435d','#9e4227','#228354'][j%3])
            label(d,120,163,'AÇIQ','Arial Bold',30,110,'#f5ede2')
        if j==5:
            for y in range(190,330,19): d.rectangle((0,y,240,y+10),'#818684')
        d.rectangle((0,360,240,416),'#52473e')
    else:
        a,b,f,bg,c,*_=shops[k]
        im.paste('#'+bg,(0,0,240,416))
        d.rectangle((9,10,230,405),outline='#'+c,width=4)
        for i,s in enumerate(a.split()):
            label(d,120,205+(i-(len(a.split())-1)/2)*74,s,f,58,210,'#'+c)
    return im
for i,k in enumerate(shops):
    for im in (board(k,i),room(k,i)): sys.stdout.buffer.write(im.tobytes())
for k in sys.argv[1:]: sys.stdout.buffer.write(extra(k).tobytes())
