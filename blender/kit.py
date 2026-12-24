"""Exports the street kit for the game: every model at the origin, material NAMES are matched to real materials in game/src/materials.js.
Run: Blender -b --factory-startup --python blender/kit.py"""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); src=open(HERE+'/scene.py').read()
sys.argv=['x','--','1']; __file__=HERE+'/scene.py'
exec(src[:src.index('# ---------- street\n')]) # reuse the same builders as the look frames
for n in('paint','cloth','hull','sign_g','sign_y','hazard','lime','cream','glassw','glassb','ship','shipd','glow','bay','suit','gold','cape','energy','armor','evil','bike','red','umb','umb2','shed','copper','ply','spire','clock','arm','white','amber'): M.setdefault(n+'_k',mat('K '+n,(.8,.8,.8)))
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
b=B(); b.cyl((0,0,0),.16,.5,'red_l' if 0 else 'coat2',10,.14); b.cyl((0,0,.5),.17,.2,'coat2',10,.04); b.bar((-.24,0,.4),(.24,0,.4),.06,'coat2'); done([b.obj('x')],'hydrant')
b=B(); [b.cyl((R.uniform(-.6,.6),R.uniform(-.5,.5),0),.30,.45,'leaf',8,.09) for _ in range(6)]; done([b.obj('Bags',.07,True)],'bags')
b=B(); b.box(-.28,-.25,.0,.28,.25,1.05,'car_blu'); b.cyl((-.28,0,1.05),.25,.56,'car_blu',12,ax=0); done([b.obj('x')],'mailbox')
b=B(); [b.box(-.9,y-.05,.42,.9,y+.05,.47,'wood') for y in(-.18,-.05,.08,.21)]; [b.box(-.9,.24,z,.9,.28,z+.1,'wood') for z in(.6,.78)]; [b.box(x-.03,-.22,0,x+.03,.28,.9,'iron') for x in(-.75,.75)]; done([b.obj('x')],'bench')
b=B()
for s in(-.8,.8): b.bar((s,-.3,0),(s,0,1.05),.035,'iron'); b.bar((s,.3,0),(s,0,1.05),.035,'iron')
b.box(-1.1,-.05,.72,1.1,.05,1.02,'hazard_k'); done([b.obj('x')],'barricade')
# city bus, side-on road block
b=B(); b.box(-1.3,-6,.45,1.3,6,3.1,'paint_k'); [b.box(-1.32,y,1.45,1.32,y+1.35,2.5,'glass') for y in np.arange(-5.6,4.9,1.55)]; b.box(-1.1,-6.03,1.4,1.1,6.03,2.7,'glass'); b.box(-1.33,-6,1.05,1.33,6,1.2,'car_blu')
for s in(-1,1): [b.cyl((s*1.2-.15,y,.5),.5,.3,'rubber',16,ax=0) for y in(-3.9,3.9)]
for s in(-1,1): b.box(s*.95-.15,-6.06,.7,s*.95+.15,-5.98,.95,'tail'); b.box(s*.95-.18,5.98,.7,s*.95+.18,6.07,.95,'head')
done([b.obj('Bus',.06)],'bus')
from mathutils import noise as mn
def rock(name,seed,sc,sub):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); o=bpy.context.object; off=Vector((seed*7.7,3,1))
    for v in o.data.vertices: v.co=v.co*(1+.5*mn.noise(v.co*1.1+off)+.25*mn.noise(v.co*2.7+off)); v.co=Vector([round(c*3)/3*.35+c*.65 for c in v.co])*sc
    o.data.materials.append(M['stone' if seed%2 else 'red']); return o
for i in range(3): done([rock('r',i,1,2)],f'rubble{i}')
def tree2(seed):
    R.seed(seed); b=B()
    def br(p,d,l,r,k):
        e=p+d*l; b.bar(p,e,r,'wood')
        if k: [br(e,(d+Vector((R.uniform(-.8,.8),R.uniform(-.8,.8),R.uniform(-.1,.5)))).normalized(),l*R.uniform(.62,.82),r*.58,k-1) for _ in range(3 if k>2 else 2)]
    br(Vector((0,0,0)),Vector((0,0,1)),2.2,.12,5); return b.obj('t')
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
# person in separate limbs, pivots at the joints, built 1.75 m tall
def blob(rings,mats,name,n=10):
    v=[];f=[];
    for (cx,cy,z,rx,ry) in rings: v+=[(cx+rx*math.cos(2*math.pi*i/n),cy+ry*math.sin(2*math.pi*i/n),z) for i in range(n)]
    for k in range(len(rings)-1): f+=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for i in range(n)]
    f+=[tuple(range(n))[::-1],tuple(range((len(rings)-1)*n,len(rings)*n))]; me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); o=bpy.data.objects.new(name,me); C.objects.link(o)
    ks=list(dict.fromkeys(mats)); [me.materials.append(M[k]) for k in ks]
    for i,p in enumerate(me.polygons): r=min(i//n,len(mats)-1) if i<n*(len(rings)-1) else (0 if i==n*(len(rings)-1) else len(mats)-1); p.material_index=ks.index(mats[r]); p.use_smooth=True
    s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=1; import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return o
c='cloth_k'
done([blob([(0,0,-.10,.155,.105),(0,0,0,.185,.125),(0,0,.12,.175,.12),(0,0,.30,.19,.125),(0,0,.44,.215,.12),(0,-.005,.535,.17,.095),(0,0,.58,.075,.075),(0,.005,.61,.065,.07)],[c]*7,'t')],'p_torso')
h=blob([(0,0,-.02,.052,.055),(0,.0,.06,.054,.058),(0,.02,.10,.062,.078),(0,.018,.17,.078,.096),(0,.008,.235,.077,.096),(0,0,.285,.055,.07),(0,0,.305,.02,.03)],['skin']*6,'h')
hr=blob([(0,-.055,.08,.05,.03),(0,-.035,.15,.086,.075),(0,-.012,.235,.088,.104),(0,-.004,.29,.068,.085),(0,0,.322,.025,.032)],['hair']*4,'hr'); done([h,hr],'p_head')
done([blob([(0,0,.03,.045,.05),(0,0,-.03,.062,.065),(0,0,-.15,.052,.056),(0,0,-.29,.045,.047)],[c]*3,'a')],'p_uarm')
done([blob([(0,0,.02,.044,.046),(0,0,-.12,.042,.044),(0,.01,-.235,.034,.036),(0,.012,-.26,.026,.032),(0,.02,-.32,.022,.042),(0,.025,-.395,.014,.026)],[c,c,c,'skin','skin'],'f')],'p_farm')
done([blob([(0,0,.06,.085,.095),(0,0,-.05,.088,.095),(0,0,-.22,.072,.078),(0,0,-.42,.056,.060)],['jean']*3,'th')],'p_thigh')
done([blob([(0,0,.02,.056,.060),(0,-.012,-.12,.056,.064),(0,-.005,-.30,.042,.046),(0,0,-.38,.044,.05)],['jean']*3,'sh'),(lambda q:q)(blob([(0,.05,-.445,.045,.13),(0,.05,-.42,.05,.14),(0,.03,-.38,.045,.10),(0,0,-.35,.04,.05)],['rubber']*3,'ft'))],'p_shin')
exec(open(HERE+'/nyc.py').read())
bpy.ops.object.select_all(action='DESELECT')
for o in KIT: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=ROOT+'/game/assets/kit.glb',use_selection=True,export_format='GLB',export_yup=True,export_apply=True,export_animations=False)
print('EXPORTED',os.path.getsize(ROOT+'/game/assets/kit.glb'))
