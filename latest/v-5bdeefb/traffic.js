import * as THREE from 'three'; import {AX,AVES,ROWS,crossZ,aveOf} from './layout.js'; import {boxes} from './world.js';
// One-way cross-town traffic. Each cross street gets a short line of cars waiting out of sight round the corner; they pull out as you
// come near, brake for you, for people and for anything in the lane, and end up queueing behind the buses that jam the far end.
const R=(a,b)=>a+Math.random()*(b-a),V=(x,y,z)=>new THREE.Vector3(x,y,z),LANE=-.1,LEN=2.4,END=AX(AVES-1)+12.2,Q=new THREE.Quaternion(),X1=V(1,0,0),Y1=V(0,1,0);
export class Traffic{constructor(o){Object.assign(this,o);this.on=new Set();this.l=[]}
 open(c,p,e){this.on.add(c);const z=crossZ(c)+LANE,a=AX(aveOf(p.x));let d=c%2?-1:1;if(END+a*d<34)d=-d; // the side with more road to come from
  const n=Math.max(2,Math.round(R(5,7.5)-e*4)),B=boxes.filter(b=>b.on&&b.z0<z+1.2&&b.z1>z-1.2);let k=0,t=R(0,1.5);
  for(let u=15;k<n&&a*d-u>-END+2;u+=7.2){const x=a-d*u;if(Math.abs(x-AX(aveOf(x)))<10||B.some(b=>x>b.x0-3&&x<b.x1+3))continue;
   const ty=Math.random()<.62?{type:'sedan',cab:Math.random()<.65}:{type:'suv'},v=this.world.car(x,z,-d*Math.PI/2,ty);this.l.push({v,d,z,s:0,wait:t,top:R(8,11.5),p:0,horn:R(.5,3),pass:0});t+=R(1.1,4);k++}}
 // metres of clear road ahead, and whether it is a person in the way
 ahead(c,p,race){const{v,d,z}=c,nose=v.x*d+LEN;let g=END+4.6-nose,who=0,wild=(this.G.e||0)>.10&&!c.calm;const see=(x,r,w)=>{const q=x*d-r-nose;if(q>-1.2&&q<g){if(w&&wild){if(q<16)who=w;return}g=q;who=w}};
  for(const b of boxes)if(b.on&&b.v!==v&&b.z0<z+1.08&&b.z1>z-1.08){const q=(d>0?b.x0:-b.x1)-nose;if(q>-1.2&&q<g){g=q;who=0}}
  for(const o of this.l)if(o!==c&&o.z===z&&(o.v.x-v.x)*d>0)see(o.v.x,LEN,0);
  if(p.y<4.2&&!this.G.under&&!this.G.carry){const f=p.z+(p.vz||0)*.7;if(Math.abs(p.z-z)<2.4||Math.min(Math.abs(f-z),(p.z-z)*(f-z)<0?0:9)<1.9)see(p.x,1.3,1)}
  for(const q of this.ppl.c)if(!q.park&&!q.tn&&Math.abs(q.z-z)<1.9){see(q.x,.8,2);const w=q.x*d-nose;if(w>-1&&w<15&&!q.fix)q.mv={z,t:.6,s:q.mv?.s||(q.z<z?-1:1)}} // anyone standing in the lane steps out of it
  for(const f of this.fx.fires)if(!(f.y>3)&&Math.abs(f.z-z)<1.7)see(f.x,f.w+.6,0);
  if(race&&race.v.z>z-5&&race.v.z<z+60)see(race.v.x,1.6,0);return[g,who]}
 update(dt,p,race){const G=this.G,e=G.e||0;if(!G.under&&!G.carry&&G.state!=='impact'&&G.state!=='safe')for(let c=1;c<ROWS;c++)if(!this.on.has(c)&&Math.abs(p.z-crossZ(c))<(c===1?74:62))this.open(c,p,e);
  let any=0;for(let i=this.l.length;i--;){const c=this.l[i],v=c.v;if(v.body||v.gone||v.swept){this.l.splice(i,1);continue}if(Math.abs(p.z-c.z)>150)continue;if((c.wait-=dt)>0)continue;
   const[g,who]=this.ahead(c,p,race),hold=G.quake>.9||G.state==='impact'||v.flat,want=hold?0:Math.min(c.top,Math.sqrt(2*5.5*Math.max(0,g-1.1))),a=want>c.s?Math.min(3.4,(want-c.s)/dt):Math.max(-9.5,(want-c.s)/dt);
   c.s=Math.max(0,c.s+a*dt);if(g<.25)c.s=Math.min(c.s,.0+Math.max(0,c.s-14*dt));const dx=v.x-p.x,dz=c.z-p.z,dist=Math.hypot(dx,dz),pan=Math.max(-1,Math.min(1,(dx*Math.cos(p.yaw)-dz*Math.sin(p.yaw))/(dist+4)));
   c.p+=((c.s>.05||a<0&&c.s>0?-a*.0045:0)-c.p)*Math.min(1,dt*6);
   if(c.s>.02||Math.abs(c.p)>.0008){any=1;v.x+=c.d*c.s*dt;v.roll=((v.roll||0)+c.s*dt/.36)%6.2832;v.box.on=false;v.q.setFromAxisAngle(Y1,-c.d*Math.PI/2).multiply(Q.setFromAxisAngle(X1,c.p))}
   const over=Math.abs(dx)<LEN+.36&&Math.abs(dz)<1.36;Object.assign(v.box,{x0:v.x-LEN,x1:v.x+LEN,z0:c.z-1,z1:c.z+1,on:c.s<3.2});if(c.s>3.2)this.ppl.struck(v.x+c.d*1.2,c.z,1.5,c.d*c.s,0,0);
   if(over&&c.s>3.2&&p.y<2.6&&!c.hit&&!G.under&&!G.carry){c.hit=1;c.s*=.75;this.hurt(Math.min(40,16+c.s*2.2),v.top?'A taxi':'A car',1)}
   if((c.horn-=dt)<0){c.horn=R(6,14);if((who||g<3&&Math.random()<.2)&&(who===1||G.t>(this.hkT||0))){this.hkT=G.t+5;this.au.honk(dist,pan,c.top,who===1?1:.45)}} // one horn at a time, unless it is you in the way
   if(!c.pass&&dist<13&&c.s>4){c.pass=1;this.au.burst(.34,900,1.1,pan)}
   if(dist<34&&c.s>4&&!this.told&&G.state==='run'&&!G.under&&!G.carry&&Math.abs(dz)<30){this.told=1;this.say('Nobody is stopping for anybody now. Look before you cross.',3.6)}}
  return any}}
