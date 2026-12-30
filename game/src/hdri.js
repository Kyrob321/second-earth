// The city is lit by real skies: three HDR photographs (tools/pack_hdri.py), one for the afternoon, one for the dark, one for the fire.
// Each is blurred into a light map once, at load. In between the dark and the fire there are two mixes, so the light turns in small steps.
import * as THREE from 'three'; import {HDRLoader} from 'three/addons/loaders/HDRLoader.js'; import {LOW} from './env.js';
const N=['day','eclipse','fire'],MIX=[[0,0,0],[1,1,0],[1,2,.33],[1,2,.68],[2,2,0]],AT=[.10,.32,.62];
export async function loadSkies(){try{const l=new HDRLoader();return await Promise.all(N.map(async n=>{const t=await l.loadAsync((LOW?'assets/lo/hdri/':'assets/hdri/')+n+'.hdr');t.wrapS=THREE.RepeatWrapping;t.minFilter=t.magFilter=THREE.LinearFilter;t.generateMipmaps=false;return t}))}catch(e){console.warn('no sky pictures, using plain light');return null}}
export class Skies{constructor(rn,pics,plain){this.rn=rn;this.pics=pics;this.plain=plain;this.l=[];this.build()}
 // also called when a phone gives the graphics back after dropping them
 build(){const P=this.pics;if(!P){this.l=this.plain();return}for(const t of this.rt||[])t.dispose();const pm=new THREE.PMREMGenerator(this.rn),geo=new THREE.SphereGeometry(10,48,32),m=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:{a:{value:null},b:{value:null},k:{value:0}},vertexShader:'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 p;uniform sampler2D a,b;uniform float k;void main(){vec3 d=normalize(p);vec2 u=vec2(atan(d.z,d.x)*.1591549+.5,asin(clamp(d.y,-1.,1.))*.3183099+.5);gl_FragColor=vec4(mix(textureLod(a,u,0.).rgb,textureLod(b,u,0.).rgb,k),1.);}'}),s=new THREE.Scene();s.add(new THREE.Mesh(geo,m));
  this.rt=MIX.map(([a,b,k])=>{m.uniforms.a.value=P[a];m.uniforms.b.value=P[b];m.uniforms.k.value=k;return pm.fromScene(s,0,.1,100,{size:LOW?128:256})});this.l=this.rt.map(t=>t.texture);for(const t of P){t.dispose();t.needsUpdate=true}pm.dispose();geo.dispose();m.dispose()}
 // fire: is the burning planet the light now? ff: how strong it is, 0 to 1
 at(fire,ff){return this.l[fire?1+AT.filter(v=>ff>v).length:0]}}
