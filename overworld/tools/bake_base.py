#!/usr/bin/env python3
"""Base terrain for the unified map: low-res real elevation covering the
whole march (all planned faction homes), so region patches sit in one
continuous landmass instead of floating in void. Terrarium z7."""
import base64, io, json, math, pathlib
import numpy as np, requests
from PIL import Image
S, W, N, E = 36.0, -153.0, 65.0, -111.0
GRID = 768
z = 7; n = 2 ** z
UA = {"User-Agent": "GAME-OVERWORLD base baker (github.com/GOSTROGIS/GAME-OVERWORLD)"}
CACHE = pathlib.Path.home() / "workspace/game-overworld-research/base-cache"; CACHE.mkdir(parents=True, exist_ok=True)
def tile_xy(lat, lon):
    return int((lon + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
x0, y1 = tile_xy(S, W); x1, y0 = tile_xy(N, E)
print("tiles", x0, x1, y0, y1, (x1-x0+1)*(y1-y0+1))
mosaic = np.zeros(((y1-y0+1)*256, (x1-x0+1)*256), dtype=np.float32)
for ty in range(y0, y1+1):
    for tx in range(x0, x1+1):
        cache = CACHE / f"terr-{z}-{tx}-{ty}.png"
        if not cache.exists():
            r = requests.get(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{tx}/{ty}.png", headers=UA, timeout=60)
            if r.status_code == 200: cache.write_bytes(r.content)
            else:
                print("missing", tx, ty, r.status_code)
                Image.new("RGB", (256,256), (128,0,0)).save(cache)
        img = np.asarray(Image.open(io.BytesIO(cache.read_bytes())).convert("RGB"), dtype=np.float32)
        mosaic[(ty-y0)*256:(ty-y0+1)*256, (tx-x0)*256:(tx-x0+1)*256] = img[:,:,0]*256 + img[:,:,1] + img[:,:,2]/256 - 32768
lats = N - (N-S)*np.arange(GRID)/(GRID-1); lons = W + (E-W)*np.arange(GRID)/(GRID-1)
px = np.clip(((lons+180)/360*n*256 - x0*256).astype(int), 0, mosaic.shape[1]-1)
py = np.clip(((1-np.arcsinh(np.tan(np.radians(lats)))/np.pi)/2*n*256 - y0*256).astype(int), 0, mosaic.shape[0]-1)
grid = np.clip(np.rint(mosaic[np.ix_(py, px)]), -12, 6000).astype(np.int16)
out = {"bbox": [S,W,N,E], "grid": GRID, "min": int(grid.min()), "max": int(grid.max()),
       "source": "AWS Terrain Tiles (terrarium z7): Mapzen/Tilezen via AWS Open Data; CDEM (c) NRCan OGL-Canada, USGS 3DEP/GMTED2010/SRTM, NOAA ETOPO1",
       "data": base64.b64encode(grid.tobytes()).decode()}
pathlib.Path("data/base-heightmap.json").write_text(json.dumps(out))
print("base", GRID, out["min"], out["max"])
