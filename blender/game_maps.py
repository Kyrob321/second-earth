"""Packs textures for the game: planet pack (R city lights, G cloud, B crack closeness), tileable noise, brick. Run in Blender (uses its numpy)."""
import bpy, os, numpy as np
RT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G=RT+'/game/assets/'; S=bpy.context.scene; S.view_settings.view_transform='Standard'
def load(n):
    i=bpy.data.images.load(f'{RT}/textures/{n}.png'); a=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(a); return a.reshape(i.size[1],i.size[0],4)
def save(n,a,q=90,png=False):
    h,w=a.shape[:2]; p=np.ones((h,w,4),np.float32); p[...,:a.shape[2]]=np.clip(a,0,1); im=bpy.data.images.new(n,w,h,alpha=True); im.pixels.foreach_set(p.ravel()); im.filepath_raw=G+n+('.png' if png else '.jpg'); im.file_format='PNG' if png else 'JPEG'; im.save(quality=q) if not png else im.save()
rng=np.random.default_rng(9)
def tile(n,f,seed): # periodic value noise
    g=np.random.default_rng(seed).random((f,f)).astype(np.float32); u=np.arange(n)/n*f; i=u.astype(int); t=(u-i).astype(np.float32); t=t*t*(3-2*t); j=(i+1)%f
    a=g[i][:,i]*(1-t)+g[i][:,j]*t; b=g[j][:,i]*(1-t)+g[j][:,j]*t; return a*(1-t[:,None])+b*t[:,None]
def fb(n,f,o,s,g=.55): return sum(g**k*tile(n,f*2**k,s+k) for k in range(o))/sum(g**k for k in range(o))
save('noise',np.stack([fb(512,4,7,1),fb(512,8,6,20),fb(512,16,5,40)],-1),png=True)
save('earth_day',load('earth_day')[...,:3],88)
W,H=4096,2048; T=rng.random((64,64,64,3)).astype(np.float32)
def vn(p): 
    i=np.floor(p).astype(np.int32); f=(p-i).astype(np.float32); f=f*f*(3-2*f); r=0
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1): r=r+T[(i[...,0]+dx)&63,(i[...,1]+dy)&63,(i[...,2]+dz)&63]*((f[...,0] if dx else 1-f[...,0])*(f[...,1] if dy else 1-f[...,1])*(f[...,2] if dz else 1-f[...,2]))[...,None]
    return r
P=rng.random((32,32,32,3)).astype(np.float32); lon=(np.arange(W)+.5)/W*2*np.pi-np.pi; crack=np.zeros((H,W),np.float32)
def edge(p):
    i=np.floor(p).astype(np.int32); d1=np.full(p.shape[:2],9.,np.float32); d2=d1.copy()
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                c=i+np.array([dx,dy,dz]); q=c+P[c[...,0]&31,c[...,1]&31,c[...,2]&31]-p; d=np.sqrt((q*q).sum(-1)); d2=np.where(d<d1,d1,np.minimum(d2,d)); d1=np.minimum(d1,d)
    return d2-d1
for r in range(0,H,128):
    la=((np.arange(r,r+128)+.5)/H*np.pi-np.pi/2)[:,None]; p=np.stack([np.cos(la)*np.cos(lon),np.cos(la)*np.sin(lon),np.broadcast_to(np.sin(la),(128,W))],-1).astype(np.float32)
    n=vn(p*5)*.5+vn(p*11)*.28+vn(p*24)*.16+vn(p*52)*.09; w=p+n*.30
    a=np.clip(1-edge(w*5)*2.6,0,1)**2; b=np.clip(1-edge(w*13+5)*2.8,0,1)**2.4; crack[r:r+128]=np.maximum(a,b*.62)*np.clip(.35+1.1*vn(p*16)[...,0],0,1)
save('earth_pack',np.stack([load('earth_night')[...,0],load('earth_cloud')[...,0],crack],-1),90)
# brick 2.2 m x 1.8 m, white-ish so one texture tints to every wall colour; alpha-free normal map beside it
n=1024; bw,bh=.22,.075; X=np.arange(n)/n*2.2; Y=np.arange(n)/n*1.8; row=np.floor(Y/bh).astype(int); xo=(X[None]+(row%2)[:,None]*bw/2)%2.2; col=np.floor(xo/bw).astype(int)
fx=np.minimum(xo%bw,bw-xo%bw); fy=np.minimum(Y%bh,bh-Y%bh)[:,None]; m=np.clip((np.minimum(fx,np.broadcast_to(fy,fx.shape))-.004)/.004,0,1); tone=rng.random((24,10))[row][:,:][np.arange(n)[:,None],col]; nz=fb(n,16,6,70); big=fb(n,2,4,90)
v=(.50+.42*tone)*(.6+.75*nz)*(.75+.45*big); c=np.stack([v,v*.97,v*.95],-1); mo=np.array([.62,.62,.62])*(.5+.6*nz[...,None]); save('brick',c*m[...,None]+mo*(1-m[...,None]),90)
h=m*.7+nz*.35; dx=(np.roll(h,-1,1)-np.roll(h,1,1))*3.0; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*3.0; l=np.sqrt(dx*dx+dy*dy+1); save('brick_n',np.stack([-dx/l*.5+.5,-dy/l*.5+.5,1/l*.5+.5],-1),92); print('MAPS OK')
