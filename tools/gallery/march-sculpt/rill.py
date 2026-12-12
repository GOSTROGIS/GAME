"""Eska Rill, kiln glazer of Cinderward. Reopen her studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Eska Rill"]
# The studio scan fused the bowl and gauntlets into the draped chest.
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


pivot = V((0, -0.049, 1.621))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.508), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.177, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.185, 0.003, 1.366), "Spine")
    joint(
        "Forearm" + k,
        (-0.328, -0.074, 1.123) if s < 0 else (0.426, -0.031, 1.137),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.469, -0.379, 0.956) if s < 0 else (0.164, -0.182, 1.045),
        "Forearm" + k,
    )
joint("Finger tip", (0.043, -0.216867, 1.05), "Hand.1")
joint("Fingers", (0.12, -0.196, 1.029), "Hand.1")
joint("Bowl", (-0.342, -0.388, 0.901), "Hand.-1")
joint("Tide", (-0.342, -0.388, 0.976), "Bowl")
joint("Satchel", (0.198, -0.035, 1.045), "Root")
joint("Brushes", (0.297, -0.097, 0.771), "Satchel")
joint("Scarf", (-0.025, -0.156, 1.395), "Spine")
joint("Bun", (-0.043, 0.052, 1.627), "Head")
turn = Q(Z, 0.217) @ Q(X, -0.12) @ Q(Y, 0.034)
joint("Visor", pivot + turn @ V((0, -0.022, 0.037)), "Head")
joint(
    "Latch",
    pivot + turn @ V((0, -0.022, 0.037)) + turn @ Q(X, -1.13) @ V((0.147, 0, -0.077)),
    "Visor",
)
for i in range(13):
    joint(f"Glaze.{i}", (0, 0, 1.171), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(1027)
front = paint("Kiln glow", folder / "march-concepts/eska_rill.webp")
back = paint("Cinder path", folder / "march-back-paintings/eska_rill-rear.webp")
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
    [(0.835, 0.155, 0.112, 0), (0.942, 0.191, 0.138, 0), (1.091, 0.161, 0.125, 0)],
    back,
    lambda u, v: (270 + 25 * sin(tau * u), 329 - 55 * v),
)

# Laced leather boots beneath the skirt.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Foot" + k
    p = V((0.177 * s, 0.067 * s, 0))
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
        lambda u, v: (311 + s * 91 + 17 * sin(tau * u), 601 - v * 47),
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

celadon = material("Celadon", (0.033, 0.187, 0.161))
cream = material("Ivory slip", (0.768, 0.66, 0.437))
ochre = material("Yellow iron", (0.394, 0.158, 0.033))
porcelain = material("Sea foam", (0.348, 0.629, 0.497))
for glaze in (celadon, cream, porcelain):
    glaze.roughness = 0.237


def spot(p, r, mat):
    globe("Speckle", p, (r, r * 0.84, r * 1.14), mat, 7)


# The long left half of the overlapping apron carries the broad streak
# visible in the portrait, the reverse uses the separate studio painting.
for s in (-1, 1):
    b.bone = f"Apron.{s}"
    for layer in range(2):

        def apron(u, v):
            w = (
                0.191
                + 0.17 * max(0, v) ** 1.38
                + 0.032 * layer
                + 0.009 * sin(13 * u + 7 * v)
            )
            slit = layer * (0.108 * v - 0.119 * (1 - v))
            a = s * (slit + (pi - 2 * slit) * u)
            if layer and s == -1:
                a += 0.212 * (1 - v)
            d = (
                0.019 * cos(17 * a + 2 * v)
                + 0.009 * sin(24 * a - 3 * v)
                + 0.005 * cos(39 * a)
            )
            z = (
                1.074
                - (0.816 - 0.186 * layer) * v
                + v
                * v
                * (
                    0.016 * cos(13 * a)
                    + 0.012 * sin(24 * a)
                    + 0.008 * sin(73 * a)
                    + 0.046 * layer * s * cos(a)
                )
            )
            return V(((w + d) * sin(a), -(0.763 * w + d) * cos(a) + 0.032 * s * v, z))

        def dye(u, v):
            x, y, z = apron(u, v)
            if layer:
                return (
                    306 + 281 * x if u < 0.5 else 310 - 266 * x,
                    226 + 214 * v + 13 * cos(6 * u),
                )
            return (264 + 20 * sin(6 * u), 456 + 49 * v)

        for j in range(2):
            obj = cloth(
                "Split apron" if layer else "Hearth skirt",
                lambda u, v: apron(0.5 * (u + j), v),
                39,
                22,
                back if j or not layer else front,
                lambda u, v: dye(0.5 * (u + j), v),
            )
            group = obj.vertex_groups.new(name="Root")
            for vert in obj.data.vertices:
                weight = min(1, max(0, (vert.co.z - 0.642) * 2.53))
                group.add([vert.index], weight, "REPLACE")
                obj.vertex_groups[b.bone].add([vert.index], 1 - weight, "REPLACE")
        b.tube(
            "Hem",
            lambda t: apron(t, 1),
            lambda t: 0.0024,
            umber if layer else leather,
            92,
        )
        for i in range(29):
            p = apron(i / 29, 1)
            line(
                p, p - Z * rng.uniform(0.008, 0.041), 0.0014, hemp if layer else leather
            )
        if layer:
            for edge in (0, 1):
                b.tube("Selvage", lambda t: apron(edge, t), lambda t: 0.0043, umber, 29)
            for i in range(59):
                u, v = rng.random(), rng.uniform(0.339, 0.989)
                col = rng.choice([cream, celadon, porcelain, ochre])
                spot(apron(u, v), rng.uniform(0.002, 0.009), col)
                if i % 9 == 0:
                    b.tube(
                        "Dried drip",
                        lambda t: apron(u, min(1, v + 0.103 * t)),
                        lambda t: 0.006 * (1 - t * 0.93),
                        col,
                        8,
                    )
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.369, 0.094, 0.093, 0),
        (1.457, 0.071, 0.063, -0.019),
        (1.549, 0.059, 0.064, -0.032),
        (1.567, 0.069, 0.06, -0.028),
    ],
    front,
    lambda u, v: (309 + 7 * sin(6 * u), 109 - 18 * v),
)
for side in (-1, 1):
    b.tube(
        "Tendon",
        lambda t: V(
            (side * (0.067 - 0.046 * t), -0.048 - 0.027 * t, 1.554 - 0.131 * t)
        ),
        lambda t: 0.007 * sin(pi * t),
        flesh,
        16,
    )
profile(
    "Waistcoat",
    V(),
    [
        (0.983, 0.167, 0.151, 0),
        (1.075, 0.163, 0.137, 0),
        (1.167, 0.181, 0.153, -0.009),
        (1.286, 0.212, 0.171, -0.017),
        (1.369, 0.223, 0.134, -0.004),
        (1.429, 0.144, 0.097, -0.01),
        (1.445, 0.081, 0.076, -0.011),
    ],
    back,
    lambda u, v: (294 + 32 * sin(tau * u), 212 - 63 * v),
    47,
)


def bib(u, v):
    x = 2 * u - 1
    return V(
        (
            x * (0.154 - 0.054 * v),
            -0.154
            - 0.054 * sin(pi * v * 0.737)
            + 0.047 * x * x
            + 0.006 * cos(u * 24 + v * 5),
            1.07 + 0.233 * v + 0.017 * x * x,
        )
    )


cloth("Glazed bib", bib, 41, 17, front, lambda u, v: (261 + 65 * u, 206 - 53 * v))
for s in (-1, 1):

    def webbing(u, v):
        a = pi * v
        return V(
            (
                s * (0.094 + 0.038 * sin(a)) + 0.037 * (u - 0.5),
                -0.149 * cos(a) - 0.016 - 0.008 * v,
                1.312 + 0.13 * sin(a) + 0.015 * v,
            )
        )

    cloth(
        "Shoulder strap",
        webbing,
        5,
        32,
        front,
        lambda u, v: (317 + 6 * u, 149 - 25 * v),
    )

    def crossed(u, v):
        return V(
            (
                s * (0.097 - 0.236 * v) + 0.038 * (u - 0.5),
                0.155 - 0.03 * (2 * v - 1) ** 2,
                1.327 - 0.279 * v,
            )
        )

    cloth(
        "Crossed back straps",
        crossed,
        6,
        26,
        back,
        lambda u, v: (303 + 7 * u, 164 + 21 * v),
    )
    for edge in (0, 1):
        b.tube("Edge piping", lambda t: webbing(edge, t), lambda t: 0.0027, leather, 33)
        b.tube("Leather edge", lambda t: crossed(edge, t), lambda t: 0.0027, umber, 23)
    for n in range(5):
        globe(
            "Stud", crossed(0.5, n * 0.197) + Y * 0.004, (0.005, 0.004, 0.005), brass, 9
        )
    band("Loop", webbing(0.5, 0), 0.022, 0.016, 0.0036, brass, Q(X, pi / 2))
profile(
    "Cinch",
    V(),
    [(1.023, 0.199, 0.178, 0), (1.057, 0.195, 0.174, 0), (1.087, 0.188, 0.172, 0)],
    leather,
)
for s in (-1, 1):
    p = V((0.011, s * 0.179, 1.056))
    band("Fastening", p, 0.032, 0.022, 0.004, brass, Q(X, pi / 2))
    line(p - 0.036 * X, p + 0.008 * X, 0.0035, brass)
    for j in range(5):
        a = 0.31 + j * 0.203
        spot(V((s * 0.196 * sin(a), -0.176 * cos(a), 1.054)), 0.004, iron)
# Folded red kerchief.
for j in range(3):

    def scarf(t):
        a = t * tau
        w = 0.105 + 0.012 * cos(7 * a) + 0.011 * j
        return V(
            (
                w * sin(a),
                -0.016 - w * cos(a),
                1.462 - 0.022 * j - 0.053 * cos(a) ** 2 + 0.022 * sin(4 * a + j),
            )
        )

    b.tube(
        "Kerchief",
        scarf,
        lambda t: 0.018 + 0.007 * cos(t * 15 + j),
        rust if j != 1 else umber,
        59,
    )
b.bone = "Scarf"
globe("Knot", points[b.bone], (0.037, 0.036, 0.034), rust)
for s in (-1, 1):

    def cloth_end(u, v):
        return points["Scarf"] + V(
            (
                0.047 * (u - 0.5) + s * 0.034 * sin(4 * v),
                -0.064 * v + 0.008 * sin(7 * u + 4 * v),
                -(0.163 + 0.029 * s) * v + 0.021 * u * v,
            )
        )

    cloth("Ties", cloth_end, 9, 17, front, lambda u, v: (286 + 8 * u, 122 + 23 * v))
# Fan of glazing brushes in a stitched hip pouch.
b.bone = "Satchel"
case = points["Brushes"]
q = Q(Z, 1.163)
profile(
    "Pocket",
    case,
    [
        (-0.141, 0, 0, 0),
        (-0.135, 0.084, 0.048, 0),
        (-0.049, 0.093, 0.063, 0),
        (0.016, 0.09, 0.062, 0),
        (0.035, 0.093, 0.061, 0),
    ],
    back,
    lambda u, v: (246 + 16 * sin(tau * u), 352 - 39 * v),
    31,
    q,
)
for j in range(2):
    band(
        "Rolled edge",
        case + Z * (0.014 * j + 0.019),
        0.09,
        0.061,
        0.005,
        umber if j else leather,
        q,
    )
for s in (-1, 1):
    line(
        case + q @ V((0.062 * s, 0, 0)),
        points["Satchel"] + Y * 0.068 * s,
        0.016,
        leather,
    )
    b.tube(
        "Pouch stitching",
        lambda t: case + q @ V((0.069 * s, -0.042, 0.033 - 0.149 * t)),
        lambda t: 0.0028,
        hemp,
        13,
    )
b.bone = "Brushes"
for i in range(6):
    p = case + q @ V((0.027 * (i - 2.5), 0.024 * cos(i * 3), 0))
    brush = q @ Q(Y, 0.142 * (i - 2.5))
    h = 0.13 + 0.059 * sin(5 * i)
    line(p, p + brush @ Z * h, 0.011, umber if i % 2 else hemp)
    spin(
        "Ferrule",
        p + brush @ Z * h,
        [(-0.014, 0.013), (0.027, 0.014)],
        brass,
        12,
        brush,
    )
    profile(
        "Brush",
        p + brush @ Z * h,
        [
            (0.026, 0.014, 0.012, 0),
            (0.064, 0.019, 0.011, 0),
            (0.073, 0.014, 0.009, 0),
            (0.074, 0, 0, 0),
        ],
        leather if i % 3 else celadon,
        None,
        14,
        brush,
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
        lambda u, v: (366 + 14 * sin(7 * u) + 25 * v, 139 + 19 * v),
    )
    globe("Elbow", c, (0.083, 0.084, 0.088), leather)
    globe("Shoulder", a, (0.083, 0.084, 0.081), leather)
    b.bone = "Forearm" + k
    wrist = points["Hand" + k]
    q = Z.rotation_difference((wrist - c).normalized())
    l = (wrist - c).length
    profile(
        "Forearm",
        c,
        [
            (-0.06, 0.062, 0.057, 0),
            (0.038, 0.066, 0.069, 0),
            (0.131, 0.059, 0.054, 0),
            (0.198, 0.047, 0.043, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.037, 0.038, 0),
        ],
        front,
        lambda u, v: (226 + 6 * sin(6 * u) - 21 * v, 217 + 20 * v),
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
            (r * sin(a), -r * cos(a), -0.076 + 0.115 * v + 0.023 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        52,
        24,
        front,
        lambda u, v: (386 + 10 * cos(6 * u), 152 + 14 * v),
    )
    for edge in (0, 1):
        cloth(
            "Inner fold",
            lambda u, v: cuff(u, edge).lerp(c + q @ Z * (0.062 * edge), v),
            52,
            4,
            front,
            lambda u, v: (229 + 12 * v, 193 + 14 * u),
        )
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
    profile(
        "Glazer gauntlet",
        c,
        [
            (l - 0.152, 0.066, 0.064, 0),
            (l - 0.131, 0.061, 0.063, 0),
            (l - 0.063, 0.043, 0.039, 0),
            (l, 0.041, 0.041, 0),
        ],
        front,
        lambda u, v: (199 + 10 * cos(6 * u) - 21 * v, 249 + 26 * v),
        27,
        q,
    )
    for j in range(3):
        band(
            "Strap",
            wrist - q @ Z * (0.033 + 0.021 * j),
            0.045 + 0.002 * j,
            0.044 + 0.002 * j,
            0.006,
            leather if j != 1 else umber,
            q,
        )
    for j in range(14):
        a = j * 2.399
        spot(
            wrist + q @ V((0.057 * sin(a), 0.056 * cos(a), -0.099 + 0.028 * cos(j))),
            rng.uniform(0.002, 0.006),
            cream if j % 3 else celadon,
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
        (folder / "march-source-final/eska_rill/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.245
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured glazer")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Eska", mesh)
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
    return (a.x * 627 * (1 - v) + (311 + 6 * u) * v, a.y * 627 * (1 - v) + 55 * v)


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
    lambda u, v: (311 + 4 * sin(6 * u), 84 - 11 * v),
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
    return p.lerp(end, v) - Z * (0.011 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (311 + 4 * sin(4 * u), 73 + 5 * v)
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
    mesh.vertices[i].co -= turn @ (Y * (0.0055 if i in (33, 133) else 0.0073))
b.eyes(mesh, gaze=0.556, opening=0.00421)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.238, 0.193, 0.157, 1)
chestnut = material("Chestnut", (0.023, 0.012, 0.009))
copper = material("Copper", (0.077, 0.038, 0.026))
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
    for i in range(32):
        u = (i + 0.31) / 32

        def strand(t):
            a = (
                0.064
                + 0.087 * cos(5 * u)
                + 0.067 * sin(u * 13)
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
    for i in range(20):
        n = i * 0.371

        def wisp(t):
            a = 0.004 + s * (0.109 * t + 0.017 * sin(7 * t + n))
            return local(
                a,
                -0.118 + 0.094 * t * t + 0.013 * sin(12 * t + n),
                0.107 - (0.131 + 0.058 * cos(n)) * t * t + 0.011 * cos(9 * t + n),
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
p = local(-0.066, 0.128, -0.016)
globe("Bun", p, (0.077, 0.071, 0.073), chestnut, 26)
for i in range(33):
    a = tau * i / 33

    def coil(t):
        w = 0.087 * cos(1.49 * t) + 0.011 * sin(9 * t + i)
        return p + V(
            (
                w * sin(a + 4 * t),
                0.008 + 0.078 * sin(t * 1.46) + 0.009 * cos(14 * t + i),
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
for i in range(38):

    def ringlet(t):
        a = 17 * t + i
        return p + V(
            (
                0.081 * cos(i) + 0.017 * sin(a),
                0.046 * sin(i) + 0.019 * cos(a),
                0.014 - t * (0.101 + 0.061 * sin(4 * i)),
            )
        )

    b.tube(
        "Curl",
        ringlet,
        lambda t: 0.0023 * (1 - 0.88 * t),
        copper if i % 5 == 0 else chestnut,
        22,
    )
# Fine glaze spatters follow the photographed cheek rather than a flat decal.
b.bone = "Head"
for i in (50, 118, 117, 123, 352, 347):
    spot(vs[i] - Y * 0.001, 0.0018 + 0.001 * cos(i), cream if i % 3 else porcelain)
for s in (-1, 1):
    band(
        "Earring",
        local(0.091 * s, -0.019, -0.058),
        0.009,
        0.014,
        0.0022,
        brass,
        turn @ Q(X, pi / 2),
    )
# Raised green glass. Brass hinge axis follows the measured cheek line.
hinge = points["Visor"]
raise_angle = -1.13
upshield = turn @ Q(X, raise_angle)
for j in range(2):

    def strap(t):
        a = t * tau
        return hinge + turn @ V(
            (0.118 * sin(a), 0.019 - 0.134 * cos(a), 0.01 * j + 0.032 * cos(a))
        )

    b.tube("Head band", strap, lambda t: 0.0069, umber if j else leather, 59)
for s in (-1, 1):
    p = hinge + turn @ X * s * 0.122
    spin(
        "Hinge",
        p,
        [(-0.019, 0.021), (0.012, 0.022), (0.013, 0.016), (0.019, 0.015), (0.021, 0)],
        brass,
        22,
        turn @ Q(Y, s * pi / 2),
    )
    line(
        p + turn @ V((0.022 * s, -0.011, 0)),
        p + turn @ V((0.022 * s, 0.011, 0)),
        0.0018,
        ink,
    )
b.bone = "Visor"
globe("Latch", points["Latch"], (0.012, 0.012, 0.012), brass)


def pane(u, v):
    a = (u - 0.5) * pi
    return hinge + upshield @ V(
        (
            0.147 * sin(a),
            -0.169 * cos(a),
            0.041 - 0.151 * v + 0.013 * cos(a * 2) * (1 - 2 * v),
        )
    )


cloth(
    "Kiln glass",
    pane,
    60,
    21,
    front,
    lambda u, v: (323 + 16 * sin((u - 0.5) * pi), 18 + 13 * v),
)
for edge in (0, 1):
    b.tube("Brass rim", lambda t: pane(t, edge), lambda t: 0.0065, brass, 61)
    b.tube("Temple bar", lambda t: pane(edge, t), lambda t: 0.008, umber, 18)
    line(
        hinge + turn @ V((0.121 * (edge * 2 - 1), 0, 0)), pane(edge, 0.24), 0.011, iron
    )
    for i in range(12):
        spot(pane((i + 0.5) / 12, edge), 0.007, brass)
    for i in range(3):
        b.tube(
            "Glass scratch",
            lambda t: pane(
                0.107 + 0.602 * edge + i * 0.048 + t * 0.08,
                0.479 - 0.196 * t + 0.061 * i,
            )
            - upshield @ Y * 0.0007,
            lambda t: 0.00078 * sin(pi * t),
            porcelain,
            9,
        )
for j in range(11):
    u = 0.08 + 0.079 * j
    v = 0.064 + 0.817 * ((j * 3.71) % 1)
    spot(pane(u, v), 0.0024, cream if j % 2 else ochre)
# The left hand cups the bowl under its turned lip.
b.bone = "Hand.-1"
p = points[b.bone]
globe("Left glove", p + V((-0.013, 0.011, -0.011)), (0.043, 0.048, 0.063), leather)
for i in range(4):

    def bent(t):
        return p + V(
            (
                -0.021 + 0.058 * t * t,
                -0.011 - 0.061 * sin(t * 2.126),
                0.018 - 0.023 * i - 0.009 * t,
            )
        )

    b.tube("Finger", bent, lambda t: 0.015 - 0.004 * t, leather if i % 2 else umber, 17)
    globe("Seam", bent(1), (0.012, 0.012, 0.012), leather)
    spot(bent(0.337) - X * 0.011, 0.005, cream if i == 1 else ochre)


def hooked(t):
    return p + V((0.058 * t, -0.013 * t, 0.021 + 0.028 * sin(t * pi) - 0.013 * t))


b.tube("Thumb", hooked, lambda t: 0.019 - 0.005 * t, leather, 17)
globe("Tip", hooked(1), (0.014, 0.014, 0.014), umber)
# The free glove can curl its last three fingers, leaving a forefinger
# to catch and release the visor hinge.
b.bone = "Hand.1"
p = points[b.bone]
globe(
    "Right glove",
    p + V((-0.026, -0.014, -0.006)),
    (0.056, 0.029, 0.049),
    leather,
    19,
    Q(Y, -0.36),
)
for i in range(4):
    if i == 1:
        b.bone = "Fingers"

    def digit(t):
        return p + V(
            (
                -0.044 - (0.077 - 0.006 * i) * t,
                -0.018 - 0.019 * sin(pi * t) - 0.012 * i / 4,
                0.028 - 0.023 * i - 0.023 * t * t,
            )
        )

    b.tube("Finger", digit, lambda t: 0.014 - 0.0034 * t, leather, 17)
    globe("Knuckle", digit(0.29), (0.014, 0.014, 0.015), umber, 13)
    globe("Tip", digit(1), (0.011, 0.012, 0.011), umber, 12)
    spot(digit(0.376) - Y * 0.014, 0.0035, cream)
b.bone = "Hand.1"
b.tube(
    "Thumb",
    lambda t: p + V((-0.061 * t, -0.009 + 0.007 * sin(t * pi), 0.011 + 0.051 * t)),
    lambda t: 0.018 - 0.006 * t,
    leather,
    13,
)
globe("Seam", p + V((-0.061, -0.009, 0.062)), (0.012, 0.013, 0.013), umber)
b.bone = "Bowl"
center = points[b.bone]
profile(
    "Stoneware",
    center,
    [
        (-0.083, 0, 0, 0),
        (-0.083, 0.071, 0.071, 0),
        (-0.072, 0.072, 0.072, 0),
        (-0.057, 0.089, 0.089, 0),
        (-0.029, 0.108, 0.108, 0),
        (0.018, 0.126, 0.126, 0),
        (0.074, 0.137, 0.137, 0),
        (0.083, 0.128, 0.128, 0),
        (0.065, 0.121, 0.121, 0),
        (-0.057, 0.065, 0.065, 0),
        (-0.056, 0, 0, 0),
    ],
    front,
    lambda u, v: (207 + 26 * sin(tau * u), 338 - 29 * v),
    54,
)
band("Foot", center - Z * 0.082, 0.07, 0.07, 0.004, celadon)
band("Lip", center + Z * 0.079, 0.133, 0.133, 0.006, cream)
for i in range(31):
    a = i * tau / 31
    h = 0.014 + 0.097 * rng.random() ** 2

    def run(t):
        d = 0.137 - 0.247 * h * t - 0.46 * (h * t) ** 2
        return center + V((d * sin(a), -d * cos(a), 0.076 - h * t))

    b.tube(
        "Wet trail",
        run,
        lambda t: 0.0024 + 0.008 * (1 - t) ** 3,
        cream if i % 5 else porcelain,
        11,
    )
    spot(run(1), 0.0047, cream)
b.bone = "Tide"
globe("Slip pool", points["Tide"], (0.121, 0.007, 0.121), porcelain, 42, Q(X, pi / 2))
for i in range(2):
    band(
        "Ripple",
        points["Tide"] + Z * 0.006,
        0.058 + 0.037 * i,
        0.062 + 0.034 * i,
        0.002,
        cream,
    )
for i in range(13):
    b.bone = f"Glaze.{i}"
    p = points[b.bone]
    mat = [porcelain, cream, celadon][i % 3]
    globe("Glaze", p, (0.026, 0.047, 0.027), mat, 14)
    b.tube(
        "Taper",
        lambda t: p + V((0.016 * t * t, 0.113 * t, 0.011 * sin(3 * t))),
        lambda t: 0.022 * (1 - 0.94 * t),
        mat,
        11,
    )
    for j in range(3):
        spot(
            p + V((0.032 * cos(i + j), 0.047 + 0.041 * j, 0.038 * sin(i + j))),
            0.007 - 0.001 * j,
            mat,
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


counts = dict(Idle=96, Move=34, Attack=58, Hit=18, Victory=66, Yield=52)
launch = {}


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])
    rest = sin(p) if name == "Idle" else 0
    watch = beat("Idle", 0.084, 0.267, 0.322, 0.57)
    check = beat("Idle", 0.489, 0.737, 0.811, 0.99)
    step = sin(p) if name == "Move" else 0

    def sweep(a, b, c, d):
        return beat("Attack", a / 58, b / 58, c / 58, d / 58)

    touch = sweep(0, 7, 15, 23) + sweep(37, 44, 51, 58)
    seal = sweep(7, 14, 44, 51)
    lift = sweep(3, 14, 17, 24)
    wind = sweep(11, 21, 22, 29)
    pour = sweep(21, 29, 31, 41)
    flick = sweep(25, 32, 34, 47)
    recoil = sweep(32, 42, 43, 55)
    hit = beat("Hit", 0, 0.142, 0.239, 0.582)
    flinch = beat("Hit", 0.15, 0.453, 0.51, 0.988)
    admire = beat("Victory", 0.038, 0.354, 0.563, 0.851)
    tip = beat("Victory", 0.322, 0.49, 0.565, 0.702)
    nod = beat("Victory", 0.577, 0.726, 0.756, 0.916)
    proud = beat("Victory", 0.63, 0.952)
    recoil_step = beat("Yield", 0.024, 0.249, 0.361, 0.652)
    sink = beat("Yield", 0.178, 0.767)
    cover = beat("Yield", 0.364, 0.911)
    shift = V(
        (
            0.032 * step
            - 0.041 * lift
            - 0.071 * wind
            + 0.082 * pour
            + 0.036 * flick
            - 0.054 * hit
            - 0.031 * admire
            + 0.055 * proud
            + 0.075 * sink,
            0.056 * wind
            - 0.12 * pour
            - 0.031 * flick
            + 0.057 * hit
            + 0.047 * recoil_step
            - 0.051 * sink,
            0.006 * rest
            - 0.037 * step**2
            - 0.027 * lift
            - 0.111 * wind
            - 0.059 * pour
            - 0.057 * recoil
            - 0.033 * hit
            - 0.075 * flinch
            - 0.034 * tip
            - 0.182 * sink,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.017 * rest
        - 0.056 * watch
        + 0.074 * check
        + 0.039 * step**2
        + 0.031 * lift
        - 0.105 * wind
        + 0.225 * pour
        + 0.063 * flick
        + 0.053 * recoil
        - 0.221 * hit
        + 0.161 * flinch
        + 0.083 * admire
        - 0.121 * proud
        - 0.123 * recoil_step
        + 0.343 * sink
    )
    twist = (
        0.134 * watch
        - 0.184 * check
        + 0.153 * step
        + 0.131 * lift
        - 0.497 * wind
        + 0.459 * pour
        + 0.131 * flick
        - 0.202 * recoil
        + 0.299 * hit
        - 0.155 * flinch
        - 0.169 * admire
        + 0.286 * proud
        + 0.214 * recoil_step
        - 0.211 * sink
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.037 * step
            - 0.11 * lift
            - 0.162 * wind
            + 0.198 * pour
            - 0.192 * hit
            + 0.131 * proud
            - 0.128 * sink,
        )
    )
    key("Spine", spine)
    head = (
        Q(
            Z,
            0.246 * watch
            - 0.366 * check
            - 0.146 * step
            - 0.163 * lift
            + 0.306 * wind
            - 0.422 * pour
            - 0.141 * flick
            + 0.214 * recoil
            - 0.352 * hit
            + 0.134 * admire
            + 0.127 * tip
            + 0.162 * proud
            - 0.301 * recoil_step
            + 0.147 * cover,
        )
        @ Q(
            X,
            0.033 * rest
            - 0.121 * watch
            + 0.282 * check
            + 0.193 * lift
            + 0.136 * wind
            - 0.198 * pour
            + 0.117 * recoil
            - 0.212 * hit
            + 0.162 * flinch
            + 0.314 * admire
            + 0.204 * nod
            - 0.142 * proud
            + 0.291 * cover,
        )
        @ Q(
            Y,
            0.103 * check
            - 0.143 * wind
            + 0.147 * flick
            + 0.172 * hit
            - 0.183 * tip
            + 0.162 * cover,
        )
    )
    key("Head", head)
    key(
        "Bun",
        Q(
            X,
            0.107 * rest
            + 0.111 * step
            + 0.149 * lift
            - 0.23 * wind
            + 0.273 * pour
            - 0.176 * recoil
            + 0.236 * hit
            + 0.151 * nod
            + 0.207 * sink,
        ),
    )
    key(
        "Scarf",
        Q(
            Y,
            0.126 * rest
            + 0.148 * step
            + 0.157 * lift
            - 0.208 * wind
            + 0.249 * pour
            - 0.113 * recoil
            + 0.215 * hit
            - 0.188 * proud
            + 0.181 * cover,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            0.176 * step
            - 0.083 * watch
            - 0.15 * lift
            + 0.193 * wind
            - 0.273 * pour
            + 0.142 * recoil
            - 0.211 * hit
            + 0.176 * proud
            - 0.256 * sink,
        ),
    )
    key(
        "Brushes",
        Q(
            Y,
            0.065 * rest
            + 0.111 * step
            + 0.123 * lift
            - 0.189 * wind
            + 0.196 * flick
            - 0.111 * recoil
            - 0.164 * hit
            + 0.166 * nod
            + 0.217 * cover,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.136 * step)
            + Z * (0.088 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.24 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.175 * step
                + 0.074 * lift
                - 0.128 * pour
                + 0.079 * hit
                - 0.164 * sink,
            )
            @ Q(Y, -s * (0.063 * wind + 0.084 * pour + 0.046 * proud + 0.138 * sink)),
            Z * (0.035 * wind + 0.105 * sink),
        )
    # Thumb-width plate on the temple. The index fingertip follows the
    # actual latch around its pivot for both the close and the reopen.
    visor = (
        turn
        @ Q(
            X,
            -raise_angle * seal
            + 0.041 * step
            + 0.193 * hit
            + 0.087 * nod
            + 0.29 * cover,
        )
        @ turn.inverted()
    )
    key("Visor", visor)
    key("Latch")
    key("Finger tip")
    tab = hinge + visor @ (points["Latch"] - hinge)
    tab = points["Head"] + head @ (tab - points["Head"])
    wrist = head @ turn @ Q(Y, 0.19)
    right = points["Hand.1"] + V((0.077 * step**2, -0.053 * step, 0.038 * step**2))
    for w, goal in [
        (wind, (0.379, -0.374, 1.174)),
        (pour, (0.58, 0.216, 1.387)),
        (flick, (0.481, 0.183, 1.138)),
        (recoil, (0.324, -0.334, 1.273)),
        (hit, (0.528, 0.119, 1.516)),
        (flinch, (0.264, -0.284, 1.342)),
        (admire, (0.257, -0.438, 1.32)),
        (proud, (0.157, -0.201, 1.119)),
        (recoil_step, (0.468, -0.316, 1.439)),
        (cover, (0.168, -0.337, 1.535)),
    ]:
        right = right.lerp(V(goal), w)
    right.y -= 0.111 * sweep(14, 18, 19, 23)
    right = right.lerp(tab - wrist @ (points["Finger tip"] - points["Hand.1"]), touch)
    q = Q(
        Y, 0.224 * step + 0.729 * pour + 0.166 * hit + 0.3 * admire + 0.361 * cover
    ) @ Q(Z, -0.313 * wind + 0.422 * flick + 0.186 * cover)
    reach(
        key,
        ["Arm.1", "Forearm.1", "Hand.1"],
        right,
        V((1, 0.081, -0.487)),
        q.slerp(wrist, touch),
    )
    key("Fingers", Q(Z, -0.652 * touch - 0.374 * hit - 0.388 * admire))
    # The liquid level lags the wrist. The bowl has its own world tilt so
    # it can stay level even as Eska twists through the throw.
    left = points["Hand.-1"] + V(
        (
            -0.022 * rest - 0.028 * step,
            -0.051 * rest + 0.087 * step,
            0.019 * rest + 0.089 * step**2,
        )
    )
    for w, goal in [
        (watch, (-0.514, -0.268, 1.053)),
        (check, (-0.332, -0.483, 1.271)),
        (lift, (-0.573, -0.376, 1.358)),
        (wind, (-0.646, 0.084, 1.476)),
        (pour, (-0.221, -0.563, 1.339)),
        (flick, (-0.073, -0.537, 1.384)),
        (recoil, (-0.418, -0.464, 1.146)),
        (hit, (-0.578, -0.086, 1.251)),
        (flinch, (-0.387, -0.428, 1.137)),
        (admire, (-0.126, -0.434, 1.359)),
        (tip, (-0.089, -0.417, 1.451)),
        (proud, (-0.552, -0.234, 1.165)),
        (recoil_step, (-0.624, -0.087, 1.312)),
        (sink, (-0.392, -0.417, 1.039)),
    ]:
        left = left.lerp(V(goal), w)
    tilt = (
        Q(Z, -0.122 * step - 0.34 * wind + 0.161 * pour + 0.211 * recoil - 0.191 * hit)
        @ Q(
            X,
            0.075 * rest
            + 0.121 * step
            - 0.182 * check
            + 0.113 * lift
            - 0.255 * wind
            + 0.914 * pour
            + 0.538 * flick
            - 0.263 * recoil
            + 0.332 * hit
            - 0.199 * admire
            + 0.173 * proud
            + 0.311 * sink,
        )
        @ Q(
            Y,
            -0.111 * watch
            + 0.136 * check
            - 0.193 * lift
            + 0.242 * wind
            - 0.163 * pour
            + 0.281 * flick
            + 0.231 * hit
            - 0.173 * tip
            + 0.188 * cover,
        )
    )
    reach(
        key,
        ["Arm.-1", "Forearm.-1", "Hand.-1"],
        left,
        V((-0.973, 0.106, -0.868)),
        spine.inverted() @ tilt,
    )
    key("Bowl")
    key(
        "Tide",
        Q(
            X,
            -0.05 * rest
            - 0.066 * step
            + 0.079 * wind
            - 0.091 * pour
            + 0.082 * flick
            - 0.114 * hit
            + 0.116 * admire,
        ),
        Z * (-0.031 * flick - 0.016 * recoil),
    )
    release = (
        points["Spine"]
        + shift
        + spine @ (left - points["Spine"])
        + tilt @ (points["Tide"] - points["Hand.-1"] - Y * 0.113)
    )
    for i in range(13):
        k = f"Glaze.{i}"
        start = 26 + i % 5
        end = 43 + i % 5
        if name == "Attack" and frame == start:
            launch[i] = release.copy()
        u = max(0, min(1, (frame - start) / (35 - start)))
        goal = V(
            (
                0.386 * sin(i * 2.379),
                -1.73 - 0.167 * sin(i * 6.51),
                1.12 + 0.326 * sin(i * 3.516),
            )
        )
        pos = launch.get(i, release).lerp(goal, u) + Z * (0.684 * u * (1 - u))
        late = max(0, frame - 35)
        pos += V(
            (
                late * 0.013 * sin(i * 4),
                -0.056 * late,
                -0.069 * late - 0.007 * late * late,
            )
        )
        pos.z = max(0.135, pos.z)
        active = sweep(start - 1, start, end + 1, end + 4)
        visible = sweep(start, start + 2, 39, end)
        key(
            k,
            Q(X, -0.312 * visible - 0.075 * late * active),
            active * (pos - points[k] - shift),
        )
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, visible)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
