"""Pol Dew, bog lantern tender of the Dunmire. Reopen his studio blend."""

import sys, json, bpy
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Pol Dew"]
# The studio scan fused the cane and hands into the draped chest.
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


pivot = V((0, -0.049, 1.635))
joint("Root", (0, 0, 0.946))
joint("Spine", (0, 0, 0.964), "Root")
joint("Head", (0, -0.021, 1.518), "Spine")
for s in (-1, 1):
    k = f".{s}"
    joint("Thigh" + k, (s * 0.107, 0.011, 0.946), "Root")
    joint("Shin" + k, (s * 0.134, -0.089 + 0.062 * s, 0.532), "Thigh" + k)
    joint("Foot" + k, (s * 0.157, 0.067 * s, 0.124), "Shin" + k)
    joint("Apron" + k, (s * 0.131, 0, 1.049), "Root")
    joint("Arm" + k, (s * 0.211, 0.003, 1.393), "Spine")
    joint(
        "Forearm" + k,
        (-0.319, -0.027, 1.073) if s < 0 else (0.434, -0.194, 1.233),
        "Arm" + k,
    )
    joint(
        "Hand" + k,
        (-0.368, -0.289, 1.167) if s < 0 else (0.484, -0.343, 1.621),
        "Forearm" + k,
    )
joint("Implement", (-0.002, 0, 1), "Hand.-1")
bones["Implement"].head = bones["Hand.-1"].head
bones["Implement"].tail = bones["Implement"].head + 0.093 * Z
joint("Bail", (0.484, -0.343, 1.621), "Hand.1")
joint("Cage", (0.459, -0.353, 1.458), "Bail")
joint("Flame", (0.459, -0.353, 1.114), "Cage")
joint("Glow", (0.459, -0.353, 1.223), "Cage")
joint("Grass", (0.532, -0.353, 1.133), "Cage")
joint("Ferrule", (-0.389, -0.308, 0.012), "Implement")
joint("Satchel", (-0.163, -0.159, 1.076), "Root")
joint("Oil", (0.193, -0.152, 1.072), "Root")
joint("Cravat", (0.018, -0.178, 1.375), "Spine")
joint("Brim", (-0.122, -0.068, 1.697), "Head")
for i in range(7):
    joint(f"Wisp.{i}", (0, 0, 1.211), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
points = {b.name: b.head_local.copy() for b in rig.data.bones}
b = portrait(rig)
rng = Random(598)
front = paint("Causeway", folder / "march-concepts/pol_dew.webp")
back = paint("Oilskin", folder / "march-back-paintings/pol_dew-rear.webp")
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
        lambda u, v: (317 + s * 52 + 17 * sin(tau * u), 601 - v * 47),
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

# Long, wet boot uppers, criss-cross laces and loose gaiters below a
# split coat. Carry the original weathered pigment all round each boot.
pitch = material("Pitch", (0.032, 0.023, 0.014))
bronze = material("Oxidised", (0.163, 0.093, 0.041))
wax = back.copy()
wax.name = "Oiled canvas"
wax.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.427
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Shin" + k
    p = points["Foot" + k]
    q = Z.rotation_difference((points[b.bone] - p).normalized())

    def shaft(u, v):
        a = tau * u
        r = 0.081 + 0.005 * sin(14 * a + v * 11) + 0.005 * cos(33 * v) + 0.009 * v
        return p + q @ V((r * sin(a), -r * cos(a), 0.042 + 0.263 * v))

    cloth(
        "Boot",
        shaft,
        34,
        26,
        front,
        lambda u, v: (293 + 51 * s + 12 * sin(6 * u), 551 - 72 * v),
    )
    for i in range(7):
        for side in (-1, 1):
            b.tube(
                "Lace",
                lambda t: shaft((t - 0.5) * 0.235 * side, 0.012 + (i + t) * 0.121)
                + q @ V((0, -0.005, 0)),
                lambda t: 0.0036,
                umber,
                17,
            )
            globe(
                "Eyelet",
                shaft(0.117 * side, 0.012 + i * 0.121),
                (0.006, 0.006, 0.006),
                iron,
                10,
            )
    for j in range(3):
        band(
            "Tie",
            p + q @ (Z * (0.28 + 0.018 * j)),
            0.095,
            0.095,
            0.009,
            leather if j else umber,
            q,
        )

    def gaiter(u, v):
        a = tau * u
        r = (
            0.094
            + 0.027 * sin(pi * v)
            + 0.014 * cos(13 * a + v * 3)
            + 0.012 * sin(4 * a + 17 * v)
        )
        return p + q @ V(
            (r * sin(a), -r * cos(a), 0.197 + 0.229 * v + 0.021 * sin(7 * a))
        )

    cloth(
        "Gaiter",
        gaiter,
        41,
        25,
        front,
        lambda u, v: (260 + 14 * cos(6 * u), 455 - 61 * v),
    )
    b.bone = "Thigh" + k
    a = points[b.bone]
    c = points["Shin" + k]

    def leg(u, v):
        angle = tau * u
        w = 0.097 + 0.014 * sin(11 * angle + 4 * v) + 0.009 * sin(5 * angle + 11 * v)
        return a.lerp(c, 1.236 * v) + V(
            (w * sin(angle), w * cos(angle), 0.011 * cos(17 * angle))
        )

    cloth(
        "Breeches",
        leg,
        34,
        21,
        front,
        lambda u, v: (278 + 22 * sin(u * 6), 337 + 92 * v),
    )
    b.bone = "Apron" + k
    for j in range(2):

        def coat(u, v):
            t = u if s > 0 else 1 - u
            a = s * (0.243 + 2.928 * t + 0.277 * (1 - v) ** 2)
            if j == 1:
                a = s * (0.001 + 1.213 * t)
            w = (
                0.201
                + 0.163 * (1 - v) ** 1.414
                + 0.019 * sin(14 * a + 3 * v)
                + 0.009 * cos(27 * a + 5 * v)
                - 0.036 * j
            )
            h = (
                0.443
                + 0.029 * cos(5 * a)
                + 0.018 * sin(23 * a)
                + 0.012 * cos(57 * a)
                + 0.035 * j
            )
            return V(
                (
                    w * sin(a),
                    -0.837 * w * cos(a) + 0.053 * t * (1 - v),
                    h + (1.197 - h) * v,
                )
            )

        def dye(u, v):
            if j:
                return (299 + 13 * sin(6 * u), 404 - 76 * v)
            return (310 + 103 * sin(4.113 * u), 424 - 192 * v)

        obj = cloth(
            "Coat" if j == 0 else "Tunic",
            coat,
            71 if j == 0 else 31,
            27,
            wax if not j else front,
            dye,
        )
        group = obj.vertex_groups.new(name="Root")
        for vert in obj.data.vertices:
            w = min(1, max(0, (vert.co.z - 0.651) * 2.283))
            group.add([vert.index], w, "REPLACE")
            obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
        b.tube("Hem", lambda t: coat(t, 0.016), lambda t: 0.003, leather, 71)
        if j == 0:
            for i in range(23):
                p = coat(i / 23, 0)
                line(
                    p,
                    p + V((s * 0.004, 0.003, -rng.uniform(0.003, 0.036))),
                    0.002,
                    umber,
                )
b.bone = "Spine"
profile(
    "Neck",
    V(),
    [
        (1.383, 0.096, 0.109, 0),
        (1.451, 0.079, 0.078, -0.019),
        (1.539, 0.073, 0.074, -0.022),
        (1.576, 0.071, 0.071, -0.034),
    ],
    front,
    lambda u, v: (316 + 5 * sin(6 * u), 103 - 19 * v),
)


def vest(u, v):
    a = tau * u
    w = (
        0.179
        + 0.061 * sin(pi * v * 0.973)
        - 0.075 * v**11
        + 0.008 * sin(11 * a - v * 6)
    )
    return V((w * sin(a), -0.805 * w * cos(a) - 0.006, 1.017 + 0.447 * v))


cloth("Vest", vest, 57, 37, front, lambda u, v: (324 + 15 * sin(6 * u), 209 - 66 * v))
for s in (-1, 1):

    def bodycoat(u, v):
        a = s * (0.479 + 2.688 * (u if s > 0 else 1 - u))
        w = (
            0.215
            + 0.052 * sin(v * pi * 0.871)
            - 0.112 * v**9
            + 0.008 * cos(17 * a + v * 5)
        )
        return V((w * sin(a), -0.831 * w * cos(a), 1.029 + 0.444 * v))

    cloth(
        "Storm coat",
        bodycoat,
        48,
        31,
        wax,
        lambda u, v: (321 + 47 * sin(6 * u), 212 - 86 * v),
    )
    for i in range(5):
        p = bodycoat(0 if s > 0 else 1, 0.146 + 0.166 * i)
        globe("Stud", p, (0.011, 0.009, 0.012), bronze, 12)
        globe("Verdigris", p - 0.007 * Y, (0.005, 0.006, 0.005), iron, 10)

    def mantle(u, v):
        t = u if s > 0 else 1 - u
        a = s * (0.682 + 2.523 * t - 0.129 * v)
        w = 0.358 - 0.239 * v + 0.009 * sin(15 * a + 3 * v) + 0.008 * cos(32 * a + v)
        h = 1.227 + 0.044 * cos(4 * a) + 0.014 * sin(12 * a) + 0.017 * sin(21 * a)
        return V((w * sin(a), -0.702 * w * cos(a), h + (1.491 - h) * v**0.628))

    cloth(
        "Storm cape",
        mantle,
        63,
        19,
        wax,
        lambda u, v: (306 + 61 * sin(4 * u), 168 - 52 * v),
    )
    b.tube("Stitching", lambda t: mantle(t, 0.041), lambda t: 0.004, umber, 69)
    for i in range(11):
        p = mantle((i + 0.341) / 11, 0.071)
        globe("Grommet", p, (0.008, 0.009, 0.008), brass, 10)
        globe(
            "Pit",
            p + V((p.x, p.y, 0)).normalized() * 0.006,
            (0.005, 0.005, 0.005),
            pitch,
            9,
        )

    def lapel(u, v):
        return V(
            (
                s * (0.131 + 0.07 * u - 0.057 * v),
                -0.177 - 0.043 * u + 0.061 * v + 0.011 * sin(5 * u),
                1.112 + 0.372 * v + 0.027 * sin(4 * u),
            )
        )

    cloth("Lapel", lapel, 14, 24, front, lambda u, v: (254 + 9 * u, 292 - 146 * v))
    b.tube("Lapel binding", lambda t: lapel(0, t), lambda t: 0.005, leather, 23)
for i in range(3):
    b.tube(
        "Scarf",
        lambda t: V(
            (
                0.113 * sin(tau * t),
                -0.016 - 0.122 * cos(tau * t),
                1.422 + 0.019 * i - 0.037 * cos(tau * t) + 0.014 * sin(13 * t + i),
            )
        ),
        lambda t: 0.019,
        rust if i == 1 else umber,
        43,
    )
b.bone = "Cravat"
for s in (-1, 1):
    cloth(
        "Cravat",
        lambda u, v: V(
            (
                s * (0.011 + 0.041 * u + 0.018 * sin(6 * v)),
                -0.162 - 0.074 * v + 0.009 * sin(u * 14 + v),
                1.412 - 0.218 * v + 0.046 * v * s,
            )
        ),
        14,
        23,
        front,
        lambda u, v: (306 + 7 * u, 137 + 42 * v),
    )
b.bone = "Root"
for i in range(3):
    band(
        "Belt",
        V((0, 0, 1.078 + 0.019 * i)),
        0.239,
        0.202,
        0.012,
        leather if i % 2 else umber,
        Q(Y, 0.137),
    )
for s in (-1, 1):
    b.bone = "Satchel" if s < 0 else "Oil"
    p = V((s * 0.191, -0.198, 0.921 + 0.046 * s))
    q = Q(Z, 0.667 * s)
    profile(
        "Pouch",
        p,
        [
            (-0.096, 0, 0, 0),
            (-0.092, 0.077, 0.051, 0),
            (-0.052, 0.095, 0.059, 0),
            (0.061, 0.094, 0.054, 0),
            (0.089, 0.078, 0.042, 0),
            (0.092, 0, 0, 0),
        ],
        front,
        lambda u, v: (287 + 16 * sin(tau * u), 296 - 27 * v),
        30,
        q,
    )
    cloth(
        "Flap",
        lambda u, v: p
        + q
        @ V(
            (
                0.155 * (u - 0.5),
                -0.064 + 0.031 * v**5 + 0.019 * (2 * u - 1) ** 2,
                0.076 * v + 0.019 * abs(u - 0.5),
            )
        ),
        17,
        11,
        back,
        lambda u, v: (232 + 26 * u, 299 - 31 * v),
    )
    line(p + q @ V((0, -0.067, 0.054)), p + q @ V((0, -0.067, -0.063)), 0.013, leather)
    band(
        "Purse ring",
        p + q @ V((0, -0.078, 0)),
        0.016,
        0.019,
        0.003,
        brass,
        q @ Q(X, pi / 2),
    )
    line(p + Z * 0.071, points[b.bone], 0.018, umber)
b.bone = "Spine"
for i in range(4):
    b.tube(
        "Strap",
        lambda t: V(
            (
                -0.173 + 0.279 * t + 0.012 * i,
                -0.205 - 0.035 * sin(pi * t) + 0.191 * t**6,
                1.038 + 0.433 * t,
            )
        ),
        lambda t: 0.008,
        umber if i in (1, 2) else leather,
    )
    b.tube(
        "Reverse strap",
        lambda t: V(
            (
                -0.176 + 0.28 * t + 0.012 * i,
                0.171 + 0.069 * sin(t * pi) - 0.173 * t**9,
                1.037 + 0.437 * t,
            )
        ),
        lambda t: 0.008,
        umber if i in (1, 2) else leather,
    )
band(
    "Slide",
    V((0.011, -0.243, 1.281)),
    0.031,
    0.026,
    0.004,
    brass,
    Q(X, pi / 2) @ Q(Z, 0.632),
)
# Puffed fell seams with rolled, scalloped cuffs. Skin meets each palm
# under the fold of the thumb so the knuckles can flex independently.
for s in (-1, 1):
    k = f".{s}"
    b.bone = "Arm" + k
    a = points[b.bone]
    c = points["Forearm" + k]
    q = Z.rotation_difference((c - a).normalized())

    def sleeve(u, v):
        angle = tau * u
        r = (
            0.083
            + 0.028 * sin(v * 2.367)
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
        lambda u, v: (235 + 12 * sin(7 * u), 179 + 51 * v),
    )

    def yoke(u, v):
        t = (v - 0.5) * pi
        r = 0.081 + 0.009 * sin(29 * u + 8 * v)
        return a + V(
            (r * sin(tau * u) * cos(t), -r * cos(tau * u) * cos(t), 0.071 * sin(t))
        )

    cloth(
        "Patterned yoke",
        yoke,
        32,
        15,
        back,
        lambda u, v: (279 + 13 * cos(u * 6), 178 - 53 * v),
    )
    b.tube("Yoke seam", lambda t: yoke(t, 0.636), lambda t: 0.0029, leather, 41)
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
            (0.149, 0.052, 0.043, 0),
            (l - 0.05, 0.032, 0.032, 0),
            (l, 0.037, 0.038, 0),
        ],
        front,
        lambda u, v: (225 + 4 * sin(6 * u), 222 - 14 * v),
        turn=q,
    )

    def cuff(u, v):
        a = u * tau
        r = (
            0.062
            + 0.008 * cos(11 * a + 6 * v)
            + 0.023 * sin(v * pi)
            + 0.008 * sin(8 * a - 17 * v)
        )
        return c + q @ V(
            (r * sin(a), -r * cos(a), -0.06 + 0.246 * v + 0.023 * sin(4 * a + v))
        )

    cloth(
        "Gathered cuff",
        cuff,
        52,
        24,
        front,
        lambda u, v: (233 + 9 * cos(6 * u), 218 + 22 * v),
    )
    b.tube("Linen hem", lambda t: cuff(t, 1), lambda t: 0.007, hemp, 52)
    b.bone = "Hand" + k
    globe("Palm", wrist, (0.046, 0.043, 0.048), flesh, 22)

    for j in range(4):

        def finger(t):
            return wrist + V(
                (
                    -s * (0.011 + 0.052 * sin(1.889 * t)),
                    0.004 - 0.048 * sin(pi * t) + 0.013 * t,
                    0.032 - 0.021 * j + 0.004 * cos(5 * t) - 0.009 * t,
                )
            )

        b.tube("Curl", finger, lambda t: 0.011 - 0.003 * t, flesh, 18)
        globe("Knuckle", finger(0.33), (0.013, 0.014, 0.013), flesh, 12)
        globe("Nail", finger(0.905) + X * (-s * 0.006), (0.004, 0.008, 0.005), hemp, 10)
    b.bone = "Hand" + k
    b.tube(
        "Thumb",
        lambda t: wrist
        + V(
            (
                -s * (0.012 + 0.041 * t),
                0.019 - 0.05 * t * t,
                0.025 + 0.036 * sin(pi * t) - 0.007 * t,
            )
        ),
        lambda t: 0.019 - 0.006 * t,
        flesh,
        17,
    )
b.bone = "Spine"
for j in range(3):

    def cowl(u, v):
        a = tau * u
        w = 0.133 + 0.021 * j + 0.009 * sin(11 * a + 0.941 * j) - 0.029 * v
        return V(
            (
                w * sin(a),
                -0.021 - 0.97 * w * cos(a),
                1.411 + 0.074 * v - 0.021 * j + 0.026 * cos(a * 3 + j),
            )
        )

    cloth(
        "Tucked scarf",
        cowl,
        48,
        11,
        front,
        lambda u, v: (303 + 9 * sin(6 * u), 142 - 23 * v),
    )
    b.tube("Scarf trim", lambda t: cowl(t, 0.886), lambda t: 0.005, leather, 55)
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/pol_dew/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)
turn = Q(Z, 0.201) @ Q(X, -0.093) @ Q(Y, -0.054)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 2.206
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured tender")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Pol", mesh)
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
    return (a.x * 627 * (1 - v) + (316 + 5 * u) * v, a.y * 627 * (1 - v) + 46 * v)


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
    lambda u, v: (316 + 4 * sin(6 * u), 69 - 11 * v),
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
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (318 + 5 * sin(4 * u), 67 + 5 * v)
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
# the tilted hat. Round the upper lid to follow each measured orbit.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.0067 if i in (33, 133) else 0.0079))
b.eyes(mesh, gaze=0.526, opening=0.00404)
for mat in bpy.data.materials:
    if mat.name.startswith("Warm sclera"):
        mat.diffuse_color = (0.374, 0.294, 0.224, 1)
chestnut = material("Chestnut", (0.026, 0.015, 0.012))
copper = material("Copper", (0.072, 0.039, 0.03))
for s in (-1, 1):
    a, c = (33, 133) if s < 0 else (362, 263)

    def arch(t):
        return vs[a].lerp(vs[c], t) + turn @ V(
            (
                0,
                -0.007 - 0.005 * sin(pi * t),
                0.014 + 0.006 * sin(pi * t) + 0.004 * s * (0.5 - t),
            )
        )

    b.tube("Brow", arch, lambda t: 0.001 + 0.0029 * sin(pi * t), chestnut, 17)
    for i in range(22):
        p = arch(i / 22)
        line(
            p,
            p + V((0.0026 * s, -0.001, 0.0036)),
            0.00068,
            copper if i % 5 == 0 else chestnut,
        )
for i in range(64):
    a = 1.036 + 4.244 * i / 63
    length = rng.uniform(0.147, 0.227)
    r = rng.uniform(0.086, 0.11)

    def curl(t):
        k = a + 0.092 * cos(19 * t + i) + 0.112 * sin(11 * t + 0.693 * i)
        return local(
            (r + 0.012 * sin(16 * t + i)) * sin(k),
            -r * cos(k) + 0.056 * t,
            0.071 - length * t + 0.007 * sin(17 * t + i),
        )

    b.tube(
        "Wet lock",
        curl,
        lambda t: 0.0053 * (1 - t * t) + 0.0004,
        chestnut if i % 4 else copper,
        25,
    )
# The measured moustache breaks in the centre, with shorter growth on the
# upper lip and the dark beard fading out above the jaw line.
for s in (-1, 1):
    for i in range(13):
        c = vs[61 if s < 0 else 291]
        b.tube(
            "Whisker",
            lambda t: vs[13].lerp(c, t)
            + turn
            @ V((0.003 * s, -0.006 + 0.00038 * i, 0.006 + 0.00062 * i - 0.014 * t**3)),
            lambda t: 0.0017 * (1 - 0.581 * t),
            chestnut if i % 4 else copper,
            11,
        )
for tri in faces:
    p = sum((vs[i] for i in tri), V()) / 3
    x, y, z = turn.inverted() @ (p - pivot)
    if (z < -0.075 or (z < -0.015 and abs(x) > 0.056)) and y < -0.046:
        h = rng.uniform(0.007, 0.016)
        b.tube(
            "Stubble",
            lambda t: p + turn @ V((-0.003 * t, -0.0006 * sin(pi * t), -h * 0.53 * t)),
            lambda t: 0.0023 * (1 - t * t) + 0.0001,
            chestnut if rng.random() < 0.66 else copper,
            6,
        )
for i in range(28):
    j = i * 2.3999
    p = vs[152] + turn @ V((0.018 * cos(j), -0.003 + 0.007 * sin(j), 0.009))
    b.tube(
        "Goatee",
        lambda t: p
        + turn @ V((0.004 * sin(t * 6 + j), -0.003 * sin(pi * t), -0.027 * t)),
        lambda t: 0.003 * (1 - t * t),
        copper if i % 4 else chestnut,
        12,
    )
# Salt-stained oilskin hat, soft dent at the top, heavy runoff on the
# lower edge. The left corner flexes independently when he swings.
hat = local(0, 0.011, 0.081)
angle = Q(Y, -0.268) @ Q(X, -0.137)


def brim(u, v):
    a = tau * u
    w = 0.101 + 0.131 * v + 0.017 * cos(4 * a + 0.271) * v
    return hat + angle @ V(
        (
            w * sin(a),
            -0.946 * w * cos(a),
            0.008 - 0.034 * v + 0.023 * cos(3 * a) * v + 0.007 * cos(17 * a) * v**3,
        )
    )


obj = cloth(
    "Rain brim", brim, 93, 22, wax, lambda u, v: (309 + 36 * sin(6 * u), 60 - 19 * v)
)
g = obj.vertex_groups.new(name="Brim")
for vert in obj.data.vertices:
    w = max(0, min(1, (-vert.co.x - 0.131) * 9))
    g.add([vert.index], w, "REPLACE")
    obj.vertex_groups["Head"].add([vert.index], 1 - w, "REPLACE")


def hat_top(u, v):
    a = tau * u
    w = (0.124 - 0.031 * v + 0.009 * cos(5 * a + 6 * v) + 0.004 * cos(11 * a)) * min(
        1, 4 * (1 - v)
    )
    return hat + angle @ V(
        (
            w * sin(a),
            -0.97 * w * cos(a),
            -0.017 + 0.139 * v + 0.012 * cos(4 * a) * v - 0.046 * max(0, 4 * v - 3),
        )
    )


cloth(
    "Oilskin crown",
    hat_top,
    54,
    21,
    wax,
    lambda u, v: (329 + 17 * sin(6 * u), 44 - 24 * v),
)
for j in range(3):
    b.tube(
        "Cord",
        lambda t: hat_top(t, 0.126 + 0.058 * j),
        lambda t: 0.006,
        umber if j != 1 else leather,
        63,
    )
for j in range(5):
    p = hat_top(0.112 + 0.017 * j, 0.233)
    globe("Eyelet", p, (0.005, 0.005, 0.005), brass, 9)
b.bone = "Brim"
for j in range(8):
    p = brim(0.644 + 0.019 * j, 1)
    length = rng.uniform(0.018, 0.069)
    b.tube(
        "Fraying",
        lambda t: p + V((0.003 * sin(5 * t), 0.006 * t, -length * t)),
        lambda t: 0.0021 * (1 - 0.7 * t),
        pitch,
        9,
    )
# Ferryman's measuring pole. Quarters and half marks are cut into the
# knotty bark just above the iron foot.
b.bone = "Implement"
grip = points["Hand.-1"] + V((0.033, -0.009, 0.004))
ferrule = points["Ferrule"]


def cane(t):
    return (
        ferrule.lerp(grip, t * 1.319)
        + X * (0.008 * sin(13 * t))
        + 0.004 * Y * cos(7 * t)
    )


def branch(u, v):
    a = tau * u
    r = 0.016 + 0.002 * sin(15 * v) + 0.002 * cos(7 * a + 7 * v)
    return cane(v) + V((r * sin(a), -r * cos(a), 0))


cloth(
    "Punt pole",
    branch,
    21,
    63,
    front,
    lambda u, v: (225 + 2 * sin(6 * u), 235 - 111 * v),
)
for i in range(9):
    p = cane(0.087 + 0.075 * i)
    band("Gauge", p, 0.016, 0.016, 0.003, brass if i % 3 == 0 else leather)
for j in range(7):
    a = 2.399 * j
    globe(
        "Knot",
        cane(0.121 + 0.131 * j) + V((0.015 * sin(a), 0.015 * cos(a), 0.004)),
        (0.007, 0.007, 0.014),
        umber,
        10,
    )
spin("Top", cane(1), [(-0.011, 0.018), (0.004, 0.016), (0.006, 0)], hemp, 13)
spin(
    "Steel foot",
    ferrule,
    [(0, 0), (0, 0.021), (0.071, 0.019), (0.073, 0.024), (0.082, 0.024)],
    iron,
    16,
)
# Cage and bail meet at a swivel. A blown glass globe, copper ribs, dry
# leaves and a double flame form the cattail silhouette.
b.bone = "Bail"
top = points["Cage"]
for j in range(2):
    b.tube(
        "Bail",
        lambda t: top
        + V((0.068 * sin(tau * t), 0.005 * j, 0.084 - 0.087 * cos(tau * t))),
        lambda t: 0.0055,
        bronze if j == 0 else iron,
        32,
    )
b.bone = "Cage"
band("Swivel", top, 0.021, 0.024, 0.005, brass, Q(Y, pi / 2))
spin(
    "Cap",
    top,
    [
        (-0.094, 0),
        (-0.093, 0.078),
        (-0.077, 0.078),
        (-0.056, 0.061),
        (-0.039, 0.029),
        (-0.019, 0.014),
        (-0.017, 0),
    ],
    bronze,
    31,
)
spin(
    "Base",
    top,
    [
        (-0.439, 0),
        (-0.427, 0.036),
        (-0.398, 0.063),
        (-0.392, 0.067),
        (-0.376, 0.067),
        (-0.374, 0),
    ],
    bronze,
    31,
)
for h, r in [(-0.398, 0.066), (-0.379, 0.069), (-0.094, 0.079), (-0.076, 0.079)]:
    band("Collar", top + Z * h, r, r, 0.005, brass if h in (-0.379, -0.094) else iron)
for i in range(14):
    a = tau * i / 14

    def rib(t):
        r = 0.063 + 0.044 * sin(pi * t) + 0.013 * t
        return top + V((r * sin(a), r * cos(a), -0.389 + 0.303 * t))

    b.tube("Cage rib", rib, lambda t: 0.0048, bronze if i % 2 else iron, 25)
    globe("Rivet", rib(0.041), (0.006, 0.006, 0.006), brass, 10)


def luminous(name, colour, amount, opacity=1):
    o = material(name, colour)
    o.use_nodes = True
    shader = o.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Emission Color"].default_value = (*colour, 1)
    shader.inputs["Emission Strength"].default_value = amount
    if opacity < 1:
        shader.inputs["Alpha"].default_value = opacity
        o.surface_render_method = "BLENDED"
        o.use_backface_culling = True
    return o


amber = luminous("Smoked glass", (0.972, 0.263, 0.019), 0.816, 0.364)
light = luminous("Lamp wick", (1, 0.471, 0.084), 3.8)
gold = luminous("Reed sparks", (1, 0.151, 0.011), 2.114)
smoke = luminous("Cold glass", (0.136, 0.119, 0.082), 0, 0.129)
spin(
    "Unlit globe",
    top,
    [
        (-0.369, 0.054),
        (-0.334, 0.067),
        (-0.252, 0.087),
        (-0.191, 0.086),
        (-0.137, 0.072),
        (-0.085, 0.055),
    ],
    smoke,
    37,
)
b.bone = "Glow"
spin(
    "Chimney",
    top,
    [
        (-0.369, 0.051),
        (-0.334, 0.064),
        (-0.252, 0.084),
        (-0.191, 0.083),
        (-0.137, 0.069),
        (-0.085, 0.052),
    ],
    amber,
    37,
)
b.bone = "Cage"
spin(
    "Oil well",
    top,
    [(-0.386, 0.043), (-0.356, 0.042), (-0.349, 0.015), (-0.334, 0.01), (-0.331, 0)],
    brass,
    21,
)
b.bone = "Grass"
for i in range(3):

    def grass(u, v):
        return top + V(
            (
                0.066 + 0.131 * v + 0.009 * sin(7 * v),
                0.037 * (i - 1) * v + 0.012 * (2 * u - 1) * sin(pi * v),
                -0.389
                + 0.266 * v
                + 0.113 * sin(v * 1.71)
                + 0.044 * i * v
                - 0.011 * abs(u - 0.5),
            )
        )

    cloth("Reed", grass, 7, 26, front, lambda u, v: (479 + 3 * u, 211 - 53 * v))
    b.tube(
        "Leaf vein", lambda t: grass(0.5, t), lambda t: 0.003 * (1 - t * t), hemp, 21
    )
b.bone = "Flame"
spin(
    "Light",
    top,
    [(-0.346, 0), (-0.339, 0.022), (-0.309, 0.035), (-0.286, 0.026), (-0.227, 0)],
    light,
    21,
)
for i in range(4):
    a = tau * i / 4
    b.tube(
        "Flame",
        lambda t: top
        + V((0.019 * cos(a + 3 * t), 0.018 * sin(a + t * 3), -0.333 + 0.114 * t)),
        lambda t: 0.011 * sin(pi * t),
        gold,
        18,
    )
for i in range(7):
    b.bone = f"Wisp.{i}"
    p = points[b.bone]
    globe("Wick", p, (0.02, 0.021, 0.029), light, 13)
    for s in (-1, 1):
        b.tube(
            "Light wake",
            lambda t: p
            + V((0.017 * s * sin(pi * t), 0.101 * t, 0.024 * cos(4 * t + i))),
            lambda t: 0.011 * (1 - t * t),
            gold,
            15,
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


counts = dict(Idle=100, Move=38, Attack=60, Hit=19, Victory=70, Yield=54)
launch = {}


def pose(name, t, p, key, beat):
    rest = sin(p) if name == "Idle" else 0
    search = beat("Idle", 0.096, 0.304, 0.411, 0.68)
    shade = beat("Idle", 0.479, 0.699, 0.765, 0.983)
    step = sin(p) if name == "Move" else 0

    def sweep(a, b, c, d):
        return beat("Attack", a / 60, b / 60, c / 60, d / 60)

    lift = sweep(0, 13, 17, 27)
    pull = sweep(6, 19, 22, 30)
    cast = sweep(19, 30, 33, 46)
    lag = sweep(25, 34, 37, 51)
    settle = sweep(36, 46, 51, 60)
    hit = beat("Hit", 0, 0.147, 0.214, 0.579)
    flinch = beat("Hit", 0.146, 0.421, 0.493, 1)
    signal = beat("Victory", 0.079, 0.366, 0.516, 0.803)
    dark = beat("Victory", 0.414, 0.613)
    turn = beat("Victory", 0.664, 0.971)
    retreat = beat("Yield", 0.06, 0.287, 0.441, 0.723)
    crouch = beat("Yield", 0.226, 0.753)
    lower = beat("Yield", 0.427, 0.924)
    shift = V(
        (
            0.032 * step
            + 0.067 * pull
            - 0.083 * cast
            + 0.049 * hit
            + 0.048 * signal
            - 0.069 * crouch,
            0.05 * pull - 0.091 * cast + 0.069 * hit + 0.042 * retreat - 0.045 * lower,
            0.004 * rest
            - 0.031 * step**2
            - 0.053 * pull
            - 0.059 * cast
            - 0.041 * settle
            - 0.063 * flinch
            - 0.029 * turn
            - 0.159 * crouch,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.023 * rest
        - 0.064 * search
        + 0.067 * shade
        + 0.036 * step**2
        - 0.117 * pull
        + 0.212 * cast
        + 0.076 * lag
        + 0.077 * settle
        - 0.248 * hit
        + 0.176 * flinch
        - 0.134 * signal
        + 0.057 * turn
        + 0.311 * crouch
    )
    twist = (
        0.22 * search
        - 0.17 * shade
        - 0.119 * step
        + 0.334 * pull
        - 0.394 * cast
        - 0.151 * lag
        + 0.141 * settle
        - 0.241 * hit
        + 0.171 * signal
        - 0.319 * turn
        + 0.29 * retreat
        - 0.16 * lower
    )
    spine = (
        Q(X, lean)
        @ Q(Z, twist)
        @ Q(
            Y,
            0.046 * step
            - 0.123 * lift
            + 0.166 * cast
            - 0.173 * hit
            + 0.112 * signal
            - 0.171 * lower,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.247 * search
            - 0.436 * shade
            + 0.137 * step
            - 0.312 * pull
            + 0.273 * cast
            + 0.221 * lag
            - 0.313 * settle
            + 0.211 * hit
            + 0.214 * signal
            - 0.414 * turn
            + 0.224 * retreat
            - 0.362 * lower,
        )
        @ Q(
            X,
            0.044 * rest
            - 0.151 * search
            + 0.218 * shade
            - 0.114 * lift
            + 0.281 * pull
            - 0.151 * cast
            + 0.213 * settle
            - 0.189 * hit
            + 0.211 * flinch
            - 0.256 * signal
            + 0.143 * dark
            + 0.292 * lower,
        )
        @ Q(
            Y,
            0.117 * shade
            - 0.126 * pull
            + 0.123 * lag
            - 0.151 * flinch
            - 0.128 * signal
            + 0.143 * crouch,
        ),
    )
    key(
        "Brim",
        Q(
            Y,
            0.043 * step
            + 0.079 * search
            - 0.083 * pull
            + 0.112 * cast
            - 0.154 * hit
            + 0.114 * turn
            - 0.117 * lower,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            0.131 * step
            - 0.13 * pull
            + 0.199 * cast
            - 0.141 * settle
            + 0.147 * hit
            - 0.123 * turn
            - 0.166 * crouch,
        ),
    )
    key(
        "Oil",
        Q(
            Y,
            0.077 * rest
            + 0.139 * step
            - 0.147 * lift
            - 0.176 * cast
            + 0.219 * lag
            + 0.219 * hit
            - 0.181 * retreat,
        ),
    )
    key(
        "Cravat",
        Q(
            Y,
            0.091 * step
            - 0.143 * search
            + 0.161 * pull
            - 0.258 * cast
            + 0.217 * settle
            - 0.239 * hit
            + 0.139 * signal
            - 0.226 * crouch,
        ),
    )
    for s in (-1, 1):
        k = f".{s}"
        chain = [n + k for n in ("Thigh", "Shin", "Foot")]
        goal = (
            points[chain[-1]]
            - shift
            + Y * (s * 0.141 * step)
            + Z * (0.085 * max(0, s * cos(p)) ** 2 if name == "Move" else 0)
        )
        reach(key, chain, goal, V((0.24 * s, -1, 0)), Q())
        key(
            "Apron" + k,
            Q(
                X,
                -s * 0.164 * step
                + 0.075 * lift
                - 0.141 * cast
                + 0.116 * hit
                - 0.142 * crouch,
            )
            @ Q(
                Y, -s * (0.064 * pull + 0.093 * cast + 0.044 * signal + 0.143 * crouch)
            ),
            Z * (0.046 * cast + 0.104 * crouch),
        )
    # The pole stays planted while the light moves. Step it with the
    # opposite boot and allow a separate plant on the signal.
    pole = Q(
        Y,
        0.057 * rest
        + 0.121 * search
        + 0.156 * lift
        + 0.117 * cast
        + 0.254 * hit
        + 0.118 * signal
        + 0.291 * crouch,
    ) @ Q(
        X,
        -0.083 * step
        - 0.044 * rest
        + 0.173 * pull
        - 0.134 * cast
        - 0.188 * flinch
        - 0.227 * lower,
    )
    heel = points["Ferrule"] + V(
        (
            -0.111 * pull - 0.117 * cast - 0.106 * hit - 0.167 * crouch,
            -0.109 * step - 0.086 * pull - 0.094 * cast - 0.273 * lower,
            0.103 * step**2 + 0.069 * lift + 0.049 * hit,
        )
    )
    left = heel + pole @ (points["Hand.-1"] - points["Ferrule"])
    palm = points["Spine"] + spine.inverted() @ (left - shift - points["Spine"])
    reach(
        key,
        ["Arm.-1", "Forearm.-1", "Hand.-1"],
        palm,
        V((-0.924, 0.116, -0.843)),
        spine.inverted() @ pole,
    )
    key("Implement")
    key("Ferrule")
    hand = points["Hand.1"] + V(
        (
            0.024 * rest - 0.032 * step + 0.068 * search,
            -0.039 * rest + 0.126 * step - 0.061 * search,
            0.036 * rest - 0.137 * step**2 + 0.143 * search,
        )
    )
    for weight, target in [
        (shade, (0.218, -0.448, 1.524)),
        (lift, (0.619, -0.183, 1.713)),
        (pull, (0.597, 0.199, 1.328)),
        (cast, (0.282, -0.584, 1.481)),
        (lag, (0.088, -0.506, 1.653)),
        (settle, (0.383, -0.419, 1.393)),
        (hit, (0.592, 0.124, 1.579)),
        (flinch, (0.414, -0.207, 1.154)),
        (signal, (0.448, -0.239, 1.852)),
        (dark, (0.337, -0.433, 1.431)),
        (retreat, (0.366, -0.246, 1.315)),
        (lower, (0.409, -0.239, 1.024)),
    ]:
        hand = hand.lerp(V(target), weight)
    wrist = Q(
        Z,
        0.071 * rest
        - 0.31 * step
        + 0.278 * pull
        - 0.276 * cast
        + 0.364 * signal
        - 0.184 * lower,
    ) @ Q(
        X,
        0.079 * step
        - 0.174 * lift
        + 0.195 * pull
        - 0.213 * cast
        + 0.169 * lag
        - 0.176 * hit
        + 0.158 * signal,
    )
    reach(
        key,
        ["Arm.1", "Forearm.1", "Hand.1"],
        hand,
        V((0.859, 0.163, -1)),
        spine.inverted() @ wrist,
    )
    key("Bail")
    sway = Q(
        X,
        -0.092 * rest
        + 0.283 * step
        - 0.118 * shade
        + 0.303 * lift
        + 0.258 * pull
        - 0.733 * cast
        - 0.263 * lag
        + 0.444 * settle
        + 0.36 * hit
        - 0.273 * flinch
        + 0.171 * signal
        - 0.23 * dark
        - 0.162 * crouch,
    ) @ Q(
        Y,
        0.061 * rest
        + 0.145 * search
        - 0.144 * pull
        + 0.287 * lag
        - 0.217 * settle
        - 0.232 * hit
        + 0.181 * turn,
    )
    key("Cage", wrist.inverted() @ sway)
    key(
        "Grass",
        Q(
            Y,
            0.112 * rest
            + 0.141 * step
            - 0.136 * lift
            + 0.312 * cast
            - 0.277 * lag
            + 0.179 * settle
            + 0.184 * hit
            - 0.213 * turn,
        ),
    )
    key("Flame", Q(Y, 0.131 * sin(5 * p) + 0.271 * pull - 0.426 * cast + 0.319 * hit))
    ctrl = rig.pose.bones["Flame"]
    ctrl.scale = V((1, 1 + 0.217 * sin(p * 7) + 0.284 * lift + 0.227 * cast, 1)) * max(
        0.0001, 1 - dark - 0.812 * lower
    )
    frame = round(counts[name] * t)
    ctrl.keyframe_insert("scale", frame=frame)
    key("Glow")
    ctrl = rig.pose.bones["Glow"]
    ctrl.scale = V((1, 1, 1)) * max(0.0001, 1 - dark - 0.627 * lower)
    ctrl.keyframe_insert("scale", frame=frame)
    # Release seven lights from the moving burner. Freeze the release
    # point for each so the light never reverses with the recoiling hand.
    center = (
        points["Spine"]
        + spine @ (hand - points["Spine"])
        + shift
        + wrist @ (points["Cage"] - points["Hand.1"])
        + sway @ V((0, 0, -0.293))
    )
    for i in range(7):
        k = f"Wisp.{i}"
        start = 28 + i % 4
        if name == "Attack" and frame == start:
            launch[i] = center.copy()
        pos = launch.get(i, center)
        u = max(0, min(1, (frame - start) / (36 - start)))
        goal = V(
            (
                0.336 * sin(i * 2.243),
                -1.641 - 0.101 * sin(7 * i),
                1.183 + 0.257 * sin(i * 2.827),
            )
        )
        pos = pos.lerp(goal, u) + Z * (0.769 * u * (1 - u))
        if frame > 36:
            pos += V((0.027 * sin(i), -0.057, -0.033)) * (frame - 36)
        active = sweep(start - 1, start, 46, 48)
        visible = sweep(start, start + 2, 39 + i % 3, 45)
        key(k, Q(Y, i * visible), active * (pos - points[k] - shift))
        ctrl = rig.pose.bones[k]
        ctrl.scale = V((1, 1, 1)) * max(0.0001, visible)
        ctrl.keyframe_insert("scale", frame=frame)


bake(rig, counts.values(), pose)
