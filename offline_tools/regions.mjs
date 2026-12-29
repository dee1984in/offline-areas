// Cuts the world into the regions that are prepared one by one, so that each fits a free computer and one release.
//   PM=<address of the world's map> node regions.mjs OUT.json      (needs map_tools' packages)
// A region is a box, a good hour's drive wider on each side than its own part, so that a way can go over from one to the
// next. Where there is much on the map the boxes are smaller. Only sea: none. How much there is, is told by the size of
// the map's pieces at zoom 9, times what all zooms and the roads come to in the regions that were made.
import fs from 'fs';import * as C from '../map_tools/count.mjs';
const Z=9,N=2**Z,WIDER=.75,HEAVY=+process.env.HEAVY||9e6,size=new Float64Array(N*N);
const T=[];for(let y=0;y<N;y++)for(let x=0;x<N;x++){const a=C.y2lat(y+.5,Z);if(a<78&&a>-57)T.push([Z,x,y])}
let sea=0;const seen=new Map();
await C.pool(T,200,async([z,x,y])=>{const e=await C.entry(z,x,y);if(!e)return;seen.set(e.offset,(seen.get(e.offset)||0)+1);size[y*N+x]=e.length;(size['e']??={})[y*N+x]=e.offset});
// The same piece many times over is sea or ice.
for(const [i,o] of Object.entries(size.e))if(seen.get(o)>20){size[i]=0;sea++}
const heavy=(w,s,e,n)=>{let sum=0;for(let y=Math.floor(C.lat2y(n,Z));y<=C.lat2y(s,Z);y++)for(let x=Math.floor(C.lon2x(w,Z));x<=C.lon2x(e,Z);x++)sum+=size[((y+N)%N)*N+(x+N)%N];return sum};
const out=[];
const cut=(w,s,side)=>{const b=[w-WIDER,s-WIDER,w+side+WIDER,s+side+WIDER].map(v=>Math.max(-180,Math.min(180,v)));const own=heavy(w,s,w+side,s+side);
 if(own<20000)return;const all=heavy(...b);
 if(all>HEAVY&&side>1.5){for(const dx of [0,side/2])for(const dy of [0,side/2])cut(w+dx,s+dy,side/2);return}
 out.push({name:'r'+((w+180)*4)+'-'+((s+90)*4)+'-'+side*4,box:b,weight:Math.round(all)})};
for(let w=-180;w<180;w+=6)for(let s=-60;s<78;s+=6)cut(w,s,6);
// Those with a name of their own stay in front: whole states that belong together.
const own=fs.existsSync(process.argv[2])?JSON.parse(fs.readFileSync(process.argv[2])).filter(r=>!/^r\d/.test(r.name)):[];
fs.writeFileSync(process.argv[2],'['+[...own,...out].map(r=>JSON.stringify(r)).join(',\n')+']\n');
const sum=out.reduce((n,r)=>n+r.weight,0);console.log(out.length,'regions, weight',sum/1e6,'largest',Math.max(...out.map(r=>r.weight))/1e6);
for(const [k,b] of [['new england',[-73,42.25,-69.75,45.5]],['south india',[74.75,8,77.75,13]]])console.log(k,heavy(...b)/1e6);
let world=0;for(const v of size)world+=v;console.log('world',world/1e6,'sea',sea);
