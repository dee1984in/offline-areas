"""Which regions phones have asked for, and nobody has made yet: up to three names, for one go of build.yml.
  gh release list --limit 1000 --json tagName,publishedAt | DESK=... python asked.py regions.json INDEX.json
DESK is the Firebase project whose rules let anybody read the list of what was asked for. It has names of regions and
times, and nothing of who asked. Without DESK nothing is asked for. INDEX is the app's list as it is now."""
import json,os,sys,datetime as d,urllib.request as u
DAY=12       # so many a day at the most, whoever asks: free computers are for everybody
OLD=45       # days, after which a newer one is made for whoever asks
desk=os.environ.get('DESK','');known={r['name'] for r in json.load(open(sys.argv[1]))}
if not desk:raise SystemExit
try:index=json.load(open(sys.argv[2]))
except Exception:index={}
now=d.datetime.now(d.timezone.utc);days=lambda t:(now-d.datetime.fromisoformat(t.replace('Z','+00:00'))).total_seconds()/86400
made=[r for r in json.load(sys.stdin) if r['tagName']!='index' and r['publishedAt']];failed=index.get('failed',{})
left=DAY-sum(days(r['publishedAt'])<1 for r in made)-sum(days(t)<1 for t in failed.values())
if left<=0:raise SystemExit
since=(now-d.timedelta(days=3)).strftime('%Y-%m-%dT%H:%M:%SZ')
host=os.environ.get('DESK_AT','https://firestore.googleapis.com');new={r['name']:r['edition'] for r in index.get('regions',[])};names=[]
def after(since):
    """The next twenty, which is all that the rules give at once."""
    ask={'structuredQuery':{'from':[{'collectionId':'areas'}],'where':{'fieldFilter':{'field':{'fieldPath':'at'},
     'op':'GREATER_THAN','value':{'timestampValue':since}}},'orderBy':[{'field':{'fieldPath':'at'}}],'limit':20}}
    a=u.Request(f'{host}/v1/projects/{desk}/databases/(default)/documents:runQuery',json.dumps(ask).encode(),{'Content-Type':'application/json'})
    return [(r['document']['name'].rsplit('/',1)[1],r['document']['fields']['at']['timestampValue']) for r in json.load(u.urlopen(a,timeout=60)) if 'document' in r]
for _ in range(20):
    page=after(since)
    for name,at in page:
        if name not in known or name in names:continue
        if name in new and days(new[name]+'T00:00:00+00:00')<OLD:continue
        # One that failed is made again only when somebody asks for it after that.
        if name in failed and days(at)>days(failed[name]):continue
        names.append(name)
    if len(page)<20 or len(names)>=3:break
    since=page[-1][1]
print(' '.join(names[:min(3,left)]))
