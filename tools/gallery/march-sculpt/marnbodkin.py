"""Marn Bodkin. Wake.
Blender 4.3.2 -- marnbodkin.py -- marn_bodkin/model.glb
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
rng = random.Random(8321)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Marn Bodkin", bpy.data.armatures.new("Debtor"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.099, 1.748))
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
    k = V((0.151 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.194 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.206 * s, 0.019, 1.527))
    k = V((-0.423, -0.061, 1.23)) if s < 0 else V((0.413, -0.013, 1.253))
    h = V((-0.392, -0.316, 1.567)) if s < 0 else V((0.462, -0.321, 1.033))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    p = head + V((s * 0.089, 0.037, 0.189))
    joint(f"Tuft.{s}", p, p + X * s * 0.061 - Z * 0.094, "Head")
joint("Coat", V((0, 0, 1.147)), V((0, 0, 0.689)), "Root")
hank = V((-0.213, -0.149, 1.112))
joint("Lace", hank, hank - Z * 0.166, "Root")
joint("Corner", hank - Z * 0.166, hank - Z * 0.299, "Lace")
coin = arms[-1][2] + V((0.104, -0.043, 0.113))
joint("Penny", coin, coin + F * 0.119, "Hand.-1")
seat = arms[1][2] + V((0.153, 0.031, 0.067))
joint("Stool", arms[1][2], seat, "Hand.1")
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
            if label == "Fever":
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


skin = mesh.front = surface("Fever", (0.44, 0.243, 0.144), 0.022, 0.613, cloth="linen")
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Haze", (0.117, 0.137, 0.149), 0.109, 0.357)
glint = surface("Hazers", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Ringlet", (0.339, 0.173, 0.071), 0.037, 0.418)
ash = surface("Cold umber", (0.147, 0.069, 0.024))
beard = surface("Highlights", (0.553, 0.341, 0.153), 0.086, 0.531)
gold = surface("Mint", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Sunday best", (0.093, 0.011, 0.027), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.573, 0.419, 0.283), 0.088, 0.623, cloth="linen")
silk = surface("Ruby wool", (0.179, 0.019, 0.027), 0.092, 0.608, cloth="linen")
blue = surface("Plum", (0.031, 0.008, 0.019), 0.079, 0.663, cloth="linen")
smoke = surface("Hops", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Indigo", (0.017, 0.027, 0.064), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Face value", (0.873, 0.311, 0.069), 0.191, 0.349, 0.447)
cork = surface("Elm", (0.332, 0.149, 0.054), 0.071, 0.604, cloth="iron")
depth = surface("Chill", (0.089, 0.059, 0.137), 0.11, 0.46)
snow = surface("Small change", (0.469, 0.129, 0.041), 0.669, 0.417, 0.016)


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
        (-0.03, 0.057, 0.061, 0.063),
        (-0.003, 0.076, 0.11, 0.031),
        (0.052, 0.087, 0.116, 0.021),
        (0.116, 0.104, 0.136, -0.002),
        (0.19, 0.105, 0.13, -0.009),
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
        - 0.017 * g(a, 0.067, 0.017) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.023 * g(a, 0.039, 0.029) * g(z, 0.131 + 0.217 * a, 0.013)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.036 * g(x, 0, 0.021) * g(z, 0.102, 0.049)
        + 0.041 * g(x, 0, 0.023) * g(z, 0.079, 0.021)
        + 0.024 * g(a, 0.022, 0.014) * g(z, 0.068, 0.009)
        - 0.008 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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
stains = surface("Ague", (0.437, 0.196, 0.104), 0.022, 0.71)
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
noise = np.random.default_rng(8321)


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
pigment[:, :, :3] = np.array([0.764, 0.587, 0.451])[None, None, :] * (
    1 + 0.089 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.613 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.497, 0.131, 0.081],
)
wash(
    (0.271 + 0.127 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.904, 0.341, 0.314],
)
wash(
    0.53 * np.exp(-((a / 0.027) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.784, 0.301, 0.261],
)
wash(0.31 * np.clip((0.036 - z) * 27, 0, 1), [0.183, 0.131, 0.191])
pic = bpy.data.images.new("Indignation", width=n, height=n)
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
    c = skin_at(s * 0.022, 0.064, 0.001)
    oval(c, X * 0.006, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width + 0.0069 * t + 0.009 * v * width**0.77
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
        y = 0.164 + sin(tau * u) * r * v / 0.009
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0083, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.048 * s, 0.561, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.128 + 0.023 * t + 0.005 * sin(t * pi) + s * 0.00047,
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
                (0.064 + 0.029 * t) * s,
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
    c = head + X * 0.124 * s + Z * 0.089
    oval(c, X * 0.041, Y * 0.021, Z * 0.049, skin, face, 24, 13)
    oval(c + F * 0.017, X * 0.029, Y * 0.009, Z * 0.037, rose, face, 19, 11)
    loop(c + F * 0.013, X * 0.036, Z * 0.044, 0.007, face, skin, 28, 6)
    arc(
        [
            c + F * 0.026 - Z * 0.017,
            c + F * 0.029 + Z * 0.019,
            c + X * 0.024 * s + F * 0.021,
            c + X * 0.013 * s + F * 0.024 - Z * 0.007,
        ],
        0.004,
        face,
        skin,
        18,
        5,
    )
    for i in range(3):
        line(
            lambda t: skin_at(
                s * (0.019 + 0.047 * t),
                0.095 + 0.009 * t - 0.004 * i - 0.004 * sin(t * pi),
                0.0004,
            ),
            lambda t: 0.00093 * sin(pi * t),
            face,
            shade,
            18,
            4,
        )
    line(
        lambda t: skin_at(
            s * (0.009 + 0.009 * t + 0.004 * sin(5 * t)), 0.126 + 0.049 * t, 0.00037
        ),
        lambda t: 0.0012 * sin(pi * t),
        face,
        shade,
        13,
        5,
    )
for i in range(3):
    line(
        lambda t: skin_at(
            0.126 * (t - 0.5), 0.157 + 0.006 * i + 0.002 * sin(11 * t + i), 0.00039
        ),
        lambda t: 0.00089 * sin(t * pi),
        face,
        shade,
        21,
        4,
    )


def lips(t, v, d=0.003):
    x = 0.084 * (t - 0.5)
    return skin_at(
        x,
        0.008
        + 0.019 * sin(pi * t)
        - 0.004 * x / 0.041
        + 0.016 * v * sin(t * pi) ** 0.746,
        d,
    )


grid(29, 11, lambda t, v: (lips(t, 2 * v - 1), face, (t, v)), crease)
for j in sides:
    line(
        lambda t: lips(t, j, 0.004),
        lambda t: 0.0064 * sin(t * pi) ** 0.537,
        face,
        depth,
        27,
        7,
    )
for i in range(6):
    t = 0.203 + 0.112 * i
    oval(lips(t, 0.554, 0.004), X * 0.0049, Y * 0.0031, Z * 0.0054, lace, face, 11, 6)
line(
    lambda t: lips(0.23 + 0.607 * t, -0.713, 0.0043),
    lambda t: 0.0033 * sin(t * pi),
    face,
    rose,
)


def mop(t, a):
    split = max(0, cos(a)) ** 2
    z = 0.271 - 0.19 * t + 0.103 * split * t - 0.023 * t * sin(a) ** 2
    r = 0.147 * sin(pi * 0.616 * t) ** 0.59 + 0.002 + 0.006 * sin(24 * a + 4 * t)
    return head + V((r * sin(a), 0.016 - r * 1.187 * cos(a), z))


def parting(t, a):
    return mix(
        "Head", f"Tuft.{1 if sin(a)>0 else -1}", ease((t - 0.319) / 0.571) * sin(a) ** 2
    )


grid(26, 71, lambda t, v: (mop(t, v * tau), parting(t, v * tau), (v, t)), silver, True)
for i in range(139):
    a = tau * i / 139
    n = V((sin(a), -cos(a), 0))
    l = rand(0.946, 1.026)
    line(
        lambda t: mop(t * l, a) + n * (0.002 + 0.006 * sin(pi * t)),
        lambda t: 0.0071 * (1 - t**4),
        lambda t: parting(t * l, a),
        rng.choice([ash, silver, silver, beard]),
        21,
        5,
    )
    line(
        lambda t: mop(t * l, a) + n * (0.004 + 0.011 * sin(pi * t)),
        lambda t: 0.0016 * (1 - t),
        lambda t: parting(t * l, a),
        beard,
        16,
        4,
    )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.022 - 0.079 * t, 1.503 + 0.286 * t)),
    lambda t: 0.096 - 0.031 * t + 0.007 * cos(19 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.359) / 0.487)),
    skin,
    26,
    19,
)


def coat(t, q):
    z, x, y = profile(
        [
            (0.413, 0.479, 0.471),
            (0.696, 0.438, 0.425),
            (1.051, 0.239, 0.197),
            (1.169, 0.216, 0.187),
            (1.321, 0.213, 0.176),
            (1.491, 0.252, 0.19),
            (1.573, 0.224, 0.134),
            (1.598, 0.121, 0.117),
        ],
        t,
    )
    a = q * tau
    r = 0.01 * cos(16 * a + 6 * t) + 0.011 * sin(17 * a + 7 * t) * max(0, 1 - 2 * t)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a),
            z + 0.021 * cos(13 * a) * max(0, 1 - 7 * t),
        )
    )


def wear(t):
    if t < 0.417:
        return mix("Coat", "Root", ease((t - 0.112) / 0.192))
    return mix("Root", "Chest", ease((t - 0.376) / 0.229))


grid(37, 79, lambda t, q: (coat(t, q), wear(t), (q, t)), wool)
for s in sides:

    def lap(t):
        return s * (0.026 * max(0, 1 - t / 0.361) + 0.054 * ease((t - 0.646) / 0.316))

    line(lambda t: coat(t, lap(t)), 0.0059, wear, lace, 49, 5)
    for j in range(2):
        for i in range(9):
            stud(
                coat(0.24 + 0.057 * i, s * (0.287 + 0.023 * j)),
                0.0047,
                wear(0.24 + 0.057 * i),
                silk,
            )
line(lambda q: coat(0.011, q), 0.0069, wear(0.011), cloth, 87, 5)
line(
    lambda q: coat(0.379 - 0.046 * cos(q * tau), q),
    0.0068,
    lambda q: wear(0.379 - 0.046 * cos(q * tau)),
    cloth,
    91,
    5,
)
for i in range(12):
    t = 0.317 + i * 0.044
    p = coat(t, 0.011)
    stud(p, 0.014, wear(t), gold, 9)
    stud(p + F * 0.011, 0.009, wear(t), iron, 8)


def ruff(t, q):
    a = tau * q
    b = 31 * a + 2 * t
    r = 0.091 + 0.086 * t + 0.007 * cos(b)
    return V(
        (
            r * sin(a),
            -0.067 - r * cos(a),
            1.581 + 0.067 * t + 0.031 * sin(b) - 0.037 * cos(a),
        )
    )


grid(12, 186, lambda t, v: (ruff(t, v), body, (v, t)), lace)
for t in (0.883, 0.987):
    line(lambda q: ruff(t, q), 0.004, body, cloth, 244, 4)
stud(ruff(0.301, 0), 0.019, body, gold, 11)
for j in range(2):

    def hanky(t, v):
        return hank + V(
            (
                -0.076 * t + 0.191 * t * (v - 0.5),
                -0.131 * t + 0.029 * sin(22 * v + 4 * t) * t + 0.036 * j * t,
                -0.243 * t - 0.031 * t * cos(11 * v) + 0.057 * t * j,
            )
        )

    def corner(t):
        return mix("Lace", "Corner", ease((t - 0.413) / 0.446))

    grid(18, 32, lambda t, v: (hanky(t, v), corner(t), (v, t)), lace)
    for t in (0.843, 0.94, 0.98):
        line(lambda v: hanky(t, v), 0.003, corner(t), cloth, 32, 4)
    for i in range(12):
        p = hanky(0.993, i / 12)
        loop(p, X * 0.009, Z * 0.009, 0.002, corner(1), lace, 9, 4)
arc([hank, coat(0.371, -0.141), coat(0.383, -0.167)], 0.027, hip, cloth)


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
    sleeve(a, k, 0.103, 0.089, group(f"Thigh.{s}"), cloth)
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.077, 0.064, w, cloth)
    for j in range(4):
        ring(
            k.lerp(h, 0.296 + 0.204 * j), h - k, 0.076 - 0.003 * j, w, cloth, 0.006, 18
        )
    w = group(f"Foot.{s}")
    ahead = (F + 0.231 * s * X).normalized()
    right = Z.cross(ahead)

    def boot(t, v):
        d, x, z, r = profile(
            [
                (-0.089, 0.001, 0.061, 0.001),
                (-0.081, 0.063, 0.10, 0.089),
                (0.006, 0.071, 0.079, 0.074),
                (0.089, 0.068, 0.081, 0.071),
                (0.172, 0.08, 0.051, 0.049),
                (0.221, 0.076, 0.051, 0.048),
                (0.264, 0.069, 0.049, 0.046),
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
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.121, 0.069, w, wool)
    u, v = axes(k - a)

    def puff(t, q):
        b = tau * q
        r = 0.091 + 0.064 * sin(t * pi) + 0.017 * cos(13 * b) * sin(t * pi)
        return a.lerp(k, t * 0.611) + r * (u * cos(b) + v * sin(b))

    grid(17, 48, lambda t, q: (puff(t, q), w, (q, t)), wool)
    for j in range(13):
        line(lambda t: puff(t, j / 13), 0.004, w, silk, 13, 5)
    sleeve(k, k.lerp(a, 0.197), 0.106, 0.084, w, wool)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.083, 0.041, w, skin)
    at = sleeve(k, k.lerp(h, 0.776), 0.093, 0.068, w, wool)
    for i in range(3):
        line(
            lambda q: at(0.249 + 0.136 * i + 0.036 * sin(q * tau), q),
            0.013,
            w,
            wool,
            27,
            6,
        )
    line(lambda q: at(0.916, q), 0.006, w, lace, 27)
    u, v = axes(h - k)

    def cuff(t, q):
        b = tau * q
        r = 0.054 + 0.023 * t + 0.013 * sin(13 * b)
        return k.lerp(h, 0.754 + 0.083 * t) + r * (u * cos(b) + v * sin(b))

    grid(6, 67, lambda t, q: (cuff(t, q), w, (t, q)), cloth)
    line(lambda q: cuff(1, q), 0.004, w, lace, 71, 5)
    w = group(f"Hand.{s}")
    oval(h, X * 0.056, Y * 0.043, Z * 0.066, skin, w, 16, 11)
    for i in range(4):
        if s < 0:
            c = h + Z * (0.026 * i - 0.043)
            pts = (
                [
                    c,
                    c + F * 0.029 + X * 0.054,
                    c + F * 0.047 + X * 0.076,
                    c + F * 0.067 + X * 0.014,
                    c + F * 0.046,
                ]
                if i != 3
                else [
                    c,
                    c + F * 0.046 + Z * 0.041,
                    c + X * 0.027 + F * 0.061 + Z * 0.067,
                    c + X * 0.086 + F * 0.053 + Z * 0.077,
                ]
            )
        else:
            c = h + Z * (0.029 * i - 0.047)
            pts = [
                c,
                c + F * 0.051 + X * 0.027,
                c + F * 0.064 - X * 0.014,
                c + F * 0.047 - X * 0.066,
                c - X * 0.069,
            ]
        arc(pts, lambda t: 0.016 - 0.004 * t, w, skin, 14, 7)
        stud(pts[-1], 0.012, w, skin, 9)
        if s < 0 and i == 3:
            oval(pts[-1] + F * 0.011, X * 0.009, Y * 0.003, Z * 0.007, cloth, w, 9, 6)
    arc(
        (
            [
                h,
                h + X * 0.066 + Z * 0.029,
                h + X * 0.093 + Y * 0.007 + Z * 0.069,
                coin + Y * 0.017 - Z * 0.011,
            ]
            if s < 0
            else [h, h - X * 0.059 + Z * 0.007, h - X * 0.067 + F * 0.024 + Z * 0.036]
        ),
        0.017,
        w,
        skin,
    )
w = group("Penny")
line(lambda t: coin + Y * (t - 0.5) * 0.009, 0.039, w, snow, 4, 37)
for s in sides:
    p = coin + F * 0.0045 * s
    loop(p, X * 0.037, Z * 0.037, 0.002, w, rim, 33, 5)
    for i in range(19):
        a = i * tau / 19
        stud(p + X * 0.031 * sin(a) + Z * 0.031 * cos(a), 0.0019, w, iron)
    arc(
        [
            p + V((x, 0, z))
            for x, z in ((0, -0.026), (0.021, 0), (0, 0.027), (-0.021, 0), (0, -0.026))
        ],
        0.0021,
        w,
        light,
        18,
        5,
    )
    line(lambda t: p + X * 0.021 * (t - 0.5), 0.003, w, light, 7)
w = group("Stool")
line(lambda t: seat + Z * 0.049 * t, 0.201, w, cork, 4, 37)
for i in (0, 1):
    grid(
        4,
        39,
        lambda t, v: (
            seat + Z * 0.049 * i + 0.2 * t * (X * sin(tau * v) + Y * cos(tau * v)),
            w,
            (v, t),
        ),
        cork,
        i == 0,
    )
for i in range(9):
    y = 0.042 * (i - 4)
    line(
        lambda t: seat + Y * y + X * sqrt(0.199**2 - y * y) * (2 * t - 1) + Z * 0.049,
        0.0019,
        w,
        wood,
        8,
        4,
    )
for i in range(3):
    a = i * tau / 3 - 1.371
    n = V((sin(a), -cos(a), 0))
    line(
        lambda t: seat + n * (0.143 + 0.069 * t) - Z * 0.314 * t, 0.027, w, wood, 8, 14
    )
    stud(seat + n * 0.143 + Z * 0.049, 0.008, w, gray)
    for t in (0.076, 0.149, 0.957):
        ring(seat + n * (0.143 + 0.069 * t) - Z * 0.314 * t, Z, 0.028, w, iron, 0.004)
    oval(seat + n * 0.212 - Z * 0.314, X * 0.027, Y * 0.027, Z * 0.016, wood, w, 11, 6)
mesh.finish("Wake")


def pose(name, t, p, key, beat):
    def bill(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    point = bill(1, 11, 17, 26)
    wring = bill(9, 21, 26, 37)
    toss = bill(19, 33, 37, 44)
    plead = bill(33, 46, 52, 64)
    fly = bill(39, 48, 48, 61)
    grab = bill(48, 61, 67, 85)
    hit = beat("Hit", 0.016, 0.146, 0.24, 0.483)
    grasp = beat("Hit", 0.174, 0.381, 0.619, 0.929)
    count = beat("Victory", 0.016, 0.17, 0.299, 0.469)
    rebuke = beat("Victory", 0.241, 0.429, 0.586, 0.747)
    clasp = beat("Victory", 0.511, 0.717, 0.849, 0.981)
    sink = beat("Yield", 0.011, 0.463)
    resign = beat("Yield", 0.319, 0.934)
    off = V(
        (
            0.021 * cos(p)
            - 0.051 * walk * cos(p)
            - 0.121 * point
            + 0.074 * wring
            - 0.114 * toss
            + 0.143 * plead
            - 0.144 * grab
            + 0.161 * hit
            - 0.096 * grasp
            - 0.116 * count
            + 0.117 * rebuke
            - 0.083 * clasp
            - 0.136 * sink
            + 0.096 * resign,
            0.021 * sin(p)
            - 0.037 * walk
            - 0.084 * point
            + 0.061 * wring
            + 0.113 * toss
            - 0.161 * plead
            + 0.081 * grab
            + 0.123 * hit
            - 0.156 * grasp
            - 0.097 * count
            + 0.066 * rebuke
            - 0.076 * clasp
            + 0.047 * sink
            - 0.167 * resign,
            -0.033
            + 0.021 * cos(p)
            - 0.057 * walk
            - 0.037 * walk * cos(2 * p)
            - 0.076 * point
            - 0.039 * wring
            + 0.011 * toss
            - 0.142 * plead
            - 0.081 * grab
            - 0.081 * hit
            - 0.16 * grasp
            - 0.097 * count
            + 0.006 * rebuke
            - 0.117 * clasp
            - 0.194 * sink
            - 0.148 * resign,
        )
    )
    key("Root", Q(), off)
    sway = (
        0.081 * sin(p)
        + 0.174 * walk * cos(p)
        - 0.218 * point
        + 0.173 * wring
        - 0.147 * toss
        + 0.284 * plead
        - 0.213 * grab
        + 0.284 * hit
        - 0.207 * grasp
        - 0.194 * count
        + 0.173 * rebuke
        - 0.216 * clasp
        - 0.237 * sink
        + 0.18 * resign
    )
    knees = []
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.194 * cos(phase) * F + 0.156 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + 0.183 * X * s)
        knees.append(a + slide + top @ (k - a))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    # Follow the two knees while the hem swings against the wearer's turn.
    mid = (knees[0] + knees[1]) * 0.5
    shift = V(
        (0.847 * mid.x, (0.733 - 0.277 * walk) * mid.y, -0.281 * off.z + 0.029 * walk)
    )
    key(
        "Coat",
        Q(Y, 0.126 * sway)
        @ Q(
            X,
            0.031 * sin(p)
            - 0.054 * walk
            + 0.021 * point
            - 0.044 * toss
            + 0.039 * plead
            - 0.051 * hit
            + 0.023 * grasp
            + 0.021 * count
            - 0.041 * rebuke
            + 0.037 * resign
            + 0.119 * sink
            + 0.039 * grasp
            + 0.023 * plead,
        ),
        shift,
    )
    key(
        "Lace",
        Q(Y, 0.19 + 0.714 * sway)
        @ Q(
            X,
            -0.294
            + 0.127 * sin(p)
            - 0.17 * walk
            - 0.137 * point
            - 0.191 * plead
            - 0.163 * hit
            - 0.129 * grasp
            - 0.163 * count
            - 0.25 * resign,
        ),
    )
    key(
        "Corner",
        Q(Y, 0.313 * sin(2 * p) + 0.416 * sway)
        @ Q(
            X,
            -0.117
            + 0.126 * cos(p)
            + 0.096 * walk
            + 0.091 * wring
            - 0.194 * plead
            + 0.19 * hit
            - 0.173 * grasp
            - 0.17 * rebuke
            + 0.097 * clasp,
        ),
    )
    bend = Q(
        Z,
        0.027
        + 0.111 * sin(p)
        - 0.193 * walk * cos(p)
        - 0.311 * point
        + 0.186 * wring
        - 0.521 * toss
        + 0.536 * plead
        - 0.231 * grab
        - 0.471 * hit
        + 0.276 * grasp
        - 0.327 * count
        + 0.487 * rebuke
        - 0.116 * clasp
        + 0.214 * resign,
    ) @ Q(
        X,
        0.046
        + 0.046 * cos(p)
        + 0.11 * walk
        + 0.183 * point
        - 0.121 * wring
        - 0.226 * toss
        + 0.279 * plead
        - 0.144 * grab
        - 0.217 * hit
        + 0.343 * grasp
        + 0.193 * count
        - 0.156 * rebuke
        + 0.231 * clasp
        + 0.116 * sink
        + 0.291 * resign,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            -0.161
            + 0.197 * cos(p)
            + 0.18 * walk * cos(p)
            + 0.173 * point
            - 0.386 * wring
            + 0.449 * toss
            - 0.317 * plead
            + 0.271 * grab
            + 0.473 * hit
            - 0.121 * grasp
            - 0.084 * count
            - 0.249 * rebuke
            + 0.276 * clasp
            - 0.237 * resign,
        )
        @ Q(
            X,
            -0.181
            + 0.083 * sin(p)
            - 0.079 * walk
            + 0.219 * point
            + 0.173 * wring
            - 0.124 * toss
            - 0.087 * plead
            + 0.239 * grab
            + 0.211 * hit
            + 0.198 * grasp
            + 0.326 * count
            - 0.167 * rebuke
            + 0.283 * clasp
            + 0.217 * sink
            + 0.279 * resign,
        )
        @ Q(
            Y,
            -0.126
            + 0.413 * sway
            + 0.201 * walk
            + 0.317 * toss
            + 0.21 * hit
            - 0.117 * rebuke
            + 0.198 * resign,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Tuft.{s}",
            Q(Y, 0.184 * cos(2 * p + s) + 0.733 * sway)
            @ Q(
                X,
                0.121 * sin(p)
                + 0.166 * walk
                + 0.118 * point
                - 0.173 * toss
                + 0.224 * plead
                - 0.273 * hit
                + 0.194 * grasp
                - 0.147 * rebuke
                + 0.117 * resign,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    0.031 * cos(p)
                    - 0.073 * walk
                    + 0.082 * point
                    + 0.141 * wring
                    - 0.149 * toss
                    + 0.171 * plead
                    + 0.114 * grab
                    - 0.119 * hit
                    + 0.271 * grasp
                    + 0.139 * count
                    - 0.141 * rebuke
                    + 0.224 * clasp
                    - 0.117 * sink
                    + 0.17 * resign,
                    0.089 * walk * cos(p)
                    - 0.149 * point
                    - 0.074 * wring
                    + 0.129 * toss
                    - 0.361 * plead
                    - 0.114 * grab
                    + 0.094 * hit
                    - 0.139 * grasp
                    - 0.137 * count
                    + 0.079 * rebuke
                    - 0.123 * clasp
                    + 0.141 * sink
                    - 0.117 * resign,
                    0.034 * sin(p)
                    - 0.217 * walk
                    + 0.071 * point
                    - 0.173 * wring
                    + 0.161 * toss
                    - 0.213 * plead
                    - 0.176 * grab
                    + 0.129 * hit
                    - 0.303 * grasp
                    - 0.111 * count
                    + 0.267 * rebuke
                    - 0.193 * clasp
                    - 0.176 * sink
                    - 0.283 * resign,
                )
            )
            q = (
                Q(
                    Z,
                    0.169 * sin(p)
                    - 0.141 * walk
                    + 0.271 * point
                    + 0.817 * wring
                    - 0.316 * toss
                    + 0.083 * plead
                    + 0.469 * grab
                    - 0.324 * hit
                    + 0.497 * grasp
                    + 0.486 * count
                    - 0.339 * rebuke
                    + 0.914 * clasp
                    - 0.431 * resign,
                )
                @ Q(
                    X,
                    0.127 * cos(p)
                    + 0.241 * walk
                    - 0.111 * point
                    + 0.379 * wring
                    - 0.216 * toss
                    + 0.491 * plead
                    + 0.135 * grab
                    - 0.216 * hit
                    + 0.343 * grasp
                    + 0.37 * count
                    - 0.211 * rebuke
                    + 0.164 * clasp
                    + 0.291 * sink
                    + 0.617 * resign,
                )
                @ Q(
                    Y,
                    0.526 * sway
                    + 0.284 * point
                    - 0.391 * toss
                    + 0.347 * hit
                    + 0.193 * count
                    - 0.411 * rebuke,
                )
            )
            key(
                "Penny",
                Q(Y, 0.041 * cos(p) + 0.213 * sway + 5.94 * fly),
                (q.inverted() @ (V((0, -2.144, 1.339)) - target - off) - (coin - h))
                * fly,
            )
        else:
            target = h + V(
                (
                    0.037 * cos(p)
                    + 0.044 * walk
                    + 0.091 * point
                    - 0.076 * wring
                    + 0.081 * toss
                    + 0.193 * plead
                    - 0.063 * grab
                    + 0.149 * hit
                    - 0.031 * grasp
                    + 0.139 * count
                    + 0.156 * rebuke
                    - 0.043 * clasp
                    + 0.111 * sink
                    + 0.051 * resign,
                    -0.11 * walk * cos(p)
                    + 0.086 * point
                    - 0.161 * wring
                    - 0.136 * toss
                    + 0.16 * plead
                    - 0.124 * grab
                    + 0.096 * hit
                    - 0.123 * grasp
                    - 0.076 * count
                    + 0.165 * rebuke
                    - 0.094 * clasp
                    + 0.123 * sink
                    - 0.067 * resign,
                    0.027 * cos(p)
                    + 0.051 * walk
                    + 0.061 * point
                    + 0.163 * wring
                    + 0.247 * toss
                    + 0.091 * plead
                    + 0.117 * grab
                    + 0.163 * hit
                    + 0.147 * grasp
                    + 0.116 * count
                    + 0.24 * rebuke
                    + 0.166 * clasp
                    - 0.041 * sink
                    - 0.039 * resign,
                )
            )
            q = Q(Y, 0.307 * sway) @ Q(
                X,
                0.093 * sin(p)
                + 0.147 * walk
                + 0.141 * point
                - 0.134 * wring
                + 0.163 * toss
                + 0.247 * plead
                - 0.214 * hit
                + 0.127 * grasp
                + 0.129 * count
                - 0.117 * rebuke
                + 0.147 * resign,
            )
            key(
                "Stool",
                Q(
                    X,
                    0.123 * cos(2 * p)
                    + 0.327 * sway
                    + 0.149 * walk
                    + 0.167 * point
                    - 0.113 * wring
                    + 0.216 * plead
                    - 0.176 * hit
                    + 0.173 * grasp
                    - 0.14 * rebuke
                    + 0.321 * resign,
                ),
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.673 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
