"""Makes the search files: every named place, street and house of an OpenStreetMap extract, one file for each square
of a quarter of a degree. The same squares as the roads' (Valhalla's local tiles), so that one download has both.
  python -I places.py region.osm.pbf OUT_DIR [w s e n]
File, little endian: 'RCP1', then u32 offsets of: towns, records, record table, words, word table; and u32 counts.
"""
import sys,os,re,struct,unicodedata,collections,time
import osmium
from shapely import from_wkb,points,STRtree
src,out=sys.argv[1:3];box=[float(v) for v in sys.argv[3:7]] or None
# Never change a number, only add: the app has the same ones in place_book.dart.
SORT={'address':1,'town':2,'food':3,'coffee':4,'fuel':5,'charging':6,'stay':7,'shop':8,'nature':9,'parking':10}
KIND={'food':1,'coffee':2,'fuel':4,'restroom':8,'charging':16,'see':32,'parking':128}
def what(t):
    a,s,to,p=t.get('amenity'),t.get('shop'),t.get('tourism'),t.get('place')
    if p in('city','town','village','hamlet','suburb','neighbourhood','locality','quarter','island'):return 'town',0
    if a in('cafe',):return 'coffee',2
    if a in('restaurant','fast_food'):return 'food',1
    if a in('pub','bar','food_court','ice_cream'):return 'food',0
    if a=='fuel':return 'fuel',4
    if a=='charging_station':return 'charging',16
    # Of those without a name only the ones that anybody may use, and not each strip at a kerb.
    if a=='parking' and t.get('access') not in('private','no','permit','residents','customers') and t.get('parking') not in('street_side','lane','on_kerb','half_on_kerb'):return 'parking',128
    if a=='toilets' or t.get('highway') in('rest_area','services'):return '',8
    if to in('attraction','viewpoint'):return 'nature',32
    if to=='museum':return '',32
    if to in('hotel','motel','guest_house','hostel','camp_site','apartment','chalet','caravan_site','alpine_hut','wilderness_hut'):return 'stay',0
    if s:return 'shop',0
    if 'natural' in t or 'leisure' in t or t.get('waterway') in('waterfall',) or t.get('boundary') in('national_park','protected_area'):return 'nature',0
    if a or to or 'office' in t or 'historic' in t or 'aeroway' in t or 'railway' in t or 'craft' in t or 'healthcare' in t or 'man_made' in t or 'landuse' in t or 'building' in t or t.get('highway')=='trailhead':return '',0
    return None
def plain(s):
    s=unicodedata.normalize('NFKD',s.lower());return ''.join(c for c in s if not unicodedata.combining(c))
def words(s):return re.findall(r'\w+',re.sub("['‘’ʼ]",'',plain(s)))
ROADS={'motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street','service','track','path','footway','pedestrian','motorway_link','trunk_link','road'}
t0=time.time()
spots=[];roads=[];homes=[];towns=[];states=[];nodes=[]
wkb=osmium.geom.WKBFactory()
# The English name first, as the app is in English. The local one stays findable, too.
def named(t):return t.get('name:en') or t.get('name') or t.get('brand')
def also(t):
    n=t.get('name') or '';return n if n and n!=named(t) else ''
LONG=re.compile('[\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u3400-\u9fff]')
def keys(s):
    # Chinese, Japanese, Thai and a few more write without spaces: there any letter can begin a word.
    for w in words(s):
        yield w
        if LONG.search(w):
            for i in range(1,min(len(w),16)):yield w[i:]
def facts(t):return (t.get('opening_hours') or '')[:120],(t.get('phone') or t.get('contact:phone') or '')[:24]
class H(osmium.SimpleHandler):
    def node(self,n):
        if not n.tags:return
        self.take(n.tags,n.location.lat,n.location.lon,True)
    def take(self,t,lat,lon,node=False):
        nm=named(t);w=what(t)
        if w and (nm or w[1]):
            spots.append((nm or '',lat,lon,w[0],w[1],t.get('place')=='city',t.get('addr:city') or '',*facts(t),also(t)))
            if node and nm and t.get('place') in('city','town','village','suburb'):nodes.append((lat,lon,nm,t.get('place')))
        if t.get('addr:housenumber') and t.get('addr:street'):homes.append((t['addr:housenumber'],t['addr:street'],t.get('addr:city') or '',lat,lon))
    def way(self,w):
        t=w.tags
        if t.get('highway') in ROADS and (t.get('name') or t.get('ref')):
            try:g=[(n.lat,n.lon) for n in w.nodes if n.location.valid()]
            except osmium.InvalidLocationError:return
            if g:
                m=g[len(g)//2]
                roads.append((named(t) or t['ref'],*m,also(t)))
        elif t.get('waterway') in('river','stream') and named(t) and t.get('waterway')=='river':
            g=[(n.lat,n.lon) for n in w.nodes if n.location.valid()]
            if g:spots.append((named(t),*g[len(g)//2],'nature',0,False,'','','',also(t)))
    def area(self,a):
        t=a.tags;lv=t.get('admin_level')
        adm=t.get('boundary')=='administrative' and lv in('4','8') and named(t)
        if not (adm or what(t) or t.get('addr:housenumber')):return
        try:g=from_wkb(wkb.create_multipolygon(a),)
        except Exception:return
        if adm:(states if lv=='4' else towns).append((named(t),g));return
        c=g.representative_point();self.take(t,c.y,c.x)
H().apply_file(src,locations=True,idx='flex_mem')
if box:
    # Only what is in the squares that are asked for.
    B=[__import__('math').floor(v*4)/4 for v in box[:2]]+[__import__('math').ceil(v*4)/4 for v in box[2:]]
    ok=lambda la,lo:B[0]<=lo<B[2] and B[1]<=la<B[3]
    spots=[q for q in spots if ok(q[1],q[2])];roads=[q for q in roads if ok(q[1],q[2])];homes=[q for q in homes if ok(q[3],q[4])]
print('read',len(spots),'places',len(roads),'road pieces',len(homes),'houses',len(towns),'towns',len(states),'states',round(time.time()-t0),'s')
def finder(polys):
    if not polys:return lambda la,lo:['']*len(la)
    tr=STRtree([g for _,g in polys]);size=[g.area for _,g in polys]
    def f(la,lo):
        r=['']*len(la);best=[9e9]*len(la);i,j=tr.query(points(lo,la),predicate='within')
        for a,b in zip(i,j):
            if size[b]<best[a]:best[a]=size[b];r[a]=polys[b][0]
        return r
    return f
import numpy as np
ntree=STRtree(points([n[1] for n in nodes],[n[0] for n in nodes])) if nodes else None
def near(la,lo):
    if not ntree or not len(la):return ['']*len(la)
    k=ntree.nearest(points(lo,la));return [nodes[i][2] if abs(nodes[i][0]-a)+abs(nodes[i][1]-o)<.15 else '' for i,a,o in zip(k,la,lo)]
def where(rows,own):
    la=np.array([r[0] for r in rows]);lo=np.array([r[1] for r in rows])
    if not len(rows):return []
    T,N,S=finder(towns)(la,lo),near(la,lo),finder(states)(la,lo)
    return [', '.join(x for x in ((o or t or n),s) if x) for o,t,n,s in zip(own,T,N,S)]
W=where([(s[1],s[2]) for s in spots],[s[6] for s in spots])
R=where([(r[1],r[2]) for r in roads],['']*len(roads))
A=where([(h[3],h[4]) for h in homes],[h[2] for h in homes])
sq=lambda la,lo:(int((lo+180)/.25),int((la+90)/.25))
boxes=collections.defaultdict(lambda:{'rec':[],'st':{}})
seen=set()
for s,u in zip(spots,W):
    nm=s[0][:80]
    if nm and nm==u.split(', ')[0]:u=', '.join(u.split(', ')[1:])
    k=(nm,round(s[1],3),round(s[2],3))
    if nm and k in seen:continue
    seen.add(k);boxes[sq(s[1],s[2])]['rec'].append([nm,u,s[1],s[2],SORT.get(s[3],0),s[4]|(64 if s[5] else 0),s[7],s[8],[],s[9]])
def street(b,nm,u,la,lo,al=''):
    st=boxes[b]['st'];k=(nm.lower(),u)
    if k not in st:st[k]=[nm,u,la,lo,1,0,'','',[],al];boxes[b]['rec'].append(st[k])
    return st[k]
for r,u in zip(roads,R):street(sq(r[1],r[2]),r[0][:80],u,r[1],r[2],r[3])
for h,u in zip(homes,A):street(sq(h[3],h[4]),h[1][:80],u,h[3],h[4])[8].append((h[0][:12],h[3],h[4]))
def vi(n):
    o=bytearray()
    while n>127:o.append(n&127|128);n>>=7
    o.append(n);return bytes(o)
def tx(s):b=s.encode()[:240].decode('utf8','ignore').encode();return vi(len(b))+b
os.makedirs(out,exist_ok=True);tot=0;n=0
for (x,y),b in sorted(boxes.items()):
    w,s=x*.25-180,y*.25-90
    if box and not(w<box[2] and w+.25>box[0] and s<box[3] and s+.25>box[1]):continue
    rec=b['rec'];rec.sort(key=lambda r:(r[0],r[1]))
    un=sorted({r[1] for r in rec});ui={u:i for i,u in enumerate(un)}
    pos=lambda la,lo:struct.pack('<HH',min(65535,max(0,round((la-s)*2e5))),min(65535,max(0,round((lo-w)*2e5))))
    towns_b=b''.join(tx(u) for u in un);R=bytearray();tab=[];idx=collections.defaultdict(list)
    for i,r in enumerate(rec):
        tab.append(len(R));R+=pos(r[2],r[3])+bytes([r[4],r[5]])+vi(ui[r[1]])+tx(r[0])+tx(r[6])+tx(r[7])+vi(len(r[8]))
        for h in sorted(set(r[8])):R+=tx(h[0])+pos(h[1],h[2])
        for t in {*keys(r[0]),*keys(r[9])}:idx[t].append(i)
    Wd=bytearray();wt=[]
    for t in sorted(idx,key=lambda t:t.encode()):
        wt.append(len(Wd));Wd+=tx(t)+vi(len(idx[t]));last=0
        for i in idx[t]:Wd+=vi(i-last);last=i
    head=struct.pack('<4sII',b'RCP1',x,y);off=len(head)+4*8;parts=[towns_b,bytes(R),struct.pack(f'<{len(tab)}I',*tab),bytes(Wd),struct.pack(f'<{len(wt)}I',*wt)];os_=[]
    for p in parts:os_.append(off);off+=len(p)
    data=head+struct.pack('<8I',*os_,len(un),len(tab),len(wt))+b''.join(parts)
    open(f'{out}/{x}-{y}.places','wb').write(data);tot+=len(data);n+=1
print(n,'squares',round(tot/1e6,2),'MB',round(time.time()-t0),'s')
