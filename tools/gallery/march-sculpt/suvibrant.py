"""Suvi Brant. Fourfold Vow.
Blender 4.3.2 -- suvibrant.py -- suvi_brant/model.glb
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
rng = random.Random(8694)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Suvi Brant", bpy.data.armatures.new("Wedding"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.047, 1.762))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.103 * s, 0.007, 0.997))
    k = V((0.137 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.177 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.201 * s, 0.009, 1.573))
    k = V((-0.401, -0.091, 1.269)) if s < 0 else V((0.391, -0.071, 1.293))
    h = V((-0.406, -0.39, 1.381)) if s < 0 else V((0.384, -0.431, 1.193))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.094 * F, f"Forearm.{s}")
    c = head + V((0.129 * s, -0.119, 0.16))
    joint(f"Veil.{s}", c, c - Z * 0.263, "Head")
    joint(f"Fringe.{s}", c - Z * 0.263, c - Z * 0.467, f"Veil.{s}")
    joint(f"Sleeve.{s}", k, k - Z * 0.477, f"Arm.{s}")
joint("Train", V((0, 0, 1.007)), V((0, 0, 0.451)), "Root")
glass = arms[-1][2] + V((0.004, -0.069, 0.241))
cushion = arms[1][2] + V((0.047, -0.081, 0.081))
for i in range(4):
    x, z = (2 * (i % 2) - 1), (2 * (i // 2) - 1)
    c = glass + V((0.074 * x, -0.011, 0.074 * z))
    joint(f"Eye.{i}", c, c + F * 0.061, "Hand.-1")
    p = cushion + V((0.049 * x, 0.049 * z, 0.046))
    joint(f"Band.{i}", p, p + Z * 0.046, "Hand.1")
    c = cushion + V((0.139 * x, 0.137 * z, 0))
    joint(f"Tassel.{i}", c, c - Z * 0.079, "Hand.1")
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
            if label == "Gloaming":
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
    "Gloaming", (0.331, 0.197, 0.137), 0.022, 0.613, cloth="linen"
)
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Green salt", (0.081, 0.131, 0.108), 0.109, 0.357)
glint = surface("Green saltrs", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Ringlet", (0.049, 0.026, 0.011), 0.037, 0.418)
ash = surface("Cold umber", (0.019, 0.013, 0.011))
beard = surface("Highlights", (0.17, 0.091, 0.054), 0.086, 0.531)
gold = surface("Mint", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Alabaster", (0.62, 0.473, 0.331), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.421, 0.28, 0.166), 0.088, 0.623, cloth="linen")
silk = surface("Claret velvet", (0.109, 0.011, 0.019), 0.092, 0.608, cloth="linen")
blue = surface("Plum", (0.047, 0.011, 0.031), 0.079, 0.663, cloth="linen")
smoke = surface("Hops", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Indigo", (0.017, 0.027, 0.064), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Wedding ring", (0.996, 0.661, 0.243), 0.191, 0.349, 0.617)
cork = surface("Silver veil", (0.523, 0.482, 0.461), 0.814, 0.314, cloth="iron")
depth = surface("Reflection", (0.191, 0.19, 0.247), 0.457, 0.289)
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
        (-0.03, 0.041, 0.057, 0.049),
        (-0.003, 0.077, 0.107, 0.024),
        (0.052, 0.094, 0.117, 0.012),
        (0.116, 0.106, 0.134, -0.006),
        (0.19, 0.103, 0.127, -0.014),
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
        - 0.01 * g(a, 0.063, 0.021) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.013 * g(a, 0.037, 0.027) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.026 * g(x, 0, 0.016) * g(z, 0.102, 0.049)
        + 0.028 * g(x, 0, 0.019) * g(z, 0.074, 0.018)
        + 0.018 * g(a, 0.021, 0.013) * g(z, 0.068, 0.009)
        - 0.0021 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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
stains = surface("Wedding veil", (0.437, 0.196, 0.104), 0.022, 0.71)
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
noise = np.random.default_rng(8694)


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
pigment[:, :, :3] = np.array([0.643, 0.498, 0.431])[None, None, :] * (
    1 + 0.067 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.314 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.176 + 0.127 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.904, 0.341, 0.314],
)
wash(
    0.117 * np.exp(-((a / 0.027) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.784, 0.301, 0.261],
)
wash(0.057 * np.clip((0.036 - z) * 27, 0, 1), [0.173, 0.082, 0.021])
pic = bpy.data.images.new("High salt", width=n, height=n)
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
    c = skin_at(s * 0.018, 0.064, 0.001)
    oval(c, X * 0.006, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width + 0.0059 * t + 0.0081 * v * width**0.77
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
        y = 0.034 + sin(tau * u) * r * v / 0.0081
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0089, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.048 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.144 + 0.004 * t + 0.005 * sin(t * pi) + s * 0.00047,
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
    for i in range(1):
        line(
            lambda t: skin_at(
                (0.065 + 0.019 * t) * s,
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
    e = head + X * 0.103 * s + Z * 0.077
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
for i in range(1):
    line(
        lambda t: skin_at(
            0.113 * (t - 0.5),
            0.159 + 0.009 * i + 0.0011 * sin(t * 4 * pi) - 0.001 * sin(t * pi),
            0.00019,
        ),
        lambda t: 0.00023 * sin(pi * t),
        face,
        shade,
        25,
        4,
    )


def mouth(t):
    x = 0.073 * (t - 0.5)
    return skin_at(x, 0.0245 + 0.0013 * cos(6 * t) + 0.0011 * sin(11 * t), 0.0031)


for j, m in ((1, rose), (-1, rose), (0, crease)):
    line(
        lambda t: mouth(t) + Z * 0.0026 * j,
        lambda t: (0.0013 if j == 0 else 0.0029) * sin(pi * t) ** 0.69,
        face,
        m,
        23,
        7,
    )
oval(head + Y * 0.046 + Z * 0.131, X * 0.127, Y * 0.14, Z * 0.149, ash, face, 32, 16)
for i in range(41):
    a = (i - 20) * 0.091
    p = skull(0.163 + 0.049 * cos(a), a)
    n = V((sin(a), -cos(a), 0))
    arc(
        [
            p,
            p + n * 0.019 + Z * 0.039,
            head + Z * 0.257 + Y * 0.041 + n * 0.059,
            head + Y * 0.127 + Z * 0.157,
        ],
        lambda t: 0.008 - 0.006 * t,
        face,
        rng.choice([silver, ash]),
        15,
        6,
    )
halo = head + Y * 0.134 + Z * 0.104
for j in range(11):

    def mirror(t, q):
        a = (j - 5 + q - 0.5) * 0.383
        r = 0.094 + 0.179 * t + 0.021 * sin(q * pi) * t
        return halo + V((r * sin(a), 0.018 * t + 0.011 * sin(q * pi), r * cos(a)))

    grid(7, 9, lambda t, q: (mirror(t, q), face, (t, q)), depth if j % 3 else cork)
    for q in (0, 1):
        line(lambda t: mirror(t, q), 0.004, face, gold, 8, 5)
    line(lambda q: mirror(1, q), 0.0046, face, cork, 13, 5)
    stud(mirror(1, 0), 0.008, face, rim, 9)
    for i in range(7):
        c = mirror(rand(0.41, 0.96), rand(0.11, 0.89))
        oval(c, X * 0.007, Y * 0.0019, Z * 0.012, cork, face, 6, 4)


def circlet(a):
    return head + V((0.149 * sin(a), -0.164 * cos(a), 0.173 + 0.024 * cos(3 * a)))


for i in (-1, 0, 1):
    line(
        lambda q: circlet(q * tau) + Z * 0.011 * i,
        0.008,
        face,
        gold if i == 0 else cork,
        61,
        6,
    )
for i in range(29):
    stud(circlet((i - 14) * 0.104) + Y * -0.009, 0.008, face, cork)
oval(circlet(0) + Y * -0.011, X * 0.026, Y * 0.013, Z * 0.024, gold, face)
stud(circlet(0) + Y * -0.021, 0.011, face, glint, 11)
for s in sides:
    for i in range(11):
        a = s * (0.56 + 0.096 * i)
        n = V((sin(a), -cos(a), 0))
        u = Z.cross(n)
        origin = circlet(a)
        length = 0.489 + 0.107 * sin(i * 0.417) + 0.011 * cos(11 * i)

        def chain(t):
            return (
                origin
                + V((s * 0.036 * t, -0.137 * t * t, -length * t))
                + n * 0.007 * sin(11 * t + i)
            )

        def support(t):
            if t < 0.437:
                return mix("Head", f"Veil.{s}", ease((t - 0.053) / 0.251))
            return mix(f"Veil.{s}", f"Fringe.{s}", ease((t - 0.437) / 0.214))

        line(chain, 0.0016, support, cork, 21, 4)
        for j in range(19):
            t = (j + 0.5) / 19
            loop(
                chain(t),
                (0.006 * u if j % 2 else 0.006 * n),
                0.029 * (chain(min(1, t + 0.024)) - chain(max(0, t - 0.024))) / 0.048,
                0.00181,
                support(t),
                cork,
                8,
                4,
            )
        stud(chain(1), 0.0067, support(1), gold, 6)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.021 - 0.026 * t, 1.542 + 0.293 * t)),
    lambda t: 0.087 - 0.024 * t + 0.004 * cos(13 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.25) / 0.493)),
    skin,
    19,
    21,
)


def robe(t, q):
    z, x, y = profile(
        [
            (0.226, 0.343, 0.341),
            (0.526, 0.336, 0.319),
            (0.82, 0.299, 0.246),
            (1.071, 0.21, 0.17),
            (1.19, 0.176, 0.147),
            (1.391, 0.223, 0.18),
            (1.581, 0.258, 0.141),
            (1.66, 0.103, 0.091),
        ],
        t,
    )
    a = tau * q
    r = 0.013 * sin(21 * a + 7 * t) + 0.006 * cos(19 * a + 6 * t)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a) - 0.016 * t,
            z + 0.019 * cos(13 * a) * max(0, 1 - 7 * t),
        )
    )


def wear(t):
    if t < 0.404:
        return mix("Train", "Root", ease((t - 0.157) / 0.244))
    return mix("Root", "Chest", ease((t - 0.47) / 0.211))


grid(39, 87, lambda t, v: (robe(t, v), wear(t), (v, t)), wool)
for s in sides:
    for i in range(3):
        q = s * (0.107 + 0.012 * i)
        line(lambda t: robe(t, q), 0.0051, wear, cloth if i != 1 else cork, 43, 5)
    for j in range(29):
        t = 0.047 + 0.029 * j
        q = 0.047 * s + 0.026 * s * sin(j * 0.956)
        p = robe(t, q)
        arc(
            [
                p,
                p + X * 0.017 * s + Z * 0.009 + F * 0.011,
                p + X * 0.016 * s + Z * 0.029 + F * 0.013,
                p + Z * 0.034,
            ],
            0.0028,
            wear(t),
            lace,
            11,
            4,
        )
        arc(
            [
                p,
                p - X * 0.013 * s + Z * 0.011 + F * 0.009,
                p - X * 0.009 * s + Z * 0.019,
                p + Z * 0.021,
            ],
            0.0031,
            wear(t),
            cloth,
            11,
            4,
        )
    line(
        lambda t: robe(t, s * (0.044 + 0.026 * sin(32 * t - 1.39))) + F * 0.006,
        0.0037,
        wear,
        cloth,
        81,
        5,
    )
for i in range(4):
    line(
        lambda q: robe(0.407 + 0.021 * i, q),
        0.016,
        hip,
        cloth if i in (0, 3) else gold,
        69,
        7,
    )
c = robe(0.448, 0) + F * 0.026
for j in range(2):
    loop(
        c,
        (X + Z) * (0.041 - 0.013 * j),
        (Z - X) * (0.041 - 0.013 * j),
        0.006,
        hip,
        gold,
        19,
        6,
    )
stud(c, 0.021, hip, cork)
for j in range(7):
    stud(robe(0.494 + 0.053 * j, 0), 0.008, wear(0.494 + 0.053 * j), rim)


def cape(t, q):
    edge = 0.271 - 0.17 * ease((t - 0.246) / 0.531)
    a = tau * (edge + (1 - 2 * edge) * q)
    r = 0.021 * cos(29 * q + 7 * t) + 0.011 * sin(49 * q)
    return V(
        (
            (0.287 + 0.181 * t + r) * sin(a),
            -(0.229 + 0.247 * t + r) * cos(a) + 0.039 * t,
            1.563 - 1.421 * t + 0.034 * sin(41 * q + 9 * t),
        )
    )


def lining(t):
    if t < 0.396:
        return mix("Chest", "Root", ease((t - 0.104) / 0.29))
    return mix("Root", "Train", ease((t - 0.441) / 0.281))


grid(37, 71, lambda t, q: (cape(t, q), lining(t), (q, t)), wool)
for q in (0.004, 0.014, 0.986, 0.996):
    line(lambda t: cape(t, q), 0.007, lining, cloth, 41, 6)
for i in range(5):

    def collar(q):
        a = q * tau
        return V(
            (
                (0.123 + 0.036 * i) * sin(a),
                -(0.114 + 0.027 * i) * cos(a),
                1.663 - 0.031 * i - 0.081 * cos(a) + 0.021 * sin(11 * a + 1.36 * i),
            )
        )

    line(collar, 0.029, body, wool, 53, 9)
    if i == 4:
        line(
            lambda q: collar(q)
            + V((0.021 * sin(tau * q), -0.021 * cos(tau * q), 0.009)),
            0.006,
            body,
            gold,
            49,
        )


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
    sleeve(a, k, 0.103, 0.089, group(f"Thigh.{s}"), smoke)
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.079, 0.072, w, cloth)
    for j in range(4):
        ring(k.lerp(h, 0.296 + 0.204 * j), h - k, 0.082 - 0.002 * j, w, lace, 0.014, 18)
    w = group(f"Foot.{s}")
    ahead = (F + 0.231 * s * X).normalized()
    right = Z.cross(ahead)

    def boot(t, v):
        d, x, z, r = profile(
            [
                (-0.089, 0.001, 0.061, 0.001),
                (-0.081, 0.063, 0.10, 0.089),
                (0.006, 0.071, 0.111, 0.114),
                (0.089, 0.068, 0.081, 0.071),
                (0.172, 0.073, 0.059, 0.057),
                (0.221, 0.076, 0.051, 0.048),
                (0.264, 0.057, 0.049, 0.046),
                (0.273, 0.001, 0.039, 0.001),
            ],
            t,
        )
        return (
            h
            + ahead * d
            + right * x * cos(v * tau)
            + Z * (max(0.00021, z + r * sin(v * tau)) - 0.166)
        )

    grid(26, 23, lambda t, v: (boot(t, v), w, (v, t)), cloth)
    for j in range(2):
        line(lambda v: boot(0.576 + j * 0.031, 0.5 * v), 0.005, w, leather, 16)
    for i in (0, 0.5):
        line(lambda t: boot(0.149 + 0.702 * t, i), 0.0037, w, lace, 23)

    def sole(v):
        return (
            h
            + ahead * (0.091 + 0.179 * cos(v * tau))
            + right * 0.082 * sin(v * tau)
            - Z * 0.159
        )

    grid(5, 31, lambda t, v: (sole(v) + Z * 0.022 * t, w, (v, t)), lace)
    oval(
        h + ahead * 0.091 - Z * 0.15,
        ahead * 0.179,
        right * 0.082,
        Z * 0.015,
        cloth,
        w,
        29,
        8,
    )
    for i in range(4):
        p = boot(0.341 + 0.071 * i, 0.25)
        arc([p - X * 0.05, p + Z * 0.011, p + X * 0.05], 0.004, w, cloth, 7, 4)
    for j in sides:
        loop(
            h + Z * 0.011 + F * 0.071 + X * 0.041 * j,
            X * 0.044,
            Y * 0.021,
            0.004,
            w,
            leather,
            14,
        )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    at = sleeve(a, k, 0.096, 0.071, w, blue)
    for j in range(9):
        p = at(0.191 + 0.086 * j, j * 0.231)
        loop(p, X * 0.017, Z * 0.009, 0.003, w, gold, 9, 4)
    w = group(f"Sleeve.{s}")

    def hanging(t, v):
        r = 0.091 + 0.021 * sin(13 * v + 7 * t)
        return k + V(
            (
                r * s * cos(v * tau) + 0.041 * s * t,
                r * sin(v * tau) + 0.133 * t,
                -0.431 * t + 0.071 * t * cos(v * tau),
            )
        )

    grid(19, 29, lambda t, v: (hanging(t, v), w, (v, t)), blue)
    for i in range(3):
        line(lambda v: hanging(0.87 + 0.051 * i, v), 0.004, w, iron, 31, 5)
    for i in range(9):
        stud(hanging(1, i / 9) - Z * 0.011, 0.009, w, lace)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.081, 0.044, w, skin)
    at = sleeve(k, k.lerp(h, 0.827), 0.101, 0.081, w, blue)
    for j in range(3):
        line(lambda v: at(0.784 + 0.081 * j, v), 0.006, w, gold, 28, 5)
    for i in range(11):
        stud(at(0.867, i / 11), 0.008, w, cork)
    w = group(f"Hand.{s}")
    oval(h, X * 0.063, Y * 0.039, Z * 0.071 if s < 0 else Z * 0.041, skin, w, 18, 11)
    for j in range(4):
        if s < 0:
            p = h + Z * (0.026 * j - 0.046)
            pts = [
                p - X * 0.024,
                p - X * 0.039 + F * 0.063,
                p - X * 0.016 + F * 0.109,
                p + X * 0.034 + F * 0.091,
                p + X * 0.043 + F * 0.054,
            ]
        else:
            p = h + X * (0.031 * j - 0.041)
            pts = [
                p,
                p + F * 0.074,
                p + F * 0.126 + X * 0.019,
                p + F * 0.187 + X * 0.031 + Z * 0.027,
                p + F * 0.219 + X * 0.034 + Z * 0.069,
            ]
        arc(pts, lambda t: 0.016 - 0.005 * t, w, skin, 15, 7)
        stud(pts[-1], 0.011, w, skin, 9)
        oval(
            pts[3 if s < 0 else 4] + F * 0.009,
            X * 0.008,
            Y * 0.004,
            Z * 0.008,
            lace,
            w,
            8,
            5,
        )
    arc(
        [h, h - X * 0.069 * s + F * 0.029, h - X * 0.051 * s + F * 0.104 + Z * 0.033],
        0.016,
        w,
        skin,
    )
w = group("Hand.-1")
line(
    lambda t: glass - Z * (0.371 - 0.37 * t),
    lambda t: 0.016 + 0.007 * cos(31 * t),
    w,
    gold,
    26,
    11,
)
for i in range(9):
    ring(glass - Z * (0.366 - 0.034 * i), Z, 0.021, w, cork, 0.003, 13)
stud(glass - Z * 0.379, 0.027, w, gold, 12)
for i in range(4):
    x, z = 2 * (i % 2) - 1, 2 * (i // 2) - 1
    p = glass + X * 0.074 * x + Z * 0.074 * z
    oval(p, X * 0.076, Y * 0.021, Z * 0.079, depth, w, 24, 12)
    loop(p + F * 0.006, X * 0.076, Z * 0.079, 0.007, w, gold, 28)
    loop(p + F * 0.011, X * 0.066, Z * 0.069, 0.004, w, cork, 26)
    for j in range(16):
        a = tau * j / 16
        stud(p + V((0.073 * sin(a), -0.011, 0.076 * cos(a))), 0.0049, w, rim)

    def eye(t, v):
        r = sin(pi * t)
        return p + V(
            (0.08 * (t - 0.5), -0.021 - 0.009 * r, 0.006 * (t - 0.5) + 0.021 * r * v)
        )

    grid(16, 7, lambda t, v: (eye(t, 2 * v - 1), w, (t, v)), silver)
    for j in sides:
        line(lambda t: eye(t, j), lambda t: 0.004 * sin(pi * t), w, cork, 15, 5)
        line(
            lambda t: eye(t, j) + Z * 0.011 * j + Y * 0.006,
            lambda t: 0.002 * sin(pi * t),
            w,
            beard,
            15,
            5,
        )
    b = group(f"Eye.{i}")
    c = p + V((0.007 * x, -0.031, 0.004 * z))
    oval(c, X * 0.015, Y * 0.003, Z * 0.015, iris, b, 17, 7)
    oval(c + F * 0.002, X * 0.008, Y * 0.002, Z * 0.008, black, b, 14, 7)
    stud(c + V((-0.004, -0.004, 0.004)), 0.0027, b, glint)
for d in (X, -X, Z):
    c = glass + d * 0.163
    loop(c, X * 0.021, Z * 0.021, 0.006, w, gold, 17)
    stud(c, 0.014, w, cork)
stud(glass + F * 0.017, 0.019, w, lace, 11)
w = group("Hand.1")


def square(x):
    return (1 if x > 0 else -1) * abs(x) ** 0.417


def pillow(t, q):
    a = tau * q
    return cushion + V(
        (
            0.164 * square(cos(a)) * sin(pi * t),
            0.161 * square(sin(a)) * sin(pi * t),
            -0.056 * cos(pi * t),
        )
    )


grid(18, 39, lambda t, q: (pillow(t, q), w, (q, t)), silk)
line(lambda q: pillow(0.5, q), 0.005, w, gold, 43)
for i in range(4):
    x, z = 2 * (i % 2) - 1, 2 * (i // 2) - 1
    p = cushion + V((0.049 * x, 0.049 * z, 0.046))
    b = group(f"Band.{i}")
    for j in range(3):
        ring(
            p + Z * (0.003 + 0.006 * j),
            Z,
            0.031,
            b,
            light if j == 1 else rim,
            0.004,
            21,
        )
    c = cushion + V((0.139 * x, 0.137 * z, 0))
    b = group(f"Tassel.{i}")
    stud(c, 0.014, b, gold)
    for j in range(7):
        a = j * tau / 7
        line(
            lambda t: c
            - Z * 0.086 * t
            + V((0.017 * sin(a), 0.017 * cos(a), 0.006 * cos(9 * j))) * t,
            0.005,
            b,
            cloth,
            6,
            4,
        )
mesh.finish("Fourfold Vow")


def pose(name, t, p, key, beat):
    def vows(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    judge = vows(2, 13, 17, 26)
    turn = vows(9, 22, 26, 37)
    lift = vows(19, 33, 37, 46)
    send = vows(34, 46, 52, 67)
    fly = vows(38, 48, 48, 63)
    restore = vows(52, 66, 72, 87)
    hit = beat("Hit", 0.017, 0.146, 0.224, 0.474)
    veil = beat("Hit", 0.136, 0.417, 0.617, 0.953)
    choose = beat("Victory", 0.017, 0.157, 0.271, 0.439)
    reflect = beat("Victory", 0.211, 0.429, 0.546, 0.723)
    keep = beat("Victory", 0.481, 0.723, 0.837, 0.986)
    sink = beat("Yield", 0.017, 0.412)
    mourn = beat("Yield", 0.313, 0.931)
    off = V(
        (
            0.014 * sin(p)
            + 0.06 * walk * cos(p)
            - 0.087 * judge
            + 0.094 * turn
            - 0.114 * lift
            + 0.174 * send
            - 0.081 * restore
            - 0.167 * hit
            + 0.114 * veil
            + 0.081 * choose
            - 0.106 * reflect
            + 0.087 * keep
            + 0.137 * sink
            - 0.116 * mourn,
            0.014 * cos(p)
            - 0.031 * walk
            - 0.039 * judge
            - 0.061 * turn
            + 0.089 * lift
            - 0.141 * send
            + 0.071 * restore
            + 0.136 * hit
            - 0.137 * veil
            - 0.073 * choose
            + 0.093 * reflect
            - 0.091 * keep
            + 0.083 * sink
            - 0.136 * mourn,
            -0.033
            + 0.017 * sin(p)
            - 0.057 * walk
            - 0.031 * walk * cos(2 * p)
            - 0.061 * judge
            - 0.076 * turn
            + 0.011 * lift
            - 0.107 * send
            - 0.069 * restore
            - 0.079 * hit
            - 0.161 * veil
            - 0.054 * choose
            + 0.011 * reflect
            - 0.139 * keep
            - 0.143 * sink
            - 0.169 * mourn,
        )
    )
    key("Root", Q(), off)
    sway = (
        0.077 * cos(p)
        + 0.16 * walk * cos(p)
        - 0.196 * judge
        + 0.136 * turn
        - 0.223 * lift
        + 0.247 * send
        - 0.137 * restore
        - 0.251 * hit
        + 0.21 * veil
        + 0.176 * choose
        - 0.183 * reflect
        + 0.17 * keep
        + 0.196 * sink
        - 0.161 * mourn
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.169 * cos(phase) * F + 0.147 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + 0.157 * X * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Train",
        Q(Y, 0.11 * sway)
        @ Q(
            X,
            0.019 * cos(p)
            + 0.047 * walk
            + 0.029 * turn
            - 0.039 * lift
            + 0.047 * send
            - 0.04 * hit
            + 0.023 * veil
            - 0.034 * reflect
            + 0.047 * mourn,
        ),
        Z * (-0.963 * off.z + 0.073 * walk + 0.061 * mourn),
    )
    bend = Q(
        Z,
        0.043
        + 0.094 * sin(p)
        - 0.143 * walk * cos(p)
        - 0.341 * judge
        + 0.193 * turn
        - 0.369 * lift
        + 0.49 * send
        - 0.197 * restore
        + 0.416 * hit
        - 0.314 * veil
        + 0.276 * choose
        - 0.316 * reflect
        + 0.229 * keep
        - 0.21 * mourn,
    ) @ Q(
        X,
        0.024
        + 0.021 * cos(p)
        + 0.081 * walk
        + 0.116 * judge
        + 0.139 * turn
        - 0.146 * lift
        + 0.211 * send
        - 0.107 * restore
        - 0.216 * hit
        + 0.286 * veil
        + 0.134 * choose
        - 0.17 * reflect
        + 0.214 * keep
        + 0.097 * sink
        + 0.266 * mourn,
    )
    key("Chest", bend)
    glance = (
        Q(
            Z,
            0.096
            + 0.177 * sin(p)
            + 0.143 * walk * cos(p)
            - 0.18 * judge
            + 0.271 * turn
            + 0.169 * lift
            - 0.473 * send
            + 0.273 * restore
            - 0.364 * hit
            + 0.147 * veil
            + 0.214 * choose
            - 0.179 * reflect
            + 0.176 * keep
            - 0.147 * mourn,
        )
        @ Q(
            X,
            -0.071
            + 0.036 * cos(p)
            - 0.061 * walk
            + 0.129 * judge
            + 0.184 * turn
            - 0.201 * lift
            - 0.143 * send
            + 0.196 * restore
            + 0.131 * hit
            + 0.197 * veil
            + 0.164 * choose
            - 0.129 * reflect
            + 0.179 * keep
            + 0.14 * sink
            + 0.159 * mourn,
        )
        @ Q(Y, 0.347 * sway)
    )
    key("Head", glance)
    for s, (a, k, h) in arms.items():
        key(
            f"Veil.{s}",
            glance.inverted()
            @ Q(Y, -0.246 * s + 0.169 * sway)
            @ Q(
                X,
                -0.28
                + 0.096 * sin(p + s)
                + 0.071 * walk
                - 0.119 * judge
                - 0.136 * turn
                + 0.071 * lift
                - 0.163 * send
                + 0.119 * hit
                - 0.126 * veil
                - 0.097 * choose
                + 0.116 * reflect
                - 0.117 * keep
                - 0.213 * mourn,
            ),
        )
        key(
            f"Fringe.{s}",
            Q(Y, 0.066 * cos(2 * p + s) + 0.37 * sway)
            @ Q(
                X,
                0.086 * sin(p + s)
                + 0.147 * walk
                - 0.117 * turn
                + 0.196 * send
                - 0.189 * hit
                + 0.147 * veil
                - 0.164 * reflect
                + 0.113 * keep
                + 0.136 * mourn,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    0.029 * sin(p)
                    - 0.069 * walk
                    + 0.157 * judge
                    - 0.079 * turn
                    - 0.091 * lift
                    + 0.147 * send
                    - 0.107 * restore
                    - 0.136 * hit
                    + 0.19 * veil
                    - 0.137 * choose
                    + 0.114 * reflect
                    + 0.123 * keep
                    - 0.103 * sink
                    + 0.071 * mourn,
                    0.073 * walk * cos(p)
                    - 0.143 * judge
                    + 0.147 * turn
                    + 0.131 * lift
                    - 0.251 * send
                    + 0.097 * restore
                    + 0.129 * hit
                    - 0.17 * veil
                    + 0.091 * choose
                    - 0.163 * reflect
                    - 0.157 * keep
                    + 0.121 * sink
                    - 0.126 * mourn,
                    0.021 * cos(p)
                    - 0.117 * walk
                    + 0.097 * judge
                    - 0.189 * turn
                    + 0.314 * lift
                    - 0.121 * send
                    - 0.194 * restore
                    + 0.119 * hit
                    - 0.197 * veil
                    - 0.171 * choose
                    + 0.189 * reflect
                    - 0.093 * keep
                    - 0.159 * sink
                    - 0.199 * mourn,
                )
            )
            q = (
                Q(
                    Z,
                    0.119 * sin(p)
                    + 1.913 * judge
                    + 0.137 * turn
                    - 0.426 * lift
                    + 0.107 * send
                    + 0.637 * restore
                    - 0.516 * hit
                    + 0.497 * veil
                    + 0.234 * choose
                    + 1.136 * reflect
                    + 0.167 * keep
                    - 0.536 * mourn,
                )
                @ Q(
                    X,
                    0.093 * cos(p)
                    + 0.147 * walk
                    - 0.104 * judge
                    + 0.314 * turn
                    - 0.216 * lift
                    + 0.217 * send
                    - 0.196 * hit
                    + 0.297 * veil
                    + 0.131 * choose
                    - 0.119 * reflect
                    + 0.291 * keep
                    + 0.316 * mourn,
                )
                @ Q(
                    Y,
                    -0.163
                    + 0.61 * sway
                    + 0.137 * judge
                    - 0.171 * lift
                    + 0.211 * veil
                    - 0.141 * reflect,
                )
            )
            for i in range(4):
                key(
                    f"Eye.{i}",
                    Q(Z, 0.093 * sin(3 * p + i) + 0.21 * sway),
                    V(
                        (
                            0.007
                            * sin(
                                p
                                + 0.74 * i
                                + 3 * judge
                                + 2 * lift
                                - 4 * send
                                - 2 * hit
                                + 4 * reflect
                                + 1.9 * mourn
                            ),
                            0,
                            0.004 * cos(p + i),
                        )
                    ),
                )
        else:
            target = h + V(
                (
                    0.021 * cos(p)
                    + 0.04 * walk
                    - 0.129 * judge
                    + 0.09 * turn
                    - 0.107 * lift
                    - 0.23 * send
                    + 0.073 * restore
                    + 0.164 * hit
                    - 0.116 * veil
                    - 0.176 * choose
                    + 0.139 * reflect
                    - 0.091 * keep
                    + 0.097 * sink
                    - 0.139 * mourn,
                    -0.083 * walk * cos(p)
                    - 0.097 * judge
                    - 0.189 * turn
                    + 0.117 * lift
                    - 0.171 * send
                    + 0.113 * restore
                    + 0.116 * hit
                    - 0.139 * veil
                    - 0.117 * choose
                    + 0.129 * reflect
                    - 0.123 * keep
                    + 0.09 * sink
                    - 0.099 * mourn,
                    0.021 * sin(p)
                    + 0.056 * walk
                    + 0.133 * judge
                    + 0.226 * turn
                    - 0.101 * lift
                    + 0.147 * send
                    + 0.076 * restore
                    + 0.121 * hit
                    + 0.071 * veil
                    + 0.307 * choose
                    - 0.083 * reflect
                    + 0.091 * keep
                    - 0.116 * sink
                    - 0.069 * mourn,
                )
            )
            q = (
                Q(Z, 0.437 * sway)
                @ Q(
                    X,
                    0.046 * sin(p)
                    + 0.091 * walk
                    + 0.067 * judge
                    - 0.096 * turn
                    - 0.119 * lift
                    + 0.171 * send
                    - 0.146 * hit
                    + 0.147 * veil
                    - 0.071 * choose
                    + 0.084 * reflect
                    + 0.131 * keep
                    + 0.176 * mourn,
                )
                @ Q(Y, 0.276 * sway)
            )
            for i in range(4):
                x, z = 2 * (i % 2) - 1, 2 * (i // 2) - 1
                ring = cushion + V((0.049 * x, 0.049 * z, 0.046))
                mark = V((0.161 * x, -2.204, 1.177 + 0.113 * z))
                key(
                    f"Band.{i}",
                    Q(Z, p + i * 0.711 + sway) @ Q(X, (pi * 0.5 + tau) * fly),
                    (q.inverted() @ (mark - off - target) - (ring - h)) * fly,
                )
                key(
                    f"Tassel.{i}",
                    Q(Y, -0.217 * x + 0.811 * sway)
                    @ Q(
                        X,
                        0.177 * sin(2 * p + i)
                        + 0.137 * walk
                        + 0.139 * judge
                        + 0.176 * lift
                        - 0.197 * send
                        + 0.137 * hit
                        - 0.314 * veil
                        + 0.217 * reflect
                        + 0.173 * mourn,
                    ),
                )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.636 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)
        key(
            f"Sleeve.{s}",
            top.inverted()
            @ Q(Y, -0.171 * s + 0.349 * sway)
            @ Q(
                X,
                0.134 * cos(p + s)
                + 0.195 * walk
                - 0.131 * judge
                + 0.216 * lift
                - 0.176 * send
                + 0.191 * hit
                - 0.136 * veil
                + 0.143 * reflect
                + 0.197 * mourn,
            ),
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
