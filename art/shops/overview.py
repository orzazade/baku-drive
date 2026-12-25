"""Combine the two finished catalogues. No photographs go into this plate."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json

font=lambda size:ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',size)
board=Image.new('RGB',(2400,3670),'#172127')
d=ImageDraw.Draw(board)
for kit,root,y in [('Shops',Path('.'),0),('Roofs',Path('../roofs'),1835)]:
    parts=json.loads((root/(kit.lower()+'.json')).read_text())['pieces']
    d.text((17,y+18),'BAKU    /    '+kit.upper(),font=font(46),fill='#f1d6a2')
    d.text((2360,y+53),f'{len(parts)} pieces',anchor='rm',font=font(29),fill='#bbc8ca')
    board.paste(Image.open(root/'views'/(kit+'.jpg')),(0,y+92))
board.save('views/All.jpg',quality=92)
