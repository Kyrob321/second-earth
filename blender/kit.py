"""Exports the street kit for the game: every model at the origin, material NAMES are matched to real materials in game/src/materials.js.
Run: Blender -b --factory-startup --python blender/kit.py"""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); src=open(HERE+'/scene.py').read()
sys.argv=['x','--','1']; __file__=HERE+'/scene.py'
exec(src[:src.index('# ---------- street\n')]) # reuse the same builders as the look frames
for n in('paint','cloth','hull','sign_g','sign_y','hazard','lime','cream','glassw','glassb','ship','shipd','glow','bay','suit','gold','cape','energy','armor','evil','bike','red','umb','umb2','shed','copper','ply','spire','clock','arm','white','amber','van','leafy','bark','print','carp','carg','vang','conc','brickp','busg','prnt2','news'): M.setdefault(n+'_k',mat('K '+n,(.8,.8,.8)))
KIT=[]
def done(objs,name,shift=(0,0,0)):
    objs=[o for o in objs if o.type=='MESH']; bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.convert(target='MESH')
    if len(objs)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    o.data.transform(__import__('mathutils').Matrix.Translation(shift)); o.name=name; o.data.name=name; KIT.append(o); print('KIT',name,sum(len(p.vertices)-2 for p in o.data.polygons)); return o
new=lambda f:(lambda b:(f(),[o for o in bpy.data.objects if o not in b])[1])(set(bpy.data.objects))
# buildings: front face on x=0 looking +x, 8 m wide along y, 14 m deep
SH=(RX+WK,0,0)
def sides(fl,m): # windows on the end walls, seen at corners
    b=B()
    for s,y in((-1,-.03),(1,8.03)):
        for f in range(fl):
            for i in range(4):
                x=-RX-WK-14+1.3+i*3.3; z=4.2+f*3.3+.7; p=[(x,y,z),(x+1.05,y,z),(x+1.05,y,z+1.75),(x,y,z+1.75)]; b.q(p if s<0 else p[::-1],pick()); b.box(x-.1,min(y,y+s*.09),z-.14,x+1.15,max(y,y+s*.09),z,'stone'); b.box(x,min(y,y+s*.04),z+.84,x+1.05,max(y,y+s*.04),z+.90,'frame')
    return b
for i,(fl,m,sh) in enumerate(((4,'red',1),(5,'brown',0),(4,'tan',1),(5,'dark',1),(6,'red',0),(5,'tan',0))):
    R.seed(40+i); done([walkup(-1,0,8.0,fl,m,sh),sides(fl,m).obj('sd')],f'bld{i}',(0,0,0) if 0 else SH)
    R.seed(40+i); g=4.2; H=g+fl*3.3+1.1; b=B(); b.box(-14,0,0,0,8,H,m) # far version: flat, windows as quads in the same places
    for f in range(fl):
        z=g+f*3.3+.55
        for k in range(3): a=k*8/3+(8/3-1.05)/2; b.q([(.03,a,z),(.03,a+1.05,z),(.03,a+1.05,z+1.85),(.03,a,z+1.85)],pick())
    b.box(-.2,0,H-.65,.45,8,H,'stone'); b.q([(.03,.3,.5),(.03,7.7,.5),(.03,7.7,3.4),(.03,.3,3.4)],'shop' if sh else 'glass'); done([b.obj('lo')],f'bld{i}_lo')
b=B(); b.cyl((0,0,0),.13,.9,'iron',8,.09); b.cyl((0,0,.9),.075,6.6,'iron',8,.05); b.bar((0,0,7.4),(1.9,0,7.8),.04,'iron'); b.box(1.8,-.16,7.72,2.5,.16,7.88,'iron'); b.box(1.85,-.12,7.69,2.45,.12,7.72,'lamp'); done([b.obj('x')],'lamp')
b=B(); b.cyl((0,0,0),.11,6.4,'iron',8); b.bar((0,0,6.3),(4.8,0,6.7),.06,'iron')
for x in(2.4,4.6): b.box(x-.17,-.17,5.4,x+.17,.17,6.5,'yel'); [b.cyl((x,-.19,z),.12,.03,'stop' if z>6 else 'glass',10,ax=1) for z in(6.2,5.9,5.6)]
done([b.obj('x')],'signal')
b=B(); K_=lambda z,r,h,m,r2=None: b.cyl((0,0,z),r,h,m,14,r2)
K_(0,.19,.05,'iron'); K_(.05,.125,.07,'red_k',.115); K_(.12,.115,.40,'red_k',.108); K_(.52,.155,.045,'red_k'); [b.cyl((.135*math.cos(a),.135*math.sin(a),.50),.014,.09,'iron',6) for a in[i*math.pi/4 for i in range(8)]]
K_(.565,.13,.07,'chrome',.115); K_(.635,.115,.05,'chrome',.07); K_(.685,.07,.02,'chrome',.03); K_(.70,.026,.05,'iron')
for s in(-1,1): b.cyl((0,s*.10 if s>0 else -.20,.38),.050,.10,'red_k',10,ax=1); b.cyl((0,.20 if s>0 else -.245,.38),.064,.045,'chrome',10,ax=1); b.cyl((0,.245 if s>0 else -.27,.38),.020,.025,'iron',6,ax=1)
b.cyl((.10,0,.33),.072,.09,'red_k',12,ax=0); b.cyl((.19,0,.33),.086,.05,'chrome',12,ax=0); b.cyl((.24,0,.33),.024,.03,'iron',6,ax=0); done([b.obj('x')],'hydrant')
b=B(); [b.cyl((R.uniform(-.6,.6),R.uniform(-.5,.5),0),.30,.45,'leaf',8,.09) for _ in range(6)]; done([b.obj('Bags',.07,True)],'bags')
b=B(); b.box(-.28,-.25,.0,.28,.25,1.05,'car_blu'); b.cyl((-.28,0,1.05),.25,.56,'car_blu',12,ax=0); done([b.obj('x')],'mailbox')
b=B(); [b.box(-.9,y-.05,.42,.9,y+.05,.47,'wood') for y in(-.18,-.05,.08,.21)]; [b.box(-.9,.24,z,.9,.28,z+.1,'wood') for z in(.6,.78)]; [b.box(x-.03,-.22,0,x+.03,.28,.9,'iron') for x in(-.75,.75)]; done([b.obj('x')],'bench')
b=B()
for s in(-.8,.8): b.bar((s,-.3,0),(s,0,1.05),.035,'iron'); b.bar((s,.3,0),(s,0,1.05),.035,'iron')
b.box(-1.1,-.05,.72,1.1,.05,1.02,'hazard_k'); done([b.obj('x')],'barricade')
# city bus, side-on road block
b=B(); e=B(); b.box(-1.3,-6,.42,1.3,6,3.12,'paint_k'); b.box(-1.02,-5.2,3.12,1.02,-2.6,3.34,'white_k'); b.box(-.9,1.2,3.12,.9,3.6,3.28,'white_k')
for s in(-1,1):
    X=lambda a,c:(min(s*a,s*c),max(s*a,s*c)); a,c=X(1.29,1.315); f=lambda y0,y1,z0,z1,m,x=1.318:e.q([(s*x,y,z) for y,z in(((y0,z0),(y1,z0),(y1,z1),(y0,z1)) if s>0 else ((y1,z0),(y0,z0),(y0,z1),(y1,z1)))],m)
    b.box(a,-5.75,1.40,c,5.7,2.62,'iron') # one dark band, with the panes set in it
    doors=(3.95,-.55) if s>0 else ()
    for k in range(8):
        y=-5.62+k*1.40
        if not any(abs(y+.65-d)<.95 for d in doors): f(y,y+1.30,1.50,2.54,'busg_k')
    for d in doors:
        b.box(X(1.29,1.325)[0],d-.72,.52,X(1.29,1.325)[1],d+.72,2.72,'iron'); f(d-.64,d-.04,.66,2.60,'busg_k',1.329); f(d+.04,d+.64,.66,2.60,'busg_k',1.329)
    if s<0: f(5.0,5.62,1.50,2.54,'busg_k')
    for y0,y1 in(((-5.98,-4.7),(-3.1,-1.3),(.2,3.1),(4.7,5.98)) if s>0 else ((-5.98,-4.7),(-3.1,3.1),(4.7,5.98))): b.box(a,y0,1.00,c,y1,1.20,'car_blu'); b.box(a,y0,.94,c,y1,.985,'gold_k')
    for y in(-3.9,3.9) if s<0 else (-3.9,2.2 if 0 else 5.05): pass
    for y in(-3.9,3.9 if s<0 else 2.35):
        b.cyl((X(1.24,1.322)[0],y,.52),.60,.082,'iron',22,ax=0); b.cyl((X(1.10,1.334)[0],y,.50),.49,.234,'rubber',22,ax=0); b.cyl((X(1.30,1.342)[0],y,.50),.28,.042,'chrome',16,ax=0); b.cyl((X(1.30,1.36)[0],y,.50),.09,.06,'iron',10,ax=0)
    tube_=[(s*1.22,5.95,2.72),(s*1.42,6.28,2.70),(s*1.42,6.30,2.45)]; b.bar(tube_[0],tube_[1],.022,'iron'); b.bar(tube_[1],tube_[2],.022,'iron'); b.box(X(1.33,1.53)[0],6.26,2.02,X(1.33,1.53)[1],6.36,2.46,'iron')
    b.box(X(.78,1.18)[0],5.98,.74,X(.78,1.18)[1],6.045,.94,'iron'); [b.cyl((s*q_,6.0,.84),.075,.055,'head',14,ax=1) for q_ in(.88,1.08)]; b.box(X(.95,1.2)[0],-6.05,1.0,X(.95,1.2)[1],-5.98,1.42,'tail'); b.box(X(.95,1.2)[0],-6.05,1.46,X(.95,1.2)[1],-5.98,1.60,'umb_k')
    uv=[(.0,.755),(1.,.755),(1.,.995),(.0,.995)]; y=-4.6; e.q([(s*1.33,-1.5*s+y+1.9,2.70),(s*1.33,1.5*s+y+1.9,2.70),(s*1.33,1.5*s+y+1.9,3.02),(s*1.33,-1.5*s+y+1.9,3.02)],'prnt2_k',[(0,.501),(1,.501),(1,1),(0,1)])
b.box(-1.18,5.98,1.18,1.18,6.02,2.58,'iron'); e.q([(1.10,6.024,1.26),(-1.10,6.024,1.26),(-1.10,6.024,2.52),(1.10,6.024,2.52)],'busg_k'); b.box(-.02,6.0,1.24,.02,6.035,2.54,'iron'); b.box(-1.12,5.98,2.66,1.12,6.02,3.02,'iron')
e.q([(1.08,6.024,2.69),(-1.08,6.024,2.69),(-1.08,6.024,2.99),(1.08,6.024,2.99)],'prnt2_k',[(0,.501),(1,.501),(1,1),(0,1)]); b.box(-1.28,5.96,.40,1.28,6.10,.66,'iron'); b.box(-1.28,-6.10,.40,1.28,-5.96,.66,'iron')
b.box(-1.0,-6.03,1.7,1.0,-5.98,2.5,'iron'); [b.box(-.9,-6.045,z,.9,-6.0,z+.05,'chrome') for z in(1.8,1.95,2.1,2.25)]; e.q([(-.95,-6.034,2.66),(.95,-6.034,2.66),(.95,-6.034,2.96),(-.95,-6.034,2.96)],'prnt2_k',[(0,0),(1,0),(1,.499),(0,.499)])
done([b.obj('Bus',.03),e.obj('y')],'bus'); done([b.obj('Bus2'),e.obj('y2')],'bus_lo')
from mathutils import noise as mn
def rock(name,seed,sc,sub):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); o=bpy.context.object; off=Vector((seed*7.7,3,1))
    for v in o.data.vertices: v.co=v.co*(1+.5*mn.noise(v.co*1.1+off)+.25*mn.noise(v.co*2.7+off)); v.co=Vector([round(c*3)/3*.35+c*.65 for c in v.co])*sc
    o.data.materials.append(M['stone' if seed%2 else 'red']); return o
# broken masonry: a torn slab with bent rods, a clump of bricks still in mortar, a heap of small bits. About 1 m in radius each
def slab(b,c,r,th,m,n,tilt=0):
    a0=R.random()*6; T=[]; ca,sa=math.cos(tilt),math.sin(tilt)
    for i in range(n): a=a0+i*2*math.pi/n+R.uniform(-.25,.25); q=r*R.uniform(.68,1.08); T.append((math.cos(a)*q,math.sin(a)*q))
    f=lambda x,y,z:(c[0]+x,c[1]+y*ca-z*sa,c[2]+y*sa+z*ca)
    top=[f(x*R.uniform(.86,.98),y*R.uniform(.86,.98),th*R.uniform(.38,.58)) for x,y in T]; mid=[f(x*1.04,y*1.04,th*R.uniform(-.1,.12)) for x,y in T]; bot=[f(x*R.uniform(.84,1.),y*R.uniform(.84,1.),-th*.5) for x,y in T]
    for A,B_ in((mid,top),(bot,mid)):
        for i in range(n): j=(i+1)%n; b.q([A[i],A[j],B_[j],B_[i]],m)
    ct=f(0,0,th*.5); cb=f(0,0,-th*.5)
    for i in range(n): j=(i+1)%n; b.q([ct,top[i],top[j]],m); b.q([cb,bot[j],bot[i]],m)
def brickat(b,c,yaw,m,k=1):
    ca,sa=math.cos(yaw),math.sin(yaw); w,d,h=.235*k,.11*k,.075*k; P=[(x,y,z) for z in(-h,h) for x,y in((-w,-d),(w,-d),(w,d),(-w,d))]; P=[(c[0]+x*ca-y*sa,c[1]+x*sa+y*ca,c[2]+z) for x,y,z in P]
    for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): b.q([P[i] for i in q],m)
R.seed(77); b=B(); slab(b,(0,0,0),.98,.21,'conc_k',11); slab(b,(.25,-.2,.17),.42,.13,'conc_k',7,.12)
for i in range(5): a=i*1.25+.3; p=(math.cos(a)*.7,math.sin(a)*.7,R.uniform(-.04,.05)); q=(math.cos(a+.1)*1.2,math.sin(a+.1)*1.2,p[2]+R.uniform(-.1,.2)); b.bar(p,q,.011,'iron'); b.bar(q,(q[0]*1.12,q[1]*1.05,q[2]+R.uniform(.05,.25)),.011,'iron')
done([b.obj('x')],'rubble0')
b=B(); b.box(-.52,-.26,-.40,.50,.24,.34,'conc_k')
for r in range(6):
    for i in range(-2,2):
        for y in(-.26,.26):
            if R.random()<.16+.05*abs(r-2.5): continue
            brickat(b,(i*.49+.245+(.12 if r%2 else -.12)+R.uniform(-.015,.015),y,r*.165-.44),R.uniform(-.05,.05),'brickp_k')
for i in range(5): brickat(b,(R.uniform(-.8,.8),R.uniform(-.6,.6),R.uniform(-.5,.5)),R.random()*3,'brickp_k')
done([b.obj('x')],'rubble1')
b=B()
for i in range(5): slab(b,(R.uniform(-.7,.7),R.uniform(-.7,.7),R.uniform(-.2,.2)),R.uniform(.22,.46),R.uniform(.12,.24),'conc_k',6,R.uniform(-.7,.7))
for i in range(9): brickat(b,(R.uniform(-.95,.95),R.uniform(-.95,.95),R.uniform(-.2,.2)),R.random()*3,'brickp_k')
b.bar((-.8,-.3,.1),(.5,.4,.32),.014,'iron'); done([b.obj('x')],'rubble2')
def tree2(seed):
    R.seed(seed); b=B()
    def leaf(e,d): # crossed cards of small leaves round every outer twig
        for q in range(2):
            u=Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-.25,.35))).normalized(); w=u.cross(Vector((R.uniform(-.4,.4),R.uniform(-.4,.4),1))).normalized(); s=R.uniform(.42,.66); c=e+d*R.uniform(-.15,.25); k=R.randrange(4); U,V_=(k%2)*.5,(k//2)*.5
            b.q([c-u*s-w*s,c+u*s-w*s,c+u*s+w*s,c-u*s+w*s],'leafy_k',[(U,V_),(U+.5,V_),(U+.5,V_+.5),(U,V_+.5)])
    def br(p,d,l,r,k):
        e=p+d*l; b.cyl if 0 else b.bar(p,e,r,'bark_k')
        if k<3: leaf(p+d*l*.55,d)
        if k: [br(e,(d+Vector((R.uniform(-.8,.8),R.uniform(-.8,.8),R.uniform(-.1,.5)))).normalized(),l*R.uniform(.62,.82),r*.58,k-1) for _ in range(3 if k>2 else 2)]
        else: leaf(e,d)
    br(Vector((0,0,0)),Vector((0,0,1)),2.3,.12,4); return b.obj('t')
done([tree2(3)],'tree0'); done([tree2(9)],'tree1')
# shelter: subway-style entrance, stairs go down towards +y, open side at y=0
b=B()
for s in(-1,1): b.box(s*2.2-.12,0,0,s*2.2+.12,8,1.05,'stone'); [b.bar((s*2.2,y,1.05),(s*2.2,y,1.75),.03,'iron') for y in np.arange(.2,8,.4)]; b.bar((s*2.2,0,1.75),(s*2.2,8,1.75),.04,'iron')
b.box(-2.3,7.9,0,2.3,8.15,1.75,'stone')
for i in range(16): b.box(-2.08,.2+i*.42,-(i+1)*.24-.3,2.08,.2+(i+1)*.42,-(i+1)*.24,'walk')
for s in(-1,1): b.box(s*2.16-.06,0,-5,s*2.16+.06,9.5,0,'tan')
b.box(-2.1,6.9,-4.3,2.1,12,-4.1,'walk'); b.box(-2.1,8,-1.3,2.1,12,-1.2,'stone'); b.box(-2.1,11.9,-4.2,2.1,12,-1.2,'shop')
for s in(-1,1): b.cyl((s*2.2,-.1,0),.09,3.3,'iron',10); b.cyl((s*2.2,-.1,3.3),.26,.12,'iron',12); b.cyl((s*2.2,-.1,3.4),.25,.42,'sign_g_k',14,.2)
b.box(-2.3,-.16,2.5,2.3,-.04,3.15,'sign_y_k'); done([b.obj('x')],'shelter')
exec(open(HERE+'/nyc.py').read())
bpy.ops.object.select_all(action='DESELECT')
for o in KIT: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=ROOT+'/game/assets/kit.glb',use_selection=True,export_format='GLB',export_yup=True,export_apply=True,export_animations=False)
print('EXPORTED',os.path.getsize(ROOT+'/game/assets/kit.glb'))
