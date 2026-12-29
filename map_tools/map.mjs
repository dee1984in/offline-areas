// Takes the map of a box out of a build of the world's map, zoom 0 to 14, as the app's packed look wants it: without the
// names in 60 languages, and with the names of shops that the world's map only has at zoom 15.
//   PM=<address of the build> node map.mjs OUT w s e n
// It reads the table of contents first and then a few long stretches, as `pmtiles extract` does, not every piece by itself.
import * as C from './count.mjs';import fs from 'fs';import zlib from 'zlib';import {slim,KEEP} from './pmt.mjs';import {placesOf} from './places.mjs';
import {VectorTile} from '@mapbox/vector-tile';import {PbfReader} from 'pbf';
const [out,...bb]=process.argv.slice(2);const [w,s,e,n]=bb.map(Number);
const T=[];for(let z=0;z<=15;z++)for(let x=Math.floor(C.lon2x(w,z));x<=C.lon2x(e,z);x++)for(let y=Math.floor(C.lat2y(n,z));y<=C.lat2y(s,z);y++)T.push([z,x,y]);
const at=new Map(),all=new Map();
await C.pool(T,64,async t=>{const q=await C.entry(...t);if(q){at.set(t.join('/'),q.offset);all.set(q.offset,q.length)}});
const list=[...all].sort((a,b)=>a[0]-b[0]),runs=[];
for(const [o,l] of list){const r=runs.at(-1);if(r&&o-r.end<65536&&o+l-r.from<16e6){r.end=o+l;r.has.push([o,l])}else runs.push({from:o,end:o+l,has:[[o,l]]})}
const tmp=out+'.raw',f=fs.openSync(tmp,'w+');const pos=new Map();let p=0;for(const [o,l] of list){pos.set(o,[p,l]);p+=l}
let asked=0;await C.pool(runs,12,async r=>{for(let i=0;;i++)try{const d=Buffer.from((await C.p.source.getBytes(C.h.tileDataOffset+r.from,r.end-r.from)).data);asked++;for(const [o,l] of r.has)fs.writeSync(f,d,o-r.from,l,pos.get(o)[0]);return}catch(q){if(i>5)throw q;await new Promise(k=>setTimeout(k,800*(i+1)))}});
const raw=(z,x,y)=>{const o=at.get(z+'/'+x+'/'+y);if(o===undefined)return null;const [a,l]=pos.get(o),b=Buffer.alloc(l);fs.readSync(f,b,0,l,a);return zlib.gunzipSync(b)};
const g=fs.openSync(out,'w');let to=0,was=0;const idx=[],same=new Map();
for(const t of T){if(t[0]>14)continue;const b=raw(...t);if(!b)continue;was+=pos.get(at.get(t.join('/')))[1];
 const own=t[0]===14?placesOf((dx,dy)=>{const r=raw(15,2*t[1]+dx,2*t[2]+dy);return r?new VectorTile(new PbfReader(r)):null}):null;
 const s=slim(b,KEEP,true),z=zlib.gzipSync(own?Buffer.concat([s,own]):s,{level:9});fs.writeSync(g,z,0,z.length,to);idx.push([...t,to,z.length]);to+=z.length}
fs.unlinkSync(tmp);fs.writeFileSync(out+'.json',JSON.stringify(idx));
console.log(idx.length,'pieces in',asked,'asks; as they come',(was/1e6).toFixed(1),'MB, for the app',(to/1e6).toFixed(1),'MB');
