from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys
ROOT=Path(__file__).resolve().parents[2]
label=sys.argv[1] if len(sys.argv)>1 else 'baseline'
OUT=ROOT/'test-artifacts/fidelity'/label
ledger=json.loads((ROOT/'assets-src/fidelity/progress.json').read_text(encoding='utf-8'))
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
bold=ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf',19)
def fit(dst,p,rect):
 if not p.exists():return
 im=Image.open(p).convert('RGBA');bb=im.getchannel('A').getbbox()
 if bb:im=im.crop(bb)
 x,y,w,h=rect;im.thumbnail((w,h),Image.Resampling.LANCZOS);dst.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2),im)
def make(ids,name,cols=4):
 rows=(len(ids)+cols-1)//cols;im=Image.new('RGB',(cols*400,rows*400),'#18232b');d=ImageDraw.Draw(im)
 for i,id in enumerate(ids):
  x=i%cols*400;y=i//cols*400;d.text((x+12,y+12),id,font=bold,fill='#e6edec');fit(im,OUT/id/'oblique.png',(x+12,y+55,376,330))
 im.save(OUT/(name+'.jpg'),quality=94)
make([a['id'] for a in ledger['assets']],'all-models',6)
for phase,ids in ledger['phases'].items():make(ids,phase)
views=['face_X+','reverse_X-','top_Y+','bottom_Y-','rear_Z+','front_Z-','oblique']
for a in ledger['assets']:
 id=a['id']
 if not (OUT/id).exists():continue
 im=Image.new('RGB',(1600,800),'#18232b');d=ImageDraw.Draw(im)
 for i,v in enumerate(views):
  x=i%4*400;y=i//4*400;d.text((x+12,y+10),id+' / '+v,font=font,fill='#d9e8e5');fit(im,OUT/id/(v+'.png'),(x+12,y+44,376,342))
 im.save(OUT/id/'all-views.jpg',quality=94)
print('Contact sheets:',label)
