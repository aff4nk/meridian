"""python3 tools/geo/build_land_classes.py  -> tools/geo/data/des.path (DESP) and ice.path (ICEP)
Flat land classes for the voyage map, in the WORLD path convention (lon, -lat), relative coordinates.
deserts: Natural Earth 10m regions (Desert), clipped to land; ice: 50m glaciated areas plus Antarctica."""
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data'); os.chdir(D)
from shapely.geometry import shape, box, Polygon, MultiPolygon
from shapely.ops import unary_union

from shapely.geometry import Polygon as _P
# clip to the coastline the map actually draws (110m base + the larger islands), so nothing pokes out to sea
_rings = json.load(open('world_rings.json'))
land = unary_union([_P([(x, -y) for x, y in r]).buffer(0) for r in _rings])

def polys(g):
    return list(g.geoms) if hasattr(g, 'geoms') else [g]

def ring_path(coords, q=2):
    pts = [(round(x, q), round(-y, q)) for x, y in coords[:-1]]
    ded = [pts[0]] + [p for a, p in zip(pts, pts[1:]) if p != a]
    if len(ded) < 3: return ''
    f = lambda v: (f'{v:.{q}f}'.rstrip('0').rstrip('.') or '0')
    s = f'M{f(ded[0][0])} {f(ded[0][1])}'
    for (ax, ay), (bx, by) in zip(ded, ded[1:]):
        s += f'l{f(round(bx - ax, q))} {f(round(by - ay, q))}'
    return s + 'z'

def to_path(geom, tol, min_area):
    out = ''
    for p in polys(geom):
        if p.is_empty or p.area < min_area: continue
        sp = p.simplify(tol, preserve_topology=True)
        for q in polys(sp):
            if q.is_empty or q.geom_type != 'Polygon' or q.area < min_area: continue
            out += ring_path(list(q.exterior.coords))
            for h in q.interiors:
                hp = Polygon(h)
                if hp.area > min_area * 4: out += ring_path(list(h.coords))
    return out.replace(' -', '-')

D = json.load(open('ne_10m_geography_regions_polys.geojson'))
des = unary_union([shape(f['geometry']).buffer(0) for f in D['features'] if f['properties'].get('FEATURECLA') == 'Desert'])
# deserts read better slightly generous and rounded, like painted map regions
des = des.buffer(1.5, resolution=6).buffer(-1.1, resolution=6).intersection(land)
G = json.load(open('ne_50m_glaciated_areas.geojson'))
ice = unary_union([shape(f['geometry']).buffer(0) for f in G['features']])
ice = unary_union([ice, box(-180, -90, 180, -60)]).intersection(land)

dp = to_path(des, 0.12, 0.05)
ip = to_path(ice, 0.12, 0.05)
open('des.path', 'w').write(dp); open('ice.path', 'w').write(ip)
print('desert bytes', len(dp), 'ice bytes', len(ip))
