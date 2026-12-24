import * as THREE from 'three';
const L=new THREE.TextureLoader();
export const tex=(f,srgb,rep=1)=>{const t=L.load('assets/'+f);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rep,rep);t.anisotropy=8;if(srgb)t.colorSpace=THREE.SRGBColorSpace;return t};
export const noise=tex('noise.png');
const std=(o)=>new THREE.MeshStandardMaterial(o), M={};
const br=(n,c)=>{const o=std({color:c,map:brick,normalMap:brickN,roughness:.9});M['Brick '+n]=o};
const brick=tex('brick.jpg',true),brickN=tex('brick_n.jpg'); for(const t of[brick,brickN])t.repeat.set(1/2.2,1/1.8);
br('red',0xa8593f);br('brown',0x8a6450);br('tan',0xb99a78);br('soot',0x6d5a52);
const conc=()=>({map:tex('Concrete034_Color.jpg',true),normalMap:tex('Concrete034_NormalGL.jpg'),roughnessMap:tex('Concrete034_Roughness.jpg')});
export const road=std({map:tex('Asphalt031_Color.jpg',true),normalMap:tex('Asphalt031_NormalGL.jpg'),roughnessMap:tex('Asphalt031_Roughness.jpg'),color:0x74787d,roughness:.62});
export const walk=std({...conc(),color:0x6f6b64});
M['Sidewalk']=walk; M['Stone trim']=std({color:0x8c8578,roughness:.85}); M['Painted iron']=std({color:0x1a1c1e,roughness:.5,metalness:.5}); M['Window frame']=std({color:0x3a3a3a,roughness:.6});
M['Glass dark']=std({color:0x0b1014,roughness:.08,metalness:.4,envMapIntensity:1.6});
export const lit={}; const em=(n,c,e,i)=>{const m=std({color:c,emissive:e,emissiveIntensity:i,roughness:.4});m.userData.base=i;M[n]=m;return m};
lit.w1=em('Window warm',0x201810,0xffa04e,1.5);lit.w2=em('Window dim',0x20140a,0xff8a34,.55);lit.w3=em('Window TV',0x0a1018,0x74a8ff,.75);
lit.shop=em('Shop light',0x20160c,0xffb469,.75);lit.lamp=em('Lamp head',0xffe0b0,0xffbd78,14);
// shop windows: shelves of goods, drawn once
{const c=document.createElement('canvas');c.width=512;c.height=256;const g=c.getContext('2d');let s=7;const R=()=>(s=(s*16807)%2147483647)/2147483647;g.fillStyle='#5a3a20';g.fillRect(0,0,512,256);
 for(let y=0;y<4;y++)for(let x=0;x<512;){if(((x/128)|0)%4===1){g.fillStyle='#c99a5a';g.fillRect(x,y*64,128,58);if(y===1||y===3){g.fillStyle='#2a1a10';g.fillRect(x,y*64-54,128,3);for(let k=0;k<7;k++){g.fillStyle=`hsl(${R()*360} 25% ${15+R()*40}%)`;g.fillRect(x+5+k*17,y*64-50,14,62+R()*30)}}x+=128;continue}if(((x/128)|0)%4===3){g.fillStyle='#8a5a2a';g.fillRect(x,y*64,128,58);for(let k=0;k<4;k++){g.fillStyle=`hsl(${20+R()*25} 60% ${40+R()*25}%)`;g.beginPath();g.arc(x+16+k*32,y*64+44,13,0,7);g.fill()}x+=128;continue}const w=8+R()*22,h=22+R()*28;g.fillStyle=`hsl(${R()<.6?20+R()*30:R()*360} ${35+R()*40}% ${30+R()*45}%)`;g.fillRect(x,y*64+58-h,w-2,h);x+=w+(R()<.12?26:1)}
 g.fillStyle='#1c120a';for(let y=0;y<4;y++)g.fillRect(0,y*64+58,512,6);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(.25,.36);t.colorSpace=THREE.SRGBColorSpace;lit.shop.emissiveMap=t}
em('Tail light',0x300000,0xff1408,5);em('Head light',0xffffff,0xfff0d0,7);em('Signal red',0x300000,0xff1a08,6);em('Beacon',0x300000,0xff1a08,5);em('Neon',0x300000,0xff3018,4);em('Reflector',0x400402,0x000000,0);
em('K sign_g',0x0a3018,0x2cff7a,3.2);
M['K paint']=std({color:0xffffff,roughness:.28,metalness:.25,envMapIntensity:1.5});M['K cloth']=std({color:0xffffff,roughness:.95});
M['Tyre']=std({color:0x121212,roughness:.9});M['Chrome']=std({color:0x777777,roughness:.35,metalness:.9});M['Tank wood']=std({color:0x4a3527,roughness:.9});M['Signal case']=std({color:0x8a6a10,roughness:.6});M['Bag black']=std({color:0x101012,roughness:.4});
M['Car blu']=std({color:0x1c3a66,roughness:.5});M['Civ skin']=std({color:0xb07c5c,roughness:.7});M['Civ jean']=std({color:0x2a3547,roughness:.95});M['Civ hair']=std({color:0x1c140e,roughness:.9});M['Civ coat1']=std({color:0x333943});M['Civ coat2']=std({color:0x7a3526,roughness:.8});M['Civ coat3']=std({color:0x67625a});
const sign=(w,h,draw)=>{const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};export{sign};
M['K sign_y']=std({color:0x222222,emissive:0xf2c21a,emissiveIntensity:1.1});M['K hazard']=std({map:sign(256,64,(g,w,h)=>{g.fillStyle='#e8e4da';g.fillRect(0,0,w,h);g.fillStyle='#d8481a';for(let x=-64;x<w;x+=64){g.beginPath();g.moveTo(x,h);g.lineTo(x+32,h);g.lineTo(x+64,0);g.lineTo(x+32,0);g.fill()}}),roughness:.6});
export const mats=M; export const get=n=>M[n]||(console.warn('no material',n),M[n]=std({color:0x888888}));
