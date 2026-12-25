"""Packs blender/shops.py renders: back walls to game/assets/shops.jpg, front layers to game/assets/shops_f.webp (2 across, 8 down).
Run: python3 tools/pack_shops.py <folder with b00.png f00.png ...>"""
import sys, os
from PIL import Image, ImageFilter, ImageChops, ImageEnhance
D=sys.argv[1]; O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','game','assets')
B=Image.new('RGB',(2048,408*8)); F=Image.new('RGBA',(2048,266*8))
for i in range(16):
    x,y=i%2*1024,i//2
    B.paste(ImageEnhance.Contrast(Image.open(f'{D}/b{i:02d}.png').convert('RGB')).enhance(1.10),(x,y*408))
    f=Image.open(f'{D}/f{i:02d}.png').convert('RGBA'); a=f.getchannel('A'); rgb=ImageEnhance.Contrast(f.convert('RGB')).enhance(1.0)
    # carry the edge colours out into the clear part, so small copies have no dark rim
    fill=rgb.copy(); m=a.point(lambda v:255 if v>200 else 0)
    for r in (2,4,8,16):
        p=Image.composite(fill,Image.new('RGB',f.size),m).filter(ImageFilter.BoxBlur(r)); q=m.filter(ImageFilter.BoxBlur(r)); px,pq,pf,pm=p.load(),q.load(),fill.load(),m.load()
        for v in range(f.height):
            for u in range(f.width):
                if pm[u,v]==0 and pq[u,v]>3: k=255/pq[u,v]; pf[u,v]=tuple(min(255,int(c*k)) for c in px[u,v]); pm[u,v]=255
    fill.putalpha(a); F.paste(fill,(x,y*266))
B.save(O+'/shops.jpg',quality=87); F.save(O+'/shops_f.webp',quality=86,alpha_quality=90,exact=True); print(os.path.getsize(O+'/shops.jpg')//1024,'KB',os.path.getsize(O+'/shops_f.webp')//1024,'KB')
