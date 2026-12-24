import * as THREE from 'three';
const L=new THREE.TextureLoader();
const sign=(w,h,draw)=>{const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};export{sign};
export const tex=(f,srgb,rep=1)=>{const t=L.load('assets/'+f);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rep,rep);t.anisotropy=8;if(srgb)t.colorSpace=THREE.SRGBColorSpace;return t};
export const noise=tex('noise.png');
// the eclipse: every surface knows where the planet's shadow edge is. x edge z, y softness, z sun allowed anyway (fire phase)
export const E={uE:{value:new THREE.Vector4(-9999,40,0,0)},uEA:{value:new THREE.Vector3(1,1,1)}};
export const patch=(m,clip)=>{m.userData.clip=clip;m.onBeforeCompile=s=>{Object.assign(s.uniforms,E);if(clip)s.uniforms.uC=clip;
 s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec4 uE;uniform vec3 uEA;'+(clip?'uniform vec2 uC;varying vec3 vO;':'')).replace('#include <clipping_planes_fragment>',clip?'float cj=sin(vO.x*1.9+vO.z*1.3)*.5+sin(vO.z*3.1)*.35;if(vO.y<uC.x+cj||vO.y>uC.y+cj)discard;':'')
 .replace('#include <lights_fragment_begin>','vec3 eW=cameraPosition+(-vViewPosition)*mat3(viewMatrix);float eM=smoothstep(uE.x-uE.y,uE.x+uE.y,eW.z+eW.y*.25);\n'+THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );','getDirectionalLightInfo( directionalLight, directLight );directLight.color*=max(eM,uE.z);'))
 .replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nvec3 eA=mix(uEA,vec3(1.),eM);reflectedLight.indirectDiffuse*=eA;reflectedLight.indirectSpecular*=eA;');
 if(clip)s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;')};m.customProgramCacheKey=()=>clip?'eclip':'ecl';return m};
export const clipMat=m=>{const c=m.clone();c.side=THREE.DoubleSide;c.userData={};return patch(c,{value:new THREE.Vector2(0,99)})};
const std=(o)=>patch(new THREE.MeshStandardMaterial(o)), M={};
const br=(n,c)=>{const o=std({color:c,map:brick,normalMap:brickN,roughness:.9});M['Brick '+n]=o};
const brick=tex('brick.jpg',true),brickN=tex('brick_n.jpg'); for(const t of[brick,brickN])t.repeat.set(1/2.2,1/1.8);
br('red',0xa8593f);br('brown',0x8a6450);br('tan',0xb99a78);br('soot',0x6d5a52);
const conc=()=>({map:tex('Concrete034_Color.jpg',true),normalMap:tex('Concrete034_NormalGL.jpg'),roughnessMap:tex('Concrete034_Roughness.jpg')});
export const road=std({map:tex('Asphalt031_Color.jpg',true),normalMap:tex('Asphalt031_NormalGL.jpg'),roughnessMap:tex('Asphalt031_Roughness.jpg'),color:0x74787d,roughness:.62});
export const walk=std({...conc(),color:0x6f6b64});
M['Sidewalk']=walk; M['Stone trim']=std({color:0x8c8578,roughness:.85}); M['Painted iron']=std({color:0x1a1c1e,roughness:.5,metalness:.5}); M['Window frame']=std({color:0x3a3a3a,roughness:.6});
M['Glass dark']=std({color:0x0b1014,roughness:.08,metalness:.4,envMapIntensity:1.6});
export const lit={}; const em=(n,c,e,i)=>{const m=std({color:c,emissive:e,emissiveIntensity:i,roughness:/Window/.test(n)?.1:.4,metalness:/Window/.test(n)?.4:0,envMapIntensity:1.6});m.userData.base=i;M[n]=m;return m};
lit.w1=em('Window warm',0x0d1115,0xffa04e,1.5);lit.w2=em('Window dim',0x0c1013,0xff8a34,.55);lit.w3=em('Window TV',0x0a1015,0x74a8ff,.75);
lit.shop=em('Shop light',0x20160c,0xffb469,.75);lit.lamp=em('Lamp head',0xffe0b0,0xffbd78,14);
// eight shops: a sign and a window each, drawn into one atlas (4 x 2 cells)
export const shopTex=(()=>{const c=document.createElement('canvas');c.width=c.height=2048;const g=c.getContext('2d');let s=7;const R=()=>(s=(s*16807)%2147483647)/2147483647;
 const A=[['DELI & GROCERY','#b3151b','#fff','goods'],['PIZZA  $1.50','#f3e9d2','#b3151b','counter'],['Nail Salon','#e9b7c6','#5a1230','chairs'],['PHARMACY','#0d4c9a','#fff','goods'],['Coffee','#1d2a22','#efe3c8','counter'],['HOT BAGELS','#f2b81f','#1c1408','counter'],['Midtown Diner','#18233c','#ff6a5a','chairs'],['HARDWARE & KEYS','#e8762c','#14100c','goods']];
 A.forEach(([t,bg,fg,k],i)=>{const X=(i%4)*512,Y=((i/4)|0)*1024;g.save();g.translate(X,Y);g.beginPath();g.rect(0,0,512,1024);g.clip();g.fillStyle=bg;g.fillRect(0,0,512,128);g.fillStyle=fg;g.font=(i%3===2?'italic 700 ':'700 ')+(t.length>12?54:68)+'px Helvetica,Arial';g.textAlign='center';g.textBaseline='middle';g.fillText(t,256,68);
  // room: back wall, ceiling lights, floor
  const w=['#cfc6b4','#e6c79a','#f0d8dd','#dfe8ee','#8a6a4a','#e8d2a0','#a8c0b8','#c9b89a'][i];g.fillStyle=w;g.fillRect(0,128,512,896);const gr=g.createLinearGradient(0,128,0,1024);gr.addColorStop(0,'#0006');gr.addColorStop(.25,'#0000');gr.addColorStop(1,'#0009');g.fillStyle=gr;g.fillRect(0,128,512,896);
  g.fillStyle='#fffbe8';for(let q=0;q<4;q++){g.fillRect(40+q*124,175,74,14);g.fillRect(70+q*104,225,50,8)}g.fillStyle='#3a2f26';g.beginPath();g.moveTo(0,1024);g.lineTo(70,820);g.lineTo(442,820);g.lineTo(512,1024);g.fill();
  if(k==='goods')for(let q=0;q<5;q++){const y=330+q*112;g.fillStyle='#4a4038';g.fillRect(12,y+92,488,12);for(let x=16;x<490;){const ww=16+R()*30,h=44+R()*44;g.fillStyle=`hsl(${R()*360} ${40+R()*40}% ${35+R()*35}%)`;g.fillRect(x,y+92-h,ww,h);g.fillStyle='#fff9';g.fillRect(x+4,y+92-h*.6,ww-8,h*.2);x+=ww+3}}
  if(k==='counter'){g.fillStyle='#2a221c';for(let q=0;q<3;q++){g.fillRect(40+q*150,300,130,190);g.fillStyle='#f4ead2';for(let l=0;l<7;l++)g.fillRect(54+q*150,320+l*23,60+R()*44,7);g.fillStyle='#2a221c'}g.fillStyle='#6b4a30';g.fillRect(20,690,472,190);g.fillStyle='#d9e6ea55';g.fillRect(20,600,472,92);for(let q=0;q<9;q++){g.fillStyle=`hsl(${25+R()*18} 65% ${40+R()*22}%)`;g.beginPath();g.ellipse(60+q*50,672,22,15,0,0,7);g.fill()}g.fillStyle='#22262b';g.fillRect(330,560,44,130);g.beginPath();g.arc(352,540,24,0,7);g.fill()}
  if(k==='chairs')for(let q=0;q<4;q++){const x=30+q*122;g.fillStyle=i===6?'#a3262a':'#fff';g.fillRect(x,620,90,150);g.fillStyle='#5b4a3c';g.fillRect(x-8,770,106,16);g.fillRect(x+36,786,14,110);g.fillStyle='#ffd9a0';g.beginPath();g.arc(x+45,360,20,0,7);g.fill();g.fillStyle='#222';g.fillRect(x+43,128,4,215)}
  if(i%2){g.fillStyle='#e8242e';g.font='700 46px Helvetica';g.textAlign='left';g.strokeStyle='#e8242e';g.lineWidth=5;g.strokeRect(330,255,150,64);g.fillText('OPEN',340,290)}
  g.fillStyle='#fff2';g.beginPath();g.moveTo(60,1024);g.lineTo(280,128);g.lineTo(380,128);g.lineTo(160,1024);g.fill();g.restore()});
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t})();
export const shopMat=patch(new THREE.MeshStandardMaterial({map:shopTex,emissive:0xffffff,emissiveMap:shopTex,emissiveIntensity:.4,roughness:.25,metalness:0}));
lit.shop.emissiveMap=null;
em('Tail light',0x300000,0xff1408,5);em('Head light',0xffffff,0xfff0d0,7);em('Signal red',0x300000,0xff1a08,6);em('Beacon',0x300000,0xff1a08,5);em('Neon',0x300000,0xff3018,4);em('Reflector',0x400402,0x000000,0);
em('K sign_g',0x0a3018,0x2cff7a,3.2);
M['K paint']=std({color:0xffffff,roughness:.28,metalness:.25,envMapIntensity:1.5});M['K cloth']=std({color:0xffffff,roughness:.95});
M['Tyre']=std({color:0x121212,roughness:.9});M['Chrome']=std({color:0x777777,roughness:.35,metalness:.9});M['Tank wood']=std({color:0x4a3527,roughness:.9});M['Signal case']=std({color:0x8a6a10,roughness:.6});M['Bag black']=std({color:0x101012,roughness:.4});
M['Car blu']=std({color:0x1c3a66,roughness:.5});M['Civ skin']=std({color:0xb07c5c,roughness:.7});M['Civ jean']=std({color:0x2a3547,roughness:.95});M['Civ hair']=std({color:0x1c140e,roughness:.9});M['Civ coat1']=std({color:0x333943});M['Civ coat2']=std({color:0x7a3526,roughness:.8});M['Civ coat3']=std({color:0x67625a});

const kk={lime:[0xb9ad98,.85],cream:[0xd8cfba,.7],shipd:[0x3a4148,.45,.5],spire:[0xa9b0b4,.3,.8],copper:[0x4f8a78,.7],gold:[0xd9a62e,.3,.7],bike:[0x1763d6,.4],red:[0xc22a22,.6],umb:[0xf2c21a,.7],umb2:[0x1a4fb0,.7],shed:[0x1f5a3a,.7],ply:[0x9c7a4e,.9],white:[0xe6e6e2,.5],suit:[0xeef0ee,.45,.1],armor:[0x1a1522,.35,.6]};
for(const k in kk)M['K '+k]=std({color:kk[k][0],roughness:kk[k][1],metalness:kk[k][2]||0});M['K lime'].map=tex('Concrete034_Color.jpg',true);M['K lime'].map.repeat.set(.25,.25);M['K lime'].color.set(0xe2d3b6);
M['K glassw']=std({color:0x31414c,roughness:.06,metalness:.85,envMapIntensity:1.5});M['K glassb']=std({color:0x203444,roughness:.05,metalness:.9,envMapIntensity:1.5});
M['K ship']=std({color:0xc9d0d4,roughness:.38,metalness:.35,map:sign(512,512,(g,w,h)=>{g.fillStyle='#e8eaea';g.fillRect(0,0,w,h);let s=5;const R=()=>(s=s*16807%2147483647)/2147483647;g.strokeStyle='#8a9296';g.lineWidth=2;for(let i=0;i<60;i++){const x=(R()*16|0)*32,y=(R()*16|0)*32;g.fillStyle=`rgba(90,100,106,${R()*.16})`;g.fillRect(x,y,32+(R()*3|0)*32,32+(R()*2|0)*32);g.strokeRect(x,y,64,64)}})});
lit.glow=em('K glow',0x103038,0x5fe0ff,5);em('K bay',0x9aa4a8,0xbfe6ee,.55);em('K energy',0x0a3030,0x35f0ff,5);em('K evil',0x300020,0xff2f9a,7);em('K clock',0xf4ecd2,0xfff0c4,.5);em('K amber',0x553300,0xffb020,3);
M['K cape']=patch(new THREE.MeshStandardMaterial({color:0x0e8f96,roughness:.8,side:THREE.DoubleSide}));
M['K sign_y']=std({color:0x222222,emissive:0xf2c21a,emissiveIntensity:1.1});M['K hazard']=std({map:sign(256,64,(g,w,h)=>{g.fillStyle='#e8e4da';g.fillRect(0,0,w,h);g.fillStyle='#d8481a';for(let x=-64;x<w;x+=64){g.beginPath();g.moveTo(x,h);g.lineTo(x+32,h);g.lineTo(x+64,0);g.lineTo(x+32,0);g.fill()}}),roughness:.6});
export const mats=M; for(const n of['Civ skin','Civ jean'])M[n].color.set(0xffffff); export const get=n=>M[n]||(console.warn('no material',n),M[n]=std({color:0x888888}));
