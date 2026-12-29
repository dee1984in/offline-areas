"""Puts the roads, the places and the map of a region together, a piece for each square, and writes the region's list.
All pieces lie one behind the other in one file, area-1, and the list says where: a phone asks for the bytes it needs.
GitHub takes 2 GB for a file, so what is beyond 1.9 GB goes into area-2.
  python pack.py NAME EDITION ROADS_DIR PLACES_DIR MAP_BLOB STATES.geojson OUT w s e n
ROADS_DIR: Valhalla's tiles. MAP_BLOB: from map.mjs, with a .json beside it."""
import sys,os,json,gzip,struct,hashlib,collections,math
from shapely.geometry import shape,box as Box
from shapely import prepare
name,ed,roads,places,blob,states,out=sys.argv[1:8];w0,s0,e0,n0=map(float,sys.argv[8:12])
os.makedirs(out,exist_ok=True)
# Parks can have that level, too. And a border can also have rings of its own, of a few villages and often without a name. Only relations are states, and
# osmium gives those an odd number.
called=lambda p:p.get('name:en') or p.get('name')
S=[(called(f['properties']),shape(f['geometry'])) for f in json.load(open(states))['features']
 if f['properties'].get('admin_level')=='4' and f['properties'].get('boundary')=='administrative' and called(f['properties']) and int(f['id'][1:])%2]
# Only states that lie in here as a whole: the app says "All of New Hampshire" once it has all squares of one.
whole=Box(w0,s0,e0,n0).buffer(.02);S=[(n,g) for n,g in S if g.within(whole)]
for _,g in S:prepare(g)
files=collections.defaultdict(list);kind=collections.Counter()
def add(key,path,data,k):
    z=gzip.compress(data,9,mtime=0);files[key].append((path,z));kind[k,'packed']+=len(z);kind[k,'raw']+=len(data)
SIDE={0:4,1:1,2:.25}
for d,_,fs in os.walk(roads):
    for f in fs:
        if not f.endswith('.gph'):continue
        rel=os.path.relpath(os.path.join(d,f),roads);lv=int(rel.split('/')[0]);tid=int(rel[:-4][2:].replace('/',''))
        side=SIDE[lv];cols=round(360/side);x,y=tid%cols,tid//cols
        w,s=x*side-180,y*side-90
        if not(w<e0 and w+side>w0 and s<n0 and s+side>s0):continue
        key=(lv,x,y);add(key,'roads/'+rel,open(os.path.join(d,f),'rb').read(),'roads')
for f in os.listdir(places):
    x,y=map(int,f.split('.')[0].split('-'));w,s=x*.25-180,y*.25-90
    if w<e0 and w+.25>w0 and s<n0 and s+.25>s0:add((2,x,y),'places/'+f,open(f'{places}/{f}','rb').read(),'places')
idx=json.load(open(blob+'.json'));B=open(blob,'rb');parts=collections.defaultdict(list)
lonOf=lambda x,z:x/2**z*360-180
latOf=lambda y,z:math.degrees(math.atan(math.sinh(math.pi*(1-2*y/2**z))))
shared=[k for k in files if k[0]<2]
for z,x,y,at,l in idx:
    if z>10:
        k=(2,int((lonOf(x+.5,z)+180)//.25),int((latOf(y+.5,z)+90)//.25))
        if k in files:parts[k].append((z,x,y,at,l))
        continue
    # One from afar lies over several squares, and goes into each: with only one of them on the phone the map
    # would end at a straight line. The phone keeps it once.
    w,e,n,s=lonOf(x,z),lonOf(x+1,z),latOf(y,z),latOf(y+1,z)
    for k in shared:
        if k[0]!=(0 if z<=7 else 1):continue
        a,b,side=k[1]*SIDE[k[0]]-180,k[2]*SIDE[k[0]]-90,SIDE[k[0]]
        if w<a+side and e>a and s<b+side and n>b:parts[k].append((z,x,y,at,l))
for k,ts in parts.items():
    d=b''
    for z,x,y,at,l in ts:B.seek(at);d+=B.read(l)
    data=b'RCM1'+struct.pack('<I',len(ts))+b''.join(struct.pack('<BIII',z,x,y,l) for z,x,y,_,l in ts)+d
    pre='' if k[0]==2 else f'l{k[0]}-';add(k,f'map/{pre}{k[1]}-{k[2]}.pieces',data,'map')
reg={'name':name,'edition':ed,'shared':[],'squares':{}}
FULL=1_900_000_000;number=1;at=0;to=open(f'{out}/area-1','wb')
for (lv,x,y),fs in sorted(files.items()):
    head=json.dumps([[p,len(z)] for p,z in fs]).encode();data=b'RCA1'+struct.pack('<I',len(head))+head+b''.join(z for _,z in fs)
    nm=f'{x}-{y}' if lv==2 else f'l{lv}-{x}-{y}';sm=hashlib.sha256(data).hexdigest()
    if at+len(data)>FULL:to.close();number+=1;at=0;to=open(f'{out}/area-{number}','wb')
    to.write(data);where=[f'area-{number}',at];at+=len(data)
    side=SIDE[lv];w,s=x*side-180,y*side-90
    if lv==2:
        b=Box(w,s,w+side,s+side);reg['squares'][nm]=[len(data),sm,[n for n,g in S if g.intersects(b)],*where]
    else:reg['shared'].append([len(data),sm,nm,w,s,side,*where])
to.close();json.dump(reg,open(f'{out}/region.json','w'))
q=[v[0] for v in reg['squares'].values()]
print(len(q),'squares',round(sum(q)/1e6,1),'MB, largest',round(max(q)/1e6,2),'; shared',[(v[2],round(v[0]/1e6,2)) for v in reg['shared']])
print({f'{a} {b}':round(v/1e6,2) for (a,b),v in kind.items()})
