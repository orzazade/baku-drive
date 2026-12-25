"""Original back paintings, from inside looking towards the street camera."""
from math import sin,cos,pi
import random,sys
from PIL import Image,ImageDraw,ImageFilter,ImageChops

key,width,height=sys.argv[1:]
rng=random.Random(key)
pick=rng.choice
rand=rng.randint
im=Image.new('RGB',(500,600),'#151519')
d=ImageDraw.Draw(im)
glow=Image.new('RGB',im.size)
g=ImageDraw.Draw(glow)

def plant(x,y):
    for i in range(31):
        a,b=x+rand(-56,56),y-rand(36,122)
        d.line((x,y-16,a,b),'#454630',2)
        for j in [-1,1]:
            d.polygon([(a,b),(a+j*10,b-14),(a+j*22,b-18),(a+j*13,b-6)],pick(['#4e623a','#2c3824','#788053','#36492c']))
    d.polygon([(x-28,y-39),(x+28,y-39),(x+20,y),(x-21,y)],'#7c4733')
    d.rectangle((x-32,y-47,x+31,y-37),'#a96849')
    d.line((x-21,y-36,x-15,y-4),'#bc805e',3)

def pendant(x,y):
    d.line((x,0,x,y),'#090909',3)
    d.polygon([(x-11,y-26),(x+11,y-26),(x+38,y+5),(x-38,y+5)],'#70452d')
    d.ellipse((x-37,y,x+37,y+12),'#ffde9f')
    g.ellipse((x-46,y-21,x+46,y+67),'#cd7731')

def curtain(left,right,tie,col,freq):
    for y in range(600):
        scale=1-tie*sin(pi*(y/700)**1.3)
        end=round((right-left)*scale)
        origin=left if left<100 else right-end
        for i in range(end):
            a=freq*i/scale+.7*sin(i/50+2*y/600)
            fold=(.70+.22*cos(a)+.075*sin(2*a)+.045*sin(a*4))*(.76+.2*y/600)
            if tie==0:
                fold+=.04*((i+y)%5==0)+.11*(abs(y-495-9*sin(i/9))<4)
            d.point((origin+i,y),tuple(int(fold*c) for c in col))

if key.startswith('room'):
    k=int(key[-1])
    d.polygon([(0,0),(500,0),(363,124),(90,124)],'#313031')
    d.rectangle((152,150,353,560),'#222123')
    d.rectangle((173,168,341,560),'#100f11')
    if k==0:
        curtain(0,500,0,(154,146,127),.163)
        curtain(0,110,.51,(117,82,53),.233)
        curtain(393,500,.46,(117,82,53),.21)
        plant(344,565)
    elif k==1:
        for y in range(0,rand(207,320),14):
            d.rectangle((0,y,500,y+9),'#716b60')
            d.line((0,y,500,y),'#a7a79b',2)
        for x in [41,419]:
            d.line((x,0,x,321),'#565450',2)
        d.rectangle((300,462,500,600),'#383031')
        plant(123,571)
    elif k==2:
        curtain(0,211,.53,(114,102,92),.19)
        curtain(288,500,.44,(114,102,92),.214)
        pendant(230,192)
        d.rectangle((93,481,441,600),'#33201c')
        d.line((90,481,440,481),'#604434',5)
    elif k==3:
        curtain(0,130,0,(52,60,61),.13)
        d.rectangle((340,147,500,553),'#272526')
        for x in range(345,500,19): d.line((x,147,x,553),'#322f2f',3)
    else:
        for y in range(0,600,18):
            d.rectangle((0,y,500,y+14),'#787165' if y<418 else '#3c3a38')
            d.line((0,y,500,y),'#aaa195',2)
        curtain(322,500,.28,(138,123,108),.186)
elif key.startswith('stock'):
    d.polygon([(0,0),(500,0),(443,145),(61,145)],'#39302a')
    if key=='stock0':
        for x in [110,251,393]:
            d.ellipse((x-16,99,x+16,106),'#ffebce')
            g.ellipse((x-51,105,x+51,212),'#6d5331')
        d.rectangle((18,168,486,176),'#9c8263')
        # Hanging jackets with angled lapels and folded sleeves.
        for j,x in enumerate([76,190,301,416]):
            a=rand(194,210)
            c=['#9b684b','#3c4652','#c1a785','#6c3530'][j]
            d.arc((x-7,159,x+8,a),160,384,'#ba9b66',3)
            d.polygon([(x-19,a),(x+19,a),(x+48,a+19),(x+56,392),(x+37,389),
                       (x+30,a+76),(x+38,426),(x+1,419),(x-3,384),(x-8,419),
                       (x-40,424),(x-29,303),(x-38,390),(x-56,387),(x-49,a+21)],c)
            d.polygon([(x-18,a),(x+19,a),(x+2,a+86)],'#d6cbc1')
            for s in [-1,1]:
                d.line((x+s*17,a,x+s*26,a+27,x+s*16,a+28,x+s*20,a+37,x,a+89,x,401),'#2e2423',2)
                d.line((x+s*11,347,x+s*31,343),'#453733',4)
            for y in [301,326]:d.ellipse((x-3,y,x+3,y+6),'#c38e55')
        for x in [56,184,339]:
            for y in range(495,450,-11):
                d.rounded_rectangle((x+rand(-4,4),y,x+103,y+10),5,pick(['#626773','#8c5641','#ac9479','#68605d']))
        d.rectangle((10,506,490,533),'#845836')
    elif key=='stock1':
        for y in [192,277,362,447,532]:
            d.rectangle((0,y-79,500,y),'#352a21')
            d.rectangle((0,y-79,500,y-76),'#c19b69')
            x=5
            while x<496:
                w=rand(13,29)
                h=rand(34,65)
                c=pick(['#ae5138','#ddac47','#8c4237','#807a36','#528183','#bf8959','#b8ac94'])
                for i in range(rand(2,5)):
                    d.rounded_rectangle((x,y-h,x+w-2,y),4,c)
                    d.rectangle((x+1,y-h+9,x+w-4,y-h+20),'#d1c4a5')
                    d.line((x+3,y-h+2,x+3,y-5),'#ccb780',1)
                    d.rectangle((x+4,y-h+13,x+w-7,y-h+16),'#653e26')
                    x+=w
            d.rectangle((0,y,500,y+6),'#9b856e')
            for x in range(10,500,68):d.rectangle((x,y,x+19,y+8),'#ddd4b2')
        for x in [68,424]:pendant(x,117)
    else:
        for x in [27,266]:
            d.rounded_rectangle((x,153,x+207,461),53,'#66462c')
            d.rounded_rectangle((x+7,163,x+200,445),51,'#241c1c')
            for i in range(8):d.line((x+26+i*22,212,x+26+i*22,407),'#4a3123',5)
            pendant(x+107,217)
            d.rounded_rectangle((x+6,354,x+200,481),18,'#562d22')
            for i in range(9):d.line((x+12+i*21,362,x+12+i*21,443),'#391b1b',2)
            d.ellipse((x+10,414,x+199,443),'#916849')
            d.rectangle((x+93,439,x+106,540),'#251c18')
            for i in [48,116]:
                d.rounded_rectangle((x+i,401,x+i+25,427),6,'#c6b398')
                d.ellipse((x+i,400,x+i+25,407),'#5a301e')
                d.arc((x+i+16,406,x+i+34,421),270,445,'#cfb997',3)
        plant(259,554)
else:
    # Converging masonry, a drain and a second arch around the sunlit back court.
    d.rectangle((0,0,500,600),'#181517')
    d.polygon([(0,600),(175,409),(320,409),(500,600)],'#413a35')
    for x in range(-460,1000,110):d.line((x,600,250,353),'#28262a',2)
    for y in [430,451,487,546]:d.line((0,y,500,y),'#262325',2)
    for i in [0,27,49,69,88,106,122,136,148,157]:
        b=595-i*1.08
        a=188+i*.74
        col=tuple(int(q*(1-i/219)) for q in (65,54,44))
        d.rounded_rectangle((i,28+i*1.16,500-i,b),radius=(250-i)*.69,fill=col)
        d.rectangle((i,a,500-i,b),col)
        d.polygon([(i,b),(500-i,b),(320,409),(175,409)],'#48413b' if i<30 else '#36312d')
        for x in [i+4,496-i]: d.line((x,a,x,b),'#211d1d',3)
        d.arc((i,28+i*1.16,500-i,2*a-28-i*1.16),180,360,'#211e1c',4)
    for x in range(-460,1000,110):d.line((x,600,250,353),'#2d2927',2)
    for y in [430,451,487,546]:d.line((0,y,500,y),'#292625',2)
    d.rounded_rectangle((183,262,313,423),60,'#95795b')
    d.rectangle((183,324,313,421),'#947d63')
    for x in (194,273):
        d.rectangle((x,323,x+27,377),'#372f27')
        d.line((x+13,321,x+13,378),'#83684c',3)
    d.rectangle((182,402,313,421),'#72624f')
    d.line((295,418,290,355,259,301),'#433327',6)
    for i in range(220):
        x,y=rand(228,308),rand(280,350)
        if (x-278)**2+(y-314)**2<1560:d.ellipse((x,y,x+10,y+9),pick(['#71693b','#444127','#545732','#86784a']))
    for a in range(2):
        x=43+a*52
        d.line((x,246,x,517-a*48),'#191719',7)
        d.line((x,247,x,516-a*48),'#49362a',3)
    d.rectangle((320,547,420,555),'#211f1e')
    for x in range(322,420,6):d.line((x,548,x-4,554),'#53493c',1)
im=ImageChops.add(im,glow.filter(ImageFilter.GaussianBlur(35)))
sys.stdout.buffer.write(im.filter(ImageFilter.GaussianBlur(1.1)).resize((int(width),int(height))).tobytes())
