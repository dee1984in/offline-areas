"""Where the newest data of the whole world is, as lines for a shell: PLANET, EDITION and PM.
OpenStreetMap's planet comes out each week, and Protomaps' map of it each day. Both are only read, and never linked to."""
import urllib.request as u,re,datetime as d
LIST='https://osm-planet-us-west-2.s3.amazonaws.com/'
def get(a,**more):return u.urlopen(u.Request(a,headers={'User-Agent':'offline-areas',**more}),timeout=60)
today=d.datetime.now(d.timezone.utc).date();keys=[]
for y in {today.year,today.year-1}:
    keys+=re.findall(r'planet/pbf/\d+/planet-\d{6}\.osm\.pbf(?=<)',get(f'{LIST}?list-type=2&prefix=planet/pbf/{y}/').read().decode())
key=max(keys,key=lambda k:k[-14:-8]);at=key[-14:-8]
for back in range(10):
    pm=f'https://build.protomaps.com/{today-d.timedelta(days=back):%Y%m%d}.pmtiles'
    try:
        if get(pm,Range='bytes=0-99').status==206:break
    except OSError:continue
else:raise SystemExit('No map of the world')
print(f'PLANET={LIST}{key}\nEDITION=20{at[:2]}-{at[2:4]}-{at[4:]}\nPM={pm}')
