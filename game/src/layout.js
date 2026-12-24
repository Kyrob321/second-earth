// City plan. x = east, z = south, so north (toward the river and the other Earth) is -z.
export const PITCH=48.4, BLOCK=64, ROW=84.4, HALF=6, FRONT=10.2, AVES=4, ROWS=5;
export const AX=a=>(a-1)*PITCH, ZS=r=>-r*ROW, NORTH=ZS(ROWS-1)-BLOCK; // NORTH: last building line
export const SHELTER={x:72.6,z:NORTH-27};
export const RIVER=NORTH-44;
// blocked streets. 'open' ones look clear until you get close.
export const BLOCKS=[
 {a:1,r:1,kind:'meteor',z:ZS(1)-34,hidden:true,say:'Something hit the street ahead. Go around.'},
 {a:3,r:1,kind:'bus',z:ZS(1)-30},
 {a:2,r:2,kind:'bus',z:ZS(2)-26},
 {a:3,r:2,kind:'police',z:ZS(2)-20},
 {a:0,r:3,kind:'collapse',z:ZS(3)-30,hidden:true,say:'That building is coming down. Turn back.'},
 {a:1,r:3,kind:'meteor',z:ZS(3)-32,hidden:true,say:'The road is gone. Try another avenue.'},
 {a:2,r:4,kind:'meteor',z:ZS(4)-30,hidden:true,say:'Blocked again. One more avenue over.'}];
export const START={x:1.2,z:-5};
export const inRow=z=>Math.floor(-z/ROW);
export const aveOf=x=>Math.max(0,Math.min(AVES-1,Math.round(x/PITCH)+1));
// route finder over avenue segments and cross streets, avoiding blocks passed in
export function route(x,z,shut){
  if(z<NORTH-3)return{pts:[{x:SHELTER.x,z:SHELTER.z}],len:Math.hypot(x-SHELTER.x,z-SHELTER.z)};
  const a0=aveOf(x), node=(a,c)=>a+c*AVES, N=AVES*(ROWS+1), cz=c=>ZS(c)-BLOCK-10.2; // c = cross street north of row c; c=-1 is the start line
  const r=Math.max(0,Math.min(ROWS-1,inRow(z))), inCross=(-z)%ROW>BLOCK-2;
  const dist=Array(N).fill(1e9),prev=Array(N).fill(-1),done=new Set();
  const blocked=(a,row)=>shut.find(b=>b.a===a&&b.r===row);
  const put=(n,d,p)=>{if(d<dist[n]){dist[n]=d;prev[n]=p}};
  const cost=(a,c)=>Math.abs(AX(a)-x)+Math.abs(cz(c-1)-z);
  if(inCross) put(node(a0,r+1),cost(a0,r+1),-1);
  else{const b=blocked(a0,r); if(!b||b.z>z) put(node(a0,r+1),cost(a0,r+1),-1); if(!b||b.z<z) put(node(a0,r),cost(a0,r),-1)}
  for(;;){let u=-1;for(let i=0;i<N;i++)if(!done.has(i)&&dist[i]<1e9&&(u<0||dist[i]<dist[u]))u=i; if(u<0)break; done.add(u);
    const a=u%AVES,c=(u/AVES)|0; if(a>0&&c>0)put(u-1,dist[u]+PITCH,u); if(a<AVES-1&&c>0)put(u+1,dist[u]+PITCH,u);
    if(c<ROWS&&!blocked(a,c))put(u+AVES,dist[u]+ROW,u); if(c>0&&!blocked(a,c-1))put(u-AVES,dist[u]+ROW,u)}
  let best=-1,bd=1e9; for(let a=0;a<AVES;a++){const n=node(a,ROWS),d=dist[n]+Math.abs(AX(a)-SHELTER.x)+17; if(d<bd){bd=d;best=n}}
  if(best<0)return{pts:[],len:1e9}; const pts=[{x:SHELTER.x,z:SHELTER.z}]; for(let n=best;n>=0;n=prev[n])pts.unshift({x:AX(n%AVES),z:cz(((n/AVES)|0)-1)}); return{pts,len:bd}}
