#!/usr/bin/env python3
"""Bake the Howe Sound head / Squamish corridor proof region.

Sources (free/open only, provenance in data/regions/howe-sound.json):
- OpenStreetMap via Overpass (ODbL 1.0, (c) OpenStreetMap contributors)
- AWS Terrain Tiles terrarium PNGs (Mapzen/Tilezen via AWS Open Data;
  CDEM (c) Natural Resources Canada OGL-Canada, USGS 3DEP, NOAA ETOPO1)

Outputs (OSM-derived files kept separate per ODbL share-alike):
- data/proof-howe-sound.json   quantized local-metre skeleton
- data/proof-heightmap.json    base64 Int16 height grid
"""
import base64, io, json, math, time
from pathlib import Path
import numpy as np
import requests
from PIL import Image

BBOX = (49.615, -123.32, 49.805, -123.03)  # S, W, N, E
ORIGIN = (49.6980743, -123.155861)          # Squamish place node
ENDPOINTS = ["https://overpass-api.de/api/interpreter",
             "https://overpass.kumi.systems/api/interpreter"]
UA = {"User-Agent": "GAME-OVERWORLD proof bake (github.com/GOSTROGIS/GAME-OVERWORLD)"}
CACHE = Path.home() / "workspace/game-overworld-research/proof-cache"
CACHE.mkdir(parents=True, exist_ok=True)

def overpass(name, query):
    cache = CACHE / f"{name}.json"
    if cache.exists():
        print(name, "cached"); return json.loads(cache.read_text())
    for attempt in range(6):
        for ep in ENDPOINTS:
            try:
                r = requests.post(ep, data={"data": query}, headers=UA, timeout=300)
                if r.status_code == 200:
                    cache.write_text(r.text)
                    print(name, len(r.text), "bytes from", ep)
                    return r.json()
                print(name, ep, r.status_code)
            except Exception as e:
                print(name, ep, e)
        time.sleep(15 * (attempt + 1))
    raise SystemExit(f"Overpass failed for {name}")

S, W, N, E = BBOX
bb = f"({S},{W},{N},{E})"
layers = {
    "buildings": f'[out:json][timeout:240];way["building"]{bb};out geom;',
    "roads": f'[out:json][timeout:240];way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|track|path)$"]{bb};out geom;',
    "water": f'[out:json][timeout:240];(way["natural"="water"]{bb};way["waterway"~"^(river|stream|canal)$"]{bb};way["natural"="coastline"]{bb};);out geom;',
    "forest": f'[out:json][timeout:240];(way["natural"="wood"]{bb};way["landuse"="forest"]{bb};);out geom;',
}
raw = {k: overpass(k, q) for k, q in layers.items()}

# --- project to local metres (equirectangular, ample at 21 km) ---
lat0, lon0 = ORIGIN
kx = 111320.0 * math.cos(math.radians(lat0)); ky = 110540.0
def proj(lat, lon):
    return ((lon - lon0) * kx, (lat - lat0) * ky)  # x east, y north

def dp(pts, tol):
    """Douglas-Peucker simplify, pts = [(x,y),...]"""
    if len(pts) < 3: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a]; bx, by = pts[b]
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1e-9
        worst, wi = tol, -1
        for i in range(a + 1, b):
            d = abs((pts[i][0] - ax) * dy - (pts[i][1] - ay) * dx) / L
            if d > worst: worst, wi = d, i
        if wi > 0:
            keep[wi] = True; stack += [(a, wi), (wi, b)]
    return [p for p, k in zip(pts, keep) if k]

def dp_ring(pts, tol):
    """Simplify a closed ring: DP collapses rings (endpoints coincide),
    so split at the farthest point from the start and simplify both chains."""
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    if len(pts) < 5:
        return pts
    far = max(range(len(pts)),
              key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
    if far == 0:
        return pts
    a = dp(pts[:far + 1], tol)
    b = dp(pts[far:] + [pts[0]], tol)
    return a[:-1] + b[:-1]

def quant(pts):
    return [[int(round(x)), int(round(y))] for x, y in pts]

def geom_pts(el):
    return [proj(g["lat"], g["lon"]) for g in el.get("geometry", [])]

# buildings: footprint + inferred height (OSM heights ~absent here; flagged)
buildings = []
for el in raw["buildings"]["elements"]:
    pts = geom_pts(el)
    if len(pts) < 4: continue
    if pts[0] == pts[-1]: pts = pts[:-1]
    # footprints are already low-vertex; DP on a closed ring collapses it
    if len(pts) < 3: continue
    tags = el.get("tags", {})
    area = abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                   for i in range(len(pts)))) / 2
    if tags.get("building:levels", "").replace(".", "").isdigit():
        h, src = float(tags["building:levels"]) * 3.0, "levels"
    else:
        h = 4.0 + min(14.0, math.sqrt(area) * 0.35)
        if tags.get("building") in ("industrial", "warehouse", "commercial"): h += 3
        src = "inferred"
    buildings.append({"p": quant(pts), "h": round(h, 1), "hs": src})

roads = []
for el in raw["roads"]["elements"]:
    pts = dp(geom_pts(el), 2.0)
    if len(pts) < 2: continue
    roads.append({"p": quant(pts), "c": el.get("tags", {}).get("highway", "")})

water_poly, water_line, coast = [], [], []
for el in raw["water"]["elements"]:
    tags = el.get("tags", {}); pts = geom_pts(el)
    if len(pts) < 2: continue
    if tags.get("natural") == "coastline":
        coast.append(quant(dp(pts, 5.0)))
    elif tags.get("natural") == "water" and len(pts) > 3:
        ring = dp_ring(pts, 5.0)
        if len(ring) >= 3: water_poly.append(quant(ring))
    else:
        water_line.append(quant(dp(pts, 5.0)))

forest = []
for el in raw["forest"]["elements"]:
    pts = geom_pts(el)
    if len(pts) > 3:
        ring = dp_ring(pts, 8.0)
        if len(ring) >= 3: forest.append(quant(ring))

out = {"region": "howe-sound-head", "origin": {"lat": lat0, "lon": lon0},
       "bbox": BBOX, "units": "local metres, x east, y north, quantized 1 m",
       "counts": {"buildings": len(buildings), "roads": len(roads),
                  "waterPolygons": len(water_poly), "waterLines": len(water_line),
                  "coastline": len(coast), "forestPolygons": len(forest)},
       "buildings": buildings, "roads": roads, "waterPolygons": water_poly,
       "waterLines": water_line, "coastline": coast, "forest": forest,
       "settlements": [
           {"name": "Britannia Beach", "lat": 49.626392, "lon": -123.206005},
           {"name": "Squamish", "lat": 49.6980743, "lon": -123.155861},
           {"name": "Brackendale", "lat": 49.766667, "lon": -123.15}]}
for s in out["settlements"]:
    s["x"], s["y"] = [round(v) for v in proj(s["lat"], s["lon"])]
Path("data/proof-howe-sound.json").write_text(json.dumps(out, separators=(",", ":")))
print("skeleton", out["counts"])

# --- heightmap from terrarium z13 tiles ---
z = 13
def tile_xy(lat, lon):
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return x, y
x0, y1 = tile_xy(S, W); x1, y0 = tile_xy(N, E)
print("tiles", x0, x1, y0, y1, (x1 - x0 + 1) * (y1 - y0 + 1))
mosaic = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), dtype=np.float32)
for ty in range(y0, y1 + 1):
    for tx in range(x0, x1 + 1):
        cache = CACHE / f"terr-{z}-{tx}-{ty}.png"
        if not cache.exists():
            r = requests.get(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{tx}/{ty}.png",
                             headers=UA, timeout=60); r.raise_for_status()
            cache.write_bytes(r.content)
        img = np.asarray(Image.open(io.BytesIO(cache.read_bytes())).convert("RGB"), dtype=np.float32)
        mosaic[(ty - y0) * 256:(ty - y0 + 1) * 256, (tx - x0) * 256:(tx - x0 + 1) * 256] = \
            img[:, :, 0] * 256 + img[:, :, 1] + img[:, :, 2] / 256 - 32768

def lonlat_to_mosaic(lat, lon):
    n = 2 ** z
    px = (lon + 180) / 360 * n * 256 - x0 * 256
    py = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n * 256 - y0 * 256
    return px, py

GRID = 640
lats = N - (N - S) * np.arange(GRID) / (GRID - 1)
lons = W + (E - W) * np.arange(GRID) / (GRID - 1)
n = 2 ** z
px = ((lons + 180) / 360 * n * 256 - x0 * 256).astype(int)
py = ((1 - np.arcsinh(np.tan(np.radians(lats))) / np.pi) / 2 * n * 256 - y0 * 256).astype(int)
px = np.clip(px, 0, mosaic.shape[1] - 1); py = np.clip(py, 0, mosaic.shape[0] - 1)
grid = np.rint(mosaic[np.ix_(py, px)]).astype(np.int16)  # row 0 = north edge
hm = {"region": "howe-sound-head", "bbox": BBOX, "grid": GRID,
      "encoding": "base64 Int16 little-endian metres, row-major, row 0 = north",
      "min": int(grid.min()), "max": int(grid.max()),
      "data": base64.b64encode(grid.astype("<i2").tobytes()).decode()}
Path("data/proof-heightmap.json").write_text(json.dumps(hm, separators=(",", ":")))
print("heightmap", GRID, "min", hm["min"], "max", hm["max"])
