"""New York kit: taller buildings, landmarks, cars, bikes, carts, the two flyers and the rescue ship. Run by kit.py (shares its builders)."""
import bmesh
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
def vehicle(name,LL,wd,body,roof,wheel,wr,cab=False,box=None):
    """body: (y, bottom, shoulder, top, width factor); roof: (y, z, width factor)"""
    b=B(); sec=lambda y,zb,zs,zt,f:(lambda w:[(-w*.86,y,zb),(-w,y,zb+.13),(-w*1.0,y,(zb+zs)/2+.05),(-w*.97,y,zs),(-w*.80,y,zt),(0,y,zt+.035),(w*.80,y,zt),(w*.97,y,zs),(w*1.0,y,(zb+zs)/2+.05),(w,y,zb+.13),(w*.86,y,zb),(-w*.86,y,zb)])(wd*f)
    loft(b,[sec(*q) for q in body],'paint_k'); o=b.obj('body',0,True); s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=1
    g=B(); gs=lambda y,z,f,zb:(lambda w:[(-w*.90,y,zb),(-w*.74,y,z-.05),(-w*.60,y,z),(w*.60,y,z),(w*.74,y,z-.05),(w*.90,y,zb)])(wd*f)
    zb=body[len(body)//2][3]-.05
    if roof:
        ga=[gs(y,z,f,zb) for y,z,f in roof]; loft(g,ga,'glass'); g=g.obj('glass',0,False); p=B()
        n=len(roof); r0=[i for i in range(n) if roof[i][1]>max(r[1] for r in roof)-.12]; a,c=r0[0],r0[-1]
        t=lambda q,dz,dx=0:(q[0]*(1+dx),q[1],q[2]+dz)
        loft(p,[[t(v,.018,.012) for v in ga[i][1:5]] for i in range(a,c+1)],'paint_k')
        for s in(1,4): # pillars
            for i,j in((0,a),(c,n-1)): e=ga[i][0 if s==1 else 5] if i==0 else ga[i][s]; h=ga[j][s] if j==a else ga[j][0 if s==1 else 5]; p.bar(e,h,.045,'paint_k')
            for i in range(a,c+1)[::max(1,(c-a))] if c-a>1 else []: pass
            ym=(ga[a][s][1]+ga[c][s][1])/2; xs=ga[a][s][0]; xb=ga[a][0 if s==1 else 5][0]; p.bar((xb*1.01,ym,zb),(xs*1.01,ym,ga[a][s][2]),.05,'iron')
        g2=[g,p.obj('roof',0,False)]
    else: g2=[]
    d=B(); y0,y1=body[0][0],body[-1][0]
    for s in(-1,1):
        for y in wheel:
            x=s*wd; d.cyl((x-(.005 if s>0 else -.0)-(.0),y,wr),wr*1.2,.012,'rubber',22,ax=0) if s>0 else d.cyl((x-.008,y,wr),wr*1.2,.012,'rubber',22,ax=0)
            x0=x-.20 if s>0 else x-.035; d.cyl((x0,y,wr),wr,.235,'rubber',22,ax=0); xr=x+.036 if s>0 else x-.05; d.cyl((xr,y,wr),wr*.66,.014,'chrome',16,ax=0)
            for k in range(5): a=k*1.2566; d.bar((xr+(.02 if s>0 else -.004),y,wr),(xr+(.02 if s>0 else -.004),y+math.cos(a)*wr*.6,wr+math.sin(a)*wr*.6),.022,'iron')
        zt=body[1][2]; d.box(*sorted((s*wd*.92,s*wd*.52))[:1],y0-.03,zt-.17,sorted((s*wd*.92,s*wd*.52))[1],y0+.14,zt,'tail'); zf=body[-2][2]
        d.box(*sorted((s*wd*.88,s*wd*.50))[:1],y1-.16,zf-.17,sorted((s*wd*.88,s*wd*.50))[1],y1+.02,zf-.04,'head')
        if roof: d.box(*sorted((s*wd*.98,s*wd*1.17))[:1],roof[-1][0]-.55,zb+.02,sorted((s*wd*.98,s*wd*1.17))[1],roof[-1][0]-.38,zb+.17,'paint_k')
        for y in(-.35,.62) if not box else (): d.box(*sorted((s*wd*1.0,s*wd*1.018))[:1],y-.09,zt-.10,sorted((s*wd*1.0,s*wd*1.018))[1],y+.09,zt-.065,'chrome')
    d.box(-wd*.62,y1-.05,body[-1][1]+.05,wd*.62,y1+.03,body[-1][1]+.24,'iron'); d.box(-.26,y0-.045,body[0][1]+.18,.26,y0,body[0][1]+.32,'white_k'); d.box(-wd*.95,y0-.02,body[0][1]-.05,wd*.95,y0+.2,body[0][1]+.07,'iron')
    if box: d.box(-box[0],box[1],box[3],box[0],box[2],box[4],'white_k'); d.box(-box[0]-.02,box[1]-.02,box[3]-.12,box[0]+.02,box[2]+.02,box[3],'iron')
    if name=='sedan': pass
    done([o]+g2+[d.obj('parts')],name)
vehicle('sedan',4.7,.91,[(-2.34,.34,.72,.86,.86),(-2.22,.26,.80,.98,.95),(-1.5,.22,.84,1.02,1),(-.4,.22,.86,1.0,1),(.9,.22,.84,.98,1),(1.6,.24,.78,.90,.98),(2.2,.28,.68,.76,.92),(2.36,.36,.60,.66,.82)],[(-1.75,1.0,.92),(-1.0,1.40,.97),(-.2,1.45,1),(.35,1.41,1),(1.2,.98,.95)],(-1.42,1.42),.335)
vehicle('suv',4.8,.97,[(-2.36,.42,.92,1.05,.90),(-2.28,.34,.98,1.12,.97),(-1.5,.30,1.0,1.14,1),(0,.30,1.0,1.14,1),(1.0,.30,.98,1.12,1),(1.7,.32,.94,1.06,.98),(2.24,.36,.86,.96,.94),(2.38,.44,.74,.82,.86)],[(-2.2,1.12,.95),(-1.95,1.70,.95),(-.6,1.76,1),(.3,1.72,1),(1.15,1.12,.96)],(-1.45,1.45),.385)
vehicle('van',6.4,1.02,[(1.2,.42,1.05,1.3,1),(1.7,.38,1.1,1.34,1),(2.4,.38,1.1,1.32,1),(3.0,.40,1.02,1.18,.97),(3.2,.48,.86,.98,.90)],[(1.2,2.2,1),(1.5,2.24,1),(2.0,2.18,1),(2.75,1.3,.98)],(-2.0,2.3),.40,box=(1.08,-3.3,1.22,.72,3.05))
b=B(); b.box(-.34,-.16,0,.34,.02,.17,'amber_k'); done([b.obj('x',.02)],'cabtop')
b=B(); b.box(-.6,-.12,0,.6,.12,.05,'iron'); b.box(-.6,-.12,.05,-.05,.12,.17,'red_l'); b.box(.05,-.12,.05,.6,.12,.17,'energy_k'); done([b.obj('x')],'copbar')
# ---------- e-bike and first-person bars (+y is forward)
def bike(b,view=False):
    bl='bike_k'; dk='iron'
    b.bar((0,.52,.98),(0,.62,.36),.028,dk); b.bar((0,.45,.86),(0,-.10,.42),.045,bl); b.bar((0,-.10,.42),(0,-.24,.88),.03,bl); b.bar((0,-.10,.42),(0,-.55,.34),.026,bl); b.box(-.05,-.05,.40,.05,.30,.60,dk)
    for s in(-1,1): b.bar((s*.05,.60,.72),(s*.05,.64,.34),.018,dk); b.bar((s*.05,-.12,.80),(s*.05,-.55,.34),.014,dk)
    b.box(-.09,-.40,.88,.09,-.10,.95,dk); b.bar((0,.50,.98),(0,.46,1.10),.022,dk); b.box(-.17,.66,.80,.17,.96,.84,dk)
    for s in(-1,1): b.bar((0,.46,1.10),(s*.30,.42,1.13),.016,dk); b.bar((s*.30,.42,1.13),(s*.36,.30,1.12),.021,'rubber'); b.box(s*.16-.13 if s<0 else .03,.66,.80,(-.03 if s<0 else .29),.68,1.0,dk) if 0 else None
    b.box(-.05,.70,.86,.05,.74,.93,'head'); b.box(-.04,-.90,.66,.04,-.87,.72,'tail'); b.box(-.06,.42,1.115,.06,.50,1.14,'energy_k')
    for y in(.64,-.55):
        for k in range(20):
            a,c=k*math.pi/10,(k+1)*math.pi/10; b.bar((0,y+.33*math.cos(a),.34+.33*math.sin(a)),(0,y+.33*math.cos(c),.34+.33*math.sin(c)),.024,'rubber')
            if k%2: b.bar((0,y,.34),(0,y+.32*math.cos(a),.34+.32*math.sin(a)),.004,'chrome')
        b.cyl((-.06,y,.34),.055,.12,'chrome',10,ax=0)
    for a0 in range(3,9): a=a0*.35-.2; b.bar((0,-.55-.38*math.cos(a),.34+.38*math.sin(a)),(0,-.55-.38*math.cos(a+.35),.34+.38*math.sin(a+.35)),.03,bl)
b=B(); bike(b); done([b.obj('x')],'ebike')
b=B(); b.box(-.35,-.45,0,.35,.45,.05,'iron'); b.box(-.14,.30,0,.14,.5,.85,'bike_k'); done([b.obj('x')],'dock')
b=B(); b.box(-.22,-.05,0,.22,.05,.10,'iron'); b.box(-.45,-.12,.1,.45,.12,2.0,'bike_k'); b.box(-.38,-.13,.9,.38,.13,1.8,'glassb_k'); done([b.obj('x')],'kiosk')
# hot dog cart with umbrella, news stand, sidewalk shed, wire basket, subway rail
b=B(); b.box(-.85,-.5,.35,.85,.5,1.05,'chrome'); b.box(-.9,-.55,1.05,.9,.55,1.10,'white_k'); b.box(-.5,-.3,1.1,.1,.3,1.22,'chrome'); [b.cyl((.55,y,1.1),.05,.2,c,8) for y,c in((-.3,'red_k'),(-.15,'amber_k'),(0,'red_k'))]
for s in(-1,1): b.cyl((s*.88-.04,-.2,.27),.27,.08,'rubber',14,ax=0)
b.bar((.0,.2,1.1),(.0,.2,2.3),.025,'chrome')
for k in range(8): a,c=k*math.pi/4,(k+1)*math.pi/4; b.q([(0,.2,2.72),(1.35*math.cos(a),.2+1.35*math.sin(a),2.2),(1.35*math.cos(c),.2+1.35*math.sin(c),2.2)],'umb_k' if k%2 else 'umb2_k'); b.q([(1.35*math.cos(a),.2+1.35*math.sin(a),2.2),(1.35*math.cos(a),.2+1.35*math.sin(a),2.05),(1.35*math.cos(c),.2+1.35*math.sin(c),2.05),(1.35*math.cos(c),.2+1.35*math.sin(c),2.2)],'umb_k' if k%2 else 'umb2_k')
done([b.obj('x')],'cart')
b=B(); b.box(-1,-1.7,0,1,1.7,2.5,'shipd_k'); b.box(-1.25,-1.85,2.5,1.25,1.85,2.65,'chrome'); pane(b,1.02,-1.4,.95,1.4,2.2,'shop'); b.box(1,-1.5,.75,1.3,1.5,.9,'chrome'); done([b.obj('x')],'newsstand')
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
