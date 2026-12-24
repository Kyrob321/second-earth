import * as THREE from 'three'; import {Batch,kit,mtx} from './kit.js'; import {road,walk,sign,get,noise} from './materials.js';
import {AX,ZS,PITCH,BLOCK,ROW,HALF,FRONT,AVES,ROWS,NORTH,SHELTER,RIVER,BLOCKS} from './layout.js';
let seed=616; export const rnd=()=>(seed=(seed*48271)%2147483647)/2147483647; const pick=a=>a[(rnd()*a.length)|0];
export const boxes=[]; // colliders {x0,x1,z0,z1,h,on}
export const box=(x0,z0,x1,z1,h=9)=>{const b={x0:Math.min(x0,x1),x1:Math.max(x0,x1),z0:Math.min(z0,z1),z1:Math.max(z0,z1),h,on:true};boxes.push(b);return b};
const XW=AX(0)-24.2, XE=AX(AVES-1)+24.2, SH=SHELTER, hole={x0:SH.x-2.1,x1:SH.x+2.1,z0:SH.z-8.1,z1:SH.z-.2};
export function ground(x,z){ if(x>hole.x0&&x<hole.x1&&z<hole.z1&&z>hole.z0)return Math.max(-3.75,-(hole.z1-z)/.42*.24+.15);
 if(z<NORTH-16.2)return .15; if(z<NORTH-4.2)return 0; const r=Math.floor(-(z-4.2)/ROW),k=-(z-4.2)-r*ROW, u=((x+HALF+PITCH*4)%PITCH); return k<BLOCK+8.4&&u>HALF*2?.15:0 }
export class World{constructor(scene){this.scene=scene;this.blds=[];this.lamps=[];this.lots();this.streets();this.props();this.shelter();this.lamps.push({x:SH.x,y:2.9,z:SH.z+1.2,sh:1},{x:SH.x,y:-1.6,z:SH.z-9,sh:1});for(const b of this.pb)b.keep()}
 lots(){ this.hi=[];this.lo=[]; for(let i=0;i<6;i++){this.hi.push(new Batch(this.scene,'bld'+i,90,{tint:/Brick/}));this.lo.push(new Batch(this.scene,`bld${i}_lo`,150,{tint:/Brick/,shadow:false}))}
  const f=(a,r,side)=>{let last=-1;for(let k=0;k<8;k++){let v;do v=(rnd()*6)|0;while(v===last);last=v;const x=AX(a)+side*FRONT,z=ZS(r)-k*8, m=side<0?mtx(x,0,z):mtx(x,0,z-8,Math.PI),t=.82+rnd()*.36;
    this.blds.push({x,z:z-4,a,r,v,m,k,side,c:new THREE.Color(t,t*(.95+rnd()*.08),t*.98)})}
    box(x0(a,side),ZS(r)+.02,x0(a,side)+side*14,ZS(r)-BLOCK-.02,18)}; const x0=(a,s)=>AX(a)+s*(FRONT-.05);
  for(let r=-1;r<ROWS;r++)for(let a=0;a<AVES;a++){f(a,r,-1);f(a,r,1)} }
 // near buildings get full detail, far ones the flat version; hidden avenues are skipped
 cull(p,dir){const n=Array(6).fill(0),l=Array(6).fill(0),row=Math.floor(-p.z/ROW),cross=(-p.z-row*ROW)>BLOCK-14||(-p.z-row*ROW)<14||p.z<NORTH+4;
  for(const b of this.blds){const dx=b.x-p.x,dz=b.z-p.z,d=Math.hypot(dx,dz),same=Math.abs(AX(b.a)-p.x)<FRONT+1; if(d>26&&(dx*dir.x+dz*dir.z)/d<.05)continue; if(!same&&!cross&&d>40)continue; if(d>330)continue;
   if(d<85&&n[b.v]<90)this.hi[b.v].set(n[b.v]++,b.m,b.c);else if(l[b.v]<150)this.lo[b.v].set(l[b.v]++,b.m,b.c)}
  const side=(q,x,z)=>Math.abs(x)>17&&Math.abs(z)>30&&!cross;for(const b of this.pb){b.hide=side;b.cull(p,dir,b===this.cars||b===this.bus?165:120)}
  for(let i=0;i<6;i++){this.hi[i].commit(n[i]);this.lo[i].commit(l[i])}}
 streets(){const S=this.scene,uv=(g,s)=>{const p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/s,p.getZ(i)/s);return g};
  const add=(g,m,y=0)=>{const o=new THREE.Mesh(g,m);o.position.y=y;o.receiveShadow=true;S.add(o);return o};
  const plane=(x0,z0,x1,z1)=>new THREE.PlaneGeometry(x1-x0,z1-z0).rotateX(-Math.PI/2).translate((x0+x1)/2,0,(z0+z1)/2);
  add(uv(plane(XW-60,NORTH-16.2,XE+60,96),4),road);
  const slab=(x0,z0,x1,z1)=>{const g=new THREE.BoxGeometry(x1-x0,.4,z1-z0).translate((x0+x1)/2,-.05,(z0+z1)/2);add(uv(g,3),walk)};
  for(let r=-1;r<ROWS;r++)for(let a=-1;a<AVES;a++)slab(a<0?XW-30:AX(a)+HALF,ZS(r)-BLOCK-4.2,a===AVES-1?XE+30:AX(a+1)-HALF,ZS(r)+4.2);
  // promenade with a hole for the shelter stairs
  slab(XW-60,RIVER,hole.x0,NORTH-16.2);slab(hole.x1,RIVER,XE+60,NORTH-16.2);slab(hole.x0,hole.z1,hole.x1,NORTH-16.2);slab(hole.x0,RIVER,hole.x1,hole.z0);
  // road paint
  const q=[];const pq=(x0,z0,x1,z1)=>q.push(plane(x0,z0,x1,z1)); for(let a=0;a<AVES;a++)for(let r=-1;r<ROWS;r++){for(let z=ZS(r)-2;z>ZS(r)-BLOCK+6;z-=9)for(const x of[-2,2])pq(AX(a)+x-.06,z-3,AX(a)+x+.06,z);for(const z of[ZS(r)-BLOCK-3.4,ZS(r)+.8])for(let x=-5.4;x<5.6;x+=1.15)pq(AX(a)+x,z,AX(a)+x+.55,z+2.6)}
  const pos=[],nor=[],idx=[];q.forEach(g=>{const o=pos.length/3;pos.push(...g.attributes.position.array);nor.push(...g.attributes.normal.array);for(const i of g.index.array)idx.push(i+o)});const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));g.setIndex(idx);
  add(g,new THREE.MeshStandardMaterial({color:0x9b988c,roughness:.75,polygonOffset:true,polygonOffsetFactor:-2}),.008);
  // railing + river
  const ir=get('Painted iron'),n=Math.ceil((XE-XW+80)/1.8),bars=new THREE.InstancedMesh(new THREE.BoxGeometry(.05,1.1,.05),ir,n);for(let i=0;i<n;i++)bars.setMatrixAt(i,mtx(XW-40+i*1.8,.7,RIVER+.3));bars.frustumCulled=false;S.add(bars);
  for(const y of[.55,.9,1.25]){const m=new THREE.Mesh(new THREE.BoxGeometry(XE-XW+80,.06,.06),ir);m.position.set((XW+XE)/2,y,RIVER+.3);S.add(m)}
  this.water=new THREE.ShaderMaterial({uniforms:{t:{value:0},n:{value:noise},haze:{value:new THREE.Color()},fire:{value:0},az:{value:0},sky:{value:new THREE.Color()}},vertexShader:'varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
   fragmentShader:`varying vec3 w;uniform float t,fire,az;uniform sampler2D n;uniform vec3 haze,sky;void main(){vec3 v=normalize(w-cameraPosition);vec2 a=(texture2D(n,w.xz*vec2(.02,.05)+t*vec2(.01,.02)).rg+texture2D(n,w.xz*vec2(.007,.03)-t*.008).gb)-1.;
   float x=atan(v.x,-v.z)-az+a.x*.35;float col=exp(-x*x*14.)*(.35+1.4*smoothstep(.0,.35,a.y+.15));float lights=smoothstep(.72,.9,texture2D(n,vec2(atan(v.x,-v.z)*9.,.3)+a*.03).b)*smoothstep(.12,.0,-v.y);
   vec3 c=sky*(.5+a.y*.6)+vec3(1.,.36,.08)*col*fire+vec3(1.,.65,.35)*lights*.25*(1.-fire*.7);float d=length(w-cameraPosition);gl_FragColor=vec4(mix(c,haze,1.-exp(-d*.0012)),1.);}`});
  const wt=new THREE.Mesh(new THREE.PlaneGeometry(5000,1500).rotateX(-Math.PI/2),this.water);wt.position.set(0,-1.6,RIVER-750);S.add(wt);
  // far-bank skyline: one instanced box with a window shader
  const N=130,sk=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1).translate(0,.5,0),this.sky=new THREE.ShaderMaterial({uniforms:{haze:this.water.uniforms.haze,power:{value:1},fire:this.water.uniforms.fire,n:{value:noise}},vertexShader:'varying vec3 p,s,nn;varying float id;void main(){s=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));p=position*s;nn=normal;id=fract(instanceMatrix[3].x*.137);gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.);}',
   fragmentShader:`varying vec3 p,s,nn;varying float id;uniform vec3 haze;uniform float power,fire;uniform sampler2D n;float h(vec2 q){return fract(sin(dot(q,vec2(41.3,289.1)))*43758.5);}void main(){vec2 u=vec2(abs(nn.x)>.5?p.z:p.x,p.y)/vec2(4.2,4.6);vec2 c=floor(u+id*77.),f=fract(u+id*77.);float w=step(.2,f.x)*step(f.x,.8)*step(.25,f.y)*step(f.y,.75);float r=h(c+floor(id*50.));float on=step(1.-(.16+.34*h(vec2(floor(id*90.),c.y)))*power,r)*step(abs(nn.y),.5);
   vec3 col=vec3(.004,.006,.008)+vec3(.010,.003,.001)*fire;col=mix(col,haze,.30);vec3 l=mix(vec3(1.,.62,.3),vec3(.6,.8,1.),step(.78,h(c+9.)));gl_FragColor=vec4(col+l*w*on*.75,1.);}`}),N);
  for(let i=0;i<N;i++){const x=-900+i*14.5+rnd()*8,mid=Math.min(1,Math.abs(x-130)/420),h=i===78?215:28+rnd()*34+mid*(20+rnd()*120),w=i===78?46:20+rnd()*20;sk.setMatrixAt(i,new THREE.Matrix4().makeScale(w,h,w).setPosition(x,-1,RIVER-640-rnd()*160))}sk.frustumCulled=false;S.add(sk);
  // map edges
  box(XW-90,60,XE+90,3,9);box(XW-90,RIVER+.1,XE+90,RIVER-9,9);box(XW-90,60,XW+.5,RIVER,9);box(XE-.5,60,XE+90,RIVER,9)}
 props(){const S=this.scene,C=THREE.Color,cars=this.cars=new Batch(S,'car',260,{tint:/paint/}),bus=this.bus=new Batch(S,'bus',12,{tint:/paint/});
  const cols=['#0d0e11','#8d9196','#c9c9c4','#1d3357','#5c1512','#e09a12','#e09a12','#2b3a30'].map(c=>new C(c));
  this.car=(x,z,ry=0,c=pick(cols))=>{cars.add(mtx(x,ground(x,z)>.1?.15:0,z,ry),c);const s=Math.abs(Math.sin(ry)),k=Math.abs(Math.cos(ry)),w=.95*k+2.35*s,l=2.35*k+.95*s;return box(x-w,z-l,x+w,z+l,1.45)};
  const busAt=(x,z,ry)=>{bus.add(mtx(x,0,z,ry),new C(.75,.76,.74));const s=Math.abs(Math.sin(ry)),k=Math.abs(Math.cos(ry));box(x-1.3*k-6*s,z-6*k-1.3*s,x+1.3*k+6*s,z+6*k+1.3*s,3.1)};
  const lamp=new Batch(S,'lamp',150),sig=new Batch(S,'signal',40),hyd=new Batch(S,'hydrant',60),bag=new Batch(S,'bags',60),mail=new Batch(S,'mailbox',40),tree=[new Batch(S,'tree0',60),new Batch(S,'tree1',60)],bench=new Batch(S,'bench',20),bar=this.bar=new Batch(S,'barricade',40);this.pb=[cars,bus,lamp,sig,hyd,bag,mail,...tree,bench,bar];
  const lampAt=(x,z,s)=>{lamp.add(mtx(x,.15,z,s<0?0:Math.PI));this.lamps.push({x:x-s*2.1,z,y:7.6});box(x-.14,z-.14,x+.14,z+.14)};
  for(let a=0;a<AVES;a++)for(let r=0;r<ROWS;r++){const X=AX(a),Z=ZS(r);
   for(const s of[-1,1]){for(const k of[8,30,52])lampAt(X+s*6.6,Z-k-(s>0?5:0),s); for(let z=Z-5;z>Z-BLOCK+4;z-=6.2)if(rnd()<.52)this.car(X+s*4.95,z,s<0?Math.PI:0);
    if(rnd()<.6){const z=Z-10-rnd()*44;hyd.add(mtx(X+s*7,.15,z,rnd()*3));} for(let i=0;i<2;i++)if(rnd()<.6)bag.add(mtx(X+s*(7.1),.15,Z-6-rnd()*52,rnd()*6)); if(rnd()<.4){const z=Z-4-rnd()*50;mail.add(mtx(X+s*7.1,.15,z,s*Math.PI/2));box(X+s*7.1-.3,z-.3,X+s*7.1+.3,z+.3,1.3)}
    for(const k of[18,42])if(rnd()<.55){const z=Z-k-(s>0?4:0);tree[(rnd()*2)|0].add(mtx(X+s*7.3,.15,z,rnd()*6));box(X+s*7.3-.2,z-.2,X+s*7.3+.2,z+.2)}}
   // stopped traffic heading north, thinner in the lanes you can use
   for(let z=Z-6;z>Z-BLOCK+5;z-=9+rnd()*9)if(rnd()<.5)this.car(X+pick([-1.3,1.4])+rnd()*.5,z,(rnd()-.5)*(rnd()<.25?1.6:.25));
   sig.add(mtx(X+6.5,.15,Z-BLOCK+.6))}
  // outer ends of the cross streets are jammed shut
  for(let r=0;r<ROWS;r++)for(const s of[-1,1]){const x=s<0?AX(0)-18:AX(AVES-1)+18,z=ZS(r)-BLOCK-10.2;busAt(x,z-3.6,.15);busAt(x,z+6.2,-.1);box(x-2,z-10.2,x+2,z+10.2)}
  // south of the start: solid traffic
  for(let i=0;i<9;i++)this.car(-4.6+(i%4)*3.1,9+((i/4)|0)*5.6,(rnd()-.5)*.3);
  // fixed road blocks
  for(const b of BLOCKS){const X=AX(b.a); if(b.kind==='bus'){busAt(X-3.6,b.z,Math.PI/2+.1);busAt(X+5.8,b.z-1.6,Math.PI/2-.16);this.car(X-8.2,b.z+3.2,.7);this.car(X+3,b.z+4.4,1.2);box(X-10.2,b.z-1.5,X+10.2,b.z+1)}
   if(b.kind==='police'){for(let i=-4;i<=4;i++)bar.add(mtx(X+i*2.25,Math.abs(i)>2?.15:0,b.z+2,0));this.car(X-2.6,b.z-2,1.4,new C('#e8e8ea'));this.car(X+3,b.z-2.4,1.75,new C('#e8e8ea'));box(X-10.2,b.z-3,X+10.2,b.z+2.2,9);this.police=(this.police||[]);this.police.push({x:X,z:b.z-2})}}
  // riverside
  for(let x=XW+4;x<XE;x+=15){if(Math.abs(x-SH.x)>7){lampAt(x,NORTH-17.4,1);tree[(rnd()*2)|0].add(mtx(x+7,.15,NORTH-19,rnd()*6))}if(rnd()<.5&&Math.abs(x-SH.x)>6)bench.add(mtx(x+3,.15,RIVER+4,Math.PI))}
  for(let x=XW+6;x<XE;x+=9+rnd()*8)if(rnd()<.45&&Math.abs(x-SH.x)>9)this.car(x,NORTH-8+rnd()*4-2,Math.PI/2+(rnd()-.5)*.6);
  // direction signs to the shelter at every crossing
  const st=d=>sign(512,192,(g,w,h)=>{g.fillStyle='#f3c31c';g.fillRect(0,0,w,h);g.strokeStyle='#14120c';g.lineWidth=10;g.strokeRect(12,12,w-24,h-24);g.fillStyle='#14120c';g.font='bold 82px Arial';g.textBaseline='middle';g.fillText('SHELTER',36,h/2+4);g.save();g.translate(446,h/2);g.rotate(d);g.beginPath();g.moveTo(0,-46);g.lineTo(36,0);g.lineTo(13,0);g.lineTo(13,46);g.lineTo(-13,46);g.lineTo(-13,0);g.lineTo(-36,0);g.fill();g.restore()});
  const mats=[0,Math.PI/2].map(d=>new THREE.MeshStandardMaterial({map:st(d),emissiveMap:st(d),emissive:0xffffff,emissiveIntensity:.35,roughness:.5}));const g1=new THREE.BoxGeometry(2,.75,.06);
  for(let r=0;r<ROWS;r++)for(let a=0;a<AVES;a++){const m=new THREE.Mesh(g1,mats[0]);m.position.set(AX(a)-7.3,3.1,ZS(r)-BLOCK+2.5);S.add(m);const p=new THREE.Mesh(new THREE.CylinderGeometry(.05,.05,3.5,8),get('Painted iron'));p.position.set(AX(a)-7.3,1.75,ZS(r)-BLOCK+2.4);S.add(p)}}
 shelter(){const s=new THREE.Group();for(const p of kit.shelter){const m=new THREE.Mesh(p.geo,p.mat);m.castShadow=m.receiveShadow=true;s.add(m)}s.position.set(SH.x,.15,SH.z);this.scene.add(s);
  const t=sign(1024,160,(g,w,h)=>{g.fillStyle='#f3c31c';g.fillRect(0,0,w,h);g.fillStyle='#14120c';g.font='bold 104px Arial';g.textAlign='center';g.textBaseline='middle';g.fillText('PUBLIC SHELTER',w/2,h/2+6)});const m=new THREE.Mesh(new THREE.PlaneGeometry(4.55,.62),new THREE.MeshBasicMaterial({map:t}));m.position.set(SH.x,2.975,SH.z+.17);this.scene.add(m);
  const wall=new THREE.Mesh(new THREE.BoxGeometry(4.6,4.4,.3),get('Stone trim'));wall.position.set(SH.x,-2.05,SH.z-8.2);const door=new THREE.Mesh(new THREE.PlaneGeometry(1.9,2.3),new THREE.MeshBasicMaterial({color:0xffc27a}));door.position.set(SH.x,-2.5,SH.z-8.03);const floor=new THREE.Mesh(new THREE.BoxGeometry(4.4,.2,2.4),walk);floor.position.set(SH.x,-3.85,SH.z-7.2);this.scene.add(wall,door,floor);
  // tall green beam so the entrance can be found from far away
  this.beam=new THREE.Mesh(new THREE.CylinderGeometry(.3,.5,90,12,1,true),new THREE.MeshBasicMaterial({color:0x2cff7a,transparent:true,opacity:.10,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide,fog:false}));this.beam.position.set(SH.x,46,SH.z);this.scene.add(this.beam);
  
  for(const s of[-1,1])box(SH.x+s*2.2-.15,SH.z,SH.x+s*2.2+.15,SH.z-8,1.8);box(SH.x-2.3,SH.z-7.95,SH.x+2.3,SH.z-8.2,-1)}}
