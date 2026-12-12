"""Damar Root, drain tile finder in the Hearthmere Underways. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Damar Root"]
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


pivot = V((0, -0.049, 1.669))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.559), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.228, -0.012, 1.412), "Spine")
    joint(
        "Forearm" + k,
        (-0.367, -0.064, 1.12) if s < 0 else (0.372, -0.045, 1.126),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.211, -0.326, 1.201) if s < 0 else (0.207, -0.345, 1.225),
        "Forearm" + k,
    )
joint("Fork", (0, -0.531, 1.147), "Hand.-1")
joint("Satchel", (-0.239, -0.061, 1.055), "Root")
joint("Flask", (-0.089, -0.227, 1.019), "Root")
joint("Train", (0, 0.191, 1.351), "Spine")
joint("Locks", (0, -0.103, 1.728), "Head")
turn = Q(Z, 0.238) @ Q(X, -0.18) @ Q(Y, -0.112)
for i in range(7):
    joint(f"Tile.{i}", (0, 0, 1.093), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(176)
front = paint("Drain tile finder", folder / "march-concepts/damar_root.webp")
back = paint("Underways", folder / "march-back-paintings/damar_root-rear.webp")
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
        lambda u, v: (311 + s * 76 + 11 * sin(tau * u), 588 - v * 47),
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
        lambda u, v: (186 + 9 * sin(6 * u), 523 - 36 * v),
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
        lambda u, v: (205 + 13 * sin(u * 6), 441 + 36 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k

    # Layers of frayed linen flare beneath a split belt.
    def flap(u, v):
        a = s * (0.108 + 0.093 * v + (u if s > 0 else 1 - u) * 3.06 - 0.061 * v)
        w = (
            0.251
            + 0.074 * v
            + 0.013 * cos(18 * a - 4 * v)
            + 0.009 * sin(a * 31 + 3 * v)
        )
        z = 1.069 - v * (
            0.548
            + 0.028 * sin(3 * a)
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
        lambda u, v: (292 + 19 * sin(u * 8), 297 + 118 * v),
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
        0.237,
        0.211,
        0.021,
        umber if not j else leather,
    )
for s in (-1, 1):
    b.tube(
        "Crossed belt",
        lambda t: V(
            (
                s * 0.242 * sin(pi * (t - 0.5)),
                -0.225 * sin(pi * t),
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
        (1.644, 0.088, 0.083, -0.041),
        (1.669, 0.087, 0.081, -0.033),
    ],
    front,
    lambda u, v: (264 + 6 * sin(6 * u), 97 - 17 * v),
)


def shirt(u, v):
    a = u * tau
    w = (
        0.211
        + 0.043 * sin(pi * v * 0.98)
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
    lambda u, v: (254 + 9 * sin(tau * u), 207 - 59 * v),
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
            + 0.019 * sin(v * 2.367)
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
        lambda u, v: (228 + 12 * sin(12 * u) + 7 * sin(9 * v), 184 + 28 * v),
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
        lambda u, v: (218 + 31 * v, 229 + 8 * v + 4 * sin(6 * u)),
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
        lambda u, v: (220 + 8 * cos(6 * u), 201 + 17 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.084 * edge), v),
            52,
            4,
            front,
            lambda u, v: (218 + 12 * u, 202 + 13 * v),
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
# Ochre felt opens at the crook of his right arm. The upper hood travels
# with the temples while the lower flounces move with his shoulders.
ochre = material("Mustard wool", (0.201, 0.083, 0.022))
ivory = material("Warm white glaze", (0.781, 0.679, 0.527))
ivory.roughness = 0.146
for j in range(4):

    def fold(u, v):
        a = tau * u
        r = 0.137 + 0.037 * j + 0.046 * v + 0.009 * cos(9 * a + v * 2 + j)
        return V(
            (
                r * sin(a),
                -0.006 - r * 0.941 * cos(a),
                1.574
                - 0.029 * j
                - 0.056 * v
                - 0.058 * cos(a + 0.7 * j)
                + 0.009 * sin(6 * a),
            )
        )

    cloth(
        "Fold",
        fold,
        66,
        11,
        front,
        lambda u, v: (274 + 33 * sin(11 * u + v * 4), 108 + 26 * v + 11 * cos(27 * u)),
    )
    b.tube("Edge", lambda t: fold(t, 1), lambda t: 0.008, ochre, 71)


def cape(u, v):
    a = tau * u
    r = 0.152 + 0.284 * sin(v * 1.56) + 0.016 * sin(14 * a + v * 5)
    return V(
        (
            r * sin(a),
            -0.81 * r * cos(a),
            1.55 - v * (0.314 - 0.101 * cos(a - 0.79) + 0.013 * cos(15 * a)),
        )
    )


cloth("Yoke", cape, 79, 19, back, lambda u, v: (303 + 46 * sin(tau * u), 84 + 81 * v))
b.tube("Turned hem", lambda t: cape(t, 1), lambda t: 0.009, ochre, 73)
for j in range(3):
    p = cape(0.958, 0.469 + j * 0.127)
    band("Brooch", p, 0.019, 0.021, 0.004, brass, Q(X, pi / 2))
    line(p - 0.019 * X, p + 0.019 * X, 0.003, brass)
b.bone = "Train"


def fall(u, v):
    a = (u - 0.5) * (3.164 - 0.58 * v)
    r = (
        0.218
        + 0.234 * sin(1.563 * v**0.584)
        + 0.024 * sin(16 * a + 3 * v)
        + 0.013 * cos(25 * a - 4 * v)
    )
    return V(
        (
            -r * sin(a),
            0.063 + 0.764 * r * cos(a),
            1.483
            - v
            * (
                0.976
                - 0.479 * exp(-4.23 * a * a)
                + 0.075 * sin(4 * a)
                + 0.033 * cos(19 * a)
                + 0.012 * sin(41 * a)
                + 0.008 * cos(87 * a)
            ),
        )
    )


cloth(
    "Drain cape",
    fall,
    111,
    26,
    back,
    lambda u, v: (
        263 + 13 * sin(23 * u + v * 11) - 26 * v + 6 * sin(18 * v),
        174 + 199 * v,
    ),
)
for i in range(63):
    a = fall(i / 63, 1)
    line(a, a + V((0.009 * sin(i), 0, -rng.uniform(0.007, 0.041))), 0.0023, ochre)
b.bone = "Spine"
for s in (-1, 1):

    def belt(u, v):
        return V(
            (
                0.189 - 0.435 * v + 0.066 * (u - 0.5),
                s * (0.201 + 0.033 * sin(pi * v) + (0.141 if s > 0 else 0)),
                1.438 - 0.417 * v + 0.059 * (u - 0.5),
            )
        )

    cloth(
        "Strap",
        belt,
        11,
        32,
        front,
        lambda u, v: (285 + 11 * u - 48 * v, 146 + 111 * v),
    )
    for edge in (0, 1):
        b.tube("Seam", lambda t: belt(edge, t), lambda t: 0.005, leather, 34)
    band(
        "Slide",
        belt(0.5, 0.416),
        0.044,
        0.021,
        0.007,
        iron,
        Q(Y, -0.706) @ Q(X, pi / 2),
    )
    for j in range(7):
        spot(belt(0.5, 0.51 + j * 0.064), 0.005, brass)
b.bone = "Train"
for j in range(4):

    def fold_back(u, v):
        return (
            fall(0.171 + 0.658 * u, 0.073 + 0.067 * j + 0.111 * v)
            + Y * (0.014 + 0.018 * sin(pi * v))
            + Z * (0.087 * abs(2 * u - 1))
        )

    cloth(
        "Layers",
        fold_back,
        57,
        9,
        back,
        lambda u, v: (313 + 48 * cos(17 * u), 93 + 47 * v),
    )
    b.tube("Fold", lambda t: fold_back(t, 1), lambda t: 0.0057, ochre, 53)
b.bone = "Satchel"
p = points[b.bone] + V((-0.114, -0.067, -0.194))
q = Q(Z, -0.922) @ Q(Y, -0.098)
profile(
    "Plumber bag",
    p,
    [
        (-0.122, 0, 0, 0),
        (-0.111, 0.141, 0.06, 0),
        (0.095, 0.132, 0.079, 0),
        (0.111, 0.128, 0.062, 0),
    ],
    front,
    lambda u, v: (186 + 31 * sin(tau * u), 381 - 65 * v),
    27,
    q,
)
for s in (-1, 1):
    line(points[b.bone], p + q @ V((s * 0.122, 0, 0.107)), 0.016, leather)
    line(
        p + q @ V((s * 0.068, -0.077, 0.103)),
        p + q @ V((s * 0.068, -0.077, -0.082)),
        0.012,
        umber,
    )


def lid(u, v):
    return p + q @ V(
        (
            0.271 * (u - 0.5),
            -0.079 - 0.008 * sin(pi * v),
            0.119 - 0.127 * v + 0.039 * abs(2 * u - 1),
        )
    )


cloth("Flap", lid, 21, 11, front, lambda u, v: (153 + 49 * u, 313 + 32 * v))
b.tube("Lip", lambda t: lid(t, 1), lambda t: 0.006, umber, 23)
band("Buckle", lid(0.5, 0.981), 0.026, 0.021, 0.005, brass, q @ Q(X, pi / 2))
for s in (-1, 1):
    d = p + q @ X * (s * 0.037)
    r = q @ Q(Y, 0.168 * s)
    profile(
        "Scored spare",
        d,
        [
            (0, 0.034, 0.034, 0),
            (0.259, 0.029, 0.029, 0),
            (0.259, 0.023, 0.023, 0),
            (0.102, 0.024, 0.024, 0),
        ],
        front,
        lambda u, v: (168 + 9 * sin(6 * u), 303 - 19 * v),
        21,
        r,
    )
    band("Lip", d + r @ Z * 0.259, 0.026, 0.026, 0.004, hemp, r)
b.bone = "Flask"
p = points[b.bone] + V((0, -0.059, -0.162))
spin(
    "Bottle",
    p,
    [
        (-0.068, 0),
        (-0.068, 0.039),
        (-0.029, 0.054),
        (0.023, 0.052),
        (0.047, 0.028),
        (0.078, 0.021),
        (0.081, 0.03),
        (0.093, 0.03),
        (0.095, 0.019),
        (0.049, 0.019),
    ],
    hemp,
)
band("Rim", p + 0.089 * Z, 0.027, 0.027, 0.006, brass)
for s in (-1, 1):
    b.tube(
        "Handle",
        lambda t: p + V((s * (0.021 + 0.044 * sin(pi * t)), 0, 0.081 - 0.079 * t)),
        lambda t: 0.005,
        hemp,
        21,
    )
    line(points[b.bone], p + V((0.051 * s, 0, 0.047)), 0.004, leather)
b.bone = "Root"
for j in range(6):
    band(
        "Coil",
        V((0.282 + j * 0.011, -0.069, 0.828 - 0.013 * j)),
        0.094 + 0.006 * j,
        0.166 + 0.012 * j,
        0.009,
        hemp,
        Q(Z, 1.02) @ Q(X, pi / 2),
    )
line(V((0.229, -0.049, 1.016)), V((0.358, -0.087, 0.991)), 0.017, leather)


def tab(u, v):
    return V(
        (
            0.142 * (u - 0.5) - 0.047 * v,
            -0.243 - 0.039 * v + 0.013 * cos(13 * u + v * 4),
            1.023 - v * (0.513 + 0.047 * cos(6 * u) + 0.013 * sin(37 * u)),
        )
    )


cloth("Linen wipe", tab, 29, 18, front, lambda u, v: (248 + 16 * u, 369 + 66 * v))
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/damar_root/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 1.935
    return local(1.162 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Drain tile finder")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Damar Root", mesh)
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
    return (a.x * 627 * (1 - v) + (264 + 4 * u) * v, a.y * 627 * (1 - v) + 32 * v)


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
    lambda u, v: (264 + 4 * sin(6 * u), 55 - 13 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (265 + 4 * sin(4 * u), 49 + 5 * v)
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
    mesh.vertices[i].co -= turn @ (Y * (0.0085 if i in (33, 133) else 0.0112))
b.eyes(mesh, gaze=0.555, opening=0.00413)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.114, 0.084, 0.072, 1)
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
salt = material("Salt grey", (0.158, 0.131, 0.114))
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
        lambda t: 0.0097 * (1 - t * t) + 0.00061,
        chestnut if i % 3 else copper,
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
                    0.009 + 0.00053 * i - 0.007 * t**3 + 0.004 * sin(pi * t),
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
                0.003 * sin(t * 5 + a),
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
globe("Hair", local(0, 0.008, 0.059), (0.104, 0.113, 0.069), chestnut, 25, turn)
for i in range(34):
    a = i * 2.399

    def wisps(t):
        return local(
            0.063 * sin(a) + 0.028 * sin(9 * t + a),
            0.029 - 0.126 * t,
            0.096 + 0.024 * sin(pi * t) + 0.013 * cos(11 * t + i) - 0.044 * t**4,
        )

    b.tube(
        "Wave", wisps, lambda t: 0.007 * (1 - t * t), chestnut if i % 3 else copper, 22
    )


def hood(u, v):
    a = tau * u
    r = 0.147 + 0.023 * v + 0.007 * cos(9 * a + 2 * v) + 0.006 * sin(13 * a - 4 * v)
    return local(
        r * sin(a),
        0.145 - 0.279 * v + 0.128 * max(0, cos(a)) ** 2 * v,
        -0.044 + 1.161 * r * cos(a) + 0.009 * sin(5 * a),
    )


cloth(
    "Ochre hood",
    hood,
    68,
    21,
    back,
    lambda u, v: (
        381 + 14 * sin(21 * u) + 7 * cos(9 * v),
        168 + 32 * v + 14 * cos(8 * u),
    ),
)
b.tube("Hood edge", lambda t: hood(t, 1), lambda t: 0.007, ochre, 81)
cloth(
    "Seamed back",
    lambda u, v: hood(u, 0).lerp(local(0, 0.167, -0.044), v),
    58,
    9,
    back,
    lambda u, v: (300 + 21 * sin(6 * u), 93 + 23 * v),
)
for j in range(38):
    p = hood(j / 38, 1)
    line(p, p + V((0.003 * sin(j), -0.007, -0.007)), 0.0017, hemp)
# Wet, broken locks cling to the brow under the hood.
for i in range(47):
    x = 0.084 * cos(i * 2.399)

    def damp(t):
        return local(
            x - 0.019 * t + 0.013 * sin(8 * t + i),
            -0.041 - 0.073 * t + 0.026 * (x / 0.084) ** 2 + 0.007 * cos(9 * t + i),
            0.111 - 0.061 * t + 0.015 * cos(7 * t + i),
        )

    b.tube(
        "Fringe",
        damp,
        lambda t: 0.0064 * (1 - 0.881 * t),
        copper if i % 4 == 0 else chestnut,
        19,
    )
for i in range(11):

    def tangled(t):
        return local(
            -0.027 - 0.033 * t + 0.008 * cos(9 * t + i * 0.213),
            -0.077 - 0.029 * sin(t * 2.8) + 0.002 * sin(i),
            0.093 - 0.093 * t + 0.002 * cos(i),
        )

    b.tube(
        "Loose curl",
        tangled,
        lambda t: 0.0036 * (1 - 0.901 * t),
        copper if i % 6 == 0 else chestnut,
        16,
    )
origin = points["Fork"]
b.bone = "Fork"
globe("Elbow", origin, (0.026, 0.025, 0.028), ivory)
for s in (-1, 1):
    d = V((0.278 * s, 0.192, 0.108 + 0.013 * s))
    q = Z.rotation_difference(d.normalized())
    l = d.length
    spin(
        "Sounding ceramic",
        origin,
        [
            (0, 0.018),
            (0.05, 0.016),
            (l - 0.016, 0.015),
            (l - 0.013, 0.022),
            (l, 0.022),
            (l, 0.012),
            (l - 0.047, 0.012),
        ],
        ivory,
        24,
        q,
    )
    for j in range(3):
        band("Seal", origin + d * (0.249 + 0.021 * j), 0.017, 0.017, 0.0027, brass, q)
    spin("Bore", origin + d * 0.941, [(0, 0), (0, 0.013)], ink, 16, q)
    b.bone = "Hand" + f".{s}"
    p = origin + d * 0.713
    side = V((d.y * s, -abs(d.x), 0)).normalized()
    up = d.normalized().cross(side) * -s
    palm = p - 0.039 * side
    line(points[b.bone], palm, 0.032, flesh)
    globe("Palm", palm, (0.048, 0.037, 0.046), flesh, 21, q)
    for j in range(4):

        def knuckle(t):
            a = -1.323 + 3.793 * t
            return (
                p
                + d.normalized() * (0.021 * (j - 1.5))
                + (0.031 * side * sin(a) - 0.032 * up * cos(a))
            )

        b.tube(
            "Wrapped finger",
            knuckle,
            lambda t: 0.011 * (1 - 0.122 * t + 0.059 * sin(17 * t)),
            flesh,
            19,
        )
        spot(knuckle(1), 0.0097, flesh)
        line(knuckle(0.117), palm, 0.009, flesh)

    def thumb(t):
        return (
            p
            + 0.039 * d.normalized() * (1.21 - t)
            + 0.039 * up * (0.535 + 0.567 * sin(pi * t))
            + side * (-0.039 + 0.067 * t)
        )

    b.tube("Thumb", thumb, lambda t: 0.014 - 0.003 * t, flesh, 14)
    spot(thumb(1), 0.011, flesh)
    b.bone = "Fork"
aqua = material("Damp slip", (0.093, 0.289, 0.301))
for i in range(7):
    b.bone = f"Tile.{i}"
    p = points[b.bone]
    r = 0.127 if not i else 0.069
    q = Q(Y, pi / 4) @ Q(X, pi / 2)
    spin(
        "Drain tile",
        p,
        [(-0.011, 0), (-0.011, r * 0.913), (0, r), (0.012, r * 0.919), (0.012, 0)],
        ivory,
        4,
        q,
    )
    for s in (-1, 1):
        band("Drain", p + Y * (s * 0.012), r * 0.49, r * 0.49, 0.006, aqua, q)
        for j in range(4):
            a = q @ V((sin(pi * j / 2), cos(pi * j / 2), 0))
            line(
                p + Y * (s * 0.012) + a * r * 0.128,
                p + Y * (s * 0.012) + a * r * 0.782,
                0.0041,
                aqua,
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


counts = dict(Idle=98, Move=40, Attack=64, Hit=20, Victory=78, Yield=58)
out = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 64, b / 64, c / 64, d / 64)

    listen = beat("Idle", 0.023, 0.267, 0.363, 0.564)
    dip = beat("Idle", 0.327, 0.541, 0.701, 0.972)
    tilt = wind(0, 8, 11, 17)
    probe = wind(9, 17, 19, 26)
    lift = wind(18, 26, 27, 33)
    ring = wind(26, 32, 35, 43)
    echo = wind(33, 43, 45, 54)
    settle = wind(44, 54, 56, 64)
    hit = beat("Hit", 0, 0.196, 0.22, 0.563)
    recover = beat("Hit", 0.197, 0.506, 0.558, 0.999)
    search = beat("Victory", 0.021, 0.221, 0.263, 0.49)
    find = beat("Victory", 0.252, 0.467, 0.551, 0.753)
    raise_fork = beat("Victory", 0.503, 0.742, 0.802, 0.961)
    nod = beat("Victory", 0.774, 0.977)
    lose = beat("Yield", 0, 0.19, 0.229, 0.538)
    drain = beat("Yield", 0.179, 0.619)
    empty = beat("Yield", 0.528, 0.977)
    # Scan across the floor. The fork rises suddenly when it finds
    # the drain, then dips to strike a note in the hollow tiles.
    phrase = [
        (
            listen,
            (-0.058, 0.041, -0.021),
            (-0.107, -0.091, -0.174),
            (-0.067, -0.114, -0.459),
            (-0.154, -0.518, 1.314),
            (0.178, 0.124, -0.274),
        ),
        (
            dip,
            (0.061, -0.037, -0.063),
            (0.19, 0.091, 0.196),
            (0.312, 0.107, -0.177),
            (0.132, -0.636, 1.081),
            (0.192, -0.131, 0.156),
        ),
        (
            tilt,
            (-0.067, -0.047, -0.088),
            (0.227, -0.114, -0.196),
            (0.349, 0.232, -0.141),
            (-0.224, -0.647, 0.991),
            (0.324, 0.271, -0.331),
        ),
        (
            probe,
            (0.142, -0.161, -0.206),
            (0.432, 0.203, 0.304),
            (0.282, -0.231, -0.187),
            (0.273, -0.926, 0.703),
            (0.568, -0.327, 0.457),
        ),
        (
            lift,
            (0.059, 0.073, -0.047),
            (-0.249, 0.115, 0.217),
            (-0.192, 0.171, -0.529),
            (0.128, -0.532, 1.695),
            (-0.391, -0.216, 0.196),
        ),
        (
            ring,
            (-0.119, -0.192, -0.158),
            (0.341, -0.157, -0.21),
            (-0.157, 0.113, 0.097),
            (-0.038, -1.123, 1.052),
            (0.324, 0.098, -0.094),
        ),
        (
            echo,
            (0.087, 0.032, -0.073),
            (-0.156, 0.163, 0.217),
            (-0.137, -0.124, -0.379),
            (0.157, -0.583, 1.321),
            (-0.313, -0.126, 0.253),
        ),
        (
            settle,
            (-0.033, -0.032, -0.067),
            (0.089, -0.069, -0.083),
            (0.121, -0.167, -0.131),
            (-0.067, -0.531, 1.132),
            (0.153, 0.184, -0.103),
        ),
        (
            hit,
            (0.128, 0.109, -0.081),
            (-0.303, 0.258, 0.323),
            (-0.219, 0.161, -0.516),
            (0.347, -0.5, 1.45),
            (-0.148, -0.61, 0.418),
        ),
        (
            recover,
            (-0.073, -0.047, -0.149),
            (0.235, -0.116, -0.216),
            (0.331, -0.192, 0.103),
            (-0.136, -0.579, 1.039),
            (0.19, 0.379, -0.286),
        ),
        (
            search,
            (-0.14, -0.082, -0.149),
            (0.42, -0.194, -0.416),
            (0.306, 0.218, -0.109),
            (-0.413, -0.776, 0.754),
            (0.426, 0.327, -0.548),
        ),
        (
            find,
            (0.13, -0.063, -0.124),
            (0.218, 0.194, 0.324),
            (0.192, -0.146, -0.218),
            (0.306, -0.683, 0.992),
            (0.23, -0.313, 0.476),
        ),
        (
            raise_fork,
            (0.074, 0.052, -0.024),
            (-0.206, 0.106, 0.161),
            (-0.164, -0.147, -0.167),
            (0.124, -0.431, 1.917),
            (-1.04, 0.103, 0.161),
        ),
        (
            nod,
            (0.023, -0.047, -0.074),
            (0.138, 0.033, -0.118),
            (0.316, 0.121, -0.157),
            (0.022, -0.545, 1.189),
            (0.091, 0.077, -0.216),
        ),
        (
            lose,
            (-0.127, 0.119, -0.114),
            (-0.246, -0.201, -0.293),
            (-0.164, -0.159, 0.36),
            (-0.251, -0.513, 1.453),
            (-0.267, 0.513, -0.428),
        ),
        (
            drain,
            (0.137, -0.093, -0.226),
            (0.194, 0.236, 0.218),
            (0.313, -0.153, -0.319),
            (0.234, -0.736, 0.821),
            (0.319, 0.296, 0.431),
        ),
        (
            empty,
            (0.097, -0.143, -0.341),
            (0.648, 0.172, -0.139),
            (0.281, 0.124, -0.117),
            (0.057, -0.926, 0.398),
            (0.601, 0.213, -0.149),
        ),
    ]
    shift, tilt_body, look, center, grip, _, _ = direction(
        phrase,
        V((0.039 * step, 0, 0.009 * rest - 0.029 * step**2)),
        V((0.021 * rest + 0.061 * step**2, 0.041 * step, -0.117 * step)),
        V((0.041 * rest + 0.056 * step, 0.076 * rest, 0.137 * step)),
        origin
        + V(
            (
                -0.104 * step,
                -0.019 * rest - 0.036 * step**2,
                0.018 * rest + 0.046 * step**2,
            )
        ),
        V((0.114 * step, 0.089 * rest + 0.111 * step, -0.163 * step)),
        V(),
        V(),
    )
    key("Root", Q(), shift)
    spine = rotate(*tilt_body)
    key("Spine", spine)
    key("Head", rotate(*look))
    lag = (
        0.116 * step
        + 0.135 * listen
        - 0.113 * dip
        + 0.167 * tilt
        - 0.287 * probe
        + 0.343 * lift
        - 0.39 * ring
        + 0.214 * echo
        - 0.114 * settle
        + 0.304 * hit
        - 0.173 * recover
        - 0.206 * search
        + 0.174 * find
        + 0.28 * raise_fork
        - 0.123 * nod
        + 0.231 * lose
        - 0.173 * drain
        - 0.307 * empty
    )
    key("Locks", Q(X, 0.078 * rest + 0.861 * lag))
    key("Flask", Q(X, 0.167 * step + 0.987 * lag) @ Q(Y, 0.73 * lag))
    key("Satchel", Q(X, 0.106 * step - 0.713 * lag))
    key(
        "Train",
        Q(
            X,
            0.031 * rest
            + 0.126 * step**2
            + 0.214 * probe
            + 0.417 * ring
            + 0.316 * recover
            + 0.234 * search
            + 0.087 * drain
            - 0.173 * empty,
        )
        @ Q(Z, -lag * 0.637),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.144 * step)
            + Z * (0.106 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.327 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.227 * step
                - 0.167 * probe
                - 0.158 * ring
                - 0.116 * recover
                - 0.212 * empty,
            )
            @ Q(Y, -s * (0.089 * probe + 0.138 * ring + 0.117 * drain)),
            Z * max(0, -shift.z - 0.033) * 0.66,
        )
    q = rotate(*grip)
    for _ in range(7):
        for s in (-1, 1):
            k = f".{s}"
            a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
            shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
            delta = center + q @ (h - origin) - shoulder
            limit = (c - a).length + (h - c).length - 0.008
            if delta.length > limit:
                center -= delta.normalized() * (delta.length - limit)
    for s in (-1, 1):
        k = f".{s}"
        target = center + q @ (points["Hand" + k] - origin)
        local = points["Spine"] + spine.inverted() @ (target - points["Spine"] - shift)
        reach(
            key,
            ["Arm" + k, "Forearm" + k, "Hand" + k],
            local,
            V((s * 0.751, 0.097, -1)),
            spine.inverted() @ q,
        )
    key("Fork")
    for i in range(7):
        k = f"Tile.{i}"
        start = 29 + i % 2
        if name == "Attack" and frame == start:
            out[i] = center
        u = min(1, max(0, (frame - start) / 8))
        late = max(0, frame - start - 8)
        dest = V((0, -1.63, 1.08))
        if i:
            dest += V(
                (
                    0.238 * sin(tau * i / 6),
                    0.087 * sin(i * 2.73),
                    0.227 * cos(tau * i / 6),
                )
            )
        pos = out.get(i, center).lerp(dest, u) + V(
            (0.087 * sin(pi * u), -0.062 * late, 0.148 * sin(pi * u) - 0.005 * late**2)
        )
        active = wind(start - 1, start, start + 18, start + 21)
        size = wind(start, start + 3, start + 10, start + 16) * (0.53 + 0.801 * u)
        key(
            k,
            rotate(
                active * (0.746 * (1 - u) + 0.123 * late),
                active * (pi * u + 0.217 * late),
                active * 0.491 * sin(pi * u),
            ),
            active * (pos - shift - points[k]),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, size)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
