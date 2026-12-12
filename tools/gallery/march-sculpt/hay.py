"""Romi Hay, wayhouse sheet dyer of the Graven Road. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Romi Hay"]
# The studio scan fused the belt and arms into the draped chest.
# Retain the rig and recover her asymmetry from the measured facial points.
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)

bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name.startswith(
        ("Rear drape", "Thumb.", "Index.", "Middle.", "Ring.", "Little.", "Implement")
    ):
        bones.remove(bone)


def joint(name, pos, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.head = V(pos)
    bone.tail = bone.head + 0.071 * Z
    bone.parent = bones[parent] if parent else None


pivot = V((0, -0.049, 1.633))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.523), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.189, -0.022, 1.391), "Spine")
    joint(
        "Forearm" + k,
        (-0.376, -0.064, 1.153) if s < 0 else (0.389, -0.123, 1.192),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.479, -0.246, 0.946) if s < 0 else (0.543, -0.301, 1.119),
        "Forearm" + k,
    )
joint("Bail", (-0.498, -0.263, 0.9), "Hand.-1")
joint("Bucket", (-0.498, -0.263, 0.9), "Bail")
joint("Rack", (0.601, -0.358, 1.082), "Hand.1")
joint("Frame", (0.601, -0.358, 1.082), "Rack")
joint("Sheets", (0.601, -0.358, 1.082), "Rack")
joint("Pouch", (-0.211, -0.092, 1.033), "Root")
joint("Scissors", (0.071, -0.182, 1.021), "Root")
joint("Tresses", (0, 0.053, 1.642), "Head")
joint("Locks", (0.062, -0.083, 1.681), "Head")
turn = Q(Z, 0.214) @ Q(X, -0.187) @ Q(Y, -0.181)
for i in range(9):
    joint(f"Dye.{i}", (0, 0, 0.944), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(192)
front = paint("Wayhouse sheet dyer", folder / "march-concepts/romi_hay.webp")
back = paint("Graven Road", folder / "march-back-paintings/romi_hay-rear.webp")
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
        lambda u, v: (323 + s * 52 + 11 * sin(tau * u), 588 - v * 47),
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
        32,
        21,
        front,
        lambda u, v: (259 + 9 * sin(6 * u), 553 - 36 * v),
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
        28,
        17,
        front,
        lambda u, v: (322 + 17 * sin(u * 6), 428 + 36 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k

    # Layers of frayed linen flare beneath a split belt.
    def flap(u, v):
        a = s * (0.108 + 0.093 * v + (u if s > 0 else 1 - u) * 3.06 - 0.061 * v)
        w = (
            0.225
            + 0.143 * v
            + 0.013 * cos(18 * a - 4 * v)
            + 0.009 * sin(a * 31 + 3 * v)
        )
        z = 1.069 - v * (
            0.799
            + 0.017 * sin(3 * a)
            + 0.04 * cos(4 * a)
            + 0.008 * sin(25 * a)
            + 0.004 * cos(48 * a)
        )
        return V((w * sin(a), -0.86 * w * cos(a), z))

    obj = cloth(
        "Linen skirt",
        flap,
        37,
        13,
        back,
        lambda u, v: (328 + 31 * sin(u * 8), 331 + 151 * v),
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
        "Belt", Z * (1.033 + 0.017 * j), 0.21, 0.187, 0.021, umber if not j else leather
    )
for s in (-1, 1):
    b.tube(
        "Crossed belt",
        lambda t: V(
            (
                s * 0.211 * sin(pi * (t - 0.5)),
                -0.192 * sin(pi * t),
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
        (1.35, 0.081, 0.074, 0),
        (1.422, 0.067, 0.063, -0.011),
        (1.457, 0.061, 0.059, -0.017),
        (1.492, 0.056, 0.057, -0.023),
        (1.522, 0.058, 0.06, -0.036),
        (1.607, 0.069, 0.074, -0.041),
        (1.633, 0.067, 0.071, -0.033),
    ],
    front,
    lambda u, v: (326 + 5 * sin(6 * u), 101 - 22 * v),
)


def shirt(u, v):
    a = u * tau
    w = (
        0.165
        + 0.044 * sin(pi * v * 0.98)
        - 0.106 * v**8
        + 0.012 * sin(16 * a + 3 * v)
        + 0.007 * sin(27 * a - 8 * v)
    )
    return V((w * sin(a), -0.829 * w * cos(a), 1.001 + 0.468 * v))


cloth(
    "Ruffled shirt",
    shirt,
    49,
    21,
    front,
    lambda u, v: (342 + 12 * sin(tau * u), 187 - 47 * v),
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
            0.081
            + 0.023 * sin(v * 2.367)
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
        38,
        17,
        front,
        lambda u, v: (283 + 11 * sin(7 * u), 131 + 38 * v),
    )
    globe("Elbow", c, (0.072, 0.074, 0.076), flesh)
    globe("Shoulder", a, (0.058, 0.057, 0.056), leather)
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
        lambda u, v: (258 - 11 * v, 215 + 55 * v + 6 * sin(6 * u)),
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
        36,
        15,
        front,
        lambda u, v: (264 + 9 * cos(6 * u), 174 + 24 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.084 * edge), v),
            43,
            3,
            front,
            lambda u, v: (251 + 15 * u, 172 + 19 * v),
        )
    b.tube("Inner seam", lambda t: cuff(t, 0.01), lambda t: 0.014, umber, 47)
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, linen, 52)
    globe("Wrist", wrist, (0.035, 0.036, 0.036), flesh, 15)
    for i in (-1, 1):
        b.tube(
            "Wrist tendon",
            lambda t: c.lerp(wrist, t) + q @ V((i * 0.012, -0.042 + 0.017 * t, 0)),
            lambda t: 0.0027 * sin(t * pi),
            flesh,
            15,
        )
b.bone = "Spine"
indigo = material("Fresh indigo", (0.017, 0.024, 0.079))
washed = material("Old indigo", (0.063, 0.079, 0.14))
night = material("Wet patches", (0.006, 0.009, 0.034))
night.roughness = 0.196
# The dog-eared overskirt has three different pieces of old sheet
# blue at the cut edge, rusty on the old repairs.
for s in (-1, 1):
    b.bone = f"Apron.{s}"

    def skirt(u, v):
        a = s * ((u if s > 0 else 1 - u) * 3.247 - 0.071)
        r = (
            0.236
            + 0.181 * v
            + 0.018 * sin(13 * a + 3 * v)
            + 0.013 * cos(28 * a - 6 * v)
        )
        return V(
            (
                r * sin(a),
                -0.851 * r * cos(a),
                1.036
                - v
                * (
                    0.718
                    + 0.066 * cos(3 * a)
                    + 0.043 * sin(5 * a)
                    + 0.008 * cos(41 * a)
                ),
            )
        )

    def weighted(obj):
        g = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.509) * 2.43))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")

    weighted(
        cloth(
            "Skirt",
            skirt,
            59,
            19,
            back,
            lambda u, v: (292 + 36 * cos(18 * u), 393 + 96 * v),
        )
    )
    for j in range(2):

        def panel(u, v):
            a = s * (
                (u if s > 0 else 1 - u) * (1.877 - 0.623 * j)
                + j * 1.807
                + 0.434 * v
                + 0.066
            )
            r = (
                0.266
                + 0.211 * v
                + 0.024 * cos(19 * a - 8 * v)
                + 0.011 * sin(31 * a + 3 * v)
            )
            return V(
                (
                    r * sin(a),
                    -0.809 * r * cos(a),
                    1.047
                    - (0.378 + 0.23 * u + 0.033 * cos(16 * u) + 0.016 * sin(32 * u))
                    * v,
                )
            )

        weighted(
            cloth(
                "Lappet",
                panel,
                37,
                17,
                front,
                lambda u, v: (363 + 16 * sin(15 * u), 314 + 117 * v),
            )
        )
        b.tube("Selvage", lambda t: panel(t, 0.971), lambda t: 0.0035, washed, 46)
        for i in range(14):
            p = panel(i / 14, 1)
            line(p, p - Z * rng.uniform(0.011, 0.044), 0.0019, umber)
    b.bone = f"Arm.{s}"

    def gather(u, v):
        a = tau * u
        t = pi * (v - 0.5)
        w = (0.096 + 0.009 * cos(9 * a + v * 4)) * cos(t)
        return points[b.bone] + V((w * sin(a), -w * cos(a), 0.081 * sin(t)))

    cloth(
        "Sleeve cap",
        gather,
        37,
        13,
        front,
        lambda u, v: (288 + 9 * sin(12 * u), 148 - 21 * v),
    )
    b.bone = f"Forearm.{s}"
    a = points[b.bone]
    d = points[f"Hand.{s}"] - a
    q = Z.rotation_difference(d.normalized())
    for j in range(22):
        t = rng.uniform(0.31, 0.993)
        r = 0.048 - 0.016 * t
        theta = 2.399 * j
        p = a + d * t + q @ V((r * sin(theta), -r * cos(theta), 0))
        globe(
            "Stain",
            p,
            (0.005, 0.004, 0.012 if j % 3 else 0.024),
            indigo if j % 3 else night,
            8,
            q,
        )
    for j in range(3):
        band(
            "Wet cuff",
            a + d * (0.245 + 0.033 * j),
            0.077,
            0.073,
            0.009,
            indigo if j % 2 == 0 else washed,
            q,
        )
b.bone = "Spine"


def stays(u, v):
    a = tau * u
    r = 0.17 + 0.063 * sin(v * pi * 0.91) - 0.029 * v**7 + 0.006 * cos(17 * a + 4 * v)
    return V(
        (
            r * sin(a),
            -0.873 * r * cos(a),
            1.019 + v * (0.271 + 0.048 * cos(2 * a) + 0.014 * sin(7 * a)),
        )
    )


cloth(
    "Dyed hemp", stays, 58, 21, front, lambda u, v: (352 + 8 * cos(9 * u), 192 - 42 * v)
)
b.tube("Trim", lambda t: stays(t, 1), lambda t: 0.008, leather, 57)
for s in (-1, 1):

    def brace(u, v):
        return V(
            (
                s * (0.091 + 0.047 * sin(pi * v) + 0.016 * v) + 0.049 * (u - 0.5),
                -0.156 + 0.304 * v,
                1.21 + 0.203 * sin(pi * v) ** 0.698 + 0.048 * v,
            )
        )

    cloth("Brace", brace, 9, 41, back, lambda u, v: (293 + 8 * u, 136 + 39 * v))
    for edge in (0, 1):
        b.tube(
            "Brace binding",
            lambda t: brace(edge, min(1, max(0, t))),
            lambda t: 0.0043,
            indigo,
            49,
        )
    for t in (0.064, 0.936):
        p = brace(0.52, t)
        band("Clasp", p, 0.028, 0.017, 0.004, iron, Q(X, pi / 2))
        spot(p, 0.006, brass)
b.bone = "Root"


def cloth_tail(u, v):
    return V(
        (
            0.076 + 0.196 * (u - 0.5) - 0.081 * v,
            -0.216 - 0.141 * v + 0.017 * sin(16 * u + v * 4),
            1.018 - v * (0.561 + 0.043 * cos(9 * u) + 0.011 * sin(34 * u)),
        )
    )


cloth(
    "Patch",
    cloth_tail,
    29,
    21,
    front,
    lambda u, v: (323 + 16 * sin(19 * u), 329 + 64 * v),
)
for j in range(21):
    a = cloth_tail(j / 21, 1)
    line(a, a - Z * rng.uniform(0.013, 0.046), 0.0021, hemp)
b.bone = "Scissors"
p = points[b.bone] + V((0.023, -0.159, -0.147))
for s in (-1, 1):
    a = p + X * s * 0.029
    band("Loop", a, 0.021, 0.031, 0.0036, iron, Q(X, pi / 2))
    line(a - Z * 0.029, p + V((-0.018 * s, 0, -0.163)), 0.004, iron)
    line(a, points[b.bone], 0.005, hemp)
spot(p - Z * 0.109, 0.007, brass)
b.bone = "Pouch"
p = points[b.bone] + V((-0.064, -0.103, -0.181))
profile(
    "Bag",
    p,
    [
        (-0.114, 0, 0, 0),
        (-0.11, 0.067, 0.066, 0),
        (-0.062, 0.109, 0.087, 0),
        (0.026, 0.091, 0.072, 0),
        (0.084, 0.049, 0.041, 0),
        (0.119, 0.043, 0.031, 0),
        (0.131, 0.05, 0.043, 0),
        (0.131, 0, 0, 0),
    ],
    front,
    lambda u, v: (293 + 14 * cos(7 * u), 321 - 52 * v),
)
line(p + Z * 0.112, points[b.bone], 0.017, leather)
band("Drawstring", p + Z * 0.091, 0.048, 0.043, 0.007, hemp)
# A bleached and mended collar overlaps the top edge of the apron.
b.bone = "Spine"


def collar(u, v):
    a = tau * u
    r = 0.068 + 0.071 * v + 0.008 * cos(19 * a - 5 * v)
    return V(
        (
            r * sin(a),
            -0.019 - (r + 0.037 * v) * cos(a),
            1.474 - 0.066 * v - 0.111 * max(0, cos(a)) ** 3 * v + 0.006 * sin(13 * a),
        )
    )


cloth(
    "Calico", collar, 59, 14, front, lambda u, v: (293 + 9 * cos(13 * u), 148 - 27 * v)
)
b.tube("Edge", lambda t: collar(t, 1), lambda t: 0.004, hemp, 62)
for s in (-1, 1):
    a = V((0.086 * s, -0.181, 1.242))
    line(a, a + V((0.013 * s, 0.039, 0.094)), 0.014, indigo)
    band("Button", a, 0.017, 0.018, 0.003, iron, Q(X, pi / 2))
    spot(a, 0.011, brass)
    line(a + Z * 0.032, V((0.131 * s, -0.041, 1.421)), 0.012, washed)
    line(V((0.102 * s, 0.142, 1.231)), V((0.134 * s, 0.039, 1.416)), 0.014, washed)
for j in range(6):
    p = stays(0.027, 0.147 + j * 0.137)
    spot(p, 0.007, brass)
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/romi_hay/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.112
    return local(1.065 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Wayhouse sheet dyer")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Romi Hay", mesh)
bpy.context.collection.objects.link(face)
face.parent = rig
face.vertex_groups.new(name="Head").add(list(range(468)), 1, "REPLACE")
face.modifiers.new("Portrait", "ARMATURE").object = rig
for f in mesh.polygons:
    f.use_smooth = True
# The study is a three-quarter view. Continue the painted, visible
# cheek around the far side instead of projecting background onto it.
from mathutils.kdtree import KDTree

coords = [turn.inverted() @ (v - pivot) for v in vs]
tree = KDTree(len(coords))
for j, c in enumerate(coords):
    if c.x < 0.003:
        tree.insert(c, j)
tree.balance()


def texel(i):
    p = coords[i]
    if p.x > 0.004:
        _, j, _ = tree.find(V((-p.x, p.y, p.z)))
        return lm[j]
    return lm[i]


uv(face, lambda i: (texel(i).x, 1 - texel(i).y))
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    a = (u - 0.5) * pi
    p = vs[rim[round(u * 14)]]
    return p.lerp(local(0.088 * sin(a), 0.021, 0.011 + 0.084 * cos(a)), v) + turn @ V(
        (0.005 * sin(a), -0.008, 0.012 * cos(a))
    ) * sin(v * pi)


def brow_color(u, v):
    a = texel(rim[round(14 * u)])
    return (a.x * 627 * (1 - v) + (331 + 4 * u) * v, a.y * 627 * (1 - v) + 26 * v)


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
    lambda u, v: (331 + 4 * sin(6 * u), 49 - 13 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (332 + 4 * sin(4 * u), 43 + 5 * v)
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
    mesh.vertices[i].co -= turn @ (Y * (0.0084 if i in (33, 133) else 0.0101))
b.eyes(mesh, gaze=0.413, opening=0.00511)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.14, 0.109, 0.097, 1)
chestnut = material("Chestnut", (0.018, 0.011, 0.009))
copper = material("Copper", (0.091, 0.047, 0.028))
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
    r = (0.106 + 0.004 * cos(15 * a + v * 6) + 0.006 * sin(19 * a - 4 * v)) * cos(h)
    return local(
        r * sin(a),
        0.021 - 1.114 * r * cos(a),
        -0.016 + 0.086 * cos(a) * cos(h) + 0.137 * sin(h),
    )


b.grid("Hair", crown, 62, 22, chestnut)
for s in (-1, 1):
    for i in range(21):

        def pin(t):
            a = -0.139 + s * (3.512 * t + 0.047 * sin(t * 22 + i))
            h = 0.031 + 0.931 * i / 21 + 0.081 * sin(t * 9 + i)
            return crown(a / tau, h) + turn @ V(
                (
                    0.009 * sin(13 * t + i) * sin(a) + 0.009 * s,
                    -0.008 * cos(18 * t + i) * cos(a),
                    0.006 * cos(12 * t + i),
                )
            )

        b.tube(
            "Twist",
            pin,
            lambda t: 0.0054 * max(0, sin(pi * t)) ** 0.419 + 0.0006,
            copper if i % 6 == 0 else chestnut,
            22,
        )
b.bone = "Tresses"
p = local(-0.023, 0.133, -0.019)
globe("Knot", p, (0.057, 0.056, 0.047), chestnut, 21)
for j in range(15):
    a = turn @ Q(Y, 1.761 * j) @ Q(X, 0.28 * sin(j))
    band("Swirl", p, 0.059, 0.053, 0.006, copper if j % 4 == 0 else chestnut, a)
for j in range(18):
    a = 2.399 * j
    l = rng.uniform(0.196, 0.384)

    def braid(t):
        return p + V(
            (
                0.018 * cos(a) + 0.012 * sin(33 * t + j),
                0.154 * t + 0.016 * sin(a) + 0.013 * cos(33 * t + j),
                -l * t + 0.021 * cos(16 * t + j),
            )
        )

    b.tube(
        "Ponytail",
        braid,
        lambda t: 0.009 * (1 - 0.831 * t),
        chestnut if j % 4 else copper,
        37,
    )
for s in (-1, 1):

    def ribbon(u, v):
        return p + V(
            (
                0.043 * (u - 0.5) + 0.036 * s * v + 0.013 * sin(19 * v),
                0.173 * v + 0.012 * cos(7 * u + v * 5),
                -0.276 * v + 0.037 * s * u * v,
            )
        )

    cloth(
        "Indigo bow",
        ribbon,
        13,
        22,
        front,
        lambda u, v: (482 + 11 * cos(6 * u), 423 + 49 * v),
    )
    b.tube("Trim", lambda t: ribbon(0, t), lambda t: 0.0027, indigo, 27)
band("Tie", p, 0.041, 0.049, 0.009, indigo, turn @ Q(X, pi / 2))
b.bone = "Locks"
for s in (-1, 1):
    for i in range(14):

        def ringlet(t):
            return local(
                0.088 * s + 0.022 * sin(19 * t + 0.4 * i) + 0.038 * s * t,
                -0.069 + 0.052 * t + 0.023 * cos(17 * t + 0.47 * i),
                0.092 - (0.172 + 0.047 * sin(i)) * t + 0.014 * cos(11 * t + i),
            )

        b.tube(
            "Loose corkscrew",
            ringlet,
            lambda t: 0.0038 * (1 - 0.869 * t),
            copper if i % 5 == 0 else chestnut,
            24,
        )
    for i in range(11):

        def curl(t):
            return local(
                0.011 + s * 0.086 * t + 0.011 * sin(9 * t + i * 0.264),
                -0.098 - 0.014 * sin(pi * t) + 0.006 * sin(i * 3 + t * 11),
                0.092 - 0.037 * t + 0.017 * sin(9 * t + i * 0.261),
            )

        b.tube(
            "Curl",
            curl,
            lambda t: 0.0048 * (1 - 0.844 * t),
            copper if i % 6 == 0 else chestnut,
            19,
        )
b.bone = "Head"
for j in range(5):
    a = vs[123] + turn @ V(
        (-0.003 + 0.006 * cos(j * 4), -0.002, 0.008 * sin(j * 2.331))
    )
    spot(a, 0.0013 + 0.0009 * cos(3 * j), indigo)
b.bone = "Locks"
for s in (-1, 1):
    for i in range(16):

        def curl(t):
            return local(
                0.03 + s * 0.1 * t - 0.031 * t + 0.01 * sin(9 * t + i * 0.168),
                -0.094 + 0.016 * t * t - 0.016 * sin(pi * t) + 0.005 * cos(i),
                0.089 + 0.018 * sin(t * 7 + 1.74 + i * 0.261) - 0.042 * t,
            )

        b.tube(
            "Falling curl",
            curl,
            lambda t: 0.0046 * (1 - 0.87 * t),
            copper if i % 6 == 0 else chestnut,
            19,
        )
for i in range(6):

    def loose(t):
        return local(
            -0.053 - 0.029 * t + 0.009 * sin(14 * t + i * 0.193),
            -0.087 - 0.017 * sin(6 * t) + 0.002 * cos(i),
            0.109 - 0.174 * t + 0.009 * cos(11 * t + i * 0.141),
        )

    b.tube(
        "Damp curl",
        loose,
        lambda t: 0.0021 * (1 - 0.87 * t),
        chestnut if i else copper,
        24,
    )
for mat in bpy.data.materials:
    if mat.name.startswith("Hazel"):
        mat.diffuse_color = (0.029, 0.013, 0.008, 1)
rack = points["Rack"]
bail = points["Bail"]
hinge = Q(Z, 0.476)


def frame(x, y, z):
    return rack + hinge @ V((x, y, z))


feet = []
# Hinged southern pine airer with a clasped top rail. One leg folds
# when carried. The indigo sheets can billow away from the front leg.
for side in (-1, 1):
    b.bone = "Rack" if side < 0 else "Frame"
    for s in (-1, 1):
        top = frame(0.266 * s, 0, 0.007)
        bottom = frame(0.266 * s, 0.224 * side, -1.059)
        feet.append((side, bottom))
        line(top, bottom, 0.019, umber)
        line(bottom, bottom.lerp(top, 0.041), 0.021, iron)
        for h in (0.213, 0.451, 0.734):
            a = top.lerp(bottom, h)
            spot(a, 0.022, leather)
            spot(a + hinge @ X * 0.019 * s, 0.008, brass)
    for h in (0.213, 0.451, 0.734):
        line(
            frame(-0.266, 0.224 * side * h, -1.06 * h),
            frame(0.266, 0.224 * side * h, -1.06 * h),
            0.013,
            umber,
        )
b.bone = "Rack"
line(frame(-0.304, 0, 0), frame(0.304, 0, 0), 0.019, umber)
for s in (-1, 1):
    spot(frame(0.296 * s, 0, 0), 0.023, brass)
    band("Pin", frame(0.247 * s, 0, 0), 0.022, 0.022, 0.005, iron, hinge @ Q(Y, pi / 2))


def sheet(u, v):
    x = 0.337 * (u - 0.5) + 0.009 * sin(19 * v + u)
    return frame(
        x,
        0.014 + 0.136 * v + 0.009 * cos(17 * u),
        0.006 - v * (0.497 + 0.041 * cos(17 * u) + 0.013 * sin(58 * u)),
    )


cloth(
    "Rinsed cotton",
    sheet,
    33,
    17,
    front,
    lambda u, v: (492 + 33 * sin(8 * u), 228 + 48 * v),
)
b.bone = "Sheets"


def dripping(u, v):
    x = 0.349 * (u - 0.5) + 0.018 * sin(9 * v + 3 * u)
    return frame(
        x,
        -0.024 - 0.251 * v + 0.014 * sin(26 * u + v * 6),
        0.007 - (0.803 + 0.061 * sin(14 * u) + 0.019 * cos(61 * u)) * v,
    )


cloth(
    "Drying",
    dripping,
    49,
    28,
    front,
    lambda u, v: (456 + 74 * u + 39 * v, 222 + 216 * v),
)
for i in range(29):
    p = dripping(i / 29, 1)
    line(p, p - Z * rng.uniform(0.014, 0.069), 0.0024, indigo if i % 4 else linen)
for u in (0.013, 0.981):
    b.tube("Edge", lambda t: dripping(u, t), lambda t: 0.003, washed, 36)
for i in range(16):
    line(dripping(0.856, i / 16), dripping(0.866, (i + 0.53) / 16), 0.002, linen)
b.bone = "Bucket"


def handle(t):
    a = pi * (t - 0.5)
    return bail + V((0.108 * sin(a), 0, 0.15 * cos(a) - 0.15))


b.tube("Bail", handle, lambda t: 0.007, iron, 34)
b.bone = "Bail"
line(bail - 0.046 * X, bail + 0.046 * X, 0.012, leather)
b.bone = "Bucket"
pail = points[b.bone] - Z * 0.258


def staves(u, v):
    r = 0.098 + 0.014 * v + 0.002 * cos(18 * tau * u)
    return pail + V(
        (r * sin(tau * u), -r * cos(tau * u), -0.104 + 0.216 * v + 0.003 * cos(41 * u))
    )


cloth(
    "Oak pail",
    staves,
    72,
    17,
    front,
    lambda u, v: (221 + 19 * sin(tau * u), 421 - 57 * v),
)
spin("Bottom", pail, [(-0.104, 0), (-0.104, 0.099)], leather)
spin("Vat", pail, [(0.087, 0), (0.087, 0.111)], night)
for h in (0.043, 0.31, 0.901, 1):
    b.tube("Hoop", lambda t: staves(t, h), lambda t: 0.007, iron, 48)
for i in range(13):
    a = i / 13
    b.tube(
        "Overrun",
        lambda t: staves(
            a + 0.014 * sin(9 * t + i), 1 - (0.397 + 0.286 * cos(2 * i)) * t
        ),
        lambda t: 0.007 * (1 - 0.73 * t),
        indigo,
        13,
    )
for i in (0, 1):
    spot(handle(i), 0.016, brass)
# The fingers wrap over the hanging pail and the higher airer.
for s in (-1, 1):
    b.bone = f"Hand.{s}"
    p = bail if s < 0 else rack
    q = Q() if s < 0 else hinge
    r = 0.034 if s > 0 else 0.028
    a = p + q @ V((0.004 * s, 0.013, r))
    line(points[b.bone], a, 0.028, flesh)
    globe("Palm", a, (0.046, 0.031, 0.026), flesh, 16, q)
    for j in range(4):

        def curl(t):
            x = 3.776 * t - 0.389
            return p + q @ V(
                (0.019 * (j - 1.5) + 0.008 * s * t, -r * sin(x), r * cos(x))
            )

        b.tube(
            "Knuckle",
            curl,
            lambda t: 0.0098 * (1 - 0.124 * t + 0.067 * sin(16 * t)),
            flesh,
            18,
        )
        spot(curl(1), 0.009, indigo if j == 2 else flesh)
        line(curl(0.148), a, 0.007, flesh)
        line(curl(0.417) - q @ Y * 0.008, curl(0.491) - q @ Y * 0.008, 0.0043, washed)

    def thumb(t):
        return a + q @ V(
            (-s * (0.011 + 0.028 * t), 0.012 + 0.012 * sin(pi * t), -0.051 * t)
        )

    b.tube("Thumb", thumb, lambda t: 0.0128 - 0.0016 * t, flesh, 13)
    spot(thumb(1), 0.011, flesh)
wet = material("Fresh dye", (0.078, 0.121, 0.512))
wet.roughness = 0.18
for i in range(9):
    b.bone = f"Dye.{i}"
    p = points[b.bone]
    r = 0.104 if not i else 0.048 + 0.011 * sin(3 * i)
    spin(
        "Large droplet",
        p,
        [
            (-2.16 * r, 0),
            (-0.716 * r, 0.631 * r),
            (-0.317 * r, 0.91 * r),
            (0, r),
            (0.487 * r, 0.864 * r),
            (0.827 * r, 0.534 * r),
            (0.962 * r, 0),
        ],
        wet,
        17,
        Q(X, pi / 2),
    )
    for j in range(6):
        a = p + V((r * 1.369 * sin(2 * j), 0.037 * j, r * 1.276 * cos(2 * j)))
        globe("Spray", a, (0.012, 0.018, 0.011), indigo if j % 2 else wet, 9)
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


counts = dict(Idle=102, Move=38, Attack=64, Hit=19, Victory=78, Yield=58)
out = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 64, b / 64, c / 64, d / 64)

    study = beat("Idle", 0.041, 0.219, 0.334, 0.529)
    check = beat("Idle", 0.331, 0.568, 0.683, 0.959)
    size_up = wind(0, 8, 9, 16)
    back = wind(8, 16, 18, 24)
    arc = wind(16, 24, 25, 31)
    throw = wind(24, 31, 33, 39)
    splash = wind(32, 39, 41, 49)
    tip = wind(40, 49, 51, 58)
    set_down = wind(49, 56, 58, 64)
    hit = beat("Hit", 0, 0.163, 0.211, 0.523)
    recover = beat("Hit", 0.146, 0.421, 0.542, 0.98)
    dip = beat("Victory", 0.019, 0.197, 0.23, 0.423)
    lift = beat("Victory", 0.21, 0.398, 0.442, 0.646)
    wash = beat("Victory", 0.413, 0.591, 0.674, 0.832)
    admire = beat("Victory", 0.649, 0.953)
    lose = beat("Yield", 0.019, 0.167, 0.243, 0.473)
    lower = beat("Yield", 0.13, 0.507)
    lean = beat("Yield", 0.398, 0.916)
    # Fold the rear trestle away from the pail on the backswing.
    # Brace against the top rail as the full bucket rolls outwards.
    phrase = [
        (
            study,
            (0.073, -0.046, -0.057),
            (0.161, 0.115, 0.207),
            (0.306, -0.163, 0.313),
            (0.523, -0.393, 1.114),
            (-0.046, 0.077, 0.169),
            (-0.467, -0.281, 0.879),
            (0.113, -0.089, 0.121),
        ),
        (
            check,
            (-0.086, 0.027, -0.043),
            (-0.133, -0.116, -0.27),
            (0.267, 0.176, -0.561),
            (0.476, -0.481, 1.237),
            (0.127, 0.151, -0.141),
            (-0.537, -0.332, 1.176),
            (-0.211, -0.174, 0.214),
        ),
        (
            size_up,
            (0.089, -0.061, -0.081),
            (0.137, 0.163, 0.221),
            (-0.093, -0.127, -0.389),
            (0.541, -0.311, 1.194),
            (0.118, 0.043, 0.171),
            (-0.193, -0.438, 1.038),
            (-0.146, 0.218, 0.139),
        ),
        (
            back,
            (-0.121, 0.031, -0.166),
            (0.184, -0.198, -0.408),
            (0.081, 0.134, -0.116),
            (0.389, -0.589, 1.199),
            (0.094, -0.048, -0.319),
            (-0.547, 0.261, 0.861),
            (-0.317, -0.247, -0.48),
        ),
        (
            arc,
            (-0.164, -0.031, -0.107),
            (-0.127, -0.224, -0.287),
            (-0.163, 0.184, 0.102),
            (0.447, -0.516, 1.304),
            (0.193, -0.142, -0.113),
            (-0.764, -0.087, 1.43),
            (-0.573, -0.261, -0.461),
        ),
        (
            throw,
            (0.136, -0.191, -0.157),
            (0.339, 0.183, 0.517),
            (-0.138, -0.166, -0.573),
            (0.591, -0.161, 1.157),
            (0.146, 0.026, 0.317),
            (0.026, -0.887, 1.418),
            (-0.114, 0.177, 0.193),
        ),
        (
            splash,
            (0.174, -0.137, -0.196),
            (0.357, 0.22, 0.623),
            (0.063, 0.19, -0.733),
            (0.656, -0.117, 1.148),
            (0.147, 0.039, 0.413),
            (0.319, -0.657, 1.091),
            (-0.139, 0.431, 0.573),
        ),
        (
            tip,
            (-0.047, 0.044, -0.077),
            (-0.12, -0.131, -0.279),
            (0.251, 0.181, -0.417),
            (0.477, -0.431, 1.293),
            (0.212, -0.119, -0.169),
            (-0.417, -0.48, 1.206),
            (0.187, -0.276, -0.219),
        ),
        (
            set_down,
            (0.059, -0.061, -0.084),
            (0.21, 0.093, 0.173),
            (0.127, -0.199, -0.126),
            (0.533, -0.388, 1.108),
            (0.042, 0.03, 0.161),
            (-0.434, -0.342, 0.881),
            (-0.109, 0.137, 0.094),
        ),
        (
            hit,
            (0.119, 0.103, -0.088),
            (-0.281, 0.191, 0.317),
            (-0.226, -0.127, -0.41),
            (0.711, -0.119, 1.279),
            (0.194, 0.161, 0.394),
            (-0.421, -0.426, 1.237),
            (-0.317, 0.127, -0.219),
        ),
        (
            recover,
            (-0.14, -0.098, -0.153),
            (0.243, -0.177, -0.367),
            (0.235, 0.117, -0.094),
            (0.362, -0.529, 1.187),
            (0.162, -0.091, -0.223),
            (-0.541, -0.291, 0.699),
            (0.17, -0.263, -0.191),
        ),
        (
            dip,
            (-0.127, -0.102, -0.167),
            (0.337, -0.193, -0.299),
            (0.231, 0.161, -0.379),
            (0.332, -0.612, 1.184),
            (0.047, -0.117, -0.181),
            (-0.341, -0.527, 0.591),
            (0.243, 0.171, 0.132),
        ),
        (
            lift,
            (-0.109, 0.044, -0.058),
            (-0.116, -0.147, -0.22),
            (0.038, 0.166, -0.341),
            (0.381, -0.543, 1.36),
            (0.219, -0.09, -0.276),
            (-0.428, -0.439, 1.446),
            (-0.213, -0.263, -0.117),
        ),
        (
            wash,
            (0.121, -0.069, -0.106),
            (0.203, 0.171, 0.413),
            (0.217, -0.161, -0.242),
            (0.427, -0.383, 1.157),
            (0.123, 0.016, -0.147),
            (0.158, -0.577, 1.396),
            (-0.287, 0.249, 0.274),
        ),
        (
            admire,
            (-0.064, 0.052, -0.034),
            (-0.174, -0.103, -0.161),
            (-0.149, 0.146, 0.474),
            (0.433, -0.472, 1.417),
            (0.164, -0.098, -0.471),
            (-0.491, -0.286, 0.969),
            (-0.211, -0.169, -0.137),
        ),
        (
            lose,
            (-0.106, 0.073, -0.111),
            (-0.23, -0.18, -0.387),
            (-0.106, 0.147, 0.146),
            (0.429, -0.42, 1.318),
            (0.276, -0.187, -0.239),
            (-0.627, -0.217, 1.131),
            (-0.376, -0.346, -0.317),
        ),
        (
            lower,
            (0.12, -0.071, -0.223),
            (0.297, 0.181, 0.214),
            (0.271, -0.177, -0.226),
            (0.588, -0.399, 1.17),
            (0.044, 0.046, 0.089),
            (-0.223, -0.519, 0.531),
            (0.189, 0.127, 0.151),
        ),
        (
            lean,
            (0.169, -0.144, -0.329),
            (0.56, 0.198, 0.291),
            (0.219, -0.093, -0.124),
            (0.473, -0.47, 1.161),
            (0.057, 0.069, -0.137),
            (-0.091, -0.637, 0.391),
            (0.271, 0.193, 0.216),
        ),
    ]
    shift, tilt, gaze, prop, angles, vessel, wrist = direction(
        phrase,
        V((0.041 * step, 0, 0.009 * rest - 0.026 * step**2)),
        V((0.023 * rest + 0.063 * step**2, 0.061 * step, -0.136 * step)),
        V((0.048 * rest + 0.056 * step, 0.036 * rest, 0.151 * step)),
        rack + V((0.011 * rest, -0.088 * step, 0.086 * step**2)),
        V((0.083 * step, 0.019 * rest, -0.143 * step)),
        bail + V((0.016 * rest, 0.126 * step, 0.016 * rest + 0.039 * step**2)),
        V((0.117 * step, 0.097 * rest, 0.163 * step)),
    )
    key("Root", Q(), shift)
    spine = rotate(*tilt)
    key("Spine", spine)
    key("Head", rotate(*gaze))
    lag = (
        0.136 * step
        - 0.131 * study
        + 0.113 * check
        - 0.127 * size_up
        + 0.271 * back
        - 0.184 * arc
        - 0.287 * throw
        + 0.224 * splash
        - 0.183 * tip
        + 0.103 * set_down
        + 0.287 * hit
        - 0.213 * recover
        - 0.197 * dip
        + 0.239 * lift
        - 0.227 * wash
        + 0.164 * admire
        + 0.293 * lose
        - 0.177 * lower
        - 0.193 * lean
    )
    key("Locks", Q(X, 0.079 * rest - 0.886 * lag))
    key(
        "Tresses",
        Q(Y, 0.067 * rest + 0.719 * lag)
        @ Q(X, 0.144 * step + 0.197 * throw - 0.074 * lean),
    )
    key("Pouch", Q(X, 0.189 * step + 0.813 * lag))
    key("Scissors", Q(X, 0.131 * step + 0.617 * lag) @ Q(Y, -0.671 * lag))
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.127 * step)
            + Z * (0.089 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.299 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.166 * step
                - 0.161 * back
                - 0.218 * throw
                - 0.159 * recover
                - 0.214 * lean,
            )
            @ Q(Y, -s * (0.098 * arc + 0.142 * throw + 0.151 * lower)),
            Z * max(0, -shift.z - 0.031) * 0.897,
        )
    q = rotate(*angles)
    closed = min(
        1,
        step**2
        + 0.49 * check
        + 0.617 * size_up
        + 0.94 * back
        + 0.89 * arc
        + 0.53 * throw
        + 0.248 * splash
        + 0.711 * tip
        + 0.89 * hit
        + 0.413 * recover
        + 0.656 * dip
        + 0.919 * lift
        + 0.517 * wash
        + 0.713 * admire
        + 0.86 * lose,
    )
    fold = hinge @ Q(X, -0.361 * closed) @ hinge.inverted()
    bottom = min((q @ ((fold if side > 0 else Q()) @ (p - rack))).z for side, p in feet)
    prop.z = max(prop.z, 0.026 - bottom)
    arm(key, shift, spine, 1, q, prop, "Rack")
    key("Rack")
    key("Frame", fold)
    key(
        "Sheets",
        hinge
        @ Q(
            X,
            0.031 * rest
            - 0.143 * step**2
            - 0.271 * wind(8, 15, 17, 26)
            - 0.312 * wind(26, 34, 37, 46)
            - 0.121 * wind(46, 51, 52, 58)
            - 0.183 * hit
            - 0.158 * wash
            - 0.145 * lean,
        )
        @ hinge.inverted(),
    )
    w = rotate(*wrist)
    arm(key, shift, spine, -1, w, vessel, "Bail")
    key("Bail")
    sway = (
        0.094 * rest
        + 0.307 * step
        - 0.126 * study
        + 0.179 * check
        - 0.236 * size_up
        + 0.59 * back
        - 0.631 * arc
        - 1.39 * throw
        - 1.037 * splash
        + 0.386 * tip
        - 0.166 * set_down
        + 0.527 * hit
        - 0.261 * recover
        - 0.217 * dip
        + 0.306 * lift
        - 0.647 * wash
        + 0.119 * admire
        + 0.533 * lose
        - 0.153 * lower
    )
    swing = Q(X, sway) @ Q(Y, -0.716 * lag - 0.681 * wash)
    key("Bucket", w.inverted() @ swing)
    for i in range(9):
        k = f"Dye.{i}"
        start = 28 + i % 3
        if name == "Attack" and frame == start:
            out[i] = vessel + swing @ V(
                (0.094 * sin(i * 2.399), -0.098 * cos(i * 2.399), -0.151)
            )
        u = min(1, max(0, (frame - start) / 9))
        late = max(0, frame - start - 9)
        dest = V((0, -1.64, 1.02))
        if i:
            dest += V(
                (0.281 * sin(i * 2.399), 0.129 * cos(i * 2.16), 0.224 * cos(i * 2.399))
            )
        pos = out.get(i, vessel).lerp(dest, u) + V(
            (0.083 * sin(pi * u), -0.057 * late, 0.247 * sin(pi * u) - 0.006 * late**2)
        )
        active = wind(start - 1, start, start + 19, start + 22)
        size = wind(start, start + 3, start + 11, start + 16) * (0.653 + 0.52 * u)
        key(
            k,
            rotate(
                active * (-0.411 + 0.714 * u + 0.066 * late),
                active * 0.37 * sin(6 * u + i),
                active * 0.69 * sin(pi * u),
            ),
            active * (pos - shift - points[k]),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, size)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
