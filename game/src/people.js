import * as THREE from 'three'; import {Batch} from './kit.js'; import {AX,FRONT,HALF,NORTH} from './layout.js'; import {ground,boxes} from './world.js';
const R=(a,b)=>a+Math.random()*(b-a),N=46,m4=()=>new THREE.Matrix4(),rx=(m,a)=>m.multiply(T.makeRotationX(a)),tr=(m,x,y,z)=>m.multiply(T.makeTranslation(x,y,z)),T=m4();
// jointed civilians: ten limbs each, posed in code
export class People{constructor(scene){const o={tint:/cloth/};this.b={torso:new Batch(scene,'p_torso',N,o),head:new Batch(scene,'p_head',N),ua:new Batch(scene,'p_uarm',N*2,o),fa:new Batch(scene,'p_farm',N*2,o),th:new Batch(scene,'p_thigh',N*2),sh:new Batch(scene,'p_shin',N*2)};
  const cols=['#2b303a','#59402f','#6d6a62','#7a2f26','#27405e','#46503c','#a39a88','#1b1c20'].map(c=>new THREE.Color(c));
  this.c=[...Array(N)].map((_,i)=>({i,k:R(.93,1.07),col:cols[i%8],ph:R(0,6),v:0,sp:R(3.6,5.4),brave:R(0,1),pose:i%3,st:'stare'}));this.placed=false}
 spawn(c,p,first){const a=AX(Math.max(0,Math.min(3,Math.round(p.x/48.4)+1)));for(let k=0;k<12;k++){const s=Math.random()<.5?-1:1,x=Math.random()<.3?a+R(-3,3):a+s*R(6.9,9.2),z=p.z+(first?R(-75,6):(Math.random()<.75?-1:1)*R(45,95));if(z>1||z<NORTH-15)continue;if(first&&Math.hypot(x-p.x,z-p.z)<6)continue;if(boxes.some(b=>b.on&&x>b.x0-.4&&x<b.x1+.4&&z>b.z0-.4&&z<b.z1+.4))continue;c.x=x;c.z=z;c.ry=R(-.35,.35);c.dir=Math.random()<.68?-1:1;return true}c.x=a;c.z=p.z-999;return false}
 update(dt,t,p,prog,quake){if(!this.placed){this.placed=true;for(const c of this.c)this.spawn(c,p,true)}
  const B=this.b,A=m4(),H=m4(),L=m4();for(const c of this.c){if(Math.abs(c.z-p.z)>105||Math.abs(c.x-p.x)>60)this.spawn(c,p,false);
   const run=prog>.06+c.brave*.34; c.st=run?'run':'stare'; if(run&&c.brave>.9&&prog<.85)c.st='cower';
   let v=0;if(c.st==='run'){v=c.sp*(quake>.5?.4:1);const nz=c.z+c.dir*v*dt,nx=c.x+(c.dx||0)*dt;let hit=false;for(const b of boxes)if(b.on&&nx>b.x0-.35&&nx<b.x1+.35&&nz>b.z0-.35&&nz<b.z1+.35){hit=true;c.hb=b;break}
     if(hit){if(c.hb.x1-c.hb.x0>9){c.dir*=-1}else c.dx=(c.x>(c.hb.x0+c.hb.x1)/2?1:-1)*2.6;c.x+=(c.dx||0)*dt}else{c.z=nz;c.x=nx;c.dx=(c.dx||0)*.96}
     if(c.z<NORTH-14){c.dir=1}if(c.z>0)c.dir=-1;const ty=c.dir<0?-(c.dx||0)*.12:Math.PI+(c.dx||0)*.12;c.ry+=Math.atan2(Math.sin(ty-c.ry),Math.cos(ty-c.ry))*Math.min(1,dt*7);
     const dx=c.x-p.x,dz=c.z-p.z,d=Math.hypot(dx,dz);if(d<.7&&d>.01){c.x+=dx/d*(.7-d);}}
   c.v+=(v-c.v)*Math.min(1,dt*5);c.ph+=dt*(c.v*1.75+.0001);const w=Math.min(1,c.v/4),s=Math.sin(c.ph),y0=ground(c.x,c.z),co=c.st==='cower'?1:0,br=Math.sin(t*1.6+c.i)*.012;
   const hip=(.855-co*.47)+Math.abs(Math.cos(c.ph))*.055*w-.03*w;A.makeRotationY(c.ry).setPosition(c.x,y0,c.z).scale(new THREE.Vector3(c.k,c.k,c.k));H.copy(A);tr(H,0,hip,0);const Q=H.clone();rx(Q,-.20*w-co*.75+(c.st==='stare'?.06:0)+br);tr(Q,0,.05,0);B.torso.set(c.i,Q,c.col);
   L.copy(Q);tr(L,0,.575,-.005);rx(L,c.st==='stare'?.42:(co?-.5:.16));B.head.set(c.i,L);
   for(const k of[0,1]){const sd=k?1:-1,f=k?s:-s,j=c.i*2+k; // arms
    let ua=-f*.95*w+br*2,fa=.18+1.25*w,out=.10;if(c.st==='stare'){if(c.pose===1&&k){ua=1.15;fa=1.5}if(c.pose===2){ua=1.9;fa=2.2;out=.35}}if(co){ua=2.3;fa=1.7;out=.1}
    L.copy(Q);tr(L,sd*.225,.49,0);L.multiply(T.makeRotationZ(sd*out));rx(L,ua);B.ua.set(j,L,c.col);tr(L,0,-.285,0);rx(L,fa);B.fa.set(j,L,c.col);
    const g=co?1.75:f*.85*w,kn=co?-2.3:-(.12+Math.max(0,Math.cos(c.ph+(k?0:Math.PI)))*1.35)*w;L.copy(H);tr(L,sd*.095,.02,0);rx(L,g);B.th.set(j,L);tr(L,0,-.375,0);rx(L,kn);B.sh.set(j,L)}}
  for(const k in B)B[k].commit(k==='torso'||k==='head'?N:N*2)}}
