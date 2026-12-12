"""Faron Lusk, dock tally singer of Gloamharbor. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Faron Lusk"]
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


pivot = V((0, -0.049, 1.676))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.566), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.219, -0.007, 1.418), "Spine")
    joint(
        "Forearm" + k,
        (-0.392, -0.067, 1.122) if s < 0 else (0.462, -0.127, 1.34),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.391, -0.191, 0.847) if s < 0 else (0.597, -0.323, 1.549),
        "Forearm" + k,
    )
joint("Book", (-0.352, -0.127, 0.926), "Hand.-1")
joint("Fingers", (0.629, -0.357, 1.576), "Hand.1")
joint("Jaw", (0, -0.057, 1.663), "Head")
joint("Locks", (0, -0.107, 1.744), "Head")
joint("Song", (0.122, -0.166, 1.397), "Spine")
joint("Fringe", (0.232, -0.141, 1.143), "Song")
joint("Train", (0.136, 0.103, 1.412), "Spine")
joint("Bells", (0, -0.197, 1.276), "Spine")
turn = Q(Z, 0.341) @ Q(X, -0.174) @ Q(Y, -0.114)
for i in range(3):
    joint(f"Note.{i}", (0, 0, 1.125), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(197)
front = paint("Dock tally singer", folder / "march-concepts/faron_lusk.webp")
back = paint("Gloamharbor", folder / "march-back-paintings/faron_lusk-rear.webp")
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
        lambda u, v: (287 + s * 48 + 9 * sin(tau * u), 590 - v * 39),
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
        lambda u, v: (241 + 13 * sin(6 * u), 527 - 39 * v),
    )
    band("Roll", p + q @ Z * 0.151, 0.086, 0.092, 0.012, umber, q)
    globe("Knee", a, (0.105, 0.11, 0.112), leather)
    b.bone = "Thigh" + k
    hip = points[b.bone]

    def leg(u, v):
        angle = tau * u
        w = (
            0.106
            + 0.036 * sin(pi * v)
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
        lambda u, v: (338 + 14 * sin(u * 6), 431 + 44 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k

    # Layers of frayed linen flare beneath a split belt.
    def flap(u, v):
        a = s * (0.203 + 0.209 * v + (u if s > 0 else 1 - u) * 2.983 - 0.083 * v)
        w = (
            0.226
            + 0.129 * v
            + 0.013 * cos(18 * a - 4 * v)
            + 0.009 * sin(a * 31 + 3 * v)
        )
        z = 1.069 - v * (
            0.615
            + 0.036 * sin(3 * a)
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
        lambda u, v: (336 + 43 * sin(u * 7), 274 + 136 * v),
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
        0.238,
        0.206,
        0.015,
        umber if not j else leather,
    )
for s in (-1, 1):
    b.tube(
        "Crossed belt",
        lambda t: V(
            (
                s * 0.214 * sin(pi * (t - 0.5)),
                -0.226 * sin(pi * t),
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
        (1.549, 0.083, 0.084, -0.036),
        (1.573, 0.088, 0.083, -0.041),
        (1.607, 0.087, 0.081, -0.033),
    ],
    front,
    lambda u, v: (294 + 6 * sin(6 * u), 90 - 23 * v),
)


def shirt(u, v):
    a = u * tau
    w = (
        0.189
        + 0.037 * sin(pi * v * 0.98)
        - 0.106 * v**8
        + 0.012 * sin(16 * a + 3 * v)
        + 0.007 * sin(27 * a - 8 * v)
    )
    return V((w * sin(a), -0.829 * w * cos(a), 1.001 + 0.501 * v))


cloth(
    "Ruffled shirt",
    shirt,
    57,
    29,
    front,
    lambda u, v: (322 + 11 * sin(tau * u), 207 - 64 * v),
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
            0.077
            + 0.017 * sin(v * 2.367)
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
        lambda u, v: (226 + 11 * sin(7 * u), 157 + 27 * v),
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
        lambda u, v: (214 + 9 * v, 202 + 44 * v + 4 * sin(6 * u)),
        turn=q,
    )

    def cuff(u, v):
        a = u * tau
        r = (
            0.071
            + 0.007 * cos(11 * a + 6 * v)
            + 0.021 * sin(v * pi)
            + 0.008 * sin(8 * a - 17 * v)
        )
        return c + q @ V(
            (r * sin(a), -r * cos(a), -0.061 + 0.129 * v + 0.023 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        42,
        18,
        front,
        lambda u, v: (215 + 8 * cos(6 * u), 204 + 21 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.065 * edge), v),
            52,
            4,
            front,
            lambda u, v: (211 + 11 * u, 202 + 13 * v),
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
berry = material("Madder", (0.138, 0.026, 0.021))
bronze = material("Brass", (0.512, 0.286, 0.107))
bronze.metallic = 0.708
b.bone = "Spine"


def coat(u, v):
    a = 0.216 + (tau - 0.432) * u
    w = 0.229 + 0.072 * sin(pi * v * 0.961) - 0.121 * v**8 + 0.011 * sin(23 * a + v * 6)
    return V(
        (
            w * sin(a),
            -0.839 * w * cos(a),
            1.033 + 0.451 * v - 0.056 * max(0, cos(a)) ** 2 * v,
        )
    )


cloth(
    "Pilot coat",
    coat,
    62,
    28,
    back,
    lambda u, v: (344 + 24 * sin(tau * u), 216 - 67 * v),
)
for u in (0, 1):
    b.tube("Welt", lambda t: coat(u, t), lambda t: 0.008, umber, 31)
    for j in range(5):
        spot(coat(u, j * 0.193 + 0.06), 0.009, brass)
    s = 2 * u - 1
    b.bone = f"Forearm.{s}"
    p = points[b.bone]
    q = Z.rotation_difference((points[f"Hand.{s}"] - p).normalized())
    profile(
        "Sleeve",
        p,
        [
            (0.042, 0.084, 0.081, 0),
            (0.121, 0.082, 0.074, 0),
            (0.211, 0.073, 0.073, 0),
            (0.218, 0.084, 0.081, 0),
            (0.241, 0.083, 0.083, 0),
            (0.242, 0.04, 0.04, 0),
        ],
        back,
        lambda u, v: (342 + 11 * sin(tau * u), 149 + 47 * v),
        34,
        q,
    )
    band("Turned cuff", p + q @ Z * 0.22, 0.084, 0.084, 0.006, hemp, q)
    for j in range(4):
        spot(p + q @ V((0, -0.08, 0.073 + 0.038 * j)), 0.008, bronze)
    b.bone = "Spine"
# Three heavy swags, each a different sequence of tally beads.
b.bone = "Bells"
for j in range(3):

    def cord(t):
        return V(
            (
                -0.243 + 0.441 * t,
                -0.106 - (0.162 + 0.009 * j) * sin(pi * t),
                1.439 - 0.132 * t - (0.072 + 0.081 * j) * sin(pi * t),
            )
        )

    b.tube("Count", cord, lambda t: 0.004, umber, 37)
    for i in range(11):
        p = cord(0.033 + 0.093 * i)
        spot(p, 0.032 if (i + 3 * j) % 9 == 0 else 0.015, bronze if i % 3 else brass)
        spot(p - Y * (0.029 if (i + 3 * j) % 9 == 0 else 0.013), 0.004, linen)
b.bone = "Spine"


def baldric(u, v):
    return V(
        (
            0.179 - 0.389 * v + 0.083 * (u - 0.5),
            0.155 + 0.119 * sin(pi * v),
            1.447 - 0.449 * v + 0.067 * (u - 0.5),
        )
    )


cloth(
    "Tally strap",
    baldric,
    10,
    27,
    back,
    lambda u, v: (388 - 93 * v + 6 * u, 132 + 106 * v),
)
for u in (0, 1):
    b.tube("Trim", lambda t: baldric(u, t), lambda t: 0.005, leather, 29)
for i in range(7):
    spot(baldric(0.65, i * 0.081 + 0.101), 0.016, bronze)


def scarf(u, v):
    a = tau * u
    w = 0.099 + 0.161 * v + 0.017 * sin(17 * v + 5 * a) - 0.008 * cos(14 * a - v * 6)
    return V(
        (
            w * sin(a),
            -0.037 - w * cos(a),
            1.555 - v * (0.134 + 0.094 * cos(a) ** 3) + 0.018 * cos(6 * a + v * 3),
        )
    )


cloth(
    "Neck wrap", scarf, 62, 28, back, lambda u, v: (288 + 23 * sin(6 * u), 91 + 41 * v)
)
for j in range(4):
    b.tube("Fold", lambda t: scarf(t, 0.052 + 0.291 * j), lambda t: 0.009, berry, 61)
for j in range(3):
    b.bone = "Song" if j < 2 else "Train"

    def silk(u, v):
        return V(
            (
                0.107 + 0.147 * (u - 0.5) + 0.126 * v + 0.068 * sin(6 * v) + 0.026 * j,
                (-1 if j < 2 else 1)
                * (
                    0.131
                    + 0.126 * sin(pi * v * 0.74)
                    + 0.014 * sin(u * 23 + v * 7)
                    + 0.022 * j
                ),
                1.456
                - v * (0.644 - 0.127 * j + 0.065 * cos(6 * u) + 0.018 * sin(33 * u)),
            )
        )

    obj = cloth("Wine", silk, 23, 31, back, lambda u, v: (294 + 19 * u, 136 + 57 * v))

    def trail(obj):
        g = obj.vertex_groups.new(name="Fringe")
        for vert in obj.data.vertices:
            w = min(1, max(0, (1.227 - vert.co.z) * 3.689))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups["Song"].add([vert.index], 1 - w, "REPLACE")

    if j < 2:
        trail(obj)
        b.bone = "Fringe"
    for i in range(22):
        p = silk(i / 22, 1)
        h = rng.uniform(0.033, 0.116)
        b.tube(
            "Fray",
            lambda t: p + V((0.039 * t, 0.006 * sin(t * 6), -h * t)),
            lambda t: 0.0039 * (1 - 0.917 * t),
            berry,
            8,
        )
b.bone = "Root"


def placket(u, v):
    return V(
        (
            0.264 * (u - 0.5),
            -0.193 - 0.051 * v + 0.012 * sin(u * 18),
            1.043 - v * (0.369 + 0.062 * sin(6 * u)),
        )
    )


cloth("Undercoat", placket, 22, 14, front, lambda u, v: (303 + 17 * u, 265 + 51 * v))
for j in range(4):
    spot(placket(0.499, 0.094 + 0.183 * j), 0.007, bronze)
b.bone = "Spine"
for s in (-1, 1):
    b.tube(
        "Facing",
        lambda t: V(
            (s * (0.181 - 0.097 * t), -0.146 - 0.088 * sin(pi * t), 1.397 - 0.356 * t)
        ),
        lambda t: 0.012,
        leather,
        27,
    )
    b.bone = "Arm" + f".{s}"
    p = points[b.bone]
    q = Z.rotation_difference((points["Forearm" + f".{s}"] - p).normalized())
    profile(
        "Cap sleeve",
        p,
        [
            (-0.08, 0, 0, 0),
            (-0.056, 0.071, 0.067, 0),
            (0.008, 0.112, 0.109, 0),
            (0.071, 0.117, 0.116, 0),
            (0.083, 0.093, 0.099, 0),
        ],
        back,
        lambda u, v: (361 + 8 * sin(tau * u), 111 + 59 * v),
        35,
        q,
    )
    band("Seam", p + q @ Z * 0.069, 0.117, 0.116, 0.004, umber, q)
    b.bone = "Spine"
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/faron_lusk/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.173
    return local(1.117 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Dock tally singer")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Faron Lusk", mesh)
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
    return (a.x * 627 * (1 - v) + (294 + 4 * u) * v, a.y * 627 * (1 - v) + 24 * v)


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
    lambda u, v: (294 + 4 * sin(6 * u), 47 - 13 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (295 + 4 * sin(4 * u), 41 + 5 * v)
)
lip = material("Lid rose", (0.227, 0.086, 0.066))
for s in (-1, 1):

    def fold(t):
        return vs[2].lerp(vs[61 if s < 0 else 291], t) + turn @ V(
            (s * (0.009 + 0.004 * sin(pi * t)), 0.008, 0.003 - 0.014 * t)
        )

    b.tube("Smile line", fold, lambda t: 0.0007 * sin(pi * t), lip, 18)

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
# Preserve the open mouth in his portrait. The wet line follows the
# painter's upper and lower lip arcs independently as the jaw turns.
top = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]
base = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308]


def arc(row, t):
    f = min(10, max(0, t * 10))
    i = min(9, int(f))
    return vs[row[i]].lerp(vs[row[i + 1]], f - i)


for row in (top, base):
    b.tube(
        "Lip",
        lambda t: arc(row, t) - turn @ Y * 0.001,
        lambda t: 0.0014 + 0.0012 * sin(pi * t),
        lip,
        32,
    )


def mouth(u, v):
    return arc(top, u).lerp(arc(base, u), v) + turn @ Y * (
        0.001 + 0.016 * sin(pi * v) * sin(pi * u)
    )


b.grid("Mouth interior", mouth, 24, 13, ink)
enamel = material("Tooth", (0.552, 0.424, 0.284))
for i in range(8):
    d = arc(top, 0.201 + i * 0.085) + turn @ V((0, 0.003, -0.0021))
    globe("Enamel", d, (0.0036, 0.0034, 0.0049), enamel, 10, turn)
b.bone = "Jaw"
globe(
    "Tongue",
    arc(base, 0.476) + turn @ V((0, 0.007, 0.0024)),
    (0.018, 0.007, 0.004),
    lip,
    17,
    turn,
)
b.bone = "Head"
# A determined high chin, subtle squint and the ringlets escaping from
# the forehead. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0085 if i in (33, 133) else 0.0112))
b.eyes(mesh, gaze=0.564, opening=0.00427)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.184, 0.141, 0.104, 1)
chestnut = material("Chestnut", (0.018, 0.012, 0.008))
copper = material("Copper", (0.054, 0.033, 0.019))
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
salt = material("Salt grey", (0.112, 0.091, 0.079))
for i in range(45):
    a = 1.171 + 3.875 * i / 44
    length = rng.uniform(0.098, 0.172)
    r = rng.uniform(0.095, 0.111)

    def curl(t):
        k = a + 0.16 * cos(22 * t + i) + 0.108 * sin(9 * t + 0.671 * i)
        return local(
            (r + 0.012 * sin(19 * t + i)) * sin(k),
            -r * cos(k) + 0.039 * t,
            0.079 - length * t + 0.011 * sin(17 * t + i),
        )

    b.tube(
        "Tousled lock",
        curl,
        lambda t: 0.0043 * (1 - t * t) + 0.00061,
        chestnut if i % 4 else copper,
        26,
    )
# Weathered moustache and beard, seeded on the measured jaw planes.
for s in (-1, 1):
    for i in range(21):
        c = vs[61 if s < 0 else 291]

        def whisker(t):
            return vs[0].lerp(c, t) + turn @ V(
                (
                    s * (0.002 + 0.022 * t * t),
                    -0.009 + 0.00039 * i - 0.006 * sin(pi * t),
                    0.009 + 0.00053 * i - 0.019 * t**3 + 0.004 * sin(pi * t),
                )
            )

        b.tube(
            "Moustache",
            whisker,
            lambda t: 0.0023 * (1 - 0.78 * t),
            salt if i % 8 == 0 else chestnut if i % 3 else copper,
            17,
        )
for tri in faces:
    p = sum((vs[i] for i in tri), V()) / 3
    x, y, z = turn.inverted() @ (p - pivot)
    if (
        z < -0.075 or (z < -0.019 and abs(x) > 0.054) or (z < -0.049 and abs(x) > 0.039)
    ) and y < -0.027:
        h = rng.uniform(0.021, 0.046)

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
            lambda t: 0.0028 * (1 - t * t) + 0.00027,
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
                0.003 * sin(t * 5 + a),
                -0.004 * sin(pi * t),
                -(0.037 + 0.014 * cos(a * 3)) * t,
            )
        ),
        lambda t: 0.0028 * (1 - t * t),
        salt if i % 7 == 0 else copper if i % 3 else chestnut,
        13,
    )


# Hairline worn away at the crown, with thicker curls at the ears.
def curls(u, v):
    a = tau * u
    h = pi * v / 2
    r = 0.101 * cos(h)
    return local(
        r * sin(a),
        0.012 - r * cos(a) - 0.013 * cos(a) ** 3 * cos(h),
        0.014 + 0.061 * cos(a) * cos(h) + 0.109 * sin(h),
    )


cloth("Crown", curls, 51, 18, back, lambda u, v: (333 + 11 * sin(6 * u), 61 - 26 * v))
for i in range(88):
    a = 2.399 * i
    high = rng.uniform(0.601, 0.957)

    def wave(t):
        k = a + 0.377 * t + 0.161 * sin(17 * t + i)
        h = high - 0.713 * t + 0.087 * sin(14 * t + i)
        return curls(k / tau, h) + turn @ V(
            (
                0.014 * sin(k) * sin(19 * t),
                -0.015 * cos(k) * cos(17 * t),
                0.013 * sin(18 * t + i),
            )
        )

    b.tube(
        "Curl",
        wave,
        lambda t: 0.0047 * (1 - 0.736 * t),
        chestnut if i % 4 else copper,
        22,
    )
b.bone = "Locks"
for s in (-1, 1):
    for i in range(15):
        b.tube(
            "Tendril",
            lambda t: local(
                s * (0.047 + 0.071 * t + 0.011 * cos(14 * t + i)),
                -0.097 + 0.05 * t + 0.013 * sin(11 * t + i),
                0.104 - 0.149 * t + 0.017 * sin(t * 11 + i * 0.326),
            ),
            lambda t: 0.0023 * (1 - 0.914 * t),
            chestnut if i % 4 else copper,
            21,
        )
# A tally book of ruled signatures, brass corners and bone Clasps.
b.bone = "Book"
origin = points["Book"]
angle = Q(Z, -1.176) @ Q(Y, -0.344) @ Q(X, 0.033)


def book(x, y, z):
    return origin + angle @ V((x, y, z))


paper = material("Vellum", (0.472, 0.313, 0.153))


def slab(w, d, h, y, mat):
    def surf(u, v):
        def squircle(x):
            return (1 if x > 0 else -1) * abs(x) ** 0.184

        a = tau * u
        return book(w * squircle(sin(a)), y - d * squircle(cos(a)), h * (2 * v - 1))

    b.grid("Volume", surf, 32, 12, mat)
    for end in (0, 1):
        b.grid(
            "End",
            lambda u, v: surf(u, end).lerp(book(0, y, (2 * end - 1) * h), v),
            32,
            2,
            mat,
        )


slab(0.115, 0.049, 0.157, 0, paper)
for s in (-1, 1):
    slab(0.124, 0.008, 0.168, s * 0.049, leather)
    for t in (-1, 1):
        for j in range(2):
            p = book(0.111 * s, 0.061 * (1 - j * 2), 0.153 * t)
            spot(p, 0.011, brass)
            line(p, p - angle @ V((0.029 * s, 0, 0.026 * t)), 0.006, umber)
for j in range(11):
    y = (j - 5) * 0.008
    line(book(0.112, y, -0.151), book(0.112, y, 0.151), 0.0016, hemp)
line(book(-0.115, 0, 0.163), book(-0.115, 0, -0.163), 0.051, umber)
for j in range(4):
    line(
        book(-0.114, -0.057, 0.117 - j * 0.074),
        book(0.119, -0.057, 0.117 - j * 0.074),
        0.004,
        brass,
    )
b.bone = "Hand.-1"
p = book(0.039, -0.081, -0.102)
globe("Palm", p, (0.043, 0.032, 0.058), flesh, 18, angle)
line(points[b.bone], p, 0.033, flesh)
for j in range(4):

    def curl(t):
        return book(
            0.048 + 0.082 * sin(2.29 * t),
            -0.081 + 0.088 * t * t,
            -0.126 + 0.023 * j + 0.016 * sin(t * pi),
        )

    b.tube(
        "Cupped finger",
        curl,
        lambda t: 0.0124 * (1 - 0.146 * t + 0.091 * sin(15 * t)),
        flesh,
        16,
    )
    globe("Tip", curl(1), (0.011, 0.012, 0.012), flesh, 10)
    line(curl(0.18), points[b.bone], 0.009, flesh)
b.tube(
    "Thumb",
    lambda t: book(0.024 - 0.086 * t, -0.076 - 0.021 * sin(t * pi), -0.093 + 0.061 * t),
    lambda t: 0.016 - 0.004 * t,
    flesh,
    16,
)
globe("Pad", book(-0.062, -0.076, -0.032), (0.012, 0.012, 0.012), flesh, 11)
b.bone = "Hand.1"
p = points["Fingers"]
globe("Palm", p, (0.053, 0.043, 0.027), flesh, 18, Q(Y, -0.462))
line(points[b.bone], p, 0.029, flesh)
b.bone = "Fingers"
for i in range(4):
    h = 0.081 + 0.027 * sin((i + 0.43) * pi / 4)

    def finger(t):
        return p + V(
            (
                0.023 + h * t - 0.018 * t * t,
                0.019 * (i - 1.5) * (1 + 0.838 * t),
                0.009 + 0.012 * t + 0.047 * t * t + 0.004 * i,
            )
        )

    b.tube(
        "Counting finger",
        finger,
        lambda t: 0.0112 * (1 - 0.194 * t + 0.093 * sin(16 * t)),
        flesh,
        17,
    )
    globe("Tip", finger(1), (0.009, 0.009, 0.011), flesh, 11)
    line(p - V((0.012, 0, 0.015)), finger(0.278) - Z * 0.009, 0.005, flesh)
b.tube(
    "Thumb",
    lambda t: p + V((-0.021 * t, -0.019 - 0.061 * t, 0.069 * t * t)),
    lambda t: 0.016 - 0.004 * t,
    flesh,
    15,
)
globe("Pad", p + V((-0.021, -0.08, 0.069)), (0.013, 0.012, 0.013), flesh, 10)
resonance = material("Echoes", (0.753, 0.422, 0.128))
for j in range(3):
    b.bone = f"Note.{j}"
    voice = [resonance, brass, umber][j]
    p = points[b.bone]
    for side in (-1, 1):

        def wave(t):
            a = t * tau
            r = 0.224 + 0.014 * sin(8 * a) + 0.027 * side
            return p + V((r * sin(a), 0.027 * side + 0.019 * cos(8 * a), r * cos(a)))

        b.tube("Sound", wave, lambda t: 0.0068 - 0.0014 * j, voice, 81)
        for n in range(8):
            spot(wave(n / 8), 0.015 - 0.002 * j, voice)
    for n in range(5):
        a = tau * n / 5
        line(
            p + V((0.171 * sin(a), 0, 0.171 * cos(a))),
            p + V((0.114 * sin(a), 0, 0.114 * cos(a))),
            0.0067 - 0.0014 * j,
            voice,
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


# Each beat states body weight, spine and head angles, then the two
# hand destinations with their rotations. Overlap beats on the recovery.
def direction(phrase, shift, torso, look, carry, grip, gesture, wrist):
    values = [shift, torso, look, carry, grip, gesture, wrist]
    for weight, *pose in phrase:
        if weight:
            for k, target in enumerate(pose):
                values[k] = values[k].lerp(V(target), weight)
    return values


counts = dict(Idle=110, Move=38, Attack=70, Hit=20, Victory=84, Yield=62)
out = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0
    listen = beat("Idle", 0.046, 0.203, 0.311, 0.513)
    tally = beat("Idle", 0.339, 0.591, 0.686, 0.939)

    def wind(a, b, c, d):
        return beat("Attack", a / 70, b / 70, c / 70, d / 70)

    mark = wind(0, 10, 12, 22)
    inhale = wind(10, 22, 24, 32)
    belt = wind(23, 30, 32, 37)
    echo = wind(30, 36, 38, 44)
    last = wind(37, 43, 45, 53)
    gasp = wind(46, 53, 56, 65)
    finish = wind(55, 62, 63, 70)
    hit = beat("Hit", 0, 0.177, 0.232, 0.561)
    recover = beat("Hit", 0.166, 0.464, 0.566, 0.991)
    raise_up = beat("Victory", 0.04, 0.229, 0.302, 0.516)
    held = beat("Victory", 0.241, 0.498, 0.623, 0.84)
    bow = beat("Victory", 0.619, 0.922)
    choke = beat("Yield", 0.039, 0.173, 0.233, 0.513)
    fade = beat("Yield", 0.16, 0.606)
    lose = beat("Yield", 0.464, 0.938)
    phrase = [
        (
            listen,
            (-0.047, 0.018, -0.049),
            (0.063, -0.108, 0.337),
            (0.244, 0.137, 0.471),
            (-0.399, -0.251, 1.09),
            (0.162, 0.151, 0.122),
            (0.328, -0.164, 1.711),
            (-0.326, -0.847, 0.439),
        ),
        (
            tally,
            (0.051, -0.062, -0.076),
            (0.217, 0.119, -0.196),
            (0.32, -0.107, -0.337),
            (-0.117, -0.517, 1.181),
            (0.728, 0.382, 0.172),
            (0.117, -0.491, 1.34),
            (0.271, -0.212, -2.473),
        ),
        (
            mark,
            (-0.067, -0.074, -0.126),
            (0.224, -0.136, -0.339),
            (0.286, 0.182, -0.127),
            (-0.137, -0.586, 1.107),
            (0.618, 0.197, 0.286),
            (0.051, -0.527, 1.291),
            (0.327, 0.338, -2.173),
        ),
        (
            inhale,
            (0.109, 0.067, -0.044),
            (-0.169, 0.141, 0.427),
            (-0.091, -0.121, -0.461),
            (-0.518, -0.261, 1.06),
            (-0.23, 0.337, -0.196),
            (0.557, -0.279, 1.766),
            (-0.153, -0.671, 0.193),
        ),
        (
            belt,
            (-0.036, -0.137, -0.094),
            (0.242, -0.087, -0.263),
            (-0.16, 0.058, -0.151),
            (-0.521, -0.074, 0.974),
            (0.216, 0.424, -0.241),
            (0.361, -0.768, 1.433),
            (0.186, -0.197, -0.922),
        ),
        (
            echo,
            (-0.121, -0.108, -0.058),
            (0.158, -0.183, -0.434),
            (-0.124, 0.171, 0.179),
            (-0.631, -0.287, 1.229),
            (0.196, -0.149, -0.441),
            (0.093, -0.799, 1.249),
            (0.336, 0.278, -1.397),
        ),
        (
            last,
            (0.083, -0.188, -0.158),
            (0.337, 0.091, 0.139),
            (-0.234, -0.118, -0.496),
            (-0.291, -0.663, 1.047),
            (0.487, 0.129, 0.116),
            (0.671, -0.467, 1.589),
            (-0.149, -0.681, 0.124),
        ),
        (
            gasp,
            (0.107, 0.061, -0.107),
            (-0.123, 0.182, 0.376),
            (0.314, 0.093, -0.34),
            (-0.249, -0.399, 1.217),
            (0.396, 0.159, 0.259),
            (0.218, -0.357, 1.343),
            (0.261, -0.376, -1.997),
        ),
        (
            finish,
            (-0.049, -0.026, -0.058),
            (0.167, -0.119, -0.203),
            (0.134, -0.156, 0.062),
            (-0.463, -0.254, 1.023),
            (-0.139, 0.178, -0.314),
            (0.46, -0.403, 1.176),
            (0.279, 0.528, -0.439),
        ),
        (
            hit,
            (-0.124, 0.071, -0.074),
            (-0.271, -0.242, -0.348),
            (-0.176, 0.216, 0.287),
            (-0.609, -0.195, 1.287),
            (-0.426, 0.284, -0.377),
            (0.649, -0.199, 1.752),
            (0.313, -0.513, 0.448),
        ),
        (
            recover,
            (0.078, -0.061, -0.129),
            (0.296, 0.124, 0.213),
            (0.25, -0.112, -0.417),
            (-0.043, -0.439, 1.225),
            (0.374, 0.244, 0.334),
            (0.176, -0.386, 1.339),
            (0.442, -0.315, -1.992),
        ),
        (
            raise_up,
            (-0.086, -0.053, -0.112),
            (0.232, -0.109, -0.36),
            (0.314, 0.163, -0.183),
            (-0.164, -0.54, 1.216),
            (0.631, 0.391, 0.317),
            (0.264, -0.381, 1.267),
            (0.17, 0.233, -1.854),
        ),
        (
            held,
            (0.069, 0.028, -0.032),
            (-0.147, 0.197, 0.273),
            (-0.201, -0.142, 0.114),
            (-0.551, -0.264, 1.603),
            (0.246, -0.439, 0.172),
            (0.456, -0.206, 1.932),
            (-0.219, -0.74, 0.24),
        ),
        (
            bow,
            (-0.042, -0.103, -0.104),
            (0.419, -0.097, -0.235),
            (0.104, 0.131, -0.207),
            (-0.161, -0.496, 1.064),
            (0.336, 0.218, 0.378),
            (0.579, -0.322, 0.992),
            (0.354, 0.587, 0.063),
        ),
        (
            choke,
            (0.076, 0.081, -0.049),
            (-0.208, 0.106, 0.371),
            (-0.096, 0.186, -0.347),
            (-0.454, -0.197, 1.154),
            (0.337, -0.216, 0.29),
            (0.126, -0.347, 1.462),
            (0.317, -0.167, -2.413),
        ),
        (
            fade,
            (-0.142, -0.061, -0.203),
            (0.246, -0.223, -0.276),
            (0.241, -0.174, 0.169),
            (-0.53, -0.376, 0.711),
            (0.346, 0.169, 0.166),
            (0.127, -0.396, 1.263),
            (0.212, -0.159, -2.159),
        ),
        (
            lose,
            (-0.148, -0.163, -0.301),
            (0.587, -0.182, -0.381),
            (0.278, 0.216, -0.141),
            (-0.421, -0.699, 0.393),
            (0.621, 0.428, 0.248),
            (0.267, -0.671, 0.539),
            (0.442, 0.761, -0.941),
        ),
    ]
    shift, tilt, gaze, book, grip, palm, wrist = direction(
        phrase,
        V((0.051 * step, 0, 0.009 * rest - 0.032 * step**2)),
        V((0.017 * rest + 0.081 * step**2, 0.064 * step, -0.148 * step)),
        V((0.049 * rest + 0.071 * step, -0.051 * rest, 0.131 * step)),
        origin + V((0.018 * rest, 0.129 * step, 0.021 * rest + 0.041 * step**2)),
        V((0.267 * step, 0.071 * rest, 0.14 * step)),
        points["Fingers"]
        + V((0.036 * rest, -0.134 * step, 0.053 * rest - 0.089 * step)),
        V((0.061 * rest, -0.17 * rest, 0.131 * step)),
    )
    key("Root", Q(), shift)
    spine = rotate(*tilt)
    key("Spine", spine)
    head = rotate(*gaze)
    key("Head", head)
    syllable = (
        0.156 * rest**2
        + 0.112 * step**2
        + 0.382 * listen
        + 0.371 * tally
        + 0.352 * mark
        + 0.453 * inhale
        - 0.106 * belt
        - 0.139 * echo
        - 0.118 * last
        + 0.343 * gasp
        + 0.291 * finish
        + 0.267 * recover
        + 0.217 * raise_up
        - 0.115 * held
        + 0.432 * bow
        + 0.211 * choke
        + 0.333 * fade
    )
    key(
        "Jaw",
        turn
        @ Q(X, -syllable + 0.071 * sin(6 * p) * (belt + echo + last + held))
        @ turn.inverted(),
    )
    swing = (
        0.131 * step
        + 0.121 * listen
        - 0.183 * tally
        - 0.139 * mark
        + 0.224 * inhale
        - 0.394 * belt
        + 0.22 * echo
        - 0.287 * last
        + 0.187 * gasp
        + 0.218 * hit
        - 0.183 * recover
        + 0.262 * held
        - 0.28 * bow
        - 0.26 * lose
    )
    key("Locks", Q(X, 0.081 * rest - 0.707 * swing))
    key("Song", Q(Y, 0.63 * swing) @ Q(X, -0.13 * tally - 0.206 * bow - 0.277 * lose))
    key(
        "Fringe",
        Q(Y, 0.092 * rest + 0.91 * swing)
        @ Q(X, -0.13 * step - 0.209 * mark - 0.196 * last - 0.391 * bow - 0.426 * lose),
    )
    key(
        "Train",
        Q(
            X,
            0.191 * step
            + 0.181 * mark
            + 0.219 * belt
            + 0.318 * last
            + 0.248 * recover
            + 0.341 * bow
            + 0.521 * lose,
        )
        @ Q(Y, -0.861 * swing),
    )
    key("Bells", Q(X, 0.164 * swing) @ Q(Y, -0.213 * swing))
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.151 * step)
            + Z * (0.097 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.338 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.178 * step
                - 0.123 * mark
                - 0.171 * last
                - 0.113 * recover
                - 0.195 * lose,
            )
            @ Q(Y, -s * (0.124 * inhale + 0.184 * echo + 0.168 * fade)),
            Z * max(0, -shift.z - 0.026) * 0.64,
        )
    arm(key, shift, spine, -1, rotate(*grip), book, "Book")
    arm(key, shift, spine, 1, rotate(*wrist), palm, "Fingers")
    key("Book")
    key(
        "Fingers",
        Q(
            Y,
            0.12 * rest
            + 0.17 * step
            + 0.423 * tally
            + 0.493 * mark
            - 0.186 * inhale
            + 0.219 * echo
            - 0.257 * last
            + 0.46 * gasp
            + 0.37 * choke,
        ),
    )
    root = points["Spine"]
    lip = (
        root
        + shift
        + spine
        @ (points["Head"] - root + head @ ((vs[13] + vs[14]) * 0.5 - points["Head"]))
    )
    for i in range(3):
        start = 29 + i * 6
        k = f"Note.{i}"
        if name == "Attack" and frame == start:
            out[i] = lip
        u = min(1, max(0, (frame - start) / 12))
        late = max(0, frame - start - 12)
        pos = out.get(i, lip).lerp(V((0, -1.67, 1.21)), u) + V(
            (0.043 * sin(pi * u), -0.058 * late, 0.069 * sin(pi * u))
        )
        active = wind(start - 1, start, start + 19, start + 22)
        size = (
            wind(start, start + 7, start + 13, start + 18)
            * (0.417 + 0.791 * u)
            * (1 - 0.214 * i)
        )
        key(
            k,
            Q(Y, active * (i * 0.387 + u * 2.573 + 0.113 * late)),
            active * (pos - shift - points[k]),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, size)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
