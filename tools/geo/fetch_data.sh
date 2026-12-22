#!/usr/bin/env bash
# Natural Earth data used to build the map layers (public domain). Downloads into tools/geo/data (not committed).
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p data; cd data
NE=https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson
for f in ne_10m_land ne_10m_minor_islands ne_50m_land ne_50m_glaciated_areas ne_10m_geography_regions_polys; do
  [ -s $f.geojson ] || curl -fsSL -o $f.geojson "$NE/$f.geojson"
done
ls -la
