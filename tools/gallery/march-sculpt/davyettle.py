"""Davy Ettle. Whisper Orchard.
Blender 4.3.2 -- davyettle.py -- davy_ettle/model.glb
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
rng = random.Random(7417)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Davy Ettle", bpy.data.armatures.new("Half a word")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.078, 1.709))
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
    k = V((0.171 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.213 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.224 * s, 0.011, 1.509))
    k = V((0.389 * s, -0.107, 1.179))
    h = V((-0.417, -0.497, 1.307)) if s < 0 else V((0.097, -0.319, 1.569))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    p = V((0.171 * s, -0.179, 0.521))
    joint(f"Garter.{s}", p, p - Z * 0.161, f"Shin.{s}")
    p = head + X * s * 0.124 + Z * 0.151
    joint(f"Ivy.{s}", p, p - Z * 0.157, "Head")
p = head + Y * 0.117 + Z * 0.171
joint("Cap", p, p + Y * 0.273 - Z * 0.213, "Head")
p = arms[1][2] + V((-0.041, -0.011, 0.029))
joint("Hush", p, p + Z * 0.167, "Hand.1")
bag = V((0.161, -0.256, 1.111))
joint("Net", bag, bag - Z * 0.319, "Root")
joint("Hem", V((0, 0.196, 1.167)), V((0, 0.196, 0.826)), "Root")
fruit = arms[-1][2] + F * 0.084 + Z * 0.162
joint("Bite", fruit - Z * 0.014, fruit + F * 0.084 - Z * 0.017, "Hand.-1")
joint("Leaf", fruit + Z * 0.211, fruit + Z * 0.21 - X * 0.139, "Hand.-1")
joint("Retort", fruit + F * 0.096 + Z * 0.034, fruit + F * 0.181 + Z * 0.034, "Hand.-1")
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
            if label == "Orchard tan":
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
    "Orchard tan", (0.377, 0.146, 0.058), 0.022, 0.613, cloth="linen"
)
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Hazel", (0.136, 0.096, 0.026), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Walnut", (0.059, 0.024, 0.006), 0.037, 0.418)
ash = surface("Coal", (0.016, 0.008, 0.002))
beard = surface("Dry hair", (0.156, 0.063, 0.011), 0.086, 0.531)
gold = surface("Spool rim", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Leaf mould", (0.079, 0.091, 0.013), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.392, 0.231, 0.119), 0.088, 0.623, cloth="linen")
silk = surface("Pulp", (0.729, 0.541, 0.308), 0.092, 0.608, cloth="linen")
blue = surface("Tobacco", (0.169, 0.057, 0.008), 0.079, 0.663, cloth="linen")
smoke = surface("Cold kiln", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Damson", (0.158, 0.013, 0.032), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Answer", (0.979, 0.432, 0.041), 0.191, 0.349, 1.744)
pear = surface("Perry", (0.529, 0.346, 0.041), 0.327, 0.495, cloth="iron")
leaf = surface("Ivy", (0.171, 0.161, 0.012), 0.159, 0.539, cloth="linen")
bite = surface("Orchard", (0.813, 0.384, 0.012), 0.499, 0.356, cloth="iron")
ivory = surface("Old teeth", (0.633, 0.491, 0.306), 0.061, 0.43)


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
        (-0.03, 0.057, 0.064, 0.039),
        (-0.003, 0.093, 0.104, 0.023),
        (0.052, 0.109, 0.117, 0.009),
        (0.116, 0.113, 0.134, -0.003),
        (0.19, 0.103, 0.12, -0.009),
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
        - 0.011 * g(a, 0.077, 0.023) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.013 * g(a, 0.037, 0.027) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.027 * g(x, 0, 0.016) * g(z, 0.102, 0.049)
        + 0.031 * g(x - 0.003, 0, 0.021) * g(z, 0.074, 0.018)
        + 0.022 * g(a, 0.026, 0.017) * g(z, 0.068, 0.009)
        - 0.005 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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
flush = surface("Firelight", (0.437, 0.196, 0.104), 0.022, 0.71)
flush.use_nodes = True
tree = flush.node_tree
n = 512
ty, tx = np.mgrid[0:n, 0:n]
z = -0.042 + 0.294 * ty / n
x = np.asarray([breadth(-0.042 + 0.294 * i / n)[0] for i in range(n)])[
    :, None
] * np.sin((tx / n - 0.5) * tau)
a = np.abs(x)
front = np.clip(2 * np.cos((tx / n - 0.5) * tau), 0, 1)
noise = np.random.default_rng(819)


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
pigment[:, :, :3] = np.array([0.642, 0.398, 0.262])[None, None, :] * (
    1 + 0.103 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.447 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.381 + 0.077 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.769, 0.249, 0.128],
)
wash(
    0.393 * np.exp(-((a / 0.023) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.761, 0.242, 0.087],
)
wash(
    (0.413 + 0.187 * grit) * np.clip(37 * (0.043 + 0.291 * a - z), 0, 1),
    [0.217, 0.167, 0.109],
)
pic = bpy.data.images.new("Bramble", width=n, height=n)
pic.pixels.foreach_set(pigment.ravel())
pic.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = pic
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
grid(
    92,
    117,
    lambda t, v: (skull(-0.042 + 0.294 * t, (v - 0.5) * tau), face, (v, t)),
    flush,
)
for s in sides:
    c = skin_at(s * 0.022, 0.063, 0.0008)
    oval(c, X * 0.007, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width + 0.0038 * t + 0.0084 * v * width**0.77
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
        t = 0.512 - 0.142 * s + cos(tau * u) * r * v / 0.046
        y = 0.034 + sin(tau * u) * r * v / 0.0084
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0094, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.19 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.143 - 0.006 * t + s * 0.006 + 0.005 * sin(t * pi) + s * 0.00047,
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
                (0.061 + 0.021 * t) * s,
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
        lambda t: 0.00052 * sin(pi * t),
        face,
        shade,
        16,
        4,
    )
    e = head + X * 0.112 * s + Z * 0.077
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
        lambda t: 0.00041 * sin(pi * t),
        face,
        shade,
        25,
        4,
    )


# Carve the arc of the crooked smile in the same chart as the upper jaw.
def grin(t, v, d=0.0026):
    x = (t - 0.5) * 0.112
    z = 0.021 + 0.023 * (x / 0.056) ** 2 + 0.007 * x / 0.056
    return skin_at(x, z + v * 0.014 * sin(t * pi) ** 0.677, d)


grid(46, 9, lambda t, v: (grin(t, 2 * v - 1), face, (t, v)), crease)
line(
    lambda t: grin(t, 1, 0.0038),
    lambda t: 0.0046 * sin(pi * t) ** 0.613,
    face,
    rose,
    37,
    7,
)
for a, b in ((0, 0.548), (0.601, 1)):
    line(
        lambda t: grin(a + (b - a) * t, -1, 0.0041),
        lambda t: 0.0062 * sin(pi * (a + (b - a) * t)) ** 0.686,
        face,
        rose,
        25,
        8,
    )
arc(
    [grin(0.554, -0.87, 0.004), grin(0.58, -1.26, 0.002), grin(0.613, -1.84, 0.001)],
    0.00167,
    face,
    shade,
    11,
    5,
)
line(
    lambda t: grin(0.603 + 0.064 * t, -0.919 - 0.877 * t, 0.004),
    0.00114,
    face,
    cloth,
    14,
    5,
)
for j in (-4, -3, -2, -1, 1, 2, 3, 4):
    t = 0.5 + 0.094 * j
    p = grin(t, 0.339, 0.004)
    oval(p, X * 0.0052, F * 0.0041, Z * (0.0087 * sin(t * pi)), ivory, face, 12, 7)
for i in range(5):
    p = grin(0.271 + 0.104 * i, -0.796, 0.004)
    oval(p, X * 0.005, Y * 0.003, Z * 0.0038, ivory, face, 11, 6)
for i in range(126):
    x = rand(-0.051, 0.051)
    p = skin_at(x, rand(-0.029, -0.002), 0.00036)
    line(
        lambda t: p + F * 0.002 * t + X * 0.001 * t - Z * 0.004 * t,
        0.00062,
        face,
        ash,
        4,
        4,
    )
for s in sides:
    for i in range(4):
        line(
            lambda t: skin_at(
                s * (0.057 + 0.028 * t), 0.049 + 0.016 * t - 0.008 * i, 0.00047
            ),
            lambda t: 0.00061 * sin(t * pi),
            face,
            shade,
            11,
            4,
        )
    for i in range(63):
        p = skin_at(s * rand(0.054, 0.078), rand(0.027, 0.079), 0.0003)
        stud(p, rand(0.00046, 0.0012), face, shade, 5)
    for i in range(119):
        a = s * rand(0.792, 1.571)
        z = rand(-0.001, 0.133)
        p = skull(z, a)
        arc(
            [
                p,
                p + X * s * 0.006,
                p + X * s * 0.007 + Y * rand(0.002, 0.009) - Z * rand(0.004, 0.022),
            ],
            lambda t: 0.0012 * (1 - t),
            face,
            rng.choice([silver, ash, beard]),
            5,
            4,
        )


# Ivy's lateral lobes project at the sides of the heart-shaped blade.
def blade(p, u, v, w):
    n = u.cross(v).normalized()

    def at(t, q):
        return (
            p
            + u * t
            + v * q * 0.39 * (0.857 + 0.179 * sin(t * 17)) * sin(pi * t) ** 0.61
            + n * (0.013 * sin(6 * t) + 0.006 * abs(q))
        )

    grid(14, 8, lambda t, q: (at(t, 2 * q - 1), w, (q, t)), leaf)
    line(lambda t: at(t, 0), 0.0023, w, gold, 14, 4)
    for j in range(3):
        for d in sides:
            line(
                lambda t: at(0.073 + 0.177 * j + 0.287 * t, d * t),
                0.0011,
                w,
                pear,
                8,
                4,
            )


oval(head + Y * 0.043 + Z * 0.13, X * 0.133, Y * 0.118, Z * 0.153, ash, face, 29, 16)
for i in range(67):
    a = tau * i / 67
    length = 0.051 + 0.164 * (1 - cos(a)) * 0.5
    n = V((sin(a), -cos(a), 0))
    u = Z.cross(n)

    def curl(t):
        return (
            head
            + n * (0.073 + 0.061 * t**0.447 + 0.016 * sin(14 * t + i))
            + u * 0.017 * cos(14 * t + i)
            + Z * (0.251 - t * length + 0.014 * sin(11 * t + i))
        )

    line(
        curl,
        lambda t: 0.012 * (1 - t**2) + 0.0006,
        face,
        rng.choice([silver, ash]),
        26,
        7,
    )
    line(
        lambda t: curl(t) + n * 0.009 * (1 - t),
        lambda t: 0.0026 * (1 - t),
        face,
        beard,
        25,
        4,
    )


def hood(t, q):
    a = q * tau
    r = 0.161 * (1 - t * 0.961) + 0.041 * sin(pi * t) + 0.009 * sin(14 * a + 6 * t)
    return head + V(
        (
            r * sin(a) - 0.092 * t,
            0.087 + 0.376 * t + r * 0.569 * cos(a),
            0.179 - 0.306 * t**2 + r * 0.694 * cos(a) + 0.027 * sin(8 * t),
        )
    )


def cap(t):
    return mix("Head", "Cap", ease((t - 0.086) / 0.573))


grid(29, 47, lambda t, q: (hood(t, q), cap(t), (q, t)), wool)
line(lambda q: hood(0.016, q), 0.011, face, leaf, 45)
for s in sides:
    w = group(f"Ivy.{s}")

    def twine(t):
        return head + V(
            (
                s * (0.087 + 0.061 * t),
                -0.071 + 0.099 * t + 0.019 * sin(t * 8),
                0.227 - 0.226 * t,
            )
        )

    line(twine, 0.005, w, wood)
    for i in range(6):
        p = twine(i / 6)
        blade(
            p,
            X * s * (0.059 * cos(i * 7) + 0.017) + Y * 0.017 - Z * 0.073,
            X * 0.081 + F * 0.043,
            w,
        )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.017 - 0.059 * t, 1.435 + 0.331 * t)),
    lambda t: 0.104 - 0.028 * t + 0.009 * cos(8 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.263) / 0.577)),
    skin,
    26,
    21,
)


def figure(t, q):
    z, x, y = profile(
        [
            (0.938, 0.239, 0.164),
            (1.063, 0.192, 0.147),
            (1.179, 0.196, 0.158),
            (1.318, 0.229, 0.16),
            (1.463, 0.254, 0.186),
            (1.529, 0.225, 0.132),
            (1.586, 0.079, 0.096),
        ],
        t,
    )
    a = tau * q
    p = x * sin(a)
    d = 0.024 * g(t, 0.634, 0.081) * g(abs(p), 0.119, 0.084) + 0.007 * g(
        t, 0.371, 0.147
    ) * g(abs(p), 0.051, 0.047)
    return V((p, -(y + d) * cos(a), z))


def wear(t):
    return mix("Root", "Chest", ease((t - 0.137) / 0.461))


grid(43, 54, lambda t, q: (figure(t, q), wear(t), (q, t)), skin)
for i in range(133):
    t = rand(0.513, 0.836)
    q = rand(-0.044, 0.044)
    p = figure(t, q)
    arc(
        [
            p,
            p + F * 0.006,
            p + X * rand(-0.008, 0.008) + F * 0.007 - Z * rand(0.009, 0.024),
        ],
        0.0008,
        wear(t),
        silver,
        6,
        4,
    )


def vest(t, q):
    a = 0.117 + 0.766 * q
    p = figure(t, a)
    r = (
        0.033
        + 0.009 * sin(31 * q + 9 * t)
        + 0.007 * cos(73 * q)
        + 0.132 * max(0, 1 - 3.7 * t)
    )
    return p + V(
        (
            r * sin(a * tau),
            -r * cos(a * tau),
            -0.154 * max(0, 1 - 4 * t) + 0.01 * sin(5 * t + 23 * q),
        )
    )


def vestmat(t):
    if t < 0.25:
        return mix("Hem", "Root", ease((t - 0.026) / 0.163))
    return wear(t)


grid(37, 62, lambda t, q: (vest(t, q), vestmat(t), (q, t)), blue)
for q in (0, 0.999):
    line(lambda t: vest(t, q), 0.009, vestmat, leather, 41)
    for i in range(14):
        stud(vest(i / 14, q), 0.006, vestmat(i / 14), gold)
for i in range(5):

    def sash(t):
        a = (t - 0.5) * 0.312 * tau
        r = 1 - 0.249 * ease((abs(t - 0.5) - 0.344) / 0.156)
        return V(
            (
                r * 0.244 * sin(a),
                -r * 0.206 * cos(a),
                0.979 + 0.021 * i + 0.011 * cos(4 * a + i),
            )
        )

    line(sash, 0.018, hip, wood, 27, 7)
for i in range(4):

    def rope(t):
        return path(
            [
                V((-0.203, 0.153, 1.171)),
                V((-0.211, 0.144, 1.457)),
                V((-0.196, 0.029, 1.591)),
                V((-0.161, -0.178, 1.469)),
                V((-0.041, -0.214, 1.282)),
                bag,
            ],
            t,
        ) + V((0.018 * cos(i * 1.57 + 37 * t), 0.018 * sin(i * 1.57 + 37 * t), 0))

    line(
        rope,
        0.011,
        lambda t: mix("Chest", "Root", ease((t - 0.619) / 0.329)),
        cloth if i != 3 else leather,
        67,
        6,
    )
for i in range(7):
    blade(
        rope(0.443 + 0.041 * i),
        X * rand(-0.081, 0.073) - Z * 0.083 + F * 0.041,
        X * 0.106,
        body,
    )


def pearshape(c, r, t, q):
    z, x = profile(
        [
            (-0.996, 0.016),
            (-0.904, 0.536),
            (-0.65, 0.829),
            (-0.229, 0.918),
            (0.248, 0.836),
            (0.634, 0.586),
            (1.063, 0.427),
            (1.324, 0.273),
            (1.361, 0.024),
        ],
        t,
    )
    a = q * tau
    return c + r * V((x * sin(a) + 0.093 * t, -x * cos(a), z + 0.019 * sin(9 * a)))


w = group("Net")
c = bag + V((0.044, -0.091, -0.144))
for j in range(2):
    for i in range(3):
        p = c + V(
            (
                (i - 1) * 0.128,
                0.009 * cos(i * 6 + j),
                0.153 * j - 0.079 + 0.008 * cos(8 * i),
            )
        )
        grid(19, 18, lambda t, q: (pearshape(p, 0.073, t, q), w, (q, t)), pear)
        arc([p + Z * 0.087, p + Z * 0.104, p + Z * 0.113 + X * 0.016], 0.005, w, wood)
        for m in range(11):
            stud(
                pearshape(p, 0.073, rand(0.23, 0.69), rand(-0.206, 0.206)),
                0.0029,
                w,
                wood,
                5,
            )
for s in sides:
    for i in range(8):

        def net(t):
            a = tau * (i / 8 + s * 0.341 * t)
            return c + V(
                (
                    0.224 * sin(a) * sin(pi * t) ** 0.191,
                    0.114 * cos(a) * sin(pi * t) ** 0.203,
                    -0.189 + 0.393 * t,
                )
            )

        line(net, 0.009, w, cloth, 26, 6)
        for j in range(5):
            stud(net(0.181 * j + 0.112), 0.011, w, cloth)
for i in range(5):
    blade(
        c + Z * 0.193,
        X * rand(-0.161, 0.151) + F * 0.077 + Z * rand(-0.093, 0.072),
        X * 0.137,
        w,
    )
arc([bag, c + Z * 0.204, bag + X * 0.083], 0.019, w, cloth)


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
    w = group(f"Thigh.{s}")
    u, v = axes(k - a)

    def breech(t, q):
        a0 = q * tau
        r = (
            0.109
            + 0.047 * sin(pi * t)
            + 0.014 * sin(19 * a0 + 7 * t)
            + 0.009 * cos(11 * a0 + 17 * t)
        )
        return a.lerp(k, -0.079 + 1.077 * t) + r * (u * cos(a0) + v * sin(a0))

    for j in range(16):
        grid(
            24,
            6,
            lambda t, q: (breech(t, (j + q) / 16), w, (t, q)),
            wool if j % 2 else red,
        )
    mid = max(range(64), key=lambda j: -breech(0.491, j / 64).y) / 64
    grid(
        9,
        9,
        lambda t, q: (
            breech(0.416 + 0.237 * t, mid + 0.109 * (q - 0.5)) + F * 0.009,
            w,
            (t, q),
        ),
        cloth,
    )
    for i in range(6):
        line(
            lambda q: breech(0.416 + 0.241 * i / 6, mid - 0.053 + 0.024 * (q - 0.5))
            + F * 0.014,
            0.003,
            w,
            leather,
            4,
            4,
        )
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.091, 0.074, w, leather)
    for i in range(7):
        ring(
            k.lerp(h, 0.116 + 0.091 * i),
            h - k + 0.137 * X * s * sin(i),
            0.094 - 0.002 * i,
            w,
            cloth,
            0.018,
            19,
        )
    for i in range(3):
        ring(k - Z * 0.016 * i, h - k, 0.117, w, cloth, 0.014, 23)
    w = group(f"Garter.{s}")
    p = V((0.171 * s, -0.179, 0.521))
    for i in range(3):
        c = p + X * 0.027 * (i - 1)
        line(
            lambda t: c + Y * 0.017 * sin(9 * t) - Z * t * (0.163 + 0.031 * cos(i * 9)),
            0.011,
            w,
            cloth,
            17,
            5,
        )
    stud(p, 0.037, w, cloth)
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

    grid(26, 23, lambda t, v: (boot(t, v), w, (v, t)), soot)
    for j in range(2):
        line(lambda v: boot(0.576 + j * 0.031, 0.5 * v), 0.005, w, leather, 16)
    for i in (0, 0.5):
        line(lambda t: boot(0.149 + 0.702 * t, i), 0.0037, w, wood, 23)

    def sole(v):
        return (
            h
            + ahead * (0.091 + 0.179 * cos(v * tau))
            + right * 0.082 * sin(v * tau)
            - Z * 0.159
        )

    grid(5, 31, lambda t, v: (sole(v) + Z * 0.022 * t, w, (v, t)), wood)
    oval(
        h + ahead * 0.091 - Z * 0.15,
        ahead * 0.179,
        right * 0.082,
        Z * 0.015,
        soot,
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

    def muscle(a, b, r, w):
        u, v = axes(b - a)

        def at(t, q):
            z = r * (
                1 - 0.376 * t + 0.294 * sin(4 * t) ** 2 + 0.121 * sin(7 * q + 11 * t)
            )
            return a.lerp(b, t) + z * (u * cos(q * tau) + v * sin(q * tau))

        grid(31, 27, lambda t, q: (at(t, q), w, (q, t)), skin)
        oval(a, X * r * 1.087, Y * r * 1.091, Z * r * 1.13, skin, w, 25, 16)
        for j in range(58):
            x = rand(0.147, 0.813)
            y = rand(0, 1)
            line(
                lambda t: at(x + t * 0.031, y - 0.009 * t) + Z * 0.0013,
                0.00087,
                w,
                silver,
                5,
                4,
            )

    muscle(a, k, 0.079, w)
    oval(
        a.lerp(k, 0.221),
        X * 0.089,
        Y * 0.097,
        Z * 0.106,
        skin,
        mix("Chest", f"Arm.{s}", 0.714),
        21,
        13,
    )
    w = group(f"Forearm.{s}")
    muscle(k, h, 0.068, w)
    ring(h, h - k, 0.049, w, leather, 0.007, 19)
    w = group(f"Hand.{s}")
    if s < 0:
        oval(h + F * 0.047, X * 0.077, Y * 0.101, Z * 0.049, skin, w, 21, 13)
        for j in range(4):
            p = h + F * 0.086 + X * (0.031 * j - 0.048)
            end = (
                p
                + F * (0.09 + 0.024 * sin(j))
                - X * 0.024
                + Z * (0.097 + 0.016 * sin(j))
            )
            arc(
                [p, p + F * 0.074, p + F * 0.112 + Z * 0.046, end],
                lambda t: 0.016 - 0.005 * t,
                w,
                skin,
                17,
                8,
            )
            oval(end, X * 0.013, Y * 0.014, Z * 0.014, skin, w, 11, 6)
            oval(end + F * 0.013, X * 0.009, Y * 0.002, Z * 0.011, cloth, w, 9, 5)
        arc(
            [
                h + X * 0.028,
                h + X * 0.089 + F * 0.044 + Z * 0.029,
                h + X * 0.114 + F * 0.079 + Z * 0.097,
            ],
            0.019,
            w,
            skin,
        )
    else:
        oval(h, X * 0.074, Y * 0.046, Z * 0.063, skin, w, 21, 13)
        for j in range(3):
            c = h + X * (j * 0.032 - 0.009)
            arc(
                [
                    c + F * 0.031,
                    c + Z * 0.071 + F * 0.041,
                    c + Z * 0.089 + Y * 0.017,
                    c + Z * 0.039 + Y * 0.049,
                ],
                lambda t: 0.016 - 0.004 * t,
                w,
                skin,
                17,
                7,
            )
            oval(
                c + Z * 0.072 + F * 0.04, X * 0.014, Y * 0.011, Z * 0.019, skin, w, 9, 7
            )
        arc(
            [
                h - X * 0.067,
                h - X * 0.069 + Y * 0.041 + Z * 0.043,
                h + X * 0.021 + Y * 0.061 + Z * 0.067,
            ],
            0.019,
            w,
            skin,
        )
        p = h + V((-0.041, -0.011, 0.029))
        w = group("Hush")
        arc(
            [
                p,
                p + Z * 0.054,
                p + Z * 0.091 + Y * 0.017,
                p + Z * 0.153 + Y * 0.031 - X * 0.013,
            ],
            lambda t: 0.016 - 0.004 * t,
            w,
            skin,
            19,
            9,
        )
        oval(
            p + Z * 0.153 + Y * 0.031 - X * 0.013,
            X * 0.014,
            Y * 0.014,
            Z * 0.018,
            skin,
            w,
            12,
            7,
        )
        oval(
            p + Z * 0.151 + Y * 0.018 - X * 0.013,
            X * 0.01,
            Y * 0.002,
            Z * 0.013,
            cloth,
            w,
            11,
            6,
        )
# The bite is an actual opening. Its bottom half rides the jaw bone.
w = group("Hand.-1")
jaw = group("Bite")


def eaten(t, q):
    p = pearshape(fruit, 0.131, t, q)
    return p


def lipedge(q):
    return 0.167 + 0.039 * cos(4 * q) + 0.013 * sin(11 * q)


grid(
    31,
    37,
    lambda t, q: (eaten(t, lipedge(t) + q * (1 - 2 * lipedge(t))), w, (q, t)),
    bite,
)
for j in (0, 1):

    def section(t, q):
        v = 0.349 * t if not j else 0.594 + 0.406 * t
        return eaten(v, (q * 2 - 1) * lipedge(v))

    grid(17, 31, lambda t, q: (section(t, q), jaw if not j else w, (q, t)), bite)
    grid(
        7,
        28,
        lambda t, q: (
            section(1 - j, q).lerp(fruit + Z * (0.073 * j - 0.014), t),
            jaw if not j else w,
            (q, t),
        ),
        silk,
        j == 0,
    )
    line(lambda q: section(1 - j, q), 0.006, jaw if not j else w, silk, 34, 6)
    for i in range(8):
        u = (i + 0.5) / 8
        p = section(1 - j, u) + Z * (0.017 - 0.036 * j) + Y * 0.014
        oval(p, X * 0.014, F * 0.016, Z * 0.023, ivory, jaw if not j else w, 12, 8)
oval(fruit + Z * 0.027, X * 0.104, F * 0.063, Z * 0.091, crease, w, 23, 13)
arc(
    [fruit + Z * 0.14, fruit + Z * 0.209, fruit + Z * 0.217 - X * 0.047], 0.009, w, wood
)
blade(fruit + Z * 0.211, -X * 0.137 - Z * 0.049, Z * 0.15, group("Leaf"))
w = group("Retort")
c = fruit + F * 0.096 + Z * 0.034
for i in range(3):
    loop(c, X * (0.012 + i * 0.011), Z * (0.006 + i * 0.007), 0.0028, w, light, 19, 5)
mesh.finish("Whisper Orchard")


def pose(name, t, p, key, beat):
    def whisper(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    gait = float(name == "Move")
    lift = whisper(2, 12, 17, 28)
    chew = whisper(10, 21, 27, 37)
    toss = whisper(23, 34, 38, 46)
    offer = whisper(34, 46, 51, 65)
    spit = whisper(37, 48, 48, 64)
    cover = whisper(52, 66, 72, 88)
    hit = beat("Hit", 0.009, 0.117, 0.243, 0.513)
    flinch = beat("Hit", 0.121, 0.447, 0.631, 0.967)
    tease = beat("Victory", 0.017, 0.194, 0.261, 0.417)
    taste = beat("Victory", 0.193, 0.431, 0.571, 0.743)
    smile = beat("Victory", 0.483, 0.739, 0.837, 0.982)
    drop = beat("Yield", 0.014, 0.436)
    hide = beat("Yield", 0.32, 0.967)
    off = V(
        (
            0.029 * cos(p)
            + 0.064 * gait * sin(p)
            - 0.081 * lift
            - 0.063 * chew
            + 0.096 * toss
            + 0.114 * offer
            - 0.121 * cover
            + 0.131 * hit
            - 0.091 * flinch
            - 0.073 * tease
            + 0.081 * taste
            + 0.069 * smile
            - 0.113 * drop
            + 0.027 * hide,
            0.026 * sin(p)
            - 0.049 * gait
            - 0.031 * lift
            - 0.074 * chew
            + 0.079 * toss
            - 0.167 * offer
            + 0.069 * cover
            + 0.121 * hit
            - 0.094 * flinch
            - 0.098 * tease
            + 0.048 * taste
            + 0.071 * smile
            + 0.109 * drop
            - 0.151 * hide,
            -0.034
            + 0.019 * sin(p)
            - 0.061 * gait
            - 0.041 * gait * cos(2 * p)
            - 0.037 * lift
            - 0.041 * chew
            + 0.012 * toss
            - 0.114 * offer
            - 0.073 * cover
            - 0.084 * hit
            - 0.116 * flinch
            - 0.061 * tease
            + 0.019 * taste
            - 0.021 * smile
            - 0.159 * drop
            - 0.157 * hide,
        )
    )
    key("Root", Q(), off)
    sway = (
        0.067 * sin(p)
        + 0.193 * gait * cos(p)
        - 0.123 * lift
        - 0.163 * chew
        + 0.212 * toss
        + 0.253 * offer
        - 0.19 * cover
        + 0.256 * hit
        - 0.269 * flinch
        - 0.197 * tease
        + 0.163 * taste
        + 0.177 * smile
        - 0.174 * drop
        + 0.136 * hide
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + gait * (0.237 * F * cos(phase) + 0.187 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.234 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Garter.{s}",
            Q(Y, 0.112 * sin(2 * p + s) + 0.839 * sway)
            @ Q(
                X,
                -0.124
                + 0.081 * cos(p + s)
                - 0.169 * gait
                - 0.149 * offer
                - 0.176 * flinch
                - 0.211 * hide,
            ),
        )
    key(
        "Hem",
        Q(Y, 0.266 * sway)
        @ Q(
            X,
            0.089 * sin(p)
            + 0.164 * gait
            - 0.121 * chew
            + 0.196 * offer
            + 0.123 * flinch
            - 0.174 * smile
            + 0.137 * hide,
        ),
    )
    key(
        "Net",
        Q(Y, -0.092 + 0.548 * sway + 0.114 * tease - 0.113 * taste - 0.189 * hide)
        @ Q(
            X,
            -0.147
            + 0.074 * sin(p)
            - 0.191 * gait
            - 0.14 * chew
            - 0.208 * offer
            - 0.191 * hit
            - 0.196 * flinch
            - 0.13 * tease
            - 0.151 * drop
            - 0.247 * hide,
        ),
    )
    key(
        "Cap",
        Q(
            X,
            0.197
            + 0.164 * sin(p)
            + 0.39 * gait
            + 0.213 * chew
            - 0.161 * toss
            + 0.427 * offer
            - 0.249 * hit
            + 0.21 * flinch
            + 0.196 * tease
            - 0.217 * smile
            + 0.298 * hide,
        )
        @ Q(Y, 0.841 * sway),
    )
    for s in sides:
        key(
            f"Ivy.{s}",
            Q(Y, 0.123 * s * cos(2 * p) + 0.551 * sway)
            @ Q(
                X,
                0.143 * sin(p + s)
                + 0.227 * gait
                - 0.109 * chew
                + 0.213 * offer
                + 0.179 * hit
                + 0.149 * tease
                - 0.19 * smile
                + 0.187 * drop,
            ),
        )
    bend = Q(
        Z,
        0.087
        + 0.113 * cos(p)
        + 0.196 * gait * cos(p)
        - 0.193 * lift
        - 0.337 * chew
        - 0.457 * toss
        + 0.397 * offer
        - 0.19 * cover
        + 0.416 * hit
        - 0.297 * flinch
        - 0.292 * tease
        + 0.177 * taste
        + 0.221 * smile
        - 0.169 * hide,
    ) @ Q(
        X,
        0.061
        + 0.041 * sin(p)
        + 0.146 * gait
        + 0.129 * lift
        + 0.177 * chew
        - 0.203 * toss
        + 0.213 * offer
        - 0.127 * cover
        - 0.274 * hit
        + 0.273 * flinch
        + 0.184 * tease
        - 0.141 * taste
        - 0.227 * smile
        + 0.131 * drop
        + 0.287 * hide,
    )
    key("Chest", bend)
    nod = (
        Q(
            Z,
            -0.231
            + 0.176 * sin(p)
            - 0.171 * gait * cos(p)
            - 0.219 * lift
            + 0.161 * chew
            + 0.439 * toss
            - 0.237 * offer
            + 0.436 * cover
            - 0.323 * hit
            + 0.284 * flinch
            - 0.096 * tease
            - 0.171 * taste
            + 0.367 * smile
            - 0.24 * hide,
        )
        @ Q(
            X,
            -0.116
            + 0.061 * cos(p)
            - 0.129 * gait
            + 0.147 * lift
            - 0.116 * chew
            - 0.134 * toss
            - 0.121 * offer
            + 0.193 * cover
            + 0.241 * hit
            + 0.132 * flinch
            + 0.227 * tease
            - 0.19 * taste
            - 0.176 * smile
            + 0.137 * drop
            + 0.261 * hide,
        )
        @ Q(Y, -0.084 + 0.517 * sway)
    )
    key("Head", nod)
    for s, (a, k, h) in arms.items():
        if s < 0:
            target = h + V(
                (
                    0.023 * sin(p)
                    - 0.039 * gait
                    + 0.066 * lift
                    + 0.204 * chew
                    - 0.137 * toss
                    + 0.361 * offer
                    - 0.086 * cover
                    + 0.179 * hit
                    + 0.183 * flinch
                    - 0.114 * tease
                    + 0.273 * taste
                    + 0.094 * smile
                    - 0.038 * drop
                    + 0.041 * hide,
                    0.107 * gait * cos(p)
                    - 0.087 * lift
                    + 0.143 * chew
                    + 0.287 * toss
                    - 0.193 * offer
                    + 0.161 * cover
                    + 0.064 * hit
                    + 0.113 * flinch
                    - 0.116 * tease
                    + 0.097 * taste
                    + 0.212 * smile
                    + 0.116 * drop
                    - 0.147 * hide,
                    0.037 * cos(p)
                    - 0.146 * gait
                    + 0.124 * lift
                    + 0.076 * chew
                    + 0.206 * toss
                    - 0.174 * offer
                    - 0.261 * cover
                    + 0.221 * hit
                    - 0.143 * flinch
                    + 0.037 * tease
                    + 0.146 * taste
                    + 0.327 * smile
                    - 0.219 * drop
                    - 0.118 * hide,
                )
            )
            q = (
                Q(
                    Z,
                    0.121 * sin(p)
                    + 0.139 * lift
                    + 0.617 * chew
                    - 0.397 * toss
                    + 0.134 * offer
                    + 0.224 * hit
                    - 0.14 * flinch
                    + 0.227 * tease
                    + 0.679 * taste
                    - 0.324 * smile
                    + 0.137 * hide,
                )
                @ Q(
                    X,
                    0.037
                    + 0.093 * cos(p)
                    + 0.207 * gait
                    - 0.094 * lift
                    - 0.377 * chew
                    - 0.196 * toss
                    + 0.296 * offer
                    + 0.326 * cover
                    - 0.274 * hit
                    + 0.136 * flinch
                    + 0.081 * tease
                    - 0.397 * taste
                    - 0.157 * smile
                    + 0.224 * hide,
                )
                @ Q(Y, 0.497 * sway)
            )
            key(
                "Bite",
                Q(
                    X,
                    0.061
                    + 0.051 * sin(6 * p)
                    + 0.116 * gait
                    + 0.163 * lift
                    + 0.187 * chew
                    + 0.246 * toss
                    + 0.371 * offer
                    + 0.167 * cover
                    + 0.169 * hit
                    + 0.117 * flinch
                    + 0.161 * tease
                    + 0.243 * taste
                    + 0.119 * smile
                    + 0.213 * hide,
                ),
            )
            key(
                "Leaf",
                Q(Y, 0.172 * cos(3 * p) + 0.816 * sway)
                @ Q(
                    X,
                    0.214 * sin(p)
                    + 0.337 * gait
                    + 0.149 * chew
                    - 0.291 * toss
                    + 0.286 * offer
                    - 0.236 * hit
                    + 0.13 * tease
                    - 0.217 * taste
                    + 0.283 * hide,
                ),
            )
            key(
                "Retort",
                Q(Y, 0.13 * sin(p) + 0.494 * sway + 2.937 * spit),
                (
                    q.inverted() @ (V((0, -2.239, 1.137)) - target - off)
                    - (fruit + F * 0.096 + Z * 0.034 - h)
                )
                * spit,
            )
        else:
            q = bend @ nod
            target = chest + bend @ (head - chest) + q @ V((0.061, -0.222, -0.146))
            free = min(
                1,
                gait
                + 0.534 * lift
                + chew
                + toss
                + offer
                + 0.646 * cover
                + hit
                + flinch
                + 0.624 * tease
                + taste
                + 0.834 * smile
                + 0.734 * drop
                + hide,
            )
            target = target.lerp(
                h
                + V(
                    (
                        0.287
                        + 0.062 * gait
                        + 0.137 * toss
                        + 0.183 * offer
                        - 0.144 * flinch
                        - 0.061 * taste
                        + 0.143 * smile
                        - 0.173 * hide,
                        -0.137 * gait * cos(p)
                        - 0.083 * chew
                        + 0.116 * toss
                        + 0.189 * offer
                        + 0.138 * hit
                        - 0.174 * flinch
                        + 0.134 * tease
                        - 0.091 * taste
                        - 0.189 * hide,
                        -0.291
                        - 0.147 * gait
                        + 0.189 * chew
                        + 0.28 * toss
                        - 0.157 * offer
                        + 0.326 * hit
                        + 0.193 * flinch
                        - 0.17 * tease
                        + 0.116 * taste
                        + 0.421 * smile
                        - 0.107 * hide,
                    )
                ),
                free,
            )
            q = q.slerp(
                Q(
                    X,
                    0.237
                    + 0.816 * gait
                    + 0.167 * chew
                    - 0.136 * toss
                    + 0.734 * offer
                    - 0.36 * hit
                    + 0.316 * flinch
                    + 0.147 * tease
                    - 0.174 * smile
                    + 0.531 * hide,
                )
                @ Q(Y, 0.846 * sway),
                free,
            )
            key(
                "Hush",
                Q(
                    X,
                    0.091 * sin(2 * p)
                    + 0.461 * gait
                    + 0.271 * lift
                    + 0.963 * chew
                    + 0.254 * toss
                    + 0.741 * offer
                    + 0.31 * cover
                    + 0.426 * hit
                    + 0.89 * flinch
                    + 0.437 * tease
                    + 1.016 * taste
                    + 0.137 * smile
                    + 0.697 * hide,
                ),
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.674 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
