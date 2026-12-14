"""Tella Pave. Count the Coughs.
Blender 4.3.2 -- tellapave.py -- tella_pave/model.glb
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
rng = random.Random(7613)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Tella Pave", bpy.data.armatures.new("Clepsydra"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.906))
chest = V((0, 0.004, 1.131))
head = V((0, -0.056, 1.604))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.103 * s, 0.007, 0.945))
    k = V((0.169 * s, -0.063 + 0.028 * s, 0.529))
    h = V((0.203 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    clock = V((0.173, -0.512, 1.131))
    a = V((0.243 * s, 0.004, 1.449))
    k = V((0.429 * s, -0.119, 1.181))
    h = clock + V((s * 0.167, 0.041, 0.043))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    p = head + V((0.132 * s, -0.023, 0.056))
    joint(f"Pearl.{s}", p, p - Z * 0.063, "Head")
    p = V((0.245 * s, 0.063, 1.504))
    joint(f"Oilskin.{s}", p, p + Y * 0.104 - Z * 0.918, "Chest")
    p = V((0.031 * s, -0.319, 1.033))
    joint(f"Cord.{s}", p, p - Z * 0.307, "Root")
    p = k.lerp(h, 0.824)
    joint(f"Bangle.{s}", p, p + (h - k) * 0.109, f"Forearm.{s}")
joint("Skirt", V((0, 0, 1.023)), V((0, 0, 0.431)), "Root")
p = head + V((-0.142, 0.036, 0.254))
joint("Ribbon", p, p + V((-0.106, 0.041, -0.179)), "Head")
p = V((-0.239, -0.187, 0.933))
joint("Lantern", p, p - Z * 0.261, "Root")
joint("Clock", clock, clock + Z * 0.701, "Root")
dial = clock + V((0, -0.179, 0.061))
joint("Dial", dial, dial + Z * 0.051, "Clock")
joint("Level", clock + Z * 0.231, clock + Z * 0.296, "Clock")
for j in range(3):
    p = clock + V(((j - 1) * 0.153, -0.121, 0.479 + 0.097 * (j % 2)))
    joint(f"Chime.{j}", p, p - Z * 0.073, "Clock")
joint("Drip", clock + Z * 0.342, clock + Z * 0.367, "Clock")
signal = clock + V((0, -0.191, 0.101))
joint("Tally", signal, signal + F * 0.083, "Clock")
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
            if label == "Ochre":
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


skin = mesh.front = surface("Ochre", (0.353, 0.148, 0.054), 0.022, 0.613, cloth="linen")
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Hazel", (0.139, 0.079, 0.023), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Pepper", (0.053, 0.029, 0.021), 0.037, 0.418)
ash = surface("Charcoal", (0.017, 0.008, 0.004))
beard = surface("Grey", (0.345, 0.273, 0.186), 0.086, 0.531)
gold = surface("Spool rim", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Peat", (0.017, 0.057, 0.069), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.392, 0.231, 0.119), 0.088, 0.623, cloth="linen")
silk = surface("Yellow slicker", (0.542, 0.244, 0.013), 0.092, 0.608, cloth="linen")
blue = surface("Ribbon", (0.023, 0.046, 0.107), 0.079, 0.663, cloth="linen")
smoke = surface("Cold kiln", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Dried plum", (0.103, 0.016, 0.024), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Fever", (0.201, 0.849, 0.871), 0.191, 0.349, 1.744)
ivory = surface("Cream", (0.661, 0.521, 0.296), 0.071, 0.614)
lamp = surface("Candle", (0.978, 0.437, 0.096), 0.194, 0.316, 0.767)
azure = surface("Cobalt", (0.007, 0.017, 0.213), 0.312, 0.156)
amber = surface("Amber", (0.689, 0.184, 0.013), 0.429, 0.176)
water = surface("Turquoise", (0.016, 0.319, 0.299), 0.289, 0.143, 0.261)
crystal = surface("Window", (0.237, 0.427, 0.518), 0.116, 0.127)
crystal.use_nodes = True
bs = crystal.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.237, 0.427, 0.518, 1)
bs.inputs["Metallic"].default_value = 0.116
bs.inputs["Roughness"].default_value = 0.127
bs.inputs["Alpha"].default_value = 0.134
crystal.surface_render_method = "DITHERED"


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
        (-0.03, 0.067, 0.069, 0.031),
        (-0.003, 0.104, 0.11, 0.019),
        (0.052, 0.118, 0.126, 0.005),
        (0.116, 0.121, 0.133, -0.002),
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
        + 0.016 * g(a, 0.078, 0.032) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.013 * g(a, 0.037, 0.027) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.018 * g(x, 0, 0.022) * g(z, 0.102, 0.049)
        + 0.022 * g(x + 0.002, 0, 0.023) * g(z, 0.074, 0.017)
        + 0.023 * g(a, 0.026, 0.016) * g(z, 0.068, 0.009)
        - 0.006 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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
pigment[:, :, :3] = np.array([0.627, 0.399, 0.219])[None, None, :] * (
    1 + 0.142 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.447 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.391 + 0.098 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.803, 0.312, 0.176],
)
wash(
    0.337 * np.exp(-((a / 0.023) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.776, 0.296, 0.126],
)
pic = bpy.data.images.new("Amber cheeks", width=n, height=n)
pic.pixels.foreach_set(pigment.ravel())
pic.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = pic
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
for i in range(187):
    x = rand(0.018, 0.084) * rng.choice(sides)
    z = rand(0.065, 0.099)
    r = rand(0.00042, 0.00102)
    p = skin_at(x, z, 0.00018)
    oval(p, X * r, Y * 0.00069, Z * r, rng.choice([rose, silver, shade]), face, 6, 4)
grid(
    92,
    117,
    lambda t, v: (skull(-0.042 + 0.294 * t, (v - 0.5) * tau), face, (v, t)),
    flush,
)
for s in sides:
    c = skin_at(s * 0.022, 0.062, 0.0008)
    oval(c, X * 0.007, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width + 0.0069 * t + 0.0082 * v * width**0.77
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
        t = 0.512 + 0.087 * s + cos(tau * u) * r * v / 0.046
        y = 0.034 + sin(tau * u) * r * v / 0.0082
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0096, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 + 0.043 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.14
            - 0.004 * t
            + 0.011 * sin(pi * t)
            + s * 0.003
            + 0.005 * sin(t * pi)
            + s * 0.00047,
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
                (0.064 + 0.031 * t) * s,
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
        lambda t: 0.00046 * sin(pi * t),
        face,
        shade,
        16,
        4,
    )
    e = head + X * 0.119 * s + Z * 0.077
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
for i in range(3):
    line(
        lambda t: skin_at(
            0.119 * (t - 0.5),
            0.164 + 0.007 * i + 0.0011 * sin(t * 4 * pi) - 0.001 * sin(t * pi),
            0.00019,
        ),
        lambda t: 0.00041 * sin(pi * t),
        face,
        shade,
        25,
        4,
    )


def smile(t, v, d=0.0031):
    x = (t - 0.5) * 0.104
    return skin_at(
        x,
        0.021
        + 0.016 * (x / 0.052) ** 2
        - 0.0043 * x / 0.052
        + v * 0.0146 * sin(pi * t) ** 0.769,
        d,
    )


grid(36, 12, lambda t, v: (smile(t, 2 * v - 1), face, (t, v)), crease)
for h in sides:
    line(
        lambda t: smile(t, h, 0.004),
        lambda t: 0.0066 * sin(pi * t) ** 0.561,
        face,
        rose,
        27,
        8,
    )
for i in range(4):
    for s in sides:
        t = 0.5 + s * (0.088 + i * 0.092)
        p = smile(t, 0.433, 0.0046)

        def tooth(u, v):
            def curve(a):
                return (1 if a >= 0 else -1) * abs(a) ** 0.619

            x = curve(cos(v * tau)) * sin(pi * u) ** 0.61
            y = curve(sin(v * tau)) * sin(pi * u) ** 0.61
            return (
                p
                + X * x * 0.00491
                + F * (0.0037 * y - 0.003 * x * s * i * 0.23)
                + Z * curve(cos(pi * u)) * (0.0083 * sin(pi * t))
            )

        grid(11, 16, lambda u, v: (tooth(u, v), face, (u, v)), ivory)
line(
    lambda t: smile(0.249 + 0.463 * t, -0.714, 0.005),
    lambda t: 0.0036 * sin(t * pi),
    face,
    rose,
)
for s in sides:
    for i in range(2):
        line(
            lambda t: skin_at(
                (0.053 + 0.017 * t + 0.005 * sin(pi * t)) * s,
                0.044 - 0.031 * t + 0.006 * i,
                0.00031,
            ),
            lambda t: 0.00051 * sin(pi * t),
            face,
            shade,
            17,
            4,
        )
    p = head + V((0.132 * s, -0.023, 0.056))
    loop(p - Z * 0.023, X * 0.016, Z * 0.029, 0.0039, group(f"Pearl.{s}"), rim)
    stud(p - Z * 0.053, 0.009, group(f"Pearl.{s}"), gold)
oval(head + Y * 0.083 + Z * 0.117, X * 0.171, Y * 0.159, Z * 0.171, ash, face, 33, 17)
for i in range(73):
    a = tau * i / 73
    n = V((sin(a), -cos(a), 0))
    u = Z.cross(n)

    def knot(t):
        return (
            head
            + n * (0.046 + 0.111 * t**0.486 + 0.019 * sin(13 * t + i))
            + u * 0.027 * cos(11 * t + i)
            + Z * (0.231 - (0.106 - 0.077 * cos(a)) * t + 0.011 * sin(11 * t + i))
            + Y * 0.021
        )

    line(
        knot,
        lambda t: 0.0147 - 0.013 * t**4,
        face,
        rng.choice([ash, silver, ash, beard]),
        27,
        7,
    )
    line(
        lambda t: knot(t) + n * 0.013 * (1 - t**4),
        lambda t: 0.002 * (1 - 0.89 * t),
        face,
        rng.choice([beard, silver]),
        27,
        4,
    )
c = head + V((-0.039, 0.093, 0.284))
oval(c, X * 0.146, Y * 0.091, Z * 0.093, silver, face, 27, 15)
for i in range(24):
    a = tau * i / 24
    u = V((sin(a), 0, cos(a)))
    v = Y.cross(u)
    arc(
        [
            c + Y * 0.06,
            c + u * 0.111 + Y * 0.047,
            c + u * 0.121 + v * 0.024,
            c + u * 0.073 - F * (-0.066) + v * 0.036,
            c + F * 0.069,
        ],
        0.018,
        face,
        rng.choice([ash, beard, silver]),
        19,
        7,
    )
for j in range(3):
    loop(
        c - Z * (0.061 + 0.019 * j), X * 0.146 + Z * 0.041, Y * 0.117, 0.016, face, blue
    )
for s in sides:
    for i in range(23):
        a = s * (0.941 + i * 0.091)
        n = V((sin(a), -cos(a), 0))
        u = Z.cross(n)
        top = head + V((0.115 * sin(a), 0.061 - 0.123 * cos(a), 0.161))
        l = 0.129 + 0.076 * sin(a) ** 2 + rand(0.017, 0.084)

        def lock(t):
            return (
                top
                + n * (0.053 + 0.014 * sin(21 * t + i) - 0.061 * exp(-t * 9))
                + u * (0.024 * sin(21 * t + i) + 0.017 * cos(9 * t + i))
                + Z * (0.01 * cos(21 * t + i) - l * t)
            )

        line(lock, lambda t: 0.0083 * (1 - t**2), face, silver if i % 3 else ash, 34, 6)
        line(
            lambda t: lock(t) + n * 0.007,
            lambda t: 0.0017 * (1 - t**2),
            face,
            beard if i % 3 else ash,
            34,
            4,
        )
for i in range(2):
    line(
        lambda t: c + X * 0.437 * (t - 0.411) + Z * (0.159 - 0.044 * i) * (t - 0.411),
        lambda t: 0.0077 - 0.006 * t,
        face,
        rim,
        15,
        7,
    )
    stud(c - X * 0.181 - Z * (0.159 - 0.044 * i) * 0.41, 0.013, face, gold)
w = group("Ribbon")
for i in range(2):

    def tail(t, q):
        return head + V(
            (
                -0.137 - 0.117 * t + 0.037 * (q - 0.5),
                0.027 + 0.139 * t + 0.013 * sin(14 * t + 11 * q),
                0.243 - (0.211 + 0.073 * i) * t + 0.016 * q,
            )
        )

    grid(17, 8, lambda t, q: (tail(t, q), w, (t, q)), blue)
    line(lambda t: tail(t, 0.074), 0.002, w, gold)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.017 - 0.043 * t, 1.346 + 0.341 * t)),
    lambda t: 0.113 - 0.031 * t + 0.008 * cos(9 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.313) / 0.534)),
    skin,
    24,
    24,
)


def gown(t, q):
    z, x, y = profile(
        [
            (0.179, 0.447, 0.437),
            (0.567, 0.431, 0.383),
            (0.843, 0.367, 0.329),
            (0.982, 0.286, 0.238),
            (1.147, 0.274, 0.218),
            (1.317, 0.304, 0.236),
            (1.449, 0.283, 0.171),
            (1.516, 0.157, 0.137),
        ],
        t,
    )
    a = q * tau
    r = 0.021 * cos(19 * a + 7 * t) + 0.007 * sin(17 * t + 26 * a)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a),
            z + 0.035 * (cos(8 * a) + cos(a)) * max(0, 1 - 5 * t),
        )
    )


def cover(t):
    if t < 0.417:
        return mix("Skirt", "Root", ease((t - 0.147) / 0.269))
    return mix("Root", "Chest", ease((t - 0.474) / 0.239))


grid(41, 97, lambda t, q: (gown(t, q), cover(t), (q, t)), wool)
for j in range(19):
    line(lambda t: gown(t, (j - 1.117 * t) / 19), 0.005, cover, blue, 37, 5)
for i in range(17):
    q = (i - 8) / 23
    line(
        lambda t: gown(0.321 + 0.533 * t, q),
        0.008,
        lambda t: cover(0.321 + 0.533 * t),
        gray,
        37,
        6,
    )
    for j in range(4):
        t = 0.347 + j * 0.156
        ring(
            gown(t, q),
            gown(t + 0.014, q) - gown(t - 0.014, q),
            0.011,
            cover(t),
            gold,
            0.004,
            10,
        )
for j in range(5):
    line(
        lambda q: V(
            (
                (0.178 + 0.029 * j) * sin(q * tau),
                -(0.164 + 0.016 * j) * cos(q * tau),
                1.516 - 0.018 * j - 0.057 * cos(tau * q) + 0.018 * sin(tau * q * 5 + j),
            )
        ),
        0.031,
        body,
        silk,
        51,
        8,
    )


def raincoat(t, q):
    edge = 0.168 + 0.153 * (1 - ease((t - 0.157) / 0.326))
    a = tau * (edge + (1 - 2 * edge) * q)
    r = 0.026 * sin(25 * q + 7 * t) + 0.019 * sin(63 * q + 13 * t)
    return V(
        (
            (0.331 + 0.256 * t + r + 0.071 * sin(pi * t)) * sin(a),
            -(0.263 + 0.266 * t + r + 0.128 * sin(pi * t)) * cos(a) + 0.026 * t,
            1.489 - 1.221 * t + 0.066 * t * sin(61 * q) + 0.037 * sin(24 * q + 7 * t),
        )
    )


def seam(t, q):
    lower = ease((t - 0.091) / 0.349)
    side = ease((q - 0.42) / 0.16)
    return (
        ("Chest", 1 - lower),
        ("Oilskin.-1", lower * side),
        ("Oilskin.1", lower * (1 - side)),
    )


grid(39, 103, lambda t, q: (raincoat(t, q), seam(t, q), (q, t)), silk)
for q in (0.004, 0.996):
    line(lambda t: raincoat(t, q), 0.009, lambda t: seam(t, q), iron, 49, 5)
for j in range(121):
    q = j / 121
    p = raincoat(0.991, q)
    line(
        lambda t: p - Z * t * (0.037 + 0.026 * sin(57 * j)) + Y * 0.006 * sin(18 * t),
        0.002,
        seam(0.991, q),
        cloth,
        7,
        4,
    )
for j in range(4):

    def rope(q):
        a = q * tau
        r = 0.017 * cos(21 * a + pi * j / 2)
        return V(
            (
                (0.347 + r) * sin(a),
                -(0.307 + r) * cos(a),
                0.974 + 0.018 * sin(21 * a + pi * j / 2) + 0.023 * sin(a),
            )
        )

    line(rope, 0.013, hip, cloth if j % 2 else wood, 132, 7)
for s in sides:
    p = V((0.031 * s, -0.319, 1.033))
    w = group(f"Cord.{s}")
    for j in range(3):
        line(
            lambda t: p
            + V(
                (
                    0.011 * cos(24 * t + 2.09 * j) + 0.027 * s * t,
                    -0.011 * sin(24 * t + 2.09 * j) - 0.084 * t,
                    -t * (0.316 + 0.041 * s),
                )
            ),
            0.009,
            w,
            cloth,
            36,
            6,
        )
    c = p + V((0.027 * s, -0.084, -0.316 - 0.041 * s))
    stud(c, 0.026, w, wood, 11)
    for j in range(16):
        arc(
            [
                c,
                c - Z * 0.039 + X * 0.011 * sin(9 * j),
                c + V((0.03 * cos(7 * j), 0.03 * sin(7 * j), rand(-0.147, -0.093))),
            ],
            0.0046,
            w,
            cloth,
            11,
            4,
        )
w = group("Lantern")
p = V((-0.239, -0.187, 0.933))
loop(p, X * 0.023, Z * 0.039, 0.006, w, gold)
line(lambda t: p + V((-0.061, -0.106, -0.083)) * t, 0.008, w, gold)
p += V((-0.061, -0.106, -0.161))
line(lambda t: p + Z * 0.122 * t, 0.006, w, gold)
for z in (-0.087, 0.071):
    ring(p + Z * z, Z, 0.061, w, gold, 0.009)
for i in range(8):
    line(
        lambda t: p
        + V((0.061 * sin(i * pi / 4), 0.061 * cos(i * pi / 4), 0.071 - 0.158 * t)),
        0.006,
        w,
        gold,
    )
oval(p, X * 0.029, Y * 0.029, Z * 0.046, lamp, w, 14, 8)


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
    sleeve(k, h, 0.079, 0.072, w, soot)
    for j in range(4):
        ring(k.lerp(h, 0.296 + 0.204 * j), h - k, 0.082 - 0.002 * j, w, wood, 0.014, 18)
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
    sleeve(a, k, 0.127, 0.109, w, blue)
    u, v = axes(k - a)

    def cloth_at(t, q):
        a0 = q * tau
        r = 0.131 + 0.031 * t + 0.019 * sin(13 * a0 + 7 * t)
        return a.lerp(k, t) + r * (u * cos(a0) + v * sin(a0))

    grid(24, 53, lambda t, q: (cloth_at(t, q), w, (q, t)), wool)
    for j in range(3):
        line(lambda q: cloth_at(0.837 + 0.057 * j, q), 0.009, w, blue, 58, 6)
    w = group(f"Forearm.{s}")
    at = sleeve(k, h, 0.097, 0.068, w, skin)
    for i in range(76):
        p = at(rand(0.041, 0.589), rand(0, 1))
        stud(p, rand(0.001, 0.0037), w, shade if i % 3 else rose, 6)
    for j in range(7):
        b = group(f"Bangle.{s}") if j in (3, 4) else w
        p = k.lerp(h, 0.639 + 0.052 * j)
        m = (water, water, gold, azure, azure, rim, amber)[j]
        ring(p, h - k, 0.092 - 0.002 * j, b, m, 0.013, 26)
        ring(p, h - k, 0.104 - 0.002 * j, b, glint, 0.0016, 26)
    w = group(f"Hand.{s}")
    oval(h, X * 0.077, Y * 0.081, Z * 0.059, skin, w, 21, 13)
    for j in range(4):
        p = h + X * s * 0.011 + F * (0.029 * j)
        end = p - X * 0.103 * s - Z * 0.039 + F * 0.039
        arc(
            [
                p,
                p + F * 0.034 - X * s * 0.029 - Z * 0.037,
                end - X * (-0.041 * s) - Z * 0.01,
                end,
            ],
            lambda v: 0.017 - 0.004 * v,
            w,
            skin,
            16,
            8,
        )
        oval(end, X * 0.016, Y * 0.014, Z * 0.012, skin, w, 9, 7)
        oval(end - Z * 0.012, X * 0.011, Y * 0.008, Z * 0.002, cloth, w, 9, 5)
    arc(
        [
            h + F * 0.029,
            h + Z * 0.047 + F * 0.076,
            h - X * s * 0.047 + Z * 0.049 + F * 0.119,
            h - X * s * 0.087 + Z * 0.037 + F * 0.136,
        ],
        0.021,
        w,
        skin,
    )
w = group("Clock")


def brass(c, r, h, m):
    line(lambda t: c + Z * h * (t - 0.5), r, w, m, 4, 31)
    for k in sides:
        grid(
            3,
            31,
            lambda t, q: (
                c + Z * h * 0.5 * k + r * t * (X * cos(tau * q) + Y * sin(tau * q)),
                w,
                (q, t),
            ),
            m,
            k > 0,
        )


brass(clock + Z * 0.067, 0.169, 0.119, gold)
for z in (0.017, 0.119, 0.141, 0.619, 0.644):
    ring(clock + Z * z, Z, 0.171, w, rim, 0.011, 31)
for j in range(6):
    a = j * tau / 6
    u = X * cos(a) + F * sin(a)
    v = Z.cross(u)
    p = clock + u * 0.17
    line(
        lambda t: p + Z * (0.014 + 0.729 * t),
        lambda t: 0.011 + 0.003 * cos(t * pi * 2),
        w,
        gold,
        21,
        12,
    )
    for k in (0.041, 0.123, 0.316, 0.516, 0.654, 0.707):
        ring(p + Z * k, Z, 0.017, w, rim, 0.005, 14)
    stud(p + Z * 0.727, 0.019, w, rim, 11)
    line(lambda t: p + Z * (0.736 + 0.046 * t), lambda t: 0.013 - 0.012 * t, w, gold)
    arc(
        [p + Z * 0.678, p + Z * 0.694 - u * 0.051, clock + Z * 0.741],
        0.006,
        w,
        gold,
        14,
    )
    for k in sides:
        arc(
            [
                p + Z * 0.491,
                p + Z * 0.563 + v * 0.017 * k,
                p + Z * 0.589 - u * 0.014 + v * 0.061 * k,
                p + Z * 0.614 - u * 0.023 + v * 0.084 * k,
            ],
            0.005,
            w,
            rim,
            16,
        )
brass(clock + Z * 0.753, 0.026, 0.037, gold)
stud(clock + Z * 0.784, 0.023, w, rim, 13)
line(lambda t: clock + Z * (0.787 + 0.059 * t), lambda t: 0.014 - 0.013 * t, w, gold)


# The two bulbs share a pinched waist. A separate water skin takes its
# rise from the same motion that advances the mechanical indicator.
def bulb(t, q):
    z, r = profile(
        [
            (0.143, 0.034),
            (0.176, 0.109),
            (0.239, 0.136),
            (0.314, 0.089),
            (0.381, 0.012),
            (0.433, 0.051),
            (0.516, 0.133),
            (0.593, 0.134),
            (0.635, 0.051),
        ],
        t,
    )
    return clock + V((r * cos(q * tau), r * sin(q * tau), z))


grid(43, 33, lambda t, q: (bulb(t, q), w, (q, t)), crystal)
for j in range(4):
    line(lambda t: bulb(t, 0.093 + 0.25 * j), 0.0019, w, glint, 37, 4)


def pool(t, q):
    z, r = profile(
        [(0.147, 0.019), (0.181, 0.094), (0.213, 0.12), (0.244, 0.119), (0.244, 0.007)],
        t,
    )
    return clock + V((r * cos(tau * q), r * sin(tau * q), z))


def waterline(t):
    return mix("Clock", "Level", ease(t / 0.736))


grid(19, 33, lambda t, q: (pool(t, q), waterline(t), (q, t)), water)
line(lambda q: pool(0.743, q), 0.0024, group("Level"), light, 35, 5)
grid(
    19,
    31,
    lambda t, q: (
        clock + (bulb(0.51 + 0.281 * t, q) - clock) * 0.969 + Z * 0.014,
        w,
        (q, t),
    ),
    water,
)
oval(clock + Z * 0.553, X * 0.124, Y * 0.124, Z * 0.006, water, w, 24, 9)
ring(clock + Z * 0.558, Z, 0.121, w, glint, 0.0027, 31)
for i in range(27):
    a = rand(0, tau)
    r = rand(0.043, 0.11)
    stud(
        clock + V((r * cos(a), r * sin(a), rand(0.178, 0.224))),
        rand(0.002, 0.006),
        group("Level"),
        glint,
    )
p = clock + Z * 0.342
oval(p, X * 0.009, Y * 0.009, Z * 0.016, light, group("Drip"), 13, 7)
for j in range(3):
    b = group(f"Chime.{j}")
    p = clock + V(((j - 1) * 0.153, -0.121, 0.479 + 0.097 * (j % 2)))
    line(lambda t: p + Z * t * (0.153 - 0.097 * (j % 2)), 0.003, w, gold)

    def bell(t, q):
        return p + V(
            (
                (0.014 + 0.022 * t * t) * sin(q * tau),
                (0.014 + 0.022 * t * t) * cos(q * tau),
                -0.053 * t,
            )
        )

    grid(11, 17, lambda t, q: (bell(t, q), b, (q, t)), gold)
    line(lambda q: bell(0.98, q), 0.005, b, rim, 19)
    stud(p - Z * 0.057, 0.011, b, gold)
oval(dial, X * 0.052, Y * 0.007, Z * 0.051, ivory, w, 23, 13)
loop(dial + F * 0.004, X * 0.053, Z * 0.053, 0.005, w, gold)
for i in range(17):
    d = X * cos(pi * i / 16) + Z * sin(pi * i / 16)
    line(lambda t: dial + F * 0.009 + d * (0.036 + 0.012 * t), 0.0015, w, wood, 4, 4)
line(lambda t: dial + F * 0.011 + Z * 0.046 * t, 0.003, group("Dial"), soot, 6, 5)
stud(dial + F * 0.014, 0.008, w, gray)
w = group("Tally")
for i in range(3):
    p = signal - Z * 0.016 * i
    line(lambda t: p + X * 0.036 * (t - 0.5), 0.003, w, light, 5)
mesh.finish("Count the Coughs")


def pose(name, t, p, key, beat):
    def clockbeat(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    step = float(name == "Move")
    check = clockbeat(2, 11, 14, 27)
    listen = clockbeat(11, 21, 27, 36)
    raise_ = clockbeat(23, 34, 38, 46)
    chime = clockbeat(36, 46, 52, 65)
    ringout = clockbeat(38, 48, 48, 66)
    echo = clockbeat(51, 65, 72, 87)
    hit = beat("Hit", 0.014, 0.164, 0.243, 0.479)
    save = beat("Hit", 0.127, 0.401, 0.611, 0.967)
    show = beat("Victory", 0.021, 0.191, 0.287, 0.438)
    smile = beat("Victory", 0.231, 0.431, 0.547, 0.751)
    pour = beat("Victory", 0.542, 0.733, 0.827, 0.994)
    sink = beat("Yield", 0.017, 0.421)
    kneel = beat("Yield", 0.291, 0.946)
    off = V(
        (
            0.021 * cos(p)
            - 0.063 * step * sin(p)
            + 0.047 * check
            + 0.067 * listen
            - 0.113 * raise_
            - 0.144 * chime
            + 0.089 * echo
            + 0.121 * hit
            - 0.093 * save
            + 0.085 * show
            - 0.114 * smile
            + 0.074 * pour
            + 0.126 * sink
            - 0.048 * kneel,
            0.014 * sin(p)
            - 0.037 * step
            - 0.046 * check
            - 0.073 * listen
            + 0.077 * raise_
            - 0.131 * chime
            + 0.047 * echo
            + 0.127 * hit
            - 0.118 * save
            - 0.071 * show
            + 0.054 * smile
            - 0.097 * pour
            + 0.083 * sink
            - 0.154 * kneel,
            -0.037
            + 0.021 * cos(p)
            - 0.062 * step
            - 0.037 * step * cos(2 * p)
            - 0.031 * check
            - 0.074 * listen
            + 0.013 * raise_
            - 0.106 * chime
            - 0.044 * echo
            - 0.109 * hit
            - 0.121 * save
            - 0.027 * show
            + 0.014 * smile
            - 0.109 * pour
            - 0.136 * sink
            - 0.137 * kneel,
        )
    )
    key("Root", Q(), off)
    sway = (
        0.083 * sin(p)
        - 0.161 * step * cos(p)
        + 0.121 * check
        + 0.146 * listen
        - 0.213 * raise_
        - 0.233 * chime
        + 0.19 * echo
        + 0.243 * hit
        - 0.223 * save
        + 0.116 * show
        - 0.194 * smile
        + 0.177 * pour
        + 0.173 * sink
        - 0.121 * kneel
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + step * (0.184 * F * cos(phase) + 0.137 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.091 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Skirt",
        Q(Y, 0.167 * sway)
        @ Q(
            X,
            0.041 * sin(2 * p)
            + 0.077 * step
            - 0.049 * listen
            + 0.077 * chime
            - 0.081 * hit
            + 0.069 * save
            + 0.119 * kneel,
        ),
        Z * (0.013 - 0.831 * off.z + 0.057 * step + 0.076 * sink + 0.097 * kneel),
    )
    key(
        "Ribbon",
        Q(
            Z,
            -0.143 * sin(p)
            - 0.419 * step
            - 0.187 * listen
            + 0.243 * raise_
            - 0.391 * chime
            + 0.27 * hit
            - 0.121 * save
            + 0.219 * smile
            - 0.176 * pour
            - 0.227 * kneel,
        )
        @ Q(Y, 0.167 * cos(2 * p) + 0.974 * sway),
    )
    key(
        "Lantern",
        Q(
            Y,
            0.277
            + 0.097 * sin(2 * p)
            + 0.611 * sway
            + 0.217 * step
            + 0.161 * chime
            + 0.194 * hit
            + 0.133 * save
            + 0.271 * kneel,
        )
        @ Q(
            X,
            -0.239
            + 0.094 * cos(p)
            - 0.139 * step
            - 0.173 * listen
            - 0.21 * chime
            - 0.153 * hit
            - 0.146 * save
            - 0.184 * pour
            - 0.281 * kneel,
        ),
    )
    bend = Q(
        Z,
        0.073
        + 0.109 * sin(p)
        - 0.136 * step * cos(p)
        + 0.186 * check
        + 0.274 * listen
        - 0.363 * raise_
        - 0.293 * chime
        + 0.214 * echo
        + 0.407 * hit
        - 0.237 * save
        + 0.144 * show
        - 0.326 * smile
        + 0.311 * pour
        - 0.193 * kneel,
    ) @ Q(
        X,
        0.067
        + 0.03 * cos(p)
        + 0.096 * step
        + 0.146 * check
        + 0.111 * listen
        - 0.203 * raise_
        + 0.186 * chime
        - 0.129 * echo
        - 0.264 * hit
        + 0.246 * save
        + 0.131 * show
        - 0.199 * smile
        + 0.287 * pour
        + 0.137 * sink
        + 0.264 * kneel,
    )
    key("Chest", bend)
    nod = (
        Q(
            Z,
            0.113
            + 0.137 * cos(p)
            + 0.136 * step * cos(p)
            + 0.161 * check
            + 0.364 * listen
            - 0.167 * raise_
            + 0.301 * chime
            - 0.356 * echo
            - 0.149 * hit
            + 0.199 * save
            + 0.209 * show
            - 0.291 * smile
            + 0.184 * pour
            + 0.297 * sink
            - 0.361 * kneel,
        )
        @ Q(
            X,
            -0.221
            + 0.061 * sin(p)
            - 0.069 * step
            + 0.339 * check
            - 0.134 * listen
            - 0.184 * raise_
            - 0.061 * chime
            + 0.213 * echo
            + 0.194 * hit
            + 0.167 * save
            - 0.137 * show
            - 0.084 * smile
            + 0.173 * pour
            + 0.181 * sink
            + 0.171 * kneel,
        )
        @ Q(Y, -0.117 - 0.647 * sway)
    )
    key("Head", nod)
    # Both wrists follow the same rigid reference for the whole cycle.
    shift = V(
        (
            0.027 * sin(p)
            - 0.137 * step
            - 0.054 * check
            + 0.139 * listen
            - 0.366 * raise_
            - 0.171 * chime
            + 0.071 * echo
            + 0.111 * hit
            - 0.147 * save
            + 0.053 * show
            - 0.399 * smile
            - 0.021 * pour
            - 0.139 * sink
            - 0.114 * kneel,
            0.027 * cos(p)
            - 0.029 * step
            - 0.094 * check
            + 0.061 * listen
            - 0.061 * raise_
            - 0.254 * chime
            + 0.053 * echo
            + 0.103 * hit
            - 0.101 * save
            - 0.157 * show
            + 0.023 * smile
            - 0.187 * pour
            - 0.031 * sink
            - 0.116 * kneel,
            0.024 * cos(p)
            - 0.106 * step
            - 0.133 * check
            + 0.117 * listen
            + 0.264 * raise_
            + 0.061 * chime
            - 0.091 * echo
            + 0.157 * hit
            - 0.046 * save
            + 0.106 * show
            + 0.261 * smile
            - 0.137 * pour
            - 0.134 * sink
            - 0.103 * kneel,
        )
    )
    rot = (
        Q(
            Z,
            0.091 * sin(p)
            - 0.144 * step * cos(p)
            - 0.191 * check
            + 0.317 * listen
            - 0.271 * raise_
            + 0.083 * chime
            + 0.211 * hit
            - 0.109 * save
            - 0.174 * show
            + 0.266 * smile
            - 0.113 * pour
            - 0.181 * kneel,
        )
        @ Q(
            Y,
            0.093
            + 0.061 * cos(p)
            + 0.067 * step
            + 0.137 * check
            + 0.124 * listen
            - 0.343 * raise_
            - 0.119 * chime
            + 0.171 * echo
            + 0.234 * hit
            - 0.131 * save
            + 0.197 * show
            - 0.471 * smile
            + 0.316 * pour
            - 0.176 * kneel,
        )
        @ Q(
            X,
            0.039 * sin(p)
            + 0.097 * step
            - 0.086 * check
            + 0.117 * listen
            - 0.109 * raise_
            + 0.183 * chime
            - 0.093 * echo
            - 0.146 * hit
            + 0.123 * save
            + 0.193 * show
            - 0.128 * smile
            + 0.244 * pour
            + 0.146 * kneel,
        )
    )
    key("Clock", rot, shift)
    level = (
        0.614 * sin(p)
        + 0.121 * step * cos(2 * p)
        - 0.196 * check
        + 0.223 * listen
        + 0.231 * raise_
        - 0.657 * chime
        + 0.131 * echo
        - 0.237 * hit
        + 0.336 * save
        + 0.279 * show
        - 0.313 * smile
        + 0.477 * pour
        + 0.317 * kneel
    )
    key("Level", Q(Y, -0.071 * level), Z * 0.023 * level)
    key("Dial", Q(Y, 0.113 + 1.137 * level))
    key(
        "Drip",
        Q(Z, 0.139 * cos(p) + 0.257 * sway),
        Z * 0.047 * cos(4 * p + 0.793 * level),
    )
    for j in range(3):
        key(
            f"Chime.{j}",
            Q(
                Y,
                0.146 * cos(3 * p + j)
                + 0.214 * step * cos(2 * p)
                + 0.197 * listen
                - 0.37 * raise_
                + 0.676 * chime * cos(p * 14 + j)
                - 0.237 * hit
                + 0.167 * save
                + 0.274 * smile
                - 0.279 * pour
                + 0.127 * kneel,
            )
            @ Q(
                X,
                -0.196
                + 0.087 * sin(2 * p + j)
                - 0.214 * chime
                + 0.106 * hit
                - 0.113 * pour,
            ),
        )
    key(
        "Tally",
        Q(Y, 0.191 * sin(p) + 0.296 * sway + 2.678 * ringout),
        (
            rot.inverted() @ (V((0, -2.128, 1.164)) - off - clock - shift)
            - (signal - clock)
        )
        * ringout,
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Oilskin.{s}",
            bend.inverted()
            @ Q(Y, 0.151 * sway - 0.103 * s)
            @ Q(
                X,
                0.137
                + 0.067 * sin(p + s)
                + 0.143 * step
                + 0.126 * listen
                - 0.081 * raise_
                + 0.173 * chime
                - 0.117 * hit
                + 0.094 * save
                + 0.089 * show
                - 0.078 * smile
                + 0.137 * pour
                + 0.217 * kneel,
            ),
            bend.inverted() @ (Z * (-0.537 * off.z + 0.093 * sink + 0.079 * kneel)),
        )
        key(
            f"Cord.{s}",
            Q(Y, 0.119 * sin(p + s) - 0.169 * s + 0.581 * sway)
            @ Q(
                X,
                -0.216
                + 0.073 * cos(p + s)
                - 0.147 * step
                - 0.126 * check
                - 0.231 * chime
                - 0.193 * hit
                - 0.14 * save
                - 0.21 * pour
                - 0.267 * kneel,
            ),
        )
        key(
            f"Pearl.{s}",
            (bend @ nod).inverted()
            @ Q(Y, 0.173 * sin(2 * p + s) + 0.847 * sway)
            @ Q(
                X,
                0.134 * cos(p + s)
                - 0.147 * step
                - 0.197 * chime
                + 0.16 * hit
                - 0.214 * pour,
            ),
        )
        key(
            f"Bangle.{s}",
            Q((h - k).normalized(), 0.219 * cos(2 * p + s) + 1.381 * sway),
            (h - k).normalized() * 0.0037 * sin(3 * p + s),
        )
        target = clock + shift + rot @ (h - clock)
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.836 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ rot)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
