"""Build the Sill Yard node map from the overworld's canon data.

    python3 tools/map/build-map.py OVERWORLD_DIR

Reads OVERWORLD_DIR/data/world.json (regions, settlements, routes) and
OVERWORLD_DIR/data/base-heightmap.json (relief of the whole March), and
writes:

  site/fight/data/map.json   nodes, paths, tiers and story routes
  site/fight/hub/relief.webp the painted relief the map is drawn on

A node sits at the mean position of its region's settlements. Paths are the
settlement routes that cross from one region to another, plus the approach
road each dungeon mouth in data/dungeons.json names. A node's tier is
its settlements' tier. The map is centred on Hearthmere and drawn through a
logarithmic fisheye, so the crowded Salish Sea core spreads out while the far coasts and
the salt country stay in their true directions. The relief is warped through
the same fisheye, so every node stands on its own ground.
"""
import base64, json, math, sys
from collections import defaultdict
from pathlib import Path
import cv2
import numpy as np

root = Path(__file__).resolve().parents[2]
overworld = Path(sys.argv[1] if len(sys.argv) > 1 else root.parent / 'gostrogis' / 'hollow-march-overworld')
world = json.loads((overworld / 'data/world.json').read_text())
mouths = json.loads((overworld / 'data/dungeons.json').read_text())['dungeons']
height = json.loads((overworld / 'data/base-heightmap.json').read_text())

W, H = 1920, 1280
K = 0.9             # fisheye strength: distance from the centre goes through log(1 + K r)
MIN_GAP = 104        # pixels between nodes after relaxation
MARGIN = 110

# Story routes and their home regions, in the order the spec reaches them.
# The second route of a region opens through a secret exit.
ROUTES = [
    ('reed-tithe', 'Dunmire'), ('silent-index', 'Hollow Abbey'), ('wax-chart', 'Hollow Abbey'),
    ('second-fever', 'Smothered Kiln'), ('third-knot', 'Veil Coast'),
    ('borrowed-pulse', 'Cinderward'), ('missing-rest', 'Cinderward'),
]

by_region = defaultdict(list)
for s in world['settlements']:
    by_region[s['canonRegion']].append(s)
settlement = {s['id']: s for s in world['settlements']}
regions = world['regions']
missing = [r for r in regions if not by_region[r]]
if missing:
    raise SystemExit('Regions without settlements: ' + ', '.join(missing))

centre = by_region['Hearthmere']
lat_c = sum(s['lat'] for s in centre) / len(centre)
lon_c = sum(s['lon'] for s in centre) / len(centre)
cos_c = math.cos(math.radians(lat_c))

def plane(lat, lon):
    return (lon - lon_c) * cos_c, lat_c - lat   # east, south in degrees

raw = {}
for r in regions:
    ss = by_region[r]
    raw[r] = plane(sum(s['lat'] for s in ss) / len(ss), sum(s['lon'] for s in ss) / len(ss))
r_max = max(math.hypot(*p) for p in raw.values()) * 1.08

LOG_MAX = math.log1p(K * r_max)

def warp(x, y):
    r = math.hypot(x, y)
    if r == 0:
        return 0.0, 0.0
    k = r_max * math.log1p(K * r) / LOG_MAX / r
    return x * k, y * k

warped = {r: warp(*p) for r, p in raw.items()}
xs = [p[0] for p in warped.values()]
ys = [p[1] for p in warped.values()]
span_x, span_y = max(xs) - min(xs), max(ys) - min(ys)
scale = min((W - 2 * MARGIN) / span_x, (H - 2 * MARGIN) / span_y)
off_x = W / 2 - (max(xs) + min(xs)) / 2 * scale
off_y = H / 2 - (max(ys) + min(ys)) / 2 * scale

def to_px(x, y):
    return x * scale + off_x, y * scale + off_y

pos = {r: list(to_px(*p)) for r, p in warped.items()}

# Push crowded nodes apart until no two stand closer than MIN_GAP.
names = sorted(pos)
for _ in range(400):
    moved = False
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            dx, dy = pos[b][0] - pos[a][0], pos[b][1] - pos[a][1]
            d = math.hypot(dx, dy) or 1e-6
            if d < MIN_GAP:
                push = (MIN_GAP - d) / 2 / d
                pos[a][0] -= dx * push; pos[a][1] -= dy * push
                pos[b][0] += dx * push; pos[b][1] += dy * push
                moved = True
    for p in pos.values():
        p[0] = min(W - MARGIN / 2, max(MARGIN / 2, p[0]))
        p[1] = min(H - MARGIN / 2, max(MARGIN / 2, p[1]))
    if not moved:
        break

edges = set()
for rt in world['routes']:
    a, b = settlement.get(rt['from']), settlement.get(rt['to'])
    if not a or not b:
        raise SystemExit('Route to an unknown settlement: %s -> %s' % (rt['from'], rt['to']))
    if a['canonRegion'] != b['canonRegion']:
        edges.add(tuple(sorted((a['canonRegion'], b['canonRegion']))))

# The five dungeon mouths sit at a settlement and name their approach in
# prose, such as "valley road south from Sluice Chapel". A place resolves to a
# settlement (with or without a leading "The") or to a region. A mouth belongs
# to the region its settlement is in, and its approach joins that region to the
# region of the place after "from" when the two differ.
by_name = {s['inWorldName']: s['canonRegion'] for s in world['settlements']}
by_name.update({r: r for r in regions})

def region_of(place, what):
    for name in (place, 'The ' + place):
        if name in by_name:
            return by_name[name]
    raise SystemExit('Unknown place in data/dungeons.json (%s): %s' % (what, place))

mouths_at = defaultdict(list)
for m in mouths:
    home = region_of(m['mouth'], 'mouth of ' + m['name'])
    mouths_at[home].append({'name': m['name'], 'mouth': m['mouth'], 'band': m['tier']})
    origin = region_of(m['route'].rsplit(' from ', 1)[-1].strip(), 'approach to ' + m['name'])
    if origin != home:
        edges.add(tuple(sorted((origin, home))))

# Every region must be reachable from Hearthmere along the paths.
seen, todo = {'Hearthmere'}, ['Hearthmere']
while todo:
    r = todo.pop()
    for a, b in edges:
        for x, y in ((a, b), (b, a)):
            if x == r and y not in seen:
                seen.add(y); todo.append(y)
if seen != set(regions):
    raise SystemExit('Unreachable from Hearthmere: ' + ', '.join(sorted(set(regions) - seen)))

nodes = []
for r in regions:
    ss = by_region[r]
    nodes.append({
        'id': r,
        'x': round(pos[r][0] / W, 4),
        'y': round(pos[r][1] / H, 4),
        'tier': min(s['tier'] for s in ss),
        'settlements': sorted(s['inWorldName'] for s in ss),
        'routes': [rid for rid, home in ROUTES if home == r],
        **({'mouths': mouths_at[r]} if mouths_at[r] else {}),
    })
out = {
    'schema': 1,
    'note': 'Built by tools/map/build-map.py from HOLLOW-MARCH-OVERWORLD data/world.json. Do not edit by hand. Nodes sit at the mean of their settlements under a fisheye centred on Hearthmere. Paths are routes that cross regions and the dungeon mouth approaches.',
    'size': [W, H],
    'start': 'Hearthmere',
    'nodes': nodes,
    'paths': [list(e) for e in sorted(edges)],
}
(root / 'site/fight/data/map.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')

# The relief: sample the heightmap through the inverse fisheye.
lat0, lon0, lat1, lon1 = height['bbox']
grid = height['grid']
elev = np.frombuffer(base64.b64decode(height['data']), dtype='<i2').reshape(grid, grid).astype(np.float32)
u, v = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
wx, wy = (u - off_x) / scale, (v - off_y) / scale
rw = np.hypot(wx, wy)
r_true = np.expm1(np.clip(rw / r_max, 0, None) * LOG_MAX) / K
k = np.where(rw > 0, r_true / np.maximum(rw, 1e-9), 0)
px, py = wx * k, wy * k
lat = lat_c - py
lon = lon_c + px / cos_c
map_x = ((lon - lon0) / (lon1 - lon0) * (grid - 1)).astype(np.float32)
map_y = ((lat1 - lat) / (lat1 - lat0) * (grid - 1)).astype(np.float32)
z = cv2.remap(elev, map_x, map_y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=-12)
outside = (map_x < 0) | (map_x > grid - 1) | (map_y < 0) | (map_y > grid - 1)

land = z > 2
# Hillshade from the north west, on a gently smoothed surface.
zs = cv2.GaussianBlur(z, (0, 0), 1.2)
gx = cv2.Sobel(zs, cv2.CV_32F, 1, 0, ksize=3) / 900
gy = cv2.Sobel(zs, cv2.CV_32F, 0, 1, ksize=3) / 900
slope = np.arctan(np.hypot(gx, gy))
aspect = np.arctan2(-gx, gy)
az, alt = math.radians(315), math.radians(42)
shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
shade = np.clip(shade, 0, 1)

# Withered surveyor's palette: black-teal water, moss and ochre lowlands,
# umber uplands, bone-pale peaks.
stops = np.array([0, 300, 900, 1800, 2800, 4200], np.float32)
colours = np.array([[58, 64, 46], [70, 72, 48], [86, 76, 52], [104, 88, 66], [140, 128, 108], [196, 190, 176]], np.float32)
t = np.clip(z, 0, 4200)
img = np.zeros((H, W, 3), np.float32)
for c in range(3):
    img[..., c] = np.interp(t, stops, colours[:, c])
img *= (0.42 + 0.9 * shade)[..., None]
depth = np.clip(-z, 0, 12) / 12
sea = np.array([22, 32, 33], np.float32) * (1 - .25 * depth)[..., None]
coast = cv2.GaussianBlur(land.astype(np.float32), (0, 0), 6)
sea = sea + np.array([20, 26, 22], np.float32) * np.clip(coast * 1.6, 0, 1)[..., None]
img = np.where(land[..., None], img, sea)

# Shoreline ink and paper grain, then contrast and a dark vignette.
edge = cv2.morphologyEx(land.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
img = img * (1 - .35 * edge[..., None])
rng = np.random.default_rng(7)
grain = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8)
img += grain[..., None] * 5
img = 255 * np.power(np.clip(img / 255, 0, 1), 1.08)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - .55 * np.clip(np.hypot((xx - W / 2) / (W * .62), (yy - H / 2) / (H * .62)) - .35, 0, 1)
img *= vig[..., None]
rgb = np.clip(img, 0, 255).astype(np.uint8)
# The relief fades out at the edge of the heightmap's coverage, so it sits on
# whatever colour the page uses without a visible rectangle.
inside = cv2.GaussianBlur((~outside).astype(np.float32), (0, 0), 18)
alpha = np.clip(inside * 1.4 - .2, 0, 1) * np.clip(vig * 1.6 - .25, 0, 1)
bgra = np.dstack([cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), (alpha * 255).astype(np.uint8)])
(root / 'site/fight/hub').mkdir(parents=True, exist_ok=True)
cv2.imwrite(str(root / 'site/fight/hub/relief.webp'), bgra, [cv2.IMWRITE_WEBP_QUALITY, 82])
print('map:', len(nodes), 'nodes,', len(edges), 'paths, relief', W, 'x', H)
