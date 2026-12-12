"""Juna Hem, water-mark reader in the Hearthmere Underways. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Juna Hem"]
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


pivot = V((0, -0.049, 1.612))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.502), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.18, -0.011, 1.359), "Spine")
    joint(
        "Forearm" + k,
        (-0.245, -0.168, 1.137) if s < 0 else (0.364, -0.117, 1.137),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.085, -0.377, 1.241) if s < 0 else (0.312, -0.37, 1.281),
        "Forearm" + k,
    )
joint("Level", (0.368, -0.433, 1.32), "Hand.1")
joint("Chalk", (-0.027, -0.421, 1.296), "Hand.-1")
joint("Pail", (-0.232, -0.109, 1.021), "Root")
joint("Train", (0, 0.179, 1.301), "Spine")
joint("Locks", (-0.071, -0.062, 1.638), "Head")
joint("Tresses", (0, 0.05, 1.601), "Head")
turn = Q(Z, 0.396) @ Q(X, -0.209) @ Q(Y, -0.098)
for i in range(3):
    joint(f"Flood.{i}", (0, 0, 1.102), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(177)
front = paint("Water-mark reader", folder / "march-concepts/juna_hem.webp")
back = paint("Underways", folder / "march-back-paintings/juna_hem-rear.webp")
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
        lambda u, v: (310 + s * 39 + 11 * sin(tau * u), 588 - v * 47),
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
        lambda u, v: (231 + 9 * sin(6 * u), 523 - 36 * v),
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
        lambda u, v: (329 + 13 * sin(u * 6), 434 + 42 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k

    # Layers of frayed linen flare beneath a split belt.
    def flap(u, v):
        a = s * (0.108 + 0.093 * v + (u if s > 0 else 1 - u) * 3.06 - 0.061 * v)
        w = (
            0.228
            + 0.136 * v
            + 0.013 * cos(18 * a - 4 * v)
            + 0.009 * sin(a * 31 + 3 * v)
        )
        z = 1.069 - v * (
            0.871
            + 0.017 * sin(3 * a)
            + 0.04 * cos(4 * a)
            + 0.008 * sin(25 * a)
            + 0.004 * cos(48 * a)
        )
        return V((w * sin(a), -0.86 * w * cos(a), z))

    obj = cloth(
        "Linen skirt",
        flap,
        39,
        13,
        back,
        lambda u, v: (323 + 37 * sin(u * 8), 274 + 143 * v),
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
        0.209,
        0.184,
        0.021,
        umber if not j else leather,
    )
for s in (-1, 1):
    b.tube(
        "Crossed belt",
        lambda t: V(
            (
                s * 0.209 * sin(pi * (t - 0.5)),
                -0.194 * sin(pi * t),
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
        (1.587, 0.069, 0.074, -0.041),
        (1.612, 0.067, 0.071, -0.033),
    ],
    front,
    lambda u, v: (305 + 4 * sin(6 * u), 98 - 12 * v),
)


def shirt(u, v):
    a = u * tau
    w = (
        0.167
        + 0.042 * sin(pi * v * 0.98)
        - 0.106 * v**8
        + 0.012 * sin(16 * a + 3 * v)
        + 0.007 * sin(27 * a - 8 * v)
    )
    return V((w * sin(a), -0.829 * w * cos(a), 1.001 + 0.451 * v))


cloth(
    "Ruffled shirt",
    shirt,
    57,
    29,
    front,
    lambda u, v: (322 + 8 * sin(tau * u), 207 - 59 * v),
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
            0.079
            + 0.022 * sin(v * 2.367)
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
        lambda u, v: (249 + 9 * sin(13 * u), 167 + 31 * v),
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
        lambda u, v: (317 + 31 * v, 204 - 17 * v + 4 * sin(6 * u)),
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
        lambda u, v: (264 + 8 * cos(6 * u), 201 + 17 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.084 * edge), v),
            52,
            4,
            front,
            lambda u, v: (253 + 11 * u, 202 + 13 * v),
        )
    b.tube("Inner seam", lambda t: cuff(t, 0.01), lambda t: 0.014, umber, 47)
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, linen, 52)
    globe("Wrist", wrist, (0.035, 0.036, 0.036), flesh, 15)
    for i in (-1, 1):
        b.tube(
            "Wrist tendon",
            lambda t: c.lerp(wrist, t) + q @ V((i * 0.012, -0.043 + 0.016 * t, 0)),
            lambda t: 0.0032 * sin(t * pi),
            flesh,
            15,
        )
b.bone = "Spine"
# Water marks carried down the dress as nested embroidered bands.
flax = material("Wet flax", (0.213, 0.151, 0.109))
chalk = material("Chalk", (0.841, 0.791, 0.699))
for s in (-1, 1):
    b.bone = f"Apron.{s}"
    for j in range(2):

        def drape(u, v):
            a = s * ((u if s > 0 else 1 - u) * 3.26 - 0.078)
            r = (
                0.229
                + 0.011 * j
                + (0.176 + 0.057 * j) * v
                + 0.016 * sin(22 * a + v * 6)
                + 0.012 * cos(16 * a - 5 * v)
            )
            return V(
                (
                    r * sin(a),
                    -0.833 * r * cos(a),
                    1.023
                    - v
                    * (
                        0.666
                        - 0.191 * j
                        - 0.031 * s
                        + 0.047 * cos(5 * a)
                        + 0.011 * sin(29 * a)
                        + 0.157 * j * max(0, -cos(a))
                    ),
                )
            )

        obj = cloth(
            "Underskirt",
            drape,
            52,
            14,
            front,
            lambda u, v: (
                (333 + 13 * sin(17 * u), 435 + 49 * v)
                if j == 0
                else (325 + 12 * sin(27 * u), 296 + 106 * v)
            ),
        )
        g = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.537) * 2.42))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        for k in range(2):
            b.tube(
                "Embroidery",
                lambda t: drape(t, 0.94 + 0.028 * k + 0.011 * cos(89 * t)),
                lambda t: 0.003,
                flax,
                87,
            )
        if j:
            for i in range(24):
                b.tube(
                    "Mesh",
                    lambda t: drape((i + t) / 24, 1) + Z * (-0.024 * sin(pi * t)),
                    lambda t: 0.002,
                    flax,
                    6,
                )
                a = drape(i / 24, 1)
                line(a, a - Z * rng.uniform(0.012, 0.066), 0.002, flax)
b.bone = "Spine"
for i in range(4):

    def cowl(u, v):
        a = tau * u
        r = 0.117 + 0.024 * i + 0.047 * v + 0.008 * cos(14 * a + 3 * v + i)
        return V(
            (
                r * sin(a),
                -0.012 - r * cos(a),
                1.498
                - 0.027 * i
                - 0.058 * v
                - 0.067 * cos(a - 0.62 * i)
                - 0.109 * max(0, cos(a)) ** 3
                + 0.007 * sin(9 * a + i),
            )
        )

    cloth(
        "Cowl", cowl, 55, 9, back, lambda u, v: (318 + 33 * sin(tau * u), 106 + 43 * v)
    )
    b.tube("Selvage", lambda t: cowl(t, 1), lambda t: 0.006, flax, 79)


def shawl(u, v):
    a = tau * u
    r = 0.129 + 0.202 * sin(v * 1.561) + 0.014 * cos(18 * a + 5 * v)
    return V(
        (
            r * sin(a),
            -0.783 * r * cos(a),
            1.46
            - v
            * (
                0.273
                - 0.107 * cos(a + 0.963)
                + 0.127 * max(0, -cos(a))
                + 0.021 * sin(11 * a)
            ),
        )
    )


cloth(
    "Mottled shawl",
    shawl,
    79,
    16,
    back,
    lambda u, v: (310 + 38 * sin(tau * u), 141 + 52 * v),
)


def lace(surface, count):
    for i in range(count):
        b.tube(
            "Loop",
            lambda t: surface((i + t) / count, 1) - Z * 0.031 * sin(pi * t),
            lambda t: 0.0019,
            flax,
            6,
        )
        a = surface(i / count, 1)
        h = rng.uniform(0.017, 0.061)
        b.tube(
            "Thread",
            lambda t: a + V((0.004 * sin(6 * t + i), 0.007 * sin(8 * t + i), -h * t)),
            lambda t: 0.002,
            flax,
            6,
        )


lace(shawl, 55)
b.bone = "Train"


def mantle(u, v):
    a = (u - 0.5) * 3.176
    r = (
        0.213
        + 0.253 * sin(v * 1.519) ** 0.71
        + 0.023 * cos(17 * a + 4 * v)
        + 0.018 * sin(26 * a - v * 7)
    )
    return V(
        (
            -r * sin(a),
            0.063 + 0.774 * r * cos(a),
            1.414
            - v * (0.746 + 0.241 * sin(a) + 0.087 * cos(6 * a) + 0.011 * cos(38 * a)),
        )
    )


cloth(
    "Hemmed wrap",
    mantle,
    79,
    19,
    back,
    lambda u, v: (256 + 18 * sin(17 * u) - 31 * v, 213 + 192 * v),
)
lace(mantle, 37)
for j in range(2):

    def fall(u, v):
        return (
            mantle(u, 0.079 + (0.42 + 0.217 * j) * v)
            + Y * ((0.094 - 0.039 * j) * sin(v * pi * 0.601))
            + Z * (0.107 * sin(5 * u + j) * v + 0.013 * cos(43 * u))
        )

    cloth(
        "Fold",
        fall,
        66,
        12,
        back,
        lambda u, v: (301 + 24 * cos(16 * u + v * 5), 143 + 112 * v),
    )
    lace(fall, 24)
b.bone = "Spine"
for s in (-1, 1):

    def strap(u, v):
        return V(
            (
                0.118 - 0.378 * v + 0.048 * (u - 0.5),
                s
                * (
                    (0.119 if s < 0 else 0.154)
                    + (0.137 if s < 0 else 0.244) * sin(pi * v)
                ),
                1.406 - 0.359 * v + 0.039 * (u - 0.5),
            )
        )

    cloth(
        "Bandolier",
        strap,
        12,
        29,
        front,
        lambda u, v: (348 + 8 * u - 57 * v, 267 + 31 * v),
    )
    for edge in (0, 1):
        b.tube("Seam", lambda t: strap(edge, t), lambda t: 0.004, leather, 37)
    for j in range(6):
        spot(strap(0.51, 0.474 + 0.076 * j), 0.005, brass)
    band(
        "Slide",
        strap(0.521, 0.342),
        0.031,
        0.019,
        0.004,
        brass,
        Q(Y, -0.778) @ Q(X, pi / 2),
    )
b.bone = "Pail"
p = points[b.bone] + V((-0.076, -0.097, -0.239))
profile(
    "Copper pot",
    p,
    [
        (-0.096, 0, 0, 0),
        (-0.096, 0.078, 0.078, 0),
        (0.091, 0.071, 0.071, 0),
        (0.097, 0.065, 0.065, 0),
        (0.037, 0.06, 0.06, 0),
    ],
    front,
    lambda u, v: (280 + 9 * cos(6 * u), 352 - 19 * v),
)
for h in (-0.093, 0.078, 0.093):
    band("Pail band", p + Z * h, 0.076, 0.076, 0.006, brass)
for s in (-1, 1):
    a = p + V((s * 0.071, 0, 0.067))
    line(points[b.bone], a, 0.005, iron)
    spot(a, 0.008, brass)
spin("Water", p, [(0.061, 0), (0.061, 0.066)], iron)
for i in range(4):
    spin(
        "Spare chalk",
        p + V((0.03 * cos(i * 2), 0.018 * sin(i * 2), 0.062)),
        [(0, 0.008), (0.074, 0.008), (0.074, 0)],
        chalk,
        12,
        Q(Y, 0.516 * sin(i)),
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
        (folder / "march-source-final/juna_hem/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 1.949
    return local(1.042 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Water-mark reader")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Juna Hem", mesh)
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
    return (a.x * 627 * (1 - v) + (315 + 4 * u) * v, a.y * 627 * (1 - v) + 23 * v)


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
    lambda u, v: (315 + 4 * sin(6 * u), 46 - 13 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (316 + 4 * sin(4 * u), 40 + 5 * v)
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
b.eyes(mesh, gaze=0.563, opening=0.0052)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.126, 0.095, 0.078, 1)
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
    r = (0.108 + 0.005 * cos(15 * a + v * 6) + 0.006 * sin(19 * a - 4 * v)) * cos(h)
    return local(
        r * sin(a),
        0.012 - 1.114 * r * cos(a),
        -0.016 + 0.086 * cos(a) * cos(h) + 0.123 * sin(h),
    )


b.grid("Hair", crown, 62, 22, chestnut)
for s in (-1, 1):
    for i in range(21):

        def pin(t):
            a = -0.314 + s * (3.512 * t + 0.047 * sin(t * 22 + i))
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
knot = local(-0.033, 0.134, -0.032)
globe("Knot", knot, (0.061, 0.07, 0.062), chestnut, 21)
for i in range(19):
    q = turn @ Q(Z, i * 0.748) @ Q(Y, 0.296 * sin(2 * i))
    band(
        "Coil",
        knot + Z * 0.029 * cos(i),
        0.062 + 0.011 * sin(i * 4),
        0.059,
        0.006,
        chestnut if i % 5 else copper,
        q,
    )
for j in range(15):
    q = turn @ Q(Y, 0.93 * j) @ Q(X, 0.112 * sin(j * 4))

    def knot_curl(t):
        a = tau * t
        return knot + q @ V(
            (0.077 * cos(a), 0.071 * sin(a), 0.037 * cos(j) + 0.012 * cos(5 * a + j))
        )

    b.tube(
        "Loose coil",
        knot_curl,
        lambda t: 0.0028 + 0.0014 * cos(11 * t),
        chestnut if j % 5 else copper,
        27,
    )
band("Knot", knot - 0.034 * Y, 0.055, 0.049, 0.005, umber, turn @ Q(X, pi / 2))
b.bone = "Locks"
for s in (-1, 1):
    for j in range(10):

        def wisp(t):
            return local(
                0.084 * s + 0.012 * sin(17 * t + 0.43 * j) + 0.014 * s * t,
                -0.077 + 0.014 * cos(17 * t + 0.27 * j) + 0.065 * t,
                0.068 - t * (0.163 + 0.05 * sin(3 * j)) + 0.011 * sin(12 * t + j),
            )

        b.tube(
            "Wisp",
            wisp,
            lambda t: 0.003 * (1 - 0.874 * t),
            copper if j % 6 == 0 else chestnut,
            19,
        )
for j in range(8):

    def fringe(t):
        return local(
            0.056 - 0.127 * t + 0.007 * sin(11 * t + j),
            -0.082 - 0.019 * sin(pi * t) + 0.003 * cos(9 * t + j),
            0.111 - 0.073 * t + 0.017 * sin(5 * t + 0.18 * j),
        )

    b.tube(
        "Parting",
        fringe,
        lambda t: 0.0037 * (1 - 0.69 * t),
        copper if j == 0 else chestnut,
        17,
    )
origin = points["Level"]
rot = Q(Z, -0.369) @ Q(Y, 0.073) @ Q(X, -0.079)


def board(x, y, z):
    return origin + rot @ V((x, y, z))


def beam(point, width, depth, length, dye):
    def surf(u, v):
        j = round(u * 24)
        section = (
            [(-1 + 2 * k / 6, -1) for k in range(6)]
            + [(1, -1 + 2 * k / 6) for k in range(6)]
            + [(1 - 2 * k / 6, 1) for k in range(6)]
            + [(-1, 1 - 2 * k / 6) for k in range(6)]
        )
        x, y = section[j % 24]
        h = min(1, v * 24, (1 - v) * 24)
        return point + rot @ V((x * width * h, y * depth * h, length * (v - 0.5)))

    cloth("Flood rule", surf, 12, 22, front, dye)


b.bone = "Level"
beam(
    board(0.243, 0, -0.374),
    0.202,
    0.019,
    1.492,
    lambda u, v: (448 + 26 * sin(tau * u), 486 - 286 * v),
)
for i in (0, 1):
    x = 0.041 + 0.403 * i
    beam(
        board(x, 0, -0.371),
        0.022,
        0.027,
        1.546,
        lambda u, v: (527 + 13 * sin(6 * u) + 39 * v, 473 - 413 * v),
    )
    for z in (0.331, -1.083, -0.47):
        spot(board(x, -0.027, z), 0.009, iron)
        spot(board(x, 0.027, z), 0.009, iron)
    for j in (0, 1):
        line(
            board(x - 0.021 + j * 0.042, -0.027, 0.369),
            board(x - 0.021 + j * 0.042, -0.027, -1.116),
            0.003,
            umber,
        )
    beam(
        board(0.243, 0, 0.356 - 1.466 * i),
        0.185,
        0.026,
        0.051,
        lambda u, v: (419 + 82 * v, 546 + 9 * sin(6 * u)),
    )
line(board(0.319, -0.021, 0.317), board(0.319, -0.021, -1.084), 0.0018, chalk)
for j in range(49):
    z = 0.299 - 0.028 * j
    w = 0.172 if j % 8 == 0 else 0.081 if j % 4 == 0 else 0.033
    line(
        board(0.318, -0.022, z),
        board(0.318 - w, -0.022, z + 0.003 * sin(j)),
        0.0023 if j % 8 == 0 else 0.0014,
        chalk,
    )
    if j % 8 == 0:
        for n in range(1 + j // 8):
            line(
                board(0.111, -0.021, z - 0.017 * n),
                board(0.126, -0.021, z - 0.017 * n + 0.007),
                0.0017,
                chalk,
            )
for j in range(3):
    z = 0.141 - 0.347 * j
    b.tube(
        "Flood record",
        lambda t: board(0.102 + 0.293 * t, -0.023, z + 0.006 * sin(t * 28 + j)),
        lambda t: 0.0035 * (1 + 0.271 * sin(t * 47)),
        chalk,
        31,
    )
for s in (-1, 1):
    line(board(0.034, 0, 0.067 * s), board(-0.021, 0, 0.067 * s), 0.011, brass)
    spot(board(-0.021, 0, 0.067 * s), 0.011, brass)
line(board(-0.021, 0, 0.068), board(-0.021, 0, -0.068), 0.013, umber)
b.bone = "Hand.1"
p = board(-0.021, 0, 0)
globe("Palm", board(-0.044, 0.021, 0), (0.031, 0.028, 0.049), flesh, 17, rot)
line(points[b.bone], board(-0.044, 0.021, 0), 0.029, flesh)
for i in range(4):

    def curl(t):
        a = t * 3.47 - 1.267
        return board(
            -0.021 + 0.027 * sin(a), -0.027 * cos(a), 0.019 * (i - 1.5) + 0.008 * t
        )

    b.tube(
        "Grip",
        curl,
        lambda t: 0.0104 * (1 - 0.148 * t + 0.054 * cos(t * 13)),
        flesh,
        17,
    )
    spot(curl(1), 0.009, flesh)
    line(curl(0.1), board(-0.044, 0.021, 0), 0.009, flesh)
b.tube(
    "Thumb",
    lambda t: board(-0.056 + 0.042 * t, 0.017 + 0.017 * sin(t * pi), 0.006 + 0.058 * t),
    lambda t: 0.0127 - 0.002 * t,
    flesh,
    14,
)
spot(board(-0.014, 0.017, 0.064), 0.011, flesh)
b.bone = "Chalk"
stylus = points[b.bone]
direction_pen = V((0.826, -0.398, 0.346)).normalized()
nib = Z.rotation_difference(direction_pen)
spin(
    "Chalk stick",
    stylus,
    [(-0.068, 0), (-0.068, 0.009), (0.054, 0.009), (0.063, 0.005), (0.064, 0)],
    chalk,
    16,
    nib,
)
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
river = material("Canal", (0.056, 0.218, 0.229))
green = material("Glacial water", (0.23, 0.571, 0.551))
for j in range(3):
    b.bone = f"Flood.{j}"
    p = points[b.bone]

    def crest(u, v):
        x = 2 * u - 1
        w = 0.391 - j * 0.054
        return p + V(
            (
                x * w,
                0.129 * x * x + 0.031 * sin(x * 14 + j) + 0.086 * v,
                0.047 * sin(x * 11 + j * 2)
                + 0.016 * sin(x * 37)
                + 0.116 * (v - 0.5) * (1 - x * x),
            )
        )

    b.grid("Flood line", crest, 47, 6, river)
    for i in range(4):
        b.tube(
            "White water",
            lambda t: crest(t, i * 0.297) + Z * 0.008 * sin(t * 28 + i),
            lambda t: 0.003 + 0.009 * max(0, sin(pi * t)),
            green if i < 3 else chalk,
            47,
        )
    for i in range(22):
        a = crest(i / 22, 1) + V((0, 0.048 * sin(3 * i), rng.uniform(0.016, 0.081)))
        globe("Spray", a, (0.007, 0.012, 0.014), green if i % 4 else chalk, 8)
b.bone = "Level"
for z in (0.264, -0.921):
    beam(
        board(0.24, 0.033, z),
        0.187,
        0.013,
        0.044,
        lambda u, v: (456 + 54 * v, 544 + 11 * sin(6 * u)),
    )
    for x in (0.107, 0.39):
        spot(board(x, 0.047, z), 0.007, iron)
line(board(0.382, 0.039, 0.272), board(0.097, 0.039, -0.917), 0.021, umber)
band(
    "Hanger", board(0.216, 0.041, 0.175), 0.036, 0.051, 0.004, brass, rot @ Q(X, pi / 2)
)
line(board(0.221, 0.038, 0.263), board(0.218, 0.043, 0.211), 0.006, leather)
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


counts = dict(Idle=106, Move=38, Attack=68, Hit=19, Victory=80, Yield=60)
out = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 68, b / 68, c / 68, d / 68)

    mark = beat("Idle", 0.049, 0.262, 0.389, 0.596)
    compare = beat("Idle", 0.368, 0.619, 0.702, 0.973)
    aim = wind(0, 7, 11, 17)
    trace = wind(8, 16, 19, 25)
    draw = wind(17, 24, 25, 30)
    tip = wind(24, 30, 32, 41)
    surge = wind(31, 38, 42, 51)
    right = wind(42, 51, 53, 61)
    read = wind(53, 61, 62, 68)
    hit = beat("Hit", 0, 0.157, 0.222, 0.536)
    recover = beat("Hit", 0.216, 0.509, 0.581, 0.997)
    low = beat("Victory", 0.019, 0.218, 0.244, 0.453)
    high = beat("Victory", 0.213, 0.434, 0.463, 0.642)
    show = beat("Victory", 0.424, 0.641, 0.723, 0.882)
    swear = beat("Victory", 0.716, 0.958)
    stumble = beat("Yield", 0, 0.178, 0.226, 0.543)
    kneel = beat("Yield", 0.162, 0.596)
    lean = beat("Yield", 0.416, 0.933)
    # Draw the marks on the rule. Turn the board on its edge,
    # pulling the water out and across the courtyard with the chalk.
    phrase = [
        (
            mark,
            (0.064, -0.041, -0.047),
            (0.138, 0.101, 0.368),
            (0.222, -0.142, -0.102),
            (0.213, -0.381, 1.306),
            (-0.012, -0.063, -0.246),
            (0.218, -0.529, 1.243),
            (0.142, 0.218, 0.117),
        ),
        (
            compare,
            (-0.038, 0.031, -0.027),
            (-0.141, -0.061, 0.211),
            (-0.119, -0.089, 0.183),
            (0.347, -0.421, 1.419),
            (0.013, 0.019, -0.237),
            (-0.069, -0.391, 1.421),
            (0.141, -0.863, 0.283),
        ),
        (
            aim,
            (0.089, -0.031, -0.038),
            (0.157, 0.109, 0.292),
            (0.213, 0.118, -0.132),
            (0.233, -0.371, 1.391),
            (0.051, -0.096, -0.329),
            (0.165, -0.474, 1.414),
            (0.089, 0.163, 0.132),
        ),
        (
            trace,
            (0.124, -0.074, -0.118),
            (0.241, 0.156, 0.499),
            (0.29, -0.207, -0.267),
            (0.137, -0.411, 1.373),
            (0.103, 0.072, -0.351),
            (0.269, -0.634, 1.181),
            (0.11, 0.473, -0.093),
        ),
        (
            draw,
            (0.131, 0.061, -0.067),
            (-0.224, 0.179, 0.444),
            (-0.163, 0.167, -0.539),
            (0.377, -0.283, 1.552),
            (-0.363, -0.354, 0.061),
            (0.183, -0.414, 1.476),
            (0.181, -0.426, -0.247),
        ),
        (
            tip,
            (-0.113, -0.127, -0.11),
            (0.198, -0.146, -0.418),
            (-0.071, 0.187, 0.166),
            (0.198, -0.72, 1.396),
            (-0.612, -0.123, 0.329),
            (-0.266, -0.613, 1.286),
            (0.176, 0.318, -0.721),
        ),
        (
            surge,
            (-0.154, -0.183, -0.182),
            (0.346, -0.164, -0.627),
            (-0.112, 0.197, 0.331),
            (0.054, -0.853, 1.236),
            (-0.832, 0.051, 0.542),
            (-0.673, -0.444, 1.071),
            (0.296, 0.413, -1.032),
        ),
        (
            right,
            (0.074, 0.047, -0.077),
            (-0.137, 0.121, 0.211),
            (0.034, -0.181, -0.287),
            (0.426, -0.304, 1.461),
            (-0.164, -0.246, 0.081),
            (-0.109, -0.427, 1.383),
            (0.137, -0.577, 0.174),
        ),
        (
            read,
            (0.043, -0.048, -0.061),
            (0.141, 0.062, 0.164),
            (0.279, 0.087, -0.174),
            (0.307, -0.452, 1.296),
            (-0.117, 0.039, -0.193),
            (0.103, -0.531, 1.133),
            (0.213, 0.367, 0.08),
        ),
        (
            hit,
            (-0.119, 0.083, -0.066),
            (-0.287, -0.216, -0.296),
            (-0.211, -0.138, 0.214),
            (0.291, -0.384, 1.501),
            (-0.131, -0.529, 0.286),
            (-0.523, -0.257, 1.457),
            (0.612, -0.481, -0.307),
        ),
        (
            recover,
            (0.047, -0.049, -0.161),
            (0.297, 0.074, 0.253),
            (0.216, 0.131, -0.491),
            (0.382, -0.436, 1.292),
            (-0.216, 0.063, -0.416),
            (0.031, -0.448, 1.213),
            (0.32, -0.342, 0.211),
        ),
        (
            low,
            (0.081, -0.062, -0.136),
            (0.317, 0.129, 0.291),
            (0.312, -0.121, -0.149),
            (0.184, -0.441, 1.274),
            (0.046, 0.033, -0.319),
            (0.191, -0.553, 0.976),
            (0.178, 0.493, 0.044),
        ),
        (
            high,
            (0.129, 0.042, -0.041),
            (-0.143, 0.193, 0.372),
            (-0.076, -0.162, -0.134),
            (0.211, -0.374, 1.421),
            (0.117, 0.083, -0.257),
            (0.167, -0.513, 1.539),
            (0.154, -0.526, 0.154),
        ),
        (
            show,
            (-0.103, 0.016, -0.047),
            (-0.098, -0.174, -0.391),
            (-0.137, 0.135, -0.183),
            (0.231, -0.539, 1.624),
            (-0.288, -0.152, 0.536),
            (-0.617, -0.316, 1.563),
            (0.246, -1.251, -0.41),
        ),
        (
            swear,
            (-0.054, -0.016, -0.064),
            (0.147, -0.091, -0.197),
            (0.108, 0.041, -0.257),
            (0.461, -0.343, 1.311),
            (-0.103, 0.014, 0.077),
            (-0.106, -0.334, 1.297),
            (0.091, -0.623, 0.242),
        ),
        (
            stumble,
            (0.126, 0.093, -0.083),
            (-0.239, 0.217, 0.278),
            (-0.193, -0.157, -0.381),
            (0.538, -0.256, 1.57),
            (-0.168, -0.457, 0.166),
            (-0.391, -0.442, 1.317),
            (0.337, -0.611, -0.421),
        ),
        (
            kneel,
            (0.071, -0.074, -0.178),
            (0.239, 0.087, 0.159),
            (0.318, 0.142, -0.357),
            (0.473, -0.451, 1.243),
            (-0.354, 0.122, -0.158),
            (-0.321, -0.416, 0.751),
            (0.341, 0.682, 0.186),
        ),
        (
            lean,
            (0.127, -0.116, -0.263),
            (0.527, 0.181, 0.224),
            (0.264, -0.217, -0.17),
            (0.276, -0.567, 1.182),
            (-0.267, 0.068, -0.311),
            (0.087, -0.577, 1.148),
            (0.116, 0.27, -0.036),
        ),
    ]
    shift, tilt, look, level, angles, pen, wrist = direction(
        phrase,
        V((0.041 * step, 0, 0.008 * rest - 0.022 * step**2)),
        V((0.019 * rest + 0.047 * step**2, 0.051 * step, 0.121 * step)),
        V((0.063 * rest + 0.042 * step, 0.063 * rest, -0.143 * step)),
        origin + V((0.011 * rest, 0.083 * step, 0.019 * rest + 0.041 * step**2)),
        V((0.036 * rest - 0.097 * step, 0.047 * step, 0.114 * step)),
        stylus + V((0.033 * rest, -0.113 * step, 0.033 * rest - 0.056 * step**2)),
        V((0.117 * step, 0.169 * rest, -0.211 * step)),
    )
    key("Root", Q(), shift)
    spine = rotate(*tilt)
    key("Spine", spine)
    key("Head", rotate(*look))
    lag = (
        0.101 * step
        - 0.117 * mark
        + 0.131 * compare
        - 0.121 * aim
        - 0.172 * trace
        + 0.293 * draw
        - 0.263 * tip
        - 0.136 * surge
        + 0.174 * right
        - 0.079 * read
        + 0.261 * hit
        - 0.173 * recover
        - 0.206 * low
        + 0.172 * high
        + 0.238 * show
        - 0.103 * swear
        + 0.262 * stumble
        - 0.179 * kneel
        - 0.218 * lean
    )
    key("Locks", Q(X, 0.087 * rest + 0.933 * lag))
    key("Tresses", Q(Y, -0.476 * lag))
    key("Pail", Q(X, 0.133 * step + lag) @ Q(Y, 0.692 * lag))
    key(
        "Train",
        Q(
            X,
            0.044 * rest
            + 0.117 * step**2
            + 0.179 * trace
            + 0.291 * tip
            + 0.237 * surge
            + 0.146 * low
            + 0.114 * kneel
            - 0.103 * lean,
        )
        @ Q(Z, -0.641 * lag),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.125 * step)
            + Z * (0.091 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.266 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.151 * step
                - 0.121 * trace
                - 0.168 * surge
                - 0.111 * recover
                - 0.127 * lean,
            )
            @ Q(Y, -s * (0.079 * draw + 0.13 * tip + 0.143 * kneel)),
            Z * max(0, -shift.z - 0.023),
        )
    q = rotate(*angles)

    def world(x, z):
        return level + q @ (board(x, -0.027, z) - origin)

    level.z += max(0, 0.047 - min(world(x, -1.146).z for x in (0.014, 0.474)))
    arm(key, shift, spine, 1, q, level, "Level")
    w = rotate(*wrist)
    for weight, x, z in [
        (mark, 0.123, -0.112),
        (aim, 0.109, 0.141),
        (trace, 0.301, -0.206),
        (low, 0.113, -0.206),
        (high, 0.131, 0.141),
    ]:
        pen = pen.lerp(world(x, z) - w @ direction_pen * 0.064, weight)
    arm(key, shift, spine, -1, w, pen, "Chalk")
    key("Level")
    key("Chalk")
    for i in range(3):
        k = f"Flood.{i}"
        start = 29 + i
        if name == "Attack" and frame == start:
            out[i] = world(0.191, 0.141 - i * 0.347)
        u = min(1, max(0, (frame - start) / (39 - start)))
        late = max(0, frame - 39)
        target = V((0, -1.67, 1.12)) + V((0.033 * i, 0.103 * i, -0.238 * i))
        pos = out.get(i, level).lerp(target, u) + V(
            (0.093 * sin(pi * u), -0.057 * late, 0.079 * sin(pi * u) - 0.0028 * late**2)
        )
        active = wind(start - 1, start, 51, 54)
        size = wind(start, start + 4, 43, 50) * (0.481 + 0.763 * u)
        key(
            k,
            rotate(
                0.167 * active * sin(u * pi),
                active * (0.113 * cos(i * 3) * sin(u * pi) + 0.031 * late),
                active * (-0.56 * (1 - u) + 0.071 * late),
            ),
            active * (pos - shift - points[k]),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, size)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
