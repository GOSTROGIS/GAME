"""Jackel Vint. Admiralty.
Blender 4.3.2 -- jackelvint.py -- jackel_vint/model.glb
"""

import bpy, sys
from math import exp, atan2, sin, cos, pi, tau, sqrt
from pathlib import Path
import random
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    tube,
    path,
    oval,
    joint,
    solve,
    profile,
    ease,
    material,
)

F = -Y
rng = random.Random(8202)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Jackel Vint", bpy.data.armatures.new("Cold court")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.863))
chest = V((0, 0.004, 1.14))
head = V((0, -0.054, 1.551))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.131 * s, 0.007, 0.874))
    k = V((0.173 * s, -0.063 + 0.028 * s, 0.593))
    h = V((0.211 * s, 0.011 + 0.071 * s, 0.351))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.241 * s, 0.004, 1.379))
    k = V((-0.414, -0.14, 1.154)) if s < 0 else V((0.431, -0.103, 1.147))
    h = V((-0.389, -0.436, 1.036)) if s < 0 else V((0.415, -0.379, 1.371))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.114 * F, f"Forearm.{s}")
    p = head + V((0.017 * s, -0.153, -0.007))
    joint(f"Beard.{s}", p, p + X * 0.019 * s - Z * 0.104, "Head")
joint("Robe", V((0, 0, 1.076)), V((0, 0, 0.511)), "Root")
badge = V((0, -0.359, 1.243))
joint("Office", badge, badge - Z * 0.117, "Chest")
hook = arms[-1][2] + F * 0.061 - Z * 0.019
joint("Lamp", hook, hook - Z * 0.31, "Hand.-1")
flame = hook - Z * 0.279
joint("Whale oil", flame, flame + Z * 0.071, "Lamp")
keel = arms[1][2] + V((0.057, -0.071, 0.066))
for i in range(3):
    p = keel + X * (i - 1) * 0.096
    joint(f"Hull.{i}", p, p + F * 0.136, "Hand.1")
mast = keel + Z * 0.119
joint("Sail", mast, mast + Z * 0.177, "Hull.1")
mesh.sculpt()


def surface(label, c, metal=0.0, rough=0.57, light=0, cloth=False):
    m = material(label, c)
    m.metallic = metal
    m.roughness = rough
    if light or cloth:
        m.use_nodes = True
        tree = m.node_tree
        bs = tree.nodes["Principled BSDF"]
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        if light:
            bs.inputs["Base Color"].default_value = (*c, 1)
            bs.inputs["Emission Color"].default_value = (*c, 1)
            bs.inputs["Emission Strength"].default_value = light
        if cloth:
            n = 256
            y, x = np.mgrid[:n, :n]

            def octave(size):
                val = np.random.default_rng(751 + size).normal(size=(size, size))
                i = x * size / n
                j = y * size / n
                a = i.astype(int)
                b = j.astype(int)
                u = i - a
                v = j - b
                return (1 - u) * (
                    (1 - v) * val[a, b] + v * val[a, (b + 1) % size]
                ) + u * (
                    (1 - v) * val[(a + 1) % size, b]
                    + v * val[(a + 1) % size, (b + 1) % size]
                )

            d = (
                octave(6) * 0.101
                + octave(24) * 0.133
                + octave(91) * 0.109
                + octave(512) * 0.083
            )
            if cloth == "iron":
                d += (
                    np.maximum(octave(126) - 1, 0) * 0.25
                    + np.maximum(octave(173) - 1.96, 0) * 0.68
                )
            else:
                d += np.cos((x + y) * tau / 5) * 0.046 + np.sin(x * tau / 4) * 0.041
            if label == "Soundings":
                d *= 0.276
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


skin = mesh.front = surface(
    "Soundings", (0.394, 0.194, 0.119), 0.022, 0.613, cloth="linen"
)
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Tea", (0.086, 0.027, 0.007), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Ringlet", (0.273, 0.187, 0.124), 0.037, 0.418)
ash = surface("Cold umber", (0.113, 0.061, 0.031))
beard = surface("Highlights", (0.629, 0.521, 0.409), 0.086, 0.531)
gold = surface("Mint", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Midnight", (0.012, 0.023, 0.066), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.313, 0.181, 0.079), 0.088, 0.623, cloth="linen")
silk = surface("Judiciary", (0.011, 0.006, 0.006), 0.092, 0.608, cloth="linen")
blue = surface("Otter", (0.037, 0.017, 0.009), 0.079, 0.663, cloth="linen")
smoke = surface("Hops", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Indigo", (0.017, 0.027, 0.064), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Whale flame", (0.293, 0.797, 0.973), 0.191, 0.349, 2.24)
cork = surface("Cork", (0.332, 0.149, 0.054), 0.071, 0.604, cloth="iron")
depth = surface("Deep enamel", (0.004, 0.013, 0.041), 0.31, 0.217)
snow = surface("Rime", (0.351, 0.546, 0.671), 0.186, 0.307, 0.41)


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=gold):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def axes(d):
    u = d.orthogonal().normalized()
    return u, d.normalized().cross(u)


def ring(c, d, r, w, m=gold, gauge=0.006, n=22):
    u, v = axes(d)
    loop(c, r * u, r * v, gauge, w, m, n, 5)


# One continuous surface from throat to temples, with a convex chin,
# a narrow high bridge and local hollows under the cheekbones.
face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.042, 0.001, 0.004, 0.081),
        (-0.03, 0.05, 0.07, 0.061),
        (-0.003, 0.084, 0.118, 0.036),
        (0.052, 0.104, 0.117, 0.012),
        (0.116, 0.113, 0.132, -0.002),
        (0.19, 0.106, 0.121, -0.009),
        (0.221, 0.075, 0.095, -0.011),
        (0.244, 0.041, 0.062, -0.007),
        (0.252, 0.001, 0.002, 0),
    ]
    for i in range(len(rows) - 1):
        if z <= rows[i + 1][0]:
            return profile(
                rows,
                (i + (z - rows[i][0]) / (rows[i + 1][0] - rows[i][0]))
                / (len(rows) - 1),
            )[1:]
    return rows[-1][1:]


def soft(x, z):
    a = abs(x)
    return (
        0.019 * g(x, 0, 0.046) * g(z, -0.013, 0.029)
        + 0.013 * g(x, 0, 0.052) * g(z, 0.039, 0.03)
        + 0.018 * g(a, 0.064, 0.026) * g(z, 0.085, 0.018)
        + 0.011 * g(a, 0.073, 0.019) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.021 * g(a, 0.038, 0.034) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.054 * g(x, 0, 0.019) * g(z, 0.102, 0.049)
        + 0.073 * g(x, 0, 0.023) * g(z, 0.067, 0.019)
        + 0.028 * g(a, 0.023, 0.014) * g(z, 0.068, 0.009)
        - 0.009 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
    )


def skull(z, a):
    w, h, d = breadth(z)
    x = w * sin(a)
    return (
        head + X * x + Z * z + F * (d + h * cos(a) + soft(x, z) * max(0, cos(a)) ** 2)
    )


def skin_at(x, z, t=0):
    w, h, d = breadth(z)
    f = sqrt(max(0, 1 - (x / w) ** 2))
    return head + X * x + Z * z + F * (d + h * f + soft(x, z) * f * f + t)


# Map the actual cheek and brow positions into the cylindrical face UVs.
stains = surface("Cold wind", (0.437, 0.196, 0.104), 0.022, 0.71)
stains.use_nodes = True
tree = stains.node_tree
n = 512
ty, tx = np.mgrid[0:n, 0:n]
z = -0.042 + 0.294 * ty / n
x = np.asarray([breadth(-0.042 + 0.294 * i / n)[0] for i in range(n)])[
    :, None
] * np.sin((tx / n - 0.5) * tau)
a = np.abs(x)
front = np.clip(2 * np.cos((tx / n - 0.5) * tau), 0, 1)
noise = np.random.default_rng(8202)


def flecks(f):
    raw = noise.normal(0, 1, (f, f))
    i, j = tx * f / n, ty * f / n
    b, c = i.astype(int), j.astype(int)
    u, v = i - b, j - c
    return (1 - u) * ((1 - v) * raw[b, c] + v * raw[b, (c + 1) % f]) + u * (
        (1 - v) * raw[(b + 1) % f, c] + v * raw[(b + 1) % f, (c + 1) % f]
    )


grit = flecks(17) * 0.41 + flecks(44) * 0.32 + flecks(143) * 0.21 + flecks(512) * 0.14
pigment = np.full((n, n, 4), 1.0, dtype=np.float32)
pigment[:, :, :3] = np.array([0.738, 0.549, 0.411])[None, None, :] * (
    1 + 0.089 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.271 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.49 + 0.127 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.904, 0.341, 0.314],
)
wash(
    0.71 * np.exp(-((a / 0.027) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.784, 0.301, 0.261],
)
wash(0.31 * np.clip((0.036 - z) * 27, 0, 1), [0.173, 0.082, 0.021])
pic = bpy.data.images.new("West wind", width=n, height=n)
pic.pixels.foreach_set(pigment.ravel())
pic.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = pic
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
grid(
    92,
    117,
    lambda t, v: (skull(-0.042 + 0.294 * t, (v - 0.5) * tau), face, (v, t)),
    stains,
)
for s in sides:
    c = skin_at(s * 0.026, 0.061, 0.0008)
    oval(c, X * 0.006, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width + 0.0038 * t + 0.0071 * v * width**0.77
        p = skin_at(s * x, z)
        p.y -= 0.0028 + 0.0077 * width * (1 - 0.245 * v * v) + push
        return p

    grid(31, 10, lambda t, v: (lid(t, 2 * v - 1), face, (t, v)), white, s == 1)
    for sign in sides:
        line(
            lambda t: lid(t, sign, 0.00021),
            lambda t: 0.00082 + (0.00142 if sign == 1 else 0.00069) * sin(pi * t),
            face,
            rose if sign < 0 else crease,
            23,
            7,
        )

        def fold(t, v):
            a = lid(t, sign)
            z = a.z - head.z + v * 0.009 * sign
            return a.lerp(skin_at(a.x, z, 0.0002), v) + F * 0.003 * sin(v * pi)

        grid(25, 8, lambda t, v: (fold(t, v), face, (t, v)), skin, s == sign)
        line(
            lambda t: fold(t, 0.719),
            lambda t: 0.00063 * sin(t * pi),
            face,
            shade,
            21,
            4,
        )

    def disc(u, v, r, d):
        t = 0.512 + cos(tau * u) * r * v / 0.046
        y = 0.034 + sin(tau * u) * r * v / 0.0071
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0083, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.048 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.137 + 0.013 * sin(pi * t) - 0.001 * t + 0.005 * sin(t * pi) + s * 0.00047,
            0.0036,
        )

    line(
        brow,
        lambda t: 0.0054 * (1 - 0.748 * t) * (0.36 + 0.64 * ease(t * 9)),
        face,
        ash,
        21,
    )
    for i in range(27):
        t = i / 31
        p = brow(t) + F * 0.0038 + Z * rand(-0.003, 0.003)
        arc(
            [
                p,
                p + X * s * 0.006 + Z * 0.003,
                brow(t + 0.107) + F * 0.0038 + Z * rand(-0.002, 0.004),
            ],
            lambda u: 0.0013 - 0.0012 * u,
            face,
            rng.choice([silver, beard, ash]),
            7,
            4,
        )
    for i in range(3):
        line(
            lambda t: skin_at(
                (0.065 + 0.023 * t) * s,
                0.113 - (i + 0.2) * 0.0043 + (1 - i) * 0.009 * t,
                0.0004,
            ),
            lambda t: 0.00041 * (1 - 0.70 * t),
            face,
            shade,
            12,
            4,
        )
    line(
        lambda t: skin_at((0.022 + 0.024 * t) * s, 0.067 - 0.061 * t, 0.0003),
        lambda t: 0.00068 * sin(pi * t),
        face,
        shade,
        16,
        4,
    )
    e = head + X * 0.109 * s + Z * 0.077
    oval(e, X * 0.021, Y * 0.017, Z * 0.042, skin, face, 21, 13)
    oval(
        e + X * s * 0.006 + F * 0.014,
        X * 0.011,
        Y * 0.004,
        Z * 0.024,
        rose,
        face,
        17,
        9,
    )
    arc(
        [
            e + F * 0.013 + Z * 0.011,
            e + X * 0.006 * s + F * 0.011 + Z * 0.039,
            e + X * 0.016 * s + Z * 0.034,
            e + X * 0.018 * s - Z * 0.002,
            e - Z * 0.034,
        ],
        0.0054,
        face,
        skin,
    )
for i in range(4):
    line(
        lambda t: skin_at(
            0.113 * (t - 0.5),
            0.159 + 0.006 * i + 0.0011 * sin(t * 4 * pi) - 0.001 * sin(t * pi),
            0.00019,
        ),
        lambda t: 0.00041 * sin(pi * t),
        face,
        shade,
        25,
        4,
    )


def mouth(t):
    return skin_at(0.081 * (t - 0.5), 0.016 + 0.014 * sin(pi * t), 0.0031)


for j, m in ((1, rose), (-1, rose), (0, crease)):
    line(
        lambda t: mouth(t) + Z * 0.0032 * j,
        lambda t: (0.0019 if j == 0 else 0.0043) * sin(t * pi) ** 0.6,
        face,
        m,
        24,
        7,
    )
for s in sides:
    for j in range(3):
        line(
            lambda t: skin_at(
                s * (0.027 + 0.037 * t),
                0.089 + 0.009 * t * t - 0.004 * j + 0.004 * j * t,
                0.00051,
            ),
            lambda t: 0.00111 * sin(pi * t),
            face,
            shade,
            13,
            4,
        )
        line(
            lambda t: skin_at(
                s * (0.034 + 0.023 * t + 0.004 * j),
                0.067 - 0.053 * t - 0.005 * j,
                0.00031,
            ),
            lambda t: 0.00097 * sin(pi * t),
            face,
            shade,
            14,
            4,
        )
    for j in range(23):
        p = skin_at(s * rand(0.002, 0.037), rand(0.031, 0.046), 0.002)
        arc(
            [
                p,
                p + X * s * 0.014 + F * 0.006,
                p + X * s * 0.041 + Y * 0.009 - Z * rand(0.012, 0.034),
            ],
            lambda t: 0.0036 * (1 - t**2),
            face,
            rng.choice([beard, silver]),
            9,
            5,
        )
    for j in range(47):
        p = skin_at(s * rand(0.003, 0.041), rand(-0.022, 0.007), 0.001)
        d = rand(0.089, 0.131)
        arc(
            [
                p,
                p + F * 0.019 - Z * 0.017,
                p + F * 0.03 - Z * 0.053 + X * s * 0.004,
                p + F * 0.046 - Z * d + X * s * 0.016,
            ],
            lambda t: 0.0037 * (1 - t**2),
            lambda t: mix("Head", f"Beard.{s}", ease(t * 1.991)),
            rng.choice([beard, silver, ash]),
            12,
            5,
        )
    for i in range(21):
        a = s * (0.914 + 0.113 * i)
        p = skull(0.171, a)
        n = V((sin(a), -cos(a), 0))
        u = Z.cross(n)
        l = rand(0.131, 0.201)

        def curl(t):
            return (
                p
                + n * (0.011 + 0.023 * sin(14 * t + i) * t)
                + u * 0.012 * cos(14 * t + i)
                + Z * (0.014 * cos(16 * t + i) - t * l)
            )

        line(curl, lambda t: 0.013 * (1 - t**3), face, silver, 24, 6)
        line(
            lambda t: curl(t) + n * 0.009,
            lambda t: 0.004 * (1 - t**2),
            face,
            beard,
            24,
            5,
        )


def cap(t, q):
    z, r, d = profile(
        [
            (0.137, 0.127, 0.011),
            (0.161, 0.133, 0.012),
            (0.206, 0.143, 0.008),
            (0.226, 0.202, -0.016),
            (0.291, 0.241, -0.037),
            (0.336, 0.217, -0.043),
            (0.343, 0.091, -0.071),
            (0.354, 0.001, -0.093),
        ],
        t,
    )
    a = q * tau
    k = sin(pi * t) ** 0.7
    r += 0.029 * sin(7 * a + 6 * t) * k
    return head + V(
        (
            r * sin(a) + d,
            0.021 - r * 1.146 * cos(a),
            z
            + 0.059 * max(cos(a), 0) ** 3 * (1 - t)
            - 0.043 * sin(a)
            + 0.039 * sin(6 * a + 4 * t) * k,
        )
    )


grid(37, 61, lambda t, v: (cap(t, v), face, (v, t)), silk)
for t in (0.017, 0.133, 0.227, 0.669):
    line(lambda q: cap(t, q), 0.005, face, silk, 72, 6)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.021 - 0.041 * t, 1.332 + 0.279 * t)),
    lambda t: 0.097 - 0.021 * t + 0.007 * cos(17 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.231) / 0.521)),
    skin,
    19,
    21,
)


def gown(t, a):
    z, x, y = profile(
        [
            (0.356, 0.51, 0.491),
            (0.547, 0.493, 0.461),
            (0.827, 0.401, 0.369),
            (0.991, 0.314, 0.314),
            (1.152, 0.321, 0.291),
            (1.267, 0.329, 0.251),
            (1.411, 0.283, 0.191),
            (1.477, 0.126, 0.14),
        ],
        t,
    )
    r = 0.027 * cos(19 * a + 6 * t) + 0.006 * sin(22 * a + 7 * t)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a),
            z + (0.049 * cos(13 * a) + 0.097 * cos(a)) * max(0, 1 - 6 * t),
        )
    )


def wear(t):
    if t < 0.473:
        return mix("Robe", "Root", ease((t - 0.196) / 0.224))
    return mix("Root", "Chest", ease((t - 0.476) / 0.231))


grid(41, 97, lambda t, q: (gown(t, q * tau), wear(t), (q, t)), wool)
for t in (0.012, 0.043, 0.093):
    line(lambda q: gown(t, q * tau), 0.005, wear(t), iron, 103, 5)
for j in range(53):
    a = tau * j / 53
    line(
        lambda t: gown(0.051 + 0.027 * sin(pi * t), a + 0.117 * t),
        0.003,
        wear(0.061),
        gold,
        10,
        4,
    )
for s in sides:

    def fur(t, v):
        a = (0.126 + 0.189 * v) * s
        return gown(t, a) + V((0.041 * v * s, -0.047 - 0.019 * sin(v * pi * 11), 0.01))

    grid(39, 23, lambda t, v: (fur(t, v), wear(t), (v, t)), blue)
    for i in range(78):
        t = rand(0.017, 0.834)
        p = fur(t, rand(0.037, 0.963))
        line(
            lambda v: p + F * 0.021 * sin(pi * v) - Z * 0.066 * v,
            lambda v: 0.017 * (1 - v),
            wear(t),
            blue if i % 3 else silk,
            6,
            5,
        )
    for i in range(13):
        h = 0.117 + 0.041 * i
        w = lambda t: wear(h + 0.063 * t)
        line(
            lambda t: gown(h + 0.063 * t, s * (0.419 + 0.057 * sin(5 * t))),
            0.0034,
            w,
            iron,
            9,
            5,
        )
        for j in range(3):
            t = h + 0.018 * j + 0.007
            p = gown(t, s * (0.419 + 0.057 * sin(5 * (t - h) / 0.063)))
            arc(
                [p, p + X * s * 0.017 + Z * 0.011, p + X * s * 0.024 + Z * 0.029],
                0.004,
                wear(t),
                gold,
                7,
                4,
            )
for i in range(15):
    stud(gown(0.157 + 0.051 * i, 0), 0.014, wear(0.157 + 0.051 * i), gold, 9)
for j in range(5):

    def collar(q):
        a = q * tau
        return V(
            (
                (0.20 + 0.041 * j) * sin(a),
                -(0.16 + 0.039 * j) * cos(a),
                1.487 - 0.021 * j - 0.107 * cos(a) + 0.027 * sin(7 * a + 1.58 * j),
            )
        )

    line(collar, 0.077, body, blue, 47, 9)
    for i in range(28):
        a = i * tau / 28
        p = collar(i / 28) + V((0.067 * sin(a), -0.067 * cos(a), 0.031))
        arc(
            [p, p + Z * 0.013, p + V((0.049 * sin(a), -0.049 * cos(a), -0.064))],
            lambda t: 0.022 * (1 - t * t),
            body,
            silk if i % 4 else blue,
            6,
            5,
        )
        if i % 3 == 0:
            stud(p + Z * 0.031, 0.008, body, snow, 6)
for i in range(32):
    a = tau * i / 32
    p = V(
        (0.412 * sin(a), -0.389 * cos(a), 1.363 - 0.153 * cos(a) + 0.089 * sin(a) ** 2)
    )
    u = V(
        (0.412 * cos(a), 0.389 * sin(a), 0.153 * sin(a) + 0.178 * sin(a) * cos(a))
    ).normalized()
    v = V((sin(a), -cos(a), 0)) if i % 2 else Z
    loop(p, u * 0.054, v * 0.031, 0.008, body, rim if i % 3 else iron, 17, 6)
w = group("Office")
c = badge + V((0, -0.041, -0.126))
oval(c, X * 0.101, Y * 0.027, Z * 0.116, depth, w, 31, 14)
loop(c + F * 0.009, X * 0.097, Z * 0.111, 0.009, w, gold, 29, 6)
for i in range(11):
    a = i * tau / 11
    stud(c + V((0.097 * sin(a), -0.009, 0.111 * cos(a))), 0.014, w, iron)
for i in range(3):
    line(
        lambda t: c
        + V((0.136 * (t - 0.5), -0.027, -0.061 + 0.009 * i + 0.007 * sin(t * 17))),
        0.0031,
        w,
        beard,
        21,
        4,
    )
arc(
    [
        c + F * 0.028 + X * v + Z * z
        for v, z in (
            (-0.067, -0.013),
            (-0.031, -0.037),
            (0.03, -0.037),
            (0.057, -0.014),
            (-0.067, -0.013),
        )
    ],
    0.005,
    w,
    rim,
    18,
    5,
)
for i in range(4):
    line(
        lambda t: c
        + V((-0.004 + 0.013 * i + 0.018 * sin(t * pi), -0.028, -0.011 + 0.071 * t)),
        0.003,
        w,
        gold,
        13,
        5,
    )
line(lambda t: c + F * 0.028 + Z * (-0.016 + 0.093 * t), 0.004, w, rim)


def sleeve(a, b, r0, r1, w, m):
    u, v = axes(b - a)

    def at(t, q):
        r = (
            r0 * (1 - t)
            + r1 * t
            + 0.006 * sin(31 * t + q * tau * 2)
            + 0.006 * cos(17 * t - 4 * q * tau)
        )
        return a.lerp(b, t) + r * (u * cos(q * tau) + v * sin(q * tau))

    grid(28, 19, lambda t, q: (at(t, q), w, (q, t)), m)
    oval(a, X * r0, Y * r0, Z * r0, m, w, 18, 11)
    line(lambda q: at(0.946, q), 0.007, w, gray, 25, 6)
    return at


for s in sides:
    a, k, h = legs[s]
    sleeve(a, k, 0.127, 0.096, group(f"Thigh.{s}"), smoke)
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.093, 0.067, w, leather)
    for j in range(5):
        ring(k.lerp(h, 0.114 + 0.186 * j), h - k, 0.091 - 0.005 * j, w, wood, 0.014, 16)
    w = group(f"Foot.{s}")
    ahead = (F + 0.214 * s * X).normalized()
    right = Z.cross(ahead)
    p = h + ahead * 0.091 - Z * 0.351

    def platform(t, q):
        a = tau * q
        return (
            p
            + ahead * (0.183 + 0.006 * t) * cos(a)
            + right * (0.081 + 0.008 * t) * sin(a)
            + Z * (0.00021 + 0.184 * t)
        )

    grid(14, 31, lambda t, v: (platform(t, v), w, (v, t)), cork, True)
    for j in range(5):
        line(lambda q: platform(0.199 * j + 0.007, q), 0.0011, w, wood, 33, 4)
        for i in range(11):
            line(
                lambda t: platform(0.197 * j + 0.188 * t, 0.091 * i + 0.035 * (j % 2)),
                0.0014,
                w,
                wood,
                5,
                4,
            )
    for j in (0, 1):
        grid(
            3,
            32,
            lambda t, v: (
                platform(j, v).lerp(p + Z * (0.00021 + 0.184 * j), t),
                w,
                (v, t),
            ),
            cork,
            j == 0,
        )
    line(lambda q: platform(1, q), 0.008, w, gold, 31, 5)
    for i in range(23):
        stud(platform(1, i / 23), 0.009, w, rim)
    oval(
        h + ahead * 0.089 - Z * 0.109,
        ahead * 0.189,
        right * 0.087,
        Z * 0.063,
        soot,
        w,
        23,
        11,
    )
    oval(h - Z * 0.046, ahead * 0.101, right * 0.083, Z * 0.091, soot, w, 18, 11)
    for j in range(4):
        c = h + ahead * (0.041 + 0.036 * j) - Z * 0.067
        arc(
            [c + right * 0.073, c + Z * (0.097 - 0.016 * j), c - right * 0.073],
            0.005,
            w,
            leather,
            9,
        )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.143, 0.114, w, wool)
    for i in range(4):
        ring(a.lerp(k, 0.213 + 0.19 * i), k - a, 0.127 - 0.006 * i, w, wool, 0.022, 15)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.101, 0.061, w, skin)
    cuff = sleeve(k, k.lerp(h, 0.756), 0.115, 0.157, w, wool)
    for i in range(3):
        line(
            lambda q: cuff(0.686 + 0.113 * i, q),
            0.026,
            w,
            blue if i > 0 else gold,
            22,
            7,
        )
    for i in range(31):
        p = cuff(0.891, i / 31)
        arc(
            [p, p + (h - k) * 0.091, p - Z * 0.069],
            lambda t: 0.019 * (1 - t),
            w,
            blue if i % 3 else silk,
            6,
            5,
        )
        if i % 3 == 0:
            stud(p - Z * 0.014, 0.006, w, snow)
    w = group(f"Hand.{s}")
    oval(h, X * 0.079, Y * 0.071, Z * 0.053, skin, w, 18, 11)
    for i in range(4):
        if s < 0:
            c = h + X * (0.032 * i - 0.047)
            pts = [
                c,
                c + F * 0.064 + Z * 0.014,
                c + F * 0.099 - Z * 0.017,
                c + F * 0.073 - Z * 0.064,
                c + F * 0.027 - Z * 0.043,
            ]
        else:
            c = h + Y * (0.034 * i - 0.051)
            pts = [
                c,
                c + X * 0.053 + F * 0.054,
                c + X * 0.121 + F * 0.066,
                c + X * 0.174 + F * 0.071 + Z * 0.037,
                c + X * 0.197 + F * 0.081 + Z * 0.086,
            ]
        arc(pts, lambda t: 0.018 - 0.005 * t, w, skin, 15, 7)
        stud(pts[-1], 0.013, w, skin, 9)
        if s < 0:
            oval(pts[2] + F * 0.011, X * 0.01, Y * 0.003, Z * 0.008, cloth, w, 9, 5)
        else:
            oval(pts[-1] + X * 0.011, X * 0.004, Y * 0.009, Z * 0.01, cloth, w, 9, 5)
    arc(
        (
            [h, h + X * 0.081 + F * 0.043, h + X * 0.046 + F * 0.079 + Z * 0.017]
            if s < 0
            else [h, h - X * 0.021 + F * 0.1, h + X * 0.063 + F * 0.171 + Z * 0.099]
        ),
        0.019,
        w,
        skin,
    )
w = group("Lamp")
loop(hook - Z * 0.053, X * 0.059, Z * 0.054, 0.007, w, gold)
oval(hook - Z * 0.121, X * 0.047, Y * 0.047, Z * 0.039, iron, w, 18, 9)
oval(flame + Z * 0.126, X * 0.097, Y * 0.097, Z * 0.06, gold, w, 26, 13)
for s in sides:
    c = flame + Z * 0.104 * s
    ring(c, Z, 0.099, w, rim, 0.009, 24)
    ring(c + Z * 0.014 * s, Z, 0.091, w, gold, 0.011, 24)
    for i in range(11):
        stud(
            c + V((0.089 * cos(i * tau / 11), 0.089 * sin(i * tau / 11), 0.014 * s)),
            0.011,
            w,
            snow,
        )
for i in range(8):
    a = i * tau / 8
    u = V((sin(a), -cos(a), 0))
    v = Z.cross(u)
    c = flame + u * 0.091
    line(lambda t: c + Z * (0.5 - t) * 0.214, 0.006, w, gold, 6, 6)
    for s in sides:
        arc(
            [c + Z * 0.019, c + Z * 0.067, c + Z * 0.081 + v * 0.029 * s],
            0.004,
            w,
            gold,
            9,
            5,
        )
    line(
        lambda t: c - Z * (0.114 + 0.073 * t + 0.023 * t * sin(8 * i)),
        lambda t: 0.01 * (1 - t),
        w,
        snow,
        6,
        5,
    )
oval(flame, X * 0.079, Y * 0.079, Z * 0.124, snow, w, 23, 11)
for i in range(8):
    a = i * tau / 8
    c = flame + V((0.081 * sin(a), -0.081 * cos(a), 0))
    for j in range(3):
        line(
            lambda t: c
            + V((cos(a) * sin(j * pi / 3), sin(a) * sin(j * pi / 3), cos(j * pi / 3)))
            * 0.071
            * (t - 0.5),
            0.003,
            group("Whale oil"),
            light,
            6,
            5,
        )
oval(flame - Z * 0.126, X * 0.077, Y * 0.077, Z * 0.044, gold, w, 22, 11)
for i in range(3):
    p = keel + X * (i - 1) * 0.096
    w = group(f"Hull.{i}")

    def hull(t, q):
        z, x, y = profile(
            [
                (-0.023, 0.001, 0.082),
                (-0.009, 0.021, 0.094),
                (0.031, 0.041, 0.127),
                (0.067, 0.044, 0.133),
                (0.079, 0.041, 0.129),
            ],
            t,
        )
        a = tau * q
        return p + V((x * cos(a), y * sin(a), z + 0.029 * sin(a) ** 4))

    grid(13, 29, lambda t, v: (hull(t, v), w, (v, t)), gold)
    grid(4, 29, lambda t, v: (hull(1, v).lerp(p + Z * 0.067, t), w, (v, t)), wood)
    for t in (0.231, 0.51, 0.764, 1):
        line(lambda q: hull(t, q), 0.0039, w, rim, 29, 5)
    for j in range(13):
        line(lambda t: hull(0.78 + 0.217 * t, j / 13), 0.002, w, iron, 6, 4)
        stud(hull(0.641, j / 13), 0.004, w, black)
    for j in sides:
        c = p + Y * j * 0.106 + Z * 0.093
        ring(c, Z, 0.023, w, gold, 0.005)
        ring(c + Z * 0.024, Z, 0.026, w, rim, 0.004)
        for k in range(6):
            line(
                lambda t: c
                + V((0.023 * sin(tau * k / 6), 0.023 * cos(tau * k / 6), 0.024 * t)),
                0.003,
                w,
                gold,
                5,
                5,
            )
w = group("Hull.1")
line(lambda t: keel + Z * (0.026 + 0.33 * t), 0.005, w, gold)
stud(keel + Z * 0.354, 0.011, w, rim)
for j in sides:
    line(lambda t: keel + Z * 0.327 + t * (Y * 0.107 * j - Z * 0.211), 0.002, w, cloth)
w = group("Sail")


def sail(t, v):
    return mast + V(
        (
            (v - 0.5) * 0.173,
            -0.053 * sin(pi * t) - 0.011 * sin(v * pi) - 0.004 * cos(v * tau * 6),
            0.027 + 0.171 * t + 0.011 * sin(v * pi),
        )
    )


grid(22, 26, lambda t, v: (sail(t, v), w, (v, t)), lace)
for i in range(7):
    line(lambda t: sail(t, i / 6), 0.0019, w, cloth, 16, 4)
for j in (0, 1):
    line(lambda v: sail(j, v), 0.004, w, gold, 19, 6)
mesh.finish("Admiralty")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    count = cue(2, 12, 16, 24)
    deny = cue(11, 21, 26, 39)
    lift = cue(19, 31, 36, 45)
    send = cue(34, 46, 54, 62)
    fly = cue(37, 48, 48, 59)
    land = cue(48, 63, 69, 83)
    hit = beat("Hit", 0.013, 0.179, 0.24, 0.469)
    recoil = beat("Hit", 0.17, 0.439, 0.613, 0.964)
    court = beat("Victory", 0.017, 0.167, 0.294, 0.461)
    signal = beat("Victory", 0.19, 0.413, 0.521, 0.73)
    rise = beat("Victory", 0.463, 0.719, 0.846, 0.973)
    slip = beat("Yield", 0.014, 0.437)
    regret = beat("Yield", 0.264, 0.934)
    off = V(
        (
            0.021 * cos(p)
            + 0.067 * walk * cos(p)
            + 0.113 * count
            - 0.087 * deny
            + 0.124 * lift
            - 0.173 * send
            + 0.14 * land
            - 0.127 * hit
            + 0.106 * recoil
            - 0.109 * court
            + 0.071 * signal
            - 0.097 * rise
            + 0.144 * slip
            - 0.083 * regret,
            0.019 * sin(p)
            - 0.033 * walk
            - 0.081 * count
            + 0.113 * deny
            - 0.063 * lift
            - 0.186 * send
            + 0.086 * land
            + 0.134 * hit
            - 0.147 * recoil
            - 0.091 * court
            + 0.079 * signal
            + 0.043 * rise
            + 0.074 * slip
            - 0.143 * regret,
            -0.036
            + 0.017 * sin(p)
            - 0.056 * walk
            - 0.034 * walk * cos(2 * p)
            - 0.067 * count
            - 0.031 * deny
            + 0.007 * lift
            - 0.111 * send
            - 0.067 * land
            - 0.071 * hit
            - 0.124 * recoil
            - 0.093 * court
            - 0.06 * signal
            + 0.016 * rise
            - 0.116 * slip
            - 0.106 * regret,
        )
    )
    key("Root", Q(), off)
    sway = (
        0.079 * sin(p)
        + 0.171 * walk * cos(p)
        + 0.184 * count
        - 0.21 * deny
        + 0.212 * lift
        - 0.277 * send
        + 0.203 * land
        - 0.227 * hit
        + 0.186 * recoil
        - 0.171 * court
        + 0.137 * signal
        - 0.163 * rise
        + 0.214 * slip
        - 0.196 * regret
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.187 * cos(phase) * F + 0.151 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + 0.197 * X * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Robe",
        Q(Y, 0.173 * sway)
        @ Q(
            X,
            0.047 * sin(p)
            + 0.117 * walk
            + 0.061 * count
            - 0.086 * deny
            + 0.143 * send
            - 0.093 * hit
            + 0.076 * recoil
            + 0.09 * court
            - 0.071 * rise
            + 0.141 * regret,
        ),
        Z * (-0.79 * off.z + 0.063 * walk + 0.051 * regret),
    )
    bend = Q(
        Z,
        0.097 * sin(p)
        - 0.196 * walk * cos(p)
        + 0.211 * count
        - 0.397 * deny
        + 0.316 * lift
        - 0.523 * send
        + 0.297 * land
        + 0.437 * hit
        - 0.217 * recoil
        - 0.277 * court
        + 0.323 * signal
        - 0.39 * rise
        + 0.161 * regret,
    ) @ Q(
        X,
        0.034
        + 0.027 * cos(p)
        + 0.097 * walk
        + 0.17 * count
        - 0.139 * deny
        - 0.111 * lift
        + 0.229 * send
        - 0.179 * land
        - 0.167 * hit
        + 0.36 * recoil
        + 0.164 * court
        - 0.121 * signal
        - 0.083 * rise
        + 0.14 * slip
        + 0.234 * regret,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.119
            + 0.177 * cos(p)
            + 0.181 * walk * cos(p)
            + 0.343 * count
            - 0.287 * deny
            + 0.096 * lift
            + 0.397 * send
            + 0.131 * land
            - 0.352 * hit
            + 0.271 * recoil
            - 0.276 * court
            + 0.069 * signal
            + 0.329 * rise
            - 0.277 * regret,
        )
        @ Q(
            X,
            -0.136
            + 0.051 * sin(p)
            - 0.079 * walk
            + 0.249 * count
            + 0.073 * deny
            - 0.221 * lift
            - 0.029 * send
            + 0.176 * land
            + 0.041 * hit
            + 0.149 * recoil
            + 0.19 * court
            - 0.196 * signal
            - 0.177 * rise
            + 0.145 * slip
            + 0.341 * regret,
        )
        @ Q(Y, -0.046 + 0.53 * sway),
    )
    key(
        "Office",
        Q(Y, 0.973 * sway)
        @ Q(
            X,
            -0.236
            + 0.071 * cos(p)
            - 0.127 * walk
            - 0.121 * count
            - 0.147 * lift
            - 0.218 * send
            - 0.127 * hit
            - 0.157 * recoil
            - 0.14 * court
            - 0.17 * rise
            - 0.234 * regret,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Beard.{s}",
            Q(Y, 0.811 * sway - 0.069 * s)
            @ Q(
                X,
                -0.216
                + 0.097 * sin(2 * p + s)
                - 0.124 * walk
                - 0.119 * count
                - 0.167 * lift
                - 0.236 * send
                - 0.176 * hit
                - 0.092 * recoil
                - 0.146 * signal
                - 0.174 * rise
                - 0.276 * regret,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    0.034 * cos(p)
                    - 0.114 * walk
                    + 0.077 * count
                    - 0.197 * deny
                    + 0.124 * lift
                    - 0.186 * send
                    + 0.099 * land
                    - 0.104 * hit
                    + 0.119 * recoil
                    - 0.076 * court
                    + 0.071 * signal
                    - 0.166 * rise
                    - 0.163 * slip
                    + 0.071 * regret,
                    0.083 * walk * cos(p)
                    - 0.127 * count
                    + 0.116 * deny
                    - 0.121 * lift
                    + 0.187 * send
                    - 0.099 * land
                    + 0.126 * hit
                    - 0.113 * recoil
                    - 0.087 * court
                    - 0.071 * signal
                    + 0.177 * rise
                    + 0.154 * slip
                    - 0.123 * regret,
                    0.031 * sin(p)
                    + 0.091 * walk
                    + 0.249 * count
                    + 0.457 * deny
                    + 0.231 * lift
                    + 0.137 * send
                    + 0.246 * land
                    + 0.217 * hit
                    + 0.017 * recoil
                    + 0.289 * court
                    + 0.49 * signal
                    + 0.321 * rise
                    - 0.051 * slip
                    - 0.027 * regret,
                )
            )
            q = Q(Y, 0.93 * sway) @ Q(
                X,
                0.138 * cos(p)
                + 0.169 * walk
                - 0.121 * count
                - 0.26 * deny
                + 0.211 * send
                - 0.194 * hit
                + 0.127 * recoil
                - 0.166 * signal
                + 0.341 * rise
                + 0.221 * regret,
            )
            key(
                "Lamp",
                q.inverted()
                @ Q(Y, 0.16 * cos(2 * p) + 1.39 * sway)
                @ Q(
                    X,
                    -0.191
                    + 0.143 * cos(p)
                    - 0.143 * walk
                    - 0.17 * count
                    + 0.127 * deny
                    - 0.369 * send
                    + 0.194 * land
                    - 0.236 * hit
                    - 0.297 * court
                    + 0.267 * signal
                    - 0.076 * rise
                    - 0.247 * regret,
                ),
            )
            key(
                "Whale oil",
                Q(
                    Z,
                    2 * p
                    + 1.6 * count
                    + 3.1 * deny
                    + 2.37 * send
                    + 1.34 * hit
                    + 2.1 * signal
                    - 0.719 * regret,
                ),
            )
        else:
            target = h + V(
                (
                    0.036 * cos(p)
                    + 0.049 * walk
                    - 0.211 * count
                    + 0.066 * deny
                    + 0.079 * lift
                    - 0.217 * send
                    + 0.041 * land
                    + 0.136 * hit
                    - 0.163 * recoil
                    - 0.171 * court
                    + 0.093 * signal
                    + 0.139 * rise
                    + 0.134 * slip
                    - 0.184 * regret,
                    -0.084 * walk * cos(p)
                    - 0.126 * count
                    - 0.119 * deny
                    + 0.124 * lift
                    - 0.236 * send
                    + 0.097 * land
                    + 0.121 * hit
                    - 0.161 * recoil
                    - 0.149 * court
                    + 0.093 * signal
                    + 0.096 * rise
                    + 0.091 * slip
                    - 0.171 * regret,
                    0.021 * sin(p)
                    - 0.111 * walk
                    - 0.073 * count
                    - 0.231 * deny
                    + 0.259 * lift
                    - 0.193 * send
                    - 0.139 * land
                    + 0.083 * hit
                    - 0.196 * recoil
                    + 0.147 * court
                    - 0.171 * signal
                    + 0.213 * rise
                    - 0.129 * slip
                    - 0.163 * regret,
                )
            )
            q = (
                Q(
                    Z,
                    0.137 * cos(p)
                    + 0.486 * count
                    - 0.196 * deny
                    + 0.147 * lift
                    - 0.091 * send
                    + 0.161 * hit
                    + 0.327 * recoil
                    + 0.271 * court
                    - 0.266 * rise
                    + 0.236 * regret,
                )
                @ Q(
                    X,
                    0.039 * sin(p)
                    + 0.149 * walk
                    + 0.113 * count
                    + 0.231 * deny
                    - 0.137 * lift
                    + 0.281 * send
                    - 0.166 * hit
                    + 0.161 * recoil
                    - 0.089 * court
                    + 0.211 * signal
                    - 0.117 * rise
                    + 0.136 * regret,
                )
                @ Q(Y, 0.436 * sway)
            )
            for j in range(3):
                target_hull = V(
                    (
                        (j - 1) * 0.259,
                        -2.217 + 0.071 * abs(j - 1),
                        1.017 + 0.061 * abs(j - 1),
                    )
                )
                key(
                    f"Hull.{j}",
                    Q(
                        Y,
                        0.041 * cos(p + j)
                        + 0.081 * sway
                        + 0.093 * hit
                        + 0.063 * regret,
                    ).slerp(q.inverted() @ Q(Z, 0.187 * (j - 1)), fly),
                    (
                        q.inverted() @ (target_hull - target - off)
                        - (keel + X * 0.096 * (j - 1) - h)
                    )
                    * fly,
                )
            key(
                "Sail",
                Q(
                    Z,
                    0.256 * sin(2 * p)
                    + 1.174 * sway
                    + 0.419 * deny
                    - 0.517 * lift
                    + 0.253 * send
                    - 0.614 * hit
                    + 0.291 * recoil
                    + 0.483 * court
                    - 0.341 * signal
                    + 0.216 * rise
                    - 0.43 * regret,
                ),
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.711 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
