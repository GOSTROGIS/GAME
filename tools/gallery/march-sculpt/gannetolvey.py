"""Gannet Olvey. Two Sound Feet.
Blender 4.3.2 -- gannetolvey.py -- gannet_olvey/model.glb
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
rng = random.Random(7213)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Gannet Olvey", bpy.data.armatures.new("Last fitting")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.016))
chest = V((0, 0.004, 1.257))
head = V((0, -0.091, 1.782))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.103 * s, 0.007, 1.072))
    k = V((0.151 * s, -0.063 + 0.028 * s, 0.602))
    h = V((0.166 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.221 * s, 0.009, 1.576))
    k = V((0.403 * s, -0.109, 1.247))
    h = V((-0.358, -0.376, 1.492)) if s < 0 else V((0.313, -0.439, 1.227))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    p = head + X * s * 0.098 + Z * 0.131 + Y * 0.006
    joint(f"Ear.{s}", p, p + X * s * 0.174 + Z * 0.113, "Head")
    p = V((0.112 * s, 0.153, 1.585))
    joint(f"Scarf.{s}", p, p + Y * 0.129 - Z * 0.534, "Chest")
    joint(
        f"Tassel.{s}",
        p + Y * 0.129 - Z * 0.534,
        p + Y * 0.129 - Z * 0.672,
        f"Scarf.{s}",
    )
joint("Coat", V((0, 0, 1.081)), V((0, 0, 0.561)), "Root")
joint("Bag", V((-0.289, 0.004, 0.969)), V((-0.289, 0.004, 0.607)), "Root")
for j in range(7):
    a = (j - 3) * 0.397
    p = V((0.342 * sin(a), -0.308 * cos(a), 1.008 - 0.029 * cos(a)))
    joint(f"Trace.{j}", p, p - Z * 0.196, "Root")
buckle = arms[-1][2] + V((0.118, -0.067, 0.127))
joint("Seal", buckle, buckle + F * 0.063, "Hand.-1")
boot = arms[1][2] + V((-0.011, -0.034, 0.063))
joint("Tongue", boot + Z * 0.134, boot + Z * 0.266, "Hand.1")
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
            if label == "Angora":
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
    "Angora", (0.592, 0.459, 0.332), 0.022, 0.613, cloth="linen"
)
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Molasses", (0.246, 0.098, 0.018), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Russet", (0.222, 0.057, 0.009), 0.037, 0.418)
ash = surface("Cullet", (0.018, 0.006, 0.002))
beard = surface("Highlights", (0.578, 0.153, 0.033), 0.086, 0.531)
gold = surface("Spool rim", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Peacock", (0.013, 0.073, 0.069), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.392, 0.231, 0.119), 0.088, 0.623, cloth="linen")
silk = surface("Goat hair", (0.737, 0.618, 0.488), 0.092, 0.608, cloth="linen")
blue = surface("Reins", (0.119, 0.038, 0.012), 0.079, 0.663, cloth="linen")
smoke = surface("Cold kiln", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Madder", (0.189, 0.018, 0.004), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Seal", (0.987, 0.536, 0.059), 0.191, 0.349, 1.744)
horn = surface("Ridges", (0.046, 0.025, 0.019), 0.237, 0.439, cloth="iron")
mane = surface("Undercoat", (0.344, 0.201, 0.104), 0.068, 0.621, cloth="linen")
drape = surface("Saffron", (0.326, 0.039, 0.009), 0.117, 0.581, cloth="linen")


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


face = group("Head")
body = group("Chest")
hip = group("Root")
# Profile the oryx along its muzzle. The russet markings are dyed into
# the same UVs as the eye sockets so the two stripes follow the jaw.
fur = surface("Salt hide", (0.592, 0.459, 0.332), 0.041, 0.629)
fur.use_nodes = True
tree = fur.node_tree
n = 512
j, i = np.mgrid[0:n, 0:n]
t = j / n
q = abs(i / n - 0.5)
rng2 = np.random.default_rng(181)
nap = rng2.normal(0, 1, (n, n))
pile = sum(np.roll(nap, r, axis=0) for r in range(9)) / 3
tint = np.ones((n, n, 4), np.float32)
tint[:, :, :3] = np.array([0.832, 0.737, 0.638]) * (1 + 0.067 * pile[:, :, None])


def dye(w, c):
    w = np.clip(w, 0, 1)[:, :, None]
    tint[:, :, :3] = tint[:, :, :3] * (1 - w) + w * np.array(c)


dye(
    np.exp(-(((q - 0.295) / 0.134) ** 2) - ((t - 0.44) / 0.266) ** 2) * 0.51,
    [0.531, 0.359, 0.236],
)
dye(
    np.clip(0.75 + 0.093 * pile + 0.041 * nap, 0, 0.98)
    * np.exp(
        -(
            (
                (q - 0.143 - 0.033 * np.cos(11 * t - 4.17))
                / (0.026 + 0.007 * np.sin(14 * t))
            )
            ** 6
        )
    )
    * np.clip((0.845 - t) * 14, 0, 1),
    [0.47, 0.183, 0.061],
)
dye(
    0.916 * np.exp(-(((q - 0.174) / 0.041) ** 2) - ((t - 0.41) / 0.054) ** 2),
    [0.121, 0.042, 0.017],
)
dye(
    0.871 * np.exp(-((q / 0.017) ** 4) - ((t - 0.319) / 0.241) ** 4),
    [0.446, 0.211, 0.096],
)
dye(np.clip(7 * (t - 0.874), 0, 0.791), [0.112, 0.079, 0.062])
pic = bpy.data.images.new("Oryx markings", width=n, height=n)
pic.pixels.foreach_set(tint.ravel())
pic.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = pic
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
U = F * 0.566 + Z * 0.824


def muzzle(t, q):
    y, z, x, r = profile(
        [
            (-0.106, 0.156, 0.002, 0.002),
            (-0.034, 0.124, 0.122, 0.134),
            (0.054, 0.104, 0.147, 0.134),
            (0.123, 0.074, 0.112, 0.098),
            (0.196, 0.027, 0.086, 0.079),
            (0.285, -0.023, 0.069, 0.061),
            (0.321, -0.041, 0.062, 0.057),
            (0.35, -0.056, 0.039, 0.031),
            (0.357, -0.058, 0.001, 0.001),
        ],
        t,
    )
    a = (q - 0.5) * tau
    return head + F * y + Z * z + X * x * sin(a) + U * r * cos(a)


grid(78, 88, lambda t, q: (muzzle(t, q), face, (q, t)), fur)
for s in sides:
    normal = (X * s + 0.529 * F + 0.341 * Z).normalized()
    horiz = (F - 0.529 * X * s).normalized()
    up = horiz.cross(normal) * s
    eye = muzzle(0.398, 0.5 + 0.173 * s)

    def lid(q, v):
        return (
            eye
            + horiz * (q - 0.5) * 0.082
            + up * (v * 0.022 * sin(q * pi) - 0.012 * q)
            + normal * (0.013 + 0.009 * sin(q * pi) - 0.006 * v * v)
        )

    grid(29, 12, lambda q, v: (lid(q, 2 * v - 1), face, (q, v)), black, s > 0)
    for h in sides:
        line(
            lambda q: lid(q, h),
            lambda t: 0.0025 + (0.005 if h > 0 else 0.002) * sin(pi * t),
            face,
            ash if h > 0 else shade,
            26,
            7,
        )
        line(lambda q: lid(q, h) + up * 0.008 * h, 0.0029, face, silver, 23, 6)
    for m, a, b, d in ((iris, 0.019, 0.019, 0.001), (black, 0.018, 0.007, 0.002)):
        grid(
            31,
            6,
            lambda q, v: (
                lid(0.51 + a * v * cos(tau * q) / 0.082, b * v * sin(tau * q) / 0.022)
                + normal * d,
                face,
                (q, v),
            ),
            m,
            s > 0,
        )
    stud(lid(0.624, 0.449) + normal * 0.004, 0.0034, face, glint, 9)
    for i in range(19):
        p = lid(i / 20, 1)
        arc(
            [
                p,
                p + normal * 0.011,
                p + normal * 0.017 - horiz * 0.006 + up * rand(0.004, 0.012),
            ],
            lambda v: 0.0018 * (1 - v),
            face,
            ash,
            6,
            4,
        )
    for i in range(48):
        p = lid(rand(0.013, 0.983), 1) + up * rand(0.013, 0.036) - normal * 0.004
        arc(
            [
                p,
                p + normal * 0.014,
                p
                + normal * 0.011
                - horiz * rand(0.013, 0.027)
                + up * rand(0.001, 0.019),
            ],
            lambda v: 0.0046 * (1 - v),
            face,
            rng.choice([skin, mane, silk]),
            7,
            5,
        )
    c = muzzle(0.807, 0.5 + s * 0.116)
    oval(c, X * 0.012, F * 0.019, Z * 0.021, black, face, 19, 12)
    loop(c + F * 0.004, F * 0.017 + X * s * 0.003, Z * 0.019, 0.004, face, ash)
    for j in range(17):
        q = 0.5 + s * rand(0.127, 0.302)
        p = muzzle(rand(0.761, 0.886), q)
        stud(p, 0.0014, face, shade, 6)
        arc(
            [
                p,
                p + X * s * 0.017 - Z * 0.003,
                p + X * s * rand(0.034, 0.057) - Z * 0.021,
            ],
            lambda t: 0.00063 * (1 - t),
            face,
            cloth,
            6,
            4,
        )
    p = head + X * s * 0.098 + Z * 0.131 + Y * 0.006
    w = group(f"Ear.{s}")

    def ear(t, q):
        return p + V(
            (
                s * (0.191 * t + 0.028 * q),
                0.041 * t + 0.029 * q * q,
                0.129 * t + 0.062 * sin(pi * t) * q,
            )
        )

    grid(27, 16, lambda t, q: (ear(t, 2 * q - 1), w, (t, q)), mane, s < 0)
    grid(
        19,
        13,
        lambda t, q: (ear(0.08 + 0.812 * t, 1.434 * q - 0.717) + F * 0.003, w, (t, q)),
        horn,
        s < 0,
    )
    for h in sides:
        line(lambda t: ear(t, h), lambda t: 0.017 * (1 - t) + 0.002, w, skin, 23, 7)
    for i in range(28):
        u = rand(-1, 1)
        p0 = ear(rand(0.019, 0.491), u)
        arc(
            [
                p0,
                p0 + F * 0.014,
                p0 + F * 0.018 + X * s * rand(0.027, 0.048) + Z * rand(-0.021, 0.033),
            ],
            lambda t: 0.003 * (1 - t),
            w,
            skin,
            7,
            4,
        )

    # Long backward arc with diminishing corrugations and pale wear on each leading edge.
    def saber(t):
        return (
            head
            + X * s * (0.067 + 0.19 * t - 0.131 * t**2)
            + Y * (-0.057 + 0.91 * t**1.73)
            + Z * (0.211 + 0.851 * t - 0.742 * t * t)
        )

    def rad(t):
        return (0.051 + 0.0018 * sin(221 * t)) * (1 - t) ** 0.769 + 0.0012

    line(saber, rad, face, horn, 107, 16)
    for j in range(34):
        t = j / 42
        ring(
            saber(t),
            saber(t + 0.006) - saber(t),
            rad(t),
            face,
            soot if j % 3 else gray,
            0.0049 * (1 - t),
            16,
        )
    ring(saber(0.021), saber(0.028) - saber(0.021), 0.052, face, mane, 0.013)
    for i in range(56):
        p = muzzle(rand(0.187, 0.429), 0.5 + s * rand(0.229, 0.357))
        arc(
            [
                p,
                p + X * s * 0.016,
                p + X * s * rand(0.009, 0.026) + Y * 0.073 - Z * rand(0.011, 0.051),
            ],
            lambda t: 0.007 * (1 - t),
            face,
            rng.choice([mane, skin, silk]),
            7,
            4,
        )
line(
    lambda q: muzzle(0.786 + 0.123 * sin(q * pi), 0.145 + 0.71 * q),
    0.0045,
    face,
    ash,
    47,
    6,
)
line(
    lambda t: V((0, 0.029 - 0.112 * t, 1.521 + 0.357 * t)),
    lambda t: 0.133 - 0.034 * t,
    lambda t: mix("Chest", "Head", ease((t - 0.231) / 0.609)),
    mane,
    17,
    21,
)
for i in range(63):
    a = rand(-1.311, 1.311)
    p = head + V((0.095 * sin(a), 0.076 + 0.079 * cos(a), rand(0.034, 0.139)))
    arc(
        [
            p,
            p + Y * 0.096 - Z * 0.101,
            p + Y * rand(0.091, 0.15) - Z * rand(0.148, 0.281),
        ],
        lambda t: 0.017 * (1 - 0.963 * t),
        lambda t: mix("Head", "Chest", t),
        rng.choice([skin, mane, silk]),
        12,
        6,
    )
# The gold fern pattern is woven in UV space, turning over the pleats.
silks = surface("Brocade", (0.019, 0.072, 0.067), 0.229, 0.547)
silks.use_nodes = True
tree = silks.node_tree
n = 512
y, x = np.mgrid[0:n, 0:n] / n
x = (x * 9) % 1
y = (y * 4) % 1
vein = 0.487 + 0.166 * np.sin(6.28 * y)
ink = 0.91 * np.exp(-(((x - vein) / 0.021) ** 2))
for j in range(9):
    d = 0.072 + 0.099 * j
    for s in sides:
        u = (x - 0.487 - 0.166 * sin(tau * d)) * s
        w = np.clip((u + 0.011) / 0.211, 0, 1)
        ink += np.exp(
            -(((y - d - 0.083 * w - 0.044 * np.sin(3.14 * w)) / 0.026) ** 2)
        ) * np.sin(w * pi)
goldwork = np.ones((n, n, 4), np.float32)
goldwork[:, :, :3] = (
    np.array([0.094, 0.247, 0.239])
    + np.minimum(1, ink[:, :, None]) * np.array([0.571, 0.251, 0.043])
) * (1 + 0.146 * pile[:, :, None])
pic = bpy.data.images.new("Wild fennel", width=n, height=n)
pic.pixels.foreach_set(goldwork.ravel())
pic.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = pic
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])


def gown(t, q):
    z, x, y = profile(
        [
            (0.219, 0.429, 0.443),
            (0.664, 0.378, 0.364),
            (0.949, 0.319, 0.288),
            (1.103, 0.242, 0.198),
            (1.201, 0.267, 0.219),
            (1.38, 0.273, 0.212),
            (1.576, 0.271, 0.167),
            (1.619, 0.136, 0.113),
        ],
        t,
    )
    a = tau * q
    r = 0.021 * cos(13 * a + 4 * t) + 0.011 * sin(21 * t + 17 * a)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a),
            z + (0.025 * cos(15 * a) + 0.141 * cos(a) + 0.101) * max(0, 1 - 5 * t),
        )
    )


def weight(t):
    if t < 0.42:
        return mix("Coat", "Root", ease((t - 0.145) / 0.263))
    return mix("Root", "Chest", ease((t - 0.421) / 0.312))


def slit(t, q):
    gap = 0.069 * max(0.011, 1 - 2.47 * t)
    return gown(t, gap + (1 - 2 * gap) * q)


grid(49, 88, lambda t, q: (slit(t, q), weight(t), (q, t)), silks)
for j in (0, 1):
    line(lambda t: slit(t, j), 0.008, weight, gold, 51)
    for i in range(21):
        t = 0.019 + 0.041 * i
        stud(slit(t, j), 0.009, weight(t), rim)
for t in (0.006, 0.033, 0.891):
    line(lambda q: slit(t, q), 0.007, weight(t), cloth, 83, 6)
grid(
    29,
    26,
    lambda t, q: (
        gown(0.021 + 0.452 * t, (q - 0.5) * 0.142) + Y * 0.061,
        weight(0.021 + 0.452 * t),
        (q, t),
    ),
    red,
)
for i in range(7):
    line(
        lambda q: V(
            (
                (0.233 + 0.008 * i) * sin(q * tau),
                -(0.203 + 0.011 * i) * cos(q * tau),
                1.551 + 0.019 * i - 0.087 * cos(q * tau) + 0.014 * sin(23 * q + i),
            )
        ),
        0.034,
        body,
        drape if i % 3 == 1 else red,
        59,
        8,
    )
for s in sides:
    w = group(f"Scarf.{s}")
    p = V((0.112 * s, 0.153, 1.585))

    def hanging(t, q):
        return p + V(
            (
                0.124 * (q - 0.5) + 0.094 * s * sin(t * pi),
                0.129 * t + 0.026 * sin(t * 9 + q * 17) + 0.091 * sin(pi * t),
                -0.534 * t + 0.047 * t * cos(q * 27),
            )
        )

    grid(26, 39, lambda t, q: (hanging(t, q), w, (q, t)), drape)
    for q in (0.026, 0.932):
        line(lambda t: hanging(t, q), 0.004, w, red)
    w = group(f"Tassel.{s}")
    c = p + Y * 0.129 - Z * 0.534
    line(lambda t: c - Z * 0.137 * t, 0.006, w, gold)
    stud(c - Z * 0.137, 0.026, w, rim, 12)


def clasp(c, u, v, w, m=gold):
    corners = [
        c + u * i + v * j for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))
    ]
    arc(corners, 0.0058, w, m, 21, 6)
    for p in corners[:4]:
        stud(p, 0.009, w, m, 6)
    line(lambda t: c + u * (2 * t - 1), 0.004, w, m, 4)
    line(lambda t: c + v * t, 0.004, w, rim, 4)


def waist(t, q):
    return V(
        (
            0.318 * sin(q * tau),
            -0.268 * cos(q * tau),
            0.986 + 0.129 * t + 0.018 * cos(24 * q),
        )
    )


grid(7, 67, lambda t, q: (waist(t, q), hip, (q, t)), leather)
for j in range(17):
    a = tau * j / 17
    clasp(
        waist(0.489, j / 17) + V((0.011 * sin(a), -0.011 * cos(a), 0)),
        (X * cos(a) + Y * sin(a)) * 0.036,
        Z * 0.042,
        hip,
    )
for j in range(7):
    a = (j - 3) * 0.397
    p = V((0.342 * sin(a), -0.308 * cos(a), 1.008 - 0.029 * cos(a)))
    u = X * cos(a) + Y * sin(a)
    v = X * sin(a) + F * cos(a)
    w = group(f"Trace.{j}")

    def strap(t, q):
        return (
            p
            + v * (0.062 * t - 0.061 * exp(-23 * t))
            + u * (q - 0.5) * 0.069
            - Z * (0.219 + 0.051 * sin(j * 8)) * t
        )

    grid(19, 4, lambda t, q: (strap(t, q), w, (q, t)), blue)
    for q in (0.05, 0.95):
        line(lambda t: strap(t, q), 0.004, w, leather, 17, 5)
    clasp(strap(0.491, 0.5) + v * 0.009, u * 0.037, Z * 0.039, w)
    for i in range(5):
        stud(strap(0.623 + i * 0.081, 0.5), 0.006, w, soot)
arc(
    [
        V((-0.201, 0.182, 1.091)),
        V((-0.17, 0.164, 1.394)),
        V((-0.206, 0.014, 1.689)),
        V((-0.162, -0.19, 1.424)),
        V((-0.286, -0.138, 0.862)),
    ],
    0.032,
    body,
    leather,
    37,
    8,
)
w = group("Bag")
c = V((-0.368, -0.021, 0.791))


def bag(t, q):
    a = q * tau
    r = 0.924 + 0.086 * sin(pi * t)
    return c + V(
        (
            r * 0.119 * cos(a) / (0.069 + cos(a) ** 2) ** 0.361,
            r * 0.162 * sin(a) / (0.069 + sin(a) ** 2) ** 0.361,
            (t - 0.5) * 0.331,
        )
    )


grid(19, 33, lambda t, q: (bag(t, q), w, (q, t)), blue)
for i in (0, 1):
    grid(
        6,
        33,
        lambda t, q: (bag(i, q).lerp(c + Z * (i - 0.5) * 0.331, t), w, (q, t)),
        leather,
        i == 0,
    )
    line(lambda q: bag(i, q), 0.009, w, gold, 29, 5)
grid(
    9,
    15,
    lambda t, v: (bag(0.57 + 0.43 * t, 0.311 + 0.374 * v) - X * 0.009, w, (v, t)),
    leather,
)
clasp(c - X * 0.134 + Z * 0.031, Y * 0.053, Z * 0.036, w)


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
    sleeve(a, k, 0.129, 0.104, w, cloth)
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.096, 0.058, w, mane)
    for i in range(7):
        ring(
            k.lerp(h, 0.144 + 0.103 * i),
            h - k + X * 0.194 * sin(i),
            0.103 - 0.0049 * i,
            w,
            cloth,
            0.018,
            19,
        )
    for i in range(34):
        a = i * tau / 34
        d = F * cos(a) + X * sin(a)
        p = h + Z * 0.091 + d * 0.057
        arc(
            [p, p + 0.011 * d - 0.074 * Z, p + 0.031 * d - Z * rand(0.087, 0.167)],
            lambda t: 0.011 * (1 - t),
            w,
            rng.choice([mane, silk, skin]),
            8,
            4,
        )
    w = group(f"Foot.{s}")
    for l in sides:

        def hoof(t, q):
            z, y, x, r = profile(
                [
                    (0.00027, 0.087, 0.041, 0.126),
                    (0.011, 0.086, 0.042, 0.122),
                    (0.052, 0.063, 0.044, 0.107),
                    (0.111, 0.024, 0.033, 0.073),
                    (0.166, 0, 0.019, 0.037),
                ],
                t,
            )
            return (
                h
                + F * (y + r * cos(q * tau))
                + X
                * (
                    x * sin(q * tau)
                    + l * (0.043 + 0.008 * cos(q * tau))
                    + 0.041 * s * (1 - t) ** 2
                )
                + Z * (z - 0.166)
            )

        grid(16, 29, lambda t, q: (hoof(t, q), w, (q, t)), horn)
        grid(
            3,
            29,
            lambda t, q: (
                hoof(0, q).lerp(
                    h + F * 0.087 + X * (0.041 * s + 0.043 * l) - Z * 0.1657, t
                ),
                w,
                (q, t),
            ),
            ash,
        )
        line(lambda q: hoof(0.139, q), 0.003, w, gray, 26, 5)
    oval(h + F * 0.013, X * 0.079, Y * 0.081, Z * 0.089, skin, w, 19, 11)
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.107, 0.084, w, red)
    u, v = axes(k - a)

    def puff(t, q):
        r = 0.131 + 0.018 * sin(t * 7 + 12 * q * tau)
        return a.lerp(k, -0.077 + 0.536 * t) + r * (u * cos(q * tau) + v * sin(q * tau))

    grid(19, 49, lambda t, q: (puff(t, q), w, (q, t)), silks)
    line(lambda q: puff(0.967, q), 0.006, w, gold, 47, 5)
    for j in range(9):

        def slash(t, q):
            a0 = tau * (j + 0.733 * q + 0.412 * t) / 9
            r = 0.107 + 0.071 * sin(t * pi) + 0.011 * sin(q * 11)
            return a.lerp(k, 0.247 + 0.819 * t) + r * (u * cos(a0) + v * sin(a0))

        grid(17, 8, lambda t, q: (slash(t, q), w, (q, t)), cloth)
        line(lambda t: slash(t, 0.891), 0.003, w, mane, 16, 4)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.127, 0.061, w, cloth)
    for j in range(5):
        ring(k.lerp(h, 0.083 + 0.132 * j), h - k, 0.121 - 0.012 * j, w, cloth, 0.017)
    sleeve(k.lerp(h, 0.731), h, 0.079, 0.062, w, blue)
    for j in range(3):
        ring(k.lerp(h, 0.789 + 0.096 * j), h - k, 0.078 - 0.006 * j, w, gold, 0.006)
    w = group(f"Hand.{s}")
    oval(h, X * 0.067, Y * 0.051, Z * 0.048, skin, w, 21, 13)
    for j in range(4):
        if s < 0:
            p = h + F * (0.037 - 0.024 * j) + X * 0.027
            tip = buckle + V(
                (-0.014 + 0.012 * j, -0.012 + 0.009 * j, -0.036 - 0.021 * j)
            )
            points = [
                p,
                p + F * 0.041 + X * 0.046 + Z * 0.03,
                tip - X * 0.041 - Z * 0.011,
                tip,
            ]
        else:
            p = h + X * (0.019 - 0.027 * j)
            points = [
                p,
                p + F * 0.097 - Z * 0.013,
                p + F * 0.121 + Z * 0.012,
                p + F * 0.103 + Z * (0.069 - 0.009 * j),
            ]
        arc(points, lambda t: 0.016 - 0.006 * t, w, skin, 16, 8)
        oval(points[-1], X * 0.011, Y * 0.012, Z * 0.013, mane, w, 9, 6)
        stud(points[2], 0.012, w, skin, 9)
    if s < 0:
        arc(
            [h + Y * 0.023, h + Y * 0.039 + Z * 0.063, buckle + Y * 0.009 - Z * 0.036],
            0.019,
            w,
            skin,
        )
    else:
        arc(
            [
                h + X * 0.027,
                h + X * 0.071 + Y * 0.039 + Z * 0.027,
                h + X * 0.05 + Y * 0.024 + Z * 0.079,
            ],
            0.019,
            w,
            skin,
        )
clasp(buckle, X * 0.036, Z * 0.036, group("Hand.-1"), rim)
clasp(buckle + F * 0.011, X * 0.033, Z * 0.033, group("Seal"), light)
w = group("Hand.1")


def shoe(t, q):
    x, y, z, d = profile(
        [
            (-0.207, 0.001, 0.041, 0.001),
            (-0.177, 0.043, 0.037, 0.021),
            (-0.073, 0.07, 0.049, 0.051),
            (0.013, 0.064, 0.073, 0.071),
            (0.094, 0.063, 0.084, 0.083),
            (0.132, 0.004, 0.079, 0.006),
        ],
        t,
    )
    a = q * tau
    return boot + V((x, y * cos(a), z + d * sin(a)))


grid(29, 28, lambda t, q: (shoe(t, q), w, (q, t)), leather)


def rimline(t):
    return boot + V((-0.037 + 0.169 * cos(t * tau), 0.069 * sin(t * tau), 0.014))


line(rimline, 0.013, w, soot, 36, 6)
oval(boot - X * 0.037 + Z * 0.013, X * 0.169, Y * 0.067, Z * 0.014, soot, w, 23, 9)


def ankle(t, q):
    a = q * tau
    return boot + V(
        (
            0.037 + 0.086 * cos(a) + 0.017 * t,
            0.074 * sin(a),
            0.09 + 0.172 * t + 0.017 * cos(a) * t,
        )
    )


grid(19, 28, lambda t, q: (ankle(t, q), w, (q, t)), blue)
line(lambda q: ankle(0.981, q), 0.006, w, mane)
oval(boot + X * 0.057 + Z * 0.238, X * 0.081, Y * 0.067, Z * 0.014, black, w, 23, 9)
for j in range(5):
    stud(ankle(0.286 + 0.127 * j, 0.597), 0.007, w, rim)
for t in (0.064, 0.112):
    line(lambda q: ankle(t, q), 0.014, w, soot)
clasp(boot + X * 0.036 + Z * 0.112 + F * 0.091, X * 0.027, Z * 0.022, w)
w = group("Tongue")
grid(
    14,
    7,
    lambda t, q: (
        boot
        + V(
            (
                -0.05 - 0.034 * t * t,
                0.087 * (q - 0.5),
                0.132 + 0.141 * t + 0.004 * sin(8 * q),
            )
        ),
        w,
        (q, t),
    ),
    leather,
)
mesh.finish("Two Sound Feet")


def pose(name, t, p, key, beat):
    def tell(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    gait = float(name == "Move")
    show = tell(3, 13, 18, 31)
    compare = tell(12, 25, 28, 37)
    wind = tell(24, 34, 39, 47)
    point = tell(36, 46, 53, 64)
    prove = tell(40, 48, 48, 66)
    stow = tell(51, 65, 72, 86)
    flinch = beat("Hit", 0.009, 0.142, 0.213, 0.493)
    shield = beat("Hit", 0.103, 0.434, 0.598, 0.931)
    weigh = beat("Victory", 0.011, 0.207, 0.308, 0.529)
    correct = beat("Victory", 0.268, 0.474, 0.581, 0.768)
    raise_ = beat("Victory", 0.531, 0.751, 0.824, 0.993)
    bow = beat("Yield", 0.006, 0.538)
    resign = beat("Yield", 0.327, 0.954)
    off = V(
        (
            -0.022 * sin(p)
            - 0.042 * gait * cos(p)
            + 0.049 * show
            - 0.081 * compare
            - 0.071 * wind
            + 0.147 * point
            - 0.093 * stow
            + 0.113 * flinch
            - 0.061 * shield
            + 0.068 * weigh
            - 0.097 * correct
            + 0.062 * raise_
            + 0.112 * bow
            - 0.051 * resign,
            0.018 * cos(p)
            - 0.019 * gait
            - 0.068 * show
            - 0.087 * compare
            + 0.092 * wind
            - 0.143 * point
            + 0.062 * stow
            + 0.113 * flinch
            - 0.077 * shield
            - 0.043 * weigh
            - 0.091 * correct
            + 0.082 * raise_
            + 0.127 * bow
            - 0.143 * resign,
            -0.037
            + 0.016 * sin(p)
            - 0.073 * gait
            - 0.042 * gait * cos(2 * p)
            - 0.029 * show
            - 0.054 * compare
            + 0.012 * wind
            - 0.107 * point
            - 0.062 * stow
            - 0.094 * flinch
            - 0.137 * shield
            - 0.037 * weigh
            - 0.091 * correct
            + 0.017 * raise_
            - 0.163 * bow
            - 0.152 * resign,
        )
    )
    key("Root", Q(), off)
    sway = (
        0.071 * sin(p)
        + 0.163 * gait * cos(p)
        + 0.117 * show
        - 0.143 * compare
        - 0.218 * wind
        + 0.237 * point
        - 0.178 * stow
        + 0.219 * flinch
        - 0.277 * shield
        + 0.149 * weigh
        - 0.206 * correct
        + 0.133 * raise_
        + 0.147 * bow
        + 0.102 * resign
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + gait * (0.203 * F * cos(phase) + 0.154 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.267 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Coat",
        Q(Y, 0.321 * sway)
        @ Q(
            X,
            0.049 * sin(2 * p)
            + 0.091 * gait
            - 0.076 * compare
            + 0.107 * point
            - 0.096 * flinch
            + 0.083 * shield
            + 0.147 * resign,
        ),
        Z * (0.021 - 0.813 * off.z + 0.046 * gait + 0.071 * bow + 0.089 * resign),
    )
    key(
        "Bag",
        Q(
            Y,
            0.214
            + 0.076 * cos(p)
            + 0.546 * sway
            + 0.131 * gait
            + 0.147 * point
            + 0.101 * flinch
            + 0.136 * shield
            + 0.149 * correct
            + 0.233 * bow,
        )
        @ Q(X, 0.071 * sin(p) + 0.639 * sway),
    )
    for i in range(7):
        a = (i - 3) * 0.397
        key(
            f"Trace.{i}",
            Q(F * cos(a) + X * sin(a), 0.117 * sin(2 * p + i) + 0.724 * sway)
            @ Q(
                X * cos(a) + Y * sin(a),
                -0.167
                + 0.093 * cos(p + i)
                - 0.137 * gait
                - 0.084 * compare
                - 0.174 * point
                - 0.161 * flinch
                - 0.123 * shield
                - 0.139 * correct
                - 0.253 * bow
                - 0.246 * resign,
            ),
        )
    bend = Q(
        Z,
        -0.064
        + 0.097 * cos(p)
        + 0.207 * gait * cos(p)
        - 0.263 * show
        + 0.177 * compare
        - 0.542 * wind
        + 0.462 * point
        - 0.206 * stow
        + 0.493 * flinch
        - 0.284 * shield
        - 0.213 * weigh
        + 0.298 * correct
        + 0.174 * raise_
        - 0.137 * bow
        + 0.189 * resign,
    ) @ Q(
        X,
        0.041
        + 0.024 * sin(p)
        + 0.116 * gait
        + 0.129 * show
        + 0.153 * compare
        - 0.207 * wind
        + 0.193 * point
        - 0.169 * stow
        - 0.274 * flinch
        + 0.317 * shield
        + 0.077 * weigh
        + 0.197 * correct
        - 0.157 * raise_
        + 0.167 * bow
        + 0.287 * resign,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            -0.071
            + 0.254 * sin(p)
            - 0.219 * gait * cos(p)
            + 0.523 * show
            - 0.317 * compare
            + 0.199 * wind
            - 0.491 * point
            + 0.397 * stow
            - 0.365 * flinch
            + 0.394 * shield
            + 0.527 * weigh
            - 0.497 * correct
            - 0.412 * raise_
            + 0.289 * bow
            - 0.457 * resign,
        )
        @ Q(
            X,
            -0.093
            + 0.079 * cos(p)
            - 0.107 * gait
            + 0.107 * show
            + 0.149 * compare
            - 0.118 * wind
            - 0.173 * point
            + 0.226 * stow
            + 0.221 * flinch
            + 0.161 * shield
            + 0.193 * weigh
            + 0.161 * correct
            - 0.271 * raise_
            + 0.184 * bow
            + 0.087 * resign,
        )
        @ Q(Y, 0.547 * sway),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Ear.{s}",
            Q(
                Z,
                s
                * (
                    0.171 * sin(3 * p + s)
                    + 0.219 * gait
                    + 0.116 * show
                    - 0.263 * compare
                    + 0.396 * wind
                    - 0.274 * point
                    + 0.361 * flinch
                    + 0.163 * shield
                    - 0.246 * weigh
                    + 0.191 * correct
                    + 0.269 * raise_
                    + 0.318 * bow
                ),
            )
            @ Q(
                Y,
                s
                * (
                    0.161 * cos(2 * p + s)
                    + 0.121 * wind
                    + 0.316 * point
                    - 0.136 * stow
                    + 0.463 * flinch
                    + 0.172 * shield
                    - 0.174 * correct
                    - 0.341 * raise_
                    + 0.479 * resign
                ),
            ),
        )
        key(
            f"Scarf.{s}",
            Q(
                X,
                0.164
                + 0.064 * sin(p + s)
                + 0.236 * gait
                + 0.21 * show
                + 0.067 * compare
                - 0.121 * wind
                + 0.276 * point
                + 0.196 * shield
                + 0.113 * weigh
                + 0.182 * correct
                + 0.17 * bow
                + 0.092 * resign,
            )
            @ Q(Y, 0.347 * sway - 0.127 * s),
        )
        key(
            f"Tassel.{s}",
            Q(Y, 0.163 * sin(2 * p + s) + 0.717 * sway)
            @ Q(
                X,
                0.177 * cos(p + s)
                + 0.268 * gait
                - 0.167 * compare
                + 0.347 * wind
                - 0.287 * point
                + 0.266 * flinch
                - 0.179 * correct
                - 0.196 * bow
                + 0.307 * resign,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    0.034 * sin(p)
                    - 0.073 * gait
                    - 0.024 * show
                    + 0.189 * compare
                    - 0.107 * wind
                    + 0.246 * point
                    - 0.064 * stow
                    + 0.117 * flinch
                    + 0.197 * shield
                    + 0.017 * weigh
                    + 0.187 * correct
                    - 0.082 * raise_
                    - 0.024 * bow
                    + 0.073 * resign,
                    0.127 * gait * cos(p)
                    + 0.156 * show
                    - 0.167 * compare
                    + 0.189 * wind
                    - 0.303 * point
                    + 0.133 * stow
                    - 0.169 * flinch
                    - 0.157 * shield
                    + 0.132 * weigh
                    - 0.177 * correct
                    - 0.058 * raise_
                    + 0.124 * bow
                    - 0.183 * resign,
                    0.046 * cos(p)
                    - 0.257 * gait
                    - 0.243 * show
                    - 0.137 * compare
                    + 0.181 * wind
                    - 0.257 * point
                    - 0.211 * stow
                    + 0.133 * flinch
                    - 0.169 * shield
                    - 0.196 * weigh
                    - 0.231 * correct
                    + 0.249 * raise_
                    - 0.324 * bow
                    - 0.119 * resign,
                )
            )
            q = (
                Q(
                    Z,
                    0.187 * sin(p)
                    + 0.267 * gait
                    + 0.171 * show
                    + 0.267 * compare
                    - 0.436 * wind
                    + 0.191 * point
                    - 0.416 * stow
                    + 0.279 * flinch
                    + 0.381 * shield
                    + 0.172 * weigh
                    + 0.261 * correct
                    - 0.179 * raise_
                    - 0.294 * bow
                    + 0.213 * resign,
                )
                @ Q(
                    X,
                    0.136 * cos(p)
                    + 0.486 * gait
                    + 0.171 * show
                    + 0.281 * compare
                    - 0.436 * wind
                    + 0.578 * point
                    + 0.267 * stow
                    - 0.416 * flinch
                    + 0.276 * shield
                    + 0.496 * weigh
                    + 0.32 * correct
                    - 0.214 * raise_
                    + 0.663 * resign,
                )
                @ Q(Y, -0.114 + 0.849 * sway)
            )
            key(
                "Seal",
                Q(Y, 0.116 * sin(p) + 0.364 * sway + 2.657 * prove),
                (q.inverted() @ (V((0, -2.226, 1.156)) - target - off) - (buckle - h))
                * prove,
            )
        else:
            target = h + V(
                (
                    0.028 * cos(p)
                    + 0.087 * gait
                    - 0.148 * show
                    - 0.153 * compare
                    + 0.129 * wind
                    + 0.197 * point
                    - 0.168 * stow
                    + 0.163 * flinch
                    - 0.143 * shield
                    - 0.114 * weigh
                    - 0.089 * correct
                    + 0.142 * raise_
                    + 0.084 * bow
                    - 0.147 * resign,
                    -0.112 * gait * cos(p)
                    - 0.136 * show
                    + 0.068 * compare
                    - 0.078 * wind
                    + 0.169 * point
                    - 0.121 * stow
                    + 0.129 * flinch
                    - 0.037 * shield
                    - 0.109 * weigh
                    + 0.089 * correct
                    + 0.119 * raise_
                    - 0.094 * bow
                    - 0.184 * resign,
                    0.023 * sin(p)
                    + 0.071 * gait
                    + 0.139 * show
                    - 0.089 * compare
                    + 0.091 * wind
                    - 0.044 * point
                    + 0.246 * stow
                    + 0.197 * flinch
                    + 0.036 * shield
                    + 0.213 * weigh
                    - 0.121 * correct
                    + 0.013 * raise_
                    + 0.059 * bow
                    - 0.114 * resign,
                )
            )
            q = (
                Q(
                    Z,
                    0.136 * sin(p)
                    + 0.481 * show
                    - 0.297 * compare
                    - 0.391 * wind
                    + 0.427 * point
                    - 0.396 * stow
                    + 0.331 * flinch
                    - 0.139 * shield
                    + 0.69 * weigh
                    - 0.487 * correct
                    - 0.156 * raise_
                    + 0.217 * resign,
                )
                @ Q(
                    Y,
                    0.113 * cos(p)
                    + 0.147 * show
                    - 0.297 * compare
                    + 0.196 * wind
                    - 0.224 * point
                    + 0.296 * flinch
                    - 0.137 * shield
                    + 0.307 * weigh
                    - 0.247 * correct
                    - 0.137 * resign,
                )
                @ Q(X, 0.413 * sway)
            )
            key(
                "Tongue",
                Q(
                    Y,
                    0.17 * cos(2 * p)
                    + 0.567 * sway
                    - 0.071 * show
                    + 0.243 * compare
                    - 0.267 * point
                    + 0.179 * shield
                    + 0.241 * weigh
                    - 0.271 * correct
                    - 0.393 * resign,
                ),
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.581 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
