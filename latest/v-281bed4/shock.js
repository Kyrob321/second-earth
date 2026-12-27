// The first shock: the street stands filming the sky, then the sound of the two worlds touching air rolls up the avenue and everyone runs.
import * as THREE from 'three'; import {AX,FRONT,aveOf} from './layout.js'; import {W} from './surface.js';
const R=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a),ss=THREE.MathUtils.smoothstep,NG=320,NL=72,NP=24;
export const SEE=12.5,GO=15.5,VEL=58,FAR=165; // seconds into the run: the flash, the wave sets off, how fast, from how far
export class Shock{constructor(scene){this.sc=scene;W.uShk.value=-1e5;this.t=-1;this.st='calm';this.gl=[];this.gi=0;
  // broken glass: thin slivers that flash as they turn
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute([-.5,-.5,0,.5,-.35,0,.12,.6,0],3));
  this.gu={amb:{value:new THREE.Color(1,1,1)}};this.gm=new THREE.InstancedMesh(g,new THREE.ShaderMaterial({side:THREE.DoubleSide,transparent:true,depthWrite:false,uniforms:this.gu,vertexShader:'varying vec3 N,P;void main(){vec4 w=instanceMatrix*vec4(position,1.);P=w.xyz;N=normalize(mat3(instanceMatrix)*vec3(0.,0.,1.));gl_Position=projectionMatrix*viewMatrix*w;}',
   fragmentShader:'varying vec3 N,P;uniform vec3 amb;void main(){vec3 v=normalize(cameraPosition-P);float s=pow(abs(dot(N,normalize(v+vec3(.12,.75,-.66)))),26.);gl_FragColor=vec4(amb*(vec3(.34,.46,.50)+vec3(3.2,3.,2.6)*s),min(1.,.34+s));}'}),NG);this.gm.frustumCulled=false;this.gm.count=0;this.gm.visible=false;this.gm.renderOrder=1480;scene.add(this.gm);
  // hazard lights on cars whose alarm has gone off
  const q=new THREE.InstancedBufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));q.setIndex([0,1,2,0,2,3]);this.la=new THREE.InstancedBufferAttribute(new Float32Array(NL*4),4);q.setAttribute('l',this.la);q.instanceCount=0;
  this.lm=new THREE.Mesh(q,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:'attribute vec4 l;varying vec2 u;varying float a;void main(){u=position.xy;a=l.w;vec4 v=viewMatrix*vec4(l.xyz,1.);float d=-v.z;v.xyz*=1.-.22/max(d,.5);v.xy+=position.xy*(.30+d*.006);a*=smoothstep(.6,2.5,d);gl_Position=projectionMatrix*v;}',
   fragmentShader:'varying vec2 u;varying float a;void main(){float d=length(u);if(d>1.)discard;float c=smoothstep(.26,.10,d),h=pow(1.-d,3.);gl_FragColor=vec4((vec3(4.,1.5,.16)*c+vec3(1.1,.34,.02)*h)*a,1.);}'}));this.lm.frustumCulled=false;this.lm.visible=false;scene.add(this.lm);
  // phones held up to film it: a dark back, and the sky on the screen
  const pb=new THREE.BoxGeometry(.076,.156,.009);this.pm=new THREE.InstancedMesh(pb,new THREE.ShaderMaterial({vertexShader:'varying vec3 N,V;varying vec2 u;void main(){N=normal;u=uv;vec4 w=instanceMatrix*vec4(position,1.);V=normalize(cameraPosition-w.xyz)*mat3(instanceMatrix);gl_Position=projectionMatrix*viewMatrix*w;}',
   fragmentShader:'varying vec3 N,V;varying vec2 u;void main(){vec3 c=vec3(.018)+.10*pow(1.-abs(dot(N,normalize(V))),3.);if(N.z>.5){vec2 e=min(u,1.-u)*vec2(.076,.156);float m=smoothstep(.003,.0042,min(e.x,e.y));vec2 q=(u-vec2(.52,.60))*vec2(1.,2.05);float d=length(q);vec3 s=mix(vec3(.55,.66,.80),vec3(.16,.34,.72),u.y);s=mix(s,mix(vec3(.10,.26,.52),vec3(.50,.62,.74),smoothstep(-.2,.3,q.y+q.x*.6)),smoothstep(.31,.29,d));float b=step(u.y,.34+.12*step(.76,u.x)+.16*step(u.x,.22));s=mix(s,vec3(.10,.085,.075),b);s+=vec3(.9,.05,.03)*smoothstep(.045,.03,length((u-vec2(.5,.08))*vec2(1.,2.05)));c=mix(c,s*1.15,m);}gl_FragColor=vec4(c,1.);}'}),NP);this.pm.frustumCulled=false;this.pm.count=0;scene.add(this.pm);
  this.M=new THREE.Matrix4();this.Q=new THREE.Quaternion();this.V=new THREE.Vector3();this.S=new THREE.Vector3()}
 glass(x,y,z,vx,n){for(let i=0;i<n;i++){const o={x:x+R(-.2,.2),y:y+R(-.7,.7),z:z+R(-1.1,1.1),vx:vx*R(.5,2.4),vy:R(-.5,2.2),vz:R(1,7),s:R(.05,.20),q:new THREE.Quaternion().setFromEuler(new THREE.Euler(R(6),R(6),R(6))),ax:new THREE.Vector3(R(-1,1),R(-1,1),R(-1,1)).normalize(),w:R(4,14),d:0};this.gl[this.gi++%NG]=o}}
 // has the wave gone past here yet
 passed(z){return this.st==='done'||this.st==='roll'&&z<this.z}
 update(dt,o){const{G,pl,T,fx,au,say,world,ppl,birds,amb}=o,run=G.state==='run',S=G.t,out=!G.under&&!G.other;this.gu.amb.value.copy(amb);
  if(this.st==='calm'&&run){if(S>GO+4){this.st='done';this.z=1e5;this.quiet=1}else if(S>SEE&&!this.fl){this.fl=1;if(out){G.flash=Math.max(G.flash,.5);say('Something hit the sky. Wait for the sound.',2.8)}}if(this.st==='calm'&&S>GO){this.st='roll';this.t=0;this.z=pl.z-FAR;this.z0=this.z;if(out){au.sweep(26,64,2.8,.5);au.burst(.5,170,3.2)}}}
  if(this.st==='roll'){this.t+=dt;const a=this.z,z=this.z+=VEL*dt,X=AX(aveOf(pl.x)),d=pl.z-z;
   if(out){G.quake=Math.max(G.quake,.75*ss(d,120,0)*(d>-30?1:0));
    // the dust it pushes ahead of itself, and glass out of the walls beside it
    if((this.n=(this.n||0)-dt)<0){this.n=.055;const far=ss(d,20,110);for(const[x,y]of[[-8,1.5],[-2.5,1.5],[3,1.5],[8,1.5],[-5,6],[5,6],[0,11]])if(y<9||far>.2)fx.soft.add({x:X+x+R(-2,2),y:y+R(0,2.5),z:z+R(-5,1)-y*.7,vx:R(-1,1),vy:R(.6,2.8),vz:R(22,34),s:R(2.2,3.4)*(1+far*.7),g:R(2.4,4.4),l:R(1.3,2.7),c:1,a:R(.34,.55)*(.55+.45*far)})}
    for(const b of world.blds)if(!b.gone&&b.z>a&&b.z<=z&&Math.abs(b.x-pl.x)<24&&Math.abs(b.z-pl.z)<75){const x=b.x-b.side*.35;for(let k=0;k<4;k++)this.glass(x,k<2?2:R(5,Math.min(26,b.h*.8)),b.z+R(-b.w*.42,b.w*.42),-b.side*2.2,d<50?8:4);if(R()<.4)fx.debris(b.x-b.side,R(9,16),b.z,-b.side*3,3,4,.8)}
    if(d<=0&&!this.hit){this.hit=1;G.quake=1.35;G.dust=Math.max(G.dust||0,.85);G.jolt=1;au.burst(1.5,900,1.6);au.burst(1.5,150,3.4);au.sweep(110,24,2.2,.8);au.tone(3100,4.5,.012,.25,'sine');au.crumble();birds.burst(pl);say('Everybody, run!',2.6,1)}}else if(d<=0&&!this.hit){this.hit=1;G.quake=Math.max(G.quake,.6);if(G.under)au.sweep(60,28,2,.4)}
   // alarms start as it goes by
   for(const v of world.veh)if(!v.al&&!v.body&&v.z>a&&v.z<=z&&v.ty!=='bus'&&!v.flash&&(v.id*7+3)%10<6){v.al=S+R(26,60);v.ap=R(1);v.ak=(v.id%5)}
   if(z>Math.max(pl.z+110,30)){this.st='done';this.z=1e5}}
  W.uShk.value=!out||G.state==='title'?-1e5:this.st==='calm'?-1e5:this.z;ppl.shock=this;
  // hazard lights and the noise they make
  let n=0,L=this.la.array;if(this.st!=='calm'&&!this.quiet&&out&&run){const near=[];for(const v of world.veh){if(!v.al)continue;if(S>v.al||v.body||v.gone){v.al=0;continue}const dx=v.x-pl.x,dz=v.z-pl.z,d=Math.hypot(dx,dz);if(d>95)continue;near.push([d,v,dx]);const on=ss(Math.sin((T*1.45+v.ap)*6.283),-.1,.35);if(on<.02||n>NL-4)continue;const w=v.ty==='van'?.95:.80,l=v.ty==='van'?3.02:2.16,h=v.ty==='sedan'?.66:v.ty==='suv'?.84:.9;for(const sx of[-1,1])for(const sz of[-1,1]){this.V.set(sx*w,h,sz*l).applyQuaternion(v.q);L.set([v.x+this.V.x,v.y+this.V.y,v.z+this.V.z,on],n++*4)}}
   if((this.an=(this.an||0)-dt)<0){this.an=.36;this.ab=!this.ab;near.sort((a,b)=>a[0]-b[0]);for(const[d,v,dx]of near.slice(0,3))au.alarm(d,Math.max(-.8,Math.min(.8,(dx*Math.cos(pl.yaw)-(v.z-pl.z)*Math.sin(pl.yaw))/(d+4))),v.ak,this.ab)}}
  this.lm.geometry.instanceCount=n;this.lm.visible=n>0;if(n)this.la.needsUpdate=true;
  // slivers fall, bounce once, and lie there glinting
  this.gm.visible=out&&this.gl.length>0;if(this.gm.visible){let k=0;for(const p of this.gl){if(!p.d){p.vy-=9.8*(G.grav??1)*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.vx*=1-.7*dt;p.vz*=1-.9*dt;p.q.multiply(this.Q.setFromAxisAngle(p.ax,p.w*dt));const f=Math.abs(p.x-AX(aveOf(p.x)))>FRONT-5?.17:.03;if(p.y<f){p.y=f;if(p.vy<-2.5&&!p.b){p.b=1;p.vy*=-.22;p.vx*=.5;p.vz*=.5}else{p.d=1;p.q.setFromEuler(new THREE.Euler(-Math.PI/2+R(-.16,.16),R(-.16,.16),R(6)))}}}this.gm.setMatrixAt(k++,this.M.compose(this.V.set(p.x,p.y,p.z),p.q,this.S.set(p.s,p.s*1.5,p.s)))}this.gm.count=k;this.gm.instanceMatrix.needsUpdate=true}
  const P=ppl.phones||[];this.pm.count=Math.min(NP,P.length);for(let i=0;i<this.pm.count;i++)this.pm.setMatrixAt(i,P[i]);this.pm.visible=P.length>0;if(P.length)this.pm.instanceMatrix.needsUpdate=true}
 // draw everything once while loading, so nothing hitches later
 warm(on){for(const m of[this.gm,this.lm,this.pm])m.visible=on;this.gm.count=this.pm.count=on?1:0;this.lm.geometry.instanceCount=on?1:0}}
