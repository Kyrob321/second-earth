import * as THREE from 'three'; import {patch} from './materials.js'; import {HT,WID} from './world.js';
// What is behind the front of a building: floor slabs, painted rooms and a little furniture. Only seen once the building breaks.
export const roomMat=patch(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.95}),null,{});
const PAINT=[0x8fa39a,0xb89a6a,0xa86a5a,0xb7ae9c,0x6f8596,0xc2b27c,0x93a070,0xb58d92].map(c=>new THREE.Color(c)),SLAB=new THREE.Color(0x77716a),STUFF=[0x5a3422,0x2f4a66,0x7a2424,0xd6d0c2,0x3c3a38,0x3f5a3a].map(c=>new THREE.Color(c)),geo={};
export function inside(v){if(geo[v])return geo[v];let s=v*977+31;const r=(a=0,b=1)=>a+(b-a)*((s=s*16807%2147483647)/2147483647),P=[],N=[],C=[],W=WID[v],H=HT[v],X1=-.75,X0=-13.7,Z0=-W+.15,Z1=-.15;
 const put=(x0,y0,z0,x1,y1,z1,c)=>{const g=new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0).translate((x0+x1)/2,(y0+y1)/2,(z0+z1)/2).toNonIndexed();P.push(...g.attributes.position.array);N.push(...g.attributes.normal.array);for(let i=0;i<36;i++){const k=typeof c==='function'?c(g.attributes.normal,i):c;C.push(k.r,k.g,k.b)}};
 const n=W/4,zs=[...Array(n-1)].map((_,i)=>-(i+1)*4+r(-.5,.5)); // walls between rooms run back from the street
 for(let y=.9,f=0;y<H-1;y=4.2+3.3*f++){const top=Math.min(H-.5,f?y+3.3:4.2),room=[...Array(n)].map(()=>PAINT[r(0,8)|0]);put(X0,y-.26,Z0,X1,y,Z1,SLAB);
  zs.forEach((z,i)=>put(X0,y,z-.07,X1-r(.1,1.3),top-.26,z+.07,(q,k)=>q.getZ(k)>.5?room[i]:q.getZ(k)<-.5?room[i+1]:SLAB));
  for(let i=0;i<n;i++){const a=i?zs[i-1]-.07:Z1,b=i<n-1?zs[i]+.07:Z0,x=r(-6.8,-4.6);put(x-.12,y,b,x,top-.26,a,room[i]);const c=()=>STUFF[r(0,6)|0],m=(a+b)/2;
   if(r()<.8)put(x+.1,y,m-r(.6,1),x+r(.7,1),y+r(.4,.55),m+r(.6,1),c());if(r()<.7)put(x+.05,y,b+.1,x+.5,y+r(1.2,2),b+r(.7,1.1),c());if(r()<.6)put(X1-2,y+.68,m-.5,X1-1.1,y+.75,m+.5,STUFF[0]);if(r()<.6)put(x,y+1.3,m-.4,x+.04,y+1.9,m+.4,c())}}
 const g=new THREE.BufferGeometry();for(const[k,a]of[['position',P],['normal',N],['color',C]])g.setAttribute(k,new THREE.Float32BufferAttribute(a,3));return geo[v]=g}
