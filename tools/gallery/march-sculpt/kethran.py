"""Kethran. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the wheel, yoke and riders independently.
"""

from pathlib import Path
import bpy, sys, random
from math import pi, tau, cos, sin, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new(
    "Kethran", bpy.data.armatures.new("Master of the Passing Cart")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("The cart", bpy.data.meshes.new("Kethran"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1501)
rand = rng.uniform
panel = paint(
    "Kethran's register",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/kethran.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.92
shader.inputs["Specular IOR Level"].default_value = 0.148


def enamel(name, color, metal=0, rough=0.58, light=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if light:
        m.use_nodes = True
        s = m.node_tree.nodes["Principled BSDF"]
        s.inputs["Base Color"].default_value = (*color, 1)
        s.inputs["Emission Color"].default_value = (*color, 1)
        s.inputs["Emission Strength"].default_value = light
    return m


coal = enamel("Burnished black", (0.082, 0.057, 0.041), 0.68, 0.42)
iron = enamel("Pitted iron", (0.083, 0.064, 0.052), 0.59, 0.45)
gold = enamel("Bell metal", (0.427, 0.225, 0.087), 0.72, 0.4)
brass = enamel("Antique brass", (0.211, 0.096, 0.038), 0.62, 0.53)
S = 535


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1154 - y) / S))


def blend(a, b, t):
    return a * (1 - t) + b * t


def peak(t, mid, width):
    return exp(-(((t - mid) / width) ** 2))


def grid(name, fn, n, m, mat, uvfn=None):
    obj = b.grid(name, lambda u, v: world(fn(u, v)), n, m, mat)
    if uvfn:

        def texture(i):
            u = (i % (n + 1)) / n
            v = (i // (n + 1)) / m
            x, y = uvfn(u, v)
            return x / 800, 1 - y / 1200

        uv(obj, texture)
    return obj


def orb(p, rx, ry, rd, mat, n=10):
    x, y, z = p
    grid(
        "Drop",
        lambda u, v: (
            x + rx * cos(tau * u) * sin(pi * v),
            y - ry * cos(pi * v),
            z - rd * sin(tau * u) * sin(pi * v),
        ),
        n,
        max(4, n // 2),
        mat,
    )


def curve(points):
    pts = list(map(V, points))

    def at(t):
        f = max(0, min(0.999999, t)) * (len(pts) - 1)
        i = int(f)
        u = f - i
        a, c, d, e = (
            pts[max(i - 1, 0)],
            pts[i],
            pts[i + 1],
            pts[min(i + 2, len(pts) - 1)],
        )
        return c + 0.5 * u * (
            (d - a) + u * (2 * a - 5 * c + 4 * d - e + u * (-a + 3 * c - 3 * d + e))
        )

    return at


def line(fn, r, mat, n=16, m=6):
    if not callable(fn):
        fn = curve(fn)
    if m <= 6:
        n = max(3, round(n * 0.86))
        m = max(4, m - 1)
    if not callable(r):
        start, end = r if isinstance(r, tuple) else (r, r)
        r = lambda t: blend(start, end, t)
    frame = []
    for i in range(n + 1):
        t = i / n
        d = (V(fn(min(1, t + 0.0001))) - V(fn(max(0, t - 0.0001)))).normalized()
        u = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ u
        frame.append((u, u.cross(d)))
        prev = d

    def section(t, v):
        u, w = frame[round(t * n)]
        return V(fn(t)) + r(t) * (u * cos(tau * v) + w * sin(tau * v))

    return grid("Thread", section, n, m, mat)


def rows(data, v):
    f = v * (len(data) - 1)
    i = min(int(f), len(data) - 2)
    return [blend(x, y, f - i) for x, y in zip(data[i], data[i + 1])]


def profile(name, data, mat, uvfn=None, n=36, modify=None):
    def fn(t, v):
        x, y, d, rx, rd = rows(data, v)
        a = tau * t
        if modify:
            return modify(a, v, x, y, d, rx, rd)
        return (x + rx * sin(a), y, d + rd * cos(a))

    return grid(name, fn, n, len(data) - 1, mat, uvfn)


bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, p, parent=None, end=None):
    bone = bones.new(name)
    bone.head = world(p)
    bone.tail = world(end) if end is not None else bone.head + Z * 0.088
    if parent:
        bone.parent = bones[parent]


ivory = enamel("Bone comb", (0.417, 0.331, 0.261), 0.02, 0.47)
dentin = enamel("Twisted hemp", (0.246, 0.153, 0.097))
velvet = enamel("Velvet fold", (0.009, 0.007, 0.009))
nail = enamel("Jet", (0.019, 0.012, 0.016), 0.24, 0.369)


def baton(fn, r, tex, n=24, m=14):
    # Swept oval with continuous material around the whole limb.
    frame = []
    for i in range(n + 1):
        t = i / n
        d = (fn(min(1, t + 0.0001)) - fn(max(0, t - 0.0001))).normalized()
        u = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ u
        frame.append((u, u.cross(d)))
        prev = d

    def point(t, v):
        u, w = frame[round(t * n)]
        return fn(t) + r(t, v) * (u * cos(tau * v) + w * sin(tau * v))

    grid("Coursing folds", point, n, m, panel, tex)
    return point


D = V((0, 1, 0))
root = (397, 589, -29)
cage = (403, 436, 23)
neck = (422, 297, 142)
yoke = (400, 166, -44)
wheel = (132, 887, 103)
arms = {
    -1: ((238, 317, 7), (145, 458, 78), (108, 578, 148)),
    1: ((601, 322, 6), (637, 501, 28), (665, 681, 71)),
}
legs = {
    -1: ((341, 625, 16), (349, 852, 148), (383, 1063, 93)),
    1: ((481, 626, -82), (503, 841, -92), (493, 1058, -184)),
}
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (423, 392, 285), "Head")
joint("Beard", (413, 412, 271), "Jaw")
joint("Yoke", yoke, "Spine")
joint("Wheel", wheel)
joint("Apron", root, "Root")
joint("Bell", (533, 531, 154), "Root")
joint("Shears", (339, 555, 181), "Root")
joint("Rag", (476, 582, 167), "Root")
for s in (-1, 1):
    k = "." + str(s)
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2])
    joint("Sleeve" + k, arms[s][1], "Arm" + k)
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
    joint("Pelt" + k, root, "Root")
riders = [
    (172, 68, 13, -0.69, 0.26),
    (310, 104, 38, 0.21, -0.34),
    (524, 60, 7, 0.54, 0.096),
    (662, 101, 18, 0.39, -0.31),
]
for i, (x, y, d, yaw, tilt) in enumerate(riders):
    joint(f"Rider.{i}", (x, 172, -79), "Yoke")
    joint(f"RiderHead.{i}", (x, y + 17, d - 13), f"Rider.{i}")
    joint(f"Leg.{i}", (x, 181, -71), "Yoke")
bpy.ops.object.mode_set(mode="OBJECT")
black = enamel("Stone counter", (0.007, 0.004, 0.004))
hair = enamel("Dirty beard", (0.045, 0.022, 0.011))
goldhair = enamel("Weathered strands", (0.156, 0.087, 0.049))
skin = enamel("Sun-browned", (0.198, 0.099, 0.047))
clot = enamel("Dark knuckle", (0.096, 0.036, 0.017))
tooth = enamel("Bone white", (0.341, 0.212, 0.118))
fire = enamel("Catchlight", (0.521, 0.218, 0.037), light=0.48)
soot = enamel("Black iron", (0.034, 0.027, 0.019), 0.72, 0.39)
red = enamel("Burnished rust", (0.142, 0.044, 0.008))
rope = enamel("Hemp", (0.196, 0.102, 0.039))
felt = enamel("Pelt", (0.076, 0.027, 0.004))
charcoal = enamel("Cured hide", (0.024, 0.013, 0.009))


def braid(p, w, h, r, m, n=31):
    x, y, z = p
    line(lambda t: V((x + w * cos(t * tau), y + h * sin(t * tau), z)), r, m, n, 7)


# The four drivers have different builds, profiles, gazes, horn
# curves and lengths of beard. Keep the hands pinned to the beam.
for i, (x, y, d, yaw, tilt) in enumerate(riders):
    b.bone = f"RiderHead.{i}"

    def orient(u, v, z):
        h = z * cos(tilt) + v * sin(tilt)
        return V(
            (
                x + u * cos(yaw) + h * sin(yaw),
                y + v * cos(tilt) - z * sin(tilt),
                d + h * cos(yaw) - u * sin(yaw),
            )
        )

    width = [0.88, 1, 0.951, 0.823][i]

    def mask(t, v):
        a = t * tau
        h, r, depth, z = rows(
            [
                (-31, 1, 2, -7),
                (-27, 14, 14, -5),
                (-19, 21, 22, -3),
                (-4, 23, 24, 0),
                (6, 21, 21, 2),
                (14, 19, 19, 3),
                (24, 15, 15, 7),
                (29, 8, 9, 9),
            ],
            v,
        )
        u = r * sin(a)
        f = (
            4.6 * peak(h, -6, 3)
            - 4.3 * peak(h, 0, 3) * peak(abs(u), 10, 6)
            + 4 * peak(abs(u), 15, 4) * peak(h, 4, 3)
        )
        return orient(u * width, h, z + (depth + f) * cos(a))

    grid(
        "Driver",
        mask,
        28,
        18,
        panel,
        lambda t, v: (416 + 17 * sin(t * tau), 281 + 45 * v),
    )
    line(
        [orient(0, -8, 21), orient(0, 7, 28 + 2 * i), orient(0, 10, 25)],
        (4.42, 2.71),
        skin,
        9,
    )
    for s in (-1, 1):
        p = orient(s * 9, 0, 22)
        orb(p, 4.97, 2.41, 2.83, black, 8)
        orb(orient(9 * s, -0.27, 24.4), 0.97, 0.69, 0.91, fire, 6)
        line(
            [orient(3 * s, -2, 24), orient(12 * s, -6, 23), orient(19 * s, -5, 14)],
            (2.4, 1.19),
            clot,
            9,
        )
        line(
            [orient(17 * s, 6, 6), orient(25 * s, 4, 4), orient(34 * s, -4, -4)],
            (6, 0.1),
            skin,
            9,
        )
        line([orient(21 * s, 6, 9), orient(28 * s, 3, 5)], (2.51, 0.23), clot, 6)
        # Spread, upturned, backward and sharply bent horns respectively.
        controls = [
            [(16, -19, 2), (29, -27, -5), (42, -26, -17), (49, -15, -26)],
            [(14, -17, 7), (25, -36, 1), (28, -54, 9), (17, -62, 21)],
            [(17, -16, -1), (33, -18, -7), (43, -27, -21), (39, -38, -22)],
            [(13, -19, 3), (22, -31, 1), (20, -48, 11), (11, -57, 8)],
        ][i]
        path = curve([orient(a * s, h, z) for a, h, z in controls])
        line(
            path, lambda t: (8 + 0.9 * cos(43 * t)) * (1 - t) ** 0.79 + 0.1, hair, 18, 8
        )
        for j in range(4):
            t = 0.126 + j * 0.147
            line(
                [path(t), path(t + 0.029)],
                (8.36 * (1 - t), 8.11 * (1 - t)),
                goldhair,
                5,
                7,
            )
    for j in range(8):
        p = orient(-9 + 2.52 * j, 13, 22)
        q = p + D * (8 if i in (0, 2) else 3.4)
        line([p, q], 1.87, black, 5, 4)
        if j not in (i + 1, 2 * i):
            orb(p + Z * 1.56, 1.26, 1.54, 1.48, tooth, 6)
    for j in range(16):
        u = rand(-16, 16)
        p = orient(u, 17 + rand(-4, 4), 20)
        q = orient(0.71 * u, rand(34, 49) + (9 if i == 0 else -2), 29 + rand(-5, 7))
        line(
            [p, p + D * 12 + X * 3 + Z * 7, q],
            (rand(3, 5), 0.16),
            goldhair if j % 5 == 3 else hair,
            9,
            4,
        )
    b.bone = f"Rider.{i}"
    shoulder = V((x, y + 39, d - 37))
    waist = V((x, 176, -78))
    chest = curve([V((x, y + 11, d - 13)), shoulder, waist])
    baton(
        chest,
        lambda t, v: 11 + 21 * sin(pi * t) + 3 * cos(5 * tau * v + 4 * t),
        lambda t, v: (184 + 15 * sin(tau * v), 76 + 43 * t),
        17,
        14,
    )
    for s in (-1, 1):
        a = shoulder + X * s * 42 - D * 6
        e = a + X * s * (18 + 3 * i) + D * (29 + 8 * cos(i * 4)) + Z * 24
        w = V((x + s * (42 + 8 * i), 158 + 0.00047 * (x + 54 * s - 400) ** 2, -13))
        path = curve([shoulder, a, e, w])
        baton(
            path,
            lambda t, v: 18 - 9 * t + 2 * cos(9 * t) + 1.41 * sin(v * 4 * tau),
            lambda t, v: (216 + 9 * sin(tau * v), 94 + 26 * t),
            21,
            11,
        )
        for j in range(3):
            line(lambda t: path(0.369 + 0.19 * t) + X * s * (9 + j), 1.27, skin, 9, 4)
        for j in range(3):
            p = a.lerp(e, 0.36 + 0.147 * j)
            braid(p, 16, 13, 2.71, rope, 12)
        b.bone = "Yoke"
        orb(w, 11, 12, 9, clot, 8)
        for j in range(5):
            p = w + X * (j - 2) * 4
            line(
                [
                    p - D * 6,
                    p + D * 4 + Z * 8,
                    p + D * 16 + Z * 6,
                    p + D * 19 + X * s * 3,
                ],
                (2.58, 1.73),
                skin,
                10,
            )
        b.bone = f"Leg.{i}"
        h = waist + X * s * 19
        knee = h + X * s * 24 + D * 55 + Z * 58
        foot = knee + X * s * 26 + D * 85 - Z * 11
        baton(
            curve([h, knee, foot]),
            lambda t, v: 19 - 11 * t + 2 * sin(t * 3 * pi),
            lambda t, v: (194 + 7 * sin(tau * v), 245 + 51 * t),
            14,
            9,
        )
        for j in range(4):
            line(
                [
                    foot,
                    foot + D * 12 + X * (j - 2) * 3,
                    foot + D * 17 + X * (j - 2) * 4 + Z * 6,
                ],
                (3, 0.71),
                clot,
                8,
            )
        b.bone = f"Rider.{i}"
# Steam-bent timber under the riders. Two outer coils and doubled
# shoulder straps pull it down onto the driver's back.
b.bone = "Yoke"


def pos(u):
    x = 89 + 621 * u
    return V((x, 165 + 0.00045 * (x - 400) ** 2, -42))


def beam(t, v):
    y, d = rows(
        [
            (-18, 26),
            (-21, 21),
            (-21, -21),
            (-16, -27),
            (17, -27),
            (21, -21),
            (21, 21),
            (15, 26),
            (-18, 26),
        ],
        v,
    )
    return pos(t) + V((0, y + 1.13 * sin(t * 52 + v * 14), d))


grid("Beam", beam, 71, 16, panel, lambda t, v: (342 + 184 * t, 150 + 22 * v))
for i in range(11):
    line(lambda t: beam(t, i / 11), 1.29, hair if i % 3 else rope, 51, 4)
for s, x in [(-1, 291), (1, 552)]:
    u = (x - 89) / 621
    p = pos(u)
    for j in range(6):
        q = pos(0.5 + s * 0.397) + X * 6 * (j - 2)
        line(
            lambda t: q + V((5 * sin(t * tau), 28 * sin(t * tau), 33 * cos(t * tau))),
            4.16,
            rope,
            24,
        )
    for i in (0, 1):

        def strap(t, v):
            path = curve(
                [
                    p - D * 29 - Z * 31,
                    p - D * 29 + Z * 41,
                    p + D * 66 + Z * 84,
                    p + D * 142 + Z * 137,
                ]
            )
            return path(t) + X * (v - 0.5) * 29 - Z * (i * 6)

        grid(
            "Saddle strap",
            strap,
            22,
            6,
            panel,
            lambda t, v: (288 + 13 * v, 182 + 122 * t),
        )
    for j in (0, 1):
        line(lambda t: strap(t, j), 2.16, clot, 16)
    for j in range(5):
        q = strap(0.267 + 0.161 * j, 0.52) + Z * 7
        orb(q, 4.41, 4.41, 4.41, brass, 8)
    braid(p + D * 151 + Z * 143, 16, 19, 3.68, brass, 21)
for s in (-1, 1):
    p = V((400 + s * 241, 167, -26))
    q = V((400 + s * 169, 108, 9))
    for j in range(3):
        line(
            [p + D * (j * 6), q + D * (j * 6), q - X * 68 * s + D * 23 - Z * 34],
            2.16,
            rope,
            15,
        )
b.bone = "Head"


def depress(x, y):
    u = abs(x - 428)
    forehead = 3 * sin(1.083 * y + 0.007 * u * u) * peak(y, 324, 16)
    brow = 16 * peak(y, 352 - 0.283 * u, 8) * peak(u, 27, 22) + 4 * cos(
        0.811 * x
    ) * peak(y, 339, 9) * peak(u, 0, 13)
    socket = -14 * peak(u, 26, 12) * peak(y, 356, 9) + 2.36 * sin(y + 0.07 * x) * peak(
        y, 362, 7
    )
    cheek = 13 * peak(u, 36, 11) * peak(y, 370, 8) - 6 * peak(u, 34, 9) * peak(
        y, 385, 10
    )
    nose = 18 * peak(u, 1, 8) * peak(y, 373, 21) + 7 * peak(u, 11, 4) * peak(y, 384, 6)
    lips = -6 * peak(y, 398, 6) * peak(u, 0, 27)
    return forehead + brow + socket + cheek + nose + lips


def visage(t, v):
    a = tau * t
    x, y, d, r, h = rows(
        [
            (424, 206, 125, 0, 0),
            (424, 216, 131, 36, 39),
            (426, 239, 148, 62, 68),
            (426, 274, 176, 69, 84),
            (427, 311, 191, 66, 86),
            (428, 343, 201, 63, 78),
            (428, 365, 209, 57, 67),
            (429, 385, 217, 51, 58),
            (426, 401, 222, 43, 49),
            (423, 416, 228, 31, 38),
            (422, 424, 235, 18, 24),
            (422, 429, 235, 0, 0),
        ],
        v,
    )
    x += r * sin(a)
    return V((x, y, d + h * cos(a) + max(0, cos(a)) ** 0.6 * depress(x, y)))


grid(
    "Ox brow",
    visage,
    107,
    79,
    panel,
    lambda t, v: (428 + 49 * sin(t * tau), max(228, min(423, visage(t, v).y))),
)
# Crests sweep forward around the crown and hook behind the yoke.
for s in (-1, 1):
    path = curve(
        [
            (425 + s * 41, 297, 224),
            (430 + s * 63, 271, 242),
            (432 + s * 72, 234, 225),
            (430 + s * 54, 194, 188),
            (432 + s * 43, 171, 181),
            (431 + s * 51, 147, 199),
        ]
    )
    antler = baton(
        path,
        lambda t, v: (28 + 2.37 * sin(24 * tau * t) + 2 * cos(v * tau * 7))
        * (1 - t) ** 0.74
        + 0.31,
        lambda t, v: (381 + 8 * cos(tau * v), 264 - 51 * t),
        69,
        20,
    )
    for i in range(20):
        line(
            lambda t: antler(i / 21 + 0.004 * sin(7 * tau * t), t),
            1.73 * (1 - i / 22),
            hair if i % 4 else goldhair,
            21,
        )

    def lid(t, v):
        u = 2 * t - 1
        return V(
            (
                428 + s * (25 + 11 * u),
                356 - 3 * u + (v - 0.5) * 6 * sin(t * pi),
                268 - 4 * u - 8 * u * u,
            )
        )

    grid("Sunken eye", lid, 22, 9, black)
    orb((426 + s * 25, 356, 269), 2.91, 2.57, 1.64, clot)
    orb((426 + s * 25, 355, 270.5), 1.16, 1.01, 0.76, fire, 8)
    for j in (0, 1):
        for i in range(3):
            line(
                lambda t: lid(t, j)
                + D * (2 * j - 1) * (1.43 + 2.17 * i)
                + Z * (2.53 - i),
                lambda t: 2.15 * sin(t * pi),
                skin if i != 2 else clot,
                22,
            )
    for i in range(16):
        t = i / 16
        p = V((428 + s * (9 + 31 * t), 349 - 12 * t, 283 - 22 * t))
        line([p, p + X * 6 * s - D * 6, p + X * s * 13 - D * 7], (1.11, 0.1), hair, 8)

    def ear(t, v):
        return V(
            (
                424 + s * (51 + 39 * t),
                339 - 53 * t + (v - 0.5) * 41 * sin(pi * t),
                201 + 12 * cos(tau * v) + 15 * sin(pi * t),
            )
        )

    grid("Ear", ear, 21, 11, panel, lambda t, v: (363 + 14 * v, 297 + 34 * t))
    for j in (0, 1):
        line(lambda t: ear(t, j), lambda t: 2.2 * sin(pi * t), clot, 19)
    for j in range(31):
        p = V((422 + s * rand(49, 67), rand(243, 334), rand(134, 192)))
        q = V((429 + s * rand(47, 77), rand(363, 473), rand(173, 213)))
        path = curve([p, p + D * 27 + X * 11 * s, q - D * 43 + X * 9 * s, q])
        line(
            lambda t: path(t) + V((4 * cos(18 * t + j), 0, 5 * sin(19 * t - j))),
            (rand(2, 7), 0.18),
            goldhair if j % 4 == 0 else hair,
            18,
        )
baton(
    curve([(427, 347, 278), (429, 374, 288), (431, 387, 296), (431, 394, 282)]),
    lambda t, v: 4.11 + 6.81 * sin(t * pi) ** 0.53,
    lambda t, v: (429 + 7 * sin(tau * v), 351 + 38 * t),
    21,
    17,
)
for s in (-1, 1):
    orb((431 + s * 9, 388, 287), 4, 2.21, 3.15, black, 8)
    line(
        [(431 + s * 4, 381, 291), (430 + s * 11, 381, 288), (431 + s * 15, 388, 282)],
        (4, 2),
        clot,
        11,
    )
# Split black lips count the stones. The beard hangs off the lower
# jaw and swings back independently when he sends the wheel away.
for s in (-1, 1):
    for j in (0, 1):
        b.bone = "Jaw" if j else "Head"

        def lip(t):
            return V(
                (
                    428 + s * (-0.7 + 22 * t),
                    399 + 1.6 * cos(t * 4) + 4 * t + 5 * j + 0.3 * s,
                    271 - 7 * t * t,
                )
            )

        line(lip, lambda t: 3.18 * sin(pi * t) ** 0.361, clot, 17)
        for i in range(4):
            p = lip((i + 0.5) / 4) + D * (3 - 6 * j) - Z * 2
            orb(p, 2.37, 2.16, 2.19, goldhair, 7)
b.bone = "Beard"
for i in range(57):
    u = rand(-41, 41)
    p = V((425 + u, 410 - 19 * abs(u / 41), 261 + rand(-16, 11) - abs(u) * 0.28))
    q = V((416 + 0.66 * u, rand(443, 489) - abs(u) * 1.43, 251 + rand(-31, 21)))
    path = curve([p, p + D * 24 + Z * 9, q - D * 19 - X * 8, q])
    line(
        lambda t: path(t) + V((3 * sin(21 * t + i), 0, 5 * cos(19 * t + i))),
        (rand(1.41, 4.31), 0.17),
        goldhair if i % 4 else hair,
        17,
    )
# Keep the wheel plane close to edge-on like the drawing. Place the
# spikes outside the handhold. The rolling radius includes each spike.
b.bone = "Wheel"
lean = 0.266
axle = V((cos(lean), 0, -sin(lean)))
fore = V((sin(lean), 0, cos(lean)))


def rim(t, r=216, w=0):
    a = tau * t
    return V(wheel) + r * (D * cos(a) + fore * sin(a)) + axle * w


for j in (-1, 1):
    line(lambda t: rim(t, 216, 9 * j), 5.26, iron, 71, 8)
    line(lambda t: rim(t, 209, 9 * j), 2.1, brass, 71, 6)
line(lambda t: rim(t), 12.8, soot, 78, 9)
line([V(wheel) - axle * 43, V(wheel) + axle * 43], 23, iron, 9, 21)
for s in (-1, 1):
    p = V(wheel) + axle * 45 * s
    line([p - axle * 6, p + axle * 6], 18.41, brass, 4, 16)
    orb(p + axle * 8 * s, 12, 12, 12, soot)
for j in range(12):
    a = j / 12
    p = V(wheel)
    q = rim(a)
    line([p, q], (9.74, 4.89), iron, 11, 9)
    for side in (-1, 1):
        line([p + axle * 9 * side, q + axle * 3 * side], (3.08, 1.15), brass, 8)
    orb(q, 13, 13, 13, iron, 9)
    # A hub pin carries each tapered point outside the tire.
    u = q - axle * 34
    line([q, u], 7.12, brass, 5, 11)
    point = rim(a, 267, -34)
    line([u, point], (10.13, 0), soot, 11, 8)
    line([u + axle * 9, point], (1.47, 0.01), iron, 7)
    for side in (-1, 1):
        orb(rim((j + 0.5) / 12, 216, 14 * side), 4, 4, 4, brass, 8)
# Sagging leather apron over a darker coarse tunic. The front
# corners tuck under the yoke straps, leaving a narrow throat.
b.bone = "Spine"


def smock(t, v):
    a = tau * t
    y, d, r, h = rows(
        [
            (172, -37, 59, 78),
            (194, -31, 139, 138),
            (253, 7, 181, 165),
            (341, 11, 207, 172),
            (441, -6, 185, 148),
            (528, -35, 151, 139),
            (641, -52, 149, 133),
        ],
        v,
    )
    f = 7 * cos(14 * a + 4 * v) + 5 * sin(23 * a + v * 9)
    return V((403 + (r + f) * sin(a), y + 8 * cos(a * 7 + v * 5), d + (h + f) * cos(a)))


grid(
    "Smock", smock, 61, 38, panel, lambda t, v: (392 + 37 * sin(tau * t), 421 + 95 * v)
)
orb((412, 259, 109), 91, 91, 93, charcoal, 18)


def bib(t, v):
    u = t * 2 - 1
    return V(
        (
            410 + 121 * u,
            392 + 28 * (1 - u * u) + 157 * v,
            169 - 71 * v - 43 * u * u + 11 * sin(9 * t + 5 * v) + 4 * sin(26 * t),
        )
    )


grid("Apron", bib, 47, 21, panel, lambda t, v: (358 + 123 * t, 447 + 82 * v))
for i in (0, 1):
    line(lambda t: bib(t, i), 3.82, hair, 39)
    for j in range(17):
        line(
            lambda t: bib((j + 0.163 + 0.49 * t) / 17, 0.037 + i * 0.93) + Z * 2,
            1.26,
            rope,
            4,
        )
for s in (-1, 1):

    def strap(t, v):
        p = curve(
            [
                (412 + s * 137, 246, 89),
                (412 + s * 141, 326, 123),
                (414 + s * 114, 386, 136),
                (410 + s * 91, 429, 149),
            ]
        )
        return p(t) + V(
            ((v - 0.5) * 31, 3 * cos(t * 15 + v * 5), 8 * sin(tau * v * 0.5))
        )

    grid("Bridle", strap, 23, 6, panel, lambda t, v: (284 + 13 * v, 244 + 64 * t))
    for v in (0, 1):
        line(lambda t: strap(t, v), 1.87, rope, 19, 4)
    for j in range(4):
        orb(strap(0.232 + 0.22 * j, 0.51), 4, 4, 4, brass, 7)
b.bone = "Root"
for j in range(3):
    line(
        lambda t: V(
            (
                408 + 163 * sin(t * tau),
                540 + 8 * j + 13 * sin(t * 4 * pi) + 4 * sin(t * 139 + j * 2.09),
                -26 + (157 + 5 * cos(t * 139 + j * 2.09)) * cos(t * tau),
            )
        ),
        5.92,
        rope,
        114,
        6,
    )
orb((351, 542, 135), 18, 17, 19, hair, 11)
# Razor-edged lower tears alternate with folded rust-colored panels.
for s in (-1, 1):
    b.bone = "Pelt." + str(s)
    for j in range(2):

        def hem(t, v):
            a = t * (pi + 0.114) + 0.094 * cos(6 * v) - 0.111
            r = 155 + v * 71 - 24 * j + 9 * cos(9 * a + 9 * v) + 5 * sin(26 * a + v * 6)
            drop = v**3 * (
                16 * sin(a * 31) + 23 * cos(a * 11) + 29 * sin(a * 3) - 58 * cos(a)
            )
            return V(
                (
                    404 + s * r * sin(a),
                    529 + j * 28 + v * (301 + 57 * j) + drop,
                    -29 + (r + 54 * v) * cos(a),
                )
            )

        grid(
            "Tunic",
            hem,
            69,
            29,
            panel,
            lambda t, v: (
                (305 + 27 * sin(17 * t), 631 + 133 * v)
                if not j
                else (357 + 33 * sin(21 * t), 872 + 72 * v)
            ),
        )
        for i in range(38):
            t = (i + 0.51) / 38
            p = hem(t, 0.917)
            q = hem(t, 1)
            line(
                [p, q + X * 7, q + D * rand(9, 76)],
                (10.69, 0.14),
                hair if not j else felt,
                8,
            )
        for i in range(13):
            line(
                lambda v: hem((i + 0.3) / 13, v), 2.91, charcoal if not j else felt, 21
            )
b.bone = "Apron"


def flap(t, v):
    x = 2 * t - 1
    return V(
        (
            382 + 116 * x - 52 * v,
            536 + v * (277 + 47 * sin(4 * t) + 19 * cos(26 * t)),
            131 + 88 * v - 41 * x * x + 16 * sin(9 * t + 5 * v),
        )
    )


grid("Hide skirt", flap, 54, 32, panel, lambda t, v: (306 + 88 * t, 561 + 177 * v))
for i in range(24):
    t = (i + 0.44) / 24
    p = flap(t, 0.919)
    q = flap(t, 1)
    line([p, q, q + D * rand(7, 53) - X * 6], (8.91, 0.23), hair, 8)
# Brass-backed traces over the two shoulder blades.
b.bone = "Spine"
for s in (-1, 1):

    def leather(t, v):
        a = 0.526 * s + 0.172 * (v - 0.5)
        return smock(0.5 + a / tau, 0.143 + 0.699 * t) + V(
            (-6 * sin(a), 0, -6 * cos(a))
        )

    grid("Harness", leather, 32, 6, panel, lambda t, v: (292 + 9 * v, 196 + 121 * t))
    for i in (0, 1):
        line(lambda t: leather(t, i), 2.67, clot, 36)
    for i in range(9):
        p = leather(0.106 * i + 0.063, 0.46)
        orb(p, 4.33, 4.33, 4.33, brass, 7)
    for i in range(2):
        line(
            [
                leather(0.31 + i * 0.18, 0.51),
                smock(0.5, 0.41) + V((0, 19 * i, -23)),
                smock(0.5, 0.56) + V((0, 21 * i, -18)),
                leather(0.83 + i * 0.09, 0.51),
            ],
            3.87,
            rope,
            26,
        )
# The tools hang separately on the belt. Bell, iron shears and rag
# each follow the driver's hips on a different delay.
b.bone = "Bell"
p = V((533, 531, 154))
for s in (-1, 1):
    line([p + X * 14 * s - Z * 61, p + X * 9 * s, p + D * 66], 2.16, iron, 9)
    for i in range(8):
        braid(p + D * (7 + i * 9) + X * (8 - i) * s, 3, 5, 1.09, brass, 9)
profile(
    "Passing bell",
    [
        (533, y, 154, r, r)
        for y, r in [
            (597, 1),
            (603, 9),
            (613, 12),
            (622, 19),
            (652, 21),
            (663, 28),
            (669, 27),
            (669, 21),
            (659, 19),
            (617, 11),
        ]
    ],
    brass,
    n=24,
)
for y, r in [(619, 19), (627, 20), (649, 23), (665, 29)]:
    line(
        lambda t: V((533 + r * sin(t * tau), y, 154 + r * cos(t * tau))), 2.31, gold, 23
    )
orb((533, 669, 154), 8, 10, 8, iron)
b.bone = "Shears"
for s in (-1, 1):
    p = V((345 + 14 * s, 614, 198))
    line([(351, 545, 135), p - D * 29, p - D * 12], 3.11, rope, 11)
    braid(p, 11, 17, 2.42, iron, 19)
    line(
        [p + D * 14, (346, 663, 201), (347 - 7 * s, 714, 203)],
        (5.77, 0.24),
        iron,
        11,
        7,
    )
orb((346, 663, 206), 4, 4, 4, brass)
b.bone = "Rag"


def rag(t, v):
    return V(
        (
            481 + (t - 0.5) * (39 + 31 * v) + 11 * sin(t * 11 + 3 * v),
            568 + v * (162 + 11 * cos(t * 24)),
            -43 + 213 + 9 * cos(t * 31 + 4 * v) + 13 * v,
        )
    )


grid("Dust cloth", rag, 37, 27, panel, lambda t, v: (471 + 21 * t, 591 + 130 * v))
for i in range(18):
    t = i / 18
    p = rag(t, 0.911)
    q = rag(t, 1)
    line([p, q, q + D * rand(4, 34)], (4.31, 0.21), goldhair, 7, 4)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    upper = baton(
        curve([a.lerp(e, -0.271), a, a.lerp(e, 0.51), e]),
        lambda t, v: 57 + 19 * cos(pi * t) + 7 * sin(9 * tau * v + 4 * t),
        lambda t, v: (211 + 26 * sin(v * tau), 281 + 132 * t),
        27,
        28,
    )
    b.bone = "Sleeve" + k

    def sleeve(t, v):
        r = 67 + 24 * v + 8 * cos(13 * tau * t + 4 * v)
        return a + V(
            (
                r * sin(tau * t) + s * 56 * v,
                -76 + v * (197 + 36 * sin(3 * t * tau) + 9 * cos(31 * t * tau)),
                r * cos(tau * t) + v * 23,
            )
        )

    grid(
        "Raw edge",
        sleeve,
        61,
        21,
        panel,
        lambda t, v: (223 + 27 * cos(tau * t), 296 + 121 * v),
    )
    for j in range(27):
        p = sleeve(j / 27, 0.861)
        q = sleeve(j / 27, 1)
        line([p, q, q + D * rand(5, 38)], (9.1, 0.08), felt, 7, 4)
    b.bone = "Forearm" + k
    orb(e, 42, 39, 41, clot, 13)
    lower = baton(
        curve([e, e.lerp(w, 0.32) + X * s * 8 + Z * 7, w]),
        lambda t, v: 41 - 21 * t + 3.17 * cos(tau * v * 7 + 5 * t),
        lambda t, v: (132 + 17 * sin(v * tau), 449 + 92 * t),
        24,
        19,
    )
    for j in range(11):
        line(
            lambda t: lower(t, j / 11 + 0.033 * sin(t * 5)),
            lambda t: 2.64 * sin(pi * t),
            clot if j % 3 else skin,
            14,
        )
    # Fingers curl around the near side of the iron rim. The opposing
    # hand hangs down with a much wider arc and long dark nails.
    b.bone = "Hand" + k
    orb(w, 22, 23, 22, skin, 16)
    m = V((107, 631, 141)) if s < 0 else V((660, 727, 109))
    path = curve([w.lerp(m, -0.37), w, m, m + D * 12])
    baton(
        path,
        lambda t, v: (24 + 4.21 * sin(tau * v * 6)) * (1 - t**6) * (1 - (1 - t) ** 8),
        lambda t, v: (113 + 11 * sin(tau * v), 548 + 66 * t),
        21,
        17,
    )
    for j in range(5):
        u = j - 2
        p = m + X * (u * 12) - Z * (u * 11)
        if s < 0:
            h = V((107 + 14 * u, 648, 147 - 28 * u))
            q = V((106 + 12 * u, 681, 149 - 31 * u))
            tip = q + D * 11 + X * 11 - Z * 3
            if j == 4:
                p = w + D * 38 + X * 16
                h = V((146, 626, 141))
                q = h + D * 23
                tip = q - X * 8 + D * 11
        else:
            h = p + D * (46 - 6 * u) + Z * 18
            q = h + D * 31 - X * (14 - 4 * u)
            tip = q - X * 17 + D * 7
            if j == 0:
                h = p - X * 19 + D * 17
                q = h + D * 23
                tip = q - X * 9 + D * 12
        finger = curve([w.lerp(p, 0.381), p, h, q, tip])
        baton(
            finger,
            lambda t, v: 9.3 - 4 * t + 1.08 * cos(t * 8 * pi),
            lambda t, v: (96 + 6 * sin(tau * v), 589 + 37 * t),
            23,
            10,
        )
        line([w + Z * 14, p + Z * 11, h + Z * 6], (1.86, 0.88), skin, 14)
        orb(q, 6, 6, 6, clot)
        line(
            [q + Z * 5, tip, tip + X * (8 if s < 0 else -9) + D * 13 - Z * 7],
            (6.28, 0.09),
            hair,
            11,
        )
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, legs[s])
    b.bone = "Thigh" + k
    baton(
        curve([a, a.lerp(e, 0.491) + Z * 14, e]),
        lambda t, v: 51 + 19 * sin(t * pi) + 6 * cos(tau * v * 6 + t * 3),
        lambda t, v: (351 + 23 * sin(v * tau), 689 + 113 * t),
        19,
        17,
    )
    b.bone = "Calf" + k
    orb(e, 59, 51, 59, hair, 12)
    leg = baton(
        curve([e, e.lerp(w, 0.491) - Z * 31, w]),
        lambda t, v: 53 - 21 * t + 5 * sin(tau * v * 7 + 6 * t),
        lambda t, v: (387 + 14 * sin(tau * v), 952 + 122 * t),
        24,
        19,
    )
    for j in range(19):
        p = leg(0.491, j / 19)
        q = leg(0.799, j / 19)
        line([p, q + X * 6, q + D * 44], (9, 0.22), hair if j % 3 else goldhair, 8)
    b.bone = "Foot" + k
    orb(w + D * 21, 41, 53, 44, hair, 13)
    for i in (-1, 1):

        def hoof(t, v):
            a = t * tau
            x, y, d, r, h = rows(
                [
                    (4, 1068, 7, 21, 21),
                    (11, 1098, 14, 23, 44),
                    (17, 1117, 24, 23, 56),
                    (21, 1149, 34, 24, 73),
                    (21, 1154, 34, 24, 73),
                    (21, 1154, 34, 0, 0),
                ],
                v,
            )
            return V(
                (w.x + i * x + r * sin(a) + i * 6 * cos(a), y, w.z + d + h * cos(a))
            )

        grid(
            "Cleft hoof",
            hoof,
            22,
            13,
            panel,
            lambda t, v: (388 + i * 17 + 8 * sin(tau * t), 1096 + 48 * v),
        )
        for j in range(4):
            line(lambda t: hoof(0.038 * (j + 1), 0.053 + 0.682 * t), 1.26, charcoal, 10)
    for j in range(23):
        p = w + V((36 * sin(tau * j / 23), -18, 35 * cos(tau * j / 23)))
        q = (
            p
            + D * rand(39, 67)
            + X * (16 * sin(tau * j / 23))
            + Z * (13 * cos(tau * j / 23))
        )
        line([p, p + D * 24 + X * 6, q], (8.71, 0.19), hair if j % 3 else goldhair, 10)
finish(body, rig, None)
groups = body.vertex_groups
for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    y = 1154 - v.co.z * S
    if label == "Spine" and y > 428:
        other = "Root"
        t = (y - 428) / 144
    elif label.startswith("Pelt.") or label == "Apron":
        other = "Root"
        t = (731 - y) / 149
    elif label.startswith("Forearm."):
        other = label.replace("Forearm.", "Hand.")
        w = world(arms[1 if label.endswith(".1") else -1][-1])
        t = (0.14 - (v.co - w).length) / 0.091
    elif label == "Head" and y > 395:
        other = "Jaw"
        t = (y - 395) / 17
    elif label.startswith("Rider."):
        other = "Yoke"
        t = (y - 116) / 46
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=109, Move=55, Attack=91, Hit=25, Victory=102, Yield=80)


def pose(name, t, p, key, beat):
    rise = sin(p) * float(name in ("Idle", "Move"))
    sniff = beat("Idle", 0.07, 0.386, 0.528, 0.889)
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 91, b / 91, c / 91, d / 91)

    hunch = act(0, 23, 26, 41)
    draw = act(12, 29, 29, 42)
    drive = act(29, 43, 46, 62)
    roll = act(31, 48, 48, 77)
    recover = act(56, 71, 71, 90)
    flinch = beat("Hit", 0, 0.29, 0.312, 0.714)
    sway = beat("Hit", 0.243, 0.568, 0.594, 0.994)
    count = beat("Victory", 0, 0.307, 0.381, 0.49)
    heave = beat("Victory", 0.291, 0.576, 0.756, 0.99)
    trip = beat("Yield", 0, 0.171, 0.19, 0.39)
    sink = beat("Yield", 0.138, 0.617)
    fold = beat("Yield", 0.409, 0.906)
    shift = V(
        (
            0.011 * rise
            - 0.038 * step
            - 0.032 * hunch
            - 0.036 * draw
            + 0.047 * drive
            + 0.051 * flinch
            - 0.069 * count
            + 0.039 * heave
            - 0.077 * trip
            - 0.083 * sink,
            0.012 * rise
            + 0.024 * step
            + 0.021 * hunch
            + 0.032 * draw
            - 0.073 * drive
            - 0.041 * recover
            + 0.06 * flinch
            + 0.034 * count
            - 0.028 * heave
            + 0.047 * trip
            - 0.068 * sink,
            -0.006 * rise
            - 0.028 * step**2
            - 0.026 * rock
            - 0.039 * hunch
            - 0.017 * draw
            - 0.046 * drive
            - 0.023 * flinch
            - 0.023 * count
            + 0.008 * heave
            - 0.019 * trip
            - 0.178 * sink
            - 0.047 * fold,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.027 * rise
        + 0.046 * sniff
        + 0.067 * step
        + 0.102 * hunch
        - 0.13 * draw
        + 0.209 * drive
        + 0.117 * recover
        - 0.173 * flinch
        + 0.119 * sway
        + 0.147 * count
        - 0.216 * heave
        - 0.127 * trip
        + 0.248 * sink
        + 0.206 * fold
    )
    yaw = (
        0.054 * sniff
        - 0.091 * step
        - 0.14 * hunch
        - 0.123 * draw
        + 0.211 * drive
        + 0.081 * recover
        + 0.214 * flinch
        - 0.129 * sway
        - 0.148 * count
        + 0.223 * heave
        + 0.177 * trip
        - 0.129 * fold
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.041 * step
            - 0.097 * hunch
            + 0.079 * drive
            + 0.103 * flinch
            - 0.101 * heave
            - 0.142 * fold,
        )
    )
    key("Spine", spine)
    head = Q(
        Z,
        -0.229 * sniff
        + 0.076 * step
        + 0.127 * hunch
        - 0.16 * drive
        + 0.095 * flinch
        - 0.224 * sway
        + 0.179 * count
        - 0.216 * heave
        + 0.166 * fold,
    ) @ Q(
        X,
        0.03 * rise
        - 0.073 * sniff
        + 0.063 * hunch
        + 0.099 * draw
        - 0.186 * drive
        + 0.076 * recover
        - 0.136 * flinch
        + 0.128 * count
        - 0.203 * heave
        + 0.181 * fold,
    )
    key("Head", head)
    key(
        "Jaw",
        Q(
            X,
            0.042 * rise
            + 0.064 * sniff
            + 0.058 * step
            + 0.143 * drive
            + 0.116 * flinch
            + 0.074 * count
            + 0.172 * heave * (1 + 0.63 * sin(p * 5))
            + 0.095 * trip,
        ),
    )
    key(
        "Beard",
        Q(
            X,
            -0.31 * pitch
            - 0.141 * step
            + 0.156 * draw
            - 0.217 * drive
            + 0.146 * flinch
            - 0.247 * heave
            - 0.168 * fold,
        ),
    )
    key(
        "Yoke",
        Q(
            Y,
            0.047 * rise
            + 0.123 * step
            + 0.109 * hunch
            - 0.116 * drive
            + 0.178 * flinch
            + 0.154 * count
            - 0.157 * heave
            + 0.221 * fold,
        )
        @ Q(X, -0.483 * pitch),
    )
    for i in range(4):
        j = f".{i}"
        lean = cos(i * 2.64)
        scold = sin(3 * p + i * 1.77) - sin(i * 1.77)
        key(
            "Rider" + j,
            Q(
                Y,
                lean
                * (
                    0.113 * rise
                    + 0.158 * step
                    + 0.179 * draw
                    + 0.276 * flinch
                    + 0.217 * heave
                    - 0.293 * fold
                ),
            )
            @ Q(
                X,
                0.061 * rise
                + 0.073 * sniff * lean
                + 0.139 * step
                + 0.326 * hunch
                - 0.16 * draw
                - 0.239 * drive
                + 0.211 * recover
                + 0.271 * flinch
                + 0.187 * count
                - 0.287 * heave
                + 0.317 * fold,
            ),
        )
        key(
            "RiderHead" + j,
            Q(
                Z,
                lean
                * (
                    0.213 * sniff
                    - 0.121 * step
                    + 0.263 * hunch
                    - 0.249 * drive
                    + 0.318 * flinch
                    + 0.391 * heave
                    - 0.226 * fold
                ),
            )
            @ Q(
                X,
                0.074 * rise
                - 0.069 * sniff
                + 0.076 * step
                + 0.149 * hunch
                - 0.22 * drive
                + 0.243 * flinch
                + 0.117 * scold * heave
                - 0.19 * heave
                + 0.164 * fold,
            ),
        )
        key(
            "Leg" + j,
            Q(
                X,
                lean
                * (
                    0.059 * rise
                    + 0.184 * step
                    + 0.176 * draw
                    - 0.221 * drive
                    + 0.183 * flinch
                    + 0.221 * heave
                    - 0.119 * fold
                ),
            ),
        )
    # The barrow rolls on a polygon. Every twelfth of a turn, a new
    # spike takes its weight. Interpolate the height between these stops.
    tilt = 0.266
    spin = (
        roll * tau / 3
        + 0.28 * step
        - 0.25 * draw
        + 0.041 * rise
        + 0.149 * flinch
        - 0.193 * count
        + 0.363 * heave
        - 0.209 * sink
    )
    heading = tilt * (1 - roll) + 0.24 * sin(pi * roll)
    centre = world(wheel).lerp(V((34 / S, -1.061, 267 / S)), roll)
    centre += V((sin(heading), -cos(heading), 0)) * ((spin - roll * tau / 3) * 0.42)
    centre.z = (267 / S) * max(cos(tau * i / 12 - spin) for i in range(12))
    turn = Q(Z, heading) @ Q(X, spin) @ Q(Z, -tilt)
    key("Wheel", turn, centre - world(wheel))
    key(
        "Apron",
        Q(
            X,
            -0.084 * step
            - 0.163 * draw
            + 0.131 * drive
            + 0.189 * flinch
            - 0.196 * heave
            + 0.21 * fold,
        ),
        Z * (0.193 * sink),
    )
    for i, label in enumerate(("Bell", "Shears", "Rag")):
        key(
            label,
            Q(
                Y,
                (i - 1.18)
                * (
                    0.079 * rise
                    + 0.156 * step
                    - 0.189 * drive
                    + 0.117 * flinch
                    + 0.159 * heave
                    - 0.162 * fold
                ),
            )
            @ Q(
                X,
                0.138 * step
                + 0.226 * hunch
                + 0.198 * draw
                - 0.28 * drive
                + 0.271 * recover
                + 0.319 * flinch
                + 0.183 * count
                - 0.351 * heave
                - 0.263 * fold,
            ),
        )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Pelt" + k,
            Q(
                Y,
                s
                * (
                    -0.041 * rise
                    + 0.067 * step
                    + 0.116 * drive
                    + 0.117 * flinch
                    - 0.18 * heave
                    - 0.19 * fold
                ),
            )
            @ Q(
                X,
                0.14 * step
                + 0.211 * draw
                - 0.131 * drive
                + 0.146 * flinch
                - 0.247 * sink,
            ),
            Z * (0.167 * sink),
        )
        key(
            "Sleeve" + k,
            Q(
                X,
                -0.147 * step
                + 0.179 * draw
                - 0.217 * drive
                + 0.216 * flinch
                - 0.201 * heave
                + 0.133 * fold,
            ),
        )
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo, end = "Arm", "Forearm", "Hand"
                top = world(cage) + spine @ (a - world(cage)) + shift
                parent = spine
                if s < 0:
                    offset = (
                        centre
                        - world(wheel)
                        + V(
                            (
                                0.064 * sniff,
                                0.14 * recover + 0.17 * roll,
                                0.011 * rise
                                + 0.039 * draw
                                + 0.128 * drive
                                + 0.187 * flinch
                                + 0.179 * heave
                                + 0.043 * sink,
                            )
                        )
                    )
                else:
                    offset = V(
                        (
                            0.051 * rise
                            - 0.07 * step
                            - 0.059 * hunch
                            + 0.16 * draw
                            + 0.154 * drive
                            + 0.16 * flinch
                            - 0.318 * count
                            + 0.198 * heave
                            + 0.042 * fold,
                            -0.129 * step
                            - 0.176 * sniff
                            - 0.114 * hunch
                            - 0.061 * draw
                            + 0.231 * drive
                            - 0.129 * flinch
                            - 0.198 * count
                            - 0.223 * heave
                            - 0.164 * fold,
                            0.031 * rise
                            + 0.138 * sniff
                            + 0.053 * step
                            + 0.041 * hunch
                            + 0.178 * draw
                            + 0.262 * drive
                            + 0.259 * flinch
                            + 0.337 * count
                            + 0.736 * heave
                            - 0.109 * fold,
                        )
                    )
                rot = Q(
                    Y,
                    s
                    * (
                        0.067 * rise
                        + 0.14 * step
                        - 0.213 * draw
                        + 0.349 * drive
                        - 0.216 * flinch
                        - 0.463 * heave
                        + 0.269 * sink
                    ),
                ) @ Q(
                    X,
                    0.074 * sniff
                    - 0.164 * step
                    + 0.267 * draw
                    - 0.319 * drive
                    + 0.212 * recover
                    + 0.31 * flinch
                    + 0.643 * count
                    + 0.821 * heave
                    - 0.262 * fold,
                )
            else:
                up, lo, end = "Thigh", "Calf", "Foot"
                top = a + shift
                parent = Q()
                rot = Q()
                offset = V((-0.017 * step, 0.083 * s * step, 0.091 * max(0, -s * step)))
            u, v = e - a, w - e
            axis = w + offset - top
            d = min(axis.length, u.length + v.length - 0.00002)
            n = axis.normalized()
            axis = n * d
            key(end + k, rot, top + axis - w if arm else offset)
            pole = (u + v).rotation_difference(axis) @ u
            h = (d * d + u.length_squared - v.length_squared) / (2 * d)
            mid = n * h + (pole - n * pole.dot(n)).normalized() * sqrt(
                max(1e-9, u.length_squared - h * h)
            )
            upper = u.rotation_difference(mid)
            lower = v.rotation_difference(axis - mid)
            key(up + k, parent.inverted() @ upper)
            key(lo + k, upper.inverted() @ lower)


bake(rig, counts.values(), pose)
