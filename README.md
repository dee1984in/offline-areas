# Maps for driving without a signal

Areas of the world for an app that shows the way where there is no signal: the map, places to search for, and the roads to
work out a way on the phone. Each release is one region of one date.

© [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors. The files are made from OpenStreetMap's data and
are available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). Map pieces by
[Protomaps](https://protomaps.com), roads by [Valhalla](https://github.com/valhalla/valhalla), borders by
[Natural Earth](https://www.naturalearthdata.com).

**The files of a release.** `area-1` has the pieces of all squares of a quarter of a degree, one behind the other, and
`region.json` says where each one is, with its SHA-256. A phone asks only for the bytes that it needs. `regions.json`, in the
release `index`, says which regions there are. Both lists start with a line that has their signature (Ed25519).

How they are made: `offline_tools/group.sh`, run by `.github/workflows/build.yml` here at GitHub, from OpenStreetMap's weekly
file of the planet and Protomaps' daily map.
