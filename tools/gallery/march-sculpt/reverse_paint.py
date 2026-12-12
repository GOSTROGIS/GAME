"""Repaint the striped backs in the existing game atlas from the matching rear study."""

from pathlib import Path
import bpy
import numpy as np


def surface(mesh, size):
    # Interpolate bind-space positions at texel centres, including split UV seams.
    uv = (
        np.array([l.uv[:] for l in mesh.uv_layers.active.data]).reshape(-1, 3, 2) * size
        - 0.5
    )
    verts = np.array([v.co[:] for v in mesh.vertices])
    indices = np.array([l.vertex_index for l in mesh.loops]).reshape(-1, 3)
    lo = np.maximum(np.ceil(uv.min(1)).astype(int), 0)
    extent = np.maximum(0, np.minimum(np.floor(uv.max(1)).astype(int) + 1, size) - lo)
    n = extent.prod(1)
    face = np.repeat(np.arange(len(n)), n)
    index = np.arange(len(face)) - (n.cumsum() - n)[face]
    x, y = lo[face].T
    x += index % extent[face, 0]
    y += index // extent[face, 0]
    a, b, c = uv.transpose(1, 0, 2)
    u, v = (b - a).T
    s, t = (c - a).T
    det = u * t - v * s
    px = x - a[face, 0]
    py = y - a[face, 1]
    denom = np.where(abs(det) < 1e-9, np.nan, det)[face]
    r = (px * t[face] - py * s[face]) / denom
    q = (py * u[face] - px * v[face]) / denom
    ok = (r >= 0) & (q >= 0) & (r + q <= 1)
    w = np.stack((1 - r - q, r, q), 1)
    xyz = np.einsum("ij,ijk->ik", w[ok], verts[indices[face[ok]]])
    return y[ok], x[ok], xyz.T


def repaint(body, actor):
    atlas = bpy.data.images["Image_0"]
    size, h = atlas.size
    assert size == h
    iy, ix, (x, y, z) = surface(body.data, size)
    path = (
        Path(bpy.data.filepath).parent / "march-back-paintings" / (actor + "-rear.webp")
    )
    rear = bpy.data.images.load(str(path))

    def rgb(image):
        w, h = image.size
        data = np.empty(w * h * 4, np.float32)
        image.pixels.foreach_get(data)
        return data.reshape(h, w, 4)

    src = rgb(rear)

    def sample(u, v):
        h, w = src.shape[:2]
        return src[((1 - v) * h).astype(int), (u * w).astype(int), :3]

    def ramp(a):
        a = a.clip(0, 1)
        return a * a * (3 - 2 * a)

    # Sweep across the interior of the fur and cloth. Bend the grain down
    # the flanks so it continues around the volume without projecting scenery.
    if actor == "fence_runner":
        amount = ramp((y + 0.096) / 0.155) * ramp((z - 0.25) / 0.23)
        u = 0.415 + 0.153 * np.sin(5 * x + 2 * y + 2 * z)
        v = 0.413 - 0.187 * (z - 0.55) + 0.027 * np.sin(11 * x - 4 * y)
        color = sample(u, v) * 1.08
        tail = ramp((-0.29 - x) / 0.16) * ramp((0.11 - y) / 0.12)
        tu = 0.751 + 0.042 * np.sin(x * 18 + 4 * z) - 0.33 * (z - 0.44)
        tv = 0.515 - 0.303 * (z - 0.44) + 0.065 * np.sin(y * 18)
        color += tail[:, None] * (sample(tu, tv) - color)
        amount = np.maximum(amount, tail)
    elif actor == "rutted_ripper":
        amount = ramp((y + 0.082) / 0.185)
        u = 0.47 + 0.18 * np.sin(4.8 * x + 2 * y)
        v = 0.435 - 0.202 * (z - 0.46) + 0.031 * np.sin(8 * x - 3 * y)
        color = sample(u, v) * 0.87
    elif actor == "cinder_snout":
        flank = 0.733 * x + 0.68 * y
        depth = 0.733 * y - 0.68 * x
        amount = ramp((y + 0.17) / 0.28) * ramp((depth + 0.21) / 0.32)
        u = 0.565 - 0.159 * np.sin(5.6 * flank + 1.6 * depth)
        v = 0.464 - 0.249 * z + 0.023 * depth + 0.026 * np.sin(12 * flank + 4 * z)
        color = sample(u, v) * 0.85
    else:
        flank = 0.6 * x + 0.8 * y
        depth = 0.6 * y - 0.8 * x
        amount = ramp((y + 0.27) / 0.28) * ramp((depth + 0.31) / 0.32)
        # The hood leans over the shoulder, well forward of the torso.
        hood = (
            ramp((z - 1.06) / 0.15) * ramp((y + 0.38) / 0.20) * ramp((0.53 - x) / 0.19)
        )
        amount = np.maximum(amount, hood)
        u = 0.444 - 0.078 * np.sin(10 * flank + 3 * depth) + 0.05 * (z - 0.8)
        v = 0.75 - 0.375 * z + 0.05 * np.sin(8 * flank + 2 * depth)
        color = sample(u, v) * np.array([0.86, 0.96, 1.08])
    data = rgb(atlas)
    data[iy, ix, :3] += (color - data[iy, ix, :3]) * amount[:, None]
    # Two texels of bleed around every island keep the paint continuous at
    # bilinear edges. Never fill over another chart or the original face.
    filled = np.zeros((size, size), bool)
    filled[iy, ix] = True
    for _ in range(2):
        edge = np.pad(filled, 1)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            mask = edge[1 + dy : 1 + dy + h, 1 + dx : 1 + dx + size] & ~filled
            py, px = np.where(mask)
            data[py, px] = data[py + dy, px + dx]
            filled[py, px] = True
    atlas.pixels.foreach_set(data.ravel())
    atlas.update()
    atlas.pack()
    bpy.data.images.remove(rear)
