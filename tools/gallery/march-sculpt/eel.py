"""Rip Current Eel. The lateral fins fold into an ink line before the jaws close."""

import bpy, sys, random
import numpy as np
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 25833
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(5321)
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


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


r = rng.uniform
sides = (-1, 1)


root = P(0, 0, 0.4)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.11


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


# Stations follow the two hairpins in the original rear study.
course = [
    (0, 0.966, 0.498, 0.17),
    (0, 0.74, 0.431, 0.196),
    (0.071, 0.53, 0.336, 0.204),
    (0.25, 0.37, 0.269, 0.195),
    (0.472, 0.269, 0.222, 0.19),
    (0.632, 0.116, 0.213, 0.186),
    (0.657, -0.097, 0.205, 0.181),
    (0.506, -0.271, 0.199, 0.179),
    (0.261, -0.325, 0.198, 0.175),
    (0.022, -0.319, 0.198, 0.17),
    (-0.201, -0.3, 0.198, 0.163),
    (-0.435, -0.323, 0.189, 0.152),
    (-0.641, -0.424, 0.176, 0.141),
    (-0.746, -0.612, 0.159, 0.132),
    (-0.729, -0.835, 0.143, 0.119),
    (-0.581, -1.018, 0.137, 0.105),
    (-0.348, -1.104, 0.128, 0.096),
    (-0.11, -1.119, 0.122, 0.081),
    (0.112, -1.166, 0.124, 0.063),
    (0.322, -1.283, 0.123, 0.044),
    (0.452, -1.45, 0.113, 0.023),
    (0.48, -1.644, 0.109, 0.002),
]
stations = [P(*v[:3]) for v in course]
end = len(stations) - 1


def seg(i):
    return "Head" if i == 0 else f"Current.{i}"


for i, c in enumerate(stations):
    joint(seg(i), c, c + Z * 0.08, "Root")
hinge = P(0, 1.052, 0.462)
joint("Jaw", hinge, hinge + F * 0.362, "Head")
for s in sides:
    joint(
        f"Pectoral.{s}",
        stations[1] + s * 0.141 * X,
        stations[1] + s * 0.542 * X,
        seg(1),
    )
    joint(f"Barbels.{s}", P(0.056 * s, 1.383, 0.355), P(0.067 * s, 1.509, 0.19), "Jaw")
bpy.ops.object.mode_set(mode="OBJECT")
skin = paint("Oil slick", folder / "march-concepts/rip_current_eel.webp")
rear = paint("Herringbone", folder / "march-back-paintings/rip_current_eel-rear.webp")
veil = paint("Veil membrane", folder / "march-back-paintings/rip_current_eel-rear.webp")
shader = veil.node_tree.nodes.get("Principled BSDF")
shader.inputs["Alpha"].default_value = 0.78
ink = material("Deep ink", (0.016, 0.011, 0.033))
steel = material("Rays", (0.311, 0.336, 0.36))
pearl = material("Milk pearl", (0.69, 0.666, 0.55))
gum = material("Mauve", (0.247, 0.081, 0.066))
black = material("Socket", (0.009, 0.005, 0.004))
gold = material("Silver ring", (0.376, 0.284, 0.176))


def frame(t):
    c = smooth(stations, t)
    axis = (
        smooth(stations, min(end, t + 0.001)) - smooth(stations, max(0, t - 0.001))
    ).normalized()
    side = axis.cross(Z).normalized()
    return c, side, side.cross(axis), smooth([v[3] for v in course], t)


def ribbon(t):
    i = min(end - 1, int(t))
    return mix(seg(i), seg(i + 1), t - i)


def hull(u, v):
    t = u * end
    c, x, z, rad = frame(t)
    a = tau * v
    return (
        c + rad * (x * cos(a) + z * sin(a) * 1.06),
        ribbon(t),
        (0.188 + 0.628 * u, 0.432 + 0.093 * sin(a) + 0.228 * u),
    )


grid(218, 52, hull, rear, True)


def dorsal(u, v):
    t = 1.12 + (end - 1.12) * u
    c, x, z, rad = frame(t)
    height = (0.269 + 0.115 * sin(10 * u) + 0.125 * u) * sin(pi * u) ** 0.53
    tip = (
        c
        + z * (0.849 * rad + height * v * (1 + 0.036 * cos(341 * u)))
        + x * v * (0.068 * sin(23 * u) + 0.004 * sin(u * 347))
    )
    return tip, ribbon(t), (0.27 + 0.478 * u, 0.177 + 0.124 * v + 0.05 * sin(17 * u))


grid(358, 14, dorsal, veil)
brine = material("Brine glint", (0.33, 0.69, 0.86))
# Short paired streaks follow the crests, fading into thinner rays.
for ridge in (6, 11, 19, 23, 32, 38, 46, 55, 61, 70, 76, 82):
    for delta in (0, 1):

        def streak(t):
            v = (0.12 + delta * 0.23) * (1 - t) + (0.99 - 0.032 * (ridge % 4)) * t
            return dorsal((ridge + delta) / 88 + 0.009 * v, v)

        tube(
            lambda t: streak(t)[0],
            lambda t: (0.0095 - delta * 0.004) * (0.2 + sin(pi * t) ** 0.65),
            lambda t: streak(t)[1],
            brine,
            14,
            7,
        )
for i in range(1, 88):
    u = i / 88

    def ray(v):
        return dorsal(u + 0.009 * v, v)[0]

    tube(
        ray,
        lambda v: (0.008 if i % 13 in (0, 1, 2) else 0.0028) * (1 - 0.77 * v),
        lambda v: dorsal(u + 0.009 * v, v)[1],
        ink if i % 13 in (0, 1, 2) else steel,
        10,
        5,
    )
for s in sides:

    def fin(u, v):
        p = P(
            s * (0.101 + v * (0.26 + 0.27 * sin(pi * u) ** 0.68)),
            0.783 - u * 0.451 - v * (0.096 + 0.122 * u),
            0.413 + 0.102 * sin(u * 5) * v + 0.014 * cos(104 * u) * v,
        )
        return p, group(f"Pectoral.{s}"), (0.351 + 0.402 * u, 0.194 + 0.119 * v)

    grid(92, 12, fin, veil, s < 0)
    for j in range(25):
        tube(
            lambda v: fin(j / 24, v)[0],
            lambda v: (0.013 if j % 11 < 2 else 0.004) * (1 - 0.82 * v),
            group(f"Pectoral.{s}"),
            ink if j % 11 < 2 else steel,
            12,
            6,
        )
head = group("Head")
jaw = group("Jaw")
# A common jaw hinge keeps the inside of the mouth joined during the gape.
oval(
    P(0, 0.922, 0.561),
    X * 0.162,
    F * 0.241,
    Z * 0.126,
    skin,
    head,
    42,
    22,
    (0.219, 0.31),
)
for sign, w in [(1, head), (-1, jaw)]:

    def muzzle(u, v):
        a = v * tau
        d = 0.894 + 0.579 * u
        radius = (0.181 - 0.115 * u) * min(1, ((1 - u) * 13) ** 0.5)
        z = 0.478 + 0.031 * u if sign == 1 else 0.452 - 0.152 * u
        h = 0.048 + (0.141 if sign == 1 else 0.031) * (1 - u) ** 2
        p = P(
            radius * cos(a),
            d,
            z + sign * h * (0.41 + 0.59 * sin(a)) * min(1, ((1 - u) * 12) ** 0.5),
        )
        return p, w, (0.311 - 0.211 * u, 0.339 + 0.06 * sin(a))

    grid(46, 42, muzzle, skin, sign < 0)
    for s in sides:

        def rim(u):
            return P(
                s * (0.146 - 0.084 * u),
                1.028 + 0.423 * u,
                0.474 + 0.026 * u if sign == 1 else 0.426 - 0.113 * u,
            )

        tube(rim, lambda u: 0.014 - 0.008 * u, w, gum, 29, 8)
        for j in range(21):
            c = rim(0.019 + j * 0.048)
            length = r(0.021, 0.053)
            tube(
                lambda v: c + P(-s * 0.011 * v, -0.01 * v**2, -sign * length * v),
                lambda v: 0.007 * (1 - v**1.46) + 0.00023,
                w,
                pearl,
                6,
                7,
            )
for s in sides:
    n = X * s
    # Overlap the first body ring with the cheek shield. The soft web
    # stretches between the two gums when the mandible drops.
    oval(
        P(0.088 * s, 0.952, 0.47),
        X * 0.101,
        F * 0.178,
        Z * 0.168,
        skin,
        head,
        36,
        20,
        (0.274, 0.327),
    )
    oval(
        P(0.086 * s, 1.106, 0.548),
        X * 0.059,
        F * 0.149,
        Z * 0.065,
        skin,
        head,
        32,
        18,
        (0.215, 0.341),
    )

    def web(u, v):
        d = 0.967 + 0.159 * u
        return (
            P(
                s * (0.144 - 0.017 * u + 0.017 * sin(pi * v)),
                d,
                0.49 - (0.064 + 0.043 * u) * v,
            ),
            mix("Head", "Jaw", v),
            (0.308 + 0.053 * u, 0.331 + 0.045 * v),
        )

    grid(15, 9, web, skin, s < 0)
    for j in range(3):
        tube(
            lambda u: P(
                s * (0.168 + 0.023 * sin(pi * u) - j * 0.004),
                0.968 + 0.024 * j + 0.087 * (u - 0.5),
                0.399 + 0.175 * u,
            ),
            lambda u: (0.002 + 0.001 * j) * sin(pi * u),
            head,
            steel if j == 1 else ink,
            16,
            6,
        )
    for j in range(9):
        d = 1.218 + j * 0.026
        oval(
            P(s * (0.112 - 0.0055 * j), d, 0.509 + 0.002 * j),
            X * 0.006,
            F * 0.005,
            Z * 0.004,
            ink,
            head,
            9,
            6,
        )
    eye = P(0.136 * s, 1.136, 0.553)
    for offset, rad, mat in [
        (0, 0.042, black),
        (0.008, 0.037, steel),
        (0.014, 0.032, gold),
        (0.02, 0.023, black),
    ]:
        oval(eye + n * offset, n * 0.017, F * rad, Z * rad, mat, head, 23, 14)
    oval(
        eye + n * 0.038 + Z * 0.01 + F * 0.008,
        X * 0.006,
        Y * 0.006,
        Z * 0.006,
        pearl,
        head,
    )
    tube(
        lambda t: eye
        + n * (0.012 - 0.036 * t)
        + F * (t - 0.5) * 0.157
        + Z * (0.011 + 0.029 * sin(pi * t) - 0.015 * t),
        lambda t: 0.008 + 0.011 * sin(pi * t),
        head,
        skin,
        22,
        8,
        lambda t, v: (0.241 + 0.062 * t, 0.35 + 0.013 * v),
    )
    oval(P(s * 0.081, 1.376, 0.527), X * 0.004, F * 0.017, Z * 0.006, ink, head)
    for i in range(3):
        tube(
            lambda u: P(
                s * (0.15 + 0.039 * sin(pi * u)),
                0.913 - i * 0.038 - 0.043 * sin(u * pi),
                0.375 + 0.23 * u,
            ),
            lambda u: 0.002 + 0.005 * sin(pi * u),
            head,
            ink,
            14,
            6,
        )
    for i in range(5):
        start = P(s * (0.069 + i * 0.009), 1.438 - 0.051 * i, 0.295 + 0.016 * i)
        tube(
            lambda u: start
            + P(
                s * (0.072 * u + 0.019 * sin(6 * u)),
                (0.15 - 0.091 * i) * u + 0.052 * sin(u * pi),
                -0.207 * u + 0.042 * sin(u * 5 + i) * u,
            ),
            lambda u: 0.005 * (1 - 0.88 * u),
            group(f"Barbels.{s}"),
            gold,
            17,
            6,
        )
mesh = bpy.data.meshes.new("Current and barbels")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Rip Current Eel · Veil Coast Frontier", mesh)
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
actor.modifiers.new("Undulation", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=108, Move=40, Attack=78, Hit=22, Victory=80, Yield=58)
underside = np.array([j for j, v in enumerate(verts) if v.z < 0.625])
tags = [b.name for b in rig.data.bones]
bind = np.array([list(verts[i]) + [1.0] for i in underside])
pairs = [list(weights[i]) + [("Root", 0)] for i in underside]
bone_index = np.array([[tags.index(n) for n, w in pair[:2]] for pair in pairs])
influence = np.array([[w for n, w in pair[:2]] for pair in pairs])


def pose(name, t, p, key, beat):
    f = counts[name] * t
    wind = beat("Attack", 0.02, 21 / 78, 23 / 78, 38 / 78)
    strike = beat("Attack", 26 / 78, 40 / 78, 42 / 78, 66 / 78)
    yelp = beat("Hit", 0, 0.27, 0.39, 1)
    drop = beat("Yield", 0.06, 0.912)
    arch = beat("Victory", 0.06, 0.291, 0.71, 0.969)
    swim = float(name == "Move")
    for i, c in enumerate(stations):
        h = ease(1 - i / 7)
        lag = sin(p - i * 0.586)
        roll = Q(F, h * (0.174 * lag + 1.31 * wind + 0.52 * drop - 0.19 * arch))
        bend = Q(X, h * (-0.114 * wind + 0.162 * strike - 0.47 * arch + 0.244 * drop))
        key(
            seg(i),
            roll @ bend,
            P(
                (0.043 + 0.119 * swim) * lag * (1 - h * 0.79)
                + h * (0.235 * wind - 0.133 * yelp),
                h * (0.602 * strike - 0.222 * wind - 0.17 * yelp)
                + 0.038 * swim * sin(2 * p - i * 0.5),
                h
                * (
                    0.123 * strike
                    + 0.093 * wind
                    + 0.372 * arch
                    - 0.201 * drop
                    + 0.031 * lag
                ),
            ),
        )
    key(
        "Jaw",
        Q(
            X,
            0.063 * sin(p * 2)
            + 0.431 * beat("Attack", 0.26, 0.42, 0.435, 40 / 78)
            - 0.269 * strike
            + 0.36 * arch
            + 0.144 * yelp,
        ),
    )
    for s in sides:
        key(
            f"Pectoral.{s}",
            Q(
                Y,
                s
                * (
                    0.219 * sin(p + 0.56) + 0.533 * wind - 0.479 * strike + 0.153 * drop
                ),
            )
            @ Q(Z, s * 0.226 * sin(p)),
        )
        key(f"Barbels.{s}", Q(X, 0.164 * sin(p * 2 + s) + 0.46 * strike - 0.187 * wind))
    planes = []
    for n in tags:
        b = rig.pose.bones[n]
        parent = b.parent
        m = b.bone.matrix_local @ b.matrix_basis @ b.bone.matrix_local.inverted()
        while parent and parent.name != "Root":
            mb = parent.bone.matrix_local
            m = mb @ parent.matrix_basis @ mb.inverted() @ m
            parent = parent.parent
        planes.append(tuple(m[2]))
    surfaces = np.einsum("njk,nk,nj->n", np.array(planes)[bone_index], bind, influence)
    key("Root", Q(), Z * (0.00031 - surfaces.min()))


bake(rig, tuple(counts.values()), pose)
