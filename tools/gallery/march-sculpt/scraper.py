"""Surf Scraper. Veil Coast | sand fans, shell teeth, ribbed whip tail."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 26395
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(8681)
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
            (
                patch[0] + 0.033 * cos(a) * sin(pi * u),
                patch[1] + 0.028 * sin(a) * sin(pi * u) + 0.041 * (u - 0.5),
            ),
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


front = paint("Storm skin", folder / "march-concepts/surf_scraper.webp")
rear = paint("Tide freckles", folder / "march-back-paintings/surf_scraper-rear.webp")
for m in (front, rear):
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Specular IOR Level"].default_value = 0.326
    bs.inputs["Roughness"].default_value = 0.431


def tex(x, y):
    return (x / 560, 1 - y / 560)


shell = material("Pale shell", (0.724, 0.526, 0.351))
rootmat = material("Tooth root", (0.283, 0.148, 0.084))
sand = material("Wet sand", (0.281, 0.194, 0.116))
foam = material("Sea foam", (0.837, 0.711, 0.592))
dark = material("Gill", (0.038, 0.018, 0.014))
pupil = material("Pupil", (0.007, 0.004, 0.003))
iris = material("Iris", (0.411, 0.234, 0.068))
black = material("Socket", (0.042, 0.026, 0.019))
glint = material("Eye reflection", (0.978, 0.931, 0.768))
stone = material("Dapple", (0.148, 0.114, 0.091))
rust = material("Burnt umber", (0.247, 0.121, 0.056))
for m in (iris, pupil, glint, shell):
    m.roughness = 0.197
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = V((0, 0, 0))
bones["Root"].tail = Z * 0.211


def joint(n, a, b, parent="Root"):
    j = bones.new(n)
    j.head = a
    j.tail = b
    j.parent = bones[parent]


origin = V((0, 0, 0.236))
head = V((0, -0.486, 0.214))
bones["Root"].head = origin
bones["Root"].tail = origin + Z * 0.137
joint("Head", head, head - Y * 0.343)
joint("Mouth", head - Z * 0.062, head - Y * 0.286 - Z * 0.062, "Head")
sides = (-1, 1)
for s in sides:
    for i in range(5):
        a = V((s * (0.193 + 0.256 * i), 0.021, 0.215))
        joint(
            f"Wing.{s}.{i}",
            a,
            a + s * X * 0.256,
            "Root" if i == 0 else f"Wing.{s}.{i-1}",
        )
    joint(
        f"Spiracle.{s}", head + s * X * 0.193, head + s * X * 0.193 + Z * 0.103, "Head"
    )
    for j in range(8):
        a = V((s * 0.673, -0.642, 0.181))
        joint(f"Spray.{s}.{j}", a, a + Z * 0.071)
waypoints = [
    V(q)
    for q in [
        (0, 0.476, 0.243),
        (0.053, 0.821, 0.221),
        (0.076, 1.087, 0.216),
        (-0.042, 1.421, 0.289),
        (-0.246, 1.683, 0.434),
        (-0.529, 1.833, 0.581),
        (-0.812, 1.78, 0.612),
        (-1.038, 1.615, 0.579),
        (-1.107, 1.384, 0.456),
        (-1.044, 1.163, 0.297),
    ]
]


def tail(t):
    return smooth(waypoints, t * 9)


for i in range(18):
    joint(
        f"Tail.{i}",
        tail(i / 18),
        tail((i + 1) / 18),
        "Root" if not i else f"Tail.{i-1}",
    )
bpy.ops.object.mode_set(mode="OBJECT")
rngf = rng.uniform


def bead(p, r, m, w, n=8):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def line(p, q, r, w, m, steps=1, l=5, arc=Z * 0):
    tube(lambda t: p.lerp(q, t) + arc * sin(pi * t), r, w, m, steps, l)


def bristle(p, d, r, w, m, curve=-Z * 0.006):
    line(p, p + d, lambda t: r * (1 - t) ** 1.58 + 0.00009, w, m, 3, 4, curve)


def hoop(p, d, r, t, w, m):
    a = d.orthogonal().normalized()
    b = d.normalized().cross(a)
    tube(lambda u: p + r * (a * cos(tau * u) + b * sin(tau * u)), t, w, m, 17, 6)


body = group("Root")
face = group("Head")
# A lenticular keel maintains broad contact as the fins peel away.
oval(
    V((0, -0.066, 0.1374)),
    X * 0.311,
    Y * 0.544,
    Z * 0.137,
    rear,
    body,
    32,
    16,
    tex(292, 205),
)


def skinbone(u, v, s):
    shift = ease((0.34 - v) / 0.224) * ease((0.249 - u) / 0.137)
    x = (u * 1.51 - 0.193) / 0.256
    z = max(0, min(4, x - 0.51))
    i = min(3, int(z))
    a = ease((x + 0.238) / 0.914)
    return (
        ("Root", (1 - a) * (1 - shift)),
        ("Head", (1 - a) * shift),
        (f"Wing.{s}.{i}", a * (1 - z + i)),
        (f"Wing.{s}.{i+1}", a * (z - i)),
    )


def foil(u, v, s, d=1):
    leading = smooth(
        [
            -1.052,
            -1.083,
            -0.908,
            -0.814,
            -0.778,
            -0.709,
            -0.599,
            -0.428,
            -0.196,
            0.066,
            0.326,
        ],
        u * 10,
    )
    trailing = smooth(
        [0.763, 0.689, 0.549, 0.597, 0.658, 0.685, 0.652, 0.617, 0.571, 0.505, 0.326],
        u * 10,
    )
    y = leading + (trailing - leading) * v
    x = s * 1.51 * u
    line = (
        0.176
        + 0.227 * u**3
        + 0.049 * sin(9 * u + 0.59) * (0.21 + u)
        + 0.054 * cos(8 * v + u * 3) * u
        + 0.024 * cos(17 * v) * u
    )
    b = sin(pi * v) ** 0.767 * (1 - u**8) ** 0.457
    core = 0.282 * (1 - ease(u * 2.051))
    h = 0.014 + b * (
        0.081 * (1 - u)
        + (0.164 if d < 0 else core) * (1 - ease(u * 3.296) if d < 0 else 1)
    )
    z = line + d * h
    if d > 0:
        z += (
            0.012 * sin(29 * v + 12 * u) * sin(pi * v)
            + 0.061 * cos(u * 12) * b * (1 - u)
            + 0.073 * (1 - u) * sin(pi * v * 1.12)
        )
    else:
        z = max(0.023, z)
    return V((x, y, z))


def sharktooth(p, d, a, r, w, curve=Z * 0.007):
    x = d.normalized()
    b = d.cross(a).normalized()
    a = b.cross(x)

    def point(t, v):
        c = p + d * t + curve * sin(pi * t)
        h = tau * v
        radius = r * (1 - t) ** 0.785 * (1 + 0.19 * sin(6 * t))
        return c + (a * cos(h) + b * 0.631 * sin(h)) * radius, w, (t, v)

    grid(7, 8, point, shell)
    oval(p, a * r * 1.16, b * r * 0.93, x * r * 0.766, rootmat, w, 10, 6)
    line(
        p + b * r * 0.62,
        p + d,
        lambda t: 0.0026 * (1 - t) + 0.00014,
        w,
        foam,
        6,
        4,
        curve,
    )


for s in sides:
    x = s * X
    for d in (1, -1):

        def skin(u, v):
            p = foil(u, v, s, d)
            return (
                p,
                skinbone(u, v, s),
                (
                    tex(281 + s * 229 * u, 246 - 105 * v + 9 * sin(pi * u))
                    if d > 0
                    else tex(359 + 51 * u, 265 + 32 * v)
                ),
            )

        grid(49, 42, skin, rear if d > 0 else front, s * d > 0)
    for v in (0, 1):

        def join(t, h):
            p = foil(t, v, s, 1).lerp(foil(t, v, s, -1), h)
            return p, skinbone(t, v, s), tex(318 + 28 * t, 318 + 6 * h)

        grid(49, 2, join, front, (v == 1) == (s > 0))
        tube(
            lambda t: foil(t, v, s) - Z * 0.014,
            lambda t: 0.019 + 0.009 * (1 - t),
            lambda t: skinbone(t, v, s),
            front,
            61,
            9,
            lambda t, h: tex(339 + 32 * t, 311 + 8 * sin(h * tau)),
        )
    for j in range(26):
        u = 0.213 + 0.779 * (j / 26) ** 0.896
        p = foil(u, 0, s)
        tangent = (foil(u + 0.002, 0, s) - foil(u - 0.002, 0, s)).normalized()
        n = tangent.cross(Z) * s
        direction = (n - Z * (0.52 + 0.217 * sin(8 * u))).normalized() * rngf(
            0.093, 0.167
        )
        sharktooth(
            p - Z * 0.008,
            direction,
            tangent,
            rngf(0.026, 0.041),
            skinbone(u, 0, s),
            Z * 0.013,
        )
    for j in range(14):
        u = 0.227 + 0.738 * j / 14
        p = foil(u, 1, s)
        sharktooth(
            p,
            (Y * 0.054 + Z * 0.041 + x * 0.038) * rngf(0.639, 1.166),
            X,
            0.016,
            skinbone(u, 1, s),
        )
    for j in range(171):
        u, v = rngf(0.064, 0.932), rngf(0.029, 0.97)
        r = rngf(0.003, 0.012)
        p = foil(u, v, s)
        oval(
            p,
            X * r,
            Y * r,
            Z * r * 0.344,
            rng.choice([shell, rootmat, stone, rust]),
            skinbone(u, v, s),
            6,
            4,
        )
    # Low radiating ridges between irregular dapples.
    for j in range(9):

        def rib(t):
            return (0.113 + t * 0.861, 0.435 + (j - 4) * (0.029 + 0.071 * t))

        tube(
            lambda t: foil(*rib(t), s),
            lambda t: 0.007 * sin(pi * t) ** 0.561 + 0.0009,
            lambda t: skinbone(*rib(t), s),
            rear,
            26,
            5,
            lambda t, u: tex(136 + 83 * t, 156 + 15 * u),
        )
    for j in range(5):
        v = 0.238 + j * 0.047
        tube(
            lambda t: foil(0.051 + 0.159 * t, v + 0.018 * sin(pi * t), s, -1),
            0.011,
            lambda t: skinbone(0.051 + 0.159 * t, v, s),
            dark,
            15,
            5,
        )
# Rounded eye mounds and a moving spiracle behind each eye.
for s in sides:
    x = s * X
    n = (x * 0.622 - Y * 0.664 + Z * 0.41).normalized()
    a = Z.cross(n).normalized()
    b = n.cross(a)
    p = V((s * 0.216, -0.742, 0.393))
    oval(
        p - n * 0.089,
        a * 0.126,
        b * 0.113,
        n * 0.112,
        front,
        face,
        22,
        16,
        tex(281, 286),
    )
    oval(p, a * 0.062, b * 0.051, n * 0.046, black, face, 22, 16)
    oval(p + n * 0.032, a * 0.043, b * 0.041, n * 0.027, iris, face, 22, 15)
    for i in range(30):
        r = a * sin(tau * i / 30) + b * cos(tau * i / 30)
        line(
            p + n * 0.058 + r * 0.017,
            p + n * 0.047 + r * 0.035,
            0.00128,
            face,
            rng.choice([rootmat, foam, rust]),
        )
    oval(p + n * 0.058, a * 0.021, b * 0.03, n * 0.009, pupil, face)
    bead(p + n * 0.067 + b * 0.009 + a * 0.004, 0.0055, glint, face)
    tube(
        lambda t: p + n * 0.016 + a * 0.069 * cos(pi * t) + b * 0.047 * sin(pi * t),
        0.012,
        face,
        front,
        22,
        7,
        lambda t, v: tex(218 + 39 * t, 267 + 13 * v),
    )
    q = V((s * 0.258, -0.563, 0.45))
    oval(
        q - Z * 0.037,
        X * 0.081,
        Y * 0.126,
        Z * 0.057,
        rear,
        face,
        21,
        13,
        tex(344, 177),
    )
    oval(q, X * 0.046, Y * 0.085, Z * 0.016, dark, face)
    oval(
        q + x * 0.018,
        X * 0.036,
        Y * 0.079,
        Z * 0.025,
        rear,
        group(f"Spiracle.{s}"),
        18,
        12,
        tex(313, 169),
    )
    for i in range(3):
        tube(
            lambda t: p.lerp(V((s * 0.153, -1.071, 0.191)), t)
            + x * 0.018 * i
            + Z * 0.031 * sin(pi * t),
            lambda t: 0.009 * (1 - t) + 0.001,
            face,
            front,
            19,
            6,
            lambda t, v: tex(211 + 23 * t, 312 + 11 * v),
        )
# Dark crescent mouth recedes under the paired lobes of the snout.
oval(
    V((0, -0.849, 0.154)),
    X * 0.244,
    Y * 0.171,
    Z * 0.089,
    front,
    face,
    26,
    16,
    tex(179, 321),
)
oval(V((0, -0.962, 0.138)), X * 0.194, Y * 0.084, Z * 0.033, dark, face)
for s in sides:
    tube(
        lambda t: V(
            (
                (t - 0.5) * 0.409,
                -1.032 + 0.067 * (2 * t - 1) ** 2,
                0.136 + s * 0.024 + 0.011 * cos(tau * t),
            )
        ),
        0.016,
        face if s > 0 else group("Mouth"),
        front,
        32,
        9,
        lambda t, v: tex(201 + 56 * t, 319 + 17 * v),
    )


def tailbone(t):
    u = min(17, max(0, t * 18 - 0.5))
    i = min(16, int(u))
    return mix(f"Tail.{i}", f"Tail.{i+1}", u - i)


def size(t):
    return smooth(
        [0.166, 0.122, 0.081, 0.061, 0.043, 0.031, 0.023, 0.015, 0.009, 0.001], t * 9
    )


tube(
    tail,
    size,
    tailbone,
    front,
    81,
    17,
    lambda t, v: tex(358 + 54 * t, 277 + 22 * cos(tau * v)),
)
for i in range(36):
    t = 0.033 + 0.906 * i / 36
    tangent = (tail(t + 0.005) - tail(t - 0.005)).normalized()
    side = tangent.cross(Z).normalized()
    n = side.cross(tangent)
    r = size(t)
    if i % 2 == 0:
        hoop(tail(t), tangent, r, r * 0.071, tailbone(t), stone)
    for a in (0, 1, -1):
        if a and i % 2 == 0:
            continue
        h = (n + side * a * 2.03).normalized()
        p = tail(t) + h * r * 0.946
        d = (tangent * 0.686 + h) * min(0.083, r * 1.546)
        sharktooth(p, d, tangent.cross(h), min(0.017, r * 0.388), tailbone(t))
for j in range(9):
    v = 0.397 + 0.433 * j / 9
    p = foil(0, v, 1)
    sharktooth(p, Y * 0.061 + Z * (0.064 + 0.04 * sin(j * 0.472)), X, 0.023, body)
# Splashes emerge from the two margins then fall back to the wet sand.
for s in sides:
    for j in range(8):
        p = V((s * 0.673, -0.642, 0.181))
        w = group(f"Spray.{s}.{j}")
        for k in range(11):
            q = p + V((rngf(-0.086, 0.086), rngf(-0.062, 0.062), rngf(-0.056, 0.062)))
            bead(q, rngf(0.005, 0.019), foam if k % 4 == 0 else sand, w, 6)
mesh = bpy.data.meshes.new("Tide comb")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Surf Scraper · Veil Coast Frontier", mesh)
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
actor.modifiers.new("Littoral", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=100, Move=38, Attack=82, Hit=20, Victory=78, Yield=54)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])

    def atk(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    active = name in ("Idle", "Move")
    walk = name == "Move"
    drift = sin(p) * active
    gather = atk(4, 15, 16, 23)
    fan = atk(16, 23, 25, 32)
    load = atk(20, 28, 28, 36)
    sweep = atk(28, 37, 37, 61)
    trail = atk(37, 44, 46, 66)
    shock = beat("Hit", 0, 0.248, 0.263, 0.953)
    rise = beat("Victory", 0, 0.316)
    wave = rise * sin(3 * p)
    fall = beat("Yield", 0, 0.793)
    spin = Q(
        Z,
        0.047 * drift
        + 0.056 * walk * drift
        + 0.161 * load
        - 1.118 * sweep
        - 0.066 * trail
        + 0.191 * shock
        - 0.274 * rise
        + 0.16 * fall,
    )
    shift = V(
        (
            0.061 * drift - 0.076 * sweep - 0.119 * shock,
            0.044 * gather
            + 0.143 * load
            - 0.937 * sweep
            + 0.191 * shock
            + 0.113 * fall,
            0,
        )
    )
    key("Root", spin, shift)
    key(
        "Head",
        Q(
            X,
            -0.039 * drift
            - 0.109 * gather
            + 0.051 * fan
            - 0.108 * load
            - 0.029 * sweep
            - 0.139 * shock
            - 0.173 * rise
            + 0.058 * fall,
        )
        @ Q(Z, 0.037 * drift + 0.152 * sweep - 0.096 * shock),
    )
    key(
        "Mouth",
        Q(
            X,
            0.021 * drift
            + 0.096 * gather
            + 0.078 * sweep
            + 0.091 * rise
            + 0.057 * shock,
        ),
    )
    for s in sides:
        key(
            f"Spiracle.{s}",
            Q(
                Y,
                s
                * (
                    0.13 * drift
                    + 0.249 * gather
                    + 0.231 * sweep
                    - 0.147 * shock
                    + 0.19 * rise
                    + 0.174 * fall
                ),
            ),
        )
        parent = Q()
        for j in range(5):
            u = j / 4
            stroke = sin(p - 2.162 * u + 0.36 * s) * active
            lift = (
                0.176
                + 0.116 * stroke
                + 0.107 * walk * stroke
                + 0.304 * gather
                - 0.112 * fan
                + 0.22 * load * s
                + 0.244 * shock
                + 0.387 * rise
                + 0.212 * wave
                - 0.093 * fall
            )
            lift += 0.093 * (1 - u) * sweep + 0.161 * trail * u
            lift = max(0.054, lift)
            cut = atk(27 + u * 2, 35 + u * 2, 37, 53 + u * 7)
            absolute = Q(
                Z, (-0.163 - 0.094 * u if s > 0 else 0.106) * cut + 0.073 * s * drift
            ) @ Q(Y, -s * (lift - 0.169 * u))
            key(f"Wing.{s}.{j}", parent.inverted() @ absolute)
            parent = absolute
        for j in range(8):
            namep = f"Spray.{s}.{j}"
            h = max(0, min(1, (f - 15 - 0.9 * j) / 13)) if name == "Attack" else 0
            spray = atk(15 + 0.9 * j, 16 + 0.9 * j, 26 + 0.9 * j, 28 + 0.9 * j)
            key(
                namep,
                Q(Y, s * 4 * h * spray),
                V(
                    (
                        s * (0.31 + 0.077 * j) * h,
                        -0.31 * h - 0.047 * j * h,
                        -0.081 + 0.364 * h * (1 - h) * 4,
                    )
                )
                * spray,
            )
            b = rig.pose.bones[namep]
            b.scale = (0.0001 + spray,) * 3
            b.keyframe_insert("scale", frame=f)
    parent = Q()
    for j in range(18):
        u = j / 17
        ripple = sin(p - u * 4.9) * active
        flick = atk(22 + u * 13, 34 + u * 14, 38 + u * 14, 63 + u * 15)
        wag = (
            0.124 * ripple
            + 0.293 * ripple * walk
            - 0.19 * gather
            - 0.249 * load
            + 0.403 * flick
            - 0.41 * shock
            + 0.46 * rise
            + 0.199 * wave
            - 0.393 * fall
        )
        tilt = (
            0.057 * ripple
            + 0.104 * gather
            + 0.184 * flick
            + 0.228 * rise
            + 0.134 * shock
        )
        absolute = Q(Z, wag) @ Q(X, tilt * (1 - u))
        key(f"Tail.{j}", parent.inverted() @ absolute)
        parent = absolute


bake(rig, tuple(counts.values()), pose)
