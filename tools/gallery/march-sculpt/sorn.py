"""Hett Sorn, mould splitter of Cinderward. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Hett Sorn"]
# The studio scan fused the wedge and sleeve into the draped chest.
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


pivot = V((0, -0.049, 1.709))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.576), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.162, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.214, 0.003, 1.449), "Spine")
    joint(
        "Forearm" + k,
        (-0.321, -0.053, 1.127) if s < 0 else (0.422, -0.184, 1.324),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.214, -0.198, 0.918) if s < 0 else (0.185, -0.369, 1.195),
        "Forearm" + k,
    )
joint("Wedge", (0.345, -0.265, 1.252), "Forearm.1")
joint("Toe", (0.553, -0.212, 0.169), "Wedge")
joint("Samples", (-0.108, -0.172, 1.019), "Root")
joint("Tab", (-0.187, 0.158, 1.077), "Spine")
joint("Cravat", (-0.014, -0.173, 1.446), "Spine")
joint("Locks", (-0.076, -0.047, 1.733), "Head")
turn = Q(Z, 0.204) @ Q(X, -0.131) @ Q(Y, -0.062)
for i in range(12):
    joint(f"Chip.{i}", (0, 0, 1.171), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(1481)
front = paint("Olive cloth", folder / "march-concepts/hett_sorn.webp")
back = paint("Cinder path", folder / "march-back-paintings/hett_sorn-rear.webp")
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
    p = V((0.162 * s, 0.067 * s, 0))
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
        lambda u, v: (317 + s * 69 + 17 * sin(tau * u), 601 - v * 47),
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


def spot(p, r, mat):
    globe("Spatter", p, (r, r, r), mat, 8)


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
            0.082
            + 0.034 * sin(v * 2.39)
            + 0.008 * cos(11 * angle + 9 * v)
            + 0.014 * sin(4 * angle - 22 * v)
        )
        return p + q @ V(
            (
                r * sin(angle),
                -r * cos(angle),
                0.129 + 0.299 * v + 0.021 * sin(6 * angle - 11 * v),
            )
        )

    cloth(
        "Boot folds",
        gaiter,
        42,
        31,
        front,
        lambda u, v: (305 + 62 * s + 17 * sin(6 * u), 482 - 89 * v),
    )
    band("Roll", p + q @ Z * 0.151, 0.086, 0.092, 0.012, umber, q)
    globe("Knee", a, (0.105, 0.11, 0.112), leather)
    b.bone = "Thigh" + k
    hip = points[b.bone]

    def leg(u, v):
        angle = tau * u
        w = (
            0.099
            + 0.022 * sin(pi * v)
            + 0.014 * cos(8 * angle + 3 * v)
            + 0.009 * sin(5 * angle + 14 * v)
        )
        return hip.lerp(a, 1.19 * v - 0.046) + V(
            (w * sin(angle), -w * cos(angle), 0.014 * cos(11 * angle + v * 4))
        )

    cloth(
        "Worsted trousers",
        leg,
        43,
        29,
        front,
        lambda u, v: (261 + 22 * sin(u * 6) + 18 * (1 - v), 336 + 101 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k

    # An opening at the centre rear frees the long tails as he steps.
    def skirt(u, v):
        a = s * (0.337 + 0.219 * v + (2.824 - 0.274 * v) * (u if s > 0 else 1 - u))
        w = (
            0.212
            + 0.191 * v
            + 0.016 * cos(13 * a + 4 * v)
            + 0.009 * sin(22 * a + v * 8)
        )
        h = (
            1.122
            - 0.854 * v
            + v * v * (0.024 * cos(7 * a) + 0.012 * sin(21 * a) + 0.009 * cos(91 * a))
        )
        return V((w * sin(a), -0.766 * w * cos(a) + 0.062 * v, h))

    def dye(u, v):
        x, y, z = skirt(u, v)
        return (320 - 219 * x, 218 + 268 * v)

    obj = cloth("Olive tails", skirt, 78, 32, back, dye)
    root = obj.vertex_groups.new(name="Root")
    for vertex in obj.data.vertices:
        w = max(0, min(1, (vertex.co.z - 0.729) * 2.861))
        root.add([vertex.index], w, "REPLACE")
        obj.vertex_groups[b.bone].add([vertex.index], 1 - w, "REPLACE")
    for edge in (0, 1):
        b.tube("Facing", lambda t: skirt(edge, t), lambda t: 0.0062, leather, 45)
    b.tube("Worn hem", lambda t: skirt(t, 1), lambda t: 0.003, umber, 93)
    for i in range(47):
        p = skirt(i / 47, 1)
        h = rng.uniform(0.006, 0.061)
        b.tube(
            "Fray",
            lambda t: p + V((0.004 * sin(t * 7 + i), 0.006 * t, -h * t)),
            lambda t: 0.0031 * (1 - 0.93 * t),
            leather if i % 3 else umber,
            8,
        )
    if s == 1:
        for j in range(14):
            v = 0.411 + 0.017 * j
            u = 0.698 + 0.008 * cos(j)
            for side in (-1, 1):
                line(
                    skirt(u + 0.009 * side, v),
                    skirt(u - 0.009 * side, v + 0.021),
                    0.0021,
                    hemp,
                )

    def patch(u, v):
        a = s * (0.26 + 1.154 * u)
        return V(
            (
                (0.184 + 0.05 * v) * sin(a),
                -(0.162 + 0.054 * v) * cos(a),
                1.017 - 0.268 * v + 0.031 * cos(4 * a),
            )
        )

    if s < 0:
        cloth(
            "Thigh guard",
            patch,
            24,
            15,
            front,
            lambda u, v: (248 + 39 * u, 275 + 71 * v),
        )
b.bone = "Spine"
profile(
    "Long neck",
    V(),
    [
        (1.404, 0.103, 0.099, 0),
        (1.502, 0.077, 0.072, -0.017),
        (1.567, 0.067, 0.069, -0.024),
        (1.646, 0.078, 0.079, -0.029),
    ],
    front,
    lambda u, v: (323 + 6 * sin(6 * u), 89 - 21 * v),
)
for s in (-1, 1):
    b.tube(
        "Tendon",
        lambda t: V((s * (0.056 - 0.028 * t), -0.042 - 0.028 * t, 1.647 - 0.147 * t)),
        lambda t: 0.008 * sin(pi * t),
        flesh,
        16,
    )


def shirt(u, v):
    a = tau * u
    w = 0.174 + 0.051 * sin(pi * v * 0.939) - 0.105 * v**8 + 0.007 * cos(16 * a + 9 * v)
    return V((w * sin(a), -0.82 * w * cos(a) - 0.01, 1.017 + 0.483 * v))


cloth(
    "Dove shirt",
    shirt,
    57,
    25,
    front,
    lambda u, v: (313 + 14 * sin(tau * u), 194 - 71 * v),
)
for j in range(5):
    p = shirt(0.004, 0.189 + 0.131 * j)
    globe("Bone button", p, (0.009, 0.007, 0.009), umber, 12)
    line(p + V((-0.003, -0.007, 0)), p + V((0.003, -0.007, 0)), 0.0018, hemp)
# High notched lapels and a separate storm yoke cut from the back study.
olive = material("Olive seams", (0.064, 0.054, 0.022))
for s in (-1, 1):

    def jacket(u, v):
        a = s * (0.293 + 2.897 * (u if s > 0 else 1 - u) + 0.221 * v)
        w = (
            0.218
            + 0.054 * sin(v * pi * 0.849)
            - 0.131 * v**8
            + 0.008 * sin(12 * a + 7 * v)
        )
        return V((w * sin(a), -0.81 * w * cos(a), 1.014 + 0.506 * v))

    cloth(
        "Long coat",
        jacket,
        63,
        36,
        back,
        lambda u, v: (318 + 54 * sin(6 * u), 224 - 113 * v),
    )
    edge = 0 if s > 0 else 1
    b.tube("Button band", lambda t: jacket(edge, t), lambda t: 0.01, olive, 42)
    for j in range(4):
        spot(
            jacket(edge, 0.079 + 0.116 * j) - Y * 0.006,
            0.0087,
            brass if j % 2 else leather,
        )

    def lapel(u, v):
        a = 0.174 + 0.366 * v + (0.081 + 0.491 * v) * u
        w = 0.227 + 0.049 * sin(v * 2.69)
        return V(
            (
                s * w * sin(a),
                -0.851 * w * cos(a) - 0.022,
                1.162 + 0.316 * v - 0.047 * u * v,
            )
        )

    cloth(
        "Peaked lapel", lapel, 23, 21, front, lambda u, v: (277 + 13 * u, 174 - 48 * v)
    )
    b.tube("Lapel welt", lambda t: lapel(1, t), lambda t: 0.0035, umber, 29)
    for j in range(14):
        line(lapel(0.946, j / 14), lapel(0.946, (j + 0.46) / 14), 0.0014, hemp)

    def collar(u, v):
        a = s * (0.581 + 2.583 * (u if s > 0 else 1 - u))
        w = 0.111 + 0.131 * v + 0.015 * sin(3 * a)
        return V(
            (
                w * sin(a),
                -0.881 * w * cos(a),
                1.563 - 0.095 * v + 0.019 * cos(2 * a) - 0.048 * cos(a),
            )
        )

    cloth(
        "Turned collar",
        collar,
        42,
        16,
        back,
        lambda u, v: (307 + 41 * sin(6 * u), 85 + 27 * v),
    )
    b.tube("Collar edge", lambda t: collar(t, 1), lambda t: 0.007, olive, 48)

    def lapel_return(u, v):
        return lapel(u, 1).lerp(collar(0.041 if s > 0 else 0.959, u), v)

    cloth("Notch", lapel_return, 12, 4, back, lambda u, v: (327 + 9 * u, 113 + 19 * v))


def yoke(u, v):
    a = (u - 0.5) * 2.446
    w = 0.174 + 0.081 * v + 0.009 * cos(a * 5)
    return V(
        (w * sin(a), w * 0.82 * cos(a) + 0.002, 1.481 - 0.142 * v + 0.031 * cos(3 * a))
    )


cloth("Yoke", yoke, 59, 14, back, lambda u, v: (247 + 147 * u, 104 + 23 * v))
b.tube("Storm seam", lambda t: yoke(t, 1), lambda t: 0.0046, olive, 71)
b.bone = "Tab"


def vent(u, v):
    a = (u - 0.5) * 1.911
    return V((0.261 * sin(a), 0.208 * cos(a), 1.063 + 0.056 * v - 0.012 * cos(a * 3)))


cloth("Vent tab", vent, 32, 6, back, lambda u, v: (292 + 65 * u, 218 + 12 * v))
for u in (0.074, 0.926):
    p = vent(u, 0.5)
    globe("Stud", p, (0.017, 0.015, 0.018), brass)
    spot(p + Y * 0.011, 0.009, iron)
b.bone = "Spine"
for j in range(3):

    def tie(t):
        a = tau * t
        w = 0.12 + 0.012 * j + 0.007 * cos(6 * a)
        return V(
            (
                w * sin(a),
                -0.015 - w * cos(a),
                1.509 - 0.012 * j - 0.051 * cos(a) ** 2 + 0.014 * sin(3 * a + j),
            )
        )

    b.tube(
        "Necktie",
        tie,
        lambda t: 0.013 + 0.004 * cos(t * 19 + j),
        leather if j != 1 else umber,
        52,
    )
# The turned coat opens onto the gathered, worn linen of his shirt.
for side in (-1, 1):

    def stock(t, v):
        a = side * (
            0.133 + 0.13 * v + (pi - 0.133 - 0.13 * v) * (t if side > 0 else 1 - t)
        )
        r = 0.087 + 0.02 * (1 - v) + 0.003 * cos(15 * a + v * 3)
        return V(
            (
                r * sin(a),
                -0.014 - r * cos(a),
                1.479
                + 0.081 * v
                - (0.047 - 0.018 * v) * cos(a)
                + 0.005 * sin(6 * a + v),
            )
        )

    cloth("Shirt stand", stock, 39, 10, front, lambda t, v: (302 + 4 * t, 94 - 7 * v))
    b.tube("Piping", lambda t: stock(t, 1), lambda t: 0.0023, olive, 38)
b.bone = "Cravat"
globe("Knot", points[b.bone], (0.026, 0.027, 0.031), umber)


def hidden_tie(u, v):
    return points["Cravat"] + V(
        (
            0.046 * (u - 0.5) + 0.021 * sin(3 * v),
            -0.056 * v + 0.006 * sin(7 * u + 6 * v),
            -0.101 * v + 0.011 * u,
        )
    )


cloth("Cravat", hidden_tie, 9, 14, front, lambda u, v: (304 + 12 * u, 102 + 17 * v))
b.bone = "Root"
for j in (-1, 1):

    def belt(u, v):
        a = tau * u
        return V(
            (
                0.216 * sin(a),
                -0.193 * cos(a),
                1.061 + j * 0.024 + 0.036 * (v - 0.5) - j * 0.03 * sin(a),
            )
        )

    cloth(
        "Belt", belt, 51, 7, front, lambda u, v: (299 + 11 * sin(6 * u), 213 + 11 * v)
    )
    band(
        "Square clasp",
        belt(0, 0.5) - Y * 0.006,
        0.032,
        0.021,
        0.004,
        brass,
        Q(X, pi / 2),
    )
    line(
        belt(0, 0.5) + V((-0.033, -0.009, 0)),
        belt(0, 0.5) + V((0.009, -0.009, 0)),
        0.0032,
        iron,
    )
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    p = points[b.bone]
    elbow = points["Forearm" + k]
    q = Z.rotation_difference((elbow - p).normalized())

    def sleeve(u, v):
        a = tau * u
        r = (
            0.091
            + 0.015 * sin(v * pi)
            + 0.006 * sin(a * 7 + v * 9)
            + 0.007 * sin(5 * a - v * 16)
        ) * min(1, 7 * v, 9 * (1 - v))
        return p.lerp(elbow, v * 1.45 - 0.252) + q @ V(
            (r * sin(a), -r * cos(a), 0.006 * cos(a * 7 + v * 19))
        )

    cloth(
        "Olive sleeve",
        sleeve,
        41,
        29,
        front,
        lambda u, v: (387 + 10 * sin(6 * u), 115 + 30 * v),
    )
    globe("Shoulder", p, (0.085, 0.082, 0.079), olive)
    globe("Elbow", elbow, (0.081, 0.083, 0.079), olive, 19)
    b.bone = "Forearm" + k
    hand = points["Hand" + k]
    q = Z.rotation_difference((hand - elbow).normalized())
    l = (hand - elbow).length

    def fold(u, v):
        a = tau * u
        r = (
            0.101
            - 0.039 * v
            + 0.008 * sin(4 * a + v * 14)
            + 0.005 * sin(12 * a - v * 12)
        ) * min(1, 7 * v)
        return elbow.lerp(hand, 1.19 * v - 0.19) + q @ V(
            (r * sin(a), -r * cos(a), 0.013 * cos(a * 4) * v)
        )

    cloth(
        "Gathered coat",
        fold,
        41,
        26,
        front,
        lambda u, v: (234 + 11 * sin(6 * u), 201 + 31 * v),
    )
    profile(
        "Folded cuff",
        hand,
        [
            (-0.128, 0.081, 0.083, 0),
            (-0.111, 0.081, 0.084, 0),
            (-0.027, 0.076, 0.076, 0),
            (-0.024, 0.058, 0.056, 0),
        ],
        front,
        lambda u, v: (232 + 9 * sin(6 * u), 239 + 21 * v),
        28,
        q,
    )
    for j in (0, 1):
        band(
            "Cuff edge",
            hand - q @ Z * (0.026 + j * 0.1),
            0.077 + 0.004 * j,
            0.077 + 0.005 * j,
            0.005,
            umber,
            q,
        )
    profile(
        "Linen",
        hand,
        [
            (-0.044, 0.062, 0.062, 0),
            (0.009, 0.067, 0.062, 0),
            (0.021, 0.044, 0.046, 0),
            (0.02, 0.027, 0.03, 0),
        ],
        front,
        lambda u, v: (240 + 5 * sin(6 * u), 261 + 9 * v),
        33,
        q,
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
        (folder / "march-source-final/hett_sorn/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.426
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured mould splitter")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Hett", mesh)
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
    return p.lerp(local(0.094 * sin(a), 0.021, 0.011 + 0.084 * cos(a)), v) + turn @ V(
        (0.005 * sin(a), -0.008, 0.012 * cos(a))
    ) * sin(v * pi)


def brow_color(u, v):
    a = lm[rim[round(14 * u)]]
    return (a.x * 627 * (1 - v) + (324 + 6 * u) * v, a.y * 627 * (1 - v) + 27 * v)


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
    lambda u, v: (325 + 4 * sin(6 * u), 48 - 11 * v),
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
    end = local(0.075 * sin(a), 0.018 - 0.039 * cos(a), -0.102 + 0.058 * abs(sin(a)))
    return p.lerp(end, v) - Z * (0.011 * sin(pi * v))


cloth(
    "Lower cheek",
    lambda u, v: jowl(1 - u, v),
    22,
    9,
    front,
    lambda u, v: (
        lm[jaw[round((1 - u) * 22)]].x * 627 * (1 - v) + 325 * v,
        lm[jaw[round((1 - u) * 22)]].y * 627 * (1 - v) + 48 * v,
    ),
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
    mesh.vertices[i].co -= turn @ (Y * (0.0056 if i in (33, 133) else 0.0068))
b.eyes(mesh, gaze=0.515, opening=0.00341)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.132, 0.096, 0.074, 1)
    if mat.name.startswith("Hazel"):
        mat.diffuse_color = (0.019, 0.011, 0.007, 1)
chestnut = material("Chestnut", (0.017, 0.013, 0.011))
copper = material("Copper", (0.049, 0.031, 0.025))
for s in (-1, 1):
    a, brow, c = [vs[i] for i in ((55, 52, 46) if s < 0 else (285, 282, 276))]

    def arch(t):
        return (
            (1 - t) ** 2 * a
            + 2 * t * (1 - t) * brow
            + t * t * c
            + turn @ V((0, -0.002 - 0.006 * sin(pi * t), 0.002 * sin(pi * t)))
        )

    b.tube("Brow", arch, lambda t: 0.001 + 0.0037 * sin(pi * t), chestnut, 22)
    for i in range(19):
        p = arch(i / 19)
        line(
            p,
            p + turn @ V((0.003 * s, -0.001, 0.0036)),
            0.00073,
            copper if i % 8 == 0 else chestnut,
        )
salt = material("Salt grey", (0.168, 0.14, 0.123))
ash = material("Tempered ash", (0.083, 0.066, 0.055))
# Shorter groups start at different points on the upper lip. Split and
# thin the ends where the greying moustache meets the beard.
groom = Random(2573)
for s in (-1, 1):
    c = vs[61 if s < 0 else 291]
    for i in range(44):
        start = groom.uniform(0.018, 0.47)
        end = groom.uniform(0.54, 1.18) if i % 4 else groom.uniform(0.26, 0.83)
        lift = groom.uniform(0.004, 0.013)
        curl = groom.uniform(0.006, 0.025)
        projection = groom.uniform(0.004, 0.011)
        sweep = groom.uniform(0.004, 0.016)
        width = groom.uniform(0.00063, 0.00168)

        def whisker(t):
            u = start + (end - start) * t
            return vs[13].lerp(c, u) + turn @ V(
                (
                    s * (0.001 + sweep * t * abs(t) ** 0.2),
                    -0.001 - projection * sin(t * 2.4) - 0.004 * sin(pi * u),
                    lift + 0.002 * sin(6 * t + i) - curl * t * t + 0.003 * sin(pi * u),
                )
            )

        b.tube(
            "Moustache",
            whisker,
            lambda t: width * (1 - 0.93 * t**1.6),
            groom.choice([salt, ash, ash, chestnut, copper, chestnut]),
            10,
        )
    for j in range(13):

        def groove(t):
            a = vs[2].lerp(vs[61 if s < 0 else 291], t)
            return a + turn @ V(
                (
                    s * (0.012 + 0.006 * t + 0.0009 * j),
                    0.003 + 0.0008 * j,
                    0.002 - 0.021 * t,
                )
            )

        b.tube(
            "Weathered cheek",
            groove,
            lambda t: 0.00069 * sin(pi * t),
            lip if j % 4 else umber,
            9,
        )
for tri in faces:
    p = sum((vs[i] for i in tri), V()) / 3
    x, y, z = turn.inverted() @ (p - pivot)
    if (z < -0.074 or (z < -0.051 and abs(x) > 0.048)) and y < -0.033:
        h = rng.uniform(0.012, 0.029) * (1 - 0.48 * abs(x) / 0.093)

        def tuft(t):
            return p + turn @ V(
                (
                    0.002 * sin(7 * t + x * 61) + 0.053 * x * t,
                    -0.005 * sin(pi * t),
                    -h * t,
                )
            )

        b.tube(
            "Stubble",
            tuft,
            lambda t: 0.00235 * (1 - 0.944 * t),
            rng.choice([salt, copper, chestnut, chestnut]),
            8,
        )
for i in range(48):
    a = i * 2.399
    p = vs[152] + turn @ V((0.031 * cos(a), -0.004 + 0.014 * sin(a), 0.018))
    b.tube(
        "Goatee",
        lambda t: p
        + turn
        @ V(
            (
                0.003 * sin(8 * t + a) + 0.006 * t * cos(a),
                -0.01 * sin(pi * t),
                -(0.034 + 0.009 * cos(a * 3)) * t,
            )
        ),
        lambda t: 0.00271 * (1 - 0.92 * t),
        salt if i % 5 == 0 else copper if i % 2 else chestnut,
        14,
    )


def crown(u, v):
    a = tau * u
    t = v * pi * 0.5
    r = (0.113 + 0.004 * sin(18 * a + 7 * v)) * cos(t)
    return local(
        r * sin(a),
        0.009 - r * cos(a) - 0.017 * cos(a) ** 3 * cos(t),
        0.003 + 0.061 * cos(a) * cos(t) + 0.128 * sin(t),
    )


b.grid("Dark crown", crown, 79, 22, chestnut)
for s in (-1, 1):
    for i in range(25):
        u = (i + 0.37) / 25

        def wave(t):
            a = (
                -0.164
                + 0.117 * cos(u * 8)
                + s * (-0.04 + 3.18 * t + 0.024 * sin(i + 14 * t))
            )
            h = (
                0.057
                + 0.857 * u
                + 0.046 * sin(t * 14 + i * 0.51)
                + 0.036 * cos(19 * t + i)
            )
            return crown(a / tau, h) + turn @ V(
                (
                    0.009 * sin(a) + 0.006 * cos(t * 14 + i),
                    -0.011 * cos(a) - 0.009 * sin(t * 14 + i),
                    0.013 * sin(pi * h * 0.5) + 0.009 * sin(13 * t + i),
                )
            )

        b.tube(
            "Loose wave",
            wave,
            lambda t: 0.00537 * (0.173 + 0.827 * max(0, sin(pi * t)) ** 0.56),
            chestnut if i % 4 else copper,
            25,
        )
        # Thin hairs lift away from the broad locks along each wave.
        for j in range(3):
            root = groom.uniform(0.035, 0.54)
            span = groom.uniform(0.212, 0.444)
            twist = groom.uniform(0.007, 0.022)
            spread = groom.uniform(-0.008, 0.008)
            radius = groom.uniform(0.00055, 0.00158)

            def stray(t):
                f = root + span * t
                angle = s * pi * f - 0.164
                bow = twist * sin(t * 2.44)
                return wave(f) + turn @ V(
                    (
                        bow * sin(angle) + 0.003 * t * cos(12 * t + i),
                        -bow * cos(angle) + 0.004 * t * sin(8 * t + i),
                        spread + bow * u + 0.005 * t * sin(11 * t + j),
                    )
                )

            b.tube(
                "Soot curl",
                stray,
                lambda t: radius * (1 - 0.94 * t * t),
                groom.choice([chestnut, chestnut, copper, ash]),
                11,
            )
for j in range(19):
    a = (j - 9) * 0.081

    def sweep(t):
        return local(
            0.101 * sin(a + 0.063 * sin(7 * t + j)),
            -0.093 * cos(a) + 0.009 * cos(6 * t + j),
            0.091 - 0.029 * sin(pi * t) + 0.006 * sin(j + 7 * t),
        )

    b.tube("Widow lock", sweep, lambda t: 0.0027 * (1 - 0.93 * t), chestnut, 12)
for i in range(52):
    a = 1.017 + 4.199 * i / 51
    h = rng.uniform(0.119, 0.189)
    r = rng.uniform(0.095, 0.114)

    def lock(t):
        k = a + 0.163 * sin(16 * t + i) + 0.093 * cos(7 * t - i)
        return local(
            (r + 0.013 * sin(14 * t + i)) * sin(k),
            -r * cos(k) + 0.058 * t,
            0.061 - h * t + 0.012 * sin(17 * t + i),
        )

    b.tube(
        "Nape",
        lock,
        lambda t: 0.0064 * (1 - t * t) + 0.00057,
        chestnut if i % 4 else copper,
        22,
    )
    for k in range(2):
        gap = groom.uniform(0.013, 0.029)
        radius = groom.uniform(0.00057, 0.00149)

        def wisp(t):
            lift = gap * t * sin(2.93 * t)
            return lock(t) + turn @ V(
                (lift * sin(a), -lift * cos(a), 0.011 * t * sin(12 * t + k + i))
            )

        b.tube(
            "Nape flyaway",
            wisp,
            lambda t: radius * (1 - 0.96 * t),
            groom.choice([ash, chestnut, copper, chestnut]),
            13,
        )
b.bone = "Locks"
for s in (-1, 1):
    for i in range(18):

        def curl(t):
            return local(
                -0.013 + s * (0.123 * t + 0.011 * sin(17 * t + i * 1.7)),
                -0.092 + 0.069 * t * t + 0.023 * cos(13 * t + i * 2.13),
                0.096
                - (0.112 + 0.04 * cos(2 * i)) * t * t
                + 0.015 * sin(14 * t + i * 2.29),
            )

        b.tube(
            "Ear curl",
            curl,
            lambda t: 0.0043 * (1 - t * t) + 0.00048,
            salt if i == 17 else chestnut if i % 5 else copper,
            24,
        )
# A wedge of two timbers, pale at the shoulder, slick and dark on the
# working end. The chipped facets follow the taper instead of a flat card.
b.bone = "Wedge"
top = points["Wedge"]
toe = points["Toe"]
axis = (toe - top).normalized()
across = Q(Z, 0.288) @ X
normal = axis.cross(across).normalized()
across = normal.cross(axis).normalized()


def edge(x, y, t):
    w = 0.073 * (1 - 0.904 * max(0, (t - 0.158) / 0.842))
    d = 0.066 * (1 - 0.743 * max(0, (t - 0.158) / 0.842))
    return top.lerp(toe, t) + across * (w * x) + normal * (d * y)


def plank(i, u, v):
    x, y = [(2 * u - 1, 1), (1, 1 - 2 * u), (1 - 2 * u, -1), (-1, 2 * u - 1)][i]
    return (
        edge(x, y, v)
        + (0.0014 * cos(21 * u + v * 4) + 0.0007 * cos(39 * u - v * 3))
        * [normal, across, -normal, -across][i]
    )


for i in range(4):
    for a, c in [(0, 0.158), (0.158, 1)]:

        def stain(u, v):
            t = a + (c - a) * v
            if not a:
                return (389 + 29 * u + 9 * v, 178 + 43 * v)
            return (414 + 17 * (u - 0.5) * (1 - 0.86 * v) + 52 * v, 233 + 237 * v)

        cloth(
            "Oak wedge", lambda u, v: plank(i, u, a + (c - a) * v), 15, 17, front, stain
        )
    b.tube("Bevel", lambda t: plank(i, 0, t), lambda t: 0.0027, umber, 33)
    line(plank(i, 0, 0.158), plank(i, 1, 0.158), 0.0021, leather)
    for j in range(12):
        u = rng.uniform(0.079, 0.92)
        a = rng.uniform(0.021, 0.853)
        length = rng.uniform(0.052, min(0.421, 0.998 - a))
        b.tube(
            "Grain",
            lambda t: plank(i, u + 0.013 * sin(8 * t + j), a + t * length),
            lambda t: 0.0014 * sin(pi * t),
            leather if j % 3 else hemp,
            10,
        )
for t in (0, 1):
    cloth(
        "End grain",
        lambda u, v: edge(2 * u - 1, 2 * v - 1, t),
        9,
        9,
        front,
        lambda u, v: (388 + 22 * u, 181 + 25 * v),
    )
    for j in range(4):
        b.tube(
            "Growth ring",
            lambda u: edge(
                0.121 * (1 + j) * sin(tau * u), 0.153 * (1 + j) * cos(tau * u), t
            ),
            lambda u: 0.0012,
            umber,
            23,
        )
# Fob at his hip, with the saved splinters tied in a fan.
b.bone = "Samples"
p = points[b.bone]
band("Keepsake ring", p, 0.027, 0.031, 0.005, brass, Q(X, pi / 2))
for j in range(13):
    q = Q(Y, 0.43 * cos(j * 2.417)) @ Q(X, 0.204 * sin(j))
    c = p + V((0.014 * sin(j * 2.417), -0.013, 0.019 * cos(j * 2.417)))
    h = 0.083 + 0.041 * (1 + cos(j * 2.639))
    profile(
        "Sliver",
        c,
        [
            (-h, 0.001, 0.001, 0),
            (-0.752 * h, 0.006, 0.004, 0),
            (-0.018, 0.009, 0.005, 0),
            (-0.009, 0.004, 0.005, 0),
        ],
        hemp if j % 3 == 0 else umber if j % 2 else leather,
        None,
        6,
        q,
    )
    line(p, c - q @ Z * 0.029, 0.0028, leather)
# Relaxed, finger-by-finger curl over the square end.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Hand" + k
    p = points[b.bone]
    q = Q(Y, 0.287 * s) @ Q(X, -0.11 * s) @ Q(Z, -0.314 * s)
    globe("Palm", p + q @ V((0, -0.012, -0.027)), (0.054, 0.034, 0.068), flesh, 21, q)
    for i in range(4):
        x = (i - 1.5) * 0.024
        h = [0.081, 0.091, 0.084, 0.069][i]

        def finger(t):
            return p + q @ V(
                (
                    x * (1 + 0.071 * t),
                    -0.019 - 0.024 * sin(t * 3.771),
                    -0.066 - h * t + 0.013 * t**3,
                )
            )

        b.tube("Finger", finger, lambda t: 0.013 - 0.0043 * t, flesh, 15)
        globe("Knuckle", finger(0.232), (0.014, 0.014, 0.014), flesh, 11)
        globe("Finger pad", finger(1), (0.009, 0.01, 0.01), flesh, 11)
        for j in (0.26, 0.56):
            b.tube(
                "Crease",
                lambda u: finger(j)
                + q
                @ V(
                    (
                        0.017 * (u - 0.5),
                        -0.012 + 0.005 * cos(pi * u),
                        0.001 * cos(6 * u),
                    )
                ),
                lambda t: 0.00085,
                lip,
                6,
            )
        globe(
            "Nail",
            finger(0.91) + q @ V((0, -0.009, 0)),
            (0.006, 0.002, 0.009),
            lip,
            10,
            q,
        )

    def thumb(t):
        return p + q @ V(
            (
                -s * (0.038 + 0.031 * sin(2.31 * t)),
                0.004 - 0.023 * t,
                -0.011 - 0.079 * t,
            )
        )

    b.tube("Thumb", thumb, lambda t: 0.021 - 0.008 * t, flesh, 17)
    globe("Tip", thumb(1), (0.014, 0.014, 0.014), flesh, 11)
for i in range(12):
    b.bone = f"Chip.{i}"
    p = points[b.bone]
    profile(
        "Broken mould",
        p,
        [
            (-0.051, 0.001, 0.001, 0),
            (-0.027, 0.013, 0.01, 0),
            (0.016, 0.017, 0.009, 0),
            (0.046, 0.007, 0.004, 0),
            (0.055, 0, 0, 0),
        ],
        hemp if i % 3 else umber,
        None,
        5,
    )
    line(p - Z * 0.022, p + Z * 0.032 + Y * 0.009, 0.002, leather)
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


counts = dict(Idle=102, Move=38, Attack=60, Hit=19, Victory=72, Yield=56)
chips = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    assess = beat("Idle", 0.071, 0.272, 0.399, 0.622)
    lean_on = beat("Idle", 0.473, 0.751, 0.827, 0.991)
    step = sin(p) if name == "Move" else 0

    def sweep(a, b, c, d):
        return beat("Attack", a / 60, b / 60, c / 60, d / 60)

    heave = sweep(0, 14, 16, 27)
    drag = sweep(9, 21, 23, 32)
    roll = sweep(16, 25, 27, 34)
    split = sweep(24, 34, 34, 43)
    follow = sweep(34, 41, 43, 51)
    recover = sweep(41, 50, 52, 60)
    hit = beat("Hit", 0, 0.171, 0.236, 0.562)
    snap = beat("Hit", 0.133, 0.427, 0.533, 0.991)
    lift = beat("Victory", 0.038, 0.251, 0.454, 0.648)
    polish = beat("Victory", 0.229, 0.426, 0.521, 0.734)
    nod = beat("Victory", 0.513, 0.648, 0.731, 0.913)
    proud = beat("Victory", 0.638, 0.92)
    reel = beat("Yield", 0.024, 0.248, 0.313, 0.596)
    bend = beat("Yield", 0.137, 0.747)
    kneel = beat("Yield", 0.425, 0.934)
    shift = V(
        (
            0.027 * step
            + 0.036 * lean_on
            + 0.051 * heave
            + 0.049 * drag
            - 0.112 * split
            - 0.077 * follow
            + 0.038 * hit
            + 0.043 * lift
            - 0.061 * proud
            + 0.112 * bend,
            0.061 * drag
            + 0.026 * roll
            - 0.134 * split
            - 0.073 * follow
            + 0.074 * hit
            + 0.047 * reel
            - 0.044 * kneel,
            0.005 * rest
            - 0.033 * step**2
            - 0.034 * lean_on
            - 0.073 * drag
            - 0.032 * roll
            - 0.103 * split
            - 0.08 * follow
            - 0.043 * recover
            - 0.028 * hit
            - 0.088 * snap
            - 0.038 * polish
            - 0.158 * bend,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.023 * rest
        - 0.031 * assess
        + 0.082 * lean_on
        + 0.058 * step**2
        - 0.134 * heave
        + 0.08 * drag
        - 0.102 * roll
        + 0.233 * split
        + 0.187 * follow
        + 0.033 * recover
        - 0.222 * hit
        + 0.185 * snap
        - 0.071 * lift
        + 0.171 * polish
        - 0.094 * proud
        - 0.116 * reel
        + 0.273 * bend
        + 0.128 * kneel
    )
    twist = (
        0.182 * assess
        - 0.113 * lean_on
        - 0.111 * step
        + 0.192 * heave
        + 0.417 * drag
        + 0.142 * roll
        - 0.421 * split
        - 0.516 * follow
        + 0.136 * recover
        + 0.28 * hit
        - 0.146 * snap
        + 0.077 * lift
        + 0.299 * polish
        - 0.213 * proud
        - 0.196 * reel
        + 0.166 * bend
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.044 * step
            + 0.083 * lean_on
            - 0.129 * heave
            + 0.111 * drag
            + 0.141 * split
            - 0.073 * follow
            - 0.17 * hit
            + 0.143 * polish
            + 0.214 * bend,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.297 * assess
            - 0.471 * lean_on
            + 0.109 * step
            - 0.312 * heave
            - 0.378 * drag
            - 0.214 * roll
            + 0.311 * split
            + 0.423 * follow
            - 0.292 * recover
            - 0.344 * hit
            + 0.167 * lift
            + 0.214 * polish
            - 0.266 * proud
            + 0.318 * reel
            - 0.261 * kneel,
        )
        @ Q(
            X,
            0.041 * rest
            - 0.152 * assess
            + 0.217 * lean_on
            + 0.128 * heave
            + 0.208 * drag
            - 0.117 * roll
            - 0.206 * split
            + 0.156 * recover
            - 0.231 * hit
            + 0.161 * snap
            + 0.207 * lift
            + 0.238 * polish
            + 0.29 * nod
            - 0.137 * proud
            + 0.328 * kneel,
        )
        @ Q(
            Y,
            0.126 * lean_on
            - 0.166 * heave
            + 0.149 * split
            + 0.168 * hit
            - 0.177 * lift
            + 0.137 * kneel,
        ),
    )
    key(
        "Locks",
        Q(
            X,
            0.074 * rest
            + 0.109 * step
            - 0.116 * heave
            + 0.233 * split
            - 0.138 * follow
            + 0.21 * hit
            + 0.114 * nod
            + 0.187 * kneel,
        ),
    )
    key(
        "Cravat",
        Q(
            Y,
            0.077 * rest
            + 0.124 * step
            - 0.112 * heave
            - 0.221 * drag
            + 0.253 * split
            - 0.128 * recover
            + 0.224 * hit
            - 0.137 * proud
            + 0.189 * kneel,
        ),
    )
    key(
        "Samples",
        Q(
            X,
            0.149 * step
            - 0.071 * assess
            - 0.123 * drag
            - 0.194 * split
            + 0.151 * follow
            - 0.179 * hit
            + 0.151 * lift
            - 0.177 * kneel,
        )
        @ Q(
            Y,
            0.082 * lean_on
            + 0.17 * drag
            + 0.148 * follow
            + 0.107 * polish
            + 0.146 * bend,
        ),
    )
    key(
        "Tab",
        Q(
            X,
            -0.091 * step
            - 0.107 * lean_on
            + 0.12 * heave
            - 0.16 * split
            + 0.128 * hit
            - 0.151 * nod
            + 0.113 * kneel,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.144 * step)
            + Z * (0.086 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.24 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.181 * step
                + 0.079 * heave
                - 0.184 * split
                - 0.097 * follow
                + 0.085 * hit
                - 0.211 * bend,
            )
            @ Q(Y, -s * (0.089 * drag + 0.126 * split + 0.052 * polish + 0.186 * bend)),
            Z * (0.048 * split + 0.139 * bend),
        )
    # Let the right elbow carry the block. The transfer through the
    # shoulder moves the entire wedge while the free hand counterbalances.
    upper = (
        Q(
            Z,
            0.056 * rest
            + 0.067 * step
            + 0.111 * assess
            + 0.142 * heave
            + 0.323 * drag
            - 0.542 * split
            - 0.464 * follow
            - 0.178 * recover
            + 0.244 * hit
            - 0.24 * lift
            - 0.181 * polish
            + 0.169 * proud
            + 0.189 * reel
            - 0.164 * bend,
        )
        @ Q(
            X,
            -0.124 * step
            - 0.154 * heave
            + 0.159 * drag
            - 0.322 * roll
            - 0.113 * split
            + 0.084 * follow
            - 0.217 * hit
            - 0.326 * lift
            + 0.149 * polish
            - 0.243 * bend,
        )
        @ Q(
            Y,
            -0.162 * step**2
            - 0.449 * heave
            - 0.316 * drag
            - 0.193 * roll
            - 0.328 * split
            - 0.189 * recover
            - 0.376 * hit
            - 0.332 * lift
            - 0.223 * reel
            - 0.529 * bend,
        )
    )
    key("Arm.1", upper)
    shoulder = points["Arm.1"]
    elbow = (
        points["Spine"]
        + shift
        + spine
        @ (shoulder - points["Spine"] + upper @ (points["Forearm.1"] - shoulder))
    )
    base = toe - points["Forearm.1"]
    direction = (
        Q(X, 0.026 * rest + 0.157 * step - 0.092 * assess + 0.093 * lean_on)
        @ Q(Y, 0.043 * step - 0.057 * lean_on)
        @ base.normalized()
    )
    for w, aim in [
        (heave, (0.573, -0.302, -0.84)),
        (drag, (0.818, 0.337, -0.449)),
        (roll, (0.864, -0.087, -0.557)),
        (split, V((0, -1.55, 0.693)) - elbow),
        (follow, (-0.613, -0.761, -0.284)),
        (recover, (0.379, -0.581, -0.791)),
        (hit, (0.674, 0.171, -0.657)),
        (snap, (0.491, -0.496, -0.778)),
        (lift, (0.543, -0.48, -0.687)),
        (polish, (0.369, -0.62, -0.674)),
        (proud, (0.423, 0.054, -0.926)),
        (reel, (0.609, -0.214, -0.729)),
        (bend, (0.412, -0.471, -0.762)),
        (kneel, (0.531, -0.521, -0.648)),
    ]:
        direction = direction.lerp(V(aim).normalized(), w).normalized()
    end = elbow + base.length * direction
    if end.z < 0.048:
        direction.z = (0.048 - elbow.z) / base.length
        flat = V((direction.x, direction.y, 0)).normalized()
        direction = flat * sqrt(1 - direction.z**2) + Z * direction.z
    rot = base.normalized().rotation_difference(direction)
    key("Forearm.1", upper.inverted() @ spine.inverted() @ rot)
    key("Hand.1")
    key("Wedge")
    key("Toe")
    left = points["Hand.-1"] + V(
        (
            -0.019 * rest - 0.037 * step**2,
            -0.044 * rest + 0.133 * step,
            0.023 * rest + 0.079 * step**2,
        )
    )
    for w, goal in [
        (assess, (-0.169, -0.244, 1.036)),
        (lean_on, (-0.118, -0.252, 1.076)),
        (heave, (-0.49, -0.26, 1.193)),
        (drag, (-0.392, -0.481, 1.434)),
        (roll, (-0.173, -0.468, 1.316)),
        (split, (-0.58, 0.094, 1.265)),
        (follow, (-0.503, 0.251, 1.093)),
        (recover, (-0.414, -0.221, 1.187)),
        (hit, (-0.431, -0.351, 1.363)),
        (snap, (-0.117, -0.341, 1.196)),
        (lift, (0.056, -0.414, 1.418)),
        (polish, (0.097, -0.366, 1.222)),
        (proud, (-0.146, -0.267, 1.099)),
        (reel, (-0.474, -0.317, 1.317)),
        (kneel, (-0.067, -0.331, 1.114)),
    ]:
        left = left.lerp(V(goal), w)
    reach(
        key,
        ["Arm.-1", "Forearm.-1", "Hand.-1"],
        left,
        V((-0.889, 0.137, -0.746)),
        Q(
            Y,
            0.123 * step
            - 0.471 * drag
            + 0.384 * split
            - 0.361 * hit
            - 0.553 * lift
            - 0.747 * polish
            - 0.411 * kneel,
        )
        @ Q(
            X,
            -0.142 * assess
            + 0.179 * drag
            - 0.281 * split
            + 0.258 * lift
            + 0.414 * polish,
        ),
    )
    for i in range(12):
        k = f"Chip.{i}"
        start = 33 + i % 3
        end = 47 + i % 5
        if name == "Attack" and frame == start:
            chips[i] = elbow + direction * (base.length - 0.054 * (i % 4))
        u = min(1, max(0, (frame - start) / (end - start)))
        goal = V((0.873 * sin(i * 2.319), -1.767 - 0.341 * cos(i * 1.834), 0.067))
        pos = chips.get(i, elbow).lerp(goal, u) + Z * (1.948 * u * (1 - u))
        visible = sweep(start, start + 2, end, end + 4)
        active = sweep(start - 1, start, end + 4, end + 7)
        key(
            k,
            Q(Y, u * (i + 4) * active) @ Q(X, active * 2 * u),
            active * (pos - points[k] - shift),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, visible)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
