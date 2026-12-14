"""Mara Quoin. The Right of Entry.
Blender 4.3.2 -- maraquoin.py -- mara_quoin_counter_deed/model.glb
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
rng = random.Random(516892)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Mara Quoin", bpy.data.armatures.new("Shutter of noon")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.041, 1.673))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.109 * s, 0.007, 0.997))
    k = V((0.167 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.202 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.206 * s, 0.009, 1.518))
    k = V((0.31 * s, -0.013, 1.221))
    h = V((0.404 * s, -0.099, 0.971))
    if s == -1:
        h = V((-0.407, -0.161, 0.976))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.099 * Z, f"Forearm.{s}")

    joint(f"Coat.{s}", X * 0.156 * s + Z * 1.102, X * 0.287 * s + Z * 0.421, "Root")
    joint(f"Curl.{s}", head + Z * 0.146 + X * 0.101 * s, head + X * 0.126 * s, "Head")
    joint(f"Lapel.{s}", a, a - 0.141 * Z, f"Arm.{s}")
    joint(
        f"Thumb.{s}", h + F * 0.031 - Z * 0.037, h + F * 0.089 - Z * 0.112, f"Hand.{s}"
    )
    for j in range(4):
        p = h - Z * (0.099 - 0.004 * j) + Y * (0.023 * j - 0.029)
        joint(f"Hinge.{s}.{j}", p, p - Z * 0.067, f"Hand.{s}")
stamp = arms[1][-1] + V((0.032, -0.024, -0.097))
joint("Stamp", stamp, stamp + F * 0.076, "Hand.1")
joint("Latch", V((0.18, -0.123, 1.216)), V((0.182, -0.14, 1.072)), "Root")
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
            n = 512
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
            if label == "Noon light":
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
    "Noon light", (0.349, 0.217, 0.167), rough=0.636, cloth="linen"
)
shade = surface("Crow shade", (0.179, 0.099, 0.061))
rose = surface("Clay red", (0.273, 0.113, 0.094))
crease = surface("Crease", (0.066, 0.026, 0.017))
black = surface("Lashes", (0.011, 0.007, 0.004))
white = surface("Sclera", (0.383, 0.313, 0.263))
iris = surface("Dust blue", (0.084, 0.122, 0.132))
glint = surface("Window", (0.953, 0.879, 0.793), light=0.415)
hair = surface("Soot waves", (0.024, 0.014, 0.012), 0.071, 0.487)
silver = surface("Sienna strand", (0.073, 0.047, 0.032), 0.033, 0.526)
ash = surface("Umber", (0.036, 0.022, 0.018), 0.117, 0.571)
gold = surface("Aged brass", (0.21, 0.131, 0.076), 0.73, 0.388)
rim = surface("Door hinge", (0.327, 0.229, 0.138), 0.761, 0.372)
soot = surface("Boot oil", (0.043, 0.026, 0.017), 0.164, 0.466, cloth="iron")
wood = surface("Walnut", (0.086, 0.046, 0.026), 0.126, 0.521, cloth="linen")
leather = surface("Road dust", (0.133, 0.094, 0.066), 0.094, 0.66, cloth="iron")
gray = surface("Cuff lining", (0.097, 0.076, 0.064), 0.093, 0.757, cloth="linen")
cloth = surface("Deed lining", (0.067, 0.058, 0.049), 0.067, 0.741, cloth="linen")
pale = surface("Buttonhole", (0.184, 0.166, 0.149), 0.072, 0.61, cloth="linen")
wool = surface("Tenant flannel", (0.043, 0.041, 0.04), 0.081, 0.783, cloth="linen")
silk = surface("Worsted", (0.026, 0.022, 0.019), 0.128, 0.59, cloth="linen")
red = surface("Oxblood", (0.104, 0.034, 0.021), 0.284, 0.293)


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


light = surface("Noon mark", (0.914, 0.494, 0.127), 0.181, 0.364, 0.981)
iron = surface("Dull zinc", (0.089, 0.084, 0.081), 0.654, 0.437, cloth="iron")
face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.033, 0.001, 0.001, 0.095),
        (-0.029, 0.034, 0.035, 0.073),
        (-0.017, 0.057, 0.067, 0.043),
        (0.011, 0.071, 0.087, 0.024),
        (0.049, 0.087, 0.106, 0.007),
        (0.094, 0.104, 0.123, -0.003),
        (0.139, 0.104, 0.127, -0.011),
        (0.179, 0.105, 0.123, -0.014),
        (0.217, 0.088, 0.1, -0.019),
        (0.248, 0.057, 0.064, -0.023),
        (0.259, 0.002, 0.004, -0.021),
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
        0.018 * g(x, 0, 0.027) * g(z, -0.019, 0.013)
        + 0.014 * g(a, 0.01, 0.026) * g(z, 0.022, 0.026)
        + 0.017 * g(a, 0.065, 0.025) * g(z, 0.084, 0.018)
        - 0.009 * g(a, 0.073, 0.024) * g(z, 0.051, 0.016)
        - 0.009 * g(a, 0.04, 0.021) * g(z, 0.111, 0.016)
        + 0.017 * g(a, 0.034, 0.023) * g(z, 0.142, 0.013)
        + 0.008 * g(x, 0, 0.019) * g(z, 0.129, 0.027)
        + 0.031 * g(x, 0, 0.014) * g(z, 0.099, 0.044)
        + 0.023 * g(x, 0, 0.016) * g(z, 0.071, 0.013)
        + 0.016 * g(a, 0.016, 0.007) * g(z, 0.063, 0.009)
        + 0.004 * g(a, 0.006, 0.0023) * g(z, 0.042, 0.012)
        - 0.0019
        * g(z, 0.088 + 0.017 * ((a - 0.039) / 0.027) ** 2, 0.005)
        * g(a, 0.039, 0.027)
        - 0.0032 * g(a, 0.026 + 0.463 * (0.058 - z), 0.0041) * g(z, 0.027, 0.032)
        - 0.002 * g(z, 0.172 + 0.006 * cos(61 * x), 0.003) * g(x, 0, 0.064)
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


grid(
    87,
    121,
    lambda t, v: (skull(-0.033 + 0.292 * t, (v - 0.5) * tau), face, (v, t)),
    skin,
)
for s in sides:
    c = skin_at(s * 0.015, 0.06, 0.001)
    oval(c, X * 0.0052, Y * 0.0022, Z * 0.0022, shade, face, 11, 7)

    def lid(t, v, push=0):
        x = 0.018 + 0.049 * t
        width = max(0, sin(pi * t))
        z = 0.111 + 0.00046 * width + 0.0032 * t + 0.0072 * v * width**0.77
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
        t = 0.478 + cos(tau * u) * r * v / 0.049
        y = 0.146 + sin(tau * u) * r * v / 0.0072
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0097, 0.00063), (black, 0.0059, 0.0011)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.478 - 0.048 * s, 0.449, 0.0017), 0.00112, face, glint)

    def brow(t):
        return skin_at(
            s * (0.011 + 0.068 * t),
            0.127 + 0.008 * sin(t * pi * 0.938) + 0.004 * t - 0.002 * cos(t * 7),
            0.0027,
        )

    line(brow, lambda t: 0.0047 * sin(0.16 + 2.98 * t) ** 0.65, face, hair, 21, 7)
    for j in range(17):
        t = j / 19
        arc(
            [brow(t), brow(t + 0.043) + F * 0.004 + Z * 0.003, brow(t + 0.087)],
            lambda t: 0.0011 * (1 - 0.967 * t),
            face,
            ash,
            6,
            4,
        )
    for j in range(2):
        line(
            lambda t: skin_at(
                s * (0.056 + 0.023 * t),
                0.112 - 0.0032 * j + 0.004 * sin(t * pi),
                0.0003,
            ),
            lambda t: 0.00047 * sin(t * pi),
            face,
            shade,
            11,
            4,
        )
    e = head + X * 0.103 * s + Z * 0.078
    oval(e, X * 0.019, Y * 0.016, Z * 0.043, skin, face, 17, 11)
    oval(
        e + X * s * 0.007 + F * 0.013,
        X * 0.011,
        Y * 0.004,
        Z * 0.022,
        rose,
        face,
        14,
        8,
    )
    arc(
        [
            e + F * 0.013 + Z * 0.011,
            e + X * 0.006 * s + F * 0.011 + Z * 0.039,
            e + X * 0.016 * s + Z * 0.036,
            e + X * 0.018 * s - Z * 0.002,
            e - Z * 0.033,
        ],
        0.0048,
        face,
        skin,
    )
    for j in range(2):

        def furrow(t):
            return skin_at(
                s * (0.018 + 0.052 * t),
                0.092 + 0.006 * t + 0.011 * (t - 0.38) ** 2 - 0.0037 * j,
                0.00037,
            )

        line(furrow, lambda t: 0.00061 * sin(t * pi), face, shade, 17, 5)
    for j in range(2):
        line(
            lambda t: skin_at(
                s * (0.061 + 0.024 * t),
                0.117 - 0.005 * j + (0.007 - 0.003 * j) * t,
                0.00041,
            ),
            lambda t: 0.00059 * sin(t * pi),
            face,
            shade,
            12,
            5,
        )
    for i in range(5):
        p = skin_at(s * rand(0.031, 0.079), rand(0.057, 0.079), 0.00039)
        stud(p, rand(0.00047, 0.00123), face, shade)


def lips(t):
    return skin_at(
        0.079 * (t - 0.5),
        0.022 + 0.0012 * cos(11 * t) - 0.0026 * (2 * t - 1) ** 2,
        0.0029,
    )


for s in sides:
    grid(
        23,
        8,
        lambda t, v: (
            lips(t)
            + Z * s * v * (0.007 if s == 1 else 0.0097) * sin(t * pi) ** 0.72
            + F * (0.0027 * sin(v * pi) - 0.003 * v),
            face,
            (t, v),
        ),
        rose,
        s == 1,
    )
line(lips, lambda t: 0.0014 * sin(pi * t) ** 0.66, face, crease, 19, 5)


def cap(t, a):
    z0 = 0.019 + 0.191 * g(abs(a), 0, 1.484) - 0.021 * g(a, 0, 0.137)
    z = z0 + (0.259 - z0) * t
    q = 0.009 + 0.002 * cos(21 * a - 7 * t)
    return skull(z, a) + V((sin(a) * q, -cos(a) * q, 0.009 + 0.003 * sin(t * pi)))


grid(36, 112, lambda t, v: (cap(t, (v - 0.5) * tau), face, (v, t)), hair)
bun = head + V((0, 0.134, 0.103))
oval(bun, X * 0.101, Y * 0.081, Z * 0.093, hair, face, 27, 16)
for j in range(61):
    a = j * tau / 61
    line(
        lambda t: bun
        + V(
            (
                0.104 * sin(a + 3 * t) * sin(t * pi),
                0.085 * cos(a + 3 * t) * sin(t * pi),
                -0.097 * cos(t * pi),
            )
        ),
        lambda t: 0.0042 * sin(t * pi) ** 0.709,
        face,
        ash if j % 3 else silver,
        18,
        5,
    )
for s in sides:
    for j in range(81):
        f = (j + 0.5) / 81

        def sweep(t):
            a = s * (0.011 + 0.069 * f + 2.691 * t)
            z = (
                f * (0.814 - 0.349 * t)
                + 0.147 * sin(pi * t)
                + 0.017 * sin(t * 13 + j * 0.351)
            )
            return cap(max(0.003, z), a) + V((sin(a), -cos(a), 0.57)) * (
                0.003 + 0.009 * sin(t * pi)
            )

        line(
            sweep,
            lambda t: 0.0006 + 0.0024 * sin(t * pi) ** 0.459,
            face,
            rng.choice((ash, hair, hair, silver)),
            34,
            5,
        )
    for j in range(16):
        a = j * 0.0013
        arc(
            [
                cap(0.053, s * (0.419 + j * 0.013)),
                head + V((s * (0.092 + a), -0.079, 0.183)),
                head + V((s * (0.089 + a), -0.051, 0.116)),
                head + V((s * (0.117 - a), -0.053, 0.072)),
                head + V((s * (0.093 + a), -0.061, 0.021)),
                head + V((s * (0.116 - a), -0.078, -0.013 - j * 0.003)),
            ],
            lambda t: 0.0023 * (1 - 0.979 * t),
            group(f"Curl.{s}"),
            ash if j % 2 else hair,
            21,
            5,
        )
for j in range(2):
    line(
        lambda t: skin_at(
            0.117 * (t - 0.5), 0.159 + 0.011 * j + 0.003 * cos(8 * t), 0.0003
        ),
        lambda t: 0.00053 * sin(t * pi),
        face,
        shade,
    )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.017 - 0.027 * t, 1.492 + 0.224 * t)),
    lambda t: 0.083 - 0.021 * sin(pi * t),
    body,
    skin,
    17,
    19,
)


def dress(t, s):
    if t < 0.511:
        return mix(f"Coat.{s}", "Root", ease((t - 0.19) / 0.321))
    return mix("Root", "Chest", ease((t - 0.511) / 0.228))


def coat(t, v, s):
    z, x, y, a0 = profile(
        [
            (0.422, 0.407, 0.339, 0.611),
            (0.68, 0.326, 0.277, 0.56),
            (0.957, 0.251, 0.227, 0.553),
            (1.193, 0.198, 0.173, 0.431),
            (1.37, 0.237, 0.178, 0.417),
            (1.517, 0.231, 0.143, 0.64),
            (1.593, 0.114, 0.106, 0.496),
        ],
        t,
    )
    a = a0 + (pi - a0) * v
    r = 0.007 * sin(13 * a + 7 * t) + 0.006 * sin(9 * a - 5 * t)
    return V(
        (
            s * (x + r) * sin(a),
            -(y + r) * cos(a),
            z + 0.017 * cos(11 * a) * max(0, 1 - t * 4),
        )
    )


# Joined selvedge at the back. The same weight on both sides prevents the seam opening.
def cloth_at(t, v, s):
    if t < 0.511 and v > 0.79:
        k = ease((v - 0.79) / 0.21) * 0.5
        e = ease((t - 0.19) / 0.321)
        return (
            (f"Coat.{s}", (1 - k) * (1 - e)),
            (f"Coat.{-s}", k * (1 - e)),
            ("Root", e),
        )
    return dress(t, s)


for s in sides:
    grid(54, 52, lambda t, v: (coat(t, v, s), cloth_at(t, v, s), (v, t)), wool, s < 0)
    for v in (0.004, 0.113, 0.357, 0.589, 0.799, 0.993):
        line(
            lambda t: coat(t, v, s),
            0.0041,
            lambda t: cloth_at(t, v, s),
            cloth if v == 0.004 else silk,
            47,
            6,
        )
    line(
        lambda t: coat(0.017, t, s), 0.004, lambda t: cloth_at(0.017, t, s), gray, 45, 6
    )
    for i in range(41):
        line(
            lambda t: coat(0.004 * t, (i + 0.91 * t) / 41, s),
            0.0014,
            cloth_at(0.0, i / 41, s),
            gray,
            2,
            4,
        )

    def pocket(t, v):
        u = 0.331 + 0.16 * t
        return coat(u, 0.111 + 0.21 * v, s) + V((s * 0.017, -0.017, 0.012 * cos(5 * v)))

    grid(
        12,
        11,
        lambda t, v: (pocket(t, v), dress(0.331 + 0.16 * t, s), (v, t)),
        cloth,
        s < 0,
    )
    for v in (0.01, 0.99):
        line(
            lambda t: pocket(t, v),
            0.004,
            lambda t: dress(0.331 + 0.16 * t, s),
            silk,
            14,
            5,
        )
    line(lambda t: pocket(0.81, t), 0.008, dress(0.461, s), silk, 14, 5)
    stud(pocket(0.859, 0.51), 0.012, dress(0.468, s), iron)

    def lining(t, v):
        z, x, y = profile(
            [
                (0.876, 0.231, 0.22),
                (1.194, 0.181, 0.164),
                (1.352, 0.207, 0.177),
                (1.518, 0.189, 0.147),
                (1.57, 0.146, 0.111),
            ],
            t,
        )
        a = -0.071 + v * 1.121 + max(0, 0.32 - t) * 0.47
        return V(
            (x * s * sin(a), -y * cos(a) - 0.007 * s, z - 0.055 * v * max(0, 1 - 3 * t))
        )

    grid(
        32,
        14,
        lambda t, v: (lining(t, v), dress(0.29 + 0.711 * t, s), (t, v)),
        cloth,
        s < 0,
    )
    line(
        lambda t: lining(t, 0.014),
        0.006,
        lambda t: dress(0.29 + 0.711 * t, s),
        silk,
        26,
        5,
    )

    def flap(t, v):
        return path(
            [
                V((0.14 * s, -0.061, 1.604)),
                V((0.179 * s, -0.113, 1.521)),
                V((0.081 * s, -0.181, 1.319)),
            ],
            t,
        ) + V((s * v * 0.079, -v * 0.019, v * 0.046)) * sin(pi * t)

    grid(19, 6, lambda t, v: (flap(t, v), body, (t, v)), silk, s < 0)
    line(lambda t: flap(t, 0.933), 0.004, body, gray)
    for j in range(3):
        stud(flap(0.244 + 0.048 * j, 0.521), 0.006, body, iron)
for j in range(8):
    t = 0.114 + j * 0.086
    stud(lining(t, 0.041) + F * 0.006, 0.013, dress(0.29 + t * 0.711, 1), iron)
    ring(
        lining(t, 0.041) + F * 0.014,
        Y,
        0.009,
        dress(0.29 + t * 0.711, 1),
        gold,
        0.0016,
        9,
    )


# High collar and nesting scarf rolls.
def collar(t, v):
    a = 0.559 + v * (tau - 1.118)
    return V(
        (
            (0.133 + 0.027 * t) * sin(a),
            -(0.143 + 0.041 * t) * cos(a),
            1.539 + 0.116 * t + 0.023 * t * cos(4 * a),
        )
    )


grid(19, 48, lambda t, v: (collar(t, v), body, (v, t)), silk)
line(lambda t: collar(1, t), 0.007, body, gray, 48, 6)
for j in range(7):

    def scarf(v):
        a = tau * v
        r = 0.111 + 0.009 * j
        return V(
            (
                r * sin(a),
                -0.031 - r * cos(a),
                1.63
                - 0.017 * j
                - (0.053 + 0.011 * j) * (max(0, cos(a)) ** 3)
                + 0.007 * sin(3 * a + j),
            )
        )

    line(scarf, 0.022, body, wool if j % 2 else cloth, 34, 8)


def belt(t, v):
    return V(
        (
            0.212 * sin(tau * v),
            -0.193 * cos(tau * v),
            1.136 + 0.07 * t - 0.009 * sin(tau * v),
        )
    )


grid(7, 42, lambda t, v: (belt(t, v), hip, (v, t)), soot)
for j in (0.046, 0.941):
    line(lambda t: belt(j, t), 0.004, hip, wood, 31, 5)
for j in range(9):
    stud(belt(0.52, 0.047 + 0.023 * j), 0.008, hip, iron)
c = V((0, -0.201, 1.172))
for s in sides:
    line(lambda t: c + X * 0.044 * s + Z * (t - 0.5) * 0.078, 0.007, hip, gold, 2)
    line(lambda t: c + Z * 0.037 * s + X * (t - 0.5) * 0.089, 0.007, hip, gold, 2)
line(lambda t: c + X * (t - 0.5) * 0.09 + F * 0.006, 0.004, hip, gold, 2)
w = group("Latch")
p = V((0.19, -0.144, 1.113))
oval(p, X * 0.039, Y * 0.023, Z * 0.094, soot, w, 11, 6)
loop(p + Z * 0.069, X * 0.026, Z * 0.023, 0.007, w, gold, 16, 6)
for j in range(3):
    stud(p + F * 0.021 + Z * (j - 0.5) * 0.024, 0.008, w, iron)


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
    stud(a, r0, w, m, 16)
    line(lambda q: at(0.946, q), 0.007, w, gray, 25, 6)
    return at


for s in sides:
    a, k, h = legs[s]
    w = group(f"Thigh.{s}")
    pants = sleeve(a, k, 0.123, 0.119, w, silk)
    for j in range(3):
        line(
            lambda v: pants(0.768 + j * 0.101 + 0.038 * sin(tau * v + 2.2 * j), v),
            0.016,
            w,
            wool,
            27,
            7,
        )
    line(lambda t: pants(t, 0.201), 0.0043, w, leather, 27)
    w = group(f"Shin.{s}")
    leg = sleeve(k, h, 0.093, 0.056, w, soot)
    for j in range(4):
        ring(k.lerp(h, 0.083 + 0.046 * j), h - k, 0.096 - 0.003 * j, w, wood, 0.011, 19)
    for j in range(6):
        p = k.lerp(h, 0.391 + 0.086 * j) + F * (0.089 - 0.004 * j)
        for i in sides:
            c = p + i * X * 0.022
            stud(c, 0.007, w, gold)
            arc(
                [c, p + F * 0.007 - Z * 0.018, p - X * i * 0.022 - Z * 0.033],
                0.0038,
                w,
                leather,
                7,
                5,
            )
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
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    top = sleeve(a, k, 0.099, 0.106, w, wool)
    w = group(f"Lapel.{s}")

    def cape(t, v):
        r = 0.083 + 0.073 * t
        return (
            a
            + X * s * (0.037 * t + r * cos(tau * v))
            + Y * r * sin(tau * v)
            + Z * (0.057 - 0.201 * t + 0.031 * t * cos(tau * v))
        )

    grid(17, 26, lambda t, v: (cape(t, v), w, (v, t)), wool, s < 0)
    line(lambda t: cape(0.976, t), 0.006, w, gray, 24)
    for j in range(5):
        line(lambda t: cape(t, j / 5), 0.005, w, silk, 17)
    w = group(f"Forearm.{s}")
    lower = sleeve(k, h, 0.091, 0.068, w, wool)
    line(lambda t: lower(t, 0.229), 0.004, w, cloth)
    for j in range(3):
        line(
            lambda v: lower(0.727 + 0.116 * j, v),
            0.008,
            w,
            gray if j == 0 else silk,
            24,
        )
    for j in range(4):
        stud(lower(0.511 + 0.092 * j, 0.726), 0.012, w, iron)
    w = group(f"Hand.{s}")
    # A gusset between the thumb and palm leaves a crescent of daylight.
    oval(h - Z * 0.061, X * 0.036, Y * 0.056, Z * 0.069, wood, w, 18, 10)
    for j in range(4):
        c = h - Z * (0.099 - 0.004 * j) + Y * (0.023 * j - 0.029)
        p = c + X * s * 0.024
        oval(p, X * 0.013, Y * 0.012, Z * (0.021 + 0.004 * j), iron, w, 9, 5)
        arc(
            [h - Z * 0.019 + Y * (j - 1.5) * 0.023, p + Z * 0.053 + X * s * 0.011, p],
            0.006,
            w,
            leather,
            8,
            5,
        )
        line(lambda t: p + X * 0.009 * s + Y * (t - 0.5) * 0.026, 0.007, w, gold, 2, 7)
        for n in sides:
            stud(p + Y * n * 0.014 + X * 0.009 * s, 0.006, w, rim)
        u = group(f"Hinge.{s}.{j}")
        length = 0.076 + 0.013 * sin(j * 1.368)
        d = V((-0.024 * s, 0.006 * (j - 1.5), -length))
        arc(
            [c, c + Z * (-length * 0.43) + X * 0.003 * s, c + d],
            lambda t: 0.014 - 0.006 * t,
            u,
            soot,
            11,
            7,
        )
        for i in range(2):
            q = c.lerp(c + d, 0.369 + i * 0.391) + X * s * 0.014
            line(
                lambda t: q + Y * (t - 0.5) * 0.023,
                0.006,
                u,
                iron if j % 2 else gold,
                2,
                6,
            )
            stud(q + X * s * 0.006, 0.005, u, rim)
        line(
            lambda t: c.lerp(c + d, t) + X * s * (0.011 + 0.007 * sin(t * pi)),
            0.005,
            u,
            iron,
            9,
            5,
        )
    u = group(f"Thumb.{s}")
    origin = h + F * 0.031 - Z * 0.037
    end = h + V((-0.031 * s, -0.093, -0.103))
    arc(
        [origin, origin + F * 0.033 - Z * 0.013, origin + F * 0.059 - Z * 0.031, end],
        lambda t: 0.021 - 0.008 * t,
        u,
        wood,
        13,
        9,
    )
    for j in range(2):
        q = origin + F * (0.034 + 0.024 * j) - Z * (0.013 + 0.021 * j)
        line(lambda t: q + X * (t - 0.5) * 0.044, 0.009, u, iron, 3, 8)
        stud(q + X * s * 0.022, 0.009, u, rim)
    stud(end, 0.014, u, leather)
w = group("Stamp")
loop(stamp, X * 0.029, Z * 0.031, 0.006, w, light, 17, 5)
for j in range(4):
    n = Q(Y, j * pi / 2) @ X
    line(lambda t: stamp + n * (0.033 + 0.017 * t), 0.0037, w, light, 3, 6)
mesh.finish("The Right of Entry")


def pose(name, t, p, key, beat):
    def sign(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    test = sign(1, 14, 20, 36)
    turn = sign(10, 29, 34, 48)
    open_ = sign(29, 43, 52, 67)
    flash = sign(36, 48, 48, 61)
    check = sign(49, 64, 68, 85)
    hit = beat("Hit", 0.017, 0.161, 0.257, 0.582)
    brace = beat("Hit", 0.223, 0.538, 0.688, 0.921)
    salute = beat("Victory", 0.029, 0.228, 0.376, 0.584)
    nod = beat("Victory", 0.285, 0.581, 0.707, 0.933)
    knee = beat("Yield", 0.044, 0.523)
    bow = beat("Yield", 0.339, 0.958)
    off = V(
        (
            0.011 * sin(p)
            + 0.047 * walk * cos(p)
            - 0.077 * test
            + 0.105 * turn
            - 0.087 * open_
            + 0.063 * check
            + 0.128 * hit
            - 0.071 * brace
            + 0.084 * salute
            - 0.099 * nod
            + 0.108 * knee,
            0.009 * cos(p)
            + 0.088 * test
            + 0.069 * turn
            - 0.157 * open_
            + 0.046 * check
            + 0.133 * hit
            - 0.058 * brace
            + 0.071 * salute
            - 0.081 * nod
            + 0.11 * bow,
            -0.031
            - 0.013 * sin(p)
            - 0.071 * walk
            - 0.049 * walk * cos(2 * p)
            - 0.083 * test
            - 0.041 * turn
            - 0.119 * open_
            - 0.055 * check
            - 0.094 * hit
            - 0.11 * brace
            - 0.049 * salute
            - 0.097 * nod
            - 0.188 * knee
            - 0.137 * bow,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.218 * F * cos(phase) + 0.139 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.231 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Coat.{s}",
            Q(
                X,
                0.029 * sin(phase)
                - 0.181 * walk
                - 0.271 * walk * cos(phase)
                - 0.134 * test
                + 0.074 * turn
                - 0.096 * open_
                - 0.14 * check
                - 0.236 * hit
                - 0.177 * brace
                - 0.143 * nod
                - 0.323 * knee,
            )
            @ Q(
                Y,
                -s
                * (
                    0.047
                    + 0.026 * cos(phase)
                    + 0.132 * walk
                    + 0.117 * turn
                    + 0.193 * open_
                    + 0.171 * hit
                    + 0.157 * nod
                    + 0.364 * knee
                ),
            ),
            Z * (0.042 * walk + 0.053 * brace + 0.143 * knee),
        )
        key(
            f"Curl.{s}",
            Q(
                Y,
                -s
                * (
                    0.077 * cos(p + s)
                    + 0.113 * walk
                    + 0.171 * turn
                    - 0.141 * open_
                    + 0.191 * hit
                    + 0.164 * salute
                    + 0.149 * bow
                ),
            ),
        )
        key(
            f"Lapel.{s}",
            Q(
                X,
                0.051 * sin(phase)
                + 0.13 * walk * cos(phase)
                - 0.144 * test
                + 0.134 * turn
                - 0.141 * open_
                + 0.119 * check
                - 0.166 * hit
                + 0.129 * brace
                + 0.157 * salute
                - 0.129 * nod
                + 0.131 * bow,
            ),
        )
    key(
        "Latch",
        Q(
            X,
            0.073 * cos(p)
            - 0.216 * walk * cos(p)
            - 0.136 * turn
            + 0.093 * open_
            - 0.198 * hit
            - 0.119 * salute
            - 0.231 * knee,
        ),
    )
    bend = Q(
        Z,
        0.057 * cos(p)
        + 0.114 * walk * cos(p)
        - 0.319 * test
        + 0.423 * turn
        - 0.52 * open_
        + 0.256 * check
        - 0.452 * hit
        + 0.219 * brace
        + 0.341 * salute
        - 0.283 * nod
        + 0.278 * knee,
    ) @ Q(
        X,
        0.041
        + 0.028 * sin(p)
        + 0.111 * walk
        + 0.135 * test
        - 0.121 * turn
        + 0.193 * open_
        - 0.173 * check
        - 0.343 * hit
        + 0.298 * brace
        - 0.19 * salute
        + 0.167 * nod
        + 0.556 * bow,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.114 * sin(p)
            - 0.176 * walk * cos(p)
            + 0.437 * test
            - 0.474 * turn
            + 0.477 * open_
            - 0.218 * check
            + 0.48 * hit
            - 0.391 * brace
            - 0.498 * salute
            + 0.344 * nod
            - 0.438 * bow,
        )
        @ Q(
            X,
            -0.054
            + 0.049 * sin(p)
            - 0.116 * walk
            + 0.301 * test
            + 0.128 * turn
            - 0.208 * open_
            + 0.219 * check
            + 0.174 * hit
            + 0.182 * brace
            - 0.183 * salute
            + 0.413 * nod
            + 0.247 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        r = s == 1
        q = Q(
            Y,
            -s
            * (
                0.039 * sin(p)
                + 0.124 * walk
                + 0.29 * test
                - 0.221 * turn
                + 0.193 * open_
                - 0.126 * check
                + 0.221 * hit
                - 0.193 * brace
                + 0.176 * salute
                + 0.341 * bow
            ),
        ) @ Q(
            X,
            0.054 * cos(p)
            - 0.263 * walk * s * cos(p)
            - (0.739 if r else 0.283) * test
            - (1.261 if r else 0.413) * turn
            - (1.46 if r else -0.397) * open_
            - 0.331 * check
            - 0.337 * hit
            - 0.443 * brace
            - (0.977 if r else 0.322) * salute
            - 0.414 * nod
            - 0.319 * bow,
        )
        q = q @ Q(
            Z,
            s
            * (
                0.117 * sin(p)
                + 0.171 * walk
                + 0.314 * test
                + 0.939 * turn
                - 0.18 * open_
                - 0.281 * hit
                + 0.193 * salute
                + 0.31 * knee
            ),
        )
        target = h + V(
            (
                s * (-0.04 * walk + 0.079 * hit + 0.081 * check + 0.138 * knee),
                0.247 * walk * s * cos(p)
                + 0.043 * hit
                - 0.197 * brace
                - 0.135 * check
                - 0.148 * knee,
                0.082 * walk * (1 + s * cos(p))
                + 0.225 * hit
                + 0.182 * brace
                + 0.147 * check
                + 0.073 * knee,
            )
        )
        if r:
            target += (
                V((-0.293, -0.271, 0.307)) * test
                + V((-0.129, -0.263, 0.527)) * turn
                + V((-0.283, -0.431, 0.401)) * open_
                + V((-0.362, -0.214, 0.403)) * salute
                + V((-0.129, -0.231, 0.217)) * nod
            )
        else:
            target += (
                V((0.244, -0.24, 0.219)) * test
                + V((0.118, -0.176, 0.242)) * turn
                + V((-0.171, 0.184, 0.172)) * open_
                + V((0.12, -0.103, 0.094)) * salute
                + V((0.223, -0.163, 0.236)) * nod
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.621 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)
        key(
            f"Thumb.{s}",
            Q(
                Y,
                s
                * (
                    0.119 * cos(p)
                    + 0.146 * walk
                    + 0.311 * test
                    + 0.217 * turn
                    - 0.32 * open_
                    + 0.249 * hit
                    + 0.323 * salute
                    + 0.198 * bow
                ),
            ),
        )
        for j in range(4):
            key(
                f"Hinge.{s}.{j}",
                Q(
                    Y,
                    s
                    * (
                        0.179
                        + 0.096 * sin(p + j)
                        + 0.123 * walk
                        + 0.313 * test
                        + 0.531 * turn
                        - 0.192 * open_
                        + 0.285 * check
                        + 0.379 * hit
                        + 0.127 * brace
                        + 0.352 * salute
                        - 0.169 * nod
                        + 0.131 * bow
                    ),
                ),
            )
        if r:
            key(
                "Stamp",
                q.inverted().slerp(Q(), 1 - flash)
                @ Q(
                    Y,
                    0.177 * sin(p)
                    + 0.237 * walk
                    + 0.413 * turn
                    + 1.21 * flash
                    - 0.442 * hit
                    + 0.378 * salute
                    + 0.263 * bow,
                ),
                (q.inverted() @ (V((0, -1.983, 1.292)) - target - off) - (stamp - h))
                * flash,
            )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
