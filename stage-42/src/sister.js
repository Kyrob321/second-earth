// Priya, your sister. She is stuck partway to the park. Reach her and she runs with you, rides behind you, patches you up once, and boards with you.
import * as THREE from 'three'; import {AX,NORTH,RUN,AVN,ROWS,aveOf} from './layout.js'; import {ground,TUN} from './world.js'; import {placeName} from './ui.js';
const cl=(x,a,b)=>Math.min(b,Math.max(a,x)),turn=(c,y,k)=>{c.ry+=Math.atan2(Math.sin(y-c.ry),Math.cos(y-c.ry))*k};
// things she says once, when there is a quiet moment
const TALK=[[s=>s.G.d2,'“It\'s the middle of the day. Why are the streetlights on?”'],[s=>s.heroes.on&&s.G.t-s.metT>14,'“Are those people? Up there? Fighting?”'],[s=>s.rips.n>0,'“The street just opened. The actual street.”'],[s=>s.G.other,'“That\'s our city. Why is it backwards?”'],[s=>s.G.under,'“I never thought I\'d be happy to be on the R.”'],[s=>s.pl.z<NORTH+30,'“I see it. I can see the ship!”'],[s=>s.G.left<60,'“Don\'t look up. Just run.”'],[s=>s.G.t-s.metT>45,'“Mom is going to be so mad if we die.”']];
export class Sister{constructor(o){Object.assign(this,o);const R=RUN.sis,c=this.c=this.ppl.c[65];Object.assign(c,{pal:this,fix:1,ty:1,k:1.10,sp:6,col:new THREE.Color(1.9,.34,.42),lean:0,brave:1});
  const X=AX(R.a);let best=null;for(let i=0;i<60&&!best;i++){const z=R.z+(i%2?1:-1)*Math.ceil(i/2)*.7,s=i<30?R.side:-R.side,x=X+s*7.7;if([[0,0],[.7,0],[-.7,0],[0,.8],[0,-.8],[-s*1.6,0]].every(q=>!this.hits(x+q[0],z+q[1],.15)))best={x,z}}best??={x:X+R.side*5.2,z:R.z};
  this.x0=best.x;this.z0=best.z;c.x=best.x;c.z=best.z;c.ry=R.side*Math.PI/2;this.st='wait';this.cr=[];this.id=0;this.ci=0;this.s=1;this.hx=0;this.hz=-1;this.vx=this.vz=0;this.tk=0;this.nd=0;this.nDown=0;this.metT=1e9;this.said=new Set();this.nextSay=0;this.use={t:'pal',x:0,z:0,done:1}}
 get where(){return`${AVN[RUN.sis.a]} near ${placeName(this.z0)}`}
 get near(){return Math.hypot(this.c.x-this.pl.x,this.c.z-this.pl.z)}
 // she is with you when the ship leaves
 get here(){return this.st==='ride'||(this.st==='go'||this.st==='down')&&this.near<60}
 get goal(){return this.st==='wait'?{x:this.x0,z:this.z0,a:RUN.sis.a,r:RUN.sis.r}:null}
 ok(x,z,f){return!this.hits(x,z,f)&&!(!TUN.on&&this.rips.at(x,z))}
 clear(ax,az,bx,bz){const d=Math.hypot(bx-ax,bz-az),n=Math.max(1,Math.ceil(d/.45));for(let i=1;i<=n;i++){const x=ax+(bx-ax)*i/n,z=az+(bz-az)*i/n;if(!this.ok(x,z,.15))return false}return true}
 burning(x,z){for(const f of this.fx.fires)if(!(f.y>3)&&Math.abs(f.x-x)<f.w+.5&&Math.abs(f.z-z)<1.3)return true;return false}
 beside(){const p=this.pl,c=this.c,sn=Math.sin(p.yaw),cs=Math.cos(p.yaw);c.gy=undefined;c.py=undefined;this.vx=this.vz=0;this.cr=[];this.ci=this.id;for(const[f,s]of[[1,1.3],[1,-1.3],[0,1.3],[0,-1.3],[-1.2,.8],[-1.2,-.8],[-1.4,0],[1.6,0]]){const x=p.x-sn*f+cs*s,z=p.z-cs*f-sn*s;if(this.ok(x,z,.15)&&this.clear(p.x,p.z,x,z)){c.x=x;c.z=z;return}}c.x=p.x+sn*.8;c.z=p.z+cs*.8}
 tell(){this.told=1;this.text('Priya',`The trains stopped and I'm stuck. ${this.where}. Please come get me.`);this.au.ding()}
 boom(x,z,s){const c=this.c,G=this.G;if(this.st!=='go'||G.other||TUN.on||G.t<this.nd||this.nDown>2||Math.hypot(c.x-x,c.z-z)>3.8*s)return;this.nDown++;this.nd=G.t+45;this.st='down';this.dt=0;Object.assign(this.use,{x:c.x,z:c.z,done:0});this.say('Priya is down! Go back and help her up.',3.5,1)}
 up(){this.use.done=1;this.st='go';this.nd=this.G.t+45;this.say('“I\'m okay. I\'m okay. Go!”',2.6);this.au.ding()}
 talk(m,s=3.6){if(!this.quiet()||this.G.t<this.nextSay)return false;this.nextSay=this.G.t+11;this.say(m,s);return true}
 // returns how fast she is moving, or -1 when she should not be drawn
 step(c,dt,p){const G=this.G,live=G.state==='run',d=Math.hypot(c.x-p.x,c.z-p.z);c.wave=0;c.pin=0;c.park=0;c.mv=null;c.follow=this.st==='go'?1:0;const face=k=>turn(c,Math.atan2(-(p.x-c.x),-(p.z-c.z)),Math.min(1,dt*k));
  if(this.st==='wait'){if(TUN.on||G.other)return-1;c.st=G.quake>.75?'cower':'idle';if(d<90)face(4);c.wave=live&&this.told&&d<75&&c.st==='idle'?1:0;
   if(live&&this.told&&!G.carry&&d<(G.bike?5:3.1)&&p.y<4){this.st='go';this.metT=G.t;this.nd=G.t+14;this.nextSay=G.t+9;G.st.sis=1;G.hp=Math.min(100,G.hp+15);this.au.ding();this.say('“You came. You actually came for me.” Priya is with you now.',4.6,1)}
   else if(live&&this.told&&!this.past&&p.z<c.z-70){this.past=1;this.text('Priya','was that you?? I\'m behind you now. I\'m still here');this.au.ding()}return 0}
  if(!live){c.st=G.state==='impact'?'cower':'idle';c.follow=0;return this.st==='ride'||G.state==='safe'?-1:0}
  if(G.carry){if(!this.fly)this.fly=d<35||this.st==='ride'?1:2;return this.fly===1?-1:0}
  if(this.fly){if(this.fly===1){if(this.st==='down')this.use.done=1;this.st='go';this.beside()}this.fly=0;this.lx=p.x;this.lz=p.z;return 0}
  // your footsteps, jumps included, are the path she takes when there is no room beside you. A rift, the subway: wherever you suddenly are, she came through right behind you
  const J=Math.hypot(p.x-(this.lx??p.x),p.z-(this.lz??p.z));this.lx=p.x;this.lz=p.z;if(J>7||!!TUN.on!==!!this.tun){this.tun=!!TUN.on;if(this.st==='down')this.use.done=1;this.st='go';this.beside();return 0}
  const f=p.y-1.7,L=this.cr[this.cr.length-1];if((TUN.on||!this.rips.at(p.x,p.z))&&(!L||Math.hypot(L.x-p.x,L.z-p.z)>.55)){this.cr.push({x:p.x,z:p.z,h:f,i:this.id++});if(this.cr.length>160)this.cr.shift()}
  if(this.st==='down'){c.pin=1;c.st='idle';const y=Math.atan2(-(p.x-c.x),-(p.z-c.z))-c.ry;c.look=cl(Math.atan2(Math.sin(y),Math.cos(y)),-1.1,1.1);if((this.dt+=dt)>9)this.up();return 0}
  if(G.bike){if(this.st!=='ride'&&d<13){this.st='ride';if(!this.rode){this.rode=1;this.say('“Go, go. I\'m holding on.” Priya climbs on behind you.',3.2)}}if(this.st==='ride'){c.x=p.x;c.z=p.z;return-1}}else if(this.st==='ride'){this.st='go';this.beside()}
  this.chat(d);
  if(d>45){const k=this.cr[Math.max(0,this.cr.length-8)];if(k){c.x=k.x;c.z=k.z;c.gy=undefined;this.ci=k.i}else this.beside()}
  const pv=Math.hypot(p.vx,p.vz);if(pv>1.2){const k=Math.min(1,dt*3.5);this.hx+=(p.vx/pv-this.hx)*k;this.hz+=(p.vz/pv-this.hz)*k;const l=Math.hypot(this.hx,this.hz)||1;this.hx/=l;this.hz/=l}
  // just ahead of you and to one side where there is room; otherwise in your footsteps, which always works
  if((this.tk-=dt)<0){this.tk=.16;this.md='trail';const low=TUN.on||f<ground(p.x,p.z)+.5;if(low&&this.ok(c.x,c.z,.15)&&!(this.tr>0)){if(pv>1.2){for(const s of[this.s,-this.s]){const x=p.x-this.hz*s*1.55+this.hx*2,z=p.z+this.hx*s*1.55+this.hz*2;if(this.clear(c.x,c.z,x,z)&&this.clear(x,z,x+this.hx*1.6,z+this.hz*1.6)&&!this.burning(x,z)){this.s=s;this.md='side';break}}}if(this.md==='trail'&&this.clear(c.x,c.z,p.x,p.z))this.md='to'}
   if(this.md==='trail')for(let i=this.cr.length-1;i>=Math.max(0,this.cr.length-26);i-=2){const q=this.cr[i];if(q.i<=this.ci)break;if(Math.abs(q.h-ground(q.x,q.z))<.3&&this.clear(c.x,c.z,q.x,q.z)){this.ci=q.i;break}}else this.ci=this.id-1}
  this.tr=Math.max(0,(this.tr||0)-dt);let gx=0,gz=0,m=0;
  if(this.md==='side'){const x=p.x-this.hz*this.s*1.55+this.hx*2,z=p.z+this.hx*this.s*1.55+this.hz*2;gx=p.vx+(x-c.x)*2;gz=p.vz+(z-c.z)*2;m=Math.hypot(gx,gz);c.py=undefined}
  else if(this.md==='to'){const w=pv>1.2?1.6:2.2;m=d>w+(this.v>.5?0:.9)?Math.min(8,1.6+(d-w)*1.6):0;gx=p.x-c.x;gz=p.z-c.z;c.py=undefined}
  else{while(this.cr.length&&this.cr[0].i<this.ci)this.cr.shift();let j=0,b=1e9;for(let i=0;i<Math.min(6,this.cr.length);i++){const w=Math.hypot(this.cr[i].x-c.x,this.cr[i].z-c.z);if(w<b-.01){b=w;j=i}}if(b<.6)j++;const q=this.cr[Math.min(this.cr.length-1,j)];if(j&&q)this.ci=q.i;if(q&&d>1.5){gx=q.x-c.x;gz=q.z-c.z;m=Math.min(8.2,2+d*1.1);const h=c.py??(TUN.on?TUN.y:ground(c.x,c.z));c.py=h+(q.h-h)*Math.min(1,dt*7)}}
  const l=Math.hypot(gx,gz)||1,v=Math.min(m,8.2),k=1-Math.exp(-9*dt);this.vx+=(gx/l*v-this.vx)*k;this.vz+=(gz/l*v-this.vz)*k;const nx=c.x+this.vx*dt,nz=c.z+this.vz*dt;
  if(this.md==='trail'){c.x=nx;c.z=nz}else{let b=0;if(this.ok(nx,c.z,.15))c.x=nx;else{this.vx=0;b=1}if(this.ok(c.x,nz,.15))c.z=nz;else{this.vz=0;b=1}if(b&&(this.bt=(this.bt||0)+dt)>.35){this.bt=0;this.tr=1.2;this.tk=0}if(!b)this.bt=0}
  const ex=c.x-p.x,ez=c.z-p.z,q=Math.hypot(ex,ez);if(q<.95&&q>.01){const u=(.95-q)*Math.min(1,dt*10);if(this.ok(c.x+ex/q*u,c.z+ez/q*u,.15)){c.x+=ex/q*u;c.z+=ez/q*u}}
  for(const o of this.ppl.c)if(o!==c&&!o.fix&&!o.seat&&!o.tn){const ax=o.x-c.x,az=o.z-c.z,w=ax*ax+az*az;if(w<.8&&w>.001){const u=Math.sqrt(w);o.x+=ax/u*(.9-u)*.5}}
  const sp=this.v=Math.hypot(this.vx,this.vz);if(sp>.7){turn(c,Math.atan2(-this.vx,-this.vz),Math.min(1,dt*9));c.st='run'}else{face(5);c.st=G.quake>.9?'cower':'idle'}return sp>.25?sp:0}
 chat(d){const G=this.G,p=this.pl;if(d>12)return;if(G.hp<34&&!this.healed&&G.t-(G.hurtAt||0)>.8){this.healed=1;G.hp=Math.min(100,G.hp+40);this.au.ding();this.say('“Hold still. There. Keep moving.” Priya patched you up.',4);return}
  // she watches your back: a fireball coming down on you that you are not looking at
  if(G.t>(this.warnT||0)&&!TUN.on)for(const m of this.fx.met)if(m.o&&m.o.near&&!(m.o.y>3)&&m.t>.6){const x=m.x-p.x,z=m.z-p.z,q=Math.hypot(x,z);if(q<7&&(-x*Math.sin(p.yaw)-z*Math.cos(p.yaw))/(q+.1)<.35){this.warnT=G.t+16;this.say(this.pick(['“Behind you! Move!”','“Above us! Run!”','“Look out!”']),1.8,1);return}}
  for(let i=0;i<TALK.length;i++)if(!this.said.has(i)&&TALK[i][0](this)){if(this.talk(TALK[i][1]))this.said.add(i);return}}
 pick(a){return a[(Math.random()*a.length)|0]}}
