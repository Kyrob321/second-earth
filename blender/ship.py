"""The rescue ship: hull, a 3.2 m stretch of cabin (repeated in the game) with the front wall, and the harness bar over each seat.
Shapes are built here; position, normal, soft shadow and the cabin's bounced light are baked to blender/out/s_*.npz, and tools/pack_ship.py paints from those.
Run: Blender -b --factory-startup -P blender/ship.py"""
import bpy,bmesh,math,os,sys,time,numpy as np
from mathutils import Vector,Matrix
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=ROOT+'/blender/out/'; T0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
class Mk: # collects shapes; every face carries a number saying what it is
    def __init__(s): s.b=bmesh.new(); s.l=s.b.faces.layers.int.new('pid'); s.w=s.b.faces.layers.int.new('fr'); s.fr=0
    def add(s,v,f,i,flip=False):
        V=[s.b.verts.new(p) for p in v]; F=[]
        for q in f:
            try: a=s.b.faces.new([V[k] for k in (q[::-1] if flip else q)])
            except ValueError: continue
            a[s.l]=i; a[s.w]=s.fr; a.smooth=True; F.append(a)
        return V,F
    def box(s,x0,y0,z0,x1,y1,z1,i,bev=0,seg=2,M=None):
        x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1)); t=bmesh.new(); bmesh.ops.create_cube(t,size=1); t.transform(Matrix.Translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))@Matrix.Diagonal((x1-x0,y1-y0,z1-z0,1)))
        if bev: bmesh.ops.bevel(t,geom=t.edges[:],offset=min(bev,(x1-x0)*.49,(y1-y0)*.49,(z1-z0)*.49),segments=seg,profile=.5,affect='EDGES')
        if M: t.transform(M)
        t.verts.index_update(); s.add([v.co[:] for v in t.verts],[[v.index for v in f.verts] for f in t.faces],i); t.free()
    def tube(s,P,r,i,n=8,cap=True):
        P=[Vector(p) for p in P]; v=[];k=len(P); u=None
        for a,p in enumerate(P):
            t=(P[min(a+1,k-1)]-P[max(a-1,0)]).normalized(); u=(u-t*u.dot(t)).normalized() if u else t.orthogonal().normalized(); w=t.cross(u); R=r[a] if hasattr(r,'__len__') else r
            v+=[tuple(p+(u*math.cos(q)+w*math.sin(q))*R) for q in [j*2*math.pi/n for j in range(n)]]
        f=[(a*n+j,a*n+(j+1)%n,(a+1)*n+(j+1)%n,(a+1)*n+j) for a in range(k-1) for j in range(n)]
        if cap: f+=[tuple(range(n))[::-1],tuple(range((k-1)*n,k*n))]
        s.add(v,f,i)
    def rev(s,x,z,L,n=24): # turned round an axis along y: L = (y, radius, what)
        for (ya,ra,i),(yb,rb,_) in zip(L,L[1:]):
            P=lambda y,r:[(x+r*math.cos(j*2*math.pi/n),y,z+r*math.sin(j*2*math.pi/n)) for j in range(n)]
            if rb<.001: s.add(P(ya,ra)+[(x,yb,z)],[(j,(j+1)%n,n) for j in range(n)],i)
            elif ra<.001: s.add(P(yb,rb)+[(x,ya,z)],[((j+1)%n,j,n) for j in range(n)],i)
            else: s.add(P(ya,ra)+P(yb,rb),[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],i)
    def slab(s,A,B,i): # a wing: two four-cornered ends joined up
        s.add(A+B,[(0,1,2,3),(7,6,5,4)]+[(j,j+4,(j+1)%4+4,(j+1)%4) for j in range(4)],i)
    def obj(s,name,merge=.0008,outward=True,ang=34):
        bmesh.ops.remove_doubles(s.b,verts=s.b.verts[:],dist=merge)
        if outward: bmesh.ops.recalc_face_normals(s.b,faces=s.b.faces[:])
        me=bpy.data.meshes.new(name); s.b.to_mesh(me); me.set_sharp_from_angle(angle=math.radians(ang)); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); print('SHAPE',name,sum(len(p.vertices)-2 for p in me.polygons)); return o
# ---------- hull. Numbers: 0 skin 1 dark metal 2 rubber 3 glow (own material) 4 amber glow (own material) 5 cockpit glass 6 nozzle 7 fan 8 hazard frame 9 wing 10 fin 11 ramp 12 white lamp
h=Mk(); ST=[(-17,4.5,1.55,7.75,1.15),(-15.5,5.0,1.35,8.1,1.35),(-11,5.25,1.25,8.3,1.5),(3,5.25,1.25,8.3,1.5),(8,4.95,1.3,8.05,1.6),(12,4.2,1.45,7.35,1.6),(15.5,3.2,1.7,6.2,1.35),(18.5,2.15,2.05,5.0,.95),(20.6,1.2,2.45,4.2,.55),(21.6,.45,2.85,3.7,.2)]
def sect(y,w,a,b,c,n=5): return [(sx*(w-c)+c*math.cos(t),y,(b-c if sz>0 else a+c)+c*math.sin(t)) for sx,sz,t0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for t in [math.radians(t0+90*k/(n-1)) for k in range(n)]]
S=[sect(*q) for q in ST]; n=len(S[0]); 
for a in range(len(S)-1): h.add(S[a]+S[a+1],[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],0)
h.add(S[-1],[tuple(range(n))],0)
bw,z0,z1=2.7,2.25,5.9; pr=lambda p:(max(-bw,min(bw,p[0])),-17,max(z0,min(z1,p[2]))); h.add(S[0]+[pr(p) for p in S[0]],[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],1)
for f in(-1,1): h.box(f*2.7,-17.28,z0-.25,f*3.05,-16.9,z1+.35,8,.05); h.box(f*3.35,-17.22,6.05,f*3.95,-16.95,6.45,1,.05); h.box(f*3.42,-17.25,6.12,f*3.88,-17.2,6.38,12); h.tube([(f*2.86,-17.2,4.9),(f*2.50,-20.6,1.40)],.075,1); h.tube([(f*2.86,-17.2,4.9),(f*2.68,-18.8,3.13)],.12,1); h.box(f*2.72,-17.35,4.72,f*3.0,-17.1,5.1,1,.04)
h.box(-3.05,-17.28,z1,3.05,-16.9,z1+.35,8,.05); h.box(-3.05,-17.25,z0-.35,3.05,-16.9,z0-.02,1,.04)
h.box(-2.4,-25,-.02,2.4,-24.7,.07,8,.02)
h.slab([(-2.4,-25,.06),(2.4,-25,.06),(2.4,-17,z0),(-2.4,-17,z0)],[(-2.4,-25,-.02),(2.4,-25,-.02),(2.4,-17,z0-.28),(-2.4,-17,z0-.28)],11)
for f in(-1,1): h.slab([(f*2.4,-25,.0),(f*2.52,-25,.0),(f*2.52,-17,z0-.2),(f*2.4,-17,z0-.2)],[(f*2.4,-25,.2),(f*2.52,-25,.2),(f*2.52,-17,z0+.14),(f*2.4,-17,z0+.14)],1); h.tube([(f*2.36,-24.8,.17),(f*2.36,-17.1,z0+.10)],.028,4,6)
for i in range(16): y=-24.5+i*.47; z=.06+(y+25)/8*(z0-.06); h.box(-2.1,y,z-.02,2.1,y+.08,z+.035,2,.01,1)
for f in(-1,1): # engines, pylons, wings, fins, legs
    X=f*8.2; h.rev(X,4.8,[(-4.1,0,1),(-3.5,.30,1),(-4.1,.52,7),(-4.1,1.30,7),(-2.75,1.42,1),(-2.5,1.56,1),(-2.72,1.72,0),(-4.2,1.94,0),(-9.5,1.96,0),(-12.4,1.74,6),(-15.2,1.40,6),(-15.2,1.27,6),(-13.8,1.16,6),(-13.7,1.02,3),(-13.7,.46,6),(-14.7,.22,6),(-14.9,0,6)])
    for k in range(9): a=k*2*math.pi/9; c,s_=math.cos(a),math.sin(a); h.tube([(X+c*.5,-3.95,4.8+s_*.5),(X+c*1.3,-4.02,4.8+s_*1.3)],[.10,.17],7,5)
    for k in range(6): a=k*math.pi/3+.3; c,s_=math.cos(a),math.sin(a); h.box(-.012,-14.2,.40,.012,-13.72,1.16,6,M=Matrix.Translation((X,0,4.8))@Matrix.Rotation(a,4,'Y'))
    h.slab([(f*4.9,-13,4.5),(f*4.9,-4.6,4.5),(f*4.9,-4.6,5.5),(f*4.9,-13,5.5)],[(f*6.6,-12.2,4.55),(f*6.6,-5.4,4.55),(f*6.6,-5.4,5.2),(f*6.6,-12.2,5.2)],9)
    h.box(X-.28,-12.0,6.5,X+.28,-4.4,6.95,1,.12); h.box(X-1.9*f-.1,-10,4.55,X-1.9*f+.1,-6,5.05,1,.04)
    A=lambda x,ya,yb,z,t:[(x,ya,z-t*.25),(x,ya+(yb-ya)*.62,z-t),(x,yb,z),(x,ya+(yb-ya)*.62,z+t)]
    h.slab(A(f*9.9,-12.8,-5.0,4.95,.34),A(f*15.6,-14.6,-10.8,5.9,.12),9); h.box(f*15.55,-14.7,5.72,f*15.8,-10.7,6.08,1,.07); h.box(f*15.79,-13.6,5.86,f*15.84,-11.8,5.95,3)
    V=lambda x,ya,yb,z,t:[(x-t,ya+(yb-ya)*.55,z),(x,ya,z),(x+t,ya+(yb-ya)*.55,z),(x,yb,z)]
    h.slab(V(f*3.3,-16.7,-10.2,7.9,.24),V(f*5.0,-18.0,-15.0,11.6,.07),10); h.box(f*4.96,-17.9,11.55,f*5.06,-15.4,11.63,4)
    for x,y,l in((4.3,-13.5,1.0),(4.3,-4,1.0),(2.6,11.5,.8)):
        h.tube([(f*(x-.3),y,1.9),(f*(x+l),y,.28)],.17,1,10); h.tube([(f*(x-.1),y+.9,1.7),(f*(x+l*.75),y,.65)],.08,1); h.box(f*(x+l)-.62,y-.8,0,f*(x+l)+.62,y+.8,.2,1,.07); h.tube([(f*(x+l),y,.15),(f*(x+l),y,.45)],.24,1,10)
    h.box(f*5.22,-9.5,2.2,f*5.34,6.8,2.55,1,.05); h.box(f*5.33,-9.2,2.33,f*5.36,6.5,2.40,3); h.tube([(f*1.2,20.2,3.9),(f*1.25,23.4,3.95)],[.05,.015],1,6)
    h.box(f*1.4,9.3,1.25,f*2.0,9.9,1.38,12)
for y0,y1,w in((-14,-11.4,1.5),(-8.5,-4,1.1),(-1.5,1.6,1.7)): h.box(-w,y0,8.2,w,y1,8.55,1,.1); [h.box(-w+.15,y0+.2+k*.32,8.5,w-.15,y0+.32+k*.32,8.62,2,.02,1) for k in range(int((y1-y0-.3)/.32))]
h.rev(0,0,[(0,0,1)]*1) ; h.tube([(0,5.2,8.2),(0,5.2,9.3),(0,5.0,10.4)],[.10,.05,.02],1,6); h.tube([(0,4,8.2),(0,4,8.65)],[.55,.42],0,16); h.box(-.12,-9.9,8.25,.12,-9.6,8.6,4,.04)
hull=h.obj('ship')
# ---------- cabin: x 0 (middle) to 2.7 (wall). Numbers: 0 wall pad 1 rib 2 floor 3 ceiling 4 seat 5 metal tube 6 bin 7 bin door 8 net and vests 9 light 10 dark 11 amber strip 12 screen 13 door 14 window 15 red box 16 small light 17 sign
c=Mk(); Y=-7.3; F=2.25
def bay(c,y,k):
    c.add([(0,y,F),(2.7,y,F),(2.7,y+1.6,F),(0,y+1.6,F)],[(0,1,2,3)],2); c.add([(2.7,y,F),(2.7,y+1.6,F),(2.7,y+1.6,5.9),(2.7,y,5.9)],[(0,3,2,1)],10)
    c.box(2.50,y-.09,F,2.70,y+.09,4.80,1,.025); c.box(1.9,y-.07,5.62,2.7,y+.07,5.9,1,.025); c.box(0,y-.06,5.74,1.95,y+.06,5.88,1,.02)
    for za,zb in((3.02,3.52),(3.56,4.06),(4.10,4.62)): 
        for j in range(2): c.box(2.60,y+.12+j*.69,za,2.70,y+.79+j*.69,zb,0,.045,3)
    c.box(2.52,y+.09,F,2.7,y+1.51,F+.30,10,.02); c.box(2.505,y+.12,F+.30,2.53,y+1.48,F+.325,11)
    for j in range(2): # two seats
        q=y+.4+j*.8; c.box(2.06,q-.29,2.69,2.56,q+.29,2.80,4,.045,3); c.box(2.40,q-.27,2.84,2.54,q+.27,3.50,4,.05,3); c.box(2.42,q-.17,3.54,2.55,q+.17,3.80,4,.05,3)
        for s in(-1,1): c.box(2.36,q+s*.235-.045,2.86,2.42,q+s*.235+.045,3.44,4,.028,2); c.tube([(2.12,q+s*.24,2.67),(2.55,q+s*.24,2.67),(2.62,q+s*.24,2.45)],.018,5,6); c.box(2.38,q+s*.10-.02,3.44,2.425,q+s*.10+.02,3.60,8)
        c.box(2.16,q-.22,F+.02,2.52,q+.22,F+.27,8,.09,3)
    c.box(2.05,y+.08,4.76,2.7,y+1.52,4.82,6,.02); c.box(2.05,y+.06,4.80,2.7,y+.10,5.62,6); c.box(2.05,y+1.50,4.80,2.7,y+1.54,5.62,6); c.box(2.0,y+.06,5.56,2.7,y+1.54,5.64,6,.02)
    c.box(2.10,y+.25,4.735,2.20,y+1.35,4.76,16)
    if k: [c.box(2.0,y+.12+j*.47,4.84,2.06,y+.56+j*.47,5.54,7,.03,3) for j in range(3)]; [c.box(1.975,y+.27+j*.47,4.92,2.0,y+.41+j*.47,4.96,5,.01,1) for j in range(3)]
    else:
        for j in range(5): c.box(2.12,y+.13+j*.27,4.83,2.6,y+.37+j*.27,5.05+.09*(j%2),8,.07,3)
        for j in range(4): c.box(2.14,y+.16+j*.34,5.10+.05*(j%2),2.6,y+.47+j*.34,5.36+.04*(j%3),8,.08,3)
        for z in(4.98,5.18,5.38): c.tube([(2.05,y+.08,z),(2.03,y+.8,z-.03),(2.05,y+1.52,z)],.009,10,4)
        for j in range(6): c.tube([(2.05,y+.2+j*.24,4.8),(2.03,y+.2+j*.24,5.2),(2.05,y+.2+j*.24,5.58)],.009,10,4)
    c.box(0,y+.06,5.84,2.0,y+1.54,5.9,3); c.box(.62,y+.10,5.78,1.32,y+1.5,5.86,10,.02); c.box(.70,y+.16,5.765,1.24,y+1.44,5.785,9)
    c.box(1.45,y+.08,5.70,1.88,y+1.52,5.86,3,.05,3); 
    for x,r in((.12,.045),(.24,.03),(.31,.02)): c.tube([(x,y,5.78),(x,y+1.6,5.78)],r,5 if r>.04 else 10,8,False)
def module(y): m=Mk(); bay(m,y,1); bay(m,y+1.6,0); return m
c=module(Y)
# front wall, both halves
y=-4.1; c.fr=1; c.add([(-2.69,y+.004,F),(2.69,y+.004,F),(2.69,y+.004,5.89),(-2.69,y+.004,5.89)],[(0,1,2,3)],10)
for s in(-1,1):
    for za,zb in((2.35,3.4),(3.46,4.5),(4.56,5.78)): c.box(s*.98,y-.07,za,s*1.72,y+.02,zb,0,.04,3)
    c.box(s*1.78,y-.16,2.3,s*2.62,y,5.8,6,.05); c.box(s*1.86,y-.19,4.25,s*2.54,y-.14,4.75,12,.02); c.box(s*1.86,y-.19,3.62,s*2.54,y-.14,4.12,12,.02); c.box(s*1.95,y-.28,2.6,s*2.45,y-.14,3.4,15,.06,3); c.box(s*.80,y-.16,F,s*.95,y,5.3,1,.03); c.box(s*.02,y-.09,F+.03,s*.80,y,5.1,13,.05,3); c.box(s*.24,y-.105,3.95,s*.60,y-.08,4.65,14,.06,3); c.tube([(s*.12,y-.1,3.2),(s*.12,y-.17,3.25),(s*.12,y-.17,3.7),(s*.12,y-.1,3.75)],.02,5)
c.box(-.95,y-.16,5.1,.95,y,5.3,1,.03); c.box(-.80,y-.13,5.36,.80,y-.05,5.68,17,.03)
cab=c.obj('cabin',.0004,False); 
# ---------- the harness bar: pivots at the origin, behind the shoulders, and comes down over the chest (toward -x)
r=Mk(); 
for s in(-1,1): r.tube([(.02,s*.16,0),(-.08,s*.155,.075),(-.22,s*.15,.06),(-.36,s*.145,-.06),(-.43,s*.14,-.24),(-.43,s*.125,-.46),(-.38,s*.11,-.62)],[.030,.050,.058,.060,.062,.060,.045],0,10); r.tube([(-.42,s*.135,-.36),(-.47,s*.13,-.38),(-.49,s*.125,-.48),(-.44,s*.12,-.54)],.013,1,6)
r.tube([(-.41,-.135,-.55),(-.42,0,-.57),(-.41,.135,-.55)],.030,1,8); r.box(-.47,-.05,-.63,-.38,.05,-.51,2,.02); r.tube([(.03,-.19,0),(.03,.19,0)],.032,1,8)
bar=r.obj('bar')
# ---------- unwrap and bake
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def uv(o,mg):
    act(o); o.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=mg,area_weight=.2); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,margin=mg); bpy.ops.object.mode_set(mode='OBJECT')
uv(hull,.0012); uv(cab,.0012)
COL=[(.72,.75,.76),(.42,.45,.47),(.12,.13,.14),(.8,.82,.82),(.62,.16,.04),(.35,.36,.37),(.6,.63,.64),(.72,.74,.74),(.75,.24,.05),(1,1,1),(.06,.07,.08),(.9,.5,.1),(.1,.3,.4),(.5,.54,.56),(.03,.05,.07),(.7,.08,.05),(1,1,1),(.1,.3,.2)]
def bakes(o,R,kinds,samples):
    me=o.data; pid=np.zeros(len(me.polygons),np.int32); me.attributes['pid'].data.foreach_get('value',pid); A=me.color_attributes.new('pc','FLOAT_COLOR','CORNER'); C=me.color_attributes.new('cc','FLOAT_COLOR','CORNER')
    li=np.repeat(pid,[p.loop_total for p in me.polygons]); a=np.ones((len(li),4),np.float32); a[:,:3]=(li/32.)[:,None]; A.data.foreach_set('color',a.ravel()); a[:,:3]=np.array(COL,np.float32)[li]; C.data.foreach_set('color',a.ravel())
    m=bpy.data.materials.new('b_'+o.name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear(); out=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); df=N.new('ShaderNodeBsdfDiffuse'); ge=N.new('ShaderNodeNewGeometry'); at=N.new('ShaderNodeAttribute'); at.attribute_name='pc'; cc=N.new('ShaderNodeAttribute'); cc.attribute_name='cc'; t=N.new('ShaderNodeTexImage'); N.active=t; nt.links.new(cc.outputs[0],df.inputs[0]); me.materials.clear(); me.materials.append(m); z={}
    for k in kinds:
        im=bpy.data.images.new(k,R,R,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'; t.image=im; sc.cycles.samples=1
        if k in('pos','nor','id'): nt.links.new({'pos':ge.outputs['Position'],'nor':ge.outputs['Normal'],'id':at.outputs[0]}[k],em.inputs[0]); nt.links.new(em.outputs[0],out.inputs[0]); act(o); bpy.ops.object.bake(type='EMIT',margin=5,use_clear=True)
        else:
            nt.links.new(df.outputs[0],out.inputs[0]); sc.cycles.samples=samples; act(o); sc.world.light_settings.distance=1.1
            if k=='ao': bpy.ops.object.bake(type='AO',margin=5,use_clear=True)
            else: sc.cycles.max_bounces=5; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=5,use_clear=True)
        a=np.empty(R*R*4,np.float32); im.pixels.foreach_get(a); z[k]=a.reshape(R,R,4)[::-1,:,:3].copy(); bpy.data.images.remove(im); print('BAKED',o.name,k,round(time.time()-T0))
    return z
def save(n,z): np.savez(OUT+f's_{n}.npz',pos=z['pos'],nor=z['nor'].astype(np.float16),id=np.round(z['id'][...,0]*32).astype(np.uint8),**{k:z[k].astype(np.float16) for k in z if k in('ao','light')})
cab.hide_render=True; bar.hide_render=True; 'skiphull' in sys.argv or save('hull',bakes(hull,2048,('pos','nor','id','ao'),20)); hull.hide_render=True; cab.hide_render=False
z=bakes(cab,2048,('pos','nor','id'),1)
# the rest of the cabin around it, so the light bounces as it will in the game
m=cab.data.materials[0]; nb=[]
def around(me_,M): o=bpy.data.objects.new('n',me_); o.matrix_world=M; sc.collection.objects.link(o); nb.append(o)
def tomesh(mk): o=mk.obj('nb',.0004,False); a=o.data; C=a.color_attributes.new('cc','FLOAT_COLOR','CORNER'); q=np.zeros(len(a.polygons),np.int32); a.attributes['pid'].data.foreach_get('value',q); li=np.repeat(q,[p.loop_total for p in a.polygons]); v=np.ones((len(li),4),np.float32); v[:,:3]=np.array(COL,np.float32)[li]; C.data.foreach_set('color',v.ravel()); a.materials.append(m); bpy.data.objects.remove(o); return a
nm=tomesh(module(0)); half=Matrix.Translation((0,3.2,0))@Matrix.Rotation(math.pi,4,'Z')
for k in range(3): around(nm,Matrix.Translation((0,Y-3.2*k,0))@(Matrix.Identity(4) if k else Matrix.Translation((900,0,0)))); around(nm,Matrix.Translation((0,Y-3.2*k,0))@half)
def area(x,y,z,sx,sy,w,col): l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=w; l.color=col; o=bpy.data.objects.new('a',l); o.location=(x,y,z); sc.collection.objects.link(o)
for k in range(6):
    for s in(-1,1): area(s*.97,Y+.8+1.6*(1-k),5.755,.52,1.25,26,(.90,.97,1)); area(s*2.15,Y+.8+1.6*(1-k),4.73,.09,1.05,3.2,(1,.80,.55))
for s in(-1,1): area(s*2.2,-4.45,4.2,.5,.9,0.6,(.35,.8,1))
q=bakes(cab,1024,('light',),44)['light']; z['light']=q; save('cabin',z)
# ---------- sort the faces into the game's materials and write the model
def split(o,names,pick):
    me=o.data; pid=np.zeros(len(me.polygons),np.int32); me.attributes['pid'].data.foreach_get('value',pid); me.materials.clear(); [me.materials.append(bpy.data.materials.new(n)) for n in names]
    me.polygons.foreach_set('material_index',np.array([pick(i) for i in pid],np.int32)); [me.attributes.remove(me.attributes[a]) for a in('pc','cc','pid','fr') if a in me.attributes]
split(hull,['ship_skin','ship_glow','ship_amber','ship_lamp'],lambda i:{3:1,4:2,12:3}.get(i,0)); split(bar,['bar_pad','bar_metal'],lambda i:1 if i else 0)
# front wall is its own piece: everything at the far end that is not part of the repeating stretch
me=cab.data; act(cab); bpy.ops.object.mode_set(mode='EDIT'); bm=bmesh.from_edit_mesh(me); L=bm.faces.layers.int['fr']
for f in bm.faces: f.select_set(f[L]==1)
bmesh.update_edit_mesh(me); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); front=[o for o in bpy.context.selected_objects if o is not cab][0]; front.name='front'
for o in(cab,front): split(o,['ship_cabin'],lambda i:0)
cab.data.transform(Matrix.Translation((0,-Y,0)))
print('FRONT',len(front.data.polygons),'CABIN',len(cab.data.polygons),[tuple(round(q,2) for q in b) for b in(cab.bound_box[0],cab.bound_box[6],front.bound_box[0],front.bound_box[6])])
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in(hull,cab,front,bar)]
bpy.ops.export_scene.gltf(filepath=OUT+'ship.glb',use_selection=True,export_format='GLB',export_yup=True,export_apply=True,export_animations=False,export_image_format='NONE'); print('DONE',round(time.time()-T0),os.path.getsize(OUT+'ship.glb'))
