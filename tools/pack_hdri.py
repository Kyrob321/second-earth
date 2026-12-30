"""Real skies that light the city. Downloads three 1K HDRIs from Poly Haven (CC0) to textures/polyhaven, turns each one so its light comes from
where the game's sun is, caps the sun (the game's own sun lamp already gives that light), evens out the brightness, and writes
game/assets/hdri/*.hdr (1024 wide) and game/assets/lo/hdri/*.hdr (512 wide, for phones). Needs numpy."""
import json,os,urllib.request,numpy as np
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));S=H+'/textures/polyhaven/';O=H+'/game/assets/hdri/';L=H+'/game/assets/lo/hdri/'
for d in(S,O,L):os.makedirs(d,exist_ok=True)
# name in the game: Poly Haven name, heading of the light (degrees west of straight downtown), brightest value kept, colour balance, contrast
SETS={'day':('urban_street_04',9.5,14,(1,1,1.04),1),'eclipse':('rathaus',0,22,(.74,.90,1.95),1),'fire':('the_sky_is_on_fire',0,16,(1.05,.86,.74),1.35)}
def get(u):return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'texture-fetch/1.0'}),timeout=60).read()
def fetch(n):
    p=S+n+'_1k.hdr'
    if not os.path.exists(p):
        d=get(json.loads(get('https://api.polyhaven.com/files/'+n))['hdri']['1k']['hdr']['url']);open(p+'.part','wb').write(d);os.replace(p+'.part',p)
    return p
def read(p):
    b=open(p,'rb').read();assert b[:2]==b'#?','not an HDR picture';i=b.index(b'\n\n')+2;j=b.index(b'\n',i);q=b[i:j].split();h,w=int(q[1]),int(q[3]);o=j+1;a=np.zeros((h,w,4),np.uint8)
    for y in range(h):
        assert b[o]==2 and b[o+1]==2;o+=4
        for c in range(4):
            x=0
            while x<w:
                n=b[o];o+=1
                if n>128:a[y,x:x+n-128,c]=b[o];o+=1;x+=n-128
                else:a[y,x:x+n,c]=np.frombuffer(b,np.uint8,n,o);o+=n;x+=n
    e=a[...,3:4].astype(np.float32);return np.where(e>0,a[...,:3]*np.exp2(e-136),0).astype(np.float32)
def write(p,a):
    h,w,_=a.shape;m=a.max(2);f,e=np.frexp(m);s=np.where(m>1e-32,f*256/np.maximum(m,1e-32),0)[...,None];r=np.concatenate([np.clip(a*s,0,255),np.where(m>1e-32,e+128,0)[...,None]],2).astype(np.uint8);o=bytearray(f'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y {h} +X {w}\n'.encode())
    for y in range(h):
        o+=bytes([2,2,w>>8,w&255])
        for c in range(4):
            l=r[y,:,c];x=0
            while x<w:
                n=1
                while x+n<w and n<127 and l[x+n]==l[x]:n+=1
                if n>3:o+=bytes([128+n,l[x]]);x+=n;continue
                k=x
                while k<w and k-x<128 and not(k+3<w and l[k]==l[k+1]==l[k+2]==l[k+3]):k+=1
                o+=bytes([k-x])+l[x:k].tobytes();x=k
    open(p,'wb').write(o)
for k,(n,az,cap,bal,con) in SETS.items():
    a=read(fetch(n));h,w,_=a.shape;lum=a@np.array([.2126,.7152,.0722],np.float32);cs=np.cos((np.arange(h)+.5)/h*np.pi-np.pi/2)[:,None]
    # the brightest part of the sky, smoothed, is where its light comes from. In three.js u=.25 looks straight downtown and u grows toward the west
    up=np.minimum(lum[:h//2],np.percentile(lum[:h//2],99.7))*cs[:h//2];col=up.sum(0);K=np.exp(-(np.minimum(np.arange(w),w-np.arange(w))/(w*.03))**2);sm=np.real(np.fft.ifft(np.fft.fft(col)*np.fft.fft(K)));x=int(sm.argmax())
    a=np.roll(a,int(round((.25+az/360)*w))-x,1)*np.array(bal,np.float32);a*=np.maximum(np.roll(lum,int(round((.25+az/360)*w))-x,1)/lum.mean(),1e-4)[...,None]**(con-1);lum=a@np.array([.2126,.7152,.0722],np.float32)
    mean=(lum[:h//2].clip(0,np.percentile(lum,99.5))*cs[:h//2]).sum()/(cs[:h//2].sum()*w);a/=mean;m=a.max(2,keepdims=True);a*=np.minimum(1,cap/np.maximum(m,1e-6))
    write(O+k+'.hdr',a);write(L+k+'.hdr',a.reshape(h//2,2,w//2,2,3).mean((1,3)))
    chk=read(O+k+'.hdr');print(k,n,a.shape,'sun column',x,'mean',float(mean),'round trip error',float(np.abs(chk-a).max()/a.max()),os.path.getsize(O+k+'.hdr')//1024,'KB',os.path.getsize(L+k+'.hdr')//1024,'KB phone')
