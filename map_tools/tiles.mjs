import {PMTiles} from 'pmtiles';
import {VectorTile} from '@mapbox/vector-tile';
import {PbfReader as P} from 'pbf';
import fs from 'fs';
export const src=process.env.PM||'https://build.protomaps.com/20261226.pmtiles';
export const p=new PMTiles(src);
const dir=new URL('./tiles',import.meta.url).pathname;fs.mkdirSync(dir,{recursive:true});
export async function raw(z,x,y){const f=`${dir}/${z}-${x}-${y}`;if(fs.existsSync(f)){const b=fs.readFileSync(f);return b.length?b:null}
 for(let i=0;;i++){try{const t=await p.getZxy(z,x,y);const b=t?Buffer.from(t.data):Buffer.alloc(0);fs.writeFileSync(f,b);return b.length?b:null}catch(e){if(i>4)throw e;await new Promise(r=>setTimeout(r,400*(i+1)))}}}
export async function vt(z,x,y){const b=await raw(z,x,y);return b?new VectorTile(new P(b)):null}
export async function pool(items,n,fn){let i=0;const out=[];await Promise.all(Array.from({length:n},async()=>{while(i<items.length){const k=i++;out[k]=await fn(items[k])}}));return out}
export const lon2x=(l,z)=>(l+180)/360*2**z, lat2y=(a,z)=>{const r=a*Math.PI/180;return (1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*2**z};
export const x2lon=(x,z)=>x/2**z*360-180, y2lat=(y,z)=>Math.atan(Math.sinh(Math.PI*(1-2*y/2**z)))*180/Math.PI;
