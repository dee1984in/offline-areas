#!/bin/sh
# Signs the regions that are ready as drafts, shows them, and then tells the app of them. The only step that has the key.
#   sh publish.sh regions.json [FAILED...]       AREA_KEY, and GH_TOKEN for this repository
set -eu
here=$(cd "$(dirname "$0")" && pwd); boxes=$1; shift; work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
releases() { gh release list --limit 1000 --json tagName,isDraft; }
for tag in $(releases | jq -r '.[] | select(.isDraft) | .tagName'); do
  # The job that made it puts its list there last: without one it isn't whole.
  gh release download "$tag" --pattern region.list --dir "$work/$tag" || continue
  sh "$here/sign.sh" "$tag/region.json" "$work/$tag/region.list" > "$work/$tag/region.json"
  gh release upload "$tag" "$work/$tag/region.json" --clobber
  gh release edit "$tag" --draft=false
done
gh release download index --pattern regions.json --output - 2> /dev/null | tail -n +2 > "$work/before" || true
releases | python3 "$here/index.py" "$boxes" "$work/list" "$work/before" "$@" > "$work/old"
sh "$here/sign.sh" index/regions.json "$work/list" > "$work/regions.json"
gh release view index > /dev/null 2>&1 || gh release create index --title "What there is" --notes "Read by the app."
gh release upload index "$work/regions.json" --clobber
while read -r tag; do gh release delete "$tag" --yes --cleanup-tag; done < "$work/old"
