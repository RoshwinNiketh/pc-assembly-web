"""Prepare measured photographic surface maps, never AI-generated product artwork.

Pixels are calibrated to the PCB envelope in layouts.json. Raised parts receive
their own projected maps; their image is removed from the PCB underneath them.
Source downloads are preserved unchanged. Run with the system Python + Pillow.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import json, hashlib

ROOT=Path(__file__).resolve().parents[1]
REF=ROOT/'assets-src/references/motherboards'
OUT=ROOT/'assets-src/textures/motherboards'
OUT.mkdir(parents=True,exist_ok=True)
layouts=json.loads((REF/'layouts.json').read_text(encoding='utf-8'))
for name in ['b550m','b550i']:
    Image.open(REF/(name+'-front.png')).convert('RGBA').transpose(Image.Transpose.ROTATE_90).save(REF/(name+'-oriented.png'))

for id,s in layouts.items():
    source=Image.open(REF/s['image']).convert('RGBA')
    # Avoid transparent-black fringes in UV maps. The original alpha is not a PCB silhouette.
    top=Image.new('RGB',source.size,(24,26,27));top.paste(source,mask=source.getchannel('A'))
    top.save(OUT/(id+'_surface.jpg'),quality=97,subsampling=0)
    clean=top.copy();d=ImageDraw.Draw(clean)
    base=(26,27,28) if 'b550' not in id else (30,30,28)
    for h in s['heatsinks']:d.polygon([tuple(p) for p in h['poly']],fill=base)
    d.rectangle(s['socket'],fill=base)
    for b in s.get('brackets',[]):d.rectangle(b,fill=base)
    # Connector internals are actual open meshes; no photograph of a closed slot below them.
    for x in s['dimms']:d.rectangle((x-8,s['dimmEnds'][0],x+8,s['dimmEnds'][1]),fill=base)
    for x,y,end,_ in s['pcie']:d.rectangle((x,y-6,end+24,y+6),fill=base)
    for x,y,end in s['pcieX1']:d.rectangle((x,y-6,end,y+6),fill=base)
    if s.get('battery'):
        x,y,r=s['battery'];d.ellipse((x-r,y-r,x+r,y+r),fill=base)
    clean.save(OUT/(id+'_pcb.jpg'),quality=97,subsampling=0)
    grid=top.copy();draw=ImageDraw.Draw(grid)
    l,t,r,b=s['pcbPixels'];w,h=s['sizeMm']
    for u in range(0,int(w)+1,10):
        x=l+u/w*(r-l);draw.line((x,t,x,b),fill=(80,180,190),width=1)
        if u%20==0:draw.text((x+2,t+4),str(u),fill=(255,120,70))
    for v in range(0,int(h)+1,10):
        y=t+v/h*(b-t);draw.line((l,y,r,y),fill=(80,180,190),width=1)
        if v%20==0:draw.text((l+3,y+2),str(v),fill=(255,120,70))
    grid.crop((max(0,l-40),max(0,t-40),min(top.width,r+10),min(top.height,b+10))).save(REF/(id+'_calibrated.jpg'),quality=93)
    io=Image.open(REF/s['ioImage']).convert('RGBA')
    bb=io.getchannel('A').getbbox();io=io.crop(bb)
    bg=Image.new('RGB',io.size,(38,39,40));bg.paste(io,mask=io.getchannel('A'))
    bg.resize((1600,450),Image.Resampling.LANCZOS).save(OUT/(id+'_io.jpg'),quality=97,subsampling=0)
    print(id,'PCB',s['sizeMm'],'source pixels',top.size,'I/O crop',bb)

# Record origin and integrity of every downloaded reference. Do not represent them as licensed art.
known={
 'asus-front':'https://dlcdnwebimgs.asus.com/gain/8B4FE1A6-E69B-4214-A278-8FB708F3AD97/w2500/h1830',
 'asus-angle-left':'https://dlcdnwebimgs.asus.com/gain/552ADA59-70E4-4AD6-AC6C-0FB4F655E9DC/w2500/h1830',
 'asus-angle-right':'https://dlcdnwebimgs.asus.com/gain/D0C27B57-3E37-4AE5-92BE-A0C592CBD573/w2500/h1830',
 'asus-io':'https://dlcdnwebimgs.asus.com/gain/34ABEFAB-DC00-445C-81F7-349F321A4859/w2500/h1830',
 'asus-manual':'https://dlcdnets.asus.com/pub/ASUS/mb/Socket%20AM5/ROG%20STRIX%20B650-A%20GAMING%20WIFI/E20268_ROG_STRIX_B650-A_GAMING_WIFI_UM_WEB.pdf',
 'msi-1':'https://storage-asset.msi.com/global/picture/product/product_1664263772b3786d2325692e608833b79f41e12dd8.webp',
 'msi-2':'https://storage-asset.msi.com/global/picture/product/product_1664263774504a381c6f9401209b6764d0ae455b67.webp',
 'msi-3':'https://storage-asset.msi.com/global/picture/product/product_1664263774ac4e09b0fb84d371147ca9970623fd9b.webp',
 'msi-4':'https://storage-asset.msi.com/global/picture/product/product_1664263776384fb7b068db66c93fc27ce0c388c429.webp',
 'msi-hero':'https://storage-asset.msi.com/global/picture/image/feature/mb/Z790/PRO-Z790-P-WIFI/images/msi-pro_z790-p_wifi-3d2.png',
 'msi-manual':'https://download-2.msi.com/archive/mnu_exe/mb/PROZ790-P_PROZ790-PWIFI.pdf',
 'b550m-front':'https://static.gigabyte.com/StaticFile/Image/Global/f71d1908a477e0c6e66135c54dbd255f/ProductRemoveBg/25219',
 'b550i-front':'https://static.gigabyte.com/StaticFile/Image/Global/24882d3bcdcba9711521ad2788f69000/ProductRemoveBg/25227',
 'b550i-manual':'https://download.gigabyte.com/FileList/Manual/mb_manual_b550i-aorus-pro-ax_e_1101.pdf'
}
extra=REF/'additional-sources.json'
if extra.exists():known.update(json.loads(extra.read_text(encoding='utf-8')))
records=[]
for k,url in known.items():
    p=REF/(k+('.pdf' if k.endswith('manual') else '.png'))
    if p.exists():records.append({'file':p.name,'url':url,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
(REF/'reference-provenance.json').write_text(json.dumps({'retrieved':'2026-10-27','usage':'Local visual reconstruction references. Manufacturer photography and trademarks retain their original ownership; redistribution rights not established.','references':records},indent=2)+'\n',encoding='utf-8')
