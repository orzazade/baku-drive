"""Stock, folding shutters and textile patterns. Used by the Pillow pass."""
import math,random

def rug(d,ox,oy,w,h,blue):
    red,cream,navy,gold='#9d3328','#f5deb3','#1a3849','#cb8547'
    if blue:red,navy=navy,red
    def diamond(x,y,a,b,c):
        d.polygon([(x-a,y),(x,y-b),(x+a,y),(x,y+b)],c)
    for i,c in enumerate((cream,red,navy,gold,navy,cream,red)):
        pad=w*[0,.022,.04,.054,.068,.13,.143][i]
        d.rectangle((ox+pad,oy+pad,ox+w-pad,oy+h-pad),c)
    for side in (-1,1):
        for j in range(16):
            x,y=ox+w*(.5+side*.404),oy+h*(.078+j*.056)
            diamond(x,y,.031*w,.019*h,cream if j%2 else gold)
        for j in range(8):
            diamond(ox+w*(.156+j*.098),oy+h/2+side*(h/2-.097*w),.042*w,.03*w,cream)
    for j in range(3):
        x,y=ox+w/2,oy+h*(.237+j*.263)
        for i,c in enumerate((gold,navy,cream,red,navy,cream)):
            diamond(x,y,w*(.32-i*.048),h*(.135-i*.022),c)
        for s in (-1,1):
            for t in (-1,1):
                diamond(x+s*w*.244,y+t*.089*h,w*.048,h*.024,cream)
                diamond(x+s*w*.244,y+t*.089*h,w*.022,h*.012,navy)

def shutter(d,k):
    r=random.Random(93)
    old=k=='Closed'
    d.rectangle((0,0,560,560),'#8e7965' if old else '#636867')
    if old:
        for j in range(560):
            x=r.choice([r.randint(0,53),r.randint(490,559),r.randrange(560)])
            y=r.choice([r.randrange(80),r.randrange(340,560),r.randrange(560)])
            d.line((x,y,x+r.randrange(-2,3),y+r.randrange(4,91)),r.choice(['#7e4428','#914f31','#a6643e','#b5744a']),r.randint(1,4))
        for j in range(36):
            a=math.pi*2*j/36
            u,v=285+128*math.cos(a),288+128*math.sin(a)
            d.line((u,v,u+39*math.cos(a),v+39*math.sin(a)),'#d9c099',6)
        d.ellipse((173,176,397,400),outline='#51362c',width=12)
        d.ellipse((178,181,392,395),outline='#dcc098',width=7)
        for j in range(3):
            d.arc((204+j*41,212+j*12,293+j*41,332+j*12),55,267,'#e0c8a2',12)
        for _ in range(1050):
            x,y=r.randrange(560),r.randrange(560)
            d.line((x,y,x+r.randrange(6),y),'#886a55',r.randrange(1,4))
    else:
        for j in range(6):
            x=j*111-70
            d.polygon([(x,343),(x+53,343),(x+128,425),(x+75,425)],'#d79924')
        for x in (177,383):
            for radius,c in [(74,'#272727'),(46,'#b7b6a9'),(37,'#414541'),(24,'#d6d3c2')]:
                d.ellipse((x-radius,212-radius,x+radius,212+radius),c)
    for j in range(36):
        y=round(j*560/36)
        d.line((0,y,560,y),'#353730',2)
        d.line((0,y+3,560,y+3),'#adaba0')

def goods(k,d,r):
    if k in ('Tyres','Closed'): shutter(d,k)
    elif k=='Carpet':
        for j in range(3):rug(d,9+j*184,106,178,394,j%2)
    elif k in ('Notary','Wedding','Tailor'):
        for j in range(70):
            x=j*8
            c=int(95+22*math.cos(j*.63)) if k=='Wedding' else int(54+15*math.cos(j*.59))
            d.rectangle((x,104,x+8,560),(c,c-14,c-13))
        if k=='Notary':
            for j in range(19): d.rectangle((0,102+j*19,559,114+j*19),'#938f79')
        if k=='Tailor':
            for j in range(12):
                x=32+j*42
                d.polygon([(x,124),(x+10,151),(x+35,162),(x+32,356),(x-17,349),(x-11,169),(x+3,157)],r.choice(['#756044','#d5b788','#6a4040','#384058']))
    elif k=='Bank':
        d.rectangle((0,0,560,560),'#226373')
    else:
        for j in range(6):
            y=157+j*66
            d.rectangle((0,y-60,560,y),'#3e342d')
            x=0
            while x<544:
                w=r.randint(10,27)
                h=r.randint(35,59)
                c=r.choice(['#a84937','#e7b36a','#435e5e','#d8c6a1','#8a6a47','#637858'])
                if k=='Mini':
                    w=32
                    d.rounded_rectangle((x,y-45,x+25,y),6,c)
                    d.rectangle((x+8,y-56,x+18,y-44),c)
                    d.rectangle((x,y-33,x+25,y-16),'#f0e5bd')
                    d.line((x+6,y-40,x+6,y-5),'#ece1c1',2)
                elif k=='Flowers':
                    w=71
                    for _ in range(24):
                        a,b=x+r.randrange(67),y-r.randrange(26,64)
                        d.line((x+35,y,a,b),'#516433',3)
                        d.ellipse((a-5,b-4,a+6,b+6),r.choice(['#bd3548','#ead6b7','#cf7954','#ac6871']))
                    d.polygon([(x+5,y-24),(x+66,y-24),(x+53,y),(x+18,y)],'#867159')
                else:
                    d.rectangle((x,y-h,x+w-2,y),c)
                    for b in (5,9,h-7): d.line((x+2,y-h+b,x+w-5,y-h+b),'#e4c687',2)
                x+=w
            d.rectangle((0,y,560,y+6),'#886342')
            d.line((0,y,560,y),'#ceac76',2)
