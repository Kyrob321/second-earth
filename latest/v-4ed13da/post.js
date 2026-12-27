import * as THREE from 'three'; import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js'; import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js'; import {W} from './surface.js';
// scene -> half-size copy with distance -> contact shadows -> bloom -> grade. The half-size copy is also what wet ground reflects next frame.
const VS='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',HF=THREE.HalfFloatType,mk=(uniforms,fragmentShader)=>new THREE.ShaderMaterial({uniforms,vertexShader:VS,fragmentShader:'varying vec2 u;\n'+fragmentShader,depthTest:false,depthWrite:false,toneMapped:false}),V=v=>({value:v});
const CC=new THREE.Color();
export class Post{constructor(rn,low,least){this.rn=rn;this.rt=new THREE.WebGLRenderTarget(4,4,{type:HF,samples:least?0:low?2:4});this.rt.depthTexture=new THREE.DepthTexture(4,4);const h=t=>new THREE.WebGLRenderTarget(4,4,{type:t,depthBuffer:false});this.half=h(HF);this.ao=h(THREE.UnsignedByteType);this.ao2=h(THREE.UnsignedByteType);this.bloom=new UnrealBloomPass(new THREE.Vector2(4,4),.2,.45,1.15);this.bloom.blendMaterial=new THREE.ShaderMaterial({colorWrite:false,depthTest:false,depthWrite:false,vertexShader:'void main(){gl_Position=vec4(2.,2.,2.,1.);}',fragmentShader:'void main(){gl_FragColor=vec4(0.);}'});this.q=new FullScreenQuad();
  const nf=this.nf=V(new THREE.Vector2(.08,4500)),tn=this.tn=V(new THREE.Vector2(1,1)),px=this.px=V(new THREE.Vector2(1,1));W.uPv.value=this.half.texture;
  this.mCopy=mk({c:V(this.rt.texture),d:V(this.rt.depthTexture),nf},`uniform sampler2D c,d;uniform vec2 nf;void main(){float z=texture2D(d,u).r;gl_FragColor=vec4(min(texture2D(c,u).rgb,vec3(7.)),nf.x*nf.y/(nf.y-z*(nf.y-nf.x)));}`);
  this.mAO=mk({c:V(this.half.texture),tn,px},`uniform sampler2D c;uniform vec2 tn,px;vec3 P(vec2 q){float z=texture2D(c,q).a;return vec3((q*2.-1.)*tn*z,-z);}
   void main(){vec3 p=P(u);if(-p.z>90.){gl_FragColor=vec4(1.);return;}vec3 r=P(u+vec2(px.x,0.))-p,l=p-P(u-vec2(px.x,0.)),t=P(u+vec2(0.,px.y))-p,b=p-P(u-vec2(0.,px.y));vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b));
   float j=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837)))),o=0.;for(int i=0;i<8;i++){float k=(float(i)+j)/8.,a=(float(i)+j*2.)*2.39996,R=mix(.10,1.25,k*k);vec2 s=vec2(cos(a),sin(a))*R*.5/(tn*max(-p.z,.4));s=clamp(s,-.16,.16);vec3 v=P(u+s)-p;float d=dot(v,v),e=max(0.,dot(v,n)-.012*(1.-p.z*.12))/sqrt(d+.0004);o+=e*smoothstep(2.2,.15,d);}
   float ao=1.-clamp(o/8.*1.75,0.,.86);gl_FragColor=vec4(mix(ao,1.,smoothstep(45.,90.,-p.z)));}`);
  this.mBl=mk({a:V(this.ao.texture),c:V(this.half.texture),px},`uniform sampler2D a,c;uniform vec2 px;void main(){float z=texture2D(c,u).a,s=0.,w=0.;for(int x=-2;x<2;x++)for(int y=-2;y<2;y++){vec2 q=u+(vec2(x,y)+.5)*px;float k=exp(-abs(texture2D(c,q).a-z)*6./(.3+z*.12));s+=texture2D(a,q).r*k;w+=k;}gl_FragColor=vec4(s/max(w,.0001));}`);
  this.gr={c:V(this.rt.texture),h:V(this.half.texture),a:V(this.ao2.texture),bl:V(this.bloom.renderTargetsHorizontal[0].texture),sp:V(0),tn,iv:V(new THREE.Matrix4()),pm:V(new THREE.Matrix4()),mb:V(.4),toneMappingExposure:V(1),sh:V(new THREE.Vector3(0,0,0)),hi:V(new THREE.Vector3(1,1,1)),sat:V(1.1),con:V(1.1),ex:V(1),tm:V(0)};
  this.gr.fl=V(0);this.mOut=mk(this.gr,`uniform sampler2D c,h,a,bl;uniform vec2 tn;uniform mat4 iv,pm;uniform float sp,mb,sat,con,ex,tm;uniform vec3 sh,hi;
   #include <common>
   #include <tonemapping_pars_fragment>
   void main(){vec3 k=texture2D(c,u).rgb;if(sp<.5){float z=texture2D(h,u).a;if(mb>.01&&z>1.3){vec4 w=iv*vec4((u*2.-1.)*tn*z,-z,1.),q=pm*w;vec2 v=(u-(q.xy/q.w*.5+.5))*mb;float l=length(v);v*=min(1.,.022/max(l,1e-5));if(l>.0016){float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))-.5;for(int i=1;i<6;i++)k+=texture2D(c,u-v*((float(i)+j)/5.-.5)).rgb;k/=6.;}}k*=mix(vec3(1.),vec3(texture2D(a,u).r),.92);}
    k+=texture2D(bl,u).rgb;k*=ex;float lu=dot(k,vec3(.2126,.7152,.0722));k=max(vec3(0.),mix(vec3(lu),k,sat));k=k*mix(vec3(1.)+sh,hi,smoothstep(.0,.9,lu));
    vec3 o=tm<.5?ACESFilmicToneMapping(k):AgXToneMapping(k);if(tm>.5){o=clamp(o,0.,1.);o=pow(o,vec3(con));}
    if(sp<.5){vec2 q=u-.5;o*=1.-.34*smoothstep(.18,.62,dot(q,q)*1.35);}
    o=mix(o*12.92,1.055*pow(max(o,vec3(0.)),vec3(1./2.4))-.055,step(.0031308,o));o+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.23)))*43758.5)-.5)/255.;gl_FragColor=vec4(o,1.);}`);
  this.mOut.vertexShader='varying vec2 u;uniform float fl;void main(){u=vec2(mix(uv.x,1.-uv.x,fl),uv.y);gl_Position=vec4(position.xy,0.,1.);}'; // fl 1: seen in a mirror
  this.vp=new THREE.Matrix4();this.on={ao:least?0:1,mb:low?0:1,ssr:least?0:1}}
 setSize(w,h){this.rt.setSize(w,h);const a=Math.max(2,w>>1),b=Math.max(2,h>>1);for(const t of[this.half,this.ao,this.ao2])t.setSize(a,b);this.bloom.setSize(a,b);this.px.value.set(1/a,1/b)}
 pass(m,t){this.q.material=m;this.rn.setRenderTarget(t);this.q.render(this.rn)}
 render(scene,cam,space){const rn=this.rn,g=this.gr;g.sp.value=space?1:0;const t=Math.tan(cam.fov*Math.PI/360);this.tn.value.set(t*cam.aspect,t);this.nf.value.set(cam.near,cam.far);W.uSS.value=this.ok&&this.on.ssr&&!space?1:0;
  rn.setRenderTarget(this.rt);rn.clear();rn.render(scene,cam);
  this.pass(this.mCopy,this.half);if(!space){if(this.on.ao){this.pass(this.mAO,this.ao);this.pass(this.mBl,this.ao2)}else{rn.getClearColor(CC);const a=rn.getClearAlpha();rn.setRenderTarget(this.ao2);rn.setClearColor(0xffffff,1);rn.clear();rn.setClearColor(CC,a)}g.iv.value.copy(cam.matrixWorld);g.pm.value.copy(this.vp);this.vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);if(!this.ok)g.pm.value.copy(this.vp);W.uPM.value.copy(this.vp);this.ok=1;g.mb.value=this.on.mb?.38:0}else this.ok=0;
  this.bloom.render(rn,null,this.half,0,false);this.pass(this.mOut,null)}}
