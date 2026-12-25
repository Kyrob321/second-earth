"""Packs blender/out into game/assets/people.{bin,json}, people.jpg (colour) and people_m.png (red: cut-out, green: clothes that take a tint)."""
import numpy as np,json,os
from PIL import Image,ImageFilter
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); I=H+'/blender/out/'; O=H+'/game/assets/'
def shade(z): # real skin reflects far less light than the photos do; soft shadow in folds, eye sockets and under the chin, redder on skin
    c=z['bc'].astype(np.float32)/255; ao=np.clip(z['ao'].astype(np.float32)/255*1.10,0,1); s=(z['kind']==0)&(ao>0); m=np.median(c[s],0); l=m.mean(); k=np.interp(l,[.30,.72],[.98,.76]); d=m+(c-m)*1.30
    c=np.where(s[...,None],np.clip(d,0,1)*k*np.array([1.,.955,.93]),c); e=np.where(s[...,None],np.array([.75,1.15,1.3]),1.)*np.where(z['kind']==4,.8,1.)[...,None]
    return (np.clip(c*(.30+.70*ao[...,None]**e),0,1)*255).astype(np.uint8)
A=Image.new('RGB',(4096,2048)); M=Image.new('RGB',(4096,2048)); buf=b''; meta=[]
for i in range(8):
    z=np.load(I+f'p{i}.npz'); x,y=i%4*1024,i//4*1024; A.paste(Image.fromarray(shade(z)),(x,y))
    m=np.zeros((1024,1024,3),np.uint8); m[...,0]=z['al']; m[...,1]=np.array(Image.fromarray((z['top']*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))); M.paste(Image.fromarray(m),(x,y))
    j=json.load(open(I+f'j{i}.json')); r=dict(J=j['J'],h=j['h'],z0=j['z0'],lod=[])
    for t in('','lo'):
        d=np.load(I+f'm{i}{t}.npz'); V,T=d['V'].copy(),d['T'].astype(np.uint16); V[:,1]-=j['z0']
        uv=np.stack([(V[:,6]+i%4)/4,(V[:,7]+(1-i//4))/2],1); n=len(V)
        nr=np.zeros((n,4),np.int8); nr[:,:3]=np.round(V[:,3:6]*127); w=np.round(V[:,12:16]*255).astype(np.int32); w[:,0]+=255-w.sum(1)
        e=dict(n=n,t=len(T),o=len(buf)); buf+=V[:,:3].astype('<f4').tobytes()+uv.astype('<f4').tobytes()+nr.tobytes()+V[:,8:12].astype(np.uint8).tobytes()+w.astype(np.uint8).tobytes()+T.astype('<u2').tobytes()
        buf+=b'\0'*(-len(buf)%4); r['lod'].append(e)
    for k in r['J']: r['J'][k][1]-=j['z0']
    meta.append(r)
open(O+'people.bin','wb').write(buf); json.dump(meta,open(O+'people.json','w')); A.save(O+'people.jpg',quality=88); M.resize((2048,1024),Image.BOX).save(O+'people_m.png',optimize=True)
print(len(buf),[os.path.getsize(O+f) for f in('people.jpg','people_m.png')]); A.resize((1600,800)).save(H+'/blender/out/atlas.jpg')
