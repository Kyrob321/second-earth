// The other New York, hanging upside down over yours. It shows through once the light has gone, and comes lower until the two cities touch.
import * as THREE from 'three'; import {AX,PITCH,ROW,ROWS,ZS,ESB,SHIP,AVES,SEED} from './layout.js'; import {noise} from './materials.js';
const sst=THREE.MathUtils.smoothstep,L=THREE.MathUtils.lerp;
export class Hang{constructor(scene){let s=(SEED*31+7)%2147483646+1;const r=()=>(s=s*48271%2147483647)/2147483647,B=[],add=(x,z,w,d,l,top=0)=>B.push([x,z,w,d,l,top,r()]);
  for(let a=-9;a<AVES+8;a++)for(let q=a<-1||a>=AVES?7:-1;q<ROWS+(a<-1||a>=AVES?5:1);q++)for(const side of[-1,1])for(let i=0;i<3;i++){const x=AX(a)+(side<0?20:PITCH-20),z=ZS(q)-11-i*21;if(Math.hypot(x-SHIP.x,z-SHIP.z)<120||(a===ESB.a-1||a===ESB.a)&&q===ESB.r)continue;const w=15+r()*3,d=15+r()*5,l=60+Math.pow(r(),1.7)*125;add(x,z,w,d,l);if(l>90){const h=12+r()*16;add(x,z,w*.74,d*.74,l+h);add(x,z,w*.48,d*.48,l+h*1.7);if(r()<.55)add(x,z,.9,.9,l+h*1.7+16+r()*18,1)}else{add(x+(r()-.5)*5,z+(r()-.5)*5,w*.4,d*.35,l+3.5);if(r()<.5)add(x+(r()-.5)*8,z+(r()-.5)*8,3,3,l+6)}}
  // the Empire State Building, point down
  {const x=AX(ESB.a)-24,z=ZS(ESB.r)-32;for(const[w,d,l,t]of[[34,50,90],[27,38,150],[20,28,200],[12,14,216],[7,7,232],[2.2,2.2,262,1]])add(x,z,w,d,l,t||0)}
  const g=new THREE.InstancedBufferGeometry(),b=new THREE.BoxGeometry(1,1,1);b.translate(0,-.5,0);for(const k of['position','normal'])g.setAttribute(k,b.attributes[k]);g.setIndex(b.index);const p=new Float32Array(B.length*4),q=new Float32Array(B.length*3);B.forEach((o,i)=>{p.set(o.slice(0,4),i*4);q.set(o.slice(4),i*3)});g.setAttribute('a',new THREE.InstancedBufferAttribute(p,4));g.setAttribute('b',new THREE.InstancedBufferAttribute(q,3));g.instanceCount=B.length;
  this.u={y:{value:500},k:{value:0},t:{value:0},f:{value:0},far:{value:0},n:{value:noise},hz:{value:new THREE.Color()}};
  const m=this.m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:this.u,transparent:true,vertexShader:`attribute vec4 a;attribute vec3 b;varying vec3 P,N,W;varying vec3 I;uniform float y;void main(){P=position*vec3(a.z,b.x,a.w);N=normal;I=vec3(b.y,b.z,b.x);W=vec3(a.x,y,a.y)+P;gl_Position=projectionMatrix*viewMatrix*vec4(W,1.);}`,
  fragmentShader:`varying vec3 P,N,W,I;uniform float y,k,t,f,far;uniform sampler2D n;uniform vec3 hz;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2))+I.y*91.)*43758.5);}
  void main(){float dn=-P.y,D=length(W-cameraPosition);vec2 c=vec2(abs(N.x)>.5?W.z:W.x,W.y-y);float n1=texture2D(n,vec2(c.x*.006+I.y,c.y*.006+t*.01)).r,n2=texture2D(n,W.xz*.0016+t*.004).r;
   // it comes through like a mirage: solid at the tips, gone where the other ground would be
   float al=smoothstep(8.,75.,dn+(n1-.5)*40.)*smoothstep(.0,.35,k*1.35-n2)*smoothstep(900.+far,380.+far,D);if(al<.01)discard;
   vec3 wall=mix(vec3(.006,.010,.022),vec3(.022,.024,.034),I.y)*(.5+.5*abs(N.x))*(.8+.4*n1);
   // the burning planet lights the sides that face it, more so near the tips
   wall+=(vec3(.16,.045,.012)*max(0.,-N.z)+vec3(.09,.026,.008)*step(N.y,-.5))*f*(.6+.8*n1);
   vec3 col=wall;if(I.x<.5&&abs(N.y)<.5){vec2 q=c/vec2(2.3,3.6),i=floor(q),z=fract(q);float fw=max(fwidth(q.x),fwidth(q.y)),w=smoothstep(.16,.24,z.x)*smoothstep(.84,.76,z.x)*smoothstep(.2,.3,z.y)*smoothstep(.86,.76,z.y);w=mix(w,.36,smoothstep(.35,1.1,fw));float r=h(i),fl=h(vec2(i.y,I.y*7.)),on=mix(step(.72-.35*step(.86,fl),r),.27,smoothstep(.5,1.4,fw));col=mix(col,wall*.4+vec3(.004,.007,.014),w);col+=w*on*mix(vec3(.16,.40,.72),vec3(.75,.42,.15),step(.70,h(i.yx+3.)))*(.25+.6*h(i+9.));}
   if(I.x>.5)col=vec3(.01,.014,.024)+vec3(1.,.08,.05)*smoothstep(3.,0.,I.z-dn)*(.6+.6*sin(t*2.5+I.y*20.));
   // the edge between the two worlds, the same blue as the tears in the street
   float e=smoothstep(.34,.0,abs(al-.42))*(1.-al)*k;col+=vec3(.12,.42,1.)*e*.5;col=mix(col,hz*.55+vec3(.006,.014,.036),smoothstep(140.,820.,D)*.6);gl_FragColor=vec4(col,al*.96);}`}));m.frustumCulled=false;m.renderOrder=1000;m.visible=false;scene.add(m)}
 // e: how far the run has got. end: seconds since it ended. H: when the cities meet if you lost, -1 if you are flying out and watch them meet behind you
 update(t,e,on,sky,end=0,H=8){const k=on?sst(e,.50,.64):0;this.m.visible=k>.001;if(!this.m.visible)return;const u=this.u;u.k.value=k;u.t.value=t;u.f.value=sky.u.fire.value;u.hz.value.copy(sky.u.haze.value);const q=!end?0:H<0?sst(end,.5,8.5):Math.min(1,(end/H)**1.4);u.far.value=H<0?260*q:0;u.y.value=L(L(470,335,sst(e,.5,1)),H<0?238:205,q)+Math.sin(t*.21)*1.5}}
