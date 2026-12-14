"""Yorn Brisk. Letter Kiln.
Blender 4.3.2 -- yornbrisk.py -- yorn_brisk/model.glb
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
rng = random.Random(7726)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Yorn Brisk", bpy.data.armatures.new("Steward"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.146, 1.746))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.148 * s, 0.007, 0.987))
    k = V((0.193 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.238 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.267 * s, -0.011, 1.561))
    k = V((0.441 * s, -0.167, 1.243))
    h = V((-0.183, -0.456, 1.424)) if s < 0 else V((0.523, -0.458, 1.097))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    p = head + V((0.084 * s, -0.144, 0.214))
    joint(f"Brow.{s}", p, p + X * 0.104 * s, "Head")
    p = head + V((0.107 * s, -0.059, 0.047))
    joint(f"Whisker.{s}", p, p - Z * 0.133, "Head")
wheel = legs[1][1].lerp(legs[1][2], 0.43) + F * 0.081
joint("Cog", wheel, wheel + F * 0.057, "Shin.1")
joint("Apron", V((0, -0.287, 0.997)), V((0, -0.279, 0.561)), "Root")
bag = V((-0.334, -0.177, 0.984))
joint("Pouch", bag, bag - Z * 0.256, "Root")
for i in range(4):
    p = bag + V((-0.063 + 0.042 * i, 0.012, 0.01))
    joint(f"Post.{i}", p, p + Z * 0.086, "Pouch")
tray = arms[1][2] + F * 0.214 - Z * 0.059
letters = arms[-1][2] + V((0.073, 0.087, 0.027))
joint("Seal", letters + Z * 0.126, letters + Z * 0.201, "Hand.-1")
for i in range(6):
    a = tau * i / 6
    p = tray + V((0.099 * sin(a), 0.103 * cos(a), 0.091))
    joint(f"Coal.{i}", p, p + Z * 0.061, "Hand.1")
spark_origin = tray + Z * 0.146
joint("Burn", spark_origin, spark_origin + F * 0.086, "Hand.1")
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
            if label == "Cinders":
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
    "Cinders", (0.317, 0.141, 0.081), 0.022, 0.613, cloth="linen"
)
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Doorman", (0.203, 0.134, 0.069), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Muttonchops", (0.461, 0.343, 0.236), 0.037, 0.418)
ash = surface("Iron hair", (0.081, 0.047, 0.031))
beard = surface("Ash curls", (0.731, 0.61, 0.496), 0.086, 0.531)
gold = surface("Spool rim", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Furnace", (0.127, 0.012, 0.005), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.392, 0.231, 0.119), 0.088, 0.623, cloth="linen")
silk = surface("Old letter", (0.649, 0.482, 0.289), 0.092, 0.608, cloth="linen")
blue = surface("Tanned", (0.094, 0.032, 0.011), 0.079, 0.663, cloth="linen")
smoke = surface("Cold kiln", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Wax", (0.224, 0.007, 0.002), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Coke", (0.948, 0.061, 0.003), 0.191, 0.349, 1.744)
spark = surface("Coals", (0.93, 0.441, 0.048), 0.061, 0.243, 2.732)
brass = surface("Hospice", (0.301, 0.149, 0.053), 0.776, 0.358, cloth="iron")
coal = surface("Anthracite", (0.011, 0.007, 0.009), 0.183, 0.591, cloth="iron")
lens = surface("Furnace image", (0.176, 0.026, 0.004), 0.251, 0.113, 0.309)
ember = surface("Brands", (0.457, 0.037, 0.002), 0.183, 0.613, 0.771)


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
        (-0.03, 0.069, 0.084, 0.06),
        (-0.003, 0.108, 0.131, 0.029),
        (0.052, 0.125, 0.127, 0.013),
        (0.116, 0.137, 0.146, -0.002),
        (0.19, 0.139, 0.144, -0.006),
        (0.244, 0.117, 0.117, -0.012),
        (0.281, 0.084, 0.086, -0.01),
        (0.3, 0.046, 0.047, -0.008),
        (0.306, 0.021, 0.024, -0.003),
        (0.307, 0.001, 0.002, 0),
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
        - 0.008 * g(a, 0.073, 0.022) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.013 * g(a, 0.037, 0.027) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.036 * g(x, 0, 0.026) * g(z, 0.102, 0.049)
        + 0.034 * g(x, 0, 0.026) * g(z, 0.065, 0.017)
        + 0.022 * g(a, 0.028, 0.018) * g(z, 0.068, 0.009)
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
z = -0.042 + 0.349 * ty / n
x = np.asarray([breadth(-0.042 + 0.349 * i / n)[0] for i in range(n)])[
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
pigment[:, :, :3] = np.array([0.617, 0.406, 0.314])[None, None, :] * (
    1 + 0.139 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.447 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.397 + 0.198 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.819, 0.329, 0.216],
)
wash(
    0.593 * np.exp(-((a / 0.023) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.773, 0.272, 0.221],
)
wash(0.217 + 0.174 * grit + 0.073 * np.sin(177 * x + 3 * z), [0.071, 0.049, 0.041])
pic = bpy.data.images.new("Ash pits", width=n, height=n)
pic.pixels.foreach_set(pigment.ravel())
pic.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = pic
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
grid(
    92,
    117,
    lambda t, v: (skull(-0.042 + 0.349 * t, (v - 0.5) * tau), face, (v, t)),
    flush,
)
for s in sides:
    c = skin_at(s * 0.024, 0.057, 0.0008)
    oval(c, X * 0.009, Y * 0.0027, Z * 0.0027, crease, face, 12, 7)
for i in range(6):

    def furrow(t):
        return skin_at(
            0.154 * (t - 0.5),
            0.205 + 0.008 * i + 0.004 * sin(11 * t) + 0.003 * cos(19 * t + i),
            0.00041,
        )

    line(furrow, lambda t: 0.0013 * sin(pi * t), face, shade, 31, 5)
    line(
        lambda t: furrow(t) + Z * 0.0023,
        lambda t: 0.0018 * sin(pi * t),
        face,
        skin,
        31,
        5,
    )
for i in range(127):
    p = skull(rand(0.133, 0.297), rand(-2.14, 2.14))
    stud(p, rand(0.0007, 0.0027), face, shade, 5)


def mouth(t):
    return skin_at(
        0.116 * (t - 0.5), 0.016 + 0.011 * sin(pi * t) - 0.004 * cos(t * 7), 0.0046
    )


for j in sides:
    line(
        lambda t: mouth(t) + Z * 0.0068 * j,
        lambda t: 0.0064 * sin(pi * t),
        face,
        rose,
        32,
        8,
    )
line(mouth, lambda t: 0.0049 * sin(pi * t), face, crease, 26, 7)
for i in (0.267, 0.386, 0.744):
    oval(
        mouth(i) + Z * 0.0017 + F * 0.0036,
        X * 0.004,
        Y * 0.0026,
        Z * 0.003,
        lace,
        face,
        10,
        6,
    )
for s in sides:
    p = head + X * s * 0.133 + Z * 0.089
    oval(p, X * 0.036, Y * 0.024, Z * 0.053, skin, face, 17, 11)
    oval(p + F * 0.022, X * 0.021, Y * 0.009, Z * 0.037, shade, face, 15, 9)
    loop(p + F * 0.024, X * 0.027, Z * 0.047, 0.006, face, skin)
    # Convex amber eyes reflect tiny individual tongues of the hearth.
    c = head + V((0.073 * s, -0.143, 0.142))
    n = (F + X * s * 0.334).normalized()
    u = Z.cross(n)
    oval(c, u * 0.077, n * 0.043, Z * 0.077, brass, face, 31, 17)
    for z, r, m in ((0.013, 0.073, gray), (0.027, 0.069, rim), (0.036, 0.063, soot)):
        loop(c + n * z, u * r, Z * r, 0.007, face, m, 36, 7)
    oval(c + n * 0.025, u * 0.066, n * 0.037, Z * 0.066, lens, face, 36, 19)

    def dome(x, z):
        return (
            c
            + u * x
            + Z * z
            + n * (0.025 + 0.037 * sqrt(max(0, 1 - (x * x + z * z) / 0.066**2)))
        )

    for j in range(12):
        a = tau * j / 12
        stud(
            c + n * 0.034 + u * 0.071 * sin(a) + Z * 0.071 * cos(a),
            0.0047,
            face,
            gold,
            8,
        )
    for j in range(13):
        x = 0.0061 * (j - 6)
        l = rand(0.004, 0.033)
        line(
            lambda t: dome(
                x + 0.0016 * sin(8 * t + j), -0.036 + l * t + 0.153 * abs(x)
            ),
            lambda t: 0.0031 * (1 - t * t),
            face,
            light if j % 3 == 1 else ember,
            9,
            5,
        )
        if j % 3 == 1:
            line(
                lambda t: dome(x, -0.032 + 0.5 * t * l) + n * 0.003,
                lambda t: 0.0017 * (1 - t),
                face,
                spark,
                8,
                4,
            )
    stud(dome(-0.017, 0.024), 0.006, face, glint, 11)
    line(lambda t: dome(0.031 + 0.011 * t, 0.039 - 0.02 * t), 0.0016, face, lace, 12)
    arc(
        [
            c - X * s * 0.059,
            head + F * 0.183 + Z * 0.171,
            head + X * 0.024 * s + F * 0.194 + Z * 0.142,
        ],
        0.009,
        face,
        gold,
    )
    arc(
        [
            c + X * 0.068 * s,
            head + X * 0.146 * s + F * 0.044 + Z * 0.139,
            head + X * 0.129 * s + Y * 0.076 + Z * 0.151,
        ],
        0.014,
        face,
        leather,
    )
    w = group(f"Brow.{s}")
    for j in range(46):
        p = skin_at(s * rand(0.017, 0.087), 0.221 + rand(-0.009, 0.008), -0.002)
        brow = head + V((p.x, -0.152, p.z - head.z))
        arc(
            [
                p,
                brow,
                brow + X * s * 0.023 + F * 0.022,
                brow + X * s * 0.061 + F * 0.024 - Z * 0.008,
                brow + X * s * rand(0.081, 0.121) + F * 0.017 + Z * rand(-0.016, 0.014),
            ],
            lambda t: 0.0041 * (1 - t**2),
            lambda t: mix("Head", f"Brow.{s}", ease(t * 3.4)),
            rng.choice([silver, ash, beard]),
            18,
            6,
        )
    for j in range(31):
        p = skin_at(s * rand(0.003, 0.051), rand(0.036, 0.052), 0.002)
        arc(
            [
                p,
                p + X * s * 0.017 + F * 0.003,
                p + X * s * rand(0.029, 0.057) + Y * 0.023 - Z * 0.031,
            ],
            lambda t: 0.0032 * (1 - t),
            face,
            rng.choice([ash, silver, beard]),
            11,
            4,
        )
    for j in range(78):
        p = skull(rand(0.021, 0.103), s * rand(0.681, 1.584))
        d = rand(0.019, 0.106)
        v = rand(0.014, 0.069)
        l = rand(0.09, 0.184)

        def lock(t):
            return p + V(
                (
                    s * (t * d + 0.009 * sin(t * 16 + j)),
                    -t * v + 0.014 * cos(t * 14 + j),
                    -0.989 * t * l + 0.007 * cos(t * 19 + j),
                )
            )

        line(
            lock,
            lambda t: 0.006 * (1 - 0.96 * t**2),
            lambda t: mix("Head", f"Whisker.{s}", ease((t - 0.169) / 0.461)),
            rng.choice([beard, silver, ash]),
            22,
            5,
        )
for i in range(66):
    p = skin_at(rand(-0.042, 0.042), rand(-0.027, -0.01), 0.001)
    arc(
        [p, p + F * 0.011, p + F * 0.008 - Z * rand(0.014, 0.049)],
        lambda t: 0.0033 * (1 - t),
        face,
        rng.choice([silver, ash]),
        6,
        4,
    )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.031 - 0.109 * t, 1.473 + 0.349 * t)),
    lambda t: 0.141 - 0.041 * t + 0.009 * cos(21 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.344) / 0.529)),
    skin,
    27,
    27,
)


def trunk(t, q):
    z, x, y = profile(
        [
            (0.759, 0.381, 0.303),
            (0.984, 0.379, 0.313),
            (1.193, 0.344, 0.307),
            (1.418, 0.331, 0.257),
            (1.557, 0.282, 0.193),
            (1.641, 0.151, 0.136),
        ],
        t,
    )
    a = tau * q
    r = 0.014 * cos(19 * a + 7 * t) + 0.009 * sin(27 * t + 24 * a)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a) - 0.041 * t,
            z + 0.061 * cos(9 * a) * max(0, 1 - 5 * t),
        )
    )


def wear(t):
    return mix("Root", "Chest", ease((t - 0.297) / 0.356))


grid(33, 86, lambda t, q: (trunk(t, q), wear(t), (q, t)), cloth)


def apron(t, q):
    z, x, y = profile(
        [
            (0.531, 0.403, 0.351),
            (0.841, 0.414, 0.344),
            (1.016, 0.396, 0.364),
            (1.199, 0.367, 0.351),
            (1.399, 0.271, 0.314),
            (1.494, 0.233, 0.301),
        ],
        t,
    )
    a = (q - 0.5) * (2.589 - 0.826 * t)
    r = 0.008 * cos(11 * a + 7 * t) + 0.008 * sin(19 * t + 10 * a)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a) - 0.051 * t,
            z
            + (0.059 * sin(a * 11) + 0.079 * a + 0.021 * cos(133 * q))
            * max(0, 1 - 5 * t),
        )
    )


def hang(t):
    if t < 0.437:
        return mix("Apron", "Root", ease((t - 0.167) / 0.251))
    return mix("Root", "Chest", ease((t - 0.479) / 0.284))


grid(34, 63, lambda t, q: (apron(t, q), hang(t), (q, t)), blue)
for q in (0, 0.046, 0.943, 1):
    line(lambda t: apron(t, q), 0.007, hang, leather, 44, 6)
    for j in range(13):
        stud(apron(0.113 + 0.067 * j, q), 0.005, hang(0.113 + 0.067 * j), gold)
for i in range(57):
    p = apron(0.003, i / 57)
    arc(
        [p, p - Z * 0.021, p + X * 0.011 - Z * rand(0.034, 0.066)],
        0.0027,
        hang(0.003),
        wood,
        6,
        4,
    )
for x, y in ((0.16, 0.31), (0.511, 0.776), (0.693, 0.231)):

    def darn(t, q):
        return apron(x + 0.121 * t, y + 0.131 * q) + F * 0.007

    grid(9, 9, lambda t, q: (darn(t, q), hang(x + 0.121 * t), (t, q)), leather)
    for j in range(6):
        for s in (0, 1):
            line(
                lambda q: darn(s + 0.184 * (q - 0.5), 0.174 * j) + F * 0.007,
                0.0021,
                hang(x + 0.121 * s),
                lace,
                6,
                4,
            )
for s in sides:
    c = apron(0.976, 0.5 + 0.376 * s)
    arc(
        [
            c,
            V((0.201 * s, -0.219, 1.553)),
            V((0.207 * s, 0.016, 1.634)),
            V((0.166 * s, 0.239, 1.457)),
            V((0.147 * s, 0.281, 0.949)),
        ],
        0.034,
        body,
        leather,
        39,
        9,
    )
    for i in range(2):

        def hose(t):
            return path(
                [
                    c - X * s * (0.041 + 0.046 * i),
                    V((0.156 * s, -0.246, 1.599)),
                    V((0.223 * s, 0.021, 1.693 + 0.056 * i)),
                    V((0.263 * s, 0.254, 1.551)),
                    V((0.184 * s, 0.296, 1.173)),
                    V((0.231 * s, 0.174, 1.031)),
                ],
                t,
            )

        line(hose, 0.021, body, gray, 43, 9)
        for j in range(21):
            t = 0.013 + 0.047 * j
            ring(hose(t), hose(t + 0.015) - hose(t), 0.024, body, brass, 0.006, 12)
    p = V((0.164 * s, 0.251, 1.378))
    line(lambda t: p + Z * (t - 0.5) * 0.436, 0.099, body, wood, 7, 21)
    for j in range(6):
        ring(p + Z * (j * 0.081 - 0.203), Z, 0.103, body, gold, 0.012)
    stud(p + Z * 0.206, 0.068, body, brass)
for i in range(3):
    line(
        lambda q: V(
            (
                0.404 * sin(q * tau),
                -0.355 * cos(q * tau) - 0.052 * cos(q * tau) ** 2,
                0.922 + 0.023 * i + 0.084 * sin(q * tau),
            )
        ),
        0.021,
        hip,
        leather,
        54,
        6,
    )
for j in range(7):
    a = 2.09 + j * 0.346
    c = V(
        (0.404 * sin(a), -0.355 * cos(a) - 0.052 * cos(a) ** 2, 0.941 + 0.084 * sin(a))
    )
    n = V((sin(a), -cos(a), 0))
    arc(
        [
            c - n * 0.071 + Z * 0.044,
            c + n * 0.011 + Z * 0.054,
            c + n * 0.021,
            c + n * 0.011 - Z * 0.054,
            c - n * 0.071 - Z * 0.044,
        ],
        0.011,
        hip,
        blue,
        12,
        6,
    )
    stud(c + n * 0.03, 0.008, hip, brass)


def panel(c, x, y, z, w, m):
    for u, v, d in (
        (X * x, Y * y, Z * z),
        (Y * y, Z * z, X * x),
        (Z * z, X * x, Y * y),
    ):
        for s in sides:
            grid(
                4,
                4,
                lambda t, q: (c + u * (2 * t - 1) + v * (2 * q - 1) + d * s, w, (q, t)),
                m,
                s < 0,
            )


def mail(c, r, w):
    panel(c, r, 0.006, 0.726 * r, w, silk)
    for s in sides:
        line(
            lambda t: c + F * 0.007 + X * r * t * s + Z * (0.73 * t - 0.061) * r,
            0.002,
            w,
            wood,
            6,
            4,
        )
    oval(c + F * 0.012, X * 0.187 * r, Y * 0.006, Z * 0.179 * r, red, w, 14, 7)
    loop(c + F * 0.017, X * 0.122 * r, Z * 0.119 * r, 0.0016, w, gold, 15)


w = group("Pouch")
p = bag + V((-0.077, -0.081, -0.117))
panel(p, 0.143, 0.081, 0.146, w, leather)
for j in range(4):
    c = bag + V((-0.063 + 0.042 * j, 0.012, 0.01))
    b = group(f"Post.{j}")
    mail(c + V((-0.057, -0.079 - 0.011 * j, 0.023 + 0.029 * j)), 0.076, b)
for q in (-1, 1):
    arc(
        [
            bag,
            p + V((q * 0.134, -0.081, 0.161)),
            p + V((q * 0.136, -0.087, -0.136)),
            p + V((0, -0.087, -0.136)),
        ],
        0.014,
        w,
        blue,
    )
for i in range(7):
    stud(p + V((0.121 - 0.041 * i, -0.087, 0.094)), 0.007, w, gold)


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
    sleeve(a, k, 0.153, 0.112, w, wool)
    for j in range(4):
        ring(a.lerp(k, 0.6 + 0.119 * j), h - k, 0.13 - 0.003 * j, w, wool, 0.019, 23)
    w = group(f"Shin.{s}")
    if s < 0:
        sleeve(k, h, 0.127, 0.089, w, leather)
        for i in range(4):
            ring(k.lerp(h, 0.241 + 0.231 * i), h - k, 0.127 - 0.007 * i, w, wood, 0.021)
    else:
        for j in range(5):
            d = X * 0.071 * cos(j * tau / 5) + Y * 0.071 * sin(j * tau / 5)
            line(lambda t: k.lerp(h, t) + d * (1 - 0.389 * t), 0.017, w, brass, 11, 11)
        for i in range(5):
            ring(
                k.lerp(h, 0.07 + 0.216 * i), h - k, 0.086 - 0.007 * i, w, rim, 0.011, 21
            )
        for p in (k, h):
            stud(p, 0.083, w, gray, 14)
        b = group("Cog")
        loop(wheel, X * 0.081, Z * 0.081, 0.016, b, iron)
        for i in range(16):
            d = X * 0.097 * sin(i * pi / 8) + Z * 0.097 * cos(i * pi / 8)
            if i % 2 == 0:
                line(lambda t: wheel + d * t, 0.009, b, gold, 6)
            stud(wheel + d, 0.009, b, iron, 6)
        stud(wheel + F * 0.011, 0.029, b, brass, 14)
    w = group(f"Foot.{s}")
    u = (F + 0.164 * X * s).normalized()
    v = Z.cross(u)
    for d in ((0,) if s < 0 else sides):

        def hoof(t, q):
            z, r, x, y = profile(
                [
                    (0.00021, 0.119, 0.191, 0.087),
                    (0.024, 0.121, 0.194, 0.086),
                    (0.097, 0.109, 0.171, 0.069),
                    (0.169, 0.093, 0.09, 0.029),
                    (0.214, 0.044, 0.053, 0.016),
                    (0.222, 0.001, 0.002, 0.01),
                ],
                t,
            )
            a = tau * q
            return (
                h
                + Z * (z - 0.166)
                + u * (x * sin(a) + y)
                + v
                * (r * cos(a) * (0.47 if d else 1) + d * r * (0.578 + 0.137 * sin(a)))
            )

        grid(26, 32, lambda t, q: (hoof(t, q), w, (q, t)), gray if d else leather)
        grid(
            4,
            29,
            lambda t, q: (hoof(0, q).lerp(h + u * 0.087 - Z * 0.1658, t), w, (q, t)),
            soot,
        )
        line(lambda q: hoof(0.126, q), 0.009, w, soot, 29, 7)
    ring(h, Z, 0.116, w, wood, 0.021)
    for j in range(7):
        stud(h + F * 0.119 + X * (j - 3) * 0.022, 0.009, w, brass)
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.136, 0.101, w, cloth)
    u, v = axes(k - a)

    def puff(t, q):
        r = 0.141 + 0.013 * cos(11 * t + 17 * tau * q) + 0.012 * sin(18 * t + 17 * q)
        return a.lerp(k, 0.127 + 0.657 * t) + r * (u * cos(q * tau) + v * sin(q * tau))

    grid(28, 57, lambda t, q: (puff(t, q), w, (q, t)), cloth)
    for j in range(4):
        line(lambda q: puff(0.746 + 0.069 * j, q), 0.011, w, smoke, 49, 6)
    for j in range(19):
        p = puff(0.993, j / 19)
        arc([p, p - Z * 0.026, p - Z * rand(0.033, 0.093) + Y * 0.021], 0.003, w, cloth)
    w = group(f"Forearm.{s}")
    if s < 0:
        fn = sleeve(k, h, 0.096, 0.067, w, skin)
        for j in range(5):
            ring(k.lerp(h, 0.061 * j), h - k, 0.127 - 0.006 * j, w, cloth, 0.022, 23)
        for j in range(117):
            stud(fn(rand(0.347, 0.946), rand(0, 1)), rand(0.001, 0.0046), w, shade, 5)
        w = group("Hand.-1")
        oval(h, X * 0.094, Y * 0.043, Z * 0.087, skin, w, 22, 12)
        for j in range(4):
            p = h + Z * (0.036 * j - 0.053)
            pts = [
                p + X * 0.029,
                p + X * 0.089 + F * 0.027,
                p + X * 0.157 + F * 0.013,
                p + X * 0.186 + Y * 0.016,
            ]
            arc(pts, lambda t: 0.021 - 0.007 * t, w, skin, 16, 8)
            oval(pts[-1], X * 0.016, Y * 0.013, Z * 0.014, skin, w, 11, 7)
            oval(pts[-1] + F * 0.011, X * 0.011, Y * 0.003, Z * 0.009, cloth, w, 9, 5)
            line(
                lambda t: pts[2] + F * 0.017 + Z * 0.019 * (t - 0.5),
                0.0018,
                w,
                shade,
                7,
                4,
            )
        arc(
            [h - X * 0.037, h + Z * 0.067 + F * 0.019, h + X * 0.076 + Z * 0.107],
            0.023,
            w,
            skin,
        )
        for j in range(6):
            mail(
                letters
                + V((0.016 * cos(j * 7), 0.013 * j - 0.027, 0.029 * sin(j * 8))),
                0.141,
                w,
            )
        mail(letters + Z * 0.104 + Y * 0.029, 0.111, group("Seal"))
        for i in sides:
            loop(letters + X * i * 0.067, Y * 0.078, Z * 0.171, 0.005, w, wood, 22)
    else:
        stud(k, 0.098, w, brass, 21)
        for i in sides:
            d = X * 0.049 * i
            line(lambda t: k.lerp(h, t) + d, 0.016, w, brass, 9, 12)
            stud(h + d, 0.031, w, gold, 13)
            for j in range(3):
                ring(k.lerp(h, 0.127 + 0.387 * j) + d, h - k, 0.023, w, gray, 0.008)
        for i in range(4):
            ring(k.lerp(h, 0.053 + 0.079 * i), h - k, 0.088 - 0.008 * i, w, gold, 0.009)
        line(lambda t: k.lerp(h, t * 0.383), 0.071, w, iron, 9, 19)
w = group("Hand.1")


def bowl(t, q):
    a = tau * q
    z, r = profile(
        [(0.083, 1), (0.011, 0.949), (-0.031, 0.861), (-0.047, 0.741), (-0.04, 0.012)],
        t,
    )
    return tray + V(
        (
            0.176 * r * cos(a) / (0.018 + cos(a) ** 2) ** 0.424,
            0.224 * r * sin(a) / (0.018 + sin(a) ** 2) ** 0.424,
            z,
        )
    )


grid(19, 42, lambda t, q: (bowl(t, q), w, (q, t)), gray)
line(lambda q: bowl(0.016, q), 0.011, w, soot, 47, 7)
for i in range(14):
    stud(bowl(0.221, i / 14), 0.006, w, brass)
for i in range(48):
    p = tray + V((rand(-0.133, 0.133), rand(-0.173, 0.173), rand(0.011, 0.073)))
    d = rand(0.023, 0.048)
    oval(p, X * d, Y * 0.87 * d, Z * d, rng.choice([coal, coal, ember]), w, 7, 5)
for i in range(6):
    a = tau * i / 6
    c = tray + V((0.099 * sin(a), 0.103 * cos(a), 0.091))
    w = group(f"Coal.{i}")
    oval(c, X * 0.057, Y * 0.047, Z * 0.053, coal, w, 8, 5)
    arc(
        [
            c - X * 0.041 + F * 0.036,
            c + F * 0.047 + Z * 0.013,
            c + Z * 0.047 + F * 0.023,
            c + X * 0.014 + Z * 0.053,
        ],
        0.0038,
        w,
        light,
    )
    stud(c + F * 0.047, 0.006, w, spark)
w = group("Burn")
for i in range(17):
    a = i * tau / 17
    r = rand(0.023, 0.053)
    d = X * cos(a) + Z * sin(a)
    line(lambda t: spark_origin + d * t * r, 0.003, w, light, 6)
    stud(spark_origin + d * r, 0.005, w, spark)
mesh.finish("Letter Kiln")


def pose(name, t, p, key, beat):
    def fire(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    gait = float(name == "Move")
    read = fire(2, 13, 16, 27)
    weigh = fire(11, 22, 27, 36)
    draw = fire(22, 34, 38, 46)
    send = fire(34, 46, 51, 67)
    fly = fire(38, 48, 48, 65)
    gather = fire(51, 67, 72, 87)
    hit = beat("Hit", 0.011, 0.143, 0.213, 0.471)
    clutch = beat("Hit", 0.156, 0.416, 0.591, 0.953)
    wave = beat("Victory", 0.021, 0.207, 0.271, 0.413)
    listen = beat("Victory", 0.266, 0.439, 0.534, 0.739)
    give = beat("Victory", 0.503, 0.732, 0.844, 0.987)
    drop = beat("Yield", 0.019, 0.456)
    grieve = beat("Yield", 0.316, 0.957)
    off = V(
        (
            0.033 * sin(p)
            - 0.077 * gait * cos(p)
            - 0.071 * read
            + 0.083 * weigh
            + 0.114 * draw
            - 0.144 * send
            + 0.114 * gather
            - 0.106 * hit
            + 0.103 * clutch
            - 0.079 * wave
            + 0.124 * listen
            - 0.113 * give
            + 0.161 * drop
            - 0.087 * grieve,
            0.023 * cos(p)
            - 0.054 * gait
            - 0.041 * read
            - 0.076 * weigh
            + 0.059 * draw
            - 0.141 * send
            + 0.071 * gather
            + 0.103 * hit
            - 0.087 * clutch
            + 0.044 * wave
            - 0.097 * listen
            - 0.133 * give
            + 0.107 * drop
            - 0.136 * grieve,
            -0.046
            + 0.024 * cos(p)
            - 0.079 * gait
            - 0.036 * gait * cos(2 * p)
            - 0.039 * read
            - 0.061 * weigh
            + 0.019 * draw
            - 0.161 * send
            - 0.061 * gather
            - 0.089 * hit
            - 0.136 * clutch
            + 0.017 * wave
            - 0.061 * listen
            - 0.103 * give
            - 0.119 * drop
            - 0.143 * grieve,
        )
    )
    key("Root", Q(), off)
    sway = (
        0.086 * sin(p)
        - 0.196 * gait * cos(p)
        - 0.169 * read
        + 0.174 * weigh
        + 0.214 * draw
        - 0.291 * send
        + 0.216 * gather
        - 0.263 * hit
        + 0.211 * clutch
        - 0.163 * wave
        + 0.247 * listen
        - 0.196 * give
        + 0.247 * drop
        - 0.193 * grieve
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + gait * (
            0.164 * F * cos(phase)
            + (0.109 if s > 0 else 0.167) * Z * max(0, sin(phase)) ** 2
        )
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.216 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        if s > 0:
            key(
                "Cog",
                Q(
                    Y,
                    0.117 * sin(p)
                    + 1.677 * gait * cos(p)
                    - 2.167 * off.z
                    + 0.467 * send
                    - 0.133 * hit
                    + 0.143 * listen
                    - 0.361 * grieve,
                ),
            )
    key(
        "Pouch",
        Q(
            Y,
            0.176
            + 0.426 * sway
            + 0.109 * gait
            + 0.163 * clutch
            + 0.216 * give
            + 0.251 * grieve,
        )
        @ Q(
            X,
            -0.194
            + 0.077 * sin(p)
            - 0.135 * gait
            - 0.194 * send
            - 0.173 * hit
            - 0.241 * clutch
            - 0.211 * listen
            - 0.217 * give
            - 0.348 * drop
            - 0.109 * grieve,
        ),
    )
    key(
        "Apron",
        Q(Y, 0.247 * sway)
        @ Q(
            X,
            -0.036
            + 0.067 * sin(p)
            - 0.097 * gait
            - 0.131 * weigh
            - 0.219 * send
            - 0.161 * hit
            - 0.139 * clutch
            - 0.107 * listen
            - 0.211 * give
            - 0.193 * drop
            - 0.294 * grieve,
        ),
    )
    for j in range(4):
        key(
            f"Post.{j}",
            Q(Y, 0.123 * sin(2 * p + j) + 0.619 * sway)
            @ Q(
                X,
                0.133 * cos(p + j)
                + 0.166 * gait
                + 0.164 * read
                + 0.279 * send
                - 0.267 * hit
                + 0.131 * clutch
                + 0.137 * give
                - 0.106 * drop,
            ),
        )
    bend = Q(
        Z,
        -0.087
        + 0.111 * cos(p)
        - 0.226 * gait * cos(p)
        - 0.231 * read
        + 0.317 * weigh
        + 0.443 * draw
        - 0.467 * send
        + 0.297 * gather
        - 0.361 * hit
        + 0.223 * clutch
        + 0.316 * wave
        - 0.274 * listen
        + 0.407 * give
        - 0.217 * grieve,
    ) @ Q(
        X,
        0.074
        + 0.041 * sin(p)
        + 0.149 * gait
        + 0.147 * read
        + 0.166 * weigh
        - 0.231 * draw
        + 0.297 * send
        - 0.19 * gather
        - 0.227 * hit
        + 0.317 * clutch
        - 0.179 * wave
        + 0.213 * listen
        + 0.237 * give
        + 0.143 * drop
        + 0.31 * grieve,
    )
    key("Chest", bend)
    nod = (
        Q(
            Z,
            0.111
            + 0.211 * sin(p)
            + 0.173 * gait * cos(p)
            - 0.246 * read
            + 0.197 * weigh
            - 0.411 * draw
            + 0.386 * send
            + 0.227 * gather
            + 0.469 * hit
            - 0.316 * clutch
            - 0.411 * wave
            - 0.249 * listen
            - 0.271 * give
            + 0.227 * grieve,
        )
        @ Q(
            X,
            -0.159
            + 0.077 * cos(p)
            - 0.119 * gait
            + 0.246 * read
            + 0.217 * weigh
            - 0.149 * draw
            - 0.197 * send
            + 0.211 * gather
            + 0.166 * hit
            + 0.123 * clutch
            - 0.161 * wave
            + 0.134 * listen
            - 0.106 * give
            + 0.137 * drop
            + 0.107 * grieve,
        )
        @ Q(Y, -0.573 * sway)
    )
    key("Head", nod)
    for s, (a, k, h) in arms.items():
        key(
            f"Brow.{s}",
            Q(
                Y,
                s
                * (
                    0.131 * sin(2 * p + s)
                    + 0.091 * gait
                    + 0.127 * read
                    - 0.197 * weigh
                    + 0.327 * draw
                    - 0.261 * send
                    + 0.129 * gather
                    + 0.289 * hit
                    - 0.139 * clutch
                    + 0.197 * wave
                    + 0.13 * listen
                    - 0.167 * give
                    + 0.263 * grieve
                ),
            ),
        )
        key(
            f"Whisker.{s}",
            Q(Y, 0.123 * s * cos(2 * p) + 0.781 * sway)
            @ Q(
                X,
                0.117 * sin(p)
                + 0.149 * gait
                - 0.174 * read
                + 0.277 * send
                - 0.316 * hit
                + 0.116 * clutch
                + 0.147 * listen
                - 0.147 * wave
                + 0.176 * give
                + 0.199 * drop,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    0.021 * sin(p)
                    - 0.093 * gait
                    - 0.157 * read
                    - 0.119 * weigh
                    + 0.041 * draw
                    - 0.237 * send
                    + 0.134 * gather
                    - 0.209 * hit
                    + 0.047 * clutch
                    - 0.347 * wave
                    - 0.114 * listen
                    - 0.071 * give
                    - 0.231 * drop
                    + 0.114 * grieve,
                    -0.066 * gait * cos(p)
                    - 0.179 * read
                    + 0.039 * weigh
                    + 0.087 * draw
                    + 0.117 * send
                    - 0.163 * gather
                    + 0.16 * hit
                    - 0.163 * clutch
                    + 0.107 * wave
                    - 0.069 * listen
                    - 0.269 * give
                    - 0.043 * drop
                    - 0.173 * grieve,
                    0.021 * sin(p)
                    - 0.043 * gait
                    + 0.147 * read
                    - 0.17 * weigh
                    + 0.033 * draw
                    - 0.064 * send
                    - 0.231 * gather
                    + 0.173 * hit
                    - 0.073 * clutch
                    + 0.384 * wave
                    + 0.113 * listen
                    - 0.237 * give
                    - 0.271 * drop
                    + 0.106 * grieve,
                )
            )
            q = (
                Q(
                    Z,
                    0.411 * sway
                    + 0.167 * read
                    - 0.113 * weigh
                    + 0.291 * draw
                    - 0.249 * send
                    + 0.143 * hit
                    - 0.167 * clutch
                    - 0.341 * wave
                    + 0.116 * listen
                    + 0.211 * give
                    - 0.173 * grieve,
                )
                @ Q(
                    X,
                    -0.106
                    + 0.114 * cos(p)
                    + 0.113 * gait
                    - 0.414 * read
                    + 0.129 * weigh
                    - 0.311 * draw
                    + 0.337 * send
                    - 0.347 * hit
                    + 0.271 * clutch
                    - 0.184 * wave
                    - 0.316 * listen
                    + 0.373 * give
                    + 0.437 * drop
                    - 0.171 * grieve,
                )
                @ Q(
                    Y,
                    -0.243
                    + 0.691 * sway
                    + 0.33 * read
                    - 0.19 * send
                    + 0.246 * hit
                    - 0.277 * wave
                    + 0.447 * give,
                )
            )
            key(
                "Seal",
                Q(
                    X,
                    0.117 * sin(2 * p)
                    + 0.143 * gait
                    + 0.251 * read
                    - 0.161 * draw
                    + 0.281 * send
                    - 0.19 * hit
                    + 0.117 * clutch
                    - 0.279 * wave
                    + 0.29 * give
                    + 0.169 * grieve,
                ),
            )
        else:
            target = h + V(
                (
                    0.017 * cos(p)
                    + 0.036 * gait
                    - 0.074 * read
                    - 0.168 * weigh
                    + 0.039 * draw
                    - 0.397 * send
                    + 0.113 * gather
                    + 0.031 * hit
                    - 0.123 * clutch
                    - 0.073 * wave
                    + 0.101 * listen
                    - 0.143 * give
                    - 0.074 * drop
                    - 0.09 * grieve,
                    0.098 * gait * cos(p)
                    + 0.139 * read
                    - 0.157 * weigh
                    + 0.241 * draw
                    - 0.244 * send
                    + 0.264 * gather
                    + 0.117 * hit
                    - 0.179 * clutch
                    + 0.067 * wave
                    + 0.137 * listen
                    - 0.114 * give
                    - 0.117 * drop
                    + 0.134 * grieve,
                    0.031 * cos(p)
                    + 0.093 * gait
                    - 0.173 * read
                    + 0.166 * weigh
                    + 0.297 * draw
                    + 0.014 * send
                    - 0.266 * gather
                    + 0.143 * hit
                    - 0.124 * clutch
                    + 0.217 * wave
                    - 0.113 * listen
                    + 0.064 * give
                    - 0.224 * drop
                    - 0.144 * grieve,
                )
            )
            q = (
                Q(
                    Z,
                    0.097 * sin(p)
                    - 0.421 * read
                    - 0.211 * weigh
                    + 0.343 * draw
                    - 0.173 * send
                    + 0.294 * gather
                    - 0.361 * hit
                    + 0.134 * clutch
                    - 0.241 * wave
                    + 0.147 * listen
                    - 0.196 * give
                    + 0.071 * grieve,
                )
                @ Q(
                    X,
                    0.067 * sin(p)
                    + 0.107 * gait
                    + 0.131 * read
                    - 0.257 * weigh
                    - 0.471 * draw
                    + 0.414 * send
                    + 0.169 * gather
                    - 0.316 * hit
                    + 0.171 * clutch
                    - 0.127 * wave
                    + 0.193 * listen
                    + 0.147 * give
                    + 0.278 * grieve,
                )
                @ Q(Y, 0.413 * sway)
            )
            for i in range(6):
                key(
                    f"Coal.{i}",
                    Q(
                        X,
                        0.131 * cos(p + i)
                        + 0.166 * gait
                        + 0.217 * weigh
                        - 0.177 * draw
                        + 0.89 * send
                        + 0.431 * hit
                        - 0.161 * clutch
                        + 0.257 * wave
                        - 0.314 * grieve,
                    ),
                    Z
                    * (
                        0.009 * sin(2 * p + i)
                        + 0.013 * gait
                        + 0.017 * weigh
                        + 0.029 * draw
                        + 0.114 * fly * (0.69 + 0.249 * cos(i))
                        + 0.051 * hit
                        + 0.036 * wave
                    ),
                )
            key(
                "Burn",
                Q(Y, 0.171 * sin(p) + 0.471 * sway + 3.49 * fly),
                (
                    q.inverted() @ (V((0, -2.317, 0.907)) - target - off)
                    - (spark_origin - h)
                )
                * fly,
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.617 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
