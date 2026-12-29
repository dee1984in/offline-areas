"""The list of what there is, for the app: the newest edition of each region that is online, those that can be asked for,
and those that couldn't be made.
  gh release list --limit 1000 --json tagName,isDraft | python index.py regions.json OUT.json BEFORE.json [TRIED...]
BEFORE is the list as it was, or empty. TRIED are the regions that were just being made. What nobody needs any more is
printed, to be deleted: two editions stay online, so that a download which has begun can end."""
import json,sys,re,collections,datetime as d
boxes={r['name']:r['box'] for r in json.load(open(sys.argv[1]))};out,before,*tried=sys.argv[2:]
try:old=json.load(open(before))
except Exception:old={}
has=collections.defaultdict(list)
for r in json.load(sys.stdin):
    name,edition=r['tagName'][:-11],r['tagName'][-10:]
    if not r['isDraft'] and name in boxes:has[name].append(edition)
now=d.datetime.now(d.timezone.utc);age=lambda t:(now-d.datetime.fromisoformat(t)).total_seconds()/86400
new={r['name']:r['edition'] for r in old.get('regions',[])}
# It failed when nothing newer than before is there.
failed={n:t for n,t in old.get('failed',{}).items() if age(t)<3 and max(has[n],default='')<=new.get(n,'')}
for n in tried:
    if n in boxes and max(has[n],default='')<=new.get(n,''):failed[n]=now.isoformat(timespec='seconds')
list_={'regions':[{'name':n,'edition':max(e),'box':boxes[n]} for n,e in sorted(has.items()) if e],
 # Their boxes are in their names: see boxOf in the app.
 'could':[n for n in boxes if re.match(r'r\d',n)],'failed':failed}
# Somewhere else that has the same files, asked before the address that is in the app: how they move one day.
if old.get('hosts'):list_['hosts']=old['hosts']
json.dump(list_,open(out,'w'),separators=(',',':'))
for n,e in has.items():
    for o in sorted(e)[:-2]:print(f'{n}-{o}')
