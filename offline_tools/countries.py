"""The borders of all countries for Valhalla, which takes from them on which side of the road they drive. An extract
only has pieces of them. From Natural Earth (public domain), as the npm package world-atlas has it.
  python countries.py countries-10m.json OUT.osm.pbf"""
import sys,json,osmium,pycountry
from shapely.geometry import Polygon,box
from shapely import make_valid
top=json.load(open(sys.argv[1]));sx,sy=top['transform']['scale'];tx,ty=top['transform']['translate']
WORLD=box(-179.999,-89.9,179.999,89.9);arcs=[]
for a in top['arcs']:
    x=y=0;line=[]
    for dx,dy in a:x+=dx;y+=dy;line.append((x*sx+tx,y*sy+ty))
    arcs.append(line)
out=osmium.SimpleWriter(sys.argv[2],overwrite=True);M=osmium.osm.mutable;nodes=[];ways=[];rels=[]
def ring(ids):
    p=[]
    for i in ids:
        line=arcs[i] if i>=0 else arcs[~i][::-1];p+=line[1:] if p else line
    return p
for g in top['objects']['countries']['geometries']:
    c=pycountry.countries.get(numeric=str(g.get('id','')).zfill(3))
    if not c or g['type'] not in('Polygon','MultiPolygon'):continue
    parts=[]
    for poly in [g['arcs']] if g['type']=='Polygon' else g['arcs']:
        rings=[ring(r) for r in poly]
        if len(rings[0])<4:continue
        shapes=make_valid(Polygon(rings[0],[r for r in rings[1:] if len(r)>3]).buffer(0)).buffer(-1e-7).intersection(WORLD)
        for p in getattr(shapes,'geoms',[shapes]):
            if p.geom_type!='Polygon' or p.area<1e-6:continue
            for k,r in enumerate([p.exterior,*p.interiors]):
                at=len(nodes);co=list(dict.fromkeys(r.coords[:-1]));nodes+=co
                ids=[at+i+1 for i in range(len(co))]+[at+1]
                # A way of OpenStreetMap has 2,000 points at the most.
                for i in range(0,len(ids)-1,1900):ways.append(ids[i:i+1901]);parts.append(('w',len(ways),'inner' if k else 'outer'))
    rels.append((parts,{'type':'boundary','boundary':'administrative','admin_level':'2','name':c.name,'name:en':c.name,'ISO3166-1':c.alpha_2,'ISO3166-1:alpha2':c.alpha_2}))
for i,p in enumerate(nodes,1):out.add_node(M.Node(id=i,location=p,version=1))
for i,n in enumerate(ways,1):out.add_way(M.Way(id=i,nodes=n,version=1,tags={'boundary':'administrative','admin_level':'2'}))
for i,(m,t) in enumerate(rels,1):out.add_relation(M.Relation(id=i,version=1,members=m,tags=t))
out.close();print(len(rels),'countries,',len(ways),'lines')
