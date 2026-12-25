// phone and tablet controls: a stick under the left thumb, drag anywhere on the right to look, and buttons for jump, use, map and pause
import {tall} from './env.js'; import {$} from './ui.js';
const R=50,LOOK=2.3;
export const stick={f:0,s:0,run:false};
export function touch({G,key,look,pause,toggleMap,au}){
 const pad=$('#pad'),base=$('#stick'),knob=$('#stick i'),live=()=>G.state==='run'||G.state==='intro',P=new Map();
 const drop=()=>{stick.f=stick.s=0;stick.run=false;base.className=base.style.left=base.style.top=knob.style.transform=''};
 const down=(e,o)=>{e.preventDefault();e.stopPropagation();if(au.x&&au.x.state!=='running'&&live())au.x.resume();P.set(e.pointerId,{x:e.clientX,y:e.clientY,...o})};
 pad.addEventListener('pointerdown',e=>{if(!live())return;const left=e.clientX<innerWidth*.45&&![...P.values()].some(p=>p.k==='stick');down(e,{k:left?'stick':'look'});
  if(left){const p=P.get(e.pointerId);p.bx=e.clientX;p.by=e.clientY;base.style.left=p.bx+'px';base.style.top=p.by+'px';knob.style.transform='';base.className='on'}});
 // a button also turns the view if the thumb slides while holding it
 const hold=(el,on,off)=>el.addEventListener('pointerdown',e=>{if(!live())return;el.classList.add('hit');on();down(e,{k:'look',end(){el.classList.remove('hit');off?.()}})});
 hold($('#jump'),()=>{key.Space=true},()=>{key.Space=false});
 hold($('#act'),()=>{if($('#act').dataset.k==='Space')key.Space=true;else{key.KeyE=true;if(G.state==='run')G.tap=1}},()=>{key.KeyE=key.Space=false});
 hold($('#mapb'),toggleMap);hold($('#phone'),()=>{if(G.map)toggleMap()});hold($('#pauseb'),pause);
 addEventListener('pointermove',e=>{const p=P.get(e.pointerId);if(!p)return;
  if(p.k==='look'){look((e.clientX-p.x)*LOOK,(e.clientY-p.y)*LOOK);p.x=e.clientX;p.y=e.clientY;return}
  let dx=e.clientX-p.bx,dy=e.clientY-p.by;const d=Math.hypot(dx,dy)||1,far=R*1.75;if(d>far){p.bx+=dx*(1-far/d);p.by+=dy*(1-far/d);base.style.left=p.bx+'px';base.style.top=p.by+'px'}
  const m=Math.min(1,d/R),v=m<.16?0:Math.min(1,(m-.16)/.5);stick.f=-dy/d*v;stick.s=dx/d*v;stick.run=d>R*1.3&&dy<0;base.className='on'+(stick.run?' run':'');knob.style.transform=`translate(${dx/d*m*R}px,${dy/d*m*R}px)`});
 const up=e=>{const p=P.get(e.pointerId);if(!p)return;P.delete(e.pointerId);if(p.k==='stick')drop();p.end?.()};addEventListener('pointerup',up);addEventListener('pointercancel',up);
 const clear=()=>{for(const p of P.values())p.end?.();P.clear();drop()};
 addEventListener('blur',clear);document.addEventListener('visibilitychange',()=>{if(document.hidden){clear();pause()}});document.addEventListener('contextmenu',e=>e.preventDefault());
 for(const n of['gesturestart','dblclick'])document.addEventListener(n,e=>e.preventDefault());
 let was='';return{clear,frame(){const c=(live()?' live':'')+(live()&&tall()?' tall':'')+(G.state==='intro'?' s'+G.step:'')+(G.bike?' bike':'')+(G.map?' mapon':'');if(c===was)return;if(was.includes('live')&&!c.includes('live')||c.includes('tall'))clear();was=c;document.body.className=document.body.className.replace(/ ?(live|tall|s\d|bike|mapon)\b/g,'')+c}}}
// Android can fill the screen and stay sideways. iPhone Safari does this only when the game was added to the Home Screen.
export function fill(){try{const p=document.documentElement.requestFullscreen?.({navigationUI:'hide'});p?.then?.(()=>screen.orientation?.lock?.('landscape')).catch(()=>{})}catch(e){}}
