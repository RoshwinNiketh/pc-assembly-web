"""Compose QA sheets from actual exported-GLB renders and saved manufacturer references."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'test-artifacts/motherboards-r002'
REF=ROOT/'assets-src/references/motherboards'
layouts=json.loads((REF/'layouts.json').read_text(encoding='utf-8'))
names=['ASUS ROG STRIX B650-A GAMING WIFI','MSI PRO Z790-P WIFI · DDR5','GIGABYTE B550M DS3H · rev.1.0','GIGABYTE B550I AORUS PRO AX · rev.1.0']
font_path='C:/Windows/Fonts/segoeui.ttf';bold_path='C:/Windows/Fonts/seguisb.ttf'
f=lambda n,b=False:ImageFont.truetype(bold_path if b else font_path,n)
BG='#111b22';FG='#edf2f1';ACC='#83d7bd';MUTED='#abb8bf'
def paste_fit(sheet,im,rect):
    im=im.convert('RGBA');bb=im.getchannel('A').getbbox()
    if bb:im=im.crop(bb)
    x,y,w,h=rect;im.thumbnail((int(w),int(h)),Image.Resampling.LANCZOS)
    sheet.paste(im,(int(x+(w-im.width)/2),int(y+(h-im.height)/2)),im)
overview=Image.new('RGB',(2200,1700),BG);d=ImageDraw.Draw(overview)
d.text((55,25),'PC LABZ / MOTHERBOARD REBUILDS',font=f(36,True),fill=FG)
d.text((55,80),'r002 · Actual GLB renders · Photo-calibrated visual reconstructions',font=f(23),fill=ACC)
for i,(id,s) in enumerate(layouts.items()):
    x=(i%2)*1100;y=130+(i//2)*750
    d.text((x+45,y+15),names[i],font=f(25,True),fill=FG)
    w,h=s['sizeMm'];d.text((x+45,y+55),f'PCB {h:g} × {w:g} mm',font=f(20),fill=MUTED)
    paste_fit(overview,Image.open(OUT/(id+'-angle.png')),(x+35,y+95,1030,620))
d.text((55,1640),'Documented PCB envelopes. Unseen surfaces and undocumented dimensions remain estimates; see the motherboard audit.',font=f(21),fill=MUTED)
overview.save(OUT/'review-overview.png')
compare=Image.new('RGB',(2100,2060),BG);d=ImageDraw.Draw(compare)
for x,label in [(25,'MANUFACTURER REFERENCE'),(725,'EXPORTED GLB / FRONT'),(1425,'EXPORTED GLB / OBLIQUE')]:d.text((x,20),label,font=f(24,True),fill=ACC)
for i,(id,s) in enumerate(layouts.items()):
    y=75+i*480;d.text((25,y),names[i],font=f(23,True),fill=FG)
    im=Image.open(REF/s['image']).convert('RGBA')
    if id=='mb_b550i_aorus':im=im.crop((25,70,880,908))
    paste_fit(compare,im,(25,y+45,650,400))
    for x,view in [(725,'front'),(1425,'angle')]:paste_fit(compare,Image.open(OUT/(id+'-'+view+'.png')),(x,y+45,650,400))
d.text((25,2015),'Reference photography retains manufacturer ownership. This sheet evaluates likeness; it does not certify manufacturing accuracy.',font=f(20),fill=MUTED)
compare.save(OUT/'reference-comparison.jpg',quality=94)
print('Saved review-overview.png and reference-comparison.jpg')
