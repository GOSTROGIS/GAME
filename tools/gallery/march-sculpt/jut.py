"""Iris Jut, anchor rubbings seller of Gloamharbor. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Iris Jut"]
# The studio scan fused the belt and arms into the draped chest.
# Retain the rig and recover his asymmetry from the measured facial points.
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


pivot = V((0, -0.049, 1.607))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.497), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.104, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.119, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.134, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.202, 0.006, 1.37), "Spine")
    joint(
        "Forearm" + k,
        (-0.317, -0.101, 1.079) if s < 0 else (0.316, -0.107, 1.055),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.343, -0.163, 0.816) if s < 0 else (0.218, -0.391, 1.161),
        "Forearm" + k,
    )
joint("Folio", (0.217, -0.429, 1.271), "Hand.1")
joint("Fingers", (-0.346, -0.183, 0.779), "Hand.-1")
joint("Pouch", (-0.211, 0.027, 1.041), "Root")
joint("Cord", (-0.137, -0.137, 1.406), "Spine")
joint("Cowl", (0, 0.046, 1.399), "Spine")
joint("Tresses", (-0.093, 0.041, 1.693), "Head")
joint("Locks", (0.071, -0.096, 1.652), "Head")
turn = Q(Z, 0.26) @ Q(X, -0.108) @ Q(Y, -0.153)
for i in range(5):
    joint(f"Sheet.{i}", (0.217, -0.43 - 0.009 * i, 1.166), "Folio")
for i in range(6):
    joint(f"Mark.{i}", (0, 0, 1.105), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(206)
front = paint("Anchor rubbings seller", folder / "march-concepts/iris_jut.webp")
back = paint("Gloamharbor", folder / "march-back-paintings/iris_jut-rear.webp")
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
flesh = material("Ruddy", (0.438, 0.212, 0.152))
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
        24,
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
    p = V((0.134 * s, 0.067 * s, 0))
    q = Q(Z, 0.187 * s)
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
        lambda u, v: (314 + s * 39 + 11 * sin(tau * u), 588 - v * 47),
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

linen = material("Calico", (0.379, 0.25, 0.172))


def spot(p, r, mat):
    globe("Stud", p, (r, r, r), mat, 8)


# Long loose trouser legs with folds gathering at the knees and boot tops.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Shin" + k
    a = points[b.bone]
    p = points["Foot" + k]
    q = Z.rotation_difference((a - p).normalized())

    def gaiter(u, v):
        angle = tau * u
        r = (
            0.079
            + 0.015 * sin(v * 2.39)
            + 0.008 * cos(11 * angle + 9 * v)
            + 0.014 * sin(4 * angle - 22 * v)
        )
        return p + q @ V(
            (
                r * sin(angle),
                -r * cos(angle),
                0.129 + 0.261 * v + 0.021 * sin(6 * angle - 11 * v),
            )
        )

    cloth(
        "Boot folds",
        gaiter,
        39,
        27,
        front,
        lambda u, v: (277 + 7 * sin(6 * u), 527 - 39 * v),
    )
    band("Roll", p + q @ Z * 0.151, 0.086, 0.092, 0.012, umber, q)
    globe("Knee", a, (0.105, 0.11, 0.112), leather)
    b.bone = "Thigh" + k
    hip = points[b.bone]

    def leg(u, v):
        angle = tau * u
        w = (
            0.083
            + 0.013 * sin(pi * v)
            + 0.014 * cos(8 * angle + 3 * v)
            + 0.009 * sin(5 * angle + 14 * v)
        )
        return hip.lerp(a, 1.19 * v - 0.046) + V(
            (w * sin(angle), -w * cos(angle), 0.014 * cos(11 * angle + v * 4))
        )

    cloth(
        "Drying trousers",
        leg,
        36,
        23,
        front,
        lambda u, v: (312 + 13 * sin(u * 6), 431 + 44 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k

    # Layers of frayed linen flare beneath a split belt.
    def flap(u, v):
        a = s * (0.021 + (u if s > 0 else 1 - u) * 3.237 - 0.213 * v)
        w = (
            0.193
            + 0.106 * v
            + 0.013 * cos(18 * a - 4 * v)
            + 0.009 * sin(a * 31 + 3 * v)
        )
        z = 1.069 - v * (
            0.772
            + 0.035 * sin(3 * a)
            + 0.04 * cos(4 * a)
            + 0.008 * sin(25 * a)
            + 0.004 * cos(48 * a)
        )
        return V((w * sin(a), -0.86 * w * cos(a), z))

    obj = cloth(
        "Linen skirt",
        flap,
        44,
        17,
        back,
        lambda u, v: (320 + 37 * sin(u * 7), 274 + 136 * v),
    )
    g = obj.vertex_groups.new(name="Root")
    for vert in obj.data.vertices:
        w = min(1, max(0, (vert.co.z - 0.643) * 2.91))
        g.add([vert.index], w, "REPLACE")
        obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
    for i in range(15):
        p = flap(i / 15, 1)
        line(p, p - Z * rng.uniform(0.007, 0.026), 0.0022, umber)
b.bone = "Root"
for j in range(3):
    band(
        "Belt",
        Z * (1.033 + 0.017 * j),
        0.206,
        0.177,
        0.015,
        umber if not j else leather,
    )
for s in (-1, 1):
    b.tube(
        "Crossed belt",
        lambda t: V(
            (
                s * 0.182 * sin(pi * (t - 0.5)),
                -0.187 * sin(pi * t),
                1.013 + 0.151 * (t - 0.5),
            )
        ),
        lambda t: 0.019,
        leather,
        37,
    )
    band(
        "Link", V((s * 0.142, -0.194, 1.037)), 0.026, 0.023, 0.005, brass, Q(X, pi / 2)
    )
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.35, 0.089, 0.084, 0),
        (1.422, 0.089, 0.086, -0.008),
        (1.457, 0.073, 0.073, -0.012),
        (1.492, 0.059, 0.064, -0.023),
        (1.549, 0.062, 0.069, -0.036),
        (1.563, 0.061, 0.068, -0.041),
        (1.582, 0.063, 0.068, -0.033),
    ],
    front,
    lambda u, v: (321 + 4 * sin(6 * u), 90 - 16 * v),
)


def shirt(u, v):
    a = u * tau
    w = (
        0.159
        + 0.041 * sin(pi * v * 0.98)
        - 0.081 * v**8
        + 0.012 * sin(16 * a + 3 * v)
        + 0.007 * sin(27 * a - 8 * v)
    )
    return V((w * sin(a), -0.829 * w * cos(a), 1.001 + 0.449 * v))


cloth(
    "Ruffled shirt",
    shirt,
    57,
    29,
    front,
    lambda u, v: (313 + 9 * sin(tau * u), 207 - 64 * v),
)
for s in (-1, 1):
    b.tube("Trim", lambda t: shirt(0.039 * s, t), lambda t: 0.011, umber, 32)
    for j in range(7):
        spot(shirt(0.039 * s, 0.081 + 0.131 * j), 0.0072, brass)
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    a = points[b.bone]
    c = points["Forearm" + k]
    q = Z.rotation_difference((c - a).normalized())

    def sleeve(u, v):
        angle = tau * u
        r = (
            0.065
            + 0.021 * sin(v * 2.367)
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
        42,
        22,
        front,
        lambda u, v: (308 + 8 * sin(7 * u), 197 + 37 * v),
    )
    globe("Elbow", c, (0.072, 0.074, 0.076), flesh)
    globe("Shoulder", a, (0.083, 0.084, 0.081), leather)
    b.bone = "Forearm" + k
    wrist = points["Hand" + k]
    q = Z.rotation_difference((wrist - c).normalized())
    l = (wrist - c).length
    profile(
        "Forearm",
        c,
        [
            (-0.051, 0.064, 0.059, 0),
            (0.041, 0.058, 0.057, 0),
            (0.096, 0.046, 0.044, 0),
            (0.121, 0.041, 0.039, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.037, 0.038, 0),
        ],
        front,
        lambda u, v: (320 + 5 * v, 251 + 13 * v + 4 * sin(6 * u)),
        turn=q,
    )

    def cuff(u, v):
        a = u * tau
        r = (
            0.063
            + 0.006 * cos(11 * a + 6 * v)
            + 0.021 * sin(v * pi)
            + 0.008 * sin(8 * a - 17 * v)
        )
        return c + q @ V(
            (r * sin(a), -r * cos(a), -0.061 + 0.108 * v + 0.023 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        42,
        18,
        front,
        lambda u, v: (303 + 9 * cos(6 * u), 194 + 31 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.062 * edge), v),
            52,
            4,
            front,
            lambda u, v: (304 + 7 * u, 202 + 13 * v),
        )
    b.tube("Inner seam", lambda t: cuff(t, 0.01), lambda t: 0.014, umber, 47)
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, linen, 52)
    globe("Wrist", wrist, (0.029, 0.031, 0.03), flesh, 15)
    for i in (-1, 1):
        b.tube(
            "Wrist tendon",
            lambda t: c.lerp(wrist, t) + q @ V((i * 0.012, -0.046 + 0.013 * t, 0)),
            lambda t: 0.0038 * sin(t * pi),
            flesh,
            15,
        )
coal = material("Chalk black", (0.019, 0.017, 0.022))
oxblood = material("Rust wool", (0.136, 0.034, 0.016))
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Forearm" + k
    p = points["Hand" + k]
    q = Z.rotation_difference((p - points[b.bone]).normalized())
    profile(
        "Black cuff",
        p,
        [
            (-0.146, 0.041, 0.039, 0),
            (-0.096, 0.043, 0.042, 0),
            (-0.033, 0.037, 0.037, 0),
            (0.014, 0.036, 0.036, 0),
        ],
        coal,
        n=24,
        turn=q,
    )
    for j in range(6):
        band(
            "Lap",
            p - q @ Z * (0.013 + j * 0.021),
            0.036 + 0.0017 * j,
            0.036 + 0.0015 * j,
            0.0051,
            coal,
            q @ Q(X, 0.13 * cos(j * 3)),
        )
    b.bone = "Apron" + k
    # Overlapping cloth panels rise and fall on different biases.
    for j in range(2):

        def layer(u, v):
            a = s * (
                0.169
                + 0.193 * j
                + (u if s > 0 else 1 - u) * (3.07 - 0.16 * j)
                + 0.213 * v
            )
            r = (
                0.21
                + 0.123 * v
                + 0.018 * j
                + 0.013 * cos(21 * a + 3 * v)
                + 0.008 * sin(32 * a - v * 7)
            )
            return V(
                (
                    r * sin(a),
                    -0.826 * r * cos(a),
                    1.063
                    - v
                    * (
                        0.651
                        - 0.126 * j
                        + 0.096 * cos(3 * a + 2 * j)
                        + 0.048 * sin(7 * a + j)
                        + 0.017 * sin(34 * a)
                        + 0.013 * sin(61 * a)
                    ),
                )
            )

        obj = cloth(
            "Ragged panel",
            layer,
            46,
            23,
            back,
            lambda u, v: (
                (333 + 36 * sin(7 * u), 363 + 97 * v)
                if j == 0
                else (308 + 22 * sin(7 * u), 277 + 104 * v)
            ),
        )
        g = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.616) * 2.621))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        for i in range(26):
            p = layer(i / 26, 1)
            line(p, p - Z * rng.uniform(0.013, 0.073), 0.0021, hemp if not j else umber)
b.bone = "Cowl"


def wrap(u, v):
    a = tau * u
    r = 0.129 + 0.249 * v + 0.012 * sin(18 * a + 7 * v) + 0.007 * cos(a * 31 - v * 4)
    h = (
        1.479
        + 0.099 * sin(a) ** 2 * sin(pi * v)
        - v
        * (
            0.362
            - 0.149 * max(0, cos(a)) ** 3
            + 0.026 * sin(7 * a)
            + 0.011 * cos(a * 37)
        )
    )
    return V((r * sin(a), -(r - 0.027) * cos(a), h))


cloth(
    "Short cape",
    wrap,
    77,
    28,
    back,
    lambda u, v: (312 + 57 * sin(u * tau), 112 + 82 * v),
)
for i in range(59):
    p = wrap(i / 59, 1)
    line(p, p - Z * rng.uniform(0.009, 0.041), 0.0023, umber)
b.tube("Folded edge", lambda t: wrap(t, 0.979), lambda t: 0.0051, oxblood, 82)


def shawl(u, v):
    a = tau * u
    r = 0.087 + 0.113 * v + 0.012 * sin(v * 16 + 4 * a)
    return V(
        (
            r * sin(a),
            -0.019 - r * cos(a),
            1.492
            - 0.116 * v
            - 0.069 * v * max(0, cos(a)) ** 3
            + 0.012 * sin(6 * a + 3 * v),
        )
    )


cloth(
    "Rust scarf",
    shawl,
    67,
    23,
    back,
    lambda u, v: (322 + 29 * cos(tau * u), 103 + 23 * v),
)
for j in range(4):
    b.tube("Welt", lambda t: shawl(t, 0.041 + 0.27 * j), lambda t: 0.007, oxblood, 61)
b.bone = "Cord"
for j in range(4):
    p = points[b.bone] + V((-0.026 * j, 0.119 + 0.014 * j, -0.014 * j))
    b.tube(
        "Tie",
        lambda t: p
        + V(
            (
                -0.189 * t,
                0.149 * t + 0.013 * sin(9 * t + j),
                -0.242 * t + 0.023 * cos(7 * t + j),
            )
        ),
        lambda t: 0.014 * (1 - 0.73 * t),
        oxblood,
        19,
    )
b.bone = "Spine"


def strap(u, v):
    a = pi * v
    return V(
        (
            -0.139 + 0.008 * cos(2 * a) + 0.061 * (u - 0.5),
            -(0.218 + 0.123 * sin(a)) * cos(a) - 0.012,
            1.028 + 0.432 * sin(a),
        )
    )


b.grid("Sling", strap, 5, 43, leather)
for u in (0, 1):
    b.tube("Edge", lambda t: strap(u, t), lambda t: 0.004, umber, 42)
for j in range(9):
    spot(strap(0.5, 0.163 + 0.087 * j), 0.006, brass)
b.bone = "Pouch"
p = points[b.bone] + V((-0.112, 0.048, -0.163))
q = Q(Z, -2.12) @ Q(Y, -0.184)
profile(
    "Printer's bag",
    p,
    [
        (-0.161, 0, 0, 0),
        (-0.147, 0.123, 0.069, 0),
        (0.056, 0.158, 0.096, 0),
        (0.117, 0.166, 0.086, 0),
        (0.122, 0.164, 0.074, 0),
        (0.073, 0.146, 0.059, 0),
    ],
    back,
    lambda u, v: (359 + 16 * sin(tau * u), 348 - 46 * v),
    36,
    q,
)
for s in (-1, 1):
    line(points[b.bone] + Y * 0.071 * s, p + q @ V((s * 0.122, 0, 0.101)), 0.016, umber)
    line(
        p + q @ V((s * 0.078, -0.081, 0.122)),
        p + q @ V((s * 0.078, -0.061, -0.104)),
        0.012,
        leather,
    )
    band(
        "Rivet",
        p + q @ V((s * 0.078, -0.089, 0.049)),
        0.018,
        0.019,
        0.004,
        brass,
        q @ Q(X, pi / 2),
    )
for j in range(4):
    a = q @ Q(Y, (j - 1.5) * 0.211)
    origin = p + q @ V(((j - 1.5) * 0.052, 0, 0.051))

    def roll(u, v):
        w = 4 * pi * u
        r = 0.022 + 0.01 * u
        return origin + a @ V((r * sin(w), r * cos(w), 0.238 * v + 0.017 * sin(j * 4)))

    cloth("Rolled print", roll, 32, 9, front, lambda u, v: (369 + 34 * u, 193 - 43 * v))
    band("Tie", origin + a @ Z * 0.147, 0.033, 0.033, 0.0039, umber, a)
b.bone = "Root"
for s in (-1, 1):
    band(
        "Clasp",
        V((-0.131, 0.182 * s, 1.044)),
        0.039,
        0.021,
        0.0041,
        brass,
        Q(X, pi / 2),
    )
    line(V((-0.131, 0.182 * s, 1.038)), points["Pouch"] + Y * s * 0.097, 0.014, leather)
b.bone = "Spine"
for s in (-1, 1):
    b.tube(
        "Neck cord",
        lambda t: V(
            (s * (0.021 + 0.038 * t), -0.083 + 0.024 * t * t, 1.446 + 0.082 * t)
        ),
        lambda t: 0.007 * sin(pi * t),
        flesh,
        15,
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
        (folder / "march-source-final/iris_jut/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.264
    return local(1.038 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Anchor rubbings seller")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Iris Jut", mesh)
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
    return (a.x * 627 * (1 - v) + (317 + 4 * u) * v, a.y * 627 * (1 - v) + 37 * v)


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
        (-0.082, 0.036, 0.036, 0.012),
        (-0.057, 0.072, 0.056, 0.012),
        (-0.021, 0.084, 0.077, 0.012),
        (0.025, 0.089, 0.079, 0.006),
        (0.059, 0.072, 0.069, 0.009),
        (0.078, 0.054, 0.051, 0.008),
        (0.09, 0.029, 0.033, 0.008),
        (0.094, 0, 0, 0.006),
    ],
    front,
    lambda u, v: (317 + 4 * sin(6 * u), 60 - 13 * v),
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
    end = local(0.085 * sin(a), 0.021 - 0.031 * cos(a), -0.076 + 0.042 * abs(sin(a)))
    return p.lerp(end, v) - turn @ Z * (0.005 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (318 + 4 * sin(4 * u), 54 + 5 * v)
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
    p = local(s * 0.092, -0.005, -0.024)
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
    mesh.vertices[i].co -= turn @ (Y * (0.0073 if i in (33, 133) else 0.0094))
b.eyes(mesh, gaze=0.528, opening=0.00523)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.161, 0.129, 0.112, 1)
chestnut = material("Chestnut", (0.022, 0.012, 0.009))
copper = material("Copper", (0.074, 0.036, 0.019))
for s in (-1, 1):
    a, brow, c = [vs[i] for i in ((55, 52, 46) if s < 0 else (285, 282, 276))]

    def arch(t):
        return (
            (1 - t) ** 2 * a
            + 2 * t * (1 - t) * brow
            + t * t * c
            + turn @ V((0, -0.002 - 0.006 * sin(pi * t), 0.002 * sin(pi * t)))
        )

    b.tube("Brow", arch, lambda t: 0.001 + 0.0022 * sin(pi * t), chestnut, 22)
    for i in range(19):
        p = arch(i / 19)
        line(
            p,
            p + turn @ V((0.003 * s, -0.001, 0.0036)),
            0.00073,
            copper if i % 8 == 0 else chestnut,
        )
for s in (-1, 1):
    cheek = vs[123 if s < 0 else 352]
    for j in range(7):
        p = cheek + turn @ V((0.013 * cos(j * 3), -0.001, 0.008 * sin(j * 1.3)))
        spot(p, 0.0016, copper)
    p = local(s * 0.098, -0.009, -0.054)
    band("Ear wire", p, 0.011, 0.021, 0.002, brass, turn @ Q(X, pi / 2))
    globe("Moon bead", p - turn @ Z * 0.024, (0.007, 0.007, 0.009), linen, 12)


def crown(u, v):
    a = tau * u
    h = v * pi * 0.5
    r = (0.113 + 0.005 * cos(15 * a + v * 6) + 0.006 * sin(19 * a - 4 * v)) * cos(h)
    return local(
        r * sin(a),
        0.012 - 1.114 * r * cos(a),
        -0.016 + 0.086 * cos(a) * cos(h) + 0.123 * sin(h),
    )


b.grid("Hair", crown, 62, 22, chestnut)
for s in (-1, 1):
    for i in range(31):

        def pin(t):
            a = -0.314 + s * (3.512 * t + 0.047 * sin(t * 22 + i))
            h = 0.031 + 0.931 * i / 31 + 0.081 * sin(t * 9 + i)
            return crown(a / tau, h) + turn @ V(
                (
                    0.014 * sin(13 * t + i) * sin(a) + 0.009 * s,
                    -0.013 * cos(18 * t + i) * cos(a),
                    0.011 * cos(12 * t + i),
                )
            )

        b.tube(
            "Twist",
            pin,
            lambda t: 0.0061 * max(0, sin(pi * t)) ** 0.419 + 0.0006,
            copper if i % 6 == 0 else chestnut,
            27,
        )
b.bone = "Tresses"
knot = local(-0.084, 0.103, 0.037)
globe("Knot", knot, (0.079, 0.082, 0.093), chestnut, 21)
for i in range(28):
    q = turn @ Q(Z, i * 0.748) @ Q(Y, 0.296 * sin(2 * i))
    band(
        "Coil",
        knot + Z * 0.029 * cos(i),
        0.08 + 0.016 * sin(i * 4),
        0.069,
        0.0073,
        chestnut if i % 5 else copper,
        q,
    )
for j in range(33):
    a = j * 2.417
    l = rng.uniform(0.119, 0.238)

    def ribbon(t):
        return knot + turn @ V(
            (
                0.05 * cos(a) + 0.017 * sin(19 * t + j) - 0.091 * t,
                0.022 * sin(9 * t + j) + 0.116 * t * sin(a),
                0.057 - l * t + 0.036 * sin(4 * t + j),
            )
        )

    b.tube(
        "Copper ribbon",
        ribbon,
        lambda t: 0.0047 * (1 - 0.837 * t),
        rust if j % 4 == 0 else copper if j % 3 else chestnut,
        23,
    )
    if j % 4 == 0:
        spot(ribbon(0.734), 0.0057, brass)
b.bone = "Locks"
for s in (-1, 1):
    for i in range(14):

        def ringlet(t):
            return local(
                -0.041 + s * (0.052 + 0.093 * t + 0.011 * sin(13 * t + i)) + 0.034 * t,
                -0.102 + 0.061 * t * t + 0.014 * sin(14 * t + i * 0.372),
                0.103 - (0.142 + 0.033 * cos(i)) * t + 0.018 * cos(15 * t + i),
            )

        b.tube(
            "Pin curl",
            ringlet,
            lambda t: 0.0031 * (1 - 0.826 * t),
            chestnut if i % 5 else copper,
            23,
        )
origin = points["Folio"]
angle = Q(Z, 0.147) @ Q(Y, -0.244) @ Q(X, -0.109)
paper = material("Pressed rag", (0.637, 0.481, 0.327))


# The contact print on the top folio and flying charcoal impression
# share their design, with individually shaded flukes.
def anchor(p, q, r, mat):
    def pt(x, z):
        return p + q @ V((x * r, 0, z * r))

    line(pt(0, 0.059), pt(0, -0.071), 0.0059 * r, mat)
    line(pt(-0.052, 0.042), pt(0.052, 0.042), 0.0051 * r, mat)
    band("Eye", pt(0, 0.079), 0.016 * r, 0.016 * r, 0.0044 * r, mat, q @ Q(X, pi / 2))
    for s in (-1, 1):

        def hook(t):
            return pt(s * 0.083 * t, -0.07 + 0.058 * t * t)

        b.tube("Curve", hook, lambda t: 0.0055 * r, mat, 19)
        for j in range(5):
            line(
                hook(0.87),
                pt(s * (0.069 + 0.005 * j), 0.006 - 0.007 * j),
                0.003 * r,
                mat,
            )


b.bone = "Folio"
for i in range(5):
    b.bone = f"Sheet.{i}"
    p = points[b.bone]
    q = angle @ Q(Y, 0.119 * (i - 4))

    def leaf(u, v):
        return p + q @ V(
            (
                0.232 * (u - 0.5) + 0.002 * sin(18 * v),
                -0.007 * cos(6 * u) + 0.017 * v * v + 0.003 * sin(u * 5 + v * 3),
                0.287 * v + 0.003 * cos(u * 41) + 0.006 * sin(7 * u),
            )
        )

    b.grid("Paper", leaf, 23, 18, paper)
    for j in (0, 1):
        b.tube(
            "Mark",
            lambda t: leaf(0.074 + 0.846 * t, 0.077 + 0.838 * j) - Y * 0.002,
            lambda t: 0.0016,
            umber,
            17,
        )
        b.tube(
            "Mark",
            lambda t: leaf(0.074 + 0.846 * j, 0.077 + 0.838 * t) - Y * 0.002,
            lambda t: 0.0016,
            umber,
            17,
        )
    if i == 4:
        anchor(leaf(0.5, 0.51) - q @ Y * 0.021, q, 0.97, coal)
    for j in range(3):
        line(
            leaf(0.072, 0.028 + j * 0.009), leaf(0.273, 0.028 + j * 0.009), 0.0013, coal
        )
b.bone = "Hand.1"
p = V((0.236, -0.487, 1.161))
globe("Palm", p, (0.051, 0.032, 0.043), flesh, 17)
line(points[b.bone], p, 0.031, flesh)
for j in range(4):

    def grip(t):
        return p + V(
            (
                0.019 + 0.068 * t,
                -0.012 - 0.021 * sin(t * pi),
                0.025 - 0.017 * j + 0.024 * t,
            )
        )

    b.tube(
        "Grip",
        grip,
        lambda t: 0.0096 * (1 - 0.161 * t + 0.068 * sin(12 * t)),
        flesh,
        16,
    )
    globe("Tip", grip(1), (0.009, 0.009, 0.009), flesh, 11)
    line(grip(0.171), p + V((0, -0.019, 0.012)), 0.0068, flesh)
b.tube(
    "Thumb",
    lambda t: p + V((-0.051 * t, 0.023 * t, 0.061 * t)),
    lambda t: 0.013 - 0.002 * t,
    flesh,
    13,
)
globe("Pad", p + V((-0.051, 0.023, 0.061)), (0.011, 0.012, 0.012), flesh, 11)
b.bone = "Hand.-1"
p = points["Fingers"]
line(points[b.bone], p, 0.027, flesh)
globe("Palm", p, (0.026, 0.042, 0.041), flesh, 17)
b.bone = "Fingers"
for i in range(4):

    def mark(t):
        return p + V(
            (
                -0.013 + 0.028 * t * t,
                0.017 * (i - 1.5) * (1 + 0.123 * t),
                -0.018 - 0.078 * t + 0.013 * abs(i - 1) * t,
            )
        )

    b.tube(
        "Chalk finger",
        mark,
        lambda t: 0.0098 * (1 - 0.18 * t + 0.061 * sin(t * 14)),
        flesh,
        16,
    )
    globe("Smudge", mark(1), (0.008, 0.009, 0.009), coal if i < 2 else flesh, 11)
    line(mark(0.231), p - X * 0.016, 0.0051, flesh)
b.tube(
    "Thumb",
    lambda t: p + V((0.027 * t, -0.034 - 0.017 * sin(t * pi), 0.018 - 0.066 * t)),
    lambda t: 0.012 - 0.001 * t,
    flesh,
    13,
)
globe("Pad", p + V((0.027, -0.034, -0.048)), (0.01, 0.011, 0.011), flesh, 11)
dust = material("Chalk", (0.693, 0.619, 0.481))
for i in range(6):
    b.bone = f"Mark.{i}"
    p = points[b.bone]
    if i == 0:
        anchor(p, Q(), 1.791, coal)
        anchor(p + 0.014 * Y, Q(), 2.03, dust)
    else:
        for j in range(8):
            d = p + V((0.074 * sin(3 * j), 0.031 * j, 0.077 * cos(j * 3)))
            spot(d, 0.011 + 0.004 * sin(j * 4), dust if j % 3 else coal)
# The skirt folds and tunic include blended weights. Consolidate both
# those and the rigid pieces, preserving vertex group names and UV seams.
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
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


def arm(key, shift, spine, s, mat, target, mount):
    k = f".{s}"
    a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
    shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
    offset = mat @ (h - points[mount])
    delta = target + offset - shoulder
    limit = (c - a).length + (h - c).length - 0.006
    if delta.length > limit:
        target -= delta.normalized() * (delta.length - limit)
    local = points["Spine"] + spine.inverted() @ (
        target + offset - points["Spine"] - shift
    )
    reach(
        key,
        ["Arm" + k, "Forearm" + k, "Hand" + k],
        local,
        V((s * 0.829, 0.092, -1)),
        spine.inverted() @ mat,
    )


def rotate(a, b, c):
    return Q(X, a) @ Q(Y, b) @ Q(Z, c)


# Each beat states body weight, spine and head angles, then the two
# hand destinations with their rotations. Overlap beats on the recovery.
def direction(phrase, shift, torso, look, carry, grip, gesture, wrist):
    values = [shift, torso, look, carry, grip, gesture, wrist]
    for weight, *pose in phrase:
        if weight:
            for k, target in enumerate(pose):
                values[k] = values[k].lerp(V(target), weight)
    return values


counts = dict(Idle=98, Move=36, Attack=60, Hit=18, Victory=72, Yield=54)
out = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0
    sell = beat("Idle", 0.019, 0.206, 0.286, 0.514)
    inspect = beat("Idle", 0.297, 0.576, 0.71, 0.957)

    def wind(a, b, c, d):
        return beat("Attack", a / 60, b / 60, c / 60, d / 60)

    choose = wind(0, 8, 11, 18)
    draw = wind(9, 18, 20, 26)
    peel = wind(19, 26, 28, 35)
    push = wind(25, 32, 34, 42)
    fold = wind(33, 43, 45, 52)
    settle = wind(44, 52, 54, 60)
    hit = beat("Hit", 0, 0.156, 0.219, 0.557)
    recover = beat("Hit", 0.164, 0.42, 0.54, 0.987)
    reveal = beat("Victory", 0.031, 0.237, 0.336, 0.564)
    admire = beat("Victory", 0.291, 0.542, 0.653, 0.846)
    bow = beat("Victory", 0.623, 0.915)
    shock = beat("Yield", 0.032, 0.168, 0.237, 0.534)
    sink = beat("Yield", 0.152, 0.641)
    hold = beat("Yield", 0.42, 0.936)
    phrase = [
        (
            sell,
            (0.056, 0.019, -0.017),
            (-0.074, 0.116, -0.259),
            (-0.104, -0.161, -0.32),
            (0.167, -0.597, 1.373),
            (-0.063, 0.236, -0.227),
            (-0.519, -0.333, 1.28),
            (0.217, 1.411, 0.387),
        ),
        (
            inspect,
            (-0.062, -0.048, -0.066),
            (0.201, -0.116, 0.214),
            (0.334, 0.141, -0.272),
            (0.113, -0.449, 1.201),
            (0.39, 0.134, -0.266),
            (-0.108, -0.584, 1.156),
            (0.142, -1.096, 0.433),
        ),
        (
            choose,
            (-0.052, -0.061, -0.094),
            (0.222, -0.138, 0.139),
            (0.316, 0.15, -0.276),
            (0.043, -0.456, 1.101),
            (0.279, 0.317, -0.184),
            (-0.098, -0.593, 1.142),
            (-0.361, -1.17, 0.173),
        ),
        (
            draw,
            (0.119, 0.063, -0.054),
            (-0.134, 0.161, 0.417),
            (0.063, -0.131, -0.541),
            (0.354, -0.329, 1.443),
            (-0.279, 0.073, -0.369),
            (0.039, -0.487, 1.401),
            (-0.38, -1.036, -0.24),
        ),
        (
            peel,
            (-0.043, -0.084, -0.079),
            (0.14, -0.118, -0.382),
            (-0.103, 0.179, 0.099),
            (0.084, -0.611, 1.324),
            (-0.219, 0.391, -0.309),
            (-0.558, -0.436, 1.492),
            (0.086, 0.334, 0.596),
        ),
        (
            push,
            (-0.123, -0.168, -0.149),
            (0.31, -0.137, -0.581),
            (-0.185, 0.132, 0.314),
            (0.037, -0.781, 1.194),
            (-0.283, 0.167, -0.083),
            (-0.479, -0.158, 1.054),
            (0.289, 0.39, -0.214),
        ),
        (
            fold,
            (0.084, 0.061, -0.116),
            (-0.12, 0.117, 0.329),
            (0.32, 0.154, -0.412),
            (0.261, -0.391, 1.113),
            (0.517, 0.319, -0.28),
            (-0.046, -0.471, 1.166),
            (-0.19, -0.81, 0.144),
        ),
        (
            settle,
            (0.051, -0.028, -0.053),
            (0.109, 0.071, -0.22),
            (0.154, -0.162, -0.196),
            (0.113, -0.419, 1.234),
            (0.157, 0.281, 0.174),
            (-0.337, -0.394, 0.981),
            (0.11, -0.36, -0.163),
        ),
        (
            hit,
            (-0.113, 0.077, -0.066),
            (-0.223, -0.221, 0.291),
            (-0.243, 0.138, -0.331),
            (0.413, -0.372, 1.567),
            (-0.262, 0.58, 0.239),
            (-0.611, -0.197, 1.209),
            (0.21, 0.714, -0.291),
        ),
        (
            recover,
            (0.059, -0.053, -0.138),
            (0.27, 0.128, -0.276),
            (0.239, -0.193, -0.154),
            (0.018, -0.483, 1.201),
            (0.112, 0.841, 0.071),
            (-0.117, -0.593, 1.253),
            (0.679, -0.713, 0.226),
        ),
        (
            reveal,
            (-0.043, -0.084, -0.129),
            (0.277, -0.091, 0.243),
            (0.319, 0.171, -0.402),
            (0.074, -0.543, 1.033),
            (0.463, 0.237, -0.25),
            (-0.189, -0.537, 1.136),
            (0.143, -1.142, 0.271),
        ),
        (
            admire,
            (0.104, 0.054, -0.036),
            (-0.161, 0.148, 0.33),
            (-0.249, -0.122, 0.092),
            (0.421, -0.421, 1.717),
            (-0.194, 0.384, -0.213),
            (-0.491, -0.393, 1.371),
            (0.248, 1.214, 0.117),
        ),
        (
            bow,
            (-0.034, -0.043, -0.084),
            (0.218, -0.093, -0.281),
            (0.121, -0.079, -0.263),
            (0.019, -0.391, 1.226),
            (0.071, 0.276, -0.107),
            (-0.129, -0.527, 1.291),
            (-0.184, -1.197, 0.353),
        ),
        (
            shock,
            (0.083, 0.072, -0.059),
            (-0.191, 0.149, 0.273),
            (-0.142, 0.173, -0.31),
            (0.413, -0.313, 1.331),
            (-0.113, 0.291, 0.392),
            (-0.427, -0.347, 1.219),
            (0.17, -0.317, 0.257),
        ),
        (
            sink,
            (-0.109, -0.081, -0.212),
            (0.209, -0.184, -0.269),
            (0.242, 0.197, -0.212),
            (0.211, -0.461, 0.931),
            (0.513, 0.273, -0.072),
            (-0.449, -0.457, 0.629),
            (-0.164, -0.117, 0.241),
        ),
        (
            hold,
            (-0.142, -0.169, -0.313),
            (0.561, -0.159, -0.177),
            (0.208, -0.112, -0.128),
            (-0.071, -0.632, 0.724),
            (0.496, 0.318, -0.251),
            (-0.227, -0.723, 0.767),
            (0.374, -1.213, 0.516),
        ),
    ]
    shift, tilt, gaze, folio, grip, palm, wrist = direction(
        phrase,
        V((0.048 * step, 0, 0.008 * rest - 0.029 * step**2)),
        V((0.022 * rest + 0.076 * step**2, 0.067 * step, -0.172 * step)),
        V((0.037 * rest + 0.072 * step, 0.043 * rest, 0.128 * step)),
        origin + V((0.017 * rest, -0.084 * step, 0.016 * rest + 0.021 * step**2)),
        V((0.102 * step, 0.068 * rest, 0.193 * step)),
        points["Fingers"]
        + V((0.013 * rest, 0.142 * step, 0.019 * rest + 0.048 * step**2)),
        V((0.226 * step, -0.124 * rest, 0.219 * step)),
    )
    key("Root", Q(), shift)
    spine = rotate(*tilt)
    key("Spine", spine)
    key("Head", rotate(*gaze))
    lag = (
        0.117 * step
        + 0.093 * sell
        - 0.162 * inspect
        - 0.123 * choose
        + 0.223 * draw
        - 0.327 * peel
        - 0.128 * push
        + 0.231 * fold
        - 0.142 * settle
        + 0.31 * hit
        - 0.164 * recover
        - 0.183 * reveal
        + 0.264 * admire
        - 0.139 * bow
        - 0.241 * hold
    )
    key("Locks", Q(X, 0.077 * rest - 0.683 * lag))
    key(
        "Tresses",
        Q(Y, lag * 0.71)
        @ Q(X, -0.196 * step - 0.139 * peel - 0.284 * recover - 0.217 * hold),
    )
    key(
        "Cord",
        Q(Y, 0.088 * rest + 1.461 * lag)
        @ Q(
            X,
            0.214 * step
            + 0.219 * inspect
            + 0.479 * push
            + 0.311 * recover
            + 0.328 * hold,
        ),
    )
    key("Cowl", Q(Y, 0.156 * lag) @ Q(X, 0.067 * push + 0.074 * hold))
    key(
        "Pouch",
        Q(
            X,
            0.17 * step
            + 0.114 * sell
            - 0.23 * choose
            + 0.187 * draw
            - 0.346 * push
            + 0.194 * fold
            + 0.291 * hit
            - 0.161 * reveal
            - 0.41 * hold,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.128 * step)
            + Z * (0.099 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.371 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.218 * step
                - 0.146 * choose
                - 0.193 * push
                - 0.138 * recover
                - 0.231 * hold,
            )
            @ Q(Y, -s * (0.089 * draw + 0.147 * push + 0.16 * sink)),
            Z * max(0, -shift.z - 0.033) * 0.63,
        )
    q = rotate(*grip)
    arm(key, shift, spine, 1, q, folio, "Folio")
    arm(key, shift, spine, -1, rotate(*wrist), palm, "Fingers")
    key("Folio")
    key(
        "Fingers",
        Q(
            Y,
            0.113 * rest
            + 0.229 * step
            - 0.396 * choose
            - 0.512 * draw
            + 0.314 * peel
            + 0.414 * push
            - 0.353 * fold
            - 0.399 * recover
            + 0.517 * admire
            - 0.391 * hold,
        ),
    )
    for i in range(5):
        angleChange = lag * 0.217 + (i - 2) * (
            0.009 * rest
            + 0.018 * step
            + 0.082 * inspect
            + 0.071 * choose
            - 0.026 * draw
            + 0.146 * peel
            + 0.074 * push
            + 0.162 * hit
            + 0.109 * reveal
            + 0.123 * admire
            + 0.089 * shock
        )
        sheet = Q(Y, angleChange) @ Q(X, 0.419 * lag)
        key(f"Sheet.{i}", sheet)
    base = points["Sheet.4"]
    emit = folio + q @ (base - origin + sheet @ (angle @ V((0, -0.012, 0.146))))
    for i in range(6):
        start = 25 + i % 3
        k = f"Mark.{i}"
        if name == "Attack" and frame == start:
            out[i] = emit
        u = min(1, max(0, (frame - start) / 9))
        late = max(0, frame - start - 9)
        dest = V((0, -1.54, 1.08))
        if i:
            dest += V(
                (
                    0.248 * sin(tau * i / 5),
                    0.099 * sin(i * 1.87),
                    0.229 * cos(tau * i / 5),
                )
            )
        pos = out.get(i, emit).lerp(dest, u) + V(
            (-0.051 * sin(pi * u), -0.061 * late, 0.117 * sin(pi * u) - 0.008 * late**2)
        )
        active = wind(start - 1, start, start + 19, start + 22)
        size = wind(start, start + 5, start + 12, start + 18) * (0.471 + 0.693 * u)
        key(
            k,
            rotate(
                active * (0.127 - 0.16 * u),
                active * (0.562 * (1 - u) + 0.12 * late),
                active * (0.783 * sin(pi * u)),
            ),
            active * (pos - shift - points[k]),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, size)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
