"""Orrel Lash, crab pot mender on the Veil Coast Frontier. Reopen his studio blend."""

import sys, bpy
from pathlib import Path
from math import atan2, pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Orrel Lash"]
# The studio scan fused the belt and arms into the draped chest.
# Retain the rig and recover his asymmetry from his painted profile.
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


pivot = V((0, -0.103, 1.615))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.498), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.139, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.166, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.195, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.226, -0.029, 1.377), "Spine")
    joint(
        "Forearm" + k,
        (-0.383, -0.162, 1.113) if s < 0 else (0.356, -0.147, 1.125),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.173, -0.413, 1.232) if s < 0 else (0.174, -0.405, 1.241),
        "Forearm" + k,
    )
    joint("Seam" + k, (0.104 * s, -0.463, 1.291), "Hand" + k)
joint("Creel", (0, 0.119, 1.257), "Spine")
joint("Purse", (-0.21, 0.044, 1.06), "Root")
joint("Flap", (0.11, -0.21, 1.056), "Root")
joint("Locks", (0, -0.126, 1.723), "Head")
turn = Q(Z, 0.293) @ Q(X, 0.201) @ Q(Y, -0.078)
for i in range(2):
    joint(
        f"Hoop.{i}",
        (-0.234 + 0.037 * i, -0.331 - 0.029 * i, 1.189 + 0.021 * i),
        "Forearm.-1",
    )
for i in range(5):
    for j in range(5):
        joint(f"Net.{i}.{j}", ((i - 2) * 0.072, -0.49, 1.242 - 0.17 * j), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(829)
front = paint("The open seam", folder / "march-concepts/orrel_lash.webp")
back = paint("The crab pot", folder / "march-back-paintings/orrel_lash-rear.webp")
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
        11 if w < 0.022 else 24,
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
        lambda u, v: (310 + s * 62 + 11 * sin(tau * u), 588 - v * 47),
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

willow = material("Willow", (0.32, 0.162, 0.062))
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
            0.078
            + 0.017 * sin(v * 2.39)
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
        lambda u, v: (228 + 16 * sin(6 * u), 523 - 73 * v),
    )
    band("Roll", p + q @ Z * 0.151, 0.086, 0.092, 0.012, umber, q)
    globe("Knee", a, (0.105, 0.11, 0.112), leather)
    b.bone = "Thigh" + k
    hip = points[b.bone]

    def leg(u, v):
        angle = tau * u
        w = (
            0.093
            + 0.016 * sin(pi * v)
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
        lambda u, v: (244 + 21 * sin(u * 6), 416 + 43 * v),
    )
    b.tube("Felled seam", lambda t: leg(s * 0.248, t), lambda t: 0.003, umber, 36)
    b.bone = "Apron" + k
    # Layers of frayed linen flare beneath a split belt.
    for j in range(3):

        def flap(u, v):
            a = s * (0.021 + 0.119 * j + (u if s > 0 else 1 - u) * 3.237 - 0.213 * v)
            w = (
                0.204
                + 0.102 * v
                + 0.012 * j
                + 0.013 * cos(18 * a - 4 * v)
                + 0.009 * sin(a * 31 + 3 * v)
            )
            z = 1.069 - v * (
                0.443
                - 0.076 * j
                + 0.079 * sin(3 * a + 2 * j)
                + 0.042 * cos(5 * a)
                + 0.008 * sin(25 * a)
                + 0.004 * cos(48 * a)
            )
            return V((w * sin(a), -0.86 * w * cos(a), z))

        obj = cloth(
            "Linen skirt",
            flap,
            44,
            17,
            back if j != 1 else front,
            lambda u, v: [
                (259 + 24 * sin(5 * u), 347 + 73 * v),
                (319 + 14 * sin(7 * u), 267 + 93 * v),
                (357 + 31 * sin(7 * u), 273 + 116 * v),
            ][j],
        )
        g = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.643) * 2.91))
            g.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        for i in range(15):
            p = flap(i / 15, 1)
            line(
                p, p - Z * rng.uniform(0.007, 0.026), 0.0022, linen if j == 1 else umber
            )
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
        (1.497, 0.082, 0.086, -0.07),
        (1.529, 0.079, 0.081, -0.081),
        (1.551, 0.073, 0.073, -0.091),
        (1.607, 0.087, 0.081, -0.033),
    ],
    front,
    lambda u, v: (294 + 5 * sin(6 * u), 99 - 22 * v),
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
    return V((w * sin(a), -0.829 * w * cos(a), 1.001 + 0.447 * v))


cloth(
    "Ruffled shirt",
    shirt,
    57,
    29,
    front,
    lambda u, v: (224 + 15 * sin(tau * u), 175 - 68 * v),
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
        42,
        22,
        front,
        lambda u, v: (231 + 11 * sin(7 * u), 112 + 68 * v),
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
        lambda u, v: (262 + 81 * v, 210 - 46 * v + 6 * sin(6 * u)),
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
        lambda u, v: (226 + 11 * cos(6 * u), 167 + 34 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.062 * edge), v),
            52,
            4,
            front,
            lambda u, v: (220 + 15 * u, 186 + 19 * v),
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


def cowl(u, v):
    a = tau * u
    fold = 0.012 * sin(v * 18 + 2.1 * cos(a * 3)) + 0.005 * sin(a * 12 - v * 13)
    r = 0.194 - 0.091 * v + fold
    return V(
        (
            r * sin(a),
            -0.063 - (r - 0.008) * cos(a),
            1.356
            + 0.149 * v
            + 0.043 * sin(a) ** 2
            - 0.072 * max(0, cos(a)) ** 3 * (1 - v)
            + 0.014 * cos(7 * a + 3 * v),
        )
    )


cloth(
    "Wool muffler",
    cowl,
    62,
    23,
    front,
    lambda u, v: (227 + 15 * sin(u * 10), 147 - 54 * v),
)
for v in (0.03, 0.69, 1):
    b.tube("Folded trim", lambda t: cowl(t, v), lambda t: 0.006, leather, 67)
for s in (-1, 1):

    def strap(u, v):
        a = pi * v
        return V(
            (
                s * (0.132 + 0.036 * sin(a) + 0.057 * (u - 0.5)),
                0.038 - 0.248 * cos(a),
                1.052 + 0.432 * sin(a),
            )
        )

    b.grid("Harness", strap, 5, 43, umber)
    for u in (0, 1):
        b.tube("Edge", lambda t: strap(u, t), lambda t: 0.004, leather, 39)
    for j in range(6):
        spot(strap(0.5, 0.089 + j * 0.043), 0.006, brass)
    line(strap(0.5, 0.864), V((s * 0.154, 0.24, 1.19)), 0.022, leather)
b.bone = "Purse"
p = points[b.bone] + V((-0.062, 0, -0.103))
globe("Purse", p, (0.069, 0.114, 0.109), umber)
for s in (-1, 1):
    line(
        p + V((-0.067, s * 0.048, -0.064)),
        points[b.bone] + Y * 0.042 * s,
        0.014,
        leather,
    )
    spot(p + V((-0.068, s * 0.048, 0.015)), 0.008, brass)
b.bone = "Flap"


def flap(u, v):
    return V(
        (
            0.119 + 0.215 * (u - 0.5),
            -0.214 - 0.092 * v + 0.015 * sin(21 * u + 5 * v),
            1.067 - v * (0.419 + 0.135 * u + 0.023 * cos(23 * u)),
        )
    )


cloth("Split flap", flap, 33, 21, front, lambda u, v: (307 + 38 * u, 282 + 81 * v))
for j in range(23):
    p = flap(j / 23, 1)
    line(p, p - Z * rng.uniform(0.011, 0.041), 0.002, hemp)
b.bone = "Head"
# The 627-pixel source has just the near eye in shadow. Each cross section
# links a point at the ear plane to the visible centreline of the face.
rows = [
    (0.124, 0.023, 0.029, 0.0, 303, 39, 333, 53),
    (0.089, 0.091, 0.086, 0.0, 303, 44, 347, 61),
    (0.062, 0.101, 0.109, 0.001, 303, 51, 354, 65),
    (0.039, 0.106, 0.117, 0.004, 303, 54, 353, 74),
    (0.028, 0.105, 0.114, 0.008, 303, 57, 352, 78),
    (0.015, 0.102, 0.106, 0.013, 303, 59, 349, 82),
    (0.003, 0.101, 0.107, 0.021, 303, 62, 345, 84),
    (-0.009, 0.102, 0.108, 0.029, 303, 64, 343, 88),
    (-0.021, 0.099, 0.106, 0.043, 303, 66, 342, 92),
    (-0.032, 0.094, 0.106, 0.046, 303, 69, 339, 97),
    (-0.039, 0.093, 0.106, 0.038, 303, 71, 336, 96),
    (-0.047, 0.09, 0.108, 0.009, 303, 73, 334, 95),
    (-0.055, 0.089, 0.115, 0.003, 304, 75, 333, 97),
    (-0.063, 0.087, 0.116, 0.0, 304, 78, 332, 99),
    (-0.068, 0.086, 0.112, 0.0, 304, 79, 331, 101),
    (-0.075, 0.082, 0.115, 0.0, 305, 82, 329, 103),
    (-0.084, 0.079, 0.109, 0.0, 306, 86, 327, 105),
    (-0.102, 0.068, 0.111, 0.0, 306, 89, 325, 108),
    (-0.115, 0.046, 0.099, 0.0, 307, 94, 322, 112),
    (-0.123, 0.039, 0.043, 0.0, 307, 95, 319, 114),
    (-0.118, 0.021, 0.002, 0.0, 309, 94, 315, 112),
]


def section(v):
    r = max(0, min(20, v * 20))
    i = min(19, int(r))
    return [a + (r - i) * (d - a) for a, d in zip(rows[i], rows[i + 1])]


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def face(u, v):
    z, w, d, n, *_ = section(v)
    a = pi * (u - 0.5)
    x = w * sin(a)
    length = d * cos(a) + n * exp(-((x / 0.016) ** 2))

    def bulge(r, h, s, t):
        return exp(-(((abs(x) - r) / s) ** 2) - ((z - h) / t) ** 2)

    length += 0.013 * bulge(0.049, -0.008, 0.029, 0.023) + 0.009 * bulge(
        0.035, 0.033, 0.03, 0.014
    )
    length -= 0.012 * bulge(0.038, 0.014, 0.024, 0.011) + 0.007 * bulge(
        0.064, -0.058, 0.02, 0.021
    )
    length += 0.009 * bulge(0.015, -0.032, 0.009, 0.008) + 0.004 * bulge(
        0.0, -0.099, 0.028, 0.016
    )
    return local(x, -length, z + 0.0019 * sin(34 * x) * sin(39 * z))


def skin(u, v):
    *_, l, h, r, k = section(v)
    a = pi * abs(u - 0.5)
    f = 0.624 * sin(a) + 0.376 * (1 - cos(a))
    return (r + (l - r) * f, k + (h - k) * f)


cloth("Weather plane", face, 92, 60, front, skin)
umbergrey = material("Wet wool", (0.042, 0.029, 0.021))
globe("Nape", local(0, 0.028, -0.003), (0.098, 0.101, 0.105), umbergrey, 31, turn)
for s in (-1, 1):
    cloth(
        "Beard return",
        lambda u, v: face((1 + s) / 2, u).lerp(
            local(0.088 * s, 0.04, 0.116 - 0.219 * u), v
        ),
        40,
        9,
        front,
        lambda u, v: (303 + 5 * v, 53 + 41 * u),
    )
    p = local(0.101 * s, -0.009, 0.003)
    globe("Ear", p, (0.021, 0.021, 0.036), flesh, 17, turn)
    globe(
        "Concha",
        p + turn @ V((0.009 * s, -0.016, 0)),
        (0.009, 0.012, 0.017),
        ink,
        13,
        turn,
    )
    band(
        "Rim",
        p + turn @ V((s * 0.011, -0.012, 0)),
        0.017,
        0.028,
        0.0037,
        flesh,
        turn @ Q(Z, -0.62 * s) @ Q(X, pi / 2),
    )
    globe(
        "Nostril",
        face(0.5 + 0.038 * s, 0.51) - turn @ Y * 0.002,
        (0.005, 0.004, 0.0027),
        ink,
        13,
        turn,
    )
ash = material("Grey roots", (0.193, 0.163, 0.132))
salt = material("Silver", (0.316, 0.272, 0.217))
rustgrey = material("Salt and pepper", (0.109, 0.073, 0.052))
ivory = material("Age", (0.264, 0.218, 0.18))
for s in (-1, 1):

    def eye(t, k=0):
        return face(0.5 + s * (0.063 + 0.106 * t), 0.25) + turn @ V(
            (0, -0.002 - 0.006 * sin(t * pi), 0.002 * t + 0.0043 * k * sin(t * pi))
        )

    b.grid("Eyewhite", lambda u, v: eye(u, 2 * v - 1), 19, 7, ivory)
    iris = eye(0.449) - turn @ Y * 0.0033
    globe("Hazel", iris, (0.0058, 0.003, 0.0044), umbergrey, 16, turn)
    globe("Pupil", iris - turn @ Y * 0.002, (0.003, 0.0022, 0.003), ink, 13, turn)
    spot(iris + turn @ V((-0.0017, -0.0037, 0.0013)), 0.0014, dew)
    for side in (-1, 1):
        b.tube(
            "Lid",
            lambda t: eye(t, side) + turn @ V((0, -0.001, 0.0014 * side)),
            lambda t: 0.0009 + 0.0017 * sin(pi * t),
            ink if side > 0 else rustgrey,
            21,
        )
    for i in range(3):
        b.tube(
            "Crow feet",
            lambda t: face(
                0.5 + s * (0.164 + 0.107 * t), 0.239 + (0.026 * i - 0.011) * t
            )
            - turn @ Y * 0.001,
            lambda t: 0.0007 * sin(pi * t),
            ink,
            14,
        )
    for j in range(17):
        z = rng.uniform(-0.005, 0.005)

        def brow(t):
            return face(0.5 + s * (0.043 + 0.212 * t), 0.199) + turn @ V(
                (0, -0.005 - 0.006 * sin(t * pi), 0.011 * sin(t * pi) - 0.008 * t + z)
            )

        b.tube(
            "Heavy brow",
            brow,
            lambda t: 0.0017 * (1 - 0.67 * t),
            [ash, umbergrey, rustgrey][j % 3],
            12,
        )
    for j in range(2):
        b.tube(
            "Smile fold",
            lambda t: face(0.5 + s * (0.056 + 0.079 * t), 0.484 + 0.217 * t)
            + turn @ V((0.002 * s * j, -0.002, 0)),
            lambda t: 0.0017 * sin(t * pi),
            ink if j == 0 else flesh,
            13,
        )
    b.tube(
        "Upper lip",
        lambda t: face(0.5 + s * t * 0.137, 0.69 + 0.038 * t * t) - turn @ Y * 0.002,
        lambda t: 0.0019 * (1 - t * t),
        ink,
        16,
    )
    for j in range(22):

        def whisker(t):
            return face(0.5 + s * (0.002 + 0.153 * t), 0.57 + 0.133 * t) + turn @ V(
                (
                    s * 0.005 * t,
                    -0.004 - 0.008 * sin(pi * t),
                    -0.019 * t * t
                    + 0.00068 * j
                    + 0.006 * sin(pi * t + j * 0.109)
                    - 0.005,
                )
            )

        b.tube(
            "Moustache",
            whisker,
            lambda t: 0.0023 * (1 - 0.72 * t),
            [ash, rustgrey, salt, rustgrey][j % 4],
            12,
        )
    for j in range(109):
        u = 0.5 + s * rng.uniform(0.0, 0.499)
        v = rng.uniform(0.817 - 0.317 * (abs(u - 0.5) * 2) ** 2, 0.952)
        p = face(u, v)
        h = rng.uniform(0.019, 0.049)
        b.tube(
            "Beard",
            lambda t: p
            + turn
            @ V((0.004 * sin(j + t * 6) - s * 0.009 * t, -0.011 * sin(pi * t), -h * t)),
            lambda t: 0.003 * (1 - 0.914 * t * t),
            rng.choice([ash, rustgrey, salt, rustgrey, ash]),
            8,
        )
# Cropped grey sides, a lank fringe, watch cap pulled towards the nape.
for j in range(52):
    a = 0.943 + 4.384 * j / 51
    l = rng.uniform(0.06, 0.13)

    def strand(t):
        r = 0.113 + 0.009 * cos(11 * t + j)
        return local(
            r * sin(a + 0.17 * t),
            0.012 - r * cos(a + 0.17 * t),
            0.062 - l * t + 0.008 * cos(17 * t + j),
        )

    b.tube(
        "Grey lock",
        strand,
        lambda t: 0.006 * (1 - 0.881 * t),
        [ash, rustgrey, umbergrey][j % 3],
        14,
    )
b.bone = "Locks"
for j in range(33):
    a = -1.172 + 2.242 * j / 32
    h = rng.uniform(0.041, 0.076)

    def fringe(t):
        k = a + 0.21 * t + 0.06 * cos(7 * t + j)
        return local(
            0.123 * sin(k),
            -0.126 * cos(k) - 0.012 * sin(pi * t) + 0.009 * cos(8 * t + j),
            0.091 - h * t - 0.021 * a * a * t + 0.009 * sin(t * 7 + j),
        )

    b.tube(
        "Fringe",
        fringe,
        lambda t: 0.0036 * (1 - 0.91 * t),
        [ash, rustgrey, rustgrey, umbergrey][j % 4],
        14,
    )
b.bone = "Head"


def hat(u, v):
    a = tau * u
    r = (0.123 + 0.009 * sin(8 * a + 6 * v) + 0.012 * sin(3 * a - 8 * v)) * max(
        0, 1 - v**4
    ) ** 0.5
    return local(
        r * sin(a),
        0.015 + 0.096 * v**2 - 1.16 * r * cos(a),
        0.046
        + 0.121 * v
        + 0.024 * cos(a) * (1 - v)
        - 0.063 * v**4
        + 0.013 * sin(5 * a + 2 * v) * r / 0.12,
    )


cloth(
    "Knitted crown",
    hat,
    64,
    23,
    front,
    lambda u, v: (311 + 18 * sin(6 * u), 42 - 23 * v),
)


def brim(u, v):
    a = tau * u
    r = 0.129 + 0.005 * cos(49 * a) + 0.008 * sin(pi * v)
    return local(
        r * sin(a),
        0.019 - 1.153 * r * cos(a),
        0.028 + 0.048 * v + 0.03 * cos(a) + 0.004 * sin(8 * a + 4 * v),
    )


cloth(
    "Ribbed band",
    brim,
    109,
    12,
    front,
    lambda u, v: (321 + 27 * cos(9 * u), 49 - 12 * v),
)
for edge in (0, 1):
    b.tube("Turned edge", lambda t: brim(t, edge), lambda t: 0.006, umbergrey, 91)
for i in range(53):
    line(brim(i / 53, 0.814), brim((i + 0.59) / 53, 0.886), 0.0019, rustgrey)
b.bone = "Creel"


# Rounded rectangular crab creel. The vertical staves run through the
# lashings, with a narrowing throat under the cartouche on the lid.
def square(a):
    def soft(x):
        return (1 if x > 0 else -1) * abs(x) ** 0.291

    return V((0.239 * soft(sin(a)), -0.181 * soft(cos(a)), 0))


def cane(a, t):
    return V((0, 0.371 + 0.066 * t, 1.057 + 0.545 * t)) + square(a) * (
        0.953 + 0.051 * sin(t * pi) + 0.014 * sin(28 * t + a)
    )


for i in range(32):

    def inverse(x):
        return (1 if x >= 0 else -1) * abs(x) ** (1 / 0.291)

    side = square(pi / 4 + int(i / 8) * pi / 2).lerp(
        square(pi / 4 + (int(i / 8) + 1) * pi / 2), ((i % 8) + 0.5) / 8
    )
    a = atan2(inverse(side.x / 0.239), inverse(-side.y / 0.181))
    b.tube(
        "Stave",
        lambda t: cane(a, t),
        lambda t: 0.009 if i % 4 else 0.013,
        umber if i % 3 else leather,
        15,
    )
    for h in (0.062, 0.92):
        band("Lashing", cane(a, h), 0.017, 0.017, 0.0042, hemp)
for j in range(10):
    t = [0, 0.051, 0.115, 0.249, 0.368, 0.548, 0.699, 0.837, 0.943, 1][j]
    b.tube(
        "Bend",
        lambda u: cane(u * tau, t),
        lambda u: 0.012 if j in (0, 1, 8, 9) else 0.0073,
        umber if j % 2 else leather,
        74,
    )
    for i in range(8):
        p = cane((i + 0.287 * j) * tau / 8, t)
        line(
            p + V((-0.009, -0.009, 0.012)), p + V((0.009, 0.009, -0.012)), 0.0049, hemp
        )
for h in (0, 1):
    mid = V((0, 0.371 + 0.066 * h, 1.057 + 0.545 * h))
    for j in range(16):
        a = (j + 0.48) * tau / 16
        line(cane(a, h), mid + square(a) * 0.369 * h - Z * 0.149 * h, 0.0063, umber)
    for j in range(1, 5):
        b.tube(
            "Funnel",
            lambda t: cane(t * tau, h).lerp(
                mid + square(t * tau) * 0.369 * h - Z * 0.149 * h, j / 4
            ),
            lambda t: 0.0054,
            leather,
            39,
        )
for j in range(11):
    p = cane(1.664 + 0.261 * j, 0.058)
    l = rng.uniform(0.071, 0.227)
    b.tube(
        "Net ends",
        lambda t: p + V((0.012 * cos(10 * t + j), 0.006 * sin(10 * t + j), -l * t)),
        lambda t: 0.004,
        hemp if j % 3 else leather,
        11,
    )
for s in (-1, 1):
    b.bone = f"Hand.{s}"
    p = points[f"Seam.{s}"]
    h = points[b.bone]
    globe("Palm", h.lerp(p, 0.43), (0.051, 0.041, 0.045), flesh, 17)
    line(h, p, 0.031, flesh)
    for j in range(4):

        def finger(t):
            return p + V(
                (
                    s * (0.017 + 0.021 * (j - 1.5) - 0.012 * t),
                    -0.007 - 0.036 * sin(t * 2.94),
                    -0.058 + 0.076 * t - 0.008 * j,
                )
            )

        b.tube(
            "Crooked finger",
            finger,
            lambda t: 0.0119 * (1 - 0.183 * t + 0.093 * cos(12 * t)),
            flesh,
            15,
        )
        globe("Pad", finger(1), (0.011, 0.011, 0.011), flesh, 10)
        line(finger(0.212), h, 0.009, flesh)
    b.tube(
        "Thumb",
        lambda t: h.lerp(p, t)
        + V((-0.031 * s * sin(t * pi), -0.029 * t, 0.02 + 0.022 * sin(t * pi))),
        lambda t: 0.015 - 0.003 * t,
        flesh,
        16,
    )
    globe("Thumb tip", p + V((0, -0.029, 0.019)), (0.013, 0.013, 0.014), flesh, 11)
    b.bone = f"Seam.{s}"
    globe("Fid", p, (0.015, 0.015, 0.022), willow)
for i in range(2):
    b.bone = f"Hoop.{i}"
    p = points[b.bone]
    basis = Q(Z, 0.767) @ Q(Y, pi / 2)
    band("Willow", p - Z * 0.103, 0.174, 0.124, 0.0098, willow, basis)
    band("Rib", p - Z * 0.103, 0.178, 0.128, 0.0024, hemp, basis)
    for j in range(5):
        a = 2.57 + 0.036 * j
        band(
            "Whipping",
            p - Z * 0.103 + basis @ V((0.174 * sin(a), -0.124 * cos(a), 0)),
            0.011,
            0.011,
            0.0021,
            leather,
            basis @ Q(Y, pi / 2),
        )


# Barycentric cord bindings let the bag open out to a full square in
# flight. Every tie sits on an intersection, even at full extension.
def net(i, j):
    return f"Net.{i}.{j}"


for i in range(5):
    for j in range(5):
        b.bone = net(i, j)
        p = points[b.bone]
        globe("Knot", p, (0.009, 0.009, 0.014), hemp, 9)
        if j == 4:
            globe("Sinker", p - Z * 0.017, (0.014, 0.014, 0.022), iron, 12)


def cord(x, z):
    b.bone = net(0, 0)

    def surf(u, v):
        i, j = x(u), z(u)
        return V(((i - 2) * 0.072, -0.49 + 0.005 * cos(v * tau), 1.242 - 0.17 * j)) + V(
            (0.004 * sin(v * tau), 0, 0.003 * sin(v * tau))
        )

    obj = b.grid("Twine", surf, 32, 4, umber if count % 2 else hemp)
    obj.vertex_groups.clear()
    for n, v in enumerate(obj.data.vertices):
        u = n % 33 / 32
        a, c = x(u), z(u)
        for i in {int(a), min(4, int(a) + 1)}:
            for j in {int(c), min(4, int(c) + 1)}:
                w = (1 - abs(i - a)) * (1 - abs(j - c))
                if w > 0:
                    name = net(i, j)
                    g = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
                    g.add([n], w, "REPLACE")


for count in range(13):
    cord(
        lambda t: 4 * t,
        lambda t: count / 3 + 0.079 * sin(pi * count / 12) * sin(12 * pi * t),
    )
    cord(
        lambda t: count / 3 + 0.084 * sin(pi * count / 12) * sin(12 * pi * t),
        lambda t: 4 * t,
    )
# The net cords and moving skirts include blended weights. Consolidate both
# those and the rigid pieces, preserving vertex group names and UV seams.
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()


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

    return fore


counts = dict(Idle=102, Move=40, Attack=66, Hit=20, Victory=76, Yield=60)


def pose(name, t, p, key, beat):
    rest = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0
    notice = beat("Idle", 0.072, 0.214, 0.297, 0.434)
    pick = beat("Idle", 0.314, 0.589, 0.72, 0.952)

    def wind(a, b, c, d):
        return beat("Attack", a / 66, b / 66, c / 66, d / 66)

    pinch = wind(0, 8, 10, 18)
    back = wind(9, 20, 22, 30)
    fling = wind(21, 30, 32, 41)
    tug = wind(32, 41, 44, 52)
    haul = wind(42, 51, 54, 63)
    mend = wind(51, 59, 61, 66)
    hit = beat("Hit", 0, 0.152, 0.211, 0.536)
    guard = beat("Hit", 0.193, 0.45, 0.567, 0.997)
    lift = beat("Victory", 0.024, 0.248, 0.316, 0.525)
    free = beat("Victory", 0.263, 0.53, 0.611, 0.853)
    point = beat("Victory", 0.619, 0.934)
    drop = beat("Yield", 0.047, 0.213, 0.32, 0.599)
    sink = beat("Yield", 0.221, 0.683)
    bow = beat("Yield", 0.473, 0.942)
    shift = V(
        (
            0.041 * step
            - 0.046 * notice
            + 0.039 * pick
            - 0.067 * pinch
            - 0.131 * back
            + 0.101 * fling
            + 0.061 * tug
            - 0.123 * haul
            + 0.043 * mend
            - 0.073 * hit
            + 0.109 * guard
            - 0.084 * lift
            + 0.103 * free
            - 0.032 * point
            + 0.081 * drop
            - 0.139 * sink,
            -0.04 * pick
            - 0.041 * pinch
            + 0.085 * back
            - 0.197 * fling
            - 0.113 * tug
            + 0.089 * haul
            - 0.051 * mend
            + 0.079 * hit
            - 0.038 * guard
            - 0.077 * lift
            + 0.046 * free
            - 0.062 * point
            + 0.078 * drop
            - 0.131 * bow,
            0.009 * rest
            - 0.038 * step**2
            - 0.047 * pick
            - 0.093 * pinch
            - 0.097 * back
            - 0.129 * fling
            - 0.064 * tug
            - 0.086 * haul
            - 0.039 * mend
            - 0.058 * hit
            - 0.099 * guard
            - 0.145 * lift
            - 0.014 * free
            - 0.044 * point
            - 0.073 * drop
            - 0.249 * sink
            - 0.047 * bow,
        )
    )
    key("Root", Q(), shift)
    bend = (
        0.024 * rest
        + 0.069 * step**2
        - 0.129 * notice
        + 0.189 * pick
        + 0.193 * pinch
        - 0.143 * back
        + 0.281 * fling
        + 0.209 * tug
        - 0.176 * haul
        + 0.121 * mend
        - 0.227 * hit
        + 0.291 * guard
        + 0.291 * lift
        - 0.137 * free
        + 0.081 * point
        - 0.134 * drop
        + 0.247 * sink
        + 0.317 * bow
    )
    twist = (
        -0.147 * step
        - 0.337 * notice
        + 0.237 * pick
        - 0.216 * pinch
        - 0.614 * back
        + 0.317 * fling
        + 0.348 * tug
        - 0.427 * haul
        + 0.169 * mend
        + 0.374 * hit
        - 0.263 * guard
        - 0.311 * lift
        + 0.376 * free
        - 0.391 * point
        + 0.261 * drop
        - 0.246 * sink
    )
    spine = (
        Q(X, bend)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.069 * step
            + 0.09 * pick
            - 0.16 * pinch
            - 0.172 * back
            + 0.164 * fling
            + 0.101 * tug
            - 0.194 * haul
            - 0.199 * hit
            + 0.118 * guard
            - 0.116 * lift
            + 0.141 * free
            - 0.116 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.163 * step
            - 0.347 * notice
            - 0.271 * pick
            + 0.071 * pinch
            + 0.444 * back
            - 0.411 * fling
            - 0.285 * tug
            + 0.261 * haul
            - 0.195 * mend
            - 0.211 * hit
            + 0.179 * guard
            + 0.176 * lift
            - 0.542 * free
            + 0.347 * point
            + 0.318 * drop
            - 0.163 * bow,
        )
        @ Q(
            X,
            0.028 * rest
            - 0.108 * abs(step)
            - 0.244 * notice
            + 0.198 * pick
            + 0.161 * pinch
            - 0.233 * back
            - 0.349 * fling
            - 0.151 * tug
            + 0.079 * haul
            + 0.191 * mend
            - 0.199 * hit
            + 0.197 * guard
            + 0.069 * lift
            - 0.352 * free
            - 0.21 * point
            - 0.228 * drop
            + 0.197 * sink
            + 0.148 * bow,
        )
        @ Q(
            Y,
            0.121 * notice
            - 0.153 * pick
            + 0.112 * pinch
            + 0.129 * back
            - 0.164 * fling
            + 0.189 * haul
            - 0.146 * hit
            - 0.189 * lift
            + 0.109 * point
            - 0.213 * sink,
        ),
    )
    key(
        "Locks",
        Q(
            X,
            0.061 * rest
            + 0.13 * step
            + 0.107 * pick
            - 0.147 * back
            + 0.257 * fling
            - 0.238 * haul
            + 0.282 * hit
            - 0.173 * free
            + 0.184 * bow,
        ),
    )
    key(
        "Creel",
        Q(
            X,
            -0.023 * rest
            - 0.049 * abs(step)
            - 0.084 * pick
            - 0.087 * pinch
            + 0.059 * back
            - 0.149 * fling
            + 0.082 * haul
            - 0.073 * mend
            + 0.093 * hit
            - 0.124 * guard
            - 0.119 * lift
            + 0.067 * free
            - 0.102 * bow,
        )
        @ Q(
            Z,
            0.064 * step
            - 0.059 * notice
            + 0.12 * back
            - 0.13 * fling
            + 0.096 * haul
            - 0.131 * hit
            + 0.063 * free,
        ),
    )
    key(
        "Purse",
        Q(
            X,
            0.213 * step
            - 0.113 * pick
            + 0.186 * back
            - 0.331 * fling
            + 0.264 * haul
            + 0.191 * hit
            - 0.193 * lift
            + 0.101 * point
            - 0.241 * sink,
        ),
    )
    key(
        "Flap",
        Q(
            X,
            -0.181 * step
            - 0.174 * pick
            - 0.232 * pinch
            - 0.154 * back
            - 0.368 * fling
            - 0.061 * haul
            - 0.229 * guard
            - 0.342 * lift
            - 0.413 * sink,
        )
        @ Q(
            Y,
            0.185 * step
            + 0.222 * back
            - 0.19 * fling
            + 0.119 * haul
            - 0.193 * hit
            + 0.161 * sink,
        ),
    )
    palms = []
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.144 * step)
            + Z * (0.094 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.32 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.201 * step
                - 0.122 * pick
                - 0.106 * pinch
                - 0.142 * fling
                - 0.114 * guard
                - 0.136 * lift
                - 0.17 * sink,
            )
            @ Q(Y, -s * (0.091 * back + 0.121 * fling + 0.093 * haul + 0.178 * sink)),
            Z * max(0, -shift.z - 0.026) * 0.67,
        )
        target = points["Seam" + k] + V(
            (
                0.018 * rest + 0.041 * step,
                -0.023 * rest + 0.074 * step * s,
                0.017 * rest + 0.02 * step * s,
            )
        )
        for w, o in [
            (notice, (0.166 * s, -0.407, 1.198)),
            (pick, (0.117 + 0.062 * s, -0.537, 1.208 + 0.053 * s)),
            (pinch, (-0.065 + 0.041 * s, -0.531, 1.114 - 0.074 * s)),
            (back, (-0.389 + 0.174 * s, -0.318 - 0.172 * s, 1.518 - 0.147 * s)),
            (fling, (0.046 + 0.277 * s, -0.877, 1.343 + 0.066 * s)),
            (tug, (0.107 + 0.461 * s, -0.637, 1.084 - 0.067 * s)),
            (haul, (-0.204 + 0.161 * s, -0.396 - 0.063 * s, 1.337 - 0.098 * s)),
            (mend, (0.107 + 0.08 * s, -0.51, 1.179)),
            (hit, (0.358 * s, -0.377, 1.459 + 0.128 * s)),
            (guard, (0.078 + 0.082 * s, -0.512, 1.287 - 0.049 * s)),
            (lift, (-0.107 + 0.123 * s, -0.64, 1.044 + 0.097 * s)),
            (free, (0.026 + 0.505 * s, -0.329, 1.639 - 0.097 * s)),
            (point, (-0.183 + 0.293 * s, -0.403, 1.139 - 0.145 * s)),
            (drop, (0.372 * s, -0.294, 1.263)),
            (sink, (-0.039 + 0.313 * s, -0.44, 0.783)),
            (bow, (-0.172 + 0.243 * s, -0.642, 0.48 - 0.136 * s)),
        ]:
            target = target.lerp(V(o), w)
        q = (
            Q(
                Z,
                -0.129 * step
                - 0.209 * notice
                + 0.231 * pick
                - 0.32 * back
                + 0.275 * fling
                + 0.37 * s * tug
                - 0.236 * haul
                + 0.241 * hit
                + 0.169 * lift
                + 0.251 * s * free
                - 0.221 * point,
            )
            @ Q(
                X,
                -0.117 * rest
                + 0.116 * pick
                + 0.269 * pinch
                - 0.529 * back
                + 0.467 * fling
                + 0.301 * tug
                - 0.236 * haul
                + 0.163 * mend
                - 0.417 * hit
                + 0.231 * lift
                - 0.543 * free
                + 0.391 * point
                + 0.361 * sink
                + 0.413 * bow,
            )
            @ Q(
                Y,
                s
                * (
                    0.109 * step
                    + 0.31 * pick
                    - 0.267 * pinch
                    + 0.381 * back
                    - 0.281 * fling
                    + 0.417 * tug
                    - 0.386 * haul
                    + 0.191 * guard
                    + 0.371 * lift
                    - 0.271 * free
                    + 0.256 * sink
                ),
            )
        )
        a, c, h = [points[n + k] for n in ("Arm", "Forearm", "Hand")]
        shoulder = points["Spine"] + shift + spine @ (a - points["Spine"])
        offset = q @ (h - points["Seam" + k])
        delta = target + offset - shoulder
        limit = (c - a).length + (h - c).length - 0.008
        if delta.length > limit:
            target -= delta.normalized() * (delta.length - limit)
        local = points["Spine"] + spine.inverted() @ (
            target + offset - points["Spine"] - shift
        )
        fore = reach(
            key,
            ["Arm" + k, "Forearm" + k, "Hand" + k],
            local,
            V((s * 0.837, 0.067, -1)),
            spine.inverted() @ q,
        )
        key("Seam" + k)
        palms.append(target)
        if s < 0:
            for j in range(2):
                pend = (
                    0.071 * rest
                    + 0.232 * step
                    - 0.164 * pick
                    + 0.37 * back
                    - 0.671 * fling
                    + 0.39 * tug
                    + 0.247 * haul
                    - 0.313 * hit
                    + 0.386 * free
                    + 0.216 * bow
                )
                ring = Q(X, pend + 0.129 * j) @ Q(
                    Y,
                    0.11 * step
                    + 0.353 * back
                    - 0.283 * fling
                    + 0.318 * haul
                    - 0.39 * hit
                    + 0.267 * lift
                    + 0.322 * sink,
                )
                key(f"Hoop.{j}", (spine @ fore).inverted() @ ring)
    # Top corners stay in his fists. The weighted belly carries on
    # after the wrists decelerate, before being drawn home in folds.
    for i in range(5):
        u = i / 4
        width = 2 * u - 1
        for j in range(5):
            v = j / 4
            spread = wind(21 + 2 * j, 34 + 2 * j, 38 + 2 * j, 49 + 2 * j)
            if i == 2 and j == 2:
                spread = wind(25, 38, 42, 53)
            billow = sin(pi * u)
            edge = palms[0].lerp(palms[1], u)
            sag = (
                0.716 + 0.031 * cos(u * tau) + 0.066 * pick - 0.19 * lift - 0.441 * sink
            )
            pos = edge + V(
                (
                    v
                    * (
                        0.083 * sin(v * 5.41)
                        + 0.128 * step
                        + 0.047 * rest
                        + 0.09 * pick
                        - 0.177 * back
                        + 0.147 * haul
                        + 0.08 * sin(5 * v + p) * rest
                        + 0.112 * hit
                        - 0.152 * free
                    ),
                    -0.077 * billow
                    - 0.043 * v
                    - 0.074 * sin(v * pi)
                    + 0.083 * step * v
                    - 0.098 * bow * v,
                    -sag * v - 0.059 * billow + 0.066 * width * v,
                )
            )
            pos.z = max(0.066, pos.z)
            throw = V(
                (
                    0.473 * width,
                    -0.603
                    - 1.027 * (0.59 * billow + 0.41 * sin(v * pi))
                    - 0.106 * v
                    + 0.053,
                    1.08 + 0.486 * (1 - 2 * v) + 0.06 * width,
                )
            )
            if j == 0:
                throw = edge + V((0, -0.334 * billow, -0.043 * billow))
            pos = pos.lerp(throw, spread)
            k = net(i, j)
            key(k, Q(), pos - shift - points[k])


bake(rig, counts.values(), pose)
