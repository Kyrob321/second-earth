"""The two people fighting in the sky: MPFB (MakeHuman, CC0) bodies posed in flight, with suits painted from each point's place on the body.
Run: Blender -b -P blender/flyers.py -- hero   (and villain), then: python3 tools/pack_flyers.py"""
import bpy,sys,os,math,numpy as np
from mathutils import Vector,Matrix,Quaternion
from bl_ext.user_default.mpfb.services.humanservice import HumanService
OUT=os.path.dirname(os.path.abspath(__file__))+'/out/'; os.makedirs(OUT,exist_ok=True); W=sys.argv[sys.argv.index('--')+1]; HERO=W=='hero'; R=1024
bpy.ops.wm.read_factory_settings(use_empty=True)
i=HumanService._create_default_human_info_dict()
i['phenotype'].update(dict(gender=0. if HERO else 1.,age=.5,weight=.42 if HERO else .62,muscle=.92 if HERO else 1.,height=.62,proportions=.9,race=dict(caucasian=.34,african=.33,asian=.33)))
sk='young_african_female' if HERO else 'young_caucasian_male'
i.update(name='p',rig='mixamo',skin_material_type='MAKESKIN',skin_mhmat=f'skins/{sk}/{sk}.mhmat',eyes='eyes/low-poly/low-poly.mhclo',eyes_material_type='MAKESKIN')
if HERO: i.update(eyebrows='eyebrows/eyebrow001/eyebrow001.mhclo',hair='hair/ponytail01/ponytail01.mhclo')
s=HumanService.get_default_deserialization_settings(); s['subdiv_levels']=0; HumanService.deserialize_from_dict(i,s)
sc=bpy.context.scene; vl=bpy.context.view_layer; arm=[o for o in sc.objects if o.type=='ARMATURE'][0]; ms=[o for o in sc.objects if o.type=='MESH']; body=[o for o in ms if o.name.endswith('.body')][0]
def act(o):
    for x in sc.objects: x.select_set(False)
    vl.objects.active=o; o.select_set(True)
BH={b.name.replace('mixamorig:',''):arm.matrix_world@b.head_local for b in arm.data.bones}
for o in ms:
    act(o)
    if o.data.shape_keys: bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
    for md in list(o.modifiers):
        if md.type in('MASK','SUBSURF'): bpy.ops.object.modifier_move_to_index(modifier=md.name,index=0); bpy.ops.object.modifier_apply(modifier=md.name)
    me=o.data; me.uv_layers[0].name='UVMap'
    for k in range(len(me.uv_layers)-1,0,-1): me.uv_layers.remove(me.uv_layers[k])
    kd=3 if 'low-poly' in o.name else 2 if o is not body else 1
    # par: how far along the arm (1 shoulder, 2 elbow, 3 wrist), 0 elsewhere; which part this is; the head's share
    gn={g.index:g.name.replace('mixamorig:','') for g in o.vertex_groups}; D=[]
    for v in me.vertices:
        w=o.matrix_world@v.co; a=h=0.
        for q in v.groups:
            n=gn[q.group]
            if n.endswith('Arm') or 'Hand' in n: a+=q.weight
            if n.startswith('Head'): h+=q.weight
        S='Left' if w.x>0 else 'Right'; p=[BH[S+k] for k in('Arm','ForeArm','Hand')]; t1=(w-p[0]).dot(p[1]-p[0])/(p[1]-p[0]).length_squared; t2=(w-p[1]).dot(p[2]-p[1])/(p[2]-p[1]).length_squared
        D+=[(1+min(1,max(0,t1)) if t2<0 else 2+min(2,t2)) if a>.5 else a,kd/4,h]
    at=me.attributes.new('par','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',D)
    t=sum(len(p.vertices)-2 for p in me.polygons); lim={1:15000,2:2600,3:300}[kd]
    if t>lim: d=o.modifiers.new('d','DECIMATE'); d.ratio=lim/t; bpy.ops.object.modifier_move_to_index(modifier='d',index=0); bpy.ops.object.modifier_apply(modifier='d')
act(body); [o.select_set(True) for o in ms]; bpy.ops.object.join(); me=body.data
uv=me.uv_layers.new(name='UV2'); me.uv_layers.active=uv; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.reveal(); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=0.); bpy.ops.object.mode_set(mode='OBJECT')
u=me.uv_layers['UV2'].data
for p in me.polygons:
    k=1.7 if p.center.z>BH['Head'].z else 1
    for l in p.loop_indices: u[l].uv=u[l].uv*k
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
for p in me.polygons: p.use_smooth=True
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=1; sc.world=bpy.data.worlds.new('w'); S=[]
for m in me.materials:
    m.use_nodes=True; nt=m.node_tree; o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED']; e=nt.nodes.new('ShaderNodeEmission'); t=nt.nodes.new('ShaderNodeTexImage'); q=nt.nodes.new('ShaderNodeUVMap'); q.uv_map='UV2'; nt.links.new(q.outputs[0],t.inputs[0]); nt.nodes.active=t; nt.links.new(e.outputs[0],o.inputs[0])
    def src(n,d):
        if b and b[0].inputs[n].links: return b[0].inputs[n].links[0].from_socket
        v=nt.nodes.new('ShaderNodeRGB'); x=b[0].inputs[n].default_value if b else d; v.outputs[0].default_value=tuple(x) if hasattr(x,'__len__') else (x,x,x,1); return v.outputs[0]
    ge=nt.nodes.new('ShaderNodeNewGeometry'); ak=nt.nodes.new('ShaderNodeAttribute'); ak.attribute_name='par'
    S.append((nt,e,t,dict(bc=src('Base Color',(.5,.5,.5,1)),al=src('Alpha',1.),pos=ge.outputs['Position'],nor=ge.outputs['Normal'],par=ak.outputs['Vector'])))
def bake(w,flt,typ='EMIT'):
    im=bpy.data.images.new(w,R,R,float_buffer=flt,alpha=True); im.colorspace_settings.name='Non-Color' if flt else 'sRGB'
    for nt,e,t,s in S:
        t.image=im
        if typ=='EMIT': nt.links.new(s[w],e.inputs[0])
    act(body); bpy.ops.object.bake(type=typ,margin=6,use_clear=True); a=np.empty(R*R*4,np.float32); im.pixels.foreach_get(a); return a.reshape(R,R,4)[::-1]
z={k:bake(k,k!='bc')[...,:3] for k in('bc','al','pos','nor','par')}; sc.cycles.samples=24; sc.world.light_settings.distance=.35; z['ao']=bake('ao',True,'AO')[...,:3]
np.savez_compressed(OUT+f'f_{W}.npz',**{k:v.astype(np.float16) for k,v in z.items()},**{'J_'+k:np.array(v) for k,v in BH.items()})
# the pose: each bone is turned so it points where it should, parents first
pb=arm.pose.bones; mw=arm.matrix_world; N=lambda n:pb['mixamorig:'+n]
def turn(n,q):
    b=N(n); h=b.head.copy(); b.matrix=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@b.matrix; vl.update()
def aim(n,c,d,roll=0):
    b=N(n); cur=(N(c).head-b.head).normalized(); d=Vector(d).normalized(); turn(n,cur.rotation_difference(d))
    if roll: turn(n,Quaternion(d,math.radians(roll)))
def curl(s,a,th):
    kn=(N(s+'HandPinky1').head-N(s+'HandIndex1').head).normalized(); f=['Index','Middle','Ring','Pinky']; d1=(N(s+'HandMiddle2').head-N(s+'HandMiddle1').head); d3=N(s+'HandMiddle3').head-N(s+'HandMiddle2').head; sg=1 if d1.cross(d3).dot(kn)>0 else -1
    for k in f:
        for j,m in((1,1.),(2,1.15),(3,.7)): turn(f'{s}Hand{k}{j}',Quaternion(kn,math.radians(a*m*sg)))
    for j in(2,3): turn(f'{s}HandThumb{j}',Quaternion(kn,math.radians(th*sg)))
if HERO:
    aim('Spine','Spine1',(0,-.04,1)); aim('Spine2','Neck',(0,.16,1)); aim('Neck','Head',(0,.34,1)); turn('Head',Quaternion((1,0,0),math.radians(-38)))
    aim('RightShoulder','RightArm',(-.62,0,.62)); aim('RightArm','RightForeArm',(-.10,-.10,1)); aim('RightForeArm','RightHand',(.10,-.08,1)); aim('RightHand','RightHandMiddle1',(.04,-.02,1)); curl('Right',74,28)
    aim('LeftArm','LeftForeArm',(.30,.20,-1)); aim('LeftForeArm','LeftHand',(.02,-.10,-1)); aim('LeftHand','LeftHandMiddle1',(0,-.05,-1)); curl('Left',66,24)
    aim('LeftUpLeg','LeftLeg',(.02,.03,-1)); aim('LeftLeg','LeftFoot',(-.03,.07,-1)); aim('LeftFoot','LeftToeBase',(0,-.10,-1)); aim('RightUpLeg','RightLeg',(-.03,-.42,-1)); aim('RightLeg','RightFoot',(.05,.26,-1)); aim('RightFoot','RightToeBase',(0,.05,-1))
else:
    aim('Spine','Spine1',(0,-.10,1)); aim('Spine2','Neck',(0,.10,1)); aim('Neck','Head',(0,.20,1)); turn('Head',Quaternion((1,0,0),math.radians(-46)))
    for s,k in(('Left',1),('Right',-1)):
        aim(s+'Shoulder',s+'Arm',(k,-.05,.30))
    aim('LeftArm','LeftForeArm',(.62,-.42,.75)); aim('LeftForeArm','LeftHand',(-.22,-.25,1)); aim('LeftHand','LeftHandMiddle1',(-.10,.15,1)); curl('Left',26,8)
    aim('RightArm','RightForeArm',(-.80,.10,-.55)); aim('RightForeArm','RightHand',(-.10,-.55,-.30)); aim('RightHand','RightHandMiddle1',(.1,-.6,.2)); curl('Right',30,8)
    aim('LeftUpLeg','LeftLeg',(.12,-.30,-1)); aim('LeftLeg','LeftFoot',(.02,.20,-1)); aim('LeftFoot','LeftToeBase',(0,.10,-1)); aim('RightUpLeg','RightLeg',(-.14,.04,-1)); aim('RightLeg','RightFoot',(-.02,.22,-1)); aim('RightFoot','RightToeBase',(0,-.05,-1))
BM={b.name.replace('mixamorig:',''):mw@b.matrix@b.bone.matrix_local.inverted()@mw.inverted() for b in pb}
act(body)
for md in list(body.modifiers):
    if md.type=='ARMATURE': bpy.ops.object.modifier_apply(modifier=md.name)
mat=bpy.data.materials.new('fly_'+W); me.materials.clear(); me.materials.append(mat)
for p in me.polygons: p.material_index=0
me.uv_layers.remove(me.uv_layers['UVMap']); 
for a in list(me.attributes):
    if a.name=='par': me.attributes.remove(a)
O=[body]
if not HERO: # horns, shoulder blades of armour and back spines, fixed to the bone they belong to
    pl=bpy.data.materials.new('K armor')
    def tube(bn,pts,rad,n=10):
        T=BM[bn]; P=[Vector(p) for p in pts]; v=[];f=[]; k=len(P)
        for a,p in enumerate(P):
            t=(P[min(a+1,k-1)]-P[max(a-1,0)]).normalized(); sd=t.cross(Vector((0,1,0))); sd=sd.normalized() if sd.length>.05 else Vector((1,0,0)); up=sd.cross(t); rx,ry=rad[a]
            v+=[tuple(T@(p+sd*rx*math.cos(q)+up*ry*math.sin(q))) for q in np.linspace(0,2*math.pi,n,False)]
        for a in range(k-1): f+=[(a*n+j,a*n+(j+1)%n,(a+1)*n+(j+1)%n,(a+1)*n+j) for j in range(n)]
        f+=[tuple(range(n))[::-1],tuple(range((k-1)*n,k*n))]; q=bpy.data.meshes.new('t'); q.from_pydata(v,[],f); q.materials.append(pl); o=bpy.data.objects.new('t',q); sc.collection.objects.link(o)
        for p in q.polygons: p.use_smooth=True
        act(o); m=o.modifiers.new('s','SUBSURF'); m.levels=2; bpy.ops.object.modifier_apply(modifier='s'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); O.append(o)
    H=BH['Head']; top=H.z+.20
    for k in(-1,1):
        tube('Head',[(k*.055,H.y-.02,top-.055),(k*.115,H.y+.01,top-.015),(k*.165,H.y+.06,top+.05),(k*.150,H.y+.13,top+.15),(k*.105,H.y+.19,top+.23)],[(.034,.030),(.032,.028),(.024,.022),(.014,.013),(.002,.002)])
        S='Left' if k>0 else 'Right'; a=BH[S+'Arm']
        for j,(dz,l) in enumerate(((.075,.19),(.03,.16),(-.02,.13))): tube(S+'Arm',[(a.x-k*.05,a.y+.02,a.z+dz-.02),(a.x+k*.06,a.y+.01,a.z+dz),(a.x+k*l,a.y+.02,a.z+dz+.05-j*.02)],[(.035,.105-j*.01),(.022,.090-j*.01),(.002,.012)])
    for j in range(5):
        bn='Spine2' if j<3 else 'Spine'; zz=BH['Neck'].z-.03-j*.10; tube(bn,[(0,BH[bn].y+.09,zz),(0,BH[bn].y+.17,zz-.03),(0,BH[bn].y+.27-j*.025,zz-.10)],[(.026,.034),(.017,.022),(.002,.002)],8)
c=BM['Hips']@BH['Hips']; Q=Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))@Matrix.Translation(-c)
for o in O: o.data.transform(Q@o.matrix_world); o.matrix_world=Matrix.Identity(4); o.parent=None
act(O[0]); [o.select_set(True) for o in O]; bpy.ops.object.join(); body.name=W; print('TRIS',sum(len(p.vertices)-2 for p in body.data.polygons))
for g in list(body.vertex_groups): body.vertex_groups.remove(g)
bpy.data.objects.remove(arm); act(body); bpy.ops.export_scene.gltf(filepath=OUT+f'fly_{W}.glb',use_selection=True,export_format='GLB',export_yup=True,export_apply=True,export_animations=False,export_materials='EXPORT',export_image_format='NONE'); print('DONE',W)
