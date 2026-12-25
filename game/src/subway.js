// The subway station: one shader lights everything from the ceiling lamps, the train and the blast.
import * as THREE from 'three';
import {sign,noise} from './materials.js';
export const EDGE=3.1;                                   // platform edge, metres from the middle of the walkway
const H=4.15,W0=-3,W1=6.9,OUT=70;                        // ceiling, near wall, far wall, dark tunnel past each end
const U={t:{value:0},o:{value:new THREE.Vector3()},q:{value:0},fz:{value:0},fi:{value:0},tz:{value:-999},ti:{value:0},L:{value:0},dc:{value:new THREE.Color()},n:{value:null}};
const VS=`varying vec3 P,Q,N;varying vec2 w;uniform vec3 o;void main(){Q=position;w=uv;vec4 p=modelMatrix*vec4(position,1.);P=p.xyz-o;N=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*p;}`;
const FS=`varying vec3 P,Q,N;varying vec2 w;uniform sampler2D map,n;uniform vec3 o,tint,dc;uniform vec2 sc;uniform float t,q,fz,fi,tz,ti,L,gl,em,lit,uvm;
float h1(float i){return fract(sin(i*91.7)*437.5);}
// how bright lamp i is now: a few are dead, a few flicker, and all of them stutter when the ground shakes
float lamp(float i){float z=5.+i*6.;if(z<0.||z>L)return 0.;float h=h1(i),b=h<.13?.04:1.;if(h>.84)b*=.35+.65*step(.1,sin(t*23.+i*7.)*sin(t*6.1+i));b*=1.-min(1.,q*1.3)*.75*step(.45,h1(floor(t*14.)+i*3.7));return b;}
const vec3 LC=vec3(1.,.97,.86);
void main(){vec3 nn=normalize(N),V=normalize(cameraPosition-o-P),p=P;vec2 u=uvm>.5?w:(abs(N.y)>.5?Q.zx:abs(N.x)>.5?vec2(Q.z,Q.y):Q.xy)/sc;vec3 a=texture2D(map,u).rgb*tint;
 if(em>1.5){float b=lamp(floor((-P.z-5.)/6.+.5));gl_FragColor=vec4(LC*(.05+3.4*b),1.);return;}
 vec2 gu=abs(N.y)>.5?P.xz:vec2(P.z,P.y*1.6);float g=texture2D(n,gu*.045).r*.6+texture2D(n,gu*.21).g*.4;a*=mix(.62,1.12,smoothstep(.25,.7,g));
 float wall=min(P.x+3.,6.9-P.x),ao=1.;if(abs(N.y)>.5)ao=mix(.45,1.,smoothstep(0.,.9,wall))*(P.y>3.?mix(.5,1.,smoothstep(0.,.5,wall)):1.);else ao=mix(.5,1.,smoothstep(-.05,.7,P.y))*mix(.55,1.,smoothstep(0.,.55,4.15-P.y));if(P.y<-.02)ao*=.95;
 float i0=floor((-P.z-5.)/6.+.5);vec3 c=vec3(.085,.088,.088);
 for(float k=-2.;k<2.5;k++){float i=i0+k,b=lamp(i);vec3 l=vec3(-.4,3.95,-5.-i*6.)-P;l.x-=clamp(l.x,-.8,.8);float d2=dot(l,l);vec3 d=l/sqrt(d2);c+=LC*b*(max(0.,dot(nn,d))*.92+.08)*4.6/(1.+d2*.40);}
 // daylight, later firelight, down the stairs at each end
 for(float e=0.;e<2.;e++){vec3 l=vec3(-1.1,2.9,e<.5?1.6:-L-1.6)-P;float d2=dot(l,l);c+=dc*(.25+.75*max(0.,dot(nn,l/sqrt(d2))))*5./(1.+d2*.16);}
 // the train: headlights down the track, windows along the side
 float dz=P.z-tz-26.;if(ti>0.){float x=P.x-4.75;c+=vec3(1.,.96,.88)*ti*(dz>0.?2.6*exp(-dz*.045)*exp(-x*x*.05)*(.35+.65*max(0.,-nn.z)+.3*abs(nn.x)):.9*smoothstep(-54.,-50.,dz)*exp(-abs(P.x-3.2)*.5)*(.5+.5*max(0.,nn.x*sign(3.2-P.x))));}
 // the blast
 float fd=max(0.,P.z-fz);c+=vec3(1.,.36,.07)*fi*(2.6*exp(-fd*.08)+.55*exp(-fd*.022))*(.45+.55*max(0.,-nn.z)+.25*abs(nn.x)+.2*abs(nn.y));
 vec3 col=a*c*ao;
 // shine: follow the reflected ray up to the lamps
 if(gl>0.){vec3 m=nn;float wet=1.;if(abs(N.y)>.5){vec2 r=vec2(texture2D(n,P.xz*.35).r,texture2D(n,P.zx*.35+.3).r)-.5;m=normalize(nn+vec3(r.x,0.,r.y)*.10);wet=.22+1.1*smoothstep(.50,.62,texture2D(n,P.xz*.06+.2).r);}
  vec3 R=reflect(-V,m);float F=.05+.95*pow(1.-max(0.,dot(V,m)),5.);if(R.y>.02){vec3 e=P+R*((3.98-P.y)/R.y);float i=floor((-e.z-5.)/6.+.5);vec2 k=vec2(max(0.,abs(e.x+.4)-.8),max(0.,abs(e.z+5.+i*6.)-.12));float s=gl*wet,b=exp(-dot(k,k)*mix(2.2,7.,min(1.,wet)));col+=LC*lamp(i)*b*F*s*2.6*step(abs(e.x),3.4);}
  col+=vec3(1.,.36,.07)*fi*F*gl*wet*exp(-fd*.05)*2.5;}
 if(lit>0.)col+=a*smoothstep(.55,.85,dot(a,vec3(.33)))*lit;
 float D=length(cameraPosition-o-P);col=mix(vec3(.004,.005,.007)+vec3(.22,.06,.01)*fi*exp(-fd*.04),col,exp(-D*.0085));gl_FragColor=vec4(col,1.);}`;
const mat=(map,o={})=>new THREE.ShaderMaterial({vertexShader:VS,fragmentShader:FS,side:o.side||THREE.FrontSide,uniforms:{...U,map:{value:map},tint:{value:new THREE.Color(o.c??0xffffff)},sc:{value:new THREE.Vector2(...(o.sc||[1,1]))},gl:{value:o.gl||0},em:{value:o.em||0},lit:{value:o.lit||0},uvm:{value:o.uv?1:0}}});
const rep=t=>{t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;return t},R=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a);
const speck=(c,w,h,n,f)=>{for(let i=0;i<n;i++){c.fillStyle=f();c.beginPath();c.arc(R(w),R(h),R(.6,3.4),0,7);c.fill()}};
export class Subway{constructor(scene,L){this.L=L;U.L.value=L;U.n.value=noise;const g=this.g=new THREE.Group();g.visible=false;scene.add(g);this.u=U;
  const flat=sign(4,4,(c,w,h)=>{c.fillStyle='#fff';c.fillRect(0,0,w,h)});
  // 8 m of wall: white tile, a mosaic band, a tiled base
  const wall=rep(sign(2048,1024,(c,w,h)=>{const m=w/8,tw=m*.152,th=m*.076;c.fillStyle='#8e8b80';c.fillRect(0,0,w,h);for(let r=0;r*th<h;r++)for(let k=-1;k*tw<w;k++){const v=R(214,240);c.fillStyle=R()<.010?'#c2bcaa':`rgb(${v},${v-3},${v-14})`;c.fillRect(k*tw+(r%2)*tw/2+1,r*th+1,tw-2,th-2)}
   const y0=h-3.28*m*h/(H*m),k=h/H,yy=y=>h-y*k,q=m*.05;const band=(a,b,f)=>{for(let y=yy(b);y<yy(a);y+=q)for(let x=0;x<w;x+=q){c.fillStyle='#4a463c';c.fillRect(x,y,q,q);c.fillStyle=f(x,y);c.fillRect(x+1,y+1,q-2,q-2)}};const j=(r,g,b)=>{const d=R(-16,16);return`rgb(${r+d},${g+d},${b+d})`};
   band(2.78,3.28,(x,y)=>{const e=Math.min(y-yy(3.28),yy(2.78)-y)/q;return e<1.2?j(196,152,60):((Math.floor(x/q)+Math.floor(y/q))%8<2?j(214,196,150):j(26,92,98))});band(0,.22,()=>j(52,58,58))}));
  const conc=rep(sign(1024,1024,(c,w,h)=>{c.fillStyle='#6d6b66';c.fillRect(0,0,w,h);speck(c,w,h,9000,()=>`rgba(${R()<.5?'20,20,20':'190,186,176'},${R(.04,.16)})`);speck(c,w,h,150,()=>'rgba(18,17,16,.75)');c.strokeStyle='rgba(20,20,20,.55)';c.lineWidth=5;c.strokeRect(0,0,w,h);c.lineWidth=1.6;for(let i=0;i<5;i++){let x=R(w),y=R(h);c.beginPath();c.moveTo(x,y);for(let k=0;k<14;k++)c.lineTo(x+=R(-40,40),y+=R(-10,44));c.stroke()}}));
  const tac=rep(sign(256,256,(c,w,h)=>{c.fillStyle='#d6a51c';c.fillRect(0,0,w,h);for(let y=0;y<8;y++)for(let x=0;x<8;x++){c.fillStyle='rgba(70,48,4,.55)';c.beginPath();c.arc(x*32+17,y*32+18,9,0,7);c.fill();c.fillStyle='#f0c53c';c.beginPath();c.arc(x*32+15,y*32+15,8,0,7);c.fill()}speck(c,w,h,160,()=>'rgba(30,24,10,.35)')}));
  const bal=rep(sign(512,512,(c,w,h)=>{c.fillStyle='#1c1a18';c.fillRect(0,0,w,h);for(let i=0;i<2600;i++){const v=R(24,92);c.fillStyle=`rgb(${v},${v*.94|0},${v*.86|0})`;c.fillRect(R(w),R(h),R(4,13),R(4,11))}speck(c,w,h,24,()=>'rgba(210,205,190,.7)')}));
  const L_={},add=(m,w,h,d,x,y,z)=>(L_[m]=L_[m]||[]).push(new THREE.BoxGeometry(w,h,d).translate(x,y,z));const T=L+2*OUT,mz=-L/2;
  add('wall',.3,H,L,W0-.15,H/2,mz);add('wall',.3,H,T,W1+.15,H/2,mz);add('low',.3,1.4,T,W1+.13,-.7,mz);add('conc',EDGE-W0,.3,L,(EDGE+W0)/2,-.15,mz);add('low',.2,1.25,L,EDGE-.14,-.93,mz);add('bal',W1-EDGE+.4,.2,T,(W1+EDGE)/2,-1.35,mz);add('ceil',W1-W0+1,.3,T,(W1+W0)/2,H+.15,mz);add('tac',.6,.03,L,EDGE-.3,.012,mz);
  for(let z=OUT-1;z>-L-OUT;z-=.75)add('tie',2.5,.12,.24,4.75,-1.2,z);for(const x of[4.03,5.47])add('rail',.075,.16,T,x,-1.08,mz);add('tie',.22,.10,T,6.25,-1.0,mz);
  for(const z of[OUT/2+.5,-L-OUT/2-.5])add('low',.3,6,OUT,EDGE-.2,1.2,z);
  for(let i=0;i*6+5<L;i++){const z=-5-i*6;add('lamp',1.6,.07,.20,-.4,H-.18,z);add('steel',1.75,.10,.34,-.4,H-.10,z)}
  this.cols=[];for(let z=-2;z>-L+3;z-=6){this.cols.push(z);add('steel',.06,H,.24,2.2,H/2,z);for(const s of[-1,1])add('steel',.30,H,.035,2.2,H/2,z+s*.13);add('steel',.42,.10,.42,2.2,.05,z);add('beam',W1-W0,.34,.20,(W1+W0)/2,H-.17,z)}
  for(const[x,y,r]of[[-2.75,3.9,.06],[-2.55,3.98,.04],[3.5,3.95,.05]])(L_.pipe=L_.pipe||[]).push(new THREE.CylinderGeometry(r,r,L,8).rotateX(Math.PI/2).translate(x,y,mz));
  for(let z=-16;z>-L+12;z-=24){for(let k=0;k<4;k++)add('wood',.44,.06,.62,-2.62,.46,z+k*.66);for(const s of[-.36,2.34])add('steel',.42,.44,.05,-2.62,.22,z+s);add('wood',.05,.34,2.6,-2.86,.80,z+1);(L_.steel).push(new THREE.CylinderGeometry(.27,.23,.86,14,1,false).translate(-2.55,.43,z-2.2));L_.black=(L_.black||[]);L_.black.push(new THREE.CylinderGeometry(.24,.24,.03,14).translate(-2.55,.865,z-2.2))}
  // both ends: a wall with a stairway up to the street
  for(const e of[0,1]){const z=e?-L:0,s=e?-1:1;add('wall',.4,H,.3,W0+.2,H/2,z+s*.15);add('wall',EDGE-.4,H,.3,(EDGE+.4)/2,H/2,z+s*.15);add('wall',3,1.35,.3,-1.1,H-.67,z+s*.15);for(let k=0;k<14;k++)add('step',3,.19,.34,-1.1,.09+k*.185,z+s*(.15+k*.3));for(const x of[-2.68,.48])add('wall',.15,7,5,x,2.6,z+s*2.6);for(const x of[-2.5,.3]){const q=new THREE.CylinderGeometry(.03,.03,5,8).rotateX(Math.PI/2-s*-.553).translate(x,2.3,z+s*2.2);L_.steel.push(q)}}
  const M={wall:mat(wall,{sc:[8,H],gl:.8}),conc:mat(conc,{sc:[3,3],gl:1,c:0xb9b6b0}),ceil:mat(conc,{sc:[4,4],c:0x6f6c66}),low:mat(conc,{sc:[2,2],c:0x4d4a45}),bal:mat(bal,{sc:[1.6,1.6],c:0xffffff}),tie:mat(conc,{sc:[2,2],c:0x4a3d30}),rail:mat(flat,{c:0x9a968e,gl:1}),tac:mat(tac,{sc:[.6,.6],gl:.35}),lamp:mat(flat,{em:2}),steel:mat(flat,{c:0x1d4a40,gl:.7}),beam:mat(flat,{c:0x26332e,gl:.2}),pipe:mat(flat,{c:0x6b5a48,gl:.4}),wood:mat(flat,{c:0x7a4c26,gl:.6}),black:mat(flat,{c:0x0a0a0a}),step:mat(conc,{sc:[1.5,1.5],c:0xa8a49b})};
  const mg=A=>{A=A.map(q=>q.toNonIndexed());const b=new THREE.BufferGeometry();for(const k of['position','normal','uv'])b.setAttribute(k,new THREE.BufferAttribute(Float32Array.from(A.flatMap(q=>[...q.attributes[k].array])),k==='uv'?2:3));return b};
  for(const k in L_)g.add(new THREE.Mesh(mg(L_[k]),M[k]));
  // light falling down the stairs from the burning street
  for(const e of[0,1]){const p=new THREE.Mesh(new THREE.PlaneGeometry(3,5),this.dm=this.dm||new THREE.MeshBasicMaterial({side:THREE.DoubleSide,fog:false}));p.position.set(-1.1,4.6,e?-L-4.4:4.4);g.add(p)}
  // names on the wall, hanging signs, posters
  this.nm=sign(1024,256,()=>{});this.hg=sign(1024,256,()=>{});const plate=(tx,w,h,x,y,z,ry,o={})=>{const p=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat(tx,{uv:1,gl:.5,...o}));p.position.set(x,y,z);p.rotation.y=ry;g.add(p);return p};
  for(let z=-11;z>-L+6;z-=24)plate(this.nm,2.5,.625,W0+.012,3.02,z,Math.PI/2);for(let z=-5;z>-L;z-=24)plate(this.nm,2.5,.625,W1-.012,3.02,z,-Math.PI/2);for(let z=-20;z>-L+10;z-=36)for(const s of[1,-1])plate(this.hg,2,.5,-.4,3.18,z+s*.04,s>0?0:Math.PI,{lit:.35});
  const post=[['#e7b53c','#1b1a18','DON’T','LOOK UP','The new novel. Out now.'],['#19324f','#f3e6c8','ORCHID','& IRON','A musical. 44 St.'],['#b8322a','#fff1dc','HOT','BAGELS','Any hour. Any day.'],['#dfe7e2','#1f4d46','SEE','UPSTATE','Two hours. No sirens.']].map(([b,f,a,d,e],i)=>sign(512,768,(c,w,h)=>{c.fillStyle='#c9c5ba';c.fillRect(0,0,w,h);c.fillStyle=b;c.fillRect(16,16,w-32,h-32);c.fillStyle=f;c.globalAlpha=.9;if(i===0){c.beginPath();c.arc(330,470,190,0,7);c.fill();c.globalAlpha=1;c.fillStyle=b;c.beginPath();c.arc(280,430,170,0,7);c.fill()}else if(i===1){for(let k=0;k<7;k++){c.save();c.translate(256,500);c.rotate(k*.9);c.beginPath();c.ellipse(0,-90,34,96,0,0,7);c.fill();c.restore()}}else if(i===2){c.lineWidth=64;c.strokeStyle='#d99a4e';c.beginPath();c.arc(256,480,110,0,7);c.stroke()}else{c.beginPath();c.moveTo(16,620);c.lineTo(170,380);c.lineTo(270,510);c.lineTo(370,340);c.lineTo(496,620);c.fill()}c.globalAlpha=1;c.fillStyle=f;c.font='800 92px Helvetica,Arial';c.fillText(a,44,130);c.fillText(d,44,222,w-84);c.font='500 30px Helvetica,Arial';c.fillText(e,46,h-52)}));
  for(let i=0,z=-7;z>-L+8;z-=6,i++)if(i%4!==1&&Math.abs((-z-11)%24)>2)plate(post[i%4],1.12,1.68,W0+.02,1.62,z,Math.PI/2,{gl:.9});for(let i=2,z=-10;z>-L;z-=12,i++)plate(post[i%4],1.12,1.68,W1-.02,1.3,z,-Math.PI/2,{gl:.9});
  const ex=sign(512,128,(c,w,h)=>{c.fillStyle='#0b0b0b';c.fillRect(0,0,w,h);c.fillStyle='#f4f4f0';c.fillRect(0,12,w,5);c.font='700 66px Helvetica,Arial';c.textBaseline='middle';c.fillText('Exit to street',30,h/2+8)});plate(ex,2.4,.6,-1.1,3.3,-L+.02,0,{lit:.8});
  // the train
  const side=sign(2048,384,(c,w,h)=>{c.fillStyle='#9aa1a5';c.fillRect(0,0,w,h);for(let y=0;y<h;y+=9){c.fillStyle=y>120&&y<250?'#8d9499':'#737a7e';c.fillRect(0,y,w,3)}const m=w/17.2;c.fillStyle='#22457a';c.fillRect(0,268,w,20);const win=(x,ww)=>{c.fillStyle='#1b1e20';c.fillRect(x-6,92,ww+12,132);c.fillStyle='#fff3cf';c.fillRect(x,98,ww,120);for(let k=0;k<ww/34;k++)if(R()<.5){const a=x+14+k*34;c.fillStyle='#2a2622';c.beginPath();c.arc(a,160,13,0,7);c.fill();c.fillRect(a-19,174,38,46)}};for(const d of[1.7,6.3,10.9,15.5]){c.fillStyle='#5d6468';c.fillRect((d-.75)*m,60,1.5*m,310);c.fillStyle='#b4babd';c.fillRect((d-.7)*m,66,.67*m,300);c.fillRect((d+.03)*m,66,.67*m,300);win((d-.55)*m,.40*m);win((d+.15)*m,.40*m)}for(const d of[2.9,7.5,12.1])win(d*m,2.2*m)}),front=sign(512,512,(c,w,h)=>{c.fillStyle='#8a9195';c.fillRect(0,0,w,h);c.fillStyle='#14171a';c.fillRect(30,70,452,230);c.fillStyle='#fff0c8';c.fillRect(196,96,120,190);c.fillStyle='#2c3338';c.fillRect(56,96,120,130);c.fillRect(336,96,120,130);c.fillStyle='#ffb030';c.font='700 40px Helvetica,Arial';c.fillText('EXPRESS',158,56);c.fillStyle='#22457a';c.fillRect(0,330,w,26);c.fillStyle='#ffffff';for(const x of[84,428]){c.beginPath();c.arc(x,412,30,0,7);c.fill()}});
  const tr=this.train=new THREE.Group();const roof=mat(flat,{c:0x50565a,gl:.4});for(let k=0;k<3;k++){const z=17.4*(k-1);const b=new THREE.Mesh(new THREE.BoxGeometry(2.9,3.1,17.2),[1,1,0,0,1,1].map((v,i)=>i<2?(this.sm=this.sm||mat(side,{uv:1,lit:1.7,gl:.6})):roof));b.position.set(0,.65,z);tr.add(b);const u=new THREE.Mesh(new THREE.BoxGeometry(2.5,.5,15),mat(flat,{c:0x101214}));u.position.set(0,-1,z);tr.add(u)}
  const f=new THREE.Mesh(new THREE.PlaneGeometry(2.9,3.1),mat(front,{uv:1,lit:1.8}));f.position.set(0,.65,26.02);tr.add(f);tr.visible=false;g.add(tr)}
 // move the station under the street you came from and put its name up
 place(x,y,z,name){this.g.position.set(x,y,z);U.o.value.set(x,y,z);this.g.visible=true;const wr=(t,f)=>{const c=t.image.getContext('2d');f(c,1024,256);t.needsUpdate=true};
  wr(this.nm,(c,w,h)=>{const q=16;for(let y=0;y<h;y+=q)for(let X=0;X<w;X+=q){const e=Math.min(X,w-q-X,y,h-q-y)/q,d=R(-12,12);c.fillStyle='#3d3a32';c.fillRect(X,y,q,q);c.fillStyle=e<1?`rgb(${200+d},${156+d},${62+d})`:e<2?`rgb(${216+d},${200+d},${160+d})`:`rgb(${20+d},${70+d},${78+d})`;c.fillRect(X+1,y+1,q-2,q-2)}c.fillStyle='#f3ecd8';c.font='700 128px Georgia,serif';c.textAlign='center';c.textBaseline='middle';c.fillText(name.toUpperCase(),w/2,h/2+8,w-110)});
  wr(this.hg,(c,w,h)=>{c.fillStyle='#0b0b0b';c.fillRect(0,0,w,h);c.fillStyle='#f4f4f0';c.fillRect(0,22,w,8);c.font='700 128px Helvetica,Arial';c.textAlign='left';c.textBaseline='middle';c.fillText(name,48,h/2+14,w-90)})}
 update(t,quake,fire,fz,day){U.dc.value.setRGB(1,.42,.14).multiplyScalar(.8).lerp(this.w||(this.w=new THREE.Color(.75,.9,1.1)),day);this.dm.color.copy(U.dc.value).multiplyScalar(2.6);U.t.value=t%1000;U.q.value=quake;U.fi.value=fire;U.fz.value=fz;U.tz.value=this.train.position.z;U.ti.value=this.train.visible?1:0}
 // is there a column here?
 col(x,z){if(Math.abs(x-2.2)>.46)return null;for(const c of this.cols)if(Math.abs(z-c)<.46)return c;return null}}
