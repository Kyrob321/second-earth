"""The evacuation camp in the park: aid tent, cot, relief supplies, dropped luggage, a stroller and a generator.
Run: Blender -b --factory-startup --python blender/camp.py"""
import os
HERE=os.path.dirname(os.path.abspath(__file__)); K=open(HERE+'/kit.py').read(); __file__=HERE+'/kit.py'
exec(K[:K.index('# buildings: front face')])
for n_ in('canvas','tarp','card','water','case0','case1','case2','blanket','mattress','web'): M.setdefault(n_+'_k',mat('K '+n_,(.6,.6,.6)))
mix=lambda a,b,t:a+(b-a)*t
def grid(b,F,nu,nv,m,flip=False,wrap=False):
    P=[[F(i/nu,j/nv) for j in range(nv+1)] for i in range(nu+1)]
    for i in range(nu):
        for j in range(nv):
            q=[P[i][j],P[i+1][j],P[i+1][j+1],P[i][j+1]]; b.q(q[::-1] if flip else q,m,[(i/nu,j/nv),((i+1)/nu,j/nv),((i+1)/nu,(j+1)/nv),(i/nu,(j+1)/nv)])
def rbox(x0,y0,z0,x1,y1,z1,m,bev,name='r',rot=None,at=(0,0,0)):
    b=B(); b.box(x0,y0,z0,x1,y1,z1,m); o=b.obj(name,bev,True)
    if rot: o.rotation_euler=rot
    o.location=at; return o
def tube(P,r,m,n=8,name='t'): # a smooth round pipe through the points
    P=[Vector(p) for p in P]; b=B(); u=None; R0=[]
    for a,p in enumerate(P):
        t=(P[min(a+1,len(P)-1)]-P[max(a-1,0)]).normalized(); u=(u-t*u.dot(t)).normalized() if u else t.orthogonal().normalized(); w=t.cross(u); R0.append([p+(u*math.cos(q*2*math.pi/n)+w*math.sin(q*2*math.pi/n))*r for q in range(n)])
    for a in range(len(P)-1):
        for j in range(n): k=(j+1)%n; b.q([R0[a][j],R0[a][k],R0[a+1][k],R0[a+1][j]],m)
    b.q(R0[0][::-1],m); b.q(R0[-1],m); return b.obj(name,0,True)
sel=[]
# ---- the tent, 6 x 8 m, open at both ends. x across, y along the ridge
W,Lh,EV,RG=3.0,4.0,2.25,3.55; bays=3
def roof(s):
    def F(u,v): # u from eave to ridge, v along
        y=mix(-Lh-.12,Lh+.12,v); k=(v*bays)%1 if v<1 else 0; hang=math.sin(math.pi*k)
        z=mix(EV,RG,u)-.17*math.sin(math.pi*u)*(.55+.45*hang)-.075*hang*(1-u*.4); return(s*mix(W+.10,0,u),y,z+.02*math.sin(v*41+u*7)*math.sin(math.pi*u))
    return F
b=B()
for s in(-1,1): grid(b,roof(s),10,36,'canvas_k',flip=s<0)
sel.append(b.obj('roof',0,True))
b=B()
for s in(-1,1): # the hem that hangs from the eaves, in waves
    e=roof(s); grid(b,lambda u,v:(e(0,v)[0]+s*(.03*u+.02*math.sin(v*52)*u),e(0,v)[1],e(0,v)[2]-u*(.24+.05*abs(math.sin(v*math.pi*12)))),2,72,'canvas_k',flip=s>0)
# long walls: canvas with soft vertical folds, one bay on each side rolled up to let people through
for s in(-1,1):
    for i in range(bays):
        if i==(1 if s>0 else 0): continue
        y0=mix(-Lh,Lh,i/bays); y1=mix(-Lh,Lh,(i+1)/bays)
        grid(b,lambda u,v,y0=y0,y1=y1:(s*(W+.05*math.sin(u*31+i)*(.25+v*.75)*(1-v*.55)+.03),mix(y0,y1,u),mix(.03,EV-.04,v)),26,5,'canvas_k',flip=s>0)
sel.append(b.obj('walls',0,True))
for s,i in((1,1),(-1,0)): # the rolled up bay
    y0=mix(-Lh,Lh,i/bays)+.05; y1=mix(-Lh,Lh,(i+1)/bays)-.05
    sel.append(tube([(s*(W+.02),mix(y0,y1,k/8),EV-.17-.03*math.sin(k/8*math.pi)) for k in range(9)],.10,'canvas_k',10))
    for k in(.2,.8): y=mix(y0,y1,k); sel.append(tube([(s*(W+.02)+.115*math.cos(a),y,EV-.18+.115*math.sin(a)) for a in[q*math.pi/5 for q in range(11)]],.014,'web_k',5))
for i in range(bays+1): # frame
    y=mix(-Lh,Lh,i/bays)
    for s in(-1,1):
        sel.append(tube([(s*W,y,0),(s*W,y,EV-.02)],.026,'chrome')); sel.append(tube([(s*W,y,EV-.03),(0,y,RG-.04)],.022,'chrome')); sel.append(tube([(s*W,y,EV-.45),(s*(W-.55),y,EV+.18)],.014,'chrome',6))
        g=(s*(W+1.25),y+(.5 if i==bays else -.5 if i==0 else 0),0.02); sel.append(tube([(s*(W+.08),y,EV-.03),g],.007,'web_k',4)); sel.append(tube([(g[0]+s*.05,g[1],.16),(g[0]-s*.03,g[1],-.05)],.014,'iron',6))
for x,z in((0,RG-.05),(-W,EV-.03),(W,EV-.03)): sel.append(tube([(x,-Lh,z),(x,Lh,z)],.022,'chrome'))
for y in(-2.4,0,2.4): # work lights on the ridge, with their cable
    sel.append(tube([(0,y,RG-.06),(0,y,RG-.34)],.007,'web_k',4)); b=B(); b.cyl((0,y,RG-.42),.17,.09,'web_k',18,r2=.05); sel.append(b.obj('sh',0,False)); b=B(); b.cyl((0,y,RG-.47),.055,.055,'white_k',12); sel.append(b.obj('blb',0,True))
done(sel,'tent')
# ---- a folding cot, 1.95 m along y, with a pillow and a thrown-back blanket
sel=[]
for s in(-1,1):
    sel.append(tube([(s*.36,-.98,.40),(s*.36,.98,.40)],.020,'chrome'))
    for y in(-.78,0,.78): sel.append(tube([(s*.36,y-.13,.40),(-s*.33,y+.13,.02)],.014,'chrome',6))
b=B(); grid(b,lambda u,v:(mix(-.355,.355,u),mix(-.97,.97,v),.425-.055*math.sin(math.pi*u)*(1+.2*math.sin(v*9))),8,16,'mattress_k'); grid(b,lambda u,v:(mix(-.355,.355,u),mix(-.97,.97,v),.40-.055*math.sin(math.pi*u)),4,6,'mattress_k',flip=True); sel.append(b.obj('bed',0,True))
def pil(u,v): a=math.sin(math.pi*u)**.45; c=math.sin(math.pi*v)**.45; return(mix(-.25,.25,u),mix(.58,.92,v),.40+.115*a*c+.008*math.sin(u*11+v*7))
b=B(); grid(b,pil,10,8,'white_k'); sel.append(b.obj('pil',0,True))
def bl(u,v): # hangs over one side
    x=mix(-.34,.60,u); over=max(0,x-.37); n=.022*math.sin(v*17+u*5)+.018*math.sin(u*13-v*9)+.012*math.sin(v*31)
    return(min(x,.37)+over*.18+n*(over>0),mix(-.93,.18-.12*math.sin(u*5),v),.455+n*.8-over*1.45+.05*math.exp(-((v-.97)*9)**2))
b=B(); grid(b,bl,22,24,'blanket_k'); sel.append(b.obj('blk',0,True))
done(sel,'cot')
# ---- relief supplies on a pallet: cartons, water, and a second pallet under a tarp
R.seed(3); sel=[]
def pallet(x,y):
    b=B()
    for i in range(7): b.box(x-.6,y-.5+i*.155,.115,x+.6,y-.5+i*.155+.10,.137,'wood' if 'wood' in M else 'ply_k')
    for k in(-.53,0,.44): b.box(x+k,y-.5,0,x+k+.09,y+.54,.115,'ply_k')
    sel.append(b.obj('pal'))
pallet(0,0); pallet(1.42,.1)
for l in range(3):
    for i in range(2):
        for j in range(3):
            if l==2 and (i+j)%2: continue
            x=-.58+i*.59+R.uniform(-.012,.012); y=-.49+j*.345+R.uniform(-.01,.01); z=.14+l*.335; o=rbox(-.285,-.165,0,.285,.165,.325,'card_k',.012,at=(x+.285,y+.165,z),rot=(0,0,R.uniform(-.035,.035))); sel.append(o)
            b=B(); b.box(-.287,-.028,.05,.287,.028,.3262,'web_k'); q=b.obj('tape'); q.location=o.location; q.rotation_euler=o.rotation_euler; sel.append(q)
def tarp(u,v):
    a=2*math.pi*u; sx=abs(math.cos(a))**.35*math.copysign(1,math.cos(a)); sy=abs(math.sin(a))**.35*math.copysign(1,math.sin(a)); f=.03*math.sin(u*70)*(1-v)
    if v<.72: k=v/.72; return(1.42+sx*(.66+f+.05*(1-k)),.1+sy*(.56+f+.05*(1-k)),mix(.06,1.02+.03*math.sin(u*25),k))
    k=(v-.72)/.28; return(1.42+sx*.66*(1-k),.1+sy*.56*(1-k),1.02+.03*math.sin(u*25)*(1-k)+.07*math.sin(k*math.pi/2)+.03*math.sin(k*9+u*12)*(1-k))
b=B(); grid(b,tarp,64,14,'tarp_k'); sel.append(b.obj('tarp',0,True))
for y in(-.18,.38): sel.append(tube([(1.42-.73,y,.12),(1.42-.70,y,1.05),(1.42-.3,y,1.13),(1.42+.3,y,1.13),(1.42+.70,y,1.05),(1.42+.73,y,.12)],.016,'web_k',5))
for i in range(4): # loose packs of water
    x=-.95+(i%2)*.42-.2; y=-.75-(i//2)*.02; z=(i//2)*.235
    for a in range(4):
        for c in range(3): b=B(); q=(x+a*.082,y-c*.082,z); b.cyl(q,.037,.17,'water_k',10,r2=.034); b.cyl((q[0],q[1],z+.17),.034,.03,'water_k',10,r2=.014); b.cyl((q[0],q[1],z+.20),.015,.016,'white_k',8); sel.append(b.obj('w',0,True))
done(sel,'supplies')
# ---- luggage people dropped on the way
def suitcase(m,w,d,h,at,rot,open_=False):
    L=[]; b0=rbox(-w/2,-d/2,.05,w/2,d/2,h,m,.05); L.append(b0)
    for i in range(5): x=-w/2+w*(i+1)/6; b=B(); b.box(x-.010,-d/2-.008,.12,x+.010,d/2+.008,h-.07,m); L.append(b.obj('rib',.005,True))
    b=B(); b.box(-w/2-.004,-.008,.07,w/2+.004,.008,h+.004,'web_k'); L.append(b.obj('zip'))
    for x in(-1,1):
        for y in(-1,1): b=B(); b.cyl((x*(w/2-.06)-.012,y*(d/2-.05),.03),.03,.024,'rubber',12,ax=0); L.append(b.obj('wh',0,False))
        L.append(tube([(x*.10,d*.32,h-.02),(x*.10,d*.32,h+.34)],.009,'chrome',6))
    L.append(tube([(-.115,d*.32,h+.34),(.115,d*.32,h+.34)],.016,'web_k',8)); L.append(tube([(-.09,0,h),(-.07,0,h+.035),(.07,0,h+.035),(.09,0,h)],.011,'web_k',6))
    e=bpy.data.objects.new('e',None); C.objects.link(e)
    for o in L: o.parent=e
    e.rotation_euler=rot; e.location=at; bpy.context.view_layer.update()
    for o in L: mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
    return L
done(suitcase('case0_k',.46,.27,.68,(0,0,0),(0,0,.2))+suitcase('case1_k',.40,.23,.56,(.62,.18,.125),(math.pi/2,0,.9)),'luggage0')
sel=suitcase('case2_k',.50,.29,.74,(0,0,.145),(math.pi/2,0,-.5))
def duf(u,v): a=2*math.pi*u; e=math.sin(math.pi*min(1,max(0,v)))**.28; return(.75+.36*(v*2-1),.62+(.15+.012*math.sin(v*24))*e*math.cos(a),.15+.145*e*math.sin(a)-.015*max(0,-math.sin(a)))
b=B(); grid(b,duf,18,16,'tarp_k'); sel.append(b.obj('duf',0,True))
for y in(-.06,.06): sel.append(tube([(.62,.62+y,.28),(.66,.62+y*1.3,.40),(.84,.62+y*1.3,.41),(.89,.62+y,.28)],.012,'web_k',6))
def bp(u,v): a=2*math.pi*u; e=math.sin(math.pi*min(.999,max(.001,mix(.06,.98,v))))**.4; return(-.62+.16*e*math.cos(a),.42+.11*e*math.sin(a)*(1.25 if math.sin(a)>0 else .8),.02+.46*v)
b=B(); grid(b,bp,18,14,'case1_k'); sel.append(b.obj('bp',0,True))
def shirt(u,v): return(.05+.62*u+.05*math.sin(v*7),-.72+.40*v+.04*math.sin(u*9),.015+.035*abs(math.sin(u*11+v*4))*abs(math.sin(v*8+u*3))+.02*math.sin(math.pi*u)*math.sin(math.pi*v))
b=B(); grid(b,shirt,20,14,'blanket_k'); sel.append(b.obj('sh',0,True))
done(sel,'luggage1')
# ---- a stroller, left behind
sel=[]
for s in(-1,1):
    sel+=[tube([(s*.24,-.42,.10),(s*.25,-.05,.46),(s*.25,.30,.86),(s*.25,.44,1.00)],.013,'chrome'),tube([(s*.24,.36,.12),(s*.25,.02,.52),(s*.25,-.10,.62)],.013,'chrome')]
    for y in(-.42,.36):
        a=[(s*.275,y+.105*math.cos(q*math.pi/10),.115+.105*math.sin(q*math.pi/10)) for q in range(21)]; sel.append(tube(a,.020,'rubber',7)); b=B(); b.cyl((s*.275-.02,y,.115),.035,.04,'chrome',10,ax=0); sel.append(b.obj('hub'))
        for q in range(5): t=q*2*math.pi/5; sel.append(tube([(s*.275,y,.115),(s*.275,y+.10*math.cos(t),.115+.10*math.sin(t))],.006,'chrome',4))
sel.append(tube([(-.25,.44,1.00),(0,.47,1.03),(.25,.44,1.00)],.019,'web_k'))
def seat(u,v): # a sling from footrest to headrest
    y=[-.30,-.24,.06,.22][0]; p=[(-.36,.26),(-.20,.34),(.02,.36),(.12,.55),(.20,.80)]; k=v*4; i=min(3,int(k)); t=k-i; y=mix(p[i][0],p[i+1][0],t); z=mix(p[i][1],p[i+1][1],t); return(mix(-.235,.235,u),y,z-.05*math.sin(math.pi*u)+.10*abs(u*2-1)**4)
b=B(); grid(b,seat,10,16,'case2_k'); grid(b,lambda u,v:tuple(a-c for a,c in zip(seat(u,v),(0,-.012,.02))),10,16,'case2_k',flip=True); sel.append(b.obj('seat',0,True))
def hood(u,v): a=math.pi*u; t=mix(.15,1.75,v); return(.25*math.cos(a),.20-.34*math.sin(t)*math.sin(a)*.9-.02,.66+.30*math.sin(a)*(.35+.65*math.cos(t-.9))+.02)
b=B(); grid(b,hood,16,10,'case2_k'); grid(b,lambda u,v:tuple(q*.98+(0,0,.012)[i] for i,q in enumerate(hood(u,v))),16,10,'case2_k',flip=True); sel.append(b.obj('hood',0,True))
done(sel,'stroller')
# ---- a tow-behind generator with a ladder light mast folded down
sel=[rbox(-.62,-1.0,.42,.62,.85,1.32,'umb_k',.05),rbox(-.66,-1.04,.34,.66,.89,.44,'iron',.015)]
b=B()
for s in(-1,1):
    for i in range(8): b.box(s*.622-.006,-.72+i*.145,.62,s*.622+.006,-.72+i*.145+.075,1.12,'web_k')
b.box(-.40,-1.012,.74,.18,-1.0,1.10,'web_k'); b.box(.28,-1.012,.92,.42,-1.0,1.06,'glow_k'); sel.append(b.obj('lv'))
for s in(-1,1): b=B(); b.cyl((s*.70-.09,-.05,.30),.30,.18,'rubber',26,ax=0); b.cyl((s*.70-.095,-.05,.30),.16,.19,'chrome',18,ax=0); sel.append(b.obj('wh',.02,False)); sel.append(tube([(s*.70,-.05+.40*math.cos(a),.30+.40*math.sin(a)) for a in[q*math.pi/10 for q in range(11)]],.045,'iron',6))
sel+=[tube([(-.4,.85,.40),(0,1.7,.40),(.4,.85,.40)],.03,'iron'),tube([(0,1.62,.40),(0,1.62,.03)],.028,'chrome'),tube([(.38,.45,1.30),(.38,.45,1.62),(.38,.56,1.70)],.035,'chrome',10)]
done(sel,'genny')
bpy.ops.object.select_all(action='DESELECT')
for o in KIT: o.select_set(True)
p=ROOT+'/game/assets/camp.glb'; bpy.ops.export_scene.gltf(filepath=p,use_selection=True,export_format='GLB',export_yup=True,export_apply=True,export_animations=False); print('EXPORTED',os.path.getsize(p))
