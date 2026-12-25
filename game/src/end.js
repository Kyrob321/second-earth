// The losing ending: the worlds touch, and the blast comes down the street to you.
import * as THREE from 'three';
import {AX,NORTH,aveOf,crossZ,inRow,ROW,BLOCK,FRONT} from './layout.js';
const R=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a);
export const HIT=6.3, GO=1.9, FAR=250;          // seconds: the blast sets off, the blast reaches you
// The winning ending, seen from the ship: the worlds strike, and the blast crosses the city after you.
export const STRIKE=11.6, REACH=15;
export class Blast{
 constructor(scene,n){this.u={n:{value:n},t:{value:0},r:{value:1},k:{value:0},hot:{value:0},C:{value:new THREE.Vector3()},hz:{value:new THREE.Color()}};const g=new THREE.Group();this.g=g;g.visible=false;scene.add(g);
  const vs=`uniform sampler2D n;uniform float t,r,lag,tall;uniform vec3 C;varying vec2 q;varying vec3 W;varying float bu;void main(){float a=position.x*6.28318,y=position.y;float rr=max(1.,r-lag);vec2 d=vec2(sin(a),cos(a));bu=textureLod(n,vec2(position.x*9.+lag*.01,y*.35-t*.12),1.).r;float b2=textureLod(n,vec2(position.x*31.,y*.9-t*.3),0.).g;rr+=(bu-.5)*150.*(.4+y)+(b2-.5)*46.-y*y*120.;float h=tall*(.55+.9*bu);W=vec3(C.x+d.x*rr,y*h-4.,C.z+d.y*rr);q=vec2(position.x,y);gl_Position=projectionMatrix*viewMatrix*vec4(W,1.);}`;
  const fs=`uniform sampler2D n;uniform float t,k,lag,tall,hot;uniform vec3 hz;varying vec2 q;varying vec3 W;varying float bu;void main(){float s=W.x+W.z*.6;vec4 a=texture2D(n,vec2(q.x*13.+lag*.02,W.y*.0030-t*.22)),b=texture2D(n,vec2(q.x*47.+a.g*.10,W.y*.0095-t*.5)),c=texture2D(n,vec2(q.x*150.+b.r*.06,W.y*.031-t*.9));float z=a.r*.5+b.r*.32+c.g*.18;
   float al=smoothstep(1.,.62,q.y+(z-.5)*1.5);float h=clamp(1.18+hot*.42-q.y*(1.65-hot*.5)+(z-.5)*3.4,0.,1.);
   vec3 o=mix(vec3(.050,.034,.030)*(1.+2.6*z),vec3(.30,.040,.006),smoothstep(.06,.34,h));o=mix(o,vec3(1.,.20,.018),smoothstep(.30,.58,h));o=mix(o,vec3(1.6,.70,.15),smoothstep(.55,.82,h));o+=vec3(2.6,1.7,.85)*pow(h,5.);float dd=length(W-cameraPosition);o=mix(o,hz*1.4+vec3(.30,.09,.03),(1.-exp(-dd*.00042))*.55);gl_FragColor=vec4(o,al*k);}`;
  const N=260,Y=22,P=[],I=[];for(let j=0;j<=Y;j++)for(let i=0;i<=N;i++)P.push(i/N,j/Y,0);for(let j=0;j<Y;j++)for(let i=0;i<N;i++){const a=j*(N+1)+i,b=a+N+1;I.push(a,a+1,b,b,a+1,b+1)}const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(P,3));geo.setIndex(I);
  // three walls, one behind another and each taller, read as one deep front
  [[260,330],[120,220],[0,125]].forEach(([lag,tall],i)=>{const m=new THREE.Mesh(geo,new THREE.ShaderMaterial({uniforms:{...this.u,lag:{value:lag},tall:{value:tall}},vertexShader:vs,fragmentShader:fs,transparent:true,depthWrite:false,side:THREE.DoubleSide}));m.frustumCulled=false;m.renderOrder=1400+i;g.add(m)});
  // the pressure wave runs ahead of the fire: a clear dome with a bright skin
  const m=this.dome=new THREE.Mesh(new THREE.SphereGeometry(1,72,36,0,6.2832,0,1.6),new THREE.ShaderMaterial({uniforms:this.u,vertexShader:`varying vec3 N,V;void main(){vec4 w=modelMatrix*vec4(position,1.);N=position;V=cameraPosition-w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,fragmentShader:`uniform float k,t;uniform sampler2D n;varying vec3 N,V;void main(){vec3 m=normalize(N);float f=1.-abs(dot(m,normalize(V))),z=texture2D(n,vec2(atan(m.x,m.z)*1.3,m.y*1.5)).r*.6+texture2D(n,vec2(atan(m.x,m.z)*4.,m.y*5.-t*.2)).g*.4;gl_FragColor=vec4(vec3(1.,.74,.50)*(pow(f,6.)*1.1*smoothstep(.34,.68,z)+pow(f,2.5)*.10*z)*k,1.);}`,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide}));m.frustumCulled=false;m.renderOrder=1404;g.add(m)}
 // e: seconds since you boarded. az: which way the worlds touch
 update(e,az,cam,haze,T){const s=e-STRIKE;this.g.visible=s>0;if(s<=0)return 0;const u=this.u;if(!this.on){this.on=1;u.C.value.set(cam.position.x+Math.sin(az)*DEEP,0,cam.position.z-Math.cos(az)*DEEP)}
  const q=Math.min(1.12,s/(REACH-STRIKE)),r=60+(DEEP-30)*Math.pow(q,1.55);u.r.value=r;u.t.value=T;u.k.value=Math.min(1,s*2.5);u.hot.value=Math.min(1,Math.max(0,(q-.55)/.4));u.hz.value.copy(haze);const d=Math.min(DEEP*1.6,r*1.12+130*q);this.dome.position.set(u.C.value.x,-10,u.C.value.z);this.dome.scale.set(d,d*.62,d);return q}
}
const DEEP=1900;
export class Wave{
 constructor(o){Object.assign(this,o);this.n=0;this.d=FAR;this.on=false}
 start(p,under){this.on=true;this.seen=0;this.t=0;this.p={x:p.x,y:p.y,z:p.z};this.under=under;const ax=under?under.x+1.9:AX(aveOf(p.x)),off=p.x-ax;
  // on an avenue (or in the park, or the tunnel) it comes straight at you; on a cross street it comes down the avenue and turns in
  this.side=!under&&p.z>NORTH&&Math.abs(off)>FRONT?Math.sign(off):0;this.run=this.side?Math.abs(off):0;this.ax=under||p.z>NORTH?ax:p.x;this.w=under?4.6:this.side?8:p.z>NORTH?10.5:24;this.h=under?4.2:p.z>NORTH?30:20;this.base=under?p.y-1.7:0;
  this.yaw=this.side?(this.side>0?Math.PI/2:-Math.PI/2):0;this.pit=under?0:this.side?.13:.17;
  // the corner the blast comes round: the middle of this cross street
  this.cz=this.side?crossZ(Math.max(1,Math.min(16,Math.round((-p.z-BLOCK-10.2)/ROW)+1))):0;
  if(!under&&!this.side&&p.z>NORTH)this.pick=this.world.blds.filter(b=>b.a===aveOf(p.x)&&!b.gone&&p.z-b.z>34&&p.z-b.z<80).sort((a,b)=>(p.z-a.z)-(p.z-b.z))[0]}
 // a point d metres up the path from you, and the way it is heading there
 at(d){if(this.side){if(d<this.run)return{x:this.p.x-this.side*d,z:this.cz,dx:this.side,dz:0};return{x:this.ax,z:this.cz-(d-this.run),dx:0,dz:1}}return{x:this.ax,z:this.p.z-d,dx:0,dz:1}}
 // how far up the path a person at x,z is; once the front is nearer than that, it has them
 dist(x,z){if(this.side&&Math.abs(x-this.ax)>FRONT)return(this.p.x-x)*this.side;return this.side?this.run+this.cz-z:this.p.z-z}
 update(dt){if(!this.on)return 0;const t=this.t+=dt,{fx,dir,world,au}=this;
  if(!this.lit&&t>GO-.55){this.lit=1;au.wave(HIT-t)}
  if(this.pick&&t>GO+.15){fx.collapse(world,this.pick);this.pick=null}
  const k=Math.max(0,(t-GO)/(HIT-GO)),d=this.d=FAR*(1-Math.pow(k,1.25));if(k<=0)return 0;
  const near=Math.max(0,1-d/FAR),q=this.at(Math.max(-6,d)),sx=-q.dz,sz=q.dx;                       // sx,sz: across the street
  if(d>-14){this.n+=dt*(this.under?70:150);while(this.n>1){this.n--;const s=R(-1,1),y=this.h*Math.pow(R(),1.5),lag=R(0,7)+y*.25,P=this.at(d+lag),w=this.w*s,f=R(30,52);
    fx.p.push({x:P.x-P.dz*w,z:P.z+P.dx*w,y:this.base+.6+y,vx:P.dx*f+R(-3,3),vz:P.dz*f+R(-3,3),vy:R(1,9)*(this.under?.1:1),s:R(3.2,6.6)*(this.under?.36:1),g:R(1.5,4)*(this.under?.4:1),a:0,l:R(.9,1.7),h:R(.95,1.25)})}
   // dust and pieces thrown out in front
   if((this.s=(this.s||0)-dt)<0){this.s=.045;const P=this.at(Math.max(0,d-R(2,9))),w=this.w*R(-1,1);if(!this.under)fx.soft.add({x:P.x-P.dz*w,y:R(.3,3),z:P.z+P.dx*w,vx:P.dx*R(26,46),vy:R(.5,4),vz:P.dz*R(26,46),s:R(1.5,3),g:R(2,5),l:R(.8,1.6),c:1,a:.6});
    if(R()<.75)fx.debris(P.x-P.dz*w*.9,this.base+R(1,this.under?3:12),P.z+P.dx*w*.9,P.dx*R(24,42),P.dz*R(24,42),1,R()<.4?1.7:1,1)}}
  // it lights the street before it arrives
  const L=this.at(Math.max(5,d-5));fx.at=new THREE.Vector3(L.x,this.base+(this.under?2.4:9),L.z);fx.light.distance=this.under?60:130;fx.li=(this.under?300:4200*Math.min(1,.16+d/70))*(.9+.1*Math.sin(t*31));
  // cars go with it
  if(!this.under)for(const v of world.veh){if(v.fixed||v.swept)continue;const a=q.dx?Math.abs(v.z-q.z):Math.abs(v.x-q.x),b=(v.x-q.x)*q.dx+(v.z-q.z)*q.dz;if(a<this.w+3&&b>-14&&b<5){v.swept=1;dir.throw(v,q.dx*R(20,34)+R(-4,4),R(6,14),q.dz*R(20,34)+R(-4,4));v.body.w=R(3,7);if(d<120)au.thud()}}
  return near}
}
