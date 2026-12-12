"""Tide Tassel. Veil Coast | satin bell, milky ruffles and trailing filaments."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 28357
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(6742)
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


front = paint("Black satin", folder / "march-concepts/tide_tassel.webp")
rear = paint("Frill lining", folder / "march-back-paintings/tide_tassel-rear.webp")


def tex(x, y):
    return (x / 560, 1 - y / 560)


def luminous(name, col, alpha, glow):
    m = material(name, col)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*col, 1)
    bs.inputs["Roughness"].default_value = 0.353
    if alpha < 1:
        m.surface_render_method = "BLENDED"
        bs.inputs["Alpha"].default_value = alpha
    bs.inputs["Emission Color"].default_value = (*col, 1)
    bs.inputs["Emission Strength"].default_value = glow
    return m


def curtain(src, name, a, rough):
    m = src.copy()
    m.name = name
    bs = m.node_tree.nodes["Principled BSDF"]
    m.surface_render_method = "BLENDED"
    bs.inputs["Alpha"].default_value = a
    bs.inputs["Roughness"].default_value = rough
    return m


def matte(m, r):
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Specular IOR Level"].default_value = 0.281
    bs.inputs["Roughness"].default_value = r


matte(front, 0.313)
matte(rear, 0.511)
frill = curtain(rear, "Organza", 0.476, 0.492)
silk = curtain(front, "Pearly ruffle", 0.545, 0.415)
veil = luminous("Violet hem", (0.276, 0.217, 0.343), 0.431, 0.083)
pearl = luminous("Tassel", (0.766, 0.641, 0.553), 1, 0.268)
white = luminous("Thread", (0.929, 0.812, 0.734), 1, 0.347)
ivory = luminous("Veil", (0.739, 0.613, 0.553), 0.464, 0.206)
honey = luminous("Honey", (0.667, 0.362, 0.171), 1, 0.149)
dark = material("Indigo", (0.019, 0.014, 0.026))
bronze = material("Burnished thread", (0.321, 0.197, 0.109))
bronze.metallic = 0.453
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


root = V((0, 0, 1.746))
head = root + Z * 0.053
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.137
joint("Head", head, head + Z * 0.221)
joint("Skirt", root, root - Z * 0.092)
# Chains are solved from relative fluid acceleration, not scaled to reach.
arms = {}
for i in range(18):
    main = i < 8
    j = i if main else i - 8
    n = 8 if main else 10
    a = tau * (j + (0 if main else 0.35)) / n
    d = X * sin(a) - Y * cos(a)
    r = (0.119 + 0.071 * (i % 2)) if main else 0.429
    p = root + d * r + Z * (0.043 if main else 0.031)
    length = (
        (1.602, 1.439, 1.526, 1.374, 1.546, 1.327, 1.465, 1.525)[j]
        if main
        else rng.uniform(1.116, 1.483)
    )
    count = 7 if main else 5
    parent = "Root"
    for z in range(count):
        name = f"Tassel.{i}.{z}"
        joint(
            name,
            p - Z * (length * z / count),
            p - Z * (length * (z + 1) / count),
            parent,
        )
        parent = name
    arms[i] = p, length, count, d, a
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


# The rolled rim is intentionally irregular, with twelve large billows
# interrupted by small flutes. Inner layers glow through the lower edge.
def cap(t, a, layer=0):
    a += 0.095 * sin(t * 5 + 0.74 * (0 if layer == 1 else layer)) + 0.041 * cos(
        5 * a
    ) * sin(pi * t)
    phase = 12 * a + 1.781 * (0 if layer == 1 else layer) + 0.614 * t
    folds = (
        0.041 * cos(phase)
        + 0.017 * cos(2 * phase + 0.626)
        + 0.009 * cos(3 * phase - 0.311)
    )
    r = smooth([0, 0.257, 0.363, 0.461, 0.517, 0.642, 0.673], 6 * t)
    r += folds * (t + 0.426 * sin(pi * t)) + 0.018 * sin(4 * a) * t
    h = (
        (0.497 - 0.504 * t + 0.071 * sin(pi * t))
        + 0.053 * cos(phase - 0.469) * t**1.8
        + 0.026 * cos(5 * a + 0.712) * t
        - 0.03 * sin(2 * a + 0.423) * t
    )
    r *= (1, 0.962, 0.859, 0.731, 0.462)[layer]
    h = (
        h * (1, 0.851, 0.765, 0.724, 0.686)[layer]
        - (0, 0.069, 0.104, 0.136, 0.175)[layer]
    )
    return root + V((r * cos(a), r * sin(a), h))


def bell_weight(t):
    return mix("Head", "Skirt", ease((t - 0.31) / 0.671))


for j, m in enumerate([front, veil, frill, rear, ivory]):

    def panel(t, v):
        a = tau * v
        p = cap(t, a, j)
        if j == 0:
            # Paint sampled along the dark ribs from crown to satin lip.
            u = 317 + 106 * cos(a) * t
            y = 19 + 74 * t - 11 * sin(3 * a) * t
        else:
            u = 286 + 81 * cos(a) * t
            y = 97 + 42 * t + 9 * sin(a)
        return p, bell_weight(t), tex(u, y)

    grid(32 if j == 0 else 18, 168, panel, m, True)
    tube(
        lambda t: cap(1, t * tau, j),
        0.0047 if j < 2 else 0.0035,
        bell_weight(1),
        [dark, pearl, honey, pearl, white][j],
        184,
        5,
    )
    for i in range(12):
        a = tau * i / 12
        if j < 3:
            tube(
                lambda t: cap(0.062 + t * 0.938, a, j),
                lambda t: 0.0003 + 0.0041 * sin(pi * t) ** 0.6,
                lambda t: bell_weight(0.062 + t * 0.938),
                bronze if j == 0 else pearl,
                27,
                5,
            )
        if j == 0:
            for k in range(4):
                t = 0.551 + 0.123 * k
                p = cap(t, a)
                bead(p, 0.006 if k == 3 else 0.004, honey, bell_weight(t), 6)
                tube(
                    lambda u: cap(t + u * 0.081, a + 0.108 * u),
                    lambda v: 0.0024 * (1 - v) + 0.0002,
                    bell_weight(t),
                    bronze,
                    7,
                    4,
                )
        if j == 2:
            p = cap(1, a, j)
            bead(p, 0.011, honey, bell_weight(1), 7)
# Layered inner rosette between the trailing oral arms.
for j in range(12):
    a = j * tau / 12

    def petal(t, v):
        h = a + 0.288 * (v - 0.5) + 0.123 * sin(t * pi)
        r = 0.078 + 0.233 * t**0.613 + 0.042 * sin(v * tau) * t
        p = root + V(
            (r * cos(h), r * sin(h), 0.169 - 0.427 * t + 0.048 * cos(tau * v) * t)
        )
        return p, group("Root"), tex(277 + 49 * (v - 0.5), 156 + 61 * t)

    grid(14, 8, petal, frill)
    tube(lambda t: petal(1, t)[0], 0.0036, group("Root"), pearl, 10, 4)
for i, (p, length, count, d, a) in arms.items():
    b = Z.cross(d)

    def arm(t):
        h = 0.055 * (0.36 + t)
        return (
            p
            - Z * length * t
            + h * (d * sin(11 * t + i) + b * cos(13 * t + i)) * sin(pi * t)
            + d * t * 0.039
        )

    def weight(t):
        u = max(0, min(count - 1, t * count - 0.5))
        z = min(count - 2, int(u))
        return mix(f"Tassel.{i}.{z}", f"Tassel.{i}.{z+1}", u - z)

    if i < 8:
        tube(arm, lambda t: 0.016 * (1 - t) ** 0.571 + 0.001, weight, pearl, 48, 7)
        for s in (-1, 1):

            def ribbon(t, v):
                h = 13 * t + a + 0.439 * sin(23 * t) + s * 0.731
                x = d * cos(h) + b * sin(h)
                y = d * sin(h) - b * cos(h)
                curl = 48 * t + a + 0.741 * v
                width = (0.083 + 0.034 * sin(15 * t + i)) * (1 - t) ** 0.491
                span = v * width * (1 + 0.38 * sin(curl))
                point = (
                    arm(t)
                    + x * span
                    + y * v * width * 0.394 * cos(curl)
                    + Z * v * width * 0.439 * sin(curl + 1.048)
                )
                return (
                    point,
                    weight(t),
                    tex(275 + 24 * v + 14 * sin(t * tau), 156 + 216 * t),
                )

            grid(76, 8, ribbon, silk if s > 0 else ivory, s < 0)
            tube(
                lambda t: ribbon(t, 1)[0],
                lambda t: 0.0039 * (1 - t) ** 0.529 + 0.0005,
                weight,
                white,
                81,
                5,
            )
            for j in range(9):
                u = 0.052 + j * 0.102
                tube(
                    lambda t: ribbon(u + 0.026 * t, t)[0],
                    0.0019,
                    weight(u + 0.012),
                    pearl,
                    6,
                    4,
                )
        bead(arm(1), 0.005, white, weight(1), 6)
    else:
        for s in (-1, 1):

            def strand(t):
                return (
                    arm(t)
                    + s * b * 0.053 * sin(t * 18 + a)
                    + d * 0.039 * sin(16 * t + a)
                )

            tube(
                strand,
                lambda t: 0.0047 * (1 - t) ** 0.531 + 0.0007,
                weight,
                pearl if s > 0 else ivory,
                47,
                5,
            )
            for j in range(7):
                t = 0.078 + 0.127 * j
                bead(
                    strand(t),
                    0.0068 * (1 - t) + 0.002,
                    white if j % 2 else honey,
                    weight(t),
                    6,
                )
mesh = bpy.data.meshes.new("Sea lace")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Tide Tassel · Veil Coast Frontier", mesh)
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
actor.modifiers.new("Oral arms", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=112, Move=42, Attack=88, Hit=20, Victory=84, Yield=64)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)

    def atk(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    pulse = sin(2 * p) if name == "Idle" else sin(p) if name == "Move" else 0
    drift = sin(p) if name == "Idle" else 0
    swim = name == "Move"
    fill = atk(4, 25, 26, 36)
    cast = atk(26, 40, 40, 65)
    foam = atk(40, 45, 47, 56)
    shock = beat("Hit", 0, 0.234, 0.252, 0.986)
    wake = beat("Hit", 0.162, 0.481, 0.53, 1)
    rise = beat("Victory", 0.042, 0.324)
    surge = rise * sin(3 * p)
    sink = beat("Yield", 0.086, 0.886)
    curl = beat("Yield", 0, 0.642)
    travel = V(
        (
            0.102 * drift + 0.072 * swim * sin(p) + 0.078 * shock + 0.214 * sink,
            0.033 * pulse
            + 0.113 * fill
            - 0.748 * cast
            + 0.202 * shock
            + 0.118 * rise
            + 0.116 * sink,
            0.061 * pulse
            + 0.046 * drift
            + 0.133 * fill
            - 0.451 * cast
            + 0.068 * foam
            + 0.13 * shock
            + 0.133 * rise
            + 0.091 * surge
            - 0.607 * sink,
        )
    )
    spin = (
        Q(
            Z,
            0.169 * drift
            + 0.14 * swim * pulse
            - 0.177 * fill
            + 0.169 * shock
            + 0.514 * rise
            + 0.214 * sink,
        )
        @ Q(
            X,
            -0.048 * pulse
            + 0.113 * swim * pulse
            - 0.188 * fill
            + 0.147 * cast
            - 0.199 * shock
            + 0.153 * surge
            + 0.267 * sink,
        )
        @ Q(Y, 0.085 * drift + 0.134 * shock + 0.202 * sink)
    )
    key("Root", spin, travel)
    key(
        "Head",
        Q(
            Y,
            0.041 * pulse + 0.042 * fill - 0.086 * shock + 0.107 * surge + 0.312 * sink,
        ),
        Z * (0.021 * pulse + 0.063 * fill - 0.077 * cast - 0.139 * sink),
    )
    key(
        "Skirt",
        Q(
            X,
            0.084 * pulse
            + 0.022 * fill
            - 0.092 * cast
            + 0.124 * shock
            + 0.093 * surge
            - 0.08 * sink,
        ),
    )

    def scale(n, width, height):
        b = rig.pose.bones[n]
        b.scale = (width, height, width)
        b.keyframe_insert("scale", frame=f)

    width = (
        1
        + 0.086 * pulse
        - 0.176 * fill
        + 0.188 * cast
        - 0.116 * foam
        - 0.144 * shock
        + 0.066 * wake
        + 0.098 * surge
        + 0.119 * sink
    )
    scale("Head", 1 + 0.53 * (width - 1), 1 - 0.3 * (width - 1) - 0.493 * sink)
    scale("Skirt", width, 1 - 0.5 * (width - 1) - 0.414 * sink)
    # Filter the pressure impulse from the bell outward. Each segment carries
    # the previous segment's endpoint, conserving the length of its arc.
    for i, (point, length, count, d, a) in arms.items():
        parent = spin
        main = i < 8
        for z in range(count):
            u = (z + 0.5) / count
            phase = p * (1 if swim else 2) - u * 4.31 + 0.357 * i
            flow = sin(phase) if swim or name == "Idle" else 0
            pull = atk(3 + u * 4, 19 + u * 5, 26 + u * 4, 34 + u * 4)
            spray = atk(26 + u * 5, 35 + u * 5, 40 + 0.6 * u, 56 + u * 9)
            tailwind = atk(41 + u * 5, 53 + u * 6, 57 + u * 6, 74 + u * 6)
            pressure = beat(
                "Hit",
                0.025 + 0.26 * u,
                0.266 + 0.223 * u,
                0.29 + 0.207 * u,
                0.742 + 0.251 * u,
            )
            lateral = (
                (0.195 if main else 0.213) + 0.109 * sin(a * 3 + u * 5) + 0.094 * flow
            )
            lateral += 0.538 * rise + 0.171 * surge + 0.59 * pressure
            lateral += curl * (0.217 + 1.793 * u**1.716)
            lateral *= 1 - pull
            lateral -= pull * (0.059 if main else 0.284) * (0.64 + u)
            sweep = Q(Z, 0.967 * d.x + 0.328 * sin(a * 2)) @ (-Y)
            angle = (0.972 + 0.337 * u) if main else (0.721 + 0.317 * u)
            lift = (
                d * lateral
                + X * (0.137 * flow + 0.069 * drift + 0.118 * pressure)
                + Y * (0.23 * swim + 0.071 * pulse + 0.237 * tailwind)
            )
            lift = lift.lerp(sweep * angle, spray)
            direction = (
                Q(Z.cross(lift).normalized(), -lift.length) @ (-Z)
                if lift.length
                else -Z
            )
            # Twist is independent of bending. This gives the two ruffles opposite
            # phases without allowing the hanging bead to move off the tip.
            absolute = (-Z).rotation_difference(direction) @ Q(
                Z,
                0.267 * flow
                + 0.156 * pull
                + 0.62 * spray
                + 0.34 * pressure
                + 0.359 * surge
                + 0.164 * curl,
            )
            key(f"Tassel.{i}.{z}", parent.inverted() @ absolute)
            parent = absolute


bake(rig, tuple(counts.values()), pose)
