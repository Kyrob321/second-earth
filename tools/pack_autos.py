"""Paints the vehicles built by blender/autos.py: game/assets/autos.jpg (colour) and autos_m.png (half size).
autos_m: red 0 glass, .5 nothing, 1 lamp; green under .5 metal, over .5 not metal, rising with roughness; blue 1 where the car's own colour goes.
Each vehicle has a 2048x1024 cell: side view, front and back on the right, half of the top view below, flat swatches at the bottom."""
import json,os,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J=json.load(open(H+'/blender/out/autos.json')); Q=2
F=lambda s,b=1:ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',int(s*Q),index=b)
nm=lambda r:int(128+127*r); mt=lambda r:int(118*r)
#        colour          own colour, surface, lamp or glass
K=dict(paint=((236,236,236),255,nm(.17),128),line=((9,9,10),255,nm(.7),128),soft=((150,150,150),255,nm(.3),128),lite=((255,255,255),255,nm(.12),128),gloss=((10,11,13),255,nm(.12),128),black=((20,21,23),255,nm(.62),128),plast=((30,31,33),255,nm(.8),128),rubber=((9,9,10),255,nm(.95),128),
 chrome=((205,208,212),0,mt(.18),128),satin=((120,124,130),0,mt(.45),128),glass=((9,9,10),0,nm(.04),0),lens=((52,55,60),0,nm(.06),128),white=((226,226,222),0,nm(.42),128),tail=((120,6,8),0,nm(.10),128),tailsw=((168,12,9),0,nm(.12),203),tailon=((235,20,12),0,nm(.12),255),head=((255,248,232),0,nm(.1),255),amber=((205,98,10),0,nm(.15),128),red=((170,14,14),0,nm(.3),128),plate=((228,228,222),0,nm(.4),128),blue=((24,56,122),0,nm(.4),128),gold=((224,164,26),0,nm(.4),128),rev=((205,208,210),0,nm(.12),128))
class Cell:
    def __init__(s,name):
        s.j=j=J[name]; s.S,s.Y0=j['S'],j['Y0']; s.c=Image.new('RGB',(2048*Q,1024*Q),K['paint'][0]); s.m=Image.new('RGB',(2048*Q,1024*Q),(128,K['paint'][2],255)); s.d=(ImageDraw.Draw(s.c),ImageDraw.Draw(s.m))
    def pt(s,v,p):
        S=s.S; a,b=p[:2]
        if v=='side': q=((a-s.Y0)*S,508-b*S)
        elif v=='top': q=((a-s.Y0)*S,512+b*S)
        elif v=='front': q=(1424+(1-a)*S,508-b*S)
        else: q=(1424+(1+a)*S,1020-b*S)
        return q[0]*Q,q[1]*Q
    def pen(s,k): c,t,g,r=K[k]; return c,(r,g,t)
    def poly(s,v,P,k,rad=0,mir=False):
        for sg in((1,-1) if mir else (1,)):
            W=[s.pt(v,(sg*p[0] if mir else p[0],p[1])) for p in P]
            if rad: W=rnd(W,rad*s.S*Q)
            for d,c in zip(s.d,s.pen(k)): d.polygon(W,fill=c)
    def line(s,v,P,k,w=.006,mir=False,close=False):
        for sg in((1,-1) if mir else (1,)):
            W=[s.pt(v,(sg*p[0] if mir else p[0],p[1])) for p in P]; W=W+W[:1] if close else W
            for d,c in zip(s.d,s.pen(k)): d.line(W,fill=c,width=max(1,round(w*s.S*Q)),joint='curve')
    def disc(s,v,x,z,r,k,mir=False,r0=0):
        for sg in((1,-1) if mir else (1,)): a,b=s.pt(v,(sg*x,z)); r_=r*s.S*Q; [d.ellipse((a-r_,b-r_,a+r_,b+r_),fill=c) for d,c in zip(s.d,s.pen(k))]
    def text(s,v,x,z,t,h,k,b=1):
        a,q=s.pt(v,(x,z)); [d.text((a,q),t,c,F(h*s.S,b),anchor='mm') for d,c in zip(s.d,s.pen(k))]
def rnd(P,r,n=6): # round the corners
    o=[];N=len(P)
    for i,p in enumerate(P):
        p=np.array(p,float); a,b=np.array(P[i-1],float),np.array(P[(i+1)%N],float); la,lb=np.linalg.norm(a-p),np.linalg.norm(b-p); q=min(r,la*.48,lb*.48); A,B=p+(a-p)/max(la,1e-6)*q,p+(b-p)/max(lb,1e-6)*q
        for t in np.linspace(0,1,n): o.append(tuple((1-t)**2*A+2*t*(1-t)*p+t*t*B))
    return o
def glasses(c,bars,scr=(.80,.76),side=(-.74,.70),lo=.075,hi=.90,rear=True): # windows, measured along the real pillars
    U=np.array(c.j['unit']); R=np.array(c.j['rings']); n=len(U)
    def G(i,h): h*=len(R)-1; a=min(int(h),len(R)-2); i%=n; k=int(i); f=i-k; e=lambda r:R[r][k]*(1-f)+R[r][(k+1)%n]*f; return e(a)*(1-h+a)+e(a+1)*(h-a)
    def at(fn,i0,i1): # where along the outline a condition changes
        q=np.linspace(i0,i1,4000); v=np.array([fn(np.array([np.interp(t%n,np.arange(n+1),np.append(U[:,k],U[0,k])) for k in(0,1)])) for t in q]); return q[np.argmax(v)] if v.any() else i1
    I=np.linspace(1,n/2-1,60); a=[(G(i,0)[1],G(i,0)[0]) for i in I]; c.poly('top',[(y-.03,x) for y,x in a if x>=0]+[(y+.085,x*1.02) for y,x in a[::-1] if x>=0],'black')
    f=n/4; sf=at(lambda u:u[1]>side[1],0,f); sr=-at(lambda u:u[1]>-side[0],0,f); wf=at(lambda u:u[0]<scr[0],0,f); wr=-at(lambda u:u[0]<scr[1],0,f)
    pan=[('side',sr,sf),('ws',wf,n/2-wf)]+([('rear',-n/2-wr,wr)] if rear else [])
    for nme,a,b in pan:
        for grow,k in((.030,'gloss'),(0,'glass')):
            ga=grow*7; I=np.linspace(a-ga,b+ga,60); l,h=lo-grow*1.1,hi+grow*1.1; P=[G(i,l) for i in I]+[G(i,h) for i in I[::-1]]
            for v,ax in(('side',(1,2)),('top',(1,0)),('front',(0,2)),('rear',(0,2))):
                if v=='front' and nme!='ws' or v=='rear' and nme!='rear' or nme=='side' and v!='side': continue
                if v=='top' and nme!='side': W=[(p[1],abs(p[0])) for p in P if p[0]>=-1e-3]; W=W+[]; x=[(G(n/4 if nme=='ws' else -n/4,q)[1],0) for q in((h,l))]; W=[(p[1],p[0]) for p in P]; c.poly(v,[(y,max(0,q)) for y,q in W],k,0)
                elif v=='side' and nme!='side': c.poly(v,[(p[1],p[2]) for p in P if p[0]>=0],k)
                else: c.poly(v,[(p[ax[0]],p[ax[1]]) for p in P],k,.05 if nme=='side' else .03)
        if nme=='side':
            for y0,y1,w in bars: c.line('side',[(y0,G(0,lo-.03)[2]),(y1,G(0,hi+.03)[2])],'gloss',w)
            c.line('side',[(p[1],p[2]-.008) for p in [G(i,lo-.035) for i in np.linspace(a,b,40)]],'chrome' if c.j['Y0']<0 else 'black',.012)
    return G
def gap(c,v,P,mir=False): # a door gap: a dark line with a bright edge beside it
    o=.007; c.line(v,[(a-o,b) if abs(P[0][1]-P[-1][1])>abs(P[0][0]-P[-1][0]) else (a,b-o) for a,b in P],'lite',.007,mir); c.line(v,P,'line',.007,mir)
curve=lambda P,n=24:[tuple(sum(k*np.array(p) for k,p in zip(((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3),P))) for t in np.linspace(0,1,n)]
def mesh(c,v,P,rows,k='satin',w=.010): # grille: dark opening with bars
    c.poly(v,P,'black',.03,False); xs=[p[0] for p in P]; 
    for z in rows:
        e=[]; 
        for a,b in zip(P,P[1:]+P[:1]):
            if (a[1]-z)*(b[1]-z)<0: e.append(a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1]))
        if len(e)>1: c.line(v,[(min(e)+.02,z),(max(e)-.02,z)],k,w)
def plate(c,v,z):
    w,h=.152,.076; c.poly(v,[(-w-.012,z-h-.012),(w+.012,z-h-.012),(w+.012,z+h+.012),(-w-.012,z+h+.012)],'black',.01); c.poly(v,[(-w,z-h),(w,z-h),(w,z+h),(-w,z+h)],'plate',.01); c.poly(v,[(-w,z+.043),(w,z+.043),(w,z+h),(-w,z+h)],'blue',.008); c.poly(v,[(-w,z-h),(w,z-h),(w,z-h+.018),(-w,z-h+.018)],'gold',.004); c.text(v,0,z+.060,'NEW YORK',.030,'plate'); 0
def arches(c,k,w):
    for y in c.j['wy']: c.disc('side_' if 0 else 'side',y,c.j['wr']*1.03,c.j['wr']*1.15+w,k)
def swatches(c):
    for i,k in enumerate(('paint','black','rubber','chrome','white','tailsw','amber','head','red')):
        for d,q in zip(c.d,c.pen(k)): d.rectangle([(60*i)*Q,870*Q,(60*i+60)*Q,930*Q],fill=q)
def lamp(c,out,sout,proj,drl,sdrl): # headlamp seen from the front and wrapped round the side
    for v,P,m in(('front',out,True),('side',sout,False)): c.poly(v,P,'line',.02,m); q=np.mean(P,0); c.poly(v,[tuple(q+(np.array(p)-q)*np.array([.965,.90])) for p in P],'lens',.02,m)
    for x,z,r in proj: c.disc('front',x,z,r*1.25,'satin',True); c.disc('front',x,z,r,'gloss',True); c.disc('front',x,z,r*.74,'head',True)
    c.line('front',drl,'head',.014,True); c.line('side',sdrl,'head',.014); 
def sedan():
    c=Cell('sedan'); c.poly('side',[(-2.6,0),(2.6,0),(2.6,.262),(-2.6,.262)],'plast'); c.line('side',[(-1.0,.275),(1.0,.275)],'line',.005)
    gap(c,'side',curve([(1.00,.94),(1.05,.70),(1.02,.50),(.93,.27)])); gap(c,'side',curve([(-.05,.95),(-.04,.7),(-.04,.5),(-.05,.27)])); gap(c,'side',curve([(-1.06,.97),(-1.10,.80),(-1.00,.72),(-.93,.27)])); gap(c,'side',curve([(2.02,.80),(1.98,.70),(2.0,.60),(1.83,.42)])); gap(c,'side',curve([(-2.10,.72),(-2.0,.70),(-1.95,.6),(-1.83,.42)]))
    c.line('side',curve([(-1.85,.795),(-.8,.80),(.6,.765),(1.75,.70)],40),'soft',.010); c.line('side',curve([(-1.0,.40),(-.4,.37),(.4,.37),(.98,.42)]),'soft',.010)
    c.poly('side',[(-1.90,.80),(-1.73,.80),(-1.73,.92),(-1.90,.92)],'line',.03); c.poly('side',[(-1.893,.807),(-1.737,.807),(-1.737,.913),(-1.893,.913)],'paint',.03); c.poly('side',[(1.92,.52),(2.06,.52),(2.06,.545),(1.92,.545)],'amber',.01)
    arches(c,'line',.006); glasses(c,((-.05,-.09,.085),(-.98,-.86,.05)))
    # front
    lamp(c,[(.40,.625),(.72,.60),(1.0,.615),(1.0,.735),(.72,.735),(.40,.685)],[(2.6,.615),(2.6,.735),(2.18,.765),(1.93,.79),(2.10,.66)],((.62,.668,.036),(.755,.672,.036)),[(.45,.640),(.72,.618),(.95,.635)],[(2.5,.635),(2.12,.68),(1.99,.765)])
    mesh(c,'front',[(-.40,.625),(.40,.625),(.40,.69),(-.40,.69)],(.645,.668),'satin'); c.line('front',[(-.41,.695),(.41,.695)],'chrome',.014); c.poly('front',[(-.05,.625),(.05,.625),(.05,.69),(-.05,.69)],'chrome',.03)
    mesh(c,'front',[(-.50,.27),(.50,.27),(.60,.36),(.52,.50),(-.52,.50),(-.60,.36)],(.31,.35,.39,.43,.47),'plast',.012); c.poly('front',[(.63,.31),(.77,.32),(.76,.45),(.67,.42)],'black',.03,True); c.disc('front',.71,.375,.034,'satin',True); c.disc('front',.71,.375,.026,'head',True); c.poly('front',[(-1,0),(1,0),(1,.25),(-1,.25)],'plast'); plate(c,'front',.41)
    gap(c,'front',[(-.98,.745),(-.4,.725),(.4,.725),(.98,.745)])
    # rear
    c.poly('rear',[(-1,0),(1,0),(1,.36),(.86,.40),(-.86,.40),(-1,.36)],'plast',.02); T=[(.42,.745),(1.0,.74),(1.0,.885),(.55,.89),(.44,.86)]; c.poly('rear',T,'line',.03,True); c.poly('rear',[(.435,.757),(1,.752),(1,.873),(.555,.878),(.455,.85)],'tail',.03,True); c.line('rear',[(.56,.855),(.95,.850),(.95,.79),(.56,.79)],'tailon',.020,True); c.poly('rear',[(.46,.765),(.62,.763),(.62,.79),(.46,.80)],'rev',.008,True); c.poly('rear',[(.64,.763),(.80,.762),(.80,.782),(.64,.782)],'amber',.006,True)
    c.poly('side',[(-2.6,.74),(-2.24,.755),(-2.06,.86),(-2.12,.90),(-2.6,.89)],'line',.02); c.poly('side',[(-2.6,.752),(-2.245,.767),(-2.08,.86),(-2.13,.888),(-2.6,.878)],'tail',.02); c.line('side',[(-2.5,.853),(-2.2,.853)],'tailon',.018)
    c.poly('rear',[(-.36,.62),(.36,.62),(.40,.81),(-.40,.81)],'soft',.03); c.line('rear',[(-.38,.82),(.38,.82)],'chrome',.016); plate(c,'rear',.715); gap(c,'rear',[(-.42,.90),(-.42,.72),(-.50,.61),(.50,.61),(.42,.72),(.42,.90)]); gap(c,'rear',[(-1,.60),(-.5,.60)]); gap(c,'rear',[(.5,.60),(1,.60)]); c.poly('rear',[(.66,.44),(.84,.44),(.84,.475),(.66,.475)],'red',.01,True); c.text('rear',-.60,.665,'AVENUE',.040,'chrome'); c.text('rear',.60,.665,'2.5 H',.036,'chrome')
    # top: bonnet, boot
    c.line('top',curve([(1.30,.80),(1.7,.80),(2.0,.77),(2.20,.60)]),'line',.007); c.line('top',curve([(2.20,.60),(2.27,.45),(2.29,.2),(2.29,0)]),'line',.007); c.line('top',curve([(1.36,.46),(1.7,.44),(2.0,.38),(2.22,.32)]),'soft',.012); c.line('top',curve([(-1.80,.72),(-2.0,.74),(-2.2,.74),(-2.36,.70)]),'line',.007); c.line('top',[(-1.80,.72),(-1.88,.40),(-1.90,0)],'line',.007)
    glasses(c,((-.05,-.09,.085),(-.98,-.86,.05))); swatches(c); return c
def suv():
    c=Cell('suv'); c.poly('side',[(-2.6,0),(2.6,0),(2.6,.44),(-2.6,.44)],'plast'); c.poly('side',[(-.95,.40),(.95,.40),(.95,.425),(-.95,.425)],'satin',.01)
    gap(c,'side',curve([(1.00,1.07),(1.06,.85),(1.04,.65),(.95,.34)])); gap(c,'side',curve([(-.05,1.09),(-.04,.8),(-.04,.6),(-.05,.34)])); gap(c,'side',curve([(-1.08,1.11),(-1.12,.95),(-1.02,.84),(-.95,.34)])); gap(c,'side',curve([(2.02,1.0),(1.98,.85),(2.0,.7),(1.85,.5)])); gap(c,'side',curve([(-2.14,.80),(-2.0,.78),(-1.95,.7),(-1.86,.5)]))
    c.line('side',curve([(-1.9,.945),(-.8,.95),(.6,.92),(1.8,.87)],40),'soft',.010); c.line('side',curve([(-1.0,.56),(-.4,.53),(.4,.53),(.98,.58)]),'soft',.010); c.poly('side',[(-1.92,.93),(-1.74,.93),(-1.74,1.06),(-1.92,1.06)],'line',.03); c.poly('side',[(-1.913,.937),(-1.747,.937),(-1.747,1.053),(-1.913,1.053)],'paint',.03)
    arches(c,'plast',.075); arches(c,'line',.004); W=((-.05,-.09,.085),(-1.06,-1.02,.075)); glasses(c,W,side=(-.84,.70),scr=(.80,.80))
    lamp(c,[(.46,.79),(.74,.765),(1.0,.775),(1.0,.895),(.74,.90),(.46,.875)],[(2.6,.775),(2.6,.895),(2.18,.925),(1.96,.945),(2.10,.82)],((.65,.828,.040),(.80,.832,.036)),[(.51,.80),(.74,.780),(.96,.792)],[(2.5,.792),(2.14,.83),(2.02,.92)])
    mesh(c,'front',[(-.34,.60),(.34,.60),(.45,.70),(.45,.88),(-.45,.88),(-.45,.70)],(.64,.69,.74,.79,.84),'satin',.014); c.line('front',[(-.45,.885),(-.455,.70),(-.345,.595),(.345,.595),(.455,.70),(.45,.885)],'chrome',.016); c.disc('front',0,.745,.055,'gloss'); c.disc('front',0,.745,.045,'chrome')
    c.poly('front',[(-1,0),(1,0),(1,.44),(.70,.46),(.60,.40),(-.60,.40),(-.70,.46),(-1,.44)],'plast',.02); c.poly('front',[(-.55,.33),(.55,.33),(.50,.39),(-.50,.39)],'line',.02); c.poly('front',[(-.45,.29),(.45,.29),(.45,.32),(-.45,.32)],'satin',.01); c.poly('front',[(.62,.50),(.80,.50),(.79,.60),(.66,.60)],'black',.02,True); c.disc('front',.715,.55,.030,'head',True); plate(c,'front',.50); gap(c,'front',[(-.98,.93),(-.4,.905),(.4,.905),(.98,.93)])
    c.poly('rear',[(-1,0),(1,0),(1,.56),(-1,.56)],'plast',.02); c.poly('rear',[(-.55,.34),(.55,.34),(.50,.42),(-.50,.42)],'satin',.02); c.poly('rear',[(.70,.49),(.90,.49),(.90,.52),(.70,.52)],'red',.01,True)
    T=[(.60,.80),(1.0,.80),(1.0,1.06),(.72,1.07),(.62,1.02)]; c.poly('rear',T,'line',.03,True); c.poly('rear',[(.612,.812),(1,.812),(1,1.048),(.726,1.056),(.634,1.01)],'tail',.03,True); c.line('rear',[(.94,1.02),(.75,1.025),(.70,.93),(.94,.93)],'tailon',.022,True); c.poly('rear',[(.64,.83),(.78,.83),(.78,.875),(.64,.875)],'rev',.01,True); c.poly('rear',[(.80,.83),(.94,.83),(.94,.875),(.80,.875)],'amber',.01,True)
    c.poly('side',[(-2.6,.80),(-2.26,.81),(-2.10,1.0),(-2.16,1.07),(-2.6,1.06)],'line',.02); c.poly('side',[(-2.6,.812),(-2.265,.822),(-2.118,1.0),(-2.17,1.056),(-2.6,1.048)],'tail',.02); c.line('side',[(-2.5,1.02),(-2.22,1.02)],'tailon',.018)
    c.poly('rear',[(-.34,.66),(.34,.66),(.38,.86),(-.38,.86)],'soft',.03); c.line('rear',[(-.58,.875),(.58,.875)],'chrome',.020); plate(c,'rear',.765); gap(c,'rear',[(-.60,1.08),(-.58,.80),(-.70,.60),(.70,.60),(.58,.80),(.60,1.08)]); c.text('rear',-.60,.715,'HARBOR',.040,'chrome')
    c.line('top',curve([(1.32,.86),(1.7,.86),(2.0,.82),(2.18,.66)]),'line',.007); c.line('top',curve([(2.18,.66),(2.25,.5),(2.28,.2),(2.28,0)]),'line',.007); c.line('top',curve([(1.38,.52),(1.7,.50),(2.0,.44),(2.22,.40)]),'soft',.012)
    c.poly('top',[(.18,0),(.18,.42),(-.72,.42),(-.72,0)],'gloss',.04); glasses(c,W,side=(-.84,.70),scr=(.80,.80)); c.line('rear',[(-.02,1.17),(.42,1.21)],'gloss',.016); swatches(c); return c
def van():
    c=Cell('van'); c.poly('side',[(0,0),(4,0),(4,.52),(0,.52)],'plast'); gap(c,'side',curve([(2.40,1.26),(2.30,1.10),(1.98,1.02),(1.90,.52)])); gap(c,'side',[(1.10,2.05),(1.10,.52)]); c.line('side',curve([(1.1,1.03),(1.4,1.03),(1.7,1.01),(2.0,.98)]),'soft',.012); gap(c,'side',curve([(3.0,1.12),(2.95,1.0),(2.9,.9),(2.80,.6)])); arches(c,'plast',.07); arches(c,'line',.004)
    glasses(c,(),side=(-.55,.72),scr=(.82,.80),rear=False)
    lamp(c,[(.50,.80),(1.0,.80),(1.0,1.03),(.62,1.03),(.50,.97)],[(4,.80),(4,1.03),(3.05,1.06),(2.86,1.09),(2.98,.84)],((.70,.90,.052),(.86,.90,.046)),[(.55,.83),(.93,.83)],[(3.3,.83),(3.02,.86),(2.94,1.05)])
    mesh(c,'front',[(-.46,.68),(.46,.68),(.47,1.03),(-.47,1.03)],(.73,.79,.85,.91,.97),'satin',.018); c.line('front',[(-.47,1.035),(-.465,.675),(.465,.675),(.47,1.035)],'chrome',.018,close=True); c.poly('front',[(-1.1,0),(1.1,0),(1.1,.64),(-1.1,.64)],'plast',.02); c.poly('front',[(-.6,.44),(.6,.44),(.6,.53),(-.6,.53)],'line',.02); c.disc('front',.80,.50,.045,'head',True); plate(c,'front',.575); gap(c,'front',[(-1,1.09),(-.4,1.06),(.4,1.06),(1,1.09)])
    c.line('top',curve([(2.72,.86),(2.9,.86),(3.0,.80),(3.08,.62)]),'line',.008); c.line('top',curve([(3.08,.62),(3.12,.4),(3.13,.2),(3.13,0)]),'line',.008); glasses(c,(),side=(-.55,.72),scr=(.82,.80),rear=False); swatches(c); return c
class Bus(Cell): # its own sheet: right side, left side, then front, back, half the roof and the flat swatches
    def __init__(s): s.S=160; s.c=Image.new('RGB',(2048*Q,1536*Q),K['paint'][0]); s.m=Image.new('RGB',(2048*Q,1536*Q),(128,K['paint'][2],255)); s.d=(ImageDraw.Draw(s.c),ImageDraw.Draw(s.m))
    def pt(s,v,p): a,b=p; S=s.S; x,y={'R':((a+6.1)*S,500-b*S),'L':((6.1-a)*S,1010-b*S),'front':(10+(1.32-a)*S,1530-b*S),'rear':(450+(1.32+a)*S,1530-b*S),'top':(900+(a+6.1)*80,1030+b*160)}[v]; return x*Q,y*Q
def bus():
    c=Bus(); K['navy']=((22,50,112),0,nm(.2),128); K['sky']=((70,140,205),0,nm(.2),128); wy=(3.35,-2.75)
    for v in 'RL':
        up=curve([(-6.2,1.42),(-2.5,1.40),(-1.0,1.02),(1.6,.86)],40)+curve([(1.6,.86),(3.5,.76),(5.0,.72),(6.2,.72)],30); c.poly(v,[(6.2,0),(-6.2,0)]+up,'navy'); c.line(v,[(a,b+.045) for a,b in up],'gold',.05); c.line(v,[(a,b+.115) for a,b in up],'sky',.045); c.poly(v,[(-6.2,0),(6.2,0),(6.2,.50),(-6.2,.50)],'plast')
        for y in (-5.2,-4.2,-1.55,.4,1.5,2.5,4.15): c.line(v,[(y,.50),(y,1.36)],'line',.009)
        c.line(v,[(-6.1,.98),(-3.4,.98)],'line',.009); c.poly(v,[(-5.95,1.38),(5.72,1.38),(5.60,2.62),(-5.95,2.62)],'gloss',.10); c.line(v,[(-5.9,2.70),(5.5,2.70)],'line',.012)
        doors=((4.72,.64),(-.55,.72)) if v=='R' else ()
        for k in range(8):
            a,b=-5.60+k*1.4,-5.60+k*1.4+1.31
            if any(a<d+w and b>d-w for d,w in doors):
                for d,w in doors:
                    if a<d+w and b>d-w:
                        if d-w-a>.35: b=d-w-.06
                        elif b-d-w>.35: a=d+w+.06
                        else: b=a
            if b-a>.3 and b<5.65: c.poly(v,[(a,1.46),(b,1.46),(b,2.55),(a,2.55)],'glass',.07); c.line(v,[(a+.04,2.22),(b-.04,2.22)],'black',.022)
        if v=='L': c.poly(v,[(4.30,1.42),(5.50,1.34),(5.42,2.55),(4.30,2.55)],'gloss',.06); c.poly(v,[(4.36,1.48),(5.42,1.40),(5.35,2.48),(4.36,2.48)],'glass',.07); c.line(v,[(4.88,1.45),(4.88,2.48)],'black',.03)
        for d,w in doors:
            c.poly(v,[(d-w-.05,.42),(d+w+.05,.42),(d+w+.05,2.66),(d-w-.05,2.66)],'gloss',.04)
            for s in(-1,1): q=d+s*w/2; c.poly(v,[(q-w/2+.05,.56),(q+w/2-.05,.56),(q+w/2-.05,2.56),(q-w/2+.05,2.56)],'glass',.06); c.line(v,[(d+s*.09,1.0),(d+s*.09,1.9)],'gold',.022)
            c.poly(v,[(d-w,.42),(d+w,.42),(d+w,.47),(d-w,.47)],'gold')
        for y in(-5.7,-3.9,-1.7,.9,2.2,4.1 if v=='L' else 3.98): c.poly(v,[(y-.05,.60),(y+.05,.60),(y+.05,.65),(y-.05,.65)],'amber',.01)
        # an advert between the wheels, with the fleet number and name above the windows
        if v=='L': A=(-2.0,2.6); c.poly(v,[(A[0],.60),(A[1],.60),(A[1],1.28),(A[0],1.28)],'satin',.02); c.poly(v,[(A[0]+.03,.63),(A[1]-.03,.63),(A[1]-.03,1.25),(A[0]+.03,1.25)],'red',.01); c.text(v,.3,1.02,'WAX CITY RECORDS',.30,'plate'); c.text(v,.3,.75,'TWO FLOORS OF VINYL',.14,'gold')
        c.text(v,-3.6,2.80,'NEW YORK CITY BUS',.15,'navy'); c.text(v,4.7 if v=='L' else 3.0,1.20,'4417',.13,'navy')
        for y in wy: c.disc(v,y,.49,.61,'plast'); c.disc(v,y,.49,.585,'line')
        c.poly(v,[(5.60,.74),(6.2,.74),(6.2,.98),(5.72,.98)],'line',.04); c.poly(v,[(5.63,.76),(6.2,.76),(6.2,.96),(5.74,.96)],'lens',.04)
    for v in('front','rear'):
        c.poly(v,[(-1.4,0),(1.4,0),(1.4,.72 if v=='front' else 1.42),(-1.4,.72 if v=='front' else 1.42)],'navy')
        if v=='front': c.line(v,[(-1.4,.765),(1.4,.765)],'gold',.05); c.line(v,[(-1.4,.835),(1.4,.835)],'sky',.045)
        else: c.line(v,[(-1.4,1.465),(1.4,1.465)],'gold',.05); c.line(v,[(-1.4,1.535),(1.4,1.535)],'sky',.045)
    v='front'; c.poly(v,[(-1.4,1.18),(1.4,1.18),(1.4,2.95),(-1.4,2.95)],'gloss',.05)
    for s in(-1,1): c.poly(v,[(s*.015,1.28),(s*1.16,1.32),(s*1.13,2.50),(s*.015,2.50)],'glass',.09)
    lampP=[(.70,.76),(1.4,.76),(1.4,1.0),(.76,1.0)]; c.poly(v,lampP,'line',.05,True); c.poly(v,[(.725,.78),(1.4,.78),(1.4,.98),(.78,.98)],'lens',.05,True)
    for x in(.87,1.06): c.disc(v,x,.88,.078,'satin',True); c.disc(v,x,.88,.064,'head',True)
    c.poly(v,[(1.17,.82),(1.24,.82),(1.24,.94),(1.17,.94)],'amber',.01,True); c.text(v,0,1.03,'4417',.12,'navy'); c.poly(v,[(-1.4,0),(1.4,0),(1.4,.40),(-1.4,.40)],'plast'); plate(c,v,.90); c.text(v,0,.894,'BUS 4417',.055,'blue')
    v='rear'; c.poly(v,[(-1.0,1.62),(1.0,1.62),(1.0,2.95),(-1.0,2.95)],'gloss',.08); c.poly(v,[(-.92,1.72),(.92,1.72),(.92,2.50),(-.92,2.50)],'black',.04)
    for i in range(9): c.line(v,[(-.88,1.77+i*.083),(.88,1.77+i*.083)],'satin',.020)
    c.poly(v,[(-.95,.70),(.95,.70),(.95,1.36),(-.95,1.36)],'line',.03); c.poly(v,[(-.935,.715),(.935,.715),(.935,1.345),(-.935,1.345)],'navy',.03); [c.line(v,[(-.78,.80+i*.05),(-.18,.80+i*.05)],'black',.020) for i in range(9)]; plate(c,v,.98) if 0 else None; c.text(v,.42,1.12,'4417',.20,'plate')
    for z,k in((.78,'tailon'),(1.00,'tail'),(1.22,'amber'),(1.60,'tailon'),(1.82,'rev')): c.disc(v,1.12,z,.092,'line',True); c.disc(v,1.12,z,.080,k,True)
    c.poly(v,[(-1.4,0),(1.4,0),(1.4,.62),(-1.4,.62)],'plast')
    for y in np.arange(-5.5,5.6,1.1): c.line('top',[(y,0),(y,1.3)],'soft',.014)
    for i,k in enumerate(('paint','black','rubber','chrome','white','tailsw','amber','head','red')):
        for d,q in zip(c.d,c.pen(k)): d.rectangle([(1000+60*i)*Q,1370*Q,(1060+60*i)*Q,1430*Q],fill=q)
    r=np.random.default_rng(8); A=np.asarray(c.c.resize((2048,1536),Image.BOX),np.float32).copy(); v=np.arange(1536)[:,None]; z=np.where(v<510,(500-v)/160,np.where(v<1020,(1010-v)/160,(1530-v)/160))*np.ones((1,2048)); n=sum(np.asarray(Image.fromarray((r.random((1536//s_+2,2048//s_+2))*255).astype(np.uint8)).resize((2048,1536),Image.BICUBIC),np.float32)/255*w for s_,w in((90,.5),(24,.3),(6,.2)))
    low=np.clip(1-(z-.3)/1.0,0,1)**1.6; low[1020:,870:]=.06; low[1365:1435,990:]=0; g=np.clip(low*(.25+1.1*n)-.05,0,1)[...,None]*.40; A=A*(1-g)+np.array([104,96,86])*g*.9
    Image.fromarray(np.clip(A,0,255).astype(np.uint8)).save(H+'/game/assets/bus.jpg',quality=90); Image.fromarray(np.asarray(c.m.resize((1024,768),Image.BOX))).save(H+'/game/assets/bus_m.png',optimize=True)
bus()
C=[sedan(),suv(),van()]
for i,ch in enumerate('ABCDEFGHJKLMNPRSTUVWXYZ0123456789'): # letters for the plates; the game picks seven per car
    for d,k in zip(C[0].d,(0,1)): d.rectangle([(20+i*40)*Q,944*Q,(60+i*40)*Q,1000*Q],fill=C[0].pen('plate')[k]); d.text(((40+i*40)*Q,972*Q),ch,C[0].pen('blue')[k],F(50),anchor='mm')
rng=np.random.default_rng(5)
A=np.concatenate([np.asarray(c.c.resize((2048,1024),Image.BOX),np.float32) for c in C]); M=np.concatenate([np.asarray(c.m.resize((1024,512),Image.BOX)) for c in C])
def cloud(h,w,s): return np.asarray(Image.fromarray((rng.random((h//s+2,w//s+2))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),np.float32)/255
for i,c in enumerate(C): # road dirt, thicker low down and behind the wheels
    v=np.arange(1024)[:,None]; z=np.where(v<512,(508-v)/c.S,(1020-v)/c.S)*np.ones((1,2048)); u=np.arange(2048)[None,:]; low=np.clip(1-(z-.15)/.75,0,1)**1.8; low[512:,:1420]=.05; low[860:,:1420]=0; n=cloud(1024,2048,90)*.5+cloud(1024,2048,24)*.3+cloud(1024,2048,6)*.2; g=np.clip(low*(.25+1.1*n)-.05,0,1)[...,None]*.42; P=A[i*1024:(i+1)*1024]; P[:]=P*(1-g)+np.array([104,96,86])*g*.9
os.makedirs(H+'/game/assets',exist_ok=True); im=Image.fromarray(np.clip(A,0,255).astype(np.uint8)); im.save(H+'/game/assets/autos.jpg',quality=91); Image.fromarray(M).save(H+'/game/assets/autos_m.png',optimize=True); print(im.size,[os.path.getsize(H+'/game/assets/'+f) for f in('autos.jpg','autos_m.png')])
