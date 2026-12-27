"""Paints target/Ads.png: 16 invented advertisements for boards and light boxes, two beside each other in eight rows. No real firm, no real person.
The game picks one for every board. What matters stays within the middle 80 percent, for the narrower light box cuts the sides."""
from math import cos,sin,pi,tau
from pathlib import Path
import random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
root=Path(__file__).resolve().parent
W,H,S=1024,512,2
F='/System/Library/Fonts/Supplemental/'
fonts={'arial':(F+'Arial Bold.ttf',0),'din':(F+'DIN Condensed Bold.ttf',0),'rock':(F+'Rockwell.ttc',2),'chalk':(F+'ChalkboardSE.ttc',1),'georgia':(F+'Georgia Bold.ttf',0),
       'bask':(F+'Baskerville.ttc',1),'verdana':(F+'Verdana Bold.ttf',0),'neue':('/System/Library/Fonts/HelveticaNeue.ttc',1),'black':('/System/Library/Fonts/HelveticaNeue.ttc',9),'thin':('/System/Library/Fonts/HelveticaNeue.ttc',7)}
rng=random.Random(28)

class Ad:
    def __init__(self,a,b=None):
        self.im=Image.new('RGB',(W*S,H*S),a)
        if b:
            top,low=Image.new('RGB',(1,1),a).getpixel((0,0)),Image.new('RGB',(1,1),b).getpixel((0,0))
            line=Image.new('RGB',(1,64)); line.putdata([tuple(round(p+(q-p)*k/63) for p,q in zip(top,low)) for k in range(64)])
            self.im=line.resize((W*S,H*S),Image.Resampling.BICUBIC)
        self.d=ImageDraw.Draw(self.im)
    def text(self,x,y,words,size,font,c,anchor='lm',wide=None):
        path,k=fonts[font]; f=ImageFont.truetype(path,size*S,index=k)
        while wide and self.d.textlength(words,font=f)>wide*S: size-=2; f=ImageFont.truetype(path,size*S,index=k)
        self.d.text((x*S,y*S),words,font=f,fill=c,anchor=anchor)
    def box(self,x,y,w,h,c,r=0): self.d.rounded_rectangle([x*S,y*S,(x+w)*S,(y+h)*S],r*S,fill=c)
    def ball(self,x,y,rx,c,ry=None): ry=ry or rx; self.d.ellipse([(x-rx)*S,(y-ry)*S,(x+rx)*S,(y+ry)*S],fill=c)
    def ring(self,x,y,r,w,c,a=0,b=360): self.d.arc([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],a,b,fill=c,width=round(w*S))
    def shape(self,p,c): self.d.polygon([(x*S,y*S) for x,y in p],fill=c)
    def line(self,p,w,c): self.d.line([(x*S,y*S) for x,y in p],fill=c,width=round(w*S),joint='curve')
    def soft(self,x,y,r,c,blur=60):
        m=Image.new('L',self.im.size,0); ImageDraw.Draw(m).ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=170)
        self.im.paste(Image.new('RGB',self.im.size,c),(0,0),m.filter(ImageFilter.GaussianBlur(blur*S))); self.d=ImageDraw.Draw(self.im)

def homes():
    a=Ad('#7fb4d9','#f3dcb4'); a.soft(840,130,90,'#fff3cf')
    for x,w,h,c in ((560,92,300,'#d9b58a'),(662,110,380,'#c79a6b'),(782,96,330,'#e0c29b'),(888,84,250,'#cfa77a')):
        a.box(x,470-h,w,h,c); a.box(x-4,462-h,w+8,10,'#8a6a4a')
        for i in range(int(h//30)-1):
            for j in range(int(w//26)): a.box(x+8+j*26,484-h+i*30,15,18,'#38536b' if (i*7+j*3+x)%5 else '#ffe3a0')
    a.box(0,470,W,42,'#5f7d4b'); [a.ball(540+k*48,470,20,'#4c6b3d') for k in range(11)]
    a.text(110,140,'ÇİNAR PARK',84,'georgia','#3a2a1c',wide=430); a.text(110,220,'Yeni evlər',56,'bask','#3a2a1c'); a.box(110,270,330,62,'#a5342b',10); a.text(275,302,'1–4 otaq',44,'arial','white','mm'); a.text(110,390,'Açar təhvili bu il',36,'arial','#3a2a1c'); return a
def phone():
    a=Ad('#c4185c','#7a0d5e'); a.soft(760,250,200,'#ff5fa0',90)
    a.text(110,120,'DALĞATEL',58,'black','white'); a.text(110,255,'20 GB',150,'black','white'); a.text(114,370,'ayda 9 manat',56,'neue','#ffd9ea')
    a.box(700,60,200,392,'#1b1224',30); a.box(712,82,176,346,'#ffffff',12)
    for k,c in enumerate(('#c4185c','#ff9b3d','#36b3c8','#5a3fb0')): a.box(728+(k%2)*78,104+(k//2)*84,66,70,c,14)
    for k in range(4): a.box(728,284+k*32,(140,110,126,90)[k],14,'#d9d2de',7)
    return a
def tea():
    a=Ad('#5a1712','#2c0a09'); a.soft(730,260,190,'#d8641f',80)
    glass=[]
    for k in range(41):
        t=k/40; y=110+t*280; r=88-44*sin(pi*min(1,t*1.55))**2*(1 if t<.65 else 0)+(0 if t<.65 else 8*sin(pi*(t-.65)/.35))
        glass.append((r,y))
    a.shape([(730-r,y) for r,y in glass]+[(730+r,y) for r,y in glass[::-1]],'#f2dfc8'); low=[(r-9,y) for r,y in glass if y>150]
    a.shape([(730-r,y) for r,y in low]+[(730+r,y) for r,y in low[::-1]],'#b8420f'); a.ball(730,150,70,'#d8641f',12); a.ball(730,400,150,'#f2dfc8',24); a.ball(730,396,120,'#c9a77c',15)
    for k in range(3): a.line([(690+k*40+14*sin(t/3),100-t*3) for t in range(24)],4,'#a8705a')
    a.text(110,150,'Günəş çayı',88,'rock','#f7d9a0',wide=450); a.text(110,250,'Süfrənin bəzəyi',50,'bask','white'); a.text(110,380,'Lənkəran bağlarından',34,'arial','#e8b98a'); return a
def bank():
    a=Ad('#0f3d5c','#0a2438')
    a.box(650,300,180,130,'#f4ead3'); a.shape([(630,310),(740,205),(850,310)],'#c8432e'); a.box(716,350,48,80,'#0f3d5c'); a.box(666,326,36,36,'#7fc3dc'); a.box(780,326,36,36,'#7fc3dc'); a.box(590,430,310,10,'#e8b23a')
    a.text(110,120,'KÖRPÜ BANK',52,'neue','#e8b23a'); a.text(110,220,'İlk eviniz',92,'neue','white'); a.text(110,312,'üçün kredit',64,'thin','white'); a.box(110,378,250,58,'#e8b23a',29); a.text(235,408,'25 ilədək',36,'neue','#0a2438','mm'); return a
def sweets():
    a=Ad('#f6ead2','#ecd3a4')
    for i in range(4):
        for j in range(3):
            x,y=620+i*84+(j%2)*42,120+j*110
            a.shape([(x-52,y),(x,y-64),(x+52,y),(x,y+64)],'#9a5a1c'); a.shape([(x-44,y-2),(x,y-56),(x+44,y-2),(x,y+52)],'#e0a23e'); a.shape([(x-28,y-2),(x,y-36),(x+28,y-2),(x,y+32)],'#f0bf63'); a.ball(x,y-2,11,'#6d8c3a',14)
    a.box(0,0,560,H,'#6b1f2a'); a.text(110,170,'Şirin dünya',80,'chalk','#f6d58a',wide=400); a.text(110,260,'Paxlava, şəkərbura, qoğal',34,'arial','white',wide=400); a.text(110,370,'Hər səhər təzə',46,'chalk','#f6d58a'); return a
def film():
    a=Ad('#14122e','#3a1f55'); [a.ball(rng.uniform(20,1000),rng.uniform(10,300),rng.uniform(.8,2.2),'white') for _ in range(90)]
    a.shape([(560,440),(690,110),(740,110),(1024,440)],'#5b3f86'); a.box(520,130,420,236,'#efe6d8'); a.ball(660,230,54,'#e4572e'); a.shape([(520,366),(640,270),(730,340),(820,250),(940,366)],'#1f5673')
    [a.box(500+k*46,452,34,40,'#0b0a18',12) for k in range(11)]; [a.ball(517+k*46,446,13,'#0b0a18') for k in range(11)]
    a.text(110,140,'Açıq havada',52,'din','#f0b43c'); a.text(110,220,'KİNO GECƏSİ',100,'din','white',wide=370); a.text(110,330,'Hər cümə, saat 21:00',40,'din','white'); a.text(110,390,'Dənizkənarı bulvar',40,'din','#f0b43c'); return a
def taxi():
    a=Ad('#ffc717')
    for i in range(24):
        for j in range(3): a.box(i*44,424+j*30,44,30,'#141414' if (i+j)%2 else '#ffffff')
    a.shape([(610,300),(640,230),(690,170),(830,170),(890,235),(950,250),(962,310),(958,340),(600,340)],'#141414'); a.shape([(660,232),(700,185),(752,185),(752,232)],'#9fd4e6'); a.shape([(764,185),(822,185),(866,232),(764,232)],'#9fd4e6'); a.box(724,140,76,30,'#e33a2c',6)
    for x in (690,880): a.ball(x,340,40,'#141414'); a.ball(x,340,18,'#d9d9d9')
    a.text(110,120,'SÜRƏT TAKSİ',72,'black','#141414',wide=450); a.text(110,225,'5 dəqiqəyə',78,'black','#e33a2c',wide=450); a.text(110,305,'qapınızdayıq',60,'neue','#141414'); return a
def teeth():
    a=Ad('#e7f6f7','#b9e2e6'); a.soft(750,250,190,'#ffffff',40)
    p=[]
    for k in range(60):
        t=tau*k/60; r=120+18*cos(2*t)+16*cos(4*t); p.append((750+r*cos(t),225+r*sin(t)*1.02))
    a.shape(p,'white'); a.shape([(650,270),(690,420),(726,410),(750,330),(774,410),(810,420),(850,270)],'white'); a.ring(750,215,64,12,'#17a2ad',30,150)
    a.text(110,150,'İnci diş klinikası',62,'neue','#0b5d66',wide=440); a.text(110,245,'Gülüşünüz',74,'bask','#17a2ad'); a.text(110,322,'bizə əmanət',58,'bask','#17a2ad'); a.text(110,410,'Hər gün 9:00–21:00',34,'neue','#0b5d66'); return a
def water():
    a=Ad('#1c86c7','#0b3f86'); a.shape([(480,512),(640,220),(720,320),(850,130),(1024,400),(1024,512)],'#0e5aa6'); a.shape([(810,186),(850,130),(900,204),(860,190),(840,210)],'white'); a.shape([(612,272),(640,220),(676,266),(646,258)],'white')
    a.box(706,96,70,34,'#e9f6ff',8); a.box(690,140,102,310,'#cfeafb',34); a.box(690,240,102,120,'white'); a.text(741,300,'Dağ',34,'chalk','#0b3f86','mm')
    for k in range(14): a.ball(rng.uniform(600,900),rng.uniform(120,470),rng.uniform(4,11),'#8fd0f4')
    a.text(110,160,'Dağ bulağı',86,'chalk','white',wide=440); a.text(110,255,'Təmiz bulaq suyu',44,'arial','#cfeafb'); a.text(110,380,'Evə pulsuz çatdırılma',34,'arial','white'); return a
def plane():
    a=Ad('#2f7fc4','#bfe3f5'); [a.ball(600+k*37%420,420+(k*53)%60,60,'white',30) for k in range(12)]
    a.shape([(560,300),(900,150),(960,140),(970,160),(930,200),(600,330)],'white'); a.shape([(720,240),(640,420),(690,410),(830,206)],'#dfe9f0'); a.shape([(740,205),(660,110),(700,110),(830,175)],'#dfe9f0'); a.shape([(575,290),(530,220),(566,218),(630,272)],'#c8202f')
    a.text(110,130,'QARTAL AİR',62,'verdana','white',wide=430); a.text(110,235,'İstanbul',88,'verdana','white',wide=430); a.text(110,325,'99 manatdan',52,'verdana','#fff1a8',wide=430); return a
def school():
    a=Ad('#1f5b45','#17412f')
    for k,(c,t) in enumerate((('#f2b632','#d99a1c'),('#e4572e','#bf3f1b'),('#3f8fd2','#2b6fa8'),('#f4f0e6','#cfc8b8'))):
        x=600+k*92; a.box(x,150+k%2*30,56,270,c); a.box(x+20,150+k%2*30,16,270,t); a.shape([(x,150+k%2*30),(x+28,86+k%2*30),(x+56,150+k%2*30)],'#f0d3a8'); a.shape([(x+19,106+k%2*30),(x+28,86+k%2*30),(x+37,106+k%2*30)],c); a.box(x,420+k%2*30,56,26,'#e58fa0',6)
    a.text(110,150,'Məktəb bazarı',76,'chalk','white',wide=440); a.text(110,245,'Hər şey bir yerdə',44,'chalk','#f2b632'); a.text(110,370,'15 avqust – 15 sentyabr',36,'arial','white'); return a
def jazz():
    a=Ad('#e8a33a','#c9542b'); a.ball(760,250,190,'#7c1f2d'); 
    a.line([(700,110),(740,100),(752,150),(742,300),(760,380),(820,400),(866,350),(862,290)],26,'#f7dc8c'); a.shape([(826,300),(900,280),(890,236),(812,262)],'#f7dc8c'); a.line([(700,110),(672,128)],10,'#1c0f12'); [a.ball(746-(k%2)*3,170+k*34,9,'#7c1f2d') for k in range(5)]
    a.text(110,130,'BAKI',70,'din','#3a0e16'); a.text(110,225,'CAZ GÜNLƏRİ',112,'din','white',wide=440); a.text(110,330,'20–27 oktyabr',58,'din','#3a0e16'); a.text(110,400,'Filarmoniya bağı',40,'din','white'); return a
def cool():
    a=Ad('#e9f1f5','#c5d9e4'); a.box(560,120,360,120,'white',18); a.box(580,196,320,26,'#9fb6c2',8); a.text(740,158,'ELEKTRO EV',24,'neue','#5c7480','mm')
    for k in range(6): a.line([(600+k*56+12*sin(t/4),260+t*5) for t in range(30)],6,'#7fc0e2')
    a.box(0,0,500,H,'#d3222a'); a.text(110,120,'Elektro Ev',66,'neue','white',wide=350); a.text(110,250,'–30%',150,'black','#ffe14a',wide=350); a.text(110,370,'kondisionerlər',44,'neue','white',wide=350); return a
def books():
    a=Ad('#f3eee3'); x=590
    for w,h,c in ((44,260,'#7b2d26'),(56,300,'#1f4e5f'),(36,240,'#c08a2c'),(62,320,'#3e5c3a'),(40,280,'#5a3b66'),(52,300,'#b8502f'),(34,250,'#24323d')): a.box(x,420-h,w,h,c,4); a.box(x+8,420-h+26,w-16,8,'#f3eee3'); a.box(x+8,420-60,w-16,5,'#f3eee3'); x+=w+4
    a.box(560,420,380,14,'#6b4a2e'); a.text(110,140,'Kitab həftəsi',78,'georgia','#24323d',wide=430); a.text(110,235,'Oxuyan şəhər',50,'bask','#b8502f'); a.text(110,360,'Milli Kitabxana, 1–7 aprel',34,'bask','#24323d',wide=430); return a
def carpet():
    a=Ad('#5b1220')
    for i in range(9):
        for j in range(5):
            x,y=560+i*52,48+j*104
            for r,c in ((50,'#d9a441'),(40,'#16324f'),(28,'#e9dcc0'),(16,'#a3262e')): a.shape([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],c)
    a.box(0,0,520,H,'#5b1220'); a.box(520,0,14,H,'#d9a441'); a.text(110,150,'İlmə xalça evi',68,'georgia','#f0dcae',wide=370); a.text(110,250,'Quba, Şirvan, Qarabağ',38,'bask','white',wide=370); a.text(110,370,'İçərişəhər',44,'bask','#d9a441'); return a
def fish():
    a=Ad('#0f6f86','#083c50'); [a.ring(300+k*180,520,110,8,'#2b93a8',180,360) for k in range(5)]
    a.ball(760,240,140,'#f0e6d0',66); a.shape([(880,240),(960,170),(944,240),(960,310)],'#f0e6d0'); a.ball(676,226,11,'#083c50'); [a.ring(740+k*40,240,34,5,'#c9b98f',300,60) for k in range(4)]
    a.text(110,140,'Balıq evi',92,'rock','white',wide=430); a.text(110,240,'Xəzərdən süfrəyə',46,'bask','#f0e6d0',wide=430); a.text(110,370,'Bilgəh yolu, 7',38,'arial','#9fd8e2'); return a

ads=[homes(),phone(),tea(),bank(),sweets(),film(),taxi(),teeth(),water(),plane(),school(),jazz(),cool(),books(),carpet(),fish()]
if __name__=='__main__':
    sheet=Image.new('RGB',(2*W,8*H))
    for k,a in enumerate(ads): sheet.paste(a.im.resize((W,H),Image.Resampling.LANCZOS),(k%2*W,k//2*H))
    sheet.save(root/'target'/'Ads.png'); sheet.resize((1024,2048)).crop((0,0,1024,2048)).save('/tmp/ads.jpg',quality=88); print('16 advertisements')
