"""Dilan Mire, pack bell caster of the Graven Road. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Dilan Mire"]
# The studio scan fused the belt and arms into the draped chest.
# Retain the rig and recover his asymmetry from the measured facial points.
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


pivot = V((0, -0.049, 1.673))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.563), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.216, 0.003, 1.423), "Spine")
    joint(
        "Forearm" + k,
        (-0.319, -0.098, 1.17) if s < 0 else (0.347, -0.133, 1.175),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.129, -0.324, 1.292) if s < 0 else (0.434, -0.349, 1.398),
        "Forearm" + k,
    )
joint("Lead", (0.467, -0.39, 1.476), "Hand.1")
joint("Pair", (-0.072, -0.391, 1.334), "Hand.-1")
joint("Bell", (0.467, -0.39, 1.467), "Lead")
joint("Clapper", (0.467, -0.39, 1.351), "Bell")
joint("Cord", (0.467, -0.39, 1.223), "Clapper")
joint("Pack", (0, 0.132, 1.446), "Spine")
joint("Haversack", (-0.196, 0.389, 1.269), "Pack")
joint("Train", (0, 0.118, 1.429), "Spine")
joint("Locks", (0.04, -0.118, 1.741), "Head")
turn = Q(Z, 0.216) @ Q(X, -0.219) @ Q(Y, 0.084)
for s in (-1, 1):
    joint(f"Twin.{s}", (-0.072 + 0.012 * s, -0.391, 1.297), "Pair")
    joint(f"Ringer.{s}", (-0.072 + 0.107 * s, -0.391, 1.109 + 0.053 * s), f"Twin.{s}")
    joint(f"Chime.{s}", (-0.072 + 0.107 * s, -0.391, 1.068 + 0.053 * s), f"Ringer.{s}")
for i in range(4):
    joint(f"Note.{i}", (0, 0, 1.113), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(255)
front = paint("Pack bell caster", folder / "march-concepts/dilan_mire.webp")
back = paint("Graven Road", folder / "march-back-paintings/dilan_mire-rear.webp")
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
        lambda u, v: (309 + s * 54 + 11 * sin(tau * u), 588 - v * 47),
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
        lambda u, v: (272 + 13 * sin(6 * u), 538 - 39 * v),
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
        lambda u, v: (277 + 19 * sin(u * 6), 421 + 49 * v),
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
        lambda u, v: (309 + 29 * sin(u * 8), 304 + 84 * v),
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
        (1.422, 0.091, 0.087, -0.008),
        (1.457, 0.077, 0.072, -0.012),
        (1.492, 0.066, 0.067, -0.023),
        (1.522, 0.066, 0.07, -0.036),
        (1.644, 0.069, 0.074, -0.041),
        (1.669, 0.067, 0.071, -0.033),
    ],
    front,
    lambda u, v: (357 + 5 * sin(6 * u), 94 - 17 * v),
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
    return V((w * sin(a), -0.829 * w * cos(a), 1.001 + 0.504 * v))


cloth(
    "Ruffled shirt",
    shirt,
    57,
    29,
    front,
    lambda u, v: (345 + 15 * sin(tau * u), 191 - 51 * v),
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
        lambda u, v: (274 + 11 * sin(7 * u), 145 + 24 * v),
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
        lambda u, v: (305 + 37 * v, 199 - 15 * v + 4 * sin(6 * u)),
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
        lambda u, v: (284 + 8 * cos(6 * u), 181 + 29 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.084 * edge), v),
            52,
            4,
            front,
            lambda u, v: (281 + 9 * u, 195 + 18 * v),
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
# Dull, burnished lips catch the light on deep olive wool.
bronze = material("Bronze", (0.234, 0.107, 0.036))
bronze.metallic = 0.576
bronze.roughness = 0.583
olive = material("Matted moss", (0.086, 0.073, 0.033))
patina = material("Verdigris", (0.041, 0.122, 0.099))


def bell(p, scale):
    def at(z):
        return p + Z * (z * scale)

    spin(
        "Waist",
        p,
        [
            (a * scale, r * scale)
            for a, r in [
                (-0.004, 0),
                (-0.004, 0.014),
                (-0.023, 0.014),
                (-0.026, 0.049),
                (-0.04, 0.061),
                (-0.081, 0.068),
                (-0.122, 0.082),
                (-0.142, 0.103),
                (-0.153, 0.105),
                (-0.153, 0.094),
                (-0.135, 0.081),
                (-0.094, 0.062),
                (-0.044, 0.052),
                (-0.039, 0),
            ]
        ],
        bronze,
        31,
    )
    for z, r in [(-0.041, 0.06), (-0.058, 0.064), (-0.133, 0.092), (-0.147, 0.103)]:
        band("Bell bands", at(z), r * scale, r * scale, 0.0032 * scale, brass)
    for i in range(12):
        a = tau * i / 12
        p1 = at(-0.106) + V((0.075 * sin(a), -0.075 * cos(a), 0)) * scale
        spot(p1, 0.0045 * scale, patina if i % 3 == 0 else brass)
    band(
        "Eye",
        at(0.006),
        0.017 * scale,
        0.022 * scale,
        0.005 * scale,
        bronze,
        Q(X, pi / 2),
    )


def tongue(p, scale):
    a = p - Z * (0.119 * scale)
    line(p, a, 0.0047 * scale, iron)
    globe("Clapper", a, (0.019 * scale, 0.019 * scale, 0.029 * scale), brass, 12)


for j in range(3):

    def throat(u, v):
        a = tau * u
        r = 0.116 + 0.031 * j + 0.054 * v + 0.007 * cos(13 * a + 3 * v)
        return V(
            (
                r * sin(a),
                -0.006 - 0.948 * r * cos(a),
                1.569 - 0.019 * j - 0.066 * v - 0.036 * cos(a + 0.471 * j),
            )
        )

    cloth(
        "Lapel", throat, 56, 9, back, lambda u, v: (314 + 27 * cos(18 * u), 67 + 17 * v)
    )
    b.tube("Welt", lambda t: throat(t, 1), lambda t: 0.005, olive, 56)


def hoodbase(u, v):
    a = tau * u
    r = (
        0.146
        + 0.238 * sin(v * 1.569)
        + 0.017 * cos(19 * a + 4 * v)
        + 0.009 * sin(27 * a)
    )
    return V(
        (
            r * sin(a),
            -0.751 * r * cos(a),
            1.552
            - v * (0.291 - 0.084 * cos(a) + 0.024 * sin(9 * a) + 0.007 * cos(41 * a)),
        )
    )


cloth(
    "Yoke",
    hoodbase,
    79,
    19,
    front,
    lambda u, v: (302 + 24 * sin(11 * u + v * 2), 101 + 27 * v),
)
for i in range(54):
    p = hoodbase(i / 54, 1)
    line(p, p - Z * rng.uniform(0.008, 0.041), 0.0021, olive)
for s in (-1, 1):

    def strap(u, v):
        return V(
            (
                0.152 * s * (1 - 0.77 * v) + 0.057 * (u - 0.5),
                -0.126 - 0.129 * sin(pi * v) - 0.113 * v,
                1.459 - 0.413 * v + 0.021 * (u - 0.5),
            )
        )

    cloth("Pack straps", strap, 9, 19, front, lambda u, v: (384 + 5 * u, 155 + 58 * v))
    for edge in (0, 1):
        b.tube("Seam", lambda t: strap(edge, t), lambda t: 0.004, umber, 22)
    band(
        "Slide",
        strap(0.479, 0.471),
        0.032,
        0.021,
        0.005,
        brass,
        Q(Y, -0.309 * s) @ Q(X, pi / 2),
    )
    for j in range(5):
        spot(strap(0.526, 0.559 + 0.074 * j), 0.0046, brass)
b.bone = "Train"


def cope(u, v):
    a = (u - 0.5) * (3.611 - 0.286 * v)
    r = (
        0.206
        + 0.221 * sin(v * 1.694) ** 0.561
        + 0.023 * cos(16 * a - 5 * v)
        + 0.017 * sin(9 * a + 6 * v)
    )
    return V(
        (
            -r * sin(a),
            0.032 + 0.814 * r * cos(a),
            1.48
            - v
            * (
                0.968
                + 0.059 * sin(6 * a)
                + 0.016 * cos(28 * a)
                + 0.011 * cos(52 * a)
                - 0.184 * max(0, -cos(a))
            ),
        )
    )


cloth(
    "Fern cloak",
    cope,
    107,
    29,
    back,
    lambda u, v: (
        407 + 12 * sin(21 * u + v * 5) + 24 * v,
        142 + 201 * v + 16 * sin(18 * u),
    ),
)
for j in range(87):
    p = cope(j / 87, 1)
    line(
        p,
        p + V((0.009 * sin(j), 0.007 * cos(j), -rng.uniform(0.009, 0.053))),
        0.0021,
        olive,
    )
b.bone = "Pack"
pack = V((0, 0.336, 1.267))
profile(
    "Bell pack",
    pack,
    [
        (-0.23, 0, 0, 0),
        (-0.215, 0.201, 0.103, 0),
        (-0.169, 0.233, 0.131, 0),
        (0.144, 0.23, 0.147, 0),
        (0.181, 0.21, 0.134, 0),
        (0.191, 0, 0, 0),
    ],
    back,
    lambda u, v: (283 + 31 * cos(7 * u), 243 - 87 * v),
)
for s in (-1, 1):
    a = V((0.147 * s, -0.167, 1.413))
    c = pack + V((s * 0.151, 0.144, 0.149))
    b.tube(
        "Harness",
        lambda t: a.lerp(c, t) + Z * 0.087 * sin(pi * t),
        lambda t: 0.021,
        leather,
        29,
    )
    line(c, c - Z * 0.304, 0.017, leather)
    for j in range(3):
        spot(c + V((0, 0.018, -0.092 - 0.044 * j)), 0.007, brass)
    band("Slide", c - Z * 0.136, 0.031, 0.027, 0.006, brass, Q(X, pi / 2))


def roll(u, v):
    a = tau * u
    r = (0.129 + 0.013 * cos(14 * a + 4 * v) + 0.012 * sin(7 * a - 6 * v)) * min(
        1, 8 * v, 8 * (1 - v)
    )
    return pack + V(
        (0.667 * (v - 0.5), 0.023 + r * sin(a), 0.224 - r * cos(a) + 0.039 * cos(5 * v))
    )


cloth("Bedroll", roll, 58, 37, back, lambda u, v: (261 + 47 * sin(6 * u), 95 + 47 * v))
for x in (-0.167, 0.162):
    p = pack + V((x, 0.023, 0.224 + 0.039 * cos(5 * (x / 0.667 + 0.5))))
    for j in range(3):
        band("Rope", p + X * 0.009 * j, 0.133, 0.131, 0.006, hemp, Q(Y, pi / 2))
    line(p + 0.129 * Y, p + V((0, 0.14, -0.146)), 0.008, hemp)
for j in range(3):
    p = pack + V((0.159 + 0.093 * sin(3.84 * j), 0.172, -0.056 - 0.174 * j))
    line(p, pack + V((0.191, 0.151, 0.087)), 0.0047, hemp)
    bell(p, 0.517 + 0.063 * j)
    tongue(p - Z * 0.024, 0.517 + 0.063 * j)
b.bone = "Haversack"
p = V((-0.133, 0.501, 1.011))
profile(
    "Casting sand",
    p,
    [
        (-0.119, 0, 0, 0),
        (-0.111, 0.096, 0.081, 0),
        (-0.057, 0.117, 0.103, 0),
        (0.014, 0.105, 0.093, 0),
        (0.078, 0.053, 0.043, 0),
        (0.117, 0.026, 0.026, 0),
        (0.143, 0.057, 0.049, 0),
        (0.133, 0, 0, 0),
    ],
    back,
    lambda u, v: (295 + 23 * sin(tau * u), 319 - 66 * v),
)
band("Tie", p + Z * 0.11, 0.034, 0.031, 0.009, hemp)
line(points[b.bone], p + 0.116 * Z, 0.009, hemp)
b.bone = "Root"
for s in (-1, 1):
    p = V((0.236 * s, -0.127, 0.916))
    line(p, p + V((-0.061 * s, 0.006, 0.121)), 0.008, leather)
    bell(p, 0.516)
    tongue(p - Z * 0.023, 0.516)
b.bone = "Pack"


def flap(u, v):
    return pack + V(
        (
            0.388 * (u - 0.5),
            0.139 + 0.034 * sin(v * 2.186),
            0.092 - 0.167 * v + 0.021 * v * abs(2 * u - 1),
        )
    )


cloth("Flap", flap, 28, 13, back, lambda u, v: (263 + 61 * u, 172 + 37 * v))
b.tube("Lip", lambda t: flap(t, 1), lambda t: 0.007, umber, 32)
for s in (-1, 1):
    p = flap(0.5 + 0.29 * s, 0.273)
    line(p, p - Z * 0.221, 0.014, umber)
    band("Slide", p - Z * 0.118, 0.029, 0.022, 0.005, brass, Q(X, pi / 2))
    for j in range(3):
        spot(p + V((0, 0.014, -0.147 - 0.021 * j)), 0.005, iron)
    b.bone = "Shin" + f".{s}"
    p = points["Foot" + f".{s}"]
    q = Z.rotation_difference((points[b.bone] - p).normalized())
    for j in (-1, 1):

        def bind(t):
            return p + q @ V(
                (0.092 * sin(j * 9 * t), -0.093 * cos(j * 9 * t), 0.082 + 0.216 * t)
            )

        b.tube("Wrap", bind, lambda t: 0.0086, hemp, 34)
    b.bone = "Pack"
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/dilan_mire/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.81
    return local(1.116 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Pack bell caster")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Dilan Mire", mesh)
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
    return (a.x * 627 * (1 - v) + (372 + 4 * u) * v, a.y * 627 * (1 - v) + 17 * v)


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
    lambda u, v: (372 + 4 * sin(6 * u), 40 - 13 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (373 + 4 * sin(4 * u), 34 + 5 * v)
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
b.eyes(mesh, gaze=0.571, opening=0.00468)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.105, 0.079, 0.066, 1)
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
salt = material("Salt grey", (0.18, 0.133, 0.099))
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
        chestnut if i % 5 else copper,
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
        h = rng.uniform(0.02, 0.046)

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
            lambda t: 0.0036 * (1 - t * t) + 0.00027,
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
                -(0.034 + 0.017 * cos(a * 3)) * t,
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


# A peaked rain hood with a crushed seam along the crown.
def hood(u, v):
    a = tau * u
    r = 0.121 + 0.029 * v + 0.006 * sin(11 * a + v * 4) + 0.005 * cos(17 * a - 3 * v)
    return local(
        (r + 0.023 * v) * sin(a),
        0.143 - 0.283 * v + 0.048 * v * max(0, cos(a)) ** 4,
        -0.038
        + 1.032 * r * cos(a)
        + 0.041 * max(0, cos(a)) ** 8
        - 0.006 * v
        + 0.005 * sin(7 * a - 6 * v),
    )


cloth(
    "Low hood",
    hood,
    73,
    24,
    back,
    lambda u, v: (315 + 27 * sin(tau * u), 66 - 41 * v + 7 * sin(21 * u + v * 5)),
)
cloth(
    "Rain seam",
    lambda u, v: hood(u, 0).lerp(local(0, 0.191, -0.041), v),
    64,
    9,
    back,
    lambda u, v: (314 + 23 * sin(6 * u), 54 + 17 * v),
)
for e in (0.933, 1):
    b.tube("Corded edge", lambda t: hood(t, e), lambda t: 0.005, olive, 79)
for j in range(48):
    line(hood(j / 48, 0.973), hood((j + 0.551) / 48, 0.973), 0.0019, hemp)
b.tube("Peak", lambda t: hood(0, t), lambda t: 0.005, olive, 32)
globe("Hair", local(0, 0.021, 0.053), (0.108, 0.112, 0.073), chestnut, 21, turn)
for j in range(29):
    a = tau * j / 29

    def fringe(t):
        return local(
            0.073 * cos(a) + 0.008 * sin(11 * t + j),
            -0.058 - 0.05 * t + 0.007 * cos(9 * t + j),
            0.103 + 0.012 * sin(a * 3) - 0.054 * t + 0.014 * cos(11 * t + j * 0.31),
        )

    b.tube(
        "Heavy locks",
        fringe,
        lambda t: 0.0048 * (1 - 0.943 * t),
        chestnut if j % 6 else salt,
        19,
    )
for s in (-1, 1):
    for j in range(13):

        def wave(t):
            return local(
                -0.027 + s * 0.092 * t + 0.013 * sin(8 * t + j * 0.37),
                -0.089 - 0.013 * sin(pi * t) + 0.032 * t * t + 0.004 * cos(j),
                0.094 + 0.012 * cos(8 * t + j * 0.24) - 0.051 * t * t,
            )

        b.tube(
            "Fringe",
            wave,
            lambda t: 0.005 * (1 - 0.842 * t),
            copper if j % 3 == 0 else chestnut,
            17,
        )
# The lead bell and two cast mates swing on individual pivots.
lead = points["Lead"]
pair = points["Pair"]
b.bone = "Bell"
p = points[b.bone]
line(p, p - 0.103 * Z, 0.007, hemp)
bell(p - 0.119 * Z, 1.049)
b.bone = "Clapper"
tongue(points[b.bone], 1.066)
b.bone = "Cord"
p = points[b.bone]
b.tube(
    "Braid",
    lambda t: p + V((0.006 * sin(11 * t), 0.007 * sin(8 * t), -0.233 * t)),
    lambda t: 0.0031,
    hemp,
    19,
)
spot(p - Z * 0.229, 0.008, leather)
b.bone = "Pair"
line(pair, pair - Z * 0.057, 0.012, hemp)
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Twin" + k
    a = points[b.bone]
    line(pair, a, 0.006, hemp)
    p = points["Ringer" + k]
    for j in (-1, 1):
        b.tube(
            "Twisted rope",
            lambda t: a.lerp(p, t)
            + V((j * 0.003 * cos(22 * t), j * 0.003 * sin(22 * t), 0)),
            lambda t: 0.0036,
            hemp,
            34,
        )
    b.bone = "Ringer" + k
    bell(p, 0.853 - 0.057 * s)
    b.bone = "Chime" + k
    tongue(points[b.bone], 0.853 - 0.057 * s)
for s in (-1, 1):
    b.bone = f"Hand.{s}"
    a = lead if s > 0 else pair
    p = a + V((0.029 * s, 0.019, 0.003))
    line(points[b.bone], p, 0.031, flesh)
    globe("Palm", p, (0.031, 0.028, 0.047), flesh, 17)
    for j in range(4):

        def wrap(t):
            x = 3.529 * t - 1.051
            return a + V(
                (
                    s * 0.029 * cos(x),
                    -0.028 * sin(x),
                    0.021 * (j - 1.5) + 0.006 * sin(2 * t) - 0.008 * t,
                )
            )

        b.tube(
            "Curled knuckles",
            wrap,
            lambda t: 0.011 * (1 - 0.123 * t + 0.093 * cos(11 * t)),
            flesh,
            18,
        )
        spot(wrap(1), 0.009, flesh)
        line(wrap(0.171), p, 0.009, flesh)
        line(wrap(0.709) - Y * 0.009, wrap(0.806) - Y * 0.009, 0.0041, hemp)

    def thumb(t):
        return a + V(
            (
                (0.019 - 0.047 * t) * s,
                0.024 - 0.038 * t * t,
                0.014 + 0.033 * sin(pi * t) + 0.016 * t,
            )
        )

    b.tube("Thumb", thumb, lambda t: 0.013 - 0.0012 * t, flesh, 16)
    spot(thumb(1), 0.011, flesh)
    line(a + Z * 0.043, a - Z * 0.031, 0.009, hemp)
    band("Loop", a + Z * 0.052, 0.014, 0.015, 0.0047, hemp, Q(X, pi / 2))
# Sound travels in pairs. Dots of gold pick out the two harmonics.
chord = material("Chime", (0.891, 0.475, 0.113))
chord.use_nodes = True
node = chord.node_tree.nodes.get("Principled BSDF")
node.inputs["Emission Color"].default_value = (1, 0.486, 0.067, 1)
node.inputs["Emission Strength"].default_value = 0.761
for i in range(4):
    b.bone = f"Note.{i}"
    a = points[b.bone]
    r = 0.129 + 0.033 * (i // 2)

    def wave(t):
        angle = tau * t
        radius = r + 0.019 * cos(7 * angle)
        return a + V((radius * sin(angle), 0.016 * sin(7 * angle), radius * cos(angle)))

    b.tube("Wave", wave, lambda t: 0.0067 if i < 2 else 0.0034, chord, 85)
    for j in range(14):
        p = wave(j / 14)
        spot(p, 0.011 if i < 2 else 0.008, chord if j % 2 else brass)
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


counts = dict(Idle=108, Move=42, Attack=70, Hit=22, Victory=82, Yield=62)
out = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 70, b / 70, c / 70, d / 70)

    test = beat("Idle", 0.027, 0.2, 0.247, 0.468)
    ear = beat("Idle", 0.287, 0.566, 0.706, 0.968)
    hush = wind(0, 8, 11, 18)
    single = wind(9, 17, 18, 25)
    answer = wind(16, 24, 25, 32)
    raised = wind(23, 30, 31, 36)
    peal = wind(30, 36, 38, 45)
    recoil = wind(37, 45, 47, 55)
    catch = wind(46, 55, 56, 63)
    calm = wind(55, 63, 65, 70)
    hit = beat("Hit", 0, 0.149, 0.204, 0.473)
    stagger = beat("Hit", 0.164, 0.441, 0.537, 0.903)
    right = beat("Hit", 0.511, 0.793, 0.829, 1)
    call = beat("Victory", 0.016, 0.177, 0.199, 0.397)
    reply = beat("Victory", 0.173, 0.366, 0.397, 0.578)
    both = beat("Victory", 0.334, 0.543, 0.641, 0.803)
    listen = beat("Victory", 0.579, 0.789, 0.851, 0.961)
    smile = beat("Victory", 0.789, 0.989)
    jar = beat("Yield", 0.017, 0.147, 0.218, 0.511)
    burden = beat("Yield", 0.143, 0.501)
    kneel = beat("Yield", 0.369, 0.873)
    # Ask the lead bell a question and let the two pack bells
    # answer. A final unison downbeat sends their paired notes out.
    phrase = [
        (
            test,
            (-0.057, -0.037, -0.057),
            (0.159, -0.121, -0.211),
            (0.261, 0.164, -0.319),
            (0.303, -0.492, 1.473),
            (0.112, 0.211, -0.299),
            (-0.246, -0.51, 1.213),
            (0.171, -0.16, -0.304),
        ),
        (
            ear,
            (0.083, 0.031, -0.024),
            (-0.124, 0.128, 0.234),
            (-0.151, -0.271, 0.073),
            (0.329, -0.184, 1.754),
            (-0.247, 0.311, 0.214),
            (-0.172, -0.391, 1.242),
            (0.111, -0.19, 0.088),
        ),
        (
            hush,
            (-0.067, -0.054, -0.093),
            (0.22, -0.109, -0.191),
            (0.326, 0.184, -0.126),
            (0.143, -0.477, 1.178),
            (0.189, -0.143, -0.221),
            (-0.113, -0.517, 1.324),
            (0.187, 0.123, 0.163),
        ),
        (
            single,
            (0.091, 0.041, -0.044),
            (-0.184, 0.126, 0.231),
            (-0.09, -0.223, 0.14),
            (0.552, -0.279, 1.742),
            (-0.243, 0.237, 0.32),
            (-0.064, -0.471, 1.187),
            (0.176, -0.211, 0.177),
        ),
        (
            answer,
            (-0.108, -0.047, -0.067),
            (0.131, -0.176, -0.292),
            (0.184, 0.143, -0.451),
            (0.247, -0.591, 1.194),
            (0.34, -0.218, -0.212),
            (-0.391, -0.414, 1.676),
            (-0.242, -0.173, -0.237),
        ),
        (
            raised,
            (0.019, 0.082, -0.063),
            (-0.261, 0.047, 0.14),
            (-0.156, 0.182, -0.246),
            (0.42, -0.201, 1.838),
            (-0.382, 0.177, 0.287),
            (-0.503, -0.19, 1.737),
            (-0.341, -0.166, -0.331),
        ),
        (
            peal,
            (-0.092, -0.217, -0.187),
            (0.417, -0.12, -0.238),
            (-0.226, 0.157, -0.023),
            (0.109, -0.942, 1.276),
            (0.351, 0.139, -0.317),
            (-0.231, -0.904, 1.212),
            (0.284, -0.191, 0.153),
        ),
        (
            recoil,
            (0.138, 0.051, -0.108),
            (-0.137, 0.178, 0.291),
            (-0.124, -0.208, -0.372),
            (0.613, -0.413, 1.41),
            (-0.192, 0.213, 0.311),
            (-0.036, -0.534, 1.429),
            (-0.184, -0.132, 0.129),
        ),
        (
            catch,
            (-0.064, -0.071, -0.129),
            (0.258, -0.11, -0.211),
            (0.26, 0.112, -0.083),
            (0.123, -0.477, 1.109),
            (0.166, -0.191, -0.278),
            (-0.299, -0.56, 1.154),
            (0.214, -0.157, 0.143),
        ),
        (
            calm,
            (0.038, 0.029, -0.044),
            (-0.099, 0.082, 0.157),
            (0.141, -0.114, -0.216),
            (0.371, -0.384, 1.351),
            (-0.094, 0.123, 0.137),
            (-0.153, -0.416, 1.357),
            (-0.141, -0.171, -0.153),
        ),
        (
            hit,
            (0.139, 0.096, -0.092),
            (-0.287, 0.214, 0.394),
            (-0.236, -0.171, -0.39),
            (0.687, -0.106, 1.578),
            (-0.291, 0.443, 0.537),
            (-0.262, -0.483, 1.43),
            (-0.376, -0.23, -0.124),
        ),
        (
            stagger,
            (-0.131, -0.087, -0.163),
            (0.312, -0.217, -0.361),
            (0.276, 0.12, -0.178),
            (0.144, -0.566, 1.264),
            (0.209, -0.211, -0.321),
            (-0.539, -0.391, 0.947),
            (0.283, -0.421, -0.516),
        ),
        (
            right,
            (0.061, 0.038, -0.096),
            (-0.118, 0.149, 0.163),
            (0.167, 0.146, -0.339),
            (0.33, -0.432, 1.441),
            (-0.193, 0.11, 0.186),
            (-0.164, -0.482, 1.128),
            (0.117, 0.218, 0.216),
        ),
        (
            call,
            (0.082, 0.038, -0.042),
            (-0.163, 0.133, 0.391),
            (-0.127, -0.167, 0.257),
            (0.634, -0.317, 1.729),
            (-0.243, 0.441, 0.413),
            (-0.083, -0.514, 1.162),
            (0.157, 0.327, 0.271),
        ),
        (
            reply,
            (-0.141, -0.039, -0.078),
            (0.172, -0.199, -0.417),
            (-0.142, 0.239, -0.321),
            (0.101, -0.517, 1.213),
            (0.146, -0.291, -0.311),
            (-0.613, -0.312, 1.651),
            (-0.296, -0.43, -0.236),
        ),
        (
            both,
            (0.044, 0.067, -0.021),
            (-0.237, 0.126, 0.187),
            (-0.192, 0.132, -0.321),
            (0.463, -0.196, 1.879),
            (-0.321, 0.34, 0.214),
            (-0.391, -0.148, 1.875),
            (-0.268, -0.331, -0.198),
        ),
        (
            listen,
            (0.078, -0.041, -0.069),
            (0.109, 0.13, 0.312),
            (0.186, -0.316, 0.197),
            (0.362, -0.264, 1.63),
            (-0.117, 0.214, 0.262),
            (-0.207, -0.446, 1.153),
            (0.162, -0.181, 0.136),
        ),
        (
            smile,
            (-0.04, 0.026, -0.026),
            (-0.113, -0.067, -0.214),
            (-0.069, 0.132, -0.271),
            (0.286, -0.462, 1.371),
            (0.142, -0.213, -0.111),
            (-0.089, -0.472, 1.331),
            (0.113, 0.164, 0.211),
        ),
        (
            jar,
            (-0.131, 0.077, -0.09),
            (-0.217, -0.226, -0.389),
            (-0.137, 0.212, 0.373),
            (0.36, -0.331, 1.626),
            (-0.293, 0.257, 0.431),
            (-0.623, -0.237, 1.343),
            (-0.224, -0.346, -0.276),
        ),
        (
            burden,
            (0.108, -0.103, -0.19),
            (0.27, 0.141, 0.217),
            (0.267, -0.129, -0.307),
            (0.371, -0.422, 1.172),
            (0.221, -0.153, -0.141),
            (-0.184, -0.489, 0.939),
            (0.339, 0.123, 0.163),
        ),
        (
            kneel,
            (0.031, -0.184, -0.319),
            (0.587, 0.132, -0.126),
            (0.318, 0.131, -0.119),
            (0.147, -0.758, 0.657),
            (0.377, -0.187, -0.157),
            (-0.144, -0.737, 0.743),
            (0.396, 0.213, 0.219),
        ),
    ]
    shift, tilt, gaze, high, grip, low, wrist = direction(
        phrase,
        V((0.059 * step, 0, 0.009 * rest - 0.034 * step**2)),
        V((0.029 * rest + 0.118 * step**2, 0.083 * step, -0.161 * step)),
        V((0.041 * rest + 0.071 * step, 0.052 * rest, 0.149 * step)),
        lead + V((0.023 * rest, -0.103 * step, 0.021 * rest - 0.121 * step**2)),
        V((-0.142 * step, 0.141 * rest, 0.126 * step)),
        pair + V((-0.027 * rest, 0.093 * step, 0.013 * rest + 0.047 * step**2)),
        V((0.107 * step, -0.095 * rest, 0.149 * step)),
    )
    key("Root", Q(), shift)
    spine = rotate(*tilt)
    key("Spine", spine)
    key("Head", rotate(*gaze))
    lag = (
        0.146 * step
        - 0.127 * test
        + 0.156 * ear
        - 0.167 * hush
        + 0.313 * single
        - 0.295 * answer
        + 0.422 * raised
        - 0.47 * peal
        + 0.271 * recoil
        - 0.174 * catch
        + 0.11 * calm
        + 0.327 * hit
        - 0.241 * stagger
        + 0.134 * right
        + 0.226 * call
        - 0.238 * reply
        + 0.319 * both
        - 0.183 * listen
        + 0.114 * smile
        + 0.318 * jar
        - 0.167 * burden
        - 0.227 * kneel
    )
    key("Locks", Q(X, 0.063 * rest - 0.673 * lag))
    key(
        "Train",
        Q(
            X,
            0.053 * rest
            + 0.143 * step**2
            + 0.122 * hush
            + 0.147 * answer
            + 0.213 * peal
            + 0.146 * catch
            + 0.174 * stagger
            + 0.147 * reply
            + 0.16 * burden
            - 0.257 * kneel,
        )
        @ Q(Z, -0.448 * lag),
    )
    key("Pack", Q(X, 0.034 * rest + 0.076 * step**2 - 0.16 * lag) @ Q(Y, 0.187 * lag))
    key("Haversack", Q(X, -0.134 * step - 0.636 * lag) @ Q(Y, 0.438 * lag))
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.151 * step)
            + Z * (0.098 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.337 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.219 * step
                - 0.134 * hush
                - 0.181 * peal
                - 0.132 * stagger
                - 0.172 * kneel,
            )
            @ Q(Y, -s * (0.127 * raised + 0.138 * peal + 0.153 * burden)),
            Z * max(0, -shift.z - 0.039) * 0.684,
        )
    q = rotate(*grip)
    w = rotate(*wrist)
    arm(key, shift, spine, 1, q, high, "Lead")
    arm(key, shift, spine, -1, w, low, "Pair")
    key("Lead")
    key("Pair")
    # The clappers outrun the mouth on the rebound. Vary the period
    # with the length of the suspension cord and damp the ringing.
    pulse = (
        0.177 * step
        + 0.181 * test
        - 0.231 * ear
        + 0.394 * wind(9, 15, 17, 23)
        - 0.552 * wind(15, 21, 22, 27)
        + 0.413 * wind(22, 29, 31, 36)
        - 0.761 * wind(30, 35, 36, 42)
        + 0.681 * wind(36, 41, 42, 48)
        - 0.432 * wind(43, 48, 49, 56)
        + 0.213 * wind(51, 56, 57, 64)
        + 0.39 * hit
        - 0.232 * stagger
        + 0.394 * call
        - 0.367 * reply
        + 0.474 * both
        - 0.21 * listen
        + 0.292 * jar
        - 0.178 * burden
    )
    angle = Q(X, pulse - 0.451 * lag) @ Q(Y, 0.452 * lag)
    key("Bell", q.inverted() @ angle)
    key("Clapper", Q(X, -0.764 * pulse) @ Q(Y, 0.491 * lag))
    key("Cord", Q(X, -0.111 * step + 0.614 * lag) @ Q(Y, 0.471 * pulse))
    mouths = [high + q @ (points["Bell"] - lead) - angle @ Z * 0.266]
    for s in (-1, 1):
        k = f".{s}"
        axis = Q(X, 0.79 * pulse + 0.341 * lag + 0.109 * s * step) @ Q(
            Y, -s * (0.037 + 0.214 * abs(lag))
        )
        key("Twin" + k, w.inverted() @ axis)
        swing = Q(X, -0.786 * pulse + 0.183 * s * lag) @ Q(Y, -0.338 * s * lag)
        key("Ringer" + k, axis.inverted() @ swing)
        key("Chime" + k, Q(X, pulse * 0.764) @ Q(Y, 0.434 * s * lag))
        mouths.append(
            low
            + w @ (points["Twin" + k] - pair)
            + axis @ (points["Ringer" + k] - points["Twin" + k])
            - swing @ Z * 0.122
        )
    for i in range(4):
        k = f"Note.{i}"
        start = 33 + i
        if name == "Attack" and frame == start:
            out[i] = mouths[i % 2]
        u = min(1, max(0, (frame - start) / (41 - start)))
        late = max(0, frame - 41)
        dest = V((0, -1.71, 1.14)) + V(
            (-0.196 * (i % 2), 0.146 * (i // 2) + 0.047 * (i % 2), -0.097 * (i % 2))
        )
        pos = out.get(i, high).lerp(dest, u) + V(
            (0.117 * sin(pi * u), -0.061 * late, 0.114 * sin(pi * u) + 0.007 * late)
        )
        active = wind(start - 1, start, 55, 59)
        size = (
            wind(start, start + 4, 45, 54)
            * (0.487 + 0.809 * u + 0.024 * late)
            * (0.712 if i > 1 else 1)
        )
        key(
            k,
            rotate(
                active * (0.541 * (1 - u) + 0.076 * late),
                active * (1.049 * u + 0.061 * late),
                active * (0.091 * i + 0.17 * sin(pi * u)),
            ),
            active * (pos - shift - points[k]),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, size)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
