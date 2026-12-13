"""Liria Whelp. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the back of the cope, sleeves and train independently.
"""

from pathlib import Path
import bpy, sys, random
from math import pi, tau, cos, sin, sqrt, exp, atan2
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new("Liria", bpy.data.armatures.new("Keeper of the birth cords"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Three claims", bpy.data.meshes.new("Liria"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(4304)
rand = rng.uniform
panel = paint(
    "Liria's register",
    Path(__file__).resolve().parents[3] / "site/factions/tide_mothers/liria_whelp.png",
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


soot = enamel("Wick", (0.014, 0.008, 0.006))
coal = enamel("Burnished black", (0.082, 0.057, 0.041), 0.68, 0.42)
iron = enamel("Pitted iron", (0.038, 0.031, 0.029), 0.63, 0.49)
gold = enamel("Bell metal", (0.427, 0.225, 0.087), 0.72, 0.4)
brass = enamel("Antique brass", (0.211, 0.096, 0.038), 0.62, 0.53)
S = 766


def world(p):
    x, y, d = p
    return V(((x - 512) / S, -d / S, (1476 - y) / S))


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
            return x / 1024, 1 - y / 1536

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


def hoop(fn, rad, mat, n=32, m=6):
    line(fn, rad, mat, n, m)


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
pearl = enamel("Salt", (0.588, 0.503, 0.399), 0.04, 0.39)
tooth = enamel("Exposed ivory", (0.705, 0.595, 0.442), 0.03, 0.334)
dentin = enamel("Twisted hemp", (0.246, 0.153, 0.097))
velvet = enamel("Velvet fold", (0.009, 0.007, 0.009))
satin = enamel("Silk piping", (0.046, 0.038, 0.032), 0.13, 0.46)
skin = enamel("Hide", (0.036, 0.023, 0.02), 0.12, 0.47)
nail = enamel("Jet", (0.019, 0.012, 0.016), 0.24, 0.369)
wine = enamel("Gusset", (0.079, 0.003, 0.005))
red = enamel("Nose", (0.234, 0.009, 0.012), 0.03, 0.514)
breath = enamel("Hearth fire", (0.557, 0.391, 0.216), light=1.74)
hymn = enamel("Hospitality", (0.76, 0.707, 0.54), light=2.05)
blush = enamel("Mottled cheek", (0.286, 0.108, 0.062))
russet = enamel("Deep crease", (0.082, 0.016, 0.011))
blood = enamel("Crusted blood", (0.131, 0.019, 0.009))
flesh = enamel("Warm flesh", (0.093, 0.026, 0.013))
umber = enamel("Under eye", (0.103, 0.031, 0.019))
white = enamel("Age clouded eyes", (0.124, 0.076, 0.051), rough=0.26)
glass = enamel("Flecked iris", (0.045, 0.021, 0.009), rough=0.26)
D = V((0, 1, 0))
root = (512, 708, -20)
column = (512, 525, 7)
neck = (512, 206, 76)
joint("Root", root)
joint("Spine", column, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (512, 141, 134), "Head")
joint("Lid", (512, 121, 185), "Head")
joint("Crown", (512, 106, 63), "Head")
joint("Tin", (269, 654, 135), "Spine")
joint("Shawl", (512, 272, 141), "Spine")
for i in range(4):
    joint(f"Charm.{i}", (440 + i * 92, 622, 206), "Spine")
arms = {}
for s in (-1, 1):
    k = "." + str(s)
    sh, el, wr = arms[s] = (
        (512 + s * 201, 316, 31),
        (512 + s * 314, 503 - s * 35, 167),
        (512 + s * 288, 325 - s * 81, 366),
    )
    joint("Arm" + k, sh, "Spine")
    joint("Forearm" + k, el, "Arm" + k)
    joint("Hand" + k, wr)
    joint("Foot" + k, (512 + s * 211, 1370, -s * 35), "Root")
    joint("Hair" + k, (512 + s * 91, 125, 87), "Head")
    joint("Ruff" + k, el, "Arm" + k)
for i in range(12):
    joint(f"Fold.{i}", column, "Root")


def cord(t):
    return V(
        (
            512 + 559 * (t - 0.5),
            291 - 158 * (t - 0.5) + 65 * sin(t * pi),
            422 + 19 * sin(pi * t),
        )
    )


for i in range(17):
    joint(f"Cord.{i}", cord(i / 16))
bpy.ops.object.mode_set(mode="OBJECT")


def baton(fn, r, tex, n=24, m=14, textile=None):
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

    grid("Coursing folds", point, n, m, textile or panel, tex)
    return point


# A jutting chin and broad, sharply furrowed brow. Brow, orbital
# hollow, nasolabial grooves and nose share the closed cranial surface.
features = [
    (21, 1, 55, 1),
    (25, 38, 58, 52),
    (40, 63, 61, 78),
    (57, 76, 65, 92),
    (76, 83, 69, 101),
    (97, 87, 74, 104),
    (121, 89, 75, 103),
    (137, 87, 78, 104),
    (151, 86, 80, 103),
    (164, 82, 84, 103),
    (177, 78, 84, 101),
    (191, 71, 94, 103),
    (205, 62, 92, 103),
    (217, 51, 102, 87),
    (226, 36, 108, 71),
    (231, 18, 111, 47),
    (234, 1, 112, 2),
]


def dims(y):
    i = next(
        (q for q in range(len(features) - 1) if features[q + 1][0] >= y),
        len(features) - 2,
    )
    a, *left = features[i]
    z, *right = features[i + 1]
    return [blend(p, q, max(0, min(1, (y - a) / (z - a)))) for p, q in zip(left, right)]


def wrinkle(x, y):
    w, base, r = dims(y)
    u = abs(x)
    fade = max(0, 1 - (x / w) ** 2) ** 0.52
    smile = 177 - 0.005 * u * u - 0.04 * x
    d = 12 * peak(u, 31, 28) * peak(y, 105 - 1 * sin(u * 0.06), 9) - 8 * peak(
        u, 33, 17
    ) * peak(y, 121, 10)
    d += 14 * peak(u, 53, 17) * peak(y, 146, 17) + 5 * peak(u, 43, 12) * peak(
        y, 168, 27
    )
    d += 11 * peak(x, 0, 12) * peak(y, 126, 29) + 18 * peak(x, -1, 15) * peak(
        y, 145, 12
    )
    d += 14 * peak(u, 14, 7) * peak(y, 150, 6) - 3 * peak(x, 0, 4) * peak(y, 161, 7)
    d -= 4.15 * peak(u, 18 + 0.539 * (y - 153), 2.7) * peak(y, 170, 15)
    d -= 4 * peak(u, 7 + 0.07 * (y - 96), 2.3) * peak(y, 95, 17) + 3 * peak(
        u, 42, 3
    ) * peak(y, 184, 19)
    d += 4 * peak(x, 0, 22) * peak(y, 176, 10) - 3 * peak(x, 0, 18) * peak(y, 190, 5)
    d += 4 * peak(x, 0, 23) * peak(y, 204, 10) - 1.6 * peak(y, 217 - 0.003 * u * u, 3.4)
    d += 1.04 * sin(y * 0.79 + cos(x * 0.099)) * peak(y, 81, 13) + 0.72 * sin(
        y * 1.381 + x * 0.44
    ) * peak(u, 51, 20) * peak(y, 138, 31)
    return V((512 + x, y, base + fade * (r + d)))


def mug(t, v):
    y = 21 + 213 * v
    w, d, r = dims(y)
    a = t * tau
    if cos(a) > 0:
        return wrinkle(w * sin(a), y)
    return V((512 + w * sin(a), y, d + 0.9 * r * cos(a)))


b.bone = "Jaw"


def complexion():
    # Unwrap the entire head by longitude. The older shared paint swatch
    # stretched over the lower jaw when its silhouette narrowed. Bake
    # freckles and shadow to this head's actual contours at fixed density.
    import numpy as np

    W, H = 768, 384
    r = np.random.default_rng(7491)

    def noise(nx, ny):
        patch = r.normal(size=(ny + 1, nx + 1))
        patch[:, -1] = patch[:, 0]
        u = np.arange(W) * nx / W
        v = np.arange(H) * ny / H
        a, b = u.astype(int), v.astype(int)
        u -= a
        v -= b
        A = patch[:, a] * (1 - u) + patch[:, a + 1] * u
        return A[b] * (1 - v[:, None]) + A[b + 1] * v[:, None]

    ang = (np.arange(W) + 0.5) / W * tau
    y = 21 + 213 * (1 - (np.arange(H) + 0.5) / H)[:, None]
    x = np.sin(ang) * np.array([dims(j)[0] for j in y[:, 0]])[:, None]
    forward = np.maximum(0, np.cos(ang))

    def dab(cx, cy, sx, sy):
        return np.exp(-(((np.abs(x) - cx) / sx) ** 2 + ((y - cy) / sy) ** 2)) * forward

    orbit = dab(33, 121, 18, 10)
    blush = dab(48, 148, 15, 10) + dab(4, 147, 10, 16)
    laugh = dab(28, 175, 22, 6)
    highlight = dab(3, 118, 20, 31) + 0.4 * dab(0, 205, 13, 11)
    grain = (
        0.024 * noise(21, 13)
        + 0.016 * noise(59, 24)
        + 0.019 * noise(144, 90)
        + 0.023 * noise(W, H)
    )
    lentigo = np.maximum(0, noise(152, 86) - 1.37) * (0.045 + 0.037 * forward)
    tone = (
        grain
        - lentigo
        + 0.085 * forward
        - 0.141 * orbit
        - 0.061 * laugh
        + 0.054 * highlight
    )
    fields = np.zeros((H, W, 4), dtype=np.float32)
    fields[:, :, 0] = 0.343 + tone + 0.092 * blush
    fields[:, :, 1] = 0.188 + tone * 0.89 + 0.016 * blush
    fields[:, :, 2] = 0.119 + tone * 0.841 + 0.013 * blush
    fields[:, :, 3] = 1
    data = bpy.data.images.new(
        "Age spots and weather · Whelp", width=W, height=H, alpha=False
    )
    data.pixels.foreach_set(np.clip(fields, 0, 1).ravel())
    data.update()
    data.pack()
    m = panel.copy()
    m.name = "Winter complexion"
    next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE").image = data
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.716
    return m


weather = complexion()
grid("Visage", mug, 192, 128, weather, lambda t, v: (1024 * t, 1536 * v))
b.bone = "Head"
hair = enamel("Walnut", (0.029, 0.013, 0.008))
strand = enamel("Pewter", (0.156, 0.124, 0.099))
lip = enamel("Rosewood", (0.127, 0.03, 0.015), rough=0.691)
for s in (-1, 1):

    def eye(t, v):
        return wrinkle(
            s * (19 + 29 * t),
            121 - 1 * s - 3 * t + (v * 7.4 - 3.72) * sin(pi * t) ** 0.68,
        ) + Z * (1.2 + 4 * sin(pi * t))

    grid("Eye", eye, 28, 11, white)
    p = eye(0.49, 0.51)
    orb(p, 5.26, 4.32, 1.94, glass, 21)
    orb(p + Z * 1.85, 2.88, 2.43, 0.91, soot, 18)
    orb(p + Z * 3.23 - X * 1.33 - D * 1.41, 0.84, 0.71, 0.641, pearl)
    for j in (0, 1):
        b.bone = "Head" if j else "Lid"

        def lid(t, v):
            a = eye(t, j)
            q = wrinkle(a.x - 512, a.y + (2 * j - 1) * 7)
            return a.lerp(q, v) + Z * (0.74 * sin(v * pi) + 0.26)

        grid("Lid", lid, 28, 7, flesh)
        line(
            lambda t: lid(t, 0) + Z * 0.3,
            lambda t: 1.05 * sin(t * pi) ** 0.6,
            umber if j else hair,
            26,
        )
        b.bone = "Head"
    for j in range(7):
        line(
            lambda t: wrinkle(
                s * (11 + 48 * t),
                107
                - 7 * sin(pi * t)
                + t * 4
                + 0.52 * j
                + sin(t * 7 + j * 0.49)
                - 2 * s
                + 2.6 * cos(t * 3),
            )
            + Z * 0.68,
            lambda t: 0.52 * sin(pi * t) ** 0.41,
            hair if j % 2 else strand,
            23,
        )
    for j in range(3):
        line(
            lambda t: wrinkle(
                s * (19 + 34 * t), 124 - 1.4 * s + sin(pi * t) * (7 + 4 * j) + j * 2
            ),
            lambda t: 0.55 * sin(pi * t),
            umber,
            24,
        )
        line(
            lambda t: wrinkle(s * (48 + 14 * t), 120 + (j * 7 - 3) * t),
            lambda t: 0.53 * sin(pi * t),
            umber,
            16,
        )
    line(
        lambda t: wrinkle(s * (9 + 7 * t), 153 - 1.7 * sin(pi * t)) + Z,
        lambda t: 1.63 * sin(pi * t) ** 0.57,
        soot,
        15,
    )
    line(
        lambda t: wrinkle(s * (17 + 24 * t), 151 + 36 * t),
        lambda t: 0.68 * sin(pi * t),
        umber,
        21,
    )
b.bone = "Jaw"


def mouth(t, v):
    u = t * 2 - 1
    y = 176 + 5 * u * u + 1.1 * u + 0.63 * sin(u * 6)
    return wrinkle(
        34 * u, y + v * (8.21 + 0.71 * cos(u * 11)) * sin(pi * t) ** 0.7
    ) + Z * (0.42 + sin(pi * t) * (1.3 + 0.82 * sin(abs(v) * pi)))


grid("Upper lip", lambda t, v: mouth(t, -v), 64, 12, lip)
grid("Lower lip", mouth, 64, 12, lip)
line(lambda t: mouth(t, 0) + Z * 0.731, lambda t: 0.79 * sin(t * pi) ** 0.5, soot, 43)
b.bone = "Head"
for s in (-1, 1):
    for j in range(5):
        line(
            lambda t: wrinkle(
                s * (3 + 52 * t), 67 + j * 6.4 + 3.4 * sin(t * 5.4 + j * 0.2)
            ),
            lambda t: 0.46 * sin(t * pi),
            umber,
            21,
        )
    for j in range(5):
        line(
            lambda t: wrinkle(
                s * (39 + 26 * t + j * 2), 147 + 53 * t + j * 6 - 18 * t * t
            ),
            lambda t: 0.41 * sin(t * pi),
            umber,
            17,
        )
    p = V((512 + s * 85, 153, 98))
    orb(p, 14, 22, 11, flesh, 16)
    line(lambda t: p + V((11 * cos(t * tau), 18 * sin(t * tau), 7)), 3.36, umber, 25)
    line(lambda t: p + V((8 * cos(t * tau), 10 * sin(t * tau), 10)), 2.69, flesh, 25)
    orb(p + D * 18 + Z * 11, 4, 5, 3, pearl)

# The plait crosses the nape and coils around the shingle bun. Braids
# carry three interleaved strands and thinner silver guard hairs.
b.bone = "Crown"
salt = enamel("Silver", (0.325, 0.245, 0.171))
pewter = enamel("Ash", (0.187, 0.139, 0.109))
smoke = enamel("Smoke", (0.072, 0.047, 0.034))


def scalp(t, v):
    a = t * tau
    q = v * (1.54 - 0.793 * cos(a) + 0.041 * sin(a * 9))
    r = (99 + 2 * sin(51 * a + v * 7)) * sin(q)
    return V((512 + r * sin(a), 120 - 115 * cos(q), 56 + r * 1.21 * cos(a)))


grid("Crown", scalp, 141, 41, smoke)
for s in (-1, 1):
    for j in range(68):
        a = j / 68
        p = V((512 + s * 3, 38 + 31 * a, 148 - 23 * a))
        q = V((512 + s * 83, 74 + 29 * a, 134 - 18 * a))
        path = curve(
            [
                p,
                q + V((-s * 28, -24, 22)),
                q,
                (512 + s * 94, 102 + 59 * a, 56),
                (512 + s * 65, 104 + 41 * a, -49),
            ]
        )
        line(
            path,
            lambda t: (1.9 + 0.3 * cos(t * 23 + j)) * sin(pi * t) ** 0.48,
            [smoke, pewter, salt, hair][j % 4],
            27,
        )
orb((476, 116, -44), 113, 83, 87, smoke, 38)
for j in range(3):
    for i in range(3):

        def plait(t):
            a = t * tau
            b = t * 14 * pi + i * tau / 3 + j
            r = 94 - 11 * j + 10 * cos(b)
            return V(
                (
                    474 + 1.09 * r * sin(a),
                    106 + r * 0.93 * cos(a),
                    -26 - 36 * j + 11 * sin(b) - 32 * sin(a),
                )
            )

        line(
            plait, lambda t: 15.9 + 1.7 * sin(89 * t), [pewter, smoke, hair][i], 109, 11
        )
        for k in range(6):
            line(
                lambda t: plait(t)
                + V((15 * cos(t * 19 + k), 15 * sin(t * 19 + k), -6.83)),
                1.53,
                salt if k % 3 else strand,
                96,
            )
for s in (-1, 1):
    b.bone = "Hair." + str(s)
    for j in range(38):
        a = j / 38
        line(
            lambda t: V(
                (
                    512 + s * (92 + 13 * a + 6 * sin(13 * t + a * 6)),
                    92 + t * (118 + 53 * a),
                    113 - 139 * t + 11 * cos(t * 12 + 5 * a),
                )
            ),
            (0.89, 0.07),
            salt if j % 2 else smoke,
            32,
        )
b.bone = "Crown"
# Separate short hairs interrupt the edge of each twist. A coil closes
# the bun over the centre pin at the nape.
for i in range(73):
    j = i % 3

    def filament(t):
        a = t * tau
        b = t * 14 * pi + (i % 11) * 0.13 + j * 2.15
        r = 94 - 11 * j + 18 * cos(b)
        return V(
            (
                474 + 1.09 * r * sin(a),
                106 + r * 0.93 * cos(a),
                -26 - 36 * j + 17 * sin(b) - 32 * sin(a) - 9,
            )
        )

    line(
        lambda t: filament(0.173 * t + i * 0.026),
        (0.96, 0.31),
        [salt, smoke, pewter][i % 3],
        23,
    )
for j in range(3):

    def coil(t):
        a = t * 5 * pi
        r = 56 * (1 - t) + 4 * sin(t * 71 + tau * j / 3)
        return V(
            (
                476 + r * sin(a),
                108 + r * cos(a),
                -127 + 7 * cos(t * 71 + tau * j / 3) - 21 * t,
            )
        )

    line(coil, (11, 7), [smoke, salt, pewter][j], 129, 8)
for s in (-1, 1):
    for i in range(94):
        a = i / 93
        path = curve(
            [
                (512 + s * rand(1, 12), rand(29, 50), rand(139, 167)),
                (512 + s * 46, 39 + 58 * a, 146 + 10 * cos(i)),
                (512 + s * 86, 73 + 61 * a, 117 + 9 * sin(i)),
                (512 + s * 101, 83 + 67 * a, 61),
                (512 + s * 90, 71 + 71 * a, -8),
            ]
        )
        line(
            lambda t: path(t)
            + V((3 * cos(13 * t + i), 4 * sin(16 * t + i), 2 * cos(13 * t + i))),
            (0.84, 0.31),
            [salt, smoke, strand, pewter][i % 4],
            27,
        )
# Hair across the centre parting sweeps out to the temples before
# wrapping around the plait. A few shorter tufts escape at the ears.
for s in (-1, 1):
    for j in range(92):
        a = j / 92

        def lock(t):
            p = scalp(s * t * 0.34, 1.0 - a * 0.88 + 0.021 * cos(t * 14 + j * 0.76))
            return p + V((s * sin(pi * t), -cos(t * 3), cos(t * 3))) * (
                3 + 1.51 * sin(j * 32)
            )

        line(
            lock,
            lambda t: (1.46 + 0.35 * sin(t * 13 + j)) * (1 - t**7),
            [smoke, strand, pewter, salt, hair][j % 5],
            35,
        )
    for i in range(19):
        line(
            lambda t: V(
                (
                    512 + s * (91 + 0.44 * i + 8 * sin(t * 6 + i)),
                    91 + t * (39 + 24 * sin(i)),
                    62 + 63 * cos(t * 2.7 + i * 0.06),
                )
            ),
            (0.81, 0.26),
            salt if i % 2 else smoke,
            27,
        )


# The red wrap is yarn dyed. Stagger alternating warp and weft to break
# up repeating highlights along the tall back of the shawl.
def weave_map():
    import numpy as np

    N = 512
    y, x = np.mgrid[:N, :N]
    rng = np.random.default_rng(812)
    fiber = (
        0.19 * np.sin(x * tau / 4 + 0.7 * np.cos(y * tau / 8))
        + 0.11 * np.sin(y * tau / 4)
        + 0.23 * rng.standard_normal((N, N))
    )
    warp = 0.13 * np.sin(x * tau / 128 + 0.81 * np.sin(y * tau / 256)) + 0.09 * np.sin(
        y * tau / 64
    )
    arr = np.zeros((N, N, 4), dtype=np.float32)
    arr[:, :, :3] = np.clip(
        (1 + fiber + warp)[:, :, None] * np.array([0.382, 0.065, 0.036]), 0, 1
    )
    arr[:, :, 3] = 1
    data = bpy.data.images.new("Kermes red", width=N, height=N, alpha=False)
    data.pixels.foreach_set(arr.ravel())
    data.update()
    data.pack()
    m = panel.copy()
    m.name = "Shingle wool"
    next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE").image = data
    return m


wool = weave_map()

b.bone = "Spine"


# The nape and wrists share the weathered cheek grain without inheriting
# either the shadows of the eyes or a painted rim from the reference.
def throat(t, v):
    a = t * tau
    y, d, w, h = rows(
        [
            (132, 68, 71, 80),
            (186, 63, 87, 99),
            (222, 46, 98, 115),
            (245, 42, 97, 113),
            (271, 32, 122, 126),
            (335, 14, 155, 144),
        ],
        v,
    )
    fold = (
        1.93 * sin(0.24 * y + 2 * cos(a * 4)) * peak(y, 239, 21)
        + 2.1 * sin(a * 9 + v * 6)
    ) * max(cos(a), 0)
    return V((512 + w * sin(a), y, d + (h + fold) * cos(a)))


grid(
    "Neck",
    throat,
    87,
    54,
    weather,
    lambda t, v: (128 + 66 * sin(t * tau), 504 + 818 * v),
)


def gown(t, v):
    a = t * tau
    y, r, h = rows(
        [
            (182, 88, 109),
            (216, 114, 124),
            (237, 132, 133),
            (263, 158, 145),
            (314, 195, 171),
            (368, 227, 193),
            (422, 239, 205),
            (488, 233, 213),
            (542, 222, 199),
            (619, 235, 201),
            (671, 259, 228),
        ],
        v,
    )
    f = 6 * sin(21 * a + v * 6) + 3 * cos(38 * a - 7 * v) + 4 * sin(v * 51 + 8 * a)
    return V(
        (
            512 + (r + f) * sin(a),
            y + 111 * max(0, cos(a)) ** 3 * (1 - v) ** 5,
            16 + (h + f) * cos(a),
        )
    )


grid("Undergown", gown, 141, 63, wool, lambda t, v: (1024 * t, 1526 * v))
# Stripes turn over the folded edge of the wrap. A twelfth of the
# circumference follows each hem bone, with the waist held by the spine.
b.bone = "Fold.0"


def drape(t, v):
    a = t * tau
    f = 18 * cos(17 * a + 3 * v) + 7 * sin(33 * a - 6 * v) + 4 * sin(52 * a + 17 * v)
    r = 211 + 109 * v + 31 * sin(v * pi) + f
    return V(
        (
            512 + r * sin(a),
            558 + v * (787 + 17 * cos(17 * a) + 11 * sin(38 * a) - 36 * cos(a)),
            -13 * v + (r - 17) * cos(a),
        )
    )


grid(
    "Kirtle",
    drape,
    189,
    58,
    panel,
    lambda t, v: (417 + 33 * sin(t * tau * 3), 1020 + 298 * v),
)
for i in range(141):
    p = drape(i / 141, 1)
    line(
        [p - D * 8, p, p + D * rand(3, 26) + X * rand(-8, 8)],
        (rand(1, 4), 0.12),
        hair if i % 2 else umber,
        6,
    )
for s in (-1, 1):

    def wrap(t, v):
        a = 0.29 + 2.91 * t + 0.16 * cos(v * 4 + t * 3)
        q = v * (0.49 + 0.181 * sin(t * 4) + 0.041 * sin(t * 23) + 0.054 * cos(t * 59))
        p = drape(s * a / tau, q)
        r = 39 + 11 * sin(9 * a + 4 * v) + 7 * cos(22 * a + v * 8)
        return p + V((s * r * sin(a), 17 * sin(t * 7), r * cos(a)))

    def weave(t, v):
        if s > 0 and t < 0.31:
            return (654 + 379 * t + 44 * v, 737 + 314 * v)
        return (282 + 19 * sin(t * 19), 937 + 190 * v)

    grid("Tartan", wrap, 92, 41, panel, weave)
    for i in range(63):
        p = wrap(i / 63, 1)
        line(
            [p - D * 8, p, p + D * rand(7, 49)],
            (rand(1.1, 4.2), 0.06),
            dentin if s > 0 else umber,
            7,
        )
b.bone = "Spine"


def belt(t, v):
    a = t * tau
    return V(
        (
            512 + 272 * sin(a),
            554 + 79 * v - 29 * sin(a) + 5 * sin(14 * a),
            8 + 264 * cos(a),
        )
    )


grid("Hide", belt, 89, 13, panel, lambda t, v: (405 + 54 * sin(t * tau), 560 + 32 * v))
twine = enamel("Hemp", (0.248, 0.139, 0.062))
for j in (0, 1):
    line(lambda t: belt(t, j), 4.1, twine, 119)
    for i in range(3):
        line(
            lambda t: belt(t, 0.22 + 0.56 * j)
            + V((sin(t * tau), 0, cos(t * tau))) * (7 + 6 * sin(174 * t + i * tau / 3))
            + D * 6 * cos(t * 174 + i * tau / 3),
            6.11,
            [twine, dentin, umber][i],
            193,
        )


def shell(p, r):
    def fan(t, v):
        a = 2.17 * (t - 0.5)
        f = r * v * (0.927 + 0.039 * cos(t * tau * 11))
        return p + V(
            (
                f * sin(a),
                f * cos(a),
                v * 3 + r * (0.2 * sin(v * pi) + 0.047 * v * cos(t * tau * 11)),
            )
        )

    grid("Cockle", fan, 57, 11, ivory)
    for i in range(12):
        line(lambda t: fan(i / 11, t), (0.36, 1.06), pearl, 12)
    line(lambda t: fan(t, 1), 1.35, gold, 52)


def knot(p, r):
    for j in range(3):

        def clover(t):
            a = t * tau + j * tau / 3
            return p + V(
                (
                    sin(a) * (r + 12 * cos(3 * a)),
                    cos(a) * (r + 12 * cos(3 * a)),
                    11 * sin(6 * a) + j * 3,
                )
            )

        line(clover, 4.95, [twine, ivory, dentin][j], 71, 7)


def rope(path, r, n):
    for j in range(3):
        line(
            lambda t: path(t)
            + (X * sin(t * 45 + j * tau / 3) + Z * cos(t * 45 + j * tau / 3))
            * r
            * 0.51,
            r * 0.62,
            [twine, ivory, dentin][j],
            n,
        )


for i in range(4):
    b.bone = f"Charm.{i}"
    p = V((437 + 79 * i, 615 - 14 * i, 279 - 17 * abs(i - 1)))
    h = [224, 191, 289, 215][i]
    path = curve(
        [p - D * 28 - Z * 18, p + Z * 9, p + V((7, 0.47 * h, 39)), p + V((-7, h, 63))]
    )
    rope(path, 8.75, 61)
    knot(path(0.58), 13)
    if i == 2:
        for j in range(5):
            line(
                lambda t: path(0.81) + V((13 * cos(t * tau), 5 * j, 14 * sin(t * tau))),
                3.56,
                twine,
                27,
            )
    else:
        shell(path(1), 47 if i == 1 else 38)
    for j in range(3):
        a = 0.65 * i + j * 0.49

        def kelp(t, v):
            return p + V(
                (
                    -87 + 33 * sin(8 * v + a) + t * (17 + 9 * cos(v * 22)),
                    v * (421 + 51 * j),
                    53 * v + 18 * cos(17 * v + t * 4) + 16,
                )
            )

        if i == 0:
            grid(
                "Wrack", kelp, 11, 46, panel, lambda t, v: (358 + 11 * t, 842 + 244 * v)
            )
b.bone = "Tin"
p = V((257, 721, 223))
line(
    lambda t: p + V((41 * cos(t * pi), -83 * sin(t * pi), -37 * sin(pi * t))),
    4.16,
    brass,
    36,
)


def tin(t, v):
    a = t * tau
    return p + V((41 * sin(a) - 36 * v, 109 * v + 14 * sin(a), 41 * cos(a)))


grid(
    "Tobacco", tin, 52, 16, panel, lambda t, v: (219 + 22 * sin(t * tau), 737 + 63 * v)
)
for j in (0, 0.08, 0.88, 1):
    line(lambda t: tin(t, j), 3.3, coal if j in (0, 1) else brass, 44)
for j in (0, 1):
    grid(
        "Base",
        lambda t, v: tin(t, j).lerp(p + V((-36 * j, 109 * j, 0)), v),
        42,
        4,
        iron,
    )
amber = enamel("Amber", (0.369, 0.099, 0.012), 0.11, 0.22)
for h in (0, 1):

    def chain(t):
        return p + V(
            (
                83 + 36 * cos(t * pi) + 21 * h,
                -95 + sin(pi * t) * (157 + 47 * h),
                17 + 74 * sin(pi * t),
            )
        )

    line(chain, 2.76, brass, 43)
    for j in range(21):
        orb(chain((0.23 + j) / 21), 7, 8, 7, amber, 10)
# A single continuous shawl falls almost to the hem across her back.
b.bone = "Shawl"


def mantle(t, v):
    a = t * tau
    rear = (1 - cos(a)) / 2
    r = 116 + 189 * sin(min(1, v * 2.6) * pi / 2) + 73 * v * rear
    f = (
        8 * cos(11 * a + 8 * v)
        + 6 * sin(19 * a - 3 * v)
        + 9 * cos(49 * v + 13 * cos(a))
    )
    y = 192 + 47 * cos(a) + v * (232 + 559 * rear + 26 * cos(a * 3) + 23 * cos(16 * a))
    return V((512 + (r + f) * sin(a), y, 22 + (r * 0.876 + f) * cos(a) - 64 * rear * v))


grid("Oxide wool", mantle, 159, 81, wool, lambda t, v: (2048 * t, 1884 * v))
for j in range(4):
    line(lambda t: mantle(t, 0.038 * j + 0.01), 3.34, wine if j % 2 else russet, 107)
for i in range(178):
    p = mantle(i / 178, 1)
    line(
        [p - D * 8, p, p + D * rand(19, 68) + X * rand(-12, 12)],
        (rand(1.11, 3.36), 0.06),
        wine if i % 3 else umber,
        9,
    )

# A line of fishbone stitch follows the irregular fall. A crossed red
# binding closes the two sides under the shell clasp.
oxblood = enamel("Madder", (0.131, 0.015, 0.006))
for v in (0.849, 0.901, 0.923, 0.96):
    line(lambda t: mantle(t, v), 2.57, oxblood if v < 0.92 else russet, 231)
for i in range(119):
    for j in (-1, 1):
        line(
            lambda t: mantle((i + 0.47 + j * 0.421 * t) / 119, 0.862 + 0.033 * t),
            1.25,
            twine,
            7,
        )
for s in (-1, 1):

    def lapel(t, v):
        a = s * (0.362 - 0.453 * t)
        p = mantle(a / tau, 0.037 + 0.211 * t + 0.116 * v)
        return p + V((21 * sin(a), 0, (21 + 8 * sin(v * 15)) * cos(a)))

    grid("Overlap", lapel, 48, 21, wool, lambda t, v: (1024 * t, 246 * v))
    line(lambda t: lapel(t, 0), 2.76, oxblood, 54)
shell(V((473, 258, 283)), 57)

# Sleeve mouth hangs from the elbow. A continuous arm surface passes
# through the wrist into the heel of the hand and across the knuckles.
for s, (shoulder, elbow, wrist) in arms.items():
    k = "." + str(s)
    a, e, w = map(V, (shoulder, elbow, wrist))
    b.bone = "Arm" + k
    path = curve([a - X * s * 46, a, a.lerp(e, 0.5) + X * s * 23, e, e + D * 51])
    baton(
        path,
        lambda t, v: 63
        + 29 * sin(pi * t)
        + 9 * cos(tau * 13 * v + 6 * t)
        + 8 * sin(36 * t + v * tau * 5),
        lambda t, v: (1024 * t, 1536 * v),
        41,
        51,
        wool,
    )
    b.bone = "Ruff" + k

    def flare(u, v):
        a = tau * u
        r = 71 + 43 * v + 9 * sin(13 * a + v * 5)
        return e + V((r * sin(a), -59 + v * (116 + 52 * cos(a)), r * cos(a) + 11 * v))

    grid(
        "Sleeve",
        flare,
        79,
        23,
        panel,
        lambda t, v: (792 + 14 * sin(3 * t * tau), 461 + 89 * v),
    )
    for j in (0, 1):
        line(lambda t: flare(t, 0.918 + j * 0.08), 3.11, dentin if j else umber, 71)
    b.bone = "Forearm" + k
    h = cord((s + 1) * 0.5)
    path = curve(
        [
            e - Z * 43 + D * 11,
            e,
            e.lerp(w, 0.38) + D * 16,
            w.lerp(e, 0.22),
            w,
            w.lerp(h, 0.531),
            h + X * s * 8,
            h - X * s * 15,
        ]
    )

    def width(t, v):
        (r,) = rows([(31,), (60,), (59,), (35,), (32,), (39,), (43,), (24,)], t)
        return r + 1.17 * cos(v * tau * 9 + 2 * t) + 1.27 * sin(45 * t + v * 7)

    baton(
        path,
        width,
        lambda t, v: (128 + 78 * sin(tau * v), 317 + 921 * t),
        53,
        36,
        weather,
    )
    b.bone = "Hand" + k
    for j in range(4):
        q = h + D * (j - 1.5) * 18
        path = curve(
            [
                q + X * s * 17 - Z * 13,
                q + X * s * 27 + Z * 19,
                q + X * s * 7 + Z * 41,
                q - X * s * 19 + Z * 39,
                q - X * s * 29 + Z * 17,
            ]
        )
        baton(
            path,
            lambda t, v: 11.4 - 3.3 * t + 1.11 * sin(t * 14),
            lambda t, v: (119 + 54 * sin(v * tau), 411 + 627 * t),
            25,
            12,
            weather,
        )
        orb(path(1), 8.5, 7.4, 8.2, flesh, 11)
        orb(path(0.89) - X * s * 7, 4, 6.5, 6, dentin, 10)
        for u in (0.43, 0.65):
            line(lambda t: path(u) + V((t * 5 - 3, 14 * t - 7, 8.47)), 0.79, umber, 7)
    path = curve(
        [
            w + X * s * 12,
            h + X * s * 9 - D * 31,
            h - X * s * 18 - D * 43 + Z * 18,
            h - X * s * 36 - D * 25 + Z * 31,
        ]
    )
    baton(
        path,
        lambda t, v: 16 - 5 * t,
        lambda t, v: (128 + 42 * sin(tau * v), 506 + 714 * t),
        22,
        13,
        weather,
    )
    orb(path(1), 10, 11, 10, flesh, 15)
    orb(path(0.94) + Z * 9, 8, 7, 3, dentin, 11)
    b.bone = "Foot" + k
    p = V((512 + s * 211, 1370, -s * 35))
    line([p - D * 264, p], (61, 42), velvet, 23, 15)

    def shoe(t, v):
        a = t * tau
        y, r, f, h = rows(
            [
                (1300, 42, 0, 43),
                (1373, 46, 2, 53),
                (1408, 47, 21, 72),
                (1417, 51, 56, 106),
                (1446, 54, 63, 122),
                (1461, 55, 62, 124),
                (1476, 56, 61, 125),
                (1476, 0.1, 61, 0.1),
            ],
            v,
        )
        d = f + h * cos(a)
        return V((p.x + r * sin(a) + s * 0.21 * d, y, p.z + d))

    grid(
        "Last",
        shoe,
        47,
        21,
        panel,
        lambda t, v: (245 + 21 * sin(t * tau), 1424 + 75 * v),
    )
    line(lambda t: shoe(t, 0.746), 4.63, coal, 45, 8)
    for i in range(6):
        for j in (0, 1):
            line(
                lambda t: shoe(
                    (t - 0.5) * 0.189, 0.076 + i * 0.045 + 0.044 * (t if j else 1 - t)
                )
                + Z * 4,
                2.63,
                twine,
                13,
            )
# Two wet knots on the single cord returned from the winter watch.
b.bone = "Cord.0"
for j in range(3):
    line(
        lambda t: cord(t)
        + V((0, 6 * cos(t * 101 + j * tau / 3), 6 * sin(t * 101 + j * tau / 3))),
        6.73,
        [twine, ivory, dentin][j],
        212,
        8,
    )
for i in (5, 12):
    b.bone = f"Cord.{i}"
    p = cord(i / 16)
    knot(p, 21)
    for j in range(3):
        line(
            lambda t: p
            + V((18 * cos(t * tau), 33 * sin(t * tau), 22 * cos(t * tau) + j * 4)),
            5.11,
            twine if j else ivory,
            37,
        )
    for j in range(2):
        q = p + D * (52 + 24 * j) + X * (j * 15 - 7)
        line([q - D * 32, q], (1.9, 0.58), pearl, 7)
        orb(q, 2.8, 6, 2.8, pearl)
# Dark splices are held by opposing turns of waxed twine. No hard seam
# cuts across the fingers or the forearm when the cord opens out.
for i in (2, 14):
    b.bone = f"Cord.{i}"
    p = cord(i / 16)
    for j in range(4):
        line(
            lambda t: p
            + V(
                (3.01 * j - 4 + 3 * sin(t * tau), 12 * cos(t * tau), 12 * sin(t * tau))
            ),
            1.83,
            umber if j % 2 else gold,
            26,
        )


def ease_at(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


finish(body, rig, None)
groups = body.vertex_groups


def weigh(v, label, parts):
    groups[label].remove([v.index])
    for name, amount in parts:
        if amount > 1e-6:
            group = groups.get(name) or groups.new(name=name)
            group.add([v.index], amount, "REPLACE")


for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    x, y, d = (v.co.x * S, 1476 - v.co.z * S, -v.co.y * S)
    if label == "Fold.0":
        f = (atan2(x, d) % tau) * 12 / tau
        i = int(f)
        h = ease_at((y - 431) / 708)
        parts = [
            ("Spine", 1 - h),
            (f"Fold.{i}", h * (1 - f + i)),
            (f"Fold.{(i+1)%12}", h * (f - i)),
        ]
        weigh(v, label, parts)
    elif label == "Jaw":
        a = ease_at((y - 165) / 20)
        weigh(v, label, [("Head", 1 - a), ("Jaw", a)])
    elif label == "Cord.0":
        u = max(0, min(15.999, (x + 279.5) * 16 / 559))
        i = int(u)
        weigh(v, label, [(f"Cord.{i}", 1 - u + i), (f"Cord.{i+1}", u - i)])
    elif label.startswith("Forearm."):
        s = 1 if label.endswith(".1") else -1
        w = world(arms[s][-1])
        e = world(arms[s][1])
        along = (v.co - w).dot((w - e).normalized())
        h = ease_at((along + 0.066) / 0.112)
        weigh(v, label, [(label, 1 - h), (f"Hand.{s}", h)])

counts = dict(Idle=107, Move=44, Attack=80, Hit=21, Victory=97, Yield=76)


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    breath = idle * sin(p)
    scent = beat("Idle", 0.084, 0.296, 0.458, 0.842)
    wink = beat("Idle", 0.374, 0.401, 0.428, 0.477) + beat(
        "Idle", 0.709, 0.746, 0.782, 0.812
    )
    move = float(name == "Move")
    step = move * sin(p)
    sway = move * cos(p)
    weigh = beat("Attack", 0.019, 0.234, 0.274, 0.423)
    present = beat("Attack", 0.173, 0.406, 0.435, 0.533)
    cast = beat("Attack", 0.402, 0.5375, 0.5375, 0.865)
    recoil = beat("Attack", 0.598, 0.738, 0.776, 0.953)
    pant = beat("Attack", 0.771, 0.867, 0.908, 0.993)
    hurt = beat("Hit", 0.002, 0.195, 0.276, 0.671)
    gasp = beat("Hit", 0.19, 0.421, 0.565, 0.981)
    toast = beat("Victory", 0.067, 0.411, 0.686, 0.942)
    sip = beat("Victory", 0.267, 0.421, 0.502, 0.663)
    cackle = beat("Victory", 0.514, 0.724, 0.838, 0.978)
    fail = beat("Yield", 0.013, 0.21, 0.392, 0.594)
    kneel = beat("Yield", 0.206, 0.879)
    sink = beat("Yield", 0.463, 0.978)
    shift = V(
        (
            0.015 * breath
            + 0.049 * sway
            - 0.089 * weigh
            + 0.063 * present
            - 0.036 * cast
            + 0.063 * hurt
            + 0.056 * toast
            - 0.034 * cackle
            - 0.091 * fail
            - 0.057 * kneel,
            -0.022 * scent
            - 0.023 * step
            + 0.066 * weigh
            - 0.066 * present
            - 0.139 * cast
            + 0.069 * recoil
            + 0.086 * hurt
            - 0.053 * toast
            + 0.09 * sink,
            -0.028 * step**2
            + 0.011 * breath
            - 0.034 * scent
            - 0.062 * weigh
            + 0.037 * present
            - 0.092 * cast
            - 0.036 * pant
            - 0.035 * gasp
            + 0.031 * toast
            - 0.059 * cackle
            - 0.104 * fail
            - 0.279 * kneel,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.024 * breath
        + 0.062 * move
        + 0.124 * scent
        - 0.141 * weigh
        - 0.152 * present
        + 0.227 * cast
        - 0.172 * recoil
        + 0.075 * pant
        - 0.221 * hurt
        + 0.115 * gasp
        - 0.158 * toast
        + 0.207 * sip
        + 0.105 * cackle
        - 0.138 * fail
        + 0.332 * sink
    )
    spin = (
        0.054 * breath
        + 0.163 * step
        - 0.166 * scent
        - 0.242 * weigh
        + 0.174 * present
        - 0.053 * cast
        + 0.258 * hurt
        - 0.148 * toast
        + 0.209 * cackle
        + 0.173 * fail
        - 0.104 * sink
    )
    spine = (
        Q(Z, spin)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.041 * sway
            + 0.078 * weigh
            - 0.047 * present
            + 0.132 * hurt
            - 0.092 * toast
            + 0.221 * fail
            - 0.132 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            0.116
            + 0.042 * breath
            - 0.183 * step
            + 0.331 * scent
            + 0.209 * weigh
            - 0.117 * present
            + 0.054 * cast
            - 0.162 * hurt
            + 0.161 * toast
            - 0.297 * cackle
            + 0.19 * fail
            + 0.088 * sink,
        )
        @ Q(
            X,
            -0.076
            - 0.051 * breath
            - 0.046 * move
            - 0.064 * scent
            + 0.059 * weigh
            - 0.026 * present
            - 0.192 * cast
            + 0.038 * hurt
            - 0.053 * gasp
            - 0.097 * toast
            + 0.074 * sip
            - 0.085 * cackle
            - 0.157 * fail
            + 0.065 * sink,
        ),
    )
    key(
        "Lid",
        Q(),
        -Z
        * (0.0043 * wink + 0.0031 * cast + 0.004 * hurt + 0.0041 * sip + 0.0037 * sink),
    )
    key(
        "Jaw",
        Q(
            X,
            0.017 * (idle + breath)
            + 0.027 * move
            + 0.034 * scent
            + 0.046 * present
            + 0.069 * cast
            + 0.059 * hurt
            + 0.032 * toast
            + 0.034 * cackle * (1 + sin(p * 8))
            + 0.053 * fail,
        ),
    )
    key(
        "Crown",
        Q(
            Z,
            0.034 * breath
            + 0.07 * step
            - 0.036 * weigh
            - 0.061 * cast
            + 0.104 * gasp
            + 0.058 * toast
            + 0.048 * fail,
        )
        @ Q(Y, 0.044 * sway + 0.034 * cast + 0.067 * hurt + 0.117 * sink),
    )
    # The left fist measures slack against the right. Both hands close
    # over the knots before the recoil. Solve each elbow to the new grip.
    key(
        "Tin",
        Q(Y, 0.13 * breath + 0.24 * step - 0.341 * cast + 0.191 * hurt - 0.19 * toast)
        @ Q(X, -pitch * 0.81),
    )
    key(
        "Shawl",
        Q(X, -0.173 * pitch + 0.026 * breath - 0.041 * move) @ Q(Y, 0.031 * sway),
    )
    for j in range(4):
        key(
            f"Charm.{j}",
            Q(
                X,
                -0.067 * breath
                + 0.15 * move * sin(p + j * 0.6)
                - 0.331 * cast
                + 0.21 * hurt
                + 0.161 * toast
                - 0.243 * kneel,
            )
            @ Q(Y, 0.069 * step + 0.031 * sin(2 * p + j)),
        )
    shifts = {}
    for s, (shoulder, elbow, wrist) in arms.items():
        k = "." + str(s)
        a, e, w = map(world, (shoulder, elbow, wrist))
        origin = world(column) + shift + spine @ (a - world(column))
        target = (
            w
            + shift
            + V(
                (
                    s
                    * (
                        0.017 * breath
                        - 0.031 * step
                        - 0.062 * scent
                        - 0.148 * weigh
                        - 0.107 * present
                        + 0.059 * cast
                        - 0.136 * hurt
                        - 0.093 * toast
                        - 0.17 * sink
                    ),
                    0.019 * breath
                    + 0.046 * step * s
                    + 0.098 * weigh
                    - 0.041 * present
                    - 0.078 * cast
                    + 0.056 * hurt
                    - 0.052 * toast
                    + 0.017 * sink,
                    0.022 * breath * s
                    + 0.033 * sway * s
                    + 0.107 * scent * s
                    - 0.139 * weigh * s
                    + 0.136 * present
                    - 0.151 * cast * s
                    + 0.087 * recoil * s
                    + 0.132 * hurt * s
                    + 0.149 * toast
                    + 0.091 * sip * s
                    - 0.094 * fail
                    - 0.278 * kneel,
                )
            )
        )
        u = e - a
        v = w - e
        goal = spine.inverted() @ (target - origin)
        axis = goal.normalized()
        dist = max(
            abs(u.length - v.length) + 0.0001,
            min(goal.length, u.length + v.length - 0.0001),
        )
        along = (u.length_squared - v.length_squared + dist**2) / (2 * dist)
        prefer = (u + v).rotation_difference(goal) @ u
        mid = axis * along + (prefer - axis * axis.dot(prefer)).normalized() * sqrt(
            max(1e-9, u.length_squared - along**2)
        )
        upper = u.rotation_difference(mid)
        lower = v.rotation_difference(axis * dist - mid)
        key("Arm" + k, upper)
        key("Forearm" + k, upper.inverted() @ lower)
        shifts[s] = origin + spine @ (axis * dist) - w
        key("Hand" + k, Q(), shifts[s])
        key("Hair" + k, Q(X, -pitch * 0.31 + 0.09 * step - 0.15 * cast + 0.074 * hurt))
        key(
            "Ruff" + k,
            (spine @ upper).inverted()
            @ Q(
                X,
                0.032 * breath
                + 0.143 * step
                - 0.18 * cast
                + 0.21 * hurt
                - 0.147 * toast,
            ),
        )

        lift = max(0, s * sway)
        key(
            "Foot" + k,
            Q(),
            V(
                (
                    0.019 * lift * s,
                    -0.156 * step * s,
                    0.088 * lift,
                )
            )
            - shift,
        )
    for j in range(12):
        a = tau * j / 12
        drape = idle * sin(p + a) + move * sin(p - 2 * a)
        key(
            f"Fold.{j}",
            Q(
                Z,
                0.008 * drape
                + 0.064 * weigh
                - 0.083 * cast
                + 0.056 * hurt
                + 0.069 * cackle
                - 0.079 * kneel,
            ),
            V(
                (
                    0.021 * drape - 0.065 * cast,
                    -0.103 * step * sin(a)
                    - 0.117 * cast
                    + 0.052 * toast
                    + 0.097 * sink,
                    0.024 * move * (1 + sin(a + p)) + 0.031 * cast * (1 + cos(a)),
                )
            )
            - shift,
        )
    for i in range(17):
        u = i / 16
        arc = sin(pi * u)
        travel = shifts[-1].lerp(shifts[1], u) + arc * V(
            (
                0.017 * step - 0.077 * weigh + 0.051 * present,
                -0.163 * cast - 0.049 * hurt - 0.061 * sip - 0.034 * recoil,
                0.018 * sin(2 * p - u * 5)
                - 0.141 * weigh
                - 0.106 * present
                + 0.099 * cast
                - 0.129 * hurt
                - 0.115 * toast
                - 0.153 * sink,
            )
        )
        key(
            f"Cord.{i}",
            Q(Y, arc * (0.09 * sin(2 * p - u * 4) + 0.32 * cast - 0.24 * recoil)),
            travel,
        )


bake(rig, counts.values(), pose)
