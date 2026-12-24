import * as THREE from 'three'; import {Batch,kit,mtx} from './kit.js'; import {road,walk,sign,get,noise,shopMat,patch,E} from './materials.js';
import {AX,ZS,PITCH,BLOCK,ROW,HALF,FRONT,AVES,ROWS,NORTH,SHIP,RUN,ESB,AVN,STN,START,rnd,rr,pick,crossZ} from './layout.js';
export const boxes=[]; // colliders {x0,x1,z0,z1,h,on}
export const box=(x0,z0,x1,z1,h=9)=>{const b={x0:Math.min(x0,x1),x1:Math.max(x0,x1),z0:Math.min(z0,z1),z1:Math.max(z0,z1),h,on:true};boxes.push(b);return b};
export const TUN={y:-14,on:null}; // the subway tunnel, when you are in it
const XW=AX(0)-24.2,XE=AX(AVES-1)+24.2,PS=NORTH-150; // PS: far side of the park
export const WID=[8,8,8,8,8,8,16,16,16,16,16], HT=[18.5,21.8,18.5,21.8,25.1,21.8,39.7,48.4,64.4,41,26.2], ND=WID.length;
export function ground(x,z){if(TUN.on)return TUN.y;
 const l=z-SHIP.z,dx=Math.abs(x-SHIP.x);if(l>3&&l<25&&dx<2.7)return l<17?2.4:.15+(25-l)/8*2.25;
 if(z<NORTH-16.2)return .15;if(z<NORTH-4.2)return 0;const r=Math.floor(-(z-4.2)/ROW),k=-(z-4.2)-r*ROW,u=((x+HALF+PITCH*6)%PITCH);return k<BLOCK+8.4&&u>HALF*2?.15:0}
const quads=()=>{const p=[],n=[],u=[],ix=[];return{add(a,b,c,d,nn,uv){const o=p.length/3;for(const v of[a,b,c,d]){p.push(...v);n.push(...nn)}u.push(...uv);ix.push(o,o+1,o+2,o,o+2,o+3);return o},geo(){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(n,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));g.setIndex(ix);return g}}};
export class World{constructor(scene){this.scene=scene;this.blds=[];this.lamps=[];this.vents=[];this.use=[];this.lots();this.streets();this.vehicles();this.props();this.park();this.ship();this.tunnel();for(const b of this.pb)b.keep()}
 lots(){this.hi=[];this.lo=[];const S=this.scene;for(let i=0;i<ND;i++){this.hi.push(new Batch(S,'bld'+i,60,{tint:/Brick|lime|cream/}));this.lo.push(new Batch(S,`bld${i}_lo`,230,{tint:/Brick|lime|cream/,shadow:false}))}
  const Q=quads();const f=(a,r,side)=>{let last=-1;const x=AX(a)+side*FRONT;for(let k=0;k<8;){let v;do v=k<7&&rnd()<.62?6+((rnd()*5)|0):(rnd()*6)|0;while(v===last);last=v;const w=WID[v],z=ZS(r)-k*8,m=side<0?mtx(x,0,z):mtx(x,0,z-w,Math.PI),t=.80+rnd()*.34;
    const b={x,z:z-w/2,a,r,v,m,w,h:HT[v],side,hits:0,q:[],c:new THREE.Color(t,t*(.95+rnd()*.08),t*.98)};this.blds.push(b);
    for(let j=0;j<w/8;j++){const n=(rnd()*8)|0,u0=(n%4)/4+.004,u1=u0+.242,V=1-((n/4)|0)*.5,z0=z-j*8-.35,z1=z0-7.3,L=(e,y0,y1,v0,v1)=>{const X=x-side*e;b.q.push(side<0?Q.add([X,y0,z0],[X,y0,z1],[X,y1,z1],[X,y1,z0],[1,0,0],[u0,v0,u1,v0,u1,v1,u0,v1]):Q.add([X,y0,z1],[X,y0,z0],[X,y1,z0],[X,y1,z1],[-1,0,0],[u0,v0,u1,v0,u1,v1,u0,v1]))};L(-.30,.5,3.4,V-.5,V-.0635);L(v<6?.16:.24,3.48,4.18,V-.0615,V-.001)}
    k+=w/8}
    box(AX(a)+side*(FRONT-.05),ZS(r)+.02,AX(a)+side*(FRONT+14),ZS(r)-BLOCK-.02,18)};
  for(let r=-1;r<ROWS;r++)for(let a=0;a<AVES;a++)for(const s of[-1,1]){if(r===ESB.r&&((a===ESB.a&&s>0)||(a===ESB.a+1&&s<0))){box(AX(a)+s*(FRONT-.05),ZS(r)+.02,AX(a)+s*(FRONT+14),ZS(r)-BLOCK-.02,18);continue}f(a,r,s)}
  this.shops=new THREE.Mesh(Q.geo(),shopMat);this.shops.frustumCulled=false;this.shops.receiveShadow=true;S.add(this.shops);
  this.one=(n,x,y,z,ry=0,sh=true)=>{const g=new THREE.Group();for(const p of kit[n]){const m=new THREE.Mesh(p.geo,p.mat);m.castShadow=sh;m.receiveShadow=true;g.add(m)}g.position.set(x,y,z);g.rotation.y=ry;S.add(g);return g};
  this.one('esb',(AX(ESB.a)+AX(ESB.a+1))/2,0,ZS(ESB.r)-BLOCK/2);this.one('flatiron',AX(1)+26,0,PS-44);this.one('clocktower',XW-6,0,NORTH-96)}
 hideShop(b){const p=this.shops.geometry.attributes.position;for(const o of b.q)for(let i=0;i<4;i++)p.setY(o+i,-50);p.needsUpdate=true}
 // near buildings get full detail, far ones the flat version
 cull(p,dir){const n=Array(ND).fill(0),l=Array(ND).fill(0),row=Math.floor(-p.z/ROW),k=-p.z-row*ROW,cross=k>BLOCK-14||k<14||p.z<NORTH+4||p.y>9;
  for(const b of this.blds){if(b.gone)continue;const dx=b.x-p.x,dz=b.z-p.z,d=Math.hypot(dx,dz),same=Math.abs(AX(b.a)-p.x)<FRONT+1;if(d>30&&(dx*dir.x+dz*dir.z)/d<-.05)continue;if(!same&&!cross&&d>40&&b.h<34)continue;if(d>470)continue;
   if(d<95&&n[b.v]<46)this.hi[b.v].set(n[b.v]++,b.m,b.c);else if(l[b.v]<130)this.lo[b.v].set(l[b.v]++,b.m,b.c)}
  const side=(q,x,z)=>Math.abs(x)>17&&Math.abs(z)>30&&!cross;for(const b of this.pb){b.hide=side;b.cull(p,dir,p.y>9?210:125)}this.cullCars(p,dir,side);
  for(let i=0;i<ND;i++){this.hi[i].commit(n[i]);this.lo[i].commit(l[i])}}
 streets(){const S=this.scene,uv=(g,s)=>{const p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/s,p.getZ(i)/s);return g};
  const add=(g,m,y=0)=>{const o=new THREE.Mesh(g,m);o.position.y=y;o.receiveShadow=true;S.add(o);return o},plane=(x0,z0,x1,z1)=>new THREE.PlaneGeometry(x1-x0,z1-z0).rotateX(-Math.PI/2).translate((x0+x1)/2,0,(z0+z1)/2);
  add(uv(plane(XW-900,NORTH-900,XE+900,900),4),road,-.02);
  const slab=(x0,z0,x1,z1,m=walk,h=0)=>add(uv(new THREE.BoxGeometry(x1-x0,.4,z1-z0).translate((x0+x1)/2,-.05+h,(z0+z1)/2),3),m);this.slab=slab;
  for(let r=-1;r<ROWS;r++)for(let a=-1;a<AVES;a++)slab(a<0?XW-30:AX(a)+HALF,ZS(r)-BLOCK-4.2,a===AVES-1?XE+30:AX(a+1)-HALF,ZS(r)+4.2);
  const q=quads(),pq=(x0,z0,x1,z1)=>q.add([x0,0,z1],[x1,0,z1],[x1,0,z0],[x0,0,z0],[0,1,0],[0,0,1,0,1,1,0,1]);for(let a=0;a<AVES;a++)for(let r=-1;r<ROWS;r++){for(let z=ZS(r)-2;z>ZS(r)-BLOCK+6;z-=9)for(const x of[-2,2])pq(AX(a)+x-.06,z-3,AX(a)+x+.06,z);for(const z of[ZS(r)-BLOCK-3.4,ZS(r)+.8])for(let x=-5.4;x<5.6;x+=1.15)pq(AX(a)+x,z,AX(a)+x+.55,z+2.6);pq(AX(a)-3.8,ZS(r)-BLOCK+.3,AX(a)+3.8,ZS(r)-BLOCK+.7)}
  add(q.geo(),patch(new THREE.MeshStandardMaterial({color:0xb9b6aa,roughness:.75,polygonOffset:true,polygonOffsetFactor:-2})),.006);
  // manholes that steam
  const mh=new THREE.InstancedMesh(new THREE.CylinderGeometry(.42,.42,.03,18),get('Painted iron'),120);let k=0;for(let r=0;r<ROWS;r++)for(let a=0;a<AVES;a++){const x=AX(a)+rr(-3,3),z=ZS(r)-rr(4,60);mh.setMatrixAt(k++,mtx(x,.0,z));if(rnd()<.45)this.vents.push({x,z})}mh.count=k;mh.frustumCulled=false;mh.receiveShadow=true;S.add(mh);
  // green street signs at every corner, all in one mesh
  const names=[...AVN,...Array.from({length:ROWS+1},(_,c)=>STN(c))],at=sign(512,names.length*96,(g,w)=>{names.forEach((t,i)=>{g.fillStyle='#0b6b3a';g.fillRect(0,i*96,w,96);g.strokeStyle='#e9f2ea';g.lineWidth=4;g.strokeRect(7,i*96+7,w-14,82);g.fillStyle='#fff';g.font='700 60px Helvetica,Arial';g.textAlign='center';g.textBaseline='middle';g.fillText(t,w/2,i*96+51)})}),sg=quads(),N=names.length;
  const blade=(i,x,y,z,al)=>{const v0=1-(i+1)/N,v1=1-i/N,w=.95,h=.19,uv=[0,v0,1,v0,1,v1,0,v1];if(al){sg.add([x-w,y-h,z+.02],[x+w,y-h,z+.02],[x+w,y+h,z+.02],[x-w,y+h,z+.02],[0,0,1],uv);sg.add([x+w,y-h,z-.02],[x-w,y-h,z-.02],[x-w,y+h,z-.02],[x+w,y+h,z-.02],[0,0,-1],uv)}else{sg.add([x+.02,y-h,z+w],[x+.02,y-h,z-w],[x+.02,y+h,z-w],[x+.02,y+h,z+w],[1,0,0],uv);sg.add([x-.02,y-h,z-w],[x-.02,y-h,z+w],[x-.02,y+h,z+w],[x-.02,y+h,z-w],[-1,0,0],uv)}};
  for(let c=1;c<=ROWS;c++)for(let a=0;a<AVES;a++){const x=AX(a)+6.5,z=crossZ(c)+10.8;blade(AVES+c,x+1.05,3.5,z,true);blade(a,x,3.95,z+1.05,false)}
  const sm=new THREE.Mesh(sg.geo(),patch(new THREE.MeshStandardMaterial({map:at,roughness:.5,emissive:0xffffff,emissiveMap:at,emissiveIntensity:.12})));sm.frustumCulled=false;S.add(sm);
  // skyline ring: one instanced box with a window shader
  const M=230,sk=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1).translate(0,.5,0),this.sky=new THREE.ShaderMaterial({uniforms:{haze:{value:new THREE.Color()},power:{value:1},fire:{value:0},day:{value:1}},vertexShader:'varying vec3 p,s,nn;varying float id,dd;void main(){s=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));p=position*s;nn=normal;id=fract(instanceMatrix[3].x*.137);vec4 w=viewMatrix*instanceMatrix*vec4(position,1.);dd=length(w.xyz);gl_Position=projectionMatrix*w;}',
   fragmentShader:`varying vec3 p,s,nn;varying float id,dd;uniform vec3 haze;uniform float power,fire,day;float h(vec2 q){return fract(sin(dot(q,vec2(41.3,289.1)))*43758.5);}void main(){vec2 u=vec2(abs(nn.x)>.5?p.z:p.x,p.y)/vec2(3.4,4.2);vec2 c=floor(u+id*77.),f=fract(u+id*77.);float w=step(.2,f.x)*step(f.x,.8)*step(.25,f.y)*step(f.y,.8)*step(abs(nn.y),.5);float r=h(c+floor(id*50.));float on=step(1.-(.16+.34*h(vec2(floor(id*90.),c.y)))*power,r);
   vec3 wall=mix(vec3(.42,.36,.29),vec3(.30,.34,.38),step(.55,id))*(.7+.5*fract(id*7.3));float lt=.42+.50*max(0.,nn.x*.55+nn.y*.8)+.12*max(0.,-nn.z);vec3 col=mix(vec3(.012,.013,.016)+vec3(.05,.014,.003)*fire,mix(wall,vec3(.13,.19,.25),w*.8)*lt,day);
   vec3 l=mix(vec3(1.,.62,.3),vec3(.6,.8,1.),step(.78,h(c+9.)));col+=l*w*on*.6*(1.-day);gl_FragColor=vec4(mix(col,haze,1.-exp(-dd*mix(.0010,.0016,day))),1.);}`}),M);
  for(let i=0;i<M;i++){const a=i/M*6.283+rnd()*.03,d=rr(430,1000),cx=0,cz=-430,x=cx+Math.sin(a)*d,z=cz-Math.cos(a)*(d+330),h=26+rnd()*70+(rnd()<.16?rnd()*170:0),w=20+rnd()*22;sk.setMatrixAt(i,new THREE.Matrix4().makeScale(w,h,w).setPosition(x,-1,z))}sk.frustumCulled=false;S.add(sk);
  box(XW-90,60,XE+90,3,9);box(XW-90,PS,XE+90,PS-9,9);box(XW-90,60,XW+.5,PS,9);box(XE-.5,60,XE+90,PS,9)}
 // every vehicle is an object, so blasts, heroes and gravity can throw them around
 vehicles(){const S=this.scene,t={tint:/paint/};this.vb={sedan:new Batch(S,'sedan',187,t),suv:new Batch(S,'suv',136,t),van:new Batch(S,'van',51,t),bus:new Batch(S,'bus',27,t),cabtop:new Batch(S,'cabtop',102),copbar:new Batch(S,'copbar',20)};this.veh=[];
  const C=THREE.Color,cols=['#101216','#9a9fa4','#d6d6d2','#22406e','#6d1a16','#2f3d34','#3b3f45','#c8c4b8'].map(c=>new C(c)),cab=new C('#f0a80c'),wh=new C('#e8e8ea');
  this.car=(x,z,ry=0,o={})=>{const r=rnd(),ty=o.type||(r<.62?'sedan':r<.9?'suv':'van'),isCab=o.cab??(ty==='sedan'&&rnd()<.55),y=ground(x,z)>.1?.15:0,L=ty==='van'?3.3:ty==='bus'?6:2.4,W=ty==='bus'?1.3:1;const s=Math.abs(Math.sin(ry)),k=Math.abs(Math.cos(ry)),w=W*k+L*s,l=L*k+W*s;
   const v={ty,x,y,z,q:new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),ry),c:o.cop?wh:ty==='bus'?new C(.75,.77,.80):isCab?cab:pick(cols),top:o.cop?'copbar':isCab?'cabtop':null,L,W,fixed:o.fixed,box:box(x-w,z-l,x+w,z+l,ty==='bus'?3.1:ty==='van'?3:1.45)};this.veh.push(v);return v}}
 cullCars(p,d,hide){this.lastCar=[p,d,hide];const n={};for(const k in this.vb)n[k]=0;const m=new THREE.Matrix4(),e=new THREE.Vector3(),u=new THREE.Vector3(1,1,1),far=p.y>9?230:170;
  for(const v of this.veh){const x=v.x-p.x,z=v.z-p.z,r=Math.hypot(x,z);if(r>far||(r>16&&(x*d.x+z*d.z)/r<.05))continue;if(!v.body&&hide(0,x,z))continue;if(n[v.ty]>=this.vb[v.ty].max)continue;m.compose(e.set(v.x,v.y,v.z),v.q,u);this.vb[v.ty].set(n[v.ty]++,m,v.c);if(v.top&&n[v.top]<this.vb[v.top].max){e.set(0,v.top==='copbar'?1.46:1.46,-(.4)).applyQuaternion(v.q);m.setPosition(v.x+e.x,v.y+e.y,v.z+e.z);this.vb[v.top].set(n[v.top]++,m)}}
  for(const k in this.vb)this.vb[k].commit(n[k])}
 props(){const S=this.scene,B=(n,k,o)=>{const b=new Batch(S,n,k,o);this.pb.push(b);return b};this.pb=[];
  const lamp=B('lamp',544),sig=B('signal',102),hyd=B('hydrant',153),bag=B('bags',102),mail=B('mailbox',102),tree=[B('tree0',153),B('tree1',153)],bench=B('bench',68),bar=B('barricade',85),bas=B('basket',187),shed=B('shed',102),news=B('newsstand',40),cart=B('cart',20),dock=B('dock',68),ki=B('kiosk',20),sub=B('subway',20);this.tree=tree;this.bench=bench;
  const lampAt=(x,z,s)=>{lamp.add(mtx(x,.15,z,s<0?0:Math.PI));this.lamps.push({x:x-s*2.1,z,y:7.6});box(x-.14,z-.14,x+.14,z+.14)};
  const keep=[...RUN.bikes,...RUN.carts,...RUN.subs],near=(a,r,z,s)=>keep.some(o=>o.a===a&&(o.r===r)&&o.side===s&&Math.abs(o.z-z)<5),stat=RUN.blocks;
  for(let a=0;a<AVES;a++)for(let r=0;r<ROWS;r++){const X=AX(a),Z=ZS(r),dens=rr(.3,.75),jam=rr(.25,.7),rb=stat.find(b=>b.a===a&&b.r===r);
   for(const s of[-1,1]){for(const k of[8,30,52])lampAt(X+s*6.6,Z-k-(s>0?5:0),s);for(let z=Z-5;z>Z-BLOCK+4;z-=6.4)if(rnd()<dens&&!near(a,r,z,s))this.car(X+s*4.9,z,s<0?Math.PI:0);
    if(rnd()<.6)hyd.add(mtx(X+s*7,.15,Z-10-rnd()*44,rnd()*3));if(rnd()<.35)bag.add(mtx(X+s*7.1,.15,Z-6-rnd()*52,rnd()*6));if(rnd()<.3){const z=Z-4-rnd()*50;if(!near(a,r,z,s)){mail.add(mtx(X+s*7.1,.15,z,s*Math.PI/2));box(X+s*7.1-.3,z-.3,X+s*7.1+.3,z+.3,1.3)}}
    bas.add(mtx(X+s*7,.15,Z-BLOCK+2));
    for(const k of[18,42])if(rnd()<.5){const z=Z-k-(s>0?4:0);if(!near(a,r,z,s)){tree[(rnd()*2)|0].add(mtx(X+s*7.3,.15,z,rnd()*6));box(X+s*7.3-.2,z-.2,X+s*7.3+.2,z+.2)}}
    if(rnd()<.3){const k=1+((rnd()*5)|0),z=Z-k*8;if(!keep.some(o=>o.a===a&&o.r===r&&o.side===s)){const n=1+((rnd()*2)|0);for(let i=0;i<n;i++){shed.add(s<0?mtx(X-FRONT,.15,z-i*8):mtx(X+FRONT,.15,z-i*8-8,Math.PI));for(const y of[.1,2.7,5.3])box(X+s*(FRONT-3.5)-.06,z-i*8-y-.06,X+s*(FRONT-3.5)+.06,z-i*8-y+.06)}}}
    if(rnd()<.16){const z=Z-12-rnd()*40;if(!near(a,r,z,s)){news.add(mtx(X+s*7.7,.15,z,s<0?0:Math.PI));box(X+s*7.7-1,z-1.7,X+s*7.7+1,z+1.7,2.6)}}}
   for(let z=Z-6;z>Z-BLOCK+5;z-=8+rnd()*9)if(rnd()<jam&&!(r===0&&z>Z-14)&&!RUN.rifts.some(o=>o.a===a&&Math.abs(o.z-z)<6)&&!RUN.help.some(o=>o.a===a&&Math.abs(o.z-z)<5)&&!(rb&&Math.abs(rb.z-z)<9))this.car(X+pick([-1.3,1.4])+rnd()*.5,z,(rnd()-.5)*(rnd()<.3?1.7:.25));
   sig.add(mtx(X+6.5,.15,Z-BLOCK+.6))}
  // cross streets: some stopped cabs; outer ends are jammed shut
  for(let c=1;c<=ROWS;c++){const z=crossZ(c);for(let a=0;a<AVES-1;a++)for(const l of[-3.6,3.4])if(rnd()<.42)this.car(AX(a)+rr(13,34),z+l,Math.PI/2*(l<0?1:-1)+(rnd()-.5)*.2);
   for(const s of[-1,1]){const x=s<0?AX(0)-18:AX(AVES-1)+18;this.car(x,z-3.6,.15,{type:'bus',fixed:1});this.car(x,z+6.2,-.1,{type:'bus',fixed:1});box(x-2,z-10.2,x+2,z+10.2)}}
  for(let i=0;i<9;i++)this.car(START.x-5.8+(i%4)*3.1,9+((i/4)|0)*5.6,(rnd()-.5)*.3);
  this.police=[];for(const b of RUN.blocks){const X=AX(b.a),o={fixed:1};
   if(b.kind==='bus'){this.car(X-3.6,b.z,Math.PI/2+.1,{type:'bus',fixed:1});this.car(X+5.8,b.z-1.6,Math.PI/2-.16,{type:'bus',fixed:1});this.car(X-7.2,b.z+3.4,.7,o);this.car(X+3,b.z+4.4,1.2,o);b.box=box(X-FRONT,b.z-1.5,X+FRONT,b.z+1)}
   if(b.kind==='police'){for(let i=-4;i<=4;i++)bar.add(mtx(X+i*2.25,Math.abs(i)>2?.15:0,b.z+2,0));this.car(X-2.6,b.z-2,1.4,{type:'suv',cop:1,cab:false,fixed:1});this.car(X+3,b.z-2.4,1.75,{type:'sedan',cop:1,cab:false,fixed:1});b.box=box(X-FRONT,b.z-3,X+FRONT,b.z+2.2,9);this.police.push({x:X,z:b.z-2})}
   if(b.kind==='crane'){this.car(X-1,b.z,1.45,{type:'van',fixed:1});this.car(X+4.4,b.z-1,.5,{type:'van',fixed:1});for(let i=0;i<4;i++)shed.add(new THREE.Matrix4().compose(new THREE.Vector3(X-9+i*5,.3+i%2*.5,b.z+3.2-i),new THREE.Quaternion().setFromEuler(new THREE.Euler(.5-i*.3,i*1.3,1.1-i*.5)),new THREE.Vector3(1,1,1)));b.box=box(X-FRONT,b.z-3,X+FRONT,b.z+3,9)}}
  // things you can use
  for(const o of RUN.bikes){const x=AX(o.a)+o.side*7.6;for(let i=0;i<3;i++)dock.add(mtx(x,.15,o.z-1.3*i,o.side*Math.PI/2));ki.add(mtx(x,.15,o.z+2,o.side*Math.PI/2));const m=this.one('ebike',x-o.side*.5,.15,o.z,o.side*Math.PI/2);this.use.push({t:'bike',x:x-o.side*.5,z:o.z,m,charge:o.charge})}
  for(const o of RUN.carts){const x=AX(o.a)+o.side*7.6;cart.add(mtx(x,.15,o.z,Math.PI/2));box(x-.6,o.z-.9,x+.6,o.z+.9,1.1);this.use.push({t:'cart',x,z:o.z})}
  for(const o of RUN.subs){const x=AX(o.a)+o.side*8,z2=o.z-2*ROW;for(const z of[o.z,z2]){sub.add(mtx(x,.15,z,0));for(const s of[-1,1])box(x+s*1.3-.1,z,x+s*1.3+.1,z-5,1.2);box(x-1.3,z-4.9,x+1.3,z-5.1,1.2)}this.use.push({t:'sub',x,z:o.z-.4,a:o.a,z2:z2+1.6,z1:o.z})}
  // an animated emergency screen on the corner towers
  const cv=this.scr=document.createElement('canvas');cv.width=512;cv.height=288;this.scrT=new THREE.CanvasTexture(cv);this.scrT.colorSpace=THREE.SRGBColorSpace;const bm=this.scrM=new THREE.MeshBasicMaterial({map:this.scrT});bm.color.setScalar(.95);
  for(let i=0;i<9;i++){const a=(rnd()*AVES)|0,c=1+i,s=rnd()<.5?-1:1,m=new THREE.Mesh(new THREE.PlaneGeometry(10,5.6),bm);m.position.set(AX(a)+s*(FRONT+7),rr(9,14),crossZ(c)-9.3);const f=new THREE.Mesh(new THREE.BoxGeometry(10.5,6.1,.5),get('Painted iron'));f.position.copy(m.position);f.position.z-=.3;S.add(m,f)}}
 screen(sec,line){if(this.scrS===sec)return;this.scrS=sec;const g=this.scr.getContext('2d');g.fillStyle='#b00d12';g.fillRect(0,0,512,288);g.fillStyle='#fff';g.fillRect(0,0,512,54);g.fillStyle='#b00d12';g.font='800 36px Helvetica,Arial';g.textAlign='center';g.fillText('EMERGENCY ALERT',256,40);g.fillStyle='#fff';g.font='800 118px Helvetica,Arial';g.fillText(line,256,175);g.font='700 32px Helvetica,Arial';g.fillText('GO TO MADISON SQUARE PARK',256,240);this.scrT.needsUpdate=true}
 park(){const grass=patch(new THREE.MeshStandardMaterial({color:0x56683a,roughness:1,map:walk.map}));this.slab(XW-40,PS+4,XE+40,NORTH-16.2);const G=(x0,z0,x1,z1)=>this.slab(x0,z0,x1,z1,grass,.02),n=4,w=(XE-XW)/n;for(let i=0;i<n;i++)G(XW+i*w+3,PS+12,XW+(i+1)*w-3,NORTH-27);
  const pl=new Batch(this.scene,'parklamp',40);this.pb.push(pl);const clear=(x,z)=>Math.abs(x-SHIP.x)>22||z<SHIP.z-28;
  for(let i=0;i<78;i++){const x=rr(XW+4,XE-4),z=rr(PS+8,NORTH-26);if(clear(x,z)&&!(Math.abs(x-SHIP.x)<30&&z>SHIP.z)){this.tree[i%2].add(mtx(x,.15,z,rnd()*6,1.1+rnd()*.7));box(x-.25,z-.25,x+.25,z+.25)}}
  for(let i=0;i<18;i++){const x=XW+8+i*(XE-XW-16)/17;if(clear(x,NORTH-22)||1){if(Math.abs(x-SHIP.x)>6){pl.add(mtx(x,.15,NORTH-21));this.lamps.push({x,y:3.6,z:NORTH-21,sm:1});if(i%2)this.bench.add(mtx(x+3,.15,NORTH-24,Math.PI))}}}
  // the far side and both flanks of the square
  this.far=[];const F=Array.from({length:ND},(_,i)=>new Batch(this.scene,`bld${i}_lo`,26,{tint:/Brick|lime|cream/,shadow:false})),put=(x,z,ry)=>{const v=6+((rnd()*5)|0),t=.8+rnd()*.3;F[v].add(mtx(x,0,z,ry),new THREE.Color(t,t*.98,t*.95))};
  for(let x=XW-30;x<XE+30;x+=16.4)if(Math.abs(x+8-(AX(1)+26))>24)put(x+16,PS-6,-Math.PI/2);for(let z=NORTH-18;z>PS;z-=16.4){if(Math.abs(z-8-(NORTH-96))>22)put(XW-2,z,0);put(XE+2,z-16,Math.PI)}}
 ship(){const g=this.shipG=this.one('ship',SHIP.x,.15,SHIP.z);const X=SHIP.x,Z=SHIP.z;for(const s of[-1,1]){box(X+s*2.75,Z+17,X+s*11.5,Z-20,9);box(X+s*2.45,Z+24,X+s*2.6,Z+17,2)}box(X-3,Z+2.6,X+3,Z-22,9);this.lamps.push({x:X,y:6.5,z:Z+21,sh:1});
  const t=sign(1024,128,(g,w,h)=>{g.fillStyle='#fff';g.font='700 96px Helvetica,Arial';g.textAlign='center';g.textBaseline='middle';g.fillText('RESCUE  07',w/2,h/2+4)});const m=new THREE.Mesh(new THREE.PlaneGeometry(6.4,.8),new THREE.MeshBasicMaterial({map:t,transparent:true}));m.position.set(0,6.75,17.05);g.add(m);
  this.beam=new THREE.Mesh(new THREE.CylinderGeometry(.8,1.2,260,12,1,true),new THREE.MeshBasicMaterial({color:0x5fe0ff,transparent:true,opacity:.1,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide,fog:false}));this.beam.position.set(0,137,-2);g.add(this.beam)}
 // the tunnel is built once and moved under the avenue you enter from
 tunnel(){const L=2*ROW-3,g=this.tun=new THREE.Group(),T=sign(256,256,(c,w,h)=>{c.fillStyle='#d9d6c8';c.fillRect(0,0,w,h);c.strokeStyle='#8f8c80';c.lineWidth=2;for(let y=0;y<256;y+=32)for(let x=0;x<256;x+=64){c.strokeRect(x+(y/32%2)*32,y,64,32)}c.fillStyle='#1b5e3a';c.fillRect(0,40,256,22)});T.wrapS=T.wrapT=THREE.RepeatWrapping;
  const b=(w,h,d,x,y,z,m)=>{const q=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);q.position.set(x,y,z);g.add(q);return q},V=c=>new THREE.MeshBasicMaterial({color:c}),wall=new THREE.MeshBasicMaterial({map:T,color:0x8a8a80});T.repeat.set(L/3,1.4);this.tunM=[wall,V(0x35352f),V(0x23231f),V(0xffe9b8),V(0x4a4438)];const[w1,fl,dk,li,st]=this.tunM;
  b(.3,4.2,L,-3.1,2.1,-L/2,w1);b(.3,4.2,L,8.4,2.1,-L/2,w1);b(6.4,.3,L,0,-.15,-L/2,fl);b(5.4,.3,L,5.8,-1.3,-L/2,dk);b(12,.3,L,2.6,4.3,-L/2,dk);b(12,6,.3,2.6,2,-L,w1);b(12,6,.3,2.6,2,.2,w1);b(.5,.02,L,2.8,.02,-L/2,V(0xd9b21c));
  for(let i=0;i<L/6;i++){b(.35,4.2,.35,2.2,2.1,-3-i*6,st);b(1.6,.06,.22,-.4,4.1,-5-i*6,li)}for(const x of[4.9,6.5])b(.1,.14,L,x,-1.08,-L/2,st);
  this.train=new THREE.Group();const tm=V(0x6f777c);const tb=new THREE.Mesh(new THREE.BoxGeometry(3,3.2,52),tm);tb.position.y=.6;this.train.add(tb);for(let i=0;i<14;i++)for(const s of[-1,1]){const q=new THREE.Mesh(new THREE.BoxGeometry(.04,1,2.2),V(0xfff2cc));q.position.set(s*1.51,1.1,-23+i*3.6);this.train.add(q)}for(const s of[-1,1]){const q=new THREE.Mesh(new THREE.CircleGeometry(.24,12),V(0xffffff));q.position.set(s*1,.1,26.02);this.train.add(q)}g.add(this.train);
  const ex=sign(512,128,(c,w,h)=>{c.fillStyle='#000';c.fillRect(0,0,w,h);c.fillStyle='#fff';c.fillRect(0,12,w,5);c.font='700 70px Helvetica,Arial';c.textBaseline='middle';c.fillText('Exit to street',28,h/2+8)});const e=new THREE.Mesh(new THREE.PlaneGeometry(3.6,.9),new THREE.MeshBasicMaterial({map:ex}));e.position.set(-.4,3.3,-L+.3);g.add(e);b(2.4,2.6,.1,-.6,1.3,-L+.3,V(0xcfe4ee));this.tunL=L;g.visible=false;this.scene.add(g)}}
