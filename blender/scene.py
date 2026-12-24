"""Second Earth: the street and the sky. Everything is modelled here from code.
Run: Blender -b --factory-startup --python blender/scene.py -- <beat 1-3> [width] [samples]"""
import bpy, math, os, sys, random, numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; BEAT=int(A[0]); WID=int(A[1]) if len(A)>1 else 960; SPP=int(A[2]) if len(A)>2 else 48
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R=random.Random(616)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S=bpy.context.scene; C=S.collection
CFG={ # elev/azim of the other Earth's centre, angular radius (deg), sun dir on it, damage, haze, power
1:dict(el=27,az=9,rad=10.5,crack=0,burn=.25,haze=(.010,.016,.022),power=1.0,exp=.6),
2:dict(el=31,az=7,rad=19,crack=.35,burn=1.1,haze=(.035,.024,.020),power=.75,exp=.35),
3:dict(el=42,az=21,rad=36,crack=1,burn=1.3,haze=(.060,.019,.007),power=.12,exp=0)}[BEAT]
# ---------- materials
def mat(n,col=(.5,.5,.5),rough=.7,metal=0,em=None,es=0,noise=None,bump=0,haze=True):
    m=bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; N=T.nodes; L=T.links; b=N['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=es
    if noise:
        g=N.new('ShaderNodeNewGeometry'); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=noise; t.inputs['Detail'].default_value=8
        r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=.55;r.inputs[4].default_value=1.35
        x=N.new('ShaderNodeVectorMath'); x.operation='SCALE'; x.inputs[0].default_value=col
        L.new(g.outputs['Position'],t.inputs['Vector']); L.new(t.outputs[0],r.inputs[0]); L.new(r.outputs[0],x.inputs['Scale']); L.new(x.outputs[0],b.inputs['Base Color'])
        if bump: q=N.new('ShaderNodeBump'); q.inputs['Strength'].default_value=bump; q.inputs['Distance'].default_value=.02; L.new(t.outputs[0],q.inputs['Height']); L.new(q.outputs[0],b.inputs['Normal'])
    if haze: # aerial haze by distance
        cd=N.new('ShaderNodeCameraData'); mr=N.new('ShaderNodeMath'); mr.operation='MULTIPLY'; mr.inputs[1].default_value=-1/520
        ex=N.new('ShaderNodeMath'); ex.operation='EXPONENT'; su=N.new('ShaderNodeMath'); su.operation='SUBTRACT'; su.inputs[0].default_value=1
        e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*CFG['haze'],1); mx=N.new('ShaderNodeMixShader')
        L.new(cd.outputs['View Distance'],mr.inputs[0]);L.new(mr.outputs[0],ex.inputs[0]);L.new(ex.outputs[0],su.inputs[1]);L.new(su.outputs[0],mx.inputs[0])
        L.new(b.outputs[0],mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['Material Output'].inputs['Surface'])
    return m
def brick(n,col):
    m=mat(n,col,.88,noise=1.2); T=m.node_tree;N=T.nodes;L=T.links;b=N['Principled BSDF']
    uv=N.new('ShaderNodeUVMap'); k=N.new('ShaderNodeTexBrick'); k.inputs['Scale'].default_value=1
    k.inputs['Brick Width'].default_value=.22;k.inputs['Row Height'].default_value=.075;k.inputs['Mortar Size'].default_value=.008
    k.inputs['Color1'].default_value=(*[c*1.15 for c in col],1);k.inputs['Color2'].default_value=(*[c*.6 for c in col],1);k.inputs['Mortar'].default_value=(.16,.15,.14,1)
    src=b.inputs['Base Color'].links[0].from_socket; mu=N.new('ShaderNodeVectorMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=(1.6,1.6,1.6); mu.inputs[2].default_value=(0,0,0)
    ad=N.new('ShaderNodeVectorMath');ad.operation='ADD';hf=N.new('ShaderNodeVectorMath');hf.operation='SCALE';hf.inputs['Scale'].default_value=.5
    L.new(uv.outputs[0],k.inputs['Vector']);L.new(src,ad.inputs[0]);L.new(k.outputs['Color'],ad.inputs[1]);L.new(ad.outputs[0],hf.inputs[0]);L.new(hf.outputs[0],b.inputs['Base Color'])
    u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=.5;u.inputs['Distance'].default_value=.012;u.invert=True;L.new(k.outputs['Fac'],u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal'])
    return m
P=CFG['power']
M=dict(red=brick('Brick red',(.20,.065,.042)),brown=brick('Brick brown',(.15,.085,.055)),tan=brick('Brick tan',(.30,.21,.14)),dark=brick('Brick soot',(.10,.06,.05)),
 stone=mat('Stone trim',(.30,.27,.23),.8,noise=3,bump=.3),iron=mat('Painted iron',(.012,.013,.014),.45,.6),frame=mat('Window frame',(.05,.05,.05),.5),
 glass=mat('Glass dark',(.012,.016,.02),.06),lit1=mat('Window warm',(.1,.07,.04),.3,em=(1,.56,.24),es=2.2*P),lit2=mat('Window dim',(.1,.06,.03),.3,em=(1,.42,.14),es=.8*P),lit3=mat('Window TV',(.03,.05,.08),.3,em=(.35,.6,1),es=1.2*P),
 road=mat('Asphalt',(.030,.031,.033),.34,noise=9,bump=.6),walk=mat('Sidewalk',(.17,.165,.155),.72,noise=5,bump=.3),paint=mat('Road paint',(.55,.54,.50),.6,noise=14),
 tower=mat('Tower skin',(.035,.04,.048),.6,.1),water=mat('River',(.004,.008,.011),.09,noise=None),shop=mat('Shop light',(.2,.15,.1),.4,em=(1,.72,.42),es=1.0*P),neon=mat('Neon',(.1,0,0),.4,em=(1,.09,.05),es=9*P),
 lamp=mat('Lamp head',(1,.8,.5),.3,em=(1,.66,.34),es=60*P),tail=mat('Tail light',(.2,0,0),.3,em=(1,.03,.015),es=14),head=mat('Head light',(1,1,1),.2,em=(1,.93,.8),es=26),
 rubber=mat('Tyre',(.012,.012,.012),.85),chrome=mat('Chrome',(.16,.16,.17),.35,1),wood=mat('Tank wood',(.12,.075,.045),.85,noise=4),red_l=mat('Beacon',(.2,0,0),.3,em=(1,.05,.03),es=12),
 refl=mat('Reflector',(.16,.008,.006),.25),stop=mat('Signal red',(.2,0,0),.3,em=(1,.05,.02),es=22*max(P,.5)),yel=mat('Signal case',(.35,.22,.02),.5),leaf=mat('Bag black',(.015,.015,.017),.35))
for n,c in(('cab',(.62,.33,.012)),('blk',(.012,.013,.016)),('sil',(.30,.31,.33)),('blu',(.02,.045,.11)),('wht',(.55,.55,.53))): 
    M['car_'+n]=mat('Car '+n,c,.22,.15); M['car_'+n].node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.8
for n,c in(('skin',(.35,.2,.14)),('coat1',(.035,.04,.055)),('coat2',(.13,.05,.035)),('coat3',(.16,.15,.13)),('jean',(.03,.045,.08)),('hair',(.02,.014,.01))): M[n]=mat('Civ '+n,c,.8)
# shop windows: shelves of goods behind glass instead of a blank light panel
T=M['shop'].node_tree;N=T.nodes;L=T.links;b=N['Principled BSDF'];uv=N.new('ShaderNodeUVMap');k=N.new('ShaderNodeTexBrick');k.inputs['Scale'].default_value=1
for a,v in(('Brick Width',.21),('Row Height',.46),('Mortar Size',.035),('Bias',-.1)): k.inputs[a].default_value=v
k.inputs['Color1'].default_value=(1,.62,.30,1);k.inputs['Color2'].default_value=(.16,.05,.03,1);k.inputs['Mortar'].default_value=(.10,.055,.03,1)
n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.9;mm=N.new('ShaderNodeMath');mm.operation='POWER';mm.inputs[1].default_value=2.2;mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=8*P
L.new(uv.outputs[0],k.inputs['Vector']);L.new(uv.outputs[0],n.inputs['Vector']);L.new(k.outputs['Color'],b.inputs['Emission Color']);L.new(n.outputs[0],mm.inputs[0]);L.new(mm.outputs[0],mu.inputs[0]);L.new(mu.outputs[0],b.inputs['Emission Strength'])
# ---------- mesh builder
class B:
    def __init__(s): s.v=[];s.f=[];s.m=[];s.uv=[];s.k=[]
    def q(s,p,m,uv=None):
        i=len(s.v); s.v+=[tuple(x) for x in p]; s.f.append(tuple(range(i,i+len(p))))
        if m not in s.k: s.k.append(m)
        s.m.append(s.k.index(m)); s.uv+=uv or [(0,0)]*len(p)
    def box(s,x0,y0,z0,x1,y1,z1,m):
        p=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        for a,b,c,d in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            f=[p[a],p[b],p[c],p[d]]; ax=[i for i in(0,1,2) if len({q[i] for q in f})>1]; s.q(f,m,[(q[ax[0]],q[ax[1]]) for q in f])
    def cyl(s,c,r,h,m,n=16,r2=None,ax=2):
        r2=r if r2 is None else r2; o=[(1,2,0),(2,0,1),(0,1,2)][ax]
        def pt(a,rr,t):
            l=[0,0,0]; l[o[0]]=rr*math.cos(a); l[o[1]]=rr*math.sin(a); l[ax]=t; return tuple(c[i]+l[i] for i in(0,1,2))
        an=[2*math.pi*i/n for i in range(n)]; lo=[pt(a,r,0) for a in an]; hi=[pt(a,r2,h) for a in an]
        for i in range(n): j=(i+1)%n; s.q([lo[i],lo[j],hi[j],hi[i]],m)
        s.q(lo[::-1],m); s.q(hi,m)
    def bar(s,a,b,r,m):
        a,b=Vector(a),Vector(b); d=(b-a).normalized(); u=d.orthogonal().normalized()*r; w=d.cross(u)
        c=[u+w,w-u,-u-w,u-w]
        for i in range(4): j=(i+1)%4; s.q([a+c[i],a+c[j],b+c[j],b+c[i]],m)
    def obj(s,n,bevel=0,smooth=False):
        me=bpy.data.meshes.new(n); me.from_pydata(s.v,[],s.f); me.materials.clear()
        for k in s.k: me.materials.append(M[k])
        me.polygons.foreach_set('material_index',s.m); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[c for p in s.uv for c in p]); me.update()
        o=bpy.data.objects.new(n,me); C.objects.link(o)
        if bevel or smooth:
            w=o.modifiers.new('weld','WELD'); w.merge_threshold=.001
            if bevel: b=o.modifiers.new('bev','BEVEL'); b.width=bevel; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=.5
            if smooth: me.polygons.foreach_set('use_smooth',[True]*len(s.f))
        return o
RX=6.0; WK=4.2 # half road, sidewalk width
def pick():
    r=R.random(); return 'glass' if r>.42 else('lit1' if r<.15 else 'lit2' if r<.35 else 'lit3')
def walkup(side,y0,w,fl,m,shop):
    """brick walk-up facing the street, recessed windows, cornice, fire escape, storefront"""
    b=B(); X=side*(RX+WK); d=14*side; fh=3.3; g=4.2; H=g+fl*fh+1.1
    P3=lambda u,z,e=0:(X+e*side,y0+u,z) # e>0 goes into the wall
    def wall(u0,z0,u1,z1,mm=m,e=0):
        p=[P3(u0,z0,e),P3(u1,z0,e),P3(u1,z1,e),P3(u0,z1,e)]; b.q(p if side<0 else p[::-1],mm,[(u0,z0),(u1,z0),(u1,z1),(u0,z1)] if side<0 else [(u0,z1),(u1,z1),(u1,z0),(u0,z0)])
    b.box(min(X+.6*side,X+d),y0,0,max(X+.6*side,X+d),y0+w,H-.05,m) 
    n=max(2,int(w//2.3)); cw=w/n; ww=1.05; wh=1.85
    wall(0,g,w,g+.55)
    for f in range(fl):
        z=g+f*fh+.55; top=g+(f+1)*fh+.55
        for i in range(n):
            u=i*cw; a=u+(cw-ww)/2; c=a+ww
            wall(u,z,a,z+wh); wall(c,z,u+cw,z+wh); k=pick(); e=.18
            for s0,s1 in(((a,z),(a,z+wh)),((c,z+wh),(c,z)),((a,z+wh),(c,z+wh)),((c,z),(a,z))): b.q([P3(*s0),P3(*s1),P3(*s1,e),P3(*s0,e)],'stone')
            wall(a,z,c,z+wh,k,e)
            for ra in((a,z,a+.06,z+wh),(c-.06,z,c,z+wh),(a,z+wh/2-.04,c,z+wh/2+.04),(a,z+wh-.06,c,z+wh),(a,z,c,z+.06)): wall(*ra,'frame',e-.04)
            xs=sorted((X-.10*side,X+.02*side)); b.box(xs[0],y0+a-.12,z-.14,xs[1],y0+c+.12,z,'stone'); b.box(xs[0],y0+a-.12,z+wh,xs[1],y0+c+.12,z+wh+.24,'stone')
            if R.random()<.13: b.box(*sorted((X-.42*side,X+.1*side))[:1],y0+a+.2,z+.05,sorted((X-.42*side,X+.1*side))[1],y0+c-.2,z+.5,'sil' if 0 else 'stone')
        wall(0,z+wh,w,top if f<fl-1 else H)
    for e,z0,z1 in((.55,H-.35,H),(.38,H-.65,H-.35),(.16,H-1.0,H-.65)): xs=sorted((X-e*side,X+.2*side)); b.box(xs[0],y0-.02,z0,xs[1],y0+w+.02,z1,'stone')
    # storefront
    wall(0,0,w,.5,'stone'); wall(0,3.4,w,g,'iron'); wall(0,.5,w,3.4,'shop' if shop==1 else 'glass',.35)
    k=int(w//2)
    for i in range(k+1): u=w*i/k; xs=sorted((X-.05*side,X+.4*side)); b.box(xs[0],y0+min(u,w-.18),0,xs[1],y0+min(u,w-.18)+.18,3.5,'iron')
    if shop:
        o,i2=X-1.3*side,X; c=R.choice(['car_blu','coat2','iron'])
        b.q([(o,y0+.3,2.75),(o,y0+w-.3,2.75),(i2,y0+w-.3,3.5),(i2,y0+.3,3.5)],c); b.q([(o,y0+.3,2.5),(o,y0+w-.3,2.5),(o,y0+w-.3,2.75),(o,y0+.3,2.75)],c)
    if fl>=3: # fire escape
        a=w*.22; c=min(a+4.4,w-.4); D=1.05
        for f in range(1,fl):
            z=g+f*fh+.35; o=X-D*side
            for t in np.linspace(0,D,7): b.bar((X-t*side,y0+a,z),(X-t*side,y0+c,z),.018,'iron')
            for h in(.05,.5,.95):
                b.bar((o,y0+a,z+h),(o,y0+c,z+h),.02,'iron'); b.bar((o,y0+a,z+h),(X,y0+a,z+h),.02,'iron'); b.bar((o,y0+c,z+h),(X,y0+c,z+h),.02,'iron')
            for u in np.arange(a,c+.01,.28): b.bar((o,y0+u,z),(o,y0+u,z+.95),.011,'iron')
            if f>1:
                s0,s1=(a+.6,c-.7) if f%2 else (c-.7,a+.6)
                for t in(.25,.75): b.bar((X-t*side,y0+s0,z-fh),(X-t*side,y0+s1,z),.025,'iron')
                for q in np.linspace(.05,.95,11): yy=y0+s0+(s1-s0)*q; b.bar((X-.25*side,yy,z-fh+fh*q),(X-.75*side,yy,z-fh+fh*q),.022,'iron')
    if R.random()<.55: # water tank
        cx,cy=X+6*side,y0+w/2
        for dx in(-1,1):
            for dy in(-1,1): b.bar((cx+dx,cy+dy,H-.2),(cx+dx,cy+dy,H+3),.09,'iron')
        b.cyl((cx,cy,H+3),1.7,3.4,'wood',20); b.cyl((cx,cy,H+6.4),1.85,1.3,'wood',20,.05)
    return b.obj(f'Walkup_{side}_{int(y0)}')
def tower(x,y,wx,wy,h,setb=0,dens=.4,beacon=False):
    b=B(); b.box(x-wx/2,y-wy/2,0,x+wx/2,y+wy/2,h,'tower'); fw,fh=3.2,3.9
    def face(o,du,n):
        for i in range(int(n//fw)):
            col=R.random()
            for j in range(2,int(h//fh)):
                if R.random()<dens*(.4+col): 
                    u=(i+.18)*fw; p=[(o[0]+du[0]*t,o[1]+du[1]*t,z) for t,z in((u,j*fh),(u+fw*.64,j*fh),(u+fw*.64,j*fh+2.1),(u,j*fh+2.1))]; b.q(p,R.choice(['lit1','lit2','lit2','lit2','lit3']))
    face((x-wx/2,y-wy/2-.1),(1,0),wx); face((x-wx/2-.1,y-wy/2),(0,1),wy); face((x+wx/2+.1,y-wy/2),(0,1),wy)
    if setb: b.box(x-wx*.3,y-wy*.3,h,x+wx*.3,y+wy*.3,h+setb,'tower')
    if beacon: b.cyl((x,y,h+setb),1.6,h*.24,'iron',8,.3); b.cyl((x,y,h+setb+h*.24),2.2,3,'red_l',8)
    return b.obj(f'Tower_{int(x)}_{int(y)}')
def car(x,y,rot,col,lights=True):
    prof=[(-2.35,.42),(-2.38,.80),(-2.2,.98),(-1.45,1.02),(-.95,1.44),(.35,1.46),(1.05,1.03),(2.05,.90),(2.33,.72),(2.36,.42)]
    b=B(); W2=lambda z:.90 if z<1.03 else .90-(z-1.03)*.55
    L=[(W2(z)*-1,u,z) for u,z in prof]; Q=[(W2(z),u,z) for u,z in prof]
    b.q(L,col); b.q(Q[::-1],col)
    for i in range(len(prof)): j=(i+1)%len(prof); b.q([L[j],L[i],Q[i],Q[j]],'glass' if i in(3,5) else col)
    o=b.obj('Car',.05,True); d=B()
    for s in(-1,1): # side glass, wheels, lamps, mirrors
        gl=[(-1.28,1.07),(-.88,1.38),(-.32,1.40),(-.32,1.07)],[(-.24,1.07),(-.24,1.40),(.30,1.40),(.86,1.07)]
        for g in gl: p=[(s*(W2(z)+.012),u,z) for u,z in g]; d.q(p,'glass')
        for u in(-1.45,1.42): d.cyl((s*.93-(.2 if s>0 else 0),u,.34),.34,.2,'rubber',24,ax=0); d.cyl((s*.93-(0 if s>0 else .02),u,.34),.2,.02,'chrome',16,ax=0)
        d.box(*( (-.84,-2.42,.72,-.46,-2.30,.88) if s<0 else (.46,-2.42,.72,.84,-2.30,.88)),'tail' if lights else 'refl')
        d.box(*( (-.82,2.24,.66,-.46,2.38,.80) if s<0 else (.46,2.24,.66,.82,2.38,.80)),'head' if lights else 'chrome')
        d.box(min(s*.92,s*1.08),.62,1.0,max(s*.92,s*1.08),.78,1.13,col)
    d.box(-.3,-2.43,.55,.3,-2.36,.68,'car_wht'); d.box(-.92,-2.44,.40,.92,-2.28,.52,'blk' if 0 else 'rubber'); d.box(-.92,2.28,.38,.92,2.42,.50,'rubber')
    if col=='car_cab': d.box(-.28,-.35,1.47,.28,-.18,1.62,'lit1')
    p=d.obj('CarParts',.008); 
    for q in(o,p): q.location=(x,y,0); q.rotation_euler[2]=rot
def person(x,y,h,rot,coat,arm=0):
    """simple standing civilian looking up; skin modifier over a posed skeleton"""
    k=h/1.75; V=[(0,0,.95),(0,.0,1.22),(0,.01,1.44),(0,.03,1.53),(.11,0,.90),(.13,.01,.50),(.14,-.02,.08),(.15,.13,.04),(-.11,0,.90),(-.15,.05,.50),(-.17,.0,.08),(-.18,.15,.04),
      (.20,0,1.41),(.27,-.02,1.14),(.25,.06,.88),(-.20,0,1.41),(-.27,.0,1.14),(-.25,.07,.88)]
    if arm: V[13]=(.30,.16,1.24);V[14]=(.17,.33,1.50)
    r=[(.16,.12),(.16,.12),(.16,.10),(.06,.06),(.095,.10),(.065,.07),(.045,.05),(.04,.035),(.095,.10),(.065,.07),(.045,.05),(.04,.035),(.075,.075),(.058,.058),(.036,.036),(.075,.075),(.058,.058),(.036,.036)]
    E=[(0,1),(1,2),(2,3),(0,4),(4,5),(5,6),(6,7),(0,8),(8,9),(9,10),(10,11),(2,12),(12,13),(13,14),(2,15),(15,16),(16,17)]
    me=bpy.data.meshes.new('Civ'); me.from_pydata([(a*k,b*k,c*k) for a,b,c in V],E,[]); o=bpy.data.objects.new('Civilian',me); C.objects.link(o)
    bpy.context.view_layer.objects.active=o; o.modifiers.new('s','SKIN')
    for d,rr in zip(me.skin_vertices[0].data,r): d.radius=(rr[0]*k,rr[1]*k)
    u=o.modifiers.new('ss','SUBSURF'); u.levels=u.render_levels=2; me.materials.append(M[coat])
    dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=m2; m2.materials.clear()
    for q in(coat,'jean','skin'): m2.materials.append(M[q])
    for p in m2.polygons: p.use_smooth=True; z=p.center.z/k; p.material_index=1 if z<.86 and abs(p.center.x)<.225*k else(2 if z>1.5 or (z<.92 and not arm) else 0)
    parts=[o]
    for n,loc,sc,mm in(('Head',(0,.03,1.65),(.082,.10,.122),'skin'),('Hair',(0,-.02,1.685),(.092,.10,.112),'hair')):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12); h2=bpy.context.object; h2.name=n; h2.scale=[s*k for s in sc]; h2.location=[l*k for l in loc]; h2.rotation_euler[0]=.45; h2.data.materials.append(M[mm]); bpy.ops.object.shade_smooth(); parts.append(h2)
    e=bpy.data.objects.new('CivRoot',None); C.objects.link(e)
    for q in parts: q.parent=e
    e.location=(x,y,.15 if abs(x)>RX else 0); e.rotation_euler[2]=rot
# ---------- street
g=B(); g.q([(-RX,-20,0),(RX,-20,0),(RX,900,0),(-RX,900,0)],'road')
XS=(58,72) # cross street
for s in(-1,1):
    for y0,y1 in((-20,XS[0]),(XS[1],900)):
        a,b=sorted((s*RX,s*(RX+WK+.4))); g.box(a,y0,-.2,b,y1,.15,'walk')
        a,b=sorted((s*(RX-.18),s*RX)); g.box(a,y0,-.2,b,y1,.16,'stone')
    g.q([(s*RX,XS[0],.0),(s*200,XS[0],.0),(s*200,XS[1],.0),(s*RX,XS[1],.0)][::s],'road')
for y in np.arange(-6,300,9):
    if not XS[0]-4<y<XS[1]+2:
        for x in(-2.0,2.0): g.q([(x-.06,y,.004),(x+.06,y,.004),(x+.06,y+3,.004),(x-.06,y+3,.004)],'paint')
for x in np.arange(-5.4,5.6,1.15): g.q([(x,XS[0]-4,.004),(x+.55,XS[0]-4,.004),(x+.55,XS[0]-1,.004),(x,XS[0]-1,.004)],'paint')
for y in np.arange(-18,56,1.5):
    for s in(-1,1): a,b=sorted((s*RX,s*(RX+WK))); g.box(a,y,.149,b,y+.015,.1515,'iron')
g.obj('Street')
END={-1:XS[0],1:31}
for s in(-1,1):
    y=-14; i=0
    while y<END[s]-7:
        w=min(R.choice([7.2,7.8,8.4]),END[s]-y)
        if END[s]-y-w<4: w=END[s]-y
        walkup(s,y,w,R.choice([4,4,5,5]),R.choice(['red','brown','tan','dark']),(i+(s>0))%2); y+=w; i+=1
g=B(); g.box(RX,31,-.2,140,XS[0],.15,'walk'); g.box(-140,XS[1],-1.5,140,XS[1]+7,.15,'walk'); g.box(-140,XS[1]+6.6,-1.5,140,XS[1]+7.1,.32,'stone')
for x in np.arange(-60,90,1.8): g.bar((x,XS[1]+6.8,.3),(x,XS[1]+6.8,1.25),.03,'iron')
for h in(.55,.9,1.25): g.bar((-60,XS[1]+6.8,h),(90,XS[1]+6.8,h),.028,'iron')
g.obj('Promenade')
w=B(); w.q([(-3000,XS[1]+7,-1.4),(3000,XS[1]+7,-1.4),(3000,2600,-1.4),(-3000,2600,-1.4)],'water'); w=w.obj('River')
T=M['water'].node_tree; n=T.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=5; q=T.nodes.new('ShaderNodeMapping'); q.inputs['Scale'].default_value=(.10,.45,1); gg=T.nodes.new('ShaderNodeNewGeometry'); u=T.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.35; u.inputs['Distance'].default_value=1
T.links.new(gg.outputs['Position'],q.inputs[0]);T.links.new(q.outputs[0],n.inputs['Vector']);T.links.new(n.outputs[0],u.inputs['Height']);T.links.new(u.outputs[0],T.nodes['Principled BSDF'].inputs['Normal'])
x=-900
while x<1100: # skyline on the far bank, low in the middle so the contact edge stays visible
    w=R.uniform(20,40); mid=min(1,abs(x-40)/330); tower(x+w/2,R.uniform(720,860),w,w,R.uniform(26,58)+mid*R.uniform(25,125),R.choice([0,0,9,14]),.42); x+=w*R.uniform(.75,1.5)
tower(235,800,46,46,205,20,.5,True)
def tree(x,y):
    b=B()
    def br(p,d,l,r,k):
        e=p+d*l; b.bar(p,e,r,'wood')
        if k: 
            for _ in range(3 if k>2 else 2): br(e,(d+Vector((R.uniform(-.8,.8),R.uniform(-.8,.8),R.uniform(-.1,.5)))).normalized(),l*R.uniform(.62,.82),r*.58,k-1)
    br(Vector((x,y,.1)),Vector((R.uniform(-.05,.05),0,1)),2.4,.13,5); b.obj('Tree')
for x,y in((13,36),(21,41),(30,36),(17,50),(27,53),(39,45),(-12,76.5),(14,76.5)): tree(x,y)
# lamps, signals, cars, people
for s in(-1,1):
    for y in((14,36,55) if s<0 else(9,27,47)):
        y+=6*(s>0); b=B(); x=s*(RX+.55); b.cyl((x,y,.15),.13,.9,'iron',10,.09); b.cyl((x,y,1),.075,6.6,'iron',10,.05)
        b.bar((x,y,7.5),(x-s*1.9,y,7.9),.04,'iron'); b.box(min(x-s*1.8,x-s*2.5),y-.16,7.82,max(x-s*1.8,x-s*2.5),y+.16,7.98,'iron'); b.box(min(x-s*1.85,x-s*2.45),y-.12,7.79,max(x-s*1.85,x-s*2.45),y+.12,7.82,'lamp'); b.obj('Lamp')
        if P>.3 and y<110:
            l=bpy.data.lights.new('L','SPOT'); l.energy=1500*P; l.color=(1,.68,.38); l.spot_size=2.5; l.spot_blend=.8; l.shadow_soft_size=.25; o=bpy.data.objects.new('L',l); o.location=(x-s*2.15,y,7.7); C.objects.link(o)
b=B(); b.cyl((RX+.5,XS[0]-.6,.15),.11,6.4,'iron',10); b.bar((RX+.5,XS[0]-.6,6.3),(1.2,XS[0]-.6,6.7),.06,'iron')
for x in(1.4,3.6): b.box(x-.17,XS[0]-.8,5.4,x+.17,XS[0]-.5,6.5,'yel'); b.cyl((x,XS[0]-.84,6.2),.12,.05,'stop',14,ax=1)
b.obj('Signal')
for x,y,r,c,l in((2.9,21,.03,'car_cab',1),(-.6,28,-.10,'car_blk',1),(2.8,33,-.05,'car_sil',1),(-.4,41,.22,'car_cab',1),(3.1,45,.0,'car_wht',1),(4,63,1.4,'car_blu',1),(-14,66,1.6,'car_cab',1),(18,64,-1.55,'car_sil',1),
  (-4.9,14.5,0,'car_blu',0),(-4.9,21,0,'car_sil',0),(-4.9,33,0,'car_blk',0),(-4.9,45,0,'car_wht',0)): car(x,y,r,c,l)
for a in((-1.7,27.5,1.70,.1,'coat1',1),(.9,30,1.80,-.1,'coat3',0),(5.3,26.5,1.66,.2,'coat2',1),(8.2,29.5,1.72,.15,'coat1',0),(8.9,30.1,1.60,.3,'coat2',0),(-7.6,30,1.76,-.3,'coat3',1),(1.2,38,1.8,0,'coat1',0),(-2.4,38,1.7,0,'coat2',0),(11,39,1.75,-.2,'coat1',0),(12,39.6,1.7,.1,'coat3',1),(15,45,1.75,0,'coat1',1),
 (2,76.5,1.75,0,'coat1',0),(3.1,76.6,1.62,0,'coat2',0),(6.5,76.4,1.8,0,'coat1',1),(9.6,76.5,1.7,0,'coat3',0),(16,76.5,1.76,0,'coat1',0),(20,76.5,1.7,0,'coat2',1),(21,76.4,1.3,0,'coat3',0)): person(*a)
b=B()
for i in range(9): x=-RX-.9-R.random()*.7; y=9.8+i*.37; b.cyl((x,y,.15),.30,.45,'leaf',9,.09)
b.obj('Bags',.09,True)
# ---------- the other Earth (emission shader: its own sun, city lights, clouds, plates, molten seams)
D=5200.; el,az,ra=(math.radians(CFG[k]) for k in('el','az','rad')); cen=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))*D+Vector((0,0,1.7)); RAD=D*math.sin(ra)
bpy.ops.mesh.primitive_uv_sphere_add(segments=256,ring_count=128,radius=RAD,location=cen); E=bpy.context.object; E.name='OtherEarth'; bpy.ops.object.shade_smooth()
E.rotation_euler={1:(.3,.35,math.radians(-35)),2:(.5,.3,math.radians(-55)),3:(1.0,.25,math.radians(-80))}[BEAT]
m=bpy.data.materials.new('Other Earth'); m.use_nodes=True; T=m.node_tree;N=T.nodes;K=T.links;N.clear()
def nd(t,**k):
    n=N.new('ShaderNode'+t)
    for a,v in k.items(): setattr(n,a,v)
    return n
def mt(op,a,b=None,c=None,cl=False):
    n=nd('Math',operation=op,use_clamp=cl)
    for i,x in enumerate((a,b,c)):
        if x is None: continue
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: K.new(x,n.inputs[i])
    return n.outputs[0]
def vm(op,a,b=None,s=None):
    n=nd('VectorMath',operation=op)
    for i,x in enumerate((a,b)):
        if x is None: continue
        if isinstance(x,(tuple,Vector)): n.inputs[i].default_value=x
        else: K.new(x,n.inputs[i])
    if s is not None:
        if isinstance(s,(int,float)): n.inputs['Scale'].default_value=s
        else: K.new(s,n.inputs['Scale'])
    return n.outputs['Value' if op in('DOT_PRODUCT','DISTANCE','LENGTH') else 'Vector']
def img(n,cs='sRGB'):
    i=nd('TexImage'); i.image=bpy.data.images.load(f'{ROOT}/textures/{n}.png'); i.image.colorspace_settings.name=cs; i.extension='REPEAT'; K.new(uvo,i.inputs[0]); return i.outputs[0]
uvo=nd('UVMap').outputs[0]; geo=nd('NewGeometry'); nor=geo.outputs['Normal']; tc=nd('TexCoord').outputs['Object']; obj=vm('SCALE',tc,s=1/RAD)
view=-cen.normalized(); right=Vector((1,0,0)); up=view.cross(right).normalized(); up=up if up.z>0 else -up
sun=(right*{1:-.95,2:-.80,3:-.25}[BEAT]+up*{1:.30,2:.60,3:.95}[BEAT]-view*{1:.62,2:.62,3:.85}[BEAT]).normalized() # mostly behind it: thin lit crescent
ndl=vm('DOT_PRODUCT',nor,sun); dayf=mt('MULTIPLY_ADD',ndl,2.0,.06,True); face=mt('ABSOLUTE',vm('DOT_PRODUCT',nor,geo.outputs['Incoming']))
cl=nd('SeparateColor'); K.new(img('earth_cloud'),cl.inputs[0]); cl=cl.outputs[0]
mx=nd('Mix',data_type='VECTOR'); K.new(cl,mx.inputs[0]); K.new(img('earth_day'),mx.inputs[4]); mx.inputs[5].default_value=(.55,.60,.66)
amb={1:.030,2:.06,3:.34}[BEAT]; dl=vm('SCALE',mx.outputs[1],s=mt('MULTIPLY_ADD',dayf,1.5,amb))
nl=vm('SCALE',vm('MULTIPLY',img('earth_night'),img('earth_night')),s=mt('MULTIPLY',mt('SUBTRACT',1,dayf,cl=True),mt('MULTIPLY',mt('SUBTRACT',1.0,mt('MULTIPLY',cl,.85)),{1:5,2:5,3:2.2}[BEAT])))
rim=mt('POWER',mt('SUBTRACT',1,face),3.4); at=vm('SCALE',(.16,.42,1.0),s=mt('MULTIPLY',rim,mt('MULTIPLY_ADD',dayf,2.2,.16)))
# damage spreads from the contact point (lowest point facing us)
cp=(E.rotation_euler.to_matrix().inverted()@( -up*{1:.45,2:.80,3:.80}[BEAT]+view*{1:.60,2:.55,3:.62}[BEAT]+right*{1:.62,2:.22,3:.05}[BEAT]).normalized())
dist=vm('DISTANCE',obj,tuple(cp)); ns=nd('TexNoise'); ns.inputs['Scale'].default_value=5; ns.inputs['Detail'].default_value=9; K.new(obj,ns.inputs['Vector'])
n2=nd('TexNoise'); n2.inputs['Scale'].default_value=16; n2.inputs['Detail'].default_value=10; n2.inputs['Roughness'].default_value=.65; K.new(obj,n2.inputs['Vector']); wob=vm('ADD',obj,vm('ADD',vm('SCALE',ns.outputs[1],s=.17),vm('SCALE',n2.outputs[1],s=.075))); reach={1:.20,2:.62,3:1.15}[BEAT]
dm=mt('MULTIPLY',mt('SUBTRACT',1,mt('DIVIDE',mt('ADD',dist,mt('MULTIPLY',mt('SUBTRACT',ns.outputs[0],.5),.55)),reach),cl=True),1)
def seams(sc,wd):
    v=nd('TexVoronoi',feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value=sc; K.new(wob,v.inputs['Vector']); return mt('SUBTRACT',1,mt('DIVIDE',v.outputs[0],mt('MULTIPLY_ADD',dm,wd,.0001)),cl=True)
s1=seams(5.5,.085); s2=seams(14,.13); s3=seams(5.5,.34); sm=mt('MAXIMUM',mt('POWER',s1,1.6),mt('MULTIPLY',mt('POWER',s2,2),.75))
brk=mt('MULTIPLY_ADD',n2.outputs[0],3.2,-1.0,True); hot=mt('ADD',mt('MULTIPLY',mt('MULTIPLY',sm,brk),mt('POWER',dm,.6)),mt('MULTIPLY',mt('POWER',s3,2.5),mt('MULTIPLY',dm,.30)),cl=True); core=mt('POWER',mt('MULTIPLY',dm,1.25,cl=True),{1:1.5,2:3,3:3.4}[BEAT]); lava=mt('MULTIPLY',core,mt('MULTIPLY_ADD',ns.outputs[0],2.4,-.65,True))
heat=mt('ADD',hot,lava,cl=True); rp=nd('ValToRGB'); e=rp.color_ramp.elements; e[0].position=.02;e[0].color=(0,0,0,1);e[1].position=1;e[1].color=(1,.78,.46,1)
for p,c in((.25,(.20,.030,.002,1)),(.55,(1,.24,.012,1)),(.8,(1,.50,.10,1))): q=e.new(p);q.color=c
K.new(heat,rp.inputs[0]); fire=vm('SCALE',rp.outputs[0],s=mt('MULTIPLY',mt('MULTIPLY_ADD',mt('POWER',heat,2.5),9,.6),CFG['burn']*{1:2.2,2:1.5,3:1.5}[BEAT]))
char=mt('SUBTRACT',1,mt('MULTIPLY',dm,.75)); tot=vm('ADD',vm('ADD',vm('SCALE',vm('ADD',dl,nl),s=char),at),fire)
em=nd('Emission'); K.new(tot,em.inputs[0]); K.new(em.outputs[0],nd('OutputMaterial').inputs[0]); E.data.materials.append(m)
bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=RAD*1.035,location=cen); Hh=bpy.context.object; Hh.name='Atmosphere'; bpy.ops.object.shade_smooth()
m=bpy.data.materials.new('Atmosphere'); m.use_nodes=True; T=m.node_tree;N=T.nodes;K=T.links;N.clear(); geo=nd('NewGeometry')
f=mt('ABSOLUTE',vm('DOT_PRODUCT',geo.outputs['Normal'],geo.outputs['Incoming'])); f=mt('POWER',mt('MULTIPLY',f,3.1,cl=True),2.6); dd=mt('MULTIPLY_ADD',vm('DOT_PRODUCT',geo.outputs['Normal'],sun),1.7,.25,True)
em=nd('Emission'); em.inputs[0].default_value=(.13,.40,1,1); K.new(mt('MULTIPLY',mt('MULTIPLY',f,mt('MULTIPLY_ADD',dd,.75,.03)),mt('SUBTRACT',1,geo.outputs['Backfacing'])),em.inputs[1])
ad=nd('AddShader'); K.new(em.outputs[0],ad.inputs[0]); K.new(nd('BsdfTransparent').outputs[0],ad.inputs[1]); K.new(ad.outputs[0],nd('OutputMaterial').inputs[0]); Hh.data.materials.append(m)
for o in(E,Hh): o.visible_diffuse=False; o.visible_shadow=False
# ---------- fire wall and debris at the contact edge
def firemat():
    global N,K
    m=bpy.data.materials.new('Fire'); m.use_nodes=True; T=m.node_tree;N=T.nodes;K=T.links;N.clear(); g=nd('NewGeometry')
    p=vm('SCALE',g.outputs['Position'],s=1/420); n1=nd('TexNoise'); n1.inputs['Scale'].default_value=2.3;n1.inputs['Detail'].default_value=10;n1.inputs['Roughness'].default_value=.62; K.new(p,n1.inputs['Vector'])
    f=mt('ABSOLUTE',vm('DOT_PRODUCT',g.outputs['Normal'],g.outputs['Incoming'])); h=mt('ADD',mt('MULTIPLY_ADD',n1.outputs[0],3.0,-1.42),mt('MULTIPLY',f,.42),cl=True)
    r=nd('ValToRGB'); e=r.color_ramp.elements; e[0].position=.12;e[0].color=(.006,.003,.002,1);e[1].position=1;e[1].color=(1,.75,.38,1)
    for q,c in((.36,(.16,.018,.003,1)),(.6,(.95,.17,.018,1)),(.82,(1,.42,.09,1))): x=e.new(q);x.color=c
    K.new(h,r.inputs[0]); em=nd('Emission'); K.new(r.outputs[0],em.inputs[0]); K.new(mt('MULTIPLY_ADD',mt('POWER',h,3),{2:2.6,3:2.2}[BEAT],.45),em.inputs[1])
    a=mt('MULTIPLY',mt('SUBTRACT',mt('MULTIPLY',f,3.2),mt('MULTIPLY',mt('SUBTRACT',1,h),.9)),1,cl=True); mix=nd('MixShader'); K.new(a,mix.inputs[0]); K.new(nd('BsdfTransparent').outputs[0],mix.inputs[1]); K.new(em.outputs[0],mix.inputs[2]); K.new(mix.outputs[0],nd('OutputMaterial').inputs[0]); return m
if BEAT>=2:
    M['fire']=firemat(); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1,location=(0,0,-9999)); src=bpy.context.object; src.name='FirePuff'; base=np.empty(len(src.data.vertices)*3); src.data.vertices.foreach_get('co',base); base=base.reshape(-1,3)
    from mathutils import noise as mn
    pf=[]
    for k in range(5):
        me=src.data.copy(); o=Vector((k*9.1,k*3.3,0)); c=np.array([v*(1+.55*mn.fractal(Vector(v)*1.4+o,.9,2.1,6)) for v in base]); me.vertices.foreach_set('co',c.ravel()); me.materials.append(M['fire']); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); pf.append(me)
    bpy.data.objects.remove(src); low=el-ra
    def surf(v): q=v.dot(cen); k=q*q-(cen.length_squared-RAD*RAD); return (q-math.sqrt(k)) if k>0 else D*math.cos(ra)
    # direction of the planet's lowest edge
    n=230 if BEAT==3 else 60
    for i in range(n):
        if BEAT==3: # a wall climbing the contact edge, thickest in the middle
            a=az+R.gauss(0,.40); hump=math.exp(-((a-az)/.42)**2); t=R.random()**1.5; edge=low+max(0,(1-math.cos((a-az)*1.0)))*1.1; e2=edge-.05+t*(.07+.27*hump)*R.uniform(.6,1.2); r=R.uniform(110,300)*(1-.4*t)*(.55+.6*hump)
        else: a=az+R.gauss(.03,.075); e2=low+.012+abs(R.gauss(0,.035)); r=R.uniform(35,105)
        v=Vector((math.sin(a)*math.cos(e2),math.cos(a)*math.cos(e2),math.sin(e2))); dd=surf(v)-r*.5; r*=dd/3600
        o=bpy.data.objects.new('Fire',R.choice(pf)); C.objects.link(o); o.location=v*dd; o.scale=(r,r,r*R.uniform(.8,1.25)); o.rotation_euler=[R.random()*6 for _ in range(3)]; o.visible_diffuse=False; o.visible_shadow=False
    # falling debris: rock with a burning trail
    b=B(); rk=[]
    for i in range(46 if BEAT==3 else 14):
        a=R.uniform(-.62,.62); e2=R.uniform(.12,.95); dd=R.uniform(700,2600); p=Vector((math.sin(a)*math.cos(e2),math.cos(a)*math.cos(e2),math.sin(e2)))*dd; d=Vector((R.uniform(-.35,.35)+a*.8,-.3,-1)).normalized(); s=dd*R.uniform(.0012,.0034); ln=s*R.uniform(16,42)
        u=d.cross(Vector((0,1,0))).normalized()*s*.55; b.q([p-u,p+u,p-d*ln],'trail'); rk.append((p,s))
    M['trail']=mat('Trail',(0,0,0),1,em=(1,.30,.06),es=3.2,haze=False); M['rock']=mat('Rock',(.05,.03,.02),1,em=(1,.22,.03),es=1.6,haze=False,noise=.05); o=b.obj('Trails'); o.visible_diffuse=False
    for p,s in rk: q=bpy.data.objects.new('Rock',pf[0].copy()); q.data.materials.clear(); q.data.materials.append(M['rock']); q.location=p; q.scale=(s,s*1.2,s*.8); C.objects.link(q)
# ---------- sky, light, camera
W=bpy.data.worlds.new('Sky'); S.world=W; W.use_nodes=True; T=W.node_tree;N=T.nodes;K=T.links;N.clear(); tc=nd('TexCoord').outputs['Generated']; sp=nd('SeparateXYZ'); K.new(tc,sp.inputs[0])
z=mt('MULTIPLY',mt('ABSOLUTE',sp.outputs[2]),1,cl=True); gl=mt('POWER',mt('SUBTRACT',1,z),7); st=nd('TexVoronoi'); st.inputs['Scale'].default_value=170; K.new(tc,st.inputs['Vector']); ss=mt('POWER',mt('SUBTRACT',1,mt('MULTIPLY',st.outputs[0],6.5),cl=True),3)
top={1:(.0016,.0040,.0062),2:(.006,.007,.010),3:(.035,.012,.007)}[BEAT]; c=vm('ADD',vm('SCALE',CFG['haze'],s=gl),top); c=vm('ADD',c,vm('SCALE',(.8,.9,1),s=mt('MULTIPLY',ss,{1:.32,2:.12,3:0}[BEAT])))
bg=nd('Background'); K.new(c,bg.inputs[0]); K.new(bg.outputs[0],nd('OutputWorld').inputs[0])
def area(loc,to,en,col,sz):
    l=bpy.data.lights.new('A','SUN'); l.energy=en; l.color=col; l.angle=sz; o=bpy.data.objects.new('A',l); o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.objects.link(o)
if BEAT==1: area(cen,(0,0,0),.22,(.45,.68,1),.3)
area((-600,-300,700),(0,0,0),{1:.10,2:.12,3:.10}[BEAT],(.45,.62,.9),1.5)
if BEAT==2: area(cen,(0,0,0),.12,(.62,.72,1),.8); area(cen-up*RAD*.8,(0,0,0),.45,(1,.38,.12),.35)
if BEAT==3: area(cen,(0,0,0),.8,(1,.50,.26),1.3); area((250,900,300),(0,0,0),1.7,(1,.33,.085),.45)
cm=bpy.data.cameras.new('Eye'); cm.lens={1:21,2:19,3:17}[BEAT]; cm.clip_end=30000; co=bpy.data.objects.new('Eye',cm); C.objects.link(co); S.camera=co
co.location=(-1.5,13,1.70); tilt={1:13,2:16,3:18}[BEAT]; co.rotation_euler=(math.radians(90+tilt),math.radians({1:0,2:-1,3:2.5}[BEAT]),math.radians({1:-9,2:-9,3:-8}[BEAT]))
# ---------- render, then our own bloom, then the film view
S.render.engine='BLENDER_EEVEE' # real-time renderer: no 5+ minute Cycles kernel compile, and close to an engine's look
S.eevee.taa_render_samples=SPP; S.eevee.use_raytracing=True; S.eevee.use_shadows=True; S.eevee.shadow_pool_size='1024'
for n in('Atmosphere','Fire'):
    if n in bpy.data.materials: bpy.data.materials[n].surface_render_method='BLENDED' if n=='Atmosphere' else 'DITHERED'
S.render.resolution_x=WID; S.render.resolution_y=WID*9//16; S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_depth='16'
exr=f'{ROOT}/renders/beat{BEAT}.exr'; S.render.filepath=exr; bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(exr); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4); rgb=a[...,:3]; br=np.minimum(np.maximum(rgb-.9,0),12); gsum=0
fy=np.fft.fftfreq(h)[:,None];fx=np.fft.rfftfreq(w)[None]
for s,k in((w/320,.10),(w/90,.055),(w/26,.03)): G=np.exp(-2*(np.pi*s)**2*(fx*fx+fy*fy))[...,None]; gsum=gsum+k*np.fft.irfft2(np.fft.rfft2(br,axes=(0,1))*G,s=(h,w),axes=(0,1))
a[...,:3]=rgb+np.maximum(gsum,0); out=bpy.data.images.new('out',w,h,float_buffer=True); out.pixels.foreach_set(a.ravel().astype(np.float32))
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=CFG['exp']; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_depth='8'; out.save_render(f'{ROOT}/renders/beat{BEAT}.png',scene=S)
print('RENDER OK',BEAT,len(bpy.data.objects))
if len(A)>3: bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/blender/second_earth_beat{BEAT}.blend')
