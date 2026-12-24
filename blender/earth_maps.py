"""Makes the other Earth's maps from hand-written coastlines + noise. No downloads.
Run: Blender -b --python blender/earth_maps.py"""
import bpy, numpy as np, os
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'textures')
W,H=4096,2048
P={ # lon,lat outlines, simplified
'na':[(-168,66),(-156,71),(-128,70),(-110,68),(-95,69),(-82,68),(-94,60),(-92,57),(-82,55),(-80,51),(-78,57),(-77,62),(-70,61),(-65,59),(-56,53),(-60,50),(-66,50),(-61,46),(-66,44),(-70,43),(-74,40),(-76,36),(-81,31),(-80,26),(-82,28),(-84,30),(-90,29),(-97,27),(-97,20),(-91,19),(-88,21),(-88,16),(-83,15),(-83,10),(-79,9),(-84,8),(-88,13),(-95,16),(-105,20),(-109,25),(-114,31),(-110,23),(-115,30),(-118,34),(-124,40),(-124,48),(-132,55),(-145,60),(-153,58),(-162,55),(-157,59),(-165,61)],
'green':[(-55,60),(-44,60),(-30,68),(-20,72),(-18,80),(-35,83),(-60,81),(-70,77),(-55,70)],
'sa':[(-79,9),(-72,12),(-62,10),(-52,5),(-50,0),(-36,-6),(-39,-16),(-48,-26),(-57,-37),(-65,-42),(-68,-52),(-73,-52),(-74,-40),(-71,-20),(-81,-5)],
'af':[(-6,35),(10,37),(20,32),(32,31),(37,20),(43,12),(51,12),(40,-4),(40,-15),(33,-26),(27,-34),(18,-34),(12,-17),(13,-6),(9,3),(-7,5),(-17,14),(-16,24)],
'eu':[(-9,37),(-9,43),(-1,44),(-4,48),(4,52),(9,54),(11,59),(5,60),(14,68),(28,71),(42,67),(60,69),(75,72),(104,77),(140,73),(180,69),(178,64),(162,60),(156,52),(155,59),(140,59),(135,54),(141,52),(130,43),(127,35),(122,40),(119,38),(122,30),(114,22),(106,20),(109,12),(105,9),(100,13),(103,2),(98,10),(94,17),(88,22),(80,15),(77,8),(72,20),(62,25),(56,27),(50,30),(59,22),(45,13),(35,28),(36,36),(27,37),(28,41),(40,42),(34,46),(28,43),(23,37),(19,42),(13,45),(18,40),(12,42),(4,43),(-1,37)],
'aus':[(114,-22),(122,-18),(131,-12),(136,-12),(140,-17),(142,-11),(146,-19),(153,-26),(150,-37),(141,-38),(131,-31),(116,-35)],
'gb':[(-5,50),(1,51),(0,54),(-3,58),(-6,57),(-3,54)],'ire':[(-10,52),(-6,52),(-6,55),(-9,54)],
'jp':[(131,32),(140,35),(142,40),(145,43),(141,45),(139,39),(132,35)],'mad':[(44,-25),(47,-25),(50,-15),(44,-17)],
'born':[(109,1),(117,7),(118,0),(114,-4)],'sum':[(95,6),(105,-5),(103,0)],'java':[(105,-6),(114,-7),(114,-9),(106,-8)],
'ng':[(131,-1),(141,-3),(150,-10),(140,-8)],'nz':[(173,-35),(178,-38),(171,-46),(167,-46)],'ice':[(-24,65),(-14,65),(-18,67),(-22,66)],
'cuba':[(-85,22),(-75,20),(-80,23)],'phil':[(120,18),(126,7),(122,10)],
'ant':[(-180,-78),(-120,-74),(-65,-66),(-60,-75),(0,-70),(60,-67),(120,-66),(165,-72),(180,-78),(180,-90),(-180,-90)]}
CITY=[(-74,40.7,9),(-87.6,41.8,6),(-118,34,7),(-122,37.6,5),(-95,30,5),(-97,33,5),(-84,33.7,5),(-80,26,5),(-77,39,6),(-71,42,5),(-79,43.6,5),(-99,19.4,7),(-46.6,-23.5,8),(-43,-23,6),(-58,-34.6,7),(-74,4.6,4),(-77,-12,4),(-70,-33,4),(0,51.5,8),(2.3,48.8,8),(7,51.4,8),(13,52.5,5),(-3.7,40.4,6),(9,45.5,7),(12.5,42,5),(37.6,55.7,7),(30,60,5),(29,41,6),(31.2,30,8),(51,35.7,6),(46.7,24.6,6),(55,25,6),(77,28.6,9),(73,19,7),(88,22.5,8),(80,13,6),(67,25,6),(90,23.7,6),(100.5,13.7,6),(106.8,-6.2,8),(121,14.6,6),(114,22.5,9),(121,31,9),(116.4,40,9),(127,37.5,8),(139.7,35.7,9),(135.5,34.7,7),(151,-33.8,5),(145,-37.8,5),(3.4,6.5,6),(28,-26,6),(18,-34,3),(-15,14.7,3),(-7,33,4),(36.8,-1.3,3),(39,21,3)]
rng=np.random.default_rng(616)
# --- 3D value noise on the sphere (no seam)
T=rng.random((64,64,64)).astype(np.float32)
def vn(x,y,z):
    r=[]
    for a in(x,y,z):
        i=np.floor(a); f=(a-i).astype(np.float32); r.append((i.astype(np.int32)&63,f*f*(3-2*f)))
    (ix,fx),(iy,fy),(iz,fz)=r; jx,jy,jz=(ix+1)&63,(iy+1)&63,(iz+1)&63
    l=lambda a,b,t:a+(b-a)*t
    return l(l(l(T[ix,iy,iz],T[jx,iy,iz],fx),l(T[ix,jy,iz],T[jx,jy,iz],fx),fy),l(l(T[ix,iy,jz],T[jx,iy,jz],fx),l(T[ix,jy,jz],T[jx,jy,jz],fx),fy),fz)
def fbm(x,y,z,f,o,g=.5):
    s=0;a=1;n=0
    for k in range(o): s=s+a*vn(x*f+k*7.3,y*f+k*3.1,z*f+k*5.7);n+=a;a*=g;f*=2.03
    return s/n
lon=(np.arange(W)+.5)/W*360-180
# coarse land mask by even-odd test, then blurred to a smooth field
w,h=1440,720
gx,gy=np.meshgrid((np.arange(w)+.5)/w*360-180,(np.arange(h)+.5)/h*180-90)
m=np.zeros((h,w),bool)
for pts in P.values():
    ins=np.zeros((h,w),bool); n=len(pts)
    for i in range(n):
        (x1,y1),(x2,y2)=pts[i],pts[(i+1)%n]
        if y1==y2: continue
        c=((y1>gy)!=(y2>gy))&(gx<(x2-x1)*(gy-y1)/(y2-y1)+x1); ins^=c
    m|=ins
def blur(a,s):
    k=np.exp(-.5*(np.arange(-3*s,3*s+1)/s)**2);k/=k.sum();r=3*s
    b=np.concatenate([a[:,-r:],a,a[:,:r]],1); b=np.apply_along_axis(lambda v:np.convolve(v,k,'valid'),1,b)
    b=np.pad(b,((r,r),(0,0)),'edge'); return np.apply_along_axis(lambda v:np.convolve(v,k,'valid'),0,b)
fld=blur(m.astype(np.float32),5).astype(np.float32); wide=blur(m.astype(np.float32),22).astype(np.float32)
cm=np.zeros((h,w),np.float32)
for cx,cy,s in CITY:
    d2=((gx-cx)*np.cos(np.radians(cy)))**2+(gy-cy)**2
    cm+=s/9*(np.exp(-d2/(.10*s))*1.6+np.exp(-d2/(1.6*s))*.35)
def up(a,rows):
    u=np.clip((lon+180)/360*w-.5,0,w-1.001); v=np.clip((rows+.5)/H*h-.5,0,h-1.001)
    i=u.astype(int);j=v.astype(int);fu=(u-i).astype(np.float32);fv=(v-j).astype(np.float32)[:,None]
    return (a[j][:,i]*(1-fu)+a[j][:,i+1]*fu)*(1-fv)+(a[j+1][:,i]*(1-fu)+a[j+1][:,i+1]*fu)*fv
day=np.ones((H,W,4),np.float32); night=np.ones((H,W,4),np.float32); cloud=np.ones((H,W,4),np.float32)
def mix(a,b,t): return a+(np.array(b,np.float32)-a)*t[...,None]
for r0 in range(0,H,256):
    rows=np.arange(r0,r0+256); la=np.radians((rows+.5)/H*180-90)[:,None]; lo=np.radians(lon)[None]
    x=(np.cos(la)*np.cos(lo)).astype(np.float32);y=(np.cos(la)*np.sin(lo)).astype(np.float32);z=np.broadcast_to(np.sin(la),x.shape).astype(np.float32)
    det=fbm(x,y,z,9,7,.55); f=up(fld,rows)+(det-.5)*1.5; land=np.clip((f-.5)*40,0,1); inn=np.clip(up(wide,rows)*1.3-.35,0,1)
    alat=np.abs(np.degrees(la)); dry=np.exp(-((alat-24)/9)**2)*(.45+fbm(x,y,z,3,4)); cold=np.clip((alat+(det-.5)*22-56)/16,0,1)
    t=fbm(x,y,z,22,5,.6); ridge=1-np.abs(2*fbm(x,y,z,7,6,.55)-1)
    g=np.array([.028,.062,.022],np.float32)*(.6+.9*t[...,None])
    g=mix(g,(.27,.185,.10),np.clip(dry*1.5*(.4+inn),0,1)); g=mix(g,(.12,.085,.055),np.clip((ridge-.86)*9,0,1)*.7); g=mix(g,(.62,.66,.70),cold)
    sea=np.array([.004,.016,.045],np.float32)*(.8+.5*t[...,None]); shelf=np.clip((f-.28)*4,0,1)*(1-land); sea=mix(sea,(.012,.075,.095),shelf*.8)
    day[rows,:,:3]=sea*(1-land[...,None])+g*land[...,None]
    # city lights: hot cores, broken suburbs, road-like filaments, more on the coasts
    fil=np.clip(1-np.abs(2*fbm(x,y,z,34,3)-1)*11,0,1); spk=np.clip((fbm(x,y,z,330,2)-.56)*7,0,1)
    c=up(cm,rows); pop=np.clip(c+.10*(1-cold)*np.clip(1.25-inn,0,1)*(1-np.clip(dry,0,1)),0,2)
    L=land*(c**1.5*1.2*(.3+spk)+pop*spk*1.3+pop*fil*(.25+spk)*1.5)
    night[rows,:,:3]=np.clip(L[...,None]*np.array([1,.62,.27],np.float32),0,1)
    # clouds: domain-warped so they swirl
    q=fbm(x,y,z,2.2,4);q2=fbm(x+3,y+1,z+2,2.2,4)
    cl=fbm(x+1.1*(q-.5)*2,y+1.1*(q2-.5)*2,z+.5*(q-.5),4.2,8,.56); band=.05*np.cos(np.radians(alat*6))
    cloud[rows,:,:3]=(np.clip((cl+band-.50)*4.6,0,1)**1.25)[...,None]
def save(n,a):
    a=np.clip(a,0,1); a[...,:3]**=1/2.2
    im=bpy.data.images.new(n,W,H); im.pixels.foreach_set(a.ravel())
    im.filepath_raw=f'{OUT}/{n}.png'; im.file_format='PNG'; im.save()
save('earth_day',day);save('earth_night',night);save('earth_cloud',cloud);print('MAPS OK')
