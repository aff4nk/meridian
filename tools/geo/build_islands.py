"""python3 tools/geo/build_islands.py  -> tools/geo/data/islands.path (ISLES) and isl_big.path (ISLB)
Small islands for the voyage map: every island the base map (110m-level WORLD) leaves out, inside any view a
voyage map can show. Islands are merged into clusters (atolls, reefs, skerries) and simplified to what is
visible at the closest zoom that ever shows them. Output: one compact SVG path in the WORLD convention (lon, -lat).
usage: python3 build_isl.py [screen_px=420]"""
import json, math, sys, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data'); os.chdir(D)
from shapely.geometry import shape, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

SCREEN = float(sys.argv[1]) if len(sys.argv) > 1 else 420.0
routes = json.load(open('routes.json'))
world = unary_union([Polygon([(x, -y) for x, y in r]).buffer(0) for r in json.load(open('world_rings.json'))])

def polys(fn):
    out = []
    for f in json.load(open(fn))['features']:
        g = shape(f['geometry'])
        out += list(g.geoms) if hasattr(g, 'geoms') else [g]
    return out
P = polys('ne_10m_land.geojson') + polys('ne_10m_minor_islands.geojson')

# every view a map can show, with its scale in screen px per degree of longitude
views = []
for r in routes:
    xs = [p[0] for p in r]; ys = [p[1] for p in r]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    k = math.cos(math.radians(max(-70, min(70, (y0 + y1) / 2))))
    dx = max(2.4, (x1 - x0) * .16); dy = max(1.8, (y1 - y0) * .22)
    vw = (x1 - x0 + 2 * dx) * k; vh = y1 - y0 + 2 * dy
    if vw < 20: dx += (20 - vw) / 2 / k; vw = 20
    for A in (1.4, 2.2):              # tall phone scene .. wide desktop scene
        w, h, ddx, ddy = vw, vh, dx, dy
        if w / h < A: ddx += (h * A - w) / 2 / k; w = h * A
        else: ddy += (w / A - h) / 2; h = w / A
        views.append((box(x0 - ddx, y0 - ddy, x1 + ddx, y1 + ddy), SCREEN / (w / k)))   # px per degree lon
vt = STRtree([v[0] for v in views])

# islands the base map lacks, inside some view; remember the closest zoom that shows each
cand = []
wb = world.buffer(0.04)
for p in P:
    if p.area > 25: continue
    if wb.contains(p.representative_point()): continue
    hits = vt.query(p, predicate='intersects')
    if len(hits) == 0: continue
    z = max(views[i][1] for i in hits)
    cand.append((p, z))
print('candidate polygons', len(cand))

# bigger islands (Sardinia, Crete, Mallorca ...) keep their real coastline and join the base land; only reefs and islets merge
BIG = 0.03
big = [(p, z) for p, z in cand if p.area >= BIG]
cand = [(p, z) for p, z in cand if p.area < BIG]
big_path_polys = []
for p, z in big:
    px = 1 / min(z, 22)
    sp = p.simplify(px * .35, preserve_topology=True)
    if not sp.is_empty and sp.geom_type == 'Polygon': big_path_polys.append(sp)
print('big islands', len(big_path_polys))
# merge clusters per zoom band: the closer the zoom, the finer the merge
out_polys = []
bands = [(0, 6), (6, 12), (12, 24), (24, 1e9)]
for lo, hi in bands:
    grp = [p for p, z in cand if lo <= z < hi]
    if not grp: continue
    zb = (lo + hi) / 2 if hi < 1e8 else max(z for _, z in cand)
    px = 1 / zb                            # one screen pixel, in degrees, at this band's zoom
    m = unary_union([g.buffer(px * .3, resolution=2) for g in grp]).buffer(-px * .18, resolution=2)
    geoms = list(m.geoms) if hasattr(m, 'geoms') else [m]
    kept = 0
    for g in geoms:
        if g.is_empty: continue
        s = g.simplify(px * .4, preserve_topology=True)
        if s.is_empty or s.geom_type != 'Polygon': s = g.convex_hull if g.convex_hull.geom_type == 'Polygon' else g.envelope
        bx = s.bounds
        if max(bx[2] - bx[0], bx[3] - bx[1]) < px * .35: continue   # too small to see even at its closest zoom
        out_polys.append((s, px)); kept += 1
    print(f'band {lo}-{hi}px/deg: {len(grp)} -> {kept}')

def ring_path(coords, q):
    f = lambda v: f'{v:.{q}f}'.rstrip('0').rstrip('.') if '.' in f'{v:.{q}f}' else f'{v:.{q}f}'
    pts = [(round(x, q), round(-y, q)) for x, y in coords[:-1]]
    ded = [pts[0]] + [p for a, p in zip(pts, pts[1:]) if p != a]
    if len(ded) < 3:
        x, y = ded[0]; d = 10 ** -q * 2
        ded = [(x - d, y - d), (x + d, y - d), (x + d, y + d), (x - d, y + d)]
    s = f'M{f(ded[0][0])} {f(ded[0][1])}'
    for (ax, ay), (bx, by) in zip(ded, ded[1:]):
        s += f'l{f(round(bx - ax, q))} {f(round(by - ay, q))}'
    return s + 'z'

path = ''
for s, px in out_polys:
    q = 2 if px >= .015 else 3
    path += ring_path(list(s.exterior.coords), q)
path = path.replace(' -', '-')
open('islands.path', 'w').write(path)
bp = ''.join(ring_path(list(p.exterior.coords), 2) for p in big_path_polys).replace(' -', '-')
open('isl_big.path', 'w').write(bp)
print('big islands bytes', len(bp))
print('islands', len(out_polys), 'bytes', len(path))
