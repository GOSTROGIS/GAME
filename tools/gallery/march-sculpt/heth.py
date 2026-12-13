"""Heth Ninefingers. Build in Blender 4.3 with -- output/model.glb.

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
rig = bpy.data.objects.new("Heth", bpy.data.armatures.new("Tailor of the Flayed Choir"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Borrowed voices", bpy.data.meshes.new("Heth"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1973)
rand = rng.uniform
panel = paint(
    "Heth's register",
    Path(__file__).resolve().parents[3]
    / "site/factions/ninth_hour/heth_ninefingers.png",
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
S = 798


def world(p):
    x, y, d = p
    return V(((x - 512) / S, -d / S, (1504 - y) / S))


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
breath = enamel("Live thread", (0.557, 0.391, 0.216), light=1.74)
hymn = enamel("Flicker", (0.76, 0.707, 0.54), light=2.05)
blush = enamel("Mottled cheek", (0.286, 0.108, 0.062))
russet = enamel("Deep crease", (0.082, 0.016, 0.011))
blood = enamel("Crusted blood", (0.131, 0.019, 0.009))
flesh = enamel("Warm flesh", (0.185, 0.053, 0.024))
umber = enamel("Under eye", (0.103, 0.031, 0.019))
white = enamel("Age clouded eyes", (0.441, 0.294, 0.202), rough=0.26)
glass = enamel("Flecked iris", (0.152, 0.073, 0.036), rough=0.26)
D = V((0, 1, 0))
root = (524, 804, -19)
chest = (522, 638, 21)
neck = (441, 448, 251)
loom = (544, 529, -129)
joint("Root", root)
joint("Spine", chest, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (408, 445, 369), "Head")
joint("Lid", (389, 415, 351), "Head")
joint("Beard", (408, 486, 372), "Jaw")
joint("Loom", loom, "Spine")
joint("Heddle", (539, 241, -221), "Loom")
joint("Belt", (510, 746, 4), "Root")
joint("Spools", (577, 832, 218), "Belt")
joint("Snips", (716, 824, 145), "Belt")
# Orient the wheel three quarters toward the splayed free hand.
axle = V((225, 914, 339))
side = V((0.83, 0, -0.55776)).normalized()
normal = V((0.55776, 0, 0.83)).normalized()
axis = V((normal.x, -normal.z, 0))
crank = axle + normal * 78 + D * 48
grip = crank + normal * 107
top = axle - D * 192
joint("Frame", axle)
joint("Wheel", axle, "Frame")
joint("Handle", grip, "Wheel")
joint("Spindle", axle + D * 290, "Frame")
wr1 = grip - D * 71 - X * 2 - Z * 39
wr2 = top - D * 131 + Z * 3 + X * 9
arms = {
    -1: ((322, 521, 101), (209, 674, 199), wr2),
    1: ((654, 494, 123), (645, 742, 282), wr1),
}
for s in (-1, 1):
    k = "." + str(s)
    sh, el, wr = arms[s]
    joint("Arm" + k, sh, "Spine")
    joint("Forearm" + k, el, "Arm" + k)
    joint("Hand" + k, wr, "Handle" if s > 0 else "Frame")
    joint("Tatter" + k, (542 + s * 173, 182, -167), "Loom")
    joint("Fringe" + k, (523 + s * 188, 602, 19), "Spine")
    joint("Foot" + k, (512 + 191 * s, 1397, 44), "Root")
for i in range(9):
    joint(f"Fold.{i}", root, "Root")
origin = V((512, 844, 517))
joint("Thread", origin)
joint("Shuttle", origin, "Thread")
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


ember = enamel("Weathered skin", (0.134, 0.013, 0.006), 0.014, 0.474)
ridged = enamel("Raised ridges", (0.209, 0.051, 0.024), 0.022, 0.419)
teeth = enamel("Tobacco ivory", (0.429, 0.238, 0.096))
beard = enamel("Coarse beard", (0.066, 0.043, 0.032))
copper = enamel("Copper wire", (0.288, 0.098, 0.032), 0.53, 0.412)
silk = enamel("Singer's red", (0.14, 0.003, 0.003), 0.021, 0.406)
thread = enamel("Borrowed voice", (0.669, 0.069, 0.008), light=1.41)
sinew = enamel("Radiant silk", (0.964, 0.344, 0.061), light=1.72)


# Head tilted into the crook of the shoulder. Local x follows the
# upward slant of his face, from the low eye to his torn temple.
def skull(x, y, d):
    return V((395 + 0.928 * x + 0.374 * y, 439 - 0.374 * x + 0.928 * y, 307 + d))


def facewidth(y):
    return max(
        0.5,
        73
        * sqrt(max(0.00001, 1 - ((y + 2) / 72) ** 2))
        * (1 + 0.061 * peak(y, 4, 13) - 0.19 * peak(y, 43, 21)),
    )


def seam(x):
    return (
        25.5
        - 0.0054 * (x + 2) ** 2
        - 0.071 * x
        - 21 * peak(x, 68, 13)
        + 3 * peak(x, -25, 11)
    )


def mask(x, y):
    w = facewidth(y)
    h = sqrt(max(0, 1 - (x / w) ** 2))
    u = abs(x)
    r = 71 * sqrt(max(0, 1 - ((y + 2) / 72) ** 2))
    z = h * r
    f = 7 * peak(y, -29, 21)
    f += 11 * peak(u, 26, 16) * peak(y, -24, 6) - 11 * peak(u, 26, 11) * peak(y, -13, 7)
    f += 12 * peak(u, 44, 17) * peak(y, 1, 11) + 6 * peak(u, 0, 37) * peak(y, 13, 9)
    f += 28 * peak(x, -3, 11) * peak(y, -4, 17) + 13 * peak(x, -3, 9) * peak(y, 4, 7)
    f += 12 * peak(u, 12, 6) * peak(y, 3, 5)
    f += 19 * peak(u, 4, 29) * peak(y, 46, 13)
    f -= 7 * peak(y, seam(x), 6)
    f += 0.91 * sin(x * 0.61 + y * 0.392) * peak(y, -27, 14) + 0.87 * sin(
        1.41 * y + cos(0.124 * x)
    ) * peak(y, 12, 37)
    f -= 6 * peak(x, 47, 8) * peak(y, -2, 12)
    return skull(x, y, z + f * h)


b.bone = "Jaw"


def cranium(t, v):
    y = -74 + 144 * v
    x = facewidth(y) * sin(tau * t)
    if cos(tau * t) > 0:
        return mask(x, y)
    return skull(x, y, cos(tau * t) * facewidth(y))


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
    y = -74 + 144 * (1 - (np.arange(H) + 0.5) / H)[:, None]
    x = np.sin(ang) * np.array([facewidth(j) for j in y[:, 0]])[:, None]
    forward = np.maximum(0, np.cos(ang))

    def dab(cx, cy, sx, sy):
        return np.exp(-(((np.abs(x) - cx) / sx) ** 2 + ((y - cy) / sy) ** 2)) * forward

    orbit = dab(24, -13, 18, 10)
    blush = dab(46, 5, 15, 10) + dab(4, 2, 10, 16)
    laugh = dab(27, 18, 22, 6)
    highlight = dab(3, -34, 20, 31) + 0.4 * dab(0, 49, 13, 11)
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
    fields[:, :, 0] = 0.366 + tone + 0.092 * blush
    fields[:, :, 1] = 0.119 + tone * 0.54 + 0.016 * blush
    fields[:, :, 2] = 0.081 + tone * 0.39 + 0.013 * blush
    fields[:, :, 3] = 1
    data = bpy.data.images.new("Worn crimson · Heth", width=W, height=H, alpha=False)
    data.pixels.foreach_set(np.clip(fields, 0, 1).ravel())
    data.update()
    data.pack()
    m = panel.copy()
    m.name = "Harsh complexion"
    next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE").image = data
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.716
    return m


grid("Tailor's mask", cranium, 169, 94, complexion(), lambda t, v: (1024 * t, 1536 * v))
b.bone = "Head"
for s in (-1, 1):
    ear = skull(s * 69, 8, -6)
    orb(ear, 13, 21, 10, blood, 15)
    line(
        lambda t: ear + V((s * 12 * sin(t * tau), 18 * cos(t * tau), 8)),
        3.83,
        flesh,
        25,
        7,
    )
    line(
        lambda t: ear
        + V((s * 9 * sin(t * tau), 28 + 19 * cos(t * tau), 3 * sin(t * tau))),
        1.63,
        brass,
        25,
        8,
    )
    line(
        lambda t: mask(12 * s + 3 * cos(t * pi), -0.1 + 7 * t) + Z * 0.27,
        lambda t: 2.79 * sin(t * pi) ** 0.6,
        russet,
        14,
    )

    def eye(t, v):
        x = s * (13 + 24 * t)
        return mask(x, -11.6 - 2.83 * t + (v * 5 - 2.46) * sin(pi * t)) + Z * (
            2.44 + 3.16 * sin(pi * t)
        )

    grid("Setting sun", eye, 18, 7, white)
    c = eye(0.43, 0.497)
    orb(c, 3.1, 3, 1.06, glass, 12)
    orb(c + Z * 1.12, 1.91, 1.82, 0.94, soot)
    orb(c + Z * 2.14 - X * 0.59 - D * 0.76, 0.43, 0.46, 0.27, tooth)
    for i in (0, 1):
        line(
            lambda t: eye(t, i) + Z * 0.9,
            lambda t: 0.43 + 0.87 * sin(pi * t),
            umber,
            17,
            8,
        )
        line(
            lambda t: eye(t, i) + Z * 0.13 + D * (i * 2 - 1) * 1.41,
            lambda t: 0.71 + 1.19 * sin(pi * t),
            ridged,
            17,
            7,
        )
    b.bone = "Lid"
    line(lambda t: eye(t, 0) + Z * 1.27, lambda t: 1.111 * sin(pi * t), ember, 17)
    b.bone = "Head"
    for j in range(3):
        line(
            lambda t: mask(s * (11 + 29 * t), -9 + 2.53 * j + 5 * sin(pi * t) - 6 * t)
            + Z * 0.37,
            lambda t: 0.55 * sin(pi * t),
            umber,
            19,
        )
        line(
            lambda t: mask(s * (3 + j * 4 + 3 * sin(t * 4)), -47 + 23 * t) + Z * 0.51,
            lambda t: 1.04 * sin(pi * t),
            ember,
            16,
        )
    # Ragged eyebrows and the two long ear locks.
    for j in range(25):
        x = s * (10 + j * 1.24)
        y = -22.4 - 4.1 * sin((j + 1) / 19 * pi) + 1.43 * sin(j * 4)
        line(
            lambda t: mask(x + s * 5 * t, y - 2.4 * t + 1.7 * sin(t * pi))
            + Z * (0.71 + 1.72 * sin(pi * t)),
            (0.78, 0.15),
            beard,
            6,
        )
    for i in range(3):
        line(
            lambda t: mask(s * (6 + 38 * t), -37 - i * 5 + 4 * t + sin(7 * t + i))
            + Z * 0.22,
            lambda t: 0.81 * sin(pi * t),
            ember,
            19,
        )
    for j in range(4):
        line(
            lambda t: mask(s * (9 + 4 * t), 1 + 4 * sin(t * pi) + 0.4 * j) + Z * 0.73,
            lambda t: 1.14 * sin(pi * t),
            umber,
            9,
        )

    for j in range(31):
        p = skull(s * rand(54, 71), rand(-28, 11), rand(-26, 6))
        q = p + V((s * rand(13, 74), rand(44, 133), rand(-36, 13)))
        spline = curve([p, p + X * 11 * s, p.lerp(q, 0.441) + X * 7, q])
        line(
            lambda t: spline(t) + X * 5 * sin(j + 17 * t),
            lambda t: 1.89 * (1 - t) ** 0.621,
            beard if j % 4 else dentin,
            19,
        )


def lip(t, v):
    x = -41 + 109 * t
    q = 11.5 * sin(pi * t) ** 0.727
    y = seam(x) + q * (2 * v - 1)
    return mask(x, y) + Z * (4.39 + 6.1 * sin(pi * t))


grid("Choir", lip, 79, 20, velvet)
for row in (0, 1):
    b.bone = "Jaw" if row else "Head"
    for j in range(23):
        t = (j + 0.41 + 0.31 * row) / 23
        if j == 4 and row:
            continue
        p = lip(t, 0.72 if row else 0.278) + Z * 1.84
        orb(
            p,
            rand(1.57, 2.19),
            rand(3.33, 4.98) * sin(pi * t) ** 0.543,
            2.41,
            teeth if j % 5 else dentin,
            10,
        )
    for j in range(3):
        line(
            lambda t: lip(t, row) + D * (2 * row - 1) * j * 1.79 + Z * (3 - j * 0.86),
            lambda t: 1.28 + 1.16 * sin(pi * t),
            ember if j == 0 else ridged,
            63,
            7,
        )
b.bone = "Beard"
for j in range(53):
    x = rand(-31, 14)
    p = mask(x, rand(38, 56))
    q = p + V((rand(-14, 9), rand(19, 68), rand(1, 17)))
    line(
        lambda t: p.lerp(q, t) + X * 2 * sin(17 * t + j),
        lambda t: 1.14 * (1 - t) ** 0.84,
        beard if j % 3 else dentin,
        19,
    )
# The pack frame is also the upright loom. Weave around an offset
# central reed so the front and rear threads cross on every stroke.
b.bone = "Loom"


def rack(x, y, d=0):
    return V((553 + x - 0.063 * (y - 150), y - 0.092 * x, -198 + d + 0.088 * (y - 179)))


def beam(a, c, r):
    path = lambda t: a.lerp(c, t)
    baton(
        path,
        lambda t, v: r / (max(abs(cos(tau * v)), abs(sin(tau * v))) + 0.054),
        lambda t, v: (715 + 8 * sin(v * tau), 164 + 116 * t),
        16,
        13,
    )
    axis = (c - a).normalized()
    for t in (0.039, 0.078, 0.918, 0.949):
        p = path(t)
        line(
            [p - axis * 3, p + axis * 3],
            r * 1.23,
            brass if t < 0.05 or t > 0.923 else iron,
            6,
            11,
        )


for s in (-1, 1):
    beam(rack(153 * s, 51), rack(153 * s, 614), 22)
    for j in (77, 196, 327, 468):
        for i in range(3):
            line(
                lambda t: rack(
                    s * 153 + 26 * cos(tau * t), j + i * 5, 26 * sin(tau * t)
                ),
                3.2,
                silk if i % 2 else brass,
                23,
                6,
            )
    for y in (38, 551):
        p = rack(s * 153, y)
        orb(p, 24, 21, 24, iron, 16)
        orb(p - D * 16, 11, 18, 11, brass, 13)
        orb(p - D * 29, 8, 8, 8, gold)
for y, w, r in [(78, 159, 19), (163, 207, 16), (439, 199, 19), (581, 177, 24)]:
    beam(rack(-w, y), rack(w, y), r)
    for s in (-1, 1):
        orb(rack(w * s, y), 18, 22, 24, brass, 13)
line([rack(0, 35), rack(0, 73)], 7.3, brass, 11)
orb(rack(0, 41), 12, 14, 12, gold, 16)
for j in range(37):
    x = -121 + j * 6.63
    direction = 1 - 2 * (j % 2)
    line(
        [
            rack(x, 71, 24),
            rack(x, 163, 27),
            rack(x, 243, 15 * direction),
            rack(x, 431, -26),
            rack(x, 568, -22),
        ],
        1.82,
        silk if j % 3 else wine,
        27,
    )
    line([rack(x, 579, -11), rack(x, 584, 7), rack(x, 583, 21)], 2.11, red)
    line(
        lambda t: rack(x, 76 + 23 * cos(tau * t), 24 * sin(tau * t)),
        1.95,
        red if j % 4 else brass,
        23,
    )
for j in range(14):
    line(
        lambda t: rack(
            -137 + 274 * t, 386 + 3.77 * j, -16 + 3.1 * cos(37 * pi * t + j * pi)
        ),
        2.55,
        wine if j % 2 else silk,
        68,
    )
b.bone = "Heddle"
beam(rack(-143, 264, -22), rack(143, 264, -22), 11)
for j in range(21):
    x = -130 + j * 13
    line(
        lambda t: rack(
            x + 5.1 * cos(t * tau), 261 + 24 * sin(t * tau), -6 + 12 * sin(2 * t * tau)
        ),
        1.53,
        brass,
        20,
    )
for s in (-1, 1):
    b.bone = "Tatter." + str(s)
    for j in range(2):

        def fray(t, v):
            return rack(
                s * (188 + 11 * j + 13 * sin(t * 9 + j)),
                165 + v * (211 + 69 * j + 33 * sin(t * 31)),
                (t - 0.5) * 44 + 8 * cos(v * 13) + 8 * sin(t * 13),
            )

        grid(
            "Bled strips",
            fray,
            24,
            24,
            panel,
            lambda t, v: (773 + 15 * t, 208 + 136 * v),
        )
        for i in range(14):
            p = fray(i / 14, 1)
            line(
                [p, p + D * rand(5, 57) + X * rand(-11, 11)],
                (1.83, 0.18),
                silk if i % 4 else dentin,
                6,
            )
    b.bone = "Loom"
    beam(rack(s * 154, 434), V((518 + s * 166, 419, 79)), 14)
    p = rack(s * 151, 433, -21)
    q = V((519 + s * 171, 429, 106))
    line([p, q], 5.66, brass, 10)
    orb(q, 22, 23, 21, brass, 14)
# The spine climbs toward the loom, curling under its harness. Broken
# seams and a torn apron leave the waist instruments readable in profile.
b.bone = "Spine"


def torso(t, v):
    x, y, d, r, h = rows(
        [
            (477, 357, 81, 24, 26),
            (486, 376, 84, 96, 113),
            (501, 416, 73, 152, 146),
            (509, 479, 64, 192, 167),
            (515, 554, 53, 169, 155),
            (522, 613, 29, 139, 134),
            (525, 691, 7, 141, 118),
            (523, 758, 2, 166, 123),
        ],
        v,
    )
    a = t * tau
    f = 6 * sin(6 * a + v * 4) + 5 * cos(4 * a) + 3 * sin(21 * a - v * 3)
    return V((x + (r + f) * sin(a), y + 0.31 * (r + f) * cos(a), d + (h + f) * cos(a)))


grid(
    "Bent back",
    torso,
    76,
    48,
    panel,
    lambda t, v: (596 + 25 * sin(6 * tau * t), 488 + 77 * v),
)
nape = curve([(498, 493, 81), (477, 429, 166), (440, 448, 235), (417, 452, 307)])
baton(
    nape,
    lambda t, v: 68 + 18 * cos(5 * t) + 7 * sin(v * tau * 9 + t * 2),
    lambda t, v: (514 + 11 * cos(v * tau), 568 + 53 * t),
    24,
    39,
)
for s in (-1, 1):
    a = V((512 + 147 * s, 438, 93))
    b0 = V((512 + 94 * s, 661, 143))
    spline = curve(
        [
            (536 + 152 * s, 425, -116),
            a - D * 36,
            a + Z * 91,
            (513 + 121 * s, 546, 201),
            b0,
            (525 + 127 * s, 727, 84),
        ]
    )

    def belt(t, v):
        return spline(t) + V((38 * (v - 0.5), -4 * cos(v * pi), 2 * sin(pi * v)))

    grid("Harness", belt, 36, 7, panel, lambda t, v: (528 + 18 * v, 581 + 49 * t))
    for k in (0.041, 0.971):
        line(lambda t: belt(t, k), 2.61, skin, 35)
    for i in range(11):
        p = belt(0.312 + 0.048 * i, 0.5) + Z * 2
        orb(p, 2.71, 3.6, 2.19, brass, 8)
    for j in (0.394, 0.613):
        line(
            [
                belt(j - 0.039, 0.01) + Z * 3,
                belt(j + 0.039, 0.01) + Z * 3,
                belt(j + 0.039, 0.99) + Z * 3,
                belt(j - 0.039, 0.99) + Z * 3,
                belt(j - 0.039, 0.01) + Z * 3,
            ],
            3.4,
            brass,
            21,
        )
        line([belt(j, 0.12) + Z * 4, belt(j, 0.826) + Z * 4], 2.74, brass)
    for j in range(6):
        p = V((503 + s * (45 + j * 13), 575, 200))
        q = V((514 + s * 127, 576 + j * 11, 115))
        line([p, p.lerp(q, 0.47) - D * 13, q], (3, 0.33), ember, 12)
    b.bone = "Fringe." + str(s)

    def mantle(t, v):
        return V(
            (
                524 + s * (179 + 42 * v + 21 * sin(13 * t + 3 * v) + 8 * cos(19 * t)),
                575 + 572 * v + 69 * v**5 * sin(t * 39),
                75 - 166 * t + 18 * cos(17 * v + t * 13),
            )
        )

    grid("Tatters", mantle, 53, 26, panel, lambda t, v: (744 + 64 * t, 662 + 405 * v))
    for j in range(37):
        p = mantle(j / 37, 1)
        line([p, p + D * rand(4, 51) + X * rand(-9, 9)], (2.32, 0.16), satin, 5)
    b.bone = "Spine"
b.bone = "Fold.0"


def skirt(a, t):
    z, r, rd, dy = rows(
        [
            (669, 139, 104, 3),
            (777, 179, 129, 2),
            (934, 197, 175, -18),
            (1061, 239, 197, -32),
            (1223, 256, 218, -34),
            (1349, 284, 249, -51),
        ],
        t,
    )
    a += 0.069 * sin(7 * t)
    wave = 7 * sin(17 * a + 6 * t) + 7 * cos(38 * a - 2 * t)
    return V(
        (
            512 + (r + wave) * sin(a),
            z + t**5 * (25 * cos(7 * a) + 9 * sin(61 * a) + 7 * cos(82 * a)),
            dy + (rd + wave) * cos(a),
        )
    )


grid(
    "Patchwork",
    lambda t, v: skirt(t * tau, v),
    193,
    55,
    panel,
    lambda t, v: (512 + 61 * sin(t * 4 * tau), 1023 + 286 * v),
)
for j in range(119):
    p = skirt(tau * j / 119, 0.994)
    line([p, p + D * rand(9, 72) + X * rand(-12, 19)], (3.5, 0.21), satin, 8)
for i in range(2):

    def coat(t, v):
        a = t * tau
        radial = V((sin(a), 0, cos(a)))
        p = skirt(a, 0.071 + (0.773 - 0.19 * i) * v)
        return (
            p
            + radial * (15 + 24 * i)
            + D
            * (41 * sin(a * 3) * v + 17 * cos(a * 32) * v**7 + 7 * cos(97 * a) * v**7)
        )

    grid(
        "Torn outer lap",
        coat,
        121,
        23,
        panel,
        lambda t, v: (682 + 34 * cos(4 * tau * t), 998 + 144 * v),
    )
    for j in range(93):
        p = coat(j / 93, 1)
        line([p, p + D * rand(5, 42) + X * rand(-22, 13)], (3.11, 0.14), satin, 4)
b.bone = "Belt"
for j in range(3):

    def waist(t):
        a = t * tau
        return V(
            (512 + 219 * sin(a), 674 + j * 63 + 38 * cos(a + 0.38 * j), 181 * cos(a))
        )

    baton(
        waist,
        lambda t, v: 17 + 4 * sin(7 * tau * v + t * 13),
        lambda t, v: (605 + 22 * sin(v * tau), 783 + 25 * sin(t * tau)),
        72,
        14,
    )
    for i in range(27):
        p = waist(i / 27)
        orb(
            p + 18 * V((sin(i * tau / 27), 0, cos(i * tau / 27))),
            3.89,
            3.96,
            3.73,
            brass,
            8,
        )
for s in (-1, 1):
    at = V((512 + 108 * s, 849, 179))
    line([(522, 758, 193), at, (512 + 211 * s, 742, 58)], 2.3, brass, 27)
    for i in range(17):
        path = curve([(522, 758, 193), at, (512 + 211 * s, 742, 58)])
        p = path(i / 17)
        line(
            lambda t: p
            + V((5.2 * cos(tau * t), 7 * sin(tau * t), 3 * cos(2 * tau * t))),
            1.37,
            brass,
            14,
        )
b.bone = "Spools"
for j in range(5):
    c = V((484 + j * 29, 927 + 28 * sin(j), 228 - 3 * j))
    line([(577, 813, 194), c], 1.89, brass, 8)
    line([c - D * 69, c + D * 67], 7.42, brass, 6, 10)
    line([c - D * 36, c + D * 36], 13.32, red if j % 2 else silk, 10, 10)
    line(
        lambda t: c + V((14 * sin(34 * pi * t), 67 * (t - 0.5), 14 * cos(34 * pi * t))),
        1.47,
        ember if j % 2 else silk,
        128,
        4,
    )
    for k in (-1, 1):
        line([c + D * (36 * k), c + D * (44 * k)], 15.1, brass, 5, 9)
b.bone = "Snips"
pivot = V((683, 968, 176))
for s in (-1, 1):
    p = pivot + X * s * 17 - D * 74
    line(lambda t: p + X * 14 * sin(t * tau) + D * 24 * cos(t * tau), 3.8, brass, 22, 7)
    line(
        [p + D * 23, pivot, pivot - X * s * 14 + D * 106],
        lambda t: 4.88 * (1 - t * t) + 0.21,
        coal,
        18,
        8,
    )
    line([p - D * 24, (716, 819, 162)], 2.7, brass, 12)
orb(pivot, 7, 7, 5, gold)
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Foot" + k
    x = 512 + 191 * s
    path = curve([(x, 1211, 4), (x, 1328, 22), (x, 1419, 44), (x + 18 * s, 1454, 112)])
    baton(
        path,
        lambda t, v: 35 + 9 * sin(8 * t) + 4 * sin(7 * v * tau + 3 * t),
        lambda t, v: (744 + 14 * sin(tau * v), 1380 + 55 * t),
        28,
        24,
    )
    orb((x + s * 14, 1469, 79), 42, 35, 57, ember, 15)
    for j in range(5):
        toe = V((x + s * (j * 18 - 9), 1489, 208 - 13 * j))
        path = curve([(x + s * (j * 11 - 9), 1452, 105), toe - Z * 51 - D * 14, toe])
        baton(
            path,
            lambda t, v: 11 + 2 * cos(t * 13) - j * 0.45,
            lambda t, v: (766 + 8 * sin(v * tau), 1456 + 33 * t),
            16,
            12,
        )
        orb(toe, 12 - 0.51 * j, 15, 17, ember)
        orb(toe + Z * 12 - D * 8, 8 - j * 0.32, 4.6, 9, dentin)
# The horizontal crank and the iron halo are one rigid wheel. The
# winding mechanism below has a separate rotation and a cast foot.
b.bone = "Frame"


def hub(u=0, d=0, z=0):
    return axle + side * u + D * d + normal * z


for s in (-1, 1):
    beam(hub(0, -11, s * 51), hub(0, 326, s * 51), 15.1)
    for y in (109, 189, 243, 319):
        line(
            [hub(0, y, s * 51), hub(0, y + 11, s * 51)],
            18.3,
            brass if y != 189 else coal,
            6,
            12,
        )
        line([hub(0, y - 6, s * 51), hub(0, y - 2, s * 51)], 20.4, iron, 6, 11)
    for i in (-1, 1):
        p = hub(i * 87, 562, s * 66)
        foot = curve(
            [hub(0, 353, s * 51), hub(i * 39, 424, s * 71), hub(i * 84, 482, s * 77), p]
        )
        baton(
            foot,
            lambda t, v: 14 + 8 * sin(t * 7) + 3 * cos(tau * v * 4),
            lambda t, v: (233 + 9 * sin(v * tau), 1281 + 84 * t),
            26,
            13,
        )
        line([p - D * 11, p + D * 20], 21.5, iron, 4, 13)
        line([p + D * 4, p + D * 11], 22.2, brass, 4, 13)
        line([p + D * 18, p + D * 28], 23.2, coal, 4, 13)
        orb(p + D * 28, 23, 0.001, 23, coal, 12)
    beam(hub(-32, 342, 72 * s), hub(33, 342, 72 * s), 11.2)
    beam(hub(0, 335, 72 * s), hub(0, 395, 41 * s), 9)
    p = hub(0, 124, 57 * s)
    q = hub(-209, 47, 57 * s)
    line([p, p - side * 46, q], 6.8, brass, 18)
    for j in range(5):
        a = q.lerp(p, j / 5)
        line(
            [a - D * 32, a + D * 57],
            lambda t: 5.1 * sin(pi * t) ** 0.762 + 0.19,
            iron,
            9,
            8,
        )
        orb(a, 9, 9, 8, brass)
line([hub(0, -12, -94), hub(0, -12, 71)], 19, iron, 7, 12)
b.bone = "Spindle"
line([hub(0, 291, -48), hub(0, 291, 48)], 34, wine, 8, 19)
line(
    lambda t: hub(33 * sin(39 * tau * t), 291 + 33 * cos(39 * tau * t), 73 * (t - 0.5)),
    2.13,
    silk,
    187,
    4,
)
for s in (-1, 1):
    line([hub(0, 291, 45 * s), hub(0, 291, 52 * s)], 39.7, brass, 6, 17)
b.bone = "Wheel"


def rim(a, r=182, z=0):
    return hub(r * cos(a), r * sin(a), z)


for r, z, w, m in [
    (181, 0, 16, iron),
    (172, 11, 5, brass),
    (188, -8, 5, brass),
    (187, 10, 3, coal),
    (162, 0, 6, coal),
    (50, 0, 7, brass),
]:
    line(lambda t: rim(t * tau, r, z), w, m, 96, 10)
for j in range(20):
    a = tau * j / 20
    p = rim(a, 22)
    q = rim(a, 175)
    line(
        [p, p.lerp(q, 0.436), q],
        lambda t: 5.7 + 2.5 * cos(t * 11) + 3 * sin(t * pi),
        coal if j % 2 else iron,
        12,
        8,
    )
    for r in (45, 151):
        line([rim(a, r), rim(a, r + 9)], 9.3, brass, 4, 8)
    orb(rim(a, 183, 14), 5.6, 5.7, 5.9, gold)
line([hub(0, 0, -44), hub(0, 0, 59)], 32, brass, 11, 20)
for z in (-28, -5, 21, 42):
    line(lambda t: rim(t * tau, 31, z), 4.66, iron, 28)
line([hub(0, 0, 47), hub(0, 0, 78), crank], 10.2, coal, 16, 9)
line([crank, crank + normal * 178], 10.3, brass, 5, 12)
for z in (11, 33, 163):
    line([crank + normal * z, crank + normal * (z + 9)], 18.9, brass, 6, 13)
b.bone = "Handle"
line([grip - normal * 67, grip + normal * 59], 14.04, iron, 4, 16)
# Four long fingers hover over and ride the upper iron rim. The other
# five keep a closed grip around the turning spindle.
for s, (a, e, w) in arms.items():
    k = "." + str(s)
    sh, el, wr = map(V, (a, e, w))
    b.bone = "Arm" + k
    path = curve([sh, sh.lerp(el, 0.19) + X * 16 * s, sh.lerp(el, 0.47), el])
    baton(
        path,
        lambda t, v: 48
        + 24 * sin(t * pi)
        + 5 * sin(tau * v * 4 + 3 * t)
        + 11 * cos(pi * t),
        lambda t, v: (593 + 21 * sin(tau * v), 474 + 86 * t),
        28,
        29,
    )
    orb(sh, 71, 71, 69, ember, 19)
    b.bone = "Forearm" + k
    path = curve([el, el.lerp(wr, 0.39) - D * 16, wr])
    baton(
        path,
        lambda t, v: 49 - 26 * t + 7 * sin(5 * t) + 3 * cos(tau * v * 7 + 2 * t),
        lambda t, v: (596 + 19 * sin(tau * v), 495 + 47 * t),
        32,
        28,
    )
    orb(el, 48, 49, 46, blood, 19)
    for j in range(4):
        line(
            lambda t: path(t)
            + Z * (47 - 27 * t + 4 * sin(t * 6))
            + X * ((j - 1.5) * 9 + 6 * sin(t * 16 + j)),
            lambda t: 2 * sin(pi * t),
            flesh,
            21,
            6,
        )
    b.bone = "Hand" + k
    orb(wr, 23, 23, 23, ember, 19)
    if s > 0:
        knuckle = grip - D * 31 + side * 8
        orb(knuckle, 26, 25, 30, ember, 16)
        baton(
            curve([wr, wr.lerp(knuckle, 0.47), knuckle]),
            lambda t, v: 24 + 6 * t + 2 * sin(tau * v * 6),
            lambda t, v: (334 + 11 * cos(tau * v), 885 + 35 * t),
            13,
            21,
        )
        for j in range(4):
            axis0 = grip + normal * (j * 19 - 28)
            p = axis0 + side * 4 - D * 31
            mid = axis0 + side * 21 - D * 11
            low = axis0 + side * 21 + D * 12
            end = axis0 + D * 21 - side * 9
            path = curve([wr + normal * (j - 1.5) * 7, p, mid, low, end])
            baton(
                path,
                lambda t, v: 11.4 - 3.9 * t + 0.791 * sin(t * 27),
                lambda t, v: (340 + 5 * sin(tau * v), 900 + 48 * t),
                23,
                11,
            )
            orb(p, 11, 11, 11, ember, 10)
            orb(low, 9, 8, 8, flesh)
            orb(end, 7.9, 7.7, 7.4, ember)
            orb(end + D * 6, 5, 2, 5, dentin)
            line([wr + normal * (j - 1) * 8 + Z * 21, p + Z * 6], 2.1, ridged, 6)
        thumb = curve(
            [
                wr,
                grip - normal * 32 - side * 24 - D * 17,
                grip - normal * 28 - side * 21 + D * 5,
                grip - normal * 24 - side * 12 + D * 18,
            ]
        )
        baton(
            thumb,
            lambda t, v: 13 - 4 * t,
            lambda t, v: (341 + 8 * sin(tau * v), 918 + 21 * t),
            17,
            12,
        )
    else:
        fist = top - D * 74 + normal * 7 - side * 26
        orb(fist, 35, 30, 36, ember, 16)
        baton(
            curve([wr, wr.lerp(fist, 0.5), fist]),
            lambda t, v: 23 + 16 * t + 2 * sin(5 * tau * v),
            lambda t, v: (163 + 16 * sin(v * tau), 598 + 56 * t),
            18,
            19,
        )
        for j in range(4):
            u = j - 1.5
            p = fist + side * (21 * u) + normal * (14 * u)
            q = top + side * (-33 + u * 35) + normal * 34 - D * 33
            tip = top + side * (-88 + u * 41) + normal * 32 + D * (49 + 16 * abs(u))
            if j == 3:
                q = top + side * 24 - D * 46 + normal * 12
                tip = top + side * 7 - D * 4
            path = curve([wr + side * u * 9, p, q, tip])
            baton(
                path,
                lambda t, v: 13.2 - 5.7 * t + 1.02 * sin(17 * t),
                lambda t, v: (151 + 8 * sin(v * tau), 629 + 79 * t),
                29,
                13,
            )
            orb(p, 12, 13, 14, ember)
            orb(q, 11, 11.1, 11.3, ember)
            orb(tip, 7.7, 7.6, 7.7, blood)
            line(
                [
                    tip - normal * 4,
                    tip + D * 8 + normal * 3,
                    tip + D * (8 if j == 3 else 36) - normal * 4,
                ],
                (6.9, 0.12),
                nail,
                11,
                8,
            )
            line([wr + side * u * 8 + Z * 18, p + Z * 11, q + Z * 6], 1.31, flesh, 14)
# The thread springs off the wheel as a woven lozenge. Fine, inset
# bronze yarn carriers keep the edges legible in profile.
b.bone = "Thread"
for i in range(10):

    def glyph(t):
        x = 2 * t - 1
        a = pi * 4 * t + i * tau / 10
        return origin + V(
            (276 * x, 122 * sin(pi * t) * cos(a), 73 * sin(pi * t) * sin(a))
        )

    line(glyph, lambda t: 1.2 + 1.74 * sin(pi * t), thread if i % 3 else sinew, 48)
for s in (-1, 1):
    p = origin + X * s * 271
    line(
        [p - X * 17 * s, p, p + X * 18 * s],
        lambda t: 0.4 + 8.81 * sin(t * pi),
        brass,
        13,
        10,
    )
b.bone = "Shuttle"
for j in range(3):
    line(
        lambda t: origin
        + V((111 * sin(t * tau), 71 * cos(t * tau), 21 * sin(5 * tau * t + j * 1.8))),
        1.88,
        sinew,
        54,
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
    x, y, d = (v.co.x * S, 1504 - v.co.z * S, -v.co.y * S)
    if label == "Fold.0":
        f = (atan2(x, d + 36) % tau) * 9 / tau
        i = int(f)
        h = max(0, min(1, (y - 727) / 383))
        weigh(
            v,
            label,
            [
                ("Root", 1 - h),
                (f"Fold.{i}", h * (1 - f + i)),
                (f"Fold.{(i+1)%9}", h * (f - i)),
            ],
        )
    elif label == "Jaw":
        u = x + 117
        yy = y - 439
        a = max(0, min(1, (0.374 * u + 0.928 * yy - 3) / 31))
        weigh(v, label, [("Head", 1 - a), ("Jaw", a)])
counts = dict(Idle=116, Move=48, Attack=84, Hit=22, Victory=93, Yield=72)


def pose(name, t, p, key, beat):
    f = t * counts[name]
    idle = float(name == "Idle")
    move = float(name == "Move")
    breath = idle * sin(p)
    turn = beat("Idle", 0.128, 0.416, 0.497, 0.811)
    wink = beat("Idle", 0.594, 0.622, 0.653, 0.691)
    step = move * sin(p)
    sway = move * cos(p)
    wind = beat("Attack", 0.009, 0.273, 0.32, 0.473)
    point = beat("Attack", 0.192, 0.358, 0.403, 0.518)
    cast = beat("Attack", 0.336, 0.531, 0.559, 0.793)
    recoil = beat("Attack", 0.548, 0.697, 0.761, 0.944)
    shiver = beat("Attack", 0.698, 0.81, 0.868, 0.986)
    hurt = beat("Hit", 0.003, 0.174, 0.243, 0.689)
    gasp = beat("Hit", 0.18, 0.424, 0.571, 0.998)
    shout = beat("Victory", 0.031, 0.181, 0.246, 0.423)
    hum = beat("Victory", 0.234, 0.483, 0.748, 0.927)
    bow = beat("Victory", 0.674, 0.841, 0.877, 0.999)
    trip = beat("Yield", 0.017, 0.202, 0.287, 0.448)
    lean = beat("Yield", 0.191, 0.698)
    sink = beat("Yield", 0.43, 0.937)
    shift = V(
        (
            0.011 * breath
            - 0.034 * turn
            + 0.033 * sway
            + 0.041 * wind
            - 0.048 * point
            + 0.043 * cast
            + 0.002 * hurt
            - 0.053 * shout
            - 0.038 * hum
            + 0.049 * bow
            + 0.066 * trip
            - 0.073 * lean,
            -0.012 * turn
            + 0.026 * step
            + 0.053 * wind
            - 0.082 * cast
            + 0.041 * recoil
            + 0.025 * hurt
            - 0.031 * hum
            - 0.076 * bow
            + 0.059 * trip
            - 0.035 * lean,
            0.014 * breath
            - 0.022 * step**2
            - 0.061 * wind
            + 0.043 * point
            - 0.037 * cast
            - 0.027 * shiver
            - 0.038 * gasp
            - 0.036 * hurt
            + 0.045 * shout
            - 0.023 * hum
            - 0.073 * bow
            - 0.075 * trip
            - 0.218 * lean,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.019 * breath
        + 0.059 * turn
        + 0.033 * move
        - 0.187 * wind
        - 0.076 * point
        + 0.247 * cast
        - 0.163 * recoil
        + 0.041 * shiver
        - 0.209 * hurt
        + 0.127 * gasp
        - 0.177 * shout
        + 0.059 * hum
        + 0.243 * bow
        - 0.124 * trip
        + 0.324 * sink
    )
    twist = (
        0.047 * breath
        + 0.113 * turn
        + 0.099 * step
        - 0.208 * wind
        + 0.064 * point
        + 0.142 * cast
        - 0.099 * recoil
        + 0.233 * hurt
        + 0.261 * shout
        + 0.133 * hum * sin(4 * p)
        - 0.098 * bow
        - 0.172 * trip
        + 0.193 * lean
    )
    spine = (
        Q(Z, twist)
        @ Q(X, pitch)
        @ Q(
            Y,
            -0.062 * turn
            + 0.038 * sway
            + 0.081 * wind
            - 0.083 * cast
            - 0.138 * hurt
            + 0.116 * hum
            + 0.191 * lean
            - 0.148 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.106 * breath
            - 0.384 * turn
            - 0.147 * step
            + 0.186 * wind
            - 0.173 * cast
            - 0.216 * hurt
            + 0.163 * shout
            - 0.284 * hum * sin(p * 4)
            + 0.108 * bow
            - 0.211 * lean,
        )
        @ Q(
            X,
            -0.027 * breath
            + 0.119 * turn
            - 0.048 * move
            - 0.131 * wind
            - 0.109 * cast
            + 0.128 * recoil
            + 0.156 * hurt
            - 0.121 * shout
            - 0.083 * hum
            + 0.084 * bow
            - 0.165 * trip
            + 0.133 * sink,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.021 * (idle + breath)
            + 0.019 * move
            + 0.044 * turn
            + 0.096 * point
            + 0.152 * cast
            + 0.093 * hurt
            + 0.127 * shout
            + 0.089 * hum * (1 + sin(8 * p))
            + 0.061 * trip
            + 0.113 * sink,
        ),
    )
    key(
        "Lid",
        Q(),
        -Z
        * (
            0.0038 * wink
            + 0.0032 * recoil
            + 0.0038 * hurt
            + 0.0036 * bow
            + 0.0048 * sink
        ),
    )
    key(
        "Beard",
        Q(
            X,
            -0.064 * breath
            + 0.089 * step
            - 0.175 * wind
            + 0.229 * cast
            + 0.112 * hurt
            - 0.144 * shout
            + 0.117 * hum
            - 0.28 * sink,
        ),
    )
    key(
        "Loom",
        Q(
            X,
            -0.33 * pitch
            + 0.019 * breath
            + 0.033 * sway
            - 0.05 * cast
            + 0.098 * shiver
            + 0.085 * bow,
        ),
    )
    key("Belt", Q(Z, 0.353 * twist))
    key(
        "Spools",
        Q(
            X,
            -0.34 * pitch
            + 0.123 * step
            + 0.043 * point
            + 0.11 * recoil
            - 0.105 * gasp
            + 0.144 * hum,
        ),
    )
    key(
        "Snips",
        Q(
            Y,
            0.042 * breath
            + 0.223 * sway
            + 0.298 * wind
            - 0.287 * cast
            + 0.211 * recoil
            - 0.408 * hurt
            + 0.318 * hum
            - 0.19 * bow
            - 0.344 * lean,
        ),
    )
    # Reverse the drive before throwing a bolt of woven silk. Keep the
    # handle upright on its bearing, following the pin rather than spinning.
    a = (
        p * (idle + move)
        + 0.13 * breath
        - 0.611 * turn
        - 1.61 * wind
        + 2 * tau * beat("Attack", 0.305, 0.684)
        - 0.471 * shiver
        - 0.69 * hurt
        + 0.248 * gasp
        + 3 * tau * beat("Victory", 0.134, 0.826)
        - 0.721 * trip
        - 2.96 * lean
    )
    q = Q(axis, a)
    frame = V((0.021 * sway, -0.039 * step, 0))
    key("Frame", Q(), frame)
    key("Wheel", q)
    key("Handle", q.inverted())
    key("Spindle", Q(axis, 3 * a))
    key("Heddle", Q(), Z * (0.028 * sin(a * 2)))
    for s, (shoulder, elbow, wrist) in arms.items():
        k = "." + str(s)
        A, E, W = map(world, (shoulder, elbow, wrist))
        target = W + frame
        if s > 0:
            lever = world(grip) - world(axle)
            target += q @ lever - lever
        shoulder0 = world(chest) + shift + spine @ (A - world(chest))
        u, v = E - A, W - E
        goal = spine.inverted() @ (target - shoulder0)
        direction = goal.normalized()
        dist = max(
            abs(u.length - v.length) + 0.0001,
            min(goal.length, u.length + v.length - 0.0001),
        )
        along = (u.length_squared - v.length_squared + dist**2) / (2 * dist)
        prefer = (u + v).rotation_difference(goal) @ u
        mid = direction * along + (
            prefer - direction * direction.dot(prefer)
        ).normalized() * sqrt(max(1e-9, u.length_squared - along**2))
        upper = u.rotation_difference(mid)
        lower = v.rotation_difference(direction * dist - mid)
        assert abs(dist - goal.length) < 0.00001, (name, t, k, dist - goal.length)
        key("Arm" + k, upper)
        key("Forearm" + k, upper.inverted() @ lower)
        key("Hand" + k, Q())
        key(
            "Fringe" + k,
            Q(
                X,
                -0.63 * pitch
                + 0.145 * step * s
                + 0.187 * wind
                - 0.248 * cast
                + 0.231 * hurt
                - 0.129 * bow,
            ),
        )
        key(
            "Tatter" + k,
            Q(
                X,
                -0.034 * breath
                + 0.087 * step * s
                - 0.199 * wind
                + 0.351 * cast
                - 0.144 * recoil
                + 0.241 * hurt
                + 0.178 * hum
                - 0.17 * sink,
            )
            @ Q(Y, 0.159 * s * sway + 0.141 * cast - 0.196 * hurt),
        )
        lift = max(0, s * sway)
        key(
            "Foot" + k,
            Q(),
            V(
                (
                    0.013 * lift * s,
                    -0.132 * step * s - (0.107 * cast if s > 0 else -0.066 * wind),
                    0.087 * lift,
                )
            )
            - shift,
        )
    for j in range(9):
        ang = tau * j / 9
        wave = idle * sin(p + ang) + move * sin(p - 2 * ang)
        key(
            f"Fold.{j}",
            Q(
                Z,
                0.019 * wave
                + 0.051 * wind
                - 0.061 * cast
                + 0.049 * hurt
                + 0.074 * hum
                - 0.068 * lean,
            ),
            V(
                (
                    0.013 * wave - 0.041 * cast,
                    -0.095 * step * sin(ang) - 0.049 * cast + 0.04 * bow + 0.083 * lean,
                    0.024 * move * (1 + sin(ang + p)) + 0.024 * cast * (1 + cos(ang)),
                )
            )
            - shift,
        )

    def ramp(start, end):
        return beat("Attack", start / 84, end / 84)

    travel = ramp(30, 46)
    center = world(grip).lerp(V((0, -1.385, 0.759)), travel)
    center.z += 0.107 * sin(pi * travel)
    center.y -= 0.132 * ramp(46, 53)
    center = world(origin).lerp(center, ramp(22, 29) - ramp(55, 63))
    intensity = ramp(29, 45) - ramp(46, 55)
    key("Thread", Q(Y, pi * (travel - ramp(56, 72))), center - world(origin))
    key("Shuttle", Q(X, tau * travel))
    pb = rig.pose.bones["Thread"]
    pb.scale = (max(0.0001, intensity),) * 3
    pb.keyframe_insert("scale", frame=round(f))


bake(rig, counts.values(), pose)
