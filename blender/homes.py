"""The homes and offices behind the upstairs windows: twelve back walls (4.2 x 2.9 m) and eight things that stand on a windowsill (0.8 x 0.8 m, see-through background).
People in the street look up at these, so the tops of the rooms carry the detail. Uses the shapes and materials of shops.py.
Run: Blender -b --factory-startup --python blender/homes.py -- <out folder> [r0 r1 .. s0 s1 ..]   then: python3 tools/pack_homes.py <out folder> <people a.jpg> <people b.jpg>"""
import sys, os
_a=sys.argv[sys.argv.index('--')+1:]; PICK=_a[1:]; sys.argv=sys.argv[:sys.argv.index('--')+1]+_a[:1]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'shops.py')).read().split('\ndef B(')[0])
RW=4.2; RH=2.9
def room(c,trim='#e9e4d8',low=None):
    box(-.3,-.2,RW+.6,3.4,c,'D',.05,.05); box(-.3,0,RW+.6,.14,trim,'P',0,.03); box(-.3,RH-.10,RW+.6,.12,trim,'P',0,.07)
    if low: box(-.3,.14,RW+.6,.95,low,'D',0,.015); box(-.3,1.07,RW+.6,.05,trim,'P',0,.03)
def frame(x,z,w,h,art,c='#2a211a',mat='#f1ede2'):
    box(x-w/2,z-h/2,w,h,c,'K',0,.05); box(x-w/2+.025,z-h/2+.025,w-.05,h-.05,mat,'D',-.05,.004); a,b=w*.68,h*.68; k=R.random()
    box(x-a/2,z-b/2,a,b,art[0],'D',-.054,.004)
    if len(art)>1: box(x-a/2,z-b/2,a,b*(.3+.25*k),art[1],'D',-.058,.003)
    if len(art)>2: put('ball',x+a*(k-.5)*.5,-.062,z+b*.12,b*.34,.006,b*.34,art[2],'D')
def door(x,c='#efeade',h=2.08): box(x-.08,0,1.02,h+.08,'#f6f2e8','P',0,.05); box(x,0,.86,h,c,'P',-.02,.05); [box(x+.10+a*.36,b,.30,d,'#dcd6c8' if c[1]=='e' else c,'P',-.07,.012) for a in(0,1) for b,d in((.18,.62),(.98,.92))]; put('ball',x+.79,-.11,.98,.06,.06,.06,'#c9a24a','S')
def books(x0,x1,z,hh,y=-.16):
    x=x0+.01
    while x<x1-.03:
        w=R.uniform(.022,.05); h=hh*R.uniform(.62,.92)
        if R.random()<.90: put('box',x+w/2,y,z,w*.94,.18,h,R.choice(['#6b1f1c','#1f3352','#2e4a35','#c9b98f','#8c3b2a','#d8cfb8','#a77b2f','#e6e0d0','#3a2b45','#24585a','#b9522f','#20242a']),'D',0,R.uniform(-.03,.03))
        x+=w
def case_(x,w,z,h,n,c='#6b4529',fill=.8):
    box(x,z,w,h,c,'W',0,.03); hh=h/n
    for a in(x-.02,x+w-.02): box(a,z,.04,h,c,'W',0,.30)
    for i in range(n+1): box(x,z+i*hh-.015,w,.03,c,'W',0,.30)
    for i in range(n):
        a=x+.03; e=x+w-.03
        while a<e-.1:
            l=min(e-a,R.uniform(.3,.7)); 
            if R.random()<fill: books(a,a+l,z+i*hh+.016,hh-.04)
            else: k=R.random(); (put('jar',a+l/2,-.16,z+i*hh+.016,.13,.13,min(.22,hh*.7),R.choice(['#7fa8b0','#c9853a','#e9e2d2']),'K') if k<.5 else plant(a+l/2,-.16,z+i*hh,min(.34,hh*.95),'green'))
            a+=l+.02
def glow(x,y,z,s,c='#ffd9a0'): put('lamp',x,y,z,s,s,s*.72,c,'G')
def bulbs(x0,x1,z,sag,n,cols=('#ffd890',)):
    for i in range(n+1): t=i/n; put('ball',x0+(x1-x0)*t,-.05,z-sag*4*t*(1-t),.045,.045,.06,cols[i%len(cols)],'G')
def seat(x,w,c,z=.42): box(x,.12,w,z-.05,c,'C',-.12,.85); box(x,z,w,.50,c,'C',-.06,.28); [box(x+a,.12,.20,.62,c,'C',-.1,.88) for a in(-.12,w-.08)]; [put('ball',x+.12+k*(w-.5)+.15,-.42,z+.02,.42,.2,.40,q,'C') for k,q in enumerate(['#c9a24a','#7a8f7a'])]
def screen(x,z,w,h,pic): box(x,z,w,h,'#07090c','K',0,.06); box(x+.02,z+.02,w-.04,h-.04,pic[0],'G',-.064,.004); [put('ball',x+w*a,-.07,z+h*b,h*r,.006,h*r,c,'G') for a,b,r,c in pic[1]]; box(x+.02,z+.02,w-.04,h*.16,'#a3151b','G',-.069,.004); text('BREAKING NEWS',x+.05,z+h*.06,h*.10,'#ffffff',-.078,'n')
SKY=('#12264a',[(.34,.40,.40,'#3f6fa4'),(.62,.42,.50,'#7a4a34')])
def B_(i):
    if i==0: room('#b9a88a'); case_(.10,1.05,0,2.35,6); frame(2.45,1.88,1.25,.85,['#7fa0a8','#c9a36a','#e8dcc0']); frame(3.65,2.0,.42,.55,['#c9b8a0','#7a4a3a']); seat(1.6,1.75,'#5f7468'); put('cyl',3.85,-.35,0,.04,.04,1.62,'#3a2a1c','S'); glow(3.85,-.35,1.58,.46)
    if i==1:
        room('#d9d2b8'); [box(-.2+a*.115,1.02+b*.115,.11,.11,R.choice(['#f3f1ea','#ecebe2','#e4e6df']),'K',0,.02) for a in range(41) for b in range(5)]
        for k in range(4):
            if k==2: box(.2+k*.72,1.62,.68,.10,'#c9ccce','S',0,.45); box(.36+k*.72,1.7,.36,1.2,'#c9ccce','S',0,.3); continue
            box(.2+k*.72,1.66,.68,.80,'#4f7264','P',0,.34); box(.25+k*.72,1.71,.58,.70,'#5a8072','P',-.34,.02); put('ball',.78+k*.72,-.38,1.76,.035,.035,.035,'#c9a24a','S')
        box(.1,0,2.95,.9,'#4f7264','P',0,.6); box(.05,.9,3.0,.05,'#d8cfbf','K',0,.64); box(3.2,0,.85,1.88,'#e6e8e8','K',0,.7); box(3.24,1.28,.03,.4,'#9aa0a3','S',-.72,.03); [box(3.35+a,1.35+b,.14,.12,c,'D',-.705,.003) for a,b,c in((.1,.2,'#e3b22a'),(.35,.05,'#c9302a'),(.3,.3,'#7fb0d0'))]; put('cyl',3.62,-.02,2.32,.40,.40,.04,'#20242a','P',0,0,1.57); put('cyl',3.62,-.05,2.32,.34,.34,.03,'#ffffff','P',0,0,1.57); box(3.61,2.32,.018,.13,'#111','D',-.09,.004); box(3.52,2.31,.10,.018,'#111','D',-.09,.004); [put('bucket',.55+k*.25,-.3,.95,.13,.13,.15,c,'K') for k,c in enumerate(['#c9853a','#e9e2d2','#7a2a22'])]
    if i==2: room('#8d9aa6','#e6e6e2'); box(.75,.3,1.75,1.05,'#6b4529','W',0,.10); box(.7,.2,1.85,.42,'#e9e4da','C',-.1,1.0); [put('ball',1.15+k*.9,-.3,.55,.75,.3,.42,'#f6f3ec','C') for k in(0,1)]; bulbs(.1,3.0,2.62,.13,22); [frame(.95+k*.62,1.92,.46,.60,q) for k,q in enumerate([['#e0cdb8','#a8604a'],['#cfd8d4','#4a6a5a','#e8d9a0'],['#d8c8c8','#5a4a6a']])]; box(3.05,0,1.1,2.35,'#7a5638','W',0,.5); box(3.58,.1,.03,2.1,'#3a2618','D',-.5,.01); [box(3.52+a,1.1,.02,.22,'#c9a24a','S',-.5,.03) for a in(0,.13)]
    if i==3:
        room('#7fb0c4','#f4f1e8','#f0e4c4'); [put('ball',x,-.10,z,s,s,s,c,'P') for x,z,s,c in((.7,2.05,.42,'#3f78c0'),(1.3,2.35,.30,'#c9683a'),(1.75,1.95,.20,'#d9c07a'),(2.2,2.38,.36,'#5a9ac0'))]; put('thin',1.75,-.10,2.05,.40,.40,.12,'#e8d9a8','P'); [put('box',.1+k*.27,-.03,2.58-.10*math.sin(k/15*3.14),.19,.01,.19,hsl(k*47,60,58),'C',0,.785) for k in range(16)]
        box(2.75,0,1.35,.12,'#d99a5a','W',0,.9); [box(a,0,.07,2.0,'#d99a5a','W',-.8,.08) for a in(2.72,4.05)]; box(2.75,.45,1.35,.25,'#e8605a','C',0,.9); box(2.75,1.38,1.35,.25,'#5aa0d8','C',0,.9); box(2.75,1.58,1.35,.06,'#d99a5a','W',-.86,.04); put('ball',3.1,-.5,1.62,.26,.2,.28,'#a8713a','C'); put('ball',3.1,-.5,1.84,.20,.17,.18,'#a8713a','C'); frame(.7,1.42,.5,.4,['#101a3a','#2a5a3a','#5f8fc4'],'#e3b22a'); box(1.3,.12,1.1,.7,'#f4f1e8','P',0,.4)
    if i==4: room('#5a3a2a','#3a2418'); [case_(.05+k*1.38,1.34,0,2.72,7,'#4a2c1a',.92) for k in range(3)]; [put('box',1.92+a,-.52,1.15,.04,.04,2.5,'#8a5f38','W',0,0,.12) for a in(0,.42)]; [box(1.92,.3+q*.32,.42,.03,'#8a5f38','W',-.60+q*.035,.06) for q in range(7)]
    if i==5:
        room('#3f4a52','#23282c')
        for k,c in enumerate(['#b3542a','#1d1a1a','#c9a24a']): x=.6+k*.62; put('ball',x,-.10,1.42,.36,.08,.38,c,'K'); put('ball',x,-.10,1.66,.28,.08,.30,c,'K'); put('cyl',x,-.15,1.58,.10,.10,.01,'#0c0a08','D',0,0,1.57); box(x-.025,1.8,.05,.58,'#2a1a10','W',-.12,.03); box(x-.05,2.36,.10,.17,c,'K',-.11,.03)
        frame(2.75,1.95,.62,.85,['#c9302a','#1d1a1a','#f2d9a0'],'#0c0a08'); frame(3.55,2.02,.55,.75,['#e8c84a','#2a5a7a'],'#0c0a08'); box(.3,0,1.0,.62,'#15171a','D',0,.45); box(1.5,0,.75,.85,'#15171a','D',0,.45); [put('cyl',1.87,-.46,.2+q*.34,.24,.24,.02,'#3a3e42','D',0,0,1.57) for q in(0,1)]; case_(2.5,1.6,0,1.2,3,'#23282c',1); bulbs(.1,4.1,2.70,.08,26,('#ff9a5a','#ff5a7a','#7ab0ff'))
    if i==6: room('#9a4f42','#efe4cc','#e4d8bc'); [put('bowl',.55+a*.42,-.04,1.55+b*.40,.34,.34,.06,c,'K',0,0,1.57) for a in range(3) for b,c in((0,'#dfe6ea'),(1,'#5f82a8'),(2,'#f3efe4'))]; box(1.98,1.32,1.05,1.15,'#c9a24a','S',0,.05); box(2.05,1.39,.91,1.01,'#aebcc4','K',-.05,.01); box(1.85,0,1.4,.95,'#5b3a22','W',0,.45); [put('cyl',2.05+k*.9,-.2,.95,.05,.05,.32,'#e9dcc0','P') for k in(0,1)]; [put('ball',2.05+k*.9,-.2,1.27,.03,.03,.07,'#ffc060','G') for k in(0,1)]; frame(3.68,1.95,.55,.75,['#3a4a3a','#8a6a3a','#e0c8a0'],'#c9a24a')
    if i==7: room('#6f7f74'); screen(1.25,1.28,1.55,.90,SKY); box(.95,0,2.15,.5,'#4a3524','W',0,.42); [box(.25,1.45+k*.42,.72,.03,'#4a3524','W',0,.22) for k in range(3)]; [books(.27,.75,1.47+k*.42,.32,-.11) for k in range(2)]; plant(.6,-.12,2.31,.45,'green'); plant(3.62,-.4,.2,2.1,'green'); put('bucket',3.62,-.4,0,.42,.42,.40,'#c9c2b2','D')
    if i==8: room('#d4d8d8','#9aa3a8'); box(.45,1.05,2.3,1.35,'#b9bdc0','S',0,.04); box(.50,1.10,2.2,1.25,'#fbfcfc','K',-.04,.01); [text(s,.62+(k%2)*.95,2.12-(k//2)*.30,.13,c,-.055,'i') for k,(s,c) in enumerate([('Q4 plan','#1f4d8f'),('LEAVE','#c9302a'),('+18%','#2f6b3a'),('NOW','#c9302a'),('ideas','#1f4d8f')])]; [box(.7+k*.13,1.2,.09,.08+.06*((k*5)%7),'#5f8fc4','D',-.055,.003) for k in range(7)]; put('cyl',3.45,-.02,2.15,.42,.42,.04,'#20242a','P',0,0,1.57); put('cyl',3.45,-.05,2.15,.36,.36,.03,'#ffffff','P',0,0,1.57); box(3.44,2.15,.015,.14,'#111','D',-.09,.004); box(3.45,2.145,.10,.015,'#111','D',-.09,.004); plant(3.5,-.35,.3,1.3,'green')
    if i==9: room('#c4c9c6','#8a9296'); [[(box(.1+k*.62,.0+q*.45,.60,.43,'#9aa3a8','S',0,.5),box(.32+k*.62,.28+q*.45,.16,.03,'#5a6266','S',-.5,.02)) for q in range(3)] for k in range(3)]; [box(.12+k*.40,1.40,.34,.30,R.choice(['#c9a878','#b8966a','#e9e6dc']),'D',-.05,.35) for k in range(4)]; [box(2.2,1.45+q*.45,1.85,.03,'#6a7276','S',0,.3) for q in range(3)]; [put('box',2.28+k*.075,-.15,1.47+q*.45,.066,.24,.32,R.choice(['#1f4d8f','#20242a','#c9302a','#e9e6dc','#2f6b3a']),'P') for q in range(2) for k in range(23) if R.random()<.88]; frame(1.0,2.2,.9,.55,['#8fb0c4','#4a5a62'],'#20242a')
    if i==10: room('#3a444c','#20262a'); screen(.75,1.05,2.7,1.45,SKY); [box(-.2+k*.5,.14,.02,2.6,'#2c343a','D',0,.02) for k in range(10)]; box(.3,.70,3.6,.05,'#8a5f38','W',-.6,.6)
    if i==11: room('#dcd4c6','#b0a898'); [box(-.2+k*1.55,0,1.50,1.35,c,'C',-.3,.05) for k,c in enumerate(['#7a8f9a','#8a9a7a','#7a8f9a'])]; [(box(.2+k*1.35,1.38,.62,.38,'#101214','K',-.1,.04),box(.23+k*1.35,1.41,.56,.32,'#6fa8d8','G',-.145,.004)) for k in range(3)]; [(box(.1+k*.9,1.95+.06*(k%2),.55,.42,c,'D',0,.02),text(s,.375+k*.9,2.10+.06*(k%2),.12,'#ffffff',-.03,'b','D','CENTER',.5)) for k,(s,c) in enumerate([('SAFETY','#2f6b3a'),('TEAM','#1f4d8f'),('EXIT','#c9302a'),('9 TO 5','#c9853a')])]; plant(4.0,-.2,1.35,.7,'green')
def leaf(x,z,n,l,c,y=0,w=.09):
    for k in range(n): a=(k/(n-1)-.5)*2.5+R.uniform(-.12,.12); q=l*R.uniform(.7,1.05); put('ball',x+math.sin(a)*q*.52,y+R.uniform(-.05,.05),z+math.cos(a)*q*.30,w,.02,q*.8,R.choice(c),'P',0,a)
def S_(i):
    x=.4; G3=['#2f6b34','#3f8040','#245428','#5a9a4a']
    if i==0:  # a cat, sitting up and watching the street
        c='#3a3632'; put('ball',x,0,0,.24,.24,.32,c,'C'); put('ball',x,-.05,.14,.17,.17,.24,c,'C'); put('ball',x,-.07,.335,.150,.14,.130,c,'C'); [put('lamp',x+a,-.06,.430,.062,.03,.075,c,'C',0,a*2.2) for a in(-.045,.045)]; [put('cyl',x+a,-.12,0,.045,.045,.20,'#e9e2d6','C') for a in(-.045,.045)]; put('ball',x,-.13,.17,.09,.05,.13,'#e9e2d6','C'); put('ball',x,-.14,.35,.055,.03,.04,'#e9e2d6','C'); [(put('ball',x+a,-.135,.392,.030,.02,.030,'#d8c83a','K'),put('ball',x+a,-.146,.394,.010,.01,.026,'#0a0a08','K')) for a in(-.032,.032)]; put('ball',x,-.156,.374,.014,.01,.010,'#c97a7a','P'); [put('ball',x+.10+.045*k,.0,.0+.004*k,.07,.07,.06,c,'C') for k in range(5)]
    if i==1: put('bucket',x,0,0,.24,.24,.20,'#b8603a','D'); leaf(x,.18,17,.52,G3); leaf(x,.18,9,.36,G3,-.06)
    if i==2:
        put('bucket',.17,0,0,.17,.17,.14,'#e9e2d2','K'); [put('ball',.17+a,-.01,.10+b,.09,.09,h,'#4a7a4a','D',0,t) for a,b,h,t in((0,0,.34,0),(-.07,.10,.15,-.5),(.07,.14,.14,.5))]; put('bucket',.42,0,0,.16,.16,.13,'#4f7f94','K'); leaf(.42,.11,11,.22,['#6a9a6a','#8ab08a'],0,.05); put('bucket',.65,0,0,.15,.15,.12,'#d8b23a','K'); [(put('cyl',.65+a*.4,0,.1,.008,.008,.20+b,'#3f7a3f','P',0,a),put('ball',.65+a*.75,-.02,.30+b,.075,.05,.075,c,'P')) for a,b,c in((-.09,0,'#d8405a'),(0,.06,'#e8708a'),(.09,.01,'#d8405a'))]
    if i==3: put('ball',x,0,0,.20,.20,.24,'#2f6a70','K'); put('cyl',x,0,.22,.03,.03,.10,'#c9a24a','S'); put('lamp',x,0,.30,.40,.40,.28,'#ffd08a','G')
    if i==4: [(put('cyl',q,y,0,w,w,h,'#f3e8d0','P'),put('ball',q,y,h+.004,.032,.032,.085,'#ffb040','G')) for q,y,w,h in((.18,0,.075,.20),(.32,-.05,.07,.12),(.44,.02,.08,.27),(.58,-.04,.07,.16))]
    if i==5:
        [put('cyl',.36,0,.40,.022,.022,.44,'#8a5f38','W',0,math.pi+a) for a in(-.42,.42,.05)]; put('cyl',.20,0,.30,.075,.075,.52,'#e9e6dc','K',0,.80); put('cyl',.53,0,.612,.10,.10,.12,'#20242a','K',0,.80); put('cyl',.155,0,.255,.045,.045,.09,'#20242a','K',0,.80)
    if i==6: box(.03,.0,.74,.50,'#c9a270','D',0,.02); [text(s,.40,z,.17,c,-.03,'b','D','CENTER',.66) for s,z,c in(('STILL',.29,'#1c1a18'),('HERE',.08,'#a3151b'))]
    if i==7:
        box(.06,.10,.44,.58,'#fbf8ee','D',0,.01); put('ball',.21,-.02,.42,.20,.008,.20,'#3f78c0','D'); put('ball',.35,-.024,.32,.22,.008,.22,'#c9683a','D'); [put('box',.12+k*.07,-.02,.15,.05,.004,.05+.05*(k%3),'#5a5a6a','D') for k in range(5)]; text('hi',.38,.58,.08,'#c9302a',-.02,'i')
        put('ball',.62,-.08,0,.22,.18,.24,'#a8713a','C'); put('ball',.62,-.10,.20,.18,.16,.16,'#a8713a','C'); [put('ball',.62+a,-.09,.32,.07,.05,.07,'#a8713a','C') for a in(-.07,.07)]; put('ball',.62,-.17,.23,.08,.04,.06,'#d8b080','C'); [put('ball',.62+a,-.178,.285,.018,.012,.018,'#111','K') for a in(-.035,.035)]
def light(n,x,y,z,sx,sy,e,rx=0):
    l=bpy.data.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; o=bpy.data.objects.new(n,l); o.location=(x,y,z); o.rotation_euler=(rx,0,0); S.collection.objects.link(o); return o
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; co.rotation_euler=(math.pi/2,0,0); cam.clip_end=40
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.95,.88,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
L1=light('top',RW/2,-1.5,3.0,2.4,1.0,62,-.35); L2=light('fill',RW/2,-5,1.8,5,3,75,math.radians(85))
for t in PICK or [f'r{i}' for i in range(12)]+[f's{i}' for i in range(8)]:
    k,i=t[0],int(t[1:]); R.seed(i*11+(k=='s')+5); r=k=='r'; (B_ if r else S_)(i); wd,ht=(RW,RH) if r else (.8,.8); co.location=(wd/2,-12,ht/2); cam.ortho_scale=wd; L1.hide_render=not r; L2.data.energy=75 if r else 120
    S.render.resolution_x,S.render.resolution_y=(512,354) if r else (256,256); S.render.film_transparent=not r; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB' if r else 'RGBA'; S.render.filepath=f'{OUT}/{t}.png'; bpy.ops.render.render(write_still=True); print('HOME',t,len(objs),flush=True)
    for o in objs: bpy.data.objects.remove(o)
    objs.clear()
