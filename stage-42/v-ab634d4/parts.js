import * as THREE from 'three'; import {kit} from './kit.js'; import {get} from './materials.js'; import {ground,boxes} from './world.js';
// pieces that come off crashed cars: bumpers and hoods cut from the car's own shape, wheels that roll away, and glass on the road
const R=(a,b)=>a+Math.random()*(b-a),V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),MAX=16,X=V(1,0,0),Y=V(0,1,0);
const solid=(x,z)=>boxes.some(b=>b.on&&b.h>4&&x>b.x0-.4&&x<b.x1+.4&&z>b.z0-.4&&z<b.z1+.4);
// each piece is what is left of the car after slicing it with flat planes: [axis, side, where]
const CUT={front:t=>[[2,-1,-2.02],[1,-1,.66]],rear:t=>[[2,1,2.02],[1,-1,.66]],hood:t=>[[2,1,-2.10],[2,-1,-1.14],[1,1,t==='suv'?.90:.70],[0,1,-.80],[0,-1,.80]]};
export function cut(geo,planes,c,floor=true){const g=geo.index?geo.toNonIndexed():geo,A=['position','normal','uv','uv1','wq'].filter(n=>g.attributes[n]).map(n=>[n,g.attributes[n]]),out=[],N=g.attributes.position.count;
 for(let i=0;i<N;i+=3){let P=[0,1,2].map(k=>A.flatMap(([,a])=>[...Array(a.itemSize).keys()].map(q=>a.getComponent(i+k,q))));if(!floor&&(P[0][4]+P[1][4]+P[2][4])/3<-.55)continue;
  for(const[ax,sd,w]of planes){const Q=[];P.forEach((a,k)=>{const b=P[(k+1)%P.length],da=(a[ax]-w)*sd,db=(b[ax]-w)*sd;if(da>=0)Q.push(a);if(da*db<0){const t=da/(da-db);Q.push(a.map((v,m)=>v+(b[m]-v)*t))}});P=Q;if(!P.length)break}
  for(let k=1;k+1<P.length;k++)out.push(P[0],P[k],P[k+1])}
 const o=new THREE.BufferGeometry();let at=0;for(const[n,a]of A){const s=a.itemSize,d=new Float32Array(out.length*s);out.forEach((v,m)=>{for(let q=0;q<s;q++)d[m*s+q]=v[at+q]});o.setAttribute(n,new THREE.BufferAttribute(d,s));at+=s}
 if(!c){o.computeBoundingBox();c=o.boundingBox.getCenter(V())}o.translate(-c.x,-c.y,-c.z);o.userData.c=c;return o}
export class Parts{constructor(scene,world){this.l=[];this.b={};const body=get('car_body');
  const mk=(k,L)=>{this.b[k]={g:L[0][0],m:L.map(([g,mat,tint])=>{g.setAttribute('dm',new THREE.InstancedBufferAttribute(new Float32Array(MAX*4),4));g.setAttribute('cid',new THREE.InstancedBufferAttribute(new Float32Array(MAX),1));const m=new THREE.InstancedMesh(g,mat,MAX);m.frustumCulled=false;m.castShadow=m.receiveShadow=true;m.count=0;m.userData.tint=tint;scene.add(m);return m})}};
  const two=body.clone();two.userData={};two.onBeforeCompile=body.onBeforeCompile;two.customProgramCacheKey=()=>body.customProgramCacheKey()+'two';two.side=THREE.DoubleSide;
  for(const t of['sedan','suv']){const g=kit[t].find(p=>p.mat===body).geo;for(const k in CUT)mk(t+k,[[cut(g,CUT[k](t),null,false),two,true]]);
   const w=[[0,1,.5],[2,-1,0]],c=V(.80,t==='suv'?.385:.335,t==='suv'?-1.45:-1.42);mk(t+'wheel',kit[t].filter(p=>p.mat===get('Tyre')||p.mat===get('Chrome')).map(p=>[cut(p.geo,w,c),p.mat,false]))}
  {const c=V(.80,.40,-2.36),near=[[0,1,.45],[2,1,-2.36-.44],[2,-1,-2.36+.44],[1,-1,.86]];mk('vanwheel',kit.van.filter(p=>p.mat===get('Tyre')||p.mat===get('Chrome')).map(p=>[cut(p.geo,near,c),p.mat,false]))}
  const P=[],N=[];for(let i=0;i<70;i++){const a=R(0,6.28),r=Math.sqrt(Math.random())*1.5,s=R(.012,.035),q=R(0,6.28);for(const k of[0,2.1,4.2]){P.push(Math.cos(a)*r+Math.cos(q-k)*s,.012+R(0,.012),Math.sin(a)*r+Math.sin(q-k)*s);N.push(R(-.3,.3),1,R(-.3,.3))}}
  const gg=new THREE.BufferGeometry();gg.setAttribute('position',new THREE.Float32BufferAttribute(P,3));gg.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));
  mk('glass',[[gg,new THREE.MeshStandardMaterial({color:0xa9c4c0,roughness:.08,metalness:.55,envMapIntensity:2,side:THREE.DoubleSide}),false]]);this.b.glass.m[0].castShadow=false;
  world.onPart=(v,k,at,rest)=>this.drop(v,k,at,rest);for(const a of world.lost.splice(0))this.drop(...a)}
 drop(v,k,at,rest){const y=ground(v.x,v.z);if(k==='glass'){this.put({k,x:v.x+R(-.8,.8),y:y+.005,z:v.z+R(-.8,.8),q:new THREE.Quaternion().setFromAxisAngle(Y,R(0,6)),rest:1,v});return}
  const n=v.ty+k,c=k==='wheel'?at:this.b[n].g.userData.c,p=c.clone().applyQuaternion(v.q),out=V(p.x,0,p.z).normalize(),s=R(2.5,5.5);
  const o={k:n,w:k==='wheel',x:v.x+p.x,y:Math.max(y+.3,v.y+p.y),z:v.z+p.z,q:v.q.clone(),vx:out.x*s+(v.body?.vx||0)*.6,vy:R(2,4.5),vz:out.z*s+(v.body?.vz||0)*.6,ax:V(R(-1,1),R(-1,1),R(-1,1)).normalize(),sp:R(3,8),c:v.c,v,t:0};
  if(rest){o.x+=out.x*R(1.2,2.4);o.z+=out.z*R(1.2,2.4);if(solid(o.x,o.z))return;this.settle(o);o.q.copy(o.tq);o.y=o.ty}this.put(o)}
 put(o){const same=this.l.filter(q=>q.k===o.k);if(same.length>=MAX)this.l.splice(this.l.indexOf(same[0]),1);this.l.push(o)}
 // lie flat on the road: wheels on their side, bumpers upright, hoods as they are
 settle(o){const a=R(0,6.28),q=new THREE.Quaternion().setFromAxisAngle(Y,a);if(o.w)q.multiply(new THREE.Quaternion().setFromAxisAngle(V(0,0,1),Math.PI/2));else if(!/hood/.test(o.k))q.multiply(new THREE.Quaternion().setFromAxisAngle(X,R(-.04,.04)));else if(Math.random()<.5)q.multiply(new THREE.Quaternion().setFromAxisAngle(V(0,0,1),Math.PI));
  const ys=[];const p=this.b[o.k].g.attributes.position,t=V();for(let i=0;i<p.count;i++)ys.push(t.fromBufferAttribute(p,i).applyQuaternion(q).y);const lo=ys.sort((a,b)=>a-b)[(ys.length*(o.w?0:.05))|0];o.tq=q;o.ty=ground(o.x,o.z)-lo-.01;o.rest=1;o.set=0}
 update(dt,p,grav=1){const n={},M=new THREE.Matrix4(),e=V(),q=new THREE.Quaternion(),one=V(1,1,1);for(const o of this.l){
   if(!o.rest){o.t+=dt;const nx=o.x+o.vx*dt,nz=o.z+o.vz*dt;if(solid(nx,nz)){o.vx*=-.35;o.vz*=-.35}else{o.x=nx;o.z=nz}o.vy-=11*grav*dt;o.y+=o.vy*dt;const g=ground(o.x,o.z)+(o.w?.34:.12),v=Math.hypot(o.vx,o.vz);
     if(o.roll){o.y=Math.max(o.y,g);if(o.y===g)o.vy=Math.max(0,o.vy);const f=Math.exp(-.45*dt);o.vx*=f;o.vz*=f;o.a+=v/.335*dt;q.setFromAxisAngle(Y,Math.atan2(o.vx,o.vz)).multiply(new THREE.Quaternion().setFromAxisAngle(X,o.a));o.q.slerp(q,1-Math.exp(-dt*12));if(v<1||o.t>9)this.settle(o)}
     else{o.q.premultiply(q.setFromAxisAngle(o.ax,o.sp*dt));if(o.y<g){o.y=g;o.vy*=-.32;o.vx*=.7;o.vz*=.7;o.sp*=.5;if(o.w){o.roll=1;o.a=0}else if(Math.abs(o.vy)<1.2||o.t>6)this.settle(o)}}}
   else if(o.tq&&o.set<1){o.set+=dt;const k=1-Math.exp(-dt*9);o.q.slerp(o.tq,k);o.y+=(o.ty-o.y)*k}
   if(Math.hypot(o.x-p.x,o.z-p.z)>75)continue;const B=this.b[o.k],i=n[o.k]??=0;n[o.k]++;M.compose(e.set(o.x,o.y,o.z),o.q,one);for(const m of B.m){m.setMatrixAt(i,M);if(m.userData.tint)m.setColorAt(i,o.c)}}
  for(const k in this.b)for(const m of this.b[k].m){m.count=n[k]||0;if(m.count){m.instanceMatrix.needsUpdate=true;if(m.instanceColor)m.instanceColor.needsUpdate=true}}}}
