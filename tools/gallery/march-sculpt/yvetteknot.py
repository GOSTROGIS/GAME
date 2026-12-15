"""Yvette Knot. Way home.
Blender 4.3.2 -- yvetteknot.py -- yvette_knot/model.glb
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
rng = random.Random(8539)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Yvette Knot", bpy.data.armatures.new("Widow"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.871))
chest = V((0, 0.004, 1.127))
head = V((0, -0.397, 1.443))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.103 * s, 0.007, 0.879))
    k = V((0.128 * s, -0.063 + 0.028 * s, 0.507))
    h = V((0.162 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.221 * s, -0.134, 1.389))
    k = V((-0.337, -0.159, 1.071)) if s < 0 else V((0.469, -0.273, 1.127))
    h = V((-0.303, -0.449, 0.901)) if s < 0 else V((0.313, -0.584, 1.059))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.119 * F, f"Forearm.{s}")
    p = V((0.176 * s, -0.304, 1.348))
    joint(f"Charm.{s}", p, p - Z * 0.131, "Chest")
joint("Skirt", V((0, 0, 0.96)), V((0, 0, 0.527)), "Root")
joint("Shawl", V((0, 0.167, 1.371)), V((0, 0.344, 0.934)), "Chest")
anchor = arms[-1][2] + V((0.021, -0.074, -0.021))
end = arms[1][2] + V((-0.046, -0.079, -0.013))


def web(t):
    return anchor.lerp(end, t) + V((0, -0.113, -0.248)) * sin(pi * t)


for i in range(11):
    c = web(i / 10)
    joint(f"Thread.{i}", c, c + 0.049 * F, "Root")
joint("Loop", anchor, anchor - Z * 0.146, "Hand.-1")
joint("Scissors", anchor - X * 0.067, anchor - X * 0.067 - Z * 0.109, "Hand.-1")
joint("Call", anchor, anchor + F * 0.074, "Hand.-1")
roll = arms[1][2] + V((0.097, 0.071, 0.189))
joint("Tail", roll + Y * 0.151 - Z * 0.093, roll + Y * 0.137 - Z * 0.274, "Hand.1")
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
            if label == "Summer skin":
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
    "Summer skin", (0.327, 0.139, 0.046), 0.022, 0.613, cloth="linen"
)
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Tea", (0.086, 0.027, 0.007), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Ringlet", (0.219, 0.143, 0.091), 0.037, 0.418)
ash = surface("Cold umber", (0.033, 0.019, 0.01))
beard = surface("Highlights", (0.471, 0.401, 0.319), 0.086, 0.531)
gold = surface("Mint", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Pine", (0.024, 0.051, 0.038), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.339, 0.191, 0.097), 0.088, 0.623, cloth="linen")
silk = surface("Skirt red", (0.129, 0.021, 0.007), 0.092, 0.608, cloth="linen")
blue = surface("Prussian", (0.024, 0.06, 0.067), 0.079, 0.663, cloth="linen")
smoke = surface("Hops", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Indigo", (0.017, 0.027, 0.064), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Homecoming", (0.996, 0.594, 0.094), 0.191, 0.349, 1.169)
cork = surface("Tarnished silver", (0.591, 0.453, 0.289), 0.781, 0.33, cloth="iron")
depth = surface("Saffron", (0.241, 0.109, 0.024), 0.061, 0.614, cloth="linen")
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
        (-0.03, 0.051, 0.079, 0.056),
        (-0.003, 0.079, 0.109, 0.021),
        (0.052, 0.091, 0.11, 0.011),
        (0.116, 0.114, 0.136, -0.006),
        (0.19, 0.108, 0.127, -0.013),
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
        - 0.013 * g(a, 0.069, 0.021) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.016 * g(a, 0.044, 0.036) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.028 * g(x, 0, 0.019) * g(z, 0.102, 0.049)
        + 0.046 * g(x, 0, 0.024) * g(z, 0.064, 0.016)
        + 0.023 * g(a, 0.024, 0.014) * g(z, 0.068, 0.009)
        - 0.008 * g(a, 0.024 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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
stains = surface("Freckles", (0.437, 0.196, 0.104), 0.022, 0.71)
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
noise = np.random.default_rng(8539)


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
pigment[:, :, :3] = np.array([0.647, 0.432, 0.276])[None, None, :] * (
    1 + 0.151 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.614 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.214 + 0.127 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.904, 0.341, 0.314],
)
wash(
    0.196 * np.exp(-((a / 0.027) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.784, 0.301, 0.261],
)
wash(0.31 * np.clip((0.036 - z) * 27, 0, 1), [0.271, 0.131, 0.046])
wash(np.clip(1.86 * (grit - 0.76), 0, 0.531), [0.249, 0.113, 0.069])
pic = bpy.data.images.new("Wayfarer", width=n, height=n)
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
    c = skin_at(s * 0.023, 0.061, 0.001)
    oval(c, X * 0.006, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width + 0.0011 * t + 0.0058 * v * width**0.77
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
        y = 0.034 + sin(tau * u) * r * v / 0.0058
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0083, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.048 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.141 - 0.009 * t + 0.005 * sin(t * pi) + s * 0.00047,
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
                (0.067 + 0.017 * t) * s,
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
    e = head + X * 0.106 * s + Z * 0.077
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
# Broken, asymmetric creases beneath the brow and thinning hairline.
foldtone = surface("Umber glaze", (0.222, 0.091, 0.053), 0.014, 0.82)
for i in range(4):
    line(
        lambda t: skin_at(
            (0.117 - 0.011 * i) * (t - 0.5) + 0.003 * i,
            0.15
            + 0.007 * i
            + 0.0021 * sin(t * 4 * pi + i * 0.65)
            - 0.003 * sin(t * pi),
            0.00032,
        ),
        lambda t: 0.00064 * sin(pi * t),
        face,
        foldtone,
        27,
        5,
    )


def mouth(t):
    x = 0.073 * (t - 0.5)
    return skin_at(x, 0.014 + 0.009 * sin(pi * t) + 0.0019 * cos(13 * t), 0.0041)


for j, m in ((1, rose), (-1, skin), (0, crease)):
    line(
        lambda t: mouth(t) + Z * 0.0033 * j,
        lambda t: (0.0019 if j == 0 else 0.0037) * sin(t * pi) ** 0.6,
        face,
        m,
        24,
        7,
    )
for s in sides:
    for j in range(3):

        def creasePath(t, delta, push):
            x = 0.022 + 0.051 * t + j * 0.005
            z = (
                0.1
                - (0.012 + 0.001 * s) * sin(pi * t)
                + 0.005 * t
                - j * 0.0064
                + delta
                + 0.001 * sin(11 * t + j)
            )
            return skin_at(s * x, z, push)

        line(
            lambda t: creasePath(t, 0, 0.00042),
            lambda t: 0.00073 * sin(pi * t),
            face,
            foldtone,
            23,
            5,
        )
        line(
            lambda t: creasePath(t, -0.002, 0.00052),
            lambda t: 0.00107 * sin(pi * t),
            face,
            skin,
            23,
            5,
        )
    for j in range(2):
        line(
            lambda t: skin_at(
                s * (0.027 + 0.023 * t + 0.005 * j + 0.004 * sin(pi * t)),
                0.066 - 0.052 * t + 0.003 * j,
                0.00043,
            ),
            lambda t: 0.00069 * sin(pi * t),
            face,
            foldtone,
            20,
            5,
        )
    for j in range(2):
        line(
            lambda t: skin_at(
                s * (0.006 + j * 0.005 + 0.004 * t + 0.0016 * sin(5 * t + s)),
                0.127 + 0.026 * t + 0.003 * j,
                0.00043,
            ),
            lambda t: 0.0007 * sin(pi * t),
            face,
            foldtone,
            15,
            5,
        )
bun = head + V((-0.011, 0.097, 0.324))
oval(head + Y * 0.07 + Z * 0.161, X * 0.127, Y * 0.154, Z * 0.141, ash, face, 26, 16)
oval(bun, X * 0.113, Y * 0.104, Z * 0.079, silver, face, 23, 14)
for i in range(73):
    a = tau * i / 73
    n = V((sin(a), -cos(a), 0))
    u = Z.cross(n)
    p = skull(0.089 + 0.096 * max(0, cos(a)) ** 2, a)

    def pull(t):
        return (
            p.lerp(bun, t)
            + n * (0.063 * sin(pi * t) + 0.009 * sin(12 * t + a * 27))
            + u * 0.017 * cos(9 * t + a * 17)
        )

    line(pull, lambda t: 0.009 + 0.005 * t, face, rng.choice([ash, silver]), 22, 6)
    line(lambda t: pull(t) + n * 0.01, 0.0019, face, beard, 22, 4)
for j in range(12):

    def braid(t):
        a = t * tau
        r = 0.084 + 0.013 * cos(6 * a + j)
        return bun + V(
            (r * sin(a), r * cos(a), 0.017 * sin(5 * a + j) - 0.051 + 0.009 * j)
        )

    line(braid, 0.013, face, silver if j % 3 else ash, 49, 6)
    line(lambda t: braid(t) + Z * 0.011, 0.0021, face, beard, 47, 4)
for j in range(5):
    a = (j - 2) * 0.534
    d = Z * cos(a) + X * sin(a)
    u = X * cos(a) - Z * sin(a)
    p = bun + d * 0.196 + Y * 0.024
    line(lambda t: p - d * (0.011 + 0.141 * t), 0.0027, face, cork, 8, 6)
    loop(p, u * 0.0057, d * 0.014, 0.0022, face, cork, 18, 5)
hip = group("Root")
body = group("Chest")
line(
    lambda t: V((0, -0.216 - 0.206 * t, 1.347 + 0.166 * t)),
    lambda t: 0.096 - 0.033 * t + 0.011 * sin(19 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.237) / 0.514)),
    skin,
    19,
    18,
)


def gown(t, q):
    z, x, y, d = profile(
        [
            (0.133, 0.453, 0.396, 0),
            (0.477, 0.434, 0.36, 0.021),
            (0.741, 0.341, 0.291, 0.027),
            (0.997, 0.23, 0.216, 0.034),
            (1.167, 0.207, 0.234, 0.067),
            (1.337, 0.241, 0.249, 0.101),
            (1.431, 0.214, 0.213, 0.141),
            (1.484, 0.107, 0.139, 0.197),
        ],
        t,
    )
    a = q * tau
    r = 0.017 * sin(19 * a + 6 * t) + 0.009 * cos(23 * a + 8 * t)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a) - d,
            z + 0.026 * cos(13 * a) * max(0, 1 - 7 * t),
        )
    )


def wear(t):
    if t < 0.431:
        return mix("Skirt", "Root", ease((t - 0.209) / 0.211))
    return mix("Root", "Chest", ease((t - 0.456) / 0.217))


grid(36, 91, lambda t, v: (gown(t, v), wear(t), (v, t)), wool)
for j in range(3):
    line(lambda v: gown(0.011 + 0.016 * j, v), 0.006, wear(0.011), cloth, 93, 5)


def apron(t, q):
    a = (q - 0.5) * (0.439 - 0.111 * t)
    return gown(0.071 + 0.371 * t, a) + 0.027 * V((sin(tau * a), -cos(tau * a), 0.041))


def bind(t):
    return wear(0.071 + 0.371 * t)


grid(31, 49, lambda t, v: (apron(t, v), bind(t), (v, t)), silk)
for v in (0.012, 0.049, 0.951, 0.988):
    line(lambda t: apron(t, v), 0.0047, bind, iron, 31, 5)
for i in range(7):
    for j in range(6):
        t = 0.077 + 0.141 * i
        v = 0.117 + 0.154 * j
        for k in range(3):
            line(
                lambda u: apron(
                    t + 0.071 * (u - 0.5) * sin(k * pi / 3),
                    v + 0.067 * (u - 0.5) * cos(k * pi / 3),
                )
                + F * 0.002,
                0.0026,
                bind(t),
                gold,
                6,
                4,
            )
for s in sides:

    def pocket(t, q):
        return (
            apron(0.209 + 0.337 * t, 0.391 + 0.237 * s + 0.213 * q)
            + V((0.03 * s, -0.073, 0)) * sin(pi * q) * t
        )

    grid(14, 14, lambda t, v: (pocket(t, v), bind(0.209 + 0.337 * t), (v, t)), silk)
    line(lambda q: pocket(0.997, q), 0.007, bind(0.546), iron, 21)
    for i in range(3):
        p = pocket(0.98, 0.216 + 0.27 * i) + Y * 0.024
        w = bind(0.543)
        line(lambda t: p + Z * 0.081 * t, 0.021, w, [wool, cloth, wood][i], 6, 12)
        ring(p + Z * 0.046, Z, 0.021, w, iron, 0.003)
for j in range(4):
    line(
        lambda q: gown(0.413 + 0.017 * j, q)
        + 0.031 * V((sin(tau * q), -cos(tau * q), 0)),
        0.021,
        hip,
        depth,
        73,
        6,
    )


def mantle(t, v):
    edge = 0.314 - 0.041 * t
    a = (edge + (1 - 2 * edge) * v) * tau
    r = 0.013 * sin(51 * v + 7 * t) + 0.017 * cos(36 * v + 11 * t)
    return V(
        (
            (0.269 + 0.159 * t + r) * sin(a),
            -0.131 + 0.276 * t - (0.349 + 0.091 * t + r) * cos(a),
            1.432 - 0.642 * t + 0.146 * sin(a) ** 2 * t + 0.021 * sin(47 * v),
        )
    )


def fold(t):
    return mix("Chest", "Shawl", ease((t - 0.19) / 0.499))


grid(24, 67, lambda t, v: (mantle(t, v), fold(t), (v, t)), depth)
for j in range(6):
    line(
        lambda q: mantle(0.091 + 0.151 * j + 0.04 * cos(tau * q), q),
        0.006,
        fold(0.091 + 0.151 * j),
        gold,
        71,
        4,
    )
for i in range(71):
    p = mantle(0.986, i / 71)
    arc(
        [p, p - Z * 0.024, p - Z * rand(0.051, 0.104) + Y * 0.021],
        0.003,
        fold(1),
        cloth,
        6,
        4,
    )
for s in sides:
    p = V((0.176 * s, -0.304, 1.348))
    oval(p, X * 0.047, Y * 0.047, Z * 0.046, gold, body, 14, 8)
    w = group(f"Charm.{s}")
    for i in range(6):
        loop(
            p + V((0, -0.054, -0.02 * i)),
            X * 0.009 if i % 2 else Y * 0.009,
            Z * 0.016,
            0.003,
            w,
            rim,
            11,
            4,
        )
    oval(p + F * 0.054 - Z * 0.117, X * 0.031, Y * 0.013, Z * 0.034, rim, w, 14, 8)
for i in range(4):

    def shawl(q):
        a = tau * q
        return V(
            (
                (0.201 + 0.016 * i) * sin(a),
                -0.169 - (0.293 + 0.017 * i) * cos(a),
                1.479 - 0.024 * i - 0.089 * cos(a) + 0.023 * sin(11 * a + 2 * i),
            )
        )

    line(shawl, 0.034, body, depth, 59, 9)
    line(
        lambda q: shawl(q) + 0.031 * V((sin(tau * q), -cos(tau * q), 0)),
        0.004,
        body,
        iron,
        68,
        4,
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
    at = sleeve(a, k, 0.102, 0.074, w, wool)
    for i in range(4):
        line(
            lambda q: at(0.123 + 0.21 * i + 0.027 * cos(6 * q), q),
            0.011,
            w,
            wool,
            22,
            6,
        )
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.071, 0.037, w, skin)
    at = sleeve(k, k.lerp(h, 0.547), 0.083, 0.089, w, wool)
    for i in range(3):
        line(
            lambda q: at(0.721 + 0.119 * i + 0.024 * cos(11 * q), q),
            0.013,
            w,
            cloth,
            31,
            6,
        )
    w = group(f"Hand.{s}")
    oval(h, X * 0.061, Y * 0.047, Z * 0.069, skin, w, 18, 11)
    for i in range(4):
        c = h + Z * (0.027 * i - 0.041)
        pts = [
            c,
            c + F * 0.057 + X * 0.039 * s,
            c + F * 0.091,
            c + F * 0.084 - X * 0.047 * s,
            c + F * 0.051 - X * 0.053 * s,
        ]
        arc(pts, lambda t: 0.015 - 0.004 * t, w, skin, 13, 7)
        oval(pts[3] + F * 0.009, X * 0.009, Y * 0.003, Z * 0.007, cloth, w, 9, 5)
        for j in range(2):
            line(
                lambda t: pts[2]
                + X * (0.009 * j - 0.006)
                + Z * (t - 0.5) * 0.017
                + F * 0.013,
                0.001,
                w,
                shade,
                5,
                4,
            )
    arc(
        [
            h,
            h - X * 0.061 * s + Z * 0.026,
            h - X * 0.077 * s + F * 0.051 + Z * 0.034,
            h - X * 0.033 * s + F * 0.094 + Z * 0.051,
        ],
        0.017,
        w,
        skin,
    )
w = group("Hand.1")
d = V((0.176, -0.957, 0.177)).normalized()
u = Z.cross(d).normalized()
v = d.cross(u)


def quilt(t, q):
    a = q * tau
    r = 0.184 + 0.011 * cos(8 * a + 7 * t) + 0.008 * sin(19 * t + 6 * a)
    return roll + d * (t - 0.5) * 0.523 + r * (u * cos(a) + v * sin(a))


for i in range(5):
    for j in range(8):

        def patch(t, q):
            return quilt((i + t) / 5, (j + q) / 8)

        grid(6, 7, lambda t, v: (patch(t, v), w, (v, t)), blue if (i + j) % 2 else silk)
        for k in range(3):
            line(
                lambda t: patch(
                    0.5 + 0.366 * (t - 0.5) * sin(k * pi / 3),
                    0.5 + 0.339 * (t - 0.5) * cos(k * pi / 3),
                ),
                0.003,
                w,
                gold,
                5,
                4,
            )
        for k in range(3):
            line(lambda t: patch((k + 0.519 * t) / 3, 0), 0.0023, w, lace, 4, 4)
for s in sides:
    c = roll + d * 0.2615 * s
    grid(6, 43, lambda t, q: (quilt((s + 1) / 2, q).lerp(c, t), w, (t, q)), wood, s < 0)

    def spiral(t):
        a = t * 21
        return c + (u * cos(a) + v * sin(a)) * 0.157 * t + d * 0.007 * s

    for j in range(7):
        line(lambda t: spiral((t + j) / 7), 0.028, w, blue if j % 2 else silk, 17, 7)
    line(spiral, 0.006, w, iron, 86, 5)
for i in range(4):
    line(lambda q: quilt(0.347 + 0.107 * i, q), 0.006, w, rim, 36, 6)
arc(
    [end, end + Z * 0.017 + F * 0.056, quilt(0.637, 0.814), quilt(0.631, 0.97)],
    0.008,
    w,
    gold,
)
w = group("Tail")
for i in range(3):
    oval(
        roll + Y * 0.144 - Z * (0.147 + 0.076 * i),
        X * 0.136,
        Y * 0.091,
        Z * 0.074,
        blue if i == 1 else silk,
        w,
        18,
        11,
    )
w = group("Scissors")
c = anchor - X * 0.069
for s in sides:
    loop(c + X * 0.019 * s, X * 0.019, Z * 0.031, 0.004, w, gold, 14, 5)
    line(
        lambda t: c - Z * (0.029 + 0.116 * t) + X * s * (0.018 - 0.039 * t),
        lambda t: 0.007 * (1 - t),
        w,
        cork,
        8,
        5,
    )
stud(c - Z * 0.086, 0.009, w, rim)
w = group("Loop")
for i in range(3):
    a = anchor - Z * (0.091 + 0.017 * i)
    loop(
        a,
        X * (0.033 + 0.004 * i) + Y * 0.017 * i,
        Z * (0.097 + 0.017 * i),
        0.0031,
        w,
        rim,
        26,
        5,
    )


# Weighted spans through eleven controls. The endpoints follow the
# hands, so the thread stays continuous even under a large gesture.
def tether(t):
    i = min(9, int(t * 10))
    return mix(f"Thread.{i}", f"Thread.{i+1}", t * 10 - i)


for j in range(4):
    line(
        lambda t: web(t)
        + V((0.007 * cos(11 * t + j), -0.031 * j, -0.049 * j)) * sin(pi * t),
        0.0034,
        tether,
        rim,
        47,
        5,
    )
for i in range(3):
    loop(
        anchor,
        X * 0.041 + Y * 0.011 * i,
        Z * 0.039 + Y * 0.031 * i,
        0.004,
        group("Call"),
        light,
        17,
        5,
    )
mesh.finish("Way home")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    feel = cue(2, 11, 16, 26)
    reel = cue(11, 21, 26, 36)
    snip = cue(23, 33, 38, 44)
    call = cue(36, 46, 53, 63)
    cast = cue(38, 48, 48, 61)
    draw = cue(47, 61, 67, 86)
    hit = beat("Hit", 0.014, 0.148, 0.217, 0.47)
    save = beat("Hit", 0.136, 0.357, 0.596, 0.941)
    show = beat("Victory", 0.011, 0.174, 0.293, 0.493)
    free = beat("Victory", 0.209, 0.421, 0.546, 0.709)
    bind = beat("Victory", 0.479, 0.737, 0.853, 0.987)
    sink = beat("Yield", 0.019, 0.46)
    knot = beat("Yield", 0.336, 0.921)
    off = V(
        (
            0.021 * cos(p)
            - 0.071 * walk * cos(p)
            - 0.09 * feel
            + 0.076 * reel
            - 0.113 * snip
            + 0.136 * call
            - 0.126 * draw
            + 0.136 * hit
            - 0.119 * save
            + 0.091 * show
            - 0.127 * free
            + 0.091 * bind
            - 0.141 * sink
            + 0.096 * knot,
            0.019 * sin(p)
            - 0.041 * walk
            - 0.061 * feel
            + 0.071 * reel
            + 0.094 * snip
            - 0.149 * call
            + 0.07 * draw
            + 0.143 * hit
            - 0.141 * save
            - 0.074 * show
            + 0.09 * free
            - 0.114 * bind
            + 0.091 * sink
            - 0.143 * knot,
            -0.037
            + 0.023 * cos(p)
            - 0.056 * walk
            - 0.033 * walk * cos(2 * p)
            - 0.067 * feel
            - 0.021 * reel
            + 0.007 * snip
            - 0.113 * call
            - 0.067 * draw
            - 0.071 * hit
            - 0.143 * save
            - 0.067 * show
            + 0.013 * free
            - 0.116 * bind
            - 0.151 * sink
            - 0.139 * knot,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.076 * sin(p)
        - 0.147 * walk * cos(p)
        - 0.13 * feel
        + 0.177 * reel
        - 0.23 * snip
        + 0.251 * call
        - 0.201 * draw
        + 0.241 * hit
        - 0.211 * save
        + 0.166 * show
        - 0.176 * free
        + 0.21 * bind
        - 0.196 * sink
        + 0.174 * knot
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.134 * cos(phase) * F + 0.141 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + 0.176 * X * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Skirt",
        Q(Y, 0.157 * wave)
        @ Q(
            X,
            0.026 * sin(p)
            + 0.079 * walk
            + 0.061 * call
            - 0.074 * hit
            + 0.047 * bind
            + 0.076 * knot,
        ),
        Z * (-0.897 * off.z + 0.063 * walk + 0.071 * knot),
    )
    bend = Q(
        Z,
        -0.031
        + 0.091 * cos(p)
        - 0.126 * walk * cos(p)
        - 0.181 * feel
        + 0.269 * reel
        - 0.327 * snip
        + 0.417 * call
        - 0.211 * draw
        - 0.319 * hit
        + 0.196 * save
        + 0.21 * show
        - 0.291 * free
        + 0.163 * bind
        - 0.143 * knot,
    ) @ Q(
        X,
        0.031
        + 0.057 * sin(p)
        + 0.094 * walk
        + 0.141 * feel
        - 0.107 * reel
        - 0.18 * snip
        + 0.143 * call
        - 0.093 * draw
        - 0.171 * hit
        + 0.19 * save
        + 0.104 * show
        - 0.173 * free
        + 0.127 * bind
        + 0.071 * sink
        + 0.147 * knot,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            -0.127
            + 0.167 * sin(p)
            + 0.149 * walk * cos(p)
            + 0.176 * feel
            - 0.381 * reel
            + 0.271 * snip
            - 0.239 * call
            + 0.214 * draw
            + 0.471 * hit
            - 0.164 * save
            + 0.213 * show
            + 0.277 * free
            - 0.041 * bind
            + 0.189 * knot,
        )
        @ Q(
            X,
            0.071
            + 0.071 * cos(p)
            - 0.041 * walk
            + 0.27 * feel
            + 0.157 * reel
            - 0.181 * snip
            - 0.226 * call
            + 0.187 * draw
            + 0.079 * hit
            + 0.174 * save
            + 0.183 * show
            - 0.191 * free
            + 0.143 * bind
            + 0.107 * sink
            + 0.179 * knot,
        )
        @ Q(Y, -0.043 + 0.717 * wave),
    )
    key(
        "Shawl",
        bend.inverted()
        @ Q(Y, 0.278 * wave)
        @ Q(
            X,
            0.11
            + 0.091 * cos(p)
            + 0.131 * walk
            + 0.097 * feel
            - 0.114 * snip
            + 0.147 * call
            - 0.163 * hit
            + 0.086 * save
            - 0.124 * free
            + 0.111 * bind
            + 0.243 * knot,
        ),
    )
    key(
        "Loop",
        Q(Y, 0.261 * sin(2 * p) + 1.271 * wave)
        @ Q(
            X,
            -0.169
            + 0.117 * cos(p)
            + 0.196 * walk
            - 0.224 * feel
            + 0.191 * snip
            - 0.19 * call
            + 0.131 * hit
            - 0.211 * save
            + 0.114 * free
            - 0.219 * bind
            - 0.261 * knot,
        ),
    )
    key(
        "Scissors",
        Q(
            X,
            -0.214
            + 0.147 * sin(p)
            - 0.119 * walk
            - 0.197 * feel
            + 0.739 * snip
            - 0.241 * call
            + 0.21 * hit
            - 0.167 * save
            + 0.479 * free
            - 0.213 * bind
            - 0.211 * knot,
        )
        @ Q(Y, 0.21 + 0.834 * wave),
    )
    ends = []
    for s, (a, k, h) in arms.items():
        key(
            f"Charm.{s}",
            Q(Y, 0.613 * wave + 0.147 * s)
            @ Q(
                X,
                -0.311
                + 0.116 * sin(2 * p + s)
                + 0.176 * walk
                + 0.147 * feel
                - 0.238 * snip
                + 0.169 * call
                - 0.193 * hit
                + 0.136 * save
                - 0.107 * free
                + 0.157 * bind
                + 0.136 * knot,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    0.027 * cos(p)
                    - 0.049 * walk
                    + 0.141 * feel
                    + 0.269 * reel
                    - 0.121 * snip
                    + 0.157 * call
                    - 0.131 * draw
                    - 0.117 * hit
                    + 0.216 * save
                    + 0.177 * show
                    - 0.141 * free
                    + 0.231 * bind
                    - 0.131 * sink
                    + 0.094 * knot,
                    0.071 * walk * cos(p)
                    - 0.161 * feel
                    - 0.181 * reel
                    - 0.046 * snip
                    - 0.319 * call
                    - 0.071 * draw
                    + 0.071 * hit
                    - 0.117 * save
                    - 0.151 * show
                    - 0.097 * free
                    - 0.237 * bind
                    + 0.081 * sink
                    - 0.116 * knot,
                    0.034 * sin(p)
                    + 0.083 * walk
                    + 0.236 * feel
                    + 0.117 * reel
                    + 0.374 * snip
                    + 0.217 * call
                    + 0.193 * draw
                    + 0.219 * hit
                    + 0.147 * save
                    + 0.217 * show
                    + 0.513 * free
                    + 0.194 * bind
                    - 0.041 * sink
                    - 0.061 * knot,
                )
            )
            q = (
                Q(
                    Z,
                    0.139 * cos(p)
                    + 0.317 * feel
                    + 0.214 * reel
                    - 0.371 * snip
                    + 0.097 * call
                    - 0.261 * hit
                    + 0.347 * save
                    + 0.211 * show
                    - 0.319 * free
                    + 0.173 * bind,
                )
                @ Q(
                    X,
                    0.091 * sin(p)
                    + 0.176 * walk
                    - 0.197 * feel
                    + 0.219 * reel
                    - 0.314 * snip
                    + 0.169 * call
                    - 0.231 * hit
                    + 0.277 * save
                    - 0.274 * free
                    + 0.091 * bind
                    + 0.163 * knot,
                )
                @ Q(Y, 0.541 * wave)
            )
            key(
                "Call",
                Q(Y, 0.319 * sin(p) + 0.713 * wave + 3.16 * cast),
                (q.inverted() @ (V((0, -2.123, 0.981)) - target - off) - (anchor - h))
                * cast,
            )
        else:
            target = h + V(
                (
                    0.023 * sin(p)
                    + 0.031 * walk
                    + 0.076 * feel
                    + 0.036 * reel
                    - 0.041 * snip
                    + 0.053 * call
                    - 0.037 * draw
                    + 0.113 * hit
                    - 0.023 * save
                    + 0.106 * show
                    + 0.087 * free
                    - 0.046 * bind
                    + 0.141 * sink
                    + 0.073 * knot,
                    -0.047 * walk * cos(p)
                    - 0.061 * feel
                    - 0.073 * reel
                    - 0.087 * snip
                    + 0.123 * call
                    - 0.084 * draw
                    + 0.097 * hit
                    - 0.113 * save
                    - 0.149 * show
                    + 0.093 * free
                    - 0.094 * bind
                    + 0.13 * sink
                    - 0.067 * knot,
                    0.027 * cos(p)
                    - 0.036 * walk
                    + 0.033 * feel
                    + 0.071 * reel
                    - 0.037 * snip
                    + 0.013 * call
                    + 0.063 * draw
                    + 0.097 * hit
                    - 0.103 * save
                    + 0.113 * show
                    + 0.017 * free
                    - 0.031 * bind
                    - 0.103 * sink
                    - 0.091 * knot,
                )
            )
            q = Q(Y, 0.331 * wave + 0.071 * walk) @ Q(
                X,
                0.059 * cos(p)
                + 0.091 * walk
                + 0.119 * feel
                - 0.139 * reel
                + 0.097 * call
                - 0.169 * hit
                + 0.091 * save
                - 0.143 * show
                + 0.121 * free
                + 0.157 * knot,
            )
            key(
                "Tail",
                Q(
                    X,
                    0.073 * sin(2 * p)
                    + 0.117 * walk
                    - 0.084 * feel
                    + 0.129 * snip
                    - 0.173 * call
                    + 0.196 * hit
                    - 0.116 * save
                    + 0.163 * free
                    - 0.14 * bind
                    + 0.163 * knot,
                )
                @ Q(Y, 0.61 * wave),
            )
        ends.append(target + q @ ((anchor if s < 0 else end) - h))
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.619 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)
    # Place the bound thread under gravity; reduce its sag as the
    # fingers move apart and the free loops pay out at full extension.
    left, right = ends
    sag = max(0.137, min(0.413, 0.711 - 0.651 * (right - left).length))
    for j in range(11):
        t = j / 10
        knotpoint = left.lerp(right, t) + V(
            (
                0.033 * sin(p + t * pi),
                -0.123 - 0.051 * walk - 0.171 * call - 0.16 * free,
                -sag,
            )
        ) * sin(t * pi)
        key(f"Thread.{j}", Q(), knotpoint - web(t))


bake(rig, (120, 46, 88, 28, 112, 96), pose)
