"""Small later additions, exported apart from the main kit: the slab that pins someone down, what it rests on, and the food on the hot dog cart.
Run: Blender -b --factory-startup --python blender/extras.py"""
import os
HERE=os.path.dirname(os.path.abspath(__file__)); K=open(HERE+'/kit.py').read(); __file__=HERE+'/kit.py'
exec(K[:K.index('# buildings: front face')]); exec(K[K.index('# broken masonry'):K.index('R.seed(77)')])
for n_ in('mustard','pretzel'): M.setdefault(n_+'_k',mat('K '+n_,(.6,.35,.1)))
# a torn piece of floor slab: x=0 is the edge it turns on, x=1.2 the edge you lift; y runs along the legs under it
R.seed(5); b=B(); n=9; L=[]
for i in range(n+1): L.append((1.16+R.uniform(-.09,.05),-.78+i*1.56/n))
for i in range(3): L.append((.86-i*.36+R.uniform(-.05,.05),.80+R.uniform(-.07,.07)))
for i in range(n+1): L.append((R.uniform(-.02,.07),.78-i*1.56/n))
for i in range(3): L.append((.20+i*.32+R.uniform(-.05,.05),-.80+R.uniform(-.07,.07)))
N=len(L); c=(.58,0); g=lambda p,k,z:(c[0]+(p[0]-c[0])*k,c[1]+(p[1]-c[1])*k,z)
bot=[g(p,R.uniform(.95,.99),0) for p in L]; mid=[g(p,1.02,R.uniform(.05,.10)) for p in L]; top=[g(p,R.uniform(.94,.99),R.uniform(.145,.165)) for p in L]
for i in range(N):
    j=(i+1)%N; b.q([bot[i],bot[j],mid[j],mid[i]],'conc_k'); b.q([mid[i],mid[j],top[j],top[i]],'conc_k'); b.q([(c[0],c[1],.155),top[i],top[j]],'conc_k'); b.q([(c[0],c[1],0),bot[j],bot[i]],'conc_k')
for x in(.25,.62,.98):
    for s in(-1,1): y=s*.74; q=(x+R.uniform(-.04,.04),s*R.uniform(.92,1.10),.08+R.uniform(-.03,.05)); b.bar((x,y,.08),q,.011,'iron'); b.bar(q,(q[0]+R.uniform(-.06,.06),q[1]+s*.10,q[2]+R.uniform(-.05,.12)),.011,'iron')
for i in range(5): brickat(b,(R.uniform(.2,.8),R.uniform(-.55,.55),.21),R.random()*3,'brickp_k',.85)
done([b.obj('x')],'pin')
R.seed(9); b=B(); slab(b,(.98,-.66,.10),.24,.26,'conc_k',7); slab(b,(.90,.68,.09),.22,.24,'conc_k',7); slab(b,(-.32,.30,.10),.42,.24,'conc_k',8,.12); slab(b,(-.42,-.52,.07),.30,.18,'conc_k',7,-.1)
for i in range(16): brickat(b,(R.choice((R.uniform(-1.0,-.1),R.uniform(1.25,1.6))),R.uniform(-1.0,1.0),.055),R.random()*3,'brickp_k',.8)
for i in range(4): brickat(b,(-.35+R.uniform(-.15,.15),R.uniform(-.1,.5),.27),R.random()*3,'brickp_k',.8)
done([b.obj('x')],'pinbase')
# a round trunk with a flared foot, set over the thin one in the tree models
R.seed(4); b=B(); pr=[(0,.27),(.10,.205),(.35,.165),(.9,.15),(1.6,.142),(2.2,.138),(2.42,.115)]; n=14; bump=[R.uniform(-.06,.06) for _ in range(n)]
rg=[[(math.cos(i*2*math.pi/n)*r*(1+bump[i]*(2.6 if z<.05 else 1)),math.sin(i*2*math.pi/n)*r*(1+bump[i]*(2.6 if z<.05 else 1)),z) for i in range(n)] for z,r in pr]
for k in range(len(rg)-1):
    for i in range(n): j=(i+1)%n; b.q([rg[k][i],rg[k][j],rg[k+1][j],rg[k+1][i]],'bark_k')
b.q(rg[-1],'bark_k'); o=done([b.obj('x')],'trunk'); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); w_=o.modifiers.new('w','WELD'); w_.merge_threshold=.002
# the street trees again, same shapes as in kit.py, with round tapering limbs in place of square bars
def limb(b,p,e,r,m):
    p=Vector(p); e=Vector(e); d=(e-p).normalized(); u=d.cross(Vector((.31,.95,.05))).normalized(); w=d.cross(u); n=9 if r>.05 else 6 if r>.02 else 4; r1=r*.60; p=p-d*r*.35
    A=[[c+(u*math.cos(i*2*math.pi/n)+w*math.sin(i*2*math.pi/n))*q for i in range(n)] for c,q in((p,r*1.04),(e+d*r1*.4,r1))]
    for i in range(n): j=(i+1)%n; b.q([A[0][i],A[0][j],A[1][j],A[1][i]],m)
exec(K[K.index('def tree2(seed)'):K.index("done([tree2(3)],'tree0')")].replace("b.bar(p,e,r,'bark_k')","limb(b,p,e,r,'bark_k')"))
for s_,n_ in((3,'tree0'),(9,'tree1')):
    o=done([tree2(s_)],n_); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); w_=o.modifiers.new('w','WELD'); w_.merge_threshold=.0005
# food: hot dogs on the grill, pretzels on a rack, a row of cans, napkins
b=B()
def ball(c,r,m,sx=1): b.cyl((c[0]-r*sx,c[1],c[2]),r,2*r*sx,m,10,ax=0)
for i in range(4):
    x=-.40+i*.135; b.cyl((x-.036,-.24,1.262),.030,.30,'cream_k',8,ax=1); b.cyl((x+.036,-.24,1.262),.030,.30,'cream_k',8,ax=1); b.cyl((x,-.265,1.285),.026,.35,'red_k',8,ax=1); b.bar((x,-.20,1.314),(x,.03,1.314),.006,'mustard_k')
b.box(-.74,-.36,1.10,-.56,.10,1.13,'chrome'); [b.bar((-.65,y,1.10),(-.65,y,1.62),.010,'chrome') for y in(-.34,.08)]
for z in(1.28,1.44,1.60):
    b.bar((-.65,-.34,z),(-.65,.08,z),.008,'chrome')
    for k in range(3):
        y=-.25+k*.12; P=[(-.65+.012*math.sin(a*2),y+.048*math.sin(a),z-.055+.045*math.cos(a)) for a in[i*math.pi/5 for i in range(11)]]; [b.bar(P[i],P[i+1],.012,'pretzel_k') for i in range(10)]
for i in range(5): b.cyl((.74,-.38+i*.10,1.10),.034,.125,('red_k','car_blu','white_k','red_k','umb_k')[i],12)
b.box(.28,-.42,1.10,.44,-.26,1.20,'chrome'); b.box(.30,-.40,1.20,.42,-.28,1.215,'white_k')
done([b.obj('x')],'cartfood')
# a heap of tied trash bags: sagging, creased sacks with a gathered neck
R.seed(21); b=B()
def sack(cx,cy,r,h,tilt,seed):
    q=__import__('random').Random(seed); n,m=22,12; ph=[q.uniform(0,6.3) for _ in range(6)]; tx,ty=math.cos(seed)*tilt,math.sin(seed)*tilt; G=[]
    for k in range(m+1):
        t=k/m; z=h*t; w=(1-(1-min(t/.38,1))**2)**.5*.30+.70 if t<.38 else max(.13,math.cos((t-.38)/.62*1.50)**.75); row=[]
        for i in range(n):
            a=i*2*math.pi/n; f=1+.09*math.sin(2*a+ph[0])+.06*math.sin(3*a+ph[1]+t*3)+(.025+.10*max(0,t-.45))*math.sin(9*a+ph[2]+2*math.sin(t*5+ph[3]))+.03*math.sin(5*a+t*11+ph[4])
            row.append((cx+tx*z+math.cos(a)*r*w*f,cy+ty*z+math.sin(a)*r*w*f*.92,max(0,z+.02*math.sin(4*a+ph[5]+t*7)*(k>0))))
        G.append(row)
    for z,w in((1.04,.10),(1.12,.24),(1.20,.30)): G.append([(cx+tx*h*z+math.cos(i*2*math.pi/n)*r*w*(1+.35*math.sin(i*2.3+ph[1])*(z>1.05)),cy+ty*h*z+math.sin(i*2*math.pi/n)*r*w*(1+.35*math.cos(i*1.9+ph[2])*(z>1.05)),h*z+.03*math.sin(i*2.9)*(z>1.1)) for i in range(n)])
    for k in range(len(G)-1):
        for i in range(n): j=(i+1)%n; b.q([G[k][i],G[k][j],G[k+1][j],G[k+1][i]],'leaf')
    b.q(G[-1],'leaf')
for v in((-.52,.10,.33,.56,.10,1),(.12,-.16,.36,.62,.16,2),(.62,.18,.30,.50,.22,3),(.10,.44,.29,.47,.12,4),(-.30,-.50,.27,.42,.30,5)): sack(*v)
def soft(o,d): o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); w=o.modifiers.new('w','WELD'); w.merge_threshold=d; return o
soft(done([b.obj('x')],'bags'),.0006)
# street mailbox: arched top, pull-down door with a handle, notice plate, riveted seams, four short legs
b=B(); W,D=.29,.27; n=16; arc=[(-D,.16)]+[(-D*math.cos(i*math.pi/n),.98+D*math.sin(i*math.pi/n)) for i in range(n+1)]+[(D,.16)]
for s in(-1,1): b.q([(s*W,y,z) for y,z in(arc if s<0 else arc[::-1])],'car_blu')
for i in range(len(arc)-1): (y0,z0),(y1,z1)=arc[i],arc[i+1]; b.q([(-W,y0,z0),(W,y0,z0),(W,y1,z1),(-W,y1,z1)],'car_blu')
b.q([(-W,-D,.16),(-W,D,.16),(W,D,.16),(W,-D,.16)],'car_blu')
for s in(-1,1):
    e=[(y*1.035,z+(.012 if z>.98 else 0)) for y,z in arc]
    for i in range(len(e)-1): (y0,z0),(y1,z1)=e[i],e[i+1]; x0,x1=sorted((s*W*1.03,s*W*.90)); b.q([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],'car_blu')
    for y in(-D+.05,D-.05): b.box(s*(W-.05)-.028,y-.028,0,s*(W-.05)+.028,y+.028,.18,'car_blu'); b.box(s*(W-.05)-.045,y-.045,0,s*(W-.05)+.045,y+.045,.015,'iron')
    for z in(.30,.50,.70,.90): b.cyl((s*W*.965,D*1.03,z),.010,.008,'chrome',6,ax=1)
b.box(-.225,D,.90,.225,D+.012,1.02,'iron'); b.box(-.215,D+.004,.915,.215,D+.026,1.045,'car_blu'); b.box(-.10,D+.026,.99,.10,D+.060,1.008,'chrome')
b.box(-.15,D,.60,.15,D+.008,.80,'white_k'); [b.box(-.12,D+.008,z,x,D+.011,z+.012,'iron') for z,x in((.755,.10),(.725,.06),(.695,.11),(.665,.02),(.635,.08))]
b.box(-.20,D,.24,.20,D+.012,.54,'car_blu'); b.cyl((.15,D+.012,.40),.016,.012,'chrome',10,ax=1)
done([b.obj('x')],'mailbox')
bpy.ops.object.select_all(action='DESELECT')
for o in KIT: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=ROOT+'/game/assets/extras.glb',use_selection=True,export_format='GLB',export_yup=True,export_apply=True,export_animations=False); print('EXPORTED',os.path.getsize(ROOT+'/game/assets/extras.glb'))
