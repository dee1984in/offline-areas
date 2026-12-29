// Counts what the map weighs in an area, from the map's own table of contents. Nothing of the map itself is fetched.
import {PMTiles,zxyToTileId,findTile} from 'pmtiles';
export const p=new PMTiles(process.env.PM||'https://build.protomaps.com/20261228.pmtiles');
export const h=await p.getHeader();
const leaf=new Map();
async function dir(o,l){const k=o;if(!leaf.has(k))leaf.set(k,(async()=>{for(let i=0;;i++)try{return await p.cache.getDirectory(p.source,o,l,h)}catch(e){if(i>5)throw e;await new Promise(r=>setTimeout(r,500*(i+1)))}})());return leaf.get(k)}
export async function entry(z,x,y){const id=zxyToTileId(z,x,y);let o=h.rootDirectoryOffset,l=h.rootDirectoryLength;for(let d=0;d<4;d++){const e=findTile(await dir(o,l),id);if(!e)return null;if(e.runLength>0)return e;o=h.leafDirectoryOffset+e.offset;l=e.length}}
export async function pool(items,n,fn){let i=0;const out=[];await Promise.all(Array.from({length:n},async()=>{while(i<items.length){const k=i++;out[k]=await fn(items[k])}}));return out}
export const lon2x=(l,z)=>(l+180)/360*2**z, lat2y=(a,z)=>{const r=a*Math.PI/180;return (1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*2**z};
export const x2lon=(x,z)=>x/2**z*360-180, y2lat=(y,z)=>Math.atan(Math.sinh(Math.PI*(1-2*y/2**z)))*180/Math.PI;
/** tiles: [[z,x,y]]; gives bytes and count per zoom, the same data counted once */
export async function weigh(tiles){const per={},seen=new Set();const es=await pool(tiles,48,async t=>[t,await entry(...t)]);for(const [t,e] of es){if(!e)continue;const q=per[t[0]]??=[0,0];q[0]++;if(seen.has(e.offset))continue;seen.add(e.offset);q[1]+=e.length}return per}
