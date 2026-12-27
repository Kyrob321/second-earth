"""Two holes a falling rock leaves in a street: a bowl through asphalt, gravel and earth, heaved slabs round it, a snapped pipe.
The hole is 1 unit in radius (the game scales it). Colours are on the vertices; alpha is 1 where the asphalt picture shows.
Run: Blender -b --factory-startup --python blender/crater.py"""
import bpy, math, random, os
from mathutils import Vector, noise as mn, Matrix
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'game/assets/crater.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
mat=bpy.data.materials.new('crater'); objs=[]
def make(name,seed,pipe):
    R=random.Random(seed); V=[];F=[];C=[]
    n1=lambda x,y,z=0.:mn.noise(Vector((x+seed*3.1,y+1.7,z)))
    def face(p,c):
        k=len(V); V.extend(p); C.extend(c if isinstance(c,list) else [c]*len(p)); F.append(list(range(k,k+len(p))))
    # the bowl: rings from the torn edge down to the bottom
    N=44; prof=[(1.10,-.004),(1.03,-.03),(.985,-.085),(.93,-.105),(.86,-.19),(.74,-.29),(.58,-.375),(.38,-.43),(.18,-.455),(0,-.46)]
    col=[(.035,.035,.037),(.045,.045,.047),(.03,.03,.032),(.10,.088,.074),(.085,.068,.052),(.066,.045,.030),(.05,.034,.023),(.036,.025,.018),(.026,.019,.015),(.02,.015,.012)]
    def pt(i,j):
        r,z=prof[j]; a=i/N*2*math.pi; ca,sa=math.cos(a),math.sin(a); w=min(1,j/3)
        r*=1+.09*n1(ca*2.2,sa*2.2,j*.35)*w+.05*n1(ca*6,sa*6,j)*w; z+=(.07*n1(ca*r*3.1,sa*r*3.1,2)+.045*n1(ca*r*8,sa*r*8,5))*w*(1 if j<9 else .5)
        return (ca*r,sa*r,z)
    def cl(i,j):
        a=(i%N)/N*2*math.pi; k=1+.55*n1(math.cos(a)*5,math.sin(a)*5,j*1.3); return tuple(max(0,q*k) for q in col[j])+(0,)
    for j in range(len(prof)-1):
        for i in range(N):
            if j==len(prof)-2: face([pt(i,j),pt(9,j+1) if 0 else (0,0,prof[-1][1]),pt(i+1,j)][::-1],[cl(i,j)]*3)
            else: face([pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)][::-1],[cl(i,j+1),cl(i+1,j+1),cl(i+1,j),cl(i,j)])
    # a slab: outline (x,y) on the flat, thickness, then a turn about its own middle and a lift
    def slab(P,th,tilt,axis,lift,shift=(0,0),top=(.92,.92,.94,1)):
        c=Vector((sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P),0)); M=Matrix.Translation(c+Vector((shift[0],shift[1],lift)))@Matrix.Rotation(tilt,4,axis)
        q=lambda p,z,k=1.:tuple(M@Vector(((p[0]-c.x)*k,(p[1]-c.y)*k,z)))
        n=len(P); T=[q(p,0,.985) for p in P]; U=[q(p,-.012) for p in P]; mid=[q(p,-th*.45,R.uniform(.98,1.05)) for p in P]; B=[q(p,-th,R.uniform(.86,1.0)) for p in P]
        face(T,top)
        for i in range(n):
            j=(i+1)%n; face([U[i],U[j],T[j],T[i]],(.42,.42,.43,0)); g=R.uniform(.75,1.2)
            face([mid[i],mid[j],U[j],U[i]],(.115*g,.115*g,.12*g,0)); face([B[i],B[j],mid[j],mid[i]],(.21*g,.19*g,.165*g,0))
        face(B[::-1],(.16,.14,.12,0))
    a=R.random(); end=a+2*math.pi; k=0
    while a<end-.12:
        w=min(R.uniform(.16,.44),end-a); 
        if end-a-w<.18: w=end-a
        r0=R.uniform(.80,.98); r1=R.uniform(1.12,1.50); m=a+w/2; g=.012
        P=[(math.cos(a+g)*r0,math.sin(a+g)*r0),(math.cos(a+g)*r1*R.uniform(.88,1.06),math.sin(a+g)*r1*R.uniform(.88,1.06)),(math.cos(m)*r1*R.uniform(.98,1.10),math.sin(m)*r1*R.uniform(.98,1.10)),(math.cos(a+w-g)*r1*R.uniform(.88,1.06),math.sin(a+w-g)*r1*R.uniform(.88,1.06)),(math.cos(a+w-g)*r0*R.uniform(.96,1.1),math.sin(a+w-g)*r0*R.uniform(.96,1.1)),(math.cos(m)*r0*R.uniform(.92,1.02),math.sin(m)*r0*R.uniform(.92,1.02))]
        ax=Vector((-math.sin(m),math.cos(m),0)); L=r1-r0; t=R.uniform(.12,.62)
        if k%6==3: slab(P,.075,-R.uniform(.5,.85),ax,-.14,(-math.cos(m)*.12,-math.sin(m)*.12)) # this one dropped into the hole
        else: slab(P,.075,t,ax,math.sin(t)*L*.5+.012)
        a+=w; k+=1
    # broken pieces: on the slope, and thrown out over the road
    for i in range(64):
        out=i>=26; a=R.random()*6.283; r=1.2+1.5*R.random()**1.6 if out else R.uniform(.12,.8); s=R.uniform(.018,.085) if out else R.uniform(.05,.15); n=R.randint(4,6); x,y=math.cos(a)*r,math.sin(a)*r
        z=0 if out else -.46+.36*min(1,r/.9)**2
        P=[(x+math.cos(b/n*6.283)*s*R.uniform(.7,1.2),y+math.sin(b/n*6.283)*s*R.uniform(.7,1.2)) for b in range(n)]
        d=(.8,.8,.82,1) if R.random()<.6 else (.30,.26,.21,0); slab(P,min(.06,s*.8),R.uniform(-.35,.35),Vector((math.cos(a),math.sin(a),0)),z+min(.06,s*.8)*.9,top=d)
    def tube(p,q,r,c,n=12):
        p,q=Vector(p),Vector(q); d=(q-p).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); o=lambda b,i,k=1.:tuple(b+(u*math.cos(i/n*6.283)+v*math.sin(i/n*6.283))*r*k)
        for i in range(n): face([o(p,i),o(p,i+1),o(q,i+1),o(q,i)],c); face([o(q,i),o(q,i+1),o(q-d*.12,i+1,.78),o(q-d*.12,i,.78)],(.02,.018,.016,0))
    if pipe: tube((-1.0,.18,-.24),(-.36,.10,-.26),.085,(.27,.13,.07,0)); tube((1.0,-.06,-.22),(.52,-.02,-.20),.085,(.27,.13,.07,0)); tube((-.56,.125,-.25),(-.50,.118,-.25),.105,(.20,.10,.06,0))
    else:
        for y in(-.2,-.06): tube((-1.0,y,-.16),(R.uniform(-.3,.1),y+.1,-.30),.022,(.05,.05,.055,0),6)
    # soot: black at the edge of the hole, fading outwards in uneven streaks
    for i,p in enumerate(V):
        r=math.hypot(p[0],p[1]); a=math.atan2(p[1],p[0]); q=max(0,min(1,(r-.75)/(.75+.7*mn.noise(Vector((math.cos(a)*3+seed,math.sin(a)*3,.3)))))) if p[2]>-.12 else .75
        k=.16+.84*q; C[i]=(C[i][0]*k,C[i][1]*k,C[i][2]*k,C[i][3])
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); ca=me.color_attributes.new('Color','FLOAT_COLOR','CORNER')
    for l in me.loops: ca.data[l.index].color=C[l.vertex_index]
    uv=me.uv_layers.new(name='UV')
    for l in me.loops: p=V[l.vertex_index]; uv.data[l.index].uv=(p[0]*.55,p[1]*.55)
    me.materials.append(mat); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.update(); print(name,sum(len(f)-2 for f in F)); return o
make('crater0',5,True); make('crater1',12,False)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=True,export_active_vertex_color_when_no_material=True)
