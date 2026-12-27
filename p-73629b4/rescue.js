import * as THREE from 'three'; import {ground,boxes} from './world.js';
// Someone pinned under a slab of floor. You walk up to the free edge, squat, and heave it up on its far edge while they drag themselves out.
const REST=.33,UP=.92,V=(x,y,z)=>new THREE.Vector3(x,y,z),Y=V(0,1,0);
export class Rescue{constructor(o){Object.assign(this,o);this.l=[]}
 add(u){const c=u.c,f=V(-Math.sin(c.ry),0,-Math.cos(c.ry)),r=V(Math.cos(c.ry),0,-Math.sin(c.ry)),o=V(c.x,0,c.z).addScaledVector(f,1.12),clear=s=>{const x=o.x+r.x*s*1.1,z=o.z+r.z*s*1.1;return!boxes.some(b=>b.on&&x>b.x0-.45&&x<b.x1+.45&&z>b.z0-.45&&z<b.z1+.45)};
  const s=clear(1)||!clear(-1)?1:-1,d=r.multiplyScalar(s),g=this.world.one('pinbase',o.x-d.x*.55,ground(c.x,c.z),o.z-d.z*.55,c.ry+(s<0?Math.PI:0)),pin=new THREE.Group(),src=this.world.one('pin',0,0,0);pin.add(src);pin.position.y=.03;pin.rotation.z=REST;g.add(pin);
  u.r={g,pin,d,s,a:REST,v:0,spot:V(g.position.x,0,g.position.z).addScaledVector(d,1.62),yaw:Math.atan2(d.x,d.z),t:-1};this.l.push(u)}
 // called while E is held. Returns how much of the lift this moment counts for
 lift(u,dt,pl){const r=u.r,dx=r.spot.x-pl.x,dz=r.spot.z-pl.z,q=Math.hypot(dx,dz),m=Math.min(q,2.8*dt);if(q>.02){pl.x+=dx/q*m;pl.z+=dz/q*m}pl.vx=pl.vz=0;if((r.look=(r.look||0)+dt)<.75){const k=1-Math.exp(-dt*7),y=r.yaw-pl.yaw;pl.yaw+=Math.atan2(Math.sin(y),Math.cos(y))*k;pl.pitch+=(-.62-pl.pitch)*k}
  if(q>.3)return 0;r.held=.1;if(!r.go){r.go=1;this.au.burst(.30,420,.7);this.dust(u,3)}return dt}
 dust(u,n){const p=u.r.g.position;for(let i=0;i<n;i++)this.fx.soft.add({x:p.x+u.r.d.x*(i/n)*1.2+Math.random()*.6-.3,y:.25,z:p.z+u.r.d.z*(i/n)*1.2+Math.random()*.6-.3,vx:Math.random()*.8-.4,vy:.4,vz:Math.random()*.8-.4,s:.5,g:.9,l:1.5,c:1,a:.4})}
 free(u){u.r.t=0}
 // the two places your hands hold the edge, left hand first
 grips(yaw){const u=this.cur;if(!u)return null;const r=u.r,a=r.pin.rotation.z;r.g.updateWorldMatrix(true,true);const P=[-1,1].map(s=>V(1.15,.05,s*.27).applyMatrix4(r.pin.matrixWorld)),R=V(Math.cos(yaw),0,-Math.sin(yaw));return P[0].dot(R)<P[1].dot(R)?P:P.reverse()}
 update(dt,G,pl){this.cur=null;for(const u of this.l){const r=u.r;r.g.visible=Math.hypot(r.g.position.x-pl.x,r.g.position.z-pl.z)<110&&!G.under;if(!r.g.visible&&r.t<0)continue;let hold=0;if((r.held=(r.held||0)-dt)>0){hold=Math.min(1,G.hold||0);this.cur=u}else if(r.t<0){r.go=0;r.look=0}
   if(r.t>=0){r.t+=dt;if(r.t<1.7&&!r.off){if(r.ly!==undefined&&Math.abs(pl.yaw-r.ly)>.004)r.off=1;else{const k=1-Math.exp(-dt*4.5),y=Math.atan2(-(u.c.x-pl.x),-(u.c.z-pl.z))-pl.yaw,d=Math.atan2(Math.sin(y),Math.cos(y));pl.yaw+=(r.t<.85?d*.55:d)*k*(r.t<.85?.8:1);pl.pitch+=(-.22-pl.pitch)*k;r.ly=pl.yaw}}}const held=r.t>=0&&r.t<.85;if(held)this.cur=u;const want=held?UP:hold>0?REST+(UP-REST)*Math.min(1,hold*1.15)+Math.sin(G.t*31)*.006:REST*(r.t<0?1:.12);
   if(this.cur===u){r.a+=(want-r.a)*Math.min(1,dt*9);r.v=0}else if(r.a>want+.001){r.v+=9*dt;r.a-=r.v*dt;if(r.a<=want){r.a=want;if(r.v>1.2){this.au.boom(18,0);this.dust(u,5);G.quake=Math.max(G.quake,.25)}r.v=0}}r.pin.rotation.z=r.a}
  this.sq=(this.sq||0)+((this.cur?1:0)-(this.sq||0))*Math.min(1,dt*7);return this.sq}}
