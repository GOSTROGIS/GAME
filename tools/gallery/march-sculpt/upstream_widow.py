"""Upstream Widow • Black Sluice. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    oval,
    tube,
    path,
    profile,
    ease,
    joint,
    solve,
    material,
    bead,
    ink,
    umber,
    jet,
    gold,
    bronze,
    shine,
)

rig = mesh.rig = bpy.data.objects.new(
    "Upstream Widow", bpy.data.armatures.new("Reverse Condolence")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(822711)
rand = rng.uniform
root = V((0, 0.013, 1.074))
chest = V((0, 0, 1.314))
head = V((0, -0.045, 2.024))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.203 * Z, "Chest")
mouth = head + 0.149 * F - 0.052 * Z
joint("Veil", mouth, mouth + 0.339 * F, "Head")
joint("Wake", mouth + 0.339 * F, mouth + 0.691 * F, "Veil")
arms = {}
legs = {}
for s in sides:
    a = V((s * 0.186, 0.013, 1.772))
    k = V((s * 0.317, 0.053, 1.369))
    h = V((s * 0.457, -0.186, 1.169))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.118 * F, f"Forearm.{s}")
    joint(f"Drape.{s}", h, h - 0.561 * Z, f"Hand.{s}")
    p = head + 0.109 * s * X
    joint(f"Tendril.{s}", p, p + 0.557 * Y, "Head")
    for j in range(5):
        c = V((s * (0.191 - 0.029 * j), 0.049 + 0.036 * j, 1.231))
        joint(f"Current.{s}.{j}", c, c - 0.379 * Z, "Root")
    a = V((s * 0.117, 0, 1.041))
    k = V((s * 0.137, -0.073, 0.542))
    h = V((s * 0.159, 0.033 + s * 0.084, 0.116))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.148 * F, f"Shin.{s}")
words = []
for j in range(13):
    c = mouth + 0.049 * j * F - 0.061 * sin(pi * j / 12) * Z
    words.append(c)
    joint(f"Word.{j}", c, c + 0.052 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Ebb strands",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/black-sluice/upstream-widow-v2.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.512
shader.inputs["Specular IOR Level"].default_value = 0.277


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


silk = finish("Sluice silk", (0.016, 0.024, 0.039), 0.473, 0.273)
pitch = finish("Mourning lace", (0.004, 0.006, 0.009), 0.268, 0.414)
pewter = finish("Wet lead", (0.101, 0.147, 0.184), 0.713, 0.316)
silver = finish("Silver skull", (0.332, 0.413, 0.489), 0.817, 0.286)
dark = finish("The mouth", (0.001, 0.002, 0.003), 0.129, 0.451)
water = finish("Backwash", (0.059, 0.213, 0.351), 0.427, 0.183)
glass = finish("Blue air", (0.329, 0.757, 0.948), 0.125, 0.316, 0.786)
glass.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.117,
    0.203,
    0.338,
    1,
)
H = group("Head")
R = group("Root")
T = group("Chest")


def uv(x, y):
    return (x / 473, 1 - y / 710)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


# Shape the silver face in one surface. The sockets disappear under
# the cheekbones. A drowned veil is drawn through the opening below.
def cranium(t, a):
    x, y, z, off = profile(
        [
            (0.008, 0.009, -0.158, 0.044),
            (0.067, 0.079, -0.123, 0.049),
            (0.101, 0.107, -0.067, 0.036),
            (0.129, 0.137, 0.014, 0.003),
            (0.132, 0.141, 0.081, -0.012),
            (0.103, 0.114, 0.137, -0.017),
            (0.06, 0.078, 0.162, -0.014),
            (0.001, 0.001, 0.178, -0.009),
        ],
        t,
    )
    x *= 1 - 0.031 * cos(9 * a)
    brow = (
        0.016 * exp(-(((z - 0.043 + 0.038 * cos(a * 4)) / 0.027) ** 2)) * max(0, cos(a))
    )
    return head + V((x * sin(a), -off - (y + brow) * cos(a), z))


grid(
    44,
    57,
    lambda t, v: (cranium(t, v * tau), H, uv(208 + 7 * sin(tau * v), 157 - 46 * t)),
    silver,
)
for s in sides:
    c = head + s * 0.049 * X + 0.131 * F + 0.008 * Z
    side = s * X + 0.38 * Y
    normal = F + 0.38 * s * X
    oval(c, 0.031 * side, 0.017 * normal, 0.045 * Z, dark, H, 18, 12)
    arc(
        [
            c - 0.033 * side - 0.014 * Z,
            c - 0.016 * side + 0.034 * Z,
            c + 0.019 * side + 0.044 * Z,
            c + 0.043 * side + 0.007 * Z,
        ],
        0.006,
        H,
        pewter,
        16,
    )
    arc(
        [
            c + 0.006 * side - 0.024 * Z,
            c + 0.029 * side - 0.054 * Z,
            c + 0.017 * side - 0.091 * Z,
        ],
        0.005,
        H,
        pitch,
    )
    for i in range(3):
        arc(
            [
                cranium(0.266, 0.891 * s) + 0.011 * F,
                cranium(0.491, (1.11 + 0.218 * i) * s) + 0.017 * F,
                cranium(0.741, (1.44 + 0.284 * i) * s) + 0.018 * Z,
                cranium(0.951, 1.94 * s),
            ],
            0.004,
            H,
            pewter,
            28,
        )
oval(mouth, 0.033 * X, 0.015 * Y, 0.031 * Z, dark, H, 19)
ring(mouth + 0.008 * F, 0.031 * X, 0.029 * Z, 0.002, H, pewter)


def filament(fn, r, w, m, n=31):
    tube(fn, lambda t: r * (1 - 0.991 * t**2), w, m, n, 6)
    for u in [0.239, 0.543, 0.743, 0.963]:
        bead(fn(u), r * (0.91 + rand(0.09, 0.64)), w(u) if callable(w) else w, m)


def veil(t):
    return (
        mouth
        + 0.701 * t * F
        - 0.141 * t * X
        - 0.086 * sin(pi * t) * Z
        + 0.057 * t * t * Z
    )


for i in range(13):
    a = i * tau / 13

    def stream(t):
        radius = (0.011 + 0.089 * t**1.67) * (0.629 + 0.331 * sin(t * tau * 1.239 + a))
        return veil(t) + radius * (X * cos(a + 9 * t) + Z * sin(a + 9 * t))

    def drift(t):
        return mix("Veil", "Wake", ease((t - 0.367) / 0.294))

    tube(stream, 0.0066, drift, pewter if i % 3 == 1 else silk, 37, 5)
    for j in range(4):
        t = rand(0.211, 0.996)
        bead(stream(t), rand(0.004, 0.008), drift(t), pewter)
ring(veil(1), 0.062 * X, 0.063 * Z, 0.007, group("Wake"), pewter)
# Hair travels against the course of the veil. The low locks turn
# around the shoulders before joining the current behind the back.
for s in sides:
    w = group(f"Tendril.{s}")
    for i in range(23):
        a = 0.461 + 2.537 * i / 23
        c = cranium(0.331 + 0.021 * i, a * s)
        p = c + 0.081 * s * X + 0.216 * Y + rand(-0.203, 0.137) * Z
        q = (
            p
            + rand(0.017, 0.168) * s * X
            + rand(0.181, 0.541) * Y
            + rand(-0.179, 0.234) * Z
        )
        tip = (
            q
            + rand(0.014, 0.197) * s * X
            + rand(0.091, 0.329) * Y
            + rand(0.007, 0.179) * Z
        )
        filament(
            lambda t: path([c, p, q, tip], t) + 0.027 * sin(11 * t + a) * Z,
            0.017 if i % 5 == 0 else 0.009,
            w,
            pewter if i % 5 == 0 else silk,
        )
    for i in range(9):
        c = cranium(0.412 + 0.041 * i, s * (1.204 + 0.062 * i))
        filament(
            lambda t: path(
                [
                    c,
                    V((s * 0.17, -0.149 - 0.011 * i, 1.841)),
                    V((s * (0.286 + 0.011 * i), -0.053, 1.642 + 0.022 * i)),
                    V((s * 0.351, 0.396, 1.489 + 0.029 * i + 0.129 * cos(i * 6.4 + s))),
                    V(
                        (
                            s * 0.441,
                            0.529 + 0.031 * i,
                            1.491 + 0.014 * i + 0.168 * sin(i * 3.171 + s),
                        )
                    ),
                ],
                t,
            ),
            0.012,
            w,
            silk if i % 3 else pewter,
            36,
        )
for s in sides:
    for i in range(3):
        a = s * (0.509 + 0.224 * i)
        tube(
            lambda t: cranium(0.511 + 0.369 * t, a + 0.102 * sin(8 * t + 0.037 * i))
            + 0.002 * F,
            0.002,
            H,
            pewter,
            24,
            4,
        )
    arc(
        [
            head + 0.091 * s * X + 0.067 * F - 0.046 * Z,
            head + 0.059 * s * X + 0.123 * F - 0.069 * Z,
            head + 0.038 * s * X + 0.121 * F - 0.129 * Z,
        ],
        0.006,
        H,
        pewter,
    )


def envelope(t, a):
    x, y, z = profile(
        [
            (0.281, 0.206, 0.279),
            (0.271, 0.194, 0.716),
            (0.233, 0.166, 1.014),
            (0.167, 0.134, 1.309),
            (0.153, 0.127, 1.441),
            (0.184, 0.164, 1.637),
            (0.221, 0.154, 1.722),
            (0.149, 0.12, 1.797),
            (0.071, 0.078, 1.924),
        ],
        t,
    )
    wrinkle = (0.013 + 0.014 * (1 - t)) * cos(22 * a - 4 * t) + 0.006 * sin(
        7 * a + 12 * t
    )
    return V(
        (
            (x + wrinkle) * sin(a),
            -(y + wrinkle) * cos(a) - 0.046 * t + 0.092 * (1 - t) ** 2,
            z - 0.053 * (1 - t) ** 3 * cos(a * 3),
        )
    )


def ward(t):
    return mix("Root", "Chest", ease((t - 0.277) / 0.197))


grid(
    58,
    106,
    lambda t, v: (
        envelope(t, v * tau),
        ward(t),
        uv(212 + 13 * cos(21 * v), 471 - 237 * t),
    ),
    panel,
)
for j in range(39):
    a = j * tau / 39
    u = sin(a) * X - cos(a) * Y
    tube(
        lambda t: envelope(t, a + 0.139 * cos(t * 3)) + 0.007 * u,
        lambda t: 0.004 + 0.005 * sin(t * pi),
        ward,
        silk if j % 4 else pewter,
        41,
        5,
    )
for j in range(5):
    ring(
        V((0, -0.054, 1.814 + 0.023 * j)),
        (0.103 - 0.008 * j) * X,
        (0.094 - 0.005 * j) * Y,
        0.013,
        T,
        silk,
    )
# Raised barbs trace the receding waist seam.
for j in range(23):
    a = tau * j / 23
    u = sin(a) * X - cos(a) * Y
    p = envelope(0.397, a) + 0.017 * u
    arc([p - 0.143 * Z + 0.031 * u, p, p + 0.143 * Z], 0.006, ward(0.397), pewter, 11)
    bead(p, 0.012, ward(0.397), silver)
for s in sides:
    for j in range(5):
        w = group(f"Current.{s}.{j}")
        c = V((s * (0.191 - 0.029 * j), 0.049 + 0.036 * j, 1.231))

        # Each skirt current travels behind the knee, curling back toward the shore.
        def waterline(t, v):
            x = (0.129 + 0.046 * j) * sin(pi * t * 0.866) + 0.081 * sin(
                2 * tau * t + j * 1.231
            )
            y = (
                0.427 * t * t
                + 0.187 * t * sin(t * tau + 0.46 * j)
                + 0.01 * cos(v * 8)
                + 0.094 * sin(t * 9 + j + s)
            )
            z = (
                0.907 + 0.11 * sin(1.53 * j) + 0.067 * sin(pi * v + 7 * j)
            ) * t + 0.037 * sin(v * 4 + t * tau)
            return c + V(
                (
                    s * (x + 0.091 * (v - 0.5) * (1 - t * t) + 0.041 * sin(5 * t + j)),
                    y,
                    -z,
                )
            )

        grid(
            34,
            7,
            lambda t, v: (waterline(1 - t, v), w, uv(284 + 11 * v, 557 - 219 * t)),
            panel,
            s < 0,
        )
        for i in range(6):
            filament(
                lambda t: waterline(t, i / 5),
                0.013 if i == 0 else 0.008,
                w,
                pewter if i == 0 else silk,
                36,
            )
        for i in range(3):

            def fore(t):
                x = s * (0.107 + 0.052 * j + 0.104 * sin(8 * t + j) + 0.074 * i * t)
                return V(
                    (
                        x,
                        -0.16 + 0.136 * t + 0.097 * j * t - 0.067 * sin(i + 9 * t),
                        1.317 - (1.108 - 0.066 * cos(i + j)) * t,
                    )
                )

            filament(fore, 0.011, w, pewter if i == 0 else silk)
# Individual narrow currents undercut the divided train. A second set
# curls up from each side in front of the legs and disappears at the waist.
for s in sides:
    for i in range(9):
        a = i * 0.176
        w = group(f"Current.{s}.{i%5}")
        c = V((s * (0.176 - 0.015 * i), -0.145, 1.169))
        q = V((s * (0.284 + 0.012 * i), -0.089 + 0.029 * i, 0.694))
        d = V((s * (0.371 + 0.013 * i), 0.137 + 0.023 * i, 0.303 + 0.021 * sin(i * 3)))
        g = V((0.231 * s, 0.073, 0.22 + 0.063 * cos(i)))
        filament(
            lambda t: path([c, q, d, g], t) + 0.039 * sin(13 * t + i) * Y,
            0.013,
            w,
            silk if i % 3 else pewter,
            27,
        )
        x = V((s * 0.231, 0.014 + 0.019 * i, 0.977))
        y = V((s * 0.296, 0.282 + 0.016 * i, 0.471))
        z = V((s * (0.138 - 0.016 * i), 0.47, 0.284 + 0.071 * cos(6 * i + s)))
        filament(
            lambda t: path([x, y, z], t) + 0.034 * sin(11 * t + i) * X,
            0.009,
            w,
            pewter if i % 2 else silk,
            25,
        )

for s, (a, k, h) in legs.items():
    for n, p, q, r in [("Thigh", a, k, 0.071), ("Shin", k, h, 0.049)]:
        w = group(f"{n}.{s}")
        tube(
            lambda t: p.lerp(q, t),
            lambda t: r * (1 + 0.157 * sin(t * tau) - 0.319 * t),
            w,
            pitch,
            19,
            11,
        )
        oval(p, r * X, r * Y, r * Z, silk, w)
    w = group(f"Foot.{s}")
    oval(h, 0.053 * X, 0.051 * Y, 0.078 * Z, pitch, w)
    p = h + 0.061 * F - 0.066 * Z
    oval(p, 0.057 * X, 0.119 * Y, 0.0497 * Z, silk, w, 18, 12)
    for j in range(5):
        c = p + 0.101 * F + 0.022 * s * (j - 2) * X - 0.019 * Z
        q = c + (0.053 - 0.006 * j) * F - 0.014 * Z
        arc(
            [c - 0.063 * F + 0.039 * Z, c + 0.012 * Z, q],
            lambda t: 0.016 - 0.001 * j,
            w,
            silk,
            9,
            7,
        )
        oval(q, 0.012 * X, 0.013 * Y, 0.014 * Z, pewter, w, 8, 5)
for s, (a, k, h) in arms.items():
    for n, c, d, r in [("Arm", a, k, 0.078), ("Forearm", k, h, 0.054)]:
        w = group(f"{n}.{s}")
        delta = d - c
        x = delta.orthogonal().normalized()
        y = delta.normalized().cross(x)

        def sleeve(t, v):
            u = v * tau
            return c.lerp(d, t) + (x * cos(u) + y * sin(u)) * r * (
                1 - 0.314 * t + 0.098 * cos(17 * u + 3 * t) + 0.11 * sin(41 * t + 4 * u)
            )

        grid(
            31,
            33,
            lambda t, v: (sleeve(t, v), w, uv(161 + 4 * sin(v * tau), 256 + t * 51)),
            silk,
        )
        oval(c, r * X, r * Y, r * Z, silk, w)
        for i in range(7):
            tube(
                lambda t: sleeve(t, i / 7), 0.005, w, pewter if i == 0 else pitch, 27, 4
            )
        for i in range(6):
            t = i / 6
            tube(lambda v: sleeve(t + 0.019 * cos(v * tau), v), 0.005, w, pewter, 23, 5)
    w = group(f"Drape.{s}")

    def sweep(t, v):
        return h + V(
            (
                s * (0.051 * sin(t * 9 + v) + 0.081 * t + 0.104 * cos(7 * v) * t),
                (0.261 + 0.239 * v) * t + 0.133 * v + 0.086 * sin(7 * t),
                -(0.961 - 0.349 * v + 0.092 * sin(v * 19)) * t,
            )
        )

    grid(
        28,
        17,
        lambda t, v: (sweep(t, v), w, uv(310 + 14 * v, 353 + t * 114)),
        silk,
        s > 0,
    )
    for i in range(13):
        filament(
            lambda t: sweep(t, i / 12), 0.007, w, pewter if i % 4 == 0 else silk, 29
        )

    hand = group(f"Hand.{s}")
    oval(h, 0.043 * X, 0.043 * Y, 0.038 * Z, silk, hand)
    oval(h + 0.064 * F, 0.062 * X, 0.082 * Y, 0.027 * Z, pewter, hand, 18, 11)
    for j in range(4):
        p = h + 0.111 * F + s * 0.027 * (j - 1.5) * X
        q = p + (0.108 - 0.009 * j) * F + s * 0.012 * (j - 1.5) * X + 0.023 * Z
        arc(
            [p - 0.047 * F, p, p + 0.047 * F - 0.006 * Z, q],
            lambda t: 0.015 - 0.007 * t,
            hand,
            silk,
            16,
            8,
        )
        arc([h + 0.017 * Z, p + 0.014 * Z], 0.004, hand, pewter)
        oval(q, 0.009 * X, 0.009 * Y, 0.009 * Z, pewter, hand, 7, 5)
        if not j % 2:
            w = group(f"Drape.{s}")
            arc(
                [q, q - 0.134 * Z, q - 0.317 * Z],
                lambda t: 0.003 - 0.002 * t,
                w,
                pewter,
                16,
                5,
            )
            for i in range(7):
                bead(q - i * 0.049 * Z, rand(0.004, 0.007), w, pewter)
    p = h + 0.079 * F - 0.109 * s * X + 0.051 * Z
    arc(
        [h, h + 0.049 * F - 0.059 * s * X + 0.019 * Z, p],
        lambda t: 0.023 - 0.013 * t,
        hand,
        silk,
        14,
        7,
    )
    bead(p, 0.011, hand, pewter)

# The backwards sentence. Each bubble has a little silver glyph in
# relief, an open highlight and a counter-rotating inner orbit.
for i, c in enumerate(words):
    w = group(f"Word.{i}")
    oval(c, 0.041 * X, 0.039 * Y, 0.041 * Z, water, w, 17, 11)
    ring(c, 0.043 * X, 0.043 * Z, 0.003, w, silver, 17, 6)
    ring(c, 0.041 * Y, 0.042 * Z, 0.002, w, silk, 15, 5)
    tube(
        lambda t: c
        + 0.033 * F
        + 0.021 * (cos(t * pi * 0.814) * X + sin(t * pi * 0.814) * Z),
        0.003,
        w,
        glass,
        13,
        5,
    )
    for j in range(3):
        a = (j + (i % 5)) * 0.673
        p = c + 0.039 * F + 0.009 * (1 - j) * Z
        arc(
            [p - 0.009 * X, p, p + 0.014 * (cos(a) * X + sin(a) * Z)],
            0.0024,
            w,
            glass,
            5,
            4,
        )
    bead(c + 0.023 * X + 0.024 * Z + 0.029 * F, 0.006, w, glass)
mesh.finish("Reverse Condolence")
counts = dict(Idle=116, Move=48, Attack=114, Hit=28, Victory=118, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 114, b / 114, c / 114, d / 114)

    step = float(name == "Move")
    inhale = cue(1, 18, 25, 41)
    utter = cue(19, 38, 64, 84)
    stretch = cue(31, 53, 59, 78)
    rush = cue(53, 63, 67, 91)
    settle = cue(66, 79, 91, 112)
    hit = beat("Hit", 0, 0.241, 0.313, 0.646)
    sway = beat("Hit", 0.217, 0.546, 0.643, 0.931)
    sing = beat("Victory", 0.091, 0.411, 0.718, 0.962)
    answer = beat("Victory", 0.246, 0.549, 0.613, 0.809)
    bow = beat("Yield", 0.081, 0.721)
    sink = beat("Yield", 0.347, 0.94)
    look = beat("Idle", 0.131, 0.347, 0.521, 0.801)
    b = sin(p)
    shift = V(
        (
            0.023 * b
            + 0.044 * step * cos(p)
            - 0.057 * inhale
            + 0.029 * rush
            + 0.083 * hit,
            0.019 * cos(p) + 0.114 * inhale - 0.133 * rush + 0.096 * hit,
            -0.023
            + 0.015 * b
            - 0.026 * step * cos(2 * p)
            + 0.019 * utter
            - 0.029 * rush
            - 0.041 * hit
            + 0.018 * sing
            - 0.058 * bow,
        )
    )
    key("Root", Q(), shift)
    bend = Q(
        Z,
        0.034
        + 0.059 * b
        + 0.124 * step * cos(p)
        - 0.334 * inhale
        + 0.213 * utter
        - 0.172 * rush
        + 0.147 * hit
        - 0.243 * sway
        + 0.136 * look,
    ) @ Q(
        X,
        0.017 * cos(p)
        + 0.083 * step
        - 0.119 * inhale
        - 0.047 * utter
        + 0.143 * rush
        - 0.16 * hit
        + 0.126 * sway
        - 0.081 * sing
        + 0.283 * bow,
    )
    key("Chest", bend)
    gaze = Q(
        Z,
        -0.177
        + 0.149 * sin(p)
        - 0.398 * look
        + 0.193 * inhale
        - 0.198 * utter
        + 0.181 * rush
        + 0.191 * hit
        + 0.241 * answer,
    ) @ Q(
        X,
        0.02
        + 0.069 * cos(p)
        - 0.193 * inhale
        - 0.131 * stretch
        + 0.14 * rush
        + 0.216 * sway
        - 0.239 * sing
        + 0.314 * sink,
    )
    key("Head", gaze)
    vq = Q(
        X,
        0.079 * sin(2 * p)
        + 0.227 * step
        - 0.286 * inhale
        + 0.159 * utter
        + 0.091 * rush
        - 0.278 * hit
        + 0.355 * settle
        - 0.271 * sing
        + 0.273 * bow,
    ) @ Q(Z, 0.139 * b + 0.231 * inhale - 0.114 * stretch + 0.291 * hit + 0.12 * answer)
    wq = Q(
        X,
        0.211 * sin(2 * p + 0.31)
        + 0.117 * step
        - 0.361 * inhale
        + 0.172 * utter
        + 0.283 * rush
        - 0.131 * settle
        + 0.226 * sway
        - 0.291 * answer,
    ) @ Q(Z, 0.167 * cos(2 * p) + 0.123 * inhale - 0.118 * rush - 0.161 * hit)
    key("Veil", vq)
    key("Wake", wq)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        tip = (
            h
            + 0.149 * step * cos(phase) * F
            + 0.101 * step * max(0, sin(phase)) ** 2 * Z
        )
        top, bottom, slide = solve(a, k, h, a + shift, tip, F + 0.137 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Arm.{s}",
            Q(
                X,
                -0.041
                + 0.061 * cos(p + s)
                - 0.163 * s * step * cos(p)
                + 0.156 * inhale
                - 0.307 * utter
                - 0.246 * rush
                + 0.144 * hit
                - 0.277 * sing
                + 0.139 * bow,
            )
            @ Q(
                Y,
                -s
                * (
                    0.061
                    + 0.088 * inhale
                    + 0.141 * utter
                    + 0.126 * stretch
                    - 0.136 * rush
                    + 0.214 * hit
                    + 0.346 * sing
                    - 0.146 * bow
                ),
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                X,
                0.091 * sin(p + s)
                - 0.246 * inhale
                - 0.193 * utter
                + 0.131 * rush
                - 0.171 * sway
                - 0.316 * sing
                + 0.137 * answer,
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                Y,
                s
                * (
                    0.133 * b
                    + 0.286 * inhale
                    - 0.317 * stretch
                    + 0.186 * hit
                    - 0.431 * answer
                ),
            )
            @ Q(
                X,
                0.051 * cos(p)
                - 0.177 * utter
                + 0.24 * rush
                - 0.114 * hit
                + 0.127 * sing
                + 0.261 * sink,
            ),
        )
        key(
            f"Drape.{s}",
            Q(
                X,
                0.033 * sin(p + s)
                + 0.069 * step
                + 0.197 * utter
                - 0.221 * rush
                - 0.111 * hit
                + 0.086 * answer,
            ),
        )
        key(
            f"Tendril.{s}",
            Q(
                X,
                0.067 * sin(2 * p + s)
                + 0.113 * step
                + 0.227 * inhale
                + 0.071 * utter
                - 0.189 * rush
                + 0.073 * settle
                + 0.221 * hit
                - 0.197 * sing
                + 0.136 * sink,
            )
            @ Q(Z, s * (0.081 * b - 0.131 * stretch + 0.079 * hit + 0.09 * sing)),
        )
        for j in range(5):
            key(
                f"Current.{s}.{j}",
                Q(
                    X,
                    0.029 * sin(p + j)
                    + 0.066 * step * cos(phase)
                    + 0.049 * inhale
                    + 0.034 * utter
                    + 0.07 * rush
                    - 0.046 * hit
                    + 0.012 * bow,
                )
                @ Q(
                    Y,
                    -s
                    * (
                        0.029 * b
                        + 0.033 * step
                        + 0.068 * utter
                        + 0.093 * stretch
                        + 0.071 * hit
                        + 0.103 * sing
                        + 0.079 * bow
                    ),
                ),
            )
    for i, c in enumerate(words):
        u = i / 12
        a = tau * i / 13
        wait = 2 * (12 - i)
        out = cue(9 + wait, 63, 63, 84 + wait)
        launch = veil(0.839 * u)
        elbow = mouth + 0.339 * F
        if 0.839 * u > 0.517:
            launch = elbow + wq @ (launch - elbow)
        local = mouth + vq @ (launch - mouth)
        source = chest + bend @ (head - chest + gaze @ (local - head))
        end = V((0.689 * sin(a), -2.211 - 0.689 * cos(a), 0.391 + 0.059 * cos(2 * a)))
        point = source.lerp(end - shift, out) + 0.28 * sin(pi * out) * Z
        n = f"Word.{i}"
        key(n, Q(Y, tau * out) @ Q(Z, 0.031 * b + 0.19 * hit), point - c)
        scale = 0.069 + 1.231 * out
        rig.pose.bones[n].scale = (scale,) * 3
        rig.pose.bones[n].keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
