"""New York kit: taller buildings, landmarks, cars, bikes, carts, the two flyers and the rescue ship. Run by kit.py (shares its builders)."""
import bmesh
M.setdefault('blu_k',mat('Car blu',(.1,.2,.4)))
def frm(b,s0,s1,y,x,z0,z1,m): b.box(min(s0,s1),y,z0,max(s0,s1),x,z1,m)
W=16.0
def pane(b,x,u0,z0,u1,z1,m): b.q([(x,u0,z0),(x,u1,z0),(x,u1,z1),(x,u0,z1)],m,[(u0,z0),(u1,z0),(u1,z1),(u0,z1)])
def facade(name,seed,fl,fh,g,wall,trim,bays,pier,sp,style,dep=14,w=W,setb=None,win='mix'):
    """piers and spandrels in relief over a plane of panes; far version is a box with flat panes"""
    H=g+fl*fh+1.2
    def pk(): return (pick() if R.random()<.3 else ('glassw' if R.random()<.5 else 'glassb')+'_k') if win=='curtain' else pick()
    for lo in(0,1):
        R.seed(seed); b=B(); cw=w/bays; f0=.0; r=.28
        b.box(-dep,.02 if lo else 0,0,-(0.0 if lo else r+.05),w-(.02 if lo else 0),H-.05,wall)
        for f in range(fl):
            z=g+f*fh
            for i in range(bays):
                u=i*cw; k=pk(); pane(b,.03 if lo else -r,u+pier/2,z+sp*.5,u+cw-pier/2,z+fh-sp*.5,k)
                if not lo and style!='curtain': # sash bars, sill
                    b.box(-r,u+cw/2-.03,z+sp*.5,-r+.05,u+cw/2+.03,z+fh-sp*.5,'frame'); b.box(-r,u+pier/2,z+fh*.5-.03,-r+.06,u+cw-pier/2,z+fh*.5+.03,'frame')
                    if style!='loft': b.box(-r,u+pier/2-.06,z+sp*.5-.12,.10,u+cw-pier/2+.06,z+sp*.5,trim)
                    if style=='apt' and R.random()<.22: b.box(-r,u+cw/2-.4,z+sp*.5,.32,u+cw/2+.4,z+sp*.5+.45,'stone')
        if not lo:
            for i in range(bays+1):
                u=min(max(i*cw-pier/2,0),w-pier/2) if 0<i<bays else (0 if i==0 else w-pier/2); e=.12 if style in('deco','loft') else (.05 if style=='curtain' else 0)
                b.box(-r-.05,u,g,e,u+(pier if 0<i<bays else pier/2),H-1.0,'frame' if style=='curtain' else wall)
            for f in range(fl+1): z=g+f*fh; b.box(-r-.05,0,z-sp*.5,0.0 if style!='curtain' else .02,w,z+sp*.5,'frame' if style=='curtain' else(trim if style=='loft' and f%4==0 else wall))
        # cornice and parapet
        co=.7 if style in('loft','iron') else .25
        b.box(-dep,-.02 if not lo else .02,H-1.05,co*.5,w-.02 if lo else w+.02,H-.6,trim); b.box(-dep,-.02 if not lo else .02,H-.6,co,w-.02 if lo else w+.02,H,trim)
        if style=='iron' and not lo:
            for i in range(bays*3): b.box(-.1,(i+.3)*w/bays/3,H-1.4,co*.8,(i+.55)*w/bays/3,H-1.0,trim)
        # ground floor: piers, sign band; shop windows are added per lot in the game
        pane(b,.03 if lo else -.35,.2,.45,w-.2,3.5,'glass'); b.box(-.4,0,3.5,.10,w,g,trim)
        if not lo:
            for i in range(5): u=i*w/4; b.box(-.4,max(0,u-.3),0,.08,min(w,u+.3),3.5,trim)
            b.box(-.36,0,0,.04,w,.45,'stone')
        # side windows, so corner buildings are not blank
        for s,y in((-1,-.03),(1,w+.03)):
            for f in range(fl):
                for i in range(5):
                    x=-dep+.9+i*2.65; z=g+f*fh+sp*.5; ww=1.5 if style!='curtain' else 2.3; p=[(x,y,z),(x+ww,y,z),(x+ww,y,z+fh-sp),(x,y,z+fh-sp)]; b.q(p if s<0 else p[::-1],pk())
                    if not lo and style!='curtain': b.box(x-.08,min(y,y+s*.10),z-.14,x+ww+.08,max(y,y+s*.10),z,trim); b.box(x+ww/2-.03,min(y,y+s*.04),z,x+ww/2+.03,max(y,y+s*.04),z+fh-sp,'frame'); b.box(x,min(y,y+s*.04),z+(fh-sp)*.5-.03,x+ww,max(y,y+s*.04),z+(fh-sp)*.5+.03,'frame')
        if setb: # stepped crown
            zz=H
            for q,(ins,hh) in enumerate(setb):
                b.box(-dep+ins*.6,ins,zz,-ins,w-ins,zz+hh,wall); n=max(2,int((w-2*ins)/2.4))
                for f in range(int(hh//fh)):
                    for i in range(n): u=ins+(i+.25)*(w-2*ins)/n; pane(b,-ins+.03,u,zz+f*fh+.8,u+(w-2*ins)/n*.55,zz+f*fh+fh-.5,pk())
                b.box(-dep+ins*.6-.1,ins-.12,zz+hh-.4,-ins+.15,w-ins+.12,zz+hh,trim); zz+=hh
        elif not lo or 1: # roof: tank or bulkhead
            if seed%2 or style in('apt','iron'):
                cx,cy=-7,w*.35
                for dx in(-1.1,1.1):
                    for dy in(-1.1,1.1): b.bar((cx+dx,cy+dy,H-.2),(cx+dx,cy+dy,H+3.2),.1,'iron')
                b.cyl((cx,cy,H+3.2),2,3.8,'wood',14); b.cyl((cx,cy,H+7),2.15,1.5,'wood',14,.05)
            b.box(-11,w*.6,H-.1,-6,w*.9,H+3,wall)
        done([b.obj('x')],name+('_lo' if lo else ''))
facade('bld6',61,9,3.7,5.2,'lime_k','stone',5,.75,1.1,'loft')
facade('bld7',62,12,3.5,5.2,'tan','lime_k',6,.95,1.2,'deco',setb=((2.0,7.2),(4.2,7.2)))
facade('bld8',63,16,3.6,5.6,'shipd_k','frame',8,.10,.35,'curtain',win='curtain')
facade('bld9',64,11,3.2,4.6,'red','stone',6,1.35,1.3,'apt')
facade('bld10',65,5,4.0,5.0,'cream_k','cream_k',6,.55,.8,'iron')
# landmarks (one each, real proportions, a bit shorter)
def grid(b,x0,y0,x1,y1,z0,z1,fw,fh,m,wm,frac=.55):
    b.box(x0,y0,z0,x1,y1,z1,m)
    for (ax,c,a0,a1,s) in((0,x0-.05,y0,y1,-1),(0,x1+.05,y0,y1,1),(1,y0-.05,x0,x1,-1),(1,y1+.05,x0,x1,1)):
        n=max(1,int((a1-a0)/fw)); cw=(a1-a0)/n
        for i in range(n): # continuous vertical window strips with dark spandrels
            u0=a0+i*cw+cw*(1-frac)/2; u1=u0+cw*frac; f=int((z1-z0)/fh)
            for j in range(f):
                z=z0+j*fh+.9; k=pick(); p=[(c,u,zz) if ax==0 else (u,c,zz) for u,zz in((u0,z),(u1,z),(u1,z+fh-1.2),(u0,z+fh-1.2))]
                b.q(p if (s>0)==(ax==0) else p[::-1],k)
R.seed(5); b=B(); wm='glass'
grid(b,-14,-32,14,32,0,22,4.0,4.4,'lime_k',wm); grid(b,-13,-24,13,24,22,82,3.4,5.0,'lime_k',wm)
grid(b,-12,-19,12,19,82,180,3.2,5.0,'lime_k',wm); grid(b,-10,-14,10,14,180,232,3.0,5.0,'lime_k',wm); b.box(-8,-10,232,8,10,240,'lime_k')
b.cyl((0,0,240),5.5,10,'stone',12,4.4); b.cyl((0,0,250),4.2,34,'glassb_k',12,3.2); [b.bar((5*math.cos(a),5*math.sin(a),250),(3.4*math.cos(a),3.4*math.sin(a),282),.55,'spire_k') for a in np.arange(0,6.28,math.pi/4)]
b.cyl((0,0,284),3.4,8,'spire_k',12,1.1); b.cyl((0,0,292),.7,48,'spire_k',8,.12); done([b.obj('esb')],'esb')
# Flatiron: narrow rounded prow toward the park (-y, where the player comes from)
R.seed(8); b=B(); L_=58; H=87; pl=[(-1.3,-L_/2),(1.3,-L_/2)]
def ring(o=0): return [(-1.6-o,-L_/2+1.6),(-1.0-o*.5,-L_/2+.3-o),(1.0+o*.5,-L_/2+.3-o),(1.6+o,-L_/2+1.6),(13+o,L_/2),(-13-o,L_/2)]
def prism(z0,z1,o,m):
    r=ring(o); n=len(r)
    for i in range(n): j=(i+1)%n; l=math.dist(r[i],r[j]); b.q([(*r[i],z0),(*r[j],z0),(*r[j],z1),(*r[i],z1)],m,[(0,z0),(l,z0),(l,z1),(0,z1)])
    b.q([(*p,z1) for p in r],m); b.q([(*p,z0) for p in r[::-1]],m)
prism(0,14,.25,'stone'); prism(14,72,0,'lime_k'); prism(72,H-3,.25,'lime_k'); prism(H-3,H-1.4,1.0,'stone'); prism(H-1.4,H,1.7,'stone'); prism(14,14.8,.7,'stone'); prism(70.5,71.6,.7,'stone')
r=ring(0); nfl=20
for i in range(6):
    p,q=r[i],r[(i+1)%6]; l=math.dist(p,q); n=max(1,int(l/2.6)); d=((q[0]-p[0])/l,(q[1]-p[1])/l); nm=(d[1],-d[0])
    for f in range(nfl):
        z=1.0+f*4.15
        for k in range(n):
            u0=(k+.24)*l/n; u1=(k+.76)*l/n; o=.32
            b.q([(p[0]+d[0]*u+nm[0]*o,p[1]+d[1]*u+nm[1]*o,zz) for u,zz in((u0,z),(u1,z),(u1,z+2.4),(u0,z+2.4))],pick())
done([b.obj('flat')],'flatiron')
R.seed(9); b=B(); grid(b,-12,-12,12,12,0,120,4,4.6,'lime_k',wm,.45); b.box(-13,-13,120,13,13,124,'stone'); grid(b,-10.5,-10.5,10.5,10.5,124,142,4,5,'lime_k',wm,.4)
for i in range(7): t=i/7; e=10.5*(1-t); e2=10.5*(1-(i+1)/7)+.8; b.box(-e,-e,142+i*6,e,e,148+i*6,'copper_k' if i%1==0 else 'stone')
b.cyl((0,0,184),2.4,5,'gold_k',10,1.6); b.cyl((0,0,189),1.6,6,'gold_k',10,.05)
for s,ax in((-1,1),(1,1),(-1,0),(1,0)):
    c=[(0,s*12.1-(.15 if s<0 else 0),100) ,(s*12.1-(.15 if s<0 else 0),0,100)][0 if ax else 1]; b.cyl(c,4.2,.3,'clock_k',24,ax=1 if ax else 0)
done([b.obj('clock')],'clocktower')
# ---------- vehicles: lofted bodies
def loft(b,st,m,cap=True):
    for k in range(len(st)-1):
        A_,B_=st[k],st[k+1]; n=len(A_)
        for i in range(n-1): b.q([A_[i],A_[i+1],B_[i+1],B_[i]],m if isinstance(m,str) else m(k,i,n))
    if cap: b.q(st[0][::-1],m if isinstance(m,str) else m(0,-1,0)); b.q(st[-1],m if isinstance(m,str) else m(len(st)-2,-1,0))
exec(open(HERE+'/cars.py').read())
b=B(); b.box(-.34,-.16,0,.34,.02,.17,'amber_k'); d=B()
PR=lambda b,x,ya,yb,za,zb_,uv:b.q([(x,ya,za),(x,yb,za),(x,yb,zb_),(x,ya,zb_)],'print_k',[(uv[0],uv[1]),(uv[2],uv[1]),(uv[2],uv[3]),(uv[0],uv[3])])
CZ=-1.46 # the sign sits this far above the road, the door stripes hang down from it
for s in(-1,1): PR(d,s*.934,-.38-.96*s,-.38+.96*s,.50+CZ,.74+CZ,(.0,.755,1.,.995))
done([b.obj('x',.02),d.obj('y')],'cabtop')
b=B(); b.box(-.6,-.12,0,.6,.12,.05,'iron'); b.box(-.6,-.12,.05,-.05,.12,.17,'red_l'); b.box(.05,-.12,.05,.6,.12,.17,'energy_k')
for s in(-1,1): PR(b,s*.998,-1.02*s,1.02*s,.50-1.80,.96-1.80,(.005,.262,.995,.488))
done([b.obj('x')],'copbar')
# ---------- e-bike and first-person bars (+y is forward)
def tube(b,pts,r,m,n=10,sub=4,closed=False): # a smooth round pipe through the points
    P=[Vector(p) for p in pts]; Q=[]; N=len(P); G=(lambda i:P[i%N]) if closed else (lambda i:P[max(0,min(N-1,i))])
    for i in range(N if closed else N-1):
        a,c,d,e=G(i-1),G(i),G(i+1),G(i+2)
        for k in range(sub): t=k/sub; Q.append(.5*((2*c)+(d-a)*t+(2*a-5*c+4*d-e)*t*t+(3*c-a-3*d+e)*t**3))
    if not closed: Q.append(P[-1])
    M_=len(Q); u=None; S_=[]
    for i in range(M_):
        t=((Q[(i+1)%M_]-Q[i-1]) if closed else (Q[min(M_-1,i+1)]-Q[max(0,i-1)])).normalized(); u=t.orthogonal().normalized() if u is None else (u-t*u.dot(t)).normalized(); w=t.cross(u)
        S_.append([Q[i]+(u*math.cos(k*2*math.pi/n)+w*math.sin(k*2*math.pi/n))*r for k in range(n)])
    for i in range(M_ if closed else M_-1):
        A_,B_=S_[i],S_[(i+1)%M_]
        for k in range(n): h=(k+1)%n; b.q([A_[k],A_[h],B_[h],B_[k]],m)
    if not closed: b.q(S_[0][::-1],m); b.q(S_[-1],m)
def bike(b):
    bl='bike_k'; dk='iron'; ch='chrome'; ring=lambda y,r,k=16:[(0,y+r*math.cos(a*2*math.pi/k),.34+r*math.sin(a*2*math.pi/k)) for a in range(k)]
    for y in(.66,-.55):
        tube(b,ring(y,.315),.030,'rubber',8,2,True); tube(b,ring(y,.283),.013,ch,6,2,True)
        for k in range(14): a=k*math.pi/7; b.bar((.03 if k%2 else -.03,y,.34),(0,y+.28*math.cos(a),.34+.28*math.sin(a)),.0022,ch)
        b.cyl((-.06,y,.34),.05 if y>0 else .085,.12,dk,14,ax=0)
    for y,a0,a1 in((.66,.35,2.5),(-.55,.5,3.3)): # mudguards
        for k in range(12):
            a,c=a0+(a1-a0)*k/12,a0+(a1-a0)*(k+1)/12; p=lambda t,x,r=.365:(x,y+r*math.cos(t),.34+r*math.sin(t)); b.q([p(a,-.045),p(a,.045),p(c,.045),p(c,-.045)],bl); b.q([p(c,-.045,.36),p(c,.045,.36),p(a,.045,.36),p(a,-.045,.36)],dk)
    # step-through frame, battery, seat, stem, fork
    tube(b,[(0,.50,.92),(0,.36,.62),(0,.12,.42),(0,-.10,.34)],.042,bl,12); tube(b,[(0,-.10,.32),(0,-.17,.60),(0,-.24,.86)],.026,bl); tube(b,[(0,-.24,.86),(0,-.25,.95)],.016,ch); tube(b,[(0,.47,1.12),(0,.52,.80),(0,.54,.72)],.026,dk)
    for s in(-1,1):
        tube(b,[(s*.055,.55,.74),(s*.058,.59,.56),(s*.055,.66,.34)],.017,dk); tube(b,[(s*.02,-.10,.33),(s*.05,-.32,.335),(s*.06,-.55,.34)],.014,bl); tube(b,[(s*.02,-.21,.76),(s*.055,-.40,.55),(s*.06,-.55,.34)],.012,bl)
    b.box(-.045,.02,.50,.045,.30,.60,dk); b.box(-.047,.10,.54,.047,.22,.555,'energy_k')
    loft(b,[[(math.cos(t*math.pi/6)*w,y,z+math.sin(t*math.pi/6)*h) for t in range(13)] for y,w,h,z in((-.02,.022,.018,.965),(-.10,.038,.026,.965),(-.22,.075,.032,.968),(-.33,.105,.040,.975),(-.40,.095,.036,.985),(-.43,.05,.02,.985))],'rubber')
    b.cyl((-.05,-.10,.32),.075,.018,ch,18,ax=0)
    # swept bar, soft grips, brake levers, cables, dashboard
    tube(b,[(-.385,.375,1.150),(-.30,.42,1.158),(-.20,.475,1.150),(-.08,.49,1.125),(.08,.49,1.125),(.20,.475,1.150),(.30,.42,1.158),(.385,.375,1.150)],.0125,ch,10,5)
    for s in(-1,1):
        tube(b,[(s*.265,.442,1.158),(s*.325,.408,1.156),(s*.392,.371,1.150)],.0185,'rubber',12); tube(b,[(s*.390,.372,1.150),(s*.400,.367,1.149)],.021,dk,12,1)
        tube(b,[(s*.225,.478,1.150),(s*.27,.500,1.140),(s*.33,.480,1.128),(s*.385,.450,1.118)],.0065,dk,8); b.box(min(s*.205,s*.245),.445,1.135,max(s*.205,s*.245),.49,1.168,dk)
        tube(b,[(s*.215,.49,1.145),(s*.16,.60,1.13),(s*.07,.62,1.02),(s*.03,.55,.86)],.004,'rubber',6)
    b.box(-.055,.425,1.128,.055,.505,1.146,dk); tube(b,[(.15,.478,1.150),(.15,.470,1.172)],.019,ch,12,1)
    # wire basket on the front
    rec=lambda x,y0,y1,z:[(-x,y0,z),(-x,y1,z),(x,y1,z),(x,y0,z)]
    for z,x,y0,y1,r in((1.02,.185,.60,.94,.007),(.93,.172,.61,.92,.0035),(.85,.160,.62,.90,.0035),(.78,.150,.63,.885,.006)):
        c=rec(x,y0,y1,z); [b.bar(c[k],c[(k+1)%4],r,dk) for k in range(4)]
    for k in range(9): t=k/8*2-1; b.bar((t*.185,.94,1.02),(t*.150,.885,.78),.003,dk); b.bar((t*.185,.60,1.02),(t*.150,.63,.78),.003,dk); b.bar((t*.150,.63,.78),(t*.150,.885,.78),.003,dk)
    for s in(-1,1): [b.bar((s*.185,.60+k*.0567,1.02),(s*.150,.63+k*.0425,.78),.003,dk) for k in range(1,6)]
    b.cyl((0,.90,.72),.035,.05,ch,14,ax=1); b.cyl((0,.948,.72),.029,.006,'head',14,ax=1); b.bar((0,.60,.76),(0,.92,.75),.012,dk); b.box(-.04,-.925,.62,.04,-.90,.67,'tail')
b=B(); bike(b); done([b.obj('x',0,True)],'ebike')
b=B(); b.box(-.35,-.45,0,.35,.45,.05,'iron'); b.box(-.14,.30,0,.14,.5,.85,'bike_k'); done([b.obj('x')],'dock')
b=B(); b.box(-.22,-.05,0,.22,.05,.10,'iron'); b.box(-.45,-.12,.1,.45,.12,2.0,'bike_k'); b.box(-.38,-.13,.9,.38,.13,1.8,'glassb_k'); done([b.obj('x')],'kiosk')
# hot dog cart with umbrella, news stand, sidewalk shed, wire basket, subway rail
b=B(); b.box(-.85,-.5,.35,.85,.5,1.05,'chrome'); b.box(-.9,-.55,1.05,.9,.55,1.10,'white_k'); b.box(-.5,-.3,1.1,.1,.3,1.22,'chrome'); [b.cyl((.55,y,1.1),.05,.2,c,8) for y,c in((-.3,'red_k'),(-.15,'amber_k'),(0,'red_k'))]
for s in(-1,1): b.cyl((s*.88-.04,-.2,.27),.27,.08,'rubber',14,ax=0)
b.bar((.0,.2,1.1),(.0,.2,2.3),.025,'chrome')
for k in range(8): a,c=k*math.pi/4,(k+1)*math.pi/4; b.q([(0,.2,2.72),(1.35*math.cos(a),.2+1.35*math.sin(a),2.2),(1.35*math.cos(c),.2+1.35*math.sin(c),2.2)],'umb_k' if k%2 else 'umb2_k'); b.q([(1.35*math.cos(a),.2+1.35*math.sin(a),2.2),(1.35*math.cos(a),.2+1.35*math.sin(a),2.05),(1.35*math.cos(c),.2+1.35*math.sin(c),2.05),(1.35*math.cos(c),.2+1.35*math.sin(c),2.2)],'umb_k' if k%2 else 'umb2_k')
done([b.obj('x')],'cart')
# newsstand: an open steel booth, magazines on the back wall, on the counter front and on both ends
b=B(); b.box(-1,-1.7,0,-.9,1.7,2.5,'shipd_k'); b.box(-1,-1.7,0,.95,1.7,.10,'iron'); [b.box(-1,s*1.7-.04,0,1,s*1.7+.04,2.5,'shipd_k') for s in(-1,1)]; b.box(-1.15,-1.85,2.42,1.45,1.85,2.50,'chrome'); b.box(-1.1,-1.8,2.50,1.40,1.8,2.90,'shipd_k')
b.box(.62,-1.66,.10,.96,1.66,.92,'shipd_k'); b.box(.55,-1.68,.92,1.12,1.68,.97,'chrome'); [b.box(.96,s*1.62-.05,0,1.06,s*1.62+.05,2.45,'chrome') for s in(-1,1)]; [b.box(-.86,-1.6,z,-.70,1.6,z+.03,'chrome') for z in(.98,1.46,1.94)]
nw=lambda p,u0,v0,u1,v1: b.q(p,'news_k',[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
nw([(-.72,-1.6,1.0),(-.72,1.6,1.0),(-.72,1.6,2.40),(-.72,-1.6,2.40)],0,.25,1,1); nw([(1.0,-1.54,.16),(1.0,1.54,.16),(.965,1.54,.90),(.965,-1.54,.90)],0,.5,1,1); nw([(1.41,-1.78,2.52),(1.41,1.78,2.52),(1.41,1.78,2.88),(1.41,-1.78,2.88)],0,0,1,.25)
nw([(-.8,-1.75,.5),(.8,-1.75,.5),(.8,-1.75,2.2),(-.8,-1.75,2.2)],0,.25,.5,1); nw([(.8,1.75,.5),(-.8,1.75,.5),(-.8,1.75,2.2),(.8,1.75,2.2)],.5,.25,1,1)
for i in range(9): y=-1.45+i*.29; b.box(.70,y,.97,1.02,y+.22,1.0+.05*(i%3+1),('white_k','red_k','umb_k')[i%3])
b.box(-.3,-1.2,2.38,.3,1.2,2.41,'shop'); done([b.obj('x')],'newsstand')
b=B() # shed: 8 m long, covers the sidewalk; x from 0 (building) to -3.6 (kerb) becomes +x toward the street
for y in(0.1,2.7,5.3,7.9):
    for x in(.25,3.5): b.bar((x,y,0),(x,y,3.0),.045,'chrome')
    b.bar((.25,y,.3),(3.5,y,2.9),.025,'chrome')
b.box(0,0,3.0,3.8,8,3.12,'ply_k'); b.box(3.72,0,3.1,3.8,8,4.1,'shed_k'); b.box(0,0,3.12,3.7,.08,4.1,'shed_k'); [b.box(.25,y-.04,2.86,3.6,y+.04,3.0,'ply_k') for y in np.arange(.4,8,1.2)]
done([b.obj('x')],'shed')
b=B()
for k in range(14): a=k*math.pi/7; b.bar((.24*math.cos(a),.24*math.sin(a),0),(.31*math.cos(a),.31*math.sin(a),.85),.012,'sign_g_k' if 0 else 'iron')
b.cyl((0,0,0),.2,.6,'leaf',10,.27); b.cyl((0,0,.83),.32,.04,'iron',14); done([b.obj('x')],'basket')
b=B() # subway entrance (scenery)
for s in(-1,1): b.box(s*1.3-.08,0,0,s*1.3+.08,5,.25,'stone'); [b.bar((s*1.3,y,.25),(s*1.3,y,1.15),.018,'sign_g_k' if 0 else 'iron') for y in np.arange(.1,5,.22)]; b.bar((s*1.3,0,1.15),(s*1.3,5,1.15),.03,'iron'); b.cyl((s*1.3,0,0),.06,2.6,'iron',8); b.cyl((s*1.3,0,2.6),.2,.36,'sign_g_k',12,.17)
b.box(-1.35,4.95,0,1.35,5.1,1.2,'iron'); [b.box(-1.2,.1+i*.6,.02-.0*i,1.2,.1+(i+1)*.6-.1,.03,'stone' if i<2 else 'rubber') for i in range(8)]
done([b.obj('x')],'subway')
b=B(); b.cyl((0,0,0),.10,3.4,'iron',8); b.cyl((0,0,3.4),.16,.1,'iron',8); b.cyl((0,0,3.5),.2,.4,'lamp',10,.14); done([b.obj('x')],'parklamp')
# ---------- the two flyers, 1.95 m, flying toward +y
def tube(pts,rad,m,n=12):
    v=[];f=[]; k=len(pts); P_=[Vector(p) for p in pts]
    for i,p in enumerate(P_):
        t=(P_[min(i+1,k-1)]-P_[max(i-1,0)]).normalized(); s=t.cross(Vector((0,0,1))); s=s.normalized() if s.length>.05 else Vector((1,0,0)); u=s.cross(t); rx,ry=rad[i] if isinstance(rad[i],tuple) else (rad[i],rad[i])
        v+=[tuple(p+s*rx*math.cos(a)+u*ry*math.sin(a)) for a in np.linspace(0,2*math.pi,n,False)]
    for i in range(k-1): f+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
    f+=[tuple(range(n))[::-1],tuple(range((k-1)*n,k*n))]; me=bpy.data.meshes.new('t'); me.from_pydata(v,[],f); me.materials.append(M[m]); o=bpy.data.objects.new('t',me); C.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=1; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return o
def flyer(name,k,body,trim,glow,armor):
    o=[tube([(0,-.10,0),(0,.06,0),(0,.22,.01),(0,.40,.015),(0,.52,.01),(0,.58,.01)],[(.15*k,.11*k),(.145*k,.105*k),(.165*k,.115*k),(.215*k,.14*k),(.17*k,.10*k),(.07,.07)],body)]
    o.append(tube([(0,.55,.02),(0,.66,.04)],[.06*k,.055*k],'skin' if not armor else body)); hd=tube([(0,.61,.05),(0,.68,.055),(0,.78,.07),(0,.86,.07),(0,.90,.07)],[(.05,.06),(.075,.095),(.082,.105),(.06,.075),(.02,.03)],'skin' if not armor else body); o.append(hd)
    if armor: o+= [tube([(s*.06,.74,.13),(s*.10,.72,.24),(s*.09,.80,.34)],[.035,.026,.006],trim,8) for s in(-1,1)]+[tube([(-.05,.865,.055),(.05,.865,.055)],[.014,.014],glow,8)]
    else: o.append(tube([(0,.86,.12),(0,.78,.15),(0,.64,.14),(0,.44,.17),(0,.22,.22)],[(.05,.03),(.09,.05),(.09,.045),(.08,.03),(.03,.012)],'hair'))
    for s in(-1,1): # legs
        o.append(tube([(s*.085*k,-.08,0),(s*.10*k,-.28,-.01),(s*.09*k,-.50,.0),(s*.085*k,-.56,.01)],[.095*k,.088*k,.062*k,.058*k],body)); o.append(tube([(s*.085*k,-.52,.0),(s*.08*k,-.70,.03),(s*.07*k,-.92,.05),(s*.07*k,-.98,.04),(s*.07*k,-1.12,.0)],[.066*k,.070*k,.044*k,.048*k,(.035*k,.022*k)],trim))
    r=[.072*k,.060*k,.050*k,.046*k,.036*k]; o.append(tube([(.20*k,.46,.02),(.24*k,.62,.05),(.20*k,.80,.06),(.17*k,.95,.07),(.15*k,1.04,.07)],r,body)); o.append(tube([(.155*k,1.0,.07),(.15*k,1.08,.07),(.15*k,1.14,.07)],[.044*k,.052*k,.03*k],trim))
    o.append(tube([(-.20*k,.46,.02),(-.29*k,.30,.0),(-.27*k,.12,.0),(-.25*k,-.02,.03),(-.24*k,-.10,.04)],r,body)); o.append(tube([(-.245*k,-.06,.035),(-.24*k,-.14,.04),(-.24*k,-.20,.04)],[.044*k,.052*k,.03*k],trim))
    o.append(tube([(0,-.09,0),(0,-.04,0)],[(.158*k,.118*k)]*2,trim))
    for s in(-1,1): o.append(tube([(s*.11*k,.50,.13*k),(s*.10*k,.36,.155*k),(0,.18,.125*k)][::1],[.013,.016,.010],glow,8)); o.append(tube([(s*.11*k,.50,-.10*k),(s*.10*k,.36,-.125*k),(0,.16,-.108*k)],[.013,.018,.010],glow,8)); o.append(tube([(s*.19*k,.44,.03),(s*.255*k,.50,.04),(s*.265*k,.60,.05)],[(.10*k,.09*k),(.10*k,.09*k),(.05*k,.05*k)],trim))
    if armor:
        for i in range(5): o.append(tube([(0,.46-i*.13,.13*k),(0,.40-i*.13,.30*k-i*.03)],[.045,.006],trim,8))
    done(o,name)
flyer('hero',1.0,'suit_k','gold_k','energy_k',False); flyer('villain',1.32,'armor_k','leaf','evil_k',True)
b=B() # cape: a grid, waved in the shader. uv.y runs from shoulders to hem
for i in range(8):
    for j in range(14):
        P_=lambda i,j:((i/8-.5)*(.36+.75*(j/14)),.50-j/14*1.55,.16+.05*math.sin(j*.5)); b.q([P_(i,j),P_(i+1,j),P_(i+1,j+1),P_(i,j+1)],'cape_k',[(i/8,j/14),((i+1)/8,j/14),((i+1)/8,(j+1)/14),(i/8,(j+1)/14)])
done([b.obj('cape',0,True)],'cape')
# ---------- rescue ship: 38 m, stern ramp faces the player (-y)
def se(w,h,y,zc,n=28,e=.62): return [(w*math.copysign(abs(math.cos(a))**e,math.cos(a)),y,zc+h*math.copysign(abs(math.sin(a))**e,math.sin(a))) for a in np.linspace(0,2*math.pi,n,False)]
b=B(); st=[(6.4,3.3,-17,4.6),(7.2,3.6,-12,4.7),(7.4,3.6,-4,4.8),(6.8,3.3,5,4.7),(5.2,2.6,12,4.4),(3.0,1.6,18,4.0),(1.0,.6,21.5,3.7),(.15,.1,22.5,3.65)]
rs=[se(*q) for q in st]
for k in range(len(rs)-1):
    for i in range(28): j=(i+1)%28; b.q([rs[k][i],rs[k][j],rs[k+1][j],rs[k+1][i]],'ship_k' if not(k in(1,3) and i%7==3) else 'shipd_k')
hull=b.obj('hull',0,True); s=hull.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=1
d=B(); bw,z0,z1=2.7,2.25,5.9
ro=rs[0]; # stern bulkhead with the bay opening
def pr(p): # project outline point to the opening rectangle
    x,z=p[0],p[2]; return (max(-bw,min(bw,x*1.0)),-17,max(z0,min(z1,z)))
for i in range(28): j=(i+1)%28; d.q([ro[j],ro[i],pr(ro[i]),pr(ro[j])],'shipd_k')
for f in(-1,1): d.q([(f*bw,-17,z0),(f*bw,-3,z0),(f*bw,-3,z1),(f*bw,-17,z1)][::-f],'bay_k')
d.q([(-bw,-17,z0),(bw,-17,z0),(bw,-3,z0),(-bw,-3,z0)],'shipd_k'); d.q([(-bw,-17,z1),(-bw,-3,z1),(bw,-3,z1),(bw,-17,z1)],'bay_k'); d.q([(-bw,-3,z0),(bw,-3,z0),(bw,-3,z1),(-bw,-3,z1)],'bay_k')
for y in np.arange(-16,-3,1.6):
    for s in(-1,1): d.box(*sorted((s*bw,s*(bw-.12)))[:1],y,z0,sorted((s*bw,s*(bw-.12)))[1],y+.2,z1,'ship_k'); d.box(*sorted((s*(bw-.05),s*(bw-.6)))[:1],y+.3,z0+.45,sorted((s*(bw-.05),s*(bw-.6)))[1],y+1.4,z0+.55,'red_k')
    d.box(-1.6,y,z1-.1,1.6,y+.12,z1-.02,'white_k')
for s in(-1,1): d.box(s*1.3-.25,-16.5,z1-.06,s*1.3+.25,-3.5,z1-.02,'glow_k')
# ramp
d.q([(-2.4,-25,.06),(2.4,-25,.06),(2.4,-17,z0),(-2.4,-17,z0)],'shipd_k'); d.q([(-2.4,-25,.0),(-2.4,-17,z0-.25),(2.4,-17,z0-.25),(2.4,-25,.0)],'ship_k')
for s in(-1,1): d.q([(s*2.4,-25,.0),(s*2.4,-17,z0-.25),(s*2.4,-17,z0+.02),(s*2.4,-25,.07)][::s],'ship_k'); d.bar((s*2.3,-24.8,.12),(s*2.3,-17,z0+.06),.05,'amber_k')
for i in range(9): y=-24.6+i*.85; z=.08+(y+25)/8*(z0-.06); d.box(-2.1,y,z,2.1,y+.07,z+.05,'ship_k')
for s in(-1,1): # engines, wings, legs, light strips
    d.cyl((s*9.2,-15,4.6),2.1,13,'ship_k',24,1.5,ax=1); d.cyl((s*9.2,-15.6,4.6),1.75,.7,'shipd_k',24,2.1,ax=1); d.cyl((s*9.2,-15.72,4.6),1.45,.1,'glow_k',24,ax=1)
    d.cyl((s*9.2,-2,4.6),1.5,3.5,'shipd_k',24,.3,ax=1)
    w=[(s*6.5,2,5.0),(s*6.5,-11,5.0),(s*17.5,-15.5,6.4),(s*17.5,-11.5,6.4)]; dn=[(x,y,z-.45) for x,y,z in w]
    d.q(w if s<0 else w[::-1],'ship_k'); d.q(dn[::-1] if s<0 else dn,'shipd_k'); [d.q([w[i],w[(i+1)%4],dn[(i+1)%4],dn[i]],'shipd_k') for i in range(4)]; d.box(min(s*17.4,s*17.7),-15.6,5.7,max(s*17.4,s*17.7),-11.4,6.6,'glow_k')
    for y in(-9,9): x=s*(4.6 if y<0 else 3); d.bar((x,y,2.0),(x+s*.7,y,.1),.22,'shipd_k'); d.box(x+s*.7-.7,y-.9,0,x+s*.7+.7,y+.9,.16,'shipd_k')
    for y in range(-14,8,3): d.box(min(s*7.3,s*7.6),y,4.85,max(s*7.3,s*7.6),y+2.2,5.0,'glow_k')
d.box(-1.9,13.2,5.6,1.9,16.2,6.05,'glassb_k')
done([hull,d.obj('shipparts')],'ship')

# news helicopter, nose towards +y like the cars. The rotor is its own model so it can turn
b=B()
K_=[(-7.2,.10,.62,.20),(-6.6,.13,.60,.24),(-4.0,.24,.52,.46),(-2.6,.36,.38,.80),(-1.9,.66,.02,1.32),(-1.1,.92,-.36,1.78),(0,1.02,-.50,1.98),(1.0,1.0,-.50,1.86),(1.8,.86,-.44,1.46),(2.4,.60,-.34,.94),(2.75,.32,-.22,.50),(2.88,.06,-.08,.16)]
ys=[-7.2+i*10.08/54 for i in range(55)]; col=lambda j,k:[q[k] for q in K_]
def ring(y):
    w,zb,h=(ease([(q[0],q[k]) for q in K_],y) for k in(1,2,3)); return [(w*math.copysign(abs(math.cos(a))**.8,math.cos(a)),y,zb+h/2+h/2*math.copysign(abs(math.sin(a))**.85,math.sin(a))) for a in np.linspace(0,2*math.pi,29)[:-1]]
def hm(y,z,a):
    if y>.95 and z>-.10 and not(abs(math.cos(a))<.07 and y<2.2): return 'glass'
    if -.75<y<.80 and .42<z<1.12 and abs(math.cos(a))>.45 and not .06<y<.16: return 'glass'
    return 'print_k' if False else ('white_k' if -.06<z<.20 and y<.95 and y>-6.6 else 'blu_k')
for i in range(54):
    A_,B_=ring(ys[i]),ring(ys[i+1])
    for j in range(28):
        n_=(j+1)%28; a=(j+.5)*2*math.pi/28; z=(A_[j][2]+B_[j][2]+A_[n_][2]+B_[n_][2])/4; b.q([A_[j],A_[n_],B_[n_],B_[j]][::-1],hm((ys[i]+ys[i+1])/2,z,a))
h=b.obj('x',smooth=True); d=B()
d.box(-.42,-1.5,1.42,.42,.55,1.72,'blu_k'); d.box(-.30,.55,1.46,.30,.60,1.66,'iron'); d.cyl((0,-.1,1.70),.13,.42,'chrome',12)
for s in(-1,1):
    d.cyl((s*.26,-1.95,1.52),.11,.5,'iron',12,ax=1); d.bar((s*1.0,-1.6,-1.15),(s*1.0,1.9,-1.15),.055,'iron'); d.bar((s*1.0,1.9,-1.15),(s*1.0,2.3,-.95),.055,'iron')
    for y in(-.8,.9): d.bar((s*.45,y,-.40),(s*1.0,y,-1.12),.045,'iron')
    d.box(min(s*1.0,s*1.035),-.80,-.30,max(s*1.0,s*1.035),-.785,1.0,'iron'); d.box(min(s*1.0,s*1.03),.10,-.30,max(s*1.0,s*1.03),.115,1.0,'iron')
    PR(d,s*.40,-5.4*s,-2.9*s,.42,.92,(.505,.505,.995,.745)) if s>0 else PR(d,s*.40,-2.9,-5.4,.42,.92,(.505,.505,.995,.745))
    d.box(min(0,s*1.0),-6.3,.66,max(0,s*1.0),-5.95,.71,'blu_k'); d.box(min(s*.98,s*1.02),-6.45,.45,max(s*.98,s*1.02),-5.8,.98,'white_k')
for z0,z1,y0_,y1_ in((.7,1.9,-7.35,-6.75),(.0,.7,-7.2,-6.8)): d.box(-.05,y0_,z0,.05,y1_,z1,'blu_k')
d.cyl((.08,-7.0,.95),.09,.14,'chrome',10,ax=0); [d.bar((.20,-7.0,.95),(.20,-7.0+.62*math.cos(a),.95+.62*math.sin(a)),.022,'white_k') for a in(0.4,1.97,3.54,5.11)]
d.cyl((0,2.15,-.62),.20,.24,'iron',14); d.cyl((0,2.36,-.52),.13,.02,'head',14,ax=1)
done([h,d.obj('y')],'heli')
b=B(); b.cyl((0,0,-.10),.16,.22,'chrome',12)
for k in range(4):
    a=k*math.pi/2; c,q=math.cos(a),math.sin(a); f=lambda r,t,z:(c*r-q*t,q*r+c*t,z)
    b.bar(f(.1,0,0),f(.7,0,0),.05,'chrome'); [b.q(p,'iron') for p in([f(.6,-.13,.02),f(4.7,-.13,.03),f(4.7,.13,-.01),f(.6,.13,-.03)],[f(.6,.13,-.05),f(4.7,.13,-.03),f(4.7,-.13,.01),f(.6,-.13,.0)])]
    b.q([f(4.4,-.13,.034),f(4.7,-.13,.034),f(4.7,.13,-.006),f(4.4,.13,-.006)],'white_k')
done([b.obj('x')],'heli_r')
