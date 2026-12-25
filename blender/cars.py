"""Cars as one shaped shell: windows are inset into it with black trim, wheel arches are cut, seams follow the surface. Run by nyc.py."""
from mathutils import Matrix
def ease(k,y): # smooth curve through (y,value) keys
    ys=[q[0] for q in k]; vs=[q[1] for q in k]
    if y<=ys[0]: return vs[0]
    if y>=ys[-1]: return vs[-1]
    i=max(j for j in range(len(ys)) if ys[j]<=y); i=min(i,len(ys)-2); t=(y-ys[i])/(ys[i+1]-ys[i])
    m=lambda j:0 if j in(0,len(ys)-1) else ((vs[j+1]-vs[j-1])/(ys[j+1]-ys[j-1]) if (vs[j+1]-vs[j])*(vs[j]-vs[j-1])>0 else 0)
    h=ys[i+1]-ys[i]; a,b=m(i)*h,m(i+1)*h; return (2*t**3-3*t*t+1)*vs[i]+(t**3-2*t*t+t)*a+(-2*t**3+3*t*t)*vs[i+1]+(t**3-t*t)*b
def lathe(b,cx,y,z,s,prof,n,m): # around the x axis; prof: (offset outward, radius)
    for (a0,r0),(a1,r1) in zip(prof,prof[1:]):
        for i in range(n):
            t0,t1=2*math.pi*i/n,2*math.pi*(i+1)/n; p=[(cx+s*a,y+r*math.cos(t),z+r*math.sin(t)) for a,r,t in((a0,r0,t0),(a0,r0,t1),(a1,r1,t1),(a1,r1,t0))]; b.q(p if s>0 else p[::-1],m)
def car(name,wd,Y,top,sh,bot,wid,tw,glass,wheel,wr,seams,rake=.0,box=None,back=()):
    """keys along the car (back is -y): top line, shoulder line, bottom, width, width of the top; glass=(rear glass y0,y1, roof y0,y1, windscreen y0,y1, pillars)"""
    y0,y1=Y; st=sorted({round(v,3) for v in list(np.linspace(y0,y1,27))+[g for g in glass[:6] if g is not None]+[p+d for p in glass[6] for d in(-.035,.035)]+[y0+.03,y0+.09,y1-.03,y1-.09]})
    def sec(y):
        e=min(1,((y-y0)/.32)) if y<y0+.32 else min(1,((y1-y)/.42)) if y>y1-.42 else 1; e=1-(1-e)**2.4*.20
        w=wd*ease(wid,y)*e; zb=ease(bot,y); zs=ease(sh,y); zt=max(ease(top,y),zs+.012); f=ease(tw,y); k=min(1,(zt-zs)/.36); wt=w*(f*k+(1-k)*.90)
        h=[(w*.80,zb),(w*.955,zb+.03),(w*.99,zb+.14),(w*1.0,zb+(zs-zb)*.52),(w*.985,zs-.10),(w*.965,zs-.03),(w*.925,zs+.004)]
        h+=[(wt+(w*.915-wt)*.55,zs+(zt-zs)*.48),(wt,zt-.055*k-.004),(wt*.90,zt-.012*k),(wt*.5,zt+.012),(0,zt+.02)]
        return [(x,y,z) for x,z in h]+[(-x,y,z) for x,z in h[:-1][::-1]]
    S=[sec(y) for y in st]; n=len(S[0]); bm=bmesh.new(); vs=[[bm.verts.new(p) for p in r] for r in S]; ms={'paint':0,'glass':1,'iron':2,'rubber':3}
    gy0,gy1,ry0,ry1,wy0,wy1,pil=glass; sg=[];fg=[]
    for i in range(len(st)-1):
        ym=(st[i]+st[i+1])/2
        for j in range(n-1):
            f=bm.faces.new((vs[i][j],vs[i][j+1],vs[i+1][j+1],vs[i+1][j])); f.smooth=True; f.material_index=0; jj=j if j<n//2 else n-2-j
            if gy0 is not None and gy0+.03<ym<wy1-.12 and jj in(6,7) and not any(abs(ym-p)<.036 for p in pil) and ease(top,ym)-ease(sh,ym)>.13: sg.append(f)
            if jj in(8,9,10) and ((wy0<ym<wy1) or (gy0 is not None and gy0<ym<gy1)): fg.append(f)
        bm.faces.new((vs[i][0],vs[i+1][0],vs[i+1][-1],vs[i][-1])).material_index=2
    c0=bm.faces.new(vs[0][::-1]); c1=bm.faces.new(vs[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for grp in(sg,fg):
        for f in grp: f.material_index=1
        if grp:
            r=bmesh.ops.inset_region(bm,faces=grp,thickness=.022,depth=-.007,use_even_offset=True,use_boundary=True)
            for f in r['faces']: f.material_index=2; f.smooth=False
    me=bpy.data.meshes.new('shell'); bm.to_mesh(me); bm.free(); [me.materials.append(M[k]) for k in('carp_k','vang_k' if name=='van' else 'carg_k','iron','rubber')]; me.uv_layers.new(name='UVMap'); o=bpy.data.objects.new('shell',me); C.objects.link(o)
    cut=[]
    for y in wheel:
        for s in(-1,1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=28,radius=wr*1.17,depth=.34,location=(s*(wd-.10),y,wr*1.02),rotation=(0,math.pi/2,0)); c=bpy.context.object; c.data.materials.append(M['rubber']); cut.append(c)
    bpy.context.view_layer.objects.active=o
    for c in cut: d=o.modifiers.new('b','BOOLEAN'); d.object=c; d.operation='DIFFERENCE'; d.solver='EXACT'
    dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=m2; [bpy.data.objects.remove(c) for c in cut]
    m2.set_sharp_from_angle(angle=math.radians(38))
    d=B(); L=lambda y,j,o_=.004:(lambda p:(p[0]*(1+o_/wd),p[1],p[2]+(o_*.5 if j>6 else 0)))(sec(y)[j])
    for y in seams: # door gaps
        for s in(1,-1):
            for j in range(1,6): p=[L(y-.005,j),L(y+.005,j),L(y+.005,j+1),L(y-.005,j+1)]; p=[(q[0]*s,q[1],q[2]) for q in p]; d.q(p if s>0 else p[::-1],'iron')
    zb=lambda y:ease(bot,y); zs=lambda y:ease(sh,y); W=lambda y:sec(y)[3][0]
    for s in(1,-1):
        X=lambda a,b_:(min(s*a,s*b_),max(s*a,s*b_))
        for y in seams[1:]: x=L(y+.12,4)[0]; a,c=X(x-.006,x+.022); d.box(a,y+.07,zs(y)-.125,c,y+.24,zs(y)-.095,'chrome' if name!='van' else 'iron')
        if wy1: # mirror
            y=wy1-.30; a,c=X(W(y)*.90,W(y)+.05); d.box(a,y-.02,zs(y)+.03,c,y+.03,zs(y)+.06,'iron'); mx,mz=W(y)+.115,zs(y)+.105; mc=[[(s*(mx+math.copysign(abs(math.cos(t))**.6,math.cos(t))*.092*k),y+yy,mz+math.copysign(abs(math.sin(t))**.6,math.sin(t))*.062*k) for t in [i*math.pi/7 for i in range(15)]] for yy,k in((-.045,1.),(.010,1.),(.045,.90),(.072,.66),(.084,.30))]
            for k in range(4):
                for i in range(14): f_=[mc[k][i],mc[k][i+1],mc[k+1][i+1],mc[k+1][i]]; d.q(f_[::-1] if s>0 else f_,'carp_k')
            d.q(mc[4][:14][::-1] if s>0 else mc[4][:14],'carp_k'); g_=[(s*mx+(p[0]-s*mx)*.86,p[1]-.001,mz+(p[2]-mz)*.84) for p in mc[0][:14]]; d.q(mc[0][:14] if s>0 else mc[0][:14][::-1],'iron'); d.q(g_ if s>0 else g_[::-1],'chrome')
        for y in tuple(wheel)+tuple(back):
            x=wd-.012; lathe(d,s*x,y,wr,s,[(-.21,wr*.62),(-.21,wr*.94),(-.18,wr),(-.03,wr),(-.004,wr*.95),(.004,wr*.80),(-.012,wr*.70)],22,'rubber'); lathe(d,s*x,y,wr,s,[(-.012,wr*.70),(.002,wr*.665),(-.03,wr*.62)],22,'chrome'); lathe(d,s*x,y,wr,s,[(-.10,wr*.64),(-.10,.01)],16,'rubber'); lathe(d,s*x,y,wr,s,[(-.02,wr*.17),(-.002,wr*.14),(-.002,.004)],10,'chrome')
            for k in range(10):
                a=k//2*1.2566+(.20 if k%2 else -.20); ca,sa=math.cos(a),math.sin(a); q=k//2*1.2566; p0=(s*(x-.020),y+math.cos(q)*wr*.10,wr+math.sin(q)*wr*.10); p1=(s*(x-.018),y+ca*wr*.63,wr+sa*wr*.63); d.bar(p0,p1,.017,'chrome')
        # black sill between the wheels, bright line under the windows
        sg=lambda ya,yb,f,m,n=8:[d.q(p if s>0 else p[::-1],m) for i in range(n) for a_,b_ in[(ya+(yb-ya)*i/n,ya+(yb-ya)*(i+1)/n)] for p in[[f(a_,0),f(b_,0),f(b_,1),f(a_,1)]]]
        mixp=lambda p,q,t,o_=.006:(s*(p[0]+(q[0]-p[0])*t+o_),p[1],p[2]+(q[2]-p[2])*t)
        fw,rw=max(wheel),min(wheel)
        if len(wheel)>1: sg(rw+wr*1.2,fw-wr*1.2,lambda y,t:mixp(sec(y)[1],sec(y)[2],t*1.0),'iron')
        if glass[0] is not None and name!='van': sg(glass[0]+.10,wy1-.14,lambda y,t:mixp(sec(y)[5],sec(y)[6],.35+t*.45,.004),'chrome',14)
        # bonnet and boot gaps
        sg(wy1+.06,y1-.20,lambda y,t:(s*(sec(y)[9][0]*.92+t*.009),y,sec(y)[9][2]+.005),'iron',10)
        if name=='suv': d.bar((s*wd*.62,-1.75,ease(top,-1.75)+.05),(s*wd*.62,.15,ease(top,.15)+.05),.018,'iron')
        # lights, wrapped round the corners
        zf,zr=zs(y1-.1),zs(y0+.1); a,c=X(wd*.46,wd*.80); d.box(a,y1-.10,zf-.20,c,y1+.005,zf-.10,'chrome'); [d.cyl((s*wd*q_,y1-.09,zf-.150),.041,.102,'head',14,ax=1) for q_ in(.545,.70)]; d.box(a,y1-.05,zf-.106,c,y1+.008,zf-.098,'head'); d.box(*[v for v in(X(wd*.80,wd*.86)[0],y1-.13,zf-.172,X(wd*.80,wd*.86)[1],y1-.03,zf-.128)],'umb_k'); a,c=X(wd*.44,wd*.82); d.box(a,y1-.10,zf-.215,c,y1+.003,zf-.085,'iron')
        a,c=X(wd*.42,wd*.81); d.box(a,y0-.006,zr-.20,c,y0+.10,zr-.125,'tail'); d.box(X(wd*.42,wd*.62)[0],y0-.006,zr-.121,X(wd*.42,wd*.62)[1],y0+.10,zr-.08,'white_k'); d.box(X(wd*.625,wd*.81)[0],y0-.006,zr-.121,X(wd*.625,wd*.81)[1],y0+.10,zr-.08,'umb_k'); d.box(a if s>0 else a-.0,y0-.003,zr-.215,c,y0+.10,zr-.065,'iron')
        a,c=X(wd*.50,wd*.72); d.box(a,y1-.10,zb(y1)+.10,c,y1+.004,zb(y1)+.16,'chrome')
    PL=lambda w_,y,za,zc,r_:d.q([(-w_*r_,y,za),(w_*r_,y,za),(w_*r_,y,zc),(-w_*r_,y,zc)],'print_k',[(.005,.505),(.495,.505),(.495,.745),(.005,.745)])
    if name!='van': [d.box(-wd*.55,y_,z_,wd*.55,y_+.008,z_+.008,'iron') for y_,z_ in((y1-.19,ease(top,y1-.19)+.012),(wy1+.05,ease(top,wy1+.05)+.012))]; d.bar((.30,-1.05 if name=='sedan' else -1.7,ease(top,-1.0)+.0),(.30,-1.25 if name=='sedan' else -1.9,ease(top,-1.0)+.20),.006,'iron')
    z=zb(y1); zf=zs(y1-.1); d.box(-wd*.42,y1-.05,zf-.20,wd*.42,y1+.006,zf-.09,'iron'); [d.box(-wd*.41,y1,zf-.19+k*.028,wd*.41,y1+.011,zf-.182+k*.028,'chrome') for k in range(4)]; d.box(-wd*.60,y1-.05,z+.05,wd*.60,y1+.005,z+.20,'iron'); PL(.16,y1+.013,z+.09,z+.21,-1); d.box(-.05,y1,zf-.18,.05,y1+.016,zf-.11,'chrome')
    z=zb(y0); zr=zs(y0+.1); PL(.16,y0-.012,zr-.215,zr-.095,1); d.box(-wd*.72,y0-.012,z-.01,wd*.72,y0+.1,z+.13,'iron'); d.box(-wd*.74,y0-.004,z+.24,wd*.74,y0+.02,z+.25,'iron')
    for s in(-1,1): d.cyl((s*wd*.5,y0-.03,z+.0),.03,.1,'chrome',10,ax=1)
    if wy1 and name!='van': [d.bar((x,wy1-.02,ease(top,wy1-.02)+.03),(x+.42,wy1-.20,ease(top,wy1-.20)+.028),.006,'iron') for x in(-.62,.02)]
    e=[]
    for y in back: d.box(-wd+.25,y-.06,wr-.06,wd-.25,y+.06,wr+.06,'iron'); d.box(-.42,y-1.3,.52,-.30,1.2,.74,'iron'); d.box(.30,y-1.3,.52,.42,1.2,.74,'iron')
    if box:
        t=B(); w,a,c,z0,z1=box; t.box(-w,a,z0,w,c,z1,'white_k'); e.append(t.obj('box',.03)); [d.box(s*w-.012,a,z,s*w+.012,c,z+.05,'chrome') for s in(-1,1) for z in(z0,z1-.05)]; d.box(-w,a-.012,z0-.08,w,c,z0,'iron'); d.box(-w-.01,a-.02,z0-.32,w+.01,a+.05,z0-.22,'iron')
        for s in(-1,1): x=s*(w+.006); p=[(x,a+.25,z0+.25),(x,c-.25,z0+.25),(x,c-.25,z1-.25),(x,a+.25,z1-.25)]; uv=[(0,0),(1,0),(1,1),(0,1)]; d.q(p if s>0 else p[::-1],'van_k',uv if s>0 else [(0,1),(1,1),(1,0),(0,0)]) if s>0 else d.q([(x,c-.25,z0+.25),(x,a+.25,z0+.25),(x,a+.25,z1-.25),(x,c-.25,z1-.25)],'van_k',uv)
        # roll-up door: dark frame, ribbed slats, handle, latch, lights, reflective tape, plate and step
        d.box(-w+.04,a-.012,z0+.03,w-.04,a+.02,z1-.05,'iron')
        for i in range(8): zz=z0+.07+i*.262; d.box(-w+.10,a-.030,zz,w-.10,a-.008,zz+.246,'white_k'); d.box(-w+.10,a-.036,zz+.105,w-.10,a-.028,zz+.140,'white_k')
        p=[(-.80,a-.040,z0+.90),(.80,a-.040,z0+.90),(.80,a-.040,z0+1.70),(-.80,a-.040,z0+1.70)]; d.q(p,'van_k',[(0,0),(1,0),(1,1),(0,1)])
        d.box(-.16,a-.075,z0+.20,.16,a-.045,z0+.235,'chrome'); [d.box(x-.012,a-.07,z0+.195,x+.012,a-.02,z0+.24,'chrome') for x in(-.15,.15)]; d.box(-.05,a-.06,z0+.36,.05,a-.03,z0+.56,'chrome')
        for s in(-1,1):
            q=lambda x0,x1:(min(s*x0,s*x1),max(s*x0,s*x1)); x0,x1=q(w-.32,w-.06); d.box(x0,a-.045,z0-.20,x1,a+.03,z0-.09,'tail'); x0,x1=q(w-.44,w-.33); d.box(x0,a-.045,z0-.20,x1,a+.03,z0-.09,'umb_k'); x0,x1=q(w-.075,w-.03); d.box(x0,a-.03,z1-.16,x1,a+.01,z1-.09,'tail')
            for i in range(4): x0,x1=q(.10+i*.24,.10+i*.24+.12); d.box(x0,a-.032,z0-.06,x1,a-.010,z0-.02,'red_k')
        d.box(-w+.05,a-.16,z0-.36,w-.05,a+.04,z0-.31,'chrome'); PL(.17,a-.05,z0-.215,z0-.095,1)
    k=done([o,d.obj('parts')]+e,name); q=k.copy(); q.data=k.data.copy(); C.objects.link(q); q.name=q.data.name=name+'_lo'; bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active=q
    m=q.modifiers.new('d','DECIMATE'); m.ratio=.20; bpy.ops.object.modifier_apply(modifier='d'); KIT.append(q); print('KIT',q.name,len(q.data.polygons))
car('sedan',.92,(-2.40,2.40),[(-2.40,.84),(-2.3,1.0),(-1.72,1.06),(-1.02,1.38),(-.35,1.45),(.30,1.41),(1.12,1.0),(1.8,.90),(2.25,.78),(2.40,.66)],[(-2.40,.80),(-1.6,.93),(0,.90),(1.1,.88),(2.0,.77),(2.40,.62)],[(-2.40,.36),(-2.1,.24),(0,.20),(2.0,.21),(2.40,.30)],[(-2.40,.94),(-1.4,1),(1.4,1),(2.40,.93)],[(-2.4,.80),(-1.2,.66),(0,.68),(.6,.68),(1.2,.80),(2.4,.82)],(-1.72,-1.02,-1.02,.34,.34,1.12,(-.98,-.12)),(-1.42,1.42),.335,(1.02,-.08,-1.0))
car('suv',.98,(-2.38,2.38),[(-2.38,.98),(-2.33,1.12),(-2.10,1.62),(-1.8,1.72),(-.6,1.77),(.30,1.72),(1.10,1.18),(1.8,1.09),(2.25,.96),(2.38,.80)],[(-2.38,.94),(-1.8,1.05),(0,1.03),(1.1,1.02),(2.0,.93),(2.38,.76)],[(-2.38,.46),(-2.1,.33),(0,.29),(2.0,.31),(2.38,.42)],[(-2.38,.95),(-1.4,1),(1.4,1),(2.38,.94)],[(-2.38,.84),(-1.9,.72),(0,.74),(.6,.74),(1.2,.82),(2.38,.82)],(-2.31,-2.0,-1.9,.34,.34,1.10,(-1.92,-1.10,-.12)),(-1.45,1.45),.385,(1.04,-.08,-1.06))
car('van',1.0,(.98,3.24),[(.98,2.16),(1.3,2.22),(1.75,2.18),(2.55,1.36),(2.9,1.24),(3.1,1.14),(3.24,.98)],[(.98,1.24),(2.0,1.22),(2.9,1.08),(3.24,.92)],[(.98,.42),(2.6,.38),(3.24,.48)],[(.98,1),(2.8,.99),(3.24,.95)],[(.98,.86),(1.9,.84),(2.6,.84),(3.24,.84)],(1.02,1.02,1.0,1.76,1.76,2.52,(1.08,)),(2.36,),.40,(1.16,2.12),box=(1.09,-3.35,1.05,.80,3.05),back=(-1.95,))
