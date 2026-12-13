"""The Lodger in Brass. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the brass eye, grin and swinging jambs independently.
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
    "The Lodger in Brass", bpy.data.armatures.new("Gaoler of the Homeward Door")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Lost latch", bpy.data.meshes.new("The Lodger in Brass"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1843)
rand = rng.uniform
panel = paint(
    "The Lodger in Brass's register",
    Path(__file__).resolve().parents[3]
    / "site/factions/ninth_hour/the_lodger_in_brass.png",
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
S = 545


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1171 - y) / S))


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
root = (396, 483, -42)
cage = (394, 407, 2)
neck = (398, 176, 93)
chin = (410, 180, 188)
eyes = (381, 131, 197)
knob = (429, 126, 236)
ring = (400, 87, 188)
keys = (438, 456, 168)
arms = {
    -1: ((262, 193, 42), (122, 346, 23), (174, 263, 197)),
    1: ((527, 193, 35), (644, 353, 12), (607, 266, 201)),
}
legs = {
    -1: ((345, 523, -44), (322, 816, 37), (298, 1091, 23)),
    1: ((451, 523, -45), (483, 816, -66), (472, 1091, -74)),
}
posts = {-1: (243, 505, 164), 1: (548, 505, 164)}
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", chin, "Head")
joint("Eye", eyes, "Head")
joint("Lid", (381, 126, 205), "Head")
joint("Knob", knob, "Head")
joint("Knocker", ring, "Head")
joint("Keyring", keys, "Root")
for i in range(8):
    joint(
        f"Key.{i}",
        (
            446 + 31 * sin(tau * i / 8),
            492 + 31 * cos(tau * i / 8),
            181 + 14 * cos(i * 3.7),
        ),
        "Keyring",
    )
for s in (-1, 1):
    k = "." + str(s)
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Post" + k, posts[s], "Root")
    joint("Hand" + k, arms[s][2], "Post" + k)
    joint("Sleeve" + k, arms[s][1], "Forearm" + k)
    joint("Hair" + k, (403 + s * 48, 98, 137), "Head")
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
    joint("Coat" + k, root, "Root")
joint("Train", root, "Root")
joint("Velvet", (391, 487, 108), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
flesh = enamel("Ruddy", (0.208, 0.099, 0.067))
scar = enamel("Salt burn", (0.142, 0.046, 0.033))
brow = enamel("Whiskers", (0.061, 0.028, 0.014))
shadow = enamel("Pinch", (0.046, 0.014, 0.008))
lock = enamel("Silvering hair", (0.123, 0.072, 0.052))
dark = enamel("Keyhole", (0.002, 0.001, 0.001))
lip = enamel("Lip", (0.173, 0.056, 0.044))
sclera = enamel("Tired sclera", (0.306, 0.21, 0.136))
spark = enamel("Window light", (0.841, 0.693, 0.446), light=0.72)
rose = enamel("Crimson", (0.068, 0.009, 0.01))
blue = enamel("Lapis lining", (0.021, 0.017, 0.026))
copper = enamel("Scored brass", (0.331, 0.145, 0.046), 0.89, 0.41)
wood = enamel("Oak", (0.098, 0.046, 0.02))
# Model the sunken temple, fleshy cheek and point of the chin in one
# continuous shell. The eye, teeth and latch ride separate mobile joints.
b.bone = "Head"


def planes(x, y):
    u = x - 401
    # Furrowed forehead and an asymmetric pair of sockets.
    f = 2.41 * sin(0.811 * y + 0.28 * sin(0.31 * x) + 0.064 * abs(u)) * peak(y, 101, 12)
    f += 13 * peak(abs(u), 23, 18) * peak(y, 118 + 0.186 * u, 8)
    f -= 16 * peak(x, 381, 13) * peak(y, 131, 8) + 7 * peak(x, 428, 16) * peak(
        y, 127, 10
    )
    f += 2.31 * sin(1.08 * u) * peak(y, 114, 8) * peak(u, 1, 11)
    f += 7 * peak(abs(u), 29, 11) * peak(y, 145 - 0.16 * u, 8)
    f += 2.5 * sin(y * 1.58 + 0.053 * u) * peak(y, 139, 4) * peak(x, 381, 13)
    # Crooked hooked nose and wings.
    f += peak(x, 402 + 0.143 * (y - 130), 6.18) * (
        11 * peak(y, 134, 15) + 23 * peak(y, 153, 8)
    )
    f += 10 * peak(abs(x - 405), 9, 4.1) * peak(y, 152, 4)
    # Smile grooves climb to the nose and cut into the jowls.
    cleft = abs(x - 406) - 29 + 12 * peak(y, 151, 9) + 9 * peak(y, 189, 11)
    f += (-6 * peak(cleft, 0, 2) + 4 * peak(cleft, 4, 2.6)) * peak(y, 169, 22)
    f -= 9 * peak(x, 406, 22) * peak(y, 176, 8)
    f += 4 * peak(abs(x - 409), 4, 5) * peak(y, 206, 7)
    return f


def visage(t, v):
    x, y, z, r, h = rows(
        [
            (399, 54, 145, 0, 0),
            (399, 58, 145, 22, 21),
            (399, 69, 145, 39, 44),
            (400, 84, 147, 49, 56),
            (401, 106, 147, 55, 65),
            (401, 125, 149, 54, 69),
            (402, 142, 154, 53, 66),
            (404, 157, 159, 46, 62),
            (406, 174, 161, 41, 55),
            (407, 189, 165, 32, 48),
            (409, 201, 181, 22, 37),
            (410, 209, 199, 14, 23),
            (410, 215, 203, 9, 12),
            (411, 217, 202, 0, 0),
        ],
        v,
    )
    a = tau * t
    x += r * sin(a)
    d = z + cos(a) * h + max(0, cos(a)) ** 0.55 * planes(x, y)
    return V((x, y, d))


def complexion(t, v):
    x, y, z = visage(t, v)
    if cos(t * tau) < 0.16:
        return (353 + 13 * sin(v * 7), 109 + 31 * cos(tau * t))
    if y < 61:
        return (x, 61 + 0.31 * (61 - y))
    if y > 212:
        return (x, 212)
    return (x, y)


grid("Gatekeeper", visage, 124, 93, panel, complexion)
# The nose curls down over pursed lips.
baton(
    curve([(402, 132, 223), (404, 146, 236), (405, 154, 241), (406, 159, 232)]),
    lambda t, v: 3.2 + 3.14 * sin(t * pi),
    lambda t, v: (404 + 5.2 * sin(tau * v), 132 + 27 * t),
    22,
    19,
)
for s in (-1, 1):
    orb((405 + s * 8, 154, 229), 2.78, 1.82, 3.04, shadow, 12)
    line(
        [
            (405 + 4 * s, 151, 236),
            (405 + 9 * s, 149, 230),
            (405 + s * 12, 153, 225),
            (405 + 10 * s, 156, 228),
        ],
        (2.52, 1.32),
        flesh,
        11,
    )

    def ear(t, v):
        u = sin(pi * t) ** 0.77
        return V(
            (
                402 + s * (39 + 39 * t + 5 * sin(pi * t)),
                157 - 43 * t + (v - 0.5) * 39 * u,
                149 + 17 * sin(pi * t) + 12 * u * cos(tau * v) + 13 * sin(3 * t),
            )
        )

    grid(
        "Ears", ear, 24, 14, panel, lambda t, v: (360 + 6 * sin(tau * v), 146 + 17 * t)
    )
    for j in (0, 1):
        line(lambda t: ear(t, j), lambda t: 2.72 * sin(pi * t), flesh, 18)
    line(lambda t: ear(t, 0.39) + Z * 8, lambda t: 2.78 * sin(pi * t), scar, 17)
# The only living eye. Slanting lids and a small, separately aimed
# pupil let him glare sideways while the doorknob turns the other way.
b.bone = "Head"


def socket(t, v):
    a = t * 2 - 1
    return V(
        (
            381 + 9.32 * a,
            131 - a + (v - 0.5) * 6.3 * sin(t * pi) ** 0.75,
            209 - 6 * a * a + 2.83 * a,
        )
    )


grid("Eye white", socket, 31, 11, sclera)
b.bone = "Eye"
orb((381, 130.74, 209.3), 3.01, 3.09, 1.26, brow, 16)
orb((381, 130.58, 210.46), 1.93, 2.34, 0.61, dark, 14)
orb((381.94, 129.48, 211.12), 0.69, 0.72, 0.46, spark, 10)
for j in (0, 1):
    b.bone = "Head" if j else "Lid"
    sign = 2 * j - 1

    def lid(t, v):
        p = socket(t, j)
        return p + V((0, v * 8 * sign, 2.6 + 2 * sin(pi * v) - 3 * v))

    grid(
        "Lid", lid, 29, 8, panel, lambda t, v: (373 + 16 * t, 131 + (3 + v * 6) * sign)
    )
    line(
        lambda t: lid(t, 0),
        lambda t: 1.03 * sin(pi * t) ** 0.51,
        shadow if not j else flesh,
        28,
    )
    line(lambda t: lid(t, 0.441), lambda t: 1.36 * sin(pi * t) ** 0.72, flesh, 27)
b.bone = "Head"
for i in range(21):
    t = i / 21
    p = V((369 + 25 * t, 122 + 4 * t - 4 * sin(pi * t), 199 + 17 * t + 5 * sin(pi * t)))
    line(
        [p, p - X * 3 - D * (3 + cos(6 * i)) + Z * 3, p - X * 7 - D * 2 + Z * 2],
        (0.86, 0.1),
        brow if i % 3 else lock,
        8,
    )


def smile(t, v):
    a = 2 * t - 1
    return V(
        (
            405 + 23 * a,
            178 - 9 * a * a - 2.7 * a + (v - 0.5) * 13 * sin(pi * t) ** 0.811,
            222 - 18 * a * a + 3 * a,
        )
    )


grid("Gap", smile, 41, 9, dark)
for row in (0, 1):
    b.bone = "Jaw" if row else "Head"
    sign = 2 * row - 1
    for i in range(11):
        t = (i + 0.505 + 0.139 * row) / 11
        p = smile(t, 0.29 + 0.425 * row) + Z * 1.17
        h = rand(2.71, 3.25) * sin(t * pi) ** 0.738

        def tooth(u, v):
            a = tau * u
            edge = sin(pi * v) ** 0.267
            return p + V(
                (
                    edge * (1.94 + 0.21 * cos(7 * i)) * cos(a) + 0.42 * v,
                    (2 * v - 1) * h + 0.31 * sin(5 * i + a),
                    2.23 * edge * sin(a),
                )
            )

        grid("Worn tooth", tooth, 9, 7, dentin if i % 3 else brass)
    for j in range(3):

        def edge(t):
            return smile(t, row) + V((0, sign * (1.77 + 1.62 * j), 2.24 - 2.33 * j))

        line(edge, lambda t: 1.8 * sin(pi * t) ** 0.61, lip if j != 2 else flesh, 26)
b.bone = "Head"
for s in (-1, 1):
    for j in range(2):
        line(
            [
                (405 + 22 * s, 171 - 3 * s, 202 + 2 * s),
                (405 + s * (28 + j * 3), 165 - 2 * s, 205 + 3 * s),
                (405 + s * 19, 152, 217),
            ],
            lambda t: 0.84 * sin(pi * t),
            flesh if j else shadow,
            16,
        )


# Knob turned on a fluted spindle in an embossed brass escutcheon.
def braid(p, w, h, r, m, n=31):
    x, y, z = p
    line(lambda t: V((x + w * cos(t * tau), y + h * sin(t * tau), z)), r, m, n, 7)


b.bone = "Head"
line([(428, 126, 194), (428, 126, 229)], (26, 23), brass, 4, 28)
for d, r, m in [(228, 25, gold), (234, 22, brass), (237, 19, copper)]:
    braid((429, 126, d), r, r, 2.16, m)
for j in range(27):
    a = tau * j / 27
    orb((429 + 22 * cos(a), 126 + 22 * sin(a), 236), 1.87, 1.89, 1.46, gold, 8)
b.bone = "Knob"
line([(429, 126, 222), (439, 126, 261)], (19, 12), gold, 12, 18)
orb((442, 126, 264), 19.7, 19.4, 19, gold, 26)
braid((439, 126, 257), 18, 18, 1.31, brass)
orb((444, 125, 282), 2.16, 2.16, 1.64, coal)
line([(444, 126, 282), (444, 130, 282)], (1.11, 1.92), iron, 6)
for j in range(21):
    a = rand(0, tau)
    r = rand(4, 16)
    orb(
        (442 + r * cos(a), 126 + r * sin(a), 263.6 + sqrt(374 - r * r)),
        rand(0.31, 1.04),
        0.84,
        0.83,
        brass,
        6,
    )
for s in (-1, 1):
    b.bone = "Head"
    curve0 = curve(
        [
            (400 + s * 31, 88, 157),
            (400 + s * 59, 67, 173),
            (400 + s * 77, 21 - s * 5, 185),
            (402 + s * 99, 20 - s * 5, 196),
            (401 + s * 119, 36 - s * 5, 192),
        ]
    )
    horn = baton(
        curve0,
        lambda t, v: 1.3
        + 21 * (1 - t) ** 1.46
        + 1.1 * cos(t * 117)
        + 1.4 * sin(6 * tau * v + t * 3),
        lambda t, v: (342 + 9 * sin(tau * v), 70 - 27 * t),
        58,
        19,
    )
    for j in range(15):
        t = j * 0.053
        line(lambda v: horn(t, v), 1.47 * (1 - t), brow if j % 4 else brass, 18)
    for j in range(3):
        line(lambda t: horn(t, j / 3 + 0.061 * sin(7 * t)), (1.52, 0.14), lock, 35)
    braid((400 + s * 78, 69, 185), 10, 18, 4, iron, 19)
    line([(400 + s * 78, 77, 182), (400 + s * 80, 92, 188)], 5, coal, 9)
    b.bone = "Hair." + str(s)
    for j in range(49):
        a = rand(-0.31, 1.5)
        p = V((400 + s * (42 + 9 * sin(a)), rand(70, 122), 137 - 43 * sin(a)))
        d = rand(183, 341)
        q = V((401 + s * rand(29, 86), d, 113 + 62 * cos(a)))
        if q.y > 213:
            q.z += 59
        path = curve(
            [p, p + X * 13 * s + D * 36 - Z * 21, q - D * 49 + X * 12 * s + Z * 7, q]
        )

        def lockpath(t):
            return path(t) + V((2 * sin(t * 19 + j), 0, 4 * sin(t * 23 + j)))

        baton(
            lockpath,
            lambda t, v: 6.91 * sin(pi * t) ** 0.59 + 0.16,
            lambda t, v: (329 + 11 * sin(v * tau), 137 + 76 * t),
            17,
            6,
        )
        for i in (-1, 1):
            line(
                lambda t: lockpath(t)
                + Z * 8 * sin(t * pi)
                + X * (3 * i + 2 * cos(j + 29 * t)),
                (0.81, 0.12),
                lock if j % 3 else brow,
                19,
                4,
            )
b.bone = "Knocker"


def loop(t):
    a = pi * t
    return V((401 - 82 * cos(a), 86 + 159 * sin(a) ** 0.93, 188 + 84 * sin(a)))


line(loop, 5.31, iron, 67, 12)
for s in (-1, 1):
    braid((400 + s * 79, 91, 189), 9, 11, 3.7, coal, 19)
for t in (0.041, 0.44, 0.471, 0.529, 0.56, 0.959):
    line([loop(t - 0.009), loop(t + 0.009)], 7, brass, 6, 12)
orb(loop(0.5), 14, 14, 12, brass, 15)
orb(loop(0.5) + Z * 10, 7, 7, 5, gold, 13)
line([loop(0.5), loop(0.5) + D * 23], (7, 2), brass, 9)
orb(loop(0.5) + D * 18, 5, 6, 6, gold)
# Downy, wind-torn wisps rising behind the base of each horn.
for s in (-1, 1):
    b.bone = "Hair." + str(s)
    for i in range(32):
        p = V((400 + s * rand(5, 44), rand(63, 93), rand(115, 137)))
        q = V((402 + s * rand(39, 78), rand(142, 215), rand(66, 138)))
        path = curve(
            [
                p,
                p + V((s * 13, -11, -9)),
                p.lerp(q, 0.387) + X * 19 * s - Z * 24,
                q - X * 11 * s,
                q + D * rand(15, 64),
            ]
        )
        line(
            lambda t: path(t) + X * 2 * cos(t * 23 + i),
            (0.97, 0.08),
            lock if i % 3 else brow,
            19,
        )
# Soft neck folded over a wasp-waisted waistcoat.
b.bone = "Spine"
baton(
    curve([(396, 265, 59), (399, 197, 97), (401, 152, 146)]),
    lambda t, v: 39 + 5 * cos(v * tau * 9) + 12 * sin(pi * t),
    lambda t, v: (391 + 15 * sin(v * tau), 263 - 44 * t),
    23,
    25,
)
for s in (-1, 1):
    for j in range(5):
        line(
            [
                (401 + s * (32 + 3 * j), 162, 138),
                (403 + s * (26 + 2 * j), 208, 141),
                (396 + s * 19, 266, 134),
            ],
            lambda t: 2.27 * sin(t * pi),
            flesh if j % 4 else scar,
            14,
        )


def coat(t, v):
    a = tau * t
    x, y, d, r, h = rows(
        [
            (395, 123, 11, 8, 11),
            (395, 138, 22, 97, 69),
            (395, 171, 31, 157, 88),
            (395, 234, 11, 164, 112),
            (395, 269, 0, 156, 109),
            (395, 353, -9, 118, 101),
            (395, 428, -17, 81, 84),
            (395, 489, -36, 99, 94),
            (395, 562, -41, 114, 111),
        ],
        v,
    )
    f = 6 * sin(13 * a + v * 11) + 3 * cos(23 * a + 16 * v)
    return V((x + (r + f) * sin(a), y + 5 * cos(a * 3 + 9 * v), d + (h + f) * cos(a)))


grid(
    "Greatcoat",
    coat,
    67,
    45,
    panel,
    lambda t, v: (302 + 21 * cos(tau * t), 172 + 334 * v),
)


def vest(t, v):
    u = 2 * t - 1
    return V(
        (
            396 + (53 + 18 * cos(6 * v)) * u,
            247 + 292 * v,
            137
            - 69 * v
            - 39 * u * u
            + 6 * sin(14 * v + u * 2)
            + 3 * cos(27 * v - 6 * u),
        )
    )


grid("Velvet", vest, 32, 29, panel, lambda t, v: (393 + (t - 0.5) * 52, 343 + 121 * v))
for j in range(7):
    t = 0.22 + 0.076 * j
    p = vest(0.5, t)
    orb(p + Z * 4, 4, 4, 3, brass)
    line(
        lambda u: vest(0.5 + 0.017 * cos(u * tau), t + 0.028 * sin(u * tau)) + Z * 4,
        0.97,
        rose,
        13,
    )
for s in (-1, 1):
    raw = curve(
        [
            (396 + s * 62, 153, 107),
            (397 + s * 87, 242, 135),
            (395 + s * 71, 316, 114),
            (395 + s * 49, 411, 81),
            (395 + s * 87, 505, 74),
        ]
    )

    def lapel(t, v):
        r = 29 + 21 * peak(t, 0.247, 0.079) + 19 * peak(t, 0.419, 0.049)
        return raw(t) + V(
            (s * (v - 0.34) * r, 9 * sin(t * 19 + v * 5), 13 * sin(v * pi) - 23 * v * v)
        )

    grid(
        "Folded lapel", lapel, 49, 14, panel, lambda t, v: (288 + 24 * v, 244 + 252 * t)
    )
    for z in (0, 1):
        line(lambda t: lapel(t, z), 1.52, wood, 39)
    for j in range(24):
        t = (j + 0.22) / 24
        line(
            lambda u: lapel(t + 0.013 * cos(tau * u), 0.063 + 0.056 * sin(tau * u))
            + Z * 1,
            0.89,
            brass,
            8,
        )
    if s < 0:
        for j in range(5):
            p = lapel(0.523 + 0.111 * j, 0.419)
            orb(p, 8, 8, 4, brass)
            braid(p + Z * 4, 5, 5, 1.18, gold, 17)
            orb(p + Z * 5, 3, 3, 2, coal)
b.bone = "Root"
for j in range(3):

    def belt(t, v):
        a = t * tau
        return V(
            (
                396 + (99 + 14 * j) * sin(a),
                413 + 34 * j + 27 * v + 10 * sin(a * 2 + j),
                -15 + (115 + 16 * j) * cos(a),
            )
        )

    grid(
        "Belt", belt, 52, 4, panel, lambda t, v: (372 + 17 * sin(tau * t), 422 + 16 * v)
    )
    for i in (0, 1):
        line(lambda t: belt(t, i), 2.13, wood, 44)
    p = belt(0.012 - j * 0.012, 0.5)
    line(
        [
            p - X * 15 - D * 12,
            p - X * 16 + D * 11,
            p + X * 14 + D * 11,
            p + X * 15 - D * 12,
            p - X * 16 - D * 12,
        ],
        2.59,
        brass,
        17,
    )
    line([p - X * 18, p + X * 5], 2.36, gold, 7)
# Rear seam and tarnished frogging on the tailored back.
b.bone = "Spine"
for s in (-1, 1):
    seam = lambda t: coat(0.5 + s * (0.209 - 0.125 * t), 0.179 + 0.461 * t) - Z * 3
    line(seam, 2.97, blue, 34)
    for j in range(5):
        u = 0.117 + 0.168 * j
        p = seam(u)
        orb(p - Z * 4, 5, 5, 4, brass, 8)
        line(
            lambda v: coat(
                0.5 + s * ((0.209 - 0.125 * u) * (1 - v) + 0.013 * v),
                0.179 + 0.461 * u + 0.021 * sin(pi * v),
            )
            - Z * 4,
            1.97,
            wood,
            24,
        )
for j in range(3):
    line(
        lambda t: coat(0.5 + 0.009 * (j - 1), 0.163 + 0.6 * t) - Z * 3,
        2.26,
        blue if j != 1 else wood,
        36,
    )
# Expose an uneven inner lining, an opening between two panels and a
# heavy rear train. The lower edges respond to the feet independently.
for i, s in enumerate((-1, 1, 0)):
    b.bone = f"Coat.{s}" if s else "Train"

    def panelpoint(t, v):
        a = (0.304 + t * 1.79) * s if s else 1.976 + 2.335 * t
        w = (
            137
            + 159 * v**1.64
            + 17 * sin(a * 12 + 3 * v)
            + 7 * cos(27 * a + 7 * v)
            + 5 * sin(a * 52 - 4 * v)
        )
        h = 136 + 113 * v + 18 * sin(a * 17 + v * 6)
        y = (
            468
            + v * 593
            + v**3
            * (19 * cos(a * 7) + 32 * sin(a * 11) + 11 * cos(a * 48) - 33 * cos(a))
        )
        return V((395 + w * sin(a), y, -42 + h * cos(a)))

    def tailor(t, v):
        x, y, d = panelpoint(t, v)
        return (277 + 35 * sin(t * 15) - 84 * v**2, 529 + 492 * v)

    grid("Walking panel", panelpoint, 62, 42, panel, tailor)
    for j in range(36):
        t = (j + 0.38) / 36
        p = panelpoint(t, 0.915)
        q = panelpoint(t, 1)
        line(
            [p, q + X * 6, q + D * rand(3, 21)],
            (rand(5, 13), 0.15),
            blue if j % 3 else wood,
            8,
        )
    for v in (0.012, 0.043):
        line(lambda t: panelpoint(v, t), 2.44, wood, 42)
    if s < 0:
        for j in range(10):
            p = panelpoint(0.037, 0.076 + 0.091 * j)
            orb(p + Z * 3, 7, 7, 4, brass, 12)
            braid(p + Z * 6, 5, 5, 1.09, gold, 13)
b.bone = "Velvet"


def inset(t, v):
    u = 2 * t - 1
    return V(
        (
            392 + u * (66 + 63 * v),
            492 + v * 517 + v**3 * (57 * sin(19 * t) + 29 * cos(32 * t)),
            111
            + 34 * v
            + 14 * sin(t * 22 + 3 * v)
            + 7 * cos(39 * t - 5 * v)
            - 26 * u * u,
        )
    )


grid("Coattails", inset, 47, 35, panel, lambda t, v: (348 + 88 * t, 541 + 429 * v))
for i in range(21):
    p = inset(i / 21, 0.878)
    q = inset(i / 21, 1)
    line([p, q + X * 7, q + D * rand(15, 52) - X * 7], (11, 0.2), rose, 9)


# Four stop-chamfers keep the jambs square. Bolt leaves attach to
# the outer belt. The pin stays on the hip as the jamb kicks up.
def block(p, w, h, d, m, tex=None):
    path = [
        (-0.88, 1),
        (0.88, 1),
        (1, 0.85),
        (1, -0.85),
        (0.88, -1),
        (-0.88, -1),
        (-1, -0.85),
        (-1, 0.85),
        (-0.88, 1),
    ]

    def pt(t, v):
        x, z = rows(path, t)
        y, r = rows(
            [(-1, 0.001), (-1, 0.91), (-0.975, 1), (0.975, 1), (1, 0.91), (1, 0.001)], v
        )
        return V(p) + V((x * w, h * y, d * z * r)) + X * x * w * (r - 1)

    grid("Square", pt, 8, 5, m, tex)


for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Root"
    pin = V(posts[s])
    flange = pin - X * s * 27 - Z * 19
    block(flange, 26, 28, 7, brass)
    block(flange - X * 27 * s - Z * 11, 21, 21, 9, wood)
    for j in (-1, 1):
        orb(flange + D * 18 * j + Z * 7, 4, 4, 4, gold)
    b.bone = "Post" + k
    p = pin + X * 23 * s

    def jamb(t, v):
        x, z = rows(
            [
                (-17, 19),
                (17, 19),
                (20, 16),
                (20, -16),
                (17, -19),
                (-17, -19),
                (-20, -16),
                (-20, 16),
                (-17, 19),
            ],
            t,
        )
        return V((p.x + x, 142 + 926 * v, p.z + z))

    grid(
        "Oak",
        jamb,
        24,
        36,
        panel,
        lambda t, v: (222 + jamb(t, v).x - p.x, 296 + 152 * v + 41 * sin(v * 14)),
    )
    for j in range(21):
        t = (j + 0.4) / 21
        a = rand(0, 0.869)
        line(
            lambda u: jamb(t + 0.001 * sin(26 * u + j), a + u * 0.117),
            (0.88, 0.19),
            wood if j % 3 else brass,
            14,
        )
    for edge in (0, 1):
        y = 140 + 912 * edge
        q = V((p.x, y, p.z))
        block(q, 25, 10, 25, wood)
        block(q + D * 8, 24, 3, 24, brass)
        block(q - D * 8, 29, 4, 29, brass)
        orb(q - D * 19, 16, 7, 16, brass)
        if not edge:
            orb(q - D * 33, 14, 14, 14, gold, 17)
            orb(q - D * 47, 5, 3, 5, brass)
        else:
            block(q + D * 16, 21, 7, 21, gold)
    block(p + Z * 19, 18, 42, 4, brass)
    for j in range(4):
        q = p + D * (-30 + j * 20) + Z * 24
        orb(q, 4, 4, 4, coal)
        line([q - X * 3 + Z * 4, q + X * 3 + Z * 4], 1.07, gold, 5)
    for j in range(5):
        q = pin + D * (j - 2) * 17 + Z * 17
        line([q - D * 8, q + D * 8], 7.36, gold if j % 2 else brass, 4, 16)
    for j in (-1, 1):
        orb(pin + D * 46 * j + Z * 17, 7, 7, 7, gold)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    path = curve([a.lerp(e, -0.243), a, a.lerp(e, 0.31) - D * 12, e])
    upper = baton(
        path,
        lambda t, v: 51 + 21 * sin(pi * t) + 7 * cos(9 * v * tau + 5 * t),
        lambda t, v: (293 + 17 * sin(v * tau), 161 + 119 * t),
        27,
        29,
    )
    for j in range(3):
        line(
            lambda u: upper(0.282 + 0.063 * j + 0.019 * cos(tau * 5 * u), u),
            2.64,
            blue,
            31,
        )
    b.bone = "Forearm" + k
    orb(e, 49, 47, 52, blue, 16)
    lower = baton(
        curve([e, e.lerp(w, 0.491) - X * s * 11, w]),
        lambda t, v: 28 + 18 * sin(t * pi) - 9 * t + 3 * cos(6 * tau * v + 3 * t),
        lambda t, v: (166 + 14 * sin(tau * v), 309 - 47 * t),
        26,
        24,
    )
    for i in range(7):
        line(lambda t: lower(t, i / 7 + 0.022 * cos(5 * t)), 1.71, flesh, 16)
    b.bone = "Sleeve" + k

    def robe(t, v):
        a = t * tau
        r = 43 + 13 * v + 6 * cos(11 * a + 5 * v)
        return e + V(
            (
                sin(a) * r,
                -53
                + v * (174 - 66 * cos(a))
                + v**2 * (31 * sin(4 * a) + 18 * sin(19 * a)),
                47 - 76 * v + cos(a) * r,
            )
        )

    grid(
        "Sleeve",
        robe,
        54,
        24,
        panel,
        lambda t, v: (122 + 24 * sin(tau * t), 305 + 136 * v),
    )
    for i in range(17):
        p = robe(i / 17, 0.7)
        q = robe(i / 17, 1)
        line(
            [p, q - X * 5, q + D * rand(6, 54)], (9, 0.17), rose if i % 3 else blue, 10
        )
# The fingers wrap around the posts. The thumbs stay behind the
# jambs, tendons standing away from the skin under tension.
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Hand" + k
    w = V(arms[s][2])
    p = V(posts[s]) + X * 23 * s
    palm = V((p.x + s * 19, 242, 193))
    path = curve([w.lerp(palm, -0.72), w, palm])
    baton(
        path,
        lambda t, v: 17 + 9 * sin(t * pi * 0.69) + 1.87 * cos(v * 7 * tau),
        lambda t, v: (209 + 11 * sin(tau * v), 274 - 44 * t),
        21,
        18,
    )
    for i in range(5):
        a = palm + V((s * (6 + i * 3), -22 + i * 14, 0))
        h = V((p.x - s * (9 + 4 * sin(i)), 214 + i * 15, 201))
        q = h - X * s * (14 + 4 * cos(i)) + D * (4 + 2 * i) - Z * 6
        v = V((p.x - 28 * s, 228 + 15 * i, 177))
        if i == 4:
            a = V((p.x + s * 25, 241, 178))
            h = V((p.x + s * 32, 211, 158))
            q = h - D * 12 - X * 13 * s
            v = q - X * 14 * s
        path = curve([w - X * 8 * s, a, h, q, v])
        baton(
            path,
            lambda t, v: 7.13 + 1.06 * cos(8 * t * pi) - 2.1 * t,
            lambda t, v: (223 + 11 * cos(v * tau), 216 + i * 12 + t * 6),
            26,
            12,
        )
        for u in (0.248, 0.501, 0.743):
            line(lambda t: path(u + 0.033 * (t - 0.5)) + Z * 6.4, 0.96, scar, 6)
            line(
                lambda t: path(u + 0.012) + Z * 6.13 + X * (t - 0.5) * 8, 1.04, flesh, 5
            )
        line([w + Z * 12, a + Z * 9, h + Z * 6], (1.77, 0.71), flesh, 18)
        orb(v, 5, 6, 5, flesh)
        orb(v - X * 4 * s, 2, 4, 3, dentin)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, legs[s])
    b.bone = "Thigh" + k
    baton(
        curve([a, a.lerp(e, 0.38) + X * 8 * s, e]),
        lambda t, v: 54 + 19 * sin(pi * t) + 3 * cos(9 * v * tau),
        lambda t, v: (349 + 11 * sin(tau * v), 577 + 189 * t),
        24,
        19,
    )
    b.bone = "Calf" + k
    orb(e, 53, 51, 46, blue)
    baton(
        curve([e, e.lerp(w, 0.287) - Z * 11, w]),
        lambda t, v: 31 + 24 * sin(pi * t**0.67) + 4 * cos(9 * v * tau + t * 3),
        lambda t, v: (353 + 17 * sin(tau * v), 851 + 153 * t),
        21,
        16,
    )

    def boot(t, v):
        a = t * tau
        y, d, h, r = rows(
            [
                (1052, 0, 38, 32),
                (1078, 0, 41, 36),
                (1098, 5, 54, 39),
                (1127, 24, 75, 43),
                (1139, 54, 107, 44),
                (1153, 63, 119, 46),
                (1167, 63, 119, 46),
                (1171, 63, 119, 46),
                (1171, 63, 1, 1),
            ],
            v,
        )
        x = w.x + sin(a) * r + 0.187 * s * (d + h * cos(a))
        return V((x, y, w.z + d + h * cos(a)))

    b.bone = "Foot" + k
    grid(
        "Battered leather",
        boot,
        34,
        24,
        panel,
        lambda t, v: (302 + 25 * sin(t * tau), 1071 + 99 * v),
    )
    for j in range(3):
        line(lambda t: boot(t, 0.653 + 0.061 * j), 2.2, wood if j == 1 else nail, 37)
    for j in range(6):
        t = 0.217 + 0.046 * j
        for b0 in (-1, 1):
            l = boot(b0 * 0.073, t)
            r = boot(-b0 * 0.073, t + 0.047)
            orb(l, 3, 3, 3, brass)
            line([l, boot(0, t + 0.023) + Z * 4 - D * 3, r], 1.74, wood, 9)
b.bone = "Keyring"
braid((446, 492, 181), 31, 31, 4.36, brass, 44)
braid((438, 456, 159), 11, 13, 4, gold, 22)
line([(438, 453, 106), (438, 453, 164)], (8, 6), brass, 9)
for i in range(8):
    b.bone = f"Key.{i}"
    p = V(
        (
            446 + 31 * sin(tau * i / 8),
            492 + 31 * cos(tau * i / 8),
            181 + 14 * cos(i * 3.7),
        )
    )
    line(lambda t: p + V((0, 13 * cos(t * tau), 19 * sin(t * tau))), 3.32, brass, 21)
    w = rand(12, 18)
    d = rand(84, 168)
    k = gold if i % 3 == 0 else brass
    u = p + D * (12 + w)
    braid(u, w, w, 3.03, k, 22)
    for j in (-1, 1):
        braid(u + X * w * 0.56 * j, w * 0.49, w * 0.621, 1.87, k, 17)
    line([u + D * w, u + D * d], (5.4, 4.72), k, 4, 12)
    for a0 in (w, w + 7, d - 23, d - 3):
        line([u + D * a0, u + D * (a0 + 4)], 6.38, copper if i % 3 else gold, 4, 11)
    for j in range(3):
        block(
            u + D * (d - 9 - j * 6) + X * (8 if i % 2 else -8),
            8 + 3 * cos(7 * j + i),
            2.61,
            3,
            k,
        )
finish(body, rig, None)
groups = body.vertex_groups
for v in body.data.vertices:
    x, y, d = v.co.x * S + 400, 1171 - v.co.z * S, -v.co.y * S
    label = groups[v.groups[0].group].name
    if label == "Spine" and y > 377:
        other = "Root"
        t = (y - 377) / 104
    elif label in ("Coat.-1", "Coat.1", "Train", "Velvet"):
        other = "Root"
        t = (726 - y) / 205
    elif label.startswith("Forearm."):
        w = world(arms[1 if label.endswith(".1") else -1][-1])
        other = label.replace("Forearm", "Hand")
        t = (0.143 - (v.co - w).length) / 0.081
    elif label == "Head" and 178 < y < 220 and d > 156 and abs(x - 409) < 31:
        other = "Jaw"
        t = (y - 179) / 18
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=104, Move=50, Attack=92, Hit=24, Victory=102, Yield=76)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    cycle = float(name in ("Idle", "Move"))
    rise = sin(p) * cycle
    drift = (1 - cos(p)) * cycle
    glare = beat("Idle", 0.061, 0.261, 0.533, 0.731)
    blink = beat("Idle", 0.421, 0.451, 0.461, 0.503) + beat(
        "Idle", 0.891, 0.917, 0.928, 0.964
    )
    move = float(name == "Move")
    step = move * sin(p)
    walk = move * (1 - cos(p))

    def act(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    spread = act(0, 23, 27, 45)
    lock = act(17, 34, 35, 45)
    kick = act(35, 51, 51, 69)
    release = act(55, 72, 74, 91)
    flinch = beat("Hit", 0, 0.287, 0.301, 0.681)
    shiver = beat("Hit", 0.27, 0.566, 0.582, 0.993)
    present = beat("Victory", 0, 0.317, 0.391, 0.537)
    laugh = beat("Victory", 0.311, 0.57, 0.748, 0.991)
    drop = beat("Yield", 0, 0.177, 0.182, 0.407)
    fall = beat("Yield", 0.138, 0.669)
    sink = beat("Yield", 0.371, 0.859)
    shift = V(
        (
            0.023 * rise
            + 0.012 * glare
            + 0.044 * step
            - 0.051 * spread
            + 0.008 * kick
            + 0.043 * flinch
            - 0.046 * present
            + 0.053 * laugh
            - 0.039 * drop
            + 0.042 * fall,
            0.012 * rise
            - 0.015 * step
            + 0.041 * lock
            - 0.059 * kick
            + 0.011 * release
            + 0.056 * flinch
            + 0.029 * present
            - 0.038 * laugh
            + 0.031 * drop
            - 0.069 * fall,
            -0.009 * drift
            - 0.018 * step**2
            - 0.016 * walk
            - 0.036 * spread
            - 0.022 * lock
            - 0.014 * kick
            - 0.018 * release
            - 0.039 * flinch
            - 0.03 * present
            - 0.009 * laugh
            - 0.043 * drop
            - 0.166 * fall
            - 0.08 * sink,
        )
    )
    key("Root", Q(), shift)
    yaw = (
        0.046 * rise
        + 0.09 * step
        - 0.18 * spread
        + 0.08 * kick
        + 0.19 * flinch
        - 0.224 * present
        + 0.117 * laugh
        + 0.154 * drop
        - 0.079 * sink
    )
    pitch = (
        0.03 * rise
        + 0.047 * glare
        + 0.051 * step
        + 0.112 * spread
        + 0.081 * lock
        - 0.217 * kick
        + 0.135 * release
        - 0.166 * flinch
        + 0.132 * shiver
        - 0.08 * present
        + 0.076 * sin(5 * p) * laugh
        - 0.124 * drop
        + 0.148 * fall
        + 0.243 * sink
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.037 * step
            - 0.059 * lock
            + 0.047 * flinch
            + 0.113 * present
            - 0.107 * sink,
        )
    )
    key("Spine", spine)
    head = Q(
        Z,
        -0.157 * glare
        - 0.052 * step
        + 0.163 * spread
        - 0.11 * kick
        + 0.145 * shiver
        + 0.218 * present
        - 0.125 * laugh
        + 0.194 * fall,
    ) @ Q(
        X,
        -0.02 * rise
        - 0.071 * glare
        - 0.085 * lock
        + 0.146 * kick
        + 0.094 * release
        - 0.217 * flinch
        - 0.093 * present
        - 0.126 * laugh
        + 0.193 * sink,
    )
    key("Head", head)
    key(
        "Jaw",
        Q(
            X,
            0.019 * rise
            + 0.028 * glare
            + 0.058 * spread
            + 0.044 * kick
            + 0.069 * flinch
            + 0.063 * laugh * (1 + 0.73 * cos(7 * p))
            + 0.051 * fall,
        ),
    )
    key(
        "Lid", Q(), -Z * (0.009 * blink + 0.007 * flinch + 0.008 * sink + 0.002 * glare)
    )
    key(
        "Eye",
        Q(
            Z,
            0.153 * glare
            - 0.078 * rise
            + 0.146 * lock
            + 0.082 * flinch
            - 0.169 * present
            + 0.09 * laugh
            - 0.083 * fall,
        )
        @ Q(X, 0.041 * rise - 0.067 * glare + 0.077 * present + 0.044 * laugh),
    )
    key(
        "Knob",
        Q(
            Y,
            0.11 * drift
            + 0.32 * step
            + 0.96 * spread
            + 1.47 * lock
            - 0.66 * kick
            + 0.46 * flinch
            + 1.94 * laugh
            - 0.77 * fall,
        ),
    )
    key(
        "Knocker",
        (spine @ head).inverted()
        @ Q(
            X,
            -0.041 * rise
            - 0.037 * step
            + 0.032 * spread
            - 0.161 * lock
            - 0.468 * kick
            + 0.053 * release
            - 0.391 * flinch
            + 0.081 * shiver
            - 0.138 * present
            - 0.221 * laugh
            - 0.123 * fall,
        ),
    )
    key(
        "Keyring",
        Q(
            X,
            -0.041 * rise
            + 0.109 * step
            - 0.071 * spread
            - 0.224 * lock
            - 0.486 * kick
            + 0.044 * release
            - 0.399 * flinch
            - 0.243 * present
            - 0.113 * laugh
            - 0.346 * fall,
        )
        @ Q(
            Y,
            0.057 * rise
            + 0.141 * step
            - 0.249 * spread
            + 0.117 * kick
            + 0.093 * release
            - 0.113 * flinch
            - 0.267 * present
            + 0.161 * fall,
        ),
    )
    for i in range(8):
        wave = sin(i * 3.21)
        flutter = sin(4 * p + i * 0.861) - sin(i * 0.861)
        key(
            f"Key.{i}",
            Q(
                Y,
                0.18 * wave * drift
                + 0.245 * step
                + 0.32 * wave * spread
                + 0.513 * wave * kick
                + 0.299 * wave * release
                - 0.308 * flinch
                + 0.279 * wave * present
                + 0.277 * laugh
                + 0.187 * wave * sink,
            )
            @ Q(
                X,
                0.077 * flutter * cycle
                - 0.18 * step
                - 0.071 * spread
                - 0.273 * kick
                - 0.247 * wave * release
                - 0.19 * wave * flinch
                - 0.231 * present
                - 0.172 * wave * laugh
                + 0.156 * wave * sink,
            ),
        )
    hem = (
        0.022 * walk
        + 0.027 * spread
        + 0.029 * flinch
        + 0.028 * present
        + 0.232 * fall
        + 0.059 * sink
    )
    key(
        "Train",
        Q(
            X,
            0.069 * step
            + 0.011 * rise
            - 0.092 * spread
            + 0.094 * kick
            - 0.041 * flinch
            + 0.057 * present
            + 0.21 * sink,
        ),
        Z * (hem + 0.057 * abs(step) + 0.058 * spread + 0.018 * flinch + 0.052 * drop),
    )
    key(
        "Velvet",
        Q(
            X,
            0.059 * rise
            - 0.126 * step
            - 0.068 * lock
            + 0.124 * kick
            - 0.095 * flinch
            + 0.114 * laugh
            - 0.37 * fall,
        ),
        Z * hem,
    )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Hair" + k,
            Q(
                Y,
                s
                * (
                    0.036 * rise
                    + 0.061 * step
                    + 0.102 * lock
                    + 0.061 * kick
                    + 0.197 * flinch
                    + 0.087 * laugh
                    + 0.132 * sink
                ),
            )
            @ Q(X, -0.4 * pitch + 0.048 * step),
        )
        key(
            "Coat" + k,
            Q(
                X,
                0.134 * s * step
                + 0.028 * rise
                - 0.031 * spread
                - 0.1 * kick
                - 0.081 * flinch
                + 0.059 * present
                - 0.173 * fall,
            )
            @ Q(
                Y,
                -s
                * (
                    0.039 * walk
                    + 0.086 * spread
                    + 0.037 * flinch
                    + 0.069 * present
                    + 0.109 * fall
                ),
            ),
            Z * (hem + 0.027 * walk),
        )
        key(
            "Sleeve" + k,
            Q(
                Y,
                0.029 * rise
                + 0.135 * step
                + s
                * (
                    0.179 * spread
                    - 0.194 * kick
                    + 0.181 * release
                    + 0.236 * flinch
                    + 0.153 * present
                    - 0.145 * fall
                ),
            )
            @ Q(
                X,
                -0.167 * step
                - 0.154 * spread
                - 0.491 * kick
                + 0.184 * release
                - 0.317 * flinch
                + 0.127 * present
                - 0.283 * fall,
            ),
        )
        angle = (
            0.019 * rise
            + 0.13 * s * step
            - 0.16 * spread
            - 0.107 * lock
            - 1.169 * kick
            - 0.041 * release
            - 0.348 * flinch
            + 0.051 * shiver
            - 0.302 * present
            - 0.133 * laugh
            - 0.146 * drop
            - 0.619 * fall
            - 0.252 * sink
        )
        post = Q(
            Y,
            s
            * (
                0.026 * rise
                - 0.368 * spread
                + 0.21 * kick
                + 0.051 * release
                - 0.228 * flinch
                - 0.186 * present
                + 0.097 * laugh
                - 0.227 * fall
            ),
        ) @ Q(X, angle)
        key("Post" + k, post)
        # Wrist follows the rotating post exactly. Fingers curl round it on
        # the same joint chain, independent of the motion of the shoulders.
        key("Hand" + k, Q())
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo = "Arm", "Forearm"
                pivot = world(posts[s])
                delta = (
                    pivot
                    + post @ (w - pivot)
                    - (world(cage) + spine @ (a - world(cage)))
                )
                parent = spine
            else:
                up, lo = "Thigh", "Calf"
                foot = V(
                    (s * 0.016 * step**2, -0.155 * s * step, 0.09 * max(0, s * step))
                )
                key("Foot" + k, Q(), foot)
                delta = w + foot - a - shift
                parent = Q()
            u, v = e - a, w - e
            d = delta.length
            axis = delta.normalized()
            pole = (u + v).rotation_difference(delta) @ u
            along = (u.length_squared - v.length_squared + d * d) / (2 * d)
            mid = axis * along + (pole - axis * pole.dot(axis)).normalized() * sqrt(
                max(1e-9, u.length_squared - along * along)
            )
            upper = u.rotation_difference(mid)
            lower = v.rotation_difference(delta - mid)
            key(up + k, parent.inverted() @ upper)
            key(lo + k, upper.inverted() @ lower)
            assert d <= u.length + v.length + 0.004, (
                name,
                f,
                up,
                k,
                d - u.length - v.length,
            )


bake(rig, counts.values(), pose)
