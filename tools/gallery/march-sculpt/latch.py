"""Mavis Latch. Two portraits, linked doors and the keys of the house.
Run from restored/mavis_latch.blend with -- output.glb.
"""

from pathlib import Path
import sys, bpy, bmesh, json, random
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, X, Y, Z, V, Q
from portrait import finish, material, portrait
from measured import uv

folder = Path(bpy.data.filepath).parent
assert Path(bpy.data.filepath).stem == "mavis_latch"
o = bpy.data.objects["Painted hinged shutter"]
rig = o.find_armature()
brush = portrait(rig)
m = o.data
assert len(m.vertices) == 34446
painting = m.materials[0]
# Keep the painted bones of the doors, the measured hands, layered robe and keys.
topology = [
    tuple(i - 622 for i in p.vertices)
    for p in m.polygons
    if min(p.vertices) >= 622 and max(p.vertices) < 1090
]
assert len(topology) == 898
bpy.data.objects.remove(bpy.data.objects["geometry_0"], do_unlink=True)
bm = bmesh.new()
bm.from_mesh(m)
layer = bm.verts.layers.deform.active
retire = []
for v in bm.verts:
    role = o.vertex_groups[max(v[layer].keys(), key=v[layer].get)].name
    if role.split(".")[0] in (
        "Head",
        "Inner face",
        "Hand",
        "Thumb",
        "Index",
        "Middle",
        "Ring",
        "Little",
        "Arm",
        "Forearm",
    ):
        retire.append(v)
    elif v.co.z < 0.38:
        v.co.z += 0.112 * (1 - v.co.z / 0.38)
        if role.startswith("Skirt fold") and v.co.y < 0:
            # Give the upper boot room inside the skirt.
            v.co.y -= (
                0.106
                * min(1, -v.co.y / 0.103)
                * max(0, min(1, (0.38 - v.co.z) / 0.156))
            )
    if role == "Spine" and abs(v.co.x - 0.042) > 0.18 and v.co.y < 0:
        v.co.y += (
            0.088 * max(0, 1 - abs(v.co.z - 0.954) / 0.241) * min(1, -v.co.y / 0.09)
        )
bmesh.ops.delete(bm, geom=retire, context="VERTS")
bm.to_mesh(m)
bm.free()
# The old static projection included a second ring of keys and ground light
# on the lowest hem. Sample adjacent woven panels on the moving folds.
tex = m.uv_layers.active.data
for f in m.polygons:
    if f.material_index != 0:
        continue
    idx = m.loops[f.loop_start].vertex_index
    if not o.vertex_groups[m.vertices[idx].groups[0].group].name.startswith("Skirt"):
        continue
    values = [tex[i].uv.copy() for i in f.loop_indices]
    u, v = sum(values, V((0, 0))) / len(values)
    px, py = 627 * u, 627 * (1 - v)
    for i, uv0 in zip(f.loop_indices, values):
        x, y = 627 * uv0.x, 627 * (1 - uv0.y)
        if 246 < px < 321 and 281 < py < 452:
            tex[i].uv = (
                (321 + (x - 246) * 0.53) / 627,
                1 - (358 + (y - 281) * 0.49) / 627,
            )
        elif py > 537:
            tex[i].uv = (
                (338 + (x - 342) * 0.56) / 627,
                1 - (493 + (y - 537) * 0.36) / 627,
            )
brass = material("Tarnished latch", (0.26, 0.117, 0.042))
cord = material("Worn cord", (0.104, 0.05, 0.028))
dark = material("Shadow linen", (0.037, 0.015, 0.012))
wine = material("Ox blood", (0.137, 0.028, 0.019))
lid = material("Creased lid", (0.165, 0.083, 0.058))
ink = material("Lash", (0.018, 0.007, 0.005))
milk = material("Moonstone", (0.356, 0.278, 0.224))
haze = material("Smoke grey iris", (0.102, 0.079, 0.059))
rose = material("Waterline", (0.301, 0.159, 0.121))
light = material("Lantern glint", (0.82, 0.713, 0.513))
leather = material("Hide", (0.052, 0.029, 0.016))
shadow = material("Underside", (0.018, 0.011, 0.008))
hair = [
    material(f"Ashen hair {i}", tuple(r * d for d in (0.079, 0.045, 0.027)))
    for i, r in enumerate([0.26, 0.57, 0.86, 1.3, 2.3])
]
rng = random.Random(761)


def line(name, fn, r, mat, n=18):
    # Four sides suffice for a flyaway in the yard. Larger curves keep the
    # full silhouette and use a parallel transported frame along the strand.
    radius = r if callable(r) else lambda t: r
    width = radius(0.5)
    if width >= 0.006:
        brush.tube(name, fn, radius, mat, n)
        return
    sides = 4 if width < 0.0022 else 6
    n = max(5, round(n * 0.82))
    frames = []
    for j in range(n + 1):
        t = j / n
        tangent = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        a = (
            tangent.orthogonal().normalized()
            if j == 0
            else prev.rotation_difference(tangent) @ a
        )
        frames.append((a, a.cross(tangent)))
        prev = tangent

    def strand(u, v):
        a, b = frames[round(u * n)]
        return fn(u) + radius(u) * (a * cos(tau * v) + b * sin(tau * v))

    brush.grid(name, strand, n, sides, mat)


def oval(a, w, d):
    return X * (w * sin(a)) - Y * (d * cos(a))


def bead(pos, w, d, h, mat, n=12):
    brush.grid(
        "Inlay",
        lambda u, v: pos + oval(tau * u, w, d) * sin(pi * v) - Z * h * cos(pi * v),
        n,
        5 if n <= 12 else 8,
        mat,
    )


def painted(name, shape, n, k, coords):
    obj = brush.grid(name, shape, n, k, painting)
    uv(
        obj,
        lambda i: (lambda x, y: (x / 627, 1 - y / 627))(
            *coords((i % (n + 1)) / n, (i // (n + 1)) / k)
        ),
    )
    return obj


# Remove the foreshortening of the face in the painting before posing it
# against the high collar. The eyes roll back under the lids on the upper face.
lm = json.loads(
    (folder / "march-source-final/mavis_latch/face-landmarks.json").read_text()
)[:468]
mid = (V(lm[33]) + V(lm[263])) * 0.5
rim = [
    10,
    338,
    297,
    332,
    284,
    251,
    389,
    356,
    454,
    323,
    361,
    288,
    397,
    365,
    379,
    378,
    400,
    377,
    152,
    148,
    176,
    149,
    150,
    136,
    172,
    58,
    132,
    93,
    234,
    127,
    162,
    21,
    54,
    103,
    67,
    109,
    10,
]


def mask(inner):
    brush.bone = "Inner face" if inner else "Head"
    origin = V((0.091, -0.147, 1.016) if inner else (0.069, -0.072, 1.391))
    rot = Q(Z, 0.01 if inner else 0.067) @ Q(X, -0.015 if inner else -0.40)
    scale = 0.72 if inner else 1.0

    def local(x, y, z):
        return origin + rot @ V((x, y, z)) * scale

    pts = []
    coords = []
    for i, (u, v, d) in enumerate(lm):
        a, b, c = [(q - w) * 1.79 for q, w in zip((u, v, d), mid)]
        x = 0.994 * a + 0.108 * b
        y = 0.807 * (c + 0.049 * x) + 0.59 * (0.994 * b - 0.108 * a)
        z = 0.59 * (c + 0.049 * x) - 0.807 * (0.994 * b - 0.108 * a)
        # Recover a tapered jaw beneath the drawn cheekbones.
        x -= 0.008 * max(0, 1 - abs(x) / 0.069)
        x *= 1 - 0.19 * min(1, max(0, (-z - 0.044) / 0.047))
        if z > 0:
            z *= 1.31
        if inner:
            # Keep both shutters outside the child's UVs, especially across the near cheek.
            px = 375.2 + x * 222
            py = 198.1 - z * 207
            bound = max(0, min(1, (py - 198) / 8))
            if px < 374 and py > 194:
                # The near cheek is hidden by a slat in the art. Wrap the far cheek
                # over that side, leaving the lip colour centred.
                px += min(1, (py - 194) / 4) * max(0, 374 - px) * 1.94
            if 196.9 < py < 200.5 and px < 370:
                px = max(px, 369)
            px = max(358, min(388 - 4.0 * bound, px))
            coords.append((px / 627, 1 - py / 627))
            y *= 0.8
        else:
            coords.append((u, 1 - v))
        pts.append(local(x, y, z))
    mesh = bpy.data.meshes.new("Householder portrait")
    mesh.from_pydata(pts, [], topology)
    mesh.materials.append(painting)
    uvobj = bpy.data.objects.new(
        "Recess portrait" if inner else "Keeper portrait", mesh
    )
    bpy.context.collection.objects.link(uvobj)
    uvobj.parent = rig
    uvobj.vertex_groups.new(name=brush.bone).add(list(range(468)), 1, "REPLACE")
    uvobj.modifiers.new("Follow", "ARMATURE").object = rig
    for poly in mesh.polygons:
        poly.use_smooth = True
    uv(uvobj, lambda i: coords[i])
    if inner:
        layer = mesh.uv_layers.active.data
        for f in mesh.polygons:
            samples = [layer[i].uv.copy() for i in f.loop_indices]
            if (
                min(p.x * 627 for p in samples) < 370
                and min(p.y * 627 for p in samples) < 434
            ):
                for i, q in zip(f.loop_indices, samples):
                    layer[i].uv.x = (
                        381 + max(-2, min(3, (q.x * 627 - 369) * 0.24))
                    ) / 627

    # Turn the profile into the jaw, with a deeper nape behind the ears.
    def back(t, v):
        p = pts[rim[round(36 * t)]]
        a = t * tau
        return (
            p.lerp(local(0.061 * sin(a), 0.092, -0.023 + 0.063 * cos(a)), v)
            + rot @ V((0.01 * sin(a), 0, 0.009 * cos(a))) * sin(pi * v) * scale
        )

    brush.grid("Underside of chin", back, 36, 12, lid)
    bead(local(0, 0.091, -0.025), 0.059 * scale, 0.042 * scale, 0.06 * scale, hair[0])
    for side, (first, end) in [(-1, (33, 133)), (1, (362, 263))]:
        l, r = pts[first], pts[end]
        up = rot @ Z
        fw = rot @ (-Y)

        def eye(t, v):
            return l.lerp(r, t) + scale * sin(pi * t) * (
                fw * (0.0065 - 0.0021 * v * v) + up * (0.00135 + 0.00465 * v)
            )

        brush.grid("Clouded eye", lambda u, v: eye(u, 2 * v - 1), 24, 8, milk)
        # She looks towards the sky. The little householder looks through the
        # shutters. Crop each iris against the upper and lower lids.
        gx = 0.5 - 0.023 * side + (0.012 if inner else 0.036)
        gz = 0.24 if inner else 0.635
        for radius, depth, mat in (
            (0.244, 0.00032, ink),
            (0.208, 0.0005, haze),
            (0.12, 0.0007, ink),
        ):

            def iris(u, v):
                x = gx + v * radius * cos(tau * u)
                h = gz + v * radius * 5.2 * sin(tau * u) / max(0.1, sin(pi * x))
                return eye(x, max(-0.96, min(0.92, h))) + fw * depth * scale

            brush.grid("Iris", iris, 24, 6, mat)
        bead(
            eye(gx - 0.084, gz + 0.079) + fw * 0.0011,
            0.00092 * scale,
            0.00088 * scale,
            0.00083 * scale,
            light,
            8,
        )
        for sign in (-1, 1):
            line(
                "Orbital rim",
                lambda u: eye(u, sign)
                + up * (sign * 0.00062 * scale)
                + fw * 0.00069 * scale,
                lambda t: scale * (0.00031 + 0.00155 * sin(pi * t)),
                lid,
            )
            line(
                "Lid fold",
                lambda u: eye(u, sign)
                + up * (sign * 0.00342 * scale) * sin(pi * u)
                - fw * 0.00037,
                lambda u: scale * (0.00013 + 0.0004 * sin(pi * u)),
                cord,
            )
        line(
            "Lash edge",
            lambda u: eye(u, 1) + fw * 0.00197 * scale,
            lambda u: scale * (0.00015 + 0.00072 * sin(pi * u)),
            ink,
        )
        line(
            "Lower rim",
            lambda u: eye(u, -1) + fw * 0.0018 * scale,
            lambda u: scale * (0.00011 + 0.00044 * sin(pi * u)),
            rose,
        )
        indices = [70, 63, 105, 66, 107] if side < 0 else [336, 296, 334, 293, 300]

        def eyebrow(u):
            u = 0.08 + 0.84 * u if inner else u
            i = min(3, int(4 * u))
            return (
                pts[indices[i]].lerp(pts[indices[i + 1]], 4 * u - i)
                + fw * (-0.00034 if inner else 0.00048)
                + up * (-0.002 if inner else 0.00037)
            )

        line(
            "Raised brow",
            eyebrow,
            lambda u: (0.00012 + (0.00091 if inner else 0.00127) * sin(pi * u) ** 0.52)
            * scale,
            hair[1],
            20,
        )
    # Shadow of the parted lips sits inside the measured corners.
    ids = [61, 78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 291]

    def lip(t):
        i = min(11, int(12 * t))
        return pts[ids[i]].lerp(pts[ids[i + 1]], 12 * t - i) - rot @ Y * (
            0.00067 * scale
        )

    line("Mouth", lip, lambda t: scale * (0.00017 + 0.0009 * sin(pi * t)), dark, 24)

    # Loosen the centre part into waves over the ears. The twists taper into
    # a knot below the cap line, leaving the forehead clear.
    def dome(t, v):
        a = t * tau
        b = v * (1.68 - 0.67 * cos(a) + 0.028 * cos(4 * a))
        return local(
            0.081 * sin(a) * sin(b),
            0.063 - (0.094 + 0.010 * cos(a)) * cos(a) * sin(b),
            -0.009 + 0.103 * cos(b),
        )

    brush.grid("Crown", dome, 60, 20, hair[0])
    for side in (-1, 1):
        for i in range(17 if inner else 30):
            phase = rng.uniform(0, tau)
            rise = rng.uniform(0.064, 0.126)

            def wave(t):
                f = i / (16 if inner else 29)
                theta = side * (
                    f * 0.42 + 0.24 * t + 0.016 * sin(8 * t + phase) * sin(pi * t)
                )
                return (
                    dome(theta, 0.12 + 0.85 * t)
                    + rot @ Z * (0.003 * sin(11 * t + phase) * (0.94 + rise)) * scale
                )

            line(
                "Parted locks",
                wave,
                lambda t: scale * (0.001 + 0.004 * sin(pi * t) ** 0.63),
                hair[rng.choice([0, 1, 1, 2, 3])],
                16,
            )
            if i % 3 == 1 and not inner:
                line(
                    "Silver thread",
                    lambda t: wave(t) + rot @ Z * 0.004,
                    lambda t: 0.00066 * sin(pi * t) + 0.0001,
                    hair[4],
                    18,
                )
        # The widow's peak splits over the brow and continues down to the ear.
        for j in range(12):
            h = j / 11
            phi = rng.uniform(0, tau)

            def part(t):
                a = t * (1.21 + 0.36 * h)
                r = 0.005 * sin(8 * t + phi)
                return local(
                    side * (0.076 + r) * sin(a),
                    0.058 - (0.080 + 0.004 * cos(phi)) * cos(a) + 0.028 * h * (1 - t),
                    0.044 + 0.039 * h - 0.072 * t**2 + 0.003 * sin(12 * t + phi),
                )

            line(
                "Centre part",
                part,
                lambda t: scale * (0.00032 + 0.0045 * sin(pi * t) ** 0.53),
                hair[1 + j % 3],
                20,
            )
            if not inner:
                for f in range(2):
                    line(
                        "Split fibre",
                        lambda t: part(t)
                        + rot
                        @ V(
                            (
                                side * 0.004 * sin(8 * t + f),
                                -0.0045 - 0.004 * t,
                                0.0024 * cos(6 * t + f) + 0.002 * f,
                            )
                        ),
                        lambda t: 0.00012 + 0.00079 * sin(pi * t),
                        hair[rng.choice([0, 1, 3, 4])],
                        17,
                    )
            if j % 2 == 0:
                line(
                    "Lantern edge",
                    lambda t: part(t) - rot @ Y * 0.003 * scale,
                    lambda u: 0.00017 + 0.00065 * sin(pi * u),
                    hair[4],
                    20,
                )
        for j in range(6 if inner else 13):
            phase = rng.uniform(0, tau)
            phi = 1.04 + j * 0.074

            def strand(t):
                theta = side * (phi + 0.094 * sin(8 * t + phase))
                w = 0.073 + 0.006 * sin(10 * t + phase)
                return local(
                    w * sin(theta),
                    0.055 - w * cos(theta) + 0.052 * t * t,
                    0.051 - 0.162 * t,
                )

            if not inner:
                line(
                    "Flyaway",
                    lambda t: strand(t)
                    + rot
                    @ V(
                        (
                            side * 0.005 * cos(15 * t + phi),
                            -0.008 - 0.008 * sin(13 * t + phi),
                            0.005 * sin(18 * t + phi),
                        )
                    ),
                    lambda t: 0.00012 + 0.00074 * sin(pi * t),
                    hair[1 + j % 4],
                    24,
                )
            line(
                "Stray curl",
                strand,
                lambda t: scale
                * (0.00023 + 0.00365 * (1 - t**3) * sin(pi * t) ** 0.45),
                hair[rng.choice([0, 1, 2, 3, 4])],
                20,
            )


mask(False)
mask(True)
# Nape, knot and gathered wool. Keep the throat visible in the lifted pose.
brush.bone = "Head"
painted(
    "Throat",
    lambda u, v: V((0.066, 0.004 - 0.012 * v, 1.155 + 0.208 * v))
    + oval(tau * u, 0.055 + 0.004 * sin(12 * u * pi), 0.051),
    40,
    12,
    lambda u, v: (365 + 5 * sin(tau * u), 107 - 35 * v),
)
bead(V((0.063, 0.081, 1.356)), 0.049, 0.044, 0.042, hair[0], 24)
for k in range(24):
    a = tau * k / 24
    line(
        "Back knot",
        lambda t: V((0.063, 0.067, 1.352))
        + V(
            (
                0.048 * sin(a + 2.1 * t) + 0.006 * sin(t * 12 + k),
                0.051 * sin(pi * t) + 0.006 * cos(a + 4 * t),
                0.039 * cos(a + 2.1 * t),
            )
        ),
        lambda t: 0.002 + 0.007 * sin(pi * t),
        hair[1 + k % 3],
        16,
    )
for j in range(17):
    phase = j * 0.897
    line(
        "Loose knot",
        lambda t: V(
            (
                0.063 + 0.032 * sin(phase + 6 * t),
                0.109 + 0.016 * sin(pi * t),
                1.353 + 0.029 * cos(phase + 4 * t),
            )
        ),
        lambda t: 0.001 + 0.0038 * sin(pi * t),
        hair[1 + j % 3],
        16,
    )
for k in range(8):
    a = k * 0.79
    line(
        "Nape tendril",
        lambda t: V(
            (
                0.061 + 0.047 * cos(a + 1.2 * t) + 0.007 * sin(16 * t + a),
                0.096 + 0.014 * sin(a + 4 * t),
                1.355 - 0.147 * t,
            )
        ),
        lambda t: 0.0028 * (1 - t) + 0.00028,
        hair[1 + k % 4],
        25,
    )
brush.bone = "Spine"
for k in range(2):
    line(
        "Collar lining",
        lambda t: V(
            (
                0.064,
                0.008,
                1.255 - k * 0.013 + 0.011 * sin(6 * pi * t) - 0.011 * cos(tau * t),
            )
        )
        + oval(tau * t, 0.093 + 0.017 * k, 0.085 + 0.012 * k),
        0.013,
        wine,
        52,
    )
bead(V((0.064, 0.006, 1.229)), 0.129, 0.113, 0.047, wine, 28)
for j in range(4):

    def fold(t, v):
        a, b = t * tau, v * tau
        r = 0.164 - 0.017 * j + 0.024 * cos(b) + 0.005 * sin(7 * a + j)
        return V(
            (
                0.062,
                0.015,
                1.191
                + 0.018 * j
                + 0.021 * sin(b)
                + 0.025 * sin(a + j * 0.84)
                - 0.022 * cos(a),
            )
        ) + oval(a, r, 0.92 * r)

    painted(
        "Frayed mantle",
        fold,
        88,
        14,
        lambda u, v: (302 + 53 * sin(tau * u), 102 + j * 5 + 4 * cos(tau * v)),
    )
    line("Turned seam", lambda t: fold(t, 0.145), 0.0025, wine, 80)
for j in range(2):
    line(
        "Scarf pin",
        lambda t: V(
            (
                0.068 + 0.021 * cos(tau * t),
                -0.162 + 0.004 * j,
                1.184 + 0.023 * sin(tau * t),
            )
        ),
        0.0032,
        brass if j == 0 else cord,
        20,
    )
bead(V((0.068, -0.161, 1.184)), 0.012, 0.008, 0.016, wine)


# Ragged oversleeves bridge the shoulder and forearm. The inner wrist and
# heel of the hand follow the door arcs, closing the gap during the reveal.
def bridge(obj, n, k, other, start=0.0, end=1.0):
    group = obj.vertex_groups.new(name=other)
    for v in obj.data.vertices:
        f = max(0, min(1, ((v.index // (n + 1)) / k - start) / (end - start)))
        group.add([v.index], f, "REPLACE")
        obj.vertex_groups[brush.bone].add([v.index], 1 - f, "REPLACE")
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()


def rail(t, keys):
    p = max(0, min(1, t)) * (len(keys) - 1)
    i = min(len(keys) - 2, int(p))
    return keys[i].lerp(keys[i + 1], p - i)


def pull_at(s, t):
    return V(
        (
            (-0.146 if s < 0 else 0.324) - s * 0.021 * cos(tau * t),
            -0.212 + 0.105 * abs(2 * t - 1) ** 5,
            0.894 + 0.192 * t,
        )
    )


nails = material("Nail crescent", (0.26, 0.142, 0.114))
for s in (-1, 1):
    k = str(s)
    a = V((-0.292, -0.137, 0.971) if s < 0 else (0.396, -0.134, 0.969))
    wrist = rig.data.bones["Hand." + k].head_local.copy()
    elbow = a + V((0.022 * s, 0.076, -0.051))
    shoulder = V((-0.181 if s < 0 else 0.281, 0.012, 1.156))
    axis = (wrist - a).normalized()
    right = axis.cross(Z).normalized()
    up = right.cross(axis)
    brush.bone = "Arm." + k

    def sleeve(u, v):
        t = tau * u
        r = 0.074 - 0.023 * v + 0.012 * cos(8 * t + 3 * v) + 0.005 * sin(13 * t + v)
        c = shoulder.lerp(elbow, v) + X * (0.026 * s * sin(pi * v))
        return c + oval(t, r, 0.94 * r) + Z * (0.022 * cos(t) * v)

    bridge(
        painted(
            "Cloth of keys",
            sleeve,
            38,
            20,
            lambda u, v: (252 + 16 * sin(tau * u), 145 + 40 * v),
        ),
        38,
        20,
        "Forearm." + k,
        0.32,
        0.98,
    )
    brush.bone = "Forearm." + k

    def bell_sleeve(u, v):
        t = tau * u
        r = (
            0.052
            + 0.045 * v
            + (0.005 + 0.006 * v) * cos(10 * t + 2 * v)
            + 0.005 * sin(17 * t)
        )
        return (
            elbow.lerp(a, v)
            + (right * sin(t) + up * cos(t)) * r
            - Z
            * (
                v
                * v
                * (0.241 + 0.022 * sin(t * 16) + 0.014 * cos(22 * t))
                * max(0, -cos(t)) ** 0.64
            )
            - Y * (0.061 * v * max(0, -cos(t)) ** 0.49)
        )

    painted(
        "Falling cuff",
        bell_sleeve,
        86,
        18,
        lambda u, v: (
            208 + 11 * sin(tau * u),
            224 + (26 + 94 * max(0, -cos(tau * u))) * v,
        ),
    )
    for v in (0.84, 0.94, 0.995):
        line(
            "Cuff piping",
            lambda t: bell_sleeve(t, v),
            0.00195,
            cord if v < 0.99 else leather,
            84,
        )
    for i in range(15):
        start = bell_sleeve(0.287 + i * 0.029, 1)
        L = rng.uniform(0.018, 0.066)
        line(
            "Frayed end",
            lambda t: start - Z * (L * t) + right * (0.006 * sin(9 * t) * t),
            lambda t: 0.0019 * (1 - t) + 0.00041,
            cord,
            9,
        )

    # The outer flap hangs free of the forearm. Overlap the throat of
    # the sleeve to cover the raw edge as it rolls outward.
    def cuff(u, v):
        a0 = (u - 0.5) * 2.7
        drape = 0.218 + 0.039 * sin(11 * a0) + 0.027 * cos(23 * a0)
        return a + V(
            (
                s * (0.049 + 0.052 * sin(a0) + 0.017 * v),
                -0.034 * cos(a0) - 0.011 * cos(a0 * 13 + v) - 0.078 * v,
                0.057 * cos(a0)
                - v * (0.131 + 0.183 * cos(a0))
                - 0.051 * sin(pi * v)
                - 0.114 * v * v * (drape / 0.25),
            )
        )

    painted("Loose cuff", cuff, 48, 16, lambda u, v: (199 + 21 * u, 218 + 113 * v))
    for u in (0.036, 0.963):
        line("Sleeve seam", lambda t: cuff(u, t), 0.00235, cord, 26)
    for j in range(21):
        a0 = cuff((j + 0.5) / 21, 1)
        line(
            "Frayed linen",
            lambda t: a0
            + X * 0.004 * sin(11 * t + j) * t
            - Z * (t * (0.019 + 0.012 * sin(7 * j))),
            lambda t: 0.00157 * (1 - t) + 0.00024,
            cord,
            8,
        )

    def arm(u, v):
        return (elbow.lerp(a, v * 2) if v < 0.5 else a.lerp(wrist, v * 2 - 1)) + (
            right * sin(tau * u) + up * cos(tau * u)
        ) * (0.034 - 0.012 * v)

    bridge(
        painted(
            "Inner arm",
            arm,
            24,
            20,
            lambda u, v: (239 + 3 * cos(tau * u), 223 - 17 * v),
        ),
        24,
        20,
        "Hand." + k,
        0.58,
        1,
    )
    brush.bone = "Hand." + k
    # A continuous wrist merges into the palm. Its back rounds off over
    # the metacarpals, and the knuckles fall away towards the little finger.
    center = pull_at(s, 0.5)
    palm = center + X * (0.029 * s) - Y * 0.015
    outside = V((s * 0.53, -0.848, 0))

    def palmplane(u, v):
        q = tau * u
        tangent = right * (-s)
        if tangent.dot(outside) < 0:
            tangent = -tangent
        lateral = tangent.lerp(outside, min(1, 1.38 * v)).normalized()
        radius = 0.023 + 0.006 * sin(pi * v) - 0.013 * v**3
        c = wrist.lerp(palm, v) - Y * (0.003 * sin(pi * v)) - axis * (0.012 * (1 - v))
        return (
            c
            + Z * ((0.024 + 0.012 * sin(pi * 0.68 * v)) * cos(q) + 0.003 * v)
            + lateral * (radius * sin(q))
            + s * X * (0.007 * cos(q) ** 2 * v * v)
        )

    painted(
        "Mottled hand",
        palmplane,
        38,
        16,
        lambda u, v: (243 + 19 * v, 211 - 8 * cos(tau * u)),
    )
    bead(wrist, 0.023, 0.022, 0.023, lid)
    for j in range(3):
        line(
            "Tendon",
            lambda t: palmplane(0.25 + (j - 1) * (0.051 + 0.027 * t), 0.13 + 0.77 * t),
            lambda t: 0.0003 + 0.00097 * sin(pi * t),
            lid,
            10,
        )
    for j, label in enumerate(("Index", "Middle", "Ring", "Little")):
        brush.bone = label + "." + k
        z = 0.028 - 0.0176 * j
        contact = pull_at(s, 0.5 + z / 0.192)
        r = 0.00895 - 0.00046 * j
        sweep = (0.004, 0.002, 0.0005, -0.001)[j]
        anchors = [
            palm + V((0.011 * s, 0, z * 0.82)),
            palm + V((s * (0.001 + 0.004 * abs(j - 1)), -0.005, z)),
            contact + V((s * 0.013, -0.021, 0.003 + sweep)),
            contact + V((-0.003 * s, -0.022, sweep)),
            contact + V((-(0.017 - 0.001 * j) * s, -0.013, -0.005)),
            contact + V((-0.021 * s, 0.002, -0.011)),
        ]

        def crook(t):
            p = min(4.99999, max(0.00001, t * 5))
            i = int(p)
            h = p - i
            a, b, c, d = [anchors[max(0, min(5, k))] for k in (i - 1, i, i + 1, i + 2)]
            return 0.5 * (
                (2 * b)
                + (-a + c) * h
                + (2 * a - 5 * b + 4 * c - d) * h * h
                + (-a + 3 * b - 3 * c + d) * h**3
            )

        line(
            "Curled finger",
            crook,
            lambda t: r * (1.19 - 0.39 * t + 0.055 * cos(10 * pi * t)),
            lid,
            24,
        )
        bead(anchors[1], r * 1.2, r * 1.15, r * 1.12, lid, 10)
        bead(anchors[-1], r * 0.83, r * 0.79, r * 0.85, lid, 8)
        for knuckle in (1, 2, 3):
            line(
                "Fold",
                lambda t: anchors[knuckle]
                - Y * (r * (1.18 - 0.074 * knuckle - 0.116 * cos(t * tau)))
                + Z * ((t - 0.5) * r * 1.24),
                0.00048,
                cord,
                6,
            )
        bead(anchors[-1] - X * (s * r * 0.72), 0.0019, 0.005, 0.0043, nails, 8)
    brush.bone = "Thumb." + k
    tip = center + Y * 0.012 + Z * 0.034 - X * (s * 0.017)
    line(
        "Thumb",
        lambda t: rail(
            t,
            [
                wrist + Z * 0.011,
                palm + Y * 0.024 + Z * 0.018,
                center + Y * 0.018 + Z * 0.023,
                tip,
            ],
        ),
        lambda t: 0.014 - 0.006 * t,
        lid,
    )
    bead(tip, 0.008, 0.008, 0.008, lid, 8)
    # Turned leather over a separate sole. The toe rolls upward, the heel stays planted.
    brush.bone = "Foot." + k
    ankle = rig.data.bones[brush.bone].head_local.copy()
    ankle.z = 0
    if s < 0:
        ankle.y -= 0.056
    turn = Q(Z, s * (0.169 if s < 0 else 0.54))
    sections = [
        (0, 0.061, 0.119, -0.031),
        (0.009, 0.066, 0.129, -0.034),
        (0.021, 0.066, 0.129, -0.034),
        (0.049, 0.064, 0.124, -0.034),
        (0.066, 0.063, 0.111, -0.024),
        (0.087, 0.058, 0.085, -0.004),
        (0.104, 0.052, 0.068, 0.012),
        (0.133, 0.057, 0.066, 0.015),
        (0.151, 0.055, 0.067, 0.016),
        (0.174, 0.056, 0.055, 0.039),
        (0.199, 0.049, 0.043, 0.054),
        (0.284, 0.047, 0.044, 0.059),
    ]

    def shoe(u, v):
        angle = tau * u
        idx = min(10, max(0, int(v)))
        q = v - idx
        z, w, d, y = [a + (b - a) * q for a, b in zip(sections[idx], sections[idx + 1])]
        wr = 0.0038 * sin(4 * v + 1.6 * sin(angle * 3)) * min(1, max(0, v - 4))
        return (
            ankle
            + turn @ (oval(angle, w + wr, d + wr) + Y * y)
            + Z * (z + 0.012 * max(0, cos(angle)) ** 5 * max(0, 1 - 0.15 * v))
        )

    brush.grid("Layered sole", lambda u, v: shoe(u, 2 * v), 42, 6, shadow)
    brush.grid("Boot base", lambda u, v: ankle.lerp(shoe(u, 0), v), 42, 2, shadow)
    painted(
        "Turned boot",
        lambda u, v: shoe(u, 2 + 9 * v),
        42,
        34,
        lambda u, v: (245 + 10 * sin(tau * u), 606 - 63 * v),
    )
    for level in (1.8, 7.4, 8.6, 9.4):
        line(
            "Stitched welt",
            lambda t: shoe(t, level),
            0.0038 if level < 2 else 0.005,
            leather,
            48,
        )
    line(
        "Toe cap seam",
        lambda t: shoe((t - 0.5) * 0.38, 3.05 + 0.8 * sin(pi * t)),
        0.0026,
        cord,
        24,
    )
    for side in (-1, 1):
        for j in range(5):

            def lace(t):
                u = side * 0.105 * (1 - 2 * t)
                return shoe(u, 4.1 + 0.76 * (j + t)) + turn @ oval(
                    tau * u, 0.004, 0.0055
                )

            line("Waxed laces", lace, 0.00225, cord, 14)
            bead(lace(0), 0.0038, 0.0038, 0.0038, brass, 8)

# The brass ring follows the keeper joint rather than the painted skirt.
brush.bone = "Keeper keys"
ring = V((-0.133, -0.264, 0.672))
line(
    "Iron hanger",
    lambda t: V((-0.133, -0.171 - 0.093 * sin(t * pi * 0.5), 0.788 - 0.095 * t)),
    0.004,
    leather,
)
for i in range(4):
    p = ring + Z * (0.038 + i * 0.016) + Y * 0.008 * i
    line(
        "Chain",
        lambda t: p
        + Z * (0.012 * cos(tau * t))
        + (0.008 * sin(tau * t)) * (X if i % 2 else Y),
        0.0028,
        brass,
        16,
    )
for k in range(2):
    line(
        "Keeper ring",
        lambda t: ring
        + X * (0.041 * sin(t * tau))
        - Y * (0.006 * k)
        + Z * (0.043 * cos(t * tau)),
        0.004,
        brass if k else leather,
        36,
    )
for k in range(5):
    a = (k - 2) * 0.367
    p = ring + V((0.041 * sin(a), -0.012, -0.043 * cos(a)))
    q = p + V(
        (
            0.039 * sin(a) - 0.016,
            -0.027,
            -(0.161 - 0.014 * abs(k - 2) + 0.012 * sin(13 * k)),
        )
    )
    line(
        "Key loop",
        lambda t: p + X * (0.008 * sin(t * tau)) + Z * (0.011 * cos(t * tau)),
        0.0026,
        brass,
        16,
    )
    line("Key stem", lambda t: p.lerp(q, t), 0.0046, brass, 10)
    for j in range(3):
        bead(
            p.lerp(q, 0.16 + 0.067 * j),
            0.007,
            0.007,
            0.004,
            cord if j == 1 else brass,
            8,
        )
    for j in range(2):
        line("Bit", lambda t: q + Z * (0.009 * j) + X * (0.013 * t), 0.0036, brass, 5)

# Apron of three old cloths. Bind each layer to a different skirt joint,
# leaving the upper tape tucked below the lower edge of both doors.
for level in range(3):
    brush.bone = "Skirt fold." + str(level)

    def apron(u, v):
        edge = 2 * u - 1
        pleat = (0.011, 0.008, 0.0038)[level] * cos(
            (11, 7, 3)[level] * pi * u + 0.84 * v
        ) + 0.002 * sin(33 * pi * u)
        length = (0.537, 0.402, 0.246)[level]
        tear = (
            0.024 * sin(17 * u + level) + 0.014 * sin(47 * u) + 0.009 * cos(93 * u)
        ) * (1 - level * 0.19)
        width = (0.192, 0.141, 0.071)[level] * (0.79 + 0.21 * v)
        depth = length * v
        return V(
            (
                0.066 + edge * width + 0.013 * sin(4 * v + level),
                -0.167
                - 0.171 * depth
                - 0.018 * level
                + pleat
                - 0.158 * depth * depth
                + 0.025 * edge**2,
                0.773 - length * v + tear * v**3 - 0.017 * edge**2,
            )
        )

    def linen(u, v):
        return (
            (333, 338, 361)[level] + (121, 79, 38)[level] * u,
            (315, 323, 311)[level] + (197, 124, 71)[level] * v,
        )

    painted("Apron", apron, 68, 22, linen)
    for side in (0.018, 0.981):
        line("Running stitch", lambda t: apron(side, t), 0.00153, cord, 20)
    for i in range(15 + 11 * (2 - level)):
        u0 = (i + 0.4) / (15 + 11 * (2 - level))
        tail = apron(u0, 1)
        line(
            "Loose weft",
            lambda t: tail
            + V(
                (
                    0.005 * sin(t * 7 + i) * t,
                    0.003 * sin(t * 4 + i) * t,
                    -t * (0.019 + 0.016 * sin(7 * i)),
                )
            ),
            lambda t: 0.00164 * (1 - t) + 0.00027,
            cord,
            6,
        )

# The outer stiles and inner straps connect the slats when the doors open.
for s in (-1, 1):
    brush.bone = "Shutter." + str(s)

    def stile(t):
        return V(
            (
                -0.149 if s < 0 else 0.304,
                (-0.126 if s < 0 else -0.117) - 0.013 * sin(pi * t),
                0.738 + 0.407 * t,
            )
        )

    line("Oak stile", stile, 0.014, leather)
    for i in range(6):
        bead(stile((i + 0.49) / 6) - Y * 0.014, 0.005, 0.004, 0.005, brass, 9)

    def strap(t):
        return V(
            (
                0.015 if s < 0 else 0.170,
                (-0.179 if s < 0 else -0.17) - 0.009 * sin(pi * t),
                0.759 + 0.372 * t,
            )
        )

    line("Leather return", strap, 0.006, cord)
    for i in range(6):
        bead(strap((i + 0.5) / 6) - Y * 0.006, 0.004, 0.004, 0.004, brass, 8)
# The interior backing repeats the painting of the little face when the doors
# open. Line the recess in pleated dark cloth below a curved lintel.
brush.bone = "Spine"


def recess(t, v):
    a = (t - 0.5) * pi
    return V(
        (
            0.078 + 0.224 * sin(a),
            -0.107 + 0.064 * (1 - cos(a)) + 0.005 * cos(48 * a),
            0.779 + 0.38 * v - 0.035 * sin(a) ** 2,
        )
    )


brush.grid("Lined recess", recess, 128, 18, dark)
for j in range(3):

    def arch(t):
        a = (t - 0.5) * pi
        return V(
            (
                0.078 + 0.204 * sin(a),
                -0.126 + 0.04 * (1 - cos(a)),
                1.156 - 0.016 * j - 0.038 * sin(a) ** 2,
            )
        )

    brush.tube(
        "Arched lintel",
        arch,
        lambda t: 0.005 if j == 2 else 0.012,
        brass if j == 2 else cord,
        54,
    )

# A gathered cowl spans the recess, moving with the inner face at its narrow end.
brush.bone = "Inner face"


def cowl(t, v):
    a = t * 2 * pi
    fold = 0.005 * sin(16 * a + 2 * v)
    return V(
        (
            0.09 + (0.044 + 0.054 * v + fold) * cos(a),
            -0.107 + v * 0.142 + 0.027 * sin(a),
            0.973 + (0.064 + 0.042 * v + fold) * sin(a) - 0.064 * v,
        )
    )


hood = brush.grid("Gathered lining", cowl, 64, 14, dark)
base = hood.vertex_groups.new(name="Spine")
for v in hood.data.vertices:
    t = (v.index // 65) / 14
    base.add([v.index], t, "REPLACE")
    hood.vertex_groups["Inner face"].add([v.index], 1 - t, "REPLACE")


# Tuck a pleated bib under the collar and stitch its far edge to the lintel.
def pleat(t, v):
    a = (t - 0.5) * pi
    ridge = 0.008 * cos(12 * a + 0.5 * sin(pi * v))
    return V(
        (
            0.091 + (0.054 + 0.053 * v) * sin(a),
            -0.103 - (0.039 + ridge) * cos(a) + 0.032 * v,
            0.92 - 0.144 * v + 0.018 * sin(2 * a) * (1 - v),
        )
    )


panel = brush.grid("Pleated bib", pleat, 60, 16, wine)
for piece in [panel]:
    fixed = piece.vertex_groups.new(name="Spine")
    for v in piece.data.vertices:
        f = (v.index // 61) / 16
        fixed.add([v.index], f, "REPLACE")
        piece.vertex_groups["Inner face"].add([v.index], 1 - f, "REPLACE")
# Fold into the moving chest mesh with both groups intact.
bpy.ops.object.select_all(action="DESELECT")
hood.select_set(True)
panel.select_set(True)
o.select_set(True)
bpy.context.view_layer.objects.active = o
bpy.ops.object.join()
for j in range(5):

    def bib(t):
        a = t * 2 * pi
        return V(
            (
                0.091 + (0.047 + j * 0.004) * sin(a),
                -0.095 - (0.031 + j * 0.003) * cos(a),
                0.933 - j * 0.009 - 0.012 * cos(a) + 0.004 * sin(3 * a + j * 0.3),
            )
        )

    brush.tube(
        "Cowl binding", bib, lambda t: 0.008, [wine, dark, cord, dark, wine][j], 36
    )
for sign in [-1, 1]:
    brush.bone = "Shutter." + str(sign)
    x = -0.146 if sign < 0 else 0.324

    def pull(t):
        return pull_at(sign, t)

    brush.tube("Door pull", pull, lambda t: 0.0085 + 0.002 * sin(pi * t), brass)
    for j in range(9):
        p = pull(0.29 + 0.05 * j)
        brush.tube(
            "Braided leather",
            lambda u: p + 0.011 * (X * cos(2 * pi * u) + Y * sin(2 * pi * u)),
            lambda u: 0.0028,
            cord,
            14,
        )
    for z in (0.896, 1.084):
        brush.tube(
            "Escutcheon",
            lambda t: V(
                (
                    x - sign * 0.024 + 0.017 * cos(2 * pi * t),
                    -0.116,
                    z + 0.021 * sin(2 * pi * t),
                )
            ),
            lambda t: 0.004,
            brass,
            18,
        )
finish(o, rig, None)


def pose(name, t, p, key, beat):
    idle = sin(p) * (name == "Idle")
    stride = sin(p) * (name == "Move")
    knock = beat("Attack", 0, 0.08, 0.08, 0.16) + beat("Attack", 0.16, 0.24, 0.24, 0.31)
    draw = beat("Attack", 0.23, 0.38, 0.38, 0.52)
    thrust = beat("Attack", 0.37, 0.53, 0.61, 0.99)
    shock = beat("Hit", 0, 0.2, 0.23, 0.97)
    welcome = beat("Victory", 0.11, 0.55) - 0.42 * beat("Victory", 0.62, 0.97)
    hide = beat("Yield", 0.07, 0.89)
    step = 0.146 * thrust - 0.035 * draw
    bob = 0.008 * idle - 0.021 * stride**2 - 0.115 * hide - 0.04 * shock
    key("Root", Q(), Z * bob - Y * step)
    key(
        "Spine",
        Q(
            X,
            0.119 * thrust
            - 0.071 * draw
            - 0.13 * shock
            - 0.067 * welcome
            + 0.21 * hide,
        )
        @ Q(Z, 0.045 * stride + 0.089 * shock),
    )
    key(
        "Head",
        Q(Z, 0.106 * idle + 0.04 * stride - 0.26 * shock + 0.141 * welcome)
        @ Q(
            X,
            0.12 * knock
            - 0.18 * thrust
            - 0.112 * welcome
            + 0.36 * hide
            + 0.066 * sin(p),
        ),
    )
    reveal = (
        beat("Attack", 0.34, 0.48, 0.6, 0.74)
        + 0.64 * welcome
        - 0.24 * hide
        - 0.12 * shock
    )
    key(
        "Inner face",
        Q(X, -0.15 * reveal + 0.14 * hide + 0.04 * sin(p))
        @ Q(Z, -0.23 * welcome + 0.09 * idle),
        -Y * (0.076 * reveal + 0.004 * idle),
    )
    key(
        "Keeper keys",
        Q(
            Y,
            0.15 * idle
            + 0.35 * stride
            + 0.44 * shock
            - 0.34 * thrust
            + 0.22 * sin(3 * p) * thrust,
        )
        @ Q(X, 0.14 * reveal - 0.18 * hide),
    )
    for sign in [-1, 1]:
        k = str(sign)
        angle = sign * (
            1.1 * reveal
            - 0.1 * knock
            + 0.031 * idle
            + 0.042 * stride * sign
            + 0.063 * thrust * sin(4 * p)
        )
        hinge = rig.data.bones["Shutter." + k].head_local
        swing = Q(Z, angle)
        key("Shutter." + k, swing)
        # Move the wrist on the same arc as its handle. Share reach with the elbow.
        wrist = rig.data.bones["Hand." + k].head_local
        travel = hinge + swing @ (wrist - hinge) - wrist
        key("Arm." + k, Q(), travel * 0.18)
        key("Forearm." + k, Q(), travel * 0.37)
        key("Hand." + k, swing, travel * 0.45)
        amount = max(0, sign * stride) ** 2
        lead = beat("Attack", 0.31, 0.52, 0.73, 0.98) if sign < 0 else 0
        lift = 4 * lead * (1 - lead)
        key(
            "Foot." + k,
            Q(),
            Y * (0.093 * sign * cos(p) * (name == "Move") + step - 0.187 * lead)
            + Z * (0.052 * amount + 0.061 * lift - bob),
        )
    for j in range(3):
        key(
            "Skirt fold." + str(j),
            Q(Z, 0.042 * stride + 0.03 * welcome - 0.032 * shock),
            Z * (0.061 * hide + 0.013 * stride**2),
        )


bake(rig, (88, 32, 44, 17, 60, 42), pose)
