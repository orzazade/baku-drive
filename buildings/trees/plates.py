"""Lay out Blender proofs beside credited crops from the local street photo cache."""
from pathlib import Path
import json
import re
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
cache = root.parents[1]/'target'
out = root/'views'
photos = out/'photo'
photos.mkdir(parents=True,exist_ok=True)
sizes = json.loads((root/'trees.json').read_text())
# Mapillary key, framing in fractions of the full image, and what the photo establishes.
references = {
    'EldarPineA': (525174751838808,(.39,0,.8,.79),'Umbrella crown'),
    'EldarPineB': (311543320474760,(.49,0,.94,.75),'Trees in a median'),
    'EldarPineC': (465019534566233,(.59,.03,.94,.701),'Azneft pines'),
    'OliveA': (2140144473251246,(.695,0,1,.69),'Seafront evergreen'),
    'OliveB': (1813748725461632,(.273,.16,.475,.636),'Silver foliage'),
    'PlaneA': (558173635172080,(0,0,.248,.631),'Summer plane'),
    'PlaneB': (253743549769720,(0,0,.395,.882),'Bark and branching'),
    'PlaneBare': (253743549769720,(.219,0,.589,.802),'Winter row'),
    'MulberryA': (965029312962830,(0,0,.458,.706),'Pruned courtyard tree'),
    'MulberryBare': (2953612264916079,(.102,0,.267,.96),'Limewashed pollard'),
    'AcaciaA': (171041504828012,(.071,0,.624,.531),'Feather-leaf crown'),
    'CypressA': (6063967137054742,(.319,.117,.489,.698),'Columnar evergreen'),
    'CypressB': (465019534566233,(.754,.168,.92,.687),'Clipped evergreen'),
    'PalmA': (373735590542247,(0,0,.162,.678),'Palm at the kerb'),
    'PalmB': (373735590542247,(0,0,.166,.598),'Fan and trunk'),
    'BushRound': (1164081734053491,(.154,.591,.601,.896),'Clipped shrubs'),
    'BushCloud': (520507695644326,(.38,.16,.526,.519),'28 May planter'),
    'HedgePiece': (6063967137054742,(0,.356,.41,.598),'Clipped hedge'),
    'Oleander': (1507107787381984,(.012,.43,.301,.67),'Flowering median'),
    'TreePit': (466760801102799,(.153,.743,.49,.976),'Dark stone rim'),
}
assert set(references)==set(sizes)


def font(size,bold=False):
    path = '/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf'
    return ImageFont.truetype(path,size)


def source(key):
    for folder in ('trees','planters'):
        candidate = cache/'reference'/folder/(str(key)+'.jpg')
        if candidate.exists():
            break
    else:
        candidate = next((cache/'photos').glob(f'*/*_{key}.jpg'))
    credit = next(l for l in (candidate.parent/'CREDITS.txt').read_text().splitlines() if str(key) in l)
    return Image.open(candidate),re.search(r'by (\S+)',credit)[1],re.search(r'\b20\d\d\b',credit)[0]


def label(draw,x,y,what,size,color='#21352e',bold=False):
    draw.text((x,y),what,font=font(size,bold),fill=color,anchor='lt')


def image(name,dist):
    return Image.open(root/'target'/f'{name}{dist}.jpg')


summary = Image.new('RGB',(1728,1664),'#f2f2e9')
gallery = ImageDraw.Draw(summary)
label(gallery,28,26,'Baku  /  Trees and street planting',40,bold=True)
label(gallery,1146,39,'Height × width in metres    /    Figure 1.75 m',23)
entries = []
for i,(name,(key,frame,caption)) in enumerate(references.items()):
    meta = sizes[name]
    h,w = meta['height_m'],meta['crown_width_m']
    dimensions = f'{h:g} × {w:g} m'
    x,y = 24+i%5*338,94+i//5*388
    summary.paste(image(name,15).resize((326,326),Image.Resampling.LANCZOS),(x,y))
    label(gallery,x+1,y+338,name,21,bold=True)
    label(gallery,x+154,y+340,dimensions,17)
    panel = Image.new('RGB',(1620,703),'#f2f2e9')
    ink = ImageDraw.Draw(panel)
    label(ink,18,17,name,31,bold=True)
    label(ink,406,23,dimensions+'    /    '+str(meta['triangles'])+' triangles',20)
    label(ink,1036,23,'Eye 1.4 m    /    Scale figure 1.75 m',20)
    panel.paste(image(name,4),(12,60))
    panel.paste(image(name,15),(620,60))
    shot,author,year = source(key)
    crop = shot.crop(tuple(round(k*v) for k,v in zip(frame,shot.size*2)))
    crop.thumbnail((380,600),Image.Resampling.LANCZOS)
    panel.paste(crop,(1418-crop.width//2,360-crop.height//2))
    label(ink,16,673,'4 m',17,bold=True)
    label(ink,624,673,'15 m',17,bold=True)
    ink.rectangle((1227,611,1619,659),fill='#f2f2e9')
    label(ink,1234,628,caption+'  /  '+year,16,bold=True)
    label(ink,1234,674,f'Mapillary · {author} · CC BY-SA 4.0',15)
    panel.save(photos/(name+'.jpg'),quality=93,subsampling=0)
    entries.append(f'| [{name}](views/photo/{name}.jpg) | {caption} | [{author}, {year}](https://www.mapillary.com/app/?pKey={key}) |')
summary.save(out/'All.jpg',quality=95,subsampling=0)
sources = root/'SOURCES.md'
sources.write_text(sources.read_text().split('## Comparison sheets')[0].rstrip()+'''

## Comparison sheets

The images in [views/photo](views/photo/) include cropped and resized Mapillary photographs. These sheets share the [CC BY-SA 4.0 licence](https://creativecommons.org/licenses/by-sa/4.0/). The photographs establish local forms and planting. Species are estimates, especially the flowering median, feather-leaf tree, pruned trees and olives. The palm is partly outside the original frame.

| Sheet | Detail | Mapillary contributor and source |
|---|---|---|
'''+ '\n'.join(entries)+'\n')
print('PLATES PASS',len(entries),'comparison sheets and one catalogue')
