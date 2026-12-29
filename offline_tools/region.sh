#!/bin/sh
# Makes everything for one region from an extract of OpenStreetMap:
#   sh region.sh NAME EDITION EXTRACT.osm.pbf COUNTRIES.osm.pbf WORK OUT w s e n
# OUT is then what goes online: the pieces of all squares in area-1, and region.json that says where each is. PM is the address of the world's map.
# Needs osmium, node with map_tools' packages, and Python with requirements.txt.
set -e
here=$(cd "$(dirname "$0")" && pwd)
name=$1; edition=$2; pbf=$3; countries=$4; work=$5; out=$6; shift 6
mkdir -p "$work" "$out"
# Three at a time, as a free computer has four processors.
sh "$here/roads.sh" "$pbf" "$countries" "$work" > "$work/roads.log" 2>&1 & roads=$!
python3 "$here/places.py" "$pbf" "$work/places" "$@" & places=$!
(cd "$here/../map_tools" && node map.mjs "$work/map" "$@") & map=$!
osmium tags-filter -O -o "$work/states.osm.pbf" "$pbf" r/admin_level=4
osmium export -O -u type_id -f geojson --geometry-types=polygon -o "$work/states.json" "$work/states.osm.pbf"
wait $places; wait $map
wait $roads || { tail -40 "$work/roads.log"; exit 1; }
python3 "$here/pack.py" "$name" "$edition" "$work/roads" "$work/places" "$work/map" "$work/states.json" "$out" "$@"
