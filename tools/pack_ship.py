"""Paints the rescue ship from the maps blender/ship.py baked: game/assets/ship.jpg (left half hull, right half cabin with its light), ship_m.png (red: lit from inside, green: metal) and ship.glb."""
import numpy as np,os,shutil,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); I=H+'/blender/out/'; O=H+'/game/assets/'
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)],np.float32); mix=lambda a,b,k:a+(b-a)*k[...,None]
rng=np.random.default_rng(4); TAB=rng.random((64,64,64)).astype(np.float32)
def noise(p): # smooth noise from a table
    f=np.floor(p); t=p-f; t=t*t*(3-2*t); i=f.astype(int)%64; j=(i+1)%64; o=0
    for a in range(8): q=[(j if a>>k&1 else i)[...,k] for k in range(3)]; w=1; 
    for a in range(8):
        w=1
        for k in range(3): w=w*(t[...,k] if a>>k&1 else 1-t[...,k])
        o=o+w*TAB[(j if a&1 else i)[...,0],(j if a&2 else i)[...,1],(j if a&4 else i)[...,2]]
    return o
fbm=lambda p:noise(p)*.5+noise(p*2.1+7)*.3+noise(p*4.3+3)*.2
F=lambda s:ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',s,index=1)
def stamp(txt,w,h,size): im=Image.new('L',(w,h)); d=ImageDraw.Draw(im); d.text((w/2,h/2),txt,255,F(size),anchor='mm'); return np.asarray(im,np.float32)/255
def put(tex,u,v): # read a picture at 0..1 across, 0..1 down; nothing outside
    h,w=tex.shape; ok=(u>0)&(u<1)&(v>0)&(v<1); return np.where(ok,tex[np.clip((v*h).astype(int),0,h-1),np.clip((u*w).astype(int),0,w-1)],0)
def line(x,step,w,off=0): q=np.abs((x-off)/step-np.round((x-off)/step))*step; return 1-ss(w*.4,w,q)
def hull():
    z=np.load(I+'s_hull.npz'); p=z['pos'];n=z['nor'].astype(np.float32);i=z['id'];ao=z['ao'].astype(np.float32)[...,0]; x,y,h=p[...,0],p[...,1],p[...,2]; ax=np.abs(x)
    side=np.abs(n[...,0])>.72; top=n[...,2]>.72; bot=n[...,2]<-.5; big=fbm(p*.8); fine=fbm(p*5.); streak=fbm(np.stack([x*4,y*4,h*.5],-1))
    white,graph,org,ink=hx('dfe3e2'),hx('2a3238'),hx('e2591b'),hx('1a2126')
    c=np.ones(p.shape,np.float32)*white; me=np.full(x.shape,.12,np.float32); gl=np.zeros(x.shape,np.float32); sk=i==0; on=sk&(ax<6)
    # dark belly, an orange line where it meets the white, and an orange band round the tail
    low=3.35+ss(6,20,y)*.35; c=np.where((on&(h<low))[...,None],graph,c); c=np.where((on&(h>=low)&(h<low+.26))[...,None],org,c)
    band=on&(np.abs(y+15.0-(h-4.7)*.45)<.62)&(h>low); c=np.where(band[...,None],org,c); band=on&(np.abs(y+13.75-(h-4.7)*.45)<.16)&(h>low); c=np.where(band[...,None],org,c)
    nac=sk&(ax>6); c=np.where((nac&(h<4.1))[...,None],graph,c); c=np.where((nac&(y>-5.3)&(y<-4.6))[...,None],org,c)
    # panels: each a slightly different white, seams, rivets
    def panel(a,b,sa,sb,w=.022):
        ia=np.floor(a/sa).astype(int); b2=b+(ia%2)*sb*.5; ib=np.floor(b2/sb).astype(int); return np.maximum(line(a,sa,w),line(b2,sb,w)),TAB[ia%64,ib%64,5],np.maximum(line(a,sa,.10)-line(a,sa,.075),line(b2,sb,.10)-line(b2,sb,.075))
    g1,v1,r1=panel(y,h,1.55,1.18); g2,v2,r2=panel(y,x,1.55,1.18); T=(top|bot); g=np.where(T,g2,g1); v=np.where(T,v2,v1); rv=np.where(T,r2,r1)*(line(y+h*.7+x*.7,.15,.035)); pm=(i==0)|(i==9)|(i==10)
    wing=(i==9)|(i==10); c=np.where((wing&(n[...,2]<-.2))[...,None],graph,c); c=np.where(((i==10)&(h>10.4))[...,None],org,c); c=np.where(((i==9)&(ax>13.9))[...,None],org,c)
    c=np.where(pm[...,None],c*(.95+.06*v)[...,None],c); hatch=pm&(v>.95); c=np.where(hatch[...,None],c*.80,c)
    # the name on both flanks, and a plain ring with a number
    t=stamp('RESCUE 07',1400,240,230); u=np.where(x>0,(y+9.4)/8.2,1-(y+9.4)/8.2); k=put(t,u,1-(h-5.75)/1.4)*(on&side); c=mix(c,ink,k)
    t=stamp('NEW YORK EVACUATION',1500,120,100); k=put(t,np.where(x>0,(y+9.4)/5.2,1-(y+9.4)/5.2),1-(h-5.28)/.42)*(on&side); c=mix(c,ink,k)
    d=np.hypot(y-10.2+0*y,h-5.4); k=((d<.62)&(d>.40)&on&(ax>2.5)); c=np.where(k[...,None],org,c); k=k&(np.abs(((np.arctan2(h-5.4,y-10.2)/np.pi*2)%1)-.5)<.13); c=np.where(k[...,None],white,c)
    # portholes along the cabin, lit from inside
    q=((y+13.2)/1.9)%1*1.9-.95; m=(y>-13.2)&(y<6.0)&~((y>-9.7)&(y<-1.0)&(h>5.1)); rr=lambda a,b,r:np.hypot(np.maximum(np.abs(a)-r,0),np.maximum(np.abs(b)-r*.9,0)); d=rr(q,h-4.62,.20); f=on&side&m
    c=np.where((f&(d<.21))[...,None],hx('3b464d'),c); w=f&(d<.12); c=np.where(w[...,None],hx('f3dcb0'),c); gl=np.where(w,.55-.25*ss(-.3,.4,h-4.62),gl)
    # cockpit glass wraps the nose
    zt=np.interp(y,[11.5,12,15.5,18.5,20.6],[7.5,7.35,6.2,5.0,4.2]); lo=np.interp(y,[12,18.6],[5.75,4.15]); gk=on&(y>12.1)&(y<18.4)&(h>lo); fr=np.minimum(np.minimum(np.abs(ax-.0),np.abs(ax-1.25)),np.minimum(np.abs(y-14.2),np.abs(y-16.4))); gg=gk&(fr>.055)&(h>lo+.09)&(y>12.22)&(y<18.28)
    c=np.where(gk[...,None],hx('20282d'),c); c=np.where(gg[...,None],hx('0a141b')+.05*ss(4,7,h)[...,None],c); me=np.where(gg,1,me); gl=np.where(gg&(h<lo+.45),.07,gl)
    for a,col,mm in((1,'3a4449',.55),(2,'15181a',0),(6,'4a4744',.85),(7,'23292d',.6),(11,'3d464b',.4)): c=np.where((i==a)[...,None],hx(col),c); me=np.where(i==a,mm,me)
    hz=(np.floor((x+y+h)/.24)%2)>0; c=np.where((i==8)[...,None],np.where(hz[...,None],hx('e8a71c'),ink),c)
    # heat colours down the nozzle, petals
    nz=(i==6); a=np.arctan2(h-4.8,ax-8.2); k=ss(-12.4,-15.2,y); c=np.where(nz[...,None],mix(hx('565a5c')*np.ones(3,np.float32),hx('5a3a2a'),k)*(.75+.35*fine)[...,None],c); c=np.where((nz&(line(a,2*np.pi/20,.035)>.4))[...,None],c*.35,c); inn=nz&(np.hypot(ax-8.2,h-4.8)<1.30)&(y>-15.19); hot=ss(-15.2,-13.8,y); c=np.where(inn[...,None],c*.6+hx('5fdcff')*(.55*hot)[...,None],c); gl=np.where(inn,.55*hot**2,gl)
    # ramp tread
    c=np.where(((i==11)&(n[...,2]>.6))[...,None],c*(.85+.3*fine)[...,None],c)
    # seams, rivets, then dirt: streaks under seams, soot behind the engines and by the ramp, mud on the belly
    c=np.where(pm[...,None],c*(1-.50*g)[...,None]*(1-.25*rv)[...,None],c); d=np.clip(ss(.54,.76,streak)*.30+ss(.54,.8,big)*.10,0,.6); d+=ss(-13.5,-17,y)*ss(.35,.7,fine)*.45*(ax<6); d+=ss(2.6,1.2,h)*.35*(i!=11); d=np.clip(d,0,.75)*(~gg)
    c=mix(c,hx('4a4239')*np.ones(3,np.float32),d*.8); c=c*(.96+.08*fine)[...,None]; e=pm&(ss(.62,.70,fbm(p*9))>.5)&(ao<.75); c=np.where(e[...,None],hx('7f8588'),c)
    return c*(.22+.78*np.clip(ao*1.08,0,1))[...,None],np.stack([gl,np.clip(me-d*.5,0,1),np.zeros_like(gl)],-1)
def cabin():
    z=np.load(I+'s_cabin.npz'); p=z['pos'];n=z['nor'].astype(np.float32);i=z['id'].astype(int); L=z['light'].astype(np.float32); x,y,h=p[...,0],p[...,1],p[...,2]; q=y+7.3; fine=fbm(p*14); big=fbm(p*2.2)
    C=dict(zip(range(18),['b9c2c4','767f83','262b2e','d3d8d8','b8471a','8d9599','aab3b5','c9cfcf','c25a16','ffffff','15191c','ffb02a','0d2029','8f9a9d','0b1318','b3261e','ffd9a0','0f3d2a'])); c=np.zeros(p.shape,np.float32); gl=np.zeros(x.shape,np.float32); me=np.full(x.shape,.05,np.float32)
    for k,v in C.items(): c[i==k]=hx(v)
    me[i==5]=.8; me[i==1]=.35; me[i==6]=.2
    # quilted wall pads, stitched seats
    w=i==0; dg=np.maximum(line(q+h,.17,.010),line(q-h,.17,.010)); c=np.where(w[...,None],c*(1-.30*dg)[...,None],c); s=i==4; st=np.maximum(line(q,.8,.007,.4+.13),line(q,.8,.007,.4-.13)); c=np.where(s[...,None],c*(.80+.30*fine)[...,None]*(1-.4*st)[...,None],c); hd=s&(h>3.53)&(n[...,0]<-.5); 
    # floor: raised tread, a yellow line, worn down the middle
    f=i==2; a=(np.floor(q/.08)+np.floor(x/.08)).astype(int)%2; u,v=(q/.08)%1-.5,(x/.08)%1-.5; r=np.where(a>0,np.hypot((u+v)*1.6,(u-v)*.42),np.hypot((u-v)*1.6,(u+v)*.42)); tr=1-ss(.24,.30,r); wear=ss(1.3,.2,np.abs(x))*ss(.35,.7,big); c=np.where(f[...,None],c*(.85+.9*tr*(.6+wear))[...,None]+(.05*wear)[...,None],c); yl=f&(np.abs(x-1.62)<.045)&(fine>.36); c=np.where(yl[...,None],hx('d99a17'),c); me=np.where(f,.25+.4*tr,me)
    # vests and bags: a few colours, net bags under the seats
    k=i==8; j=(np.floor(q/.27).astype(int)*7+np.floor(h/.25).astype(int)*3)%5; B=np.stack([hx(a) for a in('d2601a','c9521a','31424d','d8a01c','5d6468')]); c=np.where((k&(h>4.7))[...,None],B[j]*(.7+.5*fine)[...,None],c); k=k&(h<2.7); c=np.where(k[...,None],hx('343c3f')*(1-.5*np.maximum(line(q+h,.05,.006),line(q-h,.05,.006)))[...,None],c)
    # words
    def say(t,yc,zc,wd,hg,m,col,z0=130): 
        nonlocal c; k=put(stamp(t,int(400*wd/hg*.5)*2//2,200,z0),(yc-q)/wd+.5,.5-(h-zc)/hg)*m; k=np.where(m,k,0); c=mix(c,hx(col)*np.ones(3,np.float32),k)
    W=w&(n[...,0]<-.6)
    for a,t in enumerate(('STRAP IN','HOLD ON','BRACE','SIT DOWN')): say(t,.455+(a%2)*.69+(a//2)*1.6,4.36,.62,.18,W,'2a3338',120)
    D=(i==7)&(n[...,0]<-.6)
    for a,t in enumerate(('MEDICAL','WATER','BLANKETS')): say(t,1.6*0+.34+a*.47,5.30,.40,.13,D,'2a3338',110)
    for a in range(4): say(str(a+1),.4+a*.8,3.67,.20,.16,hd,'f0e6da',170)
    # the front wall faces +... the tail: across is x
    def sayx(t,xc,zc,wd,hg,m,col,sz=120):
        nonlocal c; k=put(stamp(t,int(200*wd/hg),200,sz),.5+(x-xc)/wd,.5-(h-zc)/hg); k=np.where(m,k,0); c=mix(c,hx(col)*np.ones(3,np.float32),k)
    N=n[...,1]<-.6
    c=np.where((((i==13)&N)&(np.abs(h-2.95)<.05))[...,None],hx('d99a17'),c); sayx('CREW ONLY',0,3.45+.0,1.1,.16,(i==13)&N,'2a3338',130)
    k=i==17; gl[k]=.35; c[k]=hx('12633f'); sayx('ALL ABOARD',0,5.52,1.5,.26,k&N,'ffffff',130)
    k=(i==12)&N; gl[i==12]=.55; g=.5+.5*np.sin(x*38+np.sin(h*30)); c[k]=(hx('062029')+hx('0f5a70')*(line(h,.10,.012)*.8)[...,None])[k]; up=h>4.2; wv=np.abs(h-4.5-.10*np.sin(x*17)*np.sin(x*5.1))<.012; c[k&up&wv]=hx('7ff0ff'); bar=k&~up&(((x*12)%1)<.7)&(h<3.68+.34*TAB[np.floor(x*12).astype(int)%64,3,9]); c[bar]=hx('ffb84a')
    k=(i==15)&N; sayx('FIRST AID',-2.2,3.14,.44,.13,k&(x<0),'ffffff',90); sayx('FIRE',2.2,3.14,.36,.16,k&(x>0),'ffffff',110); c[(i==15)&(x<0)&(np.sum(np.abs(c-hx('b3261e')),-1)<.05)]=hx('1f6b46')
    # scuffs, then the light
    lowk=ss(2.9,2.3,h)*.35; d=np.clip(ss(.55,.75,big)*.18+lowk*ss(.3,.7,fine),0,.5)*((i!=9)&(i!=12)); c=mix(c,hx('4c4a45')*np.ones(3,np.float32),d)
    im=[Image.fromarray(np.clip(L[...,k]*60,0,255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(.9)).resize((2048,2048),Image.BICUBIC) for k in range(3)] if 0 else None
    q3=[]
    for k in range(3): a=L[...,k]; P=np.pad(a,1,mode='edge'); st=np.stack([P[1+dy:1+dy+1024,1+dx:1+dx+1024] for dy in(-1,0,1) for dx in(-1,0,1)]); a=np.median(st,0); q3.append(np.asarray(Image.fromarray(a.astype(np.float32),'F').resize((2048,2048),Image.BICUBIC)))
    l=np.maximum(np.stack(q3,-1),0); print('light middle, high',np.median(l[i<9]),np.percentile(l[i<9],97)); l=l/np.percentile(l[i<9],90)*.95; l=l/(1+.18*l); l=np.where(((i==9)|(i==11)|(i==16)|(i==12)|(i==17))[...,None],1.,l)
    lin=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)*l; out=np.where(lin<.0031308,lin*12.92,1.055*np.maximum(lin,1e-6)**(1/2.4)-.055); gl[(i==9)]=1; gl[(i==11)|(i==16)]=.8
    return out,np.stack([gl,me,np.zeros_like(gl)],-1)
A=np.concatenate([np.concatenate(q,1)[None] for q in zip(hull(),cabin())]); f=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); f(A[0]).save(O+'ship.jpg',quality=86,subsampling=0); f(A[1]).resize((2048,1024),Image.BOX).save(O+'ship_m.png',optimize=True); shutil.copy(I+'ship.glb',O+'ship.glb'); print([os.path.getsize(O+k) for k in('ship.jpg','ship_m.png','ship.glb')])
