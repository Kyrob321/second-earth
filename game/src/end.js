// The losing ending: the worlds touch, and the blast comes down the street to you.
import * as THREE from 'three';
import {AX,NORTH,aveOf,crossZ,inRow,ROW,BLOCK,FRONT} from './layout.js';
const R=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a);
export const HIT=6.3, GO=1.9, FAR=250;          // seconds: the blast sets off, the blast reaches you
export class Wave{
 constructor(o){Object.assign(this,o);this.n=0;this.d=FAR;this.on=false}
 start(p,under){this.on=true;this.seen=0;this.t=0;this.p={x:p.x,y:p.y,z:p.z};this.under=under;const ax=under?under.x+1.9:AX(aveOf(p.x)),off=p.x-ax;
  // on an avenue (or in the park, or the tunnel) it comes straight at you; on a cross street it comes down the avenue and turns in
  this.side=!under&&p.z>NORTH&&Math.abs(off)>FRONT?Math.sign(off):0;this.run=this.side?Math.abs(off):0;this.ax=under||p.z>NORTH?ax:p.x;this.w=under?4.6:this.side?8:p.z>NORTH?10.5:24;this.h=under?4.2:p.z>NORTH?30:20;this.base=under?p.y-1.7:0;
  this.yaw=this.side?(this.side>0?Math.PI/2:-Math.PI/2):0;this.pit=under?0:this.side?.13:.17;
  // the corner the blast comes round: the middle of this cross street
  this.cz=this.side?crossZ(Math.max(1,Math.min(16,Math.round((-p.z-BLOCK-10.2)/ROW)+1))):0;
  if(!under&&!this.side&&p.z>NORTH)this.pick=this.world.blds.filter(b=>b.a===aveOf(p.x)&&!b.gone&&p.z-b.z>34&&p.z-b.z<80).sort((a,b)=>(p.z-a.z)-(p.z-b.z))[0]}
 // a point d metres up the path from you, and the way it is heading there
 at(d){if(this.side){if(d<this.run)return{x:this.p.x-this.side*d,z:this.cz,dx:this.side,dz:0};return{x:this.ax,z:this.cz-(d-this.run),dx:0,dz:1}}return{x:this.ax,z:this.p.z-d,dx:0,dz:1}}
 // how far up the path a person at x,z is; once the front is nearer than that, it has them
 dist(x,z){if(this.side&&Math.abs(x-this.ax)>FRONT)return(this.p.x-x)*this.side;return this.side?this.run+this.cz-z:this.p.z-z}
 update(dt){if(!this.on)return 0;const t=this.t+=dt,{fx,dir,world,au}=this;
  if(!this.lit&&t>GO-.55){this.lit=1;au.wave(HIT-t)}
  if(this.pick&&t>GO+.15){fx.collapse(world,this.pick);this.pick=null}
  const k=Math.max(0,(t-GO)/(HIT-GO)),d=this.d=FAR*(1-Math.pow(k,1.25));if(k<=0)return 0;
  const near=Math.max(0,1-d/FAR),q=this.at(Math.max(-6,d)),sx=-q.dz,sz=q.dx;                       // sx,sz: across the street
  if(d>-14){this.n+=dt*(this.under?70:150);while(this.n>1){this.n--;const s=R(-1,1),y=this.h*Math.pow(R(),1.5),lag=R(0,7)+y*.25,P=this.at(d+lag),w=this.w*s,f=R(30,52);
    fx.p.push({x:P.x-P.dz*w,z:P.z+P.dx*w,y:this.base+.6+y,vx:P.dx*f+R(-3,3),vz:P.dz*f+R(-3,3),vy:R(1,9)*(this.under?.1:1),s:R(3.2,6.6)*(this.under?.36:1),g:R(1.5,4)*(this.under?.4:1),a:0,l:R(.9,1.7),h:R(.95,1.25)})}
   // dust and pieces thrown out in front
   if((this.s=(this.s||0)-dt)<0){this.s=.045;const P=this.at(Math.max(0,d-R(2,9))),w=this.w*R(-1,1);if(!this.under)fx.soft.add({x:P.x-P.dz*w,y:R(.3,3),z:P.z+P.dx*w,vx:P.dx*R(26,46),vy:R(.5,4),vz:P.dz*R(26,46),s:R(1.5,3),g:R(2,5),l:R(.8,1.6),c:1,a:.6});
    if(R()<.75)fx.debris(P.x-P.dz*w*.9,this.base+R(1,this.under?3:12),P.z+P.dx*w*.9,P.dx*R(24,42),P.dz*R(24,42),1,R()<.4?1.7:1,1)}}
  // it lights the street before it arrives
  const L=this.at(Math.max(5,d-5));fx.at=new THREE.Vector3(L.x,this.base+(this.under?2.4:9),L.z);fx.light.distance=this.under?60:130;fx.li=(this.under?300:4200*Math.min(1,.16+d/70))*(.9+.1*Math.sin(t*31));
  // cars go with it
  if(!this.under)for(const v of world.veh){if(v.fixed||v.swept)continue;const a=q.dx?Math.abs(v.z-q.z):Math.abs(v.x-q.x),b=(v.x-q.x)*q.dx+(v.z-q.z)*q.dz;if(a<this.w+3&&b>-14&&b<5){v.swept=1;dir.throw(v,q.dx*R(20,34)+R(-4,4),R(6,14),q.dz*R(20,34)+R(-4,4));v.body.w=R(3,7);if(d<120)au.thud()}}
  return near}
}
