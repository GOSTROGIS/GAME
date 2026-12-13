"""Blender 4.3.2: rebuild two local fighters using the ac76753 rigged masters.
blender -b -P restore.py -- INPUT.glb OUTPUT.glb
The new sculpture uses Blender coordinates in the source skin's bind space.
Preserve the original GLB animation accessors verbatim (including 30 Hz takes).
"""

import bpy, bmesh, sys, json, hashlib, struct
import numpy as np
from mathutils import Vector
from math import sin, cos, pi, sqrt, exp
from pathlib import Path

source, target = map(Path, sys.argv[-2:])
raw = source.read_bytes()
digest = hashlib.sha256(raw).hexdigest()
crab = digest == "a9b58c0e679a8404736e470301bc154c16f5f84e9d62a44c8a8b6092415de650"
assert (
    crab or digest == "d60c985454ae700d96e46a17efd7589326458bfb0efcbb281d1238d9e51a5366"
)
assert source.resolve() != target.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
size = int.from_bytes(raw[12:16], "little")
doc = json.loads(raw[20 : 20 + size])
blob = bytearray(raw[28 + size :])
joints = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
components = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}


def read(idx):
    a = doc["accessors"][idx]
    view = doc["bufferViews"][a["bufferView"]]
    n = {"VEC3": 3, "VEC2": 2, "VEC4": 4, "SCALAR": 1}[a["type"]]
    assert "byteStride" not in view
    return np.frombuffer(
        blob,
        dtype=components[a["componentType"]],
        count=n * a["count"],
        offset=view.get("byteOffset", 0) + a.get("byteOffset", 0),
    ).reshape(-1, n)


def write(idx, values):
    dest = read(idx)
    dest[:] = values
    a = doc["accessors"][idx]
    if "min" in a:
        a.update(min=dest.min(axis=0).tolist(), max=dest.max(axis=0).tolist())


def append(values, typ=5126):
    vals = np.array(values, dtype=components[typ])
    if vals.ndim == 1:
        vals = vals[:, None]
    acc = {
        "type": {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4"}[vals.shape[1]],
        "componentType": typ,
        "bufferView": len(doc["bufferViews"]),
        "count": len(vals),
    }
    if vals.shape[1] == 3:
        acc.update(min=vals.min(0).tolist(), max=vals.max(0).tolist())
    doc["accessors"].append(acc)
    doc["bufferViews"].append(
        dict(buffer=0, byteOffset=len(blob), byteLength=vals.nbytes)
    )
    blob.extend(vals.tobytes())
    blob.extend(bytes(-len(blob) % 4))
    return len(doc["accessors"]) - 1


def exclude(p, mask):
    idx = p["indices"]
    tris = read(idx).reshape(-1, 3).copy()
    keep = tris[~mask[tris].any(axis=1)].reshape(-1)
    assert len(keep)
    read(idx)[: len(keep), 0] = keep
    doc["accessors"][idx].update(
        count=len(keep), max=[int(keep.max())], min=[int(keep.min())]
    )


batches = {}


def shape(mat, bone, pts, faces):
    verts, polys, groups = batches.setdefault(mat, ([], [], []))
    off = len(verts)
    verts.extend(pts)
    groups.extend([joints.index(bone)] * len(pts))
    polys.extend([tuple(off + i for i in face) for face in faces])


def rings(mat, bone, rows, caps=True):
    n = len(rows[0])
    verts = [v for row in rows for v in row]
    faces = []
    for i in range(len(rows) - 1):
        for j in range(n):
            a = i * n + j
            b = i * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    if caps:
        faces.extend(
            [tuple(reversed(range(n))), tuple(range(len(verts) - n, len(verts)))]
        )
    shape(mat, bone, verts, faces)


def pipe(mat, bone, path, r, n=10):
    points = list(map(Vector, path))
    rows = []
    prev = None
    for i, p in enumerate(points):
        w = (points[min(len(points) - 1, i + 1)] - points[max(0, i - 1)]).normalized()
        u = (
            w.orthogonal().normalized()
            if prev is None
            else (prev - w * prev.dot(w)).normalized()
        )
        prev = u
        v = w.cross(u)
        radius = r[i] if isinstance(r, list) else r
        rows.append(
            [
                p + float(radius) * (cos(2 * pi * j / n) * u + sin(2 * pi * j / n) * v)
                for j in range(n)
            ]
        )
    rings(mat, bone, rows)


def egg(mat, bone, center, scale, n=16):
    x, y, z = center
    rx, ry, rz = scale
    rows = []
    for i in range(n // 2 + 1):
        t = (i / (n // 2) - 0.5) * 3.139
        rows.append(
            [
                (x + rx * cos(t) * cos(a), y + ry * cos(t) * sin(a), z + rz * sin(t))
                for a in angles(n)
            ]
        )
    rings(mat, bone, rows)


def angles(n):
    return [2 * pi * j / n for j in range(n)]


def shade(name, rgb, metal=0, rough=0.52):
    return (name, rgb, metal, rough)


gold = shade("Fire gilt edges", (0.56, 0.29, 0.072), 0.76, 0.33)
bronze = shade("Blackened brass", (0.148, 0.063, 0.021), 0.72, 0.46)
slate = shade("Deep blue slate", (0.036, 0.024, 0.017), 0.06, 0.83)
iron = shade("Scaled iron", (0.036, 0.029, 0.024), 0.6)


def shell():
    bone = "thorax"
    for p in doc["meshes"][0]["primitives"]:
        attrs = p["attributes"]
        idx = attrs["POSITION"]
        pos = read(idx).copy()
        x, z, y = pos.T
        y = -y
        # Drop the high tip and curve its corners into the lower mantle.
        t = np.clip((x - 0.025) / 0.396, 0, 1)
        c = np.clip((z - 1.31) / 0.125, 0, 1) * (read(attrs["JOINTS_0"])[:, 0] == 0)
        z -= c * (0.235 * t * t + 0.082 * np.maximum(0, y - 0.56) ** 2 * 7)
        x -= c * t * t * 0.065
        write(idx, pos)
        ni = attrs["NORMAL"]
        norm = read(ni).copy()
        norm[:, 0] += c * 1.18 * t * norm[:, 1]
        norm /= np.maximum(1e-8, np.linalg.norm(norm, axis=1))[:, None]
        write(ni, norm)
    # An arched sill, a double hinge strap and three interleaving barrels.
    for j, y in enumerate([-0.165, 0.025, 0.215, 0.405, 0.595, 0.785]):
        # Shingles finish lower at the trailing edge. Each receives a rolled border.
        rows = []
        edge = []
        for i in range(17):
            t = i / 16
            a = 1.9 * t
            x = 0.03 + 0.286 * sin(a) - 0.04 * abs(y - 0.32)
            z = 1.55 - 0.323 * (1 - cos(a)) - 0.022 * abs(j - 2.5)
            width = 0.124 * (1 - 0.24 * t)
            rows.append(
                [
                    (
                        x + 0.042 * cos(b) * sin(a),
                        y + width * sin(b),
                        z + 0.042 * cos(b) * cos(a) + 0.009 * sin(2 * b + j),
                    )
                    for b in angles(20)
                ]
            )
            edge.append((x + 0.035 * sin(a), y + 0.053, z + 0.035 * cos(a)))
        rings(slate, bone, rows)
        pipe(bronze, bone, edge, 0.009, 7)
        for i in [8, 12, 15]:
            x, y1, z = edge[i]
            egg(bronze, bone, (x + 0.004, y1 - 0.061, z), (0.012, 0.014, 0.016))
        for i in range(14):
            x, y1, z = edge[12 + i % 4]
            egg(
                shade("Crustose lichen", (0.113, 0.083, 0.028)),
                bone,
                (
                    x + 0.005 - 0.006 * sin(i),
                    y1 - 0.02 - 0.073 * (0.5 + 0.5 * sin(23 * i + j)),
                    z + 0.017 * sin(5 * i),
                ),
                (0.006, 0.011, 0.009),
                8,
            )
    for y in [-0.095, 0.45]:
        x = 0.325
        z = 1.289
        pipe(iron, bone, [(x, y - 0.17, z), (x, y + 0.17, z)], 0.039, 20)
        for i in [-1, 0, 1]:
            d = y + i * 0.088
            pipe(bronze, bone, [(x, d - 0.042, z), (x, d + 0.042, z)], 0.058, 20)
            for s in [-1, 1]:
                pipe(
                    gold,
                    bone,
                    [(x, d + s * 0.032, z), (x, d + s * 0.038, z)],
                    0.059,
                    20,
                )
            if i:
                path = [
                    (0.338, d, 1.293),
                    (0.325, d, 1.36),
                    (0.277, d, 1.45),
                    (0.187, d, 1.537),
                    (0.088, d, 1.555),
                ]
            else:
                path = [
                    (0.351, d, 1.29),
                    (0.348, d, 1.222),
                    (0.32, d, 1.134),
                    (0.23, d, 1.073),
                ]
            pipe(iron, bone, path, [0.027] * (len(path) - 1) + [0.014], 12)
            for point in path[1:-1]:
                egg(
                    gold,
                    bone,
                    (point[0] + 0.027, d, point[2] + 0.011),
                    (0.013, 0.016, 0.015),
                )
        for s in [-1, 1]:
            egg(gold, bone, (x, y + s * 0.164, z), (0.046, 0.023, 0.046), 20)


def saint():
    # Retire the old cutout head and finger meshes. Keep the rig, plumage,
    # eyelike pearls, sleeve fringes, gilt lattice, mantle and train intact.
    for m in doc["meshes"]:
        p = m["primitives"][0]
        i = p["material"]
        a = p["attributes"]
        if i in [1, 6, 7]:
            q = read(a["JOINTS_0"])[:, 0]
            exclude(p, np.isin(q, {1: [4, 8, 13], 6: [8, 13], 7: [4]}[i]))
        if i == 3:
            # The front bands use the same painting as the cape underneath.
            # Resample the embroidered trim instead of the portrait's extended wrist.
            uv = read(a["TEXCOORD_0"]).copy()
            pos = read(a["POSITION"]).copy()
            lower = (pos[:, 1] < 1.925) & (abs(pos[:, 0]) < 0.375) & (pos[:, 2] > 0.02)
            uv[lower, 0] = 0.295 + 0.07 * np.sin(uv[lower, 0] * 9)
            uv[lower, 1] = 0.31 + 0.59 * uv[lower, 1]
            write(a["TEXCOORD_0"], uv)
        if i == 8:
            doc["materials"][8]["pbrMetallicRoughness"]["baseColorTexture"]["index"] = 6
            # Recut the front cloth from the hand-free part of the brocade.
            uv = read(a["TEXCOORD_0"]).copy()
            uv[:, 0] = 0.38 + 0.192 * (uv[:, 0] - 0.229) / 0.351
            uv[:, 1] = 0.30 + 0.605 * (uv[:, 1] - 0.25) / 0.68
            write(a["TEXCOORD_0"], uv)
    # Replace two mesh slots, retaining their nodes for the wardrobe.
    head = "head"
    pearl = shade("Votive porcelain", (0.57, 0.412, 0.327), 0.18, 0.54)
    skin = shade("Warm nacre", (0.52, 0.352, 0.261), 0.13, 0.55)
    lip = shade("Faded madder", (0.29, 0.117, 0.089), 0.05, 0.54)
    shadeLine = shade("Umber seam", (0.061, 0.022, 0.016), 0, 0.67)
    brow = shade("Censer ash", (0.128, 0.066, 0.035), 0.11, 0.68)
    boneIvory = shade("Ivory glaze", (0.88, 0.727, 0.49), 0.29, 0.27)
    hair = shade("Ash blond silk", (0.268, 0.176, 0.104), 0.25, 0.5)
    # Cross sections run from the point of the chin, through the mandible,
    # cheekbones and temples to the crown. The face is sculpted in relief.
    section = np.array(
        [
            [1.961, 0.004, -0.094, -0.085],
            [1.967, 0.035, -0.123, -0.055],
            [1.986, 0.066, -0.139, 0.005],
            [2.009, 0.088, -0.141, 0.053],
            [2.04, 0.106, -0.145, 0.081],
            [2.072, 0.118, -0.145, 0.097],
            [2.105, 0.123, -0.143, 0.109],
            [2.141, 0.123, -0.148, 0.113],
            [2.184, 0.119, -0.139, 0.11],
            [2.217, 0.104, -0.12, 0.096],
            [2.244, 0.081, -0.092, 0.077],
            [2.263, 0.055, -0.064, 0.053],
            [2.272, 0.017, -0.031, 0.019],
            [2.274, 0.002, -0.012, -0.008],
        ]
    )

    def outline(z):
        i = max(0, min(len(section) - 2, int(np.searchsorted(section[:, 0], z)) - 1))
        t = (z - section[i, 0]) / (section[i + 1, 0] - section[i, 0])
        a, b, c, d = (
            section[max(0, i - 1)],
            section[i],
            section[i + 1],
            section[min(i + 2, len(section) - 1)],
        )
        return (
            b
            + 0.5
            * t
            * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))
        )[1:]

    def relief(x, z):
        def bulge(w, h, rx, rz):
            return exp(-(((abs(x) - w) / rx) ** 2) - ((z - h) / rz) ** 2)

        return (
            0.015 * bulge(0.05, 2.115, 0.033, 0.021)
            - 0.011 * bulge(0.067, 2.078, 0.033, 0.025)
            - 0.010 * bulge(0.047, 2.14, 0.038, 0.018)
            - 0.019 * bulge(0, 2.10, 0.016, 0.046)
            - 0.030 * bulge(0, 2.067, 0.016, 0.016)
            - 0.012 * bulge(0.017, 2.061, 0.01, 0.008)
            - 0.006 * bulge(0, 2.032, 0.042, 0.019)
            + 0.004 * bulge(0, 2.01, 0.029, 0.007)
            - 0.003 * bulge(0.007, 2.048, 0.004, 0.011)
        )

    def front(x, z):
        w, lo, hi = outline(z)
        return float(
            (hi + lo) / 2
            - (hi - lo) / 2 * sqrt(max(0, 1 - (x / w) ** 2))
            + relief(x, z)
        )

    def point(x, y, z):
        return (0.01 + x, y, z)

    def trace(x, z, lift=0.001):
        return point(x, front(x, z) - lift, z)

    rows = []
    for z in np.linspace(1.961, 2.274, 105):
        width, f, b = outline(z)
        row = []
        for a in angles(144):
            x = width * sin(a)
            y = (
                (b + f) / 2
                - (b - f) / 2 * cos(a)
                + max(0, cos(a)) ** 0.5 * relief(x, z)
            )
            row.append(point(x, y, z))
        rows.append(row)
    rings(pearl, head, rows)
    # Closed, lifted lids, thin lashes, brow hairs, alar folds and lips.
    for s in [-1, 1]:
        for mat, dz, radius in [
            (skin, 0.002, 0.0038),
            (shadeLine, -0.0008, 0.00135),
            (gold, -0.003, 0.00068),
        ]:
            pts = []
            rs = []
            for t in np.linspace(0, 1, 29):
                x = s * (0.021 + 0.065 * t)
                z = 2.113 + 0.006 * t - 0.006 * sin(pi * t) + dz
                pts.append(trace(x, z, 0.002))
                rs.append(radius * (0.06 + 0.94 * sin(pi * t) ** 0.6))
            pipe(mat, head, pts, rs)
        for i in range(4):
            pts = []
            rs = []
            for t in np.linspace(0, 1, 22):
                x = s * (0.022 + 0.069 * t + i * 0.0009)
                z = 2.139 + 0.009 * sin(pi * t) - 0.002 * t + i * 0.0011
                pts.append(trace(x, z, 0.0013))
                rs.append((0.00115 - 0.00012 * i) * (0.13 + 0.87 * (1 - t**3)))
            pipe(brow, head, pts, rs, 6)
        pipe(
            shadeLine,
            head,
            [
                trace(s * (0.009 + 0.011 * t), 2.057 + 0.0017 * sin(t * pi), 0.001)
                for t in np.linspace(0, 1, 9)
            ],
            [0.0002, 0.0009, 0.0012, 0.0013, 0.0014, 0.0012, 0.001, 0.0006, 0.0002],
        )
        # Gold repairs continue across the temples and cheeks.
        line = [
            (0.088, 2.20),
            (0.078, 2.176),
            (0.085, 2.158),
            (0.077, 2.145),
            (0.088, 2.125),
            (0.083, 2.109),
            (0.071, 2.101),
            (0.075, 2.09),
            (0.061, 2.07),
            (0.06, 2.06),
            (0.052, 2.05),
        ]
        if s > 0:
            line = line[:6] + [(0.091, 2.099), (0.086, 2.09), (0.095, 2.072)]
        pipe(gold, head, [trace(s * x, z, 0.00145) for x, z in line], 0.00135, 7)
        for x, z in line[::3]:
            egg(boneIvory, head, trace(s * x, z, 0.0014), (0.0027,) * 3, 8)
        egg(skin, head, point(s * 0.119, -0.002, 2.079), (0.018, 0.018, 0.037))
        for i in range(4):
            egg(
                gold if i % 2 else boneIvory,
                head,
                point(0.121 * s, -0.022, 2.046 - i * 0.015),
                (0.006, 0.006, 0.008),
            )
        # Fine locks break the seam between the veil and the temple.
        for i in range(10):
            pts = [
                point(s * (x + 0.003 * i), y + 0.0028 * i, z + 0.001 * i)
                for x, y, z in [
                    (0.021, -0.074, 2.242),
                    (0.059, -0.09, 2.229),
                    (0.093, -0.088, 2.19),
                    (0.109, -0.072, 2.154),
                    (0.115, -0.058, 2.104),
                    (0.128, -0.05, 2.036),
                    (0.139, -0.071, 1.988),
                    (0.151, -0.057, 1.94),
                ]
            ]
            pipe(
                hair if i % 3 else bronze,
                head,
                pts,
                [0.004, 0.006, 0.007, 0.007, 0.006, 0.005, 0.004, 0.0005],
            )
    for layer in [-1, 0, 1]:
        pts = []
        rs = []
        for t in np.linspace(-1, 1, 41):
            x = 0.042 * t
            k = 1 - t * t
            z = (
                2.03
                + 0.0015 * t * t
                + layer
                * k
                * (
                    0.004 + 0.0025 * exp(-(((abs(t) - 0.27) / 0.17) ** 2))
                    if layer > 0
                    else 0.004
                )
            )
            pts.append(trace(x, z, 0.0015 + (0.005 if layer == 0 else 0.002) * k))
            rs.append(0.00035 + (0.001 if layer == 0 else 0.0046) * k)
        pipe(lip if layer else shadeLine, head, pts, rs, 12)
    # Gold hair net droops over the brow and follows the crown into the veil.
    for s in [-1, 1]:
        for strand in range(4):
            pts = []
            for t in np.linspace(0, 1, 30):
                x = s * (0.002 + 0.085 * t)
                z = 2.193 + 0.027 * sin(t * 1.96) + strand * 0.0042
                pts.append(trace(x, z, 0.003))
            pipe(gold if strand != 1 else bronze, head, pts, 0.00165, 8)
        for t in np.linspace(0.08, 0.96, 10):
            egg(
                boneIvory,
                head,
                trace(0.086 * s * t, 2.187 + 0.027 * sin(t * 1.96), 0.004),
                (0.0027, 0.0027, 0.0037),
                10,
            )
        for j in range(7):
            a = j * 0.005
            pipe(
                hair if j % 2 else bronze,
                head,
                [
                    point(s * x, y + a, z + a * 0.23)
                    for x, y, z in [
                        (0.002, -0.076, 2.244),
                        (0.022, -0.079, 2.248),
                        (0.055, -0.074, 2.244),
                        (0.083, -0.066, 2.233),
                        (0.104, -0.044, 2.209),
                        (0.129, -0.025, 2.165),
                        (0.133, -0.016, 2.103),
                    ]
                ],
                [0.003, 0.008, 0.009, 0.008, 0.01, 0.009, 0.002],
            )
    egg(gold, head, trace(0, 2.197, 0.004), (0.011, 0.006, 0.017))
    egg(boneIvory, head, trace(0, 2.196, 0.011), (0.006, 0.005, 0.01))
    # High fluted gorget with pierced gold hem and suspended beads.
    rows = []
    for t in np.linspace(0, 1, 13):
        row = []
        for a in angles(96):
            r = 0.093 + 0.073 * (1 - t) ** 2 + 0.006 * cos(16 * a)
            row.append(
                (0.007 + r * sin(a), -r * cos(a), 1.756 + t * (0.228 - 0.045 * cos(a)))
            )
        rows.append(row)
    rings(bronze, "neck", rows, False)
    for i in [3, 10, 12]:
        pipe(gold, "neck", rows[i] + rows[i][:1], 0.004)
    for i in range(0, 96, 6):
        pipe(gold, "neck", [row[i] for row in rows[2:]], 0.0027)
        egg(boneIvory, "neck", rows[8][i], (0.007, 0.007, 0.013))
    # An open, upturned palm. Thumb opposes four tapered, unequal fingers.
    for s, bone in [(1, "hand.L"), (-1, "hand.R")]:

        def palm(x, y, z):
            return (
                s * (0.59 + x * 0.87 + y * 0.49),
                -0.317 + x * 0.49 - y * 0.87,
                1.322 + z,
            )

        rows = []
        for y, w, h in [
            (-0.023, 0.023, 0.021),
            (0.015, 0.034, 0.025),
            (0.06, 0.049, 0.024),
            (0.104, 0.047, 0.019),
            (0.122, 0.042, 0.012),
            (0.128, 0.017, 0.005),
        ]:
            rows.append(
                [
                    palm(w * cos(a), y, h * sin(a) - 0.01 * sin(18 * y))
                    for a in angles(24)
                ]
            )
        rings(pearl, bone, rows)
        for j in range(4):
            x = (j - 1.5) * 0.023
            length = [0.101, 0.116, 0.104, 0.082][j]
            pts = []
            rs = []
            for i, (t, h, r) in enumerate(
                [
                    (0, -0.009, 0.012),
                    (0.24, -0.006, 0.011),
                    (0.51, 0.003, 0.0098),
                    (0.78, 0.017, 0.0088),
                    (0.94, 0.026, 0.007),
                    (1, 0.028, 0.003),
                ]
            ):
                pts.append(
                    palm(
                        x * (1 + t * 0.91),
                        0.106 + length * t,
                        h + 0.009 * (j - 1) ** 2 * t,
                    )
                )
                rs.append(r)
            pipe(pearl, bone, pts, rs, 14)
            egg(boneIvory, bone, pts[-2], (0.006, 0.007, 0.006), 10)
            if j == 2:
                egg(gold, bone, pts[1], (0.012, 0.012, 0.011))
        pipe(
            pearl,
            bone,
            [
                palm(*v)
                for v in [
                    (-0.02, 0.036, 0),
                    (-0.05, 0.062, 0.004),
                    (-0.069, 0.093, 0.013),
                    (-0.079, 0.116, 0.029),
                    (-0.082, 0.123, 0.033),
                ]
            ],
            [0.021, 0.018, 0.014, 0.011, 0.004],
            14,
        )

    # A narrow broidered orphrey follows the centre fold, which belongs
    # entirely to the hips on this rig. Twenty knots for the hospice ward.
    def drape(z):
        return -float(
            np.interp(
                z,
                [0.05, 0.26, 0.53, 0.85, 1.28, 1.58, 1.88],
                [0.313, 0.28, 0.257, 0.236, 0.245, 0.239, 0.169],
            )
        )

    def width(z):
        return 0.055 + 0.028 * (1 - z / 2)

    def silk(t, z):
        return (width(z) * t, drape(z) - 0.005 * cos(t * 5) + 0.004 * sin(7 * z), z)

    rows = []
    for z in np.linspace(0.115, 1.84, 80):
        rows.append(
            [
                (
                    x,
                    y + 0.009 * cos(a),
                    zz - 0.085 * (1 - abs(sin(a))) * max(0, 1 - (z - 0.115) * 6),
                )
                for a in angles(32)
                for x, y, zz in [silk(sin(a), z)]
            ]
        )
    rings(shade("Oxheart velvet", (0.109, 0.025, 0.017), 0.07, 0.72), "hips", rows)
    for side in (-1, 1):
        for t in [0.8, 0.95]:
            pipe(
                gold,
                "hips",
                [
                    (x, y - 0.01, z)
                    for z in np.linspace(0.094, 1.84, 40)
                    for x, y, _ in [silk(side * t, z)]
                ],
                0.0035,
                7,
            )
        pipe(
            gold,
            "hips",
            [
                (side * 0.032 * sin(t * pi * 20), drape(z) - 0.019, z)
                for t in np.linspace(0, 1, 241)
                for z in [0.115 + 1.69 * t]
            ],
            0.003,
            6,
        )
    for i in range(20):
        z = 0.115 + 1.69 * (i + 0.5) / 20
        egg(
            boneIvory if i % 4 == 3 else gold,
            "hips",
            (0, drape(z) - 0.019, z),
            (0.009, 0.007, 0.017),
            10,
        )
    # Lobed clasp below the neck with a single pearl in its setting.
    for i in angles(12):
        egg(
            gold,
            "hips",
            (0.041 * cos(i), -0.206, 1.81 + 0.041 * sin(i)),
            (0.014, 0.01, 0.014),
            12,
        )
    egg(bronze, "hips", (0, -0.192, 1.81), (0.06, 0.024, 0.06), 24)
    egg(boneIvory, "hips", (0, -0.222, 1.81), (0.035, 0.022, 0.035), 24)


def finish():
    # Use Blender to weld the new component surfaces, orient normals and triangulate.
    for (name, rgb, metal, rough), (pts, polys, groups) in batches.items():
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(pts, [], polys)
        mesh.update()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        assert len(mesh.vertices) == len(groups)

        def y_up(v):
            return v.x, v.z, -v.y

        mat = len(doc["materials"])
        doc["materials"].append(
            dict(
                name=name,
                pbrMetallicRoughness=dict(
                    baseColorFactor=[*rgb, 1],
                    metallicFactor=metal,
                    roughnessFactor=rough,
                ),
            )
        )
        attrs = dict(
            POSITION=append([y_up(v.co) for v in mesh.vertices]),
            NORMAL=append([y_up(v.normal) for v in mesh.vertices]),
            JOINTS_0=append([(i, 0, 0, 0) for i in groups], 5121),
            WEIGHTS_0=append([(1, 0, 0, 0)] * len(groups)),
        )
        index = append(
            [v for f in mesh.polygons for v in f.vertices],
            5123 if len(groups) < 65536 else 5125,
        )
        prim = dict(attributes=attrs, indices=index, material=mat)
        if not crab and name in ["Votive porcelain", "Warm nacre"]:
            doc["meshes"][11 if name == "Votive porcelain" else 5]["primitives"] = [
                prim
            ]
        else:
            doc["meshes"][0]["primitives"].append(prim)
    doc["buffers"][0]["byteLength"] = len(blob)
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    # An imported 30 Hz action can be quantised by a full scene re-export.
    # Require the exact source samplers, skeleton and inverse bind matrices.
    original = json.loads(raw[20 : 20 + size])
    for key in ("nodes", "skins", "animations"):
        assert doc[key] == original[key], key
    retained = {skin["inverseBindMatrices"] for skin in doc["skins"]}
    for action in doc["animations"]:
        for sampler in action["samplers"]:
            retained.update((sampler["input"], sampler["output"]))
    for idx in retained:
        acc = doc["accessors"][idx]
        assert acc == original["accessors"][idx]
        view = doc["bufferViews"][acc["bufferView"]]
        assert view == original["bufferViews"][acc["bufferView"]]
        start = view.get("byteOffset", 0)
        end = start + view["byteLength"]
        assert blob[start:end] == raw[28 + size + start : 28 + size + end], idx
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_bytes(
        struct.pack(
            "<4sIII4s", b"glTF", 2, len(text) + len(blob) + 28, len(text), b"JSON"
        )
        + text
        + struct.pack("<I4s", len(blob), b"BIN\x00")
        + blob
    )


if crab:
    shell()
else:
    saint()
finish()
