#!/bin/sh
# Makes some regions out of OpenStreetMap's own file of the whole planet, and puts each up as a draft of a release:
#   sh group.sh NAME [NAME...]        the names are those in regions.json
# The planet goes past in one stream, 97 GB, and only the boxes of these regions stay on the disk. So a free computer with
# 14 GB of room is enough. PLANET, EDITION and PM come from newest.py. DRY=1 puts nothing online and keeps the files.
set -e
here=$(cd "$(dirname "$0")" && pwd)
work=${WORK:-$PWD/work}; mkdir -p "$work"
planet=${PLANET:?the address of a planet.osm.pbf}; edition=${EDITION:?its date, as 2026-12-21}
python3 - "$here/host/regions.json" "$work" "$@" <<'P'
import json,sys
all={r['name']:r['box'] for r in json.load(open(sys.argv[1]))};work=sys.argv[2]
# Half a degree more: in one pass a way loses what is outside of the box, and that is then outside of the region too.
json.dump({'directory':work,'extracts':[{'output':n+'.osm.pbf','bbox':[max(-180,all[n][0]-.5),max(-90,all[n][1]-.5),
 min(180,all[n][2]+.5),min(90,all[n][3]+.5)]} for n in sys.argv[3:]]},open(work+'/cut.json','w'))
for n in sys.argv[3:]:open(f'{work}/{n}.box','w').write(' '.join(map(str,all[n])))
P
size=$(curl -sIL "$planet" | tr -d '\r' | awk 'tolower($1)=="content-length:"{n=$2} END{print n}')
date; python3 "$here/pull.py" "$planet" "$size" 12 | osmium extract -O -s simple -c "$work/cut.json" -F pbf -
date; ls -l "$work"
npm pack world-atlas@2.0.2 --silent --pack-destination "$work"
tar xzf "$work/world-atlas-2.0.2.tgz" -C "$work"
python3 "$here/countries.py" "$work/package/countries-10m.json" "$work/countries.osm.pbf"
: > "$work/failed"
for name in "$@"; do
  # What is wrong with one is no reason to go without the others.
  if ! sh "$here/region.sh" "$name" "$edition" "$work/$name.osm.pbf" "$work/countries.osm.pbf" "$work/$name" \
    "$work/$name-out" $(cat "$work/$name.box"); then
    # For publish.sh: only this is the region's own fault. All else is tried again.
    echo "::error::$name could not be made"; echo "$name" >> "$work/failed"; continue
  fi
  date; ls -l "$work/$name-out"
  [ -z "$DRY" ] || continue
  # A draft until publish.sh has signed it: a phone never sees half a region. The list goes last, and says that all of
  # it is there.
  mv "$work/$name-out/region.json" "$work/region.list"
  gh release delete "$name-$edition" --yes --cleanup-tag 2> /dev/null || true
  gh release create "$name-$edition" --draft --title "$name, $edition" \
    --notes "© OpenStreetMap contributors, available under the Open Database License. See the README."
  gh release upload "$name-$edition" "$work/$name-out"/area-*
  gh release upload "$name-$edition" "$work/region.list"
  rm -rf "${work:?}/${name:?}" "${work:?}/${name:?}-out" "${work:?}/${name:?}.osm.pbf"
done
