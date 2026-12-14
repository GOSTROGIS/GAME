"""Knot-Leg Magus. Topological Step.
Blender 4.3.2 -- knotlegmagus.py -- knot_leg_magus/model.glb
"""

import bpy, sys
from math import atan2, sin, cos, pi, tau, sqrt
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
rng = random.Random(7140)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Knot-Leg Magus", bpy.data.armatures.new("Reed Coven")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.384))
chest = V((0, 0.019, 1.576))
head = V((0, -0.069, 2.281))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + Z * 0.238, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
knot = V((0, -0.283, 1.393))
joint("Mark", knot, knot + F * 0.113, "Root")
joint("Seal", knot, knot + Z * 0.071, "Mark")
for s in sides:
    a = V((0.129 * s, 0.012, 1.41))
    k = V((0.486 * s, -0.137 + s * 0.098, 1.054))
    h = V((0.557 * s, 0.041 + s * 0.108, 0.637))
    legs[s] = a, k, h
    joint(f"Hip.{s}", a, k, "Root")
    joint(f"Knee.{s}", k, h, f"Hip.{s}")
    joint(f"Foot.{s}", h, h - Z * 0.567, f"Knee.{s}")
    a = V((0.184 * s, 0.036, 2.139))
    k = V((0.381 * s, -0.009, 1.924))
    h = V((0.561 * s, -0.208, 1.828))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.099 * Z, f"Forearm.{s}")
    c = h - Z * 0.073
    joint(f"Pan.{s}", c, c - Z * 0.483, f"Hand.{s}")
    joint(f"Scroll.{s}", c - Z * 0.482, c - Z * 0.366, f"Pan.{s}")
    joint(f"Draw.{s}", c, c - Z * 0.193, f"Hand.{s}")
    joint(f"Stream.{s}", head + X * 0.111 * s, head + X * 0.139 * s + Y * 0.135, "Head")
    for j in range(5):
        p = V((s * (0.091 + 0.027 * j), 0.161 - 0.046 * j, 2.177 - 0.036 * j))
        joint(f"Rush.{s}.{j}", p, p + V((0.109 * s, 0.117, -0.389)), "Chest")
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
            if label == "Quayside bronze":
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


reed = mesh.front = surface(
    "Pale cane", (0.241, 0.182, 0.093), 0.146, 0.643, cloth="linen"
)
rootmat = surface("Water root", (0.104, 0.082, 0.047), 0.218, 0.681, cloth="iron")
mud = surface("Silt knot", (0.048, 0.036, 0.021), 0.121, 0.561, cloth="linen")
ink = surface("Empty pools", (0.012, 0.014, 0.009))
ivory = surface("Lichen", (0.364, 0.299, 0.173), 0.218, 0.51, cloth="iron")
rope = surface("Wet flax", (0.16, 0.137, 0.066), 0.121, 0.53, cloth="linen")
brass = surface("Bronze scale", (0.233, 0.15, 0.063), 0.728, 0.401, cloth="iron")
gold = surface("Gold wire", (0.407, 0.289, 0.131), 0.718, 0.38)
stone = surface("Prayer tokens", (0.169, 0.153, 0.121), 0.263, 0.584, cloth="iron")
moss = surface("Green twine", (0.117, 0.128, 0.046), 0.163, 0.596, cloth="linen")
glow = surface("Coven knot", (0.513, 0.617, 0.131), 0.251, 0.349, 1.121)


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


def parcel(c, d, r, w):
    d = d.normalized()
    u, v = axes(d)
    for i in range(5):

        def coil(t):
            a = tau * t
            return c + r * (
                u * cos(a) + v * sin(a) + d * (0.071 * sin(5 * a + i) + 0.17 * (i - 2))
            )

        line(coil, 0.119 * r, w, moss if i % 2 else rope, 24, 6)
    p = c + u * r
    for i in range(2):

        def looped(t):
            a = tau * t
            return p + r * (
                0.298 * u * sin(2 * a)
                + 0.541 * v * sin(a)
                + 0.353 * d * cos(a)
                + 0.093 * i * u
            )

        line(looped, r * 0.142, w, ivory if i else rope, 24, 6)
    for i in sides:
        arc(
            [
                p,
                p + u * 0.029,
                p + v * 0.027 * i - Z * 0.037,
                p + v * 0.039 * i - Z * 0.091,
            ],
            lambda t: 0.007 * (1 - 0.661 * t),
            w,
            moss,
            12,
        )


def cane(a, b, r, w):
    u, v = axes(b - a)
    line(
        lambda t: a.lerp(b, t),
        lambda t: r * (0.739 - 0.146 * sin(pi * t)),
        w,
        mud,
        24,
        12,
    )
    for i in range(12):
        angle = tau * i / 12

        def reedline(t):
            q = angle + 0.311 * sin(pi * t) + 0.137 * t
            return a.lerp(b, t) + r * (
                0.769 - 0.196 * sin(t * pi) + 0.034 * cos(13 * t + i)
            ) * (u * cos(q) + v * sin(q))

        line(reedline, 0.161 * r, w, rng.choice([reed, rootmat, rootmat, rope]), 19, 5)
    for t in (0.101, 0.814):
        ring(a.lerp(b, t), b - a, r * 0.879, w, brass, 0.0054, 14)


for s in sides:
    a, k, h = legs[s]
    top = group(f"Hip.{s}")
    low = group(f"Knee.{s}")
    foot = group(f"Foot.{s}")
    cane(a, k, 0.072, top)
    cane(k, h, 0.062, low)
    parcel(k, h - a, 0.079, low)
    parcel(h, h - k, 0.064, foot)
    end = h + V((s * 0.081, -0.123, -0.626))
    for i in range(14):
        q = tau * i / 14
        f = end + V((0.087 * cos(q), 0.116 * sin(q), 0))
        f.z = 0.0092 + 0.007 * sin(i * pi / 7) ** 2
        arc(
            [h, h.lerp(f, 0.38) + V((0.017 * sin(q), 0.031, 0)), f],
            lambda t: 0.0117 - 0.0026 * t,
            foot,
            reed if i % 3 else rootmat,
            16,
            6,
        )
        oval(f, X * 0.011, Y * 0.012, Z * (f.z - 0.00026), mud, foot, 9, 8)
    parcel(h.lerp(end, 0.406), end - h, 0.057, foot)
# The carved veil follows a hooked profile with an offset seam.
face = group("Head")


def mask(t, v):
    z, x, y, d = profile(
        [
            (-0.224, 0.003, 0.004, -0.176),
            (-0.124, 0.079, 0.097, -0.083),
            (-0.013, 0.147, 0.183, -0.021),
            (0.106, 0.153, 0.171, 0.016),
            (0.17, 0.099, 0.12, 0.032),
            (0.203, 0.008, 0.012, 0.033),
        ],
        t,
    )
    a = tau * v
    return head + V((x * sin(a), d - y * cos(a), z))


grid(41, 41, lambda t, v: (mask(t, v), face, (v, t)), ink)
for s in sides:
    for j in range(9):

        def fold(t, v):
            q = 0.021 + 0.051 * j + 0.041 * v + 0.016 * sin(5 * t + j)
            return mask(t, s * q) + V((s * 0.012, -0.007, 0.003)) * sin(pi * t)

        grid(
            23,
            7,
            lambda t, v: (fold(t, v), face, (v, t)),
            ivory if j % 4 == 0 else reed,
            s < 0,
        )
        line(lambda t: fold(t, 0.939), 0.0039, face, rootmat, 23, 5)
    for i in range(21):
        p = mask(0.711, 0.128 * s + i * 0.013 * s)
        w = group(f"Stream.{s}")
        arc(
            [
                p,
                p + V((s * 0.066, 0.013, -0.049)),
                p + V((s * 0.101, 0.106, -0.231)),
                p + V((s * 0.153, 0.283, -0.311 - 0.107 * sin(i))),
            ],
            lambda t: 0.0087 * (1 - 0.976 * t),
            w,
            rng.choice([rope, reed, mud]),
            21,
            5,
        )
line(lambda t: mask(0.071 + t * 0.73, 0.0) + F * 0.004, 0.0039, face, brass, 28, 5)
w = group("Chest")
cane(head + Y * 0.051, chest, 0.136, w)
for i in range(47):
    a = tau * i / 47

    def torso(t):
        r = 0.107 + 0.071 * cos(6 * t) + 0.023 * sin(7 * t + a)
        return V((r * sin(a + t), 0.017 - r * cos(a + t), 2.226 - 0.868 * t))

    line(torso, 0.024, w, rng.choice([rope, rootmat, mud]), 31, 7)
for j in range(7):
    ring(chest + Z * (0.383 + 0.031 * j), Z, 0.149 + 0.009 * sin(j), w, rootmat, 0.012)
for s in sides:
    for j in range(5):
        w = group(f"Rush.{s}.{j}")
        p = V((s * (0.091 + 0.027 * j), 0.161 - 0.046 * j, 2.177 - 0.036 * j))
        for i in range(9):
            d = V((s * rand(0.041, 0.182), rand(0.067, 0.231), -rand(0.458, 0.929)))

            def thread(t):
                return (
                    p
                    + d * t
                    + V(
                        (
                            0.024 * sin(i + 8 * t) * t,
                            0.047 * sin(j + 9 * t) * t,
                            0.047 * sin(t * 6),
                        )
                    )
                )

            line(
                thread,
                lambda t: 0.0097 - 0.007 * t,
                w,
                rng.choice([rootmat, moss, mud, rope]),
                24,
                6,
            )
            if i % 3 == 1:
                p0 = thread(0.491)
                ring(p0, thread(0.544) - p0, 0.017, w, brass, 0.006, 14)
                oval(p0 - Z * 0.041, X * 0.023, Y * 0.021, Z * 0.046, stone, w, 13, 9)
                line(lambda t: p0 + V((0, -0.021, -0.074 * t)), 0.004, w, gold)
        arc(
            [
                head + V((0.041 * s, 0.061, -0.029)),
                p,
                p + V((s * 0.123, 0.077, -0.117)),
            ],
            0.021,
            w,
            rope,
        )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    cane(a, k, 0.047, w)
    parcel(a, k - a, 0.063, w)
    w = group(f"Forearm.{s}")
    cane(k, h, 0.031, w)
    parcel(k, h - k, 0.037, w)
    w = group(f"Hand.{s}")
    oval(h, X * 0.042, Y * 0.027, Z * 0.023, mud, w, 17, 8)
    for j in range(5):
        p = h + Y * (0.016 * j - 0.029)
        arc(
            [
                p,
                p + X * 0.047 * s + Z * 0.023,
                p + X * 0.083 * s,
                p + X * 0.096 * s - Z * (0.027 + 0.019 * sin(j)),
            ],
            lambda t: 0.009 * (1 - 0.69 * t),
            w,
            reed,
            13,
            7,
        )
    c = h - Z * 0.073
    loop(c + Z * 0.021, X * 0.021, Z * 0.032, 0.006, w, brass, 14)
    w = group(f"Pan.{s}")
    bottom = c - Z * 0.479
    for i in range(3):
        a = i * tau / 3
        d = X * cos(a) + Y * sin(a)
        line(lambda t: c.lerp(bottom + d * 0.159, t), 0.005, w, moss, 14, 5)

    def pan(t, v):
        z, r = profile(
            [
                (-0.094, 0.002),
                (-0.076, 0.067),
                (-0.041, 0.126),
                (0.0, 0.162),
                (0.011, 0.164),
                (0.014, 0.152),
                (-0.031, 0.118),
                (-0.069, 0.049),
                (-0.078, 0.002),
            ],
            t,
        )
        return bottom + Z * z + r * (X * cos(v * tau) + Y * sin(v * tau))

    grid(25, 26, lambda t, v: (pan(t, v), w, (t, v)), brass)
    for t in (0.311, 0.431, 0.571):
        line(lambda v: pan(t, v), 0.005, w, gold, 25)
    w = group(f"Scroll.{s}")
    for j in range(5):
        p = bottom + V((rand(-0.057, 0.059), rand(-0.043, 0.037), -0.047))
        q = p + V((rand(-0.037, 0.021), rand(-0.029, 0.018), rand(0.108, 0.189)))
        line(lambda t: p.lerp(q, t), 0.018, w, reed, 11, 10)
        for t in (0.33, 0.574, 0.989):
            ring(p.lerp(q, t), q - p, 0.018, w, rope if t < 0.98 else brass, 0.004, 12)
    # Ropes at the wrists follow the same hand bones as the pan loops.
    for i in range(3):

        def pull(t):
            return (
                knot.lerp(c, t)
                + Z * (-0.059 * sin(pi * t) + 0.013 * sin(21 * t + i * 2.1))
                + F * 0.009 * cos(21 * t + i * 2.1)
            )

        line(pull, 0.011, lambda t: mix("Mark", f"Draw.{s}", t), moss, 31, 6)
w = group("Mark")
stud(knot, 0.109, w, rootmat, 17)
for j in range(8):

    def looped(t):
        a = tau * t
        q = 0.393 * j + 0.278 * sin(5 * a)
        return knot + 0.118 * V((cos(a), sin(a) * sin(q), sin(a) * cos(q)))

    line(looped, 0.016, w, rope if j % 2 else moss, 55, 7)
w = group("Seal")
for j in range(3):
    line(
        lambda t: knot
        + V(
            (
                0.067 * sin(t * tau),
                -0.119 - 0.011 * sin(t * tau * 3 + j),
                0.036 * sin(t * tau * 2 + j * 0.617),
            )
        ),
        0.0056,
        w,
        glow,
        31,
    )
mesh.finish("Topological Step")


def pose(name, t, p, key, beat):
    def step(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    dip = step(2, 14, 17, 31)
    tip = step(11, 26, 31, 43)
    cross = step(26, 41, 48, 66)
    mark = step(37, 48, 48, 61)
    rock = step(48, 66, 74, 86)
    hit = beat("Hit", 0.036, 0.167, 0.26, 0.59)
    jerk = beat("Hit", 0.238, 0.543, 0.671, 0.94)
    cast = beat("Victory", 0.016, 0.211, 0.39, 0.636)
    read = beat("Victory", 0.341, 0.557, 0.794, 0.974)
    bend = beat("Yield", 0.042, 0.546)
    sink = beat("Yield", 0.324, 0.933)
    off = V(
        (
            0.026 * cos(p)
            + 0.083 * walk * sin(p)
            - 0.133 * dip
            + 0.134 * tip
            - 0.147 * cross
            + 0.107 * rock
            - 0.158 * hit
            + 0.095 * jerk
            - 0.119 * cast
            + 0.151 * read
            - 0.078 * sink,
            0.013 * sin(p)
            + 0.079 * dip
            - 0.087 * tip
            - 0.177 * cross
            + 0.093 * rock
            + 0.131 * hit
            - 0.064 * jerk
            + 0.082 * cast
            - 0.069 * read
            + 0.134 * bend,
            -0.062
            + 0.034 * cos(p)
            - 0.053 * walk
            + 0.043 * walk * cos(p * 2)
            - 0.192 * dip
            + 0.042 * tip
            - 0.166 * cross
            + 0.029 * rock
            - 0.118 * hit
            - 0.132 * jerk
            + 0.051 * cast
            - 0.17 * read
            - 0.247 * bend
            - 0.197 * sink,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        goal = h + walk * (0.334 * F * cos(phase) + 0.269 * Z * max(0, sin(phase)) ** 2)
        top, low, slide = solve(a, k, h, a + off, goal, X * s * 0.796 + F * 0.621)
        key(f"Hip.{s}", top, slide)
        key(f"Knee.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
    torso = Q(
        Z,
        0.067 * sin(p)
        + 0.196 * walk * cos(p)
        + 0.312 * dip
        - 0.428 * tip
        + 0.359 * cross
        - 0.272 * rock
        + 0.507 * hit
        - 0.373 * jerk
        + 0.439 * cast
        - 0.473 * read
        + 0.281 * sink,
    ) @ Q(
        X,
        0.066 * cos(p)
        + 0.153 * walk
        + 0.212 * dip
        - 0.219 * tip
        + 0.331 * cross
        - 0.183 * rock
        - 0.317 * hit
        + 0.389 * jerk
        - 0.266 * cast
        + 0.294 * read
        + 0.537 * sink,
    )
    key("Chest", torso)
    key(
        "Head",
        Q(
            Z,
            0.218 * sin(p)
            - 0.156 * walk * cos(p)
            - 0.641 * dip
            + 0.374 * tip
            - 0.48 * cross
            + 0.347 * rock
            - 0.647 * hit
            + 0.293 * jerk
            - 0.539 * cast
            + 0.764 * read
            - 0.411 * sink,
        )
        @ Q(
            X,
            0.086 * cos(p)
            + 0.092 * walk
            + 0.183 * dip
            - 0.273 * tip
            - 0.109 * cross
            + 0.248 * rock
            + 0.178 * hit
            + 0.169 * jerk
            - 0.193 * cast
            + 0.341 * read
            + 0.336 * sink,
        ),
    )
    knotrot = Q(
        Y,
        0.156 * sin(p)
        + 0.261 * walk
        - 0.611 * dip
        + 0.578 * tip
        - 0.891 * cross
        + 0.533 * rock
        + 0.667 * hit
        - 0.638 * cast
        + 0.417 * read
        + 0.381 * sink,
    )
    key("Mark", knotrot)
    target = V((0, -2.087, 0.924))
    key(
        "Seal",
        knotrot.inverted().slerp(Q(), 1 - mark)
        @ Q(
            Z,
            0.243 * sin(2 * p)
            + 0.19 * walk
            + 0.533 * tip
            - 0.671 * cross
            + 0.311 * hit
            - 0.389 * read
            + 0.513 * sink,
        ),
        knotrot.inverted() @ ((target - off - knot) * mark),
    )
    for s in sides:
        phase = p + pi * (s < 0)
        left = dip if s < 0 else tip
        right = tip if s < 0 else dip
        sign = cast if s < 0 else read
        key(
            f"Stream.{s}",
            Q(
                X,
                0.064 * sin(p + s)
                + 0.174 * walk
                - 0.119 * left
                + 0.211 * cross
                - 0.146 * rock
                + 0.237 * hit
                + 0.194 * sign
                + 0.293 * sink,
            ),
        )
        for j in range(5):
            key(
                f"Rush.{s}.{j}",
                Q(
                    Y,
                    -s
                    * (
                        0.046 * cos(phase + 0.52 * j)
                        + 0.193 * walk
                        + 0.114 * left
                        + 0.234 * cross
                        + 0.139 * hit
                        + 0.114 * sign
                        + 0.179 * sink
                    ),
                )
                @ Q(
                    X,
                    0.086 * sin(phase + 0.52 * j)
                    + 0.21 * walk
                    - 0.142 * right
                    + 0.231 * cross
                    - 0.132 * rock
                    - 0.243 * hit
                    + 0.131 * sign
                    + 0.431 * sink,
                ),
            )
        arm = Q(
            Y,
            -s
            * (
                0.111 * sin(phase)
                + 0.118 * walk
                - 0.251 * left
                + 0.496 * right
                + 0.381 * cross
                - 0.156 * rock
                + 0.39 * hit
                + 0.43 * sign
                + 0.287 * sink
            ),
        ) @ Q(
            X,
            0.097 * cos(phase)
            + 0.313 * walk * cos(phase)
            - 0.218 * left
            - 0.531 * right
            - 0.784 * cross
            + 0.25 * rock
            - 0.213 * hit
            - 0.367 * sign
            - 0.214 * sink,
        )
        fore = Q(
            Z,
            -s
            * (
                0.099 * cos(p)
                + 0.144 * walk
                + 0.299 * left
                - 0.213 * right
                + 0.493 * cross
                - 0.136 * rock
                + 0.31 * hit
                - 0.37 * sign
                + 0.079 * bend
            ),
        )
        wrist = Q(
            X,
            0.071 * sin(phase)
            - 0.087 * walk
            - 0.271 * left
            + 0.176 * right
            - 0.223 * cross
            + 0.31 * rock
            - 0.137 * hit
            + 0.227 * sign
            + 0.154 * sink,
        )
        key(f"Arm.{s}", arm)
        key(f"Forearm.{s}", fore)
        key(f"Hand.{s}", wrist)
        inv = (torso @ arm @ fore @ wrist).inverted()
        key(f"Draw.{s}", inv)
        key(
            f"Pan.{s}",
            inv
            @ Q(
                X,
                0.087 * cos(phase)
                + 0.191 * walk * cos(phase)
                + 0.173 * left
                - 0.284 * right
                + 0.392 * cross
                - 0.249 * rock
                - 0.211 * hit
                + 0.291 * sign
                + 0.186 * bend,
            )
            @ Q(
                Y,
                -s
                * (
                    0.127
                    + 0.061 * cos(p)
                    + 0.221 * walk
                    + 0.17 * left
                    + 0.27 * cross
                    + 0.202 * hit
                    + 0.164 * sign
                    + 0.511 * sink
                ),
            ),
        )
        key(
            f"Scroll.{s}",
            Q(
                Y,
                0.083 * cos(2 * p + s)
                + 0.096 * walk
                - 0.127 * left
                + 0.177 * cross
                - 0.166 * rock
                + 0.196 * hit
                - 0.169 * sign
                + 0.211 * sink,
            ),
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
