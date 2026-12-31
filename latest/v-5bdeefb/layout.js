// Midtown, facing downtown. x = west, -z = south (toward the park, the ship and the other Earth).
export const PITCH=48.4, BLOCK=64, ROW=84.4, HALF=6, FRONT=10.2, AVES=5, ROWS=16;
export const AX=a=>(a-2)*PITCH, ZS=r=>-r*ROW, NORTH=ZS(ROWS-1)-BLOCK; // NORTH: last building line before the park
export const AVN=['Madison Av','5 Av','Broadway','6 Av','7 Av'], STN=c=>`W ${42-c} St`; // c = crossing after row c-1
export const crossZ=c=>-(c-1)*ROW-BLOCK-10.2;
// ---- every run has its own seed; the whole plan comes from it
const q=new URLSearchParams(location.search).get('seed');
export const SEED=q?(+q||1):1+Math.floor(Math.random()*2147480000);
let s=SEED%2147483646+1; for(let i=0;i<9;i++)s=s*48271%2147483647;
export const rnd=()=>(s=s*48271%2147483647)/2147483647, rr=(a,b)=>a+rnd()*(b-a), pick=a=>a[(rnd()*a.length)|0];
const shuffle=a=>{for(let i=a.length-1;i>0;i--){const j=(rnd()*(i+1))|0;[a[i],a[j]]=[a[j],a[i]]}return a};
export const ESB={a:1,r:8};
export const SHIP={x:AX(1+((rnd()*3)|0))+rr(-8,8),z:NORTH-74}, GATE={x:SHIP.x,z:SHIP.z+27};
export const START={a:(rnd()*AVES)|0}; START.x=AX(START.a)+1.2; START.z=-5;
// street furniture you can use. t in metres down the block
const slots=[];for(let r=0;r<ROWS;r++)for(let a=0;a<AVES;a++)slots.push({a,r,z:ZS(r)-rr(16,50)});
const take=(n,f=()=>true)=>{const o=[];for(let i=0;i<slots.length&&o.length<n;i++)if(f(slots[i])){o.push(slots[i]);slots.splice(i--,1)}return o};shuffle(slots);
export const RUN={
 blocks:take(5+(rnd()*3|0),o=>o.r>0&&o.r<ROWS-1).map((o,i)=>({...o,kind:pick(['bus','police','bus','crane'])})),
 bikes:[...take(1,o=>o.r<2&&Math.abs(o.a-START.a)<2),...take(9,o=>o.r>1)].map(o=>({...o,side:rnd()<.5?-1:1,charge:rr(.35,1)})),
 carts:take(8,o=>o.r>0).map(o=>({...o,side:rnd()<.5?-1:1})),
 help:take(8,o=>o.r>0&&o.r<ROWS-1).map(o=>({...o,x:AX(o.a)+rr(-3,3),gift:pick(['breath','bike','follow','follow'])})),
 rifts:take(6,o=>o.r>1&&o.r<ROWS-2).map(o=>({...o,x:AX(o.a)+rr(-2,2),to:{a:(rnd()*AVES)|0,c:Math.max(1,Math.min(ROWS-1,o.r+1+(rnd()<.78?1+(rnd()*2|0):-2)))}})),
 subs:take(3,o=>o.r>0&&o.r<ROWS-3).map(o=>({...o,side:rnd()<.5?-1:1})),
 story:pick(['mom','other','other','sister']), fight:pick(['beams','slams','both']), save:pick(['carry','carry','shield']),
 warm:rnd(), heroAt:rr(.17,.3), gravAt:[rr(.42,.55),rr(.68,.85)]};
// your sister waits on a pavement about halfway, on your avenue or the next one
RUN.sis=(q=>({...q,side:(q.a+q.r)%2?-1:1}))(take(1,o=>o.r>4&&o.r<9&&Math.abs(o.a-START.a)<2)[0]||take(1,o=>o.r>3&&o.r<10)[0]);
// delis that are still open: one close to the start, then a pair every few blocks. Taken last, so older seeds keep their streets
RUN.delis=[...take(2,o=>o.r>0&&o.r<3&&o.a===START.a),...[[1,3],[4,6],[7,9],[10,12],[13,14]].flatMap(([a,b])=>take(3,o=>o.r>=a&&o.r<=b))];
export const inRow=z=>Math.floor(-z/ROW), aveOf=x=>Math.max(0,Math.min(AVES-1,Math.round(x/PITCH)+2));
// route finder over avenue segments and cross streets, avoiding the closed ones passed in
export function route(x,z,shut,to){
  if(to&&aveOf(x)===to.a&&inRow(z)===to.r&&Math.abs(x-AX(to.a))<11)return{pts:[to],len:Math.hypot(x-to.x,z-to.z)};
  if(!to&&z<NORTH-3)return{pts:[GATE],len:Math.hypot(x-GATE.x,z-GATE.z)};
  const a0=aveOf(x),node=(a,c)=>a+c*AVES,N=AVES*(ROWS+1),r=Math.max(0,Math.min(ROWS-1,inRow(z))),inCross=(-z)%ROW>BLOCK-2;
  const dist=Array(N).fill(1e9),prev=Array(N).fill(-1),done=new Set(),blocked=(a,row)=>shut.find(b=>b.a===a&&b.r===row);
  const put=(n,d,p)=>{if(d<dist[n]){dist[n]=d;prev[n]=p}},cost=(a,c)=>Math.abs(AX(a)-x)+Math.abs(crossZ(c)-z);
  if(inCross){for(let a=0;a<AVES;a++)if(a===a0||Math.abs(AX(a)-x)<PITCH)put(node(a,r+1),cost(a,r+1),-1)} // both ways along the street, so walking one way keeps it the shorter one
  else{const b=blocked(a0,r);if(!b||b.z>z)put(node(a0,r+1),cost(a0,r+1),-1);if(!b||b.z<z)for(let a=0;a<AVES;a++)if(a===a0||r>0&&(-z)%ROW<14&&Math.abs(AX(a)-x)<PITCH)put(node(a,r),cost(a,r),-1)}
  for(;;){let u=-1;for(let i=0;i<N;i++)if(!done.has(i)&&dist[i]<1e9&&(u<0||dist[i]<dist[u]))u=i;if(u<0)break;done.add(u);
    const a=u%AVES,c=(u/AVES)|0;if(a>0&&c>0)put(u-1,dist[u]+PITCH,u);if(a<AVES-1&&c>0)put(u+1,dist[u]+PITCH,u);
    if(c<ROWS&&!blocked(a,c))put(u+AVES,dist[u]+ROW,u);if(c>0&&!blocked(a,c-1))put(u-AVES,dist[u]+ROW,u)}
  let best=-1,bd=1e9;if(to)for(const c of[to.r,to.r+1]){const n=node(to.a,c),d=dist[n]+Math.abs(crossZ(c)-to.z);if(d<bd){bd=d;best=n}}else for(let a=0;a<AVES;a++){const n=node(a,ROWS),d=dist[n]+Math.hypot(AX(a)-GATE.x,crossZ(ROWS)-GATE.z);if(d<bd){bd=d;best=n}}
  if(best<0)return{pts:[],len:1e9};const pts=[to||GATE];for(let n=best;n>=0;n=prev[n])pts.unshift({x:AX(n%AVES),z:crossZ((n/AVES)|0)});return{pts,len:bd}}
