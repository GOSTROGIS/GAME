"""Grandmother Grell. Build in Blender 4.3 with -- output/model.glb.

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
rig = bpy.data.objects.new(
    "Grell", bpy.data.armatures.new("Hostess of the Starving Table")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("The last serving", bpy.data.meshes.new("Grell"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(4304)
rand = rng.uniform
panel = paint(
    "Grell's register",
    Path(__file__).resolve().parents[3]
    / "site/factions/ninth_hour/grandmother_grell.png",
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
flesh = enamel("Warm flesh", (0.185, 0.053, 0.024))
umber = enamel("Under eye", (0.103, 0.031, 0.019))
white = enamel("Age clouded eyes", (0.441, 0.294, 0.202), rough=0.26)
glass = enamel("Flecked iris", (0.152, 0.073, 0.036), rough=0.26)
D = V((0, 1, 0))
root = (512, 802, -22)
column = (512, 559, 64)
neck = (512, 219, 255)
joint("Root", root)
joint("Spine", column, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (512, 196, 313), "Head")
joint("Lid", (512, 177, 381), "Head")
joint("Crown", (512, 133, 254), "Head")
joint("Halo", (512, 278, 224), "Spine")
bowl = (512, 701, 618)
joint("Bowl", bowl)
arms = {}
for s in (-1, 1):
    k = "." + str(s)
    sh, el, wr = arms[s] = (
        (512 + s * 223, 378, 131),
        (512 + s * 248, 559, 315),
        (512 + s * 125, 651, 565),
    )
    joint("Arm" + k, sh, "Spine")
    joint("Forearm" + k, el, "Arm" + k)
    joint("Hand" + k, wr, "Bowl")
    joint("Foot" + k, (512 + s * 183, 1381, 28), "Root")
    joint("Ribbon" + k, (512 + s * 264, 535, 32), "Spine")
    joint("Hair" + k, (512 + s * 98, 201, 253), "Head")
    joint("Ruff" + k, el, "Arm" + k)
for i in range(12):
    joint(f"Fold.{i}", column, "Root")
# Each shape is a sewn-in elbow beneath the cloth, with one point
# pinned at the sash and another pushing into the apron.
elbows = [
    (-143, 737, 338),
    (-88, 916, 408),
    (46, 803, 433),
    (131, 681, 377),
    (148, 959, 368),
    (-166, 845, 329),
]
for i, (x, y, d) in enumerate(elbows):
    joint(f"Hunger.{i}", (512 + x, y, d), "Root")
bpy.ops.object.mode_set(mode="OBJECT")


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


# The crone's grin follows the cheek pads from the slanting lids to
# the tip of the chin. Its deep-set sockets and the crooked septum
# remain completely independent of the source painting's projection.
b.bone = "Head"
hair = enamel("Wet ash", (0.106, 0.068, 0.043))
strand = enamel("Pale wisp", (0.212, 0.142, 0.097))
gum = enamel("Receding gum", (0.121, 0.037, 0.021))
encrusted = enamel("Worn molars", (0.348, 0.197, 0.086))
stew = enamel("Hunger", (0.196, 0.084, 0.031), 0.23, 0.269)
# One closed cranial surface shares the lip, pronounced bridge, jaw and
# throat transition, with an offset for the chin as it tips toward the tray.
features = [
    (92, 2, 231, 2),
    (97, 42, 245, 51),
    (104, 61, 248, 73),
    (114, 69, 251, 87),
    (131, 76, 253, 98),
    (148, 79, 253, 106),
    (167, 80, 249, 105),
    (182, 79, 251, 102),
    (194, 79, 251, 104),
    (204, 75, 256, 105),
    (216, 67, 261, 100),
    (228, 57, 271, 84),
    (234, 47, 286, 77),
    (241, 37, 309, 73),
    (253, 26, 335, 61),
    (262, 21, 361, 43),
    (269, 14, 378, 26),
    (274, 1, 394, 2),
]


def dims(y):
    i = next(
        (q for q in range(len(features) - 1) if features[q + 1][0] >= y),
        len(features) - 2,
    )
    a, w, d, r = features[i]
    z, W, D, R = features[i + 1]
    t = max(0, min(1, (y - a) / (z - a)))
    return blend(w, W, t), blend(d, D, t), blend(r, R, t)


def wrinkle(x, y):
    u = abs(x)
    w, base, r = dims(y)
    z = x / w
    fade = max(0, 1 - z * z) ** 0.52
    d = base + r * fade
    detail = 3 * cos(x * 0.071) * peak(y, 141, 33)
    detail += 9 * peak(u, 25, 17) * peak(y, 161 + u * 0.158, 8)
    detail -= 7 * peak(u, 25, 12) * peak(y, 178, 8)
    detail += 15 * peak(u, 44, 14) * peak(y, 194, 12)
    # Aloft at the bridge, then hooked down at the tip.
    detail += (
        (13 + 31 * peak(y, 197, 17) + 17 * peak(y, 208, 7))
        * exp(-(((x - 2) / 7.65) ** 2))
        * peak(y, 194, 28)
    )
    detail += 13 * peak(u, 10, 4.7) * peak(y, 201, 6.7)
    detail -= 5.34 * peak(u, 10, 3) * peak(y, 185, 11)
    detail -= 2.24 * peak(u, 39, 5) * peak(y, 202, 6)
    detail -= 3.61 * peak(u, 10 + (y - 199) * 1.13, 1.65) * peak(y, 210, 7)
    detail += 0.73 * cos(x * 0.827 + y * 0.371) * peak(y, 152, 24)
    detail += 5 * peak(u, 0, 31) * peak(y, 211, 12)
    detail -= 7 * peak(y, 221 - 0.007 * u * u, 7)
    detail -= 6.1 * peak(y, 229 - 0.007 * u * u, 4.1)
    detail += 0.84 * sin(y * 0.94 + 1.6 * cos(x * 0.16)) * peak(y, 151, 14)
    detail += 0.59 * sin(x * 0.959 + y * 1.42) * peak(u, 45, 11) * peak(y, 191, 21)
    detail += 0.76 * sin(y * 1.871 + cos(x * 0.47)) * peak(y, 241, 16)
    return V((x + 512 + 6 * peak(y, 264, 19), y, d + fade * detail))


b.bone = "Jaw"


def mug(t, v):
    y = 92 + 182 * v
    w, d, r = dims(y)
    a = t * tau
    if cos(a) > 0:
        return wrinkle(w * sin(a), y)
    return V((512 + w * sin(a) + 6 * peak(y, 264, 19), y, d + 0.86 * r * cos(a)))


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
    y = 92 + 182 * (1 - (np.arange(H) + 0.5) / H)[:, None]
    x = np.sin(ang) * np.array([dims(j)[0] for j in y[:, 0]])[:, None]
    forward = np.maximum(0, np.cos(ang))

    def dab(cx, cy, sx, sy):
        return np.exp(-(((np.abs(x) - cx) / sx) ** 2 + ((y - cy) / sy) ** 2)) * forward

    orbit = dab(24, 179, 18, 10)
    blush = dab(46, 194, 15, 10) + dab(4, 201, 10, 16)
    laugh = dab(27, 219, 22, 6)
    highlight = dab(3, 161, 20, 31) + 0.4 * dab(0, 254, 13, 11)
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
    fields[:, :, 0] = 0.384 + tone + 0.092 * blush
    fields[:, :, 1] = 0.239 + tone * 0.89 + 0.016 * blush
    fields[:, :, 2] = 0.184 + tone * 0.841 + 0.013 * blush
    fields[:, :, 3] = 1
    data = bpy.data.images.new(
        "Age spots and weather · Grell", width=W, height=H, alpha=False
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


grid("Visage", mug, 192, 128, complexion(), lambda t, v: (1024 * t, 1536 * v))
b.bone = "Head"
for s in (-1, 1):
    p = wrinkle(s * 11.4, 203.5)
    line([p + X * s * 1.6 - D, p + D * 1.35, p - X * s * 2 + D * 0.9], 1.28, russet, 8)
    line(
        lambda t: wrinkle(s * (13 + 2 * cos(pi * t)), 199 + t * 8) + Z * 0.43,
        0.77,
        umber,
        11,
    )

    def eye(t, v):
        u = 11 + 28 * t
        return wrinkle(s * u, 182 - 0.165 * u + (v * 7 - 3.3) * sin(pi * t)) + Z * (
            3.4 + 3.2 * sin(pi * t)
        )

    grid("Watchful eye", eye, 21, 9, white)
    p = eye(0.42, 0.5)
    orb(p, 3.9, 3.5, 1.2, glass, 14)
    orb(p + Z * 1.26, 2.29, 2.31, 1.12, soot, 11)
    orb(p + Z * 2.48 - X * 1.1 - D * 0.79, 0.717, 0.688, 0.341, pearl, 10)
    for j in (0, 1):
        line(
            lambda t: eye(t, j) + Z * 0.67,
            lambda t: 0.35 + 0.731 * sin(pi * t),
            umber,
            18,
            8,
        )
        line(
            lambda t: eye(t, j) + Z * 0.38 + D * (2 * j - 1) * 1.48,
            lambda t: 0.39 + 0.872 * sin(pi * t),
            flesh,
            18,
            8,
        )
    b.bone = "Lid"
    line(lambda t: eye(t, 0) + Z * 1.8, lambda t: 0.918 * sin(pi * t), flesh, 19, 8)
    b.bone = "Head"
    for j in range(7):
        line(
            lambda t: wrinkle(
                s * (11 + 32 * t),
                167 - 6 * sin(t * pi) + t * 3 + 0.48 * j + sin(t * 5 + j * 0.3),
            )
            + Z * 1.4,
            lambda t: 0.56 * sin(pi * t),
            strand if j % 3 == 0 else hair,
            16,
        )
    for j in range(3):

        def bag(t):
            u = 11 + 39 * t
            return wrinkle(
                s * u, 182 - 0.162 * u + (8 + j * 2.8) * sin(pi * t) + j * 1.4
            )

        line(bag, 0.52, umber, 16)
        line(lambda t: bag(t) + D * 0.96, 0.9, flesh, 16)
        line(
            lambda t: wrinkle(
                s * (28 + 29 * t),
                196 - (j + 1) * 4 - 8 * sin(t * pi) + t * (7 * j - 18),
            ),
            0.29,
            umber,
            22,
        )

    def smile(t):
        return wrinkle(s * (16 + 23 * t), 203 + 11 * t)

    line(smile, lambda t: 0.65 * sin(t * pi), umber, 15)
    line(
        lambda t: smile(t) - D * 1.91 + Z * 0.4,
        lambda t: 0.641 * sin(t * pi),
        flesh,
        16,
    )
    for j in range(3):
        line(
            lambda t: wrinkle(s * (44 + t * 9), 198 + t * 14 - j * 3), 0.299, umber, 14
        )
    ear = V((512 + s * 72, 196, 292))
    orb(ear, 14, 23, 11, umber, 17)
    line(
        lambda t: ear + V((s * 13 * sin(t * tau), 21 * cos(t * tau), 6)),
        3.2,
        flesh,
        32,
        8,
    )
    line(
        lambda t: ear + D * 19 + V((s * 9 * sin(t * tau), 15 * cos(t * tau), 10)),
        1.21,
        gold,
        26,
    )


def grin(t, q):
    u = 2 * t - 1
    return wrinkle(38 * u, 222.5 - 11 * u * u + q * 12 * (1 - u * u)) + Z * (
        3 + 3 * sin(t * pi)
    )


grid("Last meal", grin, 47, 10, soot)
for q in (0, 1):
    b.bone = "Head" if q == 0 else "Jaw"
    for j in range(15):
        t = (j + 0.6) / 15
        if j in ([4, 13] if q == 0 else [0, 7, 10]):
            continue
        p = grin(t, 0.254 if q == 0 else 0.784) + Z * 0.45
        orb(
            p,
            1.72 + rand(0.01, 0.47),
            rand(2.1, 3.82) * sin(pi * t) ** 0.4,
            2.1,
            encrusted if (j % 4) else dentin,
            9,
        )
    line(lambda t: grin(t, q) + Z * 2, lambda t: 0.32 + 0.79 * sin(t * pi), gum, 39)
    line(
        lambda t: grin(t, q) + Z * 0.53 + D * (2 * q - 1) * 2,
        lambda t: 0.27 + 0.96 * sin(t * pi),
        flesh,
        39,
    )
# Incised brow, small patches of pigment and one last downy cheek.
b.bone = "Head"
for j in range(3):

    def crease(t):
        x = 64 * t - 32
        return (
            wrinkle(x, 138 + 5.3 * j + 2.7 * cos(t * tau) + 0.71 * sin(t * 25 + j))
            + Z * 0.36
        )

    line(crease, lambda t: 0.374 * sin(t * pi), umber, 28)
for s in (-1, 1):
    for j in range(11):
        x = s * (29 + 0.37 * j)
        p = wrinkle(x, 193 + j * 0.746)
        orb(p, 0.49, 0.44, 0.33, flesh, 6)
# Twenty battered spoons. A concave bowl, raised rim and uneven bites
# leave silhouettes that are identifiable at courtyard distance.
b.bone = "Crown"


def circlet(a, y):
    return V((512 + 82 * sin(a), y - 8 * sin(a), 266 + 87 * cos(a)))


for y in (118, 126, 131):
    line(lambda t: circlet(t * tau, y), 3.2, gold if y == 118 else brass, 61, 8)
for j in range(20):
    a = tau * j / 20
    base = circlet(a, 129)
    side = V((cos(a), 0, -sin(a)))
    out = V((sin(a), 0, cos(a)))
    direct = (out * (0.36 + 0.104 * cos(j * 19)) - D).normalized()
    normal = side.cross(direct).normalized()
    height = rand(63, 87) if j % 2 == 0 else rand(26, 44)
    length = 22 if j % 2 == 0 else 13
    center = base + direct * height
    line(
        [base, base.lerp(center, 0.5), center],
        lambda t: 2.3 + 1.7 * sin(t * pi),
        brass,
        9,
        8,
    )
    for k in (0.12, 0.26, 0.54):
        orb(base + (center - base) * k, 3.8, 4, 3.8, gold, 9)
    bites = [rand(0, 6.28) for i in range(j % 4)]

    def spoon(t, v):
        turn = t * tau
        r = v * (1 - 0.33 * sum(peak(turn, c, 0.148) for c in bites))
        return (
            center
            + side * (r * cos(turn) * length * 0.753)
            + direct * (r * sin(turn) * length * 1.14)
            + normal * (5.4 * r * r - 2.1)
        )

    grid(
        "Hollow spoons",
        spoon,
        39,
        8,
        panel,
        lambda t, v: (453 + 11 * cos(t * tau) * v, 43 + 14 * sin(t * tau) * v),
    )
    line(lambda t: spoon(t, 1), 1.55, gold, 48)
    for k in range(3):
        p = spoon(rand(0.01, 1), rand(0.52, 0.91))
        orb(p, 1.7, 1.86, 1.6, iron, 6)
    line(
        lambda t: base + out * 4 + side * (11 * cos(t * tau)) + D * (9 * sin(t * tau)),
        1.56,
        brass,
        17,
    )
# Iron tray turns below the chin. Preserve the central opening around
# the stocky neck and keep the pointed finials below the table edge.
b.bone = "Halo"


def tray(a, r):
    return V((512 + r * sin(a), 288 - 0.027 * r + 2 * cos(8 * a), 208 + r * cos(a)))


grid(
    "Iron table",
    lambda u, t: tray(tau * u, 101 + 149 * t),
    124,
    17,
    panel,
    lambda u, t: (612 + 50 * sin(4 * tau * u), 264 + 9 * t),
)
for r in (102, 148, 189, 242, 249):
    line(lambda t: tray(tau * t, r), 4.5, iron if r != 242 else brass, 88, 8)
for j in range(22):
    a = tau * j / 22
    p = tray(a, 247)
    ln = rand(31, 61)
    line([tray(a, 111), p], 2.91, coal, 9)
    line(
        [p, p + D * 13, p + D * ln], lambda t: 8.9 * (1 - t) ** 0.81 + 0.1, iron, 11, 8
    )
    orb(p, 9, 8, 9, brass)
    orb(p + D * 8, 6, 5, 6, gold)
    if j % 2:
        line([p, p - D * 11], (4, 0.23), brass, 6)
# The hair is heavy at the nape, with loose threads in the ears and
# over the serving collar. Long locks get their own delayed response.
b.bone = "Head"
orb((512, 181, 232), 105, 73, 89, hair, 22)
for j in range(22):
    a = (0.23 + rand(0, 0.54)) * tau
    p = circlet(a, 126)
    q = V((512 + 158 * sin(a), 293, 139 + 47 * cos(a)))
    baton(
        curve([p, p.lerp(q, 0.47) - D * 18 + X * rand(-11, 17), q]),
        lambda t, v: 13 + 5 * sin(v * 42 + 6 * t),
        lambda t, v: (412 + 19 * sin(tau * v), 211 + 28 * t),
        19,
        19,
    )
for s in (-1, 1):
    b.bone = "Hair." + str(s)
    for j in range(47):
        x = rand(51, 87)
        p = V((512 + s * x, rand(116, 143), 265 + rand(21, 47)))
        q = V((512 + s * rand(94, 166), 254, rand(189, 297)))
        tip = V((512 + s * rand(96, 177), rand(306, 465), rand(154, 285)))
        rand_radius = rand(0.78, 3.21)
        flow = curve(
            [
                p,
                p + V((12 * s, 19, 4)),
                V((512 + s * rand(58, 94), 174, 324)),
                q,
                (512 + s * 136, 261, 294),
                tip,
            ]
        )
        line(
            lambda t: flow(t)
            + V((4 * sin(38 * t + j), 2 * cos(23 * t + j), 3 * cos(36 * t + j))),
            lambda t: (1 - t) ** 0.73 * rand_radius,
            strand if j % 4 == 0 else hair,
            24,
            5,
        )
b.bone = "Head"
for side in (-1, 1):
    for j in range(36):
        x = rand(46, 76)
        p = V((512 + x * side, rand(102, 138), rand(289, 335)))
        q = V((512 + side * rand(83, 123), rand(218, 257), rand(271, 321)))
        spline = curve(
            [
                p,
                (518 + side * 69, 151, 312 + j * 0.48),
                (512 + side * 78, 183, 291 + j * 0.71),
                q,
            ]
        )
        line(
            lambda t: spline(t)
            + V((4 * cos(17 * t + j), 3 * sin(23 * t + j), 2 * cos(42 * t + j))),
            lambda t: 0.22 + 1.63 * sin(pi * t) ** 0.644,
            strand if j % 5 == 0 else hair,
            24,
            5,
        )
# Wisps across the tonsure, down beneath the beaten spoon stems.
b.bone = "Head"
for j in range(22):
    a = tau * j / 22
    line(
        lambda t: V(
            (
                512 + sin(a) * 72 * sin(t * 1.42),
                94 + 26 * t * t,
                245 + cos(a) * 86 * sin(t * 1.42),
            )
        ),
        lambda t: 0.65 + 1.84 * sin(pi * t),
        hair if j % 3 else strand,
        16,
    )
# Gown, shawl and apron are separate surfaces. The six elbows underneath
# push through the same fabric and each tug a fan of seam wrinkles.
b.bone = "Fold.0"


def wall(y):
    return rows(
        [
            (101, 135, 110),
            (214, 173, 74),
            (237, 203, 63),
            (265, 224, 32),
            (299, 268, 35),
            (331, 326, 42),
            (348, 359, 41),
            (345, 371, 34),
            (344, 334, 32),
            (335, 286, 18),
            (342, 249, 5),
            (358, 254, -6),
            (379, 272, -18),
            (407, 314, -48),
            (469, 411, -86),
        ],
        min(1, max(0, (y - 243) / 1171)),
    )


def cloth(a, y):
    w, r, c = wall(y)
    v = (y - 243) / 1171
    drape = 9 * sin(a * 26 + 7 * v) + 6 * cos(a * 47 + 2 * v) + 5 * sin(a * 17 - v * 7)
    pleat = drape * (0.38 + 0.53 * peak(y, 391, 114) + 1.05 * peak(y, 1281, 284))
    return V((512 + (w + pleat) * sin(a), y, c + (r + pleat) * cos(a)))


def train(u, v):
    a = tau * u
    p = cloth(a, 246 + 1157 * v)
    p.y -= v**4 * 123 * peak(abs(sin(a)), 0.49, 0.24) * max(0, cos(a))
    p.y += v**8 * (22 * sin(a * 11) + 17 * cos(a * 29) + 7 * sin(a * 97))
    return p


grid(
    "Smoke wool",
    train,
    211,
    59,
    panel,
    lambda t, v: (123 + 49 * cos(t * tau * 3), 882 + 407 * v + 12 * sin(t * tau)),
)
for j in range(142):
    p = train(j / 142, 0.994)
    q = p + D * rand(9, 37) + X * rand(-17, 17)
    line([p, p.lerp(q, 0.78) - X * 5, q], (4.6, 0.13), satin if j % 3 else hair, 6)
# Long torn ruffles, each layer falling over the next on the back.
for j in range(3):

    def ruffle(t, v):
        a = 0.887 + 4.51 * t
        y = 356 + j * 244 + (383 + 56 * j) * v
        p = cloth(a, y)
        p += (
            V((sin(a), 0, cos(a)))
            * (28 + 6 * j + 14 * sin(79 * t + v * 6))
            * min(1, v * 5)
        )
        p.y += v**5 * (27 * sin(57 * t) + 18 * cos(107 * t) + 7 * sin(341 * t))
        return p

    grid(
        "Ruffled panels",
        ruffle,
        121,
        23,
        panel,
        lambda t, v: (123 + 43 * sin(3 * tau * t), 877 + 334 * v),
    )
    for i in range(74):
        p = ruffle(rand(0.007, 0.993), 0.999)
        q = p + D * rand(24, 54) + X * rand(-16, 24)
        line([p, p.lerp(q, 0.674) + X * 6, q], (3.7, 0.21), satin if i % 5 else skin, 5)


def imprint(x, y):
    # A short elbow crease and a less pronounced forearm ridge.
    height = 0
    for i, (cx, cy, d) in enumerate(elbows):
        sign = 1 if i % 2 else -1
        u, v = (x - cx), (y - cy)
        m = sqrt(u * u + v * v)
        height += 42 * peak(m, 0, 29) + 26 * peak(u - 0.745 * sign * v, 0, 21) * peak(
            v, 41, 55
        )
        height += sin(m * 0.172 + sign) * peak(m, 38, 35) * 3
    return height


def apron(u, v):
    a = (u * 2 - 1) * (0.472 + 0.682 * ease_at(v * 3))
    y = 367 + 773 * v - 143 * sin(a) ** 2 * v**3
    p = cloth(a, y)
    p.y += 52 * cos(a * 3) * (1 - v) ** 8 + v**8 * (
        44 * cos(a * 3) + 19 * sin(29 * a) + 13 * sin(67 * a) + 7 * sin(131 * a)
    )
    p += V((sin(a), 0, cos(a))) * (16 + 3 * sin(y * 0.087 + a * 7))
    p.z += imprint(p.x - 512, p.y)
    return p


def ease_at(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


grid(
    "Sackcloth",
    apron,
    129,
    104,
    panel,
    lambda t, v: (290 + 341 * t, 594 + 562 * v - 38 * cos(t * tau)),
)
for s in (-1, 1):
    x = 0.056 if s < 0 else 0.944
    orb(apron(x, 0.043) + Z * 2, 9, 9, 5, brass, 12)
    line(lambda t: apron(0.009 if s < 0 else 0.991, t) + Z * 2, 2.34, dentin, 113)
for j in range(117):
    t = rand(0.003, 0.997)
    p = apron(t, 1)
    q = p + D * rand(8, 49) + X * rand(-9, 16)
    line([p, p.lerp(q, 0.54) - X * 4, q], (2.78, 0.18), brass if j % 4 else hair, 5)


# A deep pocket sags with the weight of an elbow.
def pocket(u, v):
    p = apron(0.116 + 0.765 * u, 0.667 + v * 0.312 + 0.108 * sin(u * pi) * (1 - v))
    p.z += 3 + 18 * sin(pi * u) * (1 - v) ** 2
    return p


grid(
    "Pocket",
    pocket,
    75,
    27,
    panel,
    lambda t, v: (294 + 319 * t, 963 + 181 * v + 29 * sin(t * pi)),
)
line(lambda t: pocket(t, 0), 2.4, dentin, 69)
# Ties at the back and the striped towel knotted to the left hip.
for j in range(3):

    def tie(t):
        a = 0.912 + t * 4.456
        return cloth(
            a, 516 + 16 * j - 22 * cos(3 * a) + 55 * sin(t * pi) + 8 * cos(13 * a + j)
        ) + V((sin(a) * 35, 0, cos(a) * 35))

    baton(
        tie,
        lambda t, v: 16 + 5 * sin(v * 31 + 12 * t),
        lambda t, v: (
            276 + 14 * cos(v * tau + t * 21),
            546 + 37 * sin(t * pi) + 17 * j,
        ),
        83,
        12,
    )
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Ribbon" + k
    p = V((512 + s * 309, 523, 94))
    for j in range(4):
        line(
            lambda t: p
            + V(
                (
                    s * (18 * j + 12 * sin(tau * t)),
                    21 * cos(tau * t),
                    21 * sin(tau * t + j),
                )
            ),
            9,
            brass,
            23,
            8,
        )

    def towel(u, v):
        return p + V(
            (
                s * (48 + 52 * v + 13 * sin(19 * u + v * 5) + 13 * cos(9 * v)),
                v * (454 - 134 * u + 25 * sin(47 * u)),
                (u - 0.5) * (71 + 44 * v) + 17 * sin(7 * v),
            )
        )

    grid("Towel", towel, 34, 39, panel, lambda u, v: (218 + 34 * u, 541 + 321 * v))
    for j in range(26):
        a = towel(j / 26, 1)
        line([a, a + D * rand(8, 37)], (2.11, 0.12), dentin, 5)
    b.bone = "Foot" + k
    x = 512 + s * 183
    leg = curve(
        [(x, 1214, 0), (x, 1362, 23), (x + s * 7, 1418, 56), (x + s * 31, 1432, 132)]
    )
    baton(
        leg,
        lambda t, v: 38 + 9 * cos(t * 5) + 4 * cos(v * tau * 8 + t * 4),
        lambda t, v: (270 + 11 * sin(tau * v), 1393 + 48 * t),
        31,
        23,
    )
    orb((x + s * 8, 1438, 66), 41, 38, 66, flesh, 19)
    for j in range(5):
        base = V((x + s * (j * 17 - 16), 1432, 82))
        tip = V((x + s * (j * 19 - 3), 1461, 191 - 11 * j))
        path = curve([base, base.lerp(tip, 0.57) - D * 8, tip])
        baton(
            path,
            lambda t, v: 11.3 + 2.7 * cos(13 * t) - 0.31 * j,
            lambda t, v: (274 + 7 * sin(v * tau), 1424 + 32 * t),
            19,
            13,
        )
        orb(tip, 12 - 0.4 * j, 15, 16, umber, 14)
        orb(tip - D * 7 + Z * 9, 8 - 0.4 * j, 5, 9, dentin, 12)
b.bone = "Spine"
baton(
    curve([(512, 372, 132), (512, 281, 227), (512, 173, 267)]),
    lambda t, v: 78 + 11 * sin(v * 34) + 8 * cos(3 * t),
    lambda t, v: (518 + 7 * cos(v * tau), 164 + 15 * t),
    27,
    27,
)


def shawl(t, v):
    a = t * tau
    r = 148 + v * 174 + 11 * sin(a * 33 - v * 4)
    return V(
        (
            512 + r * sin(a),
            257
            + 172 * v
            + v**6 * (26 * sin(a * 17) + 7 * cos(89 * a))
            - 74 * v * cos(a),
            79 + r * 0.854 * cos(a),
        )
    )


grid(
    "Rotted mantle",
    shawl,
    131,
    21,
    panel,
    lambda t, v: (371 + 49 * sin(t * 4 * tau), 362 + 83 * v),
)
for j in range(111):
    p = shawl(j / 111, 0.997)
    q = p + D * rand(9, 53) + X * rand(-16, 16)
    line([p, p.lerp(q, 0.76) + X * 9, q], (3.9, 0.08), satin, 6)
# Her bowl travels as one with the ten fingers. The knuckles rise
# above the lip while the smaller fingers support it from beneath.
b.bone = "Bowl"


def bowlwall(a, v):
    y, d = rows(
        [
            (694, 1),
            (694, 44),
            (688, 63),
            (674, 79),
            (659, 86),
            (654, 88),
            (655, 91),
            (662, 89),
            (678, 83),
            (688, 71),
            (697, 57),
            (699, 38),
            (700, 1),
        ],
        v,
    )
    return V((512 + d * sin(a), y, 618 + d * cos(a)))


grid(
    "Plate",
    lambda t, v: bowlwall(t * tau, v),
    64,
    27,
    panel,
    lambda t, v: (746 + 21 * sin(t * tau), 688 + 23 * v),
)
for v in (0.417, 0.495, 0.753, 0.918):
    line(lambda t: bowlwall(t * tau, v), 2.39, brass if v < 0.53 else iron, 65)
for j in range(18):
    p = bowlwall(j * tau / 18, 0.661)
    orb(p, 2.17, 2.3, 2.22, brass, 9)
for s, (shoulder, elbow, wrist) in arms.items():
    k = "." + str(s)
    a, e, w = map(V, (shoulder, elbow, wrist))
    b.bone = "Arm" + k
    path = curve([a - D * 74, a, a.lerp(e, 0.31) + X * s * 37, e])
    baton(
        path,
        lambda t, v: 91 + 19 * sin(t * 7) + 12 * cos(11 * tau * v + t * 3),
        lambda t, v: (399 + 26 * sin(tau * v), 406 + 121 * t),
        29,
        53,
    )
    b.bone = "Ruff" + k

    def cuff(u, t):
        r = 107 - 24 * t + 12 * cos(tau * u * 12 + t * 4)
        return e + V(
            (
                s * r * cos(tau * u),
                -71 + (198 + 52 * cos(tau * u) + 17 * sin(tau * u * 12)) * t,
                r * sin(tau * u) + 19 * t,
            )
        )

    grid(
        "Sleeve end",
        cuff,
        81,
        24,
        panel,
        lambda u, t: (464 + 31 * cos(3 * tau * u), 513 + 106 * t),
    )
    for j in range(39):
        p = cuff(j / 39, 1)
        line([p, p + D * rand(18, 64) + X * rand(-10, 11)], (2.4, 0.19), satin, 6)
    b.bone = "Forearm" + k
    path = curve([e, e.lerp(w, 0.489) - D * 11, w])
    baton(
        path,
        lambda t, v: 55 - 36 * t + 4 * sin(v * tau * 8 + 2 * t),
        lambda t, v: (619 + 11 * cos(v * tau) + 21 * t, 621 + 25 * t),
        23,
        32,
    )
    for j in range(3):
        mid = 0.181 + 0.087 * j
        baton(
            lambda t: path(mid + 0.143 * t),
            lambda t, v: 68 + 9 * cos(v * tau * 13 + t * 4) + 8 * sin(pi * t),
            lambda t, v: (531 + 28 * sin(tau * v), 544 + 32 * t),
            13,
            47,
        )
    orb(w, 23, 20, 18, flesh, 14)
    b.bone = "Hand" + k
    hand = V((512 + 94 * s, 665, 609))
    path = curve([w - X * s * 1.6, w.lerp(hand, 0.483) - D * 4, hand])
    baton(
        path,
        lambda t, v: 18 + 3 * t + 1.2 * cos(v * 32),
        lambda t, v: (671 + 11 * sin(v * tau), 646 + 17 * t),
        18,
        22,
    )
    for i in range(5):
        start = hand + D * (i - 2) * 8
        if i == 0:
            path = curve(
                [
                    start,
                    (512 + s * 92, 639, 602),
                    (512 + s * 79, 645, 592),
                    (512 + s * 76, 663, 594),
                ]
            )
        else:
            h = 654 + 9 * i
            path = curve(
                [
                    start,
                    (512 + s * (99 - i * 2), h - 6, 641),
                    (512 + s * (88 - i * 4), h + 2, 658),
                    (512 + s * (69 - i * 4), h + 6, 681 - i * 4),
                ]
            )
        baton(
            path,
            lambda t, v: 6.6 - 1.9 * t + 0.76 * sin(t * 16),
            lambda t, v: (666 + 6 * cos(v * tau), 657 + 39 * t),
            22,
            12,
        )
        for t in (0.27, 0.61):
            orb(path(t), 6.9, 6.88, 6.31, flesh, 9)
        orb(path(1), 4.86, 4.77, 5.4, flesh)
        orb(path(0.953) + Z * 3.7, 3.86, 4.46, 2.43, dentin, 10)
        line([path(0.281) + Z * 5.79, path(0.337) + Z * 5.78], 0.66, umber, 4)
        line([path(0.29) + X * 5.6 * s, path(0.337) + X * s * 5.75], 0.62, umber, 4)
# Bridge knuckles into each palm and connect the individual tendons.
for s in (-1, 1):
    b.bone = "Hand." + str(s)
    p = V((512 + 94 * s, 665, 609))
    orb(p, 21, 25, 22, flesh, 18)
    for j in range(4):
        base = V(arms[s][2])
        a = p + D * (j - 1.5) * 7
        q = V((512 + s * (97 - j * 2), 657 + j * 9, 641))
        line(
            [base + X * s * 11, a + X * s * 15, q],
            lambda t: 2 + 3 * sin(t * pi),
            flesh,
            17,
            8,
        )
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
        if 523 < y < 1120 and d > 239 and abs(x) < 282:
            weights = [peak(x, px, 58) * peak(y, py, 68) for px, py, _ in elbows]
            a = max(weights)
            j = weights.index(a)
            a *= 0.72 * ease_at((d - 239) / 94)
            parts = [(name, c * (1 - a)) for name, c in parts] + [(f"Hunger.{j}", a)]
        weigh(v, label, parts)
    elif label == "Jaw" and 92 <= y <= 277:
        a = ease_at((y - 219) / 14)
        weigh(v, label, [("Head", 1 - a), ("Jaw", a)])
counts = dict(Idle=117, Move=52, Attack=86, Hit=23, Victory=101, Yield=74)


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
    cast = beat("Attack", 0.402, 0.584, 0.611, 0.865)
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
            - 0.21 * cast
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
            - 0.399 * kneel,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.024 * breath
        + 0.062 * move
        + 0.124 * scent
        - 0.141 * weigh
        - 0.152 * present
        + 0.424 * cast
        - 0.172 * recoil
        + 0.075 * pant
        - 0.221 * hurt
        + 0.115 * gasp
        - 0.158 * toast
        + 0.207 * sip
        + 0.105 * cackle
        - 0.138 * fail
        + 0.572 * sink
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
        "Halo",
        Q(
            Z,
            0.374 * breath
            + 0.379 * step
            + 0.536 * scent
            - 1.13 * weigh
            + 0.703 * present
            + 3.24 * cast
            + 0.154 * recoil
            - 0.521 * hurt
            + 0.429 * toast
            + 1.77 * cackle
            - 0.147 * fail
            + 0.928 * kneel,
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
                + 0.15 * scent
                + 0.17 * weigh
                + 0.083 * present
                - 0.153 * cast
                + 0.139 * hurt
                + 0.125 * toast
                + 0.079 * sip
                - 0.089 * fail
                - 0.096 * kneel,
                0.029 * breath
                + 0.031 * sway
                + 0.181 * scent
                - 0.096 * weigh
                + 0.233 * present
                - 0.089 * cast
                + 0.121 * recoil
                + 0.124 * hurt
                + 0.316 * toast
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
            + 0.721 * cast
            - 0.23 * recoil
            + 0.457 * hurt
            - 0.211 * toast
            - 0.354 * sip
            - 0.237 * fail
            + 0.983 * sink,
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
        key(
            "Ribbon" + k,
            spine.inverted()
            @ Q(
                X,
                0.038 * breath
                + 0.143 * step * s
                + 0.161 * weigh
                - 0.24 * cast
                + 0.193 * hurt
                - 0.154 * toast
                + 0.274 * sink,
            )
            @ Q(Y, s * (0.087 * step - 0.189 * cast + 0.182 * gasp - 0.157 * sink)),
        )
        lift = max(0, s * sway)
        key(
            "Foot" + k,
            Q(),
            V(
                (
                    0.019 * lift * s,
                    -0.145 * step * s - (0.161 * cast if s < 0 else -0.049 * weigh),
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
    for j in range(6):
        key(
            f"Hunger.{j}",
            Q(X, 0.041 * step + 0.082 * cast + 0.087 * cackle - 0.091 * sink),
            V(
                (
                    0.019 * sin(p * 2 + j * 0.9),
                    -0.049 * sin(p * 2 + j * 2.1)
                    - 0.059 * cast
                    - 0.016 * toast
                    - 0.101 * sink,
                    0.026 * cos(p * 2 + j * 0.91) + 0.034 * hurt + 0.061 * kneel,
                )
            ),
        )


bake(rig, counts.values(), pose)
