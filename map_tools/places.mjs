// The places of one packed tile, as a layer of its own. The packed map stops at zoom 14, where Protomaps leaves
// most shops out, so they come from the four tiles below it, with only what the look needs.
import * as L from './tiles.mjs';import {PbfWriter} from 'pbf';import {of} from './sorts.mjs';
export async function places(z,x,y){if(z!==14)return null;const four={};
 for(const [dx,dy] of FOUR)four[dx+','+dy]=await L.vt(15,2*x+dx,2*y+dy);
 return placesOf((dx,dy)=>four[dx+','+dy])}
const FOUR=[[0,0],[1,0],[0,1],[1,1]];
/** The same from tiles that are at hand: [tile] gives one of the four. */
export function placesOf(tile){const all=[];
 for(const [dx,dy] of FOUR){const layer=tile(dx,dy)?.layers.pois;if(!layer)continue;
  for(let i=0;i<layer.length;i++){const f=layer.feature(i),q=f.properties,what=of.get(q.kind);const name=q['name:en']??q.name;if(!what||typeof name!=='string'||name.length>48)continue;
   const p=f.loadGeometry()[0][0],e=layer.extent;if(p.x<0||p.y<0||p.x>=e||p.y>=e)continue;
   const X=Math.round((p.x/e+dx)*2048),Y=Math.round((p.y/e+dy)*2048);
   // A shop is at times in the map as a dot and as a building.
   if(all.some(o=>o.name===name&&Math.hypot(o.X-X,o.Y-Y)<70))continue;all.push({name,kind:q.kind,sort:what.sort,near:what.near,X,Y})}}
 if(!all.length)return null;all.sort((a,b)=>a.near-b.near);
 const K=['name','kind','sort','near'],V=[],at=new Map();const v=s=>at.get(s)??(at.set(s,V.push(s)-1),V.length-1);
 const o=new PbfWriter();o.writeMessage(3,(_,o)=>{o.writeVarintField(15,2);o.writeStringField(1,'spots');
  for(const p of all)o.writeMessage(2,(_,o)=>{o.writePackedVarint(2,K.flatMap((k,i)=>[i,v(p[k])]));o.writeVarintField(3,1);o.writePackedVarint(4,[9,p.X<<1,p.Y<<1])},p);
  for(const k of K)o.writeStringField(3,k);for(const s of V)o.writeMessage(4,(s,o)=>typeof s==='string'?o.writeStringField(1,s):o.writeVarintField(5,s),s);o.writeVarintField(5,4096)},0);
 return Buffer.from(o.finish())}
