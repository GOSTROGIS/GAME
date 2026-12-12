"""Lissi Dell, stair lamp painter in the Hearthmere Underways. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Lissi Dell"]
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


pivot = V((0, -0.049, 1.57))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.46), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.172, -0.019, 1.331), "Spine")
    joint(
        "Forearm" + k,
        (-0.277, -0.147, 1.09) if s < 0 else (0.342, -0.104, 1.122),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.061, -0.308, 1.294) if s < 0 else (0.406, -0.247, 1.362),
        "Forearm" + k,
    )
joint("Pane", (0.364, -0.349, 1.551), "Hand.1")
joint("Brush", (0.024, -0.346, 1.36), "Hand.-1")
joint("Lamp", (-0.103, -0.216, 1.008), "Root")
joint("Pot", (0.231, -0.111, 1.006), "Root")
joint("Tresses", (0, 0.05, 1.56), "Head")
joint("Locks", (0.088, -0.093, 1.596), "Head")
joint("Knot", (-0.086, 0.03, 1.588), "Head")
turn = Q(Z, 0.318) @ Q(X, -0.126) @ Q(Y, -0.21)
for i in range(6):
    joint(f"Step.{i}", (0, 0, 1.016), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(187)
front = paint("Stair lamp painter", folder / "march-concepts/lissi_dell.webp")
back = paint("Underways", folder / "march-back-paintings/lissi_dell-rear.webp")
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
        lambda u, v: (315 + s * 49 + 11 * sin(tau * u), 588 - v * 47),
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
        lambda u, v: (274 + 9 * sin(6 * u), 523 - 36 * v),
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
        lambda u, v: (319 + 11 * sin(u * 6), 434 + 42 * v),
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
        lambda u, v: (305 + 31 * sin(u * 8), 274 + 143 * v),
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
        (1.545, 0.069, 0.074, -0.041),
        (1.57, 0.067, 0.071, -0.033),
    ],
    front,
    lambda u, v: (326 + 6 * sin(6 * u), 107 - 17 * v),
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
    return V((w * sin(a), -0.829 * w * cos(a), 1.001 + 0.421 * v))


cloth(
    "Ruffled shirt",
    shirt,
    49,
    21,
    front,
    lambda u, v: (325 + 8 * sin(tau * u), 207 - 59 * v),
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
        lambda u, v: (274 + 9 * sin(7 * u), 167 + 27 * v),
    )
    globe("Elbow", c, (0.072, 0.074, 0.076), flesh)
    globe("Shoulder", a, (0.067, 0.064, 0.067), leather)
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
        lambda u, v: (299 + 41 * v, 215 - 37 * v + 4 * sin(6 * u)),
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
        lambda u, v: (278 + 8 * cos(6 * u), 201 + 17 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.084 * edge), v),
            43,
            3,
            front,
            lambda u, v: (271 + 8 * u, 202 + 13 * v),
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
# Indigo, madder and sand layers. The lower panels are weighted onto
# the same split apron as the skirt so the loom patterns follow the legs.
plum = material("Madder", (0.172, 0.043, 0.033))
blue = material("Smoke", (0.083, 0.093, 0.117))
green = material("Reed knot", (0.113, 0.216, 0.079))
for s in (-1, 1):
    b.bone = f"Apron.{s}"
    for j in range(2):

        def skirt(u, v):
            a = s * ((u if s > 0 else 1 - u) * 3.25 - 0.036)
            r = (
                0.236
                + 0.024 * j
                + (0.183 + 0.013 * j) * v
                + 0.019 * sin(19 * a + v * 6)
                + 0.009 * cos(12 * a - 8 * v)
            )
            return V(
                (
                    r * sin(a),
                    -0.82 * r * cos(a),
                    1.039
                    - v
                    * (
                        0.739
                        - 0.234 * j
                        + 0.052 * cos(a + 0.614 * j)
                        + 0.024 * sin(6 * a)
                        + 0.008 * cos(32 * a)
                    ),
                )
            )

        obj = cloth(
            "Indigo",
            skirt,
            57,
            17,
            front,
            lambda u, v: (
                ((281 if s < 0 else 343) + 15 * sin(16 * u), 429 + 61 * v)
                if not j
                else (371 + 22 * sin(16 * u), 369 + 58 * v)
            ),
        )
        g = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.534) * 2.47))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        for z in (0.957, 0.991):
            b.tube("Braid", lambda t: skirt(t, z), lambda t: 0.004, leather, 103)
        b.tube(
            "Wave",
            lambda t: skirt(t, 0.911 + 0.017 * sin(128 * t)),
            lambda t: 0.0026,
            hemp,
            142,
        )
        for i in range(20):
            p = skirt(i / 20, 0.87)
            spot(p, 0.004, hemp)
b.bone = "Spine"


def vest(u, v):
    a = tau * u
    r = 0.169 + 0.051 * sin(2.869 * v) - 0.034 * v**9 + 0.007 * cos(13 * a + v * 4)
    return V(
        (
            r * sin(a),
            -0.867 * r * cos(a),
            1.012 + 0.389 * v - 0.072 * max(0, cos(a)) ** 6 * v,
        )
    )


cloth(
    "Fitted vest",
    vest,
    53,
    17,
    back,
    lambda u, v: (314 + 19 * sin(7 * u), 206 - 65 * v),
)
for s in (-1, 1):
    b.tube("Facing", lambda t: vest(0.034 * s, t), lambda t: 0.007, leather, 32)
    for j in range(6):
        p = vest(0.034 * s, j * 0.134 + 0.147)
        spot(p, 0.006, brass)
        line(p, vest(-0.034 * s, j * 0.134 + 0.259), 0.003, hemp)

    def strap(u, v):
        return V(
            (
                -0.113 + 0.348 * v + 0.046 * (u - 0.5),
                s * (0.093 + 0.107 * sin(pi * v)),
                1.394 - 0.393 * v + 0.042 * (u - 0.5),
            )
        )

    cloth(
        "Strap", strap, 11, 27, back, lambda u, v: (356 + 8 * u - 65 * v, 137 + 69 * v)
    )
    for edge in (0, 1):
        b.tube("Seam", lambda t: strap(edge, t), lambda t: 0.004, umber, 31)
    band(
        "Buckle",
        strap(0.529, 0.261),
        0.036,
        0.019,
        0.005,
        brass,
        Q(Y, 0.82) @ Q(X, pi / 2),
    )
    for i in range(5):
        spot(strap(0.474, i * 0.078 + 0.367), 0.005, brass)
for j in range(2):

    def necklace(t):
        return V(
            (
                0.07 * sin(tau * t),
                -0.016 - (0.074 + 0.107 * max(0, cos(tau * t))) * cos(tau * t),
                1.432 - (0.116 + 0.037 * j) * max(0, cos(tau * t)) ** 2,
            )
        )

    b.tube("Chain", necklace, lambda t: 0.0021, hemp, 53)
    globe("Locket", necklace(0), (0.014, 0.007, 0.017), brass if j else linen, 15)
b.bone = "Root"


def rag(u, v):
    return V(
        (
            0.099 + 0.154 * (u - 0.5) + 0.039 * v,
            -0.226 - 0.079 * v + 0.022 * sin(17 * u + v * 3),
            1.042 - v * (0.292 + 0.041 * sin(9 * u) + 0.019 * cos(15 * u)),
        )
    )


cloth("Paint rag", rag, 27, 19, front, lambda u, v: (364 + 21 * u, 276 + 63 * v))
for j in range(17):
    p = rag(rng.random(), rng.random())
    globe("Pigment", p, (0.008, 0.006, 0.019), plum if j % 3 else blue, 8)
for s in (-1, 1):
    b.bone = "Pot" if s > 0 else "Root"
    p = V((s * 0.287, -0.072, 0.888))
    q = Q(Z, s * 1.227)
    profile(
        "Tool purse",
        p,
        [
            (-0.12, 0, 0, 0),
            (-0.119, 0.077, 0.067, 0),
            (-0.089, 0.109, 0.077, 0),
            (0.037, 0.098, 0.068, 0),
            (0.068, 0.091, 0.067, 0),
            (0.064, 0.082, 0.055, 0),
        ],
        front,
        lambda u, v: (421 + 12 * sin(6 * u), 343 - 38 * v),
        28,
        q,
    )
    band("Binding", p + 0.064 * Z, 0.091, 0.066, 0.007, umber, q)
    for i in (-1, 1):
        a = p + q @ V((0.082 * i, 0, 0.053))
        line(a, V((0.217 * s, -0.061, 1.036)), 0.013, leather)
        spot(a, 0.008, brass)
    if s < 0:

        def flap(u, v):
            return p + q @ V(
                (
                    0.194 * (u - 0.5),
                    -0.078 * sin(v * 1.648),
                    0.081 - 0.135 * v + 0.024 * abs(2 * u - 1),
                )
            )

        cloth("Flap", flap, 21, 12, front, lambda u, v: (257 + 22 * u, 287 + 30 * v))
        band("Slide", flap(0.51, 1), 0.022, 0.019, 0.003, brass, q @ Q(X, pi / 2))
    else:
        for i in range(6):
            a = p + q @ X * (i - 2.5) * 0.022
            r = q @ Q(Y, 0.123 * (i - 2.5)) @ Q(X, 0.117 * sin(5 * i))
            h = 0.171 + 0.047 * cos(i * 2.619)
            spin("Brush", a, [(0, 0.008), (h, 0.007)], umber, 11, r)
            spin(
                "Ferrule", a + r @ Z * h, [(-0.018, 0.009), (0.013, 0.009)], iron, 11, r
            )
            spin(
                "Tuft",
                a + r @ Z * h,
                [(0.013, 0.009), (0.037, 0.013), (0.056, 0.001)],
                (plum, blue, green, linen)[i % 4],
                12,
                r,
            )
# Pleated sleeve caps cover the seam at the shoulders when the pane
# rises over her head. The linen collar dips beneath the two lockets.
for s in (-1, 1):
    b.bone = f"Arm.{s}"

    def cap(u, v):
        a = tau * u
        angle = pi * (v - 0.5)
        w = (0.091 + 0.009 * sin(12 * a + 3 * v)) * cos(angle)
        return points[b.bone] + V((w * sin(a), -w * cos(a), 0.077 * sin(angle)))

    cloth(
        "Puff", cap, 41, 13, front, lambda u, v: (271 + 13 * sin(12 * u), 179 - 32 * v)
    )
    b.tube("Gather", lambda t: cap(t, 0.374), lambda t: 0.004, linen, 43)
b.bone = "Spine"


def collar(u, v):
    a = tau * u
    r = 0.071 + 0.068 * v + 0.006 * sin(19 * a + 2 * v)
    return V(
        (
            r * sin(a),
            -0.014 - (r + 0.031 * v) * cos(a),
            1.43 - 0.061 * v - 0.089 * max(0, cos(a)) ** 2 * v + 0.004 * sin(9 * a),
        )
    )


cloth(
    "Collar", collar, 67, 11, front, lambda u, v: (264 + 7 * cos(11 * u), 161 + 31 * v)
)
b.tube("Edge", lambda t: collar(t, 1), lambda t: 0.004, umber, 73)
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/lissi_dell/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.061
    return local(1.065 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Stair lamp painter")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Lissi Dell", mesh)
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
    return (a.x * 627 * (1 - v) + (326 + 4 * u) * v, a.y * 627 * (1 - v) + 42 * v)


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
    lambda u, v: (326 + 4 * sin(6 * u), 65 - 13 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (327 + 4 * sin(4 * u), 59 + 5 * v)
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
    mesh.vertices[i].co -= turn @ (Y * (0.0079 if i in (33, 133) else 0.0094))
b.eyes(mesh, gaze=0.534, opening=0.00492)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.127, 0.104, 0.087, 1)
chestnut = material("Chestnut", (0.041, 0.018, 0.011))
copper = material("Copper", (0.117, 0.057, 0.029))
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
    r = (0.109 + 0.004 * cos(15 * a + v * 6) + 0.006 * sin(19 * a - 4 * v)) * cos(h)
    return local(
        r * sin(a),
        0.012 - 1.114 * r * cos(a),
        -0.016 + 0.086 * cos(a) * cos(h) + 0.123 * sin(h),
    )


b.grid("Hair", crown, 62, 22, chestnut)


def scarf(u, v):
    a = tau * u
    h = v * pi * 0.5
    r = (0.133 + 0.006 * sin(8 * a + 6 * v) + 0.004 * cos(17 * a - 7 * v)) * cos(h)
    return local(
        r * sin(a),
        0.021 - r * 1.129 * cos(a),
        -0.017 + 0.084 * cos(a + 0.17) * cos(h) + 0.157 * sin(h),
    )


cloth(
    "Headwrap",
    scarf,
    69,
    22,
    back,
    lambda u, v: (307 + 18 * sin(13 * u + v * 4), 62 - 38 * v),
)
for i in (0, 0.097, 0.192):
    b.tube("Fold", lambda t: scarf(t, i), lambda t: 0.0051, blue, 68)
for j in range(21):
    p = scarf((j + 0.27) / 21, 0.264 + 0.073 * sin(7 * j))
    spot(p, 0.0046, hemp)
b.bone = "Knot"
p = local(-0.086, 0.106, -0.017)
globe("Tie", p, (0.047, 0.053, 0.046), blue)
for s in (-1, 1):

    def tab(u, v):
        return p + V(
            (
                0.087 * (u - 0.5) + s * 0.046 * v,
                0.107 * v + 0.013 * sin(11 * u + 3 * v),
                -0.177 * v + 0.043 * s * u * v,
            )
        )

    cloth("Tail", tab, 23, 11, back, lambda u, v: (301 + 16 * u, 61 - 34 * v))
    b.tube("Hem", lambda t: tab(t, 1), lambda t: 0.003, plum, 24)
b.bone = "Tresses"
for j in range(28):
    a = j * 2.399
    l = rng.uniform(0.169, 0.354)

    def strand(t):
        return local(
            0.087 * cos(a) + 0.019 * sin(29 * t + j),
            0.082 + 0.181 * t + 0.026 * sin(a) + 0.017 * cos(29 * t + j),
            0.018 - l * t + 0.018 * sin(24 * t + j),
        )

    b.tube(
        "Ringlet",
        strand,
        lambda t: 0.0093 * (1 - 0.819 * t),
        copper if j % 4 == 0 else chestnut,
        31,
    )
b.bone = "Locks"
for s in (-1, 1):
    for j in range(14):

        def lock(t):
            return local(
                0.091 * s + 0.016 * sin(18 * t + j * 0.33) + 0.014 * s * t,
                -0.076 + 0.042 * t + 0.014 * cos(17 * t + j * 0.3),
                0.061 - (0.172 + 0.046 * sin(j)) * t + 0.016 * sin(14 * t + j * 0.37),
            )

        b.tube(
            "Ringlet",
            lock,
            lambda t: 0.0038 * (1 - 0.847 * t),
            copper if j % 4 == 0 else chestnut,
            22,
        )
    for j in range(6):

        def part(t):
            return local(
                0.019 + s * 0.079 * t + 0.007 * sin(12 * t + j),
                -0.084 - 0.014 * sin(7 * t + j) + 0.032 * t,
                0.077 - 0.041 * t + 0.012 * sin(6 * t + 0.231 * j),
            )

        b.tube("Parting", part, lambda t: 0.0033 * (1 - 0.673 * t), chestnut, 16)
# Her signature amber lily is raised on both faces of the glass, so
# the flame and traceries remain legible in the player's rear camera.
origin = points["Pane"]
rot = Q(Z, -0.293) @ Q(X, 0.057) @ Q(Y, -0.132)
glass = material("Illuminated pane", (0.443, 0.183, 0.048))
glass.use_nodes = True
node = glass.node_tree.nodes.get("Principled BSDF")
node.inputs["Emission Color"].default_value = (0.769, 0.232, 0.028, 1)
node.inputs["Emission Strength"].default_value = 0.463
node.inputs["Roughness"].default_value = 0.217
lily = material("Vermilion", (0.486, 0.059, 0.007))
sun = material("Candle", (0.995, 0.723, 0.237))
sun.use_nodes = True
node = sun.node_tree.nodes.get("Principled BSDF")
node.inputs["Emission Color"].default_value = (1, 0.554, 0.107, 1)
node.inputs["Emission Strength"].default_value = 1.226


def pane(p, q, lit):
    def pt(x, y, z):
        return p + q @ V((x, y, z))

    if lit:
        b.grid(
            "Amber glass",
            lambda u, v: pt(0.141 * (u - 0.5), 0, 0.239 * (v - 0.5)),
            7,
            11,
            glass,
        )
    else:
        cloth(
            "Spare pane",
            lambda u, v: pt(0.14 * (u - 0.5), 0, 0.24 * (v - 0.5)),
            8,
            13,
            front,
            lambda u, v: (316 + 23 * u, 377 - 41 * v),
        )
    for s in (-1, 1):
        line(pt(-0.074, 0, 0.121 * s), pt(0.074, 0, 0.121 * s), 0.006, brass)
        line(pt(0.071 * s, 0, -0.123), pt(0.071 * s, 0, 0.123), 0.0049, iron)
        for j in (-1, 1):
            spot(pt(0.071 * s, 0, 0.121 * j), 0.0074, brass)
        b.tube(
            "Thread",
            lambda t: pt(
                s * 0.083 * t,
                -0.004 * sin(pi * t),
                0.161 - 0.063 * t + 0.02 * sin(7 * t),
            ),
            lambda t: 0.0028,
            green,
            19,
        )
        b.tube(
            "Stem",
            lambda t: pt(0.011 * sin(6 * t), 0.004 * s, -0.116 + 0.206 * t),
            lambda t: 0.0031,
            umber,
            21,
        )
        line(
            pt(-0.066, s * 0.002, -0.09),
            pt(0.066, s * 0.002, -0.09),
            0.004,
            sun if lit else linen,
        )
        for j in range(6):
            sign = 1 if j % 2 else -1
            z = -0.061 + 0.023 * j

            def leaf(u, v):
                return pt(
                    0.011 * sin((z + 0.116) * 29)
                    + sign * (0.047 * u + 0.018 * sin(u * pi) * (v - 0.5)),
                    0.006 * s,
                    z + 0.051 * u + 0.019 * sin(pi * u) * (0.5 - v),
                )

            b.grid("Enamel", leaf, 14, 5, lily if j >= 2 else green)
            b.tube(
                "Vein",
                lambda t: leaf(t, 0.5) + q @ Y * (s * 0.001),
                lambda t: 0.0013,
                brass,
                13,
            )
        globe("Bud", pt(0, 0.005 * s, 0.081), (0.009, 0.002, 0.026), lily, 14, q)
    band("Hanging hook", pt(0, 0, 0.159), 0.008, 0.013, 0.002, brass, q @ Q(X, pi / 2))


b.bone = "Pane"
pane(origin, rot, True)
b.bone = "Lamp"
p = points[b.bone] + V((-0.052, -0.104, -0.266))
for s in (-1, 1):
    a = p + V((0.057 * s, 0, 0.033 * s))
    q = Q(Z, -0.361 + 0.263 * s) @ Q(Y, -0.21 * s)
    pane(a, q, False)
    line(points[b.bone], a + q @ Z * 0.163, 0.004, green)
b.bone = "Hand.1"


def pt(x, y, z):
    return origin + rot @ V((x, y, z))


p = pt(0.076, 0.016, -0.104)
line(points[b.bone], p, 0.026, flesh)
globe("Palm", p, (0.037, 0.022, 0.043), flesh, 19, rot)
for j in range(4):

    def touch(t):
        return pt(
            0.087 + 0.009 * sin(pi * t) - 0.046 * t * t,
            0.014 - 0.029 * sin(1.931 * t),
            -0.124 + 0.017 * j + 0.023 * t,
        )

    b.tube(
        "Glazier grip",
        touch,
        lambda t: 0.0094 - 0.0014 * t + 0.0007 * cos(15 * t),
        flesh,
        16,
    )
    line(p, touch(0.074), 0.007, flesh)
    spot(touch(1), 0.0084, flesh)
    line(touch(0.871) - Y * 0.008, touch(0.967) - Y * 0.008, 0.0042, linen)
b.tube(
    "Thumb",
    lambda t: pt(0.065 - 0.041 * t, 0.017, -0.104 + 0.059 * t),
    lambda t: 0.0123 - 0.0014 * t,
    flesh,
    14,
)
spot(pt(0.024, 0.017, -0.045), 0.011, flesh)
b.bone = "Brush"
stylus = points[b.bone]
direction_pen = V((0.967, -0.175, 0.062)).normalized()
nib = Z.rotation_difference(direction_pen)
spin(
    "Handle",
    stylus,
    [(-0.123, 0), (-0.108, 0.005), (0, 0.007), (0.079, 0.005)],
    umber,
    12,
    nib,
)
spin("Ferrule", stylus, [(0.079, 0.006), (0.108, 0.006)], brass, 12, nib)
spin("Vermilion", stylus, [(0.108, 0.006), (0.126, 0.007), (0.148, 0)], lily, 12, nib)
b.bone = "Hand.-1"
p = stylus + V((-0.039, 0.023, -0.021))
line(points[b.bone], p, 0.024, flesh)
globe("Palm", p, (0.038, 0.025, 0.036), flesh, 19, Q(Y, -0.613))
for i in range(4):

    def crook(t):
        a = pi * t * 0.891
        return p + V(
            (
                0.015 + 0.046 * t - 0.009 * i + 0.014 * sin(a),
                -0.007 - 0.029 * sin(a),
                0.027 - 0.017 * i + 0.013 * sin(a) - 0.011 * t,
            )
        )

    b.tube(
        "Finger",
        crook,
        lambda t: 0.0094 * (1 - 0.126 * t + 0.083 * sin(t * 13)),
        flesh,
        14,
    )
    line(crook(0.116), p, 0.008, flesh)
    spot(crook(1), 0.0087, flesh)
    line(crook(0.82) - Y * 0.008, crook(0.91) - Y * 0.008, 0.0053, linen)


def thumb(t):
    return p + V(
        (-0.014 + 0.046 * t, 0.01 - 0.013 * t, 0.042 * t + 0.008 * sin(t * pi))
    )


b.tube("Writing thumb", thumb, lambda t: 0.012 - 0.001 * t, flesh, 15)
spot(thumb(1), 0.011, flesh)
for i in range(6):
    b.bone = f"Step.{i}"
    p = points[b.bone]

    def stair(u, v):
        return p + V((0.403 * (u - 0.5), 0.173 * (v - 0.5), 0.027 * cos(7 * u)))

    b.grid("Lantern step", stair, 18, 8, glass)
    for v in (0, 1):
        b.tube("Clear stripe", lambda t: stair(t, v), lambda t: 0.006, sun, 19)
        line(stair(v, 0), stair(v, 1), 0.005, sun)
    for j in range(9):
        a = stair(j / 8, 0) + V(
            (0.027 * sin(j * 3), 0.038 * cos(2 * j), 0.061 * sin(5 * j + i))
        )
        globe("Pollen", a, (0.008, 0.006, 0.016), sun if j % 4 else lily, 8)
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


counts = dict(Idle=96, Move=34, Attack=60, Hit=18, Victory=72, Yield=54)
out = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 60, b / 60, c / 60, d / 60)

    stem = beat("Idle", 0.019, 0.223, 0.322, 0.557)
    inspect = beat("Idle", 0.332, 0.557, 0.731, 0.979)
    dip = wind(0, 7, 9, 15)
    stroke = wind(7, 14, 16, 21)
    turn_glass = wind(14, 21, 22, 27)
    cast = wind(21, 27, 30, 37)
    fan = wind(28, 36, 37, 44)
    catch = wind(36, 44, 46, 53)
    tint = wind(45, 53, 54, 60)
    hit = beat("Hit", 0, 0.164, 0.227, 0.516)
    save = beat("Hit", 0.153, 0.429, 0.573, 0.993)
    bud = beat("Victory", 0.019, 0.189, 0.214, 0.381)
    flower = beat("Victory", 0.177, 0.369, 0.427, 0.607)
    light = beat("Victory", 0.396, 0.599, 0.697, 0.837)
    trace = beat("Victory", 0.706, 0.947)
    scare = beat("Yield", 0.019, 0.158, 0.233, 0.519)
    fold = beat("Yield", 0.167, 0.614)
    shade = beat("Yield", 0.484, 0.961)
    # A long brush sweep draws the clear stripe across the bottom.
    # Light slips off the turning glass and unfolds into a stair.
    phrase = [
        (
            stem,
            (0.053, -0.017, -0.029),
            (0.066, 0.092, 0.257),
            (-0.072, -0.146, -0.013),
            (0.224, -0.429, 1.48),
            (-0.06, 0.126, -0.192),
            (0.111, -0.453, 1.459),
            (0.116, -0.163, -0.131),
        ),
        (
            inspect,
            (-0.063, 0.034, -0.031),
            (-0.116, -0.131, -0.092),
            (-0.117, 0.174, 0.047),
            (0.163, -0.517, 1.651),
            (-0.193, -0.219, 0.144),
            (-0.227, -0.331, 1.349),
            (0.117, -0.991, 0.229),
        ),
        (
            dip,
            (-0.074, -0.071, -0.12),
            (0.217, -0.139, -0.271),
            (0.237, 0.174, 0.091),
            (0.391, -0.379, 1.256),
            (0.234, 0.397, 0.257),
            (-0.317, -0.49, 0.969),
            (0.241, 0.176, -0.641),
        ),
        (
            stroke,
            (0.078, -0.053, -0.063),
            (0.141, 0.139, 0.387),
            (0.147, -0.209, -0.291),
            (0.194, -0.447, 1.384),
            (0.064, 0.087, -0.119),
            (0.107, -0.493, 1.287),
            (0.17, -0.051, -0.081),
        ),
        (
            turn_glass,
            (0.143, 0.071, -0.057),
            (-0.237, 0.184, 0.557),
            (-0.127, 0.154, -0.637),
            (0.46, -0.306, 1.773),
            (-0.364, -0.481, 0.271),
            (0.133, -0.41, 1.57),
            (0.223, -0.386, -0.184),
        ),
        (
            cast,
            (-0.064, -0.159, -0.106),
            (0.243, -0.126, -0.447),
            (-0.147, 0.167, 0.092),
            (0.113, -0.791, 1.119),
            (0.484, 0.263, 0.317),
            (-0.481, -0.539, 1.372),
            (0.306, -0.527, -0.921),
        ),
        (
            fan,
            (-0.154, -0.129, -0.144),
            (0.271, -0.181, -0.647),
            (-0.071, 0.213, 0.219),
            (-0.168, -0.827, 1.232),
            (0.328, 0.523, -0.284),
            (-0.612, -0.216, 1.071),
            (0.421, 0.416, -1.327),
        ),
        (
            catch,
            (0.067, 0.049, -0.063),
            (-0.127, 0.143, 0.194),
            (0.121, -0.164, -0.31),
            (0.183, -0.394, 1.483),
            (0.041, -0.296, 0.176),
            (-0.174, -0.431, 1.273),
            (0.221, -0.691, -0.323),
        ),
        (
            tint,
            (0.038, -0.028, -0.048),
            (0.077, 0.083, 0.237),
            (0.093, 0.154, -0.192),
            (0.262, -0.428, 1.366),
            (0.143, 0.112, -0.236),
            (0.059, -0.468, 1.248),
            (0.174, -0.12, -0.084),
        ),
        (
            hit,
            (0.099, 0.091, -0.058),
            (-0.262, 0.147, 0.268),
            (-0.227, -0.19, -0.312),
            (0.586, -0.247, 1.66),
            (-0.21, 0.532, 0.306),
            (-0.38, -0.439, 1.286),
            (0.321, -0.789, -0.273),
        ),
        (
            save,
            (-0.061, -0.032, -0.154),
            (0.293, -0.102, -0.258),
            (0.224, 0.173, 0.116),
            (-0.049, -0.493, 1.196),
            (0.18, 0.391, -0.198),
            (-0.194, -0.533, 1.133),
            (0.351, -0.137, 0.121),
        ),
        (
            bud,
            (0.059, -0.048, -0.094),
            (0.208, 0.082, 0.326),
            (0.192, 0.117, -0.287),
            (0.131, -0.434, 1.28),
            (0.226, 0.127, -0.139),
            (0.016, -0.457, 1.24),
            (0.218, -0.096, -0.121),
        ),
        (
            flower,
            (0.12, 0.048, -0.037),
            (-0.143, 0.147, 0.381),
            (-0.114, -0.247, -0.179),
            (0.229, -0.376, 1.521),
            (-0.037, -0.17, -0.237),
            (0.087, -0.402, 1.62),
            (0.101, -0.379, -0.219),
        ),
        (
            light,
            (-0.039, 0.044, -0.021),
            (-0.193, -0.077, -0.07),
            (-0.239, 0.213, 0.127),
            (0.282, -0.407, 1.842),
            (-0.191, 0.337, 0.337),
            (-0.364, -0.438, 1.523),
            (0.117, -0.993, -0.381),
        ),
        (
            trace,
            (-0.068, -0.062, -0.092),
            (0.186, -0.119, -0.213),
            (0.241, 0.063, -0.269),
            (0.186, -0.439, 1.336),
            (0.121, -0.188, 0.212),
            (-0.317, -0.553, 1.021),
            (0.371, 0.813, -0.412),
        ),
        (
            scare,
            (-0.111, 0.079, -0.064),
            (-0.241, -0.187, -0.376),
            (-0.127, 0.173, 0.137),
            (0.339, -0.427, 1.769),
            (-0.183, 0.423, 0.381),
            (-0.599, -0.274, 1.173),
            (0.129, 0.347, -0.724),
        ),
        (
            fold,
            (0.083, -0.064, -0.172),
            (0.187, 0.182, 0.26),
            (0.157, -0.174, -0.293),
            (0.316, -0.427, 1.106),
            (0.297, -0.314, -0.147),
            (-0.139, -0.459, 0.911),
            (0.17, 0.224, 0.123),
        ),
        (
            shade,
            (0.046, -0.116, -0.274),
            (0.573, 0.093, 0.146),
            (0.327, 0.117, -0.294),
            (0.057, -0.598, 0.907),
            (0.817, 0.146, -0.113),
            (-0.123, -0.616, 0.783),
            (0.33, -0.027, -0.161),
        ),
    ]
    shift, tilt, look, pane_pos, angles, pen, wrist = direction(
        phrase,
        V((0.036 * step, 0, 0.007 * rest - 0.022 * step**2)),
        V((0.019 * rest + 0.043 * step**2, 0.056 * step, -0.131 * step)),
        V((0.046 * rest + 0.063 * step, 0.073 * rest, 0.158 * step)),
        origin + V((0.017 * rest, -0.118 * step, 0.023 * rest - 0.121 * step**2)),
        V((0.083 * rest + 0.144 * step, 0.13 * step, 0.171 * step)),
        stylus + V((0.026 * rest, 0.096 * step, 0.021 * rest - 0.117 * step**2)),
        V((0.126 * step, 0.118 * rest, 0.163 * step)),
    )
    key("Root", Q(), shift)
    spine = rotate(*tilt)
    key("Spine", spine)
    key("Head", rotate(*look))
    lag = (
        0.113 * step
        - 0.116 * stem
        + 0.109 * inspect
        - 0.184 * dip
        + 0.213 * stroke
        + 0.177 * turn_glass
        - 0.34 * cast
        - 0.172 * fan
        + 0.191 * catch
        - 0.096 * tint
        + 0.301 * hit
        - 0.162 * save
        - 0.148 * bud
        + 0.114 * flower
        + 0.187 * light
        - 0.121 * trace
        + 0.238 * scare
        - 0.114 * fold
        - 0.197 * shade
    )
    key("Knot", Q(X, 0.097 * rest + 0.91 * lag))
    key("Locks", Q(X, -0.097 * rest - 0.718 * lag))
    key(
        "Tresses",
        Q(Y, 0.811 * lag)
        @ Q(
            X,
            0.167 * step
            + 0.113 * dip
            + 0.229 * cast
            - 0.114 * catch
            + 0.171 * save
            - 0.132 * shade,
        ),
    )
    key("Lamp", Q(X, 0.192 * step + 0.879 * lag) @ Q(Y, -0.617 * lag))
    key("Pot", Q(X, -0.153 * step + 0.411 * lag))
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.119 * step)
            + Z * (0.087 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.261 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.169 * step
                - 0.141 * dip
                - 0.175 * cast
                - 0.157 * save
                - 0.194 * shade,
            )
            @ Q(Y, -s * (0.091 * turn_glass + 0.139 * cast + 0.123 * fold)),
            Z * max(0, -shift.z - 0.044) * 0.87,
        )
    q = rotate(*angles)

    def world(x, z):
        return pane_pos + q @ rot @ V((x, -0.012, z))

    arm(key, shift, spine, 1, q, pane_pos, "Pane")
    w = rotate(*wrist)
    for weight, x, z in [
        (stem, 0.006, -0.023),
        (stroke, -0.047 + 0.098 * min(1, max(0, (frame - 12) / 6)), -0.09),
        (tint, 0.038, -0.033),
        (bud, 0, -0.039),
        (flower, 0.004, 0.073),
    ]:
        pen = pen.lerp(world(x, z) - w @ direction_pen * 0.148, weight)
    arm(key, shift, spine, -1, w, pen, "Brush")
    key("Pane")
    key("Brush")
    # Stagger the six treads into a flight. Each step retains its
    # own departure point as the wrist sweeps clear of the glass.
    for i in range(6):
        k = f"Step.{i}"
        start = 25 + i
        if name == "Attack" and frame == start:
            out[i] = world(0, -0.09)
        u = min(1, max(0, (frame - start) / (34 - start)))
        late = max(0, frame - 34)
        target = V((0, -1.54, 1.11)) + V((0.021 * sin(i * 2), 0.164 * i, -0.139 * i))
        pos = out.get(i, pane_pos).lerp(target, u) + V(
            (
                -0.071 * sin(pi * u),
                -0.054 * late,
                0.113 * sin(pi * u) - 0.0023 * late**2,
            )
        )
        active = wind(start - 1, start, 47, 51)
        size = wind(start, start + 3, 38, 46) * (0.36 + 0.673 * u)
        key(
            k,
            rotate(
                active * (-0.983 * (1 - u) - 0.213 - 0.089 * late),
                active * (0.633 * sin(pi * u) + 0.089 * late),
                0.514 * active * (1 - u),
            ),
            active * (pos - shift - points[k]),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, size)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
