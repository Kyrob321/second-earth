"""Paints the two flyers' suits from where each point sits on the body, and writes game/assets/flyers.jpg (colour), flyers_m.png (red glow, green metal, blue cut-out) and copies the models."""
import numpy as np,os,shutil
from PIL import Image
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); I=H+'/blender/out/'; O=H+'/game/assets/'
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); hexc=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
line=lambda d,w:1-ss(w*.55,w,np.abs(d))
def worley(p,s,seed): # distance to the nearest cell edge, and the cell's own number
    r=np.random.default_rng(seed); q=p*s; f=np.floor(q).astype(int); d1=np.full(p.shape[0],9.); d2=d1.copy(); idd=np.zeros(p.shape[0]); tab=r.random((4096,4))
    for o in np.ndindex(3,3,3):
        c=f+np.array(o)-1; h=(c[:,0]*73+c[:,1]*179+c[:,2]*283)%4096; d=np.linalg.norm(c+tab[h,:3]-q,axis=1); n=d<d1; d2=np.where(n,d1,np.minimum(d2,d)); d1=np.where(n,d,d1); idd=np.where(n,tab[h,3],idd)
    return d2-d1,idd
def paint(w):
    z=np.load(I+f'f_{w}.npz'); g=lambda k:z[k].astype(np.float32).reshape(-1,3); bc,al,pos,nor,par,ao=[g(k) for k in('bc','al','pos','nor','par','ao')]; J=lambda k:z['J_'+k]
    x,y,h=pos.T; ax=np.abs(x); arm=par[:,0]; kd=np.round(par[:,1]*4); sk=kd==1; hz=J('Neck')[2]; hip=J('Hips')[2]; kn=J('LeftLeg')[2]; ft=J('LeftFoot')[2]; ey=J('Head')[2]+.075; front=nor[:,1]<0
    A=ao[:,0]; body=arm<.5; leg=body&(h<hip-.02)
    if w=='hero':
        white,navy,gold,cy=hexc('e9ecea'),hexc('12283c'),hexc('d59a2a'),hexc('6ff4ff'); c=np.tile(white,(len(x),1)); gl=np.zeros(len(x)); me=gl.copy()
        # dark flanks: narrow at the ribs, wide at the hip, down the outside of the leg to the knee
        cx=np.where(h<hip-.05,np.abs(ax-.115),0); edge=np.interp(h,[kn,hip-.12,hip,hip+.16,hip+.30,hz-.17],[.0,.0,.115,.088,.112,.30]); torso=body&(h>hip-.06)&(h<hz+.05)
        dT=ax-edge; inn=leg&(h>kn); dL=(np.sign(x)*nor[:,0])*.10-.022
        dark=np.where(torso,ss(-.002,.002,dT),np.where(inn,ss(-.004,.004,dL),0)); da=np.where(arm>.5,np.minimum(1,ss(1.30,1.31,arm)*(1-ss(2.28,2.29,arm))),0); un=arm>.5; dark=np.where(un,da*ss(.05,.12,nor[:,1]*.5+.28),dark)
        c=c*(1-dark[:,None])+navy*dark[:,None]; gl=np.maximum(gl,np.where(torso,line(dT,.0045),0)*(h<hz-.05))
        yoke=torso&(h>hz-.10+ax*.12); 
        # chest: a V of light meeting at a gold star-shaped crest
        v=(h-(hz-.215))-ax*.92; gl=np.maximum(gl,np.where(torso&front&(ax<.155)&(ax>.022),line(v,.0055),0)); cr=np.abs(x)/.040+np.abs(h-(hz-.215))/.056; f=torso&front; c[f&(cr<1.)]=gold; me[f&(cr<1.)]=1; gl=np.where(f&(cr<.55),1,gl)
        # belt, boots, gloves
        bt=h-(hip+.035)+ax*.10*front; b=body&(np.abs(bt)<.022); c[b]=gold; me[b]=1; b=body&front&(ax<.03)&(np.abs(bt)<.030); c[b]=gold*.55; gl=np.where(b&(ax<.017)&(np.abs(bt)<.017),1,gl)
        bo=h-(kn-.045+.075*np.maximum(0,-nor[:,1])); b=body&(bo<0); c[b]=white*.93; me[b]=0; b=b&((bo>-.045)|(h<ft+.035)); c[b]=gold; me[b]=1; gl=np.maximum(gl,np.where(body,line(bo+.012,.0045),0)); b=body&(h<ft-.035); c[b]=navy*.6; me[b]=0
        gv=arm-2.42; b=(arm>.5)&(gv>0); c[b]=gold; me[b]=1; gl=np.maximum(gl,np.where(arm>.5,line(gv-.05,.022),0)); b=arm>2.99; c[b]=navy*.9; me[b]=0
        # fine panel seams
        s=np.maximum.reduce([np.where(torso&~front,line(ax,.0025),0),np.where(torso&front&(h<hz-.29),line(ax,.0022),0),np.where(torso,line(h-(hip+.17)-ax*.35,.0022),0),np.where(leg&(h>kn),line(h-(kn+.09)-.03*np.sin(np.arctan2(y+.02,ax-.12)*2),.0024),0),np.where(arm>.5,line(arm-1.62,.009),0)]); c*=(1-.45*s*(gl<.3))[:,None]
        wv=.965+.035*np.sin(h*2100)*np.sin((x+y)*2100); c*=wv[:,None]; col=hz+.030-.035*np.maximum(0,-nor[:,1]); skin=sk&(h>col)&body; c[skin]=np.clip(bc[skin]*1.05,0,1); me[skin]=0; gl[skin]=0; gl=np.maximum(gl,np.where(sk&body,line(h-col+.008,.004),0))
        # a dark mask across the eyes
        m=skin&(y<J('Head')[1]-.02)&(np.abs(h-ey-.012*np.cos(x*22))<.026+.10*np.maximum(0,ax-.02)*.5)&(ax<.074); c[m]=navy*.8
        o=~sk; c[o]=bc[o]; gl[o]=0; me[o]=0; hr=kd==2; c[hr]=c[hr]*np.array([.55,.42,.36])
        glc=cy
    else:
        blk,pl,mg=hexc('17131d'),hexc('3a3246'),hexc('ff4fae'); e1,i1=worley(pos,9.5,3); e2,i2=worley(pos+.3,26,5); c=blk+(pl-blk)*(.25+.75*i1)[:,None]; c*=(.86+.22*i2)[:,None]
        se=1-ss(.02,.075,e1); s2=1-ss(.02,.09,e2); c*=(1-.75*se)[:,None]*(1-.28*s2)[:,None]; hot=np.clip(1.15-np.hypot(x/.15,(h-(hz-.21))/.22),0,1)*body; hot=np.maximum(hot,np.clip(arm-2.05,0,1)*.95); hot=np.maximum(hot,np.where(leg,np.clip(1-(h-ft)/.36,0,1)*.7,0))
        gl=np.clip((1-ss(.008,.045,e1))*ss(.12,.5,hot)*1.1,0,1); me=np.where(se>.5,.1,.75); cr=np.hypot(x,(h-(hz-.20)))/.034; f=body&front&(np.abs(h-hz+.2)<.1); gl=np.where(f&(cr<1),1,gl); c[f&(cr<1.35)&(cr>1)]*=.2
        hd=par[:,2]>.6; q=hd&sk; c[q]=blk*(1.35-.35*A[q])[:,None]; me[q]=.8; gl[q]=0; b=q&(h>ey+.045)&(ax<.012); c[b]=pl
        ev=(h-ey)-(ax-.035)*.42; eyeb=q&(y<J('Head')[1]-.02)&(ax>.010)&(ax<.062)&(np.abs(ev)<.0125*(1.15-ax*7)); gl=np.where(eyeb,1,gl)
        for k in range(4): b=q&(y<J('Head')[1]-.05)&(ax<.030)&(np.abs(h-(ey-.068-k*.012))<.0028); gl=np.where(b,.55,gl)
        o=~sk; c[o]=blk*.3; gl[o]=0; glc=mg
    ao2=.42+.58*np.clip(A*1.12,0,1); c=np.clip(c*np.where(gl>.5,1,ao2)[:,None],0,1); c=c*(1-gl[:,None])+glc*gl[:,None]
    a=np.where(kd==2,al[:,0],1); f=lambda v:(np.clip(v,0,1)*255).astype(np.uint8); return f(c).reshape(1024,1024,3),np.stack([f(gl),f(me),f(a)],1).reshape(1024,1024,3)
A=[paint(w) for w in('hero','villain')]; Image.fromarray(np.concatenate([a[0] for a in A],1)).save(O+'flyers.jpg',quality=91); Image.fromarray(np.concatenate([a[1] for a in A],1)).save(O+'flyers_m.png',optimize=True)
for w in('hero','villain'): shutil.copy(I+f'fly_{w}.glb',O+f'fly_{w}.glb'); shutil.copy(I+f'stand_{w}.glb',O+f'stand_{w}.glb')
print({f:os.path.getsize(O+f) for f in('flyers.jpg','flyers_m.png','fly_hero.glb','fly_villain.glb')})
