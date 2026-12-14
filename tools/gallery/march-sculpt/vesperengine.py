"""Vesper Engine • Triune Vesper. Blender 4.3 -- vesper_engine/model.glb."""

import bpy, sys, random, numpy as np
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import V, Q, X, Y, Z, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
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
)

F = -Y
sides = (-1, 1)
rng = random.Random(619427)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Vesper Engine", bpy.data.armatures.new("Hollow Abbey")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0, 1.833))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.161 * Z
joint("Yoke", root, root + 0.329 * Z, "Root")
dome = root + 0.49 * Z + 0.106 * F
joint("Head", dome, dome + 0.483 * Z, "Yoke")
for n in ["Wheel", "Wheel.2", "Wheel.3"]:
    joint(n, root, root + 0.331 * F, "Yoke")
joint("Peal", root - 0.416 * Z + 0.46 * F, root - 0.869 * Z + 0.46 * F, "Yoke")
legs = {}
arms = {}
for s in sides:
    a = V((0.297 * s, 0.041, 1.397))
    k = V((0.461 * s, -0.101 + 0.136 * s, 0.792))
    b = V((0.503 * s, 0.119 * s, 0.184))
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Pillar.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.271 * F, f"Pillar.{s}")
    a = V((0.502 * s, 0, 2.173))
    k = V((0.843 * s, 0.058 * s, 1.838 - 0.132 * s))
    b = V((0.876, -0.279, 1.486)) if s > 0 else V((-1.21, -0.319, 1.439))
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Yoke")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Talon.{s}", b, b - 0.34 * Z, f"Forearm.{s}")
    joint(f"Chain.{s}", k, k - 0.33 * Z, f"Arm.{s}")
joint("Handbell", arms[1][2] - 0.283 * Z, arms[1][2] - 0.628 * Z, "Talon.1")
towers = [V((-1.371, 0.038, 2.467)), V((1.34, 0.606, 2.121)), V((0.047, -0.446, 0.377))]
for i, p in enumerate(towers):
    joint(f"Tower.{i}", p, p + 0.279 * Z, "Root")
h.sculpt()


def patina(name, color, rough=0.53, metal=0, wear=0, glow=0):
    m = material(name, color)
    m.roughness = rough
    m.metallic = metal
    if not wear and not glow:
        return m
    m.use_nodes = True
    tree = m.node_tree
    b = tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.224 if not metal else 0.392
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    if wear:
        # Tileable pigment blooms, oxide pits, and isolated hot edge chips.
        sz = 384
        j, i = np.mgrid[:sz, :sz] * tau / sz
        color = np.array(color, dtype=float)
        gridnoise = np.random.default_rng(int(1881 * wear + 7333 * rough))
        f = np.sin(7 * i + 3 * np.sin(5 * j)) + np.cos(9 * j + 4 * np.sin(6 * i))
        for k in [11, 21, 43, 71, 97]:
            f += (
                np.sin(k * i + 5 * np.sin(j * (k - 4)))
                * np.cos((k - 2) * j + np.cos(i * 11))
                * 1.134
            )
        f += gridnoise.normal(0, 0.624, (sz, sz))
        mixin = np.clip((f - 1.29) * 0.621, 0, 1)[:, :, None]
        rgba = np.ones((sz, sz, 4), np.float32)
        c = (
            np.array([0.497, 0.287, 0.121])
            if rough > 0.5
            else np.array([0.613, 0.736, 0.851])
        )
        rgba[:, :, :3] = np.clip(
            ((1 - mixin * wear) * color + mixin * wear * c)
            * (1 + 0.164 * f[:, :, None])
            * 1.082,
            0,
            1,
        ) ** (1 / 2.2)
        im = bpy.data.images.new(name + " bloom", width=sz, height=sz)
        im.pixels.foreach_set(rgba.ravel())
        im.pack()
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = im
        tree.links.new(node.outputs[0], b.inputs["Base Color"])
    return m


h.front = green = patina("Verdigris plate", (0.044, 0.073, 0.069), 0.437, 0.529, 0.179)
blue = patina("Vesper inlay", (0.063, 0.111, 0.109), 0.391, 0.632, 0.187)
gold = patina("Toll brass", (0.293, 0.168, 0.068), 0.371, 0.761, 0.172)
links = patina("Choir wire", (0.212, 0.119, 0.067), 0.491, 0.581, 0.091)
bell = patina("Triune bells", (0.162, 0.197, 0.164), 0.331, 0.716, 0.142)
iron = patina("Keyway", (0.043, 0.031, 0.023), 0.462, 0.614, 0.097)


def arc(points, r, w, m, n=10, k=5):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def post(p, q, r, w, m, k=16, end=None):
    axis = (q - p).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)

    def station(t, v):
        u, b = profile(
            [(0, 0.001), (0, 0.946), (0.026, 1), (0.968, 1), (1, 0.931), (1, 0.001)], t
        )
        pt = p.lerp(q, u) + b * (r if end is None else r + u * (end - r)) * (
            x * cos(v * tau) + y * sin(v * tau)
        )
        return pt, w, (t, v)

    grid(5, k, station, m)


def block(q, x, y, z, w, m):
    def edge(t, v):
        l, r = profile(
            [(-1, 0.001), (-1, 0.873), (-0.899, 1), (0.899, 1), (1, 0.873), (1, 0.001)],
            t,
        )
        u = cos(v * tau)
        a = sin(v * tau)
        square = lambda b: (1 if b > 0 else -1) * abs(b) ** 0.218
        return (
            q + max(-1, min(1, l)) * z + r * (x * square(u) + y * square(a)),
            w,
            (v, t),
        )

    grid(10, 24, edge, m, x.cross(y).dot(z) < 0)


def chime(p, size, w, m, large=False):
    # Concave flared skirt with inner wall, ornamental bands and open lip.
    def wall(t, v):
        z, r = profile(
            [
                (0, 0.01),
                (0.053, 0.176),
                (0.093, 0.201),
                (0.19, 0.214),
                (0.333, 0.219),
                (0.632, 0.247),
                (0.783, 0.281),
                (0.903, 0.339),
                (0.977, 0.371),
                (1, 0.364),
                (0.987, 0.327),
                (0.939, 0.317),
                (0.817, 0.266),
                (0.611, 0.211),
                (0.221, 0.184),
                (0.11, 0.143),
                (0.101, 0.01),
            ],
            t,
        )
        return p + size * ((X * cos(v * tau) + Y * sin(v * tau)) * r - z * Z), w, (v, t)

    grid(32 if large else 16, 39 if large else 15, wall, m)
    for z, r in (
        [
            (0.171, 0.214),
            (0.209, 0.217),
            (0.297, 0.221),
            (0.736, 0.273),
            (0.792, 0.288),
            (0.918, 0.347),
            (0.961, 0.365),
        ]
        if large
        else [(0.21, 0.221), (0.78, 0.284), (0.962, 0.358)]
    ):
        ring(
            p - z * size * Z,
            r * size * X,
            r * size * Y,
            size * 0.009,
            w,
            gold,
            31 if large else 14,
            5,
        )
    ring(
        p + 0.038 * size * Z, 0.081 * size * X, 0.094 * size * Z, 0.024 * size, w, m, 15
    )
    if large:
        for i in range(24):
            a = tau * i / 24
            d = sin(a) * X + cos(a) * F
            b = d.cross(Z)
            for z, r in [(0.249, 0.219), (0.766, 0.281)]:
                q = p + size * (r * d - z * Z)
                arc(
                    [
                        q - 0.018 * Z,
                        q + 0.019 * b,
                        q + 0.018 * Z,
                        q - 0.019 * b,
                        q - 0.018 * Z,
                    ],
                    0.004,
                    w,
                    iron,
                    7,
                    4,
                )
                bead(q, 0.006, w, gold)
    ch = w
    post(p - 0.173 * size * Z, p - 1.011 * size * Z, 0.021 * size, ch, iron, 9)
    bead(p - 1.024 * size * Z, 0.051 * size, ch, m)


# Three concentric bodies on one empty axle. Seats sit on opposite
# sides of the open gallery, leaving clear air through the keyhole.
for j, (n, r, depth) in enumerate(
    [("Wheel", 0.489, 0.014), ("Wheel.2", 0.401, 0.211), ("Wheel.3", 0.317, 0.416)]
):
    w = group(n)
    p = root + depth * F
    width = 0.057 - 0.007 * j

    def sleeve(t, v):
        d, z = profile(
            [
                (1, -0.147),
                (1, 0.147),
                (0.821, 0.167),
                (-0.861, 0.167),
                (-1, 0.147),
                (-1, -0.147),
                (-0.811, -0.164),
                (0.831, -0.164),
                (1, -0.147),
            ],
            t,
        )
        return (
            p + (X * sin(v * tau) + Z * cos(v * tau)) * (r + d * width) + F * z,
            w,
            (v * 3, t),
        )

    grid(16, 56, sleeve, [green, iron, blue][j])
    for d in [-1, 1]:
        q = p + 0.167 * d * F
        for u in [-1, 1]:
            ring(q, (r + width * u) * X, (r + width * u) * Z, 0.011, w, gold, 43, 5)
        for i in range(24):
            a = tau * i / 24
            radial = X * cos(a) + Z * sin(a)
            x = q + r * radial
            if i % 3 == 0:
                block(
                    x,
                    width * 0.867 * radial,
                    0.028 * F,
                    0.024 * F.cross(radial),
                    w,
                    iron,
                )
            bead(x + 0.029 * d * F, 0.013, w, gold)
    for i in range(17 - j * 3):
        a = tau * i / (17 - j * 3)
        y = X * cos(a) + Z * sin(a)
        q = p + r * y
        post(q + 0.151 * Y, q + 0.163 * F, 0.013, w, links, 7)
        ring(q + 0.026 * Y, width * y, 0.026 * Y, 0.009, w, gold, 13, 5)
# Deliberately open wards repeated at the rear.
w = group("Yoke")
for y, r in [(-0.546, 0.149), (0.136, 0.227)]:
    q = root + y * Y + 0.066 * Z

    def arch(t):
        a = 0.799 * pi * (2 * t - 1)
        return q + r * (X * sin(a) + Z * cos(a))

    tube(arch, 0.019, w, gold, 33, 7)
    for s in sides:
        a = arch(int(s > 0))
        b = root + y * Y + s * r * 1.062 * X - (0.2 if y < 0 else 0.326) * Z
        post(a, b, 0.016, w, gold, 8)
        post(b, b + 0.036 * s * X, 0.022, w, blue, 8)
# Bell tower with pierced arches. A separate ogee crowns the lantern.
w = group("Head")
for i in range(8):
    a = tau * i / 8
    d = X * cos(a) + Y * sin(a)
    post(dome + 0.254 * d, dome + 0.276 * Z + 0.251 * d, 0.017, w, iron, 9)
    for j in [0.084, 0.196]:
        ring(dome + 0.254 * d + j * Z, 0.027 * X, 0.027 * Y, 0.006, w, gold, 11, 4)

    def arch(t):
        v = a + t * tau / 8
        return (
            dome + 0.254 * (X * cos(v) + Y * sin(v)) + Z * (0.164 + 0.114 * sin(t * pi))
        )

    tube(arch, 0.013, w, blue, 12, 5)
for z, r in [(0, 0.272), (0.036, 0.268), (0.262, 0.264), (0.291, 0.259)]:
    ring(dome + z * Z, r * X, r * Y, 0.019, w, gold if z == 0.262 else green, 32, 7)


def ogee(t, v):
    z, r = profile(
        [
            (0.263, 0.263),
            (0.293, 0.268),
            (0.342, 0.205),
            (0.387, 0.117),
            (0.438, 0.069),
            (0.461, 0.047),
            (0.549, 0.011),
        ],
        t,
    )
    return (
        dome
        + z * Z
        + (X * sin(tau * v) + Y * cos(tau * v)) * (r + 0.006 * cos(12 * tau * v)),
        w,
        (t, v),
    )


grid(23, 41, ogee, green)
for j in range(12):
    tube(lambda t: ogee(t, j / 12)[0], 0.005, w, gold, 18, 4)
bead(dome + 0.547 * Z, 0.021, w, bell)
chime(dome + 0.228 * Z, 0.171, w, bell)
q = root - 0.416 * Z + 0.46 * F
w = group("Peal")
for i in range(13):
    ring(
        q - 0.023 * i * Z,
        0.017 * (X if i % 2 else Y),
        0.019 * Z,
        0.005,
        w,
        links,
        11,
        5,
    )
chime(q - 0.31 * Z, 0.33, w, bell)
# The three villages pull against each other. Whole cables span
# joints and stay attached through the unequal rotating triangle.
for i, p in enumerate(towers):
    n = f"Tower.{i}"
    w = group(n)
    for j in range(3):
        q = p + (0.109 * j - 0.24) * Z
        post(q, q + 0.155 * Z, 0.11 - 0.017 * j, w, iron, 8, 0.091 - 0.019 * j)
        ring(q, 0.11 * X, 0.11 * Y, 0.009, w, gold, 13)
        for k in range(6):
            a = k * tau / 6
            d = (X * cos(a) + Y * sin(a)) * (0.091 - 0.016 * j)
            post(q + d, q + d + 0.191 * Z, 0.011, w, links, 5, 0.003)
    post(p + 0.145 * Z, p + 0.336 * Z, 0.049, w, green, 8, 0.002)
    j = (i + 1) % 3
    tube(
        lambda t: p.lerp(towers[j], t) - 0.012 * Z * sin(pi * t),
        0.004,
        lambda t: mix(n, f"Tower.{j}", t),
        gold,
        24,
        5,
    )
    chime(p - 0.246 * Z, 0.078, w, gold)


def piston(a, b, w, r):
    n = (b - a).normalized()
    x = n.orthogonal().normalized()
    y = n.cross(x)
    post(a, b, r, w, green, 18, r * 0.81)
    for d in [-1, 1]:
        post(a + r * d * x, b + r * d * x, r * 0.121, w, gold, 7)
    for j in [0.041, 0.097, 0.811, 0.883, 0.943]:
        p = a.lerp(b, j)
        ring(
            p,
            r * 1.05 * x,
            r * 1.05 * y,
            r * 0.133,
            w,
            bell if j < 0.1 else links,
            13,
            5,
        )


def swivel(q, w, r):
    oval(q, r * X, r * Y, r * Z, iron, w, 15, 9)
    ring(q, r * X, r * Z, 0.011, w, gold, 21, 5)
    post(q - 0.101 * Y, q + 0.101 * Y, r * 0.46, w, blue, 9)
    bead(q + 0.117 * F, 0.019, w, gold)


for s in sides:
    a, k, b = legs[s]
    w = group(f"Thigh.{s}")
    swivel(a, w, 0.109)
    piston(a, k, w, 0.076)
    w = group(f"Pillar.{s}")
    swivel(k, w, 0.086)
    piston(k, b, w, 0.064)
    for j in range(6):
        d = cos(j * tau / 6) * X + sin(j * tau / 6) * Y
        post(b + 0.136 * d + 0.023 * Z, b + 0.074 * d + 0.517 * Z, 0.013, w, links, 7)
    w = group(f"Foot.{s}")
    swivel(b, w, 0.094)
    d = 0.32 * s * X + F
    x = d.cross(Z)

    def shoe(t, v):
        a, r, z = profile(
            [
                (-0.111, 0.016, 0.171),
                (-0.096, 0.117, 0.139),
                (0.023, 0.146, 0.156),
                (0.147, 0.135, 0.097),
                (0.214, 0.119, 0.067),
                (0.312, 0.063, 0.069),
                (0.381, 0.012, 0.119),
            ],
            t,
        )
        return (
            b
            + a * d
            + r * sin(tau * v) * x
            + Z * (-0.184 + z * (0.5 + 0.5 * cos(v * tau)) + 0.061 * t**8),
            w,
            (t, v),
        )

    grid(19, 18, shoe, green)
    for j in range(6):
        tube(lambda t: shoe(0.341 + 0.11 * j, t)[0] + 0.0065 * Z, 0.006, w, gold, 17, 5)
    a, k, b = arms[s]
    w = group(f"Arm.{s}")
    swivel(a, w, 0.111)
    piston(a, k, w, 0.057)
    w = group(f"Forearm.{s}")
    swivel(k, w, 0.079)
    piston(k, b, w, 0.061)
    w = group(f"Chain.{s}")
    for i in range(10):
        ring(
            k + 0.084 * F - 0.023 * i * Z,
            0.014 * (X if i % 2 else Y),
            0.018 * Z,
            0.004,
            w,
            links,
            9,
            4,
        )
    chime(k + 0.084 * F - 0.237 * Z, 0.107, w, gold)
    w = group(f"Talon.{s}")
    swivel(b, w, 0.078)
    for j in range(5):
        x = (j - 2) * 0.057
        p = b + x * X * 1.197 + 0.079 * F - 0.111 * Z
        q = p + (0.098 * s + 0.019 * j) * X + 0.056 * F - 0.089 * Z
        u = q - 0.036 * s * X - 0.121 * Z
        piston(b, p, w, 0.019)
        post(p, q, 0.016, w, bell, 9, 0.011)
        bead(p, 0.026, w, iron)
        arc(
            [q, q + 0.019 * s * X - 0.051 * Z, u, u - 0.029 * s * X - 0.023 * Z],
            lambda t: 0.015 - 0.013 * t,
            w,
            links,
            11,
            6,
        )
        bead(q, 0.016, w, gold)
p = arms[1][2] - 0.283 * Z
post(p, arms[1][2], 0.016, group("Talon.1"), iron, 8)
chime(p, 0.437, group("Handbell"), bell, True)
h.finish("Vesper Engine • Triune Vesper")
counts = dict(Idle=152, Move=54, Attack=138, Hit=41, Victory=149, Yield=113)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 138, b / 138, c / 138, d / 138)

    gait = float(name == "Move")
    calls = [cue(2 + 18 * i, 16 + 18 * i, 19 + 18 * i, 35 + 18 * i) for i in range(3)]
    first, second, third = calls
    wind = cue(46, 67, 71, 88)
    strike = cue(68, 86, 89, 117)
    tail = cue(88, 104, 111, 136)
    hit = beat("Hit", 0, 0.183, 0.261, 0.718)
    echo = beat("Hit", 0.234, 0.557, 0.622, 0.984)
    crown = beat("Victory", 0.023, 0.311, 0.561, 0.941)
    ring = beat("Victory", 0.274, 0.616, 0.698, 0.99)
    yield1 = beat("Yield", 0.046, 0.844)
    yield2 = beat("Yield", 0.392, 0.983)
    wave = sin(p)
    shift = V(
        (
            0.021 * wave
            + 0.127 * gait * cos(p)
            - 0.146 * first
            + 0.139 * second
            + 0.158 * wind
            - 0.183 * strike
            - 0.136 * hit,
            0.028 * wave
            - 0.048 * gait
            + 0.167 * third
            + 0.187 * wind
            - 0.641 * strike
            + 0.113 * hit,
            -0.041
            + 0.031 * wave
            - 0.089 * gait
            - 0.039 * gait * cos(p * 2)
            - 0.087 * first
            - 0.09 * second
            - 0.144 * third
            - 0.027 * wind
            - 0.167 * strike
            - 0.087 * hit
            - 0.336 * yield1,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        stride = cue(43, 61, 108, 124) if s < 0 else cue(61, 82, 90, 108)
        target = (
            b
            + gait * (0.261 * cos(phase) * F + 0.18 * max(0, sin(phase)) ** 2 * Z)
            + (0.604 * F + 0.017 * s * X) * stride
            + 0.237 * sin(pi * stride) * Z
        )
        top, bottom, slide = solve(a, k, b, a + shift, target, F + 0.247 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Pillar.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    swing = Q(
        Z,
        0.037 * wave
        + 0.173 * gait * cos(p)
        - 0.258 * first
        + 0.271 * second
        + 0.176 * third
        + 0.437 * wind
        - 0.673 * strike
        + 0.283 * tail
        - 0.287 * hit
        + 0.411 * crown
        - 0.381 * ring,
    ) @ Q(
        X,
        0.029 * wave
        + 0.049 * gait
        + 0.12 * third
        - 0.14 * wind
        + 0.224 * strike
        - 0.191 * hit
        + 0.121 * echo
        + 0.137 * yield1,
    )
    key("Yoke", swing)
    key(
        "Head",
        Q(
            Z,
            0.174 * wave
            + 0.37 * gait
            - 0.413 * first
            + 0.441 * second
            - 0.731 * wind
            + 0.516 * strike
            - 0.483 * hit
            + 0.957 * ring
            - 0.239 * yield2,
        ),
    )
    for i, n in enumerate(["Wheel", "Wheel.2", "Wheel.3"]):
        phase = p + 0.733 * i
        key(
            n,
            Q(
                Y,
                (-1) ** i
                * (
                    0.421 * sin(phase)
                    + 0.671 * gait * sin(2 * phase)
                    + 0.676 * calls[i]
                    + 0.32 * wind
                    - 1.416 * strike
                    + 0.513 * tail
                    - 0.617 * hit
                    + 0.669 * echo
                    + 1.433 * crown
                    - 0.964 * ring
                    + 0.687 * yield1
                ),
            ),
        )
        key(
            f"Tower.{i}",
            Q(
                Z,
                0.206 * sin(phase)
                + 0.227 * gait
                + 0.712 * calls[i]
                - 0.337 * wind
                + 0.448 * strike
                - 0.279 * hit
                + 0.741 * crown
                - 0.627 * yield1,
            ),
            V(
                (
                    0.027 * sin(phase) - 0.151 * first + 0.145 * second + 0.161 * crown,
                    0.063 * cos(phase) - 0.236 * calls[i] + 0.241 * wind + 0.417 * hit,
                    0.043 * wave
                    + 0.114 * gait
                    + 0.271 * calls[i]
                    + 0.381 * strike
                    + 0.153 * crown
                    - shift.z,
                )
            ),
        )
    key(
        "Peal",
        Q(
            X,
            0.077 * wave
            + 0.137 * gait
            + 0.489 * third
            - 0.374 * strike
            + 0.493 * tail
            + 0.481 * hit
            - 0.317 * crown
            + 0.316 * yield1,
        ),
    )
    for s in sides:
        lead = first if s < 0 else second
        upper = Q(
            X,
            0.063 * wave
            + 0.193 * gait * s * wave
            - 0.317 * lead
            - 0.491 * wind
            - 0.641 * strike
            + 0.187 * tail
            + 0.271 * hit
            - 0.367 * crown
            + 0.117 * yield1,
        ) @ Q(
            Y,
            -s
            * (
                0.093 * wave
                + 0.096 * gait
                + 0.211 * lead
                + 0.34 * wind
                - 0.176 * strike
                + 0.221 * echo
                + 0.22 * ring
            ),
        )
        lower = Q(
            X,
            0.042 * wave
            - 0.14 * gait
            - 0.591 * lead
            - 0.313 * wind
            + 0.267 * strike
            - 0.417 * tail
            + 0.288 * echo
            - 0.311 * ring
            + 0.274 * yield2,
        )
        key(f"Arm.{s}", upper)
        key(f"Forearm.{s}", lower)
        key(
            f"Chain.{s}",
            (swing @ upper).inverted()
            @ Q(
                X,
                0.22 * wave
                + 0.367 * gait
                + 0.226 * lead
                - 0.617 * strike
                + 0.343 * hit
                + 0.514 * ring
                + 0.166 * yield2,
            ),
        )
        key(
            f"Talon.{s}",
            (swing @ upper @ lower).inverted()
            @ Q(
                X,
                0.127 * wave
                + 0.157 * gait
                - 0.113 * lead
                - 0.361 * strike
                + 0.144 * hit
                - 0.17 * crown
                + 0.086 * yield1,
            ),
        )
    key(
        "Handbell",
        Q(
            X,
            0.163 * sin(2 * p)
            + 0.19 * gait
            - 0.411 * second
            + 0.891 * wind
            - 0.839 * strike
            + 0.473 * tail
            + 0.591 * hit
            - 0.571 * ring
            + 0.312 * yield1,
        ),
    )


bake(rig, tuple(counts.values()), pose)
