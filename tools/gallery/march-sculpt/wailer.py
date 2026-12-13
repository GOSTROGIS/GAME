"""Foghorn Wailer. Three voices inside a hood of sea fog."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material
from stride import plant

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert Path(bpy.data.filepath).stem == "foghorn_wailer"
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(2401)
tau = 2 * pi


def ease(t):
    v = max(0, min(1, t))
    return v * v * (3 - 2 * v)


def smooth(line, t):
    n = len(line) - 1
    i = max(0, min(n - 1, int(t)))
    a, b, c, d = [line[min(n, max(j, 0))] for j in range(i - 1, i + 3)]
    u = t - i
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
    )


verts = []
weights = []
uvs = []
faces = []
indices = []
materials = []


def group(n):
    return ((n, 1),)


def mix(n, m, t):
    return ((n, 1 - t), (m, t))


def grid(rows, cols, sample, mat, reverse=False):
    base = len(verts)
    if mat not in materials:
        materials.append(mat)
    index = materials.index(mat)
    for i in range(rows + 1):
        for j in range(cols + 1):
            p, w, uv = sample(i / rows, j / cols)
            assert isinstance(w, tuple), (sample, w, mat)
            verts.append(p)
            weights.append(w)
            uvs.append(uv)
            if i < rows and j < cols:
                a = base + i * (cols + 1) + j
                f = (a, a + 1, a + cols + 2, a + cols + 1)
                faces.append(f[::-1] if reverse else f)
                indices.append(index)


def oval(p, x, y, z, mat, w, n=14, m=9, patch=(0.453, 0.357)):
    def at(u, v):
        a = tau * v
        point = p + sin(u * pi) * (x * cos(a) + y * sin(a)) - z * cos(u * pi)
        return (
            point,
            w,
            (patch[0] + 0.023 * cos(a), patch[1] + 0.019 * sin(a) + 0.043 * (u - 0.5)),
        )

    grid(m, n, at, mat, x.cross(y).dot(z) < 0)


def tube(curve, radius, w, mat, n=10, k=6, texture=None):
    frames = []
    for i in range(n + 1):
        u = i / n
        d = (curve(min(1, u + 0.0001)) - curve(max(0, u - 0.0001))).normalized()
        if i == 0:
            a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        a = b.cross(d)
        frames.append((a, b))

    def at(u, v):
        a, b = frames[round(u * n)]
        r = radius(u) if callable(radius) else radius
        weight = w(u) if callable(w) else w
        coords = texture(u, v) if texture else (u, v)
        return curve(u) + r * (a * cos(tau * v) + b * sin(tau * v)), weight, coords

    grid(n, k, at, mat)


F, R = -Y, X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 600, 1 - y / 600


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


r = rng.uniform
sides = (-1, 1)

root = P(0, 0, 1.594)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.18


def joint(n, a, b, parent="Root"):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


head = P(0, 0.043, 2.136)
joint("Head", head, head + Z * 0.276)
notes = [P(0, 0.352, 2.318), P(-0.132, 0.376, 2.099), P(0.132, 0.376, 2.099)]
for i, c in enumerate(notes):
    joint(f"Bell.{i}", c, c + F * 0.161, "Head")
    joint(f"Lip.{i}", c + F * 0.085, c + F * 0.16, f"Bell.{i}")
    joint(f"Breath.{i}", c, c + F * 0.091)
for s in sides:
    a = P(0.292 * s, 0, 1.98)
    e = P(0.546 * s, 0.128, 1.575)
    w = P(0.679 * s, 0.462, 1.224)
    joint(f"Arm.{s}", a, e)
    joint(f"Elbow.{s}", e, w, f"Arm.{s}")
    joint(f"Hand.{s}", w, w + F * 0.138 - Z * 0.107, f"Elbow.{s}")
    for j in range(4):
        d = P(s * (j - 1.5) * 0.042, 0.118, -0.122)
        joint(f"Finger.{s}.{j}", w + d, w + d - Z * 0.109, f"Hand.{s}")
for i in range(6):
    a = P(0, 0, 1.894 - 0.31 * i)
    joint(f"Shroud.{i}", a, a - Z * 0.284, "Root" if i == 0 else f"Shroud.{i-1}")
for i in range(5):
    a = P(0, -0.19 - 0.19 * i, 2.419 - i * 0.083)
    joint(f"Gale.{i}", a, a + Y * 0.178, "Head" if i == 0 else f"Gale.{i-1}")
bpy.ops.object.mode_set(mode="OBJECT")
front = paint("Sea fog", folder / "march-concepts/foghorn_wailer.webp")
rear = paint("Trailing mist", folder / "march-back-paintings/foghorn_wailer-rear.webp")


def haze(name, c, alpha):
    m = material(name, c)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    return m


pall = haze("Pallor", (0.362, 0.341, 0.339), 0.25)
vapor = haze("Vapour", (0.426, 0.469, 0.478), 0.108)
breath = haze("Cold breath", (0.623, 0.682, 0.707), 0.181)
noise = haze("Edges", (0.623, 0.671, 0.711), 0.342)
black = material("Void", (0.008, 0.005, 0.004))
amber = material("Raw sienna", (0.302, 0.077, 0.039))
rim = material("Membrane", (0.489, 0.173, 0.095))
ivory = material("Baleen", (0.612, 0.455, 0.318))
nail = material("Nail", (0.078, 0.037, 0.023))
scab = material("Withered", (0.196, 0.113, 0.088))


def blend(label, t, count):
    i = min(count - 2, int((count - 1) * t))
    return mix(f"{label}.{i}", f"{label}.{i+1}", (count - 1) * t - i)


def tatters(curve, width, w, m, seed, steps=28):
    def cloth(u, v):
        p = curve(u)
        tangent = (curve(min(1, u + 0.001)) - curve(max(0, u - 0.001))).normalized()
        q = Q(tangent, seed + 0.676 * sin(u * 7 + seed))
        edge = q @ X
        half = (
            width
            * (1 - u**3)
            * (0.845 + 0.138 * sin(51 * u + seed) + 0.053 * cos(217 * u))
        )
        return (
            p + edge * half * (2 * v - 1) + Y * (0.011 * sin(15 * v + u * 8 + seed)),
            w(u),
            uv(211 + 54 * v + 26 * sin(seed) + 56 * u, 181 + 248 * u),
        )

    grid(steps, 6, cloth, m)
    for i in [0, 1]:
        tube(
            lambda u: cloth(u, i)[0],
            lambda u: 0.0031 * (1 - u * 0.958),
            w,
            pall if m in (vapor, pall) else rear,
            steps,
            4,
            patch(309, 273, 13, 199),
        )


def shroud(t, v):
    a = tau * v
    width = (
        0.278
        + 0.102 * t
        + 0.129 * t**4
        + 0.041 * sin(15 * a + 5 * t)
        + 0.034 * sin(5 * a - 8 * t)
    )
    return (
        P(
            width * cos(a) - 0.219 * t * t,
            width * 0.867 * sin(a) - 0.351 * t * t,
            2.14 - 2.084 * t + 0.086 * t**5 * (1 + sin(11 * a + 14 * t)),
        ),
        blend("Shroud", t, 6),
        uv(281 + 107 * cos(a), 155 + t * 348),
    )


grid(57, 101, shroud, rear)
for i in range(93):
    v = i / 93
    start = r(0.01, 0.37)
    end = r(0.649, 0.969) if i % 7 else 1.0

    def strand(u):
        t = start + (end - start) * u
        a = tau * v
        scale = (0.15 + 0.069 * cos(i * 7.2)) * u + 0.052 * sin(11 * u + i)
        point = shroud(t, v + 0.013 * sin(9 * t + i))[0] + P(
            scale * cos(a) - 0.277 * u * u,
            scale * sin(a) - 0.204 * u * u,
            0.041 * sin(u * 12 + i) - (0.135 * u**5 if i % 7 == 0 else 0),
        )
        point.z = max(0.024, point.z)
        return point

    tatters(
        strand,
        r(0.014, 0.069) if i % 3 else r(0.093, 0.143),
        lambda t: blend("Shroud", start + (end - start) * t, 6),
        rng.choice([pall, front, rear, vapor]),
        i,
    )


def hood(t, v):
    # Cut the lower edge open to form the two hanging cheek panels.
    a = pi * (-0.227 + 1.454 * v)
    flap = max(0, -sin(a))
    pleat = 0.022 * sin(a * 15 + t * 3) + 0.013 * cos(a * 31 - 4 * t)
    width = 0.152 + 0.163 * sin(t * pi * 0.89) + 0.107 * flap + pleat
    return (
        P(
            width * cos(a),
            -0.352 + 0.749 * t + 0.057 * sin(6 * a + t * 3) * t - 0.106 * flap,
            2.286
            + 0.409 * sin(a)
            + 0.052 * sin(3 * t)
            - 0.091 * (1 - t) ** 3
            + pleat
            - 0.28 * flap,
        ),
        group("Head"),
        uv(234 + 112 * t + 21 * sin(a * 2), 196 - 134 * sin(a) + 7 * cos(17 * a)),
    )


grid(40, 90, hood, rear)
oval(
    P(0, -0.089, 2.282),
    X * 0.26,
    Y * 0.288,
    Z * 0.356,
    rear,
    group("Head"),
    32,
    21,
    uv(287, 127),
)
for i in range(36):
    v = (i + 0.5) / 36
    tube(
        lambda t: hood(t, v)[0],
        lambda t: 0.009 * (1 + 0.54 * sin(t * 23 + i)),
        group("Head"),
        rear,
        21,
        5,
        patch(247, 124, 13, 91),
    )
for j in range(4):
    tube(
        lambda v: hood(0.971 - j * 0.026, v)[0],
        0.009,
        group("Head"),
        pall if j % 2 else rear,
        85,
        5,
        patch(272, 133, 10, 133),
    )
oval(P(0, 0.226, 2.297), X * 0.21, F * 0.087, Z * 0.356, black, group("Head"), 37, 28)
for i in range(55):
    a = 2 * pi * i / 55
    start = hood(0.99, i / 55)[0]
    drift = r(0.967, 1.453)

    def wind(t):
        return start + P(
            -0.51 * t + 0.067 * sin(14 * t + i) * t,
            -drift * t,
            0.065 * sin(t * 11 + i) - 0.563 * t**1.34,
        )

    tatters(
        wind,
        r(0.012, 0.058),
        lambda t: blend("Gale", t, 5),
        rng.choice([pall, vapor, rear, front]),
        i,
    )
for i, c in enumerate(notes):
    w = group(f"Bell.{i}")

    def pipe(t, v):
        a = tau * v
        rad = (0.067 + 0.062 * t**3) * (
            0.978 + 0.033 * cos(27 * a) + 0.019 * sin(14 * t)
        )
        return (
            c
            + F * (0.203 * t - 0.047)
            + (X * cos(a) + Z * sin(a)) * rad
            + Z * (0.052 * (1 - t)),
            mix(f"Bell.{i}", f"Lip.{i}", ease(t)),
            uv(331 + 32 * cos(a), 138 + 27 * t),
        )

    grid(22, 54, pipe, front)
    for j in range(12):
        tube(
            lambda t: pipe(t, j / 12)[0],
            lambda t: 0.003 + 0.002 * sin(t * pi),
            w,
            amber,
            12,
            5,
        )

    def throat(t, v):
        a = tau * v
        p = pipe(1, v)[0]
        return c.lerp(p, t), group(f"Lip.{i}"), (v, t)

    grid(14, 54, throat, black)
    tube(
        lambda t: pipe(1, t)[0],
        lambda t: 0.008 + 0.003 * sin(tau * t * 13),
        group(f"Lip.{i}"),
        rim,
        73,
        7,
    )
    for j in range(33):
        v = j / 33
        a = tau * v
        m = rng.choice([ivory, amber, amber])
        tube(
            lambda t: pipe(1, v)[0].lerp(c, 0.36 * t) + F * 0.011 * sin(pi * t),
            lambda t: 0.006 * (1 - t) + 0.0001,
            group(f"Lip.{i}"),
            m,
            7,
            5,
        )
    # Three curling fronts meet across the lane.
    w = group(f"Breath.{i}")

    def cone(t, v):
        a = tau * v
        return (
            c * (1 - t)
            + P(0, 2.142, 1.065) * t
            + (X * cos(a) + Z * sin(a))
            * (0.035 + 0.414 * t)
            * (0.89 + 0.106 * sin(a * 11 + 7 * t)),
            w,
            (v, t),
        )

    grid(18, 55, cone, breath)
    for j in range(8):
        tube(
            lambda t: cone(t, j / 8 + 0.273 * t)[0],
            lambda t: 0.004 + 0.009 * t,
            w,
            noise,
            33,
            6,
        )
for s in sides:
    a = P(0.292 * s, 0, 1.98)
    e = P(0.546 * s, 0.128, 1.575)
    w = P(0.679 * s, 0.462, 1.224)
    for b, c, tag, width in [(a, e, f"Arm.{s}", 0.093), (e, w, f"Elbow.{s}", 0.058)]:
        tube(
            lambda u: b.lerp(c, u),
            lambda t: width * (1 - 0.462 * t + 0.069 * sin(19 * t)),
            group(tag),
            rear,
            22,
            18,
            patch(245, 216, 26, 139),
        )
        oval(b, X * width, Y * width, Z * width, rear, group(tag), 18, 13, uv(227, 221))
        for j in range(9):
            q = r(0.11, 0.891)
            off = P(0.063 * s, 0.053, 0.019) * sin(j)
            tatters(
                lambda t: b.lerp(c, q)
                + off
                + P(-t * t * 0.196, -0.294 * t, -0.382 * t + 0.037 * sin(t * 9 + j)),
                0.044,
                lambda t: group(tag),
                pall if j % 3 else rear,
                j,
                15,
            )
    palm = group(f"Hand.{s}")
    oval(
        w + P(0, 0.062, -0.066),
        X * 0.089,
        F * 0.081,
        Z * 0.105,
        rear,
        palm,
        23,
        17,
        uv(275, 246),
    )
    for j in range(4):
        d = P(s * (j - 1.5) * 0.042, 0.118, -0.122)
        m = w + d
        g = group(f"Finger.{s}.{j}")
        q = m + P(d.x * 0.813, 0.068, -0.096)
        tip = q + P(0.006 * s, -0.021, -0.092)
        for h, k, weight in [(w, m, palm), (m, q, g), (q, tip, g)]:
            tube(
                lambda t: h.lerp(k, t),
                lambda t: 0.013 + 0.005 * cos(t * pi * 2),
                weight,
                scab,
                9,
                8,
            )
            oval(k, X * 0.019, Y * 0.019, Z * 0.021, rear, weight, 12, 7, uv(224, 226))
        tube(
            lambda t: tip + P(0, -0.026 * t * t, -0.072 * t),
            lambda t: 0.014 * (1 - t) + 0.0001,
            g,
            nail,
            9,
            8,
        )
    tube(
        lambda t: w + P(-s * 0.137 * t, 0.083 * t, -0.085 * t * t),
        lambda t: 0.024 - 0.017 * t,
        palm,
        scab,
        12,
        9,
    )
mesh = bpy.data.meshes.new("Quayside mist")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Foghorn Wailer · Gloamharbor", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = True
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Three voices", "ARMATURE").object = rig

print("mesh", len(verts), 2 * len(faces))
# The wraith hangs over the quay even when the wet hem sags.
counts = (120, 44, 84, 22, 88, 68)


def pose(name, t, p, key, beat):
    f = 84 * t

    def atk(a, b, c, d):
        return beat("Attack", a / 84, b / 84, c / 84, d / 84)

    def scale(n, k):
        b = rig.pose.bones[n]
        b.scale = k
        b.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
            ),
        )

    advance = atk(1, 24, 27, 43)
    blow = atk(28, 48, 52, 78)
    hit = beat("Hit", 0, 0.287, 0.432, 1)
    sink = beat("Yield", 0, 0.87)
    sing = beat("Victory", 0.056, 0.279, 0.738, 0.98)
    walk = float(name == "Move")
    key(
        "Root",
        Q(),
        P(
            0.043 * sin(p),
            -0.03 * hit,
            0.239 + 0.052 * sin(p) + 0.074 * advance - 0.048 * blow - 0.076 * sink,
        ),
    )
    key(
        "Head",
        Q(Z, 0.14 * sin(p) * (1 - blow) - 0.186 * hit)
        @ Q(
            X,
            0.097 * sin(p * 2)
            - 0.248 * advance
            + 0.194 * blow
            + 0.289 * sink
            - 0.362 * sing,
        ),
    )
    for i, c in enumerate(notes):
        call = atk(5 + 6 * i, 19 + 6 * i, 48, 66)
        key(f"Bell.{i}", Q(X, 0.084 * sin(p * 3 + i) + call * (0.16 - 0.074 * i)))
        key(f"Lip.{i}", Q(Z, 0.057 * sin(p * 2 + i)), F * 0.038 * call)
        w = (
            1
            + 0.187 * call
            + 0.115 * sing * sin(3 * p + i)
            + 0.048 * sin(p + i)
            - 0.288 * sink
        )
        scale(f"Lip.{i}", (w, 1, w))
        depth = atk(12 + i * 5, 48, 49, 56 + i * 2)
        key(f"Breath.{i}", Q(), Z * (-0.208 * depth) + F * 0.102 * depth)
        k = 0.0001 + 0.9999 * depth
        scale(f"Breath.{i}", (k, k, k))
    for s in sides:
        key(
            f"Arm.{s}",
            Q(
                X,
                0.148 * sin(p + s)
                - 0.478 * advance
                - 0.889 * blow
                - 0.966 * sing
                + 0.341 * hit,
            )
            @ Q(
                Y, -s * (0.129 * walk + 0.576 * advance + 0.16 * sin(p) + 0.411 * sing)
            ),
        )
        key(
            f"Elbow.{s}",
            Q(
                X,
                -0.099 * sin(2 * p + s) - 0.437 * advance + 0.23 * blow + 0.364 * sink,
            ),
        )
        key(f"Hand.{s}", Q(Y, 0.39 * s * sin(p) + 0.19 * blow - 0.287 * hit))
        for j in range(4):
            key(
                f"Finger.{s}.{j}",
                Q(
                    X,
                    0.247 * sin(p + j * 0.51)
                    + 0.71 * advance
                    - 0.36 * blow
                    + 0.567 * sink,
                ),
            )
    for i in range(6):
        key(
            f"Shroud.{i}",
            Q(Y, 0.039 * sin(p - i * 0.75) + 0.06 * hit + 0.059 * sink)
            @ Q(X, 0.053 * cos(p * 2 - i * 0.52) + 0.079 * walk + 0.043 * blow),
        )
    for i in range(5):
        key(
            f"Gale.{i}",
            Q(
                X,
                0.103 * sin(2 * p - i * 0.841)
                + 0.101 * walk
                - 0.076 * sink
                + 0.076 * blow,
            )
            @ Q(Z, 0.084 * cos(p + i * 0.312) + 0.118 * advance),
        )


bake(rig, counts, pose)
