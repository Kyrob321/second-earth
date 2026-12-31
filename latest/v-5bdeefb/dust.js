// The dust a falling building throws out: a wall of it rolls both ways along the avenue, swallows whoever it catches, thins out, and leaves everything grey.
// Drawn as a real volume: post.js marches through it, so it wraps round cars and people and hides what is behind it.
import * as THREE from 'three'; import {AX,ROW,BLOCK,FRONT,aveOf} from './layout.js'; import {W} from './surface.js'; import {TUN} from './world.js';
const ss=THREE.MathUtils.smoothstep,R=(a,b)=>a+Math.random()*(b-a);
const reach=t=>66*(1-Math.exp(-t/4.2)),thick=t=>ss(t,0,.5)*(1-.45*ss(t,4,8))*(1-ss(t,7,17)),V4=()=>new THREE.Vector4(0,0,0,0);
export const DU={d:{value:[V4(),V4()]},uN:W.uN,uT:W.uT,amb:{value:new THREE.Color(1,1,1)},sd:W.uSd,sc:W.uSc,fire:{value:0},steps:{value:18}};
// d: middle of the avenue, where it fell, how far the front has come, how thick
export const DUST=`uniform vec4 d[2];uniform sampler2D uN;uniform float uT,fire,steps;uniform vec3 amb,sd,sc;
 // noise with real height: two flat slices blended, so billows are round and not smeared
 float n3(vec3 p,float s,float h){float y=p.y/h,i=floor(y),f=y-i;f=f*f*(3.-2.*f);vec2 q=p.xz*s;return mix(textureLod(uN,q+i*vec2(.37,.71),0.).r,textureLod(uN,q+(i+1.)*vec2(.37,.71),0.).r,f);}
 float dens(vec3 p,bool fine){float o=0.;for(int i=0;i<2;i++){vec4 c=d[i];if(c.w<.01)continue;float s=abs(p.z-c.y),dx=abs(p.x-c.x);
  vec3 q=vec3(p.x+c.x,p.y-uT*.9,p.z*sign(p.z-c.y)-c.z*.8);float n=textureLod(uN,q.xz*.021,0.).r-.51,m=n3(q,.055,2.8)-.51,k=fine?n3(q+7.,.16,1.1)-.51:0.;
  float f=c.z-s+n*13.+m*12.+k*6.,h=(mix(7.,13.,smoothstep(0.,26.,s))+n*12.+m*13.+k*6.)*sqrt(clamp(f/8.,0.,1.));
  // walls hold it in; at a cross street it spills a little way round the corner
  float z=-(p.z-4.2),r=z-floor(z/${ROW.toFixed(1)})*${ROW.toFixed(1)},open=smoothstep(${(BLOCK+4).toFixed(1)},${(BLOCK+5).toFixed(1)},r)*smoothstep(${ROW.toFixed(1)},${(ROW-1).toFixed(1)},r),e=mix(1.-smoothstep(${FRONT.toFixed(1)},${(FRONT+.6).toFixed(1)},dx),1.-smoothstep(${FRONT.toFixed(1)},${(FRONT+13).toFixed(1)},dx+n*8.),open);
  o=max(o,smoothstep(0.,2.2,h-p.y)*smoothstep(0.,1.6,f)*e*c.w*clamp(1.+m*2.2+k*1.6,.12,1.6)*mix(.5,1.,smoothstep(26.,0.,c.z-s)));}return o;}
 // colour and how much of what is behind it is hidden
 vec4 dust(vec3 o,vec3 r,float far,float j){float lo=1e9,hi=0.;for(int i=0;i<2;i++){vec4 c=d[i];if(c.w<.01)continue;vec3 a=vec3(c.x-24.,-.5,c.y-c.z-8.),b=vec3(c.x+24.,20.,c.y+c.z+8.),x=(a-o)/r,y=(b-o)/r,n=min(x,y),m=max(x,y);float t0=max(max(n.x,n.y),max(n.z,0.)),t1=min(min(m.x,m.y),m.z);if(t1>t0){lo=min(lo,t0);hi=max(hi,t1);}}
  hi=min(hi,far);if(hi<=lo)return vec4(0.);hi=min(hi,lo+70.);float T=1.,L=hi-lo;vec3 C=vec3(0.);float pv=0.;
  for(float i=0.;i<24.;i++){if(i>=steps)break;float u=(i+j)/steps,t=u*u*L,dt=max(.05,2.*u*L/steps);vec3 p=o+r*(lo+t);float a=dens(p,true);if(a>.004){float b=dens(p+vec3(sd.x*2.5,3.2,sd.z*2.5),false),k=exp(-a*dt*.22),up=clamp(p.y/13.,0.,1.);
    vec3 l=amb*(.24+.46*up)*(.45+.9*(1.-b))+sc*.16*(1.-b)*(.3+.7*up)+vec3(.55,.16,.03)*fire*(1.-up)*.10;C+=T*(1.-k)*l*vec3(.62,.545,.455);T*=k;if(T<.02)break;}}
  return vec4(C,1.-T);}`;
export class Dust{constructor(o){Object.assign(this,o);this.l=[];this.on=0;this.i=0}
 start(b){const X=AX(aveOf(b.x-b.side*6));if(this.l.length>1)this.l.shift();this.l.push({X,z:b.z,t:0})}
 // how thick it is at a spot, without the ragged edges
 at(x,z,y=1.7){let o=0;for(const q of this.l){const dx=Math.abs(x-q.X);if(dx>FRONT+(this.open(z)?7:.2)||y>12)continue;o=Math.max(o,ss(reach(q.t)-Math.abs(z-q.z),-1,3)*thick(q.t))}return o}
 open(z){const k=-(z-4.2),r=k-Math.floor(k/ROW)*ROW;return r>BLOCK+4.5}
 update(dt,p,T){const G=this.G,out=!G.under&&!G.other&&!TUN.on&&G.state!=='title';for(let i=this.l.length-1;i>=0;i--){const q=this.l[i];q.t+=dt;if(q.t>150)this.l.splice(i,1)}
  let on=0;for(let i=0;i<2;i++){const q=this.l[i],v=DU.d.value[i],s=W.uDs.value[i];if(!q||!out){v.w=0;s.w=0;continue}v.set(q.X,q.z,reach(q.t),thick(q.t));s.set(q.X,q.z,reach(q.t),ss(q.t,.3,4)*(1-ss(q.t,90,150)));if(v.w>.01)on=1}this.on=on;
  // people it catches run from it and come out grey
  for(const q of this.l){if(!out||q.t>12)continue;const f=reach(q.t);for(const c of this.ppl.c){if(c.tn||c.fix||Math.abs(c.x-q.X)>FRONT+1)continue;const s=Math.abs(c.z-q.z);if(s<f)c.ash=Math.min(1,(c.ash||0)+dt*.7);if(s<f+30&&!c.follow&&!c.pal)c.dir=c.z<q.z?-1:1}}
  const k=G.state==='run'&&out&&!G.shop&&!G.carry?this.at(p.x,p.z,p.y):0;G.inDust=k;
  // caught in it: you cannot get your breath back, and running takes more of it
  if(k>.35&&!(G.wind>0)){G.stam=Math.max(0,Math.min(G.stam,this.st??1)-dt*.07*k);this.tc=(this.tc||0)+dt;if((this.cn=(this.cn??.8)-dt)<0){this.cn=R(1.6,3.2);this.au.cough()}if(!this.said2&&this.tc>.7){this.said2=1;this.say('You can hardly breathe in this. Keep moving, or get indoors.',3.2,1)}}
  this.st=G.stam;
  if(!this.said&&k<.1&&G.state==='run'&&!G.shop)for(const q of this.l){const s=Math.abs(p.z-q.z),f=reach(q.t);if(q.t>.25&&q.t<5&&Math.abs(p.x-q.X)<FRONT+1&&s>f&&s<f+48){this.said=1;this.say('Dust is coming. Outrun it, turn a corner, or get into a deli.',3.6,1);break}}
  this.au.dust(out?Math.max(k,...this.l.map(q=>q.t<8?.8*(1-ss(Math.abs(Math.abs(p.z-q.z)-reach(q.t)),0,40))*(1-ss(q.t,4,8)):0),0):0)}}
