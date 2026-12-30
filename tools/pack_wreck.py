"""The broken street. Bakes one 9.6 m tile of smashed road slab into two pictures the ground shader (surface.js, WRECK) digs into:
wreck.png   red = height of the slab tops, green = distance to the nearest wide crack (0 to 30 cm), blue = distance to the nearest thin crack
wreck_n.png the lie of every slab and shard as a normal map.
Plates are jagged Voronoi cells; along some of the wide cracks they are smashed into shards. No downloads. Needs numpy. Takes about a minute."""
import numpy as np,os
from PIL import Image
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','game','assets');N=2048;T=9.6;rng=np.random.default_rng(11)
g=(np.arange(N,dtype=np.float32)+.5)/N*T;X,Z=np.meshgrid(g,g)
fx=np.fft.fftfreq(N,1/N);FR=np.hypot(*np.meshgrid(fx,fx))
def noise(lo,hi,p=1.6,s=None):   # tileable noise with waves between lo and hi per tile
    r=np.random.default_rng(s);f=np.fft.fft2(r.standard_normal((N,N)));k=np.where((FR>=lo)&(FR<=hi),1/np.maximum(FR,1)**p,0);n=np.real(np.fft.ifft2(f*k));return (n/n.std()).astype(np.float32)
# jagged edges: bend the plan a lot slowly, a little quickly
w=lambda s:.085*noise(2,8,1.2,s)+.017*noise(12,60,1.1,s+1)+.006*noise(60,400,.6,s+2)
wx=X+w(1);wz=Z+w(4)
near=lambda a:(a+T/2)%T-T/2
def pts(n,j):  # evenly loose points
    c=[]
    while len(c)<n:
        b=max(rng.random((24,2))*T,key=lambda q:min([np.hypot(*near(q-o)) for o in c]or[9]));c.append(b+rng.normal(0,j,2))
    return np.array(c,np.float32)
def cells(C,keep):  # which plate each spot is in, and how far to its nearest broken edge
    best=np.full((N,N),1e9,np.float32);idn=np.zeros((N,N),np.int16)
    for i,(a,b) in enumerate(C):
        d=near(wx-a)**2+near(wz-b)**2;m=d<best;best[m]=d[m];idn[m]=i
    dist=np.full((N,N),9,np.float32);br=np.random.default_rng(5).random((len(C),len(C)));br=np.triu(br)+np.triu(br,1).T;ox=near(wx-C[idn,0]);oz=near(wz-C[idn,1])
    for j,(a,b) in enumerate(C):
        vx=near(a-C[:,0]);vz=near(b-C[:,1]);l=np.hypot(vx,vz);ok=(l>1e-3)&(l<T*.45)&(br[:,j]<keep)
        if not ok.any():continue
        L=np.where(ok,l,1)[idn];d=L/2-(ox*(vx/np.where(ok,l,1))[idn]+oz*(vz/np.where(ok,l,1))[idn]);d=np.where(ok[idn],np.abs(d),9);dist=np.minimum(dist,d)
    return idn,dist,ox,oz
A=pts(26,.12);ia,da,oa,za=cells(A,.86);B=pts(330,.05);ib,db,ob,zb=cells(B,.72)
# where the slab is smashed to shards: beside some stretches of the wide cracks
sm=np.clip((noise(1,4,.8,7)*.55+.62-da*2.6)*2.2,0,1);sm=sm*sm*(3-2*sm)
r=np.random.default_rng(9);ha=r.uniform(-.55,0,len(A));ta=r.normal(0,.2,(len(A),2));hb=r.uniform(-1,.15,len(B));tb=r.normal(0,.9,(len(B),2))
h=ha[ia]+ta[ia,0]*oa+ta[ia,1]*za+sm*(.42*hb[ib]+tb[ib,0]*ob*.42+tb[ib,1]*zb*.42)
db=np.where(sm>.12,db+(1-sm)*.05,9)
chip=noise(40,300,.7,12)
h=h-.16*np.exp(-np.maximum(da,0)/.05)*(1+.5*chip)-.10*sm*np.exp(-np.maximum(db,0)/.02)*(1+.5*chip)
h=(h-np.percentile(h,.3))/(np.percentile(h,99.7)-np.percentile(h,.3));h=np.clip(h,0,1).astype(np.float32)
amp=.15;s=N/T;gx=(np.roll(h,-1,1)-np.roll(h,1,1))*amp*s/2;gz=(np.roll(h,-1,0)-np.roll(h,1,0))*amp*s/2;gx=np.clip(gx,-1.6,1.6);gz=np.clip(gz,-1.6,1.6)
l=np.sqrt(gx*gx+gz*gz+1);nn=np.stack([-gx/l*.5+.5,-gz/l*.5+.5,1/l*.5+.5],2)
o=np.stack([h,np.clip(da/.30,0,1),np.clip(db/.12,0,1)],2)
# rows run south to north in the picture so that v grows with z in the game (three.js flips pictures)
for f,a in(('wreck.png',o),('wreck_n.png',nn)):Image.fromarray((a[::-1]*255+.5).astype(np.uint8)).save(os.path.join(H,f),optimize=True)
print('wide cracks',float((da<.03).mean()),'smashed',float((sm>.3).mean()),[os.path.getsize(os.path.join(H,f))//1024 for f in('wreck.png','wreck_n.png')],'KB')
