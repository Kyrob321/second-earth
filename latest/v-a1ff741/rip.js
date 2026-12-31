// the street tears open: up to three chasms across an avenue, each one something to jump
import * as THREE from 'three'; import {AX,NORTH,RUN,aveOf} from './layout.js'; import {boxes} from './world.js'; import {W,RIPF} from './surface.js'; import {noise} from './materials.js';
const R=(a,b)=>a+Math.random()*(b-a),V=W.uRip.value,HX=10.4,sst=(x,a,b)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)},tri=x=>Math.abs(x-Math.floor(x)-.5)*4-1;
// the same shape as RIPF in surface.js: where the middle of the gap is at x, and half its width there
const mid=(r,X)=>{const x=X-r.x,s=r.w;return r.y+.55*Math.sin(x*.55+s)+.2*Math.sin(x*1.7+s*2.3)+.11*tri(x*.83+s)+.05*tri(x*2.9+s*3)};
const half=(r,X)=>{const x=X-r.x,s=r.w;return r.z*(.82+.2*Math.sin(x*1.3+s*3)+.12*Math.sin(x*3.7+s))*(1-.5*sst(x*Math.sign(Math.sin(s*7)),1,9))};
let hidden=false;const live=r=>!hidden&&r.z>.12;
// people leap it as they reach it; anyone standing there is pushed back to the edge
export function hop(c,y0){for(const r of V){if(!live(r)||Math.abs(c.x-r.x)>HX)continue;const m=mid(r,c.x),h=half(r,c.x),d=c.z-m,q=d/(h+.75);if(Math.abs(q)>=1)continue;if(c.v<1.3&&!c.pal){if(Math.abs(d)<h+.35)c.z=m+(d<0?-1:1)*(h+.35);return}c.gy=y0+.85*(1-q*q)*Math.min(1,r.z);return}}
export class Rips{constructor(o){Object.assign(this,o);this.n=0;this.k=[null,null,null];const N=72,D=[0,.05,.16,.34,.6,1],p=[],ix=[],row=(s,d,e=0)=>{const b=p.length/3;for(let i=0;i<=N;i++)p.push(i/N*2-1,s,d+e*2);return b},quad=(a,b)=>{for(let i=0;i<N;i++)ix.push(a+i,b+i,a+i+1,a+i+1,b+i,b+i+1)};
  const cap=[];for(const s of[-1,1]){const rs=D.map(d=>row(s,d));for(let j=0;j<rs.length-1;j++)quad(rs[j],rs[j+1]);cap.push(rs)}quad(cap[0][D.length-1],cap[1][D.length-1]);for(let j=0;j<D.length-1;j++)for(const i of[0,N]){const a=cap[0][j]+i,b=cap[1][j]+i,c=cap[0][j+1]+i,d=cap[1][j+1]+i;ix.push(a,b,c,c,b,d)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(ix);
  this.m=V.map(v=>{const m=new THREE.Mesh(g,new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{r:{value:v},uT:W.uT,uN:{value:noise},amb:this.amb},vertexShader:`uniform vec4 r;varying vec3 P;varying float d;${RIPF}
   void main(){d=position.z;float x=position.x*${HX.toFixed(1)},s=position.y,c=ripC(x,r),h=ripW(x,r),top=abs(x)>6.?.15:-.01;h+=d*(.10*sin(x*2.1+d*9.+r.w)+.16*ripT(x*.7+d*2.+r.w)-.12)*min(1.,r.z);P=vec3(r.x+x,top-d*4.6,c+s*max(h,.02));gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`,
   fragmentShader:`uniform float uT;uniform sampler2D uN;uniform vec3 amb;uniform vec4 r;varying vec3 P;varying float d;
   void main(){vec3 n=normalize(cross(dFdx(P),dFdy(P)));float y=P.y+4.6,b=texture2D(uN,vec2(P.x*.21,P.y*.33)).r,b2=texture2D(uN,vec2(P.x*.9,P.y*1.3)).b,st=texture2D(uN,vec2(P.x*.05,P.y*.8)).g;
    vec3 rock=mix(vec3(.10,.085,.075),vec3(.27,.20,.15),clamp((st-.3)*1.9,0.,1.))*(.45+1.1*b2);rock=mix(vec3(.055),rock,smoothstep(.22,.34,d*4.6+b*.12));
    vec3 c=rock*amb*(.8*exp(-d*3.6)+.03);
    // the fire below lights the walls and shows through the seams
    float g=exp(-y*.80);c+=rock*vec3(6.5,1.25,.12)*g*(.85+.15*sin(uT*2.3+P.x*.7));float seam=smoothstep(.035,.0,abs(b-.51))*smoothstep(.12,.6,d);c+=vec3(2.6,.55,.06)*seam*(.35+g);
    if(d>.97){float a=texture2D(uN,P.xz*.23+vec2(uT*.021,uT*.013)).r,e=texture2D(uN,P.xz*.61-vec2(uT*.03,0.)).g,q=smoothstep(.40,.62,a*.6+e*.4);c=mix(vec3(9.,2.2,.18),vec3(.9,.10,.015),q);}
    gl_FragColor=vec4(c,1.);}`}));m.frustumCulled=false;m.visible=false;this.scene.add(m);
   // light and heat standing over the gap
   const q=[],j=[];for(let i=0;i<=N;i++)for(const y of[0,1])q.push(i/N*2-1,0,y);for(let i=0;i<N;i++)j.push(i*2,i*2+2,i*2+1,i*2+1,i*2+2,i*2+3);const c=new THREE.BufferGeometry();c.setAttribute('position',new THREE.Float32BufferAttribute(q,3));c.setIndex(j);
   const w=new THREE.Mesh(c,new THREE.ShaderMaterial({side:THREE.DoubleSide,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{r:{value:v},uT:W.uT,uN:{value:noise}},vertexShader:`uniform vec4 r;varying vec2 u;varying float k;${RIPF}
   void main(){float x=position.x*${HX.toFixed(1)};u=vec2(x+r.x,position.z);vec3 P=vec3(r.x+x,-1.2+position.z*4.6,ripC(x,r));k=min(1.,ripW(x,r))*smoothstep(3.5,13.,length(cameraPosition-P));gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`,
   fragmentShader:`uniform float uT;uniform sampler2D uN;varying vec2 u;varying float k;void main(){float a=texture2D(uN,vec2(u.x*.09,u.y*.22-uT*.10)).r,b=texture2D(uN,vec2(u.x*.31,u.y*.5-uT*.22)).g,h=1.-u.y;gl_FragColor=vec4(vec3(.80,.17,.018)*h*h*smoothstep(0.,.12,u.y)*(.35+1.1*smoothstep(.35,.7,a*.6+b*.4))*k,1.);}`}));w.frustumCulled=false;w.renderOrder=1190;m.add(w);return m})}
 show(on){hidden=!on;W.uRipOn.value=on?1:0;V.forEach((r,i)=>this.m[i].visible=on&&r.z>.01)}
 at(x,z){for(const r of V)if(live(r)&&Math.abs(x-r.x)<HX&&Math.abs(z-mid(r,x))<half(r,x))return r;return null}
 edge(r,x,s,o=.75){return mid(r,x)+s*(half(r,x)+o)}
 side(r,x,z){return z<mid(r,x)?-1:1}
 // falling: stay off the walls, so you never look out through them
 keep(r,p){const m=mid(r,p.x),h=Math.max(.05,half(r,p.x)-.55);p.z=Math.max(m-h,Math.min(m+h,p.z));p.x=Math.max(r.x-HX+.8,Math.min(r.x+HX-.8,p.x))}
 near(x,z,d){return V.some(r=>r.z>0&&Math.abs(x-r.x)<14&&Math.abs(z-r.y)<d)}
 out(p){const r=this.at(p.x,p.z);if(r)p.z=this.edge(r,p.x,this.side(r,p.x,p.z),1.1)}
 // a clear stretch ahead, away from anything fixed to the pavement or that you may need
 spot(p){const a=aveOf(p.x),X=AX(a),G=this.G,H=this.dir.heli;if(Math.abs(p.x-X)>9)return null;for(let i=0;i<22;i++){const z=p.z-R(17,38),k=-z%84.4;if(k<9||k>57||z<NORTH+14)continue;const by=(l,d)=>l.some(o=>Math.abs((o.x??AX(o.a))-X)<14&&Math.abs(o.z-z)<d);
   if(boxes.some(b=>b.on&&!b.v&&b.x1>X-10&&b.x0<X+10&&b.z1>z-2.4&&b.z0<z+2.4)||by(G.use,4.5)||(H?.hit&&Math.abs(H.hit.z-z)<11&&Math.abs(H.hit.x-X)<14)||by(RUN.help,6)||by([RUN.sis],7)||by(RUN.rifts,5)||by(RUN.blocks,9)||by(G.known,9)||by(G.shut,9)||by(this.world.mh,2.3)||by(this.world.veh.filter(v=>v.fixed),8)||this.near(X,z,16))continue;return{x:X,z}}return null}
 open(p){let i=V.findIndex(r=>r.z===0);if(i<0){i=V.findIndex(r=>Math.abs(r.x-p.x)>30||Math.abs(r.y-p.z)>75);if(i<0)return false}const s=this.spot(p);if(!s)return false;this.tear(i,s.x,s.z);return true}
 tear(i,x,z){const{fx,au,G}=this,r=V[i];this.fires(i);r.set(x,z,.001,R(0,50));this.k[i]={t:0,w:R(1.32,1.62)};this.n++;this.m[i].visible=true;G.quake=Math.max(G.quake,1.25);au.burst(1.1,110,3.2);au.sweep(90,34,2.6,.3);au.crumble?.();
  for(const v of this.world.veh)if(!v.fixed&&!v.body&&Math.abs(v.x-x)<11&&Math.abs(v.z-z)<4.6)this.dir.throw(v,R(-1,1),R(5,6.5),(v.z<z?-1:1)*R(5.5,7.5));
  for(let k=-9;k<=9;k+=3){fx.debris(x+k,.5,mid(r,x+k),0,0,3,.7,1);fx.soft.add({x:x+k,y:.6,z,vx:R(-.5,.5),vy:R(1.5,3),vz:R(-1.5,1.5),s:1.6,g:2.4,l:R(2.5,4),c:1,a:.55})}
  for(const k of[-6,0,6])fx.fires.push({x:x+k,y:-4,z:mid(r,x+k),w:1.1,s:1.15,n:0,rip:i+1})}
 fires(i){const f=this.fx.fires;for(let j=f.length-1;j>=0;j--)if(f[j].rip===i+1)f.splice(j,1)}
 update(dt,p){this.k.forEach((k,i)=>{if(!k)return;const r=V[i];k.t+=dt;r.z=k.w*(.12*sst(k.t,0,.5)+.88*sst(k.t,.55,2));if(k.t<2.2)this.G.quake=Math.max(this.G.quake,.55);
   if(hidden||Math.abs(p.z-r.y)>70)return;if((k.s=(k.s||0)-dt)<0){k.s=R(.12,.3);const x=r.x+R(-9,9);this.fx.soft.add({x,y:R(-3,-1),z:mid(r,x),vx:R(-.3,.3),vy:R(1.6,3.2),vz:R(-.3,.3),s:R(.5,1),g:1.3,l:R(1.8,3),c:1,a:.26})}})}}
