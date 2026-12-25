"""Sedan, SUV and moving truck. Each body is one closed skin made of rings: up the sides, over the bonnet, up the windows, across the roof.
Glass, lamps, grille and door gaps are painted (tools/pack_autos.py); this file only decides which part of the picture each face looks at.
Run: Blender -b --factory-startup -P blender/autos.py     writes game/assets/autos.glb"""
import bpy,bmesh,json,math,os,time,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
MN=['car_body','Tyre','Chrome','K van','K amber','K print','Beacon','K energy','van_body','bus_body','K prnt2']; MT={n:bpy.data.materials.new(n) for n in MN}
def key(k,x): # smooth curve through (x,value) points
    k=sorted(k); X=[a for a,_ in k]; V=[b for _,b in k]
    if x<=X[0]: return V[0]
    if x>=X[-1]: return V[-1]
    i=max(j for j in range(len(X)-1) if X[j]<=x); h=X[i+1]-X[i]; t=(x-X[i])/h
    def m(j):
        if j in(0,len(X)-1): return (V[1]-V[0])/(X[1]-X[0]) if j==0 else (V[-1]-V[-2])/(X[-1]-X[-2])
        a,b=(V[j]-V[j-1])/(X[j]-X[j-1]),(V[j+1]-V[j])/(X[j+1]-X[j]); return 0 if a*b<=0 else 2*a*b/(a+b)
    return (2*t**3-3*t*t+1)*V[i]+(t**3-2*t*t+t)*h*m(i)+(3*t*t-2*t**3)*V[i+1]+(t**3-t*t)*h*m(i+1)
def outline(e,M,asp): # a rounded oblong, evenly spaced points, both ways 0..1
    a=np.linspace(0,2*math.pi,4001); c,s=np.cos(a),np.sin(a); x=np.sign(c)*np.abs(c)**(2/e); y=np.sign(s)*np.abs(s)**(2/e); d=np.concatenate([[0],np.cumsum(np.hypot(np.diff(x),np.diff(y)*asp))]); q=np.linspace(0,d[-1],M,False); return list(zip(np.interp(q,d,x),np.interp(q,d,y)))
CARS=dict(
 sedan=dict(wd=.925,yc=0,wy=(-1.42,1.42),wr=.335,S=283,Y0=-2.5,glass='cab',
  sh=[(2.4,.745),(2.0,.825),(1.2,.905),(0,.925),(-1.3,.965),(-2.4,.985)],bot=[(2.4,.215),(1.2,.19),(-1.2,.19),(-2.4,.25)],crown=[(2.3,.03),(1.2,.085),(0,.04),(-1.7,.05),(-2.3,.02)],
  front=[(0,2.30),(.12,2.385),(.32,2.42),(.55,2.415),(.80,2.36),(.94,2.27),(1,2.17)],rear=[(0,-2.26),(.12,-2.37),(.34,-2.42),(.50,-2.405),(.80,-2.385),(.94,-2.365),(1,-2.31)],
  base=(.795,1.20,-1.78),roof=(.565,.30,-.86),rz=[(.5,1.365),(-.2,1.425),(-1.0,1.375)],dome=.035),
 suv=dict(wd=.975,yc=0,wy=(-1.45,1.45),wr=.385,S=283,Y0=-2.5,glass='cab',
  sh=[(2.4,.93),(2.0,1.00),(1.2,1.055),(0,1.07),(-1.3,1.10),(-2.4,1.13)],bot=[(2.4,.30),(1.2,.27),(-1.2,.27),(-2.4,.34)],crown=[(2.3,.035),(1.2,.085),(0,.03),(-2.3,.02)],
  front=[(0,2.25),(.12,2.33),(.32,2.375),(.55,2.37),(.80,2.34),(.94,2.27),(1,2.18)],rear=[(0,-2.22),(.12,-2.33),(.32,-2.38),(.48,-2.36),(.80,-2.345),(.94,-2.33),(1,-2.31)],
  base=(.86,1.22,-2.27),roof=(.655,.42,-1.95),rz=[(.6,1.63),(-.2,1.70),(-2.1,1.655)],dome=.035),
 van=dict(wd=1.0,yc=1.45,wy=(2.36,),wr=.40,S=220,Y0=.4,glass='van',
  sh=[(3.3,1.09),(2.9,1.17),(2.4,1.225),(1.6,1.25),(.7,1.25)],bot=[(3.3,.40),(2.5,.37),(.7,.37)],crown=[(3.2,.03),(2.6,.075),(1.6,.03),(.7,.02)],
  front=[(0,3.10),(.12,3.18),(.32,3.215),(.55,3.21),(.80,3.17),(.94,3.10),(1,3.02)],rear=[(0,.70),(1,.70)],
  base=(.90,2.62,.72),roof=(.74,1.86,.74),rz=[(1.9,2.09),(1.4,2.15),(.7,2.15)],dome=.05))
PROF=[(0,.915),(.10,.965),(.26,.995),(.45,.985),(.62,.985),(.735,1.0),(.80,1.004),(.88,.985),(.95,.957),(1,.925)]
CELL={'sedan':0,'suv':1,'van':2}; SW=dict(paint=0,black=1,rubber=2,chrome=3,white=4,tail=5,amber=6,head=7,red=8)
def swatch(ci,k): return ((30+60*SW[k])/2048,1-(ci*1024+900)/3072)
class Bits: # add-on pieces, each a flat colour from the swatches
    def __init__(s): s.b=bmesh.new(); s.m=s.b.faces.layers.string.new('sw')
    def put(s,t,k,M=None):
        if M: t.transform(M)
        t.verts.index_update(); V=[s.b.verts.new(v.co) for v in t.verts]
        for f in t.faces:
            q=s.b.faces.new([V[v.index] for v in f.verts]); q[s.m]=k.encode(); q.smooth=True
        t.free()
    def box(s,x0,y0,z0,x1,y1,z1,k,bev=0,seg=1,M=None):
        x0,x1=sorted((x0,x1)); t=bmesh.new(); bmesh.ops.create_cube(t,size=1); t.transform(Matrix.Translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))@Matrix.Diagonal((x1-x0,y1-y0,z1-z0,1)))
        if bev: bmesh.ops.bevel(t,geom=t.edges[:],offset=min(bev,(x1-x0)*.48,(y1-y0)*.48,(z1-z0)*.48),segments=seg,profile=.5,affect='EDGES')
        s.put(t,k,M)
    def rod(s,a,b,r,k,n=6,r2=None):
        a,b=Vector(a),Vector(b); t=bmesh.new(); bmesh.ops.create_cone(t,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=(b-a).length); s.put(t,k,Matrix.Translation((a+b)/2)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4())
    def lathe(s,x,y,z,sd,P,n,k): # round the axle; P=(outward,radius)
        t=bmesh.new(); R=[[t.verts.new((x+sd*o,y+r*math.cos(q),z+r*math.sin(q))) for q in [2*math.pi*i/n for i in range(n)]] for o,r in P]
        for A,B in zip(R,R[1:]):
            for i in range(n): f=[A[i],A[(i+1)%n],B[(i+1)%n],B[i]]; t.faces.new(f if sd>0 else f[::-1])
        s.put(t,k)
OUTL={} # window outlines for the painter
def shell(c,lo):
    M=40 if lo else 96; A=outline(5.6,M,2.5); B=outline(3.4,M,2.0); wd,yc=c['wd'],c['yc']; R=[]
    def at(sy,f,r): return yc+sy*(f-yc) if sy>0 else yc+sy*(yc-r)
    gap=lambda y,z:min(math.hypot(y-w,z-c['wr']) for w in c['wy'])
    for t in ([0,.12,.34,.6,.80,.94,1] if lo else [0,.05,.12,.22,.34,.46,.58,.68,.76,.80,.85,.91,.96,1]):
        r=[]
        for sx,sy in A:
            y=at(sy,key(c['front'],t),key(c['rear'],t)); zb,zs=key(c['bot'],y),key(c['sh'],y); z=zb+(zs-zb)*t; d=gap(y,z)-c['wr']*1.17; fl=.020*math.exp(-(d/.07)**2) if t<.8 else 0; r.append((sx*(wd*key(PROF,t)+fl),y,z))
        R.append(r)
    S=R[-1]; bw,bf,br=c['base']; W=wd*.925
    def hood(x,y): return key(c['sh'],y)+key(c['crown'],y)*(1-min(1,abs(x)/W)**2.4)
    base=[(sx*bw,at(sy,bf-.13*abs(sx)**3,br+(.10*abs(sx)**3 if c['glass']=='cab' else 0))) for sx,sy in B]
    for q in ([.5,1] if lo else [.06,.25,.5,.75,.96,1]): R.append([(lambda x,y:(x,y,hood(x,y)))(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q) for a,b in zip(S,base)])
    bs=R[-1]; tw,tf,tr=c['roof']; top=[(sx*tw,at(sy,tf-.05*abs(sx)**3,tr)) for sx,sy in B]; top=[(x,y,key(c['rz'],y)) for x,y in top]
    for q in ([.5,1] if lo else [.04,.2,.4,.6,.8,.93,1]): k=.045*math.sin(math.pi*q); R.append([(a[0]+(b[0]-a[0])*q+k*(a[0]/bw)*.8,a[1]+(b[1]-a[1])*q+k*(1 if a[1]>yc else -1)*abs((a[1]-yc)/((bf if a[1]>yc else br)-yc))**3,a[2]+(b[2]-a[2])*q) for a,b in zip(bs,top)])
    if not lo: OUTL[c['Y0'],wd]=dict(unit=[list(map(float,q)) for q in B],rings=[[list(map(float,p)) for p in r] for r in R[-8:]],shoulder=[list(map(float,p)) for p in S])
    ym=(tf+tr)/2
    for q in ([.45] if lo else [.06,.16,.4,.7]): R.append([(p[0]*(1-q),ym+(p[1]-ym)*(1-q),p[2]+c['dome']*(1-(1-q)**2.2)+(.012 if q<.1 else .016)) for p in top])
    b=bmesh.new(); V=[[b.verts.new(p) for p in r] for r in R]
    for a,d in zip(V,V[1:]):
        for i in range(M): b.faces.new((a[i],a[(i+1)%M],d[(i+1)%M],d[i]))
    b.faces.new(V[0][::-1]); e=b.verts.new((0,ym,max(p[2] for p in top)+c['dome']+.014)); [b.faces.new((V[-1][i],V[-1][(i+1)%M],e)) for i in range(M)]
    bmesh.ops.recalc_face_normals(b,faces=b.faces); me=bpy.data.meshes.new('s'); b.to_mesh(me); b.free(); me.materials.append(MT['car_body']); me.materials.append(MT['Tyre']); o=bpy.data.objects.new('s',me); sc.collection.objects.link(o); tree=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get()); cut=[]
    for y in c['wy']:
        for s in(-1,1): bpy.ops.mesh.primitive_cylinder_add(vertices=16 if lo else 36,radius=c['wr']*1.15,depth=.42,location=(s*(wd-.12),y,c['wr']*1.03),rotation=(0,math.pi/2,0)); q=bpy.context.object; q.data.materials.append(MT['Tyre']); cut.append(q); d=o.modifiers.new('b','BOOLEAN'); d.object=q; d.operation='DIFFERENCE'; d.solver='EXACT'
    bpy.context.view_layer.update(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); [bpy.data.objects.remove(q) for q in cut+[o]]; return m2,tree
def shade(o,lo,ao): # how much sky each point sees
    o.normal_update(); o.verts.ensure_lookup_table(); bv=BVHTree.FromBMesh(o); rng=np.random.default_rng(3); H=[]
    for i in range(20 if lo else 40): r=math.sqrt((i+.5)/(20 if lo else 40)); p=i*2.39996; H.append(Vector((r*math.cos(p),r*math.sin(p),math.sqrt(1-r*r))))
    A={}
    for f in o.faces:
        for l in f.loops:
            v=l.vert; n=v.normal if v.normal.length>.5 and v.normal.dot(f.normal)>.6 else f.normal; k=(v.index,round(n.x,1),round(n.y,1),round(n.z,1))
            if k not in A:
                t=n.orthogonal().normalized(); u=n.cross(t); p=v.co+n*.008; h=0
                for d in H:
                    w=t*d.x+u*d.y+n*d.z; r=bv.ray_cast(p,w,1.6)
                    if r[0] is not None: h+=1-.5*r[3]/1.6
                    elif w.z<-.05 and p.z/-w.z<1.2: h+=.75*(1-p.z/-w.z/1.2)
                A[k]=max(0,1-h/len(H))
            l[ao].uv=(A[k],0)
def build(name,lo=False):
    c=CARS[name]; ci=CELL[name]; me,tree=shell(c,lo); wd,wr=c['wd'],c['wr']; b=Bits(); whl=Bits(); van=name=='van'
    def side(y,z): h=tree.ray_cast(Vector((2,y,z)),Vector((-1,0,0)))[0]; return h.x if h else wd
    def topz(x,y): h=tree.ray_cast(Vector((x,y,4)),Vector((0,0,-1)))[0]; return h.z if h else 1
    back=(-1.95,) if van else ()
    for y in tuple(c['wy'])+back:
        for s in(-1,1):
            x=wd-.012+(.06 if y in back else 0); n=14 if lo else 32
            if lo: whl.lathe(s*x,y,wr,s,[(-.22,wr*.7),(-.20,wr),(-.01,wr*.97),(0,wr*.76)],n,'Tyre'); whl.lathe(s*x,y,wr,s,[(0,wr*.76),(-.03,wr*.68),(-.035,wr*.12),(-.03,.004)],n,'Chrome')
            else:
                whl.lathe(s*x,y,wr,s,[(-.225,wr*.62),(-.225,wr*.93),(-.20,wr*.985),(-.17,wr),(-.05,wr),(-.018,wr*.985),(-.002,wr*.94),(.006,wr*.86),(.002,wr*.79),(-.006,wr*.755)],n,'Tyre'); whl.lathe(s*x,y,wr,s,[(-.006,wr*.755),(.003,wr*.745),(.003,wr*.725),(-.022,wr*.69),(-.12,wr*.67)],n,'Chrome'); whl.lathe(s*x,y,wr,s,[(-.10,wr*.70),(-.10,.01)],20,'Tyre'); whl.lathe(s*x,y,wr,s,[(-.075,wr*.50),(-.070,wr*.48),(-.070,.02)],20,'Chrome'); whl.lathe(s*x,y,wr,s,[(-.05,wr*.20),(-.022,wr*.185),(-.016,wr*.13),(-.016,.004)],15,'Chrome')
                for k in range(5): # split spokes, dished toward the hub
                    for dv in(-.17,.17):
                        a0=k*2*math.pi/5+dv*.55; a1=k*2*math.pi/5+dv*1.45; P=lambda a,r,o,w:[(s*(x+oo),y+math.cos(a)*r-math.sin(a)*ww,wr+math.sin(a)*r+math.cos(a)*ww) for oo,ww in((o-.028,w*1.2),(o,w*.8),(o,-w*.8),(o-.028,-w*1.2))]; t=bmesh.new(); A=[t.verts.new(p) for p in P(a0,wr*.13,-.022,.020)]; B=[t.verts.new(p) for p in P(a1,wr*.70,-.010,.016)]
                        for i in range(3): f=[A[i],B[i],B[i+1],A[i+1]]; t.faces.new(f)
                        bmesh.ops.recalc_face_normals(t,faces=t.faces); fx=[f for f in t.faces if abs(f.normal.x)>.7]
                        if fx and fx[0].normal.x*s<0: bmesh.ops.reverse_faces(t,faces=t.faces[:])
                        whl.put(t,'Chrome')
    yb=c['base'][1]
    for s in(-1,1):
        y=yb-.36; z=key(c['sh'],y)+.125; x=side(y,z-.10); L=1.35 if van else 1
        b.box(s*(x-.06),y-.035,z-.085,s*(x+.09),y+.035,z-.055,'black',.01); b.box(s*(x+.035),y-.055,z-.075,s*(x+.255),y+.075,z+.075*L*1.1,'black' if van else 'paint',.045,1 if lo else 3); b.box(s*(x+.055),y-.0600,z-.055,s*(x+.235),y-.052,z+.055*L*1.1,'chrome',.004)
        if not lo:
            for yh in {'sedan':(.02,-1.02),'suv':(.02,-1.04),'van':(1.32,)}[name]: zh=key(c['sh'],yh)-.105; x=side(yh,zh); b.box(s*(x-.01),yh-.115,zh-.017,s*(x+.030),yh+.115,zh+.017,'black' if van else 'paint',.012,2)
            if name=='suv': xr=c['roof'][0]*.93; P=[(s*xr,yy,topz(xr,yy)+h) for yy,h in((.20,.0),(.06,.055),(-.8,.06),(-1.70,.055),(-1.84,.0))]; [b.rod(P[i],P[i+1],.017,'black',6) for i in range(4)]
            x0=.12 if s>0 else -.52; f=lambda x_,y_:(x_,y_,topz(x_,y_)+.016); b.rod(f(x0,yb+.00),f(x0+.50,yb-.10),.009,'black',4); b.rod(f(x0,yb+.02),f(x0+.22,yb-.045),.012,'black',4)
    if not lo and not van:
        yr=c['roof'][2]+.14; z=topz(0,yr); t=bmesh.new(); v=[t.verts.new(p) for p in((-.035,yr-.06,z-.01),(.035,yr-.06,z-.01),(.012,yr+.14,z-.01),(-.012,yr+.14,z-.01),(-.006,yr-.05,z+.062),(.006,yr-.05,z+.062))]; [t.faces.new([v[i] for i in f]) for f in((0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4))]; b.put(t,'paint')
    ex=[]
    if van: # box body, chassis, roll-up door
        w,a,q,z0,z1=1.09,-3.35,1.05,.80,3.05; b.box(-w,a,z0,w,q,z1,'white',.03,1)
        for s in(-1,1):
            [b.box(s*w-.012,a,z,s*w+.014,q,z+.05,'chrome') for z in(z0,z1-.05)]; b.box(s*w-.01,a,z0,s*w+.016,a+.05,z1,'chrome'); b.box(s*w-.01,q-.05,z0,s*w+.016,q,z1,'chrome'); b.box(s*.30,a+.1,.50,s*.42,1.6,.74,'black'); b.box(s*.86,-1.1,.42,s*1.02,.35,.76,'black',.03)
            if not lo: b.box(s*.98,a+1.0,.36,s*1.02,-2.55,.40,'black'); [b.box(s*w-.004,a+.45+i*.62,z0+.085,s*w+.012,a+.45+i*.62+.26,z0+.125,'red') for i in range(7)]; b.box(s*.72,-2.42,.10,s*1.05,-2.40,.62,'rubber')
            x=s*(w+.007); P=[(x,a+.25,z0+.25),(x,q-.25,z0+.25),(x,q-.25,z1-.25),(x,a+.25,z1-.25)]; ex.append(P if s>0 else [P[1],P[0],P[3],P[2]])
            l=lambda x0,x1,z0_,z1_,k:b.box(s*x0,a-.045,z0_,s*x1,a+.03,z1_,k); l(w-.32,w-.06,z0-.20,z0-.09,'tail'); l(w-.44,w-.33,z0-.20,z0-.09,'amber'); l(w-.075,w-.03,z1-.16,z1-.09,'tail')
        b.box(-.95,-2.02,wr-.07,.95,-1.88,wr+.07,'black',.03); b.box(-w,a-.012,z0-.30,w,a+.05,z0-.02,'black'); b.box(-w+.05,a-.18,z0-.38,w-.05,a+.04,z0-.32,'chrome',.01); b.box(-w+.05,a-.012,z0+.03,w-.05,a+.02,z1-.05,'black')
        for i in range(4 if lo else 8): h=2.096/(4 if lo else 8); zz=z0+.07+i*h; b.box(-w+.10,a-.034,zz,w-.10,a-.008,zz+h-.016,'white',0 if lo else .008)
        P=a-.040; ex.append([(-.80,P,z0+.90),(.80,P,z0+.90),(.80,P,z0+1.70),(-.80,P,z0+1.70)]); b.box(-.16,a-.075,z0+.20,.16,a-.045,z0+.235,'chrome'); b.box(-.95,.95 if 0 else 1.0,z1-.55,.95,1.32,z1-.02,'white',.10,2)
    # everything into one mesh; faces then get their place in the picture
    o=bmesh.new(); o.from_mesh(me); o.loops.layers.uv.new('UVMap'); o.loops.layers.uv.new('AO'); uv,ao=o.loops.layers.uv['UVMap'],o.loops.layers.uv['AO']; S,Y0=c['S'],c['Y0']; px=lambda x,y:(x/2048,1-(ci*1024+y)/3072); body=9 if False else (8 if van else 0)
    for f in o.faces:
        f.smooth=True; n=f.normal; blk=f.material_index==1 or n.z<-.75; f.material_index=body; ce=f.calc_center_median()
        for l in f.loops:
            x,y,z=l.vert.co
            if blk: l[uv].uv=swatch(ci,'rubber')
            elif n.z>.55 and n.z>abs(n.x): l[uv].uv=px((y-Y0)*S,512+min(282,abs(x)*S))
            elif abs(n.x)>abs(n.y)*1.05: l[uv].uv=px((y-Y0)*S,508-z*S)
            else: l[uv].uv=px(1424+ (1-x if n.y>0 else 1+x)*S*(1 if S>250 else 1),(508 if n.y>0 else 1020)-z*S)
    def merge(B,mi):
        m={v:o.verts.new(v.co) for v in B.b.verts}
        for f in B.b.faces:
            k=f[B.m].decode(); g=o.faces.new([m[v] for v in f.verts]); g.smooth=True; g.material_index=MN.index(k) if mi is None else mi
            for l in g.loops: l[uv].uv=swatch(ci,k) if mi is not None else (0,0)
    merge(b,body); merge(whl,None)
    for P in ex: g=o.faces.new([o.verts.new(p) for p in P]); g.material_index=3; [setattr(l[uv],'uv',q) for l,q in zip(g.loops,[(0,0),(1,0),(1,1),(0,1)])]
    shade(o,lo,ao)
    m=bpy.data.meshes.new(name+('_lo' if lo else '')); o.to_mesh(m); o.free(); [m.materials.append(MT[n]) for n in MN]; m.set_sharp_from_angle(angle=math.radians(40)); ob=bpy.data.objects.new(m.name,m); sc.collection.objects.link(ob)
    cnt={}; [cnt.__setitem__(MN[p.material_index],cnt.get(MN[p.material_index],0)+len(p.vertices)-2) for p in m.polygons]; print('AUTO',m.name,sum(cnt.values()),cnt,round(time.time()-T0,1)); return side,topz
def extra(name,parts,strips): # roof sign or light bar, with a printed strip that follows the doors
    o=bmesh.new(); uv=o.loops.layers.uv.new('UVMap')
    for (x0,y0,z0,x1,y1,z1),mt in parts:
        t=bmesh.new(); bmesh.ops.create_cube(t,size=1); t.transform(Matrix.Translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))@Matrix.Diagonal((x1-x0,y1-y0,z1-z0,1))); bmesh.ops.bevel(t,geom=t.edges[:],offset=.022,segments=2,profile=.5,affect='EDGES'); t.verts.index_update(); V=[o.verts.new(v.co) for v in t.verts]
        for f in t.faces: g=o.faces.new([V[v.index] for v in f.verts]); g.material_index=MN.index(mt)
    side,y0,y1,z0,z1,(u0,v0,u1,v1)=strips; NY,NZ=16,4
    for s in(-1,1):
        G=[[o.verts.new((s*(side(y0+(y1-y0)*i/NY,z0+(z1-z0)*j/NZ)+.005),y0+(y1-y0)*i/NY,z0+(z1-z0)*j/NZ)) for j in range(NZ+1)] for i in range(NY+1)]
        for i in range(NY):
            for j in range(NZ):
                q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; q=q if s>0 else q[::-1]; g=o.faces.new([G[a][b_] for a,b_ in q]); g.smooth=True; g.material_index=MN.index('K print')
                for l,(a,b_) in zip(g.loops,q): l[uv].uv=(u0+(u1-u0)*(a/NY if s>0 else 1-a/NY),v0+(v1-v0)*b_/NZ)
    m=bpy.data.meshes.new(name); o.to_mesh(m); o.free(); [m.materials.append(MT[n]) for n in MN]; m.set_sharp_from_angle(angle=math.radians(40)); sc.collection.objects.link(bpy.data.objects.new(name,m))
def bus(lo=False): # 12 m city bus: rings of a rounded oblong from skirt to roof. Its own picture, 2048x1536: right side, left side, then front, back and half the roof
    T=(2048,1536); S=160; M=64 if lo else 176; A=outline(11,M,4.6); o=bmesh.new(); bi=MN.index('bus_body'); R=[]
    L=[(.34,1.27,5.93,-5.95),(.42,1.29,5.98,-5.98),(.95,1.30,6.02,-6.0),(1.20,1.30,6.01,-6.0),(1.42,1.295,5.98,-6.0),(2.0,1.285,5.90,-5.98),(2.58,1.27,5.81,-5.95),(2.80,1.255,5.76,-5.92),(2.94,1.21,5.69,-5.86),(3.02,1.11,5.57,-5.75),(3.07,.90,5.30,-5.50),(3.10,.45,4.7,-4.9)]
    for z,w,f_,r_ in (L[::2]+[L[-1]] if lo else L): R.append([(sx*w,sy*(f_ if sy>0 else -r_),z) for sx,sy in A])
    V=[[o.verts.new(p) for p in r_] for r_ in R]
    for a,d in zip(V,V[1:]):
        for i in range(M): o.faces.new((a[i],a[(i+1)%M],d[(i+1)%M],d[i]))
    o.faces.new(V[0][::-1]); o.faces.new(V[-1]); bmesh.ops.recalc_face_normals(o,faces=o.faces); me=bpy.data.meshes.new('b'); o.to_mesh(me); o.free(); me.materials.append(MT['bus_body']); me.materials.append(MT['Tyre']); q=bpy.data.objects.new('b',me); sc.collection.objects.link(q); cut=[]; wy=(3.35,-2.75); wr=.48
    for y in wy:
        for s in(-1,1): bpy.ops.mesh.primitive_cylinder_add(vertices=16 if lo else 36,radius=wr*1.20,depth=.60,location=(s*1.18,y,wr*1.02),rotation=(0,math.pi/2,0)); c=bpy.context.object; c.data.materials.append(MT['Tyre']); cut.append(c); d=q.modifiers.new('b','BOOLEAN'); d.object=c; d.operation='DIFFERENCE'; d.solver='EXACT'
    bpy.context.view_layer.update(); m2=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); [bpy.data.objects.remove(c) for c in cut+[q]]
    o=bmesh.new(); o.from_mesh(m2); o.loops.layers.uv.new('UVMap'); o.loops.layers.uv.new('AO'); uv,ao=o.loops.layers.uv['UVMap'],o.loops.layers.uv['AO']; px=lambda x,y:(x/T[0],1-y/T[1]); sw=lambda k:px(1000+60*SW[k]+30,1400)
    for f_ in o.faces:
        f_.smooth=True; n=f_.normal; blk=f_.material_index==1 or n.z<-.75; f_.material_index=bi
        for l in f_.loops:
            x,y,z=l.vert.co
            if blk: l[uv].uv=sw('rubber')
            elif n.z>.72: l[uv].uv=px(900+(y+6.1)*80,1030+abs(x)*80*2)
            elif abs(n.x)>abs(n.y): l[uv].uv=px((y+6.1)*S,500-z*S) if n.x>0 else px((6.1-y)*S,1010-z*S)
            else: l[uv].uv=px(10+(1.32-x if n.y>0 else 1.32+x)*S+(0 if n.y>0 else 440),1530-z*S)
    b=Bits(); w=Bits(); B=b.box
    for y in wy:
        for s in(-1,1):
            n=14 if lo else 32; x=1.285
            w.lathe(s*x,y,wr,s,[(-.30,wr*.6),(-.30,wr*.96),(-.26,wr),(-.03,wr),(-.004,wr*.95),(.002,wr*.82),(-.004,wr*.66)] if not lo else [(-.28,wr),(-.01,wr),(0,wr*.64)],n,'Tyre')
            w.lathe(s*x,y,wr,s,([(-.004,wr*.66),(.004,wr*.63),(-.05,wr*.56),(-.10,wr*.34),(-.045,wr*.31),(-.035,wr*.22),(-.035,.004)] if y>0 else [(-.004,wr*.66),(.004,wr*.63),(-.16,wr*.56),(-.18,wr*.34),(-.06,wr*.30),(-.03,wr*.20),(-.03,.004)]) if not lo else [(0,wr*.64),(-.08,wr*.4),(-.04,.004)],n,'Chrome')
            if not lo: [w.rod((s*(x-.05),y+math.cos(k*.6283)*wr*.42,wr+math.sin(k*.6283)*wr*.42),(s*(x-.015 if y>0 else x-.02),y+math.cos(k*.6283)*wr*.42,wr+math.sin(k*.6283)*wr*.42),.018,'Chrome',6) for k in range(10)]
    v=0 if lo else .05; B(-.86,1.3,3.04,.86,4.3,3.30,'white',v*1.6,2); B(-.92,-5.3,3.02,.92,-2.9,3.34,'white',v*1.6,2); B(-.72,-1.9,3.05,.72,-.6,3.17,'white',v,1); B(-1.22,5.86,.36,1.22,6.12,.66,'black',v,2); B(-1.22,-6.12,.36,1.22,-5.9,.64,'black',v,2)
    for s in(-1,1):
        P=[(s*1.16,5.72,2.86),(s*1.36,6.02,2.84),(s*1.44,6.16,2.66)]; [b.rod(P[i],P[i+1],.022,'black',6) for i in(0,1)]; B(s*1.33,6.10,2.08,s*1.55,6.20,2.66,'black',v*.7,2); B(s*1.35,6.094,2.12,s*1.53,6.099,2.62,'chrome')
        if not lo: b.rod((s*.10,6.03,1.36),(s*.78,5.99,2.05),.012,'black',4); b.rod((s*.10,6.035,1.32),(s*.40,6.02,1.66),.02,'black',5); [B(s*x_-.05,5.68,2.98,s*x_+.05,5.78,3.03,'amber',.01) for x_ in(.12,.95)]
    if not lo: # folded bike rack on the front bumper
        for z in(.72,1.10): b.rod((-.78,6.20,z),(.78,6.20,z),.024,'black',6)
        for x_ in(-.78,-.26,.26,.78): b.rod((x_,6.20,.72),(x_,6.20,1.10),.022,'black',6); 
        for x_ in(-.5,.5): b.rod((x_,6.0,.62),(x_,6.20,.72),.022,'black',6)
    for B_,mi in((b,bi),(w,None)):
        m={a:o.verts.new(a.co) for a in B_.b.verts}
        for f_ in B_.b.faces:
            k=f_[B_.m].decode(); g=o.faces.new([m[a] for a in f_.verts]); g.smooth=True; g.material_index=MN.index(k) if mi is None else mi
            for l in g.loops: l[uv].uv=sw(k) if mi is not None else (0,0)
    def card(P,q): g=o.faces.new([o.verts.new(p) for p in P]); g.material_index=MN.index('K prnt2'); [setattr(l[uv],'uv',c) for l,c in zip(g.loops,q)]
    r0=[(0,.5),(1,.5),(1,1),(0,1)]; r1=[(0,0),(1,0),(1,.5),(0,.5)]
    card([(.92,5.835,2.60),(-.92,5.835,2.60),(-.92,5.80,2.88),(.92,5.80,2.88)],r0); card([(-.40,-5.99,2.62),(.40,-5.99,2.62),(.40,-5.965,2.84),(-.40,-5.965,2.84)],r1); card([(1.294,2.05,2.60),(1.294,3.25,2.60),(1.276,3.25,2.80),(1.276,2.05,2.80)],r0)
    shade(o,lo,ao); m=bpy.data.meshes.new('bus'+('_lo' if lo else '')); o.to_mesh(m); o.free(); [m.materials.append(MT[n]) for n in MN]; m.set_sharp_from_angle(angle=math.radians(40)); sc.collection.objects.link(bpy.data.objects.new(m.name,m)); print('AUTO',m.name,sum(len(p.vertices)-2 for p in m.polygons))
f={}
def roofs(n): print('ROOF',n,[round(f[n][1](0,2.4-.3*i if abs(2.4-.3*i)<2.35 else math.copysign(2.33,2.4-.3*i)),2) for i in range(17)])
for n in CARS: f[n]=build(n); build(n,True)
bus(); bus(True); roofs('sedan'); roofs('suv'); s,t=f['sedan']; z=t(0,-.1); extra('cabtop',[((-.34,-.17,z+.02,.34,-.03,z+.17),'K amber'),((-.30,-.18,z-.03,.30,-.02,z+.03),'car_body')],(s,-1.00,1.00,.42,.70,(0,.752,1,.998)))
s,t=f['suv']; z=t(0,0); extra('copbar',[((-.60,-.13,z+.03,-.10,.13,z+.13),'Beacon'),((.10,-.13,z+.03,.60,.13,z+.13),'K energy'),((-.12,-.12,z+.03,.12,.12,z+.12),'car_body'),((-.50,-.10,z-.03,.50,.10,z+.04),'car_body')],(s,-.98,.98,.52,.82,(0,.252,1,.498)))
json.dump({n:OUTL[CARS[n]['Y0'],CARS[n]['wd']]|{k:CARS[n][k] for k in('S','Y0','wy','wr','wd')} for n in CARS},open(ROOT+'/blender/out/autos.json','w'))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=ROOT+'/game/assets/autos.glb',use_selection=True,export_format='GLB',export_yup=True,export_animations=False,export_image_format='NONE'); print('DONE',round(time.time()-T0,1),os.path.getsize(ROOT+'/game/assets/autos.glb'))
