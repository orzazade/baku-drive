"""Shop stock and lettering. Only this helper and the contact sheets need Pillow."""
import io, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def paint(i, name):
    rng = random.Random(87 + i)
    board = Image.new('RGB',(432,138),['#77382b','#254946','#303c4e'][i])
    draw = ImageDraw.Draw(board)
    for size in range(76,20,-1):
        font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',size)
        if draw.textlength(name,font=font)<386:
            break
    draw.rectangle((6,6,425,131),outline='#d5b476',width=2)
    draw.text((216,68),name,font=font,anchor='mm',fill='#fff0ca')
    im = Image.new('RGB',(536,704),'#211f20')
    d = ImageDraw.Draw(im)
    # Pendants, backlit shelves and a dark return behind the door.
    for x in (94,271,440):
        d.line((x,0,x,114),'#090e10',4)
        d.polygon([(x-31,125),(x-9,92),(x+9,92),(x+31,125)],'#413636')
        d.ellipse((x-30,120,x+30,130),'#ffdb9a')
    for row in range(5):
        y=560-79*row
        d.rectangle((12,y-71,524,y),'#392822')
        d.rectangle((12,y-71,524,y-67),'#c7995a')
        x=16
        while x<502:
            if i==0: # loaves
                w=rng.randrange(43,67)
                h=rng.randrange(18,31)
                for k in range(rng.randrange(1,3)):
                    t=y-k*(h-6)
                    d.ellipse((x,t-h,x+w,t),rng.choice(['#cb804b','#d79950','#954e32']),outline='#6a3624',width=2)
                    for j in range(3):
                        u=x+9+j*11
                        d.line((u,t-h+8,u+6,t-9),'#fbc481',3)
            elif i==1: # flower buckets
                w=47
                d.polygon([(x+7,y-22),(x+w-8,y-22),(x+w-14,y),(x+13,y)],'#a68464')
                for _ in range(18):
                    u,t=x+rng.randrange(w),y-rng.randrange(29,64)
                    d.line((x+22,y-22,u,t),'#608040',2)
                    d.ellipse((u-4,t-4,u+4,t+4),rng.choice(['#dd7957','#eae1be','#ab4847','#6e8334']))
            else:
                w,h=rng.randrange(8,24),rng.randrange(35,62)
                d.rectangle((x,y-h,x+w-1,y),rng.choice(['#884437','#b58964','#385d60','#c8a266','#69352c']))
                d.line((x+1,y-h+7,x+w-3,y-h+7),'#e4cb96',2)
                d.line((x+1,y-h+12,x+1,y-6),'#43372f',1)
            x+=w+1
        d.rectangle((9,y,527,y+8),'#815638')
        d.line((9,y,527,y),'#edbd84',2)
    for x in (11,182,367,521):
        d.rectangle((x-4,169,x+4,620),'#211b1a')
    # Near the entry the shelves disappear behind the shadow of the jamb.
    x=352 if i==1 else 0
    im.paste(Image.blend(im.crop((x,0,x+184,704)),Image.new('RGB',(184,704),'#182126'),.76),(x,0))
    gl=Image.new('RGB',im.size)
    g=ImageDraw.Draw(gl)
    for x in (94,271,440):
        g.ellipse((x-38,104,x+38,171),'#ffc161')
    from PIL import ImageChops
    im=ImageChops.add(im,gl.filter(ImageFilter.GaussianBlur(33)))
    return board.tobytes()+im.tobytes()

if __name__=='__main__':
    if sys.argv[1]=='paint':
        for i,name in enumerate(sys.argv[2:]):
            sys.stdout.buffer.write(paint(i,name))
    elif sys.argv[1]=='encode':
        n=int(sys.argv[2])
        Image.frombytes('RGB',(n,n),sys.stdin.buffer.read()).save(sys.stdout.buffer,format='PNG',compress_level=3)
    else:
        sys.stdout.buffer.write(Image.open(io.BytesIO(sys.stdin.buffer.read())).convert('RGB').tobytes())
