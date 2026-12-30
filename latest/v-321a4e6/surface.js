import * as THREE from 'three'; import {LOW,LEAST} from './env.js';
// weather and wear shared by every surface. uWet: puddles 0..1, uRain: falling now, uMist: ground mist, uPv: last frame (colour, distance) for reflections
const V4=n=>({value:[...Array(n)].map(()=>new THREE.Vector4(0,0,0,0))});
export const W={uCr:V4(8),uBl:V4(6),uCrOn:{value:1},uDs:V4(2),uWet:{value:.45},uRain:{value:0},uMist:{value:.05},uT:{value:0},uHm:{value:null},uHf:{value:null},uN:{value:null},uPv:{value:null},uPM:{value:new THREE.Matrix4()},uSS:{value:0},uSd:{value:new THREE.Vector3(0,1,0)},uSc:{value:new THREE.Color(0,0,0)},uBurn:{value:0},uFrost:{value:0},uWreck:{value:0},uShk:{value:-1e5},uSub:{value:Array.from({length:6},()=>new THREE.Vector2(0,1e5))},uBr:{value:null},uBn:{value:null},uDb:{value:null},uDn:{value:null},uRipOn:{value:1},uRip:{value:[0,1,2].map(()=>new THREE.Vector4(0,0,0,0))}};
// the shape of a chasm: xz of its middle, half-width, seed. rip.js has the same sums for the player
export const RIPF=`float ripT(float x){return abs(fract(x)-.5)*4.-1.;}
float ripC(float x,vec4 r){float s=r.w;return r.y+.55*sin(x*.55+s)+.2*sin(x*1.7+s*2.3)+.11*ripT(x*.83+s)+.05*ripT(x*2.9+s*3.);}
float ripW(float x,vec4 r){float s=r.w;return r.z*(.82+.2*sin(x*1.3+s*3.)+.12*sin(x*3.7+s))*(1.-.5*smoothstep(1.,9.,x*sign(sin(s*7.))));}
`;
export const LOBE=`float lobe(float a,float s){return 1.+.17*sin(2.*a+s)+.12*sin(3.*a+s*2.3)+.075*sin(5.*a+s*4.1)+.045*sin(9.*a+s*7.3)+.03*sin(17.*a+s*3.7);}
`;
const RIPD=LOBE+`uniform vec4 uCr[8];uniform float uCrOn;
// holes left by falling rocks: x is the distance from the nearest edge in hole widths, y is soot
vec2 crD(vec2 p){float n=9.,s=0.;if(uCrOn>.5)for(int i=0;i<8;i++){vec4 c=uCr[i];float r=max(abs(c.z),.001),d=length(p-c.xy)/r;if(d<4.5){vec2 q=(p-c.xy)/r;float a=atan(q.y,q.x);if(c.z>0.)n=min(n,d/lobe(a,fract(c.x*.137+c.y*.071)*6.2832)-.985);float k=textureLod(uN,vec2(a*.35+c.x*.1,d*.05+c.y*.1),0.).r-.51+.5*(textureLod(uN,vec2(a*1.3+c.y,d*.09),0.).g-.46);s=max(s,1.-smoothstep(1.15,3.3+5.5*k,d));}}return vec2(n,s);}
uniform vec4 uRip[3];uniform float uRipOn,uWreck,uShk;
${RIPF}float ripD(vec2 p){float d=9.;for(int i=0;i<3;i++){vec4 r=uRip[i];float x=p.x-r.x;if(r.z>0.&&uRipOn>.5&&abs(x)<10.4&&abs(p.y-r.y)<9.)d=min(d,abs(p.y-ripC(x,r))-ripW(x,r));}return d;}
`;
// the smashed street. The eye ray goes on down into a baked relief of broken slabs (tools/pack_wreck.py), so cracks have walls and a bottom.
// wk: how broken it is here, wq: the spot the ray really hits, wh: how deep that is in metres, wc: inside a crack, we: broken edge beside one
const WRECK=`uniform vec2 uSub[6];uniform sampler2D uBr,uBn,uDb,uDn;float wk=0.,wh=0.,wc=0.,we=0.,wg1=0.;vec2 wq,wL=vec2(1.);vec3 wT=vec3(1.);
const mat2 WM=mat2(.91,.41,-.41,.91);vec2 wuv(vec2 p){return WM*p/9.6;}
// how broken the street is: patches that spread and join as the end gets close, and always beside a chasm
float wkd(vec2 p,float rd,float cd){float a=uFrost>.01?.55*smoothstep(.30,.75,nz2(p*.014+.7)):sqrt(uWreck)*smoothstep(.62-.70*uWreck,.92-.62*uWreck,nz2(p*.013+.7)*.75+nz(p*.041)*.35);return clamp(max(max(a,.9*smoothstep(4.6,.5,rd)),.95*smoothstep(1.25,.15,cd+.5*nz(p*.4))),0.,1.);}
// height of the ground at p, 0 at the old road level. lm: sharpness
float wkh(vec2 p,out vec3 t){t=textureLod(uBr,wuv(p),wg1).rgb;float c=max(smoothstep(wL.x,wL.x*.45,t.g*.30),.55*smoothstep(wL.y,wL.y*.4,t.b*.12));return (t.r-.93)*.15*wk-c*.34*min(1.,wk*1.8);}
void wreck(vec3 P,float D,float rd,float cd){wq=P.xz;wk=wkd(P.xz,rd,cd)*smoothstep(130.,70.,D);if(wk<.02){wk=0.;return;}
 float v=.45+1.1*nz(P.xz*.09+.4);wL=vec2(.085*wk*v+.004,.026*smoothstep(.25,.9,wk)*v+.0005);wg1=clamp(log2(D*.55),0.,6.);
 vec3 V=normalize(P-cameraPosition);float far=smoothstep(26.,12.,D);if(far>.01){vec2 dd=V.xz/max(-V.y,.13)*far;const int N=STEPS;float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))),h0=0.,s0=0.;
  for(int i=0;i<N;i++){float s=(float(i)+.35+.65*j)/float(N);s=s*s*.42;float h=wkh(P.xz+dd*s,wT);if(-s<h){float a=s0,b=s;for(int k=0;k<REFINE;k++){float m=(a+b)*.5;if(-m<wkh(P.xz+dd*m,wT))b=m;else a=m;}wq=P.xz+dd*b;break;}h0=h;s0=s;wq=P.xz+dd*s;}}
 wh=wkh(wq,wT);wc=smoothstep(-.10,-.17,wh+(.93-wT.r)*.15*wk);we=smoothstep(wL.x+.055,wL.x,wT.g*.30)*smoothstep(.1,.5,wk)*(1.-wc);}`;
const COMMON=`uniform vec4 uDs[2];uniform float uWet,uRain,uMist,uT,uSS,uBurn,uFrost;uniform sampler2D uN,uPv;uniform mat4 uPM;uniform vec3 uSd,uSc;
float nz(vec2 p){return clamp((texture2D(uN,p).r-.51)*2.6+.5,0.,1.);}
float nz2(vec2 p){return clamp((texture2D(uN,p).g-.46)*2.4+.5,0.,1.);}`;
const GROUND=RIPD+`uniform sampler2D gM,gN,gA;
vec2 drops(vec2 p,float s,float o){p*=s;vec2 c=floor(p),f=fract(p)-.5;vec3 h=fract(sin(vec3(dot(c,vec2(127.1,311.7)),dot(c,vec2(269.5,183.3)),dot(c,vec2(419.2,371.9)))+o)*43758.5);float t=fract(uT*(.9+h.z*.6)+h.x);vec2 q=f-(h.xy-.5)*.45;float d=length(q),r=t*.42,w=sin((d-r)*62.)*smoothstep(.09,0.,abs(d-r))*(1.-t)*(1.-t);return q/max(d,.001)*w;}
vec4 ssr(vec3 P,vec3 R,float j){float s=.35+j*.35,ps=0.;vec2 uv=vec2(0.);for(int i=0;i<18;i++){vec4 c=uPM*vec4(P+R*s,1.);if(c.w<.1)break;uv=c.xy/c.w*.5+.5;if(uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.)return vec4(0.);float z=texture2D(uPv,uv).a,d=c.w-z;
  if(d>0.&&d<s*.44+.8){float a=ps,b=s;for(int k=0;k<4;k++){float m=(a+b)*.5;vec4 q=uPM*vec4(P+R*m,1.);vec2 u2=q.xy/q.w*.5+.5;if(q.w>texture2D(uPv,u2).a){b=m;uv=u2;}else a=m;}vec2 e=smoothstep(vec2(0.),vec2(.10),uv)*smoothstep(vec2(1.),vec2(.92),uv);return vec4(texture2D(uPv,uv).rgb,e.x*e.y);}
  ps=s;s=s*1.36+.12;}
 vec4 c=uPM*vec4(P+R*3000.,1.);uv=c.xy/c.w*.5+.5;if(c.w<0.||uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.)return vec4(0.);vec4 t=texture2D(uPv,uv);vec2 e=smoothstep(vec2(0.),vec2(.10),uv)*smoothstep(vec2(1.),vec2(.92),uv);return vec4(t.rgb,t.a>900.?e.x*e.y:0.);}`;
const PRE=`vec3 wP=cameraPosition+(-vViewPosition)*mat3(viewMatrix),wN=normalize(vNormal*mat3(viewMatrix));float wD=length(vViewPosition),pud=0.,damp=clamp(uWet*.7+uRain,0.,1.),rAdd=0.,rMul=1.,dsA=0.;\n`;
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
 mark:`vec2 cr=crD(wP.xz);float rdm=ripD(wP.xz);if(rdm<.02||cr.x<.05)discard;wreck(wP,wD,rdm,cr.x);{float mp=nz(wP.xz*.8+.3)*.6+nz2(wP.xz*2.1)*.4,mg=nz2(wP.xz*13.)*.5+nz(wP.xz*37.)*.5,wr=.10+.42*wk*smoothstep(.30,.75,mp);
  if(wk>0.){if(wc>.10||we>.55+.5*mg||wT.r<.45+.25*mp)discard;wP.xz=wq;}if(mg<wr*.85*smoothstep(26.,9.,wD))discard;diffuseColor.rgb*=exp(min(0.,wh)*5.)*mix(1.,.42+.45*mp,max(wk,.25))*(.85+.3*mg);}diffuseColor.rgb*=1.-.82*cr.y;`,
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
const vec3 HW[12]=vec3[12](vec3(0.334,0.263,0.167),vec3(0.394,0.364,0.255),vec3(0.201,0.235,0.263),vec3(0.231,0.431,0.530),vec3(0.055,0.030,0.020),vec3(0.280,0.190,0.055),vec3(0.293,0.078,0.055),vec3(0.128,0.164,0.133),vec3(0.580,0.592,0.573),vec3(0.530,0.530,0.482),vec3(0.041,0.049,0.056),vec3(0.437,0.394,0.330));
vec3 rmG=vec3(0.);uniform sampler2D uHm,uHf;uniform float uOff;
void room(vec3 P,vec3 N,float dist,float px,out vec3 A,out vec3 L,out float C){vec3 V=normalize(P-cameraPosition),T=normalize(cross(vec3(0.,1.,0.),N));vec2 o=vWq.xy,S=vWq.zw;vec3 r=vec3(dot(V,T),V.y,max(-dot(V,N),.04));float D=2.8+2.*vWr.y,ex=.35+1.6*vWr.x;
 vec3 lo=vec3(-ex,-.85,0.),hi=vec3(S.x+ex*1.1,S.y+.38,D),e=vec3(o,0.),tt=(mix(lo,hi,step(0.,r))-e)/(sign(r+1e-6)*max(abs(r),1e-4));float t=min(tt.x,min(tt.y,tt.z));vec3 h=e+r*t;
 // the back wall is one of twelve rooms modelled in Blender (blender/homes.py): eight homes, four offices
 int hi12=uOff>.5?8+int(vWr.z*3.99):int(vWr.z*7.35);if(hi12==10&&vWr.x>.35)hi12=8;vec3 w=HW[hi12],c;vec2 ha=vec2(float(hi12%4),float(2-hi12/4));float hl=clamp(log2(px*float(textureSize(uHm,0).x)*.0595+1e-3),0.,4.);
 bool bk=t==tt.z;if(bk||t==tt.x){vec2 b=vec2(bk?(h.x-S.x*.5)/4.2+.5+(vWr.x-.5)*.30:r.x>0.?1.-(h.z+.10)/4.2:(h.z+.10)/4.2,1.-(hi.y-h.y)/2.9);if(vWr.y>.5&&hi12<7&&bk)b.x=1.-b.x;c=b.x<.01||b.x>.99||b.y<.01?w:textureLod(uHm,(ha+vec2(clamp(b.x,.004+.003*exp2(hl),.996-.003*exp2(hl)),clamp(b.y,.006+.004*exp2(hl),.994-.004*exp2(hl))))/vec2(4.,3.),hl).rgb;if(!bk)c*=.80;
  if((hi12==7||hi12==10)&&(hi12==7?abs(b.x-.482)<.18&&abs(b.y-.595)<.15:abs(b.x-.5)<.31&&abs(b.y-.61)<.24))rmG=c*(.55+.25*step(.5,fract(sin(floor(uT*2.3+vWr.x*50.)*12.9)*437.5)));}
 else if(t==tt.y)c=r.y>0.?mix(vec3(.62,.60,.56),w,.25):hi12>7?vec3(.16,.17,.18):vec3(.27,.17,.10)*(.8+.3*step(.5,fract(h.x*2.7)));
 // a television lights the whole room in jumps
 if(hi12==7||hi12==10){float fl=.5+.5*fract(sin(floor(uT*3.1+vWr.x*90.)*78.2)*437.5);rmG+=c*vec3(.20,.34,.62)*fl*.30*exp(-.35*(D-h.z));}
 vec3 lp=vec3(S.x*.5,S.y+.2,D*.5);float d2=dot(h-lp,h-lp);L=c*(.55+2.6/(1.+d2));if(t==tt.y&&r.y>0.){if(hi12>7){vec2 lq=abs(fract(h.xz/vec2(1.6,1.3))-.5);L+=vec3(2.4)*step(lq.x,.30)*step(lq.y,.11);}else L+=vec3(2.6)*smoothstep(.30,.22,length(h.xz-lp.xz));}
 A=c*(.09+.75*exp(-h.z*.85)*smoothstep(-1.2,1.,h.y+.4))*.80;C=0.;
 // some people are still home, standing at the glass: waving, pointing, filming, or just looking up. The pictures are the game's own civilians
 float hw=fract(vWr.x*7.3+vWr.z*13.7+vWr.y*3.1);
 if(dist<170.&&uFrost<.01){float fl=clamp(log2(px*float(textureSize(uHf,0).x)*.13+1e-3),0.,4.);vec2 rz=r.xy/r.z;
  if(hw<.24)for(int i=0;i<2;i++){float e=fract(hw*37.+float(i)*.41),ph=e*40.+vWr.x*9.,z=.22-.10*float(i);if(i==1&&(hw>.09||S.x<1.0)||z/r.z>t)continue;
   vec2 q=o.xy+rz*z;q.x-=S.x*.5+(i==1?.27:hw<.09&&S.x>=1.0?-.27:(e-.5)*.3*S.x);q.y+=.62;q.x-=(.020*sin(uT*.9+ph)+.012*sin(uT*2.1+ph*2.))*smoothstep(.4,1.5,q.y);q.y-=.005*sin(uT*1.9+ph);
   float n=floor(fract(e*5.3+vWr.y)*8.),u=q.x/.96+.5,v=(q.y-.70)/1.40;
   // the raised arm waves; the head and body stay still
   if(n==0.||n==6.)u-=.055*sin(uT*6.5+ph)*smoothstep(.66,.98,v);
   if(u>.02&&u<.98&&v>0.&&v<.995){vec4 k=textureLod(uHf,vec2((n+u)/8.,(256.+368.*v)/624.),fl);float a=smoothstep(.35,.65,k.a);vec3 p=k.rgb*1.9+.02;A=mix(A,p*.74,a);L=mix(L,p*1.15,a);rmG*=1.-.8*a;}}
  // and things people keep on the windowsill: a cat, plants, a lamp, candles, a telescope, a sign
  float hs=fract(vWr.y*9.1+vWr.x*4.7+vWr.z*2.3);if(hs<(uOff>.5?.10:.40)){float e=fract(hs*61.),n=uOff>.5?1.+floor(e*2.):floor(e*8.);vec2 q=vec2(o.x+rz.x*.06,o.y-.05);q.x-=S.x*(fract(hs*17.)<.5?.27:.73);if(n>5.5)q.y-=.13;float u=q.x/.8+.5,v=q.y/.8;
   if(n==0.)u+=.012*sin(uT*1.3+hs*50.)*smoothstep(.40,.50,v);
   if(u>.02&&u<.98&&v>0.&&v<.98){vec4 k=textureLod(uHf,vec2((n+u)/8.,(256.*v)/624.),min(fl,3.));float a=smoothstep(.35,.65,k.a);A=mix(A,k.rgb*.75,a);L=mix(L,k.rgb*1.2,a);rmG*=1.-a;if(n==3.&&v>.36)rmG+=k.rgb*a*.9;if(n==4.&&k.r>.75&&k.b<.45)rmG+=k.rgb*a*1.8*(.85+.15*sin(uT*11.+hs*90.));}}
 }
 float dt=smoothstep(110.,45.,dist),bl=vWr.w<.42?S.y*(.12+1.7*vWr.w):0.;vec3 k=mix(vec3(.60,.55,.45),vec3(.68,.68,.66),step(.5,vWr.y));
 if(S.y-o.y<bl){float s=fract(o.y*15.);C=1.;A=k*mix(.86,.74+.26*s,smoothstep(26.,9.,dist));L=k*(.62+.25*(o.y/S.y));if(S.y-bl>o.y-.05)A*=.72;}
 else if(vWr.w>.60&&S.x<3.){float cw=S.x*(.12+.22*(vWr.w-.60)/.4),x=min(o.x,S.x-o.x);if(x<cw){C=1.;vec3 cc=vWr.y<.35?vec3(.55,.52,.47):vWr.y<.6?vec3(.36,.16,.13):vWr.y<.8?vec3(.20,.27,.35):vec3(.48,.42,.26);A=cc*mix(.72,.70+.13*sin(o.x*47.+1.3*sin(o.x*13.))+.07*sin(o.x*91.),dt);L=A*1.1;}}
 vec2 eg=min(o,S-o);float fr=step(min(eg.x,eg.y),.045);A=mix(A,vec3(.055),fr);L*=1.-fr;C=max(C,fr);rmG*=1.-.85*C;}
`,ROOMC=`vec3 rmA=vec3(0.),rmE=vec3(1.);float rmC=0.;{float rpx=wD*length(fwidth(normalize(wP-cameraPosition)))*.72;if(vWq.z>.1)room(wP,wN,wD,rpx,rmA,rmE,rmC);}`;
for(const k of['win','glass','tower'])ALB[k]=ALB[k].replace('ROOM',ROOMC);
export const KIND=new WeakMap();
const WK=WRECK.replace('STEPS',LEAST?'5':LOW?'8':'14').replace('REFINE',LOW?'3':'5');
// how deep the snow lies: drifts, footprint-sized lumps, fine grain, and two worn tracks in every lane
const SNOW=`float snowH(vec2 p){float x=abs(mod(p.x+24.2,48.4)-24.2),t=0.;for(int i=0;i<2;i++){float c=i==0?1.7:4.9;t=max(t,smoothstep(.34,.10,abs(abs(x-c+.10*sin(p.y*.11))-.72)));}
 float d=nz(p*.23)*.42+nz2(p*.9)*.26+nz(p*3.1)*.20+nz2(p*9.7)*.12;return d+.10-t*.20*step(x,6.4)*(.55+.9*nz(p*vec2(1.7,.30)));}
`;
export function surface(s,m,x){
 Object.assign(s.uniforms,W);let f=s.fragmentShader;const k=x.kind,gr=k==='road'||k==='walk',alb=(k==='ashlar'?ALB.wall:'')+(k?ALB[k]||'':'');
 if(gr){s.uniforms.gM={value:x.maps[0]};s.uniforms.gN={value:x.maps[1]};s.uniforms.gA={value:x.maps[2]}}
 f=f.replace('#include <common>','#include <common>\n'+COMMON+(gr?GROUND+WK+SNOW:k==='mark'?RIPD+WK:k==='shop'?'uniform float uWreck,uShk,uCrOn;uniform vec4 uBl[6];':''))
  .replace('#include <map_fragment>',PRE+(gr?`float rd=ripD(wP.xz),rn=exp(-rd*.8)*step(rd,5.);vec2 cr=crD(wP.xz);if(rd<0.||cr.x<0.)discard;for(int i=0;i<6;i++)if(abs(wP.x-uSub[i].x)<1.13&&wP.z<uSub[i].y-.12&&wP.z>uSub[i].y-4.98)discard;if(wN.y>.6){wreck(wP,wD,rd,cr.x);wP.xz=wq;}${ALB[k]}pud*=smoothstep(.6,.9,wN.y);pud*=1.-smoothstep(.0,.35,cr.y);diffuseColor.rgb*=ga*mix(1.,.56,damp)*mix(1.,.45,pud)*1.;
  vec3 wn=vec3(0.,1.,0.),wW=vec3(0.);
  if(wk>0.){vec2 bu=wuv(wP.xz);vec3 bn=texture2D(uBn,bu).xyz*2.-1.;bn.xy=(bn.xy*vec2(1.,1.))*WM;wn=normalize(vec3(bn.x*wk*1.25,1.,bn.y*wk*1.25));
   // loose stones and dust from the bed under the road: in every crack, over the low slabs, thicker where it is smashed
   vec2 du=wP.xz/1.45+vec2(0.,wh*1.3);vec3 db=texture2D(uDb,du).rgb,dn=texture2D(uDn,du).xyz*2.-1.;float n1=nz(wP.xz*.63)*.6+nz2(wP.xz*2.3)*.4,low=smoothstep(.86,.42,wT.r),grit=clamp(max(wc,max(we*.75,low*.8)*smoothstep(.30,.68,n1+.25*low)*smoothstep(.12,.55,wk)),0.,1.);
   vec3 bed=db*mix(vec3(.62,.55,.48),vec3(.95,.90,.84),n1)*mix(1.,.62,damp),tar=vec3(.030,.029,.028)*(.6+1.2*nz2(vec2(wP.x+wP.z,wh*3.)*3.1));
   // the wall of a crack: black tar on top, then the stone bed, then dark earth
   float dp=-wh;vec3 wall=mix(tar,bed*.85,smoothstep(.05,.085,dp+(n1-.5)*.03));wall=mix(wall,bed*vec3(.42,.34,.28),smoothstep(.16,.30,dp));
   diffuseColor.rgb*=1.+.55*we*n1-.25*wk*smoothstep(.6,.3,wT.r);diffuseColor.rgb=mix(diffuseColor.rgb,bed*.8,grit*(1.-wc)*.9);diffuseColor.rgb=mix(diffuseColor.rgb,wall,wc);
   float sky=exp(min(0.,wh+.02)*mix(4.,10.,wc));diffuseColor.rgb*=sky;pud*=(1.-wc)*(1.-grit*.8)*smoothstep(.97,.70,wT.r*wk+.2);dsA=max(dsA,grit*.95);
   wn=normalize(wn+vec3(dn.x,0.,dn.y)*grit*.95);
   // fire far down, only in the widest cracks and only where the ground runs hot: a dull red that lights the walls from below
   if(uFrost<.01){float hot=smoothstep(.42,.72,nz(wP.xz*.024+.31)+.30*rn)*smoothstep(.35,.95,max(uWreck,rn)),pu=.8+.2*sin(uT*1.3+wP.x*.4+wP.z*.27),q=smoothstep(.20,.40,dp)*wc*hot;
    float em=nz2(wP.xz*1.1+uT*.01);wW=(vec3(1.7,.24,.018)*q*q*(.15+em)+vec3(2.6,.85,.10)*pow(q,5.)*smoothstep(.50,.8,em))*pu;}}
  totalEmissiveRadiance+=wW;
  if(rd<5.){diffuseColor.rgb*=mix(1.,.34,smoothstep(.55,.0,rd+(nz(wP.xz*.7)-.5)*.35));totalEmissiveRadiance+=vec3(3.0,.58,.05)*ga*(exp(-rd*1.0)*2.1)*(.85+.15*sin(uT*2.3+wP.x*.7));}`:'#include <map_fragment>'))
  .replace('#include <color_fragment>','#include <color_fragment>\n'+(gr?'':alb+'float wu=smoothstep(.55,.95,wN.y)*damp;diffuseColor.rgb*=1.-.36*wu;rMul*=1.-'+(k==='grass'||k==='leaf'?'.08':'.62')+'*wu;'))
  .replace('#include <roughnessmap_fragment>','{float ds=0.;for(int i=0;i<2;i++){vec4 c=uDs[i];if(c.w>.0){float dx=abs(wP.x-c.x);ds=max(ds,c.w*smoothstep(0.,14.,c.z-abs(wP.z-c.y)-6.*nz(wP.xz*.05))*(1.-smoothstep(11.,17.,dx)));}}if(ds>.01){float dn=nz(wP.xz*.31)*.6+nz2(wP.xz*1.3+wP.y)*.4,da=ds*(smoothstep(.25,.85,wN.y)*mix(.80,.30,smoothstep(.35,.75,dn))+(1.-smoothstep(.25,.85,wN.y))*.30*smoothstep(6.,.0,wP.y));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.145,.129,.108)*(.75+.4*dn),da);rAdd+=da*.8;dsA=da;}}\n'+(gr?`if(uFrost>.0){float sh=snowH(wP.xz),fs=smoothstep(.30,.80,wN.y)*smoothstep(.36,.47,sh+.10*(1.-wT.r)*wk);vec3 sc=mix(vec3(.50,.56,.63),vec3(.80,.86,.92),smoothstep(.40,.72,sh));sc*=.90+.16*nz(wP.xz*5.3);diffuseColor.rgb=mix(diffuseColor.rgb*mix(1.,.72,smoothstep(.22,.38,sh)*uFrost),sc,fs*.94*uFrost);rAdd+=fs*.6;dsA=max(dsA,fs*uFrost);}`:'')+'if(uFrost>.0'+(gr?'&&false':'')+'){float fz=nz(wP.xz*.21)*.6+nz2(wP.xz*.9+wP.y*.7)*.4,fs=smoothstep(.30,.80,wN.y)*smoothstep(.22,.55,fz)*'+(gr?'.80':'.95')+'+(1.-smoothstep(.3,.8,wN.y))*.20*smoothstep(.45,.9,nz2(vec2(wP.x+wP.z,wP.y*.4)*.17));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.70,.77,.84)*(.82+.36*fz),fs*uFrost);rAdd+=fs*.6;}\n#include <roughnessmap_fragment>\n'+(gr?'vec3 gm=mix(texture2D(gA,gu).rgb,texture2D(gA,gv).rgb,gb);pud*=1.-.9*dsA;roughnessFactor=mix(mix(gm.g*mix(1.,.50,damp),.045,pud),.95,dsA);':'roughnessFactor=clamp((roughnessFactor+rAdd)*rMul,.035,1.);'));
 if(gr)f=f.replace('#include <normal_fragment_maps>',`vec3 na=texture2D(gN,gu).xyz*2.-1.,nb=texture2D(gN,gv).xyz*2.-1.;nb.xy=nb.xy*mat2(.8,.6,-.6,.8);vec3 nm=mix(na,nb,gb);nm.xy*=1.35*smoothstep(70.,8.,wD)*(1.-pud*.96);
  if(wN.y>.6){if(uRain>.01&&wD<22.){vec2 dr=drops(wP.xz,2.6,0.)+drops(wP.xz+3.7,3.9,2.)+drops(wP.xz+9.1,6.3,5.)*.7;nm.xy+=dr*uRain*.55*smoothstep(22.,6.,wD)*mix(.35,1.,pud);}nm.xy+=(vec2(texture2D(uN,wP.xz*.35+uT*.05).r,texture2D(uN,wP.xz*.35-uT*.04+.5).r)-.51)*.05*pud;if(uFrost>.01){float e=.035,h0=snowH(wP.xz),k=smoothstep(.34,.46,h0)*smoothstep(26.,7.,wD);vec2 gd=vec2(snowH(wP.xz+vec2(e,0.))-h0,snowH(wP.xz+vec2(0.,e))-h0)/e;nm.xy=mix(nm.xy,-gd*.34,k*uFrost);}nm.xy*=1.-.8*wc;normal=normalize(mat3(viewMatrix)*normalize(vec3(nm.x+wn.x*1.2,max(nm.z,.3)*wn.y,nm.y+wn.z*1.2)));}`);
 f=f.replace('#include <lights_fragment_end>',`#include <lights_fragment_end>\n${gr?`reflectedLight.indirectDiffuse*=mix(1.,gm.r,.8);
  {vec3 ds=reflectedLight.directSpecular;reflectedLight.directSpecular=ds/(1.+.9*max(ds.r,max(ds.g,ds.b)));}float wg=wN.y>.6?max(pud,damp*.42):0.;if(uSS>.5&&wg>.02&&wD<130.){vec3 Vw=normalize(wP-cameraPosition),Nw=normalize(normal*mat3(viewMatrix));Nw=normalize(mix(Nw,vec3(0.,1.,0.),mix(.84,.45,pud)));vec3 Rw=reflect(Vw,Nw);Rw.y=abs(Rw.y)+.004;float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));vec4 r=ssr(wP+vec3(0.,.03,0.),normalize(Rw),j);float F=.03+.97*pow(1.-max(dot(-Vw,Nw),0.),4.2);float a=wg*r.a*smoothstep(130.,80.,wD);reflectedLight.indirectSpecular=mix(reflectedLight.indirectSpecular,min(r.rgb,vec3(3.5))*F,a);}`:''}`);
 if(gr)f=f.replace('#include <opaque_fragment>','outgoingLight*=1.-.90*cr.y;\n#include <opaque_fragment>');
 f=f.replace('#include <fog_fragment>',`#ifdef USE_FOG
 float fF=exp(-fogDensity*fogDensity*vFogDepth*vFogDepth)*(1.-uMist*(1.-exp(-vFogDepth*.022))*exp(-max(wP.y,0.)*.13));vec3 fV=normalize(wP-cameraPosition);
 gl_FragColor.rgb=mix(fogColor+uSc*pow(max(dot(fV,uSd),0.),7.),gl_FragColor.rgb,fF);
#endif`);
 if(k==='win'||k==='glass'||k==='tower'){s.uniforms.uOff={value:k==='win'?0:1};f=f.replace(COMMON,()=>COMMON+'\n'+ROOMF);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+ROOMV).replace('#include <begin_vertex>',`#include <begin_vertex>
 {vWq=wq;vec3 bO=vec3(0.);
 #ifdef USE_INSTANCING
 bO=instanceMatrix[3].xyz;
 #endif
 vec2 wc=floor((position.y-wq.y)*3.+.5)*vec2(1.7,3.1)+floor(((normal.z*position.x-normal.x*position.z)-wq.x)*3.+.5)*vec2(2.3,.9)+floor(bO.xz*.5+.5)*vec2(.71,1.33)+floor(normal.xz*2.+.5);vWr=fract(sin(vec4(dot(wc,vec2(127.1,311.7)),dot(wc,vec2(269.5,183.3)),dot(wc,vec2(419.2,371.9)),dot(wc,vec2(97.3,157.7))))*43758.5453);}`);
  f=f.replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nif(vWq.z>.1)metalnessFactor*=1.-.55*rmC;');}
 if(k==='win')f=f.replace('#include <emissivemap_fragment>',`totalEmissiveRadiance*=rmE;{vec2 q=vec2(wP.x+wP.z,wP.y);float b=.55+.75*nz(vec2(q.x*.9,q.y*.05))*nz2(vec2(q.x*.21,q.y*.33));totalEmissiveRadiance*=b*mix(.45,1.35,wv);vec2 bc=floor(q/vec2(2.7,3.3));float bh=fract(sin(dot(bc,vec2(41.3,289.1)))*43758.5),bk=uBurn*.62*smoothstep(.50,.80,nz(q*.021+.13)),bo=smoothstep(1.-bk,1.04-bk,bh)*step(.02,bk);if(bo>0.){float bf=nz(vec2(q.x*.23,q.y*.16-uT*.55)+bh)*.75+nz2(vec2(q.x*.7,q.y*.4-uT*1.1))*.45;totalEmissiveRadiance=mix(totalEmissiveRadiance,mix(vec3(.30,.022,.002),vec3(1.9,.62,.10),smoothstep(.35,1.05,bf))*(.25+bf),bo);}}`);
 if(k==='win'||k==='glass'||k==='tower')f=f.replace('#include <lights_fragment_begin>','totalEmissiveRadiance+=rmG;\n#include <lights_fragment_begin>');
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
 if(k==='shop')f=f.replace('#include <common>','#include <common>\nuniform sampler2D uFr;').replace('#include <map_fragment>',`vec3 shE,shF=vec3(0.);{vec2 cu=vMapUv*4.,cc=floor(cu),q=cu-cc;float id=cc.x+(3.-cc.y)*4.;vec2 at=vec2(mod(id,2.),7.-floor(id*.5))/vec2(2.,8.);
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
  // how hard a blast nearby hit this shop front
  float bl=0.;{vec2 sc=wP.xz+(abs(wN.z)>.5?vec2(wN.z>0.?1.:-1.,0.):vec2(0.,wN.x>0.?-1.:1.))*(S.x*.5-o.x);if(uCrOn>.5)for(int i=0;i<6;i++)if(uBl[i].z>0.)bl=max(bl,1.6-distance(sc,uBl[i].xy)/uBl[i].z*.8);}
  // people who ran in off the street: up to three between the glass and the counter, pictures of the game's own civilians
  c*=exp(-h.z*.05);rAdd=-.2;
  // as the end gets close the shops lose their power, their glass, and some catch fire
  float wk=max(max(uWreck,.24*step(wP.z,uShk)),smoothstep(.30,.95,bl));if(wk>.01){bool zf=abs(wN.z)>.5;float al=zf?(wN.z>0.?wP.x:-wP.x):(wN.x>0.?-wP.z:wP.z),bk=floor((al-o.x)/3.+.5),bh=fract(sin(bk*12.93+floor((zf?wP.z:wP.x)*.5+.37)*4.17+id*3.31)*43758.5),b2=fract(bh*37.7),b3=fract(bh*91.3);
   if(b2<wk*.62)c*=mix(.05,.9,step(.93,fract(sin(floor(uT*9.)*7.1+bh*50.)*437.5))*step(b2,wk*.62)*step(wk*.44,b2));
   if(b3<(wk-.35)*.55){vec3 fq=o+r*(1.6/r.z);float fl=nz(vec2(fq.x*.34+bh*7.,fq.y*.15-uT*.55))*.7+nz2(vec2(fq.x*.9+bh*3.,fq.y*.38-uT*1.1))*.55,fm=smoothstep(.22+fq.y*.20,.95+fq.y*.16,fl);shF=mix(vec3(.10,.012,.002),vec3(3.4,1.05,.16),fm)*(.2+fm)*smoothstep(-.7,.1,fq.y);c*=.25;}
   if(bl>.8){// blown right out: only teeth of glass left round the frame
     float pw=S.x/3.,px2=mod(o.x,pw),ed=min(min(px2,pw-px2),min(o.y,2.55-o.y)),sd=(min(px2,pw-px2)<min(o.y,2.55-o.y)?o.y:o.x)*3.1+floor(o.x/pw)*7.,si=floor(sd),sf=sd-si,a1=fract(sin(si*41.3+bh*90.)*437.5),a2=fract(sin((si+1.)*41.3+bh*90.)*437.5),th=.04+.34*pow(mix(a1,a2,sf),2.)*(1.-1.4*abs(sf-.5))+.10*a1;
     if(o.y>2.55||ed>th)rAdd=.95;else c=c*.8+vec3(.05,.065,.07);c+=vec3(.17,.21,.22)*smoothstep(.010+wD*.0008,.0,abs(ed-th))*step(o.y,2.5);}
   else if(bh<wk*.95){vec2 ip=vec2(S.x*(.28+.44*fract(bh*31.)),1.05+.7*fract(bh*17.)),q=(o.xy-ip)*vec2(.62,1.);float L=length(q),an=(atan(q.y,q.x)/6.28318+.5)*17.,ai=floor(an),af=an-ai,r1=fract(sin(ai*41.3+bh*90.)*437.5),r2=fract(sin(mod(ai+1.,17.)*41.3+bh*90.)*437.5),rad=(.45+1.25*mix(r1,r2,af)+.28*abs(af-.5))*(.55+.7*fract(bh*57.));
    if(L<rad)rAdd=.9;else{float ln=smoothstep(.007+wD*.0007,.0,min(af,1.-af)*L*.36)*smoothstep(rad+1.5,rad,L)+smoothstep(.005+wD*.0007,.0,abs(L-rad-.33-.4*r1))*smoothstep(.0,.2,r2)*.7;c+=vec3(.16,.19,.21)*ln;}
    c+=vec3(.30,.36,.38)*smoothstep(.012+wD*.0008,.0,abs(L-rad));}}
  diffuseColor.rgb*=c*.45;shE=c;}`).replace('#include <emissivemap_fragment>','totalEmissiveRadiance=totalEmissiveRadiance*shE+shF;');
 s.fragmentShader=f}
