// Test bot: plays the real game through its own keys. Load the page, paste this, then: __bot(1)
// skill 0..1. opts: {bike,sub,rift,help} let it use things on the way. Each page load is a new city (?seed=N).
window.__bot=(skill=1,o={bike:1,rift:1,help:0,sub:0})=>{const g=__game,{G,pl,key,SHIP,GATE}=g;G.manual=true;document.querySelector('#screen').hidden=true;g.run();
 let stuck=0,side=1,sT=0,lx=pl.x,lz=pl.z,n=0,think=0,tgt=null,hp=100,want=null;const log=[],hurts=[],W=[];
 while(G.state==='run'&&n++<14000){const dt=1/30;if(G.other){const P=g.other.P;key.KeyA=key.KeyD=key.Space=false;pl.yaw=Math.atan2(-(P.ex-pl.x),-(P.ez-pl.z));key.KeyW=key.ShiftLeft=true;g.tick(dt);lx=pl.x;lz=pl.z;continue}if(G.carry){g.tick(dt);lx=pl.x;lz=pl.z;continue}
  if(G.under){pl.yaw=0;key.KeyW=true;key.ShiftLeft=true;if(pl.z<G.under.z1-g.world.tunL+5)G.tap=1;g.tick(dt);continue}
  if((think-=dt)<=0){think=.4;const r=g.route(pl.x,pl.z,G.known.filter(b=>!b.gap));let p=r.pts[0]||GATE;for(const q of (((-pl.z)%84.4)>66&&r.pts.length>1?r.pts.slice(1):r.pts)){if(Math.hypot(q.x-pl.x,q.z-pl.z)>7){p=q;break}p=q}tgt=p;const l=pl.z-SHIP.z;if(l<34&&Math.abs(pl.x-SHIP.x)<3.5||l<30)tgt=Math.abs(pl.x-SHIP.x)>2?{x:SHIP.x,z:SHIP.z+(l<24&&Math.abs(pl.x-SHIP.x)>6?pl.z-SHIP.z+8:29)}:{x:SHIP.x,z:SHIP.z+5};
   want=null;if(pl.z>g.NORTH)for(const u of G.use){if(u.done||!o[u.t]||u.t==='bike'&&(G.bike||u.charge<.1))continue;const d=Math.hypot(u.x-pl.x,u.z-pl.z);if(d<(u.t==='bike'?26:12)&&u.z<pl.z+3){want=u;break}}if(want&&(want.tr=(want.tr||0)+1)<30)tgt=want;else want=null;
   if(!want&&o.rift&&G.rOn)for(const q of g.rifts.r)if(!q.used&&Math.hypot(q.o.x-pl.x,q.o.z-pl.z)<25&&-q.o.to.c*84.4<pl.z-60)tgt=q.o}
  let a=Math.atan2(-(tgt.x-pl.x),-(tgt.z-pl.z));if(sT>0){sT-=dt;a+=side*1.35}const look=G.bike?9:4.6;
  let best=a,bs=1e9;for(let k=0;k<11;k++){const q=(k%2?1:-1)*Math.ceil(k/2)*.3,A=a+q;let free=0,bad=0;for(let d=.5;d<look;d+=.5){const x=pl.x-Math.sin(A)*d,z=pl.z-Math.cos(A)*d;if(g.hits(x,z,pl.y-1.7))break;free=d;for(const f of g.fx.fires)if(!(f.y>3)&&Math.abs(f.x-x)<f.w+.6&&Math.abs(f.z-z)<1.6)bad+=skill;for(const m of g.fx.met)if(m.o&&m.o.near&&!(m.o.y>3)&&Math.hypot(m.x-x,m.z-z)<6)bad+=skill*.7}const sc=(look-free)*1.6+Math.abs(q)*.9+bad*1.1;if(sc<bs){bs=sc;best=A}}
  pl.yaw+=Math.atan2(Math.sin(best-pl.yaw),Math.cos(best-pl.yaw))*Math.min(1,dt*(4+6*skill));key.KeyW=!(Math.sin(n*.021)>.1+.95*skill);key.ShiftLeft=G.stam>(1-skill)*.6;key.Space=G.gravT>0&&n%40<2;
  // back away from a building that is falling ahead, run on if it is beside or behind
  for(const c of g.fx.col){const b=c.b;if(b&&Math.abs(48.4*(b.a-2)-pl.x)<12){const dz=pl.z-b.z;if(dz>b.w/2-1&&dz<b.w/2+15&&skill>.3&&c.t>.7){pl.yaw=Math.PI;key.KeyW=true;key.ShiftLeft=true}else if(dz>=b.w/2+15&&dz<b.w/2+24)key.KeyW=false}}
  if(skill>.3&&!G.bike)for(const m of g.fx.met)if(m.o&&m.o.near&&!(m.o.y>3)&&m.t>.5){const d=Math.hypot(m.x-pl.x,m.z-pl.z);if(d<6.5){const A=Math.atan2(m.x-pl.x,m.z-pl.z);if(!g.hits(pl.x-Math.sin(A)*2,pl.z-Math.cos(A)*2,pl.y-1.7)){pl.yaw=A;key.KeyW=key.ShiftLeft=true}}}
  if(want&&Math.hypot(want.x-pl.x,want.z-pl.z)<2){G.tap=1;if(want.t==='help'){key.KeyW=false;key.KeyE=true}}else key.KeyE=false;
  if((stuck+=dt)>1.2){if(Math.hypot(pl.x-lx,pl.z-lz)<1.2&&!G.down&&!key.KeyE&&key.KeyW){sT=1+Math.random();side*=-1;log.push([Math.round(G.t),Math.round(pl.x),Math.round(pl.z)])}stuck=0;lx=pl.x;lz=pl.z}
  g.tick(dt);if(G.hp<hp-4)hurts.push(Math.round(G.t)+' '+G.why+' '+Math.round(hp-G.hp));hp=G.hp}
 for(const k in key)key[k]=false;return{seed:g.SEED,end:G.end,left:Math.round(G.left),hp:Math.round(G.hp),saved:G.saved,at:[Math.round(pl.x),Math.round(pl.z)],bikes:G.st.bikes,rifts:G.st.rifts,falls:g.dir.nCol,ev:g.dir.did,shut:G.shut.length,stuck:log.length,where:log.slice(0,5),hurts}};
