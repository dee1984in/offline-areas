// Makes tiles smaller, and puts them together in one .pmtiles file.
import * as L from './tiles.mjs';import fs from 'fs';import zlib from 'zlib';import {zxyToTileId} from 'pmtiles';import {PbfReader,PbfWriter} from 'pbf';
// keep only what the style uses
export const KEEP={boundaries:['kind','kind_detail'],buildings:['kind'],earth:['kind','name'],landcover:['kind'],landuse:['kind'],places:['kind','kind_detail','name','population_rank','sort_key','capital','min_zoom','population'],roads:['kind','kind_detail','is_bridge','is_tunnel','is_link','name','shield_text','network','ref','oneway','min_zoom'],water:['kind','kind_detail','name','min_zoom']};
/** [keep] says which fields of which layers stay. With [english], names are the English ones where there are any. */
export function slim(buf,only,english){const p=new PbfReader(buf),o=new PbfWriter();p.readFields((tag)=>{if(tag!==3)return;const end=p.readVarint()+p.pos;const l={name:'',f:[],k:[],v:[],ext:4096,ver:2};
  while(p.pos<end){const t=p.readVarint(),g=t>>3;if(g===1)l.name=p.readString();else if(g===2){const fe=p.readVarint()+p.pos;const f={id:0,tags:[],type:0,geom:null};while(p.pos<fe){const q=p.readVarint(),h=q>>3;if(h===1)f.id=p.readVarint();else if(h===2)p.readPackedVarint(f.tags);else if(h===3)f.type=p.readVarint();else if(h===4)f.geom=p.readBytes();else p.skip(q)}l.f.push(f)}
   else if(g===3)l.k.push(p.readString());else if(g===4)l.v.push(p.readBytes());else if(g===5)l.ext=p.readVarint();else if(g===15)l.ver=p.readVarint();else p.skip(t)}
  const keep=only[l.name];if(!keep)return;const K=[],V=[],vi=new Map();
  o.writeMessage(3,(l,o)=>{o.writeVarintField(15,l.ver);o.writeStringField(1,l.name);for(const f of l.f){const tg=[];const en=english&&f.tags.some((t,i)=>!(i%2)&&l.k[t]==='name:en');for(let i=0;i<f.tags.length;i+=2){let k=l.k[f.tags[i]];if(en){if(k==='name')continue;if(k==='name:en')k='name'}if(!keep.includes(k))continue;let a=K.indexOf(k);if(a<0)a=K.push(k)-1;const s=Buffer.from(l.v[f.tags[i+1]]).toString('latin1');let b=vi.get(s);if(b===undefined){b=V.push(l.v[f.tags[i+1]])-1;vi.set(s,b)}tg.push(a,b)}
    o.writeMessage(2,(f,o)=>{if(tg.length)o.writePackedVarint(2,tg);o.writeVarintField(3,f.type);o.writeBytesField(4,f.geom)},f)}
   for(const k of K)o.writeStringField(3,k);for(const v of V)o.writeBytesField(4,v);o.writeVarintField(5,l.ext)},l)});return Buffer.from(o.finish())}
/** Writes the tiles [T], as [z,x,y], to [outF]. [more] can give a tile one more layer. */
export async function write(T,outF,{name,box:[w,s,e,n],keep,english=false,most=14,more}){
const list=[...T.values()].map(t=>[zxyToTileId(...t),t]).sort((a,b)=>a[0]-b[0]);const per={};
const data=await L.pool(list,32,async([id,t])=>{const b=await L.raw(...t);if(!b)return null;const own=await more?.(...t);const z=zlib.gzipSync(own?Buffer.concat([slim(b,keep,english),own]):slim(b,keep,english),{level:9});(per[t[0]]??=[0,0])[0]++;per[t[0]][1]+=z.length;return z});
const ent=[],chunks=[],seen=new Map();let off=0;list.forEach(([id],i)=>{const d=data[i];if(!d)return;const k=d.length+':'+zlib.crc32(d);let at=seen.get(k);const last=ent.at(-1);if(at!==undefined){if(last&&last.o===at&&last.id+last.run===id){last.run++;return}ent.push({id,o:at,l:d.length,run:1});return}seen.set(k,off);ent.push({id,o:off,l:d.length,run:1});chunks.push(d);off+=d.length});
const o=new PbfWriter();o.writeVarint(ent.length);let lid=0;for(const x of ent){o.writeVarint(x.id-lid);lid=x.id}for(const x of ent)o.writeVarint(x.run);for(const x of ent)o.writeVarint(x.l);ent.forEach((x,i)=>{const p=ent[i-1];o.writeVarint(p&&x.o===p.o+p.l?0:x.o+1)});
const dir=zlib.gzipSync(Buffer.from(o.finish()),{level:9});if(127+dir.length>16384)throw new Error('root directory too big '+dir.length);
const meta=zlib.gzipSync(JSON.stringify({name,attribution:'© OpenStreetMap',vector_layers:[...Object.keys(keep),...more?['spots']:[]].map(id=>({id,fields:{}}))}));
const h=Buffer.alloc(127);h.write('PMTiles',0);h[7]=3;const O=[127,dir.length,127+dir.length,meta.length,127+dir.length+meta.length,0,127+dir.length+meta.length,off,ent.reduce((a,x)=>a+x.run,0),ent.length,chunks.length];O.forEach((v,i)=>h.writeBigUInt64LE(BigInt(v),8+8*i));
h[96]=1;h[97]=2;h[98]=2;h[99]=1;h[100]=0;h[101]=most;[w,s,e,n].forEach((v,i)=>h.writeInt32LE(Math.round(v*1e7),102+4*i));h[118]=Math.min(8,most);h.writeInt32LE(Math.round((w+e)/2*1e7),119);h.writeInt32LE(Math.round((s+n)/2*1e7),123);
fs.writeFileSync(outF,Buffer.concat([h,dir,meta,...chunks]));console.log(per,'dir',dir.length,'total MB',(fs.statSync(outF).size/1e6).toFixed(1));}
