"""The corner deli you can run into: one real room that replaces the picture behind the glass at some shops.
The light is worked out here (panels, shadows and one bounce) and stored in the corner colours, so the game draws it for almost nothing.
Same frame as the 8 m buildings: x out to the street, y along the street 0..8, z up. Run: Blender -b --factory-startup --python blender/deli.py"""
import bpy, os, math, random, time
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R=random.Random(11); T0=time.time()
F=[]; SM={} # (points, colour, uv or None, group, glow); SM: rounded things keep their own corner normals
def quad(p,c,uv=None,g='room',e=0,sm=None):
    if sm: SM[len(F)]=[V(q).normalized() for q in sm]
    F.append(([V(q) for q in p],c,uv,g,e))
GRID=set(); FLAT=set() # FLAT: things stuck on a wall, which must not shade it
def grid(o,u,v,nu,nv,c,g='room'):
    o,u,v=V(o),V(u),V(v)
    for i in range(nu):
        for j in range(nv):
            k=c(i,j) if callable(c) else c; GRID.add(len(F)); quad([o+u*i/nu+v*j/nv,o+u*(i+1)/nu+v*j/nv,o+u*(i+1)/nu+v*(j+1)/nv,o+u*i/nu+v*(j+1)/nv],k,None,g)
def cell(n,w=1,h=1): u=(n%8)/8; v=1-(n//8)/8; a=.003; return[(u+a,v-h/8+a),(u+w/8-a,v-h/8+a),(u+w/8-a,v-a),(u+a,v-a)]
def box(x0,y0,z0,x1,y1,z1,c,skip='',lab=None,g='room',e=0):
    S={'+x':[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],'-x':[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],'+y':[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],'-y':[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],'+z':[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],'-z':[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)]}
    for k,p in S.items():
        if k in skip: continue
        if lab and k==lab[0]: quad(p,(1,1,1),cell(lab[1]),'label',e)
        else: quad(p,c,None,g,e)
def cyl(x,y,z,r,h,c,n=8,r2=None,top=True,g='room'):
    r2=r if r2 is None else r2; P=[(math.cos(i*2*math.pi/n),math.sin(i*2*math.pi/n)) for i in range(n)]
    for i in range(n): a,b=P[i],P[(i+1)%n]; quad([(x+a[0]*r,y+a[1]*r,z),(x+b[0]*r,y+b[1]*r,z),(x+b[0]*r2,y+b[1]*r2,z+h),(x+a[0]*r2,y+a[1]*r2,z+h)],c,None,g,0,[(a[0],a[1],0),(b[0],b[1],0),(b[0],b[1],0),(a[0],a[1],0)])
    if top:
        for i in range(0,n-2,2): quad([(x+P[0][0]*r2,y+P[0][1]*r2,z+h)]+[(x+P[k%n][0]*r2,y+P[k%n][1]*r2,z+h) for k in(i+1,i+2,min(i+3,n))][:3],c,None,g)
def blob(c,s,col,n=10,m=7,rot=0): # a smooth ellipsoid
    C,S_=math.cos(rot),math.sin(rot)
    def P(i,j): a=i*2*math.pi/n; b=-math.pi/2+j*math.pi/m; x,y,z=math.cos(a)*math.cos(b)*s[0],math.sin(a)*math.cos(b)*s[1],math.sin(b)*s[2]; return(c[0]+x*C-y*S_,c[1]+x*S_+y*C,c[2]+z)
    for i in range(n):
        for j in range(m):
            k=col(i,j) if callable(col) else col; q=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)]; N=[((v[0]-c[0])/s[0]**2,(v[1]-c[1])/s[1]**2,(v[2]-c[2])/s[2]**2) for v in q]; quad(q,k,None,'room',0,N)
Z0,Z1,XB,Y0,Y1=.17,3.25,-7.9,.2,7.8
STEEL=(.42,.43,.45); DARK=(.035,.036,.04); WHITE=(.72,.71,.67); WOODC=(.30,.17,.085)
tile=lambda i,j:(.50,.485,.45) if (i//2+j//2)%2 else (.20,.055,.045)
grid((XB,Y0,Z0),(-XB+.05,0,0),(0,Y1-Y0,0),32,30,tile)
grid((XB,Y1,Z1),(-XB-.1,0,0),(0,Y0-Y1,0),26,25,(.66,.66,.64)) # ceiling
def wallc(i,j): return (.52,.50,.40) if j>4 else (.10,.24,.20)
grid((XB,Y0,Z0),(0,0,Z1-Z0),(-XB-.1,0,0),1,1,(.5,.5,.4)) if 0 else None
grid((-.1,Y0,Z0),(XB+.1,0,0),(0,0,Z1-Z0),26,12,wallc)
grid((XB,Y1,Z0),(-XB-.1,0,0),(0,0,Z1-Z0),26,12,wallc)
grid((XB,Y0,Z0),(0,Y1-Y0,0),(0,0,Z1-Z0),25,12,wallc)
# inside of the street wall, above and beside the glass
grid((-.1,Y1,2.95),(0,Y0-Y1,0),(0,0,.3),14,1,(.5,.48,.4))
# ---- storefront: low tiled wall, black frame, a doorway two metres wide that stands open
FR=(.03,.032,.035)
D0,D1=3.05,5.05
for a,b in((Y0,D0),(D1,Y1)):
    box(-.16,a,.0,.06,b,.52,(.11,.20,.17)); box(-.20,a,.52,.10,b,.57,STEEL); box(-.10,a,2.92,.02,b,3.44,FR)
    n=2; 
    for i in range(n+1): y=a+(b-a)*i/n; y=min(max(y,a+.035),b-.035); box(-.10,y-.035,.57,.02,y+.035,2.92,FR)
    quad([(-.03,a,.57),(-.03,b,.57),(-.03,b,2.92),(-.03,a,2.92)],(1,1,1),None,'glass')
box(-.10,D0,2.62,.02,D1,2.70,FR); box(-.10,D0,3.36,.02,D1,3.44,FR); quad([(-.03,D0,2.7),(-.03,D1,2.7),(-.03,D1,3.36),(-.03,D0,3.36)],(1,1,1),None,'glass')
box(-1.05,D0-.05,.19,-.12,D0,2.6,FR,skip='+y-y'); quad([(-1.03,D0-.02,.25),(-.14,D0-.02,.25),(-.14,D0-.02,2.55),(-1.03,D0-.02,2.55)],(1,1,1),None,'glass') # the door, swung in
quad([(-1.9,D0+.15,Z0+.012),(-.25,D0+.15,Z0+.012),(-.25,D1-.15,Z0+.012),(-1.9,D1-.15,Z0+.012)],(.03,.032,.036)) # mat
quad([(.005,1.05,1.95),(.005,2.55,1.95),(.005,2.55,2.45),(.005,1.05,2.45)],(1,1,1),cell(48,3,1),'label',2.6) # OPEN
quad([(.005,5.5,1.15),(.005,6.35,1.15),(.005,6.35,2.0),(.005,5.5,2.0)],(1,1,1),cell(51,2,1),'label',.5) # COME IN
# ---- lights
LAMPS=[]
for x in(-1.5,-3.9,-6.2):
    for y in(2.0,5.6): quad([(x-.3,y+.75,Z1-.03),(x+.3,y+.75,Z1-.03),(x+.3,y-.75,Z1-.03),(x-.3,y-.75,Z1-.03)],(1,1,1),None,'room',1.6); box(x-.34,y-.79,Z1-.05,x+.34,y+.79,Z1-.005,WHITE,skip='-z'); LAMPS.append((x,y))
# ---- goods
COL=[(.62,.05,.04),(.75,.42,.03),(.05,.18,.45),(.05,.33,.13),(.68,.64,.55),(.45,.05,.25),(.80,.70,.12),(.10,.10,.12),(.35,.62,.70)]
def shelf(x0,x1,y,dy,tiers,face): # goods along x, facing +y or -y. y is the back
    f=1 if face=='+y' else -1; top=tiers[-1][0]+tiers[-1][1]
    yy=lambda a,b:(min(y+f*a,y+f*b),max(y+f*a,y+f*b))
    a,b=yy(0,.02); box(x0,a,Z0,x1,b,top,(.40,.38,.33))
    a,b=yy(0,dy)
    for x in(x0-.03,x1): box(x,a,Z0,x+.03,b,top,(.40,.38,.33))
    for z,h in tiers:
        box(x0,a,z-.03,x1,b,z,(.50,.48,.42)); c,d=yy(dy,dy+.012); box(x0,c,z-.045,x1,d,z+.012,(.75,.70,.15) if R.random()<.35 else (.65,.05,.05)); x=x0+.02
        while x<x1-.14:
            w=R.choice((.10,.13,.17,.21)); hh=min(h-.06,R.uniform(.15,.31)); lab=R.randrange(48); col=R.choice(COL); n=max(1,int(.36/w) if w<.15 else R.choice((1,2)))
            for _ in range(n):
                if x+w>x1-.02: break
                if R.random()<.07: x+=w; continue
                c,d=yy(.05,dy-.03-R.random()*.05)
                if w<.12: cyl(x+w/2,(d if f>0 else c)-f*w*.5,z+.003,w*.44,min(hh,.17),col,8)
                else: box(x+.006,c,z+.003,x+w-.006,d,z+hh,col,skip='-z'+('-y' if f>0 else '+y'),lab=(face,lab))
                x+=w
shelf(-6.7,-1.3,Y0,.42,[(.27,.40),(.67,.36),(1.03,.36),(1.39,.36),(1.75,.36)],'+y')
shelf(-5.9,-3.0,2.66,.42,[(.27,.40),(.67,.36),(1.03,.38)],'+y'); shelf(-5.9,-3.0,2.62,.42,[(.27,.40),(.67,.36),(1.03,.38)],'-y')
box(-5.93,2.2,1.41,-2.97,3.08,1.44,(.5,.48,.42))
box(-2.96,2.3,Z0,-2.62,2.98,.62,(.35,.2,.1)) # end of the aisle: crates of fruit
for i in range(26): blob((-2.70-R.random()*.2,2.38+(i%7)*.085,.65+R.random()*.04+(i//14)*.05),(.042,.042,.040),(.80,.30,.03) if i%7<4 else (.55,.60,.08),6,4)
# drinks coolers along the back, each door lit from inside
for k in range(5):
    y0=.95+k*1.26; y1=y0+1.22; box(XB+.02,y0,Z0,XB+.72,y0+.04,2.22,DARK); box(XB+.02,y1-.04,Z0,XB+.72,y1,2.22,DARK); box(XB+.02,y0,2.12,XB+.72,y1,2.30,DARK); box(XB+.02,y0,Z0,XB+.72,y1,.30,DARK)
    quad([(XB+.05,y0,.3),(XB+.05,y1,.3),(XB+.05,y1,2.12),(XB+.05,y0,2.12)],(.75,.78,.8)); quad([(XB+.66,y0+.05,.32),(XB+.66,y0+.09,.32),(XB+.66,y0+.09,2.1),(XB+.66,y0+.05,2.1)][::-1],(1,1,1),None,'room',5.5); quad([(XB+.66,y1-.09,.32),(XB+.66,y1-.05,.32),(XB+.66,y1-.05,2.1),(XB+.66,y1-.09,2.1)][::-1],(1,1,1),None,'room',5.5)
    for a in(y0+.03,y1-.06): box(XB+.70,a,.30,XB+.73,a+.03,2.12,STEEL)
    box(XB+.73,y1-.14,1.0,XB+.77,y1-.11,1.5,STEEL); quad([(XB+.72,y0+.04,.3),(XB+.72,y1-.04,.3),(XB+.72,y1-.04,2.12),(XB+.72,y0+.04,2.12)],(1,1,1),None,'glass')
    for t in range(4):
        z=.36+t*.44; box(XB+.08,y0+.05,z-.02,XB+.62,y1-.05,z,(.6,.62,.64)); y=y0+.13
        while y<y1-.12:
            col=R.choice(COL); 
            for _ in range(R.choice((2,3,4))):
                if y>y1-.12: break
                r=.040; cyl(XB+.52,y,z,r,.19,col,8,top=False); cyl(XB+.52,y,z+.19,r,.05,col,8,.016,False); cyl(XB+.52,y,z+.24,.018,.03,WHITE,6); y+=.092
# counter with the till, coffee, snacks, and the cat
CX0,CX1,CY0,CY1=-4.7,-1.25,5.95,6.6
grid((CX0,CY0,Z0),(CX1-CX0,0,0),(0,0,.87),14,3,(.13,.24,.20)); grid((CX1,CY0,Z0),(0,CY1-CY0,0),(0,0,.87),3,3,(.13,.24,.20)); grid((CX0,CY1,Z0),(0,CY0-CY1,0),(0,0,.87),3,3,(.13,.24,.20)); box(CX0-.05,CY0-.06,1.04,CX1+.05,CY1+.05,1.09,(.55,.53,.48))
x=CX1-.2
for t in range(3): # sweets in front
    z=.42+t*.2; box(-3.3,CY0-.24+t*.05,z-.015,-1.5,CY0-.01,z,STEEL); x=-3.28
    while x<-1.6: box(x,CY0-.22+t*.05,z,x+.1,CY0-.06,z+.12,R.choice(COL),skip='-z+y',lab=('-y',R.randrange(48))); x+=.112
box(-2.75,6.15,1.09,-2.32,6.5,1.24,DARK); quad([(-2.72,6.17,1.26),(-2.35,6.17,1.26),(-2.35,6.32,1.5),(-2.72,6.32,1.5)],(.05,.06,.07)); box(-2.73,6.33,1.24,-2.34,6.36,1.52,DARK); quad([(-2.34,6.365,1.27),(-2.73,6.365,1.27),(-2.73,6.365,1.5),(-2.34,6.365,1.5)],(.2,.6,.7),None,'room',1.6)
for i in range(2): x=-1.95+i*.33; box(x,6.2,1.09,x+.28,6.52,1.62,(.12,.12,.13)); cyl(x+.14,6.28,1.12,.075,.17,(.09,.035,.015),10); box(x+.03,6.17,1.52,x+.25,6.2,1.58,STEEL)
for i in range(3): cyl(-1.42,6.12+i*.10,1.09,.04,.16+.03*i,WHITE,8)
box(-4.55,6.05,1.09,-4.15,6.45,1.11,STEEL)
for i in range(9): blob((-4.45+(i%3)*.1,6.12+(i//3)*.12,1.15),(.055,.045,.035),(.50,.27,.09),7,4) # rolls
GI=lambda i,j:(.60,.25,.06) if (i%5)>1 or j<3 else (.47,.175,.04) # an orange cat, asleep with one eye on the door
blob((-3.42,6.22,1.185),(.20,.125,.105),GI,24,14,.15); blob((-3.21,6.16,1.24),(.075,.07,.065),(.60,.25,.06),16,11); blob((-3.145,6.155,1.225),(.03,.034,.026),(.78,.66,.5),8,5)
for s in(-1,1): quad([(-3.20,6.16+s*.055,1.285),(-3.215,6.16+s*.02,1.295),(-3.215,6.16+s*.052,1.355),(-3.215,6.16+s*.052,1.355)],(.55,.2,.05)); quad([(-3.215,6.16+s*.02,1.295),(-3.20,6.16+s*.055,1.285),(-3.215,6.16+s*.052,1.355),(-3.215,6.16+s*.052,1.355)],(.45,.2,.12)); blob((-3.146,6.16+s*.032,1.252),(.008,.012,.007),(.02,.02,.01),6,4)
for i in range(26): a=2.7+i*.097; blob((-3.42+.235*math.cos(a),6.21-.165*math.sin(a),1.112),(.032,.032,.026),(.47,.175,.04) if i%5<2 else (.60,.25,.06),8,6)
shelf(-4.7,-1.3,Y1,.30,[(1.15,.36),(1.51,.36),(1.87,.36)],'-y')
f0=len(F); quad([(-4.2,Y1-.03,2.42),(-1.7,Y1-.03,2.42),(-1.7,Y1-.03,2.98),(-4.2,Y1-.03,2.98)],(1,1,1),cell(56,8,1),'label',.55) # menu
# what makes it somebody's shop: ceiling grid, tile lines, a clock, posters, hanging signs, mop and bucket, milk crates, a fan
for i in range(1,13): x=XB+i*.61; box(x-.012,Y0,Z1-.012,x+.012,Y1,Z1-.004,(.42,.42,.40),skip='+z')
for i in range(1,13): y=Y0+i*.61; box(XB,y-.012,Z1-.012,-.1,y+.012,Z1-.004,(.42,.42,.40),skip='+z')
for y,s in((Y0+.012,1),(Y1-.012,-1)): box(XB,min(y,y-s*.012),1.40,-.12,max(y,y-s*.012),1.46,(.60,.56,.42))
cyl(-5.6,Y1-.06,2.55,.0,.0,WHITE,3) if 0 else None
for r,c,d in((.20,(.03,.03,.03),.0),(.18,(.80,.79,.74),.012)):
    P=[(-5.55+r*math.cos(a*math.pi/12),Y1-.02-d,2.55+r*math.sin(a*math.pi/12)) for a in range(24)]
    for a in range(24): quad([(-5.55,Y1-.02-d,2.55),P[a],P[(a+1)%24],P[(a+1)%24]][::-1] if 0 else [P[a],P[(a+1)%24],(-5.55,Y1-.02-d,2.55)],c)
box(-5.56,Y1-.045,2.55,-5.54,Y1-.035,2.69,DARK); box(-5.65,Y1-.045,2.54,-5.55,Y1-.035,2.56,DARK)
for i,(x,z,w) in enumerate(((-6.6,1.75,.5),(-5.9,1.6,.42),(-6.55,2.35,.5),(-5.05,1.75,.4))): quad([(x,Y1-.02,z),(x+w,Y1-.02,z),(x+w,Y1-.02,z+w*1.25),(x,Y1-.02,z+w*1.25)],(1,1,1),cell(5+i*9),'label')
for i,(x,z,w) in enumerate(((-7.0,2.35,.6),(-5.6,2.35,.6),(-4.2,2.35,.6),(-2.8,2.35,.6),(-.95,1.6,.5))): quad([(x+w,Y0+.02,z),(x,Y0+.02,z),(x,Y0+.02,z+w*1.1),(x+w,Y0+.02,z+w*1.1)],(1,1,1),cell((3+i*11)%48),'label')
FLAT|=set(range(f0,len(F)))
for x in(-3.2,-5.4): # signs over the aisle
    box(x-.02,1.0,2.55,x+.02,1.9,2.85,(.07,.22,.16)); [box(x-.004,y,2.85,x+.004,y+.008,Z1,STEEL) for y in(1.1,1.8)]
for i,c in enumerate(((.05,.16,.42),(.45,.05,.04),(.05,.16,.42))): z=Z0+i*.29; [box(-6.98,7.32,z+k*.09,-6.62,7.70,z+k*.09+.06,c) for k in range(3)]; box(-6.95,7.35,z,-6.65,7.67,z+.24,tuple(v*.5 for v in c))
cyl(-.55,7.35,Z0,.15,.30,(.70,.52,.05),12,.18,False); box(-.60,7.33,Z0+.02,-.57,7.36,1.55,(.45,.30,.14))
cyl(-3.05,4.35,2.98,.09,.27,(.5,.46,.36),12); [quad([(-3.05+.10*math.cos(a)-.06*math.sin(a),4.35+.10*math.sin(a)+.06*math.cos(a),3.0),(-3.05+.62*math.cos(a)-.08*math.sin(a),4.35+.62*math.sin(a)+.08*math.cos(a),3.0),(-3.05+.62*math.cos(a)+.08*math.sin(a),4.35+.62*math.sin(a)-.08*math.cos(a),3.0),(-3.05+.10*math.cos(a)+.06*math.sin(a),4.35+.10*math.sin(a)-.06*math.cos(a),3.0)][::-1],WOODC) for a in(.4,1.65,2.9,4.17,5.43)]
# the television over the coolers, tipped down a little
tc,tw,th=(XB+.62,4.1,2.74),.62,.36; nx=.10
box(XB+.40,tc[1]-tw-.04,tc[2]-th-.04,XB+.58,tc[1]+tw+.04,tc[2]+th+.03,DARK); quad([(tc[0],tc[1]-tw,tc[2]-th),(tc[0],tc[1]+tw,tc[2]-th),(tc[0]+nx*0,tc[1]+tw,tc[2]+th),(tc[0]+nx*0,tc[1]-tw,tc[2]+th)],(1,1,1),[(0,0),(1,0),(1,1),(0,1)],'tv',1.5)
# ---- light: two passes over every corner
S=[f for i,f in enumerate(F) if f[3]!='glass' and i not in FLAT]; vs=[];ix=[]
for p,*_ in S: n=len(vs); vs+=p; ix.append(tuple(range(n,n+len(p))))
bvh=BVHTree.FromPolygons(vs,ix); NM=[]
for p,*_ in F:
    n=(p[1]-p[0]).cross(p[2]-p[0]); n=n if n.length>1e-9 else (p[2]-p[0]).cross(p[3]-p[0]) if len(p)>3 else V((0,0,1)); NM.append(n.normalized())
HAL=[]
for i in range(96): u=(i+.5)/96; a=i*2.39996; r=math.sqrt(u); HAL.append((r*math.cos(a),r*math.sin(a),math.sqrt(1-u)))
SKY=(.55,.62,.75)
def direct(p,n,k=1):
    e=0
    for x,y in LAMPS:
        for q in((-.45,.0,.45) if k else(0,)):
            t=V((x,y+q,Z1-.07)); d=t-p; l=d.length; d/=l; c=d.dot(n)
            if c>0 and d.z>0 and bvh.ray_cast(p+n*.004,d,l-.03)[0] is None: e+=c*d.z/(l*l)*13.*.9/(3 if k else 1)/math.pi
    return e
SN=[NM[i] for i,f in enumerate(F) if f[3]!='glass' and i not in FLAT]; FD=[direct(sum(f[0],V())/len(f[0]),SN[i],0) for i,f in enumerate(S)]
def bounce(p,n,rot):
    t=n.orthogonal().normalized(); b=n.cross(t); C,Q=math.cos(rot),math.sin(rot); s=[0,0,0]
    for x,y,z in HAL:
        d=t*(x*C-y*Q)+b*(x*Q+y*C)+n*z; h=bvh.ray_cast(p+n*.004,d)
        if h[0] is None:
            if d.x>0:
                for k in range(3): s[k]+=SKY[k]
            continue
        f=S[h[2]]; c=(.35,.35,.35) if f[3]=='label' else f[1]
        if f[4] and f[4]>1.5 and h[0].z>3: continue # the panels are counted in direct()
        for k in range(3): s[k]+=c[k]*(FD[h[2]]+.10)+(f[4]*c[k] if f[4] else 0)
    return[v/len(HAL) for v in s]
MX=3.0; out={}; memo={}
for i,(p,c,uv,g,e) in enumerate(F):
    n=NM[i]; o=out.setdefault(g,([],[],[],[])); b0=len(o[0]); ctr=sum(p,V())/len(p); cs=[]
    big=(p[0]-p[2]).length>.09
    for q in p:
        if g=='glass': cs.append((1,1,1)); continue
        if e: cs.append(tuple(min(1,(e*(c[k])) /MX) for k in range(3))); continue
        m_=SM.get(i); n=m_[p.index(q)] if m_ else NM[i]; at=q if i in GRID else q.lerp(ctr,.12) if big or m_ else ctr; key=(round(at.x,3),round(at.y,3),round(at.z,3),round(n.x,2),round(n.y,2),round(n.z,2)); L=memo.get(key)
        if L is None: dd=direct(at,n); bb=bounce(at,n,0.); L=memo[key]=[dd+v for v in bb]
        cs.append(tuple(min(1,c[k]*L[k]/MX) for k in range(3)))
    o[0].extend(p); o[1].append(tuple(range(b0,b0+len(p)))); o[2].extend(cs); o[3].extend(uv or [(0,0)]*len(p))
print('LIT %.1fs corners %d'%(time.time()-T0,len(memo)))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
par=bpy.data.objects.new('deli',None); bpy.context.scene.collection.objects.link(par); tr=0
for g,(vv,ff,cc,uu) in out.items():
    me=bpy.data.meshes.new(g); me.from_pydata([tuple(v) for v in vv],[],ff); ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ul=me.uv_layers.new(name='UVMap')
    for i,c in enumerate(cc): ca.data[i].color=(*c,1)
    for l in me.loops: ul.data[l.index].uv=uu[l.vertex_index]
    me.color_attributes.active_color=ca; m=bpy.data.materials.new('deli_'+g); me.materials.append(m); o=bpy.data.objects.new('deli_'+g,me); o.parent=par; bpy.context.scene.collection.objects.link(o); tr+=sum(len(f)-2 for f in ff)
p=ROOT+'/game/assets/deli.glb'; bpy.ops.export_scene.gltf(filepath=p,export_format='GLB',export_yup=True,export_normals=False,export_animations=False,export_vertex_color='ACTIVE')
print('EXPORTED',os.path.getsize(p),'tris',tr,'%.1fs'%(time.time()-T0))
