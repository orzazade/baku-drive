"""Combine Blender frames. Local reference comparisons stay out of the catalogue and Git."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import math
base=Path(__file__).resolve().parent
views=base/'views'
local=views/'photo'
local.mkdir(exist_ok=True)
photos=base/'target/photo'
ref=base.parents[1]/'target/reference'
rail='40.3687_49.8452/07_*'
prom='40.36431_49.838314/04_*'
roof='40.3687_49.8452/01_*'
references={'SeaRail':rail,'SeaWall':rail,'SeaSteps':rail,'BenchLong':ref/'benches/782409315811076.jpg',
            'PalmPlanter':ref/'planters/1151160028684410.jpg','Pergola':roof,'BikeRack':prom,'Cafe':roof,
            'CafeParasol':roof,'FlagPole':prom,'Boat':'boulevard53.jpg','Barge':'boulevard141.jpg'}
references.update({'ParachuteTower':'tower0.jpg','MughamCentre':'40.36085_49.83491/09_*'})
references.update({'Carousel':'boulevard111.jpg','LittleVenice':'venice0.jpg'})
references.update({'YachtClub':'boulevard53.jpg','FunicularLower':'40.360252_49.83309/04_*'})
references.update({'FunicularUpper':'40.358476_49.828496/04_*','FunicularCar':'The_car_of_the_Baku_funicular_station.jpg'})
references.update({'FunicularTrack':'40.360252_49.83309/06_*','SeaPort':'40.37318_49.85695/03_*'})
references.update({'BahramGur':'bahram0.jpg'})
def font(size):
    for p in ['/System/Library/Fonts/Supplemental/Arial Bold.ttf','DejaVuSans.ttf']:
        try:return ImageFont.truetype(p,size)
        except OSError:pass
    return ImageFont.load_default()
def panel(canvas,path,x,y,w,h):
    im=ImageOps.contain(Image.open(path).convert('RGB'),(w,h))
    canvas.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
names=list(references)
board=Image.new('RGB',(1600,84+math.ceil(len(names)/4)*310),'#102433')
draw=ImageDraw.Draw(board)
draw.text((24,22),'BAKU   /   SEAFRONT',font=font(32),fill='#ffda96')
draw.text((1226,31),'DRIVER STUDIES    /    1.75 m figure',font=font(17),fill='#fff4d9')
for i,name in enumerate(names):
    x,y=16+(i%4)*395,83+i//4*310
    panel(board,views/(name+'-full.jpg'),x,y,383,264)
    draw.text((x+1,y+270),name,font=font(20),fill='#fff4d9')
    row=Image.new('RGB',(1920,373),'#102433')
    d=ImageDraw.Draw(row)
    photo=references[name]
    match=photo if isinstance(photo,Path) else next(photos.glob(photo),None)
    for j,a in enumerate(['4','15','full','photo']):
        path=views/f'{name}-{a}.jpg' if j<3 else match
        if path and path.is_file():panel(row,path,j*480,0,478,330)
        d.text((j*480+12,337),[name+'    /    4 m','15 m','Overall','Local reference' if match else 'Reference unavailable'][j],font=font(21),fill='#ffda96')
    row.save(local/(name+'.jpg'),quality=93)
board.save(base/'overview.jpg',quality=94)
print('Sheets',len(names))
