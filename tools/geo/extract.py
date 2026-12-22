"""Pull the voyage routes and the base land outline out of src/template.html into tools/geo/data,
   for the island and land-class builders.   python3 tools/geo/extract.py"""
import os, re, json
G = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(G)); D = os.path.join(G, 'data')
os.makedirs(D, exist_ok=True)
s = open(os.path.join(ROOT, 'src', 'template.html'), encoding='utf8').read()
R = json.loads(re.search(r'const ROUTES=(\[.*?\]);', s, re.S).group(1))
json.dump([[tuple(map(float, p.split(','))) for p in r.split(';')] for r in R], open(os.path.join(D, 'routes.json'), 'w'))
w = re.search(r'const WORLD="([^"]*)"', s).group(1)
rings = []
for sub in w.split('z'):
    pts = re.findall(r'(-?[\d.]+) (-?[\d.]+)', sub)
    if len(pts) >= 3: rings.append([(float(a), float(b)) for a, b in pts])   # (lon, -lat), as stored in WORLD
json.dump(rings, open(os.path.join(D, 'world_rings.json'), 'w'))
print(len(R), 'routes;', len(rings), 'land rings')
