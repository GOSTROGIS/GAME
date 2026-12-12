"""Brami Dove, shade seller at the Salt Waste Frontier. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Brami Dove"]
# The studio scan fused the bottle and wrists into the draped chest.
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


pivot = V((0, -0.051, 1.469))
joint("Root", (0, 0, 0.813))
joint("Spine", (0, 0, 0.836), "Root")
joint("Head", (0, -0.036, 1.352), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.144, 0.011, 0.813), "Root")
    joint("Shin" + k, (s * 0.184, -0.089 + 0.062 * s, 0.449), "Thigh" + k)
    joint("Foot" + k, (s * 0.202, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.194, 0, 0.921), "Root")
    joint("Arm" + k, (s * 0.242, 0.001, 1.244), "Spine")
    joint(
        "Forearm" + k,
        (-0.422, -0.093, 1.047) if s < 0 else (0.442, -0.139, 1.034),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.516, -0.314, 1.129) if s < 0 else (0.436, -0.321, 1.19),
        "Forearm" + k,
    )
for i in range(5):
    joint(f"Offer.{i}", (-0.572, -0.329, 1.142), "Hand.-1")
joint("Flask", (0.431, -0.375, 1.244), "Hand.1")
joint("Stopper", (0.46, -0.375, 1.333), "Flask")
joint("Watch", (-0.187, -0.251, 0.943), "Root")
joint("Shadecloth", (0.131, 0.178, 0.923), "Root")
joint("Pouch", (-0.222, -0.105, 0.944), "Root")
joint("Cravat", (-0.049, -0.187, 1.327), "Spine")
joint("Peak", (0, -0.137, 1.516), "Head")
turn = Q(Z, 0.114) @ Q(X, -0.117) @ Q(Y, -0.137)
for i in range(15):
    joint(f"Shade.{i}", (0, 0, 1.071), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(195)
front = paint("One cup of water", folder / "march-concepts/brami_dove.webp")
back = paint("Shade seller", folder / "march-back-paintings/brami_dove-rear.webp")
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
    [(0.712, 0.219, 0.182, 0), (0.829, 0.267, 0.205, 0), (0.986, 0.237, 0.198, 0)],
    back,
    lambda u, v: (270 + 25 * sin(tau * u), 329 - 55 * v),
)

# Laced leather boots beneath the skirt.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Foot" + k
    p = V((0.202 * s, 0.067 * s, 0))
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
        lambda u, v: (305 + s * 74 + 17 * sin(tau * u), 601 - v * 47),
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

wine = material("Madder scarf", (0.134, 0.027, 0.016))
ochre = material("Scuffed ochre", (0.189, 0.099, 0.054))
gold = material("Pale bullion", (0.566, 0.394, 0.178))
steel = material("Silvery dial", (0.217, 0.216, 0.186))
steel.metallic = 0.616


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
            0.082
            + 0.034 * sin(v * 2.39)
            + 0.008 * cos(11 * angle + 9 * v)
            + 0.014 * sin(4 * angle - 22 * v)
        )
        return p + q @ V(
            (
                r * sin(angle),
                -r * cos(angle),
                0.129 + 0.234 * v + 0.021 * sin(6 * angle - 11 * v),
            )
        )

    cloth(
        "Boot folds",
        gaiter,
        42,
        31,
        front,
        lambda u, v: (301 + 59 * s + 14 * sin(6 * u), 504 - 82 * v),
    )
    band("Roll", p + q @ Z * 0.151, 0.086, 0.092, 0.012, umber, q)
    globe("Knee", a, (0.105, 0.11, 0.112), leather)
    b.bone = "Thigh" + k
    hip = points[b.bone]

    def leg(u, v):
        angle = tau * u
        w = (
            0.118
            + 0.037 * sin(pi * v)
            + 0.014 * cos(8 * angle + 3 * v)
            + 0.009 * sin(5 * angle + 14 * v)
        )
        return hip.lerp(a, 1.19 * v - 0.046) + V(
            (w * sin(angle), -w * cos(angle), 0.014 * cos(11 * angle + v * 4))
        )

    cloth(
        "Baggy trousers",
        leg,
        43,
        29,
        front,
        lambda u, v: (267 + 16 * sin(u * 6), 396 + 58 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k

    def flap(u, v):
        a = s * (-0.101 + (u if s > 0 else 1 - u) * 3.414)
        r = (
            0.288
            + 0.079 * v
            + 0.016 * sin(14 * a - v * 3)
            + 0.011 * cos(23 * a + v * 3)
        )
        z = 0.951 - v * (
            0.371
            + 0.053 * s
            + 0.027 * sin(4 * a)
            + 0.021 * sin(17 * a)
            + 0.014 * cos(38 * a)
        )
        return V((r * sin(a), -0.858 * r * cos(a), z))

    obj = cloth(
        "Long waistcoat",
        flap,
        64,
        24,
        back,
        lambda u, v: (332 + 39 * sin(5 * u), 307 + 67 * v),
    )
    base = obj.vertex_groups.new(name="Root")
    for vert in obj.data.vertices:
        w = min(1, max(0, (vert.co.z - 0.651) * 3.35))
        base.add([vert.index], w, "REPLACE")
        obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
    for j in (0, 1):
        b.tube(
            "Lining",
            lambda t: flap(t, 0.913 + 0.084 * j),
            lambda t: 0.0034,
            ochre if j else leather,
            83,
        )
    for j in range(36):
        p = flap((j + 0.63) / 36, 1)
        line(p, p - Z * rng.uniform(0.004, 0.037), 0.0017, umber)
        spot(flap((j + 0.41) / 36, 0.957), 0.004, hemp)
# Wide leather belt, two satchels, brass watch and folded cloth.
b.bone = "Root"
profile(
    "Belt",
    V(),
    [
        (0.915, 0.294, 0.261, 0),
        (0.923, 0.303, 0.271, 0),
        (0.994, 0.303, 0.27, 0),
        (1.002, 0.292, 0.256, 0),
    ],
    leather,
    n=64,
)
for h in (0.921, 0.995):
    band("Edging", Z * h, 0.303, 0.27, 0.005, umber)
for j in range(15):
    a = j * tau / 15 + 0.126
    p = V((0.306 * sin(a), -0.273 * cos(a), 0.958))
    line(p + 0.041 * Z, p - 0.041 * Z, 0.011, umber)
    spot(p + Z * 0.016, 0.0061, brass)
p = V((0.064, -0.271, 0.957))
band("Brass buckle", p, 0.058, 0.034, 0.008, brass, Q(X, pi / 2))
line(p - 0.041 * X, p + 0.064 * X, 0.005, brass)
for s in (-1, 1):
    b.bone = "Pouch" if s < 0 else "Root"
    q = Q(Z, s * 1.068) @ Q(Y, -0.091 * s)
    p = V((s * 0.297, -0.159, 0.817))
    profile(
        "Coin purse",
        p,
        [
            (-0.093, 0, 0, 0),
            (-0.082, 0.074, 0.042, 0),
            (-0.066, 0.089, 0.066, 0),
            (0.062, 0.085, 0.064, 0),
            (0.099, 0.067, 0.041, 0),
            (0.103, 0, 0, 0),
        ],
        front,
        lambda u, v: (273 + 11 * sin(tau * u), 328 - 45 * v),
        32,
        q,
    )
    for h in (-1, 1):
        d = p + q @ V((0.049 * h, 0, 0.083))
        line(d, d + q @ V((0, 0.07, 0.069)), 0.012, leather)
        line(d - q @ Y * 0.048, d - q @ V((0, 0.049, 0.139)), 0.008, umber)

    def flap(u, v):
        return p + q @ V(
            (
                0.164 * (u - 0.5),
                -0.081 * sin(v * 1.782),
                0.097 - 0.116 * v + 0.022 * abs(2 * u - 1) ** 2,
            )
        )

    cloth("Wallet flap", flap, 19, 16, front, lambda u, v: (265 + 18 * u, 277 + 17 * v))
    b.tube("Edge", lambda t: flap(t, 1), lambda t: 0.004, leather, 24)
    spot(flap(0.5, 0.815), 0.011, brass)
b.bone = "Watch"
p = points[b.bone] + V((0.022, -0.071, -0.124))
q = Q(Z, -0.221) @ Q(X, pi / 2)
b.tube(
    "Watch chain",
    lambda t: points[b.bone].lerp(p + Z * 0.063, t)
    + V((0.014 * sin(pi * t), 0, -0.017 * sin(pi * t))),
    lambda t: 0.004,
    brass,
    26,
)
band("Bow", p + Z * 0.063, 0.017, 0.017, 0.004, brass, q)
spin(
    "Watch",
    p,
    [
        (-0.026, 0),
        (-0.023, 0.043),
        (-0.011, 0.053),
        (0.009, 0.053),
        (0.013, 0.047),
        (0.014, 0),
    ],
    steel,
    36,
    q,
)
band("Bezel", p + q @ Z * 0.014, 0.051, 0.051, 0.006, brass, q)
for i in range(12):
    a = tau * i / 12
    d = q @ V((sin(a), cos(a), 0))
    line(p + q @ Z * 0.015 + d * 0.034, p + q @ Z * 0.015 + d * 0.042, 0.0021, gold)
    if i in (2, 11):
        line(
            p + q @ Z * 0.016,
            p + q @ Z * 0.016 + d * (0.036 if i == 2 else 0.027),
            0.0027,
            ink,
        )
b.bone = "Shadecloth"


def roll(u, v):
    a = 0.102 + 1.124 * u + 0.261 * v
    r = 0.322 + 0.054 * v + 0.009 * cos(34 * u + 4 * v)
    return V(
        (
            r * sin(a),
            0.913 * r * cos(a),
            0.925 - 0.469 * v + 0.042 * cos(4 * a) + 0.018 * sin(26 * u),
        )
    )


cloth("Awning end", roll, 41, 24, front, lambda u, v: (137 + 44 * u, 358 + 73 * v))
for i in range(2):
    b.tube("Hem", lambda t: roll(t, 0.913 + 0.083 * i), lambda t: 0.0038, ochre, 51)
for j in range(23):
    p = roll(j / 23, 1)
    line(p, p - Z * rng.uniform(0.012, 0.051), 0.0032, wine)
# The shirt follows the belly under an open sleeveless doublet. Short
# lapels overlap the ends of the cravat.
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.182, 0.117, 0.107, -0.008),
        (1.308, 0.091, 0.089, -0.029),
        (1.447, 0.086, 0.085, -0.051),
    ],
    front,
    lambda u, v: (304 + 9 * sin(tau * u), 134 - 26 * v),
)
profile(
    "Shirt",
    V(),
    [
        (0.883, 0.268, 0.232, 0),
        (0.988, 0.286, 0.256, -0.01),
        (1.057, 0.296, 0.263, -0.017),
        (1.168, 0.274, 0.212, -0.021),
        (1.245, 0.241, 0.176, -0.011),
        (1.303, 0.184, 0.132, -0.013),
        (1.347, 0.091, 0.078, -0.01),
    ],
    front,
    lambda u, v: (361 + 18 * sin(tau * u), 239 - 63 * v),
    54,
)
for s in (-1, 1):

    def vest(u, v):
        a = s * (0.398 + 0.188 * v + (2.904 - 0.191 * v) * (u if s > 0 else 1 - u))
        r = 0.287 + 0.047 * sin(2.129 * v) - 0.199 * v**8 + 0.01 * cos(14 * a + 6 * v)
        d = 0.237 + 0.051 * sin(3.786 * v) - 0.102 * v**3 + 0.009 * cos(17 * a - 6 * v)
        return V((r * sin(a), -d * cos(a), 0.959 + 0.384 * v + 0.004 * sin(11 * a)))

    cloth(
        "Sleeveless doublet",
        vest,
        49,
        34,
        back,
        lambda u, v: (311 + 52 * sin(5 * u), 219 - 85 * v),
    )
    edge = 0 if s > 0 else 1
    b.tube("Facing", lambda t: vest(edge, t), lambda t: 0.012, leather, 44)
    for j in range(7):
        spot(vest(edge, 0.067 + 0.126 * j) - Y * 0.012, 0.0081, brass)

    def lapel(u, v):
        return vest(edge + s * u * 0.087 * sin(pi * v) ** 2, 0.297 + 0.699 * v) + V(
            (s * 0.042 * u * sin(pi * v), -0.041 * sin(pi * v) - 0.014, 0.041 * u)
        )

    cloth("Lapel", lapel, 9, 18, front, lambda u, v: (278 + 12 * u, 191 - 42 * v))
    b.tube("Turned edge", lambda t: lapel(1, t), lambda t: 0.0053, umber, 29)


def strap(t):
    return V((0.164 - 0.373 * t, 0.129 + 0.156 * sin(2.464 * t), 1.331 - 0.376 * t))


b.tube("Shoulder strap", strap, lambda t: 0.025, leather, 44)
for j in range(9):
    spot(strap((j + 0.281) / 9) + Y * 0.023, 0.0054, brass)
b.bone = "Cravat"


def scarf(u, v):
    a = tau * u
    r = 0.114 + 0.067 * v + 0.032 * sin(pi * v) + 0.008 * cos(11 * a + 9 * v)
    return V(
        (
            r * sin(a),
            -0.024 - (r + 0.046 * v) * cos(a),
            1.375 - v * (0.113 + 0.118 * abs(cos(a)) ** 4) + 0.012 * sin(4 * a + 3 * v),
        )
    )


cloth(
    "Red scarf",
    scarf,
    64,
    19,
    front,
    lambda u, v: (337 + 12 * sin(6 * u), 153 + 15 * v),
)
for j in range(4):
    b.tube(
        "Scarf piping", lambda t: scarf(t, 0.117 + 0.269 * j), lambda t: 0.008, wine, 64
    )
for j in range(14):
    p = scarf(0.39 + 0.22 * j / 14, 1)
    line(p, p - Z * rng.uniform(0.007, 0.039), 0.003, wine)
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    a = points[b.bone]
    c = points["Forearm" + k]
    q = Z.rotation_difference((c - a).normalized())

    def sleeve(u, v):
        angle = tau * u
        r = (
            0.078
            + 0.025 * sin(v * 2.367)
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
        47,
        29,
        front,
        lambda u, v: (210 + 9 * sin(7 * u) + 12 * v, 193 + 29 * v),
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
            (0.038, 0.072, 0.071, 0),
            (0.115, 0.067, 0.061, 0),
            (0.156, 0.047, 0.043, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.037, 0.038, 0),
        ],
        front,
        lambda u, v: (163 + 8 * sin(6 * u) - 18 * v, 211 + 4 * v),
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
            (r * sin(a), -r * cos(a), -0.061 + 0.136 * v + 0.023 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        52,
        24,
        front,
        lambda u, v: (186 + 12 * cos(6 * u), 194 + 27 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.062 * edge), v),
            52,
            4,
            front,
            lambda u, v: (195 + 13 * v, 196 + 13 * u),
        )
    b.tube("Inner seam", lambda t: cuff(t, 0.01), lambda t: 0.014, umber, 47)
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
    globe("Wrist", wrist, (0.042, 0.045, 0.041), flesh, 18)
    band("Cord", wrist - q @ Z * 0.05, 0.046, 0.046, 0.0047, umber, q)
# Panels under the lapels continue the vest over both shoulders.
b.bone = "Spine"
for s in (-1, 1):

    def epaulette(u, v):
        a = (v - 0.5) * pi
        return V(
            (
                s * (0.149 + 0.125 * u + 0.024 * cos(a)),
                0.197 * sin(a),
                1.193 + 0.156 * cos(a) - 0.046 * u + 0.009 * sin(u * 11 + 5 * v),
            )
        )

    cloth(
        "Shoulder panel",
        epaulette,
        14,
        26,
        back,
        lambda u, v: (270 + 19 * u, 136 + 51 * v),
    )
    for e in (0, 1):
        b.tube("Seam", lambda t: epaulette(e, t), lambda t: 0.0058, umber, 24)
    for j in range(9):
        spot(epaulette(0.886, 0.24 + 0.068 * j), 0.0041, brass)
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/brami_dove/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.024
    return local(1.109 * d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
# Keep the asymmetric smile and creases of the reference when the jaw
# wraps around the head. Pull each mouth corner into a shallow dimple.
for i, p in enumerate(vs):
    x, y, z = turn.inverted() @ (p - pivot)
    w = exp(-(((abs(x) - 0.034) / 0.021) ** 2) - ((z + 0.059) / 0.017) ** 2)
    vs[i] += turn @ V((x * 0.093 * w, 0.002 * w, 0.011 * w))
mesh = bpy.data.meshes.new("Vendor")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Brami", mesh)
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
    return (a.x * 627 * (1 - v) + (285 + 4 * u) * v, a.y * 627 * (1 - v) + 58 * v)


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
        (-0.057, 0.075, 0.056, 0.012),
        (-0.021, 0.084, 0.077, 0.012),
        (0.025, 0.089, 0.079, 0.006),
        (0.059, 0.072, 0.069, 0.009),
        (0.078, 0.054, 0.051, 0.008),
        (0.09, 0.029, 0.033, 0.008),
        (0.094, 0, 0, 0.006),
    ],
    front,
    lambda u, v: (278 + 4 * sin(6 * u), 86 - 9 * v),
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
    end = local(0.091 * sin(a), 0.021 - 0.031 * cos(a), -0.076 + 0.042 * abs(sin(a)))
    return p.lerp(end, v) - turn @ Z * (0.005 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (282 + 4 * sin(4 * u), 83 + 4 * v)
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
    p = local(s * 0.093, -0.005, -0.024)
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
    mesh.vertices[i].co -= turn @ (Y * (0.0073 if i in (33, 133) else 0.0081))
b.eyes(mesh, gaze=0.56, opening=0.00427)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.301, 0.255, 0.207, 1)
chestnut = material("Chestnut", (0.036, 0.018, 0.012))
copper = material("Copper", (0.086, 0.049, 0.032))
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
salt = material("Salt grey", (0.173, 0.134, 0.112))
for i in range(66):
    a = 1.163 + 3.946 * i / 65
    length = rng.uniform(0.109, 0.197)
    r = rng.uniform(0.101, 0.128)

    def curl(t):
        k = a + 0.123 * cos(17 * t + i) + 0.108 * sin(9 * t + 0.671 * i)
        return local(
            (r + 0.012 * sin(19 * t + i)) * sin(k),
            -r * cos(k) + 0.058 * t,
            0.079 - length * t + 0.011 * sin(17 * t + i),
        )

    b.tube(
        "Tousled lock",
        curl,
        lambda t: 0.0049 * (1 - t * t) + 0.00061,
        chestnut if i % 4 else copper,
        26,
    )
# Cropped grey moustache and beard, seeded on the measured jaw planes.
for s in (-1, 1):
    for i in range(21):
        c = vs[61 if s < 0 else 291]

        def whisker(t):
            return vs[13].lerp(c, t) + turn @ V(
                (
                    s * (0.002 + 0.022 * t * t),
                    -0.009 + 0.00039 * i - 0.006 * sin(pi * t),
                    0.009 + 0.00053 * i + 0.006 * t**3 + 0.004 * sin(pi * t),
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
        z < -0.084 or (z < -0.019 and abs(x) > 0.054) or (z < -0.049 and abs(x) > 0.039)
    ) and y < -0.027:
        h = rng.uniform(0.019, 0.043)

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
            lambda t: 0.0031 * (1 - t * t) + 0.00027,
            rng.choice([salt, copper, copper, chestnut, chestnut, chestnut]),
            9,
        )
for i in range(36):
    a = i * 2.399
    p = vs[152] + turn @ V((0.038 * cos(a), -0.006 + 0.012 * sin(a), 0.014))
    b.tube(
        "Chin beard",
        lambda t: p
        + turn
        @ V(
            (
                0.003 * sin(t * 5 + a),
                -0.004 * sin(pi * t),
                -(0.024 + 0.009 * cos(a * 3)) * t,
            )
        ),
        lambda t: 0.0031 * (1 - t * t),
        salt if i % 5 == 0 else copper if i % 3 else chestnut,
        13,
    )
# Soft canvas cap, tilted over one eye.
hat = local(0, 0.014, 0.072)
angle = turn @ Q(Y, -0.207) @ Q(X, 0.073)


def crown(u, v):
    a = tau * u
    w = (
        0.117
        + 0.029 * sin(v * pi)
        + 0.008 * cos(8 * a + 2 * v)
        + 0.004 * cos(19 * a - v * 5)
    ) * max(0, 1 - v**5) ** 0.47
    return hat + angle @ V(
        (
            w * sin(a) - 0.046 * v,
            -1.036 * w * cos(a) + 0.024 * v,
            0.009 * cos(4 * a) * sin(v * pi) + 0.108 * v - 0.009 * sin(a * 7 + v * 4),
        )
    )


cloth(
    "Flat cap", crown, 75, 27, back, lambda u, v: (314 + 23 * sin(tau * u), 57 - 31 * v)
)
for j in range(8):
    b.tube(
        "Panel seam",
        lambda t: crown(j / 8, 0.039 + 0.937 * t),
        lambda t: 0.0024,
        leather,
        29,
    )
for i in range(2):
    b.tube(
        "Hat band",
        lambda t: crown(t, 0.024 + 0.079 * i),
        lambda t: 0.007,
        leather if i else umber,
        69,
    )
globe("Button", crown(0, 1), (0.012, 0.013, 0.008), umber)
b.bone = "Peak"


def peak(u, v):
    a = (u - 0.5) * 2.651
    w = 0.114 + 0.062 * v * cos(a) ** 2
    return hat + angle @ V(
        (w * sin(a), -w * cos(a) - 0.009, 0.003 - 0.031 * sin(a) ** 2 + 0.011 * v)
    )


cloth(
    "Leather peak",
    peak,
    49,
    12,
    front,
    lambda u, v: (267 + 12 * sin(5 * u), 44 + 6 * v),
)
b.tube("Welt", lambda t: peak(t, 1), lambda t: 0.004, leather, 56)
for j in range(29):
    line(peak(j / 29, 0.916), peak((j + 0.46) / 29, 0.916), 0.0011, hemp)
# The indigo bottle is held firmly by the lower half. A small stopper
# hangs on a brass hinge when the merchant measures out his wares.
glass = material("Smoke glass", (0.038, 0.043, 0.057))
glass.roughness = 0.114
glass.metallic = 0.361
glint = material("Reflected sunlight", (0.676, 0.571, 0.443))
shade = material("Deep shade", (0.011, 0.018, 0.039))
shade.roughness = 0.188
shade.metallic = 0.376
blue = material("Blue margin", (0.117, 0.281, 0.362))
blue.metallic = 0.426
b.bone = "Flask"
origin = points["Flask"]
spin(
    "Brine glass",
    origin,
    [
        (-0.071, 0),
        (-0.078, 0.033),
        (-0.069, 0.052),
        (-0.046, 0.063),
        (-0.01, 0.069),
        (0.029, 0.062),
        (0.051, 0.046),
        (0.062, 0.024),
        (0.084, 0.022),
        (0.091, 0.029),
        (0.099, 0.028),
        (0.102, 0.016),
        (0.077, 0.013),
    ],
    glass,
    48,
)
for z, r in ((-0.067, 0.054), (0.084, 0.024), (0.098, 0.026)):
    band("Gilt", origin + Z * z, r, r, 0.0038, brass)
for j in range(2):
    b.tube(
        "Glint",
        lambda t: origin
        + V(
            (-0.032 + 0.019 * j, -0.056 - 0.008 * j + 0.021 * t * t, 0.013 + 0.031 * t)
        ),
        lambda t: 0.0026 * (1 - 0.79 * t),
        glint,
        14,
    )
band("Bottom", origin - Z * 0.058, 0.057, 0.057, 0.005, umber)
b.bone = "Stopper"
line(origin + V((0.029, 0, 0.089)), origin + V((0.017, 0, 0.111)), 0.0042, brass)
spot(origin + V((0.029, 0, 0.089)), 0.006, gold)
spin("Seal", origin, [(0.093, 0.016), (0.115, 0.019), (0.119, 0.018), (0.12, 0)], umber)
band("Seal ring", origin + Z * 0.113, 0.019, 0.018, 0.004, gold)
b.bone = "Hand.1"
p = origin + V((0.017, 0.055, -0.023))
globe("Palm", p, (0.054, 0.037, 0.053), flesh, 20)
line(points["Hand.1"], p, 0.033, flesh)
for i in range(4):

    def curl(t):
        a = 0.194 + 2.42 * t - 0.053 * i
        r = 0.078 - 0.012 * (i / 3) ** 2
        return origin + V(
            (r * sin(a), r * cos(a), 0.017 - 0.021 * i + 0.004 * cos(pi * t))
        )

    b.tube("Bottle grip", curl, lambda t: 0.0128 * (1 - 0.185 * t), flesh, 19)
    globe("Tip", curl(1), (0.011, 0.012, 0.011), flesh, 9)
    globe(
        "Nail",
        curl(1) + V((0.006, -0.007, 0.001)),
        (0.006, 0.003, 0.005),
        hemp,
        8,
        Q(Z, 0.644),
    )


def thumb(t):
    return origin + V(
        (-0.013 - 0.059 * sin(t * 2.157), 0.057 - 0.106 * t, -0.016 + 0.059 * t)
    )


b.tube("Thumb", thumb, lambda t: 0.016 - 0.004 * t, flesh, 18)
globe("Thumb tip", thumb(1), (0.013, 0.014, 0.013), flesh, 10)
# An open bargaining gesture. Let all five fingers respond independently
# when he cups liquid, flicks his hand and calls for another sale.
b.bone = "Hand.-1"
p = points["Offer.0"]
q = Q(Z, 0.374) @ Q(Y, 0.168)
globe("Palm", p, (0.066, 0.052, 0.025), flesh, 19, q)
line(points["Hand.-1"], p, 0.034, flesh)
globe("Thenar", p + q @ V((0.009, 0.024, 0.013)), (0.038, 0.027, 0.019), flesh, 14, q)
for i in range(5):
    b.bone = f"Offer.{i}"
    length = [0.074, 0.091, 0.102, 0.091, 0.079][i]

    def digit(t):
        if i == 4:
            return p + q @ V(
                (
                    0.022 - 0.048 * t,
                    0.038 + 0.055 * t,
                    0.009 + 0.051 * t + 0.009 * sin(t * pi),
                )
            )
        return p + q @ V(
            (
                -0.043 - length * t,
                0.023 * (i - 1.5) * (1 + 0.671 * t),
                0.037 * t * t - 0.005 * sin(2 * t * pi),
            )
        )

    r = 0.0116 if i < 4 else 0.0161
    b.tube(
        "Finger", digit, lambda t: r * (1 - 0.239 * t + 0.033 * sin(11 * t)), flesh, 17
    )
    globe("Tip", digit(1), (r * 0.828, r * 0.807, r * 0.82), flesh, 10)
    globe(
        "Nail",
        digit(1) + V((-0.004, -0.002, -0.006)),
        (0.006, 0.006, 0.002),
        hemp,
        9,
        Q(Y, 0.617),
    )
    globe("Joint", digit(0.485), (r * 0.979, r * 0.95, r * 0.931), flesh, 10)
# A palm-sized patch of shade. A rippled rim and small scattered
# droplets describe a turning liquid surface from either side.
for i in range(15):
    b.bone = f"Shade.{i}"
    p = points[b.bone]
    if i:
        globe("Spray", p, (0.012, 0.016, 0.028), blue if i % 4 else shade, 12)
        spot(p - Y * 0.014, 0.004, glint)
    else:

        def ripple(u, v):
            a = tau * u
            d = (0.171 + 0.019 * sin(9 * a) + 0.009 * sin(15 * a)) * sin(pi * v)
            return p + V(
                (
                    d * sin(a),
                    -0.055 * cos(v * pi) + 0.017 * sin(a * 5) * d * 5,
                    d * cos(a),
                )
            )

        b.grid("Shade", ripple, 84, 24, shade)
        b.tube("Silver edge", lambda t: ripple(t, 0.472), lambda t: 0.006, blue, 97)
        for j in range(8):
            b.tube(
                "Ripple",
                lambda t: ripple((j + 0.67 * t) / 8, 0.292 + 0.031 * sin(9 * t))
                - Y * 0.006,
                lambda t: 0.0036 * sin(pi * t),
                glint if j % 3 else blue,
                14,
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


counts = dict(Idle=104, Move=36, Attack=60, Hit=18, Victory=74, Yield=58)
flight = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    call = beat("Idle", 0.043, 0.215, 0.297, 0.53)
    price = beat("Idle", 0.299, 0.513, 0.566, 0.739)
    shrug = beat("Idle", 0.575, 0.767, 0.839, 0.978)
    step = sin(p) if name == "Move" else 0

    def wind(a, b, c, d):
        return beat("Attack", a / 60, b / 60, c / 60, d / 60)

    cup = wind(0, 10, 19, 25)
    tip = wind(7, 14, 19, 25)
    coil = wind(19, 23, 24, 29)
    flick = wind(22, 29, 31, 40)
    catch = wind(31, 41, 43, 50)
    cork = wind(42, 52, 54, 60)
    hit = beat("Hit", 0, 0.112, 0.193, 0.472)
    guard = beat("Hit", 0.128, 0.41, 0.519, 0.976)
    toast = beat("Victory", 0.029, 0.251, 0.301, 0.529)
    boast = beat("Victory", 0.241, 0.496, 0.584, 0.807)
    grand = beat("Victory", 0.596, 0.911)
    shock = beat("Yield", 0.021, 0.152, 0.241, 0.552)
    sag = beat("Yield", 0.139, 0.617)
    despair = beat("Yield", 0.463, 0.921)
    shift = V(
        (
            -0.042 * step
            - 0.041 * call
            + 0.036 * price
            - 0.027 * shrug
            + 0.027 * cup
            - 0.089 * coil
            + 0.067 * flick
            + 0.051 * catch
            - 0.031 * cork
            - 0.078 * hit
            + 0.052 * toast
            - 0.083 * boast
            + 0.079 * grand
            + 0.093 * sag,
            0.031 * price
            - 0.031 * cup
            + 0.083 * coil
            - 0.151 * flick
            + 0.021 * catch
            + 0.069 * hit
            + 0.045 * toast
            - 0.046 * boast
            + 0.062 * shock
            - 0.091 * despair,
            0.009 * rest
            - 0.035 * step**2
            - 0.037 * call
            - 0.036 * price
            - 0.026 * shrug
            - 0.081 * cup
            - 0.103 * coil
            - 0.106 * flick
            - 0.047 * catch
            - 0.031 * cork
            - 0.061 * hit
            - 0.044 * guard
            - 0.031 * toast
            - 0.056 * boast
            - 0.021 * grand
            - 0.226 * sag,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.028 * rest
        + 0.104 * call
        + 0.179 * price
        - 0.074 * shrug
        + 0.073 * step**2
        + 0.168 * cup
        - 0.066 * coil
        + 0.251 * flick
        + 0.139 * catch
        - 0.078 * cork
        - 0.193 * hit
        + 0.228 * guard
        - 0.162 * toast
        + 0.179 * boast
        - 0.111 * grand
        - 0.151 * shock
        + 0.216 * sag
        + 0.241 * despair
    )
    twist = (
        0.229 * call
        - 0.283 * price
        + 0.132 * shrug
        + 0.166 * step
        - 0.124 * cup
        - 0.439 * coil
        + 0.467 * flick
        - 0.296 * catch
        + 0.126 * cork
        - 0.284 * hit
        + 0.212 * guard
        + 0.261 * toast
        - 0.373 * boast
        + 0.238 * grand
        + 0.291 * shock
        - 0.149 * despair
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.063 * step
            - 0.112 * call
            + 0.074 * price
            + 0.041 * cup
            - 0.143 * coil
            + 0.154 * flick
            - 0.069 * catch
            - 0.167 * hit
            + 0.118 * guard
            + 0.169 * toast
            - 0.124 * boast
            + 0.089 * grand
            + 0.169 * sag,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.412 * call
            + 0.522 * price
            - 0.163 * shrug
            - 0.131 * step
            + 0.207 * cup
            + 0.239 * coil
            - 0.484 * flick
            + 0.303 * catch
            - 0.149 * cork
            + 0.291 * hit
            - 0.097 * guard
            + 0.217 * toast
            - 0.295 * boast
            - 0.308 * grand
            + 0.232 * shock
            - 0.197 * despair,
        )
        @ Q(
            X,
            0.039 * rest
            - 0.047 * call
            + 0.263 * price
            - 0.149 * shrug
            + 0.052 * step
            + 0.315 * cup
            - 0.12 * coil
            - 0.163 * flick
            + 0.163 * catch
            + 0.157 * cork
            - 0.233 * hit
            + 0.284 * guard
            - 0.167 * toast
            + 0.239 * boast
            - 0.154 * grand
            - 0.187 * shock
            + 0.257 * sag
            + 0.287 * despair,
        )
        @ Q(
            Y,
            0.098 * call
            - 0.142 * price
            + 0.134 * shrug
            + 0.181 * cup
            - 0.118 * coil
            + 0.123 * flick
            - 0.154 * hit
            + 0.162 * toast
            - 0.217 * boast
            + 0.163 * despair,
        ),
    )
    key(
        "Peak",
        Q(
            X,
            0.022 * rest
            + 0.069 * step
            + 0.064 * call
            - 0.127 * shrug
            + 0.142 * cup
            - 0.157 * coil
            + 0.168 * flick
            - 0.083 * catch
            + 0.184 * hit
            - 0.094 * boast
            + 0.093 * sag,
        ),
    )
    key(
        "Cravat",
        Q(
            Y,
            0.076 * step
            + 0.072 * price
            - 0.091 * coil
            + 0.103 * flick
            + 0.153 * hit
            - 0.091 * toast
            + 0.081 * sag,
        ),
    )
    key(
        "Pouch",
        Q(
            X,
            -0.173 * step
            + 0.133 * cup
            - 0.151 * coil
            + 0.151 * flick
            - 0.176 * hit
            + 0.147 * boast
            - 0.268 * sag,
        ),
    )
    key(
        "Shadecloth",
        Q(
            X,
            0.199 * step
            + 0.156 * call
            + 0.16 * cup
            - 0.194 * coil
            + 0.291 * flick
            - 0.031 * catch
            + 0.141 * hit
            + 0.113 * boast
            - 0.127 * grand
            + 0.157 * sag,
        )
        @ Q(
            Y,
            0.103 * step
            - 0.16 * coil
            + 0.198 * flick
            - 0.173 * hit
            + 0.158 * boast
            + 0.163 * sag,
        ),
    )
    key(
        "Watch",
        Q(
            Y,
            0.173 * step
            + 0.131 * call
            - 0.171 * price
            + 0.18 * cup
            - 0.252 * coil
            + 0.317 * flick
            - 0.191 * catch
            + 0.248 * hit
            - 0.21 * toast
            + 0.242 * boast
            - 0.157 * grand
            + 0.158 * sag,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.121 * step)
            + Z * (0.081 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.253 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.191 * step
                + 0.062 * cup
                - 0.172 * flick
                + 0.138 * hit
                - 0.164 * despair,
            )
            @ Q(Y, -s * (0.098 * coil + 0.096 * flick + 0.091 * boast + 0.219 * sag)),
            Z * max(0, -shift.z - 0.017),
        )
    palm = points["Offer.0"] + V(
        (
            -0.031 * rest + 0.077 * step,
            -0.024 * rest + 0.086 * step,
            0.022 * rest + 0.069 * step**2,
        )
    )
    bottle = origin + V(
        (
            0.014 * rest - 0.031 * step,
            0.022 * rest - 0.068 * step,
            0.013 * rest - 0.044 * step,
        )
    )
    for w, a, c in [
        (call, (-0.417, -0.553, 1.308), (0.438, -0.264, 1.267)),
        (price, (-0.271, -0.487, 1.136), (0.297, -0.411, 1.339)),
        (shrug, (-0.677, -0.336, 1.183), (0.542, -0.294, 1.302)),
        (cup, (-0.083, -0.473, 1.017), (0.041, -0.457, 1.347)),
        (tip, (-0.067, -0.482, 1.042), (0.019, -0.47, 1.316)),
        (coil, (-0.511, -0.381, 1.024), (0.327, -0.382, 1.306)),
        (flick, (-0.017, -0.797, 1.167), (0.469, -0.221, 1.208)),
        (catch, (-0.331, -0.471, 0.981), (0.266, -0.459, 1.206)),
        (cork, (-0.467, -0.416, 1.182), (0.373, -0.417, 1.161)),
        (hit, (-0.687, -0.203, 1.297), (0.393, -0.326, 1.331)),
        (guard, (-0.152, -0.396, 1.103), (0.144, -0.376, 1.247)),
        (toast, (-0.549, -0.277, 1.085), (0.406, -0.387, 1.673)),
        (boast, (-0.342, -0.559, 1.172), (0.253, -0.428, 1.261)),
        (grand, (-0.689, -0.257, 1.313), (0.536, -0.221, 1.506)),
        (shock, (-0.584, -0.359, 1.317), (0.518, -0.223, 1.206)),
        (sag, (-0.472, -0.423, 0.751), (0.494, -0.423, 0.844)),
        (despair, (-0.171, -0.534, 0.882), (0.216, -0.513, 0.926)),
    ]:
        palm = palm.lerp(V(a), w)
        bottle = bottle.lerp(V(c), w)
    pour = (
        Q(
            Z,
            0.066 * step
            + 0.153 * call
            - 0.214 * price
            + 0.167 * coil
            - 0.093 * flick
            + 0.18 * hit
            - 0.18 * boast,
        )
        @ Q(
            Y,
            0.086 * rest
            + 0.162 * step
            + 0.143 * call
            - 0.211 * price
            + 0.184 * shrug
            - 0.237 * cup
            - 1.932 * tip
            + 0.183 * coil
            + 0.164 * flick
            - 0.221 * catch
            - 0.196 * cork
            + 0.346 * hit
            - 0.264 * guard
            + 0.202 * toast
            - 0.193 * boast
            + 0.221 * grand
            + 0.187 * shock
            - 0.227 * sag,
        )
        @ Q(
            X,
            0.107 * call
            - 0.164 * price
            + 0.126 * flick
            + 0.144 * catch
            - 0.131 * hit
            + 0.19 * boast
            + 0.207 * despair,
        )
    )
    offer = (
        Q(
            Z,
            0.104 * rest
            + 0.247 * step
            + 0.548 * call
            + 0.75 * price
            - 0.263 * shrug
            + 0.626 * cup
            + 0.161 * coil
            + 1.05 * flick
            + 0.684 * catch
            + 0.312 * cork
            - 0.286 * hit
            + 0.638 * guard
            - 0.129 * toast
            + 0.807 * boast
            - 0.294 * grand
            + 0.619 * despair,
        )
        @ Q(
            Y,
            0.127 * rest
            + 0.169 * call
            + 0.221 * price
            + 0.218 * shrug
            - 0.161 * cup
            - 0.149 * coil
            + 0.713 * flick
            - 0.396 * catch
            + 0.426 * hit
            + 0.167 * guard
            - 0.164 * toast
            + 0.141 * boast
            + 0.411 * grand
            + 0.168 * shock
            - 0.481 * sag
            + 0.216 * despair,
        )
        @ Q(
            X,
            0.138 * step
            + 0.147 * call
            - 0.22 * price
            + 0.273 * coil
            + 0.333 * flick
            - 0.261 * guard
            + 0.313 * boast
            - 0.242 * despair,
        )
    )
    for s, k, mat, target in [(1, ".1", pour, bottle), (-1, ".-1", offer, palm)]:
        a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
        shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
        offset = mat @ (h - points["Flask" if s == 1 else "Offer.0"])
        delta = target + offset - shoulder
        limit = (c - a).length + (h - c).length - 0.008
        if delta.length > limit:
            target -= delta.normalized() * (delta.length - limit)
        local = points["Spine"] + spine.inverted() @ (
            target + offset - points["Spine"] - shift
        )
        reach(
            key,
            ["Arm" + k, "Forearm" + k, "Hand" + k],
            local,
            V((s * 0.84, 0.091, -1)),
            spine.inverted() @ mat,
        )
    key("Flask")
    release = wind(5, 10, 44, 52)
    key("Stopper", Q(Y, release * 2.117))
    for i in range(5):
        curl = (
            0.091 * rest
            + 0.257 * call
            + 0.413 * price
            - 0.151 * shrug
            + 0.424 * cup
            + 0.496 * coil
            - 0.196 * flick
            + 0.236 * catch
            + 0.271 * hit
            + 0.354 * guard
            + 0.176 * boast
            + 0.402 * sag
        )
        key(
            f"Offer.{i}",
            Q(Y, curl * (0.427 + 0.13 * i) if i != 4 else 0)
            @ Q(X, -0.42 * curl if i == 4 else 0),
        )
    # The first swirl forms in the hand. Secondary drops fall from the
    # mouth of the glass, follow the flick, then peel off the leading rim.
    cup_pos = palm + offer @ V((-0.026, -0.012, 0.076))
    lip = bottle + pour @ Z * 0.107
    for i in range(15):
        k = f"Shade.{i}"
        start = 27 + i % 3
        end = start + 17
        if name == "Attack" and frame == start:
            flight[i] = cup_pos.copy()
        u = min(1, max(0, (frame - start) / 8))
        late = max(0, frame - start - 8)
        pos = cup_pos
        visible = wind(14, 21, end - 6, end)
        if i:
            progress = min(1, max(0, (frame - 12 - i % 6) / 5))
            pos = lip.lerp(cup_pos, progress**1.41) + V(
                (0.011 * sin(i * 7), 0.005 * cos(i * 3), 0)
            )
            visible = wind(11 + i % 6, 13 + i % 6, end - 6, end)
        if frame >= start:
            target = V((0, -1.55, 1.1))
            if i:
                target += V(
                    (0.248 * cos(i * 2.4), 0.107 * sin(i), 0.237 * sin(i * 2.4))
                )
            pos = flight.get(i, cup_pos).lerp(target, u) + V(
                (0, -0.072 * late, 0.067 * sin(pi * u) - 0.006 * late**2)
            )
        active = wind(9, 11, end, end + 2)
        angle = active * (0.317 * i + 1.69 * u + 0.121 * late)
        key(
            k,
            Q(X, active * ((1 - u) * 1.414 if not i else u * 1.556)) @ Q(Y, angle),
            active * (pos - points[k] - shift),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(
            0.0001, visible * ((0.31 + 0.72 * u) if not i else 0.697 + 0.334 * u)
        )
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
