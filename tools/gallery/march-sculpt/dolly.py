"""Dolly Warmwell. Build in Blender 4.3 with -- output/model.glb.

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
rig = bpy.data.objects.new("Dolly", bpy.data.armatures.new("Widow of the Ninth Mile"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("The missing guest", bpy.data.meshes.new("Dolly"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(4304)
rand = rng.uniform
panel = paint(
    "Dolly's register",
    Path(__file__).resolve().parents[3]
    / "site/factions/mile_widows/dolly_warmwell.png",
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
S = 790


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
flesh = enamel("Warm flesh", (0.175, 0.057, 0.027))
umber = enamel("Under eye", (0.103, 0.031, 0.019))
white = enamel("Age clouded eyes", (0.175, 0.111, 0.085), rough=0.26)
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
joint("Keys", (367, 603, 199), "Spine")
joint("Ticket", (652, 597, 204), "Spine")
bowl = (512, 476, 487)
joint("Bowl", bowl)
joint("Broth", (512, 415, 487), "Bowl")
arms = {}
for s in (-1, 1):
    k = "." + str(s)
    sh, el, wr = arms[s] = (
        (512 + s * 198, 309, 29),
        (512 + s * 342, 525, 168),
        (512 + s * 169, 452, 423),
    )
    joint("Arm" + k, sh, "Spine")
    joint("Forearm" + k, el, "Arm" + k)
    joint("Hand" + k, wr, "Bowl")
    joint("Foot" + k, (512 + s * 143, 1370, -s * 56), "Root")
    joint("Hair" + k, (512 + s * 92, 131, 94), "Head")
    joint("Ruff" + k, el, "Arm" + k)
for i in range(12):
    joint(f"Fold.{i}", column, "Root")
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


# A broad chin and a soft jowl around the small mouth. Brow, orbital
# hollow, nasolabial grooves and nose share the closed cranial surface.
features = [
    (21, 1, 55, 1),
    (25, 38, 58, 52),
    (40, 63, 61, 78),
    (57, 76, 65, 92),
    (76, 83, 69, 101),
    (97, 87, 74, 104),
    (121, 89, 75, 103),
    (137, 93, 78, 106),
    (151, 92, 80, 108),
    (164, 88, 84, 107),
    (177, 83, 84, 106),
    (191, 76, 86, 103),
    (205, 63, 96, 97),
    (217, 48, 112, 82),
    (226, 31, 123, 61),
    (231, 16, 129, 39),
    (234, 1, 134, 2),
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
    d = 6 * peak(u, 33, 24) * peak(y, 103 - 4 * sin(u * 0.06), 9) - 8 * peak(
        u, 33, 17
    ) * peak(y, 121, 10)
    d += 11 * peak(u, 50, 19) * peak(y, 146, 17) + 5 * peak(u, 43, 12) * peak(
        y, 168, 27
    )
    d += 11 * peak(x, 0, 12) * peak(y, 126, 29) + 18 * peak(x, -1, 15) * peak(
        y, 145, 12
    )
    d += 14 * peak(u, 14, 7) * peak(y, 150, 6) - 3 * peak(x, 0, 4) * peak(y, 161, 7)
    d -= 3.7 * peak(u, 18 + 0.721 * (y - 153), 2.7) * peak(y, 170, 15)
    d += 4 * peak(x, 0, 22) * peak(y, 176, 10) - 3 * peak(x, 0, 18) * peak(y, 190, 5)
    d += 6 * peak(x, 0, 26) * peak(y, 204, 10) - 4 * peak(y, 217 - 0.003 * u * u, 3.4)
    d += 0.61 * sin(y * 0.79 + cos(x * 0.099)) * peak(y, 81, 13) + 0.33 * sin(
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
    fields[:, :, 0] = 0.406 + tone + 0.092 * blush
    fields[:, :, 1] = 0.229 + tone * 0.89 + 0.016 * blush
    fields[:, :, 2] = 0.15 + tone * 0.841 + 0.013 * blush
    fields[:, :, 3] = 1
    data = bpy.data.images.new(
        "Age spots and weather · Warmwell", width=W, height=H, alpha=False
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
lip = enamel("Rosewood", (0.174, 0.047, 0.025), rough=0.691)
for s in (-1, 1):

    def eye(t, v):
        return wrinkle(
            s * (19 + 26 * t),
            121 - 1.4 * s - 2 * t + (v * 9 - 4.9) * sin(pi * t) ** 0.68,
        ) + Z * (1.2 + 4 * sin(pi * t))

    grid("Eye", eye, 28, 11, white)
    p = eye(0.49, 0.51)
    orb(p, 5.79, 5.76, 2.68, glass, 21)
    orb(p + Z * 2.53, 3.15, 3.21, 1.13, soot, 18)
    orb(p + Z * 3.62 - X * 1.33 - D * 1.41, 0.84, 0.71, 0.641, pearl)
    for j in (0, 1):
        b.bone = "Head" if j else "Lid"

        def lid(t, v):
            a = eye(t, j)
            q = wrinkle(a.x - 512, a.y + (2 * j - 1) * 9)
            return a.lerp(q, v) + Z * (1.24 * sin(v * pi) + 0.73)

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
                s * (14 + 43 * t),
                106
                - 5 * sin(pi * t)
                + t * 4
                + 0.52 * j
                + sin(t * 7 + j * 0.49)
                - 2 * s,
            )
            + Z * 0.68,
            lambda t: 0.423 * sin(pi * t) ** 0.41,
            strand if j == 2 else hair,
            23,
        )
    for j in range(2):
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
        lambda t: 1.423 * sin(pi * t) ** 0.57,
        soot,
        15,
    )
    line(
        lambda t: wrinkle(s * (17 + 24 * t), 151 + 36 * t),
        lambda t: 0.68 * sin(pi * t),
        umber,
        21,
    )
    p = V((512 + s * 86, 165, 106))
    orb(p, 13, 24, 12, flesh, 23)
    line(
        lambda t: p + V((s * 11 * cos(t * tau), 21 * sin(t * tau), 7)), 2.37, blush, 36
    )
    line(
        lambda t: p + V((s * 11 * cos(t * tau), 33 + 17 * sin(t * tau), 11)),
        2.13,
        gold,
        36,
    )
    orb(p + D * 16 + Z * 11, 3, 4, 3, gold)
b.bone = "Jaw"


def mouth(t, v):
    u = t * 2 - 1
    y = 176 - 6 * u * u - 1.72 * u + 0.423 * sin(u * 9)
    return wrinkle(
        30 * u, y + v * (8.2 + 1.22 * cos(u * 11)) * sin(pi * t) ** 0.7
    ) + Z * (0.42 + sin(pi * t) * (1.4 + 1.32 * sin(abs(v) * pi)))


grid("Upper lip", lambda t, v: mouth(t, -v), 64, 12, lip)
grid("Lower lip", mouth, 64, 12, lip)
line(lambda t: mouth(t, 0) + Z * 0.731, lambda t: 0.91 * sin(t * pi) ** 0.5, soot, 43)

# The black cap is gathered into a deep scalloped edge. Following the
# pleats by arc length keeps each embroidered eyelet on the surface.
b.bone = "Crown"


def cap(t, v):
    a = t * tau
    q = v * (2.03 - 0.981 * cos(a) + 0.059 * sin(23 * a))
    r = (138 + 6 * cos(31 * a + v * 6) + 9 * sin(9 * a + v * 4) + 16 * v**6) * sin(q)
    return V(
        (
            512 + r * sin(a),
            126 - 122 * cos(q) + 5 * sin(36 * a) * v,
            47 + r * 1.18 * cos(a),
        )
    )


grid(
    "Gathered silk",
    cap,
    189,
    38,
    panel,
    lambda t, v: (319 + 8 * sin(t * tau * 3), 137 + 56 * v),
)
for i in range(66):
    line(
        lambda t: cap(
            (i + 0.5 + 0.59 * sin(t * tau)) / 66, 0.953 + 0.043 * cos(t * tau)
        ),
        1.14,
        satin,
        18,
    )
for j in (0, 1):
    line(lambda t: cap(t, 0.89 + j * 0.1), 2.17, soot, 189)
for s in (-1, 1):
    b.bone = "Hair." + str(s)
    for j in range(20):
        h = j / 19

        def curl(t):
            r = 14 * (1 - t * 0.41)
            a = t * 16 + 2 * j
            return V(
                (
                    512 + s * (77 + 18 * h + 18 * sin(pi * t) + r * sin(a)),
                    62 + t * (152 + 37 * sin(j)),
                    142 - 154 * h + r * cos(a),
                )
            )

        line(curl, lambda t: 12 * (1 - t**5), hair, 33, 9)
        for k in range(4):
            line(
                lambda t: curl(t)
                + V((s * 10 * cos(k * 0.85), 0.5, 10 * sin(k * 0.85))) * (1 - t**5),
                (0.92, 0.29),
                strand if (j + k) % 4 == 0 else velvet,
                31,
            )
    b.bone = "Head"
    for i in range(25):
        a = i * 0.14
        line(
            lambda t: V(
                (
                    512 + s * (9 + 69 * t + 3 * sin(12 * t + a)),
                    50 + 7 * cos(t * 11 + a) + 47 * t**2 + i * 0.82,
                    161 - 31 * t + 8 * sin(t * 11 + a),
                )
            ),
            (2.46, 0.26),
            strand if i % 7 == 0 else hair,
            28,
        )
# Fine silvered curls escape the heavier rope locks at the temples.
for s in (-1, 1):
    b.bone = "Hair." + str(s)
    for i in range(49):
        f = i / 48
        path = curve(
            [
                (512 + s * (48 + 48 * f), 63, 158),
                (512 + s * (88 + 17 * f), 88, 159 - 13 * f),
                (512 + s * (86 + 26 * f), 114, 137),
                (512 + s * (97 + 21 * f), 139, 144 - 11 * f),
                (512 + s * (89 + 17 * f), 162 + 37 * f, 126),
                (512 + s * 105, 197 + 55 * f, 85),
            ]
        )
        line(
            lambda t: path(t)
            + V((4 * cos(25 * t + 19 * f), 0, 4 * sin(25 * t + 19 * f))),
            (0.8, 0.13),
            strand if i % 3 == 0 else hair,
            39,
        )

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
            (245, 42, 104, 119),
            (271, 32, 132, 136),
            (335, 14, 206, 154),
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
            (216, 137, 154),
            (237, 186, 166),
            (263, 226, 177),
            (314, 241, 193),
            (368, 259, 206),
            (422, 256, 224),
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


grid(
    "Widow silk",
    gown,
    141,
    63,
    panel,
    lambda t, v: (391 + 19 * sin(t * tau * 5), 322 + 64 * v),
)


def lace(t, v):
    a = (t - 0.5) * 3.2
    q = 0.079 + 0.064 * v + 0.08 * max(0, cos(a)) ** 6
    p = gown(a / tau, q)
    return p + V((8 * sin(a), 3 * sin(t * 119) * v, 9 * cos(a)))


grid("Collar", lace, 111, 17, panel, lambda t, v: (401 + 49 * t, 241 + 24 * v))
for i in range(43):
    for j in range(2):
        line(
            lambda t: lace(
                (i + 0.5 + 0.53 * sin(t * tau)) / 43,
                0.31 + 0.51 * j + 0.372 * cos(t * tau),
            )
            + Z * 2,
            1.31,
            ivory if j else dentin,
            16,
        )
p = lace(0.5, 0.9) + Z * 9
for i in range(9):
    a = tau * i / 9
    line(
        lambda t: p
        + V((sin(a), cos(a), 0)) * (13 + 12 * sin(t * tau))
        + V((cos(a), -sin(a), 0)) * 5 * cos(t * tau),
        1.78,
        gold,
        18,
    )
orb(p + Z * 3, 7, 8, 6, brass, 18)
b.bone = "Fold.0"


def train(t, v):
    a = t * tau
    r = (
        203
        + 148 * v
        + 44 * sin(v * pi)
        + 13 * sin(19 * a + v * 5)
        + 8 * cos(34 * a - v * 6)
        + 4 * sin(45 * a + v * 31)
    )
    y = 543 + v * (
        825 + 19 * sin(a * 13) + 12 * sin(a * 29) + 9 * cos(a * 53) - 48 * cos(a)
    )
    return V((512 + r * sin(a), y, -36 * v + (r - 25) * cos(a)))


grid(
    "Petticoat",
    train,
    181,
    69,
    panel,
    lambda t, v: (245 + 14 * sin(4 * tau * t), 758 + 547 * v),
)
for j in range(3):
    line(lambda t: train(t, 0.961 + 0.018 * j), 2.35, satin if j == 1 else soot, 171)


def apron(t, v):
    a = (t - 0.5) * (1.535 + 0.097 * sin(v * 8))
    f = 13 * cos(11 * a + 5 * v) + 7 * sin(23 * a - 7 * v)
    q = 231 + 146 * v + 49 * sin(pi * v) + f
    return V(
        (
            512 + q * sin(a),
            574
            + v * (657 - 104 * a * a + 8 * sin(14 * a) + 3 * cos(39 * a))
            + 19 * sin(14 * v + 6 * a * a),
            -31 * v + (q + 8) * cos(a),
        )
    )


grid("Madder", apron, 109, 82, panel, lambda t, v: (384 + 250 * t, 651 + 503 * v))
for i in range(92):
    p = apron(i / 92, 1)
    line(
        [p - D * 4, p, p + D * rand(5, 22) + X * rand(-5, 5)],
        (2.48, 0.11),
        wine if i % 2 else russet,
        7,
    )
for j in (0, 1):
    line(lambda t: apron(j, t), 2.4, russet, 86)
for s in (-1, 1):

    def overdress(t, v):
        a = 0.837 + 2.335 * t + 0.055 * sin(7 * v + 2 * t)
        p = train(a * s / tau, v)
        return p + V(
            (
                s * (18 + 19 * v + 13 * cos(13 * a + 5 * v)) * sin(a),
                13 * sin(a * 9),
                (22 + 18 * v) * cos(a),
            )
        )

    grid(
        "Overdress",
        overdress,
        99,
        44,
        panel,
        lambda t, v: (812 + 17 * cos(3 * t * tau), 684 + 580 * v),
    )
    line(lambda t: overdress(0, t), 3.14, satin, 66)
b.bone = "Spine"


def sash(t, v):
    a = t * tau
    r = 261 + 8 * cos(v * 24 + sin(5 * a)) + 6 * sin(13 * a + 5 * v)
    return V((512 + r * sin(a), 532 + 104 * v + 17 * sin(a), 7 + (r - 8) * cos(a)))


grid("Sash", sash, 101, 32, panel, lambda t, v: (411 + 132 * t, 567 + 32 * v))


def belt(t, v):
    a = t * tau
    return V((512 + 278 * sin(a), 595 + 19 * v - 17 * sin(a), 5 + 273 * cos(a)))


grid("Leather", belt, 101, 5, panel, lambda t, v: (428 + 149 * t, 638 + 14 * v))
for j in (0, 1):
    line(lambda t: belt(t, j), 1.31, dentin, 101)
b.bone = "Keys"
p = belt(-0.09, 1) + Z * 22


def loop(p, x, y, w):
    line(lambda t: p + X * (x * cos(t * tau)) + D * (y * sin(t * tau)), w, gold, 36, 8)


loop(p, 33, 32, 4)
for i in range(4):
    a = 0.46 - 0.24 * i
    e = X * cos(a) + D * sin(a)
    u = D * cos(a) - X * sin(a) + Z * 0.43
    q = p + V(((i - 1.5) * 17, 34 + 9 * (i % 2), 4 * i + 13))
    loop(q, 13, 17, 3)
    h = 59 + 8 * i
    line([q + u * 14, q + u * (h + 17)], 4.52, brass, 9, 9)
    for k in (18, 26, h + 15):
        line([q + u * k, q + u * (k + 4)], 6.33, gold, 4, 9)
    for k in range(3):
        b0 = q + u * (h - 6 + k * 7)
        line([b0, b0 + e * (9 + 6 * ((i + k) % 2))], 3.59, gold, 5, 7)
b.bone = "Ticket"
p = belt(0.096, 0)


def ticket(t, v):
    return (
        p
        + X * (86 * (t - 0.5) + 46 * v)
        + D * (174 * v - 25 * t - 23 + v**6 * (4 * cos(t * 41) + 6 * sin(13 * t)))
        + Z * (15 + 67 * v + 7 * cos(t * 9 + v * 4) - 51 * (t - 0.5))
    )


grid(
    "Unsailed passage",
    ticket,
    48,
    32,
    panel,
    lambda t, v: (583 + 70 * t + 41 * v, 593 + 157 * v - 25 * t),
)
for j in (0, 1):
    line(lambda t: ticket(0.068 + 0.867 * j, t), 1.19, coal, 31)
for j in (0.23, 0.83):
    line(lambda t: ticket(t, j), 1.21, brass, 21)
for i in range(7):
    line(lambda t: ticket(0.09 + 0.81 * t, 0.36 + 0.061 * i), 0.53, soot, 19)
orb(ticket(0.5, 0.188) + Z * 3, 7, 7, 4, gold, 16)
# A loop of the unused place setting is tied behind the waist.
b.bone = "Spine"
knot = V((512, 601, -289))
for s in (-1, 1):

    def bow(t, v):
        a = t * tau
        return knot + V(
            (
                s * (51 - 54 * cos(a)),
                (v - 0.5) * (31 + 12 * sin(a)) + 17 * sin(a),
                -24 * sin(a) + 6 * cos(9 * v),
            )
        )

    grid("Bow", bow, 43, 15, panel, lambda t, v: (420 + 88 * t, 568 + 24 * v))
    for j in (0, 1):
        line(lambda t: bow(t, j), 1.37, russet, 33)
b.bone = "Fold.0"
for s in (-1, 1):

    def tie(t, v):
        return knot + V(
            (
                s * (25 + 82 * v + 38 * sin(v * 5) + 41 * (t - 0.5)),
                v * (339 + s * 51 + 31 * cos(t * 3)),
                -27 - 173 * v - 26 * sin(v * 4) - 9 * cos(t * 13),
            )
        )

    grid("Sash end", tie, 19, 42, panel, lambda t, v: (424 + 73 * t, 726 + 319 * v))
    for j in (0, 1):
        line(lambda t: tie(j, t), 1.64, dentin, 45)
b.bone = "Spine"
orb(knot - Z * 18, 29, 27, 23, russet, 23)

# Soup surface is a separate pivot from the old hammered bowl.
b.bone = "Bowl"


def dish(t, v):
    a = t * tau
    y, r = rows(
        [
            (467, 1),
            (467, 55),
            (459, 81),
            (435, 102),
            (397, 115),
            (396, 121),
            (406, 122),
            (439, 112),
            (464, 88),
            (475, 67),
            (477, 1),
        ],
        v,
    )
    return V((512 + r * sin(a), y, 487 + r * cos(a)))


grid(
    "Copper", dish, 94, 38, panel, lambda t, v: (499 + 58 * sin(t * tau), 453 + 27 * v)
)
for j in (0.41, 0.49, 0.57, 0.87):
    line(lambda t: dish(t, j), 2.29, gold if j != 0.57 else brass, 92, 8)
b.bone = "Broth"
stock = enamel("Winter broth", (0.309, 0.082, 0.012), rough=0.214)
pea = enamel("Split pea", (0.169, 0.136, 0.027), rough=0.379)
grid(
    "Consommé",
    lambda t, v: (
        512 + 111 * sin(t * tau) * v,
        415 + 2 * sin(v * 17 + t * tau) * v,
        487 + 111 * cos(t * tau) * v,
    ),
    73,
    27,
    stock,
)
for i in range(75):
    a = rand(0, tau)
    r = rand(5, 104)
    orb(
        (512 + r * sin(a), 414, 487 + r * cos(a)),
        rand(2, 6),
        rand(1, 4),
        rand(2, 8),
        pea if i % 3 else dentin,
        9,
    )
for s, (shoulder, elbow, wrist) in arms.items():
    k = "." + str(s)
    a, e, w = map(V, (shoulder, elbow, wrist))
    b.bone = "Arm" + k
    path = curve([a - X * s * 77, a, a.lerp(e, 0.48) + X * s * 55, e, e + D * 31])
    baton(
        path,
        lambda t, v: 65
        + 53 * sin(pi * t)
        + 9 * cos(tau * 13 * v + 6 * t)
        + 8 * sin(36 * t + v * tau * 5),
        lambda t, v: (203 + 23 * sin(tau * v), 406 + 93 * t),
        46,
        51,
    )
    b.bone = "Ruff" + k

    def puff(u, v):
        a = tau * u
        r = 76 + 32 * sin(v * pi) + 10 * sin(a * 11 + v * 7)
        return e + V((r * sin(a), -81 + 195 * v + 12 * sin(a * 5), r * cos(a)))

    grid(
        "Gather",
        puff,
        67,
        24,
        panel,
        lambda t, v: (163 + 17 * sin(t * tau), 442 + 102 * v),
    )
    b.bone = "Forearm" + k
    path = curve([e - Z * 26, e, e.lerp(w, 0.46) - D * 7, w])
    baton(
        path,
        lambda t, v: 62 - 32 * t + 2 * sin(v * tau * 7),
        lambda t, v: (97 + 25 * sin(v * tau), 240 + 1019 * t),
        29,
        29,
        weather,
    )
    sleeve = baton(
        lambda t: path(0.11 + 0.531 * t),
        lambda t, v: 84
        + 23 * sin(t * pi)
        + 11 * cos(v * tau * 11 + t * 4)
        + 8 * sin(21 * t + 5 * tau * v),
        lambda t, v: (207 + 19 * sin(v * tau), 399 + 101 * t),
        35,
        61,
    )
    for j in range(2):
        line(lambda t: sleeve(0.947 + 0.052 * j, t), 2.93, ivory if j else dentin, 85)
    for i in range(39):
        line(
            lambda t: sleeve(
                0.972 + 0.025 * sin(t * tau), (i + 0.5 + 0.58 * cos(t * tau)) / 39
            ),
            1.79,
            ivory,
            17,
        )
    b.bone = "Hand" + k
    h = V((512 + s * 127, 436, 482))
    path = curve([w - Z * 15, w, w.lerp(h, 0.55), h])
    baton(
        path,
        lambda t, v: 31 + 3 * sin(t * pi),
        lambda t, v: (128 + 31 * cos(tau * v), 962 + 351 * t),
        18,
        23,
        weather,
    )
    orb(h, 27, 35, 26, flesh, 21)
    for i in range(5):
        y = 404 + 14 * i
        if not i:
            path = curve(
                [
                    h - D * 23,
                    (512 + s * 121, 390, 485),
                    (512 + s * 104, 389, 490),
                    (512 + s * 98, 403, 496),
                ]
            )
        else:
            path = curve(
                [
                    h + D * (i - 2.5) * 14,
                    (512 + s * (126 - 5 * i), y, 520),
                    (512 + s * (115 - 7 * i), y + 3, 552),
                    (512 + s * (92 - 8 * i), y + 5, 578 - 4 * i),
                ]
            )
        baton(
            path,
            lambda t, v: 10.1 - 2.61 * t + 0.81 * cos(t * 18),
            lambda t, v: (89 + 22 * sin(v * tau), 720 + 436 * t),
            23,
            11,
            weather,
        )
        orb(path(1), 7.8, 7.4, 7.6, flesh, 11)
        if i:
            orb(path(0.945) + Z * 5, 6, 5, 3, dentin, 13)
        if i == 3 and s == 1:
            line(lambda t: path(0.331 + 0.091 * t), 10.84, gold, 7, 15)
    b.bone = "Foot" + k
    p = V((512 + s * 143, 1370, -s * 56))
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
        lambda t, v: (236 + 29 * sin(t * tau), 1413 + 73 * v),
    )
    line(lambda t: shoe(t, 0.746), 4.63, coal, 45, 8)
    q = p + D * 38 + Z * 109 + X * s * 21
    for j in (-1, 1):
        line(
            [q + X * j * 23 - D * 12 - Z * 26, q + X * j * 23 + D * 10 + Z * 26],
            3.34,
            gold,
            8,
            8,
        )
        line(
            [
                q - X * 23 + D * j * 11 + Z * j * 26,
                q + X * 23 + D * j * 11 + Z * j * 26,
            ],
            3.34,
            gold,
            8,
            8,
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
counts = dict(Idle=114, Move=48, Attack=82, Hit=23, Victory=106, Yield=78)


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
    cast = beat("Attack", 0.402, 0.54878, 0.54878, 0.865)
    recoil = beat("Attack", 0.598, 0.738, 0.776, 0.953)
    pant = beat("Attack", 0.771, 0.867, 0.908, 0.993)
    hurt = beat("Hit", 0.002, 0.195, 0.276, 0.671)
    gasp = beat("Hit", 0.19, 0.421, 0.565, 0.981)
    toast = beat("Victory", 0.074, 0.26, 0.619, 0.93)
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
            - 0.144 * cast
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
            - 0.281 * kneel,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.024 * breath
        + 0.062 * move
        + 0.124 * scent
        - 0.141 * weigh
        - 0.152 * present
        + 0.286 * cast
        - 0.172 * recoil
        + 0.075 * pant
        - 0.221 * hurt
        + 0.115 * gasp
        - 0.158 * toast
        + 0.207 * sip
        + 0.105 * cackle
        - 0.138 * fail
        + 0.336 * sink
    )
    spin = (
        0.054 * breath
        + 0.163 * step
        - 0.166 * scent
        - 0.316 * weigh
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
            0.042 * breath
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
            -0.051 * breath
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

    key(
        "Keys",
        Q(Y, 0.12 * breath + 0.34 * step - 0.29 * cast + 0.13 * hurt + 0.27 * fail)
        @ Q(X, -pitch * 0.76),
    )
    key("Ticket", Q(X, -pitch * 0.69 + 0.089 * breath + 0.12 * sway + 0.132 * toast))
    key(
        "Broth",
        Q(
            X,
            0.021 * breath - 0.034 * cast + 0.031 * sway + 0.027 * toast - 0.017 * hurt,
        ),
    )
    # Hold the dish by both sides throughout, including the lunge.
    pos = (
        world(bowl)
        + shift
        + V(
            (
                0.038 * breath
                + 0.063 * step
                + 0.13 * scent
                - 0.155 * weigh
                + 0.087 * present
                + 0.036 * cast
                - 0.103 * hurt
                + 0.081 * toast
                + 0.064 * fail,
                -0.018 * breath
                - 0.026 * sway
                + 0.033 * scent
                + 0.051 * weigh
                + 0.083 * present
                - 0.111 * cast
                + 0.055 * hurt
                + 0.048 * toast
                + 0.021 * sip
                - 0.089 * fail
                - 0.096 * kneel,
                0.029 * breath
                + 0.031 * sway
                + 0.07 * scent
                - 0.096 * weigh
                + 0.123 * present
                - 0.074 * cast
                + 0.121 * recoil
                + 0.124 * hurt
                + 0.139 * toast
                + 0.09 * sip
                - 0.14 * fail
                - 0.219 * sink,
            )
        )
    )
    tilt = (
        Q(
            X,
            0.058 * breath
            + 0.054 * sway
            - 0.243 * scent
            + 0.151 * weigh
            - 0.108 * present
            + 0.277 * cast
            - 0.23 * recoil
            + 0.193 * hurt
            - 0.211 * toast
            - 0.354 * sip
            - 0.237 * fail
            + 0.445 * sink,
        )
        @ Q(
            Y,
            0.052 * step
            - 0.168 * weigh
            + 0.131 * present
            + 0.273 * hurt
            + 0.169 * cackle
            - 0.212 * kneel,
        )
        @ Q(Z, spin * 0.813)
    )
    key("Bowl", tilt, pos - world(bowl))
    for s, (shoulder, elbow, wrist) in arms.items():
        k = "." + str(s)
        a, e, w = map(world, (shoulder, elbow, wrist))
        target = pos + tilt @ (w - world(bowl))
        origin = world(column) + shift + spine @ (a - world(column))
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
        key("Arm" + k, upper, goal - axis * dist)
        key("Forearm" + k, upper.inverted() @ lower)
        key("Hand" + k, Q())
        key(
            "Ruff" + k,
            (spine @ upper).inverted()
            @ Q(
                X,
                0.063 * breath
                + s * 0.17 * step
                + 0.183 * weigh
                - 0.207 * cast
                + 0.199 * hurt
                - 0.178 * toast
                + 0.282 * sink,
            ),
        )
        key(
            "Hair" + k,
            Q(
                X,
                -pitch * 0.526
                + 0.099 * step
                - 0.136 * cast
                + 0.114 * hurt
                + 0.159 * toast,
            )
            @ Q(
                Y,
                s
                * (
                    0.063 * breath
                    + 0.117 * step
                    + 0.195 * cast
                    + 0.113 * hurt
                    + 0.199 * cackle
                ),
            ),
        )
        lift = max(0, s * sway)
        key(
            "Foot" + k,
            Q(),
            V(
                (
                    0.019 * lift * s,
                    -0.154 * step * s,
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


bake(rig, counts.values(), pose)
