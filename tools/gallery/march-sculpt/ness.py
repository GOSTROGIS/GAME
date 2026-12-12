"""Iona Ness, peat cutter of Dunmire. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Iona Ness"]
# The studio scan fused the poncho and hands into the draped chest.
# Retain the rig and recover her asymmetry from the measured facial points.
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)

bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name.startswith("Rear drape"):
        bones.remove(bone)


def joint(name, pos, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.head = V(pos)
    bone.tail = bone.head + 0.071 * Z
    bone.parent = bones[parent] if parent else None


pivot = V((0, -0.049, 1.621))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.508), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.157, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.185, 0.003, 1.366), "Spine")
    joint(
        "Forearm" + k,
        (-0.311, -0.19, 1.064) if s < 0 else (0.334, -0.021, 1.047),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.059, -0.354, 0.861) if s < 0 else (0.176, -0.309, 1.132),
        "Forearm" + k,
    )
joint("Implement", (-0.002, 0, 1), "Hand.1")
bones["Implement"].head = bones["Hand.1"].head
bones["Implement"].tail = bones["Implement"].head + 0.093 * Z
origin = bones["Hand.1"].head.copy()
axis = (bones["Hand.-1"].head - origin).normalized()
joint("Toe", origin + 1.398 * axis, "Implement")
joint("Shawl", (-0.193, 0.106, 1.258), "Spine")
joint("Tails", (0.171, 0.125, 1.06), "Root")
joint("Brooch", (-0.009, -0.177, 1.354), "Spine")
joint("Bun", (-0.049, 0.057, 1.657), "Head")
for i in range(8):
    joint(f"Peat.{i}", (0, 0, 1.159), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(843)
front = paint("Sundown", folder / "march-concepts/iona_ness.webp")
back = paint("Peat bog", folder / "march-back-paintings/iona_ness-rear.webp")
for surface in (front, back):
    surface.node_tree.nodes.get("Principled BSDF").inputs[
        "Roughness"
    ].default_value = 0.932
leather = material("Worn boot", (0.049, 0.024, 0.017))
hemp = material("Coir", (0.237, 0.139, 0.079))
umber = material("Oiled oak", (0.127, 0.061, 0.032))
rust = material("Rust", (0.169, 0.043, 0.019))
brass = material("Tarnished brass", (0.351, 0.171, 0.049))
brass.metallic = 0.636
iron = material("Steel", (0.139, 0.123, 0.109))
iron.metallic = 0.627
flesh = material("Ruddy", (0.258, 0.124, 0.085))
ink = material("Crease", (0.027, 0.009, 0.005))


def cloth(name, fn, n, m, mat, dye):
    obj = b.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (lambda x, y: (x / 627, 1 - y / 627))(
            *dye((i % (n + 1)) / n, (i // (n + 1)) / m)
        ),
    )
    return obj


def profile(name, pos, rows, mat, dye=None, n=30, turn=Q()):
    def surf(u, v):
        z, w, d, y = rows[round(v * (len(rows) - 1))]
        return pos + turn @ V((w * sin(tau * u), y - d * cos(tau * u), z))

    if dye:
        return cloth(name, surf, n, len(rows) - 1, mat, dye)
    return b.grid(name, surf, n, len(rows) - 1, mat)


def globe(name, p, r, mat, n=16, turn=Q()):
    def point(u, v):
        t = pi * (v - 0.5)
        return p + turn @ V(
            (r[0] * sin(tau * u) * cos(t), -r[1] * cos(tau * u) * cos(t), r[2] * sin(t))
        )

    b.grid(name, point, n, n // 2, mat)


def spin(name, p, pairs, mat, n=24, turn=Q()):
    profile(name, p, [(z, r, r, 0) for z, r in pairs], mat, None, n, turn)


def band(name, p, w, d, r, mat, turn=Q()):
    b.tube(
        name,
        lambda u: p + turn @ V((w * sin(tau * u), -d * cos(tau * u), 0)),
        lambda u: r,
        mat,
        40,
    )


def line(a, c, r, mat):
    b.tube("Binding", lambda u: a.lerp(c, u), lambda u: r, mat, 5)


b.bone = "Root"
body = profile(
    "Hips",
    V(),
    [(0.835, 0.155, 0.112, 0), (0.942, 0.191, 0.138, 0), (1.091, 0.161, 0.125, 0)],
    back,
    lambda u, v: (270 + 25 * sin(tau * u), 329 - 55 * v),
)

# Laced leather boots beneath the skirt.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Foot" + k
    p = V((0.157 * s, 0.067 * s, 0))
    q = Q(Z, 0.241 * s)
    profile(
        "Work boot",
        p,
        [
            (0, 0, 0, -0.073),
            (0, 0.077, 0.16, -0.073),
            (0.026, 0.082, 0.166, -0.073),
            (0.048, 0.08, 0.166, -0.073),
            (0.071, 0.079, 0.158, -0.071),
            (0.094, 0.073, 0.122, -0.048),
            (0.139, 0.065, 0.079, -0.005),
            (0.178, 0.064, 0.077, 0),
            (0.208, 0.078, 0.081, 0),
            (0.239, 0.073, 0.08, 0),
            (0.28, 0.076, 0.081, 0),
        ],
        back,
        lambda u, v: (317 + s * 52 + 17 * sin(tau * u), 601 - v * 47),
        36,
        q,
    )
    band("Sole welt", p + q @ V((0, -0.073, 0.024)), 0.079, 0.164, 0.005, leather, q)
    for j in range(5):
        h = 0.099 + j * 0.024
        for side in (-1, 1):

            def lace(t):
                a = side * (t - 0.5) * 1.608
                return p + q @ V(
                    (
                        0.073 * sin(a),
                        -(0.079 + 0.054 * exp(-j * 2)) * cos(a),
                        h + 0.027 * t,
                    )
                )

            b.tube("Criss-cross tie", lace, lambda t: 0.0038, leather, 13)
            globe("Eyelet", lace(0), (0.006, 0.006, 0.006), iron, 10)
    for n, limb in enumerate(("Thigh", "Shin")):
        b.bone = limb + k
        a = points[b.bone]
        end = points[("Shin", "Foot")[n] + k]
        line(a, end, 0.068 if n else 0.087, leather)
        globe("Knee", a, (0.074, 0.079, 0.081), leather, 12)


# Irregular hems with hanging yarns and a cord along the unbroken folds.
def ravel(fn, count, mat, fringe):
    b.tube("Seam", lambda t: fn(t, 1), lambda t: 0.0032, mat, count * 2)
    for i in range(count):
        start = (i + rng.uniform(0.16, 0.84)) / count
        p = fn(start, 0.983)
        w = rng.uniform(0.002, 0.008)
        length = rng.uniform(0.016, 0.084)

        def strand(t):
            return p + V(
                (
                    0.007 * t * sin(i + t * 6),
                    0.003 * t * sin(i * 2 + t * 7),
                    -t * length,
                )
            )

        b.tube(
            "Ragged wool",
            strand,
            lambda t: w * (1 - 0.94 * t),
            fringe if i % 4 else mat,
            6,
        )


# Full skirt under separate front panels and one torn corner of the shawl.
for s in (-1, 1):
    b.bone = f"Apron.{s}"
    for j in range(2):

        def fold(u, v):
            a = s * (-0.14 + (pi + 0.28 if not j else 1.99) * u) + 0.062 * sin(
                6 * v + 2 * u
            )
            d = (
                0.014 * cos(13 * a - 2 * v)
                + 0.007 * sin(24 * a + 6 * v)
                + 0.011 * cos(9 * a + 3 * v)
            )
            w = 0.173 + 0.182 * v + 0.034 * j + d
            z = (
                1.072
                - (0.759 - j * 0.174) * v
                + v
                * v
                * (
                    0.013 * sin(a * 16)
                    + 0.021 * cos(a * 5)
                    + 0.011 * sin(a * 75)
                    + 0.045 * j * cos(a * 3)
                )
            )
            return V((w * sin(a), -(w * 0.777 + 0.014 * j) * cos(a) + 0.052 * v * s, z))

        cloth(
            "Bog skirt",
            fold,
            79,
            28,
            front if j else back,
            lambda u, v: (
                (334 + 27 * sin(6 * u), 299 + 114 * v)
                if j
                else (253 + 32 * sin(7 * u), 334 + 168 * v)
            ),
        )
        ravel(fold, 38, leather, umber if j else leather)
b.bone = "Tails"


def tail(u, v):
    a = 1.057 + 1.938 * u - 0.249 * v
    d = 0.016 * sin(16 * a + 3 * v)
    return V(
        (
            (0.211 + 0.193 * v + d) * sin(a),
            -(0.172 + 0.166 * v + d) * cos(a) + 0.037 * v,
            1.06 - v * (0.297 + 0.293 * sin(u * pi)) + 0.025 * v * sin(a * 39),
        )
    )


cloth("Shawl tail", tail, 61, 26, back, lambda u, v: (310 + 49 * u, 245 + 127 * v))
ravel(tail, 32, umber, rust)
b.bone = "Spine"
profile(
    "Bodice",
    V(),
    [
        (0.971, 0.167, 0.143, 0),
        (1.093, 0.164, 0.131, 0),
        (1.214, 0.182, 0.149, -0.006),
        (1.294, 0.213, 0.17, -0.021),
        (1.392, 0.204, 0.121, -0.008),
        (1.448, 0.103, 0.093, -0.008),
    ],
    front,
    lambda u, v: (322 + 11 * cos(tau * u), 206 - 27 * v),
)
profile(
    "Neck",
    V(),
    [
        (1.374, 0.099, 0.104, 0),
        (1.452, 0.068, 0.067, -0.018),
        (1.552, 0.063, 0.064, -0.033),
        (1.569, 0.067, 0.061, -0.032),
    ],
    front,
    lambda u, v: (276 + 9 * sin(tau * u), 99 - 21 * v),
)
profile(
    "Belt",
    V(),
    [(1.023, 0.186, 0.16, 0), (1.056, 0.183, 0.158, 0), (1.081, 0.177, 0.154, 0)],
    leather,
)
p = V((0.021, -0.166, 1.054))
band("Buckle", p, 0.032, 0.023, 0.005, brass, Q(X, pi / 2))
line(p - X * 0.037, p + X * 0.012, 0.004, iron)


# The offset shoulder and diagonal hem preserve the cut in the portrait.
def shawl(u, v):
    a = tau * u
    left = 0.5 - 0.5 * sin(a)
    w = 0.103 + 0.214 * sin(min(1, v * 1.74) * pi / 2) + v * 0.057
    d = (
        0.015 * sin(a * 11 + v * 2)
        + 0.009 * cos(a * 18 - v * 4)
        + 0.007 * cos(31 * a - 5 * v)
    )
    z = (
        1.465
        - 0.132 * v
        - (0.07 + 0.291 * left) * v * v
        + 0.019 * sin(7 * a + 4 * v)
        + v * v * 0.013 * cos(91 * a)
    )
    return V(((w + d) * sin(a), -(w * 0.668 + d) * cos(a) - 0.016, z))


for j in range(2):
    cloth(
        "Cinder poncho",
        lambda u, v: shawl(0.5 * u + 0.5 * j - 0.25, v),
        105,
        31,
        back if j else front,
        lambda u, v: (
            (292 if j else 267) + (83 if j else 52) * (u - 0.5),
            (125 if j else 133) + v * (66 if j else 43),
        ),
    )
ravel(shawl, 135, rust, umber)
for i in range(3):

    def cowl(t):
        a = t * tau
        w = 0.148 + 0.024 * i + 0.013 * sin(9 * a)
        return V(
            (
                w * sin(a),
                -w * cos(a),
                1.49
                - 0.029 * i
                - 0.077 * cos(a) ** 2
                - 0.115 * max(0, -cos(a))
                + 0.027 * sin(a * 3 + i),
            )
        )

    if not i:
        cloth(
            "Hood lining",
            lambda u, v: cowl(u).lerp(
                V((0.063 * sin(u * tau), -0.062 * cos(u * tau) - 0.019, 1.422)), v
            ),
            52,
            10,
            front,
            lambda u, v: (250 + 16 * cos(6 * u), 116 + 14 * v),
        )
    cloth(
        "Hood pleat",
        lambda u, v: cowl(u).lerp(shawl(u, 0.35 + 0.11 * i), v),
        68,
        11,
        back,
        lambda u, v: (295 + 31 * sin(tau * u), 113 + 28 * v),
    )
    b.tube(
        "Gathered hood",
        cowl,
        lambda t: 0.018 + 0.005 * sin(t * 51),
        rust if i != 1 else umber,
        98,
    )
b.bone = "Shawl"


def corner(u, v):
    a = -1.313 - 0.97 * u
    return V(
        (
            (0.337 + 0.079 * v) * sin(a),
            -(0.222 + 0.066 * v) * cos(a),
            1.202 - v * (0.202 + 0.221 * sin(pi * u)) + 0.017 * sin(u * 42),
        )
    )


cloth(
    "Hanging corner", corner, 52, 24, front, lambda u, v: (218 + 47 * u, 138 + 57 * v)
)
ravel(corner, 27, rust, leather)
b.bone = "Brooch"
p = points[b.bone] - 0.096 * Y
band("Pin", p, 0.028, 0.031, 0.005, iron, Q(X, pi / 2))
globe("Amber", p, (0.016, 0.013, 0.023), brass)
for i in range(6):
    band(
        "Chain",
        p + V((0, -0.012, -0.038 - 0.014 * i)),
        0.007,
        0.01,
        0.0018,
        brass if i == 5 else iron,
        Q(Z, 0.79 * i) @ Q(X, pi / 2),
    )
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    a = points[b.bone]
    c = points["Forearm" + k]
    q = Z.rotation_difference((c - a).normalized())

    def sleeve(u, v):
        angle = tau * u
        r = (
            0.079
            + 0.032 * sin(v * 2.367)
            + 0.013 * cos(6 * angle - v * 8)
            + 0.009 * sin(15 * angle + v * 13)
        )
        r *= min(1, v * 6)
        return a.lerp(c, v * 1.218 - 0.194) + q @ V(
            (r * sin(angle), -r * cos(angle), 0.019 * cos(6 * angle) * v)
        )

    cloth(
        "Blouse",
        sleeve,
        47,
        29,
        front,
        lambda u, v: (235 + 12 * sin(7 * u), 233 + 25 * v),
    )
    globe("Elbow", c, (0.083, 0.084, 0.088), leather)
    globe("Shoulder", a, (0.083, 0.084, 0.081), leather)
    b.bone = "Forearm" + k
    wrist = points["Hand" + k]
    q = Z.rotation_difference((wrist - c).normalized())
    l = (wrist - c).length
    profile(
        "Forearm",
        c,
        [
            (-0.06, 0.062, 0.057, 0),
            (0.038, 0.066, 0.069, 0),
            (0.131, 0.059, 0.054, 0),
            (0.198, 0.047, 0.043, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.037, 0.038, 0),
        ],
        front,
        lambda u, v: (368 + 8 * sin(6 * u) - 22 * v, 194 + 32 * v),
        turn=q,
    )

    def cuff(u, v):
        a = u * tau
        r = (
            0.077
            + 0.009 * cos(11 * a + 6 * v)
            + 0.027 * sin(v * pi)
            + 0.008 * sin(8 * a - 17 * v)
        )
        return c + q @ V(
            (r * sin(a), -r * cos(a), -0.06 + 0.152 * v + 0.023 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        52,
        24,
        front,
        lambda u, v: (233 + 11 * cos(6 * u), 236 + 27 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.062 * edge), v),
            52,
            4,
            front,
            lambda u, v: (228 + 12 * v, 227 + 26 * u),
        )
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
    for j in range(5):
        band(
            "Wrappings",
            wrist - q @ Z * (0.046 + 0.011 * j),
            0.039 + 0.001 * j,
            0.041 + 0.001 * j,
            0.008,
            umber if j % 3 else leather,
            q @ Q(X, 0.147 * cos(j)),
        )
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/iona_ness/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)
turn = Q(Z, 0.164) @ Q(X, -0.091) @ Q(Y, 0.019)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.015
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured cutter")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Iona", mesh)
bpy.context.collection.objects.link(face)
face.parent = rig
face.vertex_groups.new(name="Head").add(list(range(468)), 1, "REPLACE")
face.modifiers.new("Portrait", "ARMATURE").object = rig
for f in mesh.polygons:
    f.use_smooth = True
uv(face, lambda i: (lm[i].x, 1 - lm[i].y))
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    a = (u - 0.5) * pi
    p = vs[rim[round(u * 14)]]
    return p.lerp(local(0.088 * sin(a), 0.021, 0.011 + 0.084 * cos(a)), v) + turn @ V(
        (0.005 * sin(a), -0.008, 0.012 * cos(a))
    ) * sin(v * pi)


def brow_color(u, v):
    a = lm[rim[round(14 * u)]]
    return (a.x * 627 * (1 - v) + (281 + 6 * u) * v, a.y * 627 * (1 - v) + 36 * v)


cloth("Continuous forehead", temple, 14, 11, front, brow_color)
for s in (-1, 1):
    globe(
        "Nostril",
        vs[2] + turn @ V((0.008 * s, -0.003, 0.002)),
        (0.0041, 0.002, 0.0023),
        ink,
        16,
        turn,
    )
profile(
    "Crown",
    pivot,
    [
        (-0.102, 0.04, 0.047, 0.008),
        (-0.066, 0.071, 0.068, 0.012),
        (-0.021, 0.084, 0.077, 0.012),
        (0.025, 0.089, 0.079, 0.006),
        (0.059, 0.072, 0.069, 0.009),
        (0.078, 0.054, 0.051, 0.008),
        (0.09, 0.029, 0.033, 0.008),
        (0.094, 0, 0, 0.006),
    ],
    front,
    lambda u, v: (287 + 4 * sin(6 * u), 66 - 11 * v),
    42,
    turn,
)
jaw = [
    127,
    234,
    93,
    132,
    58,
    172,
    136,
    150,
    149,
    176,
    148,
    152,
    377,
    400,
    378,
    379,
    365,
    397,
    288,
    361,
    323,
    454,
    356,
]


def jowl(u, v):
    p = vs[jaw[round(u * 22)]]
    a = (u - 0.5) * pi
    end = local(0.082 * sin(a), 0.028 - 0.037 * cos(a), -0.089 + 0.061 * abs(sin(a)))
    return p.lerp(end, v) - Z * (0.011 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (287 + 4 * sin(4 * u), 63 + 5 * v)
)
lip = material("Lid rose", (0.227, 0.086, 0.066))
for s in (-1, 1):

    def fold(t):
        return vs[2].lerp(vs[61 if s < 0 else 291], t) + turn @ V(
            (s * (0.009 + 0.004 * sin(pi * t)), 0.008, 0.003 - 0.014 * t)
        )

    b.tube("Smile line", fold, lambda t: 0.0007 * sin(pi * t), lip, 18)

    def lips(t):
        return vs[13].lerp(vs[61 if s < 0 else 291], t) + turn @ V(
            (0, -0.0015 * sin(pi * t), 0.001 * sin(t * 2 * pi))
        )

    b.tube("Mouth", lips, lambda t: 0.0013 * (1 - t * t), ink, 16)
    b.tube(
        "Lower lip",
        lambda t: lips(t) - Z * 0.003,
        lambda t: 0.002 * (1 - t * t),
        lip,
        15,
    )
for s in (-1, 1):
    p = local(s * 0.086, -0.005, -0.024)
    globe("Ear", p, (0.019, 0.023, 0.034), flesh)
    globe("Concha", p + V((0.011 * s, -0.01, 0)), (0.009, 0.014, 0.019), lip)
    band(
        "Helix",
        p + V((0.014 * s, -0.012, 0)),
        0.026,
        0.016,
        0.004,
        flesh,
        Q(Z, -s * 0.66) @ Q(Y, pi / 2),
    )
# A determined high chin, subtle squint and the ringlets escaping from
# the forehead. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0055 if i in (33, 133) else 0.0073))
b.eyes(mesh, gaze=0.515, opening=0.00412)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.238, 0.193, 0.157, 1)
chestnut = material("Chestnut", (0.033, 0.018, 0.012))
copper = material("Copper", (0.089, 0.041, 0.025))
for s in (-1, 1):
    a, brow, c = [vs[i] for i in ((55, 52, 46) if s < 0 else (285, 282, 276))]

    def arch(t):
        return (
            (1 - t) ** 2 * a
            + 2 * t * (1 - t) * brow
            + t * t * c
            + turn @ V((0, -0.002 - 0.006 * sin(pi * t), 0.002 * sin(pi * t)))
        )

    b.tube("Brow", arch, lambda t: 0.001 + 0.0028 * sin(pi * t), chestnut, 22)
    for i in range(19):
        p = arch(i / 19)
        line(
            p,
            p + turn @ V((0.003 * s, -0.001, 0.0036)),
            0.00073,
            copper if i % 8 == 0 else chestnut,
        )


# Hair swept from an uneven part to a knotted bun. Follow the contour of
# the head, then leave the shorter curls loose around the ears.
def crown(u, v):
    a = tau * u
    t = v * pi / 2
    r = (0.108 + 0.004 * cos(14 * a + 5 * v) + 0.003 * cos(23 * a + 6 * v)) * cos(t)
    return local(
        r * sin(a),
        0.008 - r * cos(a) - 0.024 * cos(a) ** 3 * cos(t),
        0.005 + 0.058 * cos(a) * cos(t) + 0.136 * sin(t),
    )


b.grid("Crown", crown, 87, 24, chestnut)
for s in (-1, 1):
    for i in range(36):
        u = (i + 0.31) / 36

        def strand(t):
            a = (
                0.064
                + 0.087 * cos(5 * u)
                + 0.067 * sin(u * 13)
                + s * (-0.051 + 0.047 * cos(i * 2) + (pi + 0.045) * t)
            )
            h = (
                0.038
                + 0.912 * u
                + 0.038 * sin(13 * t + u * 19)
                + 0.026 * sin(33 * t + i * 4)
            )
            return crown(a / tau, h) + turn @ V(
                (
                    (0.004 + 0.008 * cos(14 * t + i * 3)) * sin(a),
                    -(0.006 + 0.011 * sin(17 * t + 5 * i)) * cos(a),
                    (0.005 + 0.008 * cos(12 * t + i)) * sin(pi * h / 2),
                )
            )

        b.tube(
            "Rolled crown",
            strand,
            lambda t: 0.0049 * (0.11 + 0.89 * max(0, sin(pi * t)) ** 0.4),
            copper if i % 8 == 0 else chestnut,
            27,
        )
for s in (-1, 1):
    for i in range(20):
        n = i * 0.371

        def wisp(t):
            a = 0.004 + s * (0.109 * t + 0.017 * sin(7 * t + n))
            return local(
                a,
                -0.118 + 0.094 * t * t + 0.013 * sin(12 * t + n),
                0.107 - (0.131 + 0.058 * cos(n)) * t * t + 0.011 * cos(9 * t + n),
            )

        b.tube(
            "Locks",
            wisp,
            lambda t: (0.0031 if i % 4 else 0.0013) * (1 - 0.93 * t * t),
            chestnut if i % 7 else copper,
            24,
        )
    for j in range(9):

        def fly(t):
            return local(
                s * (0.074 + 0.037 * sin(2.52 * t) + 0.011 * sin(t * 13 + j * 0.78)),
                -0.088 + 0.071 * t + 0.014 * cos(14 * t + j * 0.7),
                0.082 - 0.156 * t + 0.029 * cos(t * 6 + j * 0.59),
            )

        b.tube(
            "Strays",
            fly,
            lambda t: 0.0023 * (1 - 0.91 * t),
            chestnut if j % 4 else copper,
            19,
        )
b.bone = "Bun"
p = local(-0.051, 0.148, 0.038)
globe("Bun", p, (0.071, 0.068, 0.073), chestnut, 26)
for i in range(33):
    a = tau * i / 33

    def coil(t):
        w = 0.076 - 0.065 * t + 0.008 * sin(9 * t + i)
        return p + V(
            (
                w * sin(a + 4 * t),
                0.008 + 0.071 * t + 0.007 * cos(14 * t + i),
                w * cos(a + 4 * t),
            )
        )

    b.tube(
        "Knotted coil",
        coil,
        lambda t: 0.009 * (1 - 0.94 * t),
        chestnut if i % 6 else copper,
        22,
    )
for i in range(3):
    band(
        "Twine",
        p - Y * 0.049,
        0.065,
        0.064,
        0.0037,
        umber if i != 1 else hemp,
        Q(Y, 0.41 * i) @ Q(X, 1.367 + 0.18 * i),
    )
for i in range(25):

    def ringlet(t):
        a = 17 * t + i
        return p + V(
            (
                0.074 * cos(i) + 0.014 * sin(a),
                0.032 * sin(i) + 0.014 * cos(a),
                0.014 - t * (0.121 + 0.064 * sin(4 * i)),
            )
        )

    b.tube(
        "Curl",
        ringlet,
        lambda t: 0.0023 * (1 - 0.88 * t),
        copper if i % 5 == 0 else chestnut,
        22,
    )
# Working spade. Reproject both faces of the shallow scoop separately.
b.bone = "Implement"
n = Y.cross(axis).normalized()
r = axis.cross(n)


def spade(z, x=0, y=0):
    return origin + axis * z + n * x + r * y


line(spade(0, -0.087), spade(0, 0.087), 0.019, umber)
for s in (-1, 1):
    globe("Cap", spade(0, 0.084 * s), (0.021, 0.019, 0.018), brass)
    b.tube(
        "Socket",
        lambda t: spade(0.17 * t, 0.087 * s * cos(pi * t * 0.5) ** 2),
        lambda t: 0.0115,
        brass,
        26,
    )
line(spade(0.149), spade(0.663), 0.021, umber)
for z in (0.157, 0.234, 0.438, 0.548, 0.59):
    band(
        "Collar",
        spade(z),
        0.023,
        0.023,
        0.005,
        brass if z < 0.3 else iron,
        Z.rotation_difference(axis),
    )
    globe("Rivet", spade(z, 0, -0.025), (0.006, 0.006, 0.006), iron, 9)
for j in (-1, 1):

    def scoop(u, v):
        x = 2 * u - 1
        return spade(
            0.602 + 0.796 * v, x * (0.053 + 0.014 * v), 0.007 * j + 0.012 * x * x
        )

    cloth(
        "Peat shovel",
        scoop,
        26,
        41,
        front if j < 0 else back,
        lambda u, v: (
            (228 + 19 * u - 108 * v, 403 + 11 * u + 174 * v)
            if j < 0
            else (456 + 23 * u + 53 * v, 452 + 139 * v)
        ),
    )
    line(scoop(0, 0), scoop(1, 0), 0.0032, iron)
    for u in (0, 1):
        line(scoop(u, 0), scoop(u, 1), 0.003, iron)
    b.tube(
        "Fluting",
        lambda t: scoop(0.5, t * 0.62),
        lambda t: 0.017 * (1 - 0.92 * t),
        iron,
        14,
    )
    for i in range(47):
        u = rng.random()
        v = rng.random() ** 0.42
        globe(
            "Peat", scoop(u, v), (0.003, 0.005, 0.007), leather if i % 3 else umber, 7
        )
line(spade(1.398, -0.067, 0.012), spade(1.398, 0.067, 0.012), 0.006, iron)
# Both grasps are built about the local axes of the tool. Bent fingers
# taper around the shaft, the thumb lays across the first two fingers.
for s in (-1, 1):
    b.bone = f"Hand.{s}"
    p = points[b.bone]
    along, across = (n, axis) if s == 1 else (axis, n)

    def grip(x, y, z):
        return p + x * along + y * across + z * r

    for i in range(4):
        x = (i - 1.5) * 0.023

        def bent(t):
            a = t * 4.56 + 0.09 * i
            return grip(x * (1 - 0.14 * t), 0.033 * sin(a), 0.033 * cos(a))

        globe("Knuckle", bent(0.197), (0.016, 0.016, 0.017), umber, 12)
        b.tube("Finger", bent, lambda t: 0.015 - 0.005 * t, flesh, 16)
        b.tube(
            "Glove", lambda t: bent(t * 0.426), lambda t: 0.016 - 0.002 * t, umber, 13
        )
        globe("Tip", bent(1), (0.011, 0.011, 0.012), flesh, 10)
    globe("Palm", grip(0, -0.014, 0.031), (0.061, 0.034, 0.056), umber, 18)

    def thumb(t):
        return grip(0.034 - 0.035 * t, -0.03 + 0.019 * t, 0.036 - 0.071 * t)

    b.tube("Thumb", thumb, lambda t: 0.021 - 0.007 * t, flesh, 16)
    globe("Tip", thumb(1), (0.015, 0.015, 0.015), flesh)
    line(p, grip(0, -0.007, 0.029), 0.041, umber)
for i in range(8):
    b.bone = f"Peat.{i}"
    p = points[b.bone]
    for j in range(4):
        globe(
            "Flaking turf",
            p + V((0.016 * cos(j), 0.018 * sin(j), 0.004 * sin(i))),
            (0.021, 0.018, 0.012),
            leather if j % 3 else umber,
            9,
        )
    for j in range(3):
        line(
            p, p + V((0.041 * sin(i + j), 0.013 * j, 0.024 * cos(i + j))), 0.0024, hemp
        )
finish(body, rig, None)
# Join at the original landmarks so the temple and jaw share normals
# with the central portrait, while retaining each patch's UV boundary.
import bmesh

m = bmesh.new()
m.from_mesh(body.data)
seams = {tuple(round(x, 5) for x in vs[i]) for i in rim + jaw}
border = [v for v in m.verts if tuple(round(x, 5) for x in v.co) in seams]
bmesh.ops.remove_doubles(m, verts=border, dist=0.000001)
m.to_mesh(body.data)
m.free()


# Analytic two-link solver in parent coordinates. Hands retain the exact
# tool orientation, and each boot stays flat during its loaded half step.
def reach(key, chain, goal, pole, q):
    a, k, h = [points[n] for n in chain]
    upper = k - a
    lower = h - k
    axis = goal - a
    n = axis.normalized()
    tangent = (pole - n * pole.dot(n)).normalized()
    d = (upper.length_squared - lower.length_squared + axis.length_squared) / (
        2 * axis.length
    )
    elbow = d * n + sqrt(max(0, upper.length_squared - d * d)) * tangent
    arm = upper.rotation_difference(elbow)
    fore = lower.rotation_difference(axis - elbow)
    key(chain[0], arm)
    key(chain[1], arm.inverted() @ fore)
    key(chain[2], fore.inverted() @ q)


counts = dict(Idle=92, Move=36, Attack=64, Hit=18, Victory=68, Yield=54)
leaves = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    listen = beat("Idle", 0.135, 0.31, 0.43, 0.677)
    inspect = beat("Idle", 0.56, 0.811, 0.843, 0.992)
    step = sin(p) if name == "Move" else 0

    def swing(a, b, c, d):
        return beat("Attack", a / 64, b / 64, c / 64, d / 64)

    lift = swing(0, 13, 17, 26)
    load = swing(8, 23, 25, 35)
    cut = swing(25, 35, 35, 44)
    follow = swing(35, 43, 44, 55)
    return_home = swing(42, 53, 54, 64)
    hit = beat("Hit", 0, 0.168, 0.206, 0.604)
    absorb = beat("Hit", 0.175, 0.468, 0.486, 1)
    stamp = beat("Victory", 0.023, 0.211, 0.302, 0.451)
    offer = beat("Victory", 0.288, 0.524, 0.675, 0.84)
    nod = beat("Victory", 0.69, 0.824, 0.86, 0.963)
    rise = beat("Victory", 0.643, 0.975)
    stumble = beat("Yield", 0.024, 0.298, 0.369, 0.782)
    sink = beat("Yield", 0.217, 0.834)
    droop = beat("Yield", 0.483, 0.967)
    shift = V(
        (
            0.034 * step
            + 0.034 * lift
            - 0.092 * load
            + 0.059 * cut
            + 0.088 * follow
            + 0.053 * hit
            - 0.051 * absorb
            - 0.037 * stamp
            + 0.023 * offer
            - 0.083 * sink,
            0.046 * load
            - 0.129 * cut
            - 0.077 * follow
            + 0.091 * hit
            + 0.053 * stumble
            - 0.047 * sink,
            0.005 * rest
            - 0.035 * step**2
            - 0.052 * lift
            - 0.129 * load
            - 0.067 * cut
            - 0.074 * follow
            - 0.025 * return_home
            - 0.038 * hit
            - 0.089 * absorb
            - 0.091 * stamp
            - 0.019 * rise
            - 0.182 * sink,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.014 * rest
        - 0.044 * listen
        + 0.077 * inspect
        + 0.062 * step**2
        - 0.104 * lift
        + 0.281 * load
        + 0.143 * cut
        + 0.071 * follow
        + 0.12 * return_home
        - 0.223 * hit
        + 0.189 * absorb
        + 0.213 * stamp
        - 0.094 * offer
        + 0.057 * nod
        - 0.067 * stumble
        + 0.302 * sink
    )
    twist = (
        0.133 * listen
        - 0.154 * inspect
        + 0.152 * step
        - 0.216 * lift
        - 0.533 * load
        + 0.128 * cut
        + 0.441 * follow
        - 0.118 * return_home
        + 0.271 * hit
        - 0.112 * absorb
        - 0.109 * stamp
        + 0.178 * offer
        + 0.244 * rise
        + 0.271 * stumble
        - 0.231 * droop
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.054 * step
            - 0.167 * load
            + 0.147 * follow
            - 0.161 * hit
            + 0.162 * stamp
            - 0.163 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.316 * listen
            - 0.233 * inspect
            - 0.167 * step
            + 0.216 * lift
            + 0.576 * load
            - 0.133 * cut
            - 0.479 * follow
            - 0.171 * hit
            - 0.344 * stamp
            - 0.21 * offer
            + 0.24 * rise
            - 0.284 * stumble
            + 0.311 * droop,
        )
        @ Q(
            X,
            0.038 * rest
            - 0.133 * listen
            + 0.34 * inspect
            + 0.184 * lift
            - 0.087 * load
            - 0.226 * cut
            + 0.134 * follow
            - 0.238 * hit
            + 0.118 * absorb
            + 0.181 * stamp
            + 0.176 * offer
            + 0.314 * nod
            - 0.128 * rise
            + 0.36 * droop,
        )
        @ Q(
            Y,
            -0.12 * listen
            + 0.156 * load
            - 0.138 * follow
            + 0.171 * hit
            - 0.121 * offer
            + 0.151 * droop,
        ),
    )
    key(
        "Bun",
        Q(
            X,
            0.074 * rest
            + 0.139 * step
            - 0.199 * lift
            + 0.331 * load
            - 0.214 * follow
            + 0.242 * hit
            + 0.211 * stamp
            + 0.182 * droop,
        ),
    )
    key(
        "Shawl",
        Q(
            X,
            0.115 * rest
            + 0.162 * step
            - 0.247 * lift
            + 0.313 * load
            - 0.346 * cut
            + 0.111 * follow
            - 0.189 * hit
            + 0.213 * offer
            - 0.257 * stumble,
        ),
    )
    key(
        "Tails",
        Q(
            Y,
            -0.085 * rest
            - 0.145 * step
            - 0.241 * lift
            + 0.171 * load
            - 0.353 * follow
            - 0.211 * hit
            + 0.167 * stamp
            - 0.242 * sink,
        ),
    )
    key(
        "Brooch",
        Q(
            Y,
            0.073 * rest
            - 0.144 * step
            - 0.217 * load
            + 0.213 * cut
            - 0.169 * return_home
            + 0.212 * absorb
            - 0.153 * nod
            + 0.183 * stumble,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.142 * step)
            + Z * (0.088 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.24 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.181 * step
                + 0.113 * lift
                - 0.161 * load
                + 0.106 * follow
                + 0.088 * hit
                - 0.164 * sink,
            )
            @ Q(Y, -s * (0.098 * load + 0.069 * cut + 0.044 * stamp + 0.156 * sink)),
            Z * (0.049 * load + 0.122 * sink),
        )
    # Solve both hands from one rigid transform so the forward grasp never
    # slides. Minimise displacement of the lower shoulder during the twist.
    main = origin + V(
        (
            0.027 * rest + 0.054 * step,
            -0.016 * rest - 0.056 * listen - 0.07 * inspect,
            0.023 * rest + 0.096 * step**2 + 0.057 * listen,
        )
    )
    direction = (
        Q(Z, 0.11 * listen - 0.12 * step) @ Q(Y, -0.054 * rest + 0.064 * inspect) @ axis
    )
    for w, anchor, aim in [
        (lift, (0.244, -0.373, 1.458), (-0.891, -0.329, -0.212)),
        (load, (-0.037, -0.412, 1.065), (-0.796, 0.063, -0.562)),
        (cut, (0.034, -0.394, 1.207), (-0.031, -0.943, -0.282)),
        (follow, (0.167, -0.392, 1.36), (0.62, -0.781, -0.122)),
        (return_home, (0.206, -0.427, 1.312), (-0.431, -0.611, -0.632)),
        (hit, (0.326, -0.263, 1.496), (-0.881, -0.402, -0.164)),
        (absorb, (0.126, -0.417, 1.204), (-0.592, -0.526, -0.578)),
        (stamp, (0.083, -0.351, 1.025), (-0.64, -0.289, -0.769)),
        (offer, (0.151, -0.384, 1.347), (-0.456, -0.893, -0.082)),
        (rise, (0.232, -0.274, 1.358), (-0.422, -0.216, -0.898)),
        (stumble, (0.339, -0.379, 1.334), (-0.766, -0.428, -0.416)),
        (droop, (0.202, -0.45, 0.868), (-0.511, -0.668, -0.548)),
    ]:
        main = main.lerp(V(anchor), w)
        direction = direction.lerp(V(aim), w).normalized()
    q = axis.rotation_difference(direction)
    for _ in range(8):
        main.z += max(0, 0.076 - (main + 1.398 * direction).z)
        for s in (-1, 1):
            k = f".{s}"
            a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
            shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
            delta = main + q @ (h - origin) - shoulder
            reach_limit = (c - a).length + (h - c).length - 0.009
            if delta.length > reach_limit:
                main -= delta.normalized() * (delta.length - reach_limit)
    for s in (-1, 1):
        k = f".{s}"
        target = main + q @ (points["Hand" + k] - origin)
        local = points["Spine"] + spine.inverted() @ (target - points["Spine"] - shift)
        reach(
            key,
            ["Arm" + k, "Forearm" + k, "Hand" + k],
            local,
            V((s * 0.96, 0.178, -0.891)),
            spine.inverted() @ q,
        )
    key("Implement")
    key("Toe")
    # The peat peels away from the end of the moving scoop on successive
    # frames and tumbles independently to the ground.
    for i in range(8):
        k = f"Peat.{i}"
        start = 32 + i % 5
        end = 48 + i % 7
        if name == "Attack" and frame == start:
            leaves[i] = main + direction * (1.331 - 0.036 * (i % 4))
        u = min(1, max(0, (frame - start) / (end - start)))
        goal = V((0.633 * sin(9 * i), -1.739 - 0.264 * sin(i * 3), 0.052))
        pos = leaves.get(i, main).lerp(goal, u) + Z * (1.78 * u * (1 - u))
        visible = swing(start, start + 2, end, end + 4)
        active = swing(start - 1, start, end + 5, end + 7)
        key(k, Q(Y, u * (i + 2) * active), active * (pos - points[k] - shift))
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, visible)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
