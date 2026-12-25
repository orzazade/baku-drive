"""Build display and reference sheets from the Cycles renders."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps

rows=json.loads(Path('parts.json').read_text())
font=lambda size: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',size)
paper='#182128'
title='#f3d6a1'
ink='#edf1ec'
def canvas(w,h):
    im=Image.new('RGB',(w,h),paper)
    return im,ImageDraw.Draw(im)
def shot(k):
    return Image.open('target/'+k+'.jpg')
def fit(im,w,h):
    return ImageOps.fit(im,(w,h),method=Image.Resampling.LANCZOS)

def reference(key):
    # Normalised crops of local, credited comparison photographs.
    front='../../fronts/views/photo/'
    shop='../../shops/views/photo/'
    old='../../oldcity/photo/'
    raw='../../../target/reference/'
    for prefix,path,crop in [
        ('BalScroll',shop+'Stone',(.60,.05,.94,.62)),
        ('BalWood',old+'Gallery',(.29,.35,.74,.98)),
        ('BalWhite',front+'Soviet5Ref',(.01,.01,.39,.68)),
        ('BalBrown',front+'YardRef',(.4,.06,.81,.91)),
        ('BalTin',front+'Soviet5Ref',(.04,.15,.5,.96)),
        ('BalGlass',front+'GlassRef',None),
        ('BalPanel',front+'Soviet9Ref',(.54,.17,.99,.88)),
        ('BalPlaster',front+'TowerRef',(.14,.27,.8,.86)),
        ('Bal',front+'StalinRef',(.14,.19,.55,.84)),
        ('Awn',front+'CanopyDetail',None),
        ('SignPlaque',shop+'Lane',(.849,.3,.955,.541)),
        ('SignBlade',shop+'Lane',(.626,.072,.783,.404)),
        ('Sign',shop+'Aptek',(.118,.245,.595,.686)),
        ('Cooler',front+'CoolerDetail',None),
        ('Dish',front+'DishDetail',None),
        ('Gas',front+'GasDetail',None),
        ('Cable',front+'CablesDetail',None),
        ('Pipe',front+'CornerDetail',None),
        ('Lamp',old+'Lamp',None),
        ('Flag',raw+'benches/782409315811076',(.42,.20,.574,.53)),
        ('Meter',raw+'junction-box/458947878545766',(.703,0,.998,.58)),
        ('Camera',front+'ShopDetail',(.03,.01,.52,.44)),
        ('Plaque',shop+'Lane',(.849,.3,.955,.541)),
        ('Washing',front+'Soviet9Ref',(.69,.378,.994,.676))]:
        if key.startswith(prefix):
            im=Image.open(path+'.jpg')
            if crop: im=im.crop(tuple(int(n*s) for n,s in zip(crop,im.size*2)))
            return fit(im,192,308)
    raise KeyError(key)

def catalogue():
    board,d=canvas(6*384+44,10*348+156)
    d.text((26,24),'BAKU   /   Balconies and wall fittings',font=font(51),fill=title)
    d.text((26,92),'58 parts      •      4 m from the wall      •      1.75 m figure      •      width × height × projection in metres',font=font(24),fill=ink)
    for i,r in enumerate(rows):
        x,y=26+i%6*384,148+i//6*348
        key=r['part']
        board.paste(shot(key+'4').resize((370,301),Image.Resampling.LANCZOS),(x,y))
        d.text((x,y+303),key,font=font(21),fill=title)
        d.text((x,y+326),' × '.join(f"{r[k]:.3f}".rstrip('0').rstrip('.') for k in ('w','h','out')),font=font(17),fill=ink)
    board.save('views/All.jpg',quality=94)

def pairs():
    for j,group in enumerate([rows[:15],rows[15:29],rows[29:39],rows[39:]]):
        board,d=canvas(2180,88+((len(group)+1)//2)*398)
        d.text((20,16),'Baku     /     4 m and 15 m from the wall     /     Local examples from Mapillary     /     CC BY-SA 4.0     /     See SOURCES.md',fill=title,font=font(26))
        for i,r in enumerate(group):
            key=r['part']
            x,y=20+i%2*1080,74+i//2*398
            d.text((x,y),key,fill=ink,font=font(22))
            for k,dist in enumerate((4,15)):
                board.paste(shot(key+str(dist)),(x+k*436,y+30))
            board.paste(reference(key),(x+872,y+30))
            d.text((x+886,y+348),'Mapillary',fill=title,font=font(19))
        board.save('views/photo/Comparison'+str(j+1)+'.jpg',quality=91)

def walls():
    board,d=canvas(4842,1800)
    d.text((20,20),'14 m frontage    /    Four floors    /    Eye height 1.4 m    /    8 m from the wall',fill=title,font=font(48))
    d.text((20,89),'Left to right     1.5 × 0.6 m      /      3.2 × 0.9 m      /      7 × 1.5 m     (width × projection)',fill=ink,font=font(31))
    for i,caption in enumerate(['Scroll, plain bars, fan, stone','Panel, plaster, glass, timber','White, brown, sheet metal with two washing lines']):
        x=18+i*1608
        board.paste(shot('Wall'+str(i)),(x,139))
        d.text((x,1757),'From the bottom up     /     '+caption,fill=title,font=font(27))
    board.save('views/Wall.jpg',quality=95)
    shot('Services').save('views/Services.jpg',quality=95)

catalogue()
pairs()
walls()
print('SHEETS OK 58 pairs, catalogue, 36 assembled balconies and shop wall')
