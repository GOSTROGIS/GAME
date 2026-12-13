"""Ludo Quay, locker keeper of Gloamharbor. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Ludo Quay"]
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


pivot = V((0, -0.049, 1.575))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.465), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.263, -0.005, 1.334), "Spine")
    joint(
        "Forearm" + k,
        (-0.407, -0.109, 1.081) if s < 0 else (0.431, -0.059, 1.092),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.361, -0.333, 0.937) if s < 0 else (0.376, -0.192, 0.849),
        "Forearm" + k,
    )
joint("Ring", (-0.347, -0.384, 0.864), "Hand.-1")
joint("Fingers", (0.368, -0.201, 0.806), "Hand.1")
joint("Satchel", (-0.252, 0.041, 1.011), "Root")
joint("Tie", (0.021, -0.249, 1.386), "Spine")
joint("Locks", (0, -0.115, 1.643), "Head")
turn = Q(Z, 0.168) @ Q(X, -0.133) @ Q(Y, -0.117)
hanger = Q(Z, 0.378) @ Q(X, pi / 2)
for i in range(5):
    a = pi + (i - 2) * 0.273
    joint(
        f"Key.{i}",
        bones["Ring"].head + hanger @ V((0.076 * sin(a), 0.076 * cos(a), 0)),
        "Ring",
    )
for j in range(9):
    t = (j + 0.43) / 9
    joint(
        f"Tag.{j}",
        (-0.242 + 0.51 * t, -0.227 - 0.139 * sin(pi * t), 1.379 - 0.376 * t),
        "Spine",
    )
for i in range(6):
    joint(f"Letter.{i}", (0, 0, 1.068), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(173)
front = paint("Locker keeper", folder / "march-concepts/ludo_quay.webp")
back = paint("Gloamharbor", folder / "march-back-paintings/ludo_quay-rear.webp")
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
    p = V((0.195 * s, 0.067 * s, 0))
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
        lambda u, v: (317 + s * 68 + 11 * sin(tau * u), 588 - v * 47),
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
        lambda u, v: (248 + 16 * sin(6 * u), 527 - 39 * v),
    )
    band("Roll", p + q @ Z * 0.151, 0.086, 0.092, 0.012, umber, q)
    globe("Knee", a, (0.105, 0.11, 0.112), leather)
    b.bone = "Thigh" + k
    hip = points[b.bone]

    def leg(u, v):
        angle = tau * u
        w = (
            0.109
            + 0.025 * sin(pi * v)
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
        lambda u, v: (249 + 22 * sin(u * 6), 431 + 44 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k

    # Layers of frayed linen flare beneath a split belt.
    def flap(u, v):
        a = s * (0.108 + 0.093 * v + (u if s > 0 else 1 - u) * 3.06 - 0.061 * v)
        w = (
            0.293
            + 0.118 * v
            + 0.013 * cos(18 * a - 4 * v)
            + 0.009 * sin(a * 31 + 3 * v)
        )
        z = 1.069 - v * (
            0.684
            + 0.021 * sin(3 * a)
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
        lambda u, v: (337 + 25 * sin(u * 8), 274 + 137 * v),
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
        0.283,
        0.247,
        0.021,
        umber if not j else leather,
    )
for s in (-1, 1):
    b.tube(
        "Crossed belt",
        lambda t: V(
            (
                s * 0.268 * sin(pi * (t - 0.5)),
                -0.264 * sin(pi * t),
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
        (1.35, 0.103, 0.104, 0),
        (1.422, 0.109, 0.096, -0.008),
        (1.457, 0.093, 0.091, -0.012),
        (1.492, 0.079, 0.083, -0.023),
        (1.522, 0.083, 0.084, -0.036),
        (1.546, 0.088, 0.083, -0.041),
        (1.557, 0.087, 0.081, -0.033),
    ],
    front,
    lambda u, v: (317 + 6 * sin(6 * u), 112 - 23 * v),
)


def shirt(u, v):
    a = u * tau
    w = (
        0.242
        + 0.061 * sin(pi * v * 0.98)
        - 0.106 * v**8
        + 0.012 * sin(16 * a + 3 * v)
        + 0.007 * sin(27 * a - 8 * v)
    )
    return V((w * sin(a), -0.829 * w * cos(a), 1.001 + 0.429 * v))


cloth(
    "Ruffled shirt",
    shirt,
    57,
    29,
    front,
    lambda u, v: (351 + 11 * sin(tau * u), 207 - 64 * v),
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
            0.088
            + 0.031 * sin(v * 2.367)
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
        lambda u, v: (222 + 14 * sin(7 * u), 157 + 27 * v),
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
        lambda u, v: (211 + 31 * v, 191 + 29 * v + 4 * sin(6 * u)),
        turn=q,
    )

    def cuff(u, v):
        a = u * tau
        r = (
            0.064
            + 0.007 * cos(11 * a + 6 * v)
            + 0.021 * sin(v * pi)
            + 0.008 * sin(8 * a - 17 * v)
        )
        return c + q @ V(
            (r * sin(a), -r * cos(a), -0.061 + 0.147 * v + 0.023 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        42,
        18,
        front,
        lambda u, v: (231 + 8 * cos(6 * u), 204 + 21 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.084 * edge), v),
            52,
            4,
            front,
            lambda u, v: (223 + 11 * u, 202 + 13 * v),
        )
    b.tube("Inner seam", lambda t: cuff(t, 0.01), lambda t: 0.014, umber, 47)
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, linen, 52)
    globe("Wrist", wrist, (0.035, 0.036, 0.036), flesh, 15)
    for i in (-1, 1):
        b.tube(
            "Wrist tendon",
            lambda t: c.lerp(wrist, t) + q @ V((i * 0.012, -0.046 + 0.013 * t, 0)),
            lambda t: 0.0038 * sin(t * pi),
            flesh,
            15,
        )
b.bone = "Spine"
black = material("Bitumen", (0.019, 0.013, 0.011))
clay = material("Brick", (0.213, 0.059, 0.033))
bone = material("Scrimshaw", (0.613, 0.521, 0.387))


def coat(u, v):
    a = 0.203 + (tau - 0.406) * u
    r = 0.286 + 0.053 * sin(v * pi) - 0.134 * v**9 + 0.013 * sin(21 * a + v * 3)
    return V(
        (
            r * sin(a),
            -0.886 * r * cos(a),
            1.033 + 0.386 * v - 0.04 * v * max(0, cos(a)) ** 3,
        )
    )


cloth(
    "Great coat",
    coat,
    67,
    27,
    back,
    lambda u, v: (292 + 21 * sin(tau * u), 204 - 66 * v),
)
for s in (-1, 1):
    b.tube("Placket", lambda t: coat((1 + s) / 2, t), lambda t: 0.011, leather, 31)
    for i in range(6):
        spot(coat((1 + s) / 2, i * 0.121 + 0.064), 0.008, brass)

    def collar(u, v):
        a = s * (0.141 + u * 3.164)
        return V(
            (
                (0.108 + 0.109 * v) * sin(a),
                -0.023 - (0.116 + 0.112 * v) * cos(a),
                1.461
                - 0.091 * v
                - 0.102 * v * max(0, cos(a)) ** 3
                + 0.007 * sin(7 * a),
            )
        )

    cloth(
        "Turned collar", collar, 27, 13, front, lambda u, v: (258 + 8 * u, 142 + 44 * v)
    )
    b.tube("Facing", lambda t: collar(t, 1), lambda t: 0.007, leather, 34)

    # Rolled wool yokes slope down onto the gathered sleeve.
    # A heavy piped lip and staggered tacks break the straight shoulder.
    def yoke(u, v):
        a = pi * (u - 0.5)
        fold = sin(12 * a + v * 3) * 0.005 + cos(8 * a - v * 4) * 0.007
        return V(
            (
                s * (0.111 + (0.045 + 0.164 * v) * cos(a) + fold * v),
                -0.012 + (0.119 + 0.1 * v) * sin(a),
                1.448
                - 0.113 * v * v
                + 0.034 * sin(pi * v)
                - 0.071 * sin(a) ** 2
                + fold * v
                + 0.016 * cos(a * 5) * v**3,
            )
        )

    cloth("Storm flap", yoke, 46, 21, back, lambda u, v: (229 + 37 * u, 148 + 35 * v))
    b.tube("Turned lip", lambda t: yoke(t, 1), lambda t: 0.006, leather, 46)
    for j in range(24):
        b.tube(
            "Tack",
            lambda t: yoke((j + 0.29 + 0.48 * t) / 24, 0.947) + Z * 0.003,
            lambda t: 0.00175,
            hemp,
            4,
        )
    b.bone = "Forearm" + f".{s}"
    p = points[b.bone]
    q = Z.rotation_difference((points["Hand" + f".{s}"] - p).normalized())
    profile(
        "Gauntlet",
        p,
        [
            (0.082, 0.082, 0.082, 0),
            (0.139, 0.082, 0.081, 0),
            (0.19, 0.091, 0.084, 0),
            (0.202, 0.089, 0.079, 0),
            (0.204, 0.043, 0.04, 0),
        ],
        front,
        lambda u, v: (242 + 12 * sin(tau * u), 255 + 12 * v),
        28,
        q,
    )
    b.bone = "Spine"


# Wind the scarf into the upper lip of the greatcoat.
def scarf(u, v):
    a = u * tau
    r = 0.104 + 0.089 * v + 0.015 * sin(v * 16 - a * 2)
    return V(
        (
            r * sin(a),
            -0.033 - (r + 0.03 * v) * cos(a),
            1.461
            - 0.083 * v
            - 0.044 * v * cos(a)
            + 0.014 * sin(4 * a + v)
            + 0.016 * cos(a * 2 + v * 4),
        )
    )


cloth(
    "Wrapped foulard",
    scarf,
    54,
    24,
    front,
    lambda u, v: (330 + 6 * sin(tau * u), 124 + 8 * v + 3 * sin(tau * u)),
)
for v in (0.075, 0.272, 0.941):
    b.tube("Welt", lambda t: scarf(t, v), lambda t: 0.0045, leather, 44)
b.bone = "Tie"
p = points["Tie"] - 0.014 * Y


def knot(u, v):
    a = tau * u
    r = (0.032 + 0.008 * cos(5 * a - v * 6)) * sin(pi * v)
    return p + V(
        (
            r * sin(a) + 0.022 * (v - 0.5),
            -r * cos(a),
            0.063 * (v - 0.5) + 0.005 * sin(a * 2) * sin(pi * v),
        )
    )


cloth(
    "Silk knot",
    knot,
    29,
    15,
    front,
    lambda u, v: (354 + 6 * sin(tau * u), 131 + 11 * v),
)
for s in (-1, 1):

    def silk(u, v):
        return p + V(
            (
                s * (0.052 * v + 0.065 * (u - 0.5)),
                -0.097 * v + 0.014 * cos(7 * u),
                -0.119 * v + 0.031 * u * v,
            )
        )

    cloth(
        "Neckerchief",
        silk,
        14,
        16,
        front,
        lambda u, v: (360 + 12 * u, 145 + 10 * v + 3 * u),
    )
b.bone = "Spine"


# Follow the uneven row of key tags over his belly.
def belt(u, v):
    p = V((-0.242 + 0.51 * v, -0.227 - 0.139 * sin(pi * v), 1.379 - 0.376 * v))
    return p + V((0.086 * u - 0.013, 0.012, 0.077 * u))


cloth(
    "Bandolier",
    belt,
    11,
    39,
    front,
    lambda u, v: (277 + 38 * u + 107 * v, 122 + 113 * v),
)
for edge in (0, 1):
    b.tube("Piping", lambda t: belt(edge, t), lambda t: 0.006, leather, 38)


def strap(u, v):
    # Clear the coat's fullest pleats across both sides of the back.
    # Fade the contact radius at the shoulder into the folded yoke.
    x = -0.176 + 0.387 * v + 0.083 * (u - 0.5)
    z = 1.379 - 0.377 * v + 0.052 * (u - 0.5)
    h = min(1, max(0, (z - 1.033) / 0.386))
    radius = 0.309 + 0.053 * sin(pi * h) - 0.134 * h**9
    seat = 0.886 * sqrt(max(0, radius**2 - x**2))
    arc = 0.205 + 0.119 * sin(pi * v) - 0.026 * (u - 0.5) * (2 * v - 1)
    return V((x, max(arc, seat), z))


cloth(
    "Shoulder belt",
    strap,
    12,
    52,
    back,
    lambda u, v: (351 + 20 * u - 96 * v, 111 + 108 * v),
)
for j in range(2):
    b.tube("Piping", lambda t: strap(j, t), lambda t: 0.005, umber, 52)
    b.tube(
        "Shoulder",
        lambda t: belt(j, 0).lerp(strap(j, 0), t) + Z * 0.072 * sin(pi * t),
        lambda t: 0.008,
        umber,
        21,
    )
    b.tube(
        "Clasp",
        lambda t: belt(j, 1).lerp(strap(j, 1), t) + X * 0.062 * sin(pi * t),
        lambda t: 0.01,
        leather,
        19,
    )
# Each tag's steel ring hooks onto a riveted leather tab. The tab
# stays on the belt while the stamped blanks swing on their own joints.
for i in range(9):
    b.bone = "Spine"
    v = (i + 0.43) / 9
    p = points[f"Tag.{i}"]
    anchor = belt(0.384, v) - 0.007 * Y
    line(anchor, p, 0.007, leather)
    spot(anchor, 0.007, brass)
    b.bone = f"Tag.{i}"
    p = points[b.bone]
    r = 0.025 + 0.005 * sin(i * 2.36)
    h = 0.056 + 0.016 * cos(i * 3)
    mat = [bone, clay, brass, bone, brass, clay, black, bone, umber][i]
    band("Loop", p - 0.02 * Z, 0.019, 0.021, 0.004, brass, Q(X, pi / 2))
    profile(
        "Fob",
        p,
        [
            (-0.034, 0, 0, 0),
            (-0.041, 0.013, 0.008, 0),
            (-0.053, r, 0.008, 0),
            (-0.051 - h, r, 0.007, 0),
            (-0.059 - h, r * 0.81, 0.006, 0),
            (-0.059 - h, 0, 0, 0),
        ],
        mat,
        n=15,
    )
    spot(p + V((0, -0.009, -0.048)), 0.005, iron)
    for j in range(4):
        if (i + 1) >> j & 1:
            t = p + V((0.014 * ((j % 2) - 0.5), -0.009, -0.071 - 0.019 * (j // 2)))
            line(t, t - Z * 0.012, 0.0026, ink if mat != black else brass)
b.bone = "Satchel"
p = points[b.bone] + V((-0.138, 0.049, -0.199))
q = Q(Z, -1.896) @ Q(Y, -0.126)
profile(
    "Post bag",
    p,
    [
        (-0.153, 0, 0, 0),
        (-0.142, 0.119, 0.058, 0),
        (0.094, 0.113, 0.069, 0),
        (0.134, 0.107, 0.047, 0),
        (0.139, 0, 0, 0),
    ],
    back,
    lambda u, v: (248 + 24 * sin(tau * u), 354 - 69 * v),
    24,
    q,
)
for s in (-1, 1):
    line(
        points[b.bone] + Y * 0.065 * s, p + q @ V((s * 0.097, 0, 0.096)), 0.023, leather
    )
    line(
        p + q @ V((s * 0.078, -0.061, 0.077)),
        p + q @ V((s * 0.078, -0.052, -0.118)),
        0.009,
        leather,
    )


def lid(u, v):
    return p + q @ V(
        (
            0.234 * (u - 0.5),
            -0.081 * sin(1.851 * v),
            0.146 - 0.158 * v + 0.031 * abs(2 * u - 1),
        )
    )


cloth("Satchel flap", lid, 23, 14, back, lambda u, v: (221 + 42 * u, 297 + 31 * v))
b.tube("Lip", lambda t: lid(t, 1), lambda t: 0.005, umber, 26)
band("Buckle", lid(0.5, 0.92), 0.024, 0.024, 0.006, brass, q @ Q(X, pi / 2))
b.bone = "Spine"


def bridge(u, v):
    return belt(u, 0).lerp(strap(u, 0), v) + Z * 0.072 * sin(pi * v)


cloth("Tanned bridge", bridge, 9, 19, back, lambda u, v: (371 + 12 * u, 146 - 44 * v))
for j in range(3):
    spot(bridge(0.48, 0.11 + j * 0.073), 0.006, brass)
for e in (0.085, 0.915):
    b.tube(
        "Shoulder buckle",
        lambda t: bridge(e, 0.052 + 0.192 * t) + Z * 0.006,
        lambda t: 0.0042,
        brass,
        10,
    )
for e in (0.052, 0.244):
    b.tube(
        "Shoulder buckle",
        lambda t: bridge(0.085 + 0.83 * t, e) + Z * 0.006,
        lambda t: 0.0042,
        brass,
        10,
    )
for edge in (0.085, 0.915):
    for j in range(32):
        b.tube(
            "Ledger stitching",
            lambda t: belt(edge, (j + 0.15 + 0.53 * t) / 32) - Y * 0.004,
            lambda t: 0.00152,
            hemp,
            4,
        )

cloth(
    "Side clasp",
    lambda u, v: belt(u, 1).lerp(strap(u, 1), v) + X * 0.062 * sin(pi * v),
    9,
    21,
    back,
    lambda u, v: (321 + 9 * u, 205 + 9 * v),
)
b.bone = "Root"


def panel(u, v):
    return V(
        (
            0.343 * (u - 0.5),
            -0.213 - 0.045 * v + 0.021 * cos(15 * u + v * 4),
            1.024 - v * (0.297 + 0.066 * u + 0.015 * cos(17 * u)),
        )
    )


cloth("Inner shirt", panel, 33, 15, front, lambda u, v: (341 + 24 * u, 296 + 42 * v))
for j in range(4):
    spot(panel(0.497, 0.159 + j * 0.219), 0.008, brass)
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/ludo_quay/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 1.907
    return local(1.136 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Locker keeper")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Ludo Quay", mesh)
bpy.context.collection.objects.link(face)
face.parent = rig
face.vertex_groups.new(name="Head").add(list(range(468)), 1, "REPLACE")
face.modifiers.new("Portrait", "ARMATURE").object = rig
for f in mesh.polygons:
    f.use_smooth = True
uv(face, lambda i: (min(lm[i].x, 344 / 627), 1 - lm[i].y))
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    a = (u - 0.5) * pi
    p = vs[rim[round(u * 14)]]
    return p.lerp(local(0.088 * sin(a), 0.021, 0.011 + 0.084 * cos(a)), v) + turn @ V(
        (0.005 * sin(a), -0.008, 0.012 * cos(a))
    ) * sin(v * pi)


def brow_color(u, v):
    a = lm[rim[round(14 * u)]]
    return (a.x * 627 * (1 - v) + (317 + 4 * u) * v, a.y * 627 * (1 - v) + 46 * v)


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
    lambda u, v: (317 + 4 * sin(6 * u), 69 - 13 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (318 + 4 * sin(4 * u), 63 + 5 * v)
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
    p = local(0.088 * s, -0.004, -0.019)
    globe("Ear", p, (0.017, 0.023, 0.032), flesh, 19, turn)
    globe(
        "Concha",
        p + turn @ V((0.012 * s, -0.007, 0)),
        (0.006, 0.011, 0.018),
        lip,
        17,
        turn,
    )

    def helix_arc(t):
        a = -0.69 + 4.71 * t
        return p + turn @ V(
            (
                s * (0.009 + 0.007 * sin(pi * t)),
                0.019 * cos(a) - 0.004,
                0.026 * sin(a) + 0.002,
            )
        )

    b.tube("Helix", helix_arc, lambda t: 0.001 + 0.0036 * sin(pi * t), flesh, 22)
    b.tube(
        "Antihelix",
        lambda t: p + turn @ V((s * 0.017, 0.004 * cos(t * pi), -0.013 + 0.03 * t)),
        lambda t: 0.0027 * sin(pi * t),
        flesh,
        12,
    )
# A determined high chin, subtle squint and the ringlets escaping from
# the forehead. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0085 if i in (33, 133) else 0.0112))
b.eyes(mesh, gaze=0.515, opening=0.00416)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.184, 0.141, 0.104, 1)
chestnut = material("Chestnut", (0.048, 0.032, 0.019))
copper = material("Copper", (0.129, 0.087, 0.063))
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
salt = material("Salt grey", (0.218, 0.183, 0.154))
for i in range(39):
    a = 1.171 + 3.875 * i / 38
    length = rng.uniform(0.113, 0.184)
    r = rng.uniform(0.095, 0.111)

    def curl(t):
        k = a + 0.16 * cos(22 * t + i) + 0.108 * sin(9 * t + 0.671 * i)
        return local(
            (r + 0.012 * sin(19 * t + i)) * sin(k),
            -r * cos(k) + 0.039 * t,
            0.049 - length * t + 0.011 * sin(17 * t + i),
        )

    b.tube(
        "Tousled lock",
        curl,
        lambda t: 0.0063 * (1 - t * t) + 0.00061,
        salt if i % 4 == 0 else copper if i % 2 else chestnut,
        26,
    )
# Weathered moustache and beard, seeded on the measured jaw planes.
for s in (-1, 1):
    for i in range(21):
        c = vs[61 if s < 0 else 291]

        def whisker(t):
            return vs[13].lerp(c, t) + turn @ V(
                (
                    s * (0.002 + 0.022 * t * t),
                    -0.009 + 0.00039 * i - 0.006 * sin(pi * t),
                    0.009
                    + 0.00053 * i
                    - (0.009 + 0.007 * sin(7 * i)) * t**3
                    + 0.004 * sin(pi * t),
                )
            )

        b.tube(
            "Moustache",
            whisker,
            lambda t: 0.00164 * (1 - 0.88 * t),
            salt if i % 8 == 0 else chestnut if i % 3 else copper,
            17,
        )
for tri in faces:
    p = sum((vs[i] for i in tri), V()) / 3
    x, y, z = turn.inverted() @ (p - pivot)
    if (
        z < -0.075 or (z < -0.019 and abs(x) > 0.054) or (z < -0.049 and abs(x) > 0.039)
    ) and y < -0.027:
        h = rng.uniform(0.017, 0.038)

        def tuft(t):
            return p + turn @ V(
                (
                    (0.002 + 0.002 * cos(x * 211)) * sin(t * 5 + z * 97)
                    + 0.089 * x * sin(pi * t),
                    -0.007 * sin(pi * t),
                    -h * t,
                )
            )

        b.tube(
            "Whiskers",
            tuft,
            lambda t: 0.0022 * (1 - t * t) + 0.00027,
            rng.choice([salt, copper, copper, chestnut, chestnut, chestnut]),
            9,
        )
for i in range(41):
    a = i * 2.399
    p = vs[152] + turn @ V((0.033 * cos(a), -0.006 + 0.012 * sin(a), 0.014))
    b.tube(
        "Chin beard",
        lambda t: p
        + turn
        @ V(
            (
                0.006 * sin(t * 5 + a),
                -0.004 * sin(pi * t),
                -(0.022 + 0.009 * cos(a * 3)) * t,
            )
        ),
        lambda t: 0.0022 * (1 - t * t),
        salt if i % 7 == 0 else copper if i % 3 else chestnut,
        13,
    )
b.bone = "Locks"
for s in (-1, 1):
    for i in range(21):

        def curl(t):
            return local(
                s * (0.088 + 0.027 * t + 0.009 * cos(i * 0.477 + (9 + i % 9) * t)),
                -0.073 + 0.091 * t + 0.026 * sin(i * 0.81 + (7 + i % 7) * t),
                0.043
                - (0.097 + 0.044 * cos(3.2 * i)) * t
                + 0.012 * cos((9 + i % 7) * t + i * 0.48),
            )

        b.tube(
            "Stray curl",
            curl,
            lambda t: 0.0026 * (1 - 0.841 * t),
            [salt, copper, chestnut][i % 3],
            19,
        )
b.bone = "Head"
hat = turn @ Q(Y, -0.169) @ Q(Z, 0.32)
c = pivot + turn @ Z * 0.091
profile(
    "Black cap",
    c,
    [
        (-0.041, 0.111, 0.129, 0),
        (0.021, 0.122, 0.134, 0),
        (0.041, 0.124, 0.131, 0),
    ],
    black,
    n=38,
    turn=hat,
)
for z in (-0.032, 0.014):
    band("Cord", c + hat @ Z * z, 0.119, 0.131, 0.006, black, hat)


def flat(u, v):
    return c + hat @ V(
        (
            0.406 * (u - 0.5) + 0.006 * sin(4 * v + u),
            0.347 * (v - 0.5) - 0.011 * sin(4 * u + v),
            0.061
            + 0.026 * (u - 0.5) ** 2
            + 0.023 * sin(v * pi)
            + 0.049 * u**3 * (1 - v) ** 3
            - 0.031 * (1 - u) ** 3 * (1 - v) ** 2
            + 0.005 * sin(9 * v - 4 * u),
        )
    )


# Sew the oval crown directly under the warped board, leaving the
# lifted corner uninterrupted on top even when viewed from behind.
def hat_side(u, v):
    a = tau * u
    low = c + hat @ V((0.124 * sin(a), -0.131 * cos(a), 0.041))
    edge = flat(0.5 + 0.319 * sin(a), 0.5 - 0.372 * cos(a)) - hat @ Z * 0.0007
    return low.lerp(edge, v)


b.grid("Wool crown", hat_side, 38, 8, black)
cloth("Square", flat, 28, 21, front, lambda u, v: (292 + 42 * u, 31 + 9 * v))
for i in (0, 1):
    b.tube("Welt", lambda t: flat(t, i), lambda t: 0.008, black, 27)
    b.tube("Welt", lambda t: flat(i, t), lambda t: 0.008, black, 27)
    for edge in [
        lambda t: flat(t, 0.046 + 0.908 * i),
        lambda t: flat(0.046 + 0.908 * i, t),
    ]:
        b.tube(
            "Hat binding",
            lambda t: edge(t) - hat @ Z * 0.0018,
            lambda t: 0.0029,
            leather,
            35,
        )
    for j in (0, 1):
        spot(flat(i, j), 0.007, brass)
b.bone = "Ring"
origin = points[b.bone]
band("Lock ring", origin, 0.076, 0.076, 0.009, brass, hanger)
for i in range(5):
    b.bone = f"Key.{i}"
    p = points[b.bone]
    q = hanger @ Q(Z, (2 - i) * 0.273) @ Q(Y, 0.39 * cos(i * 4))
    band("Bow", p - q @ Y * 0.022, 0.022, 0.028, 0.0053, brass, q)
    h = 0.169 + 0.024 * cos(4 * i)
    line(p - q @ Y * 0.047, p - q @ Y * h, 0.0079, brass)
    for v in (0.056, 0.072, h - 0.003):
        band("Reed", p - q @ Y * v, 0.01, 0.01, 0.004, umber, q @ Q(X, pi / 2))
    for j in range(3):
        t = p - q @ Y * (h - 0.017 - 0.011 * j)
        line(t, t + q @ X * (0.018 + 0.008 * cos(i + 3 * j)), 0.006, brass)
    if i == 2:
        tip = p - q @ Y * h
b.bone = "Hand.-1"
p = origin + V((-0.011, 0.013, 0.084))
line(points[b.bone], p, 0.032, flesh)
globe("Fist", p, (0.053, 0.042, 0.043), flesh, 18)
for j in range(4):

    def grasp(t):
        return p + V(
            (
                (j - 1.5) * 0.022,
                -0.014 - 0.039 * sin(t * pi),
                0.024 - 0.067 * t + 0.005 * j,
            )
        )

    b.tube(
        "Clasp",
        grasp,
        lambda t: 0.0128 * (1 - 0.136 * t + 0.069 * sin(t * 15)),
        flesh,
        17,
    )
    globe("Grip", grasp(1), (0.011, 0.011, 0.012), flesh, 11)
    line(grasp(0.148), points[b.bone], 0.009, flesh)
b.tube(
    "Thumb",
    lambda t: p + V((0.034 + 0.019 * sin(t * pi), -0.046 * t, 0.021 - 0.052 * t)),
    lambda t: 0.017 - 0.006 * t,
    flesh,
    15,
)
globe("Pad", p + V((0.034, -0.046, -0.031)), (0.012, 0.012, 0.012), flesh, 10)
b.bone = "Hand.1"
p = points["Fingers"]
globe("Palm", p, (0.038, 0.052, 0.056), flesh, 17)
line(points[b.bone], p, 0.032, flesh)
b.bone = "Fingers"
for j in range(4):

    def search(t):
        return p + V(
            (
                0.018 - 0.056 * t * t,
                0.023 * (j - 1.5) - 0.009 * t,
                -0.027 - 0.084 * t + 0.016 * abs(j - 1) * t,
            )
        )

    b.tube(
        "Finger",
        search,
        lambda t: 0.0121 * (1 - 0.169 * t + 0.077 * cos(14 * t)),
        flesh,
        15,
    )
    globe("Tip", search(1), (0.011, 0.011, 0.011), flesh, 10)
    line(search(0.173), p + X * 0.019, 0.0087, flesh)
b.tube(
    "Thumb",
    lambda t: p + V((-0.043 * t, -0.033 - 0.029 * sin(pi * t), 0.013 - 0.067 * t)),
    lambda t: 0.016 - 0.004 * t,
    flesh,
    16,
)
globe("Pad", p + V((-0.043, -0.033, -0.054)), (0.012, 0.012, 0.012), flesh, 10)
sea = material("Tarnish", (0.061, 0.219, 0.189))
for i in range(6):
    b.bone = f"Letter.{i}"
    p = points[b.bone]

    def paper(u, v):
        return p + V(
            (
                0.174 * (u - 0.5),
                0.021 * (u - 0.5) ** 2 + 0.008 * sin(6 * v + i),
                0.113 * (v - 0.5),
            )
        )

    b.grid("Letter", paper, 16, 13, bone)
    for s in (-1, 1):
        b.tube(
            "Fold",
            lambda t: paper(0.5 + s * t * 0.5, 0.464 + 0.536 * t) - Y * 0.001,
            lambda t: 0.0021,
            umber,
            12,
        )
    globe("Seal", paper(0.5, 0.467) - Y * 0.004, (0.016, 0.007, 0.017), clay, 13)
    for j in range(5):
        p0 = paper(0.073 + 0.195 * j, 0)
        globe(
            "Salt tear",
            p0 - Z * (0.014 + 0.024 * sin(i + 8 * j) ** 2),
            (0.006, 0.005, 0.011),
            sea,
            9,
        )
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


def interpolate(rows, start):
    for w, target in rows:
        start = start.lerp(V(target), w)
    return start


counts = dict(Idle=96, Move=40, Attack=64, Hit=19, Victory=76, Yield=58)
launch = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0
    count = beat("Idle", 0.026, 0.199, 0.323, 0.574)
    listen = beat("Idle", 0.331, 0.609, 0.724, 0.956)

    def wind(a, b, c, d):
        return beat("Attack", a / 64, b / 64, c / 64, d / 64)

    sort = wind(0, 9, 11, 19)
    select = wind(9, 19, 21, 28)
    turn = wind(19, 28, 31, 39)
    release = wind(28, 36, 39, 47)
    shut = wind(38, 47, 49, 58)
    rattle = wind(49, 56, 58, 64)
    hit = beat("Hit", 0, 0.177, 0.213, 0.521)
    brace = beat("Hit", 0.19, 0.462, 0.578, 0.996)
    read = beat("Victory", 0.046, 0.236, 0.302, 0.482)
    show = beat("Victory", 0.284, 0.536, 0.632, 0.826)
    salute = beat("Victory", 0.594, 0.938)
    gasp = beat("Yield", 0.018, 0.181, 0.23, 0.493)
    fold = beat("Yield", 0.166, 0.593)
    drown = beat("Yield", 0.479, 0.92)
    shift = V(
        (
            0.056 * step
            - 0.063 * count
            + 0.076 * listen
            - 0.072 * sort
            - 0.129 * select
            + 0.091 * turn
            + 0.076 * release
            - 0.113 * shut
            + 0.041 * rattle
            - 0.113 * hit
            + 0.074 * brace
            + 0.061 * read
            - 0.109 * show
            + 0.062 * salute
            + 0.07 * gasp
            + 0.142 * fold,
            0.027 * listen
            - 0.071 * sort
            + 0.076 * select
            - 0.169 * turn
            - 0.104 * release
            + 0.06 * shut
            - 0.039 * rattle
            + 0.084 * hit
            - 0.057 * brace
            - 0.083 * read
            + 0.052 * show
            + 0.064 * gasp
            - 0.138 * drown,
            0.009 * rest
            - 0.04 * step**2
            - 0.063 * count
            - 0.013 * listen
            - 0.113 * sort
            - 0.049 * select
            - 0.119 * turn
            - 0.076 * release
            - 0.065 * shut
            - 0.026 * rattle
            - 0.058 * hit
            - 0.096 * brace
            - 0.111 * read
            - 0.026 * show
            - 0.057 * gasp
            - 0.247 * fold
            - 0.05 * drown,
        )
    )
    key("Root", Q(), shift)
    spine = rotate(
        0.019 * rest
        + 0.103 * step**2
        + 0.194 * count
        - 0.079 * listen
        + 0.204 * sort
        - 0.129 * select
        + 0.31 * turn
        + 0.171 * release
        - 0.131 * shut
        + 0.083 * rattle
        - 0.198 * hit
        + 0.282 * brace
        + 0.237 * read
        - 0.13 * show
        + 0.116 * salute
        - 0.184 * gasp
        + 0.226 * fold
        + 0.237 * drown,
        0.074 * step
        - 0.131 * count
        + 0.067 * listen
        - 0.096 * sort
        - 0.174 * select
        + 0.161 * turn
        + 0.073 * release
        - 0.157 * shut
        - 0.195 * hit
        + 0.127 * brace
        + 0.118 * read
        - 0.114 * show
        + 0.181 * fold,
        -0.162 * step
        - 0.262 * count
        + 0.379 * listen
        - 0.097 * sort
        - 0.536 * select
        + 0.422 * turn
        + 0.313 * release
        - 0.361 * shut
        + 0.154 * rattle
        - 0.311 * hit
        + 0.231 * brace
        + 0.279 * read
        - 0.293 * show
        + 0.19 * salute
        + 0.21 * gasp
        - 0.247 * fold,
    )
    key("Spine", spine)
    key(
        "Head",
        rotate(
            0.041 * rest
            - 0.057 * step
            + 0.311 * count
            - 0.073 * listen
            + 0.274 * sort
            + 0.193 * select
            - 0.176 * turn
            - 0.051 * release
            + 0.162 * shut
            + 0.178 * rattle
            - 0.219 * hit
            + 0.119 * brace
            + 0.306 * read
            - 0.238 * show
            - 0.073 * salute
            - 0.141 * gasp
            + 0.279 * fold
            + 0.194 * drown,
            0.133 * count
            - 0.186 * listen
            - 0.117 * select
            + 0.179 * turn
            - 0.191 * shut
            + 0.118 * hit
            - 0.153 * read
            + 0.109 * salute
            - 0.163 * fold,
            0.13 * step
            - 0.142 * count
            + 0.312 * listen
            - 0.224 * sort
            + 0.361 * select
            - 0.369 * turn
            - 0.254 * release
            + 0.299 * shut
            - 0.134 * rattle
            + 0.212 * hit
            - 0.17 * brace
            - 0.386 * read
            - 0.14 * show
            + 0.213 * salute
            - 0.231 * gasp
            + 0.151 * drown,
        ),
    )
    momentum = (
        0.151 * step
        + 0.091 * count
        - 0.144 * listen
        + 0.166 * sort
        - 0.317 * select
        + 0.529 * turn
        - 0.286 * release
        - 0.389 * shut
        + 0.21 * rattle
        - 0.331 * hit
        + 0.26 * brace
        + 0.17 * read
        - 0.242 * show
        + 0.227 * drown
    )
    key("Locks", Q(X, momentum * 0.56))
    key("Tie", Q(Y, momentum * 0.67))
    key("Satchel", Q(X, -momentum * 0.63 - 0.22 * fold))
    for i in range(9):
        key(
            f"Tag.{i}",
            Q(X, -0.073 + momentum * (0.31 + 0.076 * cos(i)))
            @ Q(Y, momentum * (0.761 + 0.174 * sin(i))),
        )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.137 * step)
            + Z * (0.097 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.393 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.211 * step
                - 0.141 * count
                - 0.12 * sort
                - 0.219 * turn
                - 0.133 * brace
                - 0.163 * read
                - 0.172 * fold,
            )
            @ Q(Y, -s * (0.11 * select + 0.148 * turn + 0.195 * fold)),
            Z * max(0, -shift.z - 0.011) * 0.59,
        )
    ring = origin + V(
        (-0.021 * rest - 0.026 * step, 0.137 * step, 0.027 * rest + 0.056 * step**2)
    )
    palm = points["Fingers"] + V(
        (0.023 * rest + 0.017 * step, -0.134 * step, 0.017 * rest + 0.061 * step**2)
    )
    for w, a, h in [
        (count, (-0.149, -0.519, 1.223), (0.127, -0.514, 1.183)),
        (listen, (-0.42, -0.392, 1.372), (0.296, -0.31, 1.086)),
        (sort, (-0.089, -0.568, 1.126), (0.165, -0.507, 1.093)),
        (select, (-0.549, -0.288, 1.534), (0.031, -0.445, 1.212)),
        (turn, (-0.028, -0.849, 1.219), (0.671, -0.129, 1.171)),
        (release, (0.193, -0.766, 1.123), (0.539, -0.232, 1.04)),
        (shut, (-0.387, -0.43, 1.309), (0.116, -0.428, 1.201)),
        (rattle, (-0.303, -0.429, 1.113), (0.214, -0.367, 1.037)),
        (hit, (-0.623, -0.266, 1.292), (0.499, -0.327, 1.246)),
        (brace, (-0.079, -0.534, 1.217), (0.243, -0.531, 1.232)),
        (read, (-0.071, -0.554, 1.093), (0.117, -0.547, 1.024)),
        (show, (-0.474, -0.394, 1.73), (0.214, -0.479, 1.229)),
        (salute, (-0.446, -0.284, 1.06), (0.113, -0.313, 1.296)),
        (gasp, (-0.341, -0.48, 1.19), (0.497, -0.204, 1.187)),
        (fold, (-0.33, -0.476, 0.713), (0.44, -0.41, 0.69)),
        (drown, (-0.114, -0.66, 0.42), (0.182, -0.572, 0.597)),
    ]:
        ring = ring.lerp(V(a), w)
        palm = palm.lerp(V(h), w)
    q = rotate(
        -0.131 * step
        - 0.192 * count
        - 0.293 * sort
        + 0.237 * select
        - 1.107 * turn
        - 0.571 * release
        + 0.296 * shut
        - 0.31 * rattle
        + 0.352 * hit
        - 0.127 * brace
        - 0.24 * read
        + 0.201 * show
        - 0.381 * fold,
        0.21 * step
        - 0.196 * count
        + 0.194 * listen
        - 0.29 * sort
        + 0.378 * select
        - 0.482 * turn
        + 0.227 * release
        + 0.276 * shut
        + 0.217 * hit
        - 0.291 * show
        + 0.14 * fold,
        0.131 * rest
        - 0.27 * step
        + 0.23 * count
        - 0.183 * sort
        - 0.371 * select
        + 0.813 * turn
        + 0.344 * release
        - 0.47 * shut
        + 0.29 * rattle
        - 0.281 * hit
        + 0.391 * show,
    )
    free = Q(
        Y,
        0.117 * step
        + 0.91 * count
        + 0.23 * listen
        + 1.161 * sort
        + 0.741 * select
        - 0.45 * turn
        - 0.35 * release
        + 0.98 * shut
        - 0.116 * hit
        + 0.781 * brace
        + 1.23 * read
        + 0.52 * show
        + 0.92 * salute
        + 0.336 * fold,
    )
    arm(key, shift, spine, -1, q, ring, "Ring")
    arm(key, shift, spine, 1, free, palm, "Fingers")
    key("Ring")
    key(
        "Fingers",
        Q(
            Y,
            0.177 * rest
            + 0.212 * step
            + 0.571 * sort
            - 0.14 * turn
            + 0.329 * shut
            + 0.417 * read
            + 0.258 * fold,
        ),
    )
    for i in range(5):
        k = f"Key.{i}"
        tilt = rotate(
            0.269 * step
            + 0.158 * count
            + 0.29 * sort
            + 0.174 * select
            - 0.464 * turn
            + 0.413 * release
            - 0.201 * shut
            + 0.311 * rattle
            + 0.167 * hit
            + 0.164 * show
            - 0.175 * fold,
            0.057 * (i - 2) + momentum * (i - 2) * 0.139,
            0.118 * rest
            + 0.17 * step
            + 0.273 * listen
            - 0.238 * select
            + 0.399 * turn
            - 0.243 * release,
        )
        key(k, tilt)
        if i == 2:
            exitPoint = ring + q @ (points[k] - origin + tilt @ (tip - points[k]))
    for i in range(6):
        start = 29 + i % 3
        k = f"Letter.{i}"
        if name == "Attack" and frame == start:
            launch[i] = exitPoint
        u = max(0, min(1, (frame - start) / 8))
        late = max(0, frame - start - 8)
        destination = V((0, -1.62, 1.12))
        if i:
            destination += V(
                (0.271 * sin(i * tau / 5), 0.103 * cos(i * 4), 0.246 * cos(i * tau / 5))
            )
        pos = launch.get(i, exitPoint).lerp(destination, u) + V(
            (0.069 * sin(tau * u), -0.053 * late, 0.167 * sin(pi * u) - 0.008 * late**2)
        )
        active = wind(start - 1, start, start + 17, start + 20)
        size = wind(start, start + 3, start + 11, start + 16)
        if name == "Victory" and i == 0:
            active = beat("Victory", 0.081, 0.129, 0.431, 0.586)
            size = beat("Victory", 0.138, 0.214, 0.378, 0.49)
            pos = palm + free @ V((-0.024, -0.063, -0.068))
        key(
            k,
            rotate(
                active * (0.529 * sin(frame * 0.49 + i)),
                active * (0.42 * i + 2.419 * u),
                active * (0.786 * sin(i + frame * 0.37)),
            ),
            active * (pos - shift - points[k]),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, size)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
