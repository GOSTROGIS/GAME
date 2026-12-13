"""Aden Gull, rope waxer on the Veil Coast Frontier. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Aden Gull"]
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


pivot = V((0, -0.049, 1.641))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.521), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.219, -0.012, 1.399), "Spine")
    joint(
        "Forearm" + k,
        (-0.352, -0.193, 1.136) if s < 0 else (0.377, -0.127, 1.108),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.084, -0.446, 1.233) if s < 0 else (0.271, -0.432, 1.073),
        "Forearm" + k,
    )
joint("Block", (0.131, -0.424, 1.17), "Hand.1")
joint("Sheave", (0.131, -0.424, 1.17), "Block")
joint("Pouch", (-0.214, 0.039, 1.038), "Root")
joint("Rag", (-0.069, -0.19, 1.053), "Root")
joint("Tie", (0, 0.19, 1.038), "Root")
joint("Locks", (0, -0.127, 1.721), "Head")
joint("Knuckle", (-0.035, -0.481, 1.264), "Hand.-1")
turn = Q(Z, 0.361) @ Q(X, -0.084) @ Q(Y, -0.053)
for i in range(11):
    joint(f"Wax.{i}", (0, 0, 1.121), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(934)
front = paint("Lamp amber", folder / "march-concepts/aden_gull.webp")
back = paint("The back seam", folder / "march-back-paintings/aden_gull-rear.webp")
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
        lambda u, v: (327 + s * 79 + 11 * sin(tau * u), 588 - v * 47),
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

    def welt(t):
        return p + q @ V((0.0824 * sin(t * tau), -0.073 - 0.166 * cos(t * tau), 0.038))

    b.tube("Heel welt", welt, lambda t: 0.00421, umber, 44)
    for j in range(34):
        b.tube(
            "Hand stitch",
            lambda t: welt((j + 0.574 * t) / 34) + Z * 0.0041,
            lambda t: 0.00161,
            hemp,
            4,
        )
    # A quarter seam curving up from the toe, two scuffed welt lines
    # and a doubled cord around the boot shaft.
    for i in (-1, 1):

        def quarter(t):
            return p + q @ V(
                (i * (0.071 - 0.021 * t * t), -0.037 - 0.076 * t, 0.047 + 0.056 * t)
            )

        b.tube(
            "Toe cap edge", quarter, lambda t: 0.004 * max(0, sin(t * pi)), umber, 14
        )
        for j in range(3):
            b.tube(
                "Instep wrinkle",
                lambda t: p
                + q
                @ V(
                    (
                        i * 0.071 * t,
                        -0.197 + 0.024 * j + 0.063 * t * t,
                        0.086 + 0.011 * j - 0.021 * t * t,
                    )
                ),
                lambda t: 0.0024 * sin(t * pi),
                leather,
                12,
            )
    for i in (-1, 1):
        b.tube(
            "Laced shaft",
            lambda t: p
            + q
            @ V(
                (
                    0.073 * sin(t * tau),
                    -0.082 * cos(t * tau),
                    0.211 + 0.018 * i * sin(t * tau),
                )
            ),
            lambda t: 0.0051,
            umber,
            29,
        )
    for n, limb in enumerate(("Thigh", "Shin")):
        b.bone = limb + k
        a = points[b.bone]
        end = points[("Shin", "Foot")[n] + k]
        line(a, end, 0.068 if n else 0.087, leather)
        globe("Knee", a, (0.074, 0.079, 0.081), leather, 12)

wax = material("Molten amber", (0.71, 0.303, 0.032))
wax.roughness = 0.215
linen = material("Calico", (0.379, 0.25, 0.172))
dew = material("Rain", (0.664, 0.696, 0.636))
dew.roughness = 0.131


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
        lambda u, v: (262 + 14 * sin(6 * u), 532 - 47 * v),
    )
    band("Roll", p + q @ Z * 0.151, 0.086, 0.092, 0.012, umber, q)
    globe("Knee", a, (0.105, 0.11, 0.112), leather)
    b.bone = "Thigh" + k
    hip = points[b.bone]

    def leg(u, v):
        angle = tau * u
        w = (
            0.099
            + 0.02 * sin(pi * v)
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
        lambda u, v: (373 + 22 * sin(u * 6), 439 + 42 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k

    # Layers of frayed linen flare beneath a split belt.
    def flap(u, v):
        a = s * (0.021 + (u if s > 0 else 1 - u) * 3.237 - 0.213 * v)
        w = (
            0.204
            + 0.102 * v
            + 0.013 * cos(18 * a - 4 * v)
            + 0.009 * sin(a * 31 + 3 * v)
        )
        z = 1.069 - v * (
            0.558
            + 0.031 * sin(3 * a)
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
        lambda u, v: (285 + 39 * sin(u * 7), 289 + 111 * v),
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
        (1.501, 0.079, 0.083, -0.023),
        (1.549, 0.083, 0.084, -0.036),
        (1.573, 0.088, 0.083, -0.041),
        (1.607, 0.087, 0.081, -0.033),
    ],
    front,
    lambda u, v: (327 + 6 * sin(6 * u), 103 - 26 * v),
)


def shirt(u, v):
    a = u * tau
    w = (
        0.191
        + 0.049 * sin(pi * v * 0.98)
        - 0.106 * v**8
        + 0.012 * sin(16 * a + 3 * v)
        + 0.007 * sin(27 * a - 8 * v)
    )
    return V((w * sin(a), -0.829 * w * cos(a), 1.001 + 0.491 * v))


cloth(
    "Ruffled shirt",
    shirt,
    57,
    29,
    front,
    lambda u, v: (300 + 10 * sin(tau * u), 185 - 63 * v),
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
            0.073
            + 0.024 * sin(v * 2.367)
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
        lambda u, v: (268 + 7 * sin(7 * u), 128 + 37 * v),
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
        lambda u, v: (260 + 79 * v, 211 - 31 * v + 5 * sin(6 * u)),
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
            (r * sin(a), -r * cos(a), -0.061 + 0.136 * v + 0.023 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        42,
        18,
        front,
        lambda u, v: (248 + 8 * cos(6 * u), 171 + 19 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.062 * edge), v),
            52,
            4,
            front,
            lambda u, v: (242 + 11 * u, 175 + 16 * v),
        )
    b.tube("Inner seam", lambda t: cuff(t, 0.01), lambda t: 0.014, umber, 47)
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, linen, 52)
    globe("Wrist", wrist, (0.0374, 0.0381, 0.0348), flesh, 17, q)

# A fitted vest with a whipstitched spine and open throat.
b.bone = "Spine"


def vest(u, v):
    a = 0.084 + u * (tau - 0.168) + (0.259 * max(0, (v - 0.621) * 2.64)) * (1 - 2 * u)
    p = shirt(a / tau, v)
    return p + V((0.028 * sin(a), -0.024 * cos(a), 0.015 * cos(a * 7) * v))


cloth(
    "Hide waistcoat",
    vest,
    62,
    27,
    back,
    lambda u, v: (332 + 36 * sin(tau * u), 216 - 94 * v),
)
for u in (0, 1, 0.5):
    b.tube("Welt", lambda t: vest(u, t), lambda t: 0.006, leather, 32)
for i in range(22):
    v = 0.013 + 0.039 * i
    line(vest(0.483, v) + Y * 0.006, vest(0.517, v + 0.014) + Y * 0.006, 0.003, hemp)
for s in (-1, 1):

    def lapel(u, v):
        a = s * (0.019 + 0.112 * v + 0.069 * u)
        return V(
            (
                a,
                -0.239 + 0.038 * v + 0.109 * (v**2) + 0.053 * u,
                1.213 + 0.259 * v - 0.037 * u,
            )
        )

    cloth("Lapels", lapel, 12, 19, front, lambda u, v: (306 + 8 * u, 141 - 36 * v))
    b.tube("Roll", lambda t: lapel(0.02, t), lambda t: 0.006, umber, 18)
    for j in range(4):
        spot(lapel(0.28, 0.116 + 0.192 * j), 0.006, brass)
    b.bone = "Shin" + f".{s}"
    p = points["Foot" + f".{s}"]
    q = Z.rotation_difference((points[b.bone] - p).normalized())

    # A flat, overlapping spiral with a tucked tail. Its helical selvage
    # follows the upper calf instead of separate round cords.
    def swathe(u, v):
        a = 4.73 * tau * u
        radius = (
            0.103 + 0.0036 * cos(12 * a + v * 2) + 0.0029 * sin(7 * a - v) - 0.002 * v
        )
        return p + q @ V(
            (
                radius * sin(a),
                -radius * cos(a),
                0.119 + 0.11 * u + 0.037 * v + 0.011 * sin(a * 2 + u * 6),
            )
        )

    cloth(
        "Salted puttee",
        swathe,
        164,
        7,
        front,
        lambda u, v: (251 + 9 * sin(13 * u), 528 + 16 * v),
    )
    for v in (0.039, 0.895):
        b.tube("Selvage", lambda t: swathe(t, v), lambda t: 0.00226, hemp, 142)
    tab = swathe(0.873, 0.517)
    for j in range(2):

        def tail(u, v):
            return tab + q @ V(
                (
                    -0.029 * v + 0.024 * u,
                    0.018 * v,
                    -0.013 * u - 0.074 * v + 0.007 * sin(14 * u) * v,
                )
            )

        cloth(
            "Tucked end", tail, 11, 8, front, lambda u, v: (251 + 8 * u, 524 + 13 * v)
        )
        tab += q @ V((0.017, 0.002, 0.005))
    b.bone = "Spine"
b.bone = "Root"
for j in range(2):
    b.tube(
        "Tie belt",
        lambda t: V(
            (
                0.24 * sin(t * tau),
                -0.223 * cos(t * tau),
                1.041 + 0.034 * sin(4 * pi * t + j * 2),
            )
        ),
        lambda t: 0.016,
        leather,
        46,
    )
for j, where in enumerate(("Rag", "Tie")):
    b.bone = where
    anchor = points[where]
    for i in range(4):

        def tie(u, v):
            return anchor + V(
                (
                    0.089 * (u - 0.5)
                    + 0.026 * (i - 1.5)
                    - 0.043 * v
                    + 0.012 * sin(13 * v + i),
                    (2 * j - 1)
                    * (
                        0.032
                        + 0.069 * v
                        + 0.014 * cos(7 * v + 2 * i)
                        + 0.019 * cos(u * 5)
                    ),
                    0.032 - v * (0.226 + 0.048 * i + 0.023 * sin(7 * u + i)),
                )
            )

        cloth(
            "Linen",
            tie,
            9,
            21,
            front,
            lambda u, v: (302 + 5 * cos(3 * u), 251 + 78 * v),
        )
        b.tube("Binding", lambda t: tie(0, t), lambda t: 0.0026, hemp, 21)
b.bone = "Pouch"
p = points[b.bone] + V((-0.084, 0.023, -0.139))
q = Q(Z, -1.921) @ Q(Y, -0.151)
profile(
    "Wax purse",
    p,
    [
        (-0.115, 0, 0, 0),
        (-0.106, 0.109, 0.061, 0),
        (0.071, 0.111, 0.064, 0),
        (0.105, 0.103, 0.049, 0),
        (0.112, 0, 0, 0),
    ],
    back,
    lambda u, v: (402 + 16 * sin(u * 6), 299 - 33 * v),
    23,
    q,
)
for s in (-1, 1):
    line(points[b.bone] + Y * 0.064 * s, p + q @ V((s * 0.073, 0, 0.091)), 0.018, umber)
    line(
        p + q @ V((s * 0.074, -0.052, 0.076)),
        p + q @ V((s * 0.074, -0.054, -0.097)),
        0.01,
        leather,
    )


def flap(u, v):
    return p + q @ V(
        (
            0.214 * (u - 0.5),
            -0.087 * sin(v * 2),
            0.114 - 0.135 * v + 0.026 * abs(2 * u - 1),
        )
    )


cloth("Lid", flap, 22, 13, back, lambda u, v: (381 + 31 * u, 252 + 21 * v))
band("Ring", flap(0.5, 0.934), 0.024, 0.024, 0.0048, brass, q @ Q(X, pi / 2))
b.bone = "Spine"


# Turn down the open collar over the throat panel.
def stand(u, v):
    a = 0.396 + u * (tau - 0.792)
    return V(
        (
            (0.091 + 0.051 * v) * sin(a),
            -0.023 - (0.093 + 0.041 * v) * cos(a),
            1.501
            - v * (0.064 + 0.097 * max(0, cos(a)) ** 3)
            + 0.005 * cos(9 * a + 4 * v),
        )
    )


cloth("Collar", stand, 47, 12, front, lambda u, v: (314 + 6 * sin(6 * u), 99 + 21 * v))
b.tube("Collar trim", lambda t: stand(t, 0.04), lambda t: 0.0054, leather, 46)
for s in (-1, 1):
    line(V((0.032 * s, -0.127, 1.457)), V((-0.027 * s, -0.16, 1.388)), 0.004, hemp)
    b.bone = "Spine"
b.bone = "Apron.1"


def bib(u, v):
    return V(
        (
            0.064 + 0.421 * (u - 0.5) + 0.019 * v,
            -0.191 - 0.119 * v - 0.044 * sin(pi * u) + 0.012 * cos(u * 23 + v * 3),
            1.048 - v * (0.573 + 0.017 * cos(17 * u) + 0.009 * sin(39 * u)),
        )
    )


undercoat = set(bpy.context.scene.objects)
cloth("Waxed hide", bib, 37, 23, front, lambda u, v: (328 + 67 * u, 286 + 134 * v))
b.tube("Lip", lambda t: bib(t, 1), lambda t: 0.004, umber, 41)
for i in range(63):
    p = bib(rng.uniform(0.032, 0.961), rng.uniform(0.072, 0.977)) - Y * 0.002
    spot(p, rng.uniform(0.001, 0.0057), wax)

for part in set(bpy.context.scene.objects) - undercoat:
    pins = part.vertex_groups.new(name="Root")
    for v in part.data.vertices:
        w = min(1, max(0, (v.co.z - 0.621) * 2.71))
        pins.add([v.index], w, "REPLACE")
        part.vertex_groups["Apron.1"].add([v.index], 1 - w, "REPLACE")
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/aden_gull/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.679
    return local(1.089 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Rope waxer")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Aden Gull", mesh)
bpy.context.collection.objects.link(face)
face.parent = rig
face.vertex_groups.new(name="Head").add(list(range(468)), 1, "REPLACE")
face.modifiers.new("Portrait", "ARMATURE").object = rig
for f in mesh.polygons:
    f.use_smooth = True
# The painting loses the far cheek at the skyline. Use the near cheek
# pigment at anatomically corresponding points, keeping the expression,
# eyes and mouth directly from the portrait.
basis = [turn.inverted() @ (pt - pivot) for pt in vs]


def ramp(x, a, c):
    u = min(1, max(0, (x - a) / (c - a)))
    return u * u * (3 - 2 * u)


def shade(index):
    x, y, z = basis[index]
    amount = ramp(x, 0.026, 0.053) * ramp(z, 0.017, -0.001)
    if not amount:
        return lm[index]
    q = V((-x + 0.006, y, z - 0.003))
    close = sorted((p - q).length_squared for p in basis)[3] + 0.000001
    mix = V()
    weight = 0
    for k, p in enumerate(basis):
        r = (p - q).length_squared
        if r < close:
            f = 1 / (r + 0.00005)
            mix += lm[k] * f
            weight += f
    return lm[index].lerp(mix / weight, amount)


complexion = list(map(shade, range(len(lm))))
uv(face, lambda i: (complexion[i].x, 1 - complexion[i].y))

rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    a = (u - 0.5) * pi
    p = vs[rim[round(u * 14)]]
    return p.lerp(local(0.088 * sin(a), 0.021, 0.011 + 0.084 * cos(a)), v) + turn @ V(
        (0.005 * sin(a), -0.008, 0.012 * cos(a))
    ) * sin(v * pi)


def brow_color(u, v):
    a = lm[rim[round(14 * u)]]
    return (a.x * 627 * (1 - v) + (334 + 4 * u) * v, a.y * 627 * (1 - v) + 31 * v)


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
    lambda u, v: (334 + 4 * sin(6 * u), 55 - 13 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (336 + 4 * sin(4 * u), 41 + 5 * v)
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

    # Curl the helix into the tragus rather than a continuous hard ring.
    def helix(t):
        a = t * 4.971 - 0.83
        return p + turn @ V(
            (
                s * (0.011 + 0.006 * sin(pi * t)),
                -0.003 - 0.014 * cos(a),
                0.003 + 0.024 * sin(a),
            )
        )

    b.tube(
        "Helix", helix, lambda t: 0.00016 + 0.00389 * sin(pi * t) ** 0.521, flesh, 23
    )
    b.tube(
        "Antihelix",
        lambda t: p
        + turn @ V((s * 0.018, -0.009 + 0.01 * sin(pi * t), -0.013 + 0.028 * t)),
        lambda t: 0.0026 * sin(pi * t),
        flesh,
        11,
    )
    globe(
        "Lobe",
        p + turn @ V((0.003 * s, -0.003, -0.022)),
        (0.011, 0.014, 0.014),
        flesh,
        14,
        turn,
    )

# A determined high chin, subtle squint and the ringlets escaping from
# the forehead. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0085 if i in (33, 133) else 0.0112))
b.eyes(mesh, gaze=0.579, opening=0.00474)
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
    a = 1.236 + 3.921 * i / 44
    length = rng.uniform(0.105, 0.183)
    r = rng.uniform(0.095, 0.111)

    def curl(t):
        k = a + 0.16 * cos(22 * t + i) + 0.108 * sin(9 * t + 0.671 * i)
        return local(
            (r + 0.012 * sin(19 * t + i)) * sin(k),
            -r * cos(k) + 0.039 * t,
            0.051 - length * t + 0.011 * sin(17 * t + i),
        )

    b.tube(
        "Tousled lock",
        curl,
        lambda t: 0.0049 * (1 - t * t) + 0.00011,
        chestnut if i % 4 else copper,
        26,
    )
for tri in faces:
    p = sum((vs[i] for i in tri), V()) / 3
    x, y, z = turn.inverted() @ (p - pivot)
    if (
        z < -0.089 or (z < -0.021 and abs(x) > 0.068) or (z < -0.064 and abs(x) > 0.053)
    ) and y < -0.027:
        h = rng.uniform(0.003, 0.007)

        def tuft(t):
            return p + turn @ V(
                (
                    (0.0007 + 0.00035 * cos(x * 211)) * sin(t * 5 + z * 97)
                    + 0.008 * x * sin(pi * t),
                    -0.002 * sin(pi * t),
                    -h * t,
                )
            )

        b.tube(
            "Whiskers",
            tuft,
            lambda t: 0.00073 * (1 - t * t) + 0.000082,
            rng.choice([salt, copper, copper, chestnut, chestnut, chestnut]),
            9,
        )
for s in (-1, 1):
    b.bone = "Locks"
    for j in range(12):

        def strand(t):
            return local(
                s * (0.039 + 0.081 * t + 0.008 * cos(13 * t + j)),
                -0.097 + 0.033 * t * t + 0.011 * sin(11 * t + j),
                0.051
                - (0.058 + 0.019 * cos(j * 3)) * t
                + 0.007 * sin(t * 8 + j * 0.216),
            )

        b.tube(
            "Ringlet",
            strand,
            lambda t: 0.0021 * (1 - 0.91 * t),
            chestnut if j % 4 else copper,
            19,
        )
    b.bone = "Head"
    for j in range(3):
        a = vs[33 if s < 0 else 263]
        b.tube(
            "Smile crease",
            lambda t: a
            + turn @ V((s * 0.017 * t, 0.014 * t, -0.008 + 0.005 * (j - 1) * t)),
            lambda t: 0.00073 * sin(pi * t),
            lip,
            8,
        )
# Watch cap with a long fall at the nape and a doubled rib knit.
crimson = material("Madder red", (0.239, 0.024, 0.015))
purl = material("Purl", (0.132, 0.014, 0.008))


def cap(u, v):
    a = tau * u
    r = (0.127 + 0.006 * cos(9 * a - 6 * v) + 0.011 * sin(5 * a + 7 * v)) * sqrt(
        max(0, 1 - v**4)
    )
    return local(
        r * sin(a) - 0.036 * v,
        0.012 + 0.102 * v**2 - 1.15 * r * cos(a),
        0.026
        + 0.178 * v
        - 0.064 * v**4
        + 0.032 * cos(a) * (1 - v)
        + 0.01 * sin(5 * a + v * 7) * (1 - v),
    )


cloth(
    "Long crown", cap, 67, 24, back, lambda u, v: (346 + 19 * sin(9 * u), 52 - 31 * v)
)


def brim(u, v):
    a = tau * u
    r = 0.126 + 0.003 * cos(a * 47) + 0.008 * sin(v * pi)
    return local(
        r * sin(a) - 0.011 * v,
        0.014 - 1.139 * r * cos(a),
        0.013
        + 0.049 * v
        + 0.042 * cos(a)
        - 0.016 * sin(a)
        + 0.005 * cos(8 * a + 2 * v),
    )


cloth(
    "Scarlet brim",
    brim,
    101,
    14,
    front,
    lambda u, v: (313 + 14 * sin(7 * u), 35 - 14 * v),
)
for v in (0, 1):
    b.tube("Rib", lambda t: brim(t, v), lambda t: 0.0053, purl, 92)
# Dark folded underside under the Watch cap.
for edge in (0, 1):
    cloth(
        "Foldback",
        lambda u, v: brim(u, edge).lerp(cap(u, 0.009 + 0.194 * edge), v),
        93,
        5,
        front,
        lambda u, v: (307 + 9 * sin(7 * u), 29 - 6 * v),
    )
for j in range(53):
    b.tube(
        "Knit",
        lambda t: brim((j + 0.214 * t + 0.072 * sin(11 * t)) / 53, t),
        lambda t: 0.0029,
        crimson if j % 3 else purl,
        9,
    )
for j in range(11):
    b.tube(
        "Dart",
        lambda t: cap((j + 0.428 * t) / 11, t),
        lambda t: 0.0032 * sin(t * pi),
        purl,
        27,
    )
# The metal cheeks and lifting eye form a rigid housing. A worn axle
# lets the rope drum and its glazed amber coating rotate independently.
b.bone = "Block"
origin = points["Block"]
yaw = Q(Z, -0.588) @ Q(Y, 0.087)
axle = yaw @ Q(Y, pi / 2)


def block(x, y, z):
    return origin + yaw @ V((x, y, z))


alloy = material("Patinated bronze", (0.172, 0.083, 0.031))
alloy.metallic = 0.72
drip = material("Wax glint", (0.982, 0.526, 0.073))
drip.roughness = 0.138
for s in (-1, 1):
    p = block(0.092 * s, 0, 0)
    spin(
        "Flange",
        p,
        [
            (-0.013, 0),
            (-0.013, 0.133),
            (-0.008, 0.144),
            (0.011, 0.144),
            (0.014, 0.133),
            (0.014, 0),
        ],
        alloy,
        41,
        axle,
    )
    band("Rim", p, 0.14, 0.14, 0.006, brass, axle)
    band("Emboss", p + 0.015 * s * (yaw @ X), 0.106, 0.106, 0.004, brass, axle)
    for i in range(9):
        spot(
            block(0.11 * s, 0.089 * sin(i * tau / 9), 0.089 * cos(i * tau / 9)),
            0.009,
            brass,
        )

    def arm(t):
        return block(
            s * (0.112 - 0.114 * t**5), 0.009 * cos(t * pi), -0.043 + 0.319 * t
        )

    b.tube("Bail", arm, lambda t: 0.022 + 0.009 * cos(5 * t), alloy, 27)
    for i in range(4):
        spot(arm(i / 5) + yaw @ X * (s * 0.022), 0.0064, brass)
spin(
    "Pin",
    origin,
    [(-0.152, 0), (-0.141, 0.033), (0.14, 0.033), (0.153, 0)],
    brass,
    21,
    axle,
)
band("Eye", block(0, 0, 0.342), 0.066, 0.064, 0.017, alloy, axle)
band("Eye inner", block(0, 0, 0.342), 0.053, 0.051, 0.0062, brass, axle)
b.bone = "Sheave"
spin("Drum", origin, [(-0.078, 0.127), (0.078, 0.127)], umber, 41, axle)
for i in range(5):
    p = block(0.032 * (i - 2), 0, 0)
    band("Coated line", p, 0.132, 0.132, 0.018, wax if i % 2 else brass, axle)
for i in range(31):
    a = i * 2.396
    p = block(0.063 * sin(7 * a), -0.148 * cos(a), 0.148 * sin(a))
    globe(
        "Wax clot", p, (0.013, 0.009, 0.021), wax if i % 6 else drip, 9, yaw @ Q(X, -a)
    )
b.bone = "Block"
for j in range(5):
    p = block(0.031 * (j - 2), -0.037, -0.134)
    l = 0.047 + 0.089 * sin(j * 4) ** 2
    b.tube(
        "Soft drip",
        lambda t: p + V((0.002 * sin(t * 4), 0, -l * t)),
        lambda t: 0.004 + 0.01 * (1 - t) ** 4,
        wax,
        12,
    )
    globe("Bead", p - Z * l, (0.006, 0.006, 0.011), drip, 9)
# Shape both hands in the oblique coordinate system of the wax drum.
# Local x follows the axle. Radial clearance stays independent of the
# wheel spin and the pinched cloth along the sleeve.

dry = material("Work creases", (0.159, 0.071, 0.037))
nail = material("Waxed nail", (0.404, 0.203, 0.128))


def sample(nodes, t):
    u = t * (len(nodes) - 1)
    j = min(len(nodes) - 2, max(0, int(u)))
    a, d, e, f = [nodes[min(len(nodes) - 1, max(0, i))] for i in range(j - 1, j + 3)]
    u -= j
    return d + 0.5 * u * (
        e - a + u * (2 * a - 5 * d + 4 * e - f + u * (3 * (d - e) + f - a))
    )


def touch(name, path, width, mat=flesh, steps=17):
    b.tube(name, lambda t: sample(path, t), lambda t: sample(width, t), mat, steps)


def crease(path, r=0.0011, mat=dry):
    touch("Flexure", path, [0.00015, r, 0.00012], mat, 9)


def digit(nodes, normal, width, stain=False):
    # Knuckles are fuller than the midshaft.
    radii = [width * x for x in (0.061, 1.161, 0.926, 1.017, 0.856, 0.934, 0.776)]
    touch("Phalanges", nodes, radii, flesh, 26)
    globe("Pulp", nodes[-1], (0.863 * width,) * 3, flesh, 13)
    tip = sample(nodes, 0.962)
    ahead = (nodes[-1] - nodes[-2]).normalized()
    across = ahead.cross(normal).normalized()
    top = across.cross(ahead)

    def plate(u, v):
        s = 2 * u - 1
        k = 0.581 * width * s * (0.831 + 0.169 * sin(pi * v))
        return (
            tip
            + across * k
            + ahead * ((v - 0.5) * 0.99 - 0.119 * s * s) * width
            + top * width * (0.828 - 0.213 * s * s + 0.074 * sin(pi * v))
        )

    b.grid("Nail", plate, 8, 7, nail)

    if stain:
        crease([plate(i / 6, 0.755 + 0.105 * cos(i)) for i in range(7)], 0.0016, wax)
        globe("Wax under nail", plate(0.772, 0.617), (0.0023, 0.0022, 0.0025), drip, 8)


def palm(name, rows):
    def section(u, v):
        a = tau * u
        x, y, z, w, h, r = [sample(vals, v) for vals in zip(*rows)]
        # The little-finger edge rolls inward into a cupped grip.
        return block(
            x + w * cos(a),
            y + r * cos(a),
            z + h * sin(a) + 0.004 * cos(2 * a) * sin(pi * v),
        )

    b.grid(name, section, 35, 25, flesh)


b.bone = "Hand.1"
palm(
    "Bracing palm",
    [
        (0.127, 0.098, -0.086, 0.022, 0.029, 0),
        (0.132, 0.072, -0.087, 0.036, 0.037, 0),
        (0.144, 0.036, -0.082, 0.032, 0.04, 0.006),
        (0.148, -0.018, -0.079, 0.029, 0.049, 0.008),
        (0.145, -0.061, -0.078, 0.025, 0.045, 0.005),
        (0.143, -0.082, -0.081, 0.013, 0.037, 0.001),
        (0.144, -0.088, -0.082, 0.003, 0.024, 0),
    ],
)
globe("Thenar", block(0.148, -0.025, -0.048), (0.024, 0.041, 0.028), flesh, 19, yaw)
for j in range(4):
    a = 0.344 + 0.196 * j
    z = -0.047 - 0.0214 * j
    length = (0.057, 0.048, 0.051, 0.075)[j]

    def grip(x, r, b):
        return block(x, -r * cos(b), -r * sin(b))

    digit(
        [
            block(0.144, -0.046, z),
            block(0.148, -0.078 + 0.006 * j, z + 0.003),
            block(0.143, -0.119 + 0.011 * j, z),
            grip(0.129, 0.162, a - 0.027),
            grip(0.105, 0.167, a - 0.042),
            grip(length + 0.019, 0.166, a - 0.038),
            grip(length, 0.16, a - 0.033),
        ],
        yaw @ V((0, -cos(a), -sin(a))),
        (0.012, 0.0123, 0.0117, 0.0105)[j],
    )
digit(
    [
        block(0.149, 0.004, -0.065),
        block(0.156, -0.036, -0.042),
        block(0.156, -0.063, -0.019),
        block(0.147, -0.072, 0.001),
        block(0.136, -0.067, 0.017),
        block(0.13, -0.054, 0.025),
        block(0.125, -0.044, 0.029),
    ],
    yaw @ X,
    0.0159,
)
# Bone Knuckle rocks over the near flange. Its tendons disappear into
# the wrist pad before the free fingers turn out on the backswing.
b.bone = "Hand.-1"
path = [
    points["Hand.-1"] + yaw @ V((-0.023, 0.004, -0.009)),
    points["Hand.-1"],
    block(-0.145, -0.153, 0.069),
    block(-0.125, -0.162, 0.077),
]
touch("Heel of hand", path, [0.028, 0.036, 0.031, 0.028])


def free_palm(u, v):
    a = tau * u
    radius = sample([0.031, 0.034, 0.029, 0.024, 0.018, 0.006], v)
    h = sample([0.026, 0.035, 0.042, 0.043, 0.039, 0.027], v)
    return block(
        -0.18 + 0.096 * v,
        -0.141 - 0.016 * sin(pi * 0.613 * v) + radius * cos(a),
        0.049 + 0.029 * sin(v * 1.916) + h * sin(a) + 0.005 * v * cos(2 * a),
    )


b.grid("Free palm", free_palm, 36, 22, flesh)
globe("Thenar", block(-0.113, -0.153, 0.048), (0.038, 0.017, 0.022), flesh, 17, yaw)
digit(
    [
        block(-0.134, -0.156, 0.057),
        block(-0.116, -0.154, 0.044),
        block(-0.107, -0.155, 0.026),
        block(-0.096, -0.16, 0.018),
        block(-0.083, -0.162, 0.013),
        block(-0.069, -0.16, 0.012),
        block(-0.056, -0.156, 0.015),
    ],
    yaw @ V((0, -0.64, -0.76)),
    0.0139,
    True,
)
b.bone = "Knuckle"
for j in range(4):
    x = (-0.018, -0.007, -0.018, -0.038)[j]
    z = 0.105 - 0.0189 * j
    y = (-0.129, -0.141, -0.149, -0.155)[j]
    path = [
        block(-0.128 - 0.004 * j, -0.154, 0.074 + 0.622 * (z - 0.074)),
        block(-0.101 - 0.003 * j, -0.166, z + 0.003),
        block(-0.082, -0.167, z + 0.009),
        block(x - 0.04, -0.163, z + 0.009),
        block(x - 0.022, -0.159, z + 0.005),
        block(x - 0.007, (y - 0.156) / 2, z),
        block(x, y, z - 0.006),
    ]
    path = [
        p
        + yaw
        @ Y
        * (0.0059 * min(1, max(0, ((yaw.inverted() @ (p - origin)).x + 0.09) / 0.05)))
        for p in path
    ]
    digit(
        path, yaw @ V((0.28, -0.904, 0.334)), (0.0119, 0.0122, 0.0116, 0.0104)[j], j < 3
    )
for j in range(11):
    b.bone = f"Wax.{j}"
    p = points[b.bone]
    r = 0.043 if not j else rng.uniform(0.018, 0.034)
    globe("Amber drop", p, (r, r * 1.51, r), wax, 15)
    for i in range(3):
        globe(
            "Glint",
            p + V((r * 0.37 * sin(i * 3), r * (1.31 + i * 1.3), r * 0.31 * cos(i * 2))),
            (r * 0.35, r * 0.71, r * 0.36),
            drip,
            9,
        )
    globe(
        "Specular",
        p + V((-0.37 * r, -0.43 * r, 0.841 * r)),
        (0.184 * r, 0.73 * r, 0.142 * r),
        drip,
        11,
    )
# Unite the moving skin of each forearm, palm and digits before weighting.
# Bracelets and tubular joint lines cannot bridge the moving wrist cleanly.
# Use a closed voxel skin, then feather the original rig across the wrist
# and the knuckles. Nail plates and grains of amber retain their sharp edges.
import bmesh


def unite_skin(s):
    chain = [f"Forearm.{s}", f"Hand.{s}"]
    if s < 0:
        chain.append("Knuckle")
    current = [
        o
        for o in bpy.context.scene.objects
        if o.type == "MESH"
        and len(o.vertex_groups) == 1
        and o.vertex_groups[0].name in chain
        and (
            o.active_material == flesh
            or o.name == "Forearm"
            or o.name.startswith("Forearm.")
        )
    ]
    bpy.ops.object.select_all(action="DESELECT")
    for o in current:
        o.select_set(True)
    skin = next(o for o in current if o.name.startswith("Forearm"))
    bpy.context.view_layer.objects.active = skin
    bpy.ops.object.join()
    bm = bmesh.new()
    bm.from_mesh(skin.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.00001)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(skin.data)
    bm.free()
    skin.vertex_groups.clear()
    skin.data.materials.clear()
    skin.data.materials.append(front)
    skin.data.remesh_voxel_size = 0.00261
    skin.data.use_remesh_preserve_volume = True
    bpy.ops.object.voxel_remesh()
    m = bmesh.new()
    m.from_mesh(skin.data)
    for _ in range(4):
        bmesh.ops.smooth_vert(
            m,
            verts=list(m.verts),
            factor=0.591,
            use_axis_x=True,
            use_axis_y=True,
            use_axis_z=True,
        )
    m.to_mesh(skin.data)
    m.free()
    collapse = skin.modifiers.new("Skin topology", "DECIMATE")
    collapse.ratio = 0.623
    bpy.ops.object.modifier_move_to_index(modifier=collapse.name, index=0)
    bpy.ops.object.modifier_apply(modifier=collapse.name)
    for f in skin.data.polygons:
        f.use_smooth = True
    if not skin.find_armature():
        skin.modifiers.new("Follow wrist", "ARMATURE").object = rig
    fore, wrist = [points[k] for k in chain[:2]]
    axis = (wrist - fore).normalized()
    groups = [skin.vertex_groups.new(name=n) for n in chain]
    painted = []
    for v in skin.data.vertices:
        d = v.co - wrist
        z = d.dot(axis)
        x, y, h = yaw.inverted() @ (v.co - origin)
        bend = ramp(z, -0.039, 0.032)
        distal = ramp(x, -0.144, -0.083) * ramp(h, 0.025, 0.035) if s < 0 else 0
        for g, w in zip(groups, (1 - bend, bend * (1 - distal), bend * distal)):
            if w > 0.000001:
                g.add([v.index], w, "REPLACE")
        # Paint along the forearm into a quiet patch of sunlit skin. Keep
        # the tone continuous as the hands clear the turning drum.
        t = ramp(z, -0.287, 0.006)
        u = 269 + 69 * t
        vcol = (
            205
            - 24 * t
            + (1 - t) * d.dot(axis.cross(Z)) * 114
            + 1.9 * sin(x * 56) * sin(h * 72)
        )
        vcol -= 4.05 * exp(-(((u - 326.4) / 4.2) ** 2))
        painted.append((u / 627, 1 - vcol / 627))
    while len(skin.data.uv_layers):
        skin.data.uv_layers.remove(skin.data.uv_layers[0])
    uv(skin, lambda i: painted[i])
    skin.name = "Waxer's hands " + str(s)
    # Project the old spiral rope scars onto the unified forearm.
    from mathutils.bvhtree import BVHTree

    skin.data.update()
    tree = BVHTree.FromPolygons(
        [v.co for v in skin.data.vertices], [f.vertices for f in skin.data.polygons]
    )
    b.bone = chain[0]
    orientation = Z.rotation_difference(axis)
    for i in range(4):

        def spiral(t):
            a = tau * t * 1.53 + i * 1.67
            radial = orientation @ V((sin(a), cos(a), 0))
            p = fore.lerp(wrist, 0.338 + 0.398 * t)
            hit, _, _, _ = tree.ray_cast(p, radial, 0.091)
            return hit - radial * 0.00054

        b.tube("Rope mark", spiral, lambda t: 0.00156 * sin(pi * t), umber, 39)


for side in (-1, 1):
    unite_skin(side)

# The skirt folds and woven ties include blended weights. Consolidate both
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


counts = dict(Idle=94, Move=36, Attack=62, Hit=18, Victory=74, Yield=56)
flight = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    warm = beat("Idle", 0.061, 0.217, 0.369, 0.572)
    trace = beat("Idle", 0.351, 0.681, 0.779, 0.964)
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 62, b / 62, c / 62, d / 62)

    load = wind(0, 8, 10, 17)
    windup = wind(9, 18, 20, 26)
    flip = wind(19, 27, 29, 37)
    push = wind(26, 34, 36, 43)
    check = wind(35, 44, 46, 54)
    dab = wind(46, 53, 55, 62)
    hit = beat("Hit", 0, 0.149, 0.204, 0.556)
    wrap = beat("Hit", 0.157, 0.427, 0.553, 0.99)
    inspect = beat("Victory", 0.048, 0.207, 0.316, 0.512)
    lift = beat("Victory", 0.268, 0.546, 0.657, 0.832)
    rest_coat = beat("Victory", 0.643, 0.917)
    choke = beat("Yield", 0, 0.176, 0.219, 0.547)
    sink = beat("Yield", 0.132, 0.639)
    clutch = beat("Yield", 0.381, 0.894)
    shift = V(
        (
            0.051 * step
            - 0.061 * warm
            + 0.048 * trace
            - 0.056 * load
            + 0.131 * windup
            - 0.086 * flip
            - 0.09 * push
            + 0.111 * check
            - 0.046 * dab
            + 0.092 * hit
            - 0.091 * wrap
            - 0.064 * inspect
            + 0.113 * lift
            - 0.041 * rest_coat
            + 0.078 * choke
            + 0.141 * sink,
            0.024 * warm
            - 0.048 * trace
            - 0.071 * load
            + 0.076 * windup
            - 0.143 * flip
            - 0.114 * push
            + 0.089 * check
            - 0.047 * dab
            + 0.081 * hit
            - 0.039 * wrap
            - 0.113 * inspect
            + 0.047 * lift
            + 0.057 * choke
            - 0.109 * clutch,
            0.008 * rest
            - 0.033 * step**2
            - 0.024 * warm
            - 0.039 * trace
            - 0.119 * load
            - 0.078 * windup
            - 0.119 * flip
            - 0.068 * push
            - 0.086 * check
            - 0.036 * dab
            - 0.051 * hit
            - 0.103 * wrap
            - 0.153 * inspect
            - 0.016 * lift
            - 0.029 * rest_coat
            - 0.054 * choke
            - 0.266 * sink,
        )
    )
    key("Root", Q(), shift)
    bend = (
        0.018 * rest
        + 0.069 * step**2
        - 0.073 * warm
        + 0.181 * trace
        + 0.224 * load
        - 0.131 * windup
        + 0.21 * flip
        + 0.159 * push
        - 0.114 * check
        + 0.171 * dab
        - 0.222 * hit
        + 0.247 * wrap
        + 0.306 * inspect
        - 0.136 * lift
        + 0.096 * rest_coat
        - 0.219 * choke
        + 0.236 * sink
        + 0.298 * clutch
    )
    twist = (
        -0.157 * step
        - 0.197 * warm
        + 0.269 * trace
        - 0.21 * load
        + 0.492 * windup
        - 0.389 * flip
        - 0.291 * push
        + 0.37 * check
        - 0.213 * dab
        + 0.351 * hit
        - 0.191 * wrap
        - 0.296 * inspect
        + 0.416 * lift
        - 0.24 * rest_coat
        + 0.18 * choke
        - 0.192 * clutch
    )
    spine = (
        Q(X, bend)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.07 * step
            - 0.084 * warm
            + 0.116 * trace
            - 0.117 * load
            + 0.163 * windup
            - 0.107 * flip
            - 0.098 * push
            + 0.132 * check
            + 0.173 * hit
            - 0.152 * wrap
            - 0.134 * inspect
            + 0.158 * lift
            + 0.147 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.129 * step
            - 0.389 * warm
            - 0.272 * trace
            + 0.081 * load
            - 0.473 * windup
            + 0.112 * flip
            + 0.177 * push
            - 0.439 * check
            - 0.207 * dab
            - 0.316 * hit
            + 0.136 * wrap
            - 0.152 * inspect
            + 0.191 * lift
            - 0.368 * rest_coat
            - 0.241 * choke
            + 0.172 * sink,
        )
        @ Q(
            X,
            0.041 * rest
            - 0.067 * step
            - 0.116 * warm
            + 0.334 * trace
            + 0.346 * load
            + 0.126 * windup
            - 0.159 * flip
            - 0.061 * push
            + 0.206 * check
            + 0.26 * dab
            - 0.203 * hit
            + 0.247 * wrap
            + 0.242 * inspect
            - 0.263 * lift
            + 0.129 * rest_coat
            - 0.217 * choke
            + 0.308 * sink
            + 0.133 * clutch,
        )
        @ Q(
            Y,
            -0.118 * warm
            + 0.117 * trace
            - 0.17 * load
            - 0.126 * windup
            + 0.183 * flip
            - 0.111 * check
            + 0.218 * hit
            - 0.113 * inspect
            + 0.213 * lift
            - 0.169 * sink,
        ),
    )
    key(
        "Locks",
        Q(
            X,
            0.071 * rest
            + 0.147 * step
            - 0.132 * warm
            + 0.146 * trace
            + 0.153 * load
            - 0.172 * windup
            + 0.214 * flip
            - 0.239 * check
            + 0.276 * hit
            - 0.19 * lift
            + 0.158 * clutch,
        ),
    )
    key(
        "Pouch",
        Q(
            X,
            0.179 * step
            + 0.103 * warm
            - 0.142 * load
            + 0.161 * windup
            - 0.216 * flip
            + 0.187 * check
            + 0.191 * hit
            - 0.229 * inspect
            + 0.146 * lift
            - 0.201 * sink,
        ),
    )
    key(
        "Rag",
        Q(
            X,
            -0.224 * step
            - 0.143 * trace
            - 0.197 * load
            - 0.254 * flip
            - 0.112 * dab
            + 0.189 * hit
            - 0.209 * wrap
            - 0.223 * inspect
            - 0.383 * sink,
        )
        @ Q(
            Y,
            0.153 * step
            + 0.279 * windup
            - 0.231 * flip
            + 0.149 * check
            - 0.189 * wrap
            + 0.271 * lift
            + 0.166 * clutch,
        ),
    )
    key(
        "Tie",
        Q(
            X,
            0.234 * step
            + 0.136 * trace
            + 0.218 * load
            + 0.317 * flip
            + 0.207 * wrap
            + 0.179 * inspect
            + 0.414 * sink,
        )
        @ Q(
            Y,
            -0.157 * step
            + 0.318 * windup
            - 0.283 * push
            + 0.129 * check
            + 0.203 * hit
            - 0.176 * lift,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.141 * step)
            + Z * (0.093 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.312 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.178 * step
                - 0.106 * load
                - 0.119 * flip
                - 0.113 * wrap
                - 0.118 * inspect
                - 0.178 * sink,
            )
            @ Q(Y, -s * (0.113 * windup + 0.081 * flip + 0.117 * check + 0.151 * sink)),
            Z * max(0, -shift.z - 0.021) * 0.69,
        )
    center = origin + V(
        (
            0.016 * rest + 0.046 * step,
            -0.019 * rest - 0.083 * step,
            0.014 * rest + 0.024 * step**2,
        )
    )
    for w, o in [
        (warm, (0.071, -0.352, 1.208)),
        (trace, (0.208, -0.531, 1.257)),
        (load, (0.067, -0.527, 1.024)),
        (windup, (0.482, -0.316, 1.419)),
        (flip, (0.072, -0.771, 1.227)),
        (push, (-0.049, -0.801, 1.167)),
        (check, (0.352, -0.413, 1.131)),
        (dab, (0.113, -0.484, 1.087)),
        (hit, (0.451, -0.354, 1.351)),
        (wrap, (-0.039, -0.517, 1.209)),
        (inspect, (0.052, -0.602, 1.012)),
        (lift, (0.471, -0.343, 1.72)),
        (rest_coat, (0.141, -0.361, 1.172)),
        (choke, (0.391, -0.281, 1.313)),
        (sink, (0.382, -0.432, 0.861)),
        (clutch, (0.074, -0.556, 0.697)),
    ]:
        center = center.lerp(V(o), w)
    q = (
        Q(
            Z,
            -0.161 * step
            - 0.113 * warm
            + 0.283 * trace
            + 0.137 * load
            + 0.51 * windup
            - 0.142 * flip
            + 0.107 * push
            + 0.339 * check
            - 0.221 * dab
            + 0.146 * hit
            - 0.289 * wrap
            + 0.193 * inspect
            + 0.447 * lift
            - 0.164 * clutch,
        )
        @ Q(
            X,
            0.067 * rest
            + 0.106 * step
            - 0.108 * warm
            + 0.21 * trace
            + 0.321 * load
            - 0.541 * windup
            + 0.404 * flip
            + 0.714 * push
            + 0.29 * check
            + 0.137 * dab
            - 0.369 * hit
            + 0.116 * wrap
            + 0.481 * inspect
            - 0.182 * lift
            - 0.078 * rest_coat
            - 0.21 * choke
            + 0.49 * sink
            + 0.246 * clutch,
        )
        @ Q(
            Y,
            0.07 * rest
            - 0.178 * warm
            + 0.171 * trace
            - 0.219 * load
            + 0.186 * windup
            - 0.17 * flip
            - 0.287 * push
            + 0.39 * check
            - 0.191 * dab
            + 0.217 * hit
            - 0.341 * wrap
            - 0.123 * inspect
            + 0.172 * lift
            + 0.114 * rest_coat
            + 0.161 * sink,
        )
    )

    def hand(s, mat, target, mount):
        k = f".{s}"
        a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
        shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
        offset = mat @ (h - points[mount])
        delta = target + offset - shoulder
        limit = (c - a).length + (h - c).length - 0.007
        if delta.length > limit:
            target -= delta.normalized() * (delta.length - limit)
        local = points["Spine"] + spine.inverted() @ (
            target + offset - points["Spine"] - shift
        )
        reach(
            key,
            ["Arm" + k, "Forearm" + k, "Hand" + k],
            local,
            V((s * 0.817, 0.174, -1)),
            spine.inverted() @ mat,
        )

    hand(1, q, center, "Block")
    key("Block")
    phase = (
        0.117 * rest
        + 0.237 * step
        - 0.278 * warm
        + 0.387 * trace
        + 0.47 * load
        - 0.741 * windup
        + 1.056 * flip
        + 0.741 * push
        - 0.347 * check
        + 0.297 * dab
        + 0.238 * hit
        - 0.277 * wrap
        + 0.331 * inspect
        - 0.274 * lift
        + 0.411 * clutch
    )
    palm = center + q @ (
        points["Knuckle"]
        - origin
        + V((-0.011 * sin(phase), -0.019 * sin(phase), -0.116 * phase))
    )
    for w, o in [
        (warm, (-0.19, -0.271, 1.263)),
        (flip, (-0.653, -0.293, 1.134)),
        (push, (-0.571, -0.162, 1.023)),
        (check, (-0.246, -0.428, 1.114)),
        (hit, (-0.544, -0.291, 1.376)),
        (lift, (-0.437, -0.388, 1.464)),
        (rest_coat, (-0.081, -0.287, 1.317)),
        (choke, (-0.402, -0.306, 1.262)),
    ]:
        palm = palm.lerp(V(o), w)
    palmRot = q @ Q(
        Y,
        0.391 * phase
        - 0.519 * warm
        + 0.697 * flip
        + 0.811 * push
        + 0.267 * hit
        - 1.148 * lift
        - 0.727 * rest_coat
        + 0.228 * clutch,
    )
    hand(-1, palmRot, palm, "Knuckle")
    key("Knuckle", Q(Y, 0.161 * phase + 0.371 * flip - 0.266 * lift - 0.236 * clutch))
    spin = (
        phase
        - tau * 3 * beat("Attack", 19 / 62, 49 / 62)
        - tau * beat("Victory", 0.233, 0.69)
    )
    key("Sheave", yaw @ Q(X, spin) @ yaw.inverted())
    for i in range(11):
        k = f"Wax.{i}"
        start = 27 + i % 4
        if name == "Attack" and frame == start:
            flight[i] = center + q @ yaw @ V((0.048 * sin(i * 3), -0.137, 0.067))
        u = min(1, max(0, (frame - start) / 8))
        late = max(0, frame - start - 8)
        target = V((0, -1.59, 1.16))
        if i:
            target += V(
                (0.231 * sin(i * 2.41), 0.104 * sin(i * 3.7), 0.219 * cos(i * 2.41))
            )
        pos = flight.get(i, center).lerp(target, u) + V(
            (0, -0.063 * late, (0.121 + 0.008 * i) * sin(u * pi) - 0.014 * late**2)
        )
        pos.z = max(0.027, pos.z)
        active = wind(start - 1, start, start + 17, start + 20)
        size = wind(start, start + 2, start + 11, start + 16)
        key(
            k,
            Q(X, active * (0.381 * cos(u * pi) + 0.019 * late)),
            active * (pos - shift - points[k]),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, size)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
