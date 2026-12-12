"""Brineglass Limpet. Veil Coast | bottle ribs, varnished folds and a travelling pedal wave."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 36658
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(5619)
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


front = paint("Bottle ribs", folder / "march-concepts/brineglass_limpet.webp")
rear = paint("Salt foot", folder / "march-back-paintings/brineglass_limpet-rear.webp")
weed = rear.copy()
weed.name = "Old weed"
for m in (front, rear, weed):
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Specular IOR Level"].default_value = 0.347
    bs.inputs["Roughness"].default_value = 0.268 if m == front else 0.363


def tex(x, y):
    return (x / 560, 1 - y / 560)


jade = material("Glass lip", (0.084, 0.11, 0.051))
foam = material("Salt line", (0.603, 0.527, 0.331))
umber = material("Deep groove", (0.047, 0.033, 0.019))
shell = material("Shell chip", (0.413, 0.324, 0.263))
russet = material("Barnacle", (0.172, 0.064, 0.041))
coral = material("Orange feeler", (0.746, 0.148, 0.023))
tangerine = material("Feeler tip", (0.954, 0.291, 0.046))
stripe = material("Stalk stripe", (0.386, 0.058, 0.012))
honey = material("Lower lip", (0.516, 0.286, 0.134))
pupil = material("Pupil", (0.013, 0.005, 0.003))
glint = material("Eye reflection", (0.946, 0.836, 0.741))
for m in (pupil, coral, tangerine, jade, honey):
    m.roughness = 0.197
glass = material("Brine glaze", (0.119, 0.344, 0.203))
glass.use_nodes = True
glass.surface_render_method = "BLENDED"
shader = glass.node_tree.nodes["Principled BSDF"]
shader.inputs["Base Color"].default_value = (0.019, 0.094, 0.061, 1)
shader.inputs["Roughness"].default_value = 0.126
shader.inputs["Alpha"].default_value = 0.248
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


root = V((0, 0, 0.107))
pivot = V((0, 0.018, 0.333))
head = V((0, -0.598, 0.193))
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.114
joint("Shell", pivot, pivot + Z * 0.361)
joint("Head", head, head - Y * 0.218)
sides = (-1, 1)


def feeler(s, t):
    return V(
        (
            s * (0.074 + 0.36 * t),
            -0.791 - 0.467 * t,
            0.203 + 0.302 * t + 0.151 * sin(pi * t),
        )
    )


for s in sides:
    for j in range(4):
        joint(
            f"Feeler.{s}.{j}",
            feeler(s, j / 4),
            feeler(s, (j + 1) / 4),
            "Head" if j == 0 else f"Feeler.{s}.{j-1}",
        )
    joint(
        f"Barbel.{s}",
        head + X * s * 0.098 - Y * 0.184,
        head + X * s * 0.209 - Y * 0.311 - Z * 0.071,
        "Head",
    )
for j in range(11):
    p = V((0, -0.77 + 1.779 * j / 10, 0.054))
    joint(f"Foot.{j}", p, p + Z * 0.069)
# Tapered, leaning cap, fluted longitudinally with five raised growth rims.
courses = (0.067, 0.268, 0.494, 0.699, 0.834, 0.924)


def cap(t, a):
    scale = (1 - t) ** 1.17
    r = (0.661 + 0.023 * sin(7 * a) + 0.022 * sin(22 * a + 0.292)) * scale
    edge = sum(
        0.041 * (1 - u) ** 0.42 * max(0, 1 - abs(t - u) / (0.039 - 0.021 * u)) ** 2
        for u in courses
    )
    r += edge + (0.019 * cos(31 * a + 0.614 * t) + 0.007 * sin(62 * a)) * scale
    h = (
        0.328
        + 1.046 * t
        - 0.122 * sin(a) * (1 - t)
        + (0.016 * cos(11 * a) + 0.013 * sin(23 * a)) * scale
    )
    return V((r * cos(a), 0.027 + 0.475 * t**0.869 + r * sin(a) * 1.105, h))


wrack = {}
for j in range(9):
    a = 0.661 + j * 0.227
    p = cap(0.561 - 0.121 * (j % 3), a)
    q = V((0.611 * cos(a), 0.216 + 0.673 * sin(a), 0.143 + 0.041 * (j % 2)))
    wrack[j] = p, q
    joint(f"Wrack.{j}", p, q, "Shell")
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
rigid = group("Shell")
face = group("Head")


def outer(t, a):
    p = cap(t, a)
    return p + V((0.008 * cos(a), 0.008 * sin(a), 0.003)) * (1 - t)


def glaze(t, v):
    a = tau * v
    return outer(t, a), rigid, (t, v)


def cone(t, v):
    a = tau * v
    return (
        cap(t, a),
        rigid,
        tex(179 - 44 * t + cos(a) * 119 * (1 - t), 255 - 201 * t - 21 * sin(a)),
    )


grid(79, 132, cone, front)
grid(79, 132, glaze, glass)
for i in range(31):
    a = tau * i / 31
    tube(
        lambda t: outer(t, a),
        lambda t: 0.008 * (1 - t) ** 0.462 + 0.0002,
        rigid,
        jade if i % 4 else foam,
        45,
        6,
    )
    for j in range(7):
        t = 0.066 + j * 0.113
        if rngf(0, 1) < 0.71:
            bead(outer(t, a), rngf(0.006, 0.012) * (1 - t) ** 0.6, foam, rigid, 6)
for t in courses:
    tube(
        lambda v: outer(t, tau * v),
        lambda v: (0.013 + 0.004 * sin(v * tau * 31)) * (1 - t) ** 0.583,
        rigid,
        jade,
        128,
        6,
    )
    tube(
        lambda v: outer(t, tau * v) + Z * 0.007 * (1 - t),
        0.0029 * (1 - t) ** 0.42,
        rigid,
        foam,
        127,
        4,
    )


def lip(u, v):
    a = tau * v
    p = cap(0, a)
    point = p.lerp(pivot - Z * 0.074, u) - Z * 0.033 * sin(pi * u)
    return point, rigid, tex(292 + 32 * cos(a), 309 + 41 * u)


grid(8, 122, lip, rear, True)
tube(lambda t: cap(0, t * tau), 0.021, rigid, foam, 141, 7)
tube(lambda t: cap(0, t * tau) + Z * 0.014, 0.012, rigid, jade, 141, 6)


# Barnacles open away from the ribs, with fluted plates and a sunken operculum.
def barnacle(p, n, r):
    x = n.orthogonal().normalized()
    y = n.cross(x)

    def wall(u, v):
        a = tau * v
        edge = (
            smooth([1, 0.942, 0.661, 0.389, 0.288], 4 * u)
            * r
            * (1 + 0.159 * cos(a * 9))
        )
        h = smooth([-0.23, 0.129, 0.57, 0.696, 0.33], 4 * u)
        return p + x * cos(a) * edge + y * sin(a) * edge + n * r * h, rigid, (u, v)

    grid(6, 20, wall, rng.choice((shell, russet)))
    for j in range(9):
        tube(
            lambda t: wall(0.756 * t, j / 9)[0],
            lambda t: r * (0.077 - 0.052 * t),
            rigid,
            foam,
            4,
            4,
        )
    oval(
        p + n * r * 0.426,
        x * r * 0.426,
        y * r * 0.426,
        n * r * 0.097,
        umber,
        rigid,
        8,
        5,
    )


for j in range(33):
    a = rngf(0, tau)
    t = rngf(0.029, 0.282) if j < 27 else rngf(0.31, 0.63)
    n = (V((cos(a), sin(a), 0.563))).normalized()
    r = rngf(0.024, 0.077) * (1 - t)
    barnacle(outer(t, a), n, r)
    if j % 3 == 0:
        barnacle(outer(t + 0.041, a + 0.096), n, 0.63 * r)


# A muscular crawling foot. The contact band can lift locally on each wave.
def footbone(t):
    u = t * 10
    j = min(9, int(u))
    return mix(f"Foot.{j}", f"Foot.{j+1}", u - j)


def foot(t, v):
    a = tau * v
    r = smooth(
        [0.007, 0.229, 0.344, 0.408, 0.416, 0.398, 0.376, 0.334, 0.274, 0.178, 0.005],
        t * 10,
    )
    h = smooth(
        [0.032, 0.301, 0.447, 0.523, 0.491, 0.452, 0.362, 0.307, 0.23, 0.144, 0.031],
        t * 10,
    )
    x = r * cos(a) * (1 + 0.073 * sin(t * 61 + a * 3)) * (1 - 0.32 * sin(a))
    y = -0.77 + 1.779 * t
    z = 0.0004 + h * (max(0, sin(a) + 0.617) / 1.617) ** 1.23
    p = V((x, y, z))
    return p, footbone(t), tex(282 + 78 * cos(a), 334 + 149 * t - 24 * sin(a))


grid(90, 44, foot, rear, True)
for end in (0, 1):

    def terminal(u, v):
        p, w, uv = foot(end, v)
        center = V((0, p.y, 0.015))
        return p.lerp(center, u), w, uv

    grid(4, 44, terminal, rear, end == 1)

for s in sides:
    for j in range(4):
        v = 0.496 + 0.023 * j if s < 0 else 1.004 - 0.023 * j
        tube(
            lambda t: foot(t, v)[0],
            lambda t: 0.0007 + 0.011 * sin(pi * t),
            footbone,
            rear,
            73,
            6,
            lambda t, u: tex(251 + 23 * u, 356 + 119 * t),
        )
    for i in range(104):
        t, v = rngf(0.054, 0.947), rngf(0.001, 0.093)
        p = foot(t, v if s > 0 else 0.5 - v)[0]
        bead(
            p,
            rngf(0.003, 0.013),
            rng.choice((honey, foam, shell, rear)),
            footbone(t),
            6,
        )


# The broad head merges with the mantle through finely pleated shoulders.
def muzzle(t, v):
    a = tau * v
    r = smooth([0.008, 0.132, 0.188, 0.219, 0.232, 0.251, 0.186], t * 6)
    h = smooth([0.004, 0.081, 0.105, 0.127, 0.138, 0.142, 0.126], t * 6)
    q = 1 + 0.027 * sin(57 * t + 3 * a) + 0.018 * cos(16 * a)
    p = head + V(
        (r * cos(a) * q, -0.347 + 0.613 * t, h * sin(a) * q + 0.052 * t - 0.019)
    )
    return (
        p,
        mix("Head", "Foot.2", ease((t - 0.558) * 2.28)),
        tex(379 + 32 * cos(a), 333 - 31 * t - 13 * sin(a)),
    )


grid(41, 35, muzzle, front, True)
for s in sides:
    x = X * s
    for j in range(6):
        v = 0.479 + j * 0.018 if s < 0 else 0.021 - j * 0.018
        tube(
            lambda t: muzzle(0.111 + t * 0.74, v)[0],
            lambda t: 0.003 + 0.003 * sin(t * pi),
            lambda t: muzzle(0.111 + t * 0.74, v)[1],
            rear,
            26,
            6,
            lambda t, v: tex(266 + 12 * v, 313 + 54 * t),
        )
    for j in range(28):
        t = rngf(0.206, 0.563)
        v = rngf(0.094, 0.234)
        p = muzzle(t, v if s > 0 else 0.5 - v)[0]
        bead(p, rngf(0.003, 0.009), rng.choice((honey, stripe, shell)), face, 6)

    def weight(t):
        v = max(0, min(3, t * 4 - 0.5))
        j = min(2, int(v))
        return mix(f"Feeler.{s}.{j}", f"Feeler.{s}.{j+1}", v - j)

    def width(t):
        return (0.012 + 0.029 * (1 - t) ** 4 + 0.007 * (1 - t)) * (
            1 + 0.051 * cos(t * 84)
        )

    tube(lambda t: feeler(s, t), width, weight, coral, 56, 11)
    bead(feeler(s, 0), 0.055, coral, face, 15)
    for j in range(14):
        t = 0.067 + 0.064 * j
        d = (feeler(s, t + 0.001) - feeler(s, t - 0.001)).normalized()
        hoop(
            feeler(s, t), d, width(t), 0.0022, weight(t), stripe if j % 2 else tangerine
        )
    p = feeler(s, 1)
    w = weight(1)
    bead(p, 0.022, tangerine, w, 16)
    n = (x * 0.39 - Y * 0.91 + Z * 0.136).normalized()
    bead(p + n * 0.013, 0.013, pupil, w, 13)
    bead(p + n * 0.023 + Z * 0.005, 0.0039, glint, w, 8)
    q = head - Y * 0.186 + x * 0.089
    line(
        q,
        q + x * 0.164 - Y * 0.201 - Z * 0.104,
        lambda t: 0.026 * (1 - t) ** 0.698 + 0.001,
        group(f"Barbel.{s}"),
        honey,
        16,
        9,
        Z * 0.032,
    )
    for j in range(17):
        a = j * pi / 17
        bead(
            head - Y * 0.182 + x * 0.121 * cos(a) + Z * (0.073 * sin(a) + 0.009),
            rngf(0.004, 0.016),
            honey,
            face,
            7,
        )
for j in range(3):
    tube(
        lambda t: head
        + X * (0.218 * t - 0.109)
        - Y * (0.238 + 0.103 * sin(pi * t))
        + Z * (0.029 * sin(pi * t) - 0.055 - 0.009 * j),
        0.008,
        face,
        umber if j == 1 else honey,
        14,
        7,
    )
# Strips of old kelp caught under barnacles trail off the lee side.
for j, (p, q) in wrack.items():
    d = q - p
    x = d.cross(Z).normalized()
    b = d.normalized().cross(x)
    w = group(f"Wrack.{j}")

    def point(t, v):
        a = 6 * t + j
        axis = p.lerp(q, t) - b * 0.119 * sin(pi * t) + x * 0.044 * sin(14 * t + j)
        width = (
            0.061
            * (0.714 + 0.173 * cos(22 * t) + 0.182 * sin(48 * t))
            * sin(pi * t) ** 0.552
        )
        return (
            axis + width * ((x * cos(a) + b * sin(a)) * v + b * 0.316 * sin(v * pi)),
            w,
            tex(432 + 12 * v, 164 + 91 * t),
        )

    grid(36, 8, lambda t, v: point(t, 2 * v - 1), weed)
    tube(lambda t: point(t, 0)[0], lambda t: 0.006 * (1 - t) + 0.001, w, umber, 32, 5)
    tube(lambda t: point(t, 1)[0], 0.002, w, honey, 32, 4)
mesh = bpy.data.meshes.new("Bottle-green cap")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Brineglass Limpet · Veil Coast Frontier", mesh)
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
actor.modifiers.new("Surf", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=110, Move=50, Attack=86, Hit=22, Victory=82, Yield=62)


def pose(name, t, p, key, beat):
    def atk(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    idle = sin(p) if name == "Idle" else 0
    walk = name == "Move"
    pace = sin(p) * walk
    rock = atk(4, 15, 16, 27)
    peel = atk(16, 25, 26, 34)
    rush = atk(25, 39, 39, 79)
    stop = atk(39, 44, 45, 57)
    skid = atk(31, 39, 40, 48)
    hurt = beat("Hit", 0, 0.257, 0.278, 0.959)
    cower = beat("Hit", 0.139, 0.497, 0.516, 1)
    rise = beat("Victory", 0, 0.361)
    ring = sin(3 * p) * rise
    sink = beat("Yield", 0.05, 0.837)
    key(
        "Root",
        Q(Z, 0.039 * pace - 0.048 * rock + 0.143 * hurt - 0.213 * sink),
        V(
            (
                0.024 * pace + 0.064 * rock - 0.096 * hurt,
                -1.067 * rush + 0.119 * hurt + 0.077 * peel,
                0,
            )
        ),
    )
    # The foot unseals from rear to front just as the shell pitches downhill.
    for j in range(11):
        u = j / 10
        angle = 2 * p + tau * 1.557 * u
        wave = max(0, sin(angle)) ** 2 * walk
        peeloff = atk(
            15 + 7 * (1 - u), 22 + 5 * (1 - u), 24 + 6 * (1 - u), 34 + 3 * (1 - u)
        ) * ease((u - 0.21) * 2)
        returnstep = atk(46, 52, 72, 81) * max(0, sin(5 * p + tau * 1.4 * u)) ** 2
        key(
            f"Foot.{j}",
            Q(),
            V(
                (
                    0.008 * idle * sin(pi * u),
                    0.047 * walk * cos(angle) + 0.082 * peeloff + 0.057 * returnstep,
                    0.051 * wave + 0.139 * peeloff + 0.046 * returnstep,
                )
            ),
        )
    shellturn = Q(
        Y,
        0.034 * idle
        + 0.046 * pace
        + 0.286 * rock
        - 0.063 * peel
        - 0.079 * stop
        + 0.119 * hurt
        - 0.073 * ring
        + 0.214 * sink,
    ) @ Q(
        X,
        0.023 * idle
        + 0.031 * pace
        - 0.236 * rock
        + 0.169 * peel
        + 0.168 * skid
        - 0.061 * stop
        - 0.084 * hurt
        - 0.119 * rise
        + 0.184 * sink,
    )
    key(
        "Shell",
        shellturn,
        V(
            (
                0.012 * idle + 0.042 * rock,
                0.029 * pace - 0.072 * skid + 0.048 * stop,
                0.016 * idle
                + 0.027 * pace
                + 0.091 * rock
                + 0.114 * peel
                + 0.048 * skid
                + 0.034 * hurt
                + 0.088 * rise
                - 0.048 * sink,
            )
        ),
    )
    nod = Q(
        Z, 0.197 * idle + 0.113 * pace + 0.207 * rock - 0.216 * hurt + 0.259 * rise
    ) @ Q(
        X,
        -0.071 * idle
        + 0.064 * pace
        + 0.087 * rock
        - 0.121 * peel
        - 0.051 * rush
        + 0.056 * stop
        + 0.137 * hurt
        - 0.297 * rise
        + 0.121 * sink,
    )
    key(
        "Head",
        nod,
        V(
            (
                0.021 * pace,
                0.042 * pace
                + 0.073 * rock
                - 0.079 * rush
                + 0.143 * hurt
                + 0.054 * cower
                - 0.043 * rise
                + 0.147 * sink,
                0.023 * idle
                + 0.016 * pace
                + 0.027 * peel
                + 0.036 * rise
                - 0.017 * sink,
            )
        ),
    )
    for s in sides:
        key(
            f"Barbel.{s}",
            Q(
                Z,
                s
                * (
                    0.183 * idle
                    + 0.311 * pace
                    + 0.273 * rock
                    - 0.178 * skid
                    + 0.169 * hurt
                    + 0.338 * ring
                    + 0.391 * sink
                ),
            )
            @ Q(X, -0.13 - 0.106 * rise - 0.21 * sink),
        )
        parent = nod
        for j in range(4):
            delay = j * 0.653
            fling = atk(23 + delay, 31 + delay, 34 + delay, 39)
            slack = atk(39, 43 + delay, 44 + delay, 56 + delay)
            turn = Q(
                Z,
                s
                * (
                    0.109 * idle
                    + 0.121 * pace
                    + 0.418 * rock
                    + 0.171 * peel
                    + 0.224 * fling
                    - 0.496 * skid
                    + 0.274 * slack
                    + 0.424 * hurt
                    + 0.156 * cower
                    + 0.339 * ring
                    + 0.324 * sink
                ),
            ) @ Q(
                X,
                0.192 * idle * s
                + 0.127 * pace * s
                - 0.207 * rock
                - 0.419 * fling
                + 0.271 * skid
                - 0.39 * slack
                + 0.164 * hurt
                + 0.141 * cower
                - 0.412 * rise
                + 0.217 * ring
                + 0.493 * sink,
            )
            key(f"Feeler.{s}.{j}", parent.inverted() @ turn)
            parent = turn
    for j in wrack:
        phase = j * 0.577
        lag = atk(22 + j * 0.522, 34 + j * 0.586, 39, 52 + j * 0.891)
        sway = sin(p + phase) * (walk or name == "Idle")
        wind = Q(Y, 0.079 * sway - 0.221 * rock + 0.137 * hurt - 0.171 * sink) @ Q(
            X, 0.121 * sway - 0.062 * rock + 0.46 * lag + 0.049 * ring + 0.226 * sink
        )
        key(f"Wrack.{j}", shellturn.inverted() @ wind)


bake(rig, tuple(counts.values()), pose)
