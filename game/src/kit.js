import * as THREE from 'three'; import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'; import {get} from './materials.js';
export const kit={};
export async function loadKit(onp){const L=new GLTFLoader(),[g,h,f0,f1,sh,au]=await Promise.all([L.loadAsync('assets/kit.glb',e=>onp?.(e.loaded/(e.total||2.1e6))),L.loadAsync('assets/extras.glb'),L.loadAsync('assets/fly_hero.glb'),L.loadAsync('assets/fly_villain.glb'),L.loadAsync('assets/ship.glb'),L.loadAsync('assets/autos.glb')]);
 const AU=new Set(au.scene.children.map(n=>n.name));for(const n of[...au.scene.children,...g.scene.children.filter(n=>!AU.has(n.name)&&n.name!=='hero'&&n.name!=='villain'&&n.name!=='ship'),...h.scene.children,...f0.scene.children,...f1.scene.children,...sh.scene.children]){const L=[];n.updateWorldMatrix(true,true);n.traverse(o=>{if(o.isMesh)L.push({geo:o.geometry,mat:get(o.material.name.replace(/\.\d+$/,'').replace(n.name==='cart'?'K amber':'~','K mustard')),name:o.material.name})});kit[n.name]=L}}
const M=new THREE.Matrix4(),Q=new THREE.Quaternion(),P=new THREE.Vector3(),S=new THREE.Vector3(),Y=new THREE.Vector3(0,1,0);
export const mtx=(x,y,z,ry=0,s=1)=>new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromAxisAngle(Y,ry),new THREE.Vector3(s,s,s));
// many copies of one kit model
export class Batch{constructor(scene,name,n,{shadow=true,tint=null}={}){this.n=0;this.max=n;this.m=kit[name].map(p=>{const m=new THREE.InstancedMesh(p.geo,p.mat,n);m.castShadow=shadow;m.receiveShadow=true;m.frustumCulled=false;m.count=0;m.userData.tint=tint?tint.test(p.name):false;scene.add(m);return m})}
 set(i,mat,col){for(const m of this.m){m.setMatrixAt(i,mat);if(col&&m.userData.tint)m.setColorAt(i,col)}}
 add(mat,col){if(this.n>=this.max)return -1;this.set(this.n,mat,col);return this.commit(++this.n)-1}
 keep(){this.all=[];const M=new THREE.Matrix4();for(let i=0;i<this.n;i++){const m=new THREE.Matrix4();this.m[0].getMatrixAt(i,m);const t=this.m.find(q=>q.userData.tint&&q.instanceColor);let c=null;if(t){c=new THREE.Color();t.getColorAt(i,c)}this.all.push([m,c])}return this}
 cull(p,d,far){let n=0;for(const [m,c] of this.all){const x=m.elements[12]-p.x,z=m.elements[14]-p.z,r=Math.hypot(x,z);if(r>far||(r>14&&(x*d.x+z*d.z)/r<.1))continue;if(this.hide&&this.hide(p,x,z))continue;this.set(n++,m,c)}this.commit(n)}
 commit(n){this.n=n;for(const m of this.m){m.count=n;m.instanceMatrix.needsUpdate=true;if(m.instanceColor)m.instanceColor.needsUpdate=true}return n}}
