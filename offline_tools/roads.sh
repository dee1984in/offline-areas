#!/bin/sh
# Makes the roads of a region:  sh roads.sh REGION.osm.pbf ADMIN.osm.pbf OUT_DIR   (Valhalla's Python package on PATH)
set -e
out=$3; mkdir -p "$out"
valhalla_build_config --mjolnir-tile-dir "$out/roads" --mjolnir-admin "$out/admins.sqlite" --mjolnir-timezone "" \
  --mjolnir-tile-extract "" --mjolnir-traffic-extract "" --mjolnir-concurrency 4 \
  --mjolnir-include-bicycle False > "$out/build.json"
valhalla_build_admins -c "$out/build.json" "$2"
valhalla_build_tiles -c "$out/build.json" "$1"
