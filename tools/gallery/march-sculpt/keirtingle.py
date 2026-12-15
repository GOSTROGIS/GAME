"""Keir Tingle. Vigil.
Blender 4.3.2 -- keirtingle.py -- keir_tingle/model.glb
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
rng = random.Random(8426)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Keir Tingle", bpy.data.armatures.new("Vows"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.016))
chest = V((0, 0.004, 1.273))
head = V((0, -0.106, 1.829))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.103 * s, 0.007, 1.047))
    k = V((0.163 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.227 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.23 * s, 0.014, 1.606))
    k = V((-0.384, -0.193, 1.306)) if s < 0 else V((0.407, -0.121, 1.224))
    h = V((-0.179, -0.398, 1.666)) if s < 0 else V((0.273, -0.463, 1.133))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.117 * F, f"Forearm.{s}")
joint("Coat", V((0, 0, 1.077)), V((0, 0, 0.518)), "Root")
joint("Hem", V((0, 0, 0.447)), V((0, 0, 0.267)), "Root")
joint("Beard", head + V((0, -0.153, -0.003)), head + V((0, -0.166, -0.081)), "Head")
lip = head + V((0, -0.18, 0.023))
grip = arms[-1][2]
axis = (grip - lip).normalized()
bell = grip + 0.436 * axis
joint("Correction", bell, bell + axis * 0.174, "Hand.-1")
rest = arms[1][1].lerp(arms[1][2], 0.393)
for s in sides:
    c = rest + V((0.146 * s, -0.036, 0.017))
    joint(f"Quilt.{s}", c, c - Z * 0.467, "Forearm.1")
    joint(f"Border.{s}", c - Z * 0.467, c - Z * 0.763, f"Quilt.{s}")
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
            if label == "Russet":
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
    "Russet", (0.143, 0.063, 0.033), 0.022, 0.613, cloth="linen"
)
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.201, 0.071, 0.049))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Tea", (0.086, 0.027, 0.007), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Ringlet", (0.186, 0.151, 0.139), 0.037, 0.418)
ash = surface("Cold umber", (0.027, 0.016, 0.009))
beard = surface("Highlights", (0.558, 0.477, 0.399), 0.086, 0.531)
gold = surface("Mint", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Flannel", (0.139, 0.099, 0.083), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.284, 0.206, 0.149), 0.088, 0.623, cloth="linen")
silk = surface("Red silk", (0.166, 0.016, 0.006), 0.092, 0.608, cloth="linen")
blue = surface("Star quilt", (0.013, 0.017, 0.043), 0.079, 0.663, cloth="linen")
smoke = surface("Hops", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Indigo", (0.017, 0.027, 0.064), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Amendment", (0.971, 0.17, 0.061), 0.191, 0.349, 1.571)
cork = surface("Horn", (0.154, 0.079, 0.037), 0.693, 0.417, cloth="iron")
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
        (-0.03, 0.046, 0.061, 0.051),
        (-0.003, 0.083, 0.114, 0.039),
        (0.052, 0.097, 0.117, 0.012),
        (0.116, 0.111, 0.131, -0.001),
        (0.19, 0.114, 0.137, -0.012),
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
        - 0.014 * g(a, 0.071, 0.018) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.021 * g(a, 0.044, 0.031) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.017 * g(x, 0, 0.024) * g(z, 0.102, 0.049)
        + 0.031 * g(x, 0, 0.027) * g(z, 0.073, 0.022)
        + 0.026 * g(a, 0.027, 0.018) * g(z, 0.068, 0.009)
        - 0.007 * g(a, 0.029 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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
stains = surface("Soot mark", (0.437, 0.196, 0.104), 0.022, 0.71)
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
noise = np.random.default_rng(8426)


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
pigment[:, :, :3] = np.array([0.397, 0.246, 0.173])[None, None, :] * (
    1 + 0.089 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.614 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.221 + 0.127 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.904, 0.341, 0.314],
)
wash(
    0.163 * np.exp(-((a / 0.027) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.784, 0.301, 0.261],
)
wash(0.31 * np.clip((0.036 - z) * 27, 0, 1), [0.131, 0.094, 0.073])
wash(
    (0.944 + 0.096 * grit)
    * np.exp(-(((np.sqrt(x * x + (z - 0.191) ** 2) - 0.022) / 0.0057) ** 2)),
    [0.024, 0.019, 0.014],
)
pic = bpy.data.images.new("First ash", width=n, height=n)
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
    c = skin_at(s * 0.023, 0.064, 0.001)
    oval(c, X * 0.008, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width - 0.0041 * t + 0.0079 * v * width**0.77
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
        y = 0.034 + sin(tau * u) * r * v / 0.0079
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0083, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.048 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.153 - 0.023 * t + 0.005 * sin(t * pi) + s * 0.00047,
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
    e = head + X * 0.111 * s + Z * 0.077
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
for i in range(5):
    line(
        lambda t: skin_at(
            0.143 * (t - 0.5),
            0.155 + 0.005 * i + 0.0011 * sin(t * 4 * pi) - 0.001 * sin(t * pi),
            0.00019,
        ),
        lambda t: 0.00041 * sin(pi * t),
        face,
        shade,
        25,
        4,
    )


def mouth(t):
    x = 0.077 * (t - 0.5)
    return skin_at(x, 0.023 + 0.002 * sin(t * pi), 0.005)


for j, m in ((1, rose), (-1, rose), (0, crease)):
    line(
        lambda t: mouth(t) + Z * (0.0053 * j + 0.0021 * cos(13 * t) * max(0, j)),
        lambda t: (0.002 if j == 0 else 0.006) * sin(t * pi) ** 0.71,
        face,
        m,
        23,
        7,
    )
for s in sides:
    for i in range(4):
        line(
            lambda t: skin_at(
                s * (0.016 + 0.053 * t),
                0.096 + 0.011 * t * t - 0.0041 * i - 0.009 * sin(pi * t),
                0.00041,
            ),
            lambda t: 0.00093 * sin(pi * t),
            face,
            shade,
            17,
            4,
        )
        line(
            lambda t: skin_at(
                s * (0.034 + 0.034 * t + 0.008 * cos(i)),
                0.067 - 0.051 * t + 0.006 * i,
                0.0004,
            ),
            lambda t: 0.00071 * sin(pi * t),
            face,
            shade,
            17,
            4,
        )
    for i in range(26):
        p = skin_at(s * rand(0.001, 0.044), rand(0.031, 0.051), 0.0019)
        arc(
            [
                p,
                p + X * s * 0.019 + F * 0.009,
                p + X * s * 0.033 + Y * 0.011 - Z * rand(0.026, 0.044),
            ],
            lambda t: 0.0031 * (1 - t * t),
            face,
            rng.choice([silver, ash, beard]),
            9,
            5,
        )
    for i in range(72):
        a = s * rand(0.019, 1.386)
        p = skull(rand(-0.017, 0.063 * abs(a) - 0.007), a)
        d = rand(0.031, 0.096) - 0.017 * abs(a)
        n = V((sin(a), -cos(a), 0))

        def whisk(t):
            return (
                p
                + n * (0.031 * sin(1.67 * t) + 0.004 * sin(11 * t + i))
                + X * (0.006 * cos(11 * t + i) - s * 0.016 * t)
                + Z * (0.003 * sin(12 * t + i) - t * d)
            )

        line(
            whisk,
            lambda t: 0.0049 * (1 - t * t),
            lambda t: mix("Head", "Beard", ease((t - 0.161) / 0.67)),
            rng.choice([silver, ash, beard]),
            14,
            5,
        )


def fringe(a):
    return 0.084 + 0.159 * max(0, cos(a)) ** 3 + 0.053 * abs(sin(a)) + 0.039 * cos(a)


for i in range(139):
    a = rand(0.573, tau - 0.573)
    z = rand(min(0.241, fringe(a)), 0.251)
    n = V((sin(a), -cos(a), 0))
    u = Z.cross(n)
    p = skull(z, a)
    d = rand(0.037, 0.106) + 0.039 * max(0, -cos(a))

    def lock(t):
        return (
            p
            - (n + Z) * 0.022 * exp(-15 * t)
            + n * (0.033 * t + 0.013 * sin(17 * t + i))
            + u * 0.016 * cos(17 * t + i)
            + Z * (0.014 * cos(13 * t + i) + 0.039 * sin(pi * t) - d * t)
        )

    line(
        lock,
        lambda t: 0.0097 * (1 - t**3) * min(1, 0.103 + 8 * t),
        face,
        rng.choice([ash, silver, silver]),
        27,
        7,
    )
    line(
        lambda t: lock(t) + n * 0.008 * (1 - t**3),
        lambda t: 0.0017 * (1 - t),
        face,
        beard,
        27,
        4,
    )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.031 - 0.079 * t, 1.593 + 0.333 * t)),
    lambda t: 0.111 - 0.034 * t + 0.008 * cos(21 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.361) / 0.553)),
    skin,
    24,
    21,
)


def coat(t, a):
    z, x, y = profile(
        [
            (0.283, 0.522, 0.513),
            (0.638, 0.442, 0.436),
            (0.976, 0.299, 0.285),
            (1.164, 0.249, 0.231),
            (1.319, 0.233, 0.217),
            (1.486, 0.257, 0.194),
            (1.644, 0.237, 0.156),
            (1.681, 0.119, 0.11),
        ],
        t,
    )
    r = 0.013 * cos(16 * a + 6 * t) + 0.006 * sin(19 * a + 8 * t)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a) - 0.023 * t,
            z + 0.021 * cos(13 * a) * max(0, 1 - 7 * t),
        )
    )


def wear(t):
    if t < 0.109:
        return mix("Hem", "Coat", ease(t / 0.109))
    if t < 0.417:
        return mix("Coat", "Root", ease((t - 0.133) / 0.192))
    return mix("Root", "Chest", ease((t - 0.421) / 0.239))


grid(43, 91, lambda t, q: (coat(t, q * tau), wear(t), (q, t)), wool)
for t in (0.011, 0.063):
    line(lambda q: coat(t, q * tau), 0.005, wear(t), silk, 96, 5)
for s in sides:

    def braid(t):
        return coat(t, s * (0.32 + 0.094 * sin(19 * t)))

    line(braid, 0.0041, wear, silk, 56, 5)
    for j in range(23):
        t = 0.047 + 0.037 * j
        c = braid(t)
        for i in sides:
            arc(
                [
                    c,
                    c + Z * 0.007 + X * i * 0.014,
                    c + X * i * 0.026 + Z * 0.033 + Y * 0.011 * i * s,
                ],
                lambda v: 0.0071 * sin(pi * v),
                wear(t),
                silk,
                8,
                4,
            )
    for j in range(9):
        t = 0.027 + 0.081 * j
        line(
            lambda v: coat(t + 0.021 * cos(6 * v), s * (0.491 + 0.326 * v)),
            0.0034,
            wear(t),
            silk,
            12,
            5,
        )


def collar(t, v):
    a = 0.61 + (tau - 1.22) * v
    r = 0.146 + 0.046 * t + 0.016 * sin(7 * v)
    return V(
        (
            r * sin(a),
            -r * cos(a) - 0.021,
            1.637 + (0.116 + 0.068 * t - 0.101 * cos(a)) * t,
        )
    )


grid(21, 54, lambda t, v: (collar(t, v), body, (v, t)), wool)
line(lambda v: collar(0.997, v), 0.004, body, cloth, 53)


def clasp(p, n, u, w):
    line(lambda t: p + u * 0.066 * (t - 0.5), 0.005, w, gold, 7)
    for s in sides:
        c = p + u * 0.029 * s
        for i in sides:
            loop(c + Z * 0.009 * i, u * 0.009, Z * 0.009, 0.003, w, rim, 9, 4)
        stud(c + n * 0.004, 0.008, w, iron)


for a in (0, pi):
    line(lambda t: coat(t, a), 0.008, wear, smoke, 48, 6)
    for j in range(10):
        t = 0.23 + 0.071 * j
        n = Y if a else F
        clasp(coat(t, a) + n * 0.011, n, X, wear(t))
for j in range(3):
    clasp(collar(0.263 + 0.323 * j, 0.5), Y, X, body)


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
    arm = sleeve(a, k, 0.129, 0.074, w, wool)
    for i in range(4):
        line(
            lambda q: arm(0.111 + 0.224 * i + 0.041 * cos(6 * q + i), q),
            0.011,
            w,
            wool,
            25,
            6,
        )
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.079, 0.041, w, skin)
    at = sleeve(k, k.lerp(h, 0.827), 0.091, 0.077, w, wool)
    for i in range(3):
        line(lambda q: at(0.769 + 0.079 * i, q), 0.0047, w, silk, 26, 5)
    for i in range(11):
        stud(at(0.844, i / 11), 0.005, w, gold, 7)
    w = group(f"Hand.{s}")
    oval(h, X * 0.067, Y * 0.046, Z * 0.068, skin, w, 18, 11)
    if s < 0:
        u, v = axes(axis)
        for i in range(4):
            c = grip + axis * (0.03 * i - 0.045)
            pts = [
                c + u * 0.042 * cos(t) + v * 0.041 * sin(t) for t in (0, 1, 2, 3, 4, 5)
            ]
            arc(pts, lambda t: 0.016 - 0.0021 * t, w, skin, 24, 9)
            for j, r in ((0, 0.0163), (-1, 0.0143)):
                oval(pts[j], X * r, Y * r, Z * r, skin, w, 13, 9)
            oval(
                pts[-1] + (u * cos(5) + v * sin(5)) * 0.013,
                axis * 0.0081,
                (v * cos(5) - u * sin(5)) * 0.01,
                (u * cos(5) + v * sin(5)) * 0.0023,
                cloth,
                w,
                11,
                6,
            )
        stud(h + u * 0.021 - v * 0.044 - axis * 0.051, 0.0184, w, skin, 14)
        arc(
            [
                h,
                h + u * 0.057 - v * 0.013,
                h + u * 0.053 - v * 0.031 - axis * 0.033,
                h + u * 0.021 - v * 0.044 - axis * 0.051,
            ],
            0.018,
            w,
            skin,
        )
    else:
        for i in range(4):
            c = h + X * (0.033 * i - 0.051)
            pts = [
                c,
                c + F * 0.049 - Z * 0.026,
                c + F * 0.071 - Z * 0.076,
                c + F * 0.039 - Z * 0.101,
            ]
            arc(pts, lambda t: 0.017 - 0.005 * t, w, skin, 13, 7)
            stud(pts[-1], 0.0123, w, skin, 13)
            oval(pts[-1] - Z * 0.009, X * 0.008, Y * 0.009, Z * 0.004, cloth, w, 9, 5)
            if i == 2:
                ring(pts[0].lerp(pts[1], 0.793), pts[1] - pts[0], 0.017, w, rim, 0.0054)
        stud(h - X * 0.099 + F * 0.081 - Z * 0.036, 0.0194, w, skin, 13)
        arc(
            [h, h - X * 0.079 + F * 0.019, h - X * 0.099 + F * 0.081 - Z * 0.036],
            0.019,
            w,
            skin,
            14,
            7,
        )
w = group("Hand.-1")
c = lip - axis * 0.014
u, v = axes(axis)


def flare(t, q):
    r = 0.017 + 0.011 * sin(pi * t) + 0.113 * t**4
    return c.lerp(bell, t) + r * (cos(q * tau) * u + sin(q * tau) * v)


grid(27, 31, lambda t, v: (flare(t, v), w, (v, t)), cork)
for t in (0.013, 0.191, 0.431, 0.573, 0.779, 0.987):
    line(lambda v: flare(t, v), 0.006, w, rim if t in (0.013, 0.987) else gold, 32, 6)
for i in range(9):
    line(lambda t: flare(0.641 + 0.341 * t, i / 9 + 0.066 * t), 0.0023, w, gold, 14, 4)
grid(
    4,
    21,
    lambda t, q: (flare(0.771, q).lerp(flare(0.771, q + 0.5), t * 0.5), w, (t, q)),
    soot,
)
w = group("Correction")
for j in range(3):
    ring(bell - axis * (0.03 + 0.029 * j), axis, 0.077 - 0.014 * j, w, light, 0.004, 27)
stud(bell - axis * 0.041, 0.016, w, light, 9)
# Two woven falls drape from the forearm. The independent borders drag behind.
for s in sides:

    def cover(t):
        if t < 0.284:
            return mix("Forearm.1", f"Quilt.{s}", ease((t - 0.043) / 0.236))
        return mix(f"Quilt.{s}", f"Border.{s}", ease((t - 0.53) / 0.216))

    def sheet(t, v):
        r = 0.147 * min(1, sin(9 * t) if t < 0.173 else 1)
        d = 0.021 * sin(21 * v + 6 * t) + 0.014 * cos(19 * t - 7 * v)
        return rest + V(
            (
                s * (r + d + 0.097 * t) + 0.046 * cos(pi * v),
                0.253 * (v - 0.5) - 0.034 - 0.14 * t + 0.041 * d,
                0.144
                - 0.981 * t
                + 0.029 * cos(15 * v + 9 * t)
                + 0.054 * t * sin(17 * v)
                + (0.196 * t if s < 0 else 0),
            )
        )

    grid(39, 29, lambda t, v: (sheet(t, v), cover(t), (v, t)), blue)
    for j in range(9):
        line(
            lambda t: sheet(t, j * 0.113 + 0.053 * sin(18 * t) + 0.057),
            0.0021,
            cover,
            smoke,
            37,
            4,
        )
    for j in range(13):
        line(
            lambda v: sheet(0.041 + 0.076 * j + 0.014 * sin(7 * v), v),
            0.0022,
            cover(0.041 + 0.076 * j),
            smoke,
            27,
            4,
        )
    for j in range(17):
        t = 0.047 + 0.053 * j
        v = 0.269 + 0.417 * (j % 2)
        if j % 5 == 2:

            def moon(q):
                a = 5.1 * (q - 0.5)
                return sheet(t + 0.041 * sin(a), v + 0.151 * cos(a)) + X * 0.006 * s

            line(moon, lambda q: 0.009 * sin(pi * q) ** 0.713, cover(t), gold, 19, 6)
        else:
            for k in range(4):
                a = pi * k / 4
                line(
                    lambda q: sheet(
                        t + 0.049 * (q - 0.5) * sin(a), v + 0.179 * cos(a) * (q - 0.5)
                    )
                    + X * 0.006 * s,
                    0.0023,
                    cover(t),
                    rim,
                    8,
                    4,
                )
    for v in (0.011, 0.989):
        line(lambda t: sheet(t, v), 0.005, cover, iron, 39, 6)
    for i in range(31):
        p = sheet(1, i / 31)
        arc(
            [p, p - Z * 0.019, p + V((0.011 * cos(i), 0, -rand(0.034, 0.069)))],
            0.0021,
            cover(1),
            cloth,
            6,
            4,
        )
mesh.finish("Vigil")


def pose(name, t, p, key, beat):
    def vow(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    heed = vow(2, 11, 16, 26)
    doubt = vow(11, 21, 28, 36)
    breath = vow(21, 34, 38, 46)
    correct = vow(34, 47, 52, 64)
    echo = vow(38, 48, 48, 61)
    fade = vow(51, 63, 69, 87)
    hit = beat("Hit", 0.019, 0.167, 0.236, 0.487)
    hunch = beat("Hit", 0.159, 0.407, 0.661, 0.971)
    offer = beat("Victory", 0.011, 0.197, 0.303, 0.497)
    sing = beat("Victory", 0.196, 0.436, 0.597, 0.763)
    nod = beat("Victory", 0.51, 0.731, 0.847, 0.983)
    sink = beat("Yield", 0.013, 0.439)
    fold = beat("Yield", 0.361, 0.941)
    off = V(
        (
            0.023 * sin(p)
            + 0.06 * walk * cos(p)
            + 0.103 * heed
            - 0.131 * doubt
            - 0.087 * breath
            + 0.131 * correct
            - 0.114 * fade
            + 0.147 * hit
            - 0.076 * hunch
            + 0.117 * offer
            - 0.087 * sing
            + 0.129 * nod
            + 0.134 * sink
            - 0.109 * fold,
            0.021 * cos(p)
            - 0.041 * walk
            - 0.066 * heed
            - 0.048 * doubt
            + 0.096 * breath
            - 0.159 * correct
            + 0.046 * fade
            + 0.131 * hit
            - 0.131 * hunch
            - 0.074 * offer
            + 0.084 * sing
            - 0.123 * nod
            + 0.071 * sink
            - 0.117 * fold,
            -0.039
            + 0.021 * cos(p)
            - 0.057 * walk
            - 0.041 * walk * cos(2 * p)
            - 0.074 * heed
            - 0.081 * doubt
            + 0.01 * breath
            - 0.112 * correct
            - 0.061 * fade
            - 0.089 * hit
            - 0.163 * hunch
            - 0.053 * offer
            + 0.016 * sing
            - 0.141 * nod
            - 0.17 * sink
            - 0.169 * fold,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.091 * sin(p)
        + 0.186 * walk * cos(p)
        + 0.141 * heed
        - 0.183 * doubt
        - 0.21 * breath
        + 0.271 * correct
        - 0.163 * fade
        + 0.224 * hit
        - 0.169 * hunch
        + 0.181 * offer
        - 0.196 * sing
        + 0.196 * nod
        + 0.249 * sink
        - 0.191 * fold
    )
    knees = []
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.197 * cos(phase) * F + 0.158 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + 0.197 * X * s)
        knees.append(a + slide + top @ (k - a))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    mid = (knees[0] + knees[1]) * 0.5
    shift = V(
        (0.746 * mid.x, (0.791 - 0.087 * walk) * mid.y, -0.533 * off.z + 0.011 * walk)
    )
    key(
        "Coat",
        Q(Y, 0.126 * wave)
        @ Q(
            X,
            0.023 * cos(p)
            - 0.027 * walk
            + 0.017 * doubt
            - 0.026 * breath
            + 0.044 * correct
            - 0.033 * hit
            + 0.054 * hunch
            - 0.023 * sing
            + 0.037 * nod
            + 0.034 * fold,
        ),
        shift,
    )
    key(
        "Hem",
        Q(Y, 0.069 * wave)
        @ Q(
            X,
            0.037 * cos(p)
            - 0.023 * walk
            + 0.027 * doubt
            - 0.014 * breath
            + 0.031 * correct
            - 0.021 * hit
            + 0.014 * hunch
            - 0.014 * sing
            + 0.023 * nod
            + 0.05 * fold,
        ),
        V(
            (
                -0.854 * off.x,
                -0.906 * off.y + 0.233 * mid.y + 0.045 * walk,
                -0.63 * off.z + 0.013 * walk,
            )
        ),
    )
    bend = Q(
        Z,
        -0.03
        + 0.096 * cos(p)
        - 0.173 * walk * cos(p)
        + 0.271 * heed
        - 0.416 * doubt
        - 0.279 * breath
        + 0.31 * correct
        - 0.196 * fade
        - 0.419 * hit
        + 0.17 * hunch
        + 0.286 * offer
        - 0.273 * sing
        + 0.161 * nod
        + 0.097 * fold,
    ) @ Q(
        X,
        0.011
        + 0.031 * sin(p)
        + 0.091 * walk
        + 0.179 * heed
        + 0.127 * doubt
        - 0.209 * breath
        + 0.211 * correct
        - 0.107 * fade
        - 0.23 * hit
        + 0.319 * hunch
        + 0.129 * offer
        - 0.193 * sing
        + 0.213 * nod
        + 0.101 * sink
        + 0.234 * fold,
    )
    key("Chest", bend)
    nodding = (
        Q(
            Z,
            -0.097
            + 0.129 * sin(p)
            + 0.163 * walk * cos(p)
            + 0.164 * heed
            + 0.239 * doubt
            + 0.316 * breath
            - 0.229 * correct
            + 0.211 * fade
            + 0.497 * hit
            - 0.17 * hunch
            + 0.149 * offer
            + 0.287 * sing
            - 0.071 * nod
            + 0.187 * fold,
        )
        @ Q(
            X,
            -0.041
            + 0.077 * cos(p)
            - 0.076 * walk
            + 0.161 * heed
            + 0.136 * doubt
            - 0.133 * breath
            - 0.147 * correct
            + 0.179 * fade
            + 0.144 * hit
            + 0.169 * hunch
            + 0.124 * offer
            - 0.173 * sing
            + 0.217 * nod
            + 0.14 * sink
            + 0.163 * fold,
        )
        @ Q(Y, 0.627 * wave + 0.136 * heed - 0.121 * hit + 0.16 * fold)
    )
    key("Head", nodding)
    key(
        "Beard",
        Q(
            X,
            -0.074
            + 0.084 * sin(2 * p)
            + 0.116 * walk
            + 0.091 * heed
            - 0.113 * breath
            + 0.226 * correct
            - 0.167 * hit
            + 0.097 * hunch
            - 0.116 * sing
            + 0.163 * nod
            + 0.187 * fold,
        )
        @ Q(Y, 0.791 * wave),
    )
    for s, (a, k, h) in arms.items():
        if s < 0:
            # The mouthpiece remains at the groom's lips through the last note.
            pivot = chest + bend @ (head - chest) + bend @ nodding @ (lip - head)
            draw = (
                0.139 * walk
                + 0.113 * heed
                + 0.246 * doubt
                + 0.219 * fade
                + 0.391 * hit
                + 0.137 * hunch
                + 0.233 * offer
                + 0.161 * nod
                + 0.207 * sink
                + 0.336 * fold
            )
            aim = V(
                (
                    -0.614
                    + 0.061 * cos(p)
                    - 0.174 * walk
                    + 0.17 * heed
                    - 0.19 * doubt
                    + 0.217 * breath
                    + 0.631 * correct
                    - 0.117 * fade
                    - 0.147 * hit
                    + 0.184 * hunch
                    - 0.167 * offer
                    + 0.374 * sing
                    + 0.186 * nod
                    - 0.239 * fold,
                    -0.479
                    - 0.143 * heed
                    + 0.169 * doubt
                    - 0.161 * breath
                    - 0.317 * correct
                    + 0.139 * hit
                    - 0.137 * sing
                    + 0.124 * fold,
                    -0.659
                    + 0.139 * sin(p)
                    - 0.139 * walk
                    - 0.163 * heed
                    + 0.127 * doubt
                    + 0.743 * breath
                    + 0.413 * correct
                    - 0.116 * fade
                    + 0.591 * hit
                    - 0.141 * hunch
                    - 0.167 * offer
                    + 0.817 * sing
                    - 0.247 * nod
                    - 0.294 * fold,
                )
            ).normalized()
            q = axis.rotation_difference(aim) @ Q(axis, 0.107 * sin(p) + 0.69 * wave)
            target = pivot + q @ (h - lip) + draw * V((-0.413, -0.284, -0.913))
            key(
                "Correction",
                Q(axis, 0.39 * cos(p) + 0.791 * wave + 4.17 * echo),
                (q.inverted() @ (V((0, -2.419, 1.31)) - target - off) - (bell - h))
                * echo,
            )
        else:
            target = h + V(
                (
                    0.051 * cos(p)
                    + 0.066 * walk
                    - 0.091 * heed
                    + 0.183 * doubt
                    - 0.141 * breath
                    + 0.17 * correct
                    - 0.111 * fade
                    + 0.176 * hit
                    - 0.073 * hunch
                    - 0.123 * offer
                    + 0.191 * sing
                    - 0.103 * nod
                    + 0.156 * sink
                    + 0.117 * fold,
                    -0.091 * walk * cos(p)
                    - 0.127 * heed
                    + 0.131 * doubt
                    - 0.143 * breath
                    + 0.154 * correct
                    - 0.129 * fade
                    + 0.137 * hit
                    - 0.131 * hunch
                    - 0.17 * offer
                    + 0.079 * sing
                    - 0.083 * nod
                    + 0.117 * sink
                    - 0.073 * fold,
                    0.03 * sin(p)
                    + 0.131 * walk
                    + 0.177 * heed
                    + 0.113 * doubt
                    + 0.219 * breath
                    + 0.136 * correct
                    + 0.143 * fade
                    + 0.231 * hit
                    + 0.153 * hunch
                    + 0.347 * offer
                    + 0.241 * sing
                    + 0.127 * nod
                    + 0.074 * sink
                    + 0.191 * fold,
                )
            )
            q = Q(Z, 0.193 * sin(p) + 0.817 * wave) @ Q(
                X,
                0.137 * cos(p)
                + 0.131 * walk
                + 0.176 * heed
                - 0.21 * breath
                + 0.246 * correct
                - 0.211 * hit
                + 0.163 * hunch
                - 0.271 * offer
                + 0.296 * sing
                + 0.223 * nod
                + 0.413 * fold,
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.671 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)
        if s > 0:
            for j in sides:
                drape = Q(Y, 0.291 * wave - 0.136 * j - 0.21) @ Q(
                    X,
                    -0.246
                    + 0.096 * cos(p + j)
                    + 0.147 * walk
                    - 0.107 * heed
                    + 0.094 * doubt
                    - 0.119 * breath
                    + 0.143 * correct
                    + 0.176 * hit
                    - 0.16 * hunch
                    - 0.154 * offer
                    + 0.094 * sing
                    - 0.131 * nod
                    - 0.214 * fold,
                )
                key(f"Quilt.{j}", lo.inverted() @ drape)
                key(
                    f"Border.{j}",
                    Q(Y, 0.341 * wave - 0.083 * j)
                    @ Q(
                        X,
                        0.119 * sin(2 * p + j)
                        + 0.191 * walk
                        + 0.169 * heed
                        - 0.134 * breath
                        + 0.183 * correct
                        - 0.141 * hit
                        + 0.187 * hunch
                        - 0.131 * offer
                        + 0.171 * sing
                        - 0.129 * nod
                        + 0.169 * fold,
                    ),
                )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
