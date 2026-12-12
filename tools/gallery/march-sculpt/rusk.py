"""Iben Rusk, grave gardener of the Graven March. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Iben Rusk"]
# The studio scan fused the bean horn and hands into the draped chest.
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


pivot = V((0, -0.053, 1.613))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.489), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.157, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.201, 0.003, 1.366), "Spine")
    joint("Forearm" + k, (s * 0.315, -0.149, 1.109), "Arm" + k)
    joint(
        "Hand" + k,
        (0.008, -0.346, 1.392) if s < 0 else (0.249, -0.335, 1.118),
        "Forearm" + k,
    )
joint("Implement", (-0.002, 0, 1), "Hand.1")
bones["Implement"].head = bones["Hand.1"].head
bones["Implement"].tail = bones["Implement"].head + 0.093 * Z
joint("Hat", (-0.09, -0.028, 1.749), "Head")
joint("Tassel", (-0.332, 0.012, 1.668), "Hat")
joint("Braid", (-0.094, -0.063, 1.549), "Head")
joint("Basket", (-0.248, -0.024, 0.936), "Root")
joint("Pods", (-0.341, -0.063, 0.826), "Basket")
joint("Shears", (-0.047, -0.265, 1.01), "Root")
joint("Fingers", (0.056, -0.35, 1.397), "Hand.-1")
for i in range(16):
    joint(f"Bean.{i}", (0, 0, 1.35), "Root")
for i in range(6):
    joint(f"Shoot.{i}", (0, 0, 0.71), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(707)
front = paint("Grave garden", folder / "march-concepts/iben_rusk.webp")
back = paint("Knotted shawl", folder / "march-back-paintings/iben_rusk-rear.webp")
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
blue = material("Indigo", (0.027, 0.061, 0.157))
silk = material("Moonlit blue", (0.114, 0.212, 0.367))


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
    p = V((0.157 * s, 0.067 * s, 0))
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
        lambda u, v: (316 + s * 67 + 17 * sin(tau * u), 601 - v * 47),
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

# Layers of full, gathered skirts. Use the two paintings as complementary
# swatches instead of baking prop shadows into the moving cloth.
for s in (-1, 1):
    b.bone = f"Apron.{s}"
    for layer in range(4):

        def pleat(u, v):
            t = u if s > 0 else 1 - u
            a = s * pi * t
            if layer == 1:
                a = s * (0.094 + 0.918 * pi * t)
            if layer == 2:
                a = s * (-0.372 + 1.37 * t) + (pi if s < 0 else 0)
            if layer == 3:
                a = s * (-0.311 + 1.11 * t) + (pi if s < 0 else 0)
            fold = (
                0.019 * sin(14 * a + 2 * v + layer)
                + 0.008 * cos(24 * a - 3 * v)
                + 0.004 * sin(39 * a + v)
            )
            r = (
                0.217
                + 0.197 * (1 - v) ** 1.369
                + 0.017 * layer
                + fold * (1 - 0.493 * v)
            )
            hem = (
                [0.161, 0.226, 0.317, 0.491][layer]
                + 0.019 * sin(16 * a)
                + 0.043 * t
                + 0.074 * layer * t / 3
                + 0.006 * cos(51 * a + layer)
            )
            return V((r * sin(a), -0.821 * r * cos(a), hem + (1.065 - hem) * v))

        def pigment(u, v):
            x, y, z = pleat(u, v)
            if layer == 0:
                return (315 + x * 147, 548 - 76 * v)
            if layer == 1:
                return (229 + 13 * sin(13 * u + v), 516 - 109 * v)
            return (323 + 114 * x, 418 - 131 * v + 7 * sin(6 * u))

        obj = cloth(
            "Apron" if layer > 1 else "Gathered skirt",
            pleat,
            53,
            29,
            back if layer != 3 else front,
            pigment,
        )
        g = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = max(0, min(1, (vert.co.z - 0.582) * 2.43))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        b.tube(
            "Seam",
            lambda u: pleat(u, 0),
            lambda t: 0.0023,
            umber if layer < 2 else hemp,
            54,
        )
        if layer > 1:
            for i in range(25):
                p = pleat(i / 25, 0)
                line(p, p - Z * rng.uniform(0.004, 0.024) + X * 0.004 * s, 0.0015, hemp)

b.bone = "Spine"
profile(
    "Dress",
    V(),
    [
        (0.934, 0.214, 0.173, 0),
        (1.052, 0.204, 0.172, 0),
        (1.178, 0.229, 0.202, -0.009),
        (1.283, 0.245, 0.188, -0.008),
        (1.351, 0.244, 0.157, 0),
        (1.404, 0.167, 0.134, 0),
        (1.456, 0.095, 0.1, -0.021),
    ],
    back,
    lambda u, v: (322 + 52 * sin(tau * u), 211 - 76 * v),
)
profile(
    "Neck",
    V(),
    [
        (1.399, 0.093, 0.084, -0.023),
        (1.47, 0.075, 0.075, -0.027),
        (1.518, 0.066, 0.068, -0.033),
        (1.577, 0.082, 0.071, -0.039),
    ],
    front,
    lambda u, v: (312 + 6 * sin(tau * u), 117 - 22 * v),
)
for s in (-1, 1):
    for j in range(2):

        def shawl(u, v):
            t = u if s < 0 else 1 - u
            a = s * (0.036 + t * pi)
            fold = 0.009 * sin(19 * a - 5 * v) + 0.004 * cos(57 * a + v)
            r = 0.356 - 0.23 * v + 0.024 * j + fold
            hem = (
                1.163
                - 0.131 * t
                + 0.083 * j
                + 0.024 * sin(15 * a)
                + 0.012 * sin(51 * a)
                + 0.047 * cos(5 * a)
            )
            return V((r * sin(a), -0.728 * r * cos(a), hem + (1.479 - hem) * v**0.65))

        cloth(
            "Shawl",
            shawl,
            68,
            24,
            back,
            lambda u, v: (295 + 38 * sin(3 * u), 205 - 46 * v),
        )
        b.tube("Unravelling", lambda t: shawl(t, 0), lambda t: 0.003, leather, 64)
        for i in range(22):
            p = shawl(i / 22, 0)
            b.tube(
                "Fringe",
                lambda t: p
                + V((s * 0.012 * sin(6 * t + i), 0.006 * sin(7 * t + i), -0.061 * t)),
                lambda t: 0.0023 * (1 - t),
                umber,
                8,
            )

    def end(u, v):
        a = s * (1.594 + 0.722 * u + 0.224 * v)
        w = 0.427 - 0.157 * v + 0.018 * sin(24 * u + v * 5)
        h = 0.39 + 0.24 * u + 0.027 * cos(32 * u)
        return V((w * sin(a), -w * 0.732 * cos(a), h + (1.36 - h) * v))

    cloth(
        "Trailing wrap",
        end,
        36,
        27,
        back,
        lambda u, v: (227 + 13 * sin(11 * u), 362 - 173 * v),
    )
    for i in range(14):
        p = end(i / 14, 0)
        line(p, p - Z * rng.uniform(0.019, 0.107) + X * 0.009 * s, 0.0019, umber)
for j in range(4):

    def cowl(u, v):
        a = tau * u + 0.183 * j
        w = 0.131 + 0.028 * j + 0.016 * sin(pi * v) + 0.008 * cos(5 * a)
        return V(
            (
                w * sin(a),
                -0.935 * w * cos(a) - 0.017,
                1.417 + 0.057 * v - 0.024 * j + 0.046 * sin(a + j * 0.7),
            )
        )

    cloth(
        "Cowl", cowl, 48, 10, back, lambda u, v: (303 + 21 * sin(6 * u), 183 - 17 * v)
    )
b.bone = "Root"
for j in range(3):
    p = V((0, 0, 1.028 + 0.034 * j))
    q = Q(Y, 0.118 * sin(4 * j))
    profile(
        "Plaited girdle",
        p,
        [(-0.03, 0.254, 0.202, 0), (0.029, 0.254, 0.202, 0)],
        back,
        lambda u, v: (323 + 32 * sin(6 * u), 236 - 11 * v),
        turn=q,
    )
    for s in (-1, 1):
        band("Girdle edging", p + q @ (Z * s * 0.029), 0.253, 0.205, 0.004, leather, q)
for s in (-1, 1):
    b.tube(
        "Bow",
        lambda t: V(
            (
                s * 0.109 * sin(pi * t),
                -0.219 + 0.008 * cos(5 * t),
                1.041 + 0.046 * sin(t * tau),
            )
        ),
        lambda t: 0.009,
        leather,
    )
    b.tube(
        "Ends",
        lambda t: V((s * 0.048 * t, -0.207 - 0.036 * t, 1.033 - 0.169 * t)),
        lambda t: 0.007,
        leather,
    )
    p = V((s * 0.266, 0.184 * s, 0.776))
    profile(
        "Linen pouch",
        p,
        [
            (-0.106, 0.011, 0.02, 0),
            (-0.092, 0.069, 0.06, 0),
            (-0.062, 0.081, 0.075, 0),
            (0.035, 0.065, 0.071, 0),
            (0.084, 0.026, 0.029, 0),
            (0.114, 0.051, 0.051, 0),
        ],
        back,
        lambda u, v: (252 + 11 * sin(6 * u), 347 - 36 * v),
    )
    line(p + Z * 0.065, p + Z * 0.28 - V((s * 0.07, 0.058 * s, 0)), 0.009, leather)
    band("Twine", p + 0.081 * Z, 0.046, 0.045, 0.006, hemp)
b.bone = "Shears"
p = points["Shears"]
line(p + V((0, 0.072, 0.053)), p - 0.047 * Z, 0.006, leather)
for s in (-1, 1):
    band(
        "Snip handle",
        p + V((s * 0.028, -0.008, -0.069)),
        0.024,
        0.031,
        0.0047,
        iron,
        Q(X, pi / 2),
    )
    profile(
        "Garden snip",
        p - 0.128 * Z - 0.032 * Y,
        [
            (-0.169, 0.002, 0.002, 0),
            (-0.032, 0.013, 0.004, 0),
            (0.032, 0.008, 0.004, 0),
        ],
        iron,
        None,
        6,
        Q(X, -0.47) @ Q(Y, -s * 0.111),
    )
globe("Pin", p - 0.128 * Z - 0.032 * Y, (0.009, 0.008, 0.009), brass)

# A willow basket. Alternating over-and-under courses and the radial
# uprights are separate curves, so the openwork survives a close view.
b.bone = "Basket"
basket = V((-0.368, -0.057, 0.757))
for i in range(17):

    def cane(u):
        a = tau * u
        r = 0.107 + 0.0021 * i + 0.0043 * cos(11 * a + pi * i)
        return basket + V(
            (r * sin(a), r * cos(a), -0.084 + 0.011 * i + 0.002 * cos(4 * a))
        )

    b.tube("Willow", cane, lambda u: 0.0067, hemp if i % 3 else umber, 56)
for i in range(22):
    a = tau * i / 22
    off = V((sin(a), cos(a), 0))
    line(
        basket + off * 0.103 - 0.085 * Z,
        basket + off * 0.144 + 0.095 * Z,
        0.0054,
        umber,
    )
for i in (-1, 1):
    line(basket + V((0, 0.091 * i, 0.077)), points["Basket"], 0.011, leather)
band("Basket lip", basket + 0.093 * Z, 0.143, 0.143, 0.011, hemp)
spin(
    "Loam", basket, [(-0.085, 0), (-0.075, 0.105), (0.062, 0.132), (0.067, 0)], leather
)
b.bone = "Pods"
for i in range(14):
    a = i * 2.39996
    h = rng.uniform(0.207, 0.456)
    radius = rng.uniform(0.047, 0.122)

    def stem(t):
        return basket + V(
            (
                radius * (1 + 0.752 * t) * sin(a) - 0.066 * t,
                radius * (1 + 0.414 * t) * cos(a),
                0.039 + h * t,
            )
        )

    b.tube("Dry poppy", stem, lambda t: 0.0041 - 0.0018 * t, hemp, 10)
    p = stem(1)
    globe("Seed head", p, (0.018, 0.017, 0.023), umber, 12)
    spin("Star", p, [(0.019, 0.009), (0.027, 0.018), (0.03, 0)], hemp, 8)
    for j in range(4):
        v = V((0.011 * sin(j * pi / 2), 0.011 * cos(j * pi / 2), 0))
        line(p + v + 0.021 * Z, p + v * 1.5 + 0.038 * Z, 0.0021, umber)

# Cloak sleeves gather underneath a frayed linen roll.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    a = points[b.bone]
    c = points["Forearm" + k]
    q = Z.rotation_difference((c - a).normalized())

    def sleeve(u, v):
        angle = tau * u
        r = (
            0.094
            + 0.019 * v
            + 0.009 * sin(angle * 9 + 4 * v)
            + 0.008 * sin(angle * 4 - v * 21)
        )
        return a.lerp(c, v * 1.114 - 0.189) + q @ V(
            (r * sin(angle), -r * cos(angle), 0.019 * sin(7 * angle) * v)
        )

    cloth(
        "Bell sleeve",
        sleeve,
        38,
        29,
        back,
        lambda u, v: (194 + 14 * sin(7 * u), 178 + 54 * v),
    )
    globe("Gusset", a, (0.108, 0.113, 0.104), leather, 16)
    for j in range(4):
        band(
            "Rolled linen",
            c + q @ (Z * (0.023 * j - 0.111)),
            0.112,
            0.109,
            0.014,
            hemp if j % 2 else umber,
            q,
        )
    b.bone = "Forearm" + k
    wrist = points["Hand" + k]
    q = Z.rotation_difference((wrist - c).normalized())
    l = (wrist - c).length
    profile(
        "Forearm",
        c,
        [
            (-0.033, 0.067, 0.061, 0),
            (0.038, 0.062, 0.061, 0),
            (0.136, 0.054, 0.056, 0),
            (0.199, 0.041, 0.043, 0),
            (l - 0.036, 0.029, 0.031, 0),
            (l, 0.033, 0.034, 0),
        ],
        front,
        lambda u, v: (316 + 6 * sin(tau * u) + 25 * v, 186 - 41 * v),
        turn=q,
    )
    globe("Elbow", c, (0.069, 0.073, 0.064), flesh)
    b.bone = "Hand" + k
    globe("Palm", wrist, (0.057, 0.044, 0.036), flesh, 20)
    if s < 0:
        b.bone = "Fingers"
    for j in range(4):

        def finger(t):
            if s < 0:
                return wrist + V(
                    (
                        0.031 + 0.094 * t - 0.014 * t * t,
                        -0.033 + 0.021 * j + 0.004 * sin(pi * t),
                        0.014 - 0.062 * t * t + 0.004 * j,
                    )
                )
            return wrist + V(
                (
                    -0.012 - 0.087 * t,
                    -0.023 - 0.031 * sin(pi * t) + 0.006 * j,
                    -0.025 - 0.014 * j + 0.056 * t * t,
                )
            )

        b.tube("Finger", finger, lambda t: 0.012 - 0.0041 * t, flesh, 15)
        globe(
            "Nail",
            finger(0.929) + Z * (0.006 if s < 0 else -0.006),
            (0.009, 0.006, 0.004),
            hemp,
            10,
        )
    b.tube(
        "Thumb",
        lambda t: wrist
        + V((-s * 0.078 * t, 0.026 + 0.022 * sin(t * pi), -0.029 * t + 0.014 * s)),
        lambda t: 0.018 - 0.007 * t,
        flesh,
        11,
    )
# A hollow cattle horn. The two walls share a turned rim. The watering
# rose has a dark perforated face, with flared brass sockets around it.
b.bone = "Implement"
rimpoint = V((0.106, -0.365, 1.314))


def arch(t):
    return rimpoint + V(
        (0.058 * t + 0.387 * t * t, -0.061 * t, -0.462 * t + 0.274 * t * t)
    )


def basis(t):
    n = (arch(t + 0.001) - arch(t - 0.001)).normalized()
    x = n.cross(Y).normalized()
    return n, x, n.cross(x)


def radius(t):
    return 0.026 + 0.091 * (1 - t) ** 2 + 0.042 * max(0, t) ** 15


def horn(u, v):
    n, x, y = basis(v)
    return arch(v) + (x * cos(tau * u) + y * sin(tau * u)) * radius(v)


cloth(
    "Watering horn",
    horn,
    52,
    54,
    front,
    lambda u, v: (
        398 + 103 * v + 11 * cos(tau * u),
        192 + 47 * sin(1.83 * v) + 7 * sin(tau * u),
    ),
)
b.grid("Horn interior", lambda u, v: horn(u, v).lerp(arch(v), 0.076), 42, 24, umber)
for h in (0, 0.338, 0.654, 0.921, 1):
    b.tube(
        "Ferrule",
        lambda u: horn(u, h),
        lambda u: 0.0055,
        brass if h in (0, 1) else iron,
        42,
    )
n, dx, dy = basis(1)
q = Z.rotation_difference(n)
spin(
    "Rose", arch(1), [(-0.003, 0), (0, 0.066), (0.008, 0.062), (0.009, 0)], brass, 36, q
)
for j in range(18):
    v = (0.028 if j < 6 else 0.051) * (
        dx * sin(j * tau / (6 if j < 6 else 12))
        + dy * cos(j * tau / (6 if j < 6 else 12))
    )
    spin(
        "Rosette", arch(1) + v, [(0.009, 0.006), (0.011, 0.006), (0.011, 0)], ink, 10, q
    )
pale = material("Bone white", (0.586, 0.402, 0.247))
seed = material("Cream bean", (0.687, 0.551, 0.367))
russet = material("Borlotti", (0.424, 0.162, 0.063))
bud = material("Fresh leaves", (0.164, 0.327, 0.069))
n, dx, dy = basis(0)
spin(
    "Bean bed",
    arch(0.057),
    [(0, 0.105), (0.014, 0.106), (0.014, 0)],
    umber,
    30,
    Z.rotation_difference(n),
)
for i in range(93):
    a = i * 2.39996
    p = (
        arch(0.033)
        + (0.103 * sqrt(i / 93)) * (dx * sin(a) + dy * cos(a))
        + Z * 0.007 * cos(i)
    )
    globe("Bean", p, (0.012, 0.008, 0.007), seed if i % 3 else pale, 10, Q(Z, a))
for i in range(16):
    b.bone = f"Bean.{i}"
    p = points[b.bone]
    globe("Seed", p, (0.017, 0.011, 0.012), seed if i % 4 else russet, 12)
    globe("Hilum", p + Y * 0.009, (0.007, 0.003, 0.004), umber, 8)
for i in range(6):
    b.bone = f"Shoot.{i}"
    p = points[b.bone]
    h = 0.153 + 0.051 * sin(6 * i)
    b.tube(
        "Stem",
        lambda t: p + V((0.004 * sin(t * pi), 0, (h + 0.048) * t)),
        lambda t: 0.006,
        bud,
        11,
    )
    for j in range(5):
        a = j * 2.4

        def leaf(u, v):
            return p + Q(Z, a) @ V(
                (
                    0.103 * u,
                    0.047 * (v * 2 - 1) * sin(pi * u),
                    0.054 + j * 0.022 + 0.074 * sin(u * 2.54) + 0.011 * abs(v - 0.5),
                )
            )

        b.grid("Leaf", leaf, 12, 5, bud)
    for j in range(5):
        a = j * tau / 5
        globe(
            "Petal",
            p + V((0.024 * sin(a), 0.024 * cos(a), h + 0.041)),
            (0.017, 0.025, 0.014),
            pale,
            10,
            Q(Z, -a),
        )
    globe("Heart", p + Z * (h + 0.048), (0.018, 0.018, 0.019), russet, 10)

# Resolve the portrait in the original eye, cheek and chin axes. The
# gardener is concentrating with her eyes closed in the painting.
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/iben_rusk/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)
turn = Q(Z, 0.106) @ Q(Y, -0.183)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 1.917
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured gardener")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Iben", mesh)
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
    return (a.x * 627 * (1 - v) + (311 + 8 * u) * v, a.y * 627 * (1 - v) + 51 * v)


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
        (-0.102, 0.06, 0.058, 0.008),
        (-0.066, 0.078, 0.071, 0.012),
        (-0.021, 0.084, 0.077, 0.012),
        (0.025, 0.089, 0.079, 0.006),
        (0.059, 0.072, 0.069, 0.009),
        (0.078, 0.054, 0.051, 0.008),
        (0.09, 0.029, 0.033, 0.008),
        (0.094, 0, 0, 0.006),
    ],
    front,
    lambda u, v: (325 + 6 * sin(6 * u), 79 - 16 * v),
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
    end = local(0.082 * sin(a), 0.028 - 0.037 * cos(a), -0.089 + 0.061 * abs(sin(a)))
    return p.lerp(end, v) - Z * (0.014 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (311 + 7 * sin(4 * u), 76 + 8 * v)
)
lip = material("Lid rose", (0.227, 0.086, 0.066))
ash = material("Ash", (0.122, 0.092, 0.071))
silver = material("Old silver", (0.364, 0.311, 0.259))
for a, c in ((33, 133), (362, 263)):

    def eye(t):
        return vs[a].lerp(vs[c], t) + turn @ V(
            (0, -0.007 - 0.003 * sin(pi * t), -0.004 * sin(pi * t))
        )

    def lid(t, v):
        return eye(t) + turn @ V((0, -0.0009 * sin(pi * v), v * 0.012 * sin(pi * t)))

    b.grid("Lidded eye", lid, 21, 7, flesh)
    b.tube(
        "Lashes",
        lambda t: eye(t) - turn @ Y * 0.0007,
        lambda t: 0.00142 * sin(pi * t),
        ink,
        23,
    )
    b.tube(
        "Eye fold",
        lambda t: eye(t) - Z * 0.007 * sin(pi * t) + Y * 0.003,
        lambda t: 0.0012 * sin(pi * t),
        lip,
        17,
    )
    b.tube(
        "Brow",
        lambda t: eye(t) + turn @ V((0, -0.004, 0.017 + 0.006 * sin(pi * t))),
        lambda t: 0.0023 * sin(pi * t),
        ash,
        20,
    )
for s in (-1, 1):

    def fold(t):
        return vs[2].lerp(vs[61 if s < 0 else 291], t) + turn @ V(
            (s * (0.009 + 0.004 * sin(pi * t)), 0.008, 0.003 - 0.014 * t)
        )

    b.tube("Smile line", fold, lambda t: 0.0016 * sin(pi * t), lip, 18)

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
for i in range(77):
    a = 1.094 + 4.09 * i / 76
    h = rng.uniform(0.041, 0.086)
    length = rng.uniform(0.149, 0.247)

    def curl(t):
        v = a + 0.091 * sin(14 * t + i) + 0.058 * cos(25 * t - i)
        r = 0.092 + 0.021 * sin(pi * t) + 0.008 * cos(21 * t + i)
        return local(
            r * sin(v),
            -r * cos(v) + 0.063 * t,
            h - length * t + 0.009 * cos(13 * t + i),
        )

    b.tube(
        "Silver wisp",
        curl,
        lambda t: 0.0043 * (1 - t * t) + 0.0004,
        silver if i % 3 else ash,
        23,
    )
b.bone = "Braid"
for i in range(3):

    def plait(t):
        a = t * 29 + tau * i / 3
        return local(
            -0.095 - 0.022 * t + 0.012 * cos(a),
            -0.022 - 0.159 * t + 0.012 * sin(a),
            -0.034 - 0.283 * t,
        )

    b.tube("Plait", plait, lambda t: 0.012 - 0.005 * t, ash if not i else silver, 42)
band("Hair tie", plait(0.893), 0.021, 0.021, 0.005, blue)
# Wide floppy brim, wire binding, crown offset and a knotted tip.
b.bone = "Head"
hat = pivot + 0.074 * Z


def brim(u, v):
    a = tau * u
    r = 0.096 + 0.17 * v + 0.024 * cos(a * 3 + 1) * v
    h = (
        0.011
        - 0.074 * v**1.46
        + 0.069 * sin(a + 0.612) * v
        + 0.034 * sin(4 * a + 2) * v * v
    )
    return hat + V((r * sin(a), -0.93 * r * cos(a), h))


cloth(
    "Indigo brim", brim, 92, 22, back, lambda u, v: (298 + 47 * sin(6 * u), 54 - 22 * v)
)
b.tube("Brim wire", lambda t: brim(t, 1), lambda t: 0.005, blue, 90)
for i in range(4):
    b.tube("Hat stitch", lambda t: brim(t, 0.91 - 0.018 * i), lambda t: 0.0012, ash, 72)
crownrows = [
    (-0.012, 0.111, 0.106, 0),
    (0.015, 0.138, 0.126, 0),
    (0.034, 0.134, 0.132, 0),
    (0.049, 0.121, 0.126, 0.003),
    (0.083, 0.108, 0.127, 0.014),
    (0.114, 0.103, 0.111, 0.021),
    (0.133, 0.074, 0.091, 0.021),
    (0.146, 0.047, 0.062, 0.026),
    (0.148, 0, 0, 0.029),
]
profile(
    "Crown",
    hat,
    crownrows,
    front,
    lambda u, v: (281 + 18 * sin(tau * u), 38 - 17 * v),
    43,
    Q(Y, -0.29),
)
for j in (0, 1):
    band(
        "Hat band",
        hat + V((-0.009, 0, 0.022 + 0.021 * j)),
        0.139 - 0.007 * j,
        0.133,
        0.007,
        leather if j else umber,
        Q(Y, -0.119),
    )
b.bone = "Hat"


def tail(t):
    return hat + V(
        (
            -0.027 - 0.405 * t,
            0.024 + 0.041 * sin(3 * t),
            0.088 - 0.203 * t * t + 0.015 * sin(21 * t),
        )
    )


def cone(u, v):
    a = tau * u
    q = Z.rotation_difference((tail(v + 0.0001) - tail(v - 0.0001)).normalized())
    r = (
        (0.081 * (1 - v) ** 1.32 + 0.004)
        * min(1, 0.21 + v * 6.8)
        * (1 + 0.102 * cos(7 * a + 13 * v) + 0.151 * sin(33 * v))
    )
    return tail(v) + q @ V((r * sin(a), r * cos(a), 0))


obj = cloth(
    "Crooked crown",
    cone,
    26,
    56,
    front,
    lambda u, v: (272 + 13 * sin(tau * u), 26 + 13 * v),
)
g = obj.vertex_groups.new(name="Tassel")
for vert in obj.data.vertices:
    w = max(0, min(1, (-vert.co.x - 0.26) * 11))
    g.add([vert.index], w, "REPLACE")
    obj.vertex_groups["Hat"].add([vert.index], 1 - w, "REPLACE")
b.bone = "Tassel"
for i in range(4):
    b.tube(
        "Fray",
        lambda t: tail(1)
        + V((-0.03 * t + 0.006 * sin(t * 9 + i), 0.009 * cos(7 * t + i), -0.097 * t)),
        lambda t: 0.004 * (1 - t),
        blue if i else ash,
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


counts = dict(Idle=104, Move=36, Attack=64, Hit=19, Victory=72, Yield=52)
release = None


def soil(i):
    return V((0.61 * sin(2.746 * i), -1.989 - 0.264 * cos(4.781 * i), 0.016))


def pose(name, t, p, key, beat):
    global release
    rest = sin(p) if name == "Idle" else 0
    sift = beat("Idle", 0.05, 0.31, 0.421, 0.853)
    walk = sin(p) if name == "Move" else 0
    scoop = beat("Attack", 0, 0.128, 0.182, 0.338)
    draw = beat("Attack", 0.158, 0.321, 0.388, 0.465)
    sow = beat("Attack", 0.329, 0.484, 0.53, 0.871)
    turn = beat("Attack", 0.427, 0.584, 0.652, 0.917)
    blink = beat("Attack", 0.571, 0.678, 0.771, 1)
    hit = beat("Hit", 0, 0.194, 0.26, 0.758)
    flinch = beat("Hit", 0.153, 0.448, 0.517, 1)
    water = beat("Victory", 0.074, 0.347, 0.62, 0.839)
    flower = beat("Victory", 0.36, 0.664)
    smell = beat("Victory", 0.423, 0.66, 0.723, 0.882)
    cover = beat("Yield", 0.03, 0.279, 0.369, 0.621)
    bow = beat("Yield", 0.232, 0.779)
    hush = beat("Yield", 0.44, 0.932)
    shift = Z * (
        0.005 * rest
        - 0.027 * walk**2
        - 0.047 * scoop
        - 0.043 * sow
        - 0.036 * hit
        - 0.087 * water
        - 0.123 * bow
    ) + X * (0.021 * walk - 0.041 * draw + 0.049 * turn + 0.054 * hit)
    key("Root", Q(), shift)
    lean = (
        0.022 * rest
        + 0.029 * walk**2
        + 0.086 * scoop
        - 0.121 * draw
        + 0.243 * sow
        - 0.046 * blink
        - 0.21 * hit
        + 0.123 * flinch
        + 0.229 * water
        - 0.063 * flower
        + 0.286 * bow
    )
    twist = (
        0.106 * sift
        + 0.083 * walk
        + 0.193 * scoop
        - 0.341 * draw
        + 0.281 * sow
        + 0.176 * turn
        - 0.172 * hit
        + 0.104 * water
        - 0.23 * smell
        + 0.051 * hush
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.048 * walk
            + 0.052 * rest
            - 0.085 * draw
            + 0.118 * turn
            - 0.116 * hit
            + 0.07 * bow,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.074
            + 0.217 * sift
            + 0.125 * walk
            + 0.084 * scoop
            + 0.246 * draw
            - 0.157 * sow
            - 0.321 * turn
            - 0.294 * hit
            + 0.158 * water
            - 0.411 * smell
            + 0.234 * cover,
        )
        @ Q(
            X,
            0.019
            + 0.09 * rest
            + 0.216 * scoop
            - 0.174 * draw
            - 0.184 * sow
            + 0.136 * blink
            - 0.224 * hit
            + 0.218 * water
            - 0.328 * flower
            + 0.282 * bow,
        )
        @ Q(
            Y,
            -0.091 * sift
            - 0.143 * draw
            + 0.186 * flinch
            - 0.113 * smell
            + 0.138 * hush,
        ),
    )
    key(
        "Hat",
        Q(
            Y,
            0.059 * rest
            - 0.082 * walk
            + 0.279 * draw
            - 0.364 * turn
            + 0.197 * blink
            + 0.174 * hit
            - 0.172 * water
            + 0.298 * bow,
        )
        @ Q(Z, 0.144 * walk - 0.392 * sow + 0.223 * flinch + 0.291 * smell),
    )
    key(
        "Tassel",
        Q(
            Y,
            0.13 * rest
            + 0.22 * walk
            - 0.41 * draw
            + 0.419 * sow
            - 0.269 * blink
            - 0.413 * hit
            + 0.33 * water
            - 0.23 * hush,
        ),
    )
    key(
        "Braid",
        Q(
            X,
            -0.116 * rest
            - 0.146 * walk
            - 0.288 * scoop
            + 0.196 * draw
            - 0.219 * sow
            + 0.209 * hit
            - 0.362 * water
            - 0.274 * bow,
        ),
    )
    key(
        "Basket",
        Q(
            X,
            -0.173 * walk
            + 0.12 * scoop
            + 0.292 * draw
            - 0.218 * sow
            + 0.173 * blink
            + 0.248 * hit
            - 0.166 * water
            + 0.152 * bow,
        )
        @ Q(
            Y,
            0.052 * rest - 0.146 * draw + 0.251 * sow + 0.218 * flinch - 0.093 * flower,
        ),
    )
    key(
        "Pods",
        Q(
            Y,
            0.051 * rest
            + 0.103 * walk
            + 0.149 * draw
            - 0.213 * sow
            + 0.164 * blink
            - 0.225 * hit
            + 0.163 * smell
            + 0.119 * hush,
        ),
    )
    key(
        "Shears",
        Q(
            Y,
            0.107 * walk
            - 0.14 * draw
            + 0.237 * sow
            - 0.131 * flinch
            + 0.063 * rest
            + 0.216 * cover,
        )
        @ Q(X, -0.172 * walk - 0.211 * sow - 0.152 * water - 0.229 * bow),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.129 * walk)
            + Z * (0.073 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.286 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -0.143 * walk * s
                - 0.091 * sow
                + 0.088 * hit
                - 0.146 * bow
                - 0.072 * water,
            )
            @ Q(Y, -s * (0.032 * draw + 0.038 * sow + 0.044 * cover + 0.096 * bow)),
            Z * (0.112 * bow + 0.046 * water + 0.024 * sow),
        )
    # The supporting hand holds the horn still for the pinch. As the free
    # arm accelerates the horn tucks away to leave room for the cast.
    horn = points["Hand.1"] + V(
        (
            0.094 * sow + 0.049 * turn + 0.027 * walk + 0.052 * hit - 0.081 * bow,
            -0.029 * rest + 0.053 * hit + 0.085 * sow - 0.106 * water - 0.038 * cover,
            0.029 * rest
            - 0.014 * walk
            + 0.027 * draw
            + 0.048 * hit
            - 0.052 * sow
            + 0.019 * water
            - 0.085 * bow,
        )
    )
    support = Q(
        Y,
        0.038 * rest
        + 0.062 * walk
        + 0.1 * draw
        + 0.267 * sow
        - 0.154 * hit
        + 0.514 * water
        + 0.176 * cover,
    ) @ Q(
        Z,
        0.038 * walk
        + 0.2 * sow
        - 0.189 * hit
        - 0.891 * water
        + 0.186 * flower
        + 0.16 * bow,
    )
    reach(
        key, ["Arm.1", "Forearm.1", "Hand.1"], horn, V((0.754, 0.698, -0.98)), support
    )
    key("Implement")
    palm = points["Hand.-1"] + V(
        (-0.032 * walk, -0.027 * rest, 0.029 * rest + 0.031 * walk - 0.037 * sift)
    )
    palm = palm.lerp(V((0.013, -0.36, 1.345)), scoop)
    palm = palm.lerp(V((-0.243, -0.311, 1.538)), draw)
    palm = palm.lerp(V((-0.048, -0.546, 1.324)), sow) + V(
        (
            0.118 * turn - 0.094 * hit - 0.071 * water + 0.034 * bow,
            0.128 * hit + 0.112 * water + 0.078 * bow,
            -0.138 * turn + 0.028 * flinch - 0.149 * water - 0.187 * bow,
        )
    )
    palmq = Q(
        Z,
        -0.169 * walk
        - 0.383 * draw
        - 1.781 * sow
        - 0.319 * turn
        - 0.362 * hit
        - 0.246 * water
        + 0.246 * cover,
    ) @ Q(
        Y,
        0.059 * rest
        + 0.148 * scoop
        - 0.218 * draw
        + 0.281 * sow
        - 0.277 * hit
        + 0.428 * water
        + 0.269 * bow,
    )
    reach(key, ["Arm.-1", "Forearm.-1", "Hand.-1"], palm, V((-0.737, -0.48, -1)), palmq)
    key(
        "Fingers",
        Q(
            Y,
            0.19 * sift
            + 0.13 * scoop
            + 0.644 * draw
            - 0.529 * sow
            + 0.227 * hit
            + 0.39 * water
            + 0.32 * bow,
        ),
    )
    pickup = palm + palmq @ V((0.076, 0.004, -0.029))
    origin = points["Spine"] + spine @ (pickup - points["Spine"]) + shift
    # Frame 29 is the last frame of hand contact. Bake records sequential
    # samples; all later ballistic positions use the same release origin.
    if name == "Attack" and round(t * 64) == 29:
        release = origin.copy()
    for i in range(16):
        k = f"Bean.{i}"
        active = beat("Attack", 0.073, 0.111, 0.886, 1)
        u = min(1, max(0, (t * 64 - 29) / (15 + i % 5)))
        if name == "Attack" and u > 0:
            point = release.lerp(soil(i), u) + Z * (
                u * (1 - u) * (1.786 + 0.711 * sin(i * 3))
            )
        else:
            point = origin + V(
                (0.013 * sin(i * 7), 0.012 * cos(i * 9), 0.012 * sin(i * 11))
            )
        visible = beat(
            "Attack", 0.113, 0.182, 0.728 + (i % 5) * 0.014, 0.814 + (i % 5) * 0.014
        )
        key(k, Q(X, active * u * (6 + i)), active * (point - points[k] - shift))
        control = rig.pose.bones[k]
        control.scale = V((1, 1, 1)) * max(0.0001, visible)
        control.keyframe_insert("scale", frame=round(t * counts[name]))
    for i in range(6):
        k = f"Shoot.{i}"
        d = 0.016 * (i % 5)
        opening = beat(
            "Attack", 0.685 + d, 0.806 + d, 0.877 + d, 0.992 + d * 0.1
        ) + beat("Victory", 0.277 + 2 * d, 0.492 + 2 * d)
        site = (
            soil(i)
            if name == "Attack"
            else V((-0.512 + 0.173 * i, -0.736 - 0.244 * sin(i), 0.014))
        )
        envelope = beat("Attack", 0.63, 0.68, 0.995, 1) + beat("Victory", 0.209, 0.271)
        key(k, Q(Z, i * opening), envelope * (site - points[k] - shift))
        control = rig.pose.bones[k]
        control.scale = V((1, 1, 1)) * max(0.0001, opening)
        control.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, counts.values(), pose)
