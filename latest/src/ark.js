// The ark: a huge ship that tears its way out from between the two worlds. Once a run it flies over the city, and it crosses the menus too.
// It is built here from plain shapes (front is +z, one ship long = 1) and has its own light, so it costs one draw for the hull and one for the engines.
import * as THREE from 'three'; import {noise} from './materials.js'; import {AX,NORTH,aveOf} from './layout.js';
const ss=THREE.MathUtils.smoothstep,mix=THREE.MathUtils.lerp,V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
let geo=null;function build(){if(geo)return geo;let sd=77;const r=()=>(sd=(sd*48271)%2147483647)/2147483647,P=[],K=[],E=[],EK=[];
 const quad=(a,b,c,d,k)=>{for(const p of[a,b,c,a,c,d]){P.push(...p);K.push(k)}};
 // rings of points joined up along the ship. both: the same on the other side
 const loft=(R,k=0,both)=>{for(const s of both?[1,-1]:[1]){const Q=R.map(q=>q.map(p=>[p[0]*s,p[1],p[2]]));for(let i=0;i<Q.length-1;i++)for(let j=0;j<Q[i].length;j++){const n=(j+1)%Q[i].length;quad(Q[i][j],Q[i][n],Q[i+1][n],Q[i+1][j],k)}for(const q of[Q[0],Q[Q.length-1]])for(let j=1;j<q.length-1;j++)quad(q[0],q[j],q[j+1],q[j+1],k)}};
 const box=(x,y,z,w,h,d,k=0,t=1)=>loft([[[x-w,y-h,z-d],[x+w,y-h,z-d],[x+w*t,y+h,z-d],[x-w*t,y+h,z-d]],[[x-w,y-h,z+d],[x+w,y-h,z+d],[x+w*t,y+h,z+d*t],[x-w*t,y+h,z+d*t]]],k);
 // eight-sided ring: middle x, half width, top, bottom, edge height
 const ring=(z,x,w,t,b,e=.006)=>[[x-w*.45,t,z],[x+w*.45,t,z],[x+w,e,z],[x+w,-e,z],[x+w*.52,-b,z],[x-w*.52,-b,z],[x-w,-e,z],[x-w,e,z]];
 const B=[[-.44,.085,.030,.030],[-.40,.125,.042,.046],[-.28,.165,.050,.060],[-.06,.170,.046,.058],[.08,.150,.036,.046],[.15,.118,.026,.034]];loft(B.map(([z,w,t,b])=>ring(z,0,w,t,b)));
 // the split bow: two long blades with the lit throat between them
 const F=[[.02,.098,.056,.036,.046],[.15,.090,.050,.030,.040],[.30,.074,.036,.021,.028],[.43,.058,.019,.012,.014],[.50,.050,.004,.004,.004]];loft(F.map(([z,x,w,t,b])=>ring(z,x,w,t,b,.004)),0,1);
 // swept wings and the engine pods they carry
 loft([[[.13,.014,.02],[.13,-.014,.02],[.13,-.014,-.30],[.13,.014,-.30]],[[.27,.004,-.17],[.27,-.010,-.17],[.27,-.010,-.37],[.27,.004,-.37]]],0,1);
 loft([[-.46,.022,.02],[-.42,.034,.03],[-.22,.034,.03],[-.12,.020,.018],[-.07,.005,.005]].map(([z,w,h])=>ring(z,.285,w,h,h,.008)),0,1);
 // upper decks, stepped back, and the bridge
 box(0,.056,-.20,.075,.012,.18,0,.8);box(0,.076,-.24,.050,.010,.12,0,.8);box(0,.094,-.28,.030,.010,.065,0,.75);box(0,.112,-.30,.040,.007,.018,0,.8);box(0,.124,-.31,.004,.016,.004);
 // the belly: a long keel, open bays with lights inside
 box(0,-.066,-.16,.030,.014,.24,0,1.3);box(0,-.084,-.20,.016,.008,.13,0,1.3);for(let i=0;i<6;i++)for(const s of[-1,1]){const z=-.33+i*.066;box(s*.068,-.060,z,.022,.0045,.022,0);box(s*.068,-.0655,z,.016,.0012,.015,1)}
 // boxes, pipes and vents all over
 const at=(z,A)=>{let i=0;while(i<A.length-2&&z>A[i+1][0])i++;const t=(z-A[i][0])/(A[i+1][0]-A[i][0]);return A[i].map((v,j)=>mix(v,A[i+1][j],t))};
 for(let i=0;i<620;i++){const f=r()<.32,s=r()<.5?-1:1,z=f?mix(.04,.45,r()):mix(-.42,.13,r()),a=at(z,f?F:B),w=f?a[2]:a[1],t=f?a[3]:a[2],b=f?a[4]:a[3],u=(r()*2-1)*.46*w,x=f?s*(a[1]+u):u,dn=r()<.62,q=r()**2.2,k=f?.6:1;box(x,dn?-b:t,z,(.0015+.010*q)*k,(.0012+.005*r())*k,(.002+.020*r()**2)*k,0,dn?1:.8)}
 for(const s of[-1,1])for(let i=0;i<26;i++){const z=-.40+i*.021,a=at(z,B);box(s*a[1]*.98,0,z,.004,.0035,.006*(.6+r()),r()<.5?1:0)}
 box(0,0,.155,.052,.010,.006,2);for(const s of[-1,1])box(s*.040,-.002,.25,.0016,.0018,.10,2); // the throat
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('k',new THREE.Float32BufferAttribute(K,1));
 // engine fire: long cones. y of the second number: how far down the flame
 const cone=(x,y,z,R,l)=>{const n=14;for(let j=0;j<8;j++)for(let i=0;i<n;i++){const p=(i,j)=>{const a=i/n*6.28318,q=j/8,w=R*(1-q)**.7*(1+.5*q);return[[x+Math.cos(a)*w,y+Math.sin(a)*w*.8,z-l*q],q]},c=[p(i,j),p(i+1,j),p(i+1,j+1),p(i,j),p(i+1,j+1),p(i,j+1)];for(const[a,b]of c){E.push(...a);EK.push(b)}}};
 for(const[x,R]of[[-.05,.026],[0,.030],[.05,.026]])cone(x,0,-.438,R,.24);for(const s of[-1,1])cone(s*.285,0,-.458,.020,.20);
 const h=new THREE.BufferGeometry();h.setAttribute('position',new THREE.Float32BufferAttribute(E,3));h.setAttribute('k',new THREE.Float32BufferAttribute(EK,1));return geo=[g,h]}
export class Hull{constructor(scene){const[g,h]=build();this.u={n:{value:noise},t:{value:0},sd:{value:V(0,1,0)},sc:{value:new THREE.Color(1,1,1)},am:{value:new THREE.Color(.1,.1,.1)},fd:{value:V(0,-1,0)},fc:{value:new THREE.Color(1,.4,.1)},hz:{value:new THREE.Color()},hk:{value:0},heat:{value:0},cut:{value:new THREE.Vector4(0,0,1,1e6)},edge:{value:1}};
  // cut: only the part in front of this plane is out of the tear yet, and the line itself burns
  const vs=`attribute float k;varying vec3 P,W;varying float K;void main(){P=position;K=k;vec4 w=modelMatrix*vec4(position,1.);W=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
  const m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:this.u,side:THREE.DoubleSide,vertexShader:vs,fragmentShader:`varying vec3 P,W;varying float K;uniform sampler2D n;uniform vec3 sd,sc,am,fd,fc,hz;uniform mat4 modelMatrix;uniform vec4 cut;uniform float t,hk,heat,edge;
   float H(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}
   vec2 plate(vec2 p,vec2 s){p*=s;vec2 b=floor(p/vec2(3.,4.));p*=mix(vec2(1.),vec2(.5,2.),step(.5,vec2(H(b),H(b+7.))));vec2 i=floor(p)+b*31.,f=abs(fract(p)-.5),w=fwidth(p)*.8;return vec2(H(i),smoothstep(.5-.03-w.x,.5,f.x)+smoothstep(.5-.04-w.y,.5,f.y));}
   void main(){float c=dot(W,cut.xyz)-cut.w;if(c<0.)discard;vec3 v=normalize(cameraPosition-W),N=normalize(cross(dFdx(W),dFdy(W)));if(dot(N,v)<0.)N=-N;vec3 L=normalize(N*mat3(modelMatrix)),a=abs(L);
    vec2 q=a.y>.55?P.xz:a.x>a.z?P.yz:P.xy;vec4 g=texture2D(n,q*2.7),g2=texture2D(n,q*11.);vec2 qq=a.y>.55?P.xz:vec2(P.x*a.z+P.y,P.z),p1=plate(qq,vec2(30.,11.)),p2=plate(qq+.37,vec2(120.,44.));float fine=1.-smoothstep(.25,1.,fwidth(q.x)*110.);
    float al=.115+.030*(p1.x-.5)+.034*(p2.x-.5)*fine+.09*(g.r-.5);al*=1.-.30*min(1.,p1.y)*fine-.14*min(1.,p2.y)*fine;al*=.72+.56*texture2D(n,vec2(qq.x*9.,qq.y*.55)).r;float soot=smoothstep(.42,.66,g.g*.6+g2.r*.4+P.z*.25);al*=1.-.55*soot;vec3 base=al*vec3(.74,.96,1.26);
    float sh=max(0.,dot(N,sd)),sp=pow(max(0.,dot(N,normalize(sd+v))),24.)*(1.-soot)*.7;
    vec3 o=base*(sc*sh+am*(.55+.45*N.y)+fc*(max(0.,dot(N,fd))*.9+.10))+sc*sp*al*3.+(am+fc*.2)*pow(1.-abs(dot(N,v)),4.)*.35;
    // rows of windows on anything steep, and a few lamps underneath
    vec2 wq=vec2(P.z*330.,P.y*300.);vec2 wi=floor(wq),wf=abs(fract(wq)-.5);float aw=max(fwidth(wq.x),fwidth(wq.y)),on=step(.55,H(wi))*step(.45,H(vec2(floor(wi.x/9.),wi.y)));float win=on*(1.-smoothstep(.20,.32,wf.x))*(1.-smoothstep(.22,.34,wf.y));win=mix(win,.10,smoothstep(.5,1.3,aw))*smoothstep(.45,.7,a.x+a.z)*step(K,.5);o+=win*mix(vec3(1.7,1.15,.62),vec3(.8,1.2,1.7),step(.8,H(wi+9.)));
    if(K>1.5)o=vec3(1.1,2.5,4.2)*(.85+.15*sin(t*7.+P.z*60.));else if(K>.5){vec2 b=fract(P.xz*vec2(300.,210.)),i=floor(P.xz*vec2(300.,210.));float fw=smoothstep(.25,1.,fwidth(P.x)*300.);o=mix(mix(vec3(.05),vec3(2.7,2.0,1.25)*(.25+H(i)),step(.16,b.x)*step(.16,b.y)*step(.3,H(i+5.))),vec3(1.2,.9,.55),fw);}
    // still glowing from the way through
    float ho=heat*smoothstep(.10,.9,L.z+.45*(g.r-.4)+.5*smoothstep(.1,.5,P.z)-.25)*(.45+.9*g2.g);o+=vec3(1.9,.42,.05)*ho*ho*2.+vec3(1.2,.7,.3)*pow(ho,4.);
    o=mix(o,hz,1.-exp(-length(W-cameraPosition)*hk));float e=exp(-c*edge);o+=vec3(3.4,1.5,.5)*e*(.6+.8*g2.r);gl_FragColor=vec4(o,1.);}`}));
  const j=new THREE.Mesh(h,new THREE.ShaderMaterial({uniforms:{...this.u,pw:this.pw={value:1}},side:THREE.DoubleSide,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:vs,fragmentShader:`varying vec3 P,W;varying float K;uniform sampler2D n;uniform vec4 cut;uniform float t,pw;void main(){if(dot(W,cut.xyz)<cut.w)discard;float a=texture2D(n,vec2(P.x*3.+P.y*2.,P.z*1.6+t*.9)).r;float f=pow(1.-K,2.2)*(.55+.9*a);gl_FragColor=vec4((vec3(.10,.42,1.3)*f+vec3(.9,1.1,1.3)*pow(f,3.))*pw,1.);}`}));
  this.g=new THREE.Group();m.frustumCulled=j.frustumCulled=false;j.renderOrder=6;this.g.add(m,j);this.g.visible=false;scene.add(this.g)}
 // put it at p, heading along d
 pose(p,d,s,roll=0){this.g.position.copy(p);this.g.scale.setScalar(s);this.g.up.set(0,1,0);this.g.lookAt(p.x+d.x,p.y+d.y,p.z+d.z);this.g.rotateZ(roll)}
 slit(p,d){this.u.cut.value.set(d.x,d.y,d.z,p.dot(d))}}
// the tear itself: a white-hot lens with ragged fire round it, always facing you
export class Tear{constructor(scene,add=1){this.u={n:{value:noise},t:{value:0},k:{value:0},o:{value:0}};const m=this.m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:this.u,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:'varying vec2 q;void main(){q=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec2 q;uniform sampler2D n;uniform float t,k,o;void main(){float a=atan(q.y*2.,q.x),l=length(q);vec2 d=vec2(cos(a),sin(a));float z=texture2D(n,d*.35+vec2(l*.5-t*.11,t*.02)).r,z2=texture2D(n,d*1.1+vec2(l*1.4-t*.30,-t*.05)).g,w=z*.6+z2*.4;
   float r=length(vec2(q.x/.62,q.y/mix(.06,.42,o)))/max(k,.02)+(w-.5)*1.7;float rim=exp(-pow((r-1.)*2.6,2.)),in_=smoothstep(1.05,.3,r),glow=exp(-l*l*5.)*.5;float f=smoothstep(1.,.62,l)*k;
   gl_FragColor=vec4((vec3(3.4,1.0,.17)*rim+vec3(2.9,1.7,.85)*in_*(.35+.9*w)+vec3(1.3,.44,.10)*glow*(.5+w))*f,1.);}`}));m.frustumCulled=false;m.renderOrder=5;m.visible=false;scene.add(m)}}
const LEN=560,OUT=1850; // metres
export class Ark{constructor(scene,o){Object.assign(this,o);this.h=new Hull(scene);this.tr=new Tear(scene);this.st='wait';this.t=0;this.over=0;this.at=.455+Math.random()*.03;this.D=V(0,-.045,1).normalize()}
 warm(v){this.h.g.visible=this.tr.m.visible=v}
 // no building comes down just before or during the flight: its dust would hide everything
 get busy(){return this.st==='wait'?this.G.e>this.at-.035&&this.G.e<this.at+.05:this.st==='on'&&this.t<27}
 go(p){this.st='on';this.t=0;this.s=0;const x=p.z>NORTH?AX(aveOf(p.x)):p.x;this.S=V(x+34,890,p.z-OUT);this.D.set(-.018,-.296,1).normalize();this.F={}}
 update(dt,T,p,cam,sky,sun){const{G,au,say}=this,h=this.h,off=!!(G.other||G.under);this.over=0;
  if(this.st==='wait'&&G.state==='run'&&G.e>this.at&&!off&&!G.shop&&!G.carry&&!G.fade&&G.left>45&&(this.quiet()||G.e>this.at+.03))this.go(p);
  if(this.st!=='on'){h.g.visible=this.tr.m.visible=false;return}const t=this.t+=dt,F=this.F;
  // slow and heavy while it forces its way through, then it runs for it
  const v=t<2.2?0:mix(62,128,ss(t,8,15));this.s+=v*dt;const k=ss(t,.2,2.6)*(1-ss(this.s,LEN*1.02,LEN*1.5)),pos=this.S.clone().addScaledVector(this.D,this.s-LEN*.5);
  h.g.visible=!off&&t>2;this.tr.m.visible=!off&&k>.001;h.pose(pos,this.D,LEN,.05*Math.sin(t*.35)-.03);h.slit(this.S,this.D);const u=h.u,f=sky.u.fire.value;
  u.t.value=T;u.edge.value=1/14;u.sd.value.copy(sun.position).sub(sun.target.position).normalize();u.sc.value.copy(sun.color).multiplyScalar(.9*(1-f*.45));u.am.value.copy(sky.u.top.value).multiplyScalar(2.5).add(sky.u.haze.value).multiplyScalar(2.2).addScalar(.10);u.fd.value.set(0,-.86,-.5);u.fc.value.setRGB(1.15,.68,.44).multiplyScalar(1.7+.9*f);u.hz.value.copy(sky.u.haze.value).multiplyScalar(1.1);u.hz.value.r+=.10*f;u.hz.value.g+=.035*f;u.hk.value=.00020;u.heat.value=1.1*(1-ss(this.s,LEN*.7,LEN*3.4));
  const m=this.tr.m;m.position.copy(this.S);m.scale.set(430,330,1);m.lookAt(cam.position);this.tr.u.t.value=T;this.tr.u.k.value=k*(1+.06*Math.sin(T*23));this.tr.u.o.value=ss(t,1.2,4);
  const d=pos.z-p.z;this.over=(1-ss(Math.abs(d),LEN*.35,LEN*.75))*(off?0:1);if(off){if(d>LEN*2)this.st='gone';return}
  if(!F.a){F.a=1;au.burst(1.1,240,5);au.sweep(38,120,3,.30,'sawtooth');G.quake=Math.max(G.quake,.35);say('Look downtown! Something is coming out from between the worlds!',5,1)}
  if(!F.b&&t>2.3){F.b=1;G.flash=Math.max(G.flash,.55);au.boom(150,0);G.quake=Math.max(G.quake,.6)}
  if(!F.c&&t>6.5){F.c=1;au.horn()}
  if(!F.d&&t>10.5){F.d=1;say('A ship, from the other Earth. Somebody over there got out.',4.5)}
  if(!F.e&&d>-LEN*1.15){F.e=1;au.flyover(11)}
  if(this.over>.02)G.quake=Math.max(G.quake,.22*this.over);if(!F.f&&d>-60){F.f=1;au.horn()}
  if(d>LEN*3)this.st='gone'}}
