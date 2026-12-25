"""Builds one New Yorker from MPFB (MakeHuman, CC0 parts) as a light mesh with 13 joint weights and a 1024 texture tile.
Run: Blender -b -P blender/people.py -- <index>     then: python3 tools/pack_people.py"""
import bpy,sys,os,json,math,numpy as np
from bl_ext.user_default.mpfb.services.humanservice import HumanService
OUT=os.path.dirname(os.path.abspath(__file__))+'/out/'; I=int(sys.argv[sys.argv.index('--')+1]); R=1024; TR=6500
M,F=1.0,0.0
def P(g,age,w,mu,h,race,skin,hair,cloth,shoe,waist,flat=0): return dict(g=g,age=age,w=w,mu=mu,h=h,race=race,skin=skin,hair=hair,cloth=cloth,shoe=shoe,waist=waist,flat=flat)
L=[P(M,.5,.45,.55,.6,'caucasian','young_caucasian_male','short02','male_casualsuit05','shoes01',.93),
 P(F,.48,.42,.45,.5,'asian','young_asian_female','long01','female_casualsuit01','shoes05',.98,1),
 P(M,.62,.62,.5,.62,'african','middleage_african_male','short04','male_elegantsuit01','shoes03',9),
 P(F,.5,.5,.5,.55,'african','young_african_female','bob01','female_elegantsuit01','shoes03',1.0),
 P(M,.45,.4,.5,.55,'asian','young_asian_male','short01','male_casualsuit06','shoes06',.93,1),
 P(F,.66,.55,.4,.45,'caucasian','middleage_caucasian_female','ponytail01','female_elegantsuit01','shoes04',1.0),
 P(M,.7,.75,.5,.5,'caucasian','middleage_caucasian_male','short03','male_casualsuit03','shoes04',.93),
 P(F,.44,.35,.5,.6,'caucasian','young_caucasian_female','bob02','female_casualsuit01','shoes02',.98,1)][I]
bpy.ops.wm.read_factory_settings(use_empty=True); g='male' if L['g'] else 'female'
info=HumanService._create_default_human_info_dict(); info['phenotype'].update(dict(gender=L['g'],age=L['age'],weight=L['w'],muscle=L['mu'],height=L['h'],proportions=.6,race={k:float(k==L['race']) for k in('caucasian','african','asian')}))
sk=L['skin']; info.update(name='p',rig='mixamo',skin_material_type='MAKESKIN',skin_mhmat=f'skins/{sk}/{sk}.mhmat',eyes='eyes/low-poly/low-poly.mhclo',eyes_material_type='MAKESKIN',eyebrows='eyebrows/eyebrow001/eyebrow001.mhclo',hair=f"hair/{L['hair']}/{L['hair']}.mhclo",clothes=[f'clothes/{c}/{c}.mhclo' for c in(L['cloth'],L['shoe'])],clothes_material_type='MAKESKIN')
st=HumanService.get_default_deserialization_settings(); st['subdiv_levels']=0; HumanService.deserialize_from_dict(info,st)
sc=bpy.context.scene; vl=bpy.context.view_layer; arm=[o for o in sc.objects if o.type=='ARMATURE'][0]
def act(o):
    for x in sc.objects: x.select_set(False)
    vl.objects.active=o; o.select_set(True)
ms=[o for o in sc.objects if o.type=='MESH']; body=[o for o in ms if o.name.endswith('.body')][0]
KIND=lambda n:4 if 'low-poly' in n else 1 if L['cloth'] in n else 2 if L['hair'] in n or 'eyebrow' in n else 3 if 'shoes' in n else 0
for o in ms:
    act(o)
    if o.data.shape_keys: bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
    for md in list(o.modifiers):
        if md.type in('MASK','SUBSURF'): bpy.ops.object.modifier_move_to_index(modifier=md.name,index=0); bpy.ops.object.modifier_apply(modifier=md.name)
    o.data.uv_layers[0].name='UVMap'
    for i in range(len(o.data.uv_layers)-1,0,-1): o.data.uv_layers.remove(o.data.uv_layers[i])
    n=len(o.data.polygons); at=o.data.attributes.new('kind','FLOAT','FACE'); at.data.foreach_set('value',[float(KIND(o.name))]*n)
    # hair keeps more of its faces than the hidden rest
    t=sum(len(p.vertices)-2 for p in o.data.polygons); lim={4:200,0:2900,1:2000,2:1500 if 'eyebrow' not in o.name else 60,3:500}[KIND(o.name)] if 'low-poly' not in o.name else 200
    print('PART',o.name,t)
    if t>lim: d=o.modifiers.new('d','DECIMATE'); d.ratio=lim/t; bpy.ops.object.modifier_move_to_index(modifier='d',index=0); bpy.ops.object.modifier_apply(modifier='d')
act(body); [o.select_set(True) for o in ms]; bpy.ops.object.join(); me=body.data; mw=body.matrix_world.copy()
uv=me.uv_layers.new(name='UV2'); me.uv_layers.active=uv; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.reveal(); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.0); bpy.ops.object.mode_set(mode='OBJECT')
hz=(arm.matrix_world@arm.data.bones['mixamorig:Head'].head_local).z; u=me.uv_layers['UV2'].data
for p in me.polygons: # the face gets more of the picture
    k=2.7 if (mw@p.center).z>hz else 1
    for l in p.loop_indices: u[l].uv=u[l].uv*k
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.cycles.device='CPU'; S=[]
for m in me.materials:
    m.use_nodes=True; nt=m.node_tree; o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED']; e=nt.nodes.new('ShaderNodeEmission'); t=nt.nodes.new('ShaderNodeTexImage'); q=nt.nodes.new('ShaderNodeUVMap'); q.uv_map='UV2'; nt.links.new(q.outputs[0],t.inputs[0]); nt.nodes.active=t; nt.links.new(e.outputs[0],o.inputs[0])
    def src(n,d):
        if b and b[0].inputs[n].links: return b[0].inputs[n].links[0].from_socket
        v=nt.nodes.new('ShaderNodeRGB'); x=b[0].inputs[n].default_value if b else d; v.outputs[0].default_value=tuple(x) if hasattr(x,'__len__') else (x,x,x,1); return v.outputs[0]
    ge=nt.nodes.new('ShaderNodeNewGeometry'); ak=nt.nodes.new('ShaderNodeAttribute'); ak.attribute_name='kind'
    S.append((nt,e,t,dict(bc=src('Base Color',(.5,.5,.5,1)),al=src('Alpha',1.0),pos=ge.outputs['Position'],kind=ak.outputs['Fac'])))
def bake(w,flt):
    im=bpy.data.images.new(w,R,R,float_buffer=flt,alpha=True); im.colorspace_settings.name='Non-Color' if flt else 'sRGB'
    for nt,e,t,s in S: t.image=im; w=='ao' or nt.links.new(s[w],e.inputs[0])
    act(body); bpy.ops.object.bake(type='AO' if w=='ao' else 'EMIT',margin=6,use_clear=True); a=np.empty(R*R*4,np.float32); im.pixels.foreach_get(a); return a.reshape(R,R,4)[::-1]
bc,al,pos,kind=bake('bc',False)[...,:3],bake('al',True)[...,0],bake('pos',True),bake('kind',True)[...,0]
sc.world=sc.world or bpy.data.worlds.new('w'); sc.world.light_settings.distance=.22; sc.cycles.samples=32; ao=bake('ao',True)[...,0]
hipz=(arm.matrix_world@arm.data.bones['mixamorig:Hips'].head_local).z
top=(np.abs(kind-1)<.1)&(pos[...,2]>hipz+(.0 if L['flat'] else .02))&(L['waist']<9)
if L['flat']: # plain shirt in place of the printed one
    v=bc[top]; q=np.percentile(v.mean(1),60) if len(v) else .5; bc[top]=np.clip(.62+.25*(np.clip(v.mean(1),q*.55,q)-q)/max(q,.1),0,1)[:,None]
np.savez_compressed(OUT+f'p{I}.npz',bc=(bc*255).astype(np.uint8),al=(np.clip(al,0,1)*255).astype(np.uint8),top=top,ao=(np.clip(ao,0,1)*255).astype(np.uint8),kind=np.round(kind).astype(np.uint8))
# joints, x to the right when seen from behind, y up, walks toward -z
B=lambda n:(lambda v:[-v.x,v.z,v.y])(arm.matrix_world@arm.data.bones['mixamorig:'+n].head_local)
J={k:B(n) for k,n in dict(hips='Hips',spine='Spine1',neck='Neck',ua0='LeftArm',ua1='RightArm',fa0='LeftForeArm',fa1='RightForeArm',ha0='LeftHand',ha1='RightHand',th0='LeftUpLeg',th1='RightUpLeg',sh0='LeftLeg',sh1='RightLeg',ft0='LeftFoot',ft1='RightFoot',to0='LeftToeBase',to1='RightToeBase').items()}
def bone(n):
    n=n.replace('mixamorig:',''); s=0 if n.startswith('Left') else 1; b=n[4:] if s==0 else n[5:] if n.startswith('Right') else n
    if n=='Hips': return[(0,1)]
    if n=='Spine': return[(0,.5),(1,.5)]
    if n.startswith('Spine') or b=='Shoulder': return[(1,1)]
    if n=='Neck': return[(1,.4),(2,.6)]
    if n.startswith('Head') or 'Eye' in n: return[(2,1)]
    if b=='Arm': return[(3+s,1)]
    if b=='ForeArm' or b.startswith('Hand'): return[(5+s,1)]
    if b=='UpLeg': return[(7+s,1)]
    if b=='Leg': return[(9+s,1)]
    if b.startswith('Foot') or b.startswith('Toe'): return[(11+s,1)]
    return[]
nm=mw.to_3x3()
def export(tag):
    me=body.data; gm={x.index:bone(x.name) for x in body.vertex_groups}; me.calc_loop_triangles(); W=np.zeros((len(me.vertices),13))
    for v in me.vertices:
        for q in v.groups:
            for b,k in gm.get(q.group,[]): W[v.index,b]+=q.weight*k
    W[W.sum(1)==0,0]=1; ix=np.argsort(-W,1)[:,:4]; ww=np.take_along_axis(W,ix,1); ww/=ww.sum(1,keepdims=True)
    for p in me.polygons: p.use_smooth=True
    seen={}; V=[];T=[]; uvd=me.uv_layers['UV2'].data
    co=np.array([(mw@v.co)[:] for v in me.vertices]); no=np.array([(nm@v.normal).normalized()[:] for v in me.vertices])
    for t in me.loop_triangles:
        for l in t.loops[::-1] if 0 else t.loops:
            vi=me.loops[l].vertex_index; q=uvd[l].uv; key=(vi,round(q.x,5),round(q.y,5))
            if key not in seen: seen[key]=len(V); c,n=co[vi],no[vi]; V.append([-c[0],c[2],c[1],-n[0],n[2],n[1],q.x,q.y,*ix[vi],*ww[vi]])
            T.append(seen[key])
    np.savez(OUT+f'm{I}{tag}.npz',V=np.array(V,np.float32),T=np.array(T,np.uint32)); print('PERSON',I,tag,len(V),len(T)//3); return co
co=export('')
json.dump(dict(J=J,z0=float(co[:,2].min()),h=float(co[:,2].max()-co[:,2].min())),open(OUT+f'j{I}.json','w'))
act(body); d=body.modifiers.new('lo','DECIMATE'); d.ratio=.17; bpy.ops.object.modifier_move_to_index(modifier='lo',index=0); bpy.ops.object.modifier_apply(modifier='lo'); export('lo')
