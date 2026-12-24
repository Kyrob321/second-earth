import * as THREE from 'three'; import {Puffs} from './sky.js'; import {Batch,mtx} from './kit.js'; import {box} from './world.js'; import {AX,FRONT} from './layout.js';
const R=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a), Q0=()=>new THREE.Quaternion().setFromEuler(new THREE.Euler(R(6),R(6),R(6)));
export class Fx{constructor(scene,hook){this.hook=hook;this.puffs=new Puffs(scene,230,2,1/3.2,false);this.p=[];this.fires=[];this.met=[];
  this.rub=[0,1,2].map(i=>new Batch(scene,'rubble'+i,260));
  const tg=new THREE.BufferGeometry();tg.setAttribute('position',new THREE.Float32BufferAttribute([-1,0,0,1,0,0,0,0,1],3));this.tr=new THREE.InstancedMesh(tg,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,vertexShader:'varying float y;void main(){y=position.z;gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.);}',fragmentShader:'varying float y;void main(){float k=pow(1.-y,2.2);gl_FragColor=vec4(mix(vec3(1.,.22,.03),vec3(1.,.8,.5),k)*k*2.4,k);}'}),60);this.tr.frustumCulled=false;this.tr.count=0;scene.add(this.tr);
  this.ring=new THREE.Mesh(new THREE.CircleGeometry(1,32).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:0xff5a18,transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false}));this.ring.renderOrder=2;scene.add(this.ring);
  this.light=new THREE.PointLight(0xff7a30,0,60,1.6);scene.add(this.light);this.glow=this.light}
 boom(x,y,z,s=1){for(let i=0;i<16;i++)this.p.push({x:x+R(-1.5,1.5)*s,y:y+R(.5)*s,z:z+R(-1.5,1.5)*s,vx:R(-5,5)*s,vy:R(2,9)*s,vz:R(-5,5)*s,s:R(1,2.1)*s,g:R(.8,1.7)*s,a:0,l:R(1.1,2.2),h:1.15,q:Q0()});this.at=new THREE.Vector3(x,y+3,z);this.li=420*s;this.hook.boom(x,z,s)}
 fire(x,z,w,s=1){this.fires.push({x,z,w,s,n:0})}
 // a falling rock that lands at x,z after T seconds
 meteor(x,z,T,o={}){const a=R(-.5,.5),D=170;this.met.push({x,z,T,t:0,dx:Math.sin(a)*.5+.2,dz:-.55,D,o,s:o.s||1});if(o.near)this.hook.whistle(x,z,T)}
 // decorative streaks far away
 streak(){const a=R(-1,1),d=R(500,1300),h=R(260,700);const c=this.hook.pos();this.met.push({far:1,x:c.x+Math.sin(a)*d,y:h,z:c.z-Math.cos(a)*d,vx:R(-30,30),vy:-R(60,130),vz:R(-10,30),t:0,T:R(3,6),s:d*.0016})}
 rubble(x,z,w,n=16,big=1){for(let i=0;i<n;i++){const o=R(-1,1),q=R(-1,1),s=R(.16,.62)*big*(1.25-Math.abs(q)*.6),b=this.rub[(R(3))|0],m=new THREE.Matrix4().compose(new THREE.Vector3(x+o*w,s*.2+Math.max(0,(1-Math.abs(q)*1.3))*R(.1,1)*(n>30?1.5:0),z+q*(n>30?3.6:1.8)),Q0(),new THREE.Vector3(s,s*R(.6,1),s));b.add(m)}}
 update(dt,t,cam){let n=0;const M=new THREE.Matrix4(),v=new THREE.Vector3(),c=cam.position;
  for(let i=this.met.length-1;i>=0;i--){const m=this.met[i];m.t+=dt;let x,y,z,dx,dy,dz;
   if(m.far){m.x+=m.vx*dt;m.y+=m.vy*dt;m.z+=m.vz*dt;x=m.x;y=m.y;z=m.z;dx=-m.vx;dy=-m.vy;dz=-m.vz;if(m.t>m.T||y<20){this.met.splice(i,1);continue}}
   else{const k=1-m.t/m.T;x=m.x+m.dx*m.D*k;y=m.D*k;z=m.z+m.dz*m.D*k;dx=m.dx;dy=1;dz=m.dz;if(k<=0){this.met.splice(i,1);this.boom(m.x,.4,m.z,m.s);m.o.done?.();if(m.o.near)this.ring.material.opacity=0;continue}
    if(m.o.near){this.ring.position.set(m.x,.2,m.z);this.ring.scale.setScalar(2+4*(1-k));this.ring.material.opacity=.5*(1-k)}}
   if(n<60){const d=v.set(dx,dy,dz).normalize().clone(),to=new THREE.Vector3(c.x-x,c.y-y,c.z-z),sd=new THREE.Vector3().crossVectors(d,to).normalize(),w=m.far?m.s:.9*m.s,l=m.far?m.s*34:22*m.s;M.makeBasis(sd.multiplyScalar(w),new THREE.Vector3(0,1,0),d.multiplyScalar(l)).setPosition(x,y,z);this.tr.setMatrixAt(n++,M)}}
  this.tr.count=n;this.tr.instanceMatrix.needsUpdate=true;
  let gd=1e9,gf=null;for(const f of this.fires){const d=Math.hypot(f.x-c.x,f.z-c.z);if(d<gd){gd=d;gf=f}if(d>130)continue;f.n-=dt;if(f.n<0&&this.p.length<200){f.n=.13;this.p.push({x:f.x+R(-f.w,f.w),y:.2,z:f.z+R(-1.2,1.2),vx:R(-.4,.4),vy:R(1.6,3.2),vz:R(-.4,.4),s:R(.45,.95)*f.s,g:R(-.25,.12),a:0,l:R(.7,1.5),h:1.12,q:Q0()})}}
  if(gf&&gd<90){this.glow.position.set(gf.x,2.4,gf.z);this.glow.intensity=55*gf.s*(.8+.2*Math.sin(t*17)*Math.sin(t*7.3))}else this.glow.intensity=0;
  let k=0;for(let i=this.p.length-1;i>=0;i--){const p=this.p[i];p.a+=dt/p.l;if(p.a>=1){this.p.splice(i,1);continue}const dr=Math.exp(-2.2*dt);p.vx*=dr;p.vz*=dr;p.vy=p.vy*Math.exp(-1.1*dt)+1.2*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.s+=p.g*dt;if(k<230)this.puffs.put(k++,p.x,p.y,p.z,p.s,p.q,p.h*(1-p.a*.85),1-p.a*p.a*.75)}this.puffs.end(k,t*.35);
  this.li=(this.li||0)*Math.exp(-3.2*dt);if(this.li>this.light.intensity){this.light.intensity=this.li;if(this.at)this.light.position.copy(this.at)}}
 // seal an avenue for good
 seal(b){const X=AX(b.a);this.rubble(X,b.z,FRONT-1.2,b.kind==='collapse'?170:110,b.kind==='collapse'?1.7:1.25);for(const x of[-7,-2.4,2.4,7])this.fire(X+x,b.z+R(-1.5,1.5),1.7,1.25);box(X-FRONT,b.z-2.6,X+FRONT,b.z+2.6,9)}}
