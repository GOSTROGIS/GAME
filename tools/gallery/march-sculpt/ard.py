"""Sel Ard, roof slate sorter at the Hollow Abbey. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Sel Ard"]
# The studio scan fused the slates and sleeves into the draped chest.
# Retain the rig and recover her asymmetry from the measured facial points.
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


pivot = V((0, -0.047, 1.627))
joint("Root", (0, 0, 0.939))
joint("Spine", (0, 0, 0.958), "Root")
joint("Head", (0, -0.017, 1.515), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.939), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.509), "Thigh" + k)
    joint("Foot" + k, (s * 0.149, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.149, 0, 1.057), "Root")
    joint("Arm" + k, (s * 0.183, 0.003, 1.382), "Spine")
    joint(
        "Forearm" + k,
        (-0.264, -0.096, 1.081) if s < 0 else (0.293, -0.103, 1.094),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.178, -0.416, 0.932) if s < 0 else (0.178, -0.416, 0.932),
        "Forearm" + k,
    )
joint("Stack", (0, -0.343, 1.05), "Hand.1")
joint("Knot", (0, -0.474, 1.014), "Stack")
joint("Satchel", (0.172, -0.061, 1.034), "Root")
joint("Bell", (0.225, -0.169, 0.891), "Satchel")
joint("Cape", (0, 0.124, 1.359), "Spine")
joint("Train", (0, 0.189, 0.895), "Cape")
joint("Clasp", (0, -0.173, 1.387), "Spine")
joint("Bun", (-0.058, 0.057, 1.652), "Head")
joint("Locks", (-0.064, -0.056, 1.653), "Head")
turn = Q(Z, 0.21) @ Q(X, -0.058) @ Q(Y, 0.018)
for i in range(3):
    joint(f"Chime.{i}", (0, 0, 1.131), "Root")
for i in range(8):
    joint(f"Fleck.{i}", (0, 0, 1.131), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(486)
front = paint("The rehearsal room", folder / "march-concepts/sel_ard.webp")
back = paint("Roofline", folder / "march-back-paintings/sel_ard-rear.webp")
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
    [(0.833, 0.155, 0.112, 0), (0.942, 0.191, 0.138, 0), (1.078, 0.161, 0.125, 0)],
    back,
    lambda u, v: (270 + 25 * sin(tau * u), 329 - 55 * v),
)

# Laced leather boots beneath the skirt.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Foot" + k
    p = V((0.149 * s, 0.067 * s, 0))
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
        lambda u, v: (316 + s * 54 + 17 * sin(tau * u), 601 - v * 47),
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

ash = material("Ash wool", (0.061, 0.052, 0.052))
blue = material("Slate lining", (0.032, 0.029, 0.035))
linen = material("Flax", (0.327, 0.236, 0.153))
rope = material("Hemp", (0.192, 0.104, 0.047))
gilt = material("Pale thread", (0.378, 0.225, 0.113))


def spot(p, r, mat):
    globe("Stud", p, (r, r, r), mat, 8)


# Fraying flax petticoats, ochre overskirt and asymmetrical wool facing.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Apron" + k
    for j in range(3):

        def panel(u, v):
            t = u if s > 0 else 1 - u
            a = s * (-0.092 + t * (pi + 0.184))
            if j == 2:
                a = s * (0.157 + 0.221 * s + 2.916 * t + 0.19 * v)
            w = (
                0.181
                + 0.159 * v
                + 0.021 * j
                + 0.015 * cos(16 * a + 3 * v)
                + 0.009 * sin(27 * a - 6 * v)
            )
            h = (
                1.063
                - (0.84 - 0.098 * j) * v
                + v
                * v
                * (0.023 * sin(6 * a + j) + 0.013 * cos(17 * a) + 0.008 * sin(47 * a))
            )
            if j == 2:
                h += 0.12 * v * max(0, cos(a - 0.164)) + 0.086 * s * v
            return V((w * sin(a), -0.77 * w * cos(a) + 0.033 * v + 0.026 * s * v, h))

        def dye(u, v):
            return [
                (295 + 17 * sin(u * 6), 477 + 60 * v),
                (349 + 19 * cos(6 * u), 316 + 119 * v),
                (284 + 14 * cos(6 * u), 318 + 93 * v),
            ][j]

        obj = cloth(
            ["Tawny underdress", "Unbleached linen", "Facing"][j],
            panel,
            49,
            22,
            back if not j else front,
            dye,
        )
        group = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.651) * 2.52))
            group.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        b.tube(
            "Hem", lambda t: panel(t, 0.988), lambda t: 0.003, [hemp, linen, ash][j], 56
        )
        for i in range(24):
            p = panel((i + 0.56) / 24, 1)
            h = rng.uniform(0.007, 0.052)
            b.tube(
                "Ragged yarn",
                lambda t: p + V((0.003 * t, 0.004 * sin(7 * t), -t * h)),
                lambda t: 0.003 * (1 - 0.913 * t),
                [hemp, linen, ash][j],
                6,
            )
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.365, 0.091, 0.098, 0),
        (1.438, 0.063, 0.062, -0.013),
        (1.554, 0.057, 0.063, -0.03),
        (1.587, 0.067, 0.063, -0.036),
    ],
    front,
    lambda u, v: (331 + 7 * sin(6 * u), 105 - 25 * v),
)
profile(
    "Bodice",
    V(),
    [
        (0.986, 0.161, 0.131, 0),
        (1.056, 0.154, 0.126, 0),
        (1.206, 0.183, 0.151, -0.002),
        (1.287, 0.21, 0.172, -0.009),
        (1.359, 0.212, 0.127, -0.006),
        (1.416, 0.14, 0.086, -0.008),
        (1.453, 0.072, 0.068, -0.014),
    ],
    front,
    lambda u, v: (337 + 8 * sin(tau * u), 184 - 41 * v),
    47,
)
for s in (-1, 1):

    def cross(t):
        return V(
            (
                s * (0.117 - 0.218 * t),
                -0.113 - 0.08 * sin(pi * t) - 0.021 * t,
                1.406 - 0.286 * t,
            )
        )

    b.tube("Braided crossing", cross, lambda t: 0.009, hemp, 39)
    for i in range(8):
        spot(cross((i + 0.5) / 8) - Y * 0.008, 0.0037, brass)
for j in range(3):
    b.tube(
        "Collar",
        lambda u: V(
            (
                (0.079 + 0.013 * j) * sin(tau * u),
                -0.013 - (0.087 + 0.014 * j) * cos(tau * u),
                1.475
                - 0.02 * j
                - 0.036 * cos(tau * u) ** 2
                + 0.011 * sin(tau * u * 6 + j),
            )
        ),
        lambda u: 0.012,
        hemp if j != 1 else umber,
        53,
    )
b.bone = "Root"
for j in range(3):
    band(
        "Belt",
        V((0, 0, 1.033 + 0.018 * j)),
        0.181,
        0.149,
        0.012,
        leather if j else umber,
    )
b.bone = "Satchel"
p = points[b.bone] + V((0.111, -0.037, -0.147))
q = Q(Z, 1.116)
profile(
    "Wallet",
    p,
    [
        (-0.106, 0, 0, 0),
        (-0.098, 0.087, 0.053, 0),
        (0.059, 0.093, 0.065, 0),
        (0.093, 0.083, 0.047, 0),
        (0.098, 0, 0, 0),
    ],
    front,
    lambda u, v: (397 + 8 * sin(6 * u), 335 - 43 * v),
    28,
    q,
)
for s in (-1, 1):
    line(points[b.bone] + Y * 0.042 * s, p + q @ V((s * 0.061, 0, 0.084)), 0.014, umber)
b.tube(
    "Flap",
    lambda t: p
    + q
    @ V(
        (0.09 * sin(pi * (t - 0.5)), -0.067 * sin(pi * t), 0.061 - 0.079 * sin(pi * t))
    ),
    lambda t: 0.005,
    leather,
    31,
)
band(
    "Clasp", p + q @ V((0, -0.07, 0.003)), 0.017, 0.022, 0.004, brass, q @ Q(X, pi / 2)
)
b.bone = "Bell"
p = points["Bell"]
band("Ring", p, 0.016, 0.02, 0.004, brass, Q(X, pi / 2))
line(p, p - 0.051 * Z, 0.004, hemp)
spin(
    "Bell",
    p,
    [(-0.086, 0.017), (-0.08, 0.018), (-0.069, 0.011), (-0.052, 0.007)],
    brass,
    15,
)
# Slate grey travelling cape. The embroidered lower edge follows the
# shape in the back painting. Separate controls allow delayed lower folds.
b.bone = "Cape"
for j in range(2):

    def cloak(u, v):
        a = (u - 0.5) * (3.812 + 0.186 * j)
        w = (
            0.234
            + 0.198 * v
            + 0.026 * j
            + 0.016 * cos(13 * a + 3 * v)
            + 0.011 * sin(19 * a - 3 * v)
        )
        y = 0.128 + 0.222 * v + 0.029 * j + 0.008 * sin(14 * a - v * 4)
        h = (
            1.352
            - v
            * (0.895 - 0.177 * j + 0.076 * cos(3 * a + 2 * j) + 0.126 * sin(2 * a - j))
            + 0.016 * v * cos(19 * a)
        )
        return V((w * sin(a), y * cos(a) + 0.073 * v - 0.017, h))

    obj = cloth(
        "Great cloak",
        cloak,
        78,
        34,
        back,
        lambda u, v: (313 + 186 * (u - 0.5), 201 + v * (191 - 53 * j)),
    )
    group = obj.vertex_groups.new(name="Train")
    for vert in obj.data.vertices:
        w = min(1, max(0, (1.081 - vert.co.z) * 2.411))
        group.add([vert.index], w, "REPLACE")
        obj.vertex_groups["Cape"].add([vert.index], 1 - w, "REPLACE")
    b.bone = "Train"
    for k in range(2):
        b.tube(
            "Lining",
            lambda t: cloak(t, 1 - 0.039 * k),
            lambda t: 0.0036 if not k else 0.0021,
            blue if not k else hemp,
            97,
        )
    if j:
        for side in (-1, 1):
            b.tube(
                "Embroidered vine",
                lambda t: cloak(t, 0.931 + side * 0.022 * sin(44 * t * pi)),
                lambda t: 0.0019,
                gilt,
                205,
            )
        for i in range(22):
            p = cloak((i + 0.25) / 22, 0.931)
            spot(p, 0.005, hemp)
    for i in range(49):
        p = cloak(i / 49, 1)
        line(p, p - Z * rng.uniform(0.006, 0.031), 0.0017, ash)
    b.bone = "Cape"
# Short shoulder wrap is gathered at the throat and extends across the
# open upper cape. Its pointed hood falls in three soft folds at the rear.
b.bone = "Spine"


def mantle(u, v):
    a = u * tau
    w = 0.093 + 0.257 * v + 0.061 * v**2 + 0.011 * sin(9 * a + v * 5)
    r = 0.102 + 0.106 * v + 0.091 * v * v * sin(a) ** 2 + 0.012 * cos(14 * a - v * 3)
    h = (
        1.461
        + 0.15 * sin(a) ** 2 * max(0, sin(pi * v)) ** 0.7
        - v * (0.209 - 0.081 * max(0, cos(a)) ** 3 + 0.111 * max(0, -cos(a)) ** 4)
        + 0.012 * cos(8 * a + 3 * v)
    )
    # The throat pin pulls the cut edge up in front. The narrow pleats
    # radiate from it, broadening over each shoulder under the hood.
    front_weight = max(0, cos(a)) ** 2
    dist = abs(sin(a))
    front_pull = exp(-((sin(a) / 0.313) ** 2)) * front_weight
    h += 0.039 * front_pull * v**2 - 0.056 * dist**2 * v**2
    fullness = 0.004 * sin(17 * a + 5 * v) + 0.0025 * cos(23 * a - 3 * v)
    for i, spread in enumerate((-0.491, -0.254, -0.047, 0.188, 0.423)):
        axis = 0.574 + spread * (0.352 + 0.713 * dist) + 0.029 * sin(6 * a + i) * dist
        d = (v - axis) / (0.037 + 0.024 * dist)
        fullness += (
            (0.011 + 0.004 * sin(a * 3 + i))
            * (exp(-d * d) - 0.435 * exp(-((d - 1.33) ** 2)))
            * (0.55 + 0.45 * max(0, cos(a)))
        )
    fullness += (
        front_pull * (0.011 + 0.006 * cos(38 * a)) + 0.003 * sin(35 * a + 8 * v) * v
    )
    return V(
        (
            (w + fullness) * sin(a),
            -0.013 - (r + fullness) * cos(a),
            h + fullness * (0.49 + 0.23 * sin(a) ** 2),
        )
    )


cloth(
    "Mantle",
    lambda u, v: mantle(1 - u, v),
    164,
    55,
    front,
    lambda u, v: (284 - 11 * sin(tau * u), 124 + 29 * v),
)
for i in range(2):

    def welt(t):
        return mantle(t, 0.126 + i * 0.63 + 0.031 * sin(tau * t * 4 + i))

    b.tube("Rolled wool", welt, lambda t: 0.0068 if i == 0 else 0.0027, blue, 164)


# Turn the edge under, then lay staggered stitches just above the fold.
def hem(u, v):
    return mantle(u, 1 - 0.061 * v) + V((sin(tau * u), -cos(tau * u), 0.16)) * (
        0.002 + 0.0017 * sin(v * pi)
    )


cloth(
    "Turned facing",
    lambda u, v: hem(1 - u, v),
    164,
    6,
    front,
    lambda u, v: (286 - 10 * sin(tau * u), 147 + 5 * v),
)
b.tube("Piping", lambda t: hem(t, 0), lambda t: 0.0037, blue, 164)
for j in range(116):
    if j % 17 == 2:
        continue
    b.tube(
        "Running stitch",
        lambda t: hem((j + 0.624 * t) / 116, 0.32 + 0.31 * t) + 0.00094 * Z,
        lambda t: 0.00112,
        ash,
        4,
    )


# The folded hood rolls forward over the back of the neck, then drapes
# outside the high edge of the cape. Each chevron overlaps the previous.
def hood(u, v):
    a = (u - 0.5) * pi
    r = cos(a)
    # Alternate deep and shallow channels in the hanging wool. The
    # channels curl outward as the hood spreads over the back.
    crease = 0.008 * sin(17 * a + 2.7 * v) + 0.005 * cos(24 * a - 4 * v)
    for i, axis in enumerate((-0.89, -0.59, -0.244, 0.143, 0.41, 0.853)):
        d = (a - axis * (0.692 + 0.51 * v) - 0.043 * sin(i + 5 * v)) / 0.069
        crease += 0.014 * exp(-d * d) - 0.009 * exp(-((d - 1.39) ** 2))
    return V(
        (
            (0.147 + 0.172 * v) * sin(a),
            0.027
            + (0.106 + 0.328 * v - 0.167 * v * v) * r
            + (0.004 * cos(a * 12 + 4 * v) + crease) * r,
            1.471
            + 0.008 * cos(7 * a)
            - (0.093 + 0.242 * r**3) * v
            + 0.012 * sin(14 * a + 4 * v) * v
            + 0.61 * r * crease,
        )
    )


cloth(
    "Hanging hood",
    hood,
    106,
    28,
    back,
    lambda u, v: (314 + 108 * (u - 0.5), 109 + 77 * v),
)
for j in range(3):

    def pleat(u, v):
        a = (u - 0.5) * pi
        d = (0.4 + 0.301 * j) * v + 0.302 * j * (1 - v)
        return hood(u, d) + V(
            (0.007 * sin(a), cos(a) * (0.012 + 0.028 * sin(v * pi)), 0.016 * (1 - v))
        )

    cloth(
        "Hood pleat",
        pleat,
        106,
        9,
        back,
        lambda u, v: (315 + 140 * (u - 0.5), 128 + 18 * j + 24 * v),
    )
    b.tube(
        "Wool roll",
        lambda t: pleat(t, 0.977),
        lambda t: 0.009 + 0.003 * sin(pi * t),
        ash,
        106,
    )
    b.tube(
        "Herringbone trim",
        lambda t: pleat(t, 0.904) + 0.011 * Y,
        lambda t: 0.0021,
        hemp if j == 2 else blue,
        106,
    )
b.tube("Hood collar", lambda t: hood(t, 0), lambda t: 0.018, ash, 53)
b.bone = "Clasp"
p = points["Clasp"] - 0.046 * Y
band("Abbey pin", p, 0.028, 0.032, 0.005, brass, Q(X, pi / 2))
spot(p, 0.014, umber)
for i in range(9):
    a = tau * i / 9
    spot(p + V((0.02 * sin(a), 0, 0.021 * cos(a))), 0.005, gilt)
for s in (-1, 1):
    b.tube(
        "Fastening",
        lambda t: p + V((0.038 * s * t, 0.037 * t, -0.086 * t)),
        lambda t: 0.0033,
        hemp,
        11,
    )
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    a = points[b.bone]
    c = points["Forearm" + k]
    q = Z.rotation_difference((c - a).normalized())

    def sleeve(u, v):
        angle = tau * u
        r = (
            0.069
            + 0.026 * sin(v * 2.367)
            + 0.008 * cos(6 * angle - v * 8)
            + 0.009 * sin(15 * angle + v * 13)
        )
        r *= min(1, v * 6, (1 - v) * 8)
        return a.lerp(c, v * 1.301 - 0.175) + q @ V(
            (r * sin(angle), -r * cos(angle), 0.011 * cos(6 * angle) * v)
        )

    cloth(
        "Blouse",
        sleeve,
        47,
        29,
        front,
        lambda u, v: (259 + 7 * sin(7 * u), 172 + 28 * v),
    )
    globe("Elbow", c, (0.075, 0.073, 0.071), ash)
    globe("Shoulder", a, (0.081, 0.08, 0.079), ash)
    b.bone = "Forearm" + k
    wrist = points["Hand" + k]
    q = Z.rotation_difference((wrist - c).normalized())
    l = (wrist - c).length
    profile(
        "Forearm",
        c,
        [
            (-0.06, 0.062, 0.057, 0),
            (0.038, 0.056, 0.061, 0),
            (0.131, 0.049, 0.046, 0),
            (0.198, 0.039, 0.038, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.032, 0.031, 0),
            (l + 0.029, 0.027, 0.026, 0),
        ],
        front,
        lambda u, v: (260 + 6 * sin(6 * u) + 6 * v, 227 + 28 * v),
        turn=q,
    )

    def cuff(u, v):
        a = u * tau
        r = (
            0.071
            + 0.006 * cos(11 * a + 6 * v)
            + 0.027 * sin(v * pi)
            + 0.006 * sin(8 * a - 17 * v)
        )
        return c + q @ V(
            (r * sin(a), -r * cos(a), -0.043 + 0.144 * v + 0.016 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        52,
        24,
        front,
        lambda u, v: (397 + 7 * cos(6 * u), 198 + 21 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.084 * edge), v),
            52,
            4,
            front,
            lambda u, v: (229 + 12 * v, 211 + 14 * u),
        )
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
    profile(
        "Wrist guard",
        wrist,
        [
            (-0.093, 0.047, 0.046, 0),
            (-0.061, 0.042, 0.042, 0),
            (0.013, 0.038, 0.037, 0),
        ],
        front,
        lambda u, v: (391 + 6 * sin(tau * u), 257 + 18 * v),
        23,
        q,
    )
    for i in range(3):
        band(
            "Braided cuff",
            wrist - q @ Z * (0.044 + 0.016 * i),
            0.042 + 0.002 * i,
            0.042 + 0.002 * i,
            0.004,
            leather if i != 1 else rope,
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
        (folder / "march-source-final/sel_ard/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.405
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Slate sorter")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Sel", mesh)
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
    return (a.x * 627 * (1 - v) + (345 + 6 * u) * v, a.y * 627 * (1 - v) + 35 * v)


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
    lambda u, v: (346 + 4 * sin(6 * u), 69 - 14 * v),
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
    end = local(0.088 * sin(a), 0.028 - 0.037 * cos(a), -0.099 + 0.061 * abs(sin(a)))
    return p.lerp(end, v) - Z * (0.011 * sin(pi * v))


cloth(
    "Lower cheek",
    lambda u, v: jowl(1 - u, v),
    22,
    9,
    front,
    lambda u, v: (
        lm[jaw[round(22 * (1 - u))]].x * 627 * (1 - v) + 346 * v,
        lm[jaw[round(22 * (1 - u))]].y * 627 * (1 - v) + 66 * v,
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
    mesh.vertices[i].co -= turn @ (Y * (0.0068 if i in (33, 133) else 0.0082))
b.eyes(mesh, gaze=0.534, opening=0.00438)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.231, 0.186, 0.152, 1)
chestnut = material("Chestnut", (0.021, 0.013, 0.011))
copper = material("Copper", (0.065, 0.032, 0.018))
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


# Hair swept from an uneven part to a knotted bun. Follow the contour of
# the head, then leave the shorter curls loose around the ears.
def crown(u, v):
    a = tau * u
    t = v * pi / 2
    r = (0.108 + 0.004 * cos(14 * a + 5 * v) + 0.003 * cos(23 * a + 6 * v)) * cos(t)
    return local(
        r * sin(a),
        0.008 - r * cos(a) - 0.024 * cos(a) ** 3 * cos(t),
        0.005 + 0.058 * cos(a) * cos(t) + 0.136 * sin(t),
    )


b.grid("Crown", crown, 87, 24, chestnut)
for s in (-1, 1):
    for i in range(24):
        u = (i + 0.31) / 24

        def strand(t):
            a = (
                0.171
                + 0.05 * cos(5 * u)
                + 0.119 * sin(u * 11)
                + s * (-0.051 + 0.047 * cos(i * 2) + (pi + 0.045) * t)
            )
            h = (
                0.038
                + 0.912 * u
                + 0.038 * sin(13 * t + u * 19)
                + 0.026 * sin(33 * t + i * 4)
            )
            return crown(a / tau, h) + turn @ V(
                (
                    (0.004 + 0.008 * cos(14 * t + i * 3)) * sin(a),
                    -(0.006 + 0.011 * sin(17 * t + 5 * i)) * cos(a),
                    (0.005 + 0.008 * cos(12 * t + i)) * sin(pi * h / 2),
                )
            )

        b.tube(
            "Rolled crown",
            strand,
            lambda t: 0.0049 * (0.11 + 0.89 * max(0, sin(pi * t)) ** 0.4),
            copper if i % 8 == 0 else chestnut,
            27,
        )
for s in (-1, 1):
    b.bone = "Locks"
    for i in range(12):
        n = i * 0.371

        def wisp(t):
            a = 0.016 + s * (0.109 * t + 0.013 * sin(9 * t + n))
            return local(
                a,
                -0.118 + 0.094 * t * t + 0.013 * sin(12 * t + n),
                0.112 - (0.161 + 0.057 * cos(n)) * t * t + 0.011 * cos(9 * t + n),
            )

        b.tube(
            "Locks",
            wisp,
            lambda t: (0.0031 if i % 4 else 0.0013) * (1 - 0.93 * t * t),
            chestnut if i % 7 else copper,
            24,
        )
    for j in range(9):

        def fly(t):
            return local(
                s * (0.074 + 0.037 * sin(2.52 * t) + 0.011 * sin(t * 13 + j * 0.78)),
                -0.088 + 0.071 * t + 0.014 * cos(14 * t + j * 0.7),
                0.082 - 0.156 * t + 0.029 * cos(t * 6 + j * 0.59),
            )

        b.tube(
            "Strays",
            fly,
            lambda t: 0.0023 * (1 - 0.91 * t),
            chestnut if j % 4 else copper,
            19,
        )
b.bone = "Bun"
p = local(-0.074, 0.144, 0.012)
globe("Bun", p, (0.071, 0.068, 0.073), chestnut, 26)
for i in range(30):
    a = tau * i / 30

    def coil(t):
        w = 0.083 * cos(1.461 * t) + 0.009 * sin(9 * t + i)
        return p + V(
            (
                w * sin(a + 4 * t),
                0.008 + 0.077 * sin(1.512 * t) + 0.011 * cos(14 * t + i),
                w * cos(a + 4 * t),
            )
        )

    b.tube(
        "Knotted coil",
        coil,
        lambda t: 0.009 * (1 - 0.94 * t),
        chestnut if i % 6 else copper,
        22,
    )
for i in range(3):
    band(
        "Twine",
        p - Y * 0.049,
        0.065,
        0.064,
        0.0037,
        umber if i != 1 else hemp,
        Q(Y, 0.41 * i) @ Q(X, 1.367 + 0.18 * i),
    )
for i in range(19):

    def ringlet(t):
        a = 17 * t + i
        return p + V(
            (
                0.074 * cos(i) + 0.014 * sin(a),
                0.046 * sin(i) + 0.018 * cos(a),
                0.014 - t * (0.096 + 0.052 * sin(4 * i)),
            )
        )

    b.tube(
        "Curl",
        ringlet,
        lambda t: 0.0023 * (1 - 0.88 * t),
        copper if i % 5 == 0 else chestnut,
        22,
    )
for i in range(19):
    a = tau * i / 19

    def braid(t):
        r = 0.075 + 0.011 * sin(17 * t + i)
        return p + V(
            (
                r * sin(a + 1.63 * t),
                0.023 + 0.029 * sin(pi * t) + 0.012 * cos(t * 16 + i),
                r * cos(a + 1.63 * t),
            )
        )

    b.tube(
        "Braided coil",
        braid,
        lambda t: 0.0043 * (1 - 0.89 * t),
        copper if i % 3 else chestnut,
        16,
    )
# Seven tied roofing slates. Each sheet has an independent chipped outline,
# slightly different mineral colour, exposed bedding and a shallow edge.
b.bone = "Stack"
origin = points["Stack"]
mica = material("Silver mica", (0.217, 0.192, 0.174))
dust = material("Slate powder", (0.311, 0.286, 0.266))
silver = material("Overtone", (0.73, 0.791, 0.753))
tone = material("Fundamental", (0.399, 0.526, 0.591))
tones = [mica, silver, tone]
for i in range(7):
    h = (i - 3) * 0.041
    shift = V((rng.uniform(-0.006, 0.006), rng.uniform(-0.004, 0.004), h))
    angle = Q(Z, rng.uniform(-0.037, 0.037))
    corners = [
        (-0.161, -0.119),
        (-0.181, -0.104),
        (-0.18, 0.105),
        (-0.17, 0.122),
        (0.162, 0.119),
        (0.179, 0.109),
        (0.176, -0.11),
        (0.166, -0.118),
    ]
    outline = []
    for j, (x, y) in enumerate(corners):
        x2, y2 = corners[(j + 1) % 8]
        for m in range(7 if j % 2 else 1):
            t = m / 7
            outline.append(
                V(
                    (
                        x + (x2 - x) * t + rng.uniform(-0.004, 0.004),
                        y + (y2 - y) * t + rng.uniform(-0.005, 0.005),
                        rng.uniform(-0.002, 0.002),
                    )
                )
            )

    def edge(u, v):
        p = outline[round(u * len(outline)) % len(outline)]
        shrink = 1 - 0.033 * abs(2 * v - 1) ** 8
        return (
            origin
            + shift
            + angle @ V((p.x * shrink, p.y * shrink, p.z + (v - 0.5) * 0.041))
        )

    cloth(
        "Strata",
        edge,
        len(outline),
        8,
        front,
        lambda u, v: (283 + 65 * u, 205 + (i % 4) * 13 - 8 * v),
    )
    for v in (0, 1):
        b.grid(
            "Face",
            lambda u, t: edge(u, v).lerp(origin + shift + Z * ((v - 0.5) * 0.041), t),
            len(outline),
            3,
            blue if i % 2 else ash,
        )
    for j in range(3):
        b.tube(
            "Bedding",
            lambda t: edge(t, 0.183 + 0.301 * j + 0.086 * sin(t * 44 + i)),
            lambda t: 0.0019,
            mica if j == i % 3 else blue,
            39,
        )
    for j in range(11):
        spot(
            edge(rng.random(), rng.uniform(0.17, 0.89)),
            rng.uniform(0.001, 0.003),
            mica if j % 3 else dust,
        )


# Twin cross lashings, with a loop note-takers can pull through.
def sling(u, vertical):
    a = tau * u
    x = cos(a)
    y = sin(a)
    w = 0.186 * max(-1, min(1, x / max(abs(y), 0.001)))
    d = 0.127 * max(-1, min(1, y / max(abs(x), 0.001)))
    return origin + (V((0, d, w * 0.818)) if vertical else V((w, d, -0.036)))


for vertical in (0, 1):
    for j in range(2):

        def cord(t):
            n = X if vertical else Z
            return (
                sling(t, vertical)
                + n * 0.003 * sin(33 * tau * t + j * pi)
                + Y * 0.0016 * cos(33 * tau * t + j * pi)
            )

        b.tube("Plaited rope", cord, lambda t: 0.0055, hemp if j else rope, 128)
b.bone = "Knot"
p = points[b.bone]
globe("Knot", p, (0.016, 0.014, 0.021), rope, 12)
for s in (-1, 1):
    b.tube(
        "Loop",
        lambda t: p
        + V(
            (
                s * 0.032 * sin(pi * t),
                -0.006 - 0.017 * sin(pi * t),
                0.013 * sin(tau * t),
            )
        ),
        lambda t: 0.004,
        hemp,
        21,
    )
    b.tube(
        "Loose cord",
        lambda t: p
        + V(
            (
                s * 0.023 * t + 0.004 * sin(t * 9),
                -0.011 - 0.013 * sin(pi * t),
                -(0.104 + 0.027 * s) * t,
            )
        ),
        lambda t: 0.0046,
        rope,
        15,
    )
# Wrapped palms cup the bottom layer. Bare fingertips curl around the
# leading edge, and the thumbs brace the side of the stack.
for s in (-1, 1):
    b.bone = f"Hand.{s}"
    p = points[b.bone]
    globe(
        "Glove",
        p + V((s * 0.009, 0.009, -0.006)),
        (0.042, 0.067, 0.047),
        leather,
        19,
        Q(X, 0.42),
    )
    for i in range(4):
        x = 0.029 - 0.018 * i

        def finger(t):
            return p + V(
                (
                    s * (x - 0.062 * t),
                    -0.041 - 0.019 * sin(pi * t),
                    -0.024 + 0.021 * t + 0.012 * i,
                )
            )

        b.tube("Finger", finger, lambda t: 0.0127 - 0.004 * t, flesh, 13)
        b.tube(
            "Fingerless mitt",
            lambda t: finger(t * 0.617),
            lambda t: 0.014 - 0.002 * t,
            umber,
            9,
        )
        spot(finger(0.43), 0.013, leather)
        spot(finger(1), 0.009, flesh)
        globe("Nail", finger(0.894) - Y * 0.009, (0.007, 0.002, 0.005), lip, 8)

    def thumb(t):
        return p + V(
            (s * (0.021 - 0.034 * t), 0.003 - 0.064 * t, 0.019 + 0.054 * sin(2.341 * t))
        )

    b.tube("Thumb", thumb, lambda t: 0.016 - 0.005 * t, flesh, 14)
    b.tube(
        "Leather", lambda t: thumb(t * 0.412), lambda t: 0.019 - 0.002 * t, leather, 8
    )
    spot(thumb(1), 0.011, flesh)
# Three matching tones emerge as broken concentric silver rings.
for i in range(3):
    b.bone = f"Chime.{i}"
    p = points[b.bone]
    for j in range(7):

        def arc(t):
            a = tau * (j + 0.854 * t) / 7
            return p + V((0.361 * sin(a), 0.009 * sin(3 * a), 0.361 * cos(a)))

        b.tube(
            "Sound arc",
            arc,
            lambda t: 0.002 + 0.0058 * sin(pi * t),
            silver if j % 3 else tone,
            17,
        )
        spot(arc(0), 0.009, mica)
for i in range(8):
    b.bone = f"Fleck.{i}"
    p = points[b.bone]
    profile(
        "Chip",
        p,
        [
            (-0.034, 0, 0, 0),
            (-0.018, 0.009, 0.013, 0),
            (0.016, 0.014, 0.012, 0),
            (0.035, 0, 0, 0),
        ],
        tones[i % 3],
        None,
        5,
    )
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


counts = dict(Idle=96, Move=36, Attack=60, Hit=18, Victory=72, Yield=54)
launch = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    weigh = beat("Idle", 0.065, 0.227, 0.351, 0.572)
    turn = beat("Idle", 0.44, 0.704, 0.827, 0.979)
    step = sin(p) if name == "Move" else 0

    def ring(a, b, c, d):
        return beat("Attack", a / 60, b / 60, c / 60, d / 60)

    set_feet = ring(0, 9, 11, 19)
    lift = ring(7, 19, 21, 28)
    press = ring(19, 27, 29, 38)
    surge = ring(23, 31, 33, 44)
    echo = ring(29, 38, 41, 52)
    reset = ring(42, 51, 53, 60)
    hit = beat("Hit", 0, 0.128, 0.211, 0.541)
    pull = beat("Hit", 0.141, 0.421, 0.517, 0.993)
    tune = beat("Victory", 0.037, 0.27, 0.39, 0.609)
    listen = beat("Victory", 0.196, 0.38, 0.44, 0.627)
    note = beat("Victory", 0.432, 0.592, 0.666, 0.819)
    proud = beat("Victory", 0.674, 0.934)
    gasp = beat("Yield", 0.021, 0.213, 0.307, 0.634)
    bend = beat("Yield", 0.163, 0.651)
    bow = beat("Yield", 0.427, 0.943)
    shift = V(
        (
            0.032 * step
            - 0.028 * weigh
            + 0.059 * set_feet
            + 0.038 * lift
            - 0.102 * press
            - 0.033 * surge
            + 0.048 * echo
            - 0.038 * hit
            - 0.054 * tune
            + 0.032 * proud
            + 0.083 * bend,
            0.052 * set_feet
            + 0.017 * lift
            - 0.111 * press
            - 0.057 * surge
            + 0.024 * echo
            + 0.074 * hit
            - 0.028 * note
            + 0.064 * gasp
            - 0.096 * bow,
            0.005 * rest
            - 0.031 * step**2
            - 0.037 * weigh
            - 0.084 * set_feet
            - 0.026 * lift
            - 0.126 * press
            - 0.027 * surge
            - 0.038 * echo
            - 0.037 * hit
            - 0.078 * pull
            - 0.026 * tune
            - 0.057 * note
            - 0.213 * bend,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.022 * rest
        + 0.113 * weigh
        - 0.057 * turn
        + 0.044 * step**2
        + 0.116 * set_feet
        - 0.189 * lift
        + 0.271 * press
        + 0.112 * surge
        - 0.093 * echo
        + 0.067 * reset
        - 0.196 * hit
        + 0.191 * pull
        - 0.071 * tune
        + 0.13 * listen
        + 0.084 * note
        - 0.117 * proud
        - 0.154 * gasp
        + 0.234 * bend
        + 0.204 * bow
    )
    twist = (
        0.173 * weigh
        - 0.18 * turn
        - 0.143 * step
        + 0.326 * set_feet
        + 0.166 * lift
        - 0.261 * press
        - 0.154 * surge
        + 0.197 * echo
        - 0.067 * reset
        + 0.241 * hit
        - 0.161 * pull
        - 0.29 * tune
        + 0.129 * listen
        + 0.246 * note
        - 0.226 * proud
        - 0.214 * gasp
        + 0.176 * bow
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.051 * step
            - 0.083 * weigh
            + 0.128 * set_feet
            - 0.147 * press
            + 0.077 * echo
            - 0.171 * hit
            - 0.138 * tune
            + 0.107 * note
            + 0.139 * bend,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.158 * weigh
            - 0.419 * turn
            + 0.134 * step
            - 0.302 * set_feet
            - 0.331 * lift
            + 0.228 * press
            + 0.165 * surge
            - 0.267 * echo
            - 0.255 * hit
            - 0.318 * tune
            + 0.092 * listen
            - 0.224 * note
            + 0.248 * proud
            + 0.216 * gasp
            - 0.137 * bow,
        )
        @ Q(
            X,
            0.042 * rest
            + 0.294 * weigh
            - 0.169 * turn
            + 0.182 * set_feet
            - 0.212 * lift
            + 0.059 * press
            - 0.227 * surge
            + 0.189 * echo
            - 0.208 * hit
            + 0.228 * pull
            + 0.111 * tune
            + 0.284 * listen
            + 0.193 * note
            - 0.185 * proud
            + 0.371 * bow,
        )
        @ Q(
            Y,
            0.122 * weigh
            - 0.134 * lift
            + 0.134 * surge
            + 0.151 * hit
            - 0.274 * listen
            + 0.151 * bow,
        ),
    )
    key(
        "Locks",
        Q(
            X,
            0.074 * rest
            + 0.142 * step
            - 0.147 * lift
            + 0.273 * press
            - 0.143 * echo
            - 0.216 * hit
            + 0.162 * listen
            + 0.136 * bow,
        ),
    )
    key(
        "Bun",
        Q(
            Y,
            0.053 * rest
            + 0.111 * step
            + 0.087 * turn
            - 0.137 * set_feet
            + 0.182 * press
            - 0.188 * hit
            + 0.131 * proud
            - 0.084 * bow,
        ),
    )
    key(
        "Clasp",
        Q(
            Y,
            0.057 * rest
            + 0.132 * step
            - 0.207 * lift
            + 0.221 * press
            - 0.131 * reset
            + 0.187 * hit
            - 0.134 * tune
            + 0.166 * bow,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            -0.171 * step
            - 0.078 * weigh
            - 0.172 * set_feet
            + 0.167 * press
            + 0.117 * surge
            - 0.17 * echo
            + 0.171 * hit
            + 0.121 * tune
            - 0.244 * bend,
        ),
    )
    key(
        "Bell",
        Q(
            Y,
            0.081 * rest
            + 0.192 * step
            - 0.188 * lift
            + 0.258 * press
            - 0.144 * echo
            - 0.223 * hit
            + 0.216 * note
            + 0.141 * bow,
        ),
    )
    # The upper edge follows her shoulders while the hem lags. Carry the
    # lower pivot in world space so the train clears the paving in Yield.
    cape = Q(
        X,
        0.052 * rest
        + 0.126 * step**2
        + 0.094 * set_feet
        + 0.177 * lift
        + 0.331 * surge
        - 0.075 * echo
        + 0.179 * hit
        + 0.087 * tune
        + 0.163 * bow,
    ) @ Q(
        Z,
        0.087 * step
        - 0.089 * set_feet
        + 0.229 * press
        - 0.149 * echo
        + 0.162 * hit
        - 0.153 * listen,
    )
    key("Cape", cape)
    pivot = points["Spine"] + spine @ (points["Cape"] - points["Spine"]) + shift
    natural = pivot + spine @ cape @ (points["Train"] - points["Cape"])
    train = (
        Q(
            X,
            0.064 * rest
            + 0.17 * step**2
            + 0.159 * set_feet
            + 0.212 * lift
            + 0.417 * surge
            + 0.194 * echo
            + 0.225 * pull
            + 0.186 * note
            + 0.251 * bow,
        )
        @ Q(
            Z,
            0.112 * step
            - 0.146 * set_feet
            + 0.278 * press
            - 0.183 * echo
            + 0.174 * hit
            + 0.167 * note,
        )
        @ Q(Y, 0.036 * step + 0.061 * surge - 0.064 * pull + 0.067 * bow)
    )
    goal = natural.copy()
    goal.z = max(0.89, natural.z)
    goal.y = max(0.174, natural.y)
    inv = (spine @ cape).inverted()
    key("Train", inv @ train, inv @ (goal - natural))
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.116 * step)
            + Z * (0.082 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.21 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.151 * step
                + 0.078 * lift
                - 0.116 * press
                + 0.104 * hit
                - 0.148 * bend,
            )
            @ Q(
                Y, -s * (0.086 * set_feet + 0.093 * press + 0.044 * note + 0.139 * bend)
            ),
            Z * max(0, -shift.z - 0.007),
        )
    # A firm grip on both lower edges. Shift the stack minimally towards
    # the shoulders whenever the arms approach full extension.
    center = origin + V(
        (
            0.012 * rest - 0.032 * step,
            -0.017 * rest - 0.049 * step**2,
            0.017 * rest + 0.053 * step**2,
        )
    )
    for w, goal in [
        (weigh, (-0.038, -0.418, 1.144)),
        (turn, (0.073, -0.366, 1.073)),
        (set_feet, (0.144, -0.388, 1.033)),
        (lift, (0.069, -0.425, 1.466)),
        (press, (-0.079, -0.543, 1.017)),
        (surge, (-0.047, -0.533, 1.176)),
        (echo, (0.068, -0.454, 1.294)),
        (reset, (-0.027, -0.381, 1.041)),
        (hit, (-0.115, -0.402, 1.261)),
        (pull, (0.064, -0.361, 1.069)),
        (tune, (-0.146, -0.401, 1.288)),
        (listen, (-0.164, -0.379, 1.334)),
        (note, (0.096, -0.422, 1.129)),
        (proud, (0.043, -0.351, 1.104)),
        (gasp, (0.103, -0.437, 1.329)),
        (bow, (0.038, -0.567, 0.768)),
    ]:
        center = center.lerp(V(goal), w)
    q = (
        Q(
            Z,
            0.047 * rest
            - 0.124 * step
            + 0.159 * weigh
            - 0.18 * turn
            + 0.261 * set_feet
            + 0.221 * lift
            - 0.171 * press
            - 0.111 * surge
            + 0.179 * echo
            + 0.197 * hit
            - 0.223 * tune
            + 0.167 * note
            - 0.143 * bow,
        )
        @ Q(
            X,
            0.046 * step
            - 0.137 * weigh
            + 0.086 * set_feet
            - 0.207 * lift
            + 0.242 * press
            - 0.106 * surge
            + 0.078 * echo
            + 0.241 * hit
            - 0.165 * pull
            - 0.211 * tune
            + 0.194 * note
            + 0.211 * gasp
            + 0.123 * bow,
        )
        @ Q(
            Y,
            0.042 * rest
            + 0.077 * step
            + 0.181 * set_feet
            - 0.216 * lift
            - 0.154 * press
            + 0.112 * echo
            + 0.194 * hit
            - 0.218 * tune
            - 0.119 * listen
            + 0.124 * note
            - 0.187 * bow,
        )
    )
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
            V((s * 0.817, 0.124, -1)),
            spine.inverted() @ q,
        )
    key("Stack")
    key(
        "Knot",
        Q(
            Y,
            0.107 * rest
            + 0.189 * step
            - 0.207 * lift
            + 0.311 * press
            - 0.167 * echo
            - 0.226 * hit
            + 0.263 * note
            - 0.173 * bow,
        ),
    )
    # Each ring springs from the same plane in the stack but moves at its
    # own time. Matching notes repeat quietly on the lifted stone in Victory.
    for i in range(11):
        fleck = i >= 3
        k = f"Fleck.{i-3}" if fleck else f"Chime.{i}"
        start = 25 + 3 * i if not fleck else 26 + i % 4
        end = 43 + 2 * i if not fleck else 42 + i % 5
        if name == "Attack" and frame == start:
            launch[i] = center - q @ Y * 0.143
        u = min(1, max(0, (frame - start) / 9))
        pos = launch.get(i, center).lerp(V((0, -1.73, 1.1)), u)
        late = max(0, frame - start - 9)
        pos.y -= 0.093 * late
        if fleck:
            pos += V(
                (
                    0.301 * sin(2.433 * i) * u,
                    0,
                    0.281 * cos(2.433 * i) * u - 0.004 * late**2,
                )
            )
        active = ring(start - 1, start, end + 1, end + 4)
        visible = ring(start, start + 2, end - 5, end)
        scale = (0.274 + u * 0.726 + 0.048 * late if not fleck else 1) * visible
        angle = (i * 0.592 + 0.73 * u + 0.061 * late) * active
        if name == "Victory" and i < 2:
            active = beat(
                "Victory",
                0.254 + 0.124 * i,
                0.281 + 0.124 * i,
                0.433 + 0.134 * i,
                0.482 + 0.134 * i,
            )
            visible = beat(
                "Victory",
                0.283 + 0.124 * i,
                0.343 + 0.124 * i,
                0.369 + 0.124 * i,
                0.422 + 0.124 * i,
            )
            scale = visible * 0.526
            pos = center - q @ Y * (0.14 + 0.133 * visible)
        key(k, Q(Y, angle), active * (pos - points[k] - shift))
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, scale)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
