"""The sixteen shop interiors, built as real shelves and goods and rendered to pictures that the window shader puts in depth.
Each shop has a back wall (7.3 x 2.9 m) and a front layer with a see-through background (counter, displays, stools; 7.3 x 1.9 m).
Run: Blender -b --factory-startup --python blender/shops.py -- <out folder> [shop numbers]   then: python3 tools/pack_shops.py <out folder>"""
import bpy, math, random, sys, os
from mathutils import Matrix, Vector
A=sys.argv[sys.argv.index('--')+1:]; OUT=A[0]; WHICH=[int(a) for a in A[1:]] or list(range(16)); os.makedirs(OUT,exist_ok=True)
W=7.3; R=random.Random(1); C=bpy.context
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S=C.scene; S.render.engine='CYCLES'
# the main processor, four threads: on an 8 GB Mac the graphics chip ran the whole machine out of memory
S.cycles.device='CPU'; S.render.threads_mode='FIXED'; S.render.threads=4
S.cycles.samples=int(os.environ.get('SPP',32)); S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.view_settings.view_transform='Standard'; S.render.resolution_percentage=100; S.render.use_persistent_data=False
def lin(c):
    if isinstance(c,str) and len(c)==4: c='#'+''.join(v*2 for v in c[1:])
    if isinstance(c,str): c=[int(c[i:i+2],16)/255 for i in(1,3,5)]
    return tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in c)+(1,)
def hsl(h,s,l):
    import colorsys; r=colorsys.hls_to_rgb((h%360)/360,l/100,s/100); return '#%02x%02x%02x'%tuple(int(v*255) for v in r)
def mat(n,rough=.5,metal=0,glow=0,alpha=1,wood=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; o=t.nodes.new('ShaderNodeObjectInfo'); c=o.outputs['Color']
    if wood:
        x=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,6,14); ns=t.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=2.5; ns.inputs['Detail'].default_value=6
        t.links.new(x.outputs['Object'],mp.inputs[0]); g=t.nodes.new('ShaderNodeNewGeometry'); t.links.new(g.outputs['Position'],mp.inputs[0]); t.links.new(mp.outputs[0],ns.inputs['Vector']); r=t.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value=.45; r.inputs[4].default_value=1.45; t.links.new(ns.outputs[0],r.inputs[0])
        mx=t.nodes.new('ShaderNodeVectorMath'); mx.operation='SCALE'; t.links.new(c,mx.inputs[0]); t.links.new(r.outputs[0],mx.inputs['Scale']); c=mx.outputs[0]
    t.links.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Alpha'].default_value=alpha
    if glow: t.links.new(c,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=glow
    return m
M=dict(P=mat('plastic',.35),D=mat('matte',.85),C=mat('cloth',.95),S=mat('steel',.28,1),W=mat('wood',.55,wood=1),G=mat('glow',.5,glow=1.6),X=mat('glass',.05,alpha=.045),K=mat('gloss',.12))
# shapes, one unit in size, shared by every object
def me(n,v,f,smooth=False,bev=0):
    m=bpy.data.meshes.new(n); m.from_pydata(v,[],f); m.materials.append(None)
    if smooth: m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    return m
def lathe(n,pr,k=20):
    v=[(r*math.cos(i*2*math.pi/k),r*math.sin(i*2*math.pi/k),z) for r,z in pr for i in range(k)]; f=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(pr)-1) for i in range(k)]+[tuple(range(k))[::-1],tuple((len(pr)-1)*k+i for i in range(k))]; return me(n,v,f,True)
def cube(e=.0):
    v=[(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(0,1)]; return me('cube',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
def torus(R0=.35,r=.15,k=28,q=12):
    v=[((R0+r*math.cos(b*2*math.pi/q))*math.cos(a*2*math.pi/k),r*math.sin(b*2*math.pi/q),(R0+r*math.cos(b*2*math.pi/q))*math.sin(a*2*math.pi/k)) for a in range(k) for b in range(q)]
    return me('torus',v,[(a*q+b,a*q+(b+1)%q,((a+1)%k)*q+(b+1)%q,((a+1)%k)*q+b) for a in range(k) for b in range(q)],True)
T=dict(box=cube(),cyl=lathe('cyl',[(.47,0),(.5,.02),(.5,.98),(.47,1)]),can=lathe('can',[(.40,0),(.5,.06),(.5,.92),(.42,.97),(.42,1)]),bottle=lathe('bottle',[(.45,0),(.5,.03),(.5,.58),(.42,.68),(.20,.80),(.18,.93),(.22,.94),(.22,1)]),jar=lathe('jar',[(.45,0),(.5,.05),(.5,.72),(.42,.78),(.46,.79),(.46,1)]),
 ball=lathe('ball',[(max(.001,.5*math.sin(i*math.pi/12)),.5-.5*math.cos(i*math.pi/12)) for i in range(13)]),ring=torus(),thin=torus(.46,.04),bucket=lathe('bucket',[(.36,0),(.5,.97),(.53,.97),(.53,1),(.46,1),(.40,.6)]),bowl=lathe('bowl',[(.2,0),(.25,.1),(.42,.5),(.5,1),(.46,1),(.3,.4)]),lamp=lathe('lamp',[(.5,0),(.42,.35),(.18,.75),(.08,1)]),
 shirt=me('shirt',[(x,y,z) for y in(-.5,.5) for x,z in((-.32,0),(.32,0),(.36,.62),(.50,.30),(.60,.34),(.44,.86),(.14,1),(-.14,1),(-.44,.86),(-.60,.34),(-.50,.30),(-.36,.62))],[tuple(range(11,-1,-1))[::-1],tuple(range(12,24))[::-1]]+[(i,i+12,(i+1)%12+12,(i+1)%12) for i in range(12)]))
objs=[]
def put(t,x,y,z,w,d,h,c,m='P',rz=0,ry=0,rx=0):
    o=bpy.data.objects.new(t,T[t]); o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X')@Matrix.Diagonal((w,d,h,1)); o.color=lin(c); o.material_slots  # y grows into the wall
    S.collection.objects.link(o); s=o.material_slots[0]; s.link='OBJECT'; s.material=M[m]; objs.append(o)
    if len(objs)>14000: raise SystemExit('too many objects: a shop is looping')
    return o
box=lambda x,z,w,h,c,m='D',y=0,d=.04: put('box',x+w/2,y-d/2,z,w,d,h,c,m)
FONTS={}
def font(n):
    if n not in FONTS:
        f={'b':'/System/Library/Fonts/Supplemental/Arial Bold.ttf','s':'/System/Library/Fonts/Supplemental/Georgia Bold.ttf','i':'/System/Library/Fonts/Supplemental/Georgia Italic.ttf','n':'/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf'}[n]; FONTS[n]=bpy.data.fonts.load(f) if os.path.exists(f) else bpy.data.fonts.load('<builtin>')
    return FONTS[n]
def text(s,x,z,size,c,y=-.05,f='b',m='D',al='LEFT',wmax=0):
    q=bpy.data.curves.new('t','FONT'); q.body=s; q.size=size; q.font=font(f); q.align_x=al; o=bpy.data.objects.new('t',q); o.rotation_euler=(math.pi/2,0,0); o.location=(x,y,z); q.materials.append(None); o.color=lin(c); S.collection.objects.link(o); o.material_slots[0].link='OBJECT'; o.material_slots[0].material=M[m]; objs.append(o)
    if wmax:
        C.view_layer.update()
        if o.dimensions.x>wmax: o.scale.x=wmax/o.dimensions.x
# ---- goods. brands: body, label, cap; real packs repeat, so a run of one brand stands side by side
BR=[('#b3221d','#f2e6cf','#e8e2d6'),('#1f4d8f','#f4f1e6','#d8b23a'),('#e3b22a','#7a1f16','#7a1f16'),('#2f6b3a','#efe7c9','#c9a227'),('#ece7da','#b3221d','#1f4d8f'),('#5b2e1a','#e7d3a1','#c2a14a'),('#d8702a','#fff3dc','#ffffff'),('#1c1c1f','#c9a24a','#c9a24a'),('#8fb7c9','#fdfdfb','#2a5f86'),('#6d2348','#f0dce2','#e0c3cf'),('#c9c2b2','#35506b','#35506b'),('#7d8f3a','#f7f0d2','#5b2e1a'),('#3b7f86','#fff','#e3b22a'),('#a98b63','#fbf3e2','#5b2e1a')]
def item(k,x,y,z,w,h,b):
    c,l,cap=b; d=w
    if k=='bottle': put('bottle',x,y,z,w,w,h,c,'K'); put('cyl',x,y,z+h*.18,w*1.02,w*1.02,h*.30,l,'P'); put('cyl',x,y,z+h*.93,w*.46,w*.46,h*.08,cap)
    elif k=='can': put('can',x,y,z,w,w,h,c,'K'); put('cyl',x,y,z+h*.30,w*1.02,w*1.02,h*.34,l,'P')
    elif k=='jar': put('jar',x,y,z,w,w,h,c,'K'); put('cyl',x,y,z+h*.22,w*1.02,w*1.02,h*.34,l,'P'); put('cyl',x,y,z+h*.79,w*.95,w*.95,h*.21,cap)
    elif k=='bag': put('box',x,y,z,w*.94,.10,h,c,'P',R.uniform(-.1,.1)); put('ball',x,y-.055,z+h*.28,w*.72,.03,h*.46,l,'P'); put('box',x,y-.02,z+h*.93,w*.97,.09,h*.07,cap,'P')
    else: put('box',x,y,z,w*.97,.16,h,c,'P'); put('box',x,y-.082,z+h*.42,w*.9,.004,h*.30,l,'P'); put('box',x-w*.18,y-.084,z+h*.12,w*.42,.004,h*.14,cap,'P')
def shelf(x0,x1,z,hh,kinds,y=-.30,full=.95,pal=None,face=2):
    x=x0+.02
    while x<x1-.05:
        k=R.choice(kinds); b=R.choice(pal or BR); w={'bottle':R.uniform(.075,.10),'can':R.uniform(.07,.085),'jar':R.uniform(.08,.11),'bag':R.uniform(.17,.23),'box':R.uniform(.11,.24)}[k]; h=min(hh*.90,{'bottle':R.uniform(.24,.32),'can':R.uniform(.12,.17),'jar':R.uniform(.12,.19),'bag':R.uniform(.24,.32),'box':R.uniform(.16,.32)}[k])
        n=R.randint(3,7) if k in('can','jar','bottle') else R.randint(2,4)
        for i in range(n):
            if x+w>x1-.02: break
            if R.random()<full:
                item(k,x+w/2,y,z,w,h,b)
                if k in('can','jar') and h*2<hh*.95 and R.random()<.8: item(k,x+w/2,y,z+h,w,h,b)
                if k!='bag': put('box',x+w/2,y+.14,z,w*.9,.05,h*.95,b[0],'P')
            x+=w+.006
        x+=R.uniform(.01,.05)
def rack(x0,x1,z0,z1,n,kinds,col='#d9d6cd',back='#b9b5aa',pal=None,full=.95,depth=.42,tag=True,m='P'):
    box(x0,z0,x1-x0,z1-z0,back,'D',-.02,.03); hh=(z1-z0)/n
    for i in range(n):
        z=z0+i*hh; box(x0,z-.03,x1-x0,.035,col,m,0,depth); shelf(x0,x1,z+.005,hh-.05,kinds,-depth+.12,full,pal)
        if tag:
            box(x0,z-.045,x1-x0,.05,'#efece2','P',-depth,.012); x=x0+.05
            while x<x1-.1: box(x,z-.04,.06,.036,R.choice(['#ffffff','#ffffff','#f2cf3a','#ffffff','#e0453a']),'D',-depth-.013,.004); x+=R.uniform(.13,.30)
    box(x0,z1-.02,x1-x0,.05,col,m,0,depth)
    x=x0
    while x<=x1+.01: box(x-.015,z0-.05,.03,z1-z0+.08,col,m,0,depth+.01); x+=(x1-x0)/max(1,round((x1-x0)/1.2))
def wall(c,tile=None,base='#4a443c'):
    box(-.2,-.2,W+.4,3.3,c,'D',.05,.05); box(-.2,0,W+.4,.12,base,'D',0,.03)
    if tile:
        w,h,c2,z1=tile; z=.12; r=0
        while z<z1:
            x=-(r%2)*w/2
            while x<W: box(x+.004,z+.004,w-.008,h-.008,c2,'K',0,.012); x+=w
            z+=h; r+=1
def menu(x,z,w,h,title,rows,bg='#1d1b19',fg='#efe6d0',frame='#6b4a30',f='s'):
    box(x-.03,z-.03,w+.06,h+.06,frame,'W',0,.05); box(x,z,w,h,bg,'D',-.05,.01); text(title,x+w/2,z+h-.16,.13,fg,-.07,f,'D','CENTER',w-.1)
    n=len(rows); dz=min(.13,(h-.25)/n)
    for i,(a,b) in enumerate(rows): text(a,x+.06,z+h-.30-i*dz,.075,fg,-.07,'n','D','LEFT',w*.68); text(b,x+w-.06,z+h-.30-i*dz,.075,'#f0c869',-.07,'n','D','RIGHT')
def frame(x,z,w,h,c,m='D',fr='#241f1b',y=0): box(x-.03,z-.03,w+.06,h+.06,fr,'P',y,.04); box(x,z,w,h,c,m,y-.04,.008)
def till(x,z,y=.0): put('box',x,y+.2,z,.34,.30,.10,'#26282b'); put('box',x,y+.22,z+.16,.36,.03,.25,'#16181a','P',0,0,-.2); put('box',x,y+.20,z+.185,.31,.02,.20,'#7fb4d8','G',0,0,-.2); put('box',x,y+.25,z+.08,.05,.05,.14,'#26282b')
def counter(x0,x1,c,top='#d8d2c4',m='W',h=.98,panel=True,tm='K'):
    box(x0,.08,x1-x0,h-.12,c,m,.30,.30); box(x0+.03,0,x1-x0-.06,.09,'#1b1917','D',.30,.26); put('box',(x0+x1)/2,.27,h-.045,x1-x0+.06,.66,.05,top,tm)
    if panel:
        n=max(1,round((x1-x0)/.75)); w=(x1-x0)/n
        for i in range(n): box(x0+i*w+.05,.16,w-.10,.04,c,m,0,.03); box(x0+i*w+.05,h-.18,w-.10,.04,c,m,0,.03); box(x0+i*w+.05,.16,.04,h-.30,c,m,0,.03); box(x0+(i+1)*w-.09,.16,.04,h-.30,c,m,0,.03)
def case(x0,x1,z0,z1,fill,fr='#c9ccce'):  # a glass display
    box(x0,z0,x1-x0,.04,fr,'S',.5,.5); box(x0,z1-.03,x1-x0,.03,fr,'S',.5,.5); box(x0,z0,x1-x0,z1-z0,'#f4efe2','D',.52,.02)
    for x in(x0,x1-.025): box(x,z0,.025,z1-z0,fr,'S',.02,.03)
    put('box',(x0+x1)/2,.12,z1-.05,x1-x0-.08,.04,.015,'#fff1d0','G'); fill(x0+.05,x1-.05,z0+.05,z1); box(x0,z0,x1-x0,z1-z0,'#eaf4f6','X',0,.006)
def bread(kind,x0,x1,z,y=.2,w=.15):
    x=x0+w/2
    while x<x1-w/3:
        if kind=='bagel': c=R.choice(['#b9793a','#a8652c','#c98f4e','#8a5528']); put('ring',x,y+R.uniform(-.03,.03),z+.045,w*.95,w*.6,w*.95,c,'D',R.uniform(0,3),0,1.25)
        elif kind=='pizza':
            put('cyl',x,y,z,w,w*.8,.018,'#c08a48','D',0,0,.5); put('cyl',x,y-.006,z+.014,w*.90,w*.72,.012,'#d9a03a','D',0,0,.5)
            for i in range(9): a=R.random()*6.28; q=R.uniform(.05,.36)*w; put('cyl',x+math.cos(a)*q,y-.02+math.sin(a)*q*.7,z+.03+math.sin(a)*q*.38,.05,.05,.01,'#a3301f','D',0,0,.5)
        elif kind=='cake': c=R.choice(['#5b3018','#f0d9b0','#c8475a','#f6efe2']); put('cyl',x,y,z,w*.9,w*.9,w*.5,c,'D'); put('cyl',x,y,z+w*.5,w*.92,w*.92,.02,'#fbf3e6','D'); put('ball',x,y-.02,z+w*.53,.03,.03,.03,'#b3221d')
        else: c=R.choice(['#c48a48','#a86a30','#d9a860','#7a4520']); put('ball',x,y,z,w*.95,w*.7,w*.55,c,'D',R.uniform(-.4,.4)); put('ball',x,y-.03,z+w*.12,w*.6,w*.4,w*.48,'#e2b878' if R.random()<.5 else c,'D')
        x+=w*1.04
def books(x0,x1,z,hh,y=-.2,lean=.06):
    x=x0; PAL=['#6b1f1c','#1f3352','#2e4a35','#7a5a34','#c9b98f','#29211c','#8c3b2a','#4a5a6a','#d8cfb8','#55324a','#a77b2f','#3c6a6c','#b8b2a4','#912f2f']
    while x<x1-.02:
        n=R.choice([1,1,1,2,4,6]); w=R.uniform(.022,.058); h=hh*R.uniform(.66,.94); c=R.choice(PAL); g=R.choice(['#d8bf78','#efe8d4','#1c1a18'])
        for i in range(n):
            if x+w>x1: break
            a=lean*3 if R.random()<.03 else 0; put('box',x+w/2,y+R.uniform(-.015,.015),z,w*.96,.17,h,c,'D',0,a); put('box',x+w/2,y-.088,z+h*.74,w*.8,.004,h*.05,g,'D',0,a); put('box',x+w/2,y-.088,z+h*.22,w*.8,.004,h*.03,g,'D',0,a); x+=w+.002
        if R.random()<.07: x+=R.uniform(.05,.14)
def plant(x,y,z,s,kind=None):
    h=R.choice([350,8,48,285,330,20,55,0]); s0=R.uniform(45,75)
    for i in range(int(46*s)):
        a=R.random()*6.28; r=math.sqrt(R.random())*.19*s; put('ball',x+math.cos(a)*r,y+math.sin(a)*r*.8,z+R.uniform(.0,.22)*s,.13*s,.03,.05*s,hsl(R.uniform(90,130),R.uniform(25,45),R.uniform(14,32)),'D',R.uniform(-1.5,1.5),R.uniform(-1.2,1.2))
    if kind!='green':
        for i in range(int(24*s)):
            a=R.random()*6.28; r=math.sqrt(R.random())*.19*s; u=x+math.cos(a)*r; v=y+math.sin(a)*r*.8; q=z+R.uniform(.16,.34)*s; c=hsl(h+R.uniform(-8,8),s0,R.uniform(42,70)); f=R.uniform(.05,.085)*s
            for j in range(5): b=j*1.257+a; put('ball',u+math.cos(b)*f*.42,v-.01,q+math.sin(b)*f*.42,f*.8,f*.4,f*.8,c,'D')
            put('ball',u,v-.03,q+f*.12,f*.36,f*.3,f*.36,'#e8c14a','D')
def stool(x,c='#a3262a',h=.74): put('cyl',x,-.25,h-.09,.36,.36,.09,c,'K'); put('cyl',x,-.25,0,.05,.05,h-.08,'#c9ccce','S'); put('cyl',x,-.25,0,.34,.34,.03,'#c9ccce','S'); put('cyl',x,-.25,.22,.30,.30,.02,'#c9ccce','S')
def gondola(x0,x1,kinds,pal=None,col='#e6e3da',n=3,h=1.28): rack(x0,x1,.14,h,n,kinds,col,'#c9c5ba',pal,.93,.40); box(x0,0,x1-x0,.12,'#57534c','P',0,.40)
def neon(s,x,z,c='#ff2f28',w=.9): text(s,x+w/2,z+.09,.24,c,-.10,'b','G','CENTER'); [box(x+a,z+b,q,e,c,'G',-.10,.02) for a,b,q,e in((0,0,w,.018),(0,.36,w,.018),(0,0,.018,.37),(w-.018,0,.018,.37))]
def fridge(x0,x1,pal=None):
    n=round((x1-x0)/.72); w=(x1-x0)/n; box(x0,0,x1-x0,2.35,'#1b1d1f','P',0,.06); box(x0,2.12,x1-x0,.26,'#b3221d','P',-.06,.5); text('COLD DRINKS',(x0+x1)/2,2.18,.16,'#fff6e0',-.58,'b','D','CENTER')
    for i in range(n):
        a=x0+i*w
        for q in range(5): z=.22+q*.37; box(a+.04,z-.02,w-.08,.015,'#d5d8da','S',-.06,.36); shelf(a+.05,a+w-.05,z,.35,['bottle','bottle','can'],-.32,1,pal)
        for xx in(a+.05,a+w-.05): put('box',xx,-.40,.2,.012,.012,1.85,'#eef8ff','G')
        for xx in(a,a+w-.04): box(xx,.12,.04,2.0,'#2b2e31','P',-.46,.04)
        box(a,.10,w,.08,'#2b2e31','P',-.46,.04); box(a+w-.10,.9,.025,.5,'#d5d8da','S',-.50,.03); box(a+.04,.18,w-.08,1.9,'#dfeef4','X',-.47,.004)
DR=[('#7a1a14','#f3ead6','#d8b23a'),('#173d22','#e9dfc0','#c9a227'),('#c9882a','#fff6e2','#2a2320'),('#1f4d8f','#ffffff','#ffffff'),('#d5e6ea','#2f7fb5','#2f7fb5'),('#3a1c10','#c9302a','#c9302a'),('#d8702a','#fff3dc','#2f6b3a'),('#89a83a','#ffffff','#e8e2d6')]
RX=[('#eef1f2','#1f6fb0','#7fb4d8'),('#dfe8ea','#2f8a5a','#bfe0cc'),('#f4f2ec','#b3392f','#e8b2a8'),('#1f5f9a','#ffffff','#ffffff'),('#e9e4d4','#c98a2a','#8a5a1a'),('#cfe0e6','#234a6b','#234a6b'),('#8a2f4a','#fff','#f0dce2')]
def B(i):
    if i==0: wall('#cfc8b8'); fridge(.05,2.95,DR); rack(3.05,7.25,.18,2.30,6,['bag','box','can','jar','bag'],'#e2dfd6'); [frame(3.3+k*1.3,2.46,1.1,.32,c) for k,c in enumerate(['#b3221d','#e3b22a','#2f6b3a'])]; [text(s,3.85+k*1.3,2.55,.17,'#fff8e6',-.06,'b','D','CENTER') for k,s in enumerate(['HEROS','COFFEE','SOUP'])]
    if i==1:
        wall('#d9c9a6',(.22,.11,'#e9e3d2',2.0)); [menu(.25+k*1.35,2.02-.0,1.2,.82,t,r,'#7a1a14','#fff3dc') for k,(t,r) in enumerate([('PIZZA',[('Plain slice','1.50'),('Pepperoni','2.75'),('Sicilian','3.25'),('Whole pie','16')]),('HEROS',[('Meatball','9.50'),('Chicken parm','10'),('Eggplant','9'),('Sausage','9.50')])])]
        for k in range(2): x=3.2+k*1.95; box(x,.35,1.85,.62,'#b9bdc0','S',0,.7); box(x,1.0,1.85,.62,'#b9bdc0','S',0,.7); [ (box(x+.12,z,1.6,.26,'#24211f','P',-.70,.03),box(x+.2,z+.05,1.44,.13,'#ff8a2a','G',-.725,.01),box(x+.3,z+.28,1.25,.03,'#e8eaec','S',-.74,.04)) for z in(.52,1.16)]; box(x+.3,1.62,1.2,1.3,'#a9adb0','S',0,.4)
        [put('box',6.72+R.uniform(-.02,.02),-.3,.30+q*.052,.44,.44,.048,'#d8c7a2','D',R.uniform(-.06,.06)) for q in range(30)]; box(.2,.9,2.7,.06,'#a87a48','W',0,.4); [put('can',.4+q*.17,-.2,.96,.15,.15,.20,'#a3301f','K') or put('cyl',.4+q*.17,-.2,1.02,.153,.153,.09,'#efe0b8') for q in range(15)]; rack(.2,2.9,.15,.85,2,['can','jar'],'#a87a48','#8a6a44',None,.9,.4,False,'W')
    if i==2:
        wall('#ecd6da'); [ (box(x,1.15,1.45,1.35,'#faf6f3','P',0,.10),[ (box(x+.04,1.22+r*.21,1.37,.015,'#ffffff','K',-.10,.09),[ (put('jar',x+.09+q*.068,-.15,1.235+r*.21,.045,.045,.075,hsl(R.choice([340,350,0,10,320,300,25,210]),R.uniform(35,80),R.uniform(25,75)),'K'),put('cyl',x+.09+q*.068,-.15,1.305+r*.21,.028,.028,.06,'#1d1a1c')) for q in range(19)]) for r in range(6)]) for x in(.3,1.95)]
        frame(3.75,1.15,1.5,1.2,'#aebfc6','S','#c9a24a'); frame(5.6,1.25,1.35,1.3,'#5a1230'); text('Prices',6.27,2.32,.17,'#f6dfe6',-.06,'i','D','CENTER'); [ (text(a,5.68,2.12-k*.14,.09,'#f6dfe6',-.06,'n'),text(b,6.88,2.12-k*.14,.09,'#f6dfe6',-.06,'n','D','RIGHT')) for k,(a,b) in enumerate([('Manicure','15'),('Gel','35'),('Pedicure','30'),('Mani + pedi','42'),('Waxing','12'),('Nail art','5')])]
        [ (put('box',x,-.55,.42,.66,.62,.14,'#d9a3ae'),put('box',x,-.22,.5,.66,.16,.72,'#d9a3ae','P',0,0,-.12),put('box',x-.38,-.5,.42,.10,.6,.30,'#f4eef0'),put('box',x+.38,-.5,.42,.10,.6,.30,'#f4eef0'),put('box',x,-.6,0,.8,.8,.40,'#f4eef0','K')) for x in(.75,1.95,3.15,4.35,5.55,6.6)]
    if i==3: wall('#e6ebee'); rack(.05,2.4,.18,2.15,6,['box','jar','box','bottle'],'#f4f6f7','#dfe5e8',RX); rack(4.9,7.25,.18,2.15,6,['box','bottle','jar','box'],'#f4f6f7','#dfe5e8',RX); box(2.5,2.18,2.3,.42,'#1f6fb0','P',0,.3); text('PRESCRIPTIONS',3.65,2.31,.20,'#ffffff',-.33,'b','D','CENTER',2.1); rack(2.55,4.75,1.0,2.12,5,['box','jar'],'#f4f6f7','#cfd8dc',RX,1,.3,False); box(2.5,0,2.3,.98,'#f4f6f7','K',0,.5); [text(s,x,2.32,.17,'#1f6fb0',-.03,'b','D','CENTER') for s,x in(('COLD & FLU',1.2),('FIRST AID',6.05))]
    if i in(4,5):
        wall('#5a4636' if i==4 else '#d9c49a',(.24,.08,'#e9e5da' if i==4 else '#f0ead8',1.9)); cof=i==4
        [menu(.35+k*1.55,1.98,1.4,.84,t,r) for k,(t,r) in enumerate([('COFFEE',[('Drip','2.50'),('Latte','5'),('Cortado','4.25'),('Cold brew','5')]),('ESPRESSO',[('Single','3'),('Double','3.75'),('Mocha','5.50'),('Flat white','4.75')]),('BAKERY',[('Croissant','4'),('Scone','3.50'),('Muffin','3.50'),('Cookie','3')])] if cof else [('BAGELS',[('Plain','1.75'),('Everything','1.75'),('Sesame','1.75'),('Dozen','18')]),('SCHMEAR',[('Cream cheese','3.50'),('Scallion','4'),('Lox','9'),('Butter','2')]),('EGGS',[('Egg + cheese','5'),('Bacon','6.50'),('Sausage','6.50'),('Ham','6')])])]
        box(.2,.86,6.9,.06,'#7a5232','W',0,.6); box(.2,.1,6.9,.76,'#4a3524' if cof else '#8a6440','W',0,.55); [box(.3+k*.86,.18,.78,.6,'#5d432e' if cof else '#9a7048','W',-.55,.02) for k in range(8)]
        if cof:
            put('box',1.5,-.35,.95,1.05,.5,.42,'#c9ccce','S'); put('box',1.5,-.35,1.37,1.1,.52,.05,'#2a2624'); [ (put('cyl',1.15+k*.34,-.62,1.16,.07,.07,.09,'#2a2624','S'),put('box',1.15+k*.34,-.72,1.18,.03,.2,.03,'#2a2624')) for k in range(3)]; [put('cyl',1.05+(k%9)*.105,-.3-(k//9)*.12,1.42,.085,.085,.07,'#f4f0e6','K') for k in range(18)]
            [ (put('lamp',2.6+k*.4,-.3,1.32,.2,.2,-.18,'#3b3532','X'),put('box',2.6+k*.4,-.3,.92,.17,.2,.32,'#26282b')) for k in range(3)]; [box(4.0,1.28+q*.32,3.0,.035,'#7a5232','W',0,.28) for q in range(2)]; shelf(4.05,6.95,1.32,.28,['bag','jar','jar'],-.15,1,[('#3a2a20','#e7d3a1','#c2a14a'),('#c9b48a','#5b2e1a','#2a2320'),('#e9e3d6','#2e4a35','#2e4a35')]); shelf(4.05,6.95,1.64,.28,['bag','can'],-.15,1,[('#3a2a20','#e7d3a1','#c2a14a'),('#c9b48a','#5b2e1a','#2a2320')])
            [put('cyl',4.2+k*.12,-.3,.92,.09,.09,R.choice([.14,.26,.32]),'#f4f0e6') for k in range(14)]; plant(6.5,-.3,.98,.9,'green')
        else:
            for q in range(3):
                z=.96+q*.34; box(.3,z,4.5,.03,'#9a9da0','S',0,.5)
                for k in range(7): x=.36+k*.64; box(x,z+.03,.58,.13,'#a37a48','W',-.02,.42); [bread('bagel',x+.03,x+.58,z+.10+h*.06,-.42+h*.10,.135) for h in range(3)]
            put('box',5.9,-.35,.95,1.3,.6,.9,'#b9bdc0','S'); put('box',5.9,-.66,1.1,1.05,.03,.45,'#24211f'); put('box',5.9,-.68,1.16,.9,.01,.3,'#ffb35a','G'); [put('box',5.45+k*.18,-.67,1.68,.06,.04,.06,'#1c1a18') for k in range(6)]
    if i==6:
        wall('#8fa79e',(.15,.15,'#efeade',1.0)); [ (frame(.3+k*1.05,1.75,.8,.62,'#efe6d0'),box(.34+k*1.05,1.79,.72,.28,R.choice(['#4a5a4a','#5a5148','#6a6f74']),'D',-.05,.005),box(.34+k*1.05,2.07,.72,.26,R.choice(['#b9c6cc','#d8b98a','#c9cfd2']),'D',-.05,.005),[box(.42+k*1.05+j*.12,2.07,.07,R.uniform(.05,.20),'#4a4f55','D',-.056,.004) for j in range(5)]) for k in range(4)]
        menu(4.7,1.55,2.3,1.2,'ALL DAY BREAKFAST',[('Two eggs any style','8'),('Pancakes','9.50'),('Western omelette','12'),('Corned beef hash','13'),('Bottomless coffee','3'),('Pie of the day','6')],'#1c2a3f','#f7efd8','#c9ccce')
        for x in(.55,1.75,2.95,4.15,5.35,6.55):
            put('box',x,-.18,.45,1.06,.16,.88,'#9c2327','K'); [put('box',x-.42+q*.14,-.28,.62,.125,.07,.64,'#b52a2e','K') for q in range(7)]; put('box',x,-.18,1.33,1.08,.18,.05,'#d9dcde','S'); put('box',x,-.45,.36,1.06,.5,.13,'#b52a2e','K'); put('box',x,-.45,0,1.04,.45,.36,'#2a2624')
    if i==7:
        wall('#b9a888'); box(.1,1.05,4.3,1.75,'#a88a60','D',0,.03)
        for q in range(26): x=.3+(q%13)*.32+R.uniform(-.03,.03); z=2.45-(q//13)*.75; k=R.choice('hwsp'); c=R.choice(['#c9302a','#e3a02a','#1f4d8f','#2a2624','#e8702a']); put('cyl',x,-.06,z-.42 if k!='p' else z-.3,.035,.035,.36,'#a87a48' if k=='h' else c,'W' if k=='h' else 'P'); (put('box',x,-.06,z-.08,.16,.05,.06,'#8a8f94','S') if k=='h' else put('box',x,-.06,z-.10,.05,.02,.20,'#b9bdc0','S') if k=='s' else put('ring',x,-.06,z,.11,.05,.11,'#b9bdc0','S') if k=='w' else put('box',x+.05,-.06,z-.3,.24,.03,.08,'#b9bdc0','S',0,.9))
        [put('thin',.55+k*.72,-.12,1.30,.42,.9,.42,R.choice(['#e8702a','#2f6b3a','#1c1c1f','#e3b22a']),'P') for k in range(6)]; rack(.1,4.4,.18,1.0,2,['box','jar','can'],'#e8762c','#8a8478',None,.95)
        box(4.5,.15,2.7,2.45,'#8a8478','D',-.01,.02)
        for q in range(6):
            box(4.5,.15+q*.41,2.7,.03,'#e8762c','P',0,.42)
            for k in range(13): c=hsl(R.uniform(0,360),R.uniform(10,60),R.uniform(30,80)); x=4.61+k*.205; put('cyl',x,-.28,.18+q*.41,.185,.185,.22,'#c9ccce','S'); put('cyl',x,-.28,.215+q*.41,.188,.188,.13,c); put('cyl',x,-.28,.395+q*.41,.17,.17,.012,c)
        text('PAINT',5.85,2.68,.2,'#7a2f10',-.03,'b','D','CENTER')
    if i==8:
        wall('#5d4632'); n=5; w=W/n
        for k in range(n):
            x=k*w; [box(x+a,0,.06,2.72,'#5b3a22','W',0,.36) for a in(0,w-.06)]; box(x,2.68,w,.10,'#6b4529','W',0,.42); box(x,0,w,.14,'#4a2f1c','W',0,.38); box(x+.05,.1,w-.1,2.6,'#2e1f14','W',-.0,.02)
            for q in range(7): z=.14+q*.365; box(x+.05,z,w-.1,.03,'#6b4529','W',0,.34); books(x+.07,x+w-.07,z+.03,.32,-.22)
    if i==9:
        wall('#cfdde2'); n=9; w=W/n
        for k in range(n):
            x=k*w+w/2
            for r in(0,1):
                z=.10+r*1.08; box(k*w+.015,z,w-.03,1.05,'#e6eaec','P',0,.62); put('ring',x,-.63,z+.44,.60,.30,.60,'#c3c8cc','S'); put('ball',x,-.60,z+.24,.40,.18,.40,'#141c22','K'); box(k*w+.05,z+.84,w-.10,.16,'#2a3238','P',-.62,.02); box(x+.08,z+.88,.2,.07,'#54e08a' if R.random()<.7 else '#ff9a3a','G',-.64,.005); [put('cyl',x-.22+q*.1,-.65,z+.92,.05,.05,.02,'#d5d8da','S',0,0,1.57) for q in range(2)]
                if R.random()<.7: [put('ball',x+R.uniform(-.09,.09),-.655,z+.29+R.uniform(0,.10),.16,.06,.13,R.choice(['#c9c2b2','#4a6a8a','#a8474a','#e6e2d8','#5a7a5a','#d0a24a']),'C',0,R.uniform(-1,1)) for q in range(5)]
        box(0,2.27,W,.05,'#a9b2b7','S',0,.6); [text(s,x,2.50,.17,'#1561a8',-.03,'b','D','CENTER') for s,x in(('WASH 3.25',1.4),('DRY 25¢ / 6 MIN',3.65),('LAST WASH 9 PM',5.95))]
    if i==10:
        wall('#cfd6c0',(.24,.12,'#e8ebe0',2.9))
        for q in range(4):
            z=.15+q*.60; y=-.75+q*.18; box(.05,z,W-.1,.05,'#8a6a48','W',0,-y+.12)
            for k in range(13): x=.33+k*.555+R.uniform(-.03,.03); put('bucket',x,y,z+.05,.27,.27,.26,R.choice(['#9aa0a3','#7f8a86','#5d6a5a','#b9bdb6']),'S'); plant(x,y,z+.27,1.0,'green' if R.random()<.18 else None)
    if i==11:
        wall('#4a2c20'); [box(k*.365,.95,.02,1.95,'#2e1a12','W',0,.05) for k in range(21)]; [ (box(.3,1.28+q*.36,3.4,.04,'#7a4a2a','W',0,.32),[ (put('bowl',.45+k*.23,-.17,1.32+q*.36+j*.045,.19,.19,.09,R.choice(['#e9e2d2','#1d1a1a','#8a2a20','#2a4a5a']),'K')) for k in range(15) for j in range(R.randint(1,3))]) for q in range(3)]
        [ (box(4.0+k*.52,1.35,.44,1.25,'#efe3c8','D',-.02,.02),text(s,4.22+k*.52,2.33,.13,'#2a1a14',-.05,'b','D','CENTER',.4),text(t,4.22+k*.52,1.45,.12,'#a3261c',-.05,'b','D','CENTER'),put('bowl',4.22+k*.52,-.09,1.78,.3,.05,.17,'#a3261c'),put('ball',4.22+k*.52,-.10,1.89,.26,.05,.09,'#e3b86a')) for k,(s,t) in enumerate([('SHOYU','14'),('MISO','14'),('TONKOTSU','16'),('SPICY','15'),('VEGGIE','13'),('GYOZA','8')])]
        box(.1,.86,7.1,.06,'#b9bdc0','S',0,.6); box(.1,.1,7.1,.76,'#8f9497','S',0,.55); [ (put('cyl',1.0+k*.9,-.3,.92,.52,.52,.42,'#b9bdc0','S'),put('cyl',1.0+k*.9,-.3,1.34,.54,.54,.02,'#8a8f92','S')) for k in range(3)]; [put('cyl',4.4+k*.16,-.3,.92,.12,.12,R.choice([.2,.26,.3]),R.choice(['#7a1a14','#2a1a10','#d8c7a2']),'K') for k in range(15)]
        [ (put('ball',.7+k*1.18,-.55,2.42,.34,.34,.42,'#ff5a2a','G'),put('cyl',.7+k*1.18,-.55,2.80,.16,.16,.04,'#1d1a1a'),put('cyl',.7+k*1.18,-.55,2.40,.16,.16,.04,'#1d1a1a')) for k in range(6)]
    if i==12:
        wall('#43324a')
        for q in range(3):
            box(0,1.17+q*.55,W,.03,'#6b4529','W',0,.12)
            for k in range(14):
                x=.09+k*.515; z=1.20+q*.55; c=hsl(R.choice([10,30,45,200,220,340,0,170,280]),R.uniform(15,70),R.uniform(18,70)); box(x,z,.46,.46,c,'P',-.05,.012); d=hsl(R.uniform(0,360),R.uniform(20,75),R.uniform(25,85)); u=R.random()
                if u<.3: put('cyl',x+.23,-.066,z+.23,.30,.30,.006,d,'D',0,0,1.57) and put('cyl',x+.23,-.07,z+.23,.12,.12,.006,c,'D',0,0,1.57)
                elif u<.55: box(x+.05,z+.05,.36,.20,d,'D',-.063,.004); put('ball',x+.23,-.07,z+.14,.13,.01,.17,'#2a211c'); box(x+.05,z+.35,.30,.05,'#f0e8d8','D',-.063,.004)
                elif u<.8: [box(x+.03+j*.10,z+.06,.05,R.uniform(.1,.34),d,'D',-.063,.004) for j in range(4)]
                else: box(x,z+.22,.46,.12,d,'D',-.063,.004); box(x+.05,z+.26,.25,.04,'#1c1a18','D',-.068,.004)
        for k in range(8): x=.05+k*.91; box(x,.55,.86,.36,'#7a4f2e','W',-.0,.6); box(x,.0,.86,.5,'#4a2f1c','W',-.0,.45); [put('box',x+.08+j*.036,-.35,.70,.012,.3,.30,hsl(R.uniform(0,360),R.uniform(10,60),R.uniform(25,75)),'D',R.uniform(-.05,.05)) for j in range(20)]
    if i==13:
        wall('#dcdfd8'); GAR=['#1f2a3d','#2a2624','#6b5a48','#e9e6dc','#7a1f22','#c9d3dc','#4a5a6a','#a88a64','#f4f1ea','#35506b','#3a4a3a','#d9c9c0']
        for q in range(2):
            z=1.42-q*1.22+1.22; box(0,z,W,.035,'#c9ccce','S',-.3,.035)
            for k in range(26): x=.18+k*.27; l=R.uniform(.80,1.08); c=R.choice(GAR); put('thin',x,-.32,z-.03,.06,.2,.09,'#9a9da0','S'); put('shirt',x,-.32+(k%2)*.12,z-l-.05,.36,.10,l,c,'C',R.uniform(-.7,-.3)); R.random()<.6 and put('shirt',x,-.34+(k%2)*.12,z-l-.09,.40,.14,l+.05,'#eef4f6','X',R.uniform(-.7,-.3)); R.random()<.5 and put('box',x,-.45,z-.30,.07,.004,.10,R.choice(['#f2cf3a','#e8a0a0','#ffffff']),'D')
    if i==14:
        wall('#26304a'); [ (box(.15+k*1.42,1.72,1.32,.80,'#07090c','K',0,.06),box(.18+k*1.42,1.75,1.26,.74,c,'G',-.06,.004),box(.18+k*1.42,1.75,1.26,.17,'#a3151b','D',-.066,.004),text(s,.24+k*1.42,2.16,.19,'#ffffff',-.075,'b','D','LEFT',1.1),text('BREAKING NEWS',.24+k*1.42,1.80,.085,'#ffffff',-.075,'n'),put('ball',1.27+k*1.42,-.064,1.96,.15,.006,.15,'#7fa8d0','G')) for k,(s,c) in enumerate([('LIVE','#16365c'),('IT IS REAL','#2a2a5a'),('GO NORTH','#0f4a5a'),('LOOK UP','#3a2050'),('RESCUE','#5a2a1a')])]
        box(.1,.30,7.1,1.32,'#d5dadd','D',0,.03)
        for q in range(5):
            for k in range(46): x=.2+k*.152; z=.36+q*.25; c=R.choice(['#1c1c1f','#e9e6dc','#c9302a','#2f6fa8','#d99ab0','#5a8a6a','#e3b22a','#7a5a9a']); R.random()<.9 and (put('box',x,-.08,z,.10,.03,.20,'#f4f4f0','X'),put('box',x,-.07,z+.01,.075,.015,.15,c,'K'),put('box',x+.018,-.08,z+.12,.025,.01,.03,'#101214','K'))
    if i==15: wall('#ecc9d6'); K=[(hsl(h,R.uniform(30,58),R.uniform(32,55)),R.choice(['#ffffff','#fff3a0','#26282b']),hsl(h+140,60,50)) for h in range(0,360,24)]; rack(.05,7.25,.18,2.15,6,['box','jar','bottle','bag','box'],'#f4f2ec','#d8d2c8',K); [ (put('cyl',.95+k*1.35,-.10,2.34,.46,.46,.02,'#fff36b','G' if 0 else 'P',0,0,1.57),text('99¢',.95+k*1.35,2.28,.18,'#c2185b',-.14,'b','D','CENTER')) for k in range(5)]
def F(i):
    if i==0: gondola(.75,3.3,['bag','box','can']); counter(3.7,6.6,'#8a8478','#d8d2c4','P'); till(5.9,.98); case(3.8,4.9,.98,1.42,lambda a,b,z,t:[bread('bun',a,b,z+q*.17,.25,.14) for q in range(2)]); [put('jar',5.05+k*.13,.12,.98,.11,.11,.19,c,'K') for k,c in enumerate(['#c9302a','#e3b22a','#5a8a3a','#d99ab0'])]
    if i==1: counter(.7,6.6,'#7a1f1a','#e9e3d2','P'); case(.8,4.6,.98,1.50,lambda a,b,z,t:[bread('pizza',a,b,z+.02,.22,.58)]); till(5.3,.98); [put('cyl',5.8+k*.11,.2,.98,.09,.09,.24+.03*(k%3),'#efe9dc') for k in range(4)]; put('box',6.35,.2,.98,.16,.12,.16,'#b9bdc0','S')
    if i==2:
        for x in(1.3,3.3,5.3): box(x-.65,.70,1.3,.05,'#fbf8f6','K',.5,.5); [box(x+a,0,.05,.70,'#e6ccd2','P',.4,.05) for a in(-.6,.55)]; box(x-.6,.42,.42,.28,'#f4e6ea','K',.4,.35); put('box',x+.35,.25,.75,.03,.03,.34,'#c9a24a','S'); put('box',x+.2,.2,1.07,.36,.07,.03,'#fff3dc','G'); [put('jar',x-.45+q*.07,.2,.75,.045,.045,.12,hsl(330+q*12,60,50),'K') for q in range(7)]; put('ball',x+.05,.1,.75,.3,.2,.07,'#ffffff','C'); stool(x,'#d9a3ae',.52)
    if i==3: gondola(.75,3.0,['box','bottle','jar'],RX,'#f4f6f7'); gondola(4.3,6.55,['box','bottle','box'],RX,'#f4f6f7')
    if i==4: counter(.7,6.6,'#4a3524','#d9c9ae'); case(.85,3.5,.98,1.46,lambda a,b,z,t:[bread('bun' if q else 'cake',a,b,z+q*.20,.28,.17) for q in range(2)]); till(4.3,.98); [put('cyl',5.0+k*.12,.2,.98,.09,.09,.13+.07*(k%3),'#f4f0e6') for k in range(6)]; put('jar',6.0,.2,.98,.16,.16,.26,'#c48a48','K'); plant(6.35,.25,1.0,.55,'green')
    if i==5: counter(.7,6.6,'#b9853a','#efe6d0'); case(.85,4.4,.98,1.48,lambda a,b,z,t:[bread('bagel',a,b,z+q*.13,.34-q*.08,.15) for q in range(3)]); till(5.2,.98); [put('box',5.75+k*.2,.2,.98,.17,.12,.26,'#c9a878','D',R.uniform(-.2,.2)) for k in range(4)]
    if i==6: counter(.7,6.6,'#c9ced2','#a3262a','S',.98,False); [box(.72,.22+q*.16,5.86,.03,'#8a8f92','S',0,.015) for q in range(4)]; [stool(1.2+k*.82) for k in range(7)]; case(1.0,2.2,.98,1.50,lambda a,b,z,t:[bread('cake',a,b,z+q*.22,.25,.25) for q in range(2)]); [ (put('bottle',2.6+k*1.1,.15,.98,.06,.06,.2,'#a3201a','K'),put('bottle',2.68+k*1.1,.15,.98,.06,.06,.19,'#e3a82a','K'),put('box',2.82+k*1.1,.16,.98,.12,.10,.15,'#c9ccce','S')) for k in range(3)]; till(6.1,.98)
    if i==7: gondola(.75,3.4,['box','jar','can'],None,'#e8762c'); counter(4.0,6.6,'#6b6258','#a87a48','P'); till(6.1,.98); rack(4.1,4.9,1.0,1.6,2,['box','jar'],'#c9302a','#8a8478'); put('box',5.4,.2,.98,.4,.3,.05,'#2a2624')
    if i==8:
        for x in(.9,3.9): box(x,.66,2.3,.06,'#7a5232','W',.7,.7); [box(x+a,0,.09,.66,'#6b4529','W',.6,.09) for a in(.08,2.13)]; [[put('box',x+.22+k*.31+R.uniform(-.01,.01),.2,.72+q*.045,.24,.17,.042,R.choice(['#6b1f1c','#1f3352','#2e4a35','#c9b98f','#8c3b2a','#d8cfb8','#a77b2f','#e6e0d0']),'D',R.uniform(-.1,.1)) for q in range(R.randint(2,8))] for k in range(7)]
        box(1.6,1.18,.8,.34,'#24402f','D',.42,.02); text('STAFF PICKS',2.0,1.30,.11,'#f0e2bd',.39,'s','D','CENTER'); put('box',2.0,.43,.70,.03,.03,.5,'#3a2a1c')
    if i==9:
        box(.9,.86,3.0,.05,'#f4f6f7','K',.7,.7); [box(.9+a,0,.06,.86,'#a9b2b7','S',.6,.06) for a in(.1,1.45,2.84)]; box(1.0,.25,2.8,.03,'#a9b2b7','S',.6,.5); [[put('box',1.25+k*.42,.2,.91+q*.05,.34,.26,.048,R.choice(['#e9e6dc','#8fa8bc','#c98a8a','#d8cfa8','#7a8f7a','#ffffff']),'C',R.uniform(-.08,.08)) for q in range(R.randint(2,7))] for k in range(6)]
        for x in(4.7,5.9): [box(x-.4,.42+q*.09,.8,.012,'#c9ccce','S',0,.012) for q in range(5)]; [box(x-.4+q*.1,.42,.01,.38,'#c9ccce','S',0,.012) for q in range(9)]; [put('ball',x-.22+q*.22,.2,.6,.36,.3,.32,c,'C') for q,c in enumerate(['#8fa8bc','#e9e6dc','#a8474a'])]; [put('cyl',x+a,.05,.10,.02,.02,.34,'#c9ccce','S') for a in(-.36,.36)]; [put('ring',x+a,.05,.055,.11,.12,.11,'#1c1a18') for a in(-.36,.36)]; box(x-.4,.82,.8,.02,'#c9ccce','S',0,.02); [box(x+a,.8,.015,.95,'#c9ccce','S',0,.015) for a in(-.39,.38)]; box(x-.4,1.74,.8,.018,'#c9ccce','S',0,.02)
    if i==10: [ (put('bucket',1.0+k*.52,.15+(k%2)*.2,0,.36,.36,.42,R.choice(['#9aa0a3','#5d6a5a','#b9bdb6']),'S'),plant(1.0+k*.52,.15+(k%2)*.2,.38,1.45,'green' if k%5==2 else None)) for k in range(7)]; counter(4.8,6.6,'#54704c','#d9c9ae'); till(6.2,.98); plant(5.2,.2,1.0,1.0)
    if i==11: counter(.7,6.6,'#3a2218','#a87a48','W',1.02); [stool(1.15+k*.85,'#1d1a1a') for k in range(7)]; [ (put('bowl',1.5+k*1.7,.2,1.02,.24,.24,.11,'#1d1a1a','K'),put('bottle',1.85+k*1.7,.2,1.02,.06,.06,.18,'#2a1510','K'),put('cyl',2.0+k*1.7,.2,1.02,.08,.08,.12,'#8a2a20'),[put('box',1.98+k*1.7+q*.015,.2,1.08,.008,.008,.20,'#d8b98a','W',0,.06*(q-1)) for q in range(4)]) for k in range(3)]
    if i==12:
        for x in(.8,3.7): box(x,.60,2.6,.34,'#8a5f38','W',.6,.6); box(x+.05,0,2.5,.6,'#5b3a22','W',.5,.4); [ (put('box',x+.08+j*.044,.25,.72,.014,.3,.31,hsl(R.uniform(0,360),R.uniform(10,55),R.uniform(25,75)),'D')) for j in range(56)]; [ (box(x+.12+k*.86,1.02,.2,.10,'#f4eedc','D',.2,.01),text(s,x+.22+k*.86,1.045,.06,'#2a1a14',.18,'b','D','CENTER',.18)) for k,s in enumerate(['JAZZ','SOUL','ROCK'])]
    if i==13: counter(.7,6.6,'#0b6a60','#e7ece8','P'); till(5.6,.98); [put('box',1.4+k*.5,.2,.98+q*.06,.36,.28,.055,R.choice(['#f4f1ea','#c9d3dc','#e9d9d0']),'C') for k in range(3) for q in range(4)]; put('ball',3.6,.2,.98,.10,.10,.07,'#c9a24a','S')
    if i==14:
        counter(.7,6.6,'#d9e0e4','#eef2f4','K',.55,False)
        def ph(a,b,z,t):
            x=a+.1
            while x<b: put('box',x,.2,z+.06,.085,.015,.17,'#101214','K',0,0,-.3); put('box',x,.19,z+.07,.075,.006,.15,hsl(R.uniform(180,320),60,45),'G',0,0,-.3); x+=.19
        case(.7,6.6,.55,1.0,ph); till(5.8,1.0)
    if i==15: gondola(.75,3.2,['box','bag','jar'],[(hsl(h,45,42),'#f4efe2',hsl(h+140,45,45)) for h in range(0,360,30)],'#f4f2ec'); [ (box(4.0+k*.9,.15,.8,.55,c,'P',.6,.6),[put('ball',4.12+k*.9+R.uniform(0,.56),.15+R.uniform(0,.3),.64+R.uniform(0,.10),.20,.18,.16,hsl(R.uniform(0,360),60,55),'P') for q in range(16)],box(4.12+k*.9,.28,.56,.26,'#fff36b','D',0,.01),text('2 for 99¢',4.40+k*.9,.37,.11,'#c2185b',-.02,'b','D','CENTER',.5)) for k,c in enumerate(['#1f6fb0','#d3207a','#2f8a5a'])]
    if i%3==1: neon('OPEN',5.55 if i!=10 else 3.75,1.50)
def light(n,x,y,z,sx,sy,e,rx=0):
    l=bpy.data.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; o=bpy.data.objects.new(n,l); o.location=(x,y,z); o.rotation_euler=(rx,0,0); S.collection.objects.link(o); return o
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; co.rotation_euler=(math.pi/2,0,0); cam.clip_end=40
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.9,.93,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.20
light('top',W/2,-1.5,3.2,W,.7,150,-.35); light('fill',W/2,-5,2.2,6,3,62,math.radians(80))
for i in WHICH:
    for k,fn,h,px in(('b',B,2.9,(1024,408)),('f',F,1.9,(1024,266))):
        R.seed(i*7+(k=='f')+3); fn(i); co.location=(W/2,-12,h/2); cam.ortho_scale=W; S.render.resolution_x,S.render.resolution_y=px; S.render.film_transparent=k=='f'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA' if k=='f' else 'RGB'; S.render.filepath=f'{OUT}/{k}{i:02d}.png'
        n=len(objs); os.environ.get('DRY') or bpy.ops.render.render(write_still=True); print('SHOP',i,k,n,flush=True)
        for o in objs: bpy.data.objects.remove(o)
        objs.clear()
