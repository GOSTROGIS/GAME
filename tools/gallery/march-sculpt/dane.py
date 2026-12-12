"""Tilla Dane, turnip seller of the Graven March. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp, tanh
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Tilla Dane"]
# The studio scan fused the basket and hands into the draped chest.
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


pivot = V((0, -0.049, 1.602))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.489), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.157, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.201, 0.003, 1.366), "Spine")
    joint("Forearm" + k, (s * 0.344, -0.127, 1.091), "Arm" + k)
    joint(
        "Hand" + k,
        (0.224 * s, -0.438, 1.216),
        "Forearm" + k,
    )
joint("Implement", (-0.002, 0, 1), "Hand.1")
bones["Implement"].head = bones["Hand.1"].head
bones["Implement"].tail = bones["Implement"].head + 0.093 * Z
joint("Satchel", (-0.276, 0.054, 1.067), "Root")
joint("Knot", (-0.038, 0.076, 1.632), "Head")
joint("Ribbon", (-0.089, 0.114, 1.544), "Knot")
joint("Fringe", (0, 0.193, 1.287), "Spine")
joint("Fingers", (-0.204, -0.459, 1.224), "Hand.-1")
joint("Turnip", (-0.136, -0.45, 1.072), "Root")
joint("Greens", (0.196, -0.393, 1.054), "Implement")
joint("Ties", (-0.235, -0.529, 1.031), "Implement")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(633)
front = paint("Market day", folder / "march-concepts/tilla_dane.webp")
back = paint("Knotted shawl", folder / "march-back-paintings/tilla_dane-rear.webp")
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

# The outer charcoal overskirt opens over a madder petticoat. Separate
# hanging aprons cross both thighs and trail at different lengths behind.
for s in (-1, 1):
    b.bone = f"Apron.{s}"
    for j in range(4):

        def panel(u, v):
            t = u if s > 0 else 1 - u
            a = s * [pi * t, 0.38 + 2.64 * t, -0.037 + 1.072 * t, 2.33 + 0.89 * t][j]
            h = (
                [0.213, 0.289, 0.426, 0.462][j]
                + 0.022 * cos(13 * a)
                + 0.027 * sin(7 * a)
                + 0.009 * sin(37 * a)
                + [0.011, 0.096 * t, 0.138 * t * t, 0.185 * (1 - t)][j]
            )
            r = (
                0.239
                + 0.184 * (1 - v) ** 1.514
                + 0.012 * j
                + (
                    0.017 * sin(14 * a + v * 1.3)
                    + 0.008 * cos(25 * a - v * 5)
                    + 0.005 * sin(41 * a + 3 * v)
                )
                * (1 - 0.349 * v)
            )
            return V((r * sin(a), -0.844 * r * cos(a), h + (1.068 - h) * v))

        def dye(u, v):
            x, y, z = panel(u, v)
            return [
                (249 + 16 * cos(u * 7), 511 - 82 * v),
                (318 + x * 172, 426 - 91 * v),
                (331 + x * 161, 436 - 93 * v),
                (365 + 26 * sin(u * 6), 413 - 135 * v),
            ][j]

        obj = cloth(
            ["Madder", "Charcoal", "Hessian", "Apron tails"][j],
            panel,
            48,
            21,
            front if j == 2 else back,
            dye,
        )
        group = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.587) * 2.34))
            group.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        if j > 0:
            b.tube(
                "Running seam",
                lambda t: panel(t, 0.028),
                lambda t: 0.0021,
                hemp if j > 1 else leather,
                67,
            )
            for i in range(26):
                p = panel(i / 26, 0)
                length = rng.uniform(0.009, 0.049)
                b.tube(
                    "Loose thread",
                    lambda t: p + V((0.004 * sin(t * 7), 0.005 * t, -t * length)),
                    lambda t: 0.00175 * (1 - 0.71 * t),
                    hemp if j > 1 else umber,
                    8,
                )
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.346, 0.117, 0.115, 0),
        (1.453, 0.066, 0.066, -0.02),
        (1.532, 0.061, 0.063, -0.032),
        (1.571, 0.062, 0.064, -0.035),
    ],
    front,
    lambda u, v: (315 + 8 * sin(6 * u), 116 - 25 * v),
)
profile(
    "Bodice",
    V(),
    [
        (0.973, 0.225, 0.183, 0),
        (1.068, 0.222, 0.171, -0.009),
        (1.175, 0.245, 0.206, -0.014),
        (1.259, 0.264, 0.222, -0.013),
        (1.31, 0.26, 0.196, 0),
        (1.389, 0.23, 0.132, 0.003),
        (1.451, 0.084, 0.094, -0.014),
    ],
    front,
    lambda u, v: (335 + 17 * sin(6 * u), 198 - 71 * v),
)
for s in (-1, 1):
    for j in range(8):
        p = V(
            (
                s * (0.022 + 0.005 * j),
                -0.248 + 0.034 * ((j - 3.1) / 4) ** 2,
                1.143 + 0.023 * j,
            )
        )
        globe("Bodice rivet", p, (0.007, 0.006, 0.007), brass, 10)
        line(p, p + V((-2 * p.x, 0.004, 0.024)), 0.0034, leather)

    def cape(u, v):
        t = u if s > 0 else 1 - u
        a = s * (0.371 + 2.791 * t - 0.134 * v)
        w = (
            0.412
            - 0.276 * v
            + 0.015 * sin(17 * a + 5 * v)
            + 0.011 * cos(7 * a - v * 11)
        )
        z = 1.283 + 0.117 * tanh((0.24 - t) * 6) - 0.013 * cos(17 * a)
        return V((w * sin(a), -0.685 * w * cos(a), z + (1.455 - z) * v**0.647))

    def wool(u, v):
        return (282 + 56 * sin(u * 3.3), 183 - 52 * v + 8 * cos(6 * u))

    shawl = cloth("Heather wool", cape, 62, 21, back, wool)
    for j in range(3):
        b.tube(
            "Woven band",
            lambda t: cape(t, 0.024 + j * 0.037),
            lambda t: 0.0043,
            hemp if j == 1 else leather,
            83,
        )
    for i in range(39):
        p = cape(i / 39, 0)
        b.bone = "Fringe" if p.y > 0.067 else "Spine"
        length = rng.uniform(0.027, 0.068)
        for strand in range(2):
            b.tube(
                "Plied fringe",
                lambda t: p
                + V(
                    (0.004 * sin(11 * t + pi * strand), 0.002 * cos(6 * t), -length * t)
                ),
                lambda t: 0.0029 * (1 - 0.784 * t),
                hemp if i % 4 else umber,
                9,
            )
    b.bone = "Spine"
    b.tube(
        "Scarf binding",
        lambda t: V(
            (0.138 * s * t, -0.176 + 0.102 * t, 1.326 + 0.113 * t + 0.008 * cos(t * 28))
        ),
        lambda t: 0.011,
        hemp,
        30,
    )
# Knotted waist cord, back bow and cross-body purse.
b.bone = "Root"
for i in range(4):
    b.tube(
        "Cinch",
        lambda t: V(
            (
                (0.263 + 0.006 * cos(31 * tau * t + i)) * sin(tau * t),
                -0.224 * cos(tau * t),
                1.054 + 0.017 * i + 0.013 * cos(4 * pi * t + i),
            )
        ),
        lambda t: 0.011,
        umber if i % 2 else hemp,
        90,
    )
for s in (-1, 1):
    b.tube(
        "Waist knot",
        lambda t: V(
            (
                0.107 * s * sin(pi * t),
                0.226 + 0.017 * cos(t * 6),
                1.068 + 0.037 * sin(tau * t),
            )
        ),
        lambda t: 0.014,
        hemp,
    )

    def tail(u, v):
        return V(
            (
                s * (0.011 + 0.091 * v + 0.039 * u + 0.023 * sin(v * 7)),
                0.223 + 0.115 * v + 0.011 * sin(u * 14 + v),
                1.066 - 0.271 * v - 0.024 * u,
            )
        )

    cloth("Tie", tail, 13, 22, back, lambda u, v: (326 + 5 * u, 308 - 42 * v))
b.bone = "Satchel"
p = points["Satchel"] + V((-0.044, 0.019, -0.232))
q = Q(Z, -1.362)
profile(
    "Sheepskin purse",
    p,
    [
        (-0.117, 0, 0, 0),
        (-0.103, 0.089, 0.064, 0),
        (-0.067, 0.109, 0.086, 0),
        (0.051, 0.096, 0.061, 0),
        (0.104, 0.082, 0.047, 0),
        (0.119, 0, 0, 0),
    ],
    back,
    lambda u, v: (231 + 17 * sin(6 * u), 343 - 45 * v),
    34,
    q,
)
for i in range(3):
    b.tube(
        "Tooled edge",
        lambda t: p
        + q
        @ V(
            (
                0.098 * (2 * t - 1),
                -0.073 + 0.046 * (2 * t - 1) ** 2,
                0.037 + t * 0.056 + 0.008 * i - 0.032 * sin(t * pi),
            )
        ),
        lambda t: 0.005,
        leather if i != 1 else hemp,
        25,
    )
band(
    "Buckle",
    p + q @ V((0, -0.072, 0.049)),
    0.019,
    0.022,
    0.004,
    brass,
    q @ Q(X, pi / 2),
)
for s in (-1, 1):
    line(p + q @ V((0.068 * s, 0, 0.086)), points["Satchel"], 0.014, leather)
b.bone = "Spine"
for j in range(3):
    b.tube(
        "Carrying strap",
        lambda t: V(
            (
                -0.298 + 0.461 * t,
                0.099 + 0.11 * sin(t * pi),
                1.041 + 0.373 * t + 0.032 * sin(t * 5) + j * 0.011,
            )
        ),
        lambda t: 0.008,
        hemp if j == 1 else leather,
    )
# Puffed fell seams with rolled, scalloped cuffs. Skin meets each palm
# under the fold of the thumb so the knuckles can flex independently.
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
        lambda u, v: (234 + 11 * sin(7 * u), 196 + 36 * v),
    )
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
        lambda u, v: (264 + 8 * sin(6 * u) + 32 * v, 217 - 14 * v),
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
        lambda u, v: (229 + 12 * cos(6 * u), 196 + 36 * v),
    )
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
    b.bone = "Hand" + k
    globe("Palm", wrist, (0.052, 0.047, 0.058), flesh, 22)
    if s < 0:
        b.bone = "Fingers"
    for j in range(4):

        def finger(t):
            return wrist + V(
                (
                    -s * (0.014 + 0.058 * sin(1.889 * t)),
                    0.004 - 0.048 * sin(pi * t) + 0.013 * t,
                    0.035 - 0.023 * j + 0.004 * cos(5 * t) - 0.009 * t,
                )
            )

        b.tube("Curl", finger, lambda t: 0.013 - 0.004 * t, flesh, 18)
        globe("Knuckle", finger(0.33), (0.013, 0.014, 0.013), flesh, 12)
        globe("Nail", finger(0.905) + X * (-s * 0.006), (0.004, 0.008, 0.005), hemp, 10)
    b.bone = "Hand" + k
    b.tube(
        "Thumb",
        lambda t: wrist
        + V(
            (
                -s * (0.012 + 0.041 * t),
                0.019 - 0.05 * t * t,
                0.025 + 0.036 * sin(pi * t) - 0.007 * t,
            )
        ),
        lambda t: 0.019 - 0.006 * t,
        flesh,
        17,
    )
b.bone = "Spine"
for j in range(3):

    def ruff(u, v):
        a = u * tau
        r = 0.158 - 0.047 * v - 0.016 * j + 0.004 * sin(21 * a + 2 * v)
        return V(
            (
                r * sin(a),
                -0.018 - r * cos(a),
                1.384 + j * 0.019 + 0.046 * v - 0.021 * cos(a) + 0.018 * sin(3 * a + j),
            )
        )

    cloth(
        "Tucked kerchief",
        ruff,
        57,
        11,
        front,
        lambda u, v: (287 + 5 * cos(5 * u), 107 - 9 * v),
    )
    b.tube("Fold", lambda t: ruff(t, 0.93), lambda t: 0.004, umber, 63)
p = V((0, -0.172, 1.37))
band("Brooch", p, 0.023, 0.023, 0.004, brass, Q(X, pi / 2))
for i in range(6):
    a = tau * i / 6
    globe(
        "Enamel",
        p + V((0.014 * sin(a), 0, 0.014 * cos(a))),
        (0.006, 0.006, 0.006),
        iron,
        10,
    )
globe("Boss", p, (0.009, 0.01, 0.009), brass, 14)
# A split willow market pannier. The uprights pass alternately between
# the courses. Braid its lip and connect to the raised shoulder straps.
b.bone = "Implement"
base = V((0, -0.398, 0.842))


def bowl(t, v, extra=0):
    a = t * tau
    r = 0.19 + 0.114 * (1 - max(0, 1 - v) ** 2.4) + extra
    return base + V(
        (r * sin(a), -0.647 * r * cos(a), 0.198 * v + 0.019 * sin(a * 2 + 0.3) * v)
    )


for i in range(20):
    b.tube(
        "Willow",
        lambda t: bowl(t, i / 19, 0.0046 * cos(18 * tau * t + pi * i)),
        lambda t: 0.006,
        hemp if i % 3 == 0 else umber,
        112,
    )
for j in range(36):
    b.tube(
        "Upright",
        lambda v: bowl(j / 36, v),
        lambda t: 0.0054,
        leather if j % 3 else umber,
        9,
    )
for j in range(3):
    b.tube(
        "Braid",
        lambda t: bowl(t, 1, 0.007 * sin(t * 193 + j * tau / 3))
        + Z * 0.006 * cos(193 * t + j * tau / 3),
        lambda t: 0.0066,
        hemp if j == 1 else umber,
        183,
    )
profile(
    "Lining",
    base,
    [
        (0, 0, 0, 0),
        (0.009, 0.186, 0.117, 0),
        (0.073, 0.253, 0.162, 0),
        (0.145, 0.289, 0.184, 0),
        (0.162, 0, 0, 0),
    ],
    leather,
)
for s in (-1, 1):
    g = points[f"Hand.{s}"] - s * X * 0.04
    a = bowl(0.88 if s < 0 else 0.12, 1)
    for j in range(3):
        offset = X * (j - 1) * 0.013
        line(a + offset, g + offset, 0.009, umber if j == 1 else leather)

        def sling(u, v):
            angle = tau * u
            return (
                g.lerp(V((0.176 * s, 0.021, 1.431)), v)
                + offset
                + V(
                    (
                        0.008 * sin(angle),
                        0.008 * cos(angle) - 0.039 * sin(v * pi),
                        0.087 * sin(v * pi),
                    )
                )
            )

        obj = b.grid("Sling", sling, 9, 31, hemp if j == 1 else umber)
        group = obj.vertex_groups.new(name="Spine")
        for v in obj.data.vertices:
            w = v.index // 10 / 31
            group.add([v.index], w, "REPLACE")
            obj.vertex_groups["Implement"].add([v.index], 1 - w, "REPLACE")
    for j in range(4):
        band("Lashed join", a + Z * 0.009 * j, 0.034, 0.024, 0.005, hemp)
b.bone = "Ties"
for i in range(5):
    b.tube(
        "Raffia",
        lambda t: V(
            (
                -0.208 + 0.01 * cos(32 * t + i),
                -0.544 + 0.008 * sin(32 * t + i),
                1.068 - 0.224 * t - 0.011 * t * i,
            )
        ),
        lambda t: 0.005 * (1 - 0.643 * t),
        hemp if i % 2 else umber,
        29,
    )
    globe("Knot", V((-0.208, -0.544, 1.026 - 0.037 * i)), (0.016, 0.014, 0.014), hemp)
purple = material("Mulberry", (0.198, 0.047, 0.102))
purple.roughness = 0.36
cream = material("Ivory", (0.537, 0.354, 0.206))
sage = material("Sage", (0.132, 0.173, 0.043))
olive = material("Olive", (0.201, 0.228, 0.068))


def root(p, r, q, selected=False):
    def bulb(u, v):
        a = u * tau
        w = (0.042 + 0.951 * sin(pi * v) ** 0.72) * (
            0.79 + 0.394 * v + 0.035 * cos(7 * a)
        )
        return p + q @ V((w * r * sin(a), -w * r * cos(a), r * (1.974 * v - 1.034)))

    cloth(
        "Purple crown",
        bulb,
        32,
        24,
        front,
        lambda u, v: (388 + 13 * sin(6 * u), 247 - 24 * v),
    )
    profile(
        "Tap root",
        p,
        [
            (-1.66 * r, 0.001, 0.001, 0.024),
            (-1.27 * r, 0.011, 0.013, 0.006),
            (-0.831 * r, 0.027, 0.024, 0),
            (-0.422 * r, 0.054, 0.054, 0),
        ],
        cream,
        turn=q,
    )
    for i in range(5):
        a = tau * i / 5
        start = p + q @ (Z * 0.837 * r)
        b.tube(
            "Stem",
            lambda t: start
            + q
            @ V(
                (
                    0.014 * t * sin(a),
                    0.014 * t * cos(a),
                    0.082 * t if selected else 0.028 * t,
                )
            ),
            lambda t: 0.007 - 0.003 * t,
            sage if i % 2 else olive,
            8,
        )
    for i in range(5):
        u = rng.random()
        b.tube(
            "Scuff",
            lambda t: bulb(u + 0.042 * t, 0.329 + 0.053 * sin(i) + 0.017 * t),
            lambda t: 0.0017 * sin(t * pi),
            purple if i % 2 else cream,
            8,
        )
    if selected:
        for i in range(3):
            b.tube(
                "Root hair",
                lambda t: p
                + q
                @ V(
                    (0.012 * sin(t * 5 + i), 0.016 + 0.027 * t, -r * (1.249 + 0.69 * t))
                ),
                lambda t: 0.002 * (1 - t),
                cream,
                10,
            )


b.bone = "Implement"
for i, (x, y, z) in enumerate(
    [
        (-0.229, -0.37, 1.041),
        (-0.092, -0.318, 1.066),
        (0.045, -0.321, 1.082),
        (0.185, -0.345, 1.05),
        (0.011, -0.468, 1.045),
        (0.148, -0.477, 1.051),
        (0.073, -0.381, 1.146),
    ]
):
    root(
        V((x, y, z)),
        0.069 + 0.007 * sin(i),
        Q(Y, 0.399 * cos(3 * i)) @ Q(X, 0.134 * sin(i)),
    )
b.bone = "Greens"
for i in range(12):
    q = Q(Z, i * 0.186 - 1.143)
    length = 0.154 + 0.079 * sin(i * 7) ** 2

    def rib(t):
        return points["Greens"] + q @ V(
            (
                length * t,
                0.024 * sin(pi * t),
                0.115 * sin(pi * t) - 0.163 * (i % 4) / 3 * t * t,
            )
        )

    def leaf(u, v):
        a = v * 2 - 1
        return rib(u) + q @ V(
            (
                0,
                a * 0.051 * max(0, sin(pi * u)) ** 0.8 * (0.85 + 0.15 * cos(34 * u)),
                0.009 * sin(u * 25 + a) + 0.014 * abs(a),
            )
        )

    b.grid("Crinkled greens", leaf, 23, 8, sage if i % 3 else olive)
    b.tube("Leaf rib", lambda t: leaf(t, 0.5), lambda t: 0.005 - 0.0047 * t, olive, 20)
b.bone = "Turnip"
root(points["Turnip"], 0.074, Q(), True)
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/tilla_dane/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)
turn = Q(Z, 0.06) @ Q(X, -0.072) @ Q(Y, -0.042)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 1.924
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured vendor")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Tilla", mesh)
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
    return (a.x * 627 * (1 - v) + (310 + 6 * u) * v, a.y * 627 * (1 - v) + 51 * v)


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
    lambda u, v: (316 + 4 * sin(6 * u), 79 - 16 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (313 + 5 * sin(4 * u), 76 + 8 * v)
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
# the tied kerchief. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0053 if i in (33, 133) else 0.0059))
b.eyes(mesh, gaze=0.484, opening=0.00344)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.296, 0.231, 0.179, 1)
chestnut = material("Chestnut", (0.084, 0.031, 0.012))
copper = material("Copper", (0.209, 0.086, 0.032))
for s in (-1, 1):
    a, c = (33, 133) if s < 0 else (362, 263)

    def arch(t):
        return vs[a].lerp(vs[c], t) + turn @ V(
            (
                0,
                -0.003 - 0.004 * sin(pi * t),
                0.014 + 0.006 * sin(pi * t) + 0.004 * s * (0.5 - t),
            )
        )

    b.tube("Brow", arch, lambda t: 0.001 + 0.0022 * sin(pi * t), chestnut, 17)
    for i in range(22):
        p = arch(i / 22)
        line(
            p,
            p + V((0.0026 * s, -0.001, 0.0036)),
            0.00068,
            copper if i % 5 == 0 else chestnut,
        )
    band(
        "Hoop",
        local(0.094 * s, -0.021, -0.061),
        0.011,
        0.016,
        0.0023,
        brass,
        Q(X, pi / 2),
    )
    globe("Drop", local(0.094 * s, -0.021, -0.076), (0.005, 0.006, 0.008), brass, 12)
for i in range(85):
    a = 1.043 + 4.191 * i / 84
    length = rng.uniform(0.093, 0.186)
    rad = rng.uniform(0.085, 0.113)

    def lock(t):
        k = a + 0.117 * sin(t * 17 + i) + 0.045 * cos(t * 31 - i)
        w = rad + 0.012 * sin(pi * t) + 0.011 * cos(17 * t + i)
        return local(
            w * sin(k),
            -w * cos(k) + 0.021 * t,
            0.067 - length * t + 0.009 * sin(17 * t + i),
        )

    b.tube(
        "Ringlet",
        lock,
        lambda t: 0.0044 * (1 - t * t) + 0.00038,
        chestnut if i % 5 else copper,
        28,
    )
for i in range(11):
    b.tube(
        "Swept curl",
        lambda t: local(
            -0.096 + 0.163 * t,
            -0.052 - 0.044 * sin(pi * t),
            0.021 + 0.056 * t + 0.008 * sin(12 * t + i) + 0.002 * i,
        ),
        lambda t: 0.0038 * (1 - 0.64 * t),
        copper if i % 3 == 0 else chestnut,
        28,
    )


def kerchief(u, v):
    a = u * tau
    t = v * pi / 2
    w = (
        0.129
        + 0.018 * sin(pi * v)
        + 0.006 * cos(11 * a + 3 * v)
        + 0.004 * sin(17 * a - 8 * v)
    ) * cos(t)
    return local(
        w * sin(a),
        0.039 - 0.997 * w * cos(a),
        0.014 + 0.054 * cos(a) * cos(t) + 0.142 * sin(t),
    )


cloth(
    "Madder kerchief",
    kerchief,
    77,
    32,
    back,
    lambda u, v: (298 + 24 * sin(6 * u), 52 - 34 * v),
)
for j in range(4):
    b.tube(
        "Kerchief pleat",
        lambda t: kerchief(t, 0.049 * j),
        lambda t: 0.0038,
        rust if j != 1 else leather,
        83,
    )
b.bone = "Knot"
knot = V((-0.055, 0.157, 1.602))
globe("Tied knot", knot, (0.047, 0.042, 0.042), rust, 19)
for j in range(3):
    band(
        "Knot fold",
        knot + X * (j - 1) * 0.013,
        0.046,
        0.044,
        0.0035,
        leather,
        Q(Y, pi / 2),
    )
for s in (-1, 1):

    def ribbon(u, v):
        w = 0.041 + 0.017 * sin(v * pi)
        return knot + V(
            (
                s * (0.029 + 0.084 * v + 0.021 * sin(6 * v)) + (2 * u - 1) * w,
                0.063 * sin(v * 2.43) + 0.012 * cos(18 * u + v * 6),
                -0.244 * v + 0.032 * v * s + 0.019 * v * sin(6 * u),
            )
        )

    obj = cloth(
        "Kerchief ends",
        ribbon,
        21,
        32,
        back,
        lambda u, v: (294 + 13 * sin(6 * u), 72 + 46 * v),
    )
    g = obj.vertex_groups.new(name="Ribbon")
    for vert in obj.data.vertices:
        w = min(1, max(0, ((vert.index // 22) / 32 - 0.236) * 3.16))
        g.add([vert.index], w, "REPLACE")
        obj.vertex_groups["Knot"].add([vert.index], 1 - w, "REPLACE")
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


# Resolve the first bounce from the actual inverted bulb, stalks and tip.
root_index = body.vertex_groups["Turnip"].index
root_vertices = [
    v.co - points["Turnip"]
    for v in body.data.vertices
    if any(g.group == root_index for g in v.groups)
]
counts = dict(Idle=96, Move=34, Attack=58, Hit=18, Victory=74, Yield=54)
release = None


def pose(name, t, p, key, beat):
    global release
    breath = sin(p) if name == "Idle" else 0
    look = beat("Idle", 0.093, 0.266, 0.457, 0.801)
    adjust = beat("Idle", 0.535, 0.682, 0.713, 0.924)
    step = sin(p) if name == "Move" else 0
    pick = beat("Attack", 0, 0.115, 0.183, 0.32) + beat(
        "Victory", 0.03, 0.166, 0.236, 0.417
    )
    raise_up = beat("Attack", 0.145, 0.312, 0.357, 0.423)
    throw = beat("Attack", 0.351, 0.461, 0.498, 0.647)
    follow = beat("Attack", 0.436, 0.567, 0.662, 0.927)
    track = beat("Attack", 0.573, 0.729, 0.793, 1)
    hit = beat("Hit", 0, 0.184, 0.24, 0.657)
    recover = beat("Hit", 0.167, 0.483, 0.546, 1)
    check = beat("Victory", 0.212, 0.423, 0.513, 0.727)
    offer = beat("Victory", 0.542, 0.81)
    nod = beat("Victory", 0.794, 0.9, 0.914, 1)
    protect = beat("Yield", 0, 0.247, 0.41, 0.784)
    drop = beat("Yield", 0.248, 0.754)
    turnaway = beat("Yield", 0.462, 0.963)
    shift = V(
        (
            0.043 * step
            - 0.081 * raise_up
            + 0.058 * throw
            + 0.044 * hit
            - 0.072 * offer,
            0.036 * raise_up
            - 0.072 * throw
            + 0.057 * hit
            - 0.048 * offer
            + 0.048 * drop,
            0.004 * breath
            - 0.031 * step**2
            - 0.051 * pick
            - 0.025 * raise_up
            - 0.046 * throw
            - 0.08 * follow
            - 0.054 * recover
            - 0.129 * offer
            - 0.154 * drop,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.027 * breath
        - 0.093 * adjust
        + 0.11 * pick
        - 0.137 * raise_up
        + 0.153 * throw
        + 0.197 * follow
        - 0.21 * hit
        + 0.166 * recover
        + 0.077 * check
        + 0.274 * offer
        - 0.084 * protect
        + 0.331 * drop
    )
    twist = (
        -0.126 * look
        + 0.112 * step
        + 0.13 * pick
        - 0.418 * raise_up
        + 0.269 * throw
        + 0.345 * follow
        - 0.123 * track
        + 0.291 * hit
        - 0.169 * check
        + 0.161 * offer
        - 0.263 * protect
        - 0.414 * turnaway
    )
    spine = (
        Q(X, lean)
        @ Q(
            Y,
            0.034 * step
            - 0.166 * raise_up
            + 0.125 * follow
            + 0.151 * hit
            - 0.118 * offer
            + 0.158 * turnaway,
        )
        @ Q(Z, twist)
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.086
            - 0.446 * look
            - 0.171 * step
            - 0.202 * pick
            + 0.442 * raise_up
            - 0.234 * throw
            - 0.393 * follow
            + 0.181 * track
            + 0.212 * hit
            - 0.24 * check
            - 0.211 * offer
            + 0.318 * protect
            - 0.386 * turnaway,
        )
        @ Q(
            X,
            -0.034
            + 0.052 * breath
            + 0.127 * adjust
            + 0.293 * pick
            + 0.054 * raise_up
            - 0.106 * throw
            - 0.198 * follow
            + 0.137 * track
            - 0.232 * hit
            + 0.202 * recover
            + 0.181 * check
            - 0.076 * offer
            + 0.154 * nod
            + 0.31 * drop,
        )
        @ Q(
            Y,
            -0.126 * look
            + 0.118 * track
            - 0.143 * check
            + 0.134 * offer
            - 0.213 * turnaway,
        ),
    )
    key(
        "Knot",
        Q(
            X,
            0.086 * breath
            + 0.133 * step
            - 0.126 * pick
            + 0.274 * raise_up
            - 0.248 * throw
            + 0.252 * hit
            + 0.126 * check
            - 0.131 * drop,
        )
        @ Q(
            Z,
            0.123 * look
            + 0.21 * step
            + 0.295 * raise_up
            - 0.427 * follow
            + 0.254 * turnaway,
        ),
    )
    key(
        "Ribbon",
        Q(
            Y,
            0.243 * step
            + 0.178 * adjust
            - 0.391 * pick
            + 0.414 * throw
            - 0.205 * track
            + 0.381 * hit
            + 0.134 * offer
            - 0.232 * protect,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            0.143 * step
            + 0.221 * raise_up
            - 0.258 * follow
            + 0.157 * hit
            - 0.165 * check
            - 0.24 * turnaway,
        )
        @ Q(
            Y,
            0.078 * breath
            + 0.078 * step
            + 0.229 * throw
            + 0.136 * offer
            + 0.358 * drop,
        ),
    )
    key(
        "Fringe",
        Q(
            X,
            0.051 * breath
            + 0.054 * step
            + 0.117 * raise_up
            - 0.144 * follow
            + 0.136 * hit
            + 0.192 * protect,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.143 * step)
            + Z * (0.078 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.314 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -0.172 * s * step
                - 0.149 * throw
                + 0.081 * raise_up
                - 0.095 * follow
                - 0.113 * offer
                + 0.065 * protect
                - 0.122 * drop,
            )
            @ Q(Y, -s * (0.049 * pick + 0.04 * throw + 0.066 * offer + 0.131 * drop)),
            Z * (0.048 * offer + 0.091 * drop),
        )
    # Maintain an exact connection between the sling and the holding hand.
    # All basket coordinates are here expressed relative to the spine.
    grip = points["Hand.1"] + V(
        (
            0.015 * step
            + 0.036 * raise_up
            + 0.097 * throw
            + 0.073 * follow
            + 0.061 * offer
            - 0.01 * drop,
            -0.01 * breath
            - 0.04 * adjust
            - 0.036 * raise_up
            + 0.046 * throw
            - 0.041 * protect
            + 0.036 * drop,
            0.012 * breath
            + 0.087 * adjust
            - 0.022 * step**2
            - 0.035 * pick
            - 0.054 * throw
            + 0.088 * hit
            + 0.069 * protect
            - 0.075 * drop,
        )
    )
    tilt = (
        Q(
            X,
            -lean * 0.68
            + 0.059 * step
            + 0.147 * adjust
            - 0.113 * raise_up
            + 0.181 * throw
            - 0.153 * hit
            + 0.174 * protect,
        )
        @ Q(
            Y,
            0.036 * breath
            + 0.043 * step
            - 0.089 * raise_up
            + 0.104 * follow
            - 0.101 * hit
            + 0.12 * offer,
        )
        @ Q(
            Z,
            -0.082 * step
            + 0.093 * pick
            - 0.143 * throw
            - 0.142 * follow
            + 0.064 * check,
        )
    )
    reach(key, ["Arm.1", "Forearm.1", "Hand.1"], grip, V((0.781, 0.119, -1)), tilt)
    key("Implement")
    key(
        "Greens",
        Q(
            Y,
            0.171 * step
            - 0.191 * adjust
            + 0.148 * raise_up
            - 0.321 * throw
            + 0.218 * track
            + 0.24 * hit
            - 0.257 * drop,
        ),
    )
    key(
        "Ties",
        Q(
            X,
            0.216 * step
            + 0.183 * pick
            + 0.317 * throw
            - 0.194 * track
            - 0.29 * hit
            + 0.29 * offer
            + 0.183 * drop,
        )
        @ Q(Y, 0.223 * raise_up - 0.271 * follow + 0.243 * turnaway),
    )

    def carried(x):
        return grip + tilt @ (x - points["Hand.1"])

    vegetable = carried(points["Turnip"])
    offset = V((0.043, 0.009, -0.113))
    palm = carried(points["Hand.-1"]).lerp(vegetable - tilt @ offset, pick)
    for a, target in [
        (raise_up, (-0.399, -0.269, 1.613)),
        (throw, (-0.199, -0.576, 1.391)),
        (follow, (-0.069, -0.521, 1.056)),
        (check, (-0.259, -0.377, 1.396)),
        (offer, (-0.38, -0.574, 1.246)),
        (protect, (-0.061, -0.404, 1.394)),
        (drop, (-0.207, -0.377, 1.095)),
    ]:
        palm = palm.lerp(V(target), a)
    angle = (
        tilt
        @ Q(
            Y,
            0.642 * raise_up
            - 0.451 * throw
            - 0.628 * follow
            + 0.236 * check
            + 0.197 * offer
            - 0.35 * protect,
        )
        @ Q(
            X,
            0.64 * raise_up
            - 0.991 * throw
            - 0.471 * follow
            + 0.214 * hit
            - 0.598 * offer
            + 0.294 * drop,
        )
        @ Q(Z, -0.433 * raise_up + 0.495 * throw + 0.316 * check - 0.421 * offer)
    )
    reach(
        key,
        ["Arm.-1", "Forearm.-1", "Hand.-1"],
        palm,
        V((-0.842, 0.27, -1 + 0.78 * raise_up)),
        angle,
    )
    key("Fingers", Q(Z, 0.291 * pick - 0.392 * follow + 0.166 * offer - 0.338 * drop))
    # Root by the stalk. Its first flight is a 14-frame parabola, with a
    # shorter bounce after landing. Hide it in the pannier on loop reset.
    grasp = beat("Attack", 0.107, 0.149, 0.74, 0.854) + beat("Victory", 0.141, 0.209)
    actual = vegetable.lerp(palm + angle @ offset, grasp)
    center = points["Spine"] + spine @ (actual - points["Spine"]) + shift
    orientation = spine @ tilt.slerp(angle, grasp)
    frame = round(counts[name] * t)
    if name == "Attack" and frame == 26:
        release = center.copy(), orientation.copy()
    if name == "Attack" and 26 < frame <= 50:
        bounce = Q(X, 14 * 0.449) @ release[1]
        clearance = -min((bounce @ v).z for v in root_vertices) + 0.0002
        landing = V((0.087, -2.116, clearance))
        if frame <= 40:
            u = (frame - 26) / 14
            center = release[0].lerp(landing, u) + Z * (1.636 * u * (1 - u))
        else:
            u = (frame - 40) / 10
            center = landing + V((0.52 * u, -0.398 * u, 0.794 * u * (1 - u)))
        orientation = Q(X, (frame - 26) * 0.449) @ release[1]
    key("Turnip", orientation, center - points["Turnip"] - shift)
    control = rig.pose.bones["Turnip"]
    control.scale = V((1, 1, 1)) * max(
        0.0001, 1 - beat("Attack", 0.767, 0.861, 0.88, 0.99)
    )
    control.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
