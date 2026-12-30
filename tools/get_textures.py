"""Scanned materials from Poly Haven (CC0). Downloads 2K maps to textures/polyhaven, writes game-size copies to game/assets/ph."""
import json,urllib.request,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=H+'/textures/polyhaven/'; O=H+'/game/assets/ph/'; os.makedirs(S,exist_ok=True); os.makedirs(O,exist_ok=True)
SETS={'red_brick':1024,'factory_brick':1024,'brick_wall_003':2048,'brick_wall_10':1024,'concrete_wall_008':1024,'asphalt_02':2048,'concrete_pavement':2048,'concrete_debris':1024}
def g(u):
    for t in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'texture-fetch/1.0'}),timeout=40).read()
        except Exception as e: err=e
    raise err
def one(j):
    k,m,a=j; p=S+f'{k}_{a}.jpg'
    if not os.path.exists(p) or os.path.getsize(p)<1000:
        d=g(json.loads(g(f'https://api.polyhaven.com/files/{k}'))[m]['2k']['jpg']['url']); open(p+'.part','wb').write(d); os.replace(p+'.part',p)
    return j
J=[(k,m,a) for k in SETS for m,a in(('Diffuse','diff'),('nor_gl','nor'),('arm','arm'))]
for k,m,a in ThreadPoolExecutor(4).map(one,J):
    o=O+f'{k}_{a}.jpg'
    if not os.path.exists(o): Image.open(S+f'{k}_{a}.jpg').convert('RGB').resize((SETS[k] if a!='arm' else 512,)*2,Image.LANCZOS).save(o,quality=88)
print('sets',len(SETS),'files',len(os.listdir(O)))
