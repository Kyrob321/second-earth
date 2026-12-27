// what kind of device this is. ?touch=1 or 0 and ?q=high, low or lowest override it.
const q=new URLSearchParams(location.search),t=q.get('touch'),g=q.get('q');
export const TOUCH=t?t==='1':navigator.maxTouchPoints>0&&matchMedia('(pointer:coarse)').matches;
// three levels of graphics: 2 full (computers), 1 light (phones and tablets), 0 lightest.
// A device that crashed the page or dropped its graphics last time comes back one level lighter, and stays there.
const LV={high:2,low:1,lowest:0},NAME=['lowest','low','high'],ls=(k,v)=>{try{return v===undefined?localStorage.getItem(k):v===null?localStorage.removeItem(k):localStorage.setItem(k,v)}catch(e){return null}};
const KEY=TOUCH?'se-tier':'se-tier-pc';let tier=TOUCH?1:2;const kept=LV[ls(KEY)];if(kept!==undefined)tier=Math.min(tier,kept);
// se-alive is set while the game is on screen and cleared when the page is put away. Still set at the next start: the browser killed the page.
// Phones only: on a computer it nearly always means someone force quit the browser, and that must not cost them the good graphics.
const was=+ls('se-alive');export const CRASHED=!g&&TOUCH&&!!was&&Date.now()-was<864e5&&tier>0;if(CRASHED){tier--;ls(KEY,NAME[tier])}
if(g&&LV[g]!==undefined)tier=LV[g];
export const TIER=tier,LOW=tier<2,LEAST=tier<1; // LOW: lighter graphics for phones and tablets
export function lighter(){if(g||TIER===0)return;ls(KEY,NAME[TIER-1])} // after the graphics dropped out
const on=()=>ls('se-alive',''+Date.now()),off=()=>ls('se-alive',null);on();
addEventListener('pagehide',off);addEventListener('pageshow',on);document.addEventListener('visibilitychange',()=>document.hidden?off():on());
export const tall=()=>TOUCH&&innerHeight>innerWidth;
if(TOUCH)document.body.classList.add('touch');
