import * as THREE from 'three'; import {tex,noise} from './materials.js';
const L=THREE.MathUtils.lerp, sm=THREE.MathUtils.smoothstep;
// p = 0 (it hangs there) .. 1 (impact). Keyframes match the approved look frames: .1, .55 and .9
const K=[[0,29,7,10,.1,0],[.35,31,8,15.5,.3,0],[.46,32,8,19,.5,.08],[.6,33,9,23.5,.8,.55],[.8,39,10,34,1.1,.9],[.93,46,10,48,1.6,1],[1,62,8,80,2.6,1]];
export const SUN={el:48.5*Math.PI/180,az:9.5*Math.PI/180}; const SV=new THREE.Vector3(Math.sin(SUN.az)*Math.cos(SUN.el),Math.sin(SUN.el),-Math.cos(SUN.az)*Math.cos(SUN.el)); // p, elevation, azimuth, radius, damage reach, fire
export const key=p=>{let i=0;while(i<K.length-2&&p>K[i+1][0])i++;const a=K[i],b=K[i+1],t=Math.min(1,Math.max(0,(p-a[0])/(b[0]-a[0])));return a.map((v,j)=>L(v,b[j],t))};
export class Sky{constructor(scene){const pk=tex('earth_pack.jpg'),day=tex('earth_day.jpg',true);
 this.u={dayT:{value:day},pack:{value:pk},n:{value:noise},c:{value:new THREE.Vector3()},rad:{value:.2},sun:{value:new THREE.Vector3()},hitp:{value:new THREE.Vector3()},rot:{value:new THREE.Matrix3()},reach:{value:0},fire:{value:0},haze:{value:new THREE.Color()},top:{value:new THREE.Color()},ip:{value:new THREE.Matrix4()},cw:{value:new THREE.Matrix4()},t:{value:0},flash:{value:0},sv:{value:SV},day:{value:1},ring:{value:0},warm:{value:0}};
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,1,3,-1,1,-1,3,1],3));
 const m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:this.u,depthWrite:false,depthFunc:THREE.LessEqualDepth,vertexShader:`varying vec3 d;uniform mat4 ip,cw;void main(){vec4 q=ip*vec4(position.xy,1.,1.);d=(cw*vec4(q.xyz/q.w,0.)).xyz;gl_Position=vec4(position.xy,.99999,1.);}`,
 fragmentShader:`varying vec3 d;uniform sampler2D dayT,pack,n;uniform vec3 c,sun,hitp,haze,top;uniform float rad,reach,fire,t,flash,day,ring,warm;uniform vec3 sv;uniform mat3 rot;
 float h(vec3 p){return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5);}
 void main(){vec3 v=normalize(d);float b=dot(v,c),R=sin(min(rad,1.5)),disc=b*b-(1.-R*R);float up=clamp(v.y,0.,1.);
  vec3 base=top+haze*pow(1.-up,mix(7.,3.2,day));vec3 col=base;float su=max(0.,dot(v,sv));
  float aa=max(0.,acos(clamp(b,-1.,1.))-rad);vec3 qq=normalize(v-c*b);float dq=clamp(dot(qq,sun)*.9+.35,0.,1.);float hot=exp(-pow(distance(v,sv)*2.4,2.));vec3 air=ring*(vec3(1.6,1.0,.55)*exp(-aa*60.)*(.25+3.2*hot)+vec3(.55,.42,.40)*exp(-aa*9.)*(.18+.9*hot))+vec3(.10,.34,1.)*exp(-aa*70.)*(.12+dq*.8)+vec3(.08,.25,.7)*exp(-aa*14.)*dq*.12;if(disc>0.&&b>0.){vec3 N=(v*(b-sqrt(disc))-c)/R;vec3 o=rot*N;vec2 uv=vec2(atan(o.y,o.x)/6.28319+.5,asin(clamp(o.z,-1.,1.))/3.14159+.5);float lod=rad<.35?1.2:0.;
   vec3 D=textureLod(dayT,uv,lod*.5).rgb,P=textureLod(pack,uv,lod).rgb;float cl=textureLod(pack,uv+vec2(t*.00025,0.),lod).g;
   float nd=clamp(dot(N,sun)*1.7+.10,0.,1.),face=abs(dot(N,v));float n1=textureLod(n,uv*vec2(8.,4.),0.).r;
   float dist=distance(N,hitp),dm=clamp(1.-(dist+(n1-.5)*.7)/max(reach,.001),0.,1.);
   vec3 s=mix(D,vec3(.55,.6,.66),cl)*(nd*1.4+mix(.03,.085,fire));
   float nl=pow(P.r,2.2)*(1.-nd)*(1.-cl*.8);s+=vec3(1.,.56,.24)*nl*mix(1.7,.10,fire);
   float cr=smoothstep(.74-.30*dm,1.02-.16*dm,P.b)*smoothstep(0.,.16,dm);float P2=textureLod(pack,uv*vec2(5.,4.)+n1*.012,0.).b;cr=max(cr,smoothstep(.86-.16*dm,1.02,P2)*smoothstep(.05,.45,dm)*.62);float glow=P.b*P.b*dm*dm*.45;
   float lava=pow(clamp(dm*1.25,0.,1.),3.4)*clamp(n1*2.6-.8,0.,1.);float heat=clamp(cr*1.1+glow*.45+lava,0.,1.);heat*=.88+.12*sin(t*2.+uv.x*90.);
   s*=1.-dm*.65;s+=mix(vec3(.50,.035,.002),vec3(1.,.26,.03),smoothstep(.25,.75,heat))*heat*heat*1.9+vec3(1.,.70,.36)*pow(heat,5.)*1.3;
   float rim=pow(1.-face,3.4);s+=vec3(.14,.42,1.)*rim*(nd*2.2+.18);col=s;
   float edge=smoothstep(0.,.0009/R,disc);vec3 dv=col*mix(1.,1.15,day)+base*day*.62;col=mix(base+air,dv,edge);
  }else{col+=air;
   vec3 g=v*170.,i=floor(g);float r=h(i);vec3 f=fract(g)-.5;col+=vec3(.8,.9,1.)*step(.988,r)*smoothstep(.32,.0,length(f))*r*.6*(1.-fire)*(1.-day)*smoothstep(.02,.3,up);
   col+=(vec3(30.,26.,20.)*smoothstep(.99977,.99985,su)+vec3(1.,.86,.62)*(pow(su,900.)*1.6+pow(su,60.)*.35))*max(day,.0);}
  if(v.y>.0){vec2 cu=v.xz/(v.y+.16);float cn=textureLod(n,cu*.10+t*.0006,0.).r*.62+textureLod(n,cu*.31-t*.0009,0.).g*.38;float cm=smoothstep(.54,.74,cn)*smoothstep(.02,.22,v.y);vec3 cc=mix(vec3(.030,.026,.030)+vec3(.16,.045,.01)*fire+vec3(.20,.13,.08)*ring*pow(1.-up,3.),vec3(.96,.93,.90)*(.80+.5*pow(su,6.)),day);col=mix(col,cc,cm*mix(.45,.70,day));}
  col+=vec3(1.,.38,.10)*fire*.16*exp(-pow(distance(v,normalize(vec3(c.x,.10+(c.y*0.),c.z)))*2.1,2.));
  gl_FragColor=vec4(col+flash*vec3(1.,.95,.86),1.);}`}));m.frustumCulled=false;m.renderOrder=999;scene.add(m);this.m=m;
 // contact fire: displaced balls with the same burning shader as the Blender frames
 this.puffs=new Puffs(scene,130,3,1/420,true);let s=5;const r=()=>(s=(s*48271)%2147483647)/2147483647,ga=()=>(r()+r()+r()-1.5)*.95;this.P=[...Array(130)].map(()=>({a:ga(),t:Math.pow(r(),1.5),h:.6+r()*.6,r:110+r()*190,k:r(),q:new THREE.Quaternion().setFromEuler(new THREE.Euler(r()*6,r()*6,r()*6))}))}
 update(p,t,cam,flash){const u=this.u,k=key(p),el=k[1]*Math.PI/180,az=k[2]*Math.PI/180,ra=k[3]*Math.PI/180;this.az=az;this.el=el;this.ra=ra;
  const c=u.c.value.set(Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el)),right=new THREE.Vector3(Math.cos(az),0,Math.sin(az)),up=new THREE.Vector3().crossVectors(right,c).normalize();if(up.y<0)up.negate();
  u.rad.value=ra;u.sun.value.set(0,0,0).addScaledVector(right,L(-.95,-.3,p)).addScaledVector(up,L(.3,.95,p)).addScaledVector(c,L(.62,.85,p)).normalize();
  u.hitp.value.set(0,0,0).addScaledVector(up,-L(.45,.8,sm(p,0,.5))).addScaledVector(c,-.6).addScaledVector(right,L(.62,.12,sm(p,0,.5))).normalize();u.reach.value=k[4];u.fire.value=k[5];
  const e=new THREE.Euler(-1.25+p*.35,.25,.55+t*.0015-p*.3);u.rot.value.setFromMatrix4(new THREE.Matrix4().makeRotationFromEuler(e).multiply(new THREE.Matrix4().makeRotationZ(.6)));
  u.t.value=t;u.flash.value=flash;u.ip.value.copy(cam.projectionMatrixInverse);u.cw.value.copy(cam.matrixWorld);
  const f=k[5];
  // how far the disc has slid over the sun, in degrees: <0 clear, >1 fully hidden
  this.over=(ra-Math.acos(THREE.MathUtils.clamp(c.dot(SV),-1,1)))*57.3;const nt=sm(this.over,-1.3,.9);this.dark=nt;u.day.value=1-nt;u.ring.value=nt*(1-sm(p,.52,.66));
  const w=this.warm||0;u.top.value.setRGB(L(L(.075,.10,w),L(.010,.012,f),nt),L(L(.21,.20,w),L(.012,.015,f),nt),L(L(.52,.44,w),L(.022,.030,f),nt));u.haze.value.setRGB(L(L(.50,.74,w),L(.115,.066,f),nt),L(L(.56,.52,w),L(.070,.036,f),nt),L(L(.60,.36,w),L(.060,.034,f),nt));
  let n=0;const low=el-ra,v=new THREE.Vector3();if(p>.28)for(const q of this.P){const g=sm(p,.28+q.k*.35,.5+q.k*.4);if(g<=0)continue;const sp=L(.10,.42,sm(p,.4,.85)),a=az+q.a*sp*1.6,hump=Math.exp(-Math.pow((a-az)/(sp*1.05),2)),edge=Math.max(-.02,low+Math.max(0,1-Math.cos((a-az)*1.1))*1.1),e2=edge-.05+q.t*(.05+.40*hump*sm(p,.4,.9))*q.h;v.set(Math.sin(a)*Math.cos(e2),Math.sin(e2),-Math.cos(a)*Math.cos(e2));
   const D=2600,s=q.r*g*L(.34,1.25,sm(p,.4,.85))*(1-.35*q.t)*(.30+.85*hump);this.puffs.put(n++,v.x*D+cam.position.x,v.y*D,v.z*D+cam.position.z,s,q.q,.80+.22*hump,1)}this.puffs.end(n,t*.05)}}
// burning, noise-displaced balls. used for the sky fire (large) and for street explosions and smoke (small)
export class Puffs{constructor(scene,max,det,scale,far){const g=new THREE.IcosahedronGeometry(1,far?8:4);this.att=new THREE.InstancedBufferAttribute(new Float32Array(max*2),2);g.setAttribute('ht',this.att);
 this.u={amb:{value:new THREE.Color(1,1,1)},n:{value:noise},t:{value:0},sc:{value:scale},far:{value:far?1:0}};this.m=new THREE.InstancedMesh(g,new THREE.ShaderMaterial({uniforms:this.u,vertexShader:`attribute vec2 ht;varying vec2 H;varying vec3 N,V,W;uniform sampler2D n;uniform float t;
  void main(){H=ht;vec3 p=position;vec2 k=vec2(instanceMatrix[3].x+instanceMatrix[3].z,instanceMatrix[3].y)*.0137;float a=textureLod(n,p.xy*.16+k+t*.35,1.).r+textureLod(n,p.zy*.33+k,1.).g*.6;p*=.22+a*1.02;vec4 w=modelMatrix*instanceMatrix*vec4(p,1.);W=w.xyz;N=normalize(mat3(instanceMatrix)*position);V=normalize(cameraPosition-W);gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`varying vec2 H;varying vec3 N,V,W;uniform sampler2D n;uniform vec3 amb;uniform float t,sc,far;void main(){vec3 p=W*sc;vec3 bl=abs(normalize(cross(dFdx(W),dFdy(W))));bl/=bl.x+bl.y+bl.z;vec2 o=vec2(0.,-t);
  vec4 q=texture2D(n,p.zy*.55+o)*bl.x+texture2D(n,p.xz*.55+o)*bl.y+texture2D(n,p.xy*.55+o)*bl.z;vec4 q2=texture2D(n,p.zy*2.1+o*2.)*bl.x+texture2D(n,p.xz*2.1+o*2.)*bl.y+texture2D(n,p.xy*2.1+o*2.)*bl.z;
  float f=abs(dot(normalize(N),V)),z=q.r*.68+q2.g*.32;if(f*2.6+(z-.5)*3.2-(1.-H.y)*2.2<.42)discard;
  float h=clamp((z-.5)*5.4+.40*f+.08+(H.x-.8)*1.4,0.,1.);
  // the great fire far off: big slow billows, white-hot low down, choked with soot at the crown
  if(far>.5){vec3 D=W-cameraPosition;float el=D.y/length(D.xz),lo=(texture2D(n,p.zy*.13+o*.4)*bl.x+texture2D(n,p.xz*.13+o*.4)*bl.y+texture2D(n,p.xy*.13+o*.4)*bl.z).r,zz=q.r*.78+q2.g*.22;h=clamp((zz-.5)*3.1+(lo-.5)*2.6+.42*f+.52-el*1.55,0.,1.);}if(far<.5&&length(W-cameraPosition)<1.2+z*3.)discard;vec3 c=mix(mix(amb*(.35+f*.5+N.y*.35),vec3(.055,.022,.010)*pow(z,2.)*(.25+1.5*f),far),vec3(.20,.022,.004),smoothstep(.08,.36,h));c=mix(c,vec3(.80,.12,.008),smoothstep(.34,.62,h));c=mix(c,vec3(1.,.34,.05),smoothstep(.6,.85,h));c+=vec3(1.,.62,.25)*pow(h,6.)*.9;
  gl_FragColor=vec4(c,1.);}`}),max);this.m.frustumCulled=false;this.m.count=0;scene.add(this.m);this.M=new THREE.Matrix4();this.v=new THREE.Vector3();this.s=new THREE.Vector3()}
 put(i,x,y,z,s,q,heat,life){this.m.setMatrixAt(i,this.M.compose(this.v.set(x,y,z),q,this.s.set(s,s,s)));this.att.setXY(i,heat,life)}
 end(n,t){this.m.count=n;this.m.instanceMatrix.needsUpdate=true;this.att.needsUpdate=true;this.u.t.value=t}}
