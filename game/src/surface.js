import * as THREE from 'three';
// weather and wear shared by every surface. uWet: puddles 0..1, uRain: falling now, uMist: ground mist, uPv: last frame (colour, distance) for reflections
export const W={uWet:{value:.45},uRain:{value:0},uMist:{value:.05},uT:{value:0},uN:{value:null},uPv:{value:null},uPM:{value:new THREE.Matrix4()},uSS:{value:0},uSd:{value:new THREE.Vector3(0,1,0)},uSc:{value:new THREE.Color(0,0,0)},uBurn:{value:0},uFrost:{value:0},uWreck:{value:0},uShk:{value:-1e5},uRipOn:{value:1},uRip:{value:[0,1,2].map(()=>new THREE.Vector4(0,0,0,0))}};
// the shape of a chasm: xz of its middle, half-width, seed. rip.js has the same sums for the player
export const RIPF=`float ripT(float x){return abs(fract(x)-.5)*4.-1.;}
float ripC(float x,vec4 r){float s=r.w;return r.y+.55*sin(x*.55+s)+.2*sin(x*1.7+s*2.3)+.11*ripT(x*.83+s)+.05*ripT(x*2.9+s*3.);}
float ripW(float x,vec4 r){float s=r.w;return r.z*(.82+.2*sin(x*1.3+s*3.)+.12*sin(x*3.7+s))*(1.-.5*smoothstep(1.,9.,x*sign(sin(s*7.))));}
`;
const RIPD=`uniform vec4 uRip[3];uniform float uRipOn,uWreck,uShk;
${RIPF}float ripD(vec2 p){float d=9.;for(int i=0;i<3;i++){vec4 r=uRip[i];float x=p.x-r.x;if(r.z>0.&&uRipOn>.5&&abs(x)<10.4&&abs(p.y-r.y)<9.)d=min(d,abs(p.y-ripC(x,r))-ripW(x,r));}return d;}
`;
const COMMON=`uniform float uWet,uRain,uMist,uT,uSS,uBurn,uFrost;uniform sampler2D uN,uPv;uniform mat4 uPM;uniform vec3 uSd,uSc;
float nz(vec2 p){return clamp((texture2D(uN,p).r-.51)*2.6+.5,0.,1.);}
float nz2(vec2 p){return clamp((texture2D(uN,p).g-.46)*2.4+.5,0.,1.);}`;
const GROUND=RIPD+`uniform sampler2D gM,gN,gA;
vec2 drops(vec2 p,float s,float o){p*=s;vec2 c=floor(p),f=fract(p)-.5;vec3 h=fract(sin(vec3(dot(c,vec2(127.1,311.7)),dot(c,vec2(269.5,183.3)),dot(c,vec2(419.2,371.9)))+o)*43758.5);float t=fract(uT*(.9+h.z*.6)+h.x);vec2 q=f-(h.xy-.5)*.45;float d=length(q),r=t*.42,w=sin((d-r)*62.)*smoothstep(.09,0.,abs(d-r))*(1.-t)*(1.-t);return q/max(d,.001)*w;}
vec4 ssr(vec3 P,vec3 R,float j){float s=.35+j*.35,ps=0.;vec2 uv=vec2(0.);for(int i=0;i<18;i++){vec4 c=uPM*vec4(P+R*s,1.);if(c.w<.1)break;uv=c.xy/c.w*.5+.5;if(uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.)return vec4(0.);float z=texture2D(uPv,uv).a,d=c.w-z;
  if(d>0.&&d<s*.44+.8){float a=ps,b=s;for(int k=0;k<4;k++){float m=(a+b)*.5;vec4 q=uPM*vec4(P+R*m,1.);vec2 u2=q.xy/q.w*.5+.5;if(q.w>texture2D(uPv,u2).a){b=m;uv=u2;}else a=m;}vec2 e=smoothstep(vec2(0.),vec2(.10),uv)*smoothstep(vec2(1.),vec2(.92),uv);return vec4(texture2D(uPv,uv).rgb,e.x*e.y);}
  ps=s;s=s*1.36+.12;}
 vec4 c=uPM*vec4(P+R*3000.,1.);uv=c.xy/c.w*.5+.5;if(c.w<0.||uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.)return vec4(0.);vec4 t=texture2D(uPv,uv);vec2 e=smoothstep(vec2(0.),vec2(.10),uv)*smoothstep(vec2(1.),vec2(.92),uv);return vec4(t.rgb,t.a>900.?e.x*e.y:0.);}`;
const PRE=`vec3 wP=cameraPosition+(-vViewPosition)*mat3(viewMatrix),wN=normalize(vNormal*mat3(viewMatrix));float wD=length(vViewPosition),pud=0.,damp=clamp(uWet*.7+uRain,0.,1.),rAdd=0.,rMul=1.;\n`;
// albedo work per kind of surface
const ALB={
 road:`vec2 gu=wP.xz/3.1,gv=mat2(.8,.6,-.6,.8)*gu*.87+.37;float gb=smoothstep(.35,.65,nz(wP.xz*.017));vec3 ga=mix(texture2D(gM,gu).rgb,texture2D(gM,gv).rgb,gb);float gp=nz2(wP.xz*.0063+.2),gq=nz(wP.xz*.071);
  ga*=mix(.66,1.12,gp)*mix(.88,1.08,gq);float ax=mod(wP.x+6.+242.,48.4),gut=smoothstep(3.9,5.9,abs(ax-6.))*step(ax,12.);ga*=1.-.30*gut;ga*=1.-.16*(smoothstep(.55,.0,abs(abs(ax-6.)-1.05)))*step(ax,12.);
  float oil=smoothstep(.70,.86,nz2(wP.xz*.19+.6))*smoothstep(1.2,.2,abs(abs(ax-6.)-.2));ga*=1.-.55*oil;
  float ph=nz(wP.xz*.0231)*.62+nz2(wP.xz*.0917)*.38+gut*.16,pt=mix(.86,.52,uWet);pud=smoothstep(pt,pt+.055,ph);`,
 walk:`vec2 gw=wN.y>.6?wP.xz:vec2(wP.x+wP.z,wP.y);vec2 gu=gw/4.6,gv=gu;float gb=0.;vec3 ga=texture2D(gM,gu).rgb;vec2 fl=floor(wP.xz/vec2(1.53,.767));float fh=fract(sin(dot(fl,vec2(12.98,78.23)))*43758.5);ga=mix(ga,vec3(dot(ga,vec3(.33))),.55)*mix(.80,1.06,fh)*mix(.70,1.10,nz(wP.xz*.031));
  float gum=smoothstep(.83,.90,texture2D(uN,wP.xz*.9).b*1.35);ga*=1.-.5*gum;float ax=mod(wP.x+24.2+242.,48.4)-24.2;ga*=1.-.35*smoothstep(.9,.0,abs(abs(ax)-10.2));if(wN.y<.6)ga=vec3(.42,.41,.39)*(.75+.5*nz(gw*.9))*smoothstep(-.02,.10,wP.y);
  float ph=nz(wP.xz*.041+.3)*.6+nz2(wP.xz*.13)*.4,pt=mix(.96,.63,uWet);pud=smoothstep(pt,pt+.05,ph);`,
 wall:`{float a=wP.x+wP.z,s=nz(vec2(a*.13,wP.y*.011)),g=nz2(vec2(a*.031,wP.y*.027)),l=smoothstep(2.6,.1,wP.y);float gr=(1.-abs(wN.y))*(.34*smoothstep(.52,.95,s)+.30*l*(.5+g)+.22*smoothstep(.5,.0,g));diffuseColor.rgb*=mix(vec3(1.),vec3(.42,.39,.36),clamp(gr,0.,.8));diffuseColor.rgb*=mix(1.,.72,uRain*(1.-.5*s));rAdd-=.18*uRain;}`,
 ashlar:`{vec2 q=vec2(wP.x+wP.z,wP.y)/vec2(1.24,.62);q.x+=.5*mod(floor(q.y),2.);vec2 f=abs(fract(q)-.5),j=smoothstep(vec2(.5)-.012*vec2(1.,2.)-fwidth(q),vec2(.5),f);float fd=smoothstep(60.,25.,wD);float h=fract(sin(dot(floor(q),vec2(41.3,289.1)))*43758.5);diffuseColor.rgb*=1.-.34*max(j.x,j.y)*fd*(1.-abs(wN.y));diffuseColor.rgb*=1.-.13*h*fd;}`,
 mark:`if(ripD(wP.xz)<.02)discard;`,
 car:`{float n=nz2(vec2(wP.x+wP.z,wP.y)*.23),d=smoothstep(.62,.16,wP.y)*(.40+.8*n)+.07*smoothstep(.6,.95,n);d*=1.-.6*uRain;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.15,.13,.11),clamp(d,0.,1.)*.66);rAdd+=d*.40;}`,
 paint:`{float n=nz2(vec2(wP.x+wP.z,wP.y)*.23),d=smoothstep(.95,.18,wP.y)*(.30+.7*n)+.16*smoothstep(.55,.95,n);d*=1.-.6*uRain;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.15,.13,.11),clamp(d,0.,1.)*.62);rAdd+=d*.38;}`,
 grass:`{float a=nz(wP.xz*.021),b=nz2(wP.xz*.13),c=texture2D(uN,wP.xz*1.7).b,e=texture2D(uN,wP.xz*vec2(5.3,2.9)).r;vec3 g=mix(vec3(.050,.075,.018),vec3(.115,.125,.035),a);g=mix(g,vec3(.15,.115,.06),smoothstep(.62,.9,b)*.7);diffuseColor.rgb=g*(.35+1.35*c)*(.55+.9*e)*mix(vec3(.62,.74,.62),vec3(.92,.98,.86),smoothstep(.3,.7,nz2(wP.xz*.045)));}`,
 conc:`{vec3 q=wP*.55,w=pow(abs(wN)+.001,vec3(4.));w/=w.x+w.y+w.z;vec3 a=texture2D(uN,q.zy).rgb*w.x+texture2D(uN,q.xz).rgb*w.y+texture2D(uN,q.xy).rgb*w.z;vec3 c=texture2D(uN,q.zy*5.3).rgb*w.x+texture2D(uN,q.xz*5.3).rgb*w.y+texture2D(uN,q.xy*5.3).rgb*w.z;float d=smoothstep(.0,.55,wP.y);diffuseColor.rgb*=(.42+.75*a.r)*(.45+1.1*c.b)*mix(.62,1.,d);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.23,.19,.15),smoothstep(.45,.75,a.g)*.45);}`,
 tower:`ROOM`,
 win:`ROOM float wv=nz2(vec2(wP.x+wP.z,wP.y)*.083);`,
 metal:`{float n=nz2(vec2(wP.x+wP.z,wP.y)*.31);diffuseColor.rgb*=mix(.75,1.12,n);rAdd+=(n-.5)*.22;}`,
 glass:`ROOM{float n=nz2(vec2(wP.x+wP.z,wP.y)*.09);rAdd+=.10*smoothstep(.55,1.,n);}`};
// a room behind every upper window: the ray goes on inside to walls, floor and ceiling. Blinds and curtains hang at the glass. rmA = colour seen by daylight, rmE = how it looks when the light is on, rmC = cloth at the glass
const ROOMV=`attribute vec4 wq;varying vec4 vWq,vWr;`,ROOMF=`varying vec4 vWq,vWr;
void room(vec3 P,vec3 N,float dist,out vec3 A,out vec3 L,out float C){vec3 V=normalize(P-cameraPosition),T=normalize(cross(vec3(0.,1.,0.),N));vec2 o=vWq.xy,S=vWq.zw;vec3 r=vec3(dot(V,T),V.y,max(-dot(V,N),.04));float D=2.8+2.*vWr.y,ex=.35+1.6*vWr.x;
 vec3 lo=vec3(-ex,-.85,0.),hi=vec3(S.x+ex*1.1,S.y+.38,D),e=vec3(o,0.),tt=(mix(lo,hi,step(0.,r))-e)/(sign(r+1e-6)*max(abs(r),1e-4));float t=min(tt.x,min(tt.y,tt.z));vec3 h=e+r*t;
 vec3 w=vWr.z<.3?vec3(.62,.56,.45):vWr.z<.5?vec3(.40,.47,.50):vWr.z<.7?vec3(.52,.54,.46):vWr.z<.85?vec3(.60,.40,.31):vec3(.66,.64,.60),c;
 if(t==tt.z){c=w*.9;vec2 b=vec2(h.x/(S.x+.01),h.y);float dv=vWr.x;if(dv<.34){vec2 q=vec2((h.x-S.x*.1)/.30,(h.y+.85)/.36);if(h.x>S.x*.1&&h.x<S.x*.1+1.5&&h.y<S.y*.72){vec2 i=floor(q*vec2(6.,1.)),f=fract(q*vec2(6.,1.));float z=fract(sin(dot(i,vec2(12.9,78.2))+dv*40.)*43758.5);c=f.y<.10?vec3(.20,.12,.07):f.y<.55+.35*z?mix(vec3(.45,.16,.10),vec3(.14,.25,.33),z)*(.6+.6*fract(z*7.)):vec3(.07,.05,.04);}}
  else if(dv<.72){vec2 q=abs(vec2(h.x-S.x*(.3+.5*vWr.y),h.y-S.y*.52))/vec2(.42,.32);float m=max(q.x,q.y);if(m<1.)c=m>.86?vec3(.09,.07,.05):mix(vec3(.25,.35,.42),vec3(.62,.42,.22),step(.1,q.y-.5*q.x)*vWr.z);}
  else{float q=h.x-S.x*.35;if(q>0.&&q<.95&&h.y<S.y*.80)c=(q<.07||q>.88||h.y>S.y*.80-.07)?vec3(.72,.70,.66):vec3(.10,.09,.09);}}
 else if(t==tt.y)c=r.y>0.?vec3(.74,.72,.68):vec3(.27,.17,.10)*(.8+.3*step(.5,fract(h.x*2.7)));else c=w*.72;
 vec3 lp=vec3(S.x*.5,S.y+.2,D*.5);float d2=dot(h-lp,h-lp);L=c*(.55+2.6/(1.+d2));if(t==tt.y&&r.y>0.)L+=vec3(2.6)*smoothstep(.42,.30,length(h.xz-lp.xz));
 A=c*(.09+.75*exp(-h.z*.85)*smoothstep(-1.2,1.,h.y+.4))*.55;C=0.;
 // some people are still home, standing at the glass and looking out
 float hw=fract(vWr.x*7.3+vWr.z*13.7+vWr.y*3.1);if(hw<.17&&dist<130.&&.15/r.z<t){vec2 q=o+r.xy/r.z*.15-vec2(S.x*(.30+.4*vWr.y),.68+.14*vWr.x);float ph=vWr.x*40.+vWr.y*17.,lk=smoothstep(-.35,.35,sin(uT*.41+ph*3.))*2.-1.;
  // they shift their weight, and one in four paces up and down behind the glass
  q.x-=(fract(ph*.37)<.25?.30*sin(uT*.8+ph):0.)+(.022*sin(uT*.9+ph)+.014*sin(uT*2.1+ph*2.))*(1.-.6*smoothstep(0.,1.,-q.y));q.y-=.006*sin(uT*1.9+ph);float y=-q.y,ax=abs(q.x),wd=y>.13?mix(.055,.245,sqrt(smoothstep(.13,.27,y)))-.02*smoothstep(.35,.75,y):0.;vec3 sk=mix(vec3(.62,.41,.30),vec3(.24,.14,.09),step(.55,vWr.z)),sh=vWr.y<.3?vec3(.50,.14,.12):vWr.y<.55?vec3(.16,.24,.38):vWr.y<.8?vec3(.55,.53,.48):vec3(.14,.26,.18);float P=0.;vec3 pc=sh;
  if(ax<wd||y>.13&&ax<.10&&y<.2){P=1.;pc=y<.19?sk*.8:sh*(1.05-.5*smoothstep(.04,.24,ax))*(1.-.45*smoothstep(.014,.0,abs(ax-.165))*step(.32,y));if(y<.24&&y>.13&&ax<.13-y*.3)pc=sk*.85;}
  if(length(q/vec2(.098,.135))<1.){P=1.;float l=vWr.x>.5?.066:.2;pc=(q.y>.055||ax>l)?vec3(.09,.06,.04):sk*(1.05-.4*smoothstep(.03,.1,ax));if(length((vec2(abs(q.x-.020*lk),q.y)-vec2(.034,.008))/vec2(.014,.009))<1.)pc=vec3(.04);if(length((q-vec2(.020*lk,-.068))/vec2(.018,.014))<1.)pc=vec3(.20,.06,.05);}
  if(vWr.x>.5&&y>-.05&&y<.42&&ax<.125&&ax>.07&&P<.5){P=1.;pc=vec3(.09,.06,.04);}
  if(hw<.09){vec2 a=vec2(.20,-.52),b=mix(vec2(.045,-.10),vec2(.07,-.40),smoothstep(.55,.85,sin(uT*.5+ph))),d=b-a,g=q-a;float u=clamp(dot(g,d)/dot(d,d),0.,1.);if(length(g-d*u)<mix(.052,.038,u)){P=1.;pc=u>.78?sk:sh*.82;}}
  if(P>.5){A=pc*.62;L=pc*1.25;}}
 float dt=smoothstep(110.,45.,dist),bl=vWr.w<.42?S.y*(.12+1.7*vWr.w):0.;vec3 k=mix(vec3(.60,.55,.45),vec3(.68,.68,.66),step(.5,vWr.y));
 if(S.y-o.y<bl){float s=fract(o.y*15.);C=1.;A=k*mix(.86,.74+.26*s,smoothstep(26.,9.,dist));L=k*(.62+.25*(o.y/S.y));if(S.y-bl>o.y-.05)A*=.72;}
 else if(vWr.w>.60&&S.x<3.){float cw=S.x*(.12+.22*(vWr.w-.60)/.4),x=min(o.x,S.x-o.x);if(x<cw){C=1.;vec3 cc=vWr.y<.35?vec3(.55,.52,.47):vWr.y<.6?vec3(.36,.16,.13):vWr.y<.8?vec3(.20,.27,.35):vec3(.48,.42,.26);A=cc*mix(.72,.70+.13*sin(o.x*47.+1.3*sin(o.x*13.))+.07*sin(o.x*91.),dt);L=A*1.1;}}
 vec2 eg=min(o,S-o);float fr=step(min(eg.x,eg.y),.045);A=mix(A,vec3(.055),fr);L*=1.-fr;C=max(C,fr);}
`,ROOMC=`vec3 rmA=vec3(0.),rmE=vec3(1.);float rmC=0.;if(vWq.z>.1)room(wP,wN,wD,rmA,rmE,rmC);`;
for(const k of['win','glass','tower'])ALB[k]=ALB[k].replace('ROOM',ROOMC);
export const KIND=new WeakMap();
export function surface(s,m,x){
 Object.assign(s.uniforms,W);let f=s.fragmentShader;const k=x.kind,gr=k==='road'||k==='walk',alb=(k==='ashlar'?ALB.wall:'')+(k?ALB[k]||'':'');
 if(gr){s.uniforms.gM={value:x.maps[0]};s.uniforms.gN={value:x.maps[1]};s.uniforms.gA={value:x.maps[2]}}
 f=f.replace('#include <common>','#include <common>\n'+COMMON+(gr?GROUND:k==='mark'?RIPD:k==='shop'?'uniform float uWreck,uShk;':''))
  .replace('#include <map_fragment>',PRE+(gr?`${ALB[k]}pud*=smoothstep(.6,.9,wN.y);float rd=ripD(wP.xz);if(rd<0.)discard;diffuseColor.rgb*=ga*mix(1.,.56,damp)*mix(1.,.45,pud);
  // hairline cracks: around a chasm, and across the whole street as the end gets close
  if(wN.y>.6&&(uWreck>.01||rd<5.)){float ra=texture2D(uN,wP.xz*.052+.13).r-.51,rb=texture2D(uN,wP.xz*.115+.41).g-.46,rn=exp(-rd*.8)*step(rd,5.),zone=clamp(smoothstep(.62-.42*uWreck,.80-.34*uWreck,nz2(wP.xz*.016+.7))*uWreck+rn*1.3,0.,1.);
   float fw=.0016*wD*.12,ln=max(smoothstep(.0075+fw,.002,abs(ra)),.8*smoothstep(.0065+fw,.0015,abs(rb))*step(.35,zone))*zone,co=max(smoothstep(.0026+fw,.0,abs(ra)),.6*smoothstep(.0020+fw,.0,abs(rb))*step(.35,zone))*zone*smoothstep(110.,30.,wD);
   diffuseColor.rgb*=1.-.82*ln;pud*=1.-ln;float pu=.7+.3*sin(uT*1.7+wP.x*.3+wP.z*.21);totalEmissiveRadiance+=vec3(3.4,.62,.05)*co*pu*smoothstep(.30,.85,max(uWreck,rn));
   diffuseColor.rgb*=mix(1.,.34,smoothstep(.55,.0,rd+(nz(wP.xz*.7)-.5)*.35));totalEmissiveRadiance+=vec3(3.0,.58,.05)*ga*(exp(-rd*1.0)*2.1)*step(rd,5.)*(.85+.15*sin(uT*2.3+wP.x*.7));}`:'#include <map_fragment>'))
  .replace('#include <color_fragment>','#include <color_fragment>\n'+(gr?'':alb+'float wu=smoothstep(.55,.95,wN.y)*damp;diffuseColor.rgb*=1.-.36*wu;rMul*=1.-'+(k==='grass'||k==='leaf'?'.08':'.62')+'*wu;'))
  .replace('#include <roughnessmap_fragment>','if(uFrost>.0){float fz=nz(wP.xz*.21)*.6+nz2(wP.xz*.9+wP.y*.7)*.4,fs=smoothstep(.30,.80,wN.y)*smoothstep(.22,.55,fz)*'+(gr?'.80':'.95')+'+(1.-smoothstep(.3,.8,wN.y))*.20*smoothstep(.45,.9,nz2(vec2(wP.x+wP.z,wP.y*.4)*.17));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.70,.77,.84)*(.82+.36*fz),fs*uFrost);rAdd+=fs*.6;}\n#include <roughnessmap_fragment>\n'+(gr?'vec3 gm=mix(texture2D(gA,gu).rgb,texture2D(gA,gv).rgb,gb);roughnessFactor=mix(gm.g*mix(1.,.50,damp),.045,pud);':'roughnessFactor=clamp((roughnessFactor+rAdd)*rMul,.035,1.);'));
 if(gr)f=f.replace('#include <normal_fragment_maps>',`vec3 na=texture2D(gN,gu).xyz*2.-1.,nb=texture2D(gN,gv).xyz*2.-1.;nb.xy=nb.xy*mat2(.8,.6,-.6,.8);vec3 nm=mix(na,nb,gb);nm.xy*=1.35*smoothstep(70.,8.,wD)*(1.-pud*.96);
  if(wN.y>.6){if(uRain>.01&&wD<22.){vec2 dr=drops(wP.xz,2.6,0.)+drops(wP.xz+3.7,3.9,2.)+drops(wP.xz+9.1,6.3,5.)*.7;nm.xy+=dr*uRain*.55*smoothstep(22.,6.,wD)*mix(.35,1.,pud);}nm.xy+=(vec2(texture2D(uN,wP.xz*.35+uT*.05).r,texture2D(uN,wP.xz*.35-uT*.04+.5).r)-.51)*.05*pud;normal=normalize(mat3(viewMatrix)*vec3(nm.x,max(nm.z,.3),nm.y));}`);
 f=f.replace('#include <lights_fragment_end>',`#include <lights_fragment_end>\n${gr?`reflectedLight.indirectDiffuse*=mix(1.,gm.r,.8);
  {vec3 ds=reflectedLight.directSpecular;reflectedLight.directSpecular=ds/(1.+.9*max(ds.r,max(ds.g,ds.b)));}float wg=wN.y>.6?max(pud,damp*.42):0.;if(uSS>.5&&wg>.02&&wD<130.){vec3 Vw=normalize(wP-cameraPosition),Nw=normalize(normal*mat3(viewMatrix));Nw=normalize(mix(Nw,vec3(0.,1.,0.),mix(.84,.45,pud)));vec3 Rw=reflect(Vw,Nw);Rw.y=abs(Rw.y)+.004;float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));vec4 r=ssr(wP+vec3(0.,.03,0.),normalize(Rw),j);float F=.03+.97*pow(1.-max(dot(-Vw,Nw),0.),4.2);float a=wg*r.a*smoothstep(130.,80.,wD);reflectedLight.indirectSpecular=mix(reflectedLight.indirectSpecular,min(r.rgb,vec3(3.5))*F,a);}`:''}`);
 f=f.replace('#include <fog_fragment>',`#ifdef USE_FOG
 float fF=exp(-fogDensity*fogDensity*vFogDepth*vFogDepth)*(1.-uMist*(1.-exp(-vFogDepth*.022))*exp(-max(wP.y,0.)*.13));vec3 fV=normalize(wP-cameraPosition);
 gl_FragColor.rgb=mix(fogColor+uSc*pow(max(dot(fV,uSd),0.),7.),gl_FragColor.rgb,fF);
#endif`);
 if(k==='win'||k==='glass'||k==='tower'){f=f.replace(COMMON,()=>COMMON+'\n'+ROOMF);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+ROOMV).replace('#include <begin_vertex>',`#include <begin_vertex>
 {vWq=wq;vec3 bO=vec3(0.);
 #ifdef USE_INSTANCING
 bO=instanceMatrix[3].xyz;
 #endif
 vec2 wc=floor((position.y-wq.y)*3.+.5)*vec2(1.7,3.1)+floor(((normal.z*position.x-normal.x*position.z)-wq.x)*3.+.5)*vec2(2.3,.9)+floor(bO.xz*.5+.5)*vec2(.71,1.33)+floor(normal.xz*2.+.5);vWr=fract(sin(vec4(dot(wc,vec2(127.1,311.7)),dot(wc,vec2(269.5,183.3)),dot(wc,vec2(419.2,371.9)),dot(wc,vec2(97.3,157.7))))*43758.5453);}`);
  f=f.replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nif(vWq.z>.1)metalnessFactor*=1.-.55*rmC;');}
 if(k==='win')f=f.replace('#include <emissivemap_fragment>',`totalEmissiveRadiance*=rmE;{vec2 q=vec2(wP.x+wP.z,wP.y);float b=.55+.75*nz(vec2(q.x*.9,q.y*.05))*nz2(vec2(q.x*.21,q.y*.33));totalEmissiveRadiance*=b*mix(.45,1.35,wv);vec2 bc=floor(q/vec2(2.7,3.3));float bh=fract(sin(dot(bc,vec2(41.3,289.1)))*43758.5),bk=uBurn*.62*smoothstep(.50,.80,nz(q*.021+.13)),bo=smoothstep(1.-bk,1.04-bk,bh)*step(.02,bk);if(bo>0.){float bf=nz(vec2(q.x*.23,q.y*.16-uT*.55)+bh)*.75+nz2(vec2(q.x*.7,q.y*.4-uT*1.1))*.45;totalEmissiveRadiance=mix(totalEmissiveRadiance,mix(vec3(.30,.022,.002),vec3(1.9,.62,.10),smoothstep(.35,1.05,bf))*(.25+bf),bo);}}`);
 if(k==='win'||k==='glass'||k==='tower')f=f.replace('#include <aomap_fragment>',`#include <aomap_fragment>
 if(vWq.z>.1){vec3 dl=(irradiance
 #if defined(USE_ENVMAP)&&defined(STANDARD)
 +iblIrradiance
 #endif
 )*RECIPROCAL_PI*eA;float gz=1.-pow(1.-max(-dot(normalize(wP-cameraPosition),wN),0.),3.);reflectedLight.indirectDiffuse+=rmA*dl*${k==='tower'?'.45':'1.'}*gz;if(rmC>.5)reflectedLight.indirectSpecular*=.55;}`);
 if(k==='glass'||k==='tower')f=f.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 vec2 pc=floor(vec2(wP.x+wP.z,wP.y)/vec2(1.5,1.8));vec2 ph2=fract(sin(vec2(dot(pc,vec2(127.1,311.7)),dot(pc,vec2(269.5,183.3))))*43758.5)-.5;normal=normalize(normal+mat3(viewMatrix)*vec3(ph2.x,ph2.y*.7,ph2.x)*.045*smoothstep(260.,60.,wD));`)
  .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
 {vec3 rV=reflect(normalize(wP-cameraPosition),normalize(normal*mat3(viewMatrix)));float az=atan(rV.x,rV.z)*7.+(wP.x+wP.z)*.045,rc=floor(az),rh=.10+.55*fract(sin(rc*91.7)*4375.5),el=rV.y/max(length(rV.xz),.05)+wP.y*.004;float bl=smoothstep(rh+.02,rh-.02,el);vec2 rw=fract(vec2(az*7.,el*26.));float ww=step(.3,rw.x)*step(.35,rw.y);reflectedLight.indirectSpecular*=mix(1.35,.34+.16*ww,bl);}`);
 // car paint mirrors the street: dark building line below, sky above
 if(k==='car'||k==='carglass')f=f.replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
 {vec3 cN=normalize(normal*mat3(viewMatrix)),cV=normalize(wP-cameraPosition),rV=reflect(cV,cN);float az=atan(rV.x,rV.z)*5.+(wP.x+wP.z)*.06,rc=floor(az),rh=.16+.50*fract(sin(rc*91.7)*4375.5),el=rV.y/max(length(rV.xz),.05);float up=smoothstep(rh-.05,rh+.05,el);reflectedLight.indirectSpecular*=mix(.30,1.55,up)*(1.+2.2*pow(1.-max(dot(-cV,cN),0.),4.));}`);
 // shop windows: a real room behind the glass. The ray is followed to a counter, the back wall, sides, floor or ceiling
 if(k==='shop')f=f.replace('#include <common>','#include <common>\nuniform sampler2D uFr,uPp;').replace('#include <map_fragment>',`vec3 shE,shF=vec3(0.);{vec2 cu=vMapUv*4.,cc=floor(cu),q=cu-cc;float id=cc.x+(3.-cc.y)*4.;vec2 at=vec2(mod(id,2.),7.-floor(id*.5))/vec2(2.,8.);
  vec2 S=vec2(7.3,2.9);vec3 V=normalize(wP-cameraPosition),o=vec3((q.x-.016)/.968*S.x,q.y/.873*S.y,0.),r=abs(wN.z)>.5?vec3(wN.z>0.?V.x:-V.x,V.y,max(abs(V.z),.02)):vec3(wN.x>0.?-V.z:V.z,V.y,max(abs(V.x),.02));const float D=3.0,M=1.05,CH=.98;
  // px: how much of the room one screen dot covers, for the right sharpness
  float px=wD*length(fwidth(V))*.72,ld=clamp(log2(px*float(textureSize(map,0).x)*.0684+1e-3),0.,5.);
  float tx=(r.x>0.?S.x-o.x:o.x)/max(abs(r.x),1e-4),ty=(r.y>0.?S.y-o.y:o.y)/max(abs(r.y),1e-4),tz=D/r.z,t=min(tz,min(tx,ty));vec3 h=o+r*t,c;
  #define AT(a,b,l) textureLod(map,at+vec2(clamp(a,.004+.002*exp2(l),.996-.002*exp2(l)),clamp(b,.006+.004*exp2(l),.994-.004*exp2(l)))/vec2(2.,8.),l).rgb
  bool wood=id==4.||id==8.||id==11.||id==12.;
  if(t==tz)c=AT(h.x/S.x,h.y/S.y,ld);
  else if(t==tx)c=AT(r.x>0.?.99-h.z/D*.41:.01+h.z/D*.41,h.y/S.y,min(ld+.5,5.))*.72;
  else if(r.y>0.){vec2 g=abs(fract(h.xz/vec2(.61,.61))-.5);c=(wood||id==14.?vec3(.085,.075,.068):vec3(.46,.45,.42))*(1.-.25*smoothstep(.46,.49,max(g.x,g.y)));float u=fract(h.z*.62),v=fract(h.x*.41);c=mix(c,vec3(2.3,2.2,1.95),smoothstep(.34,.37,u)*smoothstep(.55,.52,u)*smoothstep(.10,.12,v)*smoothstep(.90,.88,v));}
  else{if(wood){float b=floor(h.z*7.),j=fract(h.z*7.);c=vec3(.20,.115,.062)*(.75+.5*fract(sin(b*91.7+floor(h.x*.8+b*.37)*13.1)*437.5))*(.8+.4*texture2D(uN,vec2(h.x*.35,h.z*3.)).r)*(1.-.5*smoothstep(.06,.0,j));}
   else{vec2 k2=h.xz*2.2,e=abs(fract(k2)-.5);float d=mod(floor(k2.x)+floor(k2.y),2.);c=mix(vec3(.30,.29,.27),vec3(.40,.385,.355),id==6.||id==1.?d*2.5-1.2:d*.35)*(.85+.3*texture2D(uN,h.xz*.6).r)*(1.-.35*smoothstep(.47,.495,max(e.x,e.y)));}
   // the polished floor holds a soft picture of the back wall and the lamps
   float tb=(D-h.z)/r.z;vec2 rf=vec2(h.x+r.x*tb,-r.y*tb);c=c*(.55+.35*smoothstep(0.,2.5,h.z))+AT(rf.x/S.x,rf.y/S.y,min(ld+2.,5.))*.16;}
  // the counter and displays stand 1.05 m in: first the top you look down on, then the front
  float tm=M/r.z;if(tm<t){vec3 m=o+r*tm;if(r.y<0.&&m.y>CH){vec3 g=o+r*((CH-o.y)/r.y);if(g.z<M+.62&&g.z<h.z+.01){vec4 k3=textureLod(uFr,at+vec2(clamp(g.x/S.x,.01,.99),.505)/vec2(2.,8.),1.);c=mix(c,k3.rgb*.85,smoothstep(.6,.95,k3.a));}}
   // what it hides behind it is a little darker near the floor
   if(m.y<1.9&&m.y>0.){vec2 fu=vec2(clamp(m.x/S.x,.004,.996),clamp(m.y/1.9,.008,.996));vec4 k3=textureLod(uFr,at+fu/vec2(2.,8.),min(ld,3.));c=mix(c,k3.rgb,smoothstep(.12,.8,k3.a));}}
  // people who ran in off the street: up to three between the glass and the counter, pictures of the game's own civilians
  if(wD<75.&&o.y+r.y*(.34/r.z)<1.75){float au=abs(wN.z)>.5?(wN.z>0.?wP.x:-wP.x):(wN.x>0.?-wP.z:wP.z),sb=floor((au-o.x)/3.+.5)+floor((abs(wN.z)>.5?wP.z:wP.x)*.5)*7.+id*3.;
   for(int i=2;i>=0;i--){vec4 e=fract(sin(vec4(1.,2.3,3.7,5.1)*(sb*12.9898+float(i)*4.137))*43758.5);if(e.x>.60-.45*smoothstep(.55,.95,uWreck))continue;
    float z=.34+.24*float(i)+.10*e.y,ph=e.z*40.;vec3 m=o+r*(z/r.z);vec2 u=vec2((m.x-S.x*(.17+.33*float(i)+.16*(e.z-.5))-.018*sin(uT*.8+ph)*smoothstep(0.,1.5,m.y))/.889*(e.w>.5?1.:-1.)+.5,(m.y+.30+.004*sin(uT*1.9+ph))/2.);
    if(z/r.z<t&&u.x>.01&&u.x<.99&&u.y>.0&&u.y<.995){float n=floor(fract(e.y*7.3+float(i)*.37)*8.);vec4 k4=textureLod(uPp,vec2((n+u.x)/8.,u.y),clamp(log2(px*170.+1e-3),0.,4.));c=mix(c,(k4.rgb*1.9+.02)*(1.05-.25*z),smoothstep(.35,.65,k4.a));}}}
  c*=exp(-h.z*.05);rAdd=-.2;
  // as the end gets close the shops lose their power, their glass, and some catch fire
  float wk=max(uWreck,.24*step(wP.z,uShk));if(wk>.01){bool zf=abs(wN.z)>.5;float al=zf?(wN.z>0.?wP.x:-wP.x):(wN.x>0.?-wP.z:wP.z),bk=floor((al-o.x)/3.+.5),bh=fract(sin(bk*12.93+floor((zf?wP.z:wP.x)*.5+.37)*4.17+id*3.31)*43758.5),b2=fract(bh*37.7),b3=fract(bh*91.3);
   if(b2<wk*.62)c*=mix(.05,.9,step(.93,fract(sin(floor(uT*9.)*7.1+bh*50.)*437.5))*step(b2,wk*.62)*step(wk*.44,b2));
   if(b3<(wk-.35)*.55){vec3 fq=o+r*(1.6/r.z);float fl=nz(vec2(fq.x*.34+bh*7.,fq.y*.15-uT*.55))*.7+nz2(vec2(fq.x*.9+bh*3.,fq.y*.38-uT*1.1))*.55,fm=smoothstep(.22+fq.y*.20,.95+fq.y*.16,fl);shF=mix(vec3(.10,.012,.002),vec3(3.4,1.05,.16),fm)*(.2+fm)*smoothstep(-.7,.1,fq.y);c*=.25;}
   if(bh<wk*.95){vec2 ip=vec2(S.x*(.28+.44*fract(bh*31.)),1.05+.7*fract(bh*17.)),q=(o.xy-ip)*vec2(.62,1.);float L=length(q),an=(atan(q.y,q.x)/6.28318+.5)*17.,ai=floor(an),af=an-ai,r1=fract(sin(ai*41.3+bh*90.)*437.5),r2=fract(sin(mod(ai+1.,17.)*41.3+bh*90.)*437.5),rad=(.45+1.25*mix(r1,r2,af)+.28*abs(af-.5))*(.55+.7*fract(bh*57.));
    if(L<rad)rAdd=.9;else{float ln=smoothstep(.007+wD*.0007,.0,min(af,1.-af)*L*.36)*smoothstep(rad+1.5,rad,L)+smoothstep(.005+wD*.0007,.0,abs(L-rad-.33-.4*r1))*smoothstep(.0,.2,r2)*.7;c+=vec3(.16,.19,.21)*ln;}
    c+=vec3(.30,.36,.38)*smoothstep(.012+wD*.0008,.0,abs(L-rad));}}
  diffuseColor.rgb*=c*.45;shE=c;}`).replace('#include <emissivemap_fragment>','totalEmissiveRadiance=totalEmissiveRadiance*shE+shF;');
 s.fragmentShader=f}
