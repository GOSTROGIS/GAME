"""Gnomon Stalker. Salt Waste | solar meridian and a double raptorial reach."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 17109
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(165)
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


front = paint("Dry burs", folder / "march-concepts/gnomon_stalker.webp")
rear = paint("Leaf case", folder / "march-back-paintings/gnomon_stalker-rear.webp")
for m in (front, rear):
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Specular IOR Level"].default_value = 0.265
    shader.inputs["Roughness"].default_value = 0.594


def tex(x, y):
    return (x / 560, 1 - y / 560)


sand = material("Salt", (0.536, 0.343, 0.177))
dust = material("Dried shell", (0.279, 0.144, 0.069))
hide = material("Sienna", (0.107, 0.052, 0.026))
amber = material("Tarnished copper", (0.394, 0.171, 0.047))
black = material("Ossicle", (0.036, 0.018, 0.009))
dark = material("Mouth", (0.012, 0.006, 0.004))
pupil = material("Pupil", (0.011, 0.006, 0.003))
iris = material("Compound eye", (0.681, 0.461, 0.309))
lens = material("Eye facet", (0.473, 0.278, 0.174))
glint = material("Eye reflection", (0.963, 0.878, 0.793))
gold = material("Gnomon line", (0.867, 0.571, 0.208))
for m in (pupil, iris, lens, glint, gold):
    m.roughness = 0.217
for m in (amber, gold):
    m.metallic = 0.654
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


root = V((0, 0.021, 1.034))
neck = V((0, -0.216, 1.115))
head = V((0, -0.773, 1.437))
spine = V((0, -0.014, 1.134))
tail = V((0, 0.222, 0.973))
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.169
joint("Head", head, head - Y * 0.141, "Root")
joint("Neck", neck, head)
bones["Head"].parent = bones["Neck"]
joint("Gnomon", spine, spine + Z * 0.493)
joint("Abdomen", tail, tail + Y * 0.264)
sides = (-1, 1)
legs = {}
arms = {}
for s in sides:
    x = X * s
    k = f".{s}"
    joint("Wing" + k, tail + x * 0.058, tail + x * 0.16 + Y * 0.422, "Abdomen")
    joint(
        "Antenna" + k,
        head + x * 0.046 + Z * 0.062,
        head + x * 0.286 + Z * 0.247 - Y * 0.288,
        "Head",
    )
    joint(
        "Palp" + k,
        head + x * 0.057 - Z * 0.083,
        head + x * 0.034 - Z * 0.171 - Y * 0.073,
        "Head",
    )
    a = V((s * 0.087, -0.623, 1.342))
    e = V((s * 0.224, -0.428, 0.971))
    w = V((s * 0.303, -0.969, 1.206))
    tip = V((s * 0.424, -1.326, 0.491))
    arms[s] = a, e, w, tip
    joint("Coxa" + k, a, e, "Neck")
    joint("Femur" + k, e, w, "Coxa" + k)
    joint("Hook" + k, w, tip, "Femur" + k)
    for fore in (True, False):
        label = ("Fore" if fore else "Hind") + k
        a, p, e, w = [
            V((u * s, v, z))
            for u, v, z in (
                [
                    (0.108, -0.121, 1.008),
                    (0.196, -0.181, 0.713),
                    (0.717, -0.451, 1.078),
                    (0.991, -0.812, 0.063),
                ]
                if fore
                else [
                    (0.136, 0.173, 0.945),
                    (0.198, 0.259, 0.683),
                    (0.611, 0.646, 0.957),
                    (0.868, 1.105, 0.063),
                ]
            )
        ]
        joint(label, a, p)
        joint(label + ".Thigh", p, e, label)
        joint(label + ".Lower", e, w, label + ".Thigh")
        joint(label + ".Foot", w, w + x * 0.159, label + ".Lower")
        legs[label] = a, p, e, w, s, fore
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


# Folded hulls consist of two ribbed panels meeting at a raised keel.
body = group("Root")


rust = rear.copy()
rust.name = "Rust vanes"


def hull(p, q, width, depth, w, mat=rear, patch=(286, 226), arc=0, bands=6):
    d = (q - p).normalized()
    a = d.cross(Z if abs(d.z) < 0.853 else -Y).normalized()
    b = a.cross(d)
    if b.z < 0:
        a, b = -a, -b

    def shape(t, v):
        h = tau * v
        scale = smooth([0.31, 0.834, 1, 0.91, 0.671, 0.012], t * 5)
        radius = scale * (1 + 0.062 * sin(bands * tau * t))
        return (
            p.lerp(q, t)
            + radius * (a * width * cos(h) + b * depth * sin(h))
            + Z * arc * sin(pi * t)
        )

    def skin(t, v):
        return (
            shape(t, v),
            w,
            tex(patch[0] + 32 * cos(v * tau), patch[1] + 93 * t + 13 * sin(v * tau)),
        )

    grid(42, 24, skin, mat, True)
    oval(p, a * width * 0.327, b * depth * 0.327, d * depth * 0.112, hide, w)
    for sign in (-1, 1):
        for j in range(1, bands):
            t = j / bands
            tube(
                lambda u: shape(t + 0.044 * sin(pi * u), 0.25 + sign * 0.45 * u),
                lambda u: 0.006 * sin(pi * u) ** 0.5 + 0.0009,
                w,
                hide,
                12,
                5,
            )
    tube(
        lambda u: shape(0.051 + 0.904 * u, 0.25),
        lambda t: 0.009 * sin(pi * t) ** 0.65 + 0.0008,
        w,
        dust,
        22,
        6,
    )
    return shape


hull(V((0, -0.372, 1.108)), V((0, 0.414, 0.94)), 0.207, 0.213, body)
hull(
    tail - V((0, 0.18, -0.049)),
    V((0, 1.151, 0.467)),
    0.231,
    0.211,
    group("Abdomen"),
    rear,
    (277, 339),
    0.031,
    10,
)
hull(
    head + Y * 0.029,
    neck + Y * 0.081,
    0.096,
    0.11,
    group("Neck"),
    rear,
    (291, 153),
    -0.036,
    4,
)
for s in sides:
    x = X * s
    k = f".{s}"
    # Red underwings layered like offset lanceolate leaves.
    for j in range(3):
        w = group("Wing" + k) if j != 2 else group("Abdomen")

        def point(u, v):
            width = sin(pi * u) ** 0.682 * (0.176 if j == 2 else 0.127)
            p = V((0.006, 0.13, 1.153)).lerp(
                V((0.246 - j * 0.124, 1.041 + j * 0.096, 0.42 + j * 0.106)), u
            )
            p.x += width * (0.924 + v * 0.762) + (
                0.071 * (2 - j) if j < 2 else -0.033
            ) * sin(pi * u)
            p.z += 0.094 * sin(pi * u) - width * (0.66 * v + 0.302 * v * v)
            p.x *= s
            return p

        def skin(u, v):
            return (
                point(u, 2 * v - 1),
                w,
                tex(
                    280 + s * ((11 + 47 * v) if j == 2 else (57 + 19 * v)),
                    (236 if j == 2 else 337) + (174 if j == 2 else 85) * u,
                ),
            )

        grid(26, 13, skin, rear if j == 2 else rust, s < 0)
        for v in (-1, 0, 1):
            tube(
                lambda t: point(t, v),
                lambda t: 0.003 + 0.006 * (1 - t),
                w,
                sand if j == 2 else hide,
                26,
                5,
            )
        for i in range(1, 9):
            for r in (-1, 1):
                tube(
                    lambda t: point(i * 0.099 + 0.087 * t, r * t),
                    0.0026,
                    w,
                    dust if j == 2 else black,
                    9,
                    4,
                )
                if j == 2:
                    bristle(
                        point(i * 0.103, 1),
                        x * 0.016 + Y * 0.046 - Z * 0.058,
                        0.009,
                        w,
                        hide,
                    )


# A backward curve at the root turns forward over the prothorax.
def axis(t):
    return spine + V(
        (0, -0.043 * t - 0.163 * t * t - 0.288 * t**11, 1.204 * t - 0.132 * t**12)
    )


def rad(t):
    return (0.075 * (1 - t) ** 0.687 + 0.046 * (1 - t) ** 12 + 0.002) * (
        1 + 0.136 * cos(tau * 9 * t)
    )


solar = group("Gnomon")
tube(
    axis,
    rad,
    solar,
    rear,
    82,
    11,
    lambda t, v: tex(281 + 7 * sin(v * tau), 187 - 152 * t),
)
for j in range(1, 9):
    t = j / 9
    p = axis(t)
    d = (axis(t + 0.01) - axis(t - 0.01)).normalized()
    hoop(p, d, rad(t), 0.008 * (1.3 - t), solar, hide)
    hoop(p + d * 0.01, d, rad(t), 0.003 * (1.45 - t), solar, gold)
    for s in sides:
        side = V((s * 0.766, 0.611, 0.467)).normalized()
        tip = p + side * (0.241 - 0.113 * t) + Z * (0.041 - 0.012 * t)
        line(
            p,
            tip,
            lambda u: rad(t) * 0.785 * (1 - u) ** 1.741 + 0.0005,
            solar,
            hide,
            12,
            8,
            Z * 0.023,
        )
        line(
            p - Y * 0.012 + Z * 0.015,
            tip,
            lambda u: 0.005 * (1 - u) + 0.0002,
            solar,
            amber,
            8,
            5,
            Z * 0.026,
        )
for i in range(7):
    a = tau * i / 7
    tube(
        lambda t: axis(t) + V((cos(a), sin(a), 0)) * rad(t),
        lambda t: 0.007 * (1 - t) + 0.001,
        solar,
        gold if i == 5 else hide,
        64,
        5,
    )
# Triangular face and rimmed, opalescent compound eyes.
face = group("Head")


def mask(u, v):
    h = tau * v
    r = smooth([0.001, 0.079, 0.118, 0.138, 0.114, 0.001], u * 5)
    p = head + V((r * cos(h), 0.77 * r * sin(h) - 0.091 * (1 - u), -0.139 + 0.242 * u))
    return p, face, tex(276 + 21 * cos(h), 214 - 42 * u + 6 * sin(h))


grid(23, 35, mask, rear)
tube(
    lambda t: mask(t, 0.75)[0], lambda t: 0.008 + 0.009 * sin(pi * t), face, dust, 24, 6
)
for s in sides:
    x = X * s
    k = f".{s}"
    n = (x * 0.721 - Y * 0.687 + Z * 0.103).normalized()
    a = Z.cross(n).normalized()
    b = n.cross(a)
    eye = head + x * 0.122 - Y * 0.044 + Z * 0.029
    axial = (b + x * 0.34).normalized()

    def shell(h, d, r=1):
        return eye + r * (
            a * 0.062 * cos(h) * sin(d)
            + n * 0.068 * sin(h) * sin(d)
            - axial * 0.096 * cos(d)
        )

    oval(eye - n * 0.017, a * 0.079, n * 0.059, axial * 0.112, hide, face, 22, 14)
    oval(eye, a * 0.062, n * 0.068, axial * 0.096, iris, face, 27, 18)
    for j in range(14):
        d = 0.184 + j * 0.21
        for i in range(round(13 * sin(d))):
            h = 0.133 + (i + 0.5 * (j % 2)) * 0.236 / sin(d)
            p = shell(h, d, 0.996)
            bead(p, 0.0043, rng.choice([iris, iris, lens]), face, 5)
    spot = eye + n * 0.071 - x * 0.003
    oval(spot, a * 0.017, n * 0.009, axial * 0.021, pupil, face)
    bead(spot + Z * 0.012 - Y * 0.011, 0.0059, glint, face)
    tube(
        lambda t: shell(1.624 + t * 1.532, 2.184 + 0.35 * sin(pi * t), 1.049),
        0.0031,
        face,
        glint,
        12,
        5,
    )
    for i in range(3):
        tube(
            lambda t: mask(
                0.273 + 0.18 * i + t * 0.231, 0.75 + s * (0.026 + t * 0.133)
            )[0],
            lambda t: 0.0005 + 0.0043 * sin(pi * t),
            face,
            sand,
            14,
            5,
        )
        bead(mask(0.656 - 0.141 * i, 0.75 + s * 0.061)[0], 0.006, black, face)
    cheek = head + x * 0.084 - Y * 0.061 - Z * 0.061
    line(
        cheek,
        head + Z * 0.079 - Y * 0.078,
        lambda u: 0.004 + 0.005 * sin(pi * u),
        face,
        sand,
        10,
        7,
        -Y * 0.031,
    )
    jaw = head + x * 0.057 - Z * 0.083
    line(
        jaw,
        head + x * 0.009 - Y * 0.117 - Z * 0.163,
        lambda t: 0.021 * (1 - t) ** 0.69 + 0.0004,
        group("Palp" + k),
        black,
        12,
        8,
        x * 0.013,
    )
    bead(jaw - Y * 0.022, 0.022, hide, face)
    base = head + x * 0.046 + Z * 0.062
    antenna = group("Antenna" + k)

    def feeler(t):
        return (
            base
            + x * (0.433 * t - 0.062 * sin(pi * t))
            - Y * (0.473 * t)
            + Z * (0.186 * t + 0.197 * sin(pi * t))
        )

    tube(feeler, lambda t: 0.0085 * (1 - t) ** 0.678 + 0.0017, antenna, amber, 33, 7)
    bead(base, 0.023, hide, face)
    for j in range(15):
        t = j * 0.063 + 0.021
        bead(feeler(t), 0.0113 - 0.008 * t, black, antenna, 6)


# Flexor sheaths, small spurs, copper hinge caps.
def shaft(p, q, r, w, arc, barb=None, edge=False):
    d = (q - p).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)

    def point(t):
        return p.lerp(q, t) + arc * sin(pi * t)

    def radius(t):
        return r * smooth(
            (
                [0.822, 1, 0.896, 0.748, 0.639, 0.768]
                if not edge
                else [0.864, 0.981, 0.713, 0.369, 0.182, 0.006]
            ),
            t * 5,
        )

    tube(
        point,
        radius,
        w,
        front,
        26,
        11,
        lambda t, v: tex(321 + 11 * sin(v * tau), 268 + 51 * t + 8 * cos(v * tau)),
    )
    for i in range(5):
        v = tau * i / 5
        tube(
            lambda t: point(t) + (a * sin(v) + b * cos(v)) * radius(t),
            lambda t: 0.098 * radius(t),
            w,
            amber if i == 1 else hide,
            22,
            4,
        )
    if barb:
        for j in range(9):
            t = 0.117 + j * 0.089
            length = r * (1.719 + 0.536 * (j % 3 == 0)) * (1 - 0.91 * t if edge else 1)
            bristle(
                point(t) + barb * radius(t) * 0.587,
                barb * length + d * r * 0.712,
                r * 0.246,
                w,
                black,
                barb * r * 0.19,
            )
    bead(p, r * 0.91, hide, w, 12)
    for side in (-1, 1):
        v = d.cross(Y if abs(d.y) < 0.61 else Z).normalized() * side
        bead(p + v * r * 0.781, r * 0.384, amber, w, 9)
        bead(p + v * r * 1.041, r * 0.185, black, w, 7)


for label, (a, p, e, w, s, fore) in legs.items():
    x = X * s
    shaft(a, p, 0.056, group(label), x * 0.018)
    shaft(p, e, 0.043, group(label + ".Thigh"), Z * 0.021, -Z)
    shaft(
        e,
        w,
        0.038,
        group(label + ".Lower"),
        x * 0.014,
        (x - Z * 0.24).normalized(),
        True,
    )
    fw = group(label + ".Foot")
    h = x * 0.795 + Y * (-0.607 if fore else 0.607)
    bead(w, 0.025, black, fw)
    middle = w + h * 0.053 - Z * 0.046
    line(w, middle, 0.012, fw, hide, 6, 6, -Z * 0.005)
    for j in (-1, 1):
        toe = middle + h * 0.101 + Z.cross(h) * j * 0.032 - Z * 0.0156
        line(
            middle, toe, lambda t: 0.013 * (1 - t) + 0.001, fw, black, 11, 6, Z * 0.007
        )
        bead(middle, 0.0166, black, fw)
for s, (a, e, w, tip) in arms.items():
    x = s * X
    k = f".{s}"
    shaft(a, e, 0.057, group("Coxa" + k), x * 0.043)
    shaft(e, w, 0.056, group("Femur" + k), Z * 0.027, -Z)
    shaft(w, tip, 0.046, group("Hook" + k), -Y * 0.032, Y, True)
    line(
        tip,
        tip + Y * 0.066 - Z * 0.055,
        lambda t: 0.012 * (1 - t) + 0.0002,
        group("Hook" + k),
        black,
        10,
        6,
        -Z * 0.019,
    )
mesh = bpy.data.meshes.new("Thorned gnomon")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Gnomon Stalker · Salt Waste Frontier", mesh)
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
actor.modifiers.new("Sundial", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=100, Move=36, Attack=80, Hit=20, Victory=78, Yield=56)


def pose(name, t, p, key, beat):
    def atk(a, b, c, d):
        return beat("Attack", a / 80, b / 80, c / 80, d / 80)

    sway = sin(p) if name == "Idle" else 0
    walk = name == "Move"
    step = sin(p) * walk
    turn = atk(5, 21, 27, 36)
    flare = atk(18, 28, 36, 53)
    brace = atk(17, 29, 29, 36)
    thrust = atk(29, 38, 38, 64)
    recoil = atk(38, 41, 43, 54)
    shock = beat("Hit", 0, 0.221, 0.239, 0.942)
    rise = beat("Victory", 0.051, 0.428)
    chant = rise * sin(p * 3)
    rest = beat("Yield", 0.089, 0.803)
    spin = (
        Q(Z, 0.032 * sway + 0.088 * step - 0.249 * turn + 0.102 * shock + 0.222 * rest)
        @ Q(
            X,
            0.026 * sway
            + 0.047 * step
            - 0.184 * brace
            + 0.063 * thrust
            - 0.301 * shock
            - 0.213 * rise
            + 0.254 * rest,
        )
        @ Q(Y, 0.032 * step + 0.072 * turn - 0.121 * shock + 0.299 * rest)
    )
    shift = V(
        (
            0.037 * sway + 0.051 * step - 0.051 * turn - 0.134 * shock + 0.157 * rest,
            0.032 * step + 0.127 * brace - 0.437 * thrust + 0.19 * shock + 0.066 * rest,
            0.032 * sway
            + 0.041 * step**2
            - 0.109 * brace
            - 0.073 * thrust
            - 0.064 * shock
            + 0.121 * rise
            - 0.314 * rest,
        )
    )
    key("Root", spin, shift)
    key(
        "Gnomon",
        Q(
            Y,
            0.067 * sway
            - 0.043 * step
            + 0.582 * turn
            - 0.172 * thrust
            + 0.145 * recoil
            + 0.236 * shock
            - 0.159 * rise
            - 0.633 * rest,
        )
        @ Q(
            X,
            0.051 * step
            - 0.253 * turn
            + 0.278 * thrust
            - 0.186 * recoil
            - 0.241 * shock
            + 0.298 * rise
            + 0.088 * chant
            + 0.247 * rest,
        )
        @ Q(Z, 0.772 * turn - 0.219 * thrust),
    )
    bow = Q(
        X,
        0.042 * sway
        + 0.061 * step
        - 0.152 * turn
        + 0.194 * thrust
        - 0.307 * shock
        - 0.151 * rise
        + 0.246 * rest,
    ) @ Q(Z, 0.163 * turn - 0.093 * step - 0.214 * shock)
    key("Neck", bow)
    key(
        "Head",
        Q(Z, 0.199 * sway + 0.086 * turn - 0.263 * shock + 0.312 * rise - 0.451 * rest)
        @ Q(
            Y,
            -0.127 * sway
            + 0.208 * step
            - 0.391 * turn
            + 0.278 * shock
            - 0.169 * chant
            + 0.491 * rest,
        )
        @ Q(
            X,
            -0.118 * step
            + 0.242 * turn
            - 0.169 * thrust
            + 0.232 * shock
            + 0.12 * rise
            + 0.32 * rest,
        ),
    )
    key(
        "Abdomen",
        Q(Z, -0.064 * sway + 0.167 * step + 0.121 * turn + 0.319 * shock - 0.317 * rest)
        @ Q(
            X,
            -0.088 * sway
            - 0.164 * step
            + 0.122 * brace
            + 0.159 * thrust
            + 0.328 * shock
            + 0.233 * rise
            + 0.13 * rest,
        ),
    )
    for s in sides:
        k = f".{s}"
        key(
            "Wing" + k,
            Q(
                Z,
                -s
                * (
                    0.032 * sway
                    + 0.057 * step
                    + 0.799 * flare
                    + 0.148 * recoil
                    + 0.419 * shock
                    + 0.884 * rise
                    + 0.141 * chant
                    + 0.102 * rest
                ),
            )
            @ Q(
                X,
                0.031 * step
                + 0.639 * flare
                + 0.218 * shock
                + 0.927 * rise
                + 0.144 * chant
                - 0.146 * rest,
            ),
        )
        key(
            "Antenna" + k,
            Q(
                Z,
                s
                * (
                    0.176 * sway
                    - 0.208 * step
                    + 0.293 * turn
                    - 0.417 * thrust
                    + 0.264 * shock
                    - 0.211 * chant
                    - 0.219 * rest
                ),
            )
            @ Q(
                X,
                0.102 * sway * s
                + 0.157 * step
                + 0.342 * brace
                - 0.187 * thrust
                + 0.286 * shock
                - 0.224 * rise
                + 0.327 * rest,
            ),
        )
        key(
            "Palp" + k,
            Q(
                Y,
                s
                * (
                    0.311 * sway
                    + 0.169 * step
                    + 0.294 * brace
                    + 0.217 * thrust
                    - 0.293 * shock
                    + 0.257 * chant
                    - 0.159 * rest
                ),
            ),
        )
        a, e, w, tip = arms[s]
        reach = atk(29 if s > 0 else 31, 38, 38, 59 if s > 0 else 63)
        aim = Q(
            X,
            0.071 * sway * s
            + 0.167 * step * s
            + 0.412 * brace
            - 0.214 * shock
            - 0.612 * rise
            + 0.207 * chant * s
            + 0.116 * rest,
        ) @ Q(
            Y,
            -s
            * (
                0.067 * step
                + 0.264 * turn
                + 0.337 * shock
                + 0.162 * rise
                + 0.173 * rest
            ),
        )
        coxa = aim.slerp(
            (e - a).rotation_difference(V((s * 0.119, -0.274, -0.326))), reach
        )
        fore = (
            aim
            @ Q(
                X,
                0.162 * sway
                + 0.206 * step * s
                - 0.466 * brace
                + 0.331 * shock
                - 0.399 * rise
                - 0.416 * rest,
            )
        ).slerp((w - e).rotation_difference(V((s * 0.039, -0.561, 0.194))), reach)
        hook = (
            aim
            @ Q(
                X,
                -0.076 * sway
                + 0.101 * step * s
                + 0.452 * brace
                + 0.539 * shock
                + 0.413 * rise
                + 0.176 * chant
                + 0.961 * rest,
            )
        ).slerp((tip - w).rotation_difference(V((-s * 0.184, -0.722, -0.322))), reach)
        key("Coxa" + k, bow.inverted() @ coxa)
        key("Femur" + k, coxa.inverted() @ fore)
        key("Hook" + k, fore.inverted() @ hook)
    for label, (a, c, e, w, s, foreleg) in legs.items():
        phase = p + pi * (s * (1 if foreleg else -1) < 0)
        stride = max(0, sin(phase)) ** 2 * walk
        first = 25 if s > 0 else 31
        last = 47 if s > 0 else 55
        advance = atk(first, first + 6, last, last + 8) if foreleg else 0
        lift = (
            atk(first, first + 3, first + 3, first + 6)
            + atk(last, last + 4, last + 4, last + 8)
            if foreleg
            else 0
        )
        foot = w + V(
            (
                s * 0.024 * stride,
                0.187 * cos(phase) * walk - 0.381 * advance,
                0.143 * stride + 0.169 * lift,
            )
        )
        start = root + shift + spin @ (a - root)
        upper = Q(
            X, (-0.19 if foreleg else 0.344) * thrust + 0.15 * s * step + 0.299 * rest
        ) @ Q(Y, -s * (0.169 * brace + 0.178 * shock + 0.671 * rest))
        key(label, spin.inverted() @ upper)
        u, v = e - c, w - e
        axis = foot - start - upper @ (c - a)
        unit = axis.normalized()
        slip = unit * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= slip
        bias = u.normalized() - v.normalized()
        bend = (bias - unit * unit.dot(bias)).normalized()
        length = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        joint = unit * length + bend * max(0, u.length_squared - length**2) ** 0.5
        thigh = u.rotation_difference(joint)
        shin = v.rotation_difference(axis - joint)
        key(label + ".Thigh", upper.inverted() @ thigh, upper.inverted() @ slip)
        key(label + ".Lower", thigh.inverted() @ shin)
        key(label + ".Foot", shin.inverted() @ Q(X, 0.183 * stride))


bake(rig, tuple(counts.values()), pose)
