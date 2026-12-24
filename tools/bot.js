// Paste into the page console: plays the real game through its own keys, no teleporting. skill 0..1, map = follows the live blocked list
window.__bot=(skill=1,seed=0)=>{const g=__game,{G,pl,key}=g;G.manual=true;document.querySelector('#screen').hidden=true;Object.assign(pl,{x:1.2,y:1.7,z:-5,vx:0,vz:0,yaw:0,pitch:.1,air:0});g.run();
 let stuck=0,side=1,sT=0,lx=pl.x,lz=pl.z,downs=0,wasD=0,n=0,think=0,tgt=null;const log=[];
 while(G.state==='run'&&n++<9000){const dt=1/30;if((think-=dt)<=0){think=.5;const r=g.route(pl.x,pl.z,G.known);let p=r.pts[0]||g.SHELTER;for(const q of (((-pl.z)%84.4)>66&&r.pts.length>1?r.pts.slice(1):r.pts)){if(Math.hypot(q.x-pl.x,q.z-pl.z)>7){p=q;break}p=q}tgt=p;if(Math.hypot(pl.x-g.SHELTER.x,pl.z-g.SHELTER.z)<3.2||(Math.abs(pl.x-g.SHELTER.x)<2&&pl.z<g.SHELTER.z+3))tgt={x:g.SHELTER.x,z:g.SHELTER.z-9}}
  let a=Math.atan2(-(tgt.x-pl.x),-(tgt.z-pl.z));if(sT>0){sT-=dt;a+=side*1.35}
  // look ahead and steer round obstacles
  let best=a,bs=1e9;for(let k=0;k<9;k++){const o=(k%2?1:-1)*Math.ceil(k/2)*.32,A=a+o;let free=0;for(let d=.5;d<4.6;d+=.5){if(g.hits(pl.x-Math.sin(A)*d,pl.z-Math.cos(A)*d,pl.y-1.7))break;free=d}const sc=(4.5-free)*1.6+Math.abs(o)*.9;if(sc<bs){bs=sc;best=A}}
  pl.yaw+=Math.atan2(Math.sin(best-pl.yaw),Math.cos(best-pl.yaw))*Math.min(1,dt*(4+6*skill));key.KeyW=!(Math.sin(n*.021)>.1+.95*skill+.0);key.ShiftLeft=G.stam>(1-skill)*.6;
  if((stuck+=dt)>1.2){if(Math.hypot(pl.x-lx,pl.z-lz)<1.2&&!G.down){sT=1+Math.random();side*=-1;log.push([Math.round(G.t),Math.round(pl.x),Math.round(pl.z)])}stuck=0;lx=pl.x;lz=pl.z}
  if(G.down>0&&!wasD)downs++;wasD=G.down>0;g.tick(dt)}
 key.KeyW=key.ShiftLeft=false;return{win:!!G.win,left:Math.round(G.left),x:Math.round(pl.x),z:Math.round(pl.z),downs,stuck:log.length,where:log.slice(0,8),hit:G.shut.map(b=>b.a+','+b.r)}};
window.__botReset=()=>{const g=__game;window.__b0??=g.boxes.length;g.boxes.length=window.__b0;g.fx.fires.length=0;g.fx.p.length=0;g.fx.met.length=0;Object.assign(g.G,{shut:[],known:[],down:0,stam:1,puff:0,quake:0,flash:0,win:false});g.resetClock?.()};
window.__botMany=(skill,n)=>{const r=[];for(let i=0;i<n;i++){__botReset();r.push(__bot(skill))}return{skill,wins:r.filter(q=>q.win).length+'/'+n,left:r.map(q=>q.left),downs:r.map(q=>q.downs),stuck:r.map(q=>q.stuck),lost:r.filter(q=>!q.win).map(q=>[q.x,q.z]),where:r.flatMap(q=>q.where).slice(0,10)}};
