"""Keel Crawler. Land Swell.
Blender 4.3.2 -- keelcrawler.py -- keel_crawler/model.glb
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
rng = random.Random(432065)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Keel Crawler", bpy.data.armatures.new("The wreck remembers")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.541))
head = V((0, -0.716, 0.517))
b = bones.new("Root")
b.head = root
b.tail = root + Y * 0.284
joint("Head", head, head + F * 0.392, "Root")
joint("Ridge", V((0, -0.721, 0.319)), V((0, -1.094, 0.329)), "Root")
sides = (-1, 1)
legs = []
for s in sides:
    joint(
        f"Hull.{s}", V((0.287 * s, 0.031, 0.654)), V((0.584 * s, 0.043, 0.678)), "Root"
    )
    joint(
        f"Mandible.{s}", head + X * 0.201 * s, head + X * 0.198 * s + F * 0.391, "Head"
    )
    joint(f"Eye.{s}", head + X * 0.435 * s, head + X * 0.435 * s + F * 0.117, "Head")
    for j in range(3):
        a = V((0.551 * s, -0.506 + 0.513 * j, 0.594))
        k = V((0.932 * s, -0.671 + 0.679 * j, 0.572))
        h = V((1.131 * s, -0.817 + 0.848 * j, 0.083))
        i = len(legs)
        legs.append((a, k, h))
        joint(f"Leg.{i}", a, k, "Root")
        joint(f"Shin.{i}", k, h, f"Leg.{i}")
        joint(f"Foot.{i}", h, h + X * 0.114 * s, f"Shin.{i}")
    for j in range(7):
        p = head + V((s * (0.076 + 0.047 * j), -0.142, -0.043))
        joint(f"Feeler.{s}.{j}", p, p + F * 0.136 - Z * 0.131, "Head")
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


hull = mesh.front = surface(
    "Deep hull", (0.043, 0.071, 0.093), 0.53, 0.421, cloth="iron"
)
tar = surface("Tar", (0.009, 0.014, 0.019), 0.307, 0.342, cloth="iron")
wake = surface("Sea glass", (0.039, 0.264, 0.343), 0.459, 0.311, cloth="iron")
glow = surface("Beacon", (0.163, 0.639, 0.798), 0.276, 0.27, 0.973)
gold = surface("Old wire", (0.26, 0.173, 0.104), 0.733, 0.411, cloth="iron")
shale = surface("Hull worm", (0.194, 0.159, 0.126), 0.316, 0.446, cloth="iron")
wood = surface("Sunken oak", (0.089, 0.067, 0.047), 0.231, 0.598, cloth="linen")
coral = surface("Red coral", (0.224, 0.046, 0.027), 0.231, 0.583, cloth="iron")
pearl = surface("Mother of pearl", (0.351, 0.316, 0.281), 0.338, 0.31)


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


base = group("Root")


# A raised timber with two parallel ladders. Leave gaps between the
# crosspieces to expose a dark second keel well below the gunwales.
def beam(t):
    return V((0, -1.031 + 2.238 * t, 0.814 + 0.156 * cos(6 * t) + 0.277 * t))


line(beam, 0.064, base, wood, 36, 8)
for j in range(9):
    p = beam(0.067 + 0.108 * j)
    ring(p, Y, 0.066, base, gold, 0.006, 13)
    line(lambda t: p + Z * (-0.393 * t), 0.021, base, wood, 12, 8)
for s in sides:
    line(lambda t: beam(t) + X * 0.034 * s + Z * 0.044, 0.016, base, shale, 36)
    line(lambda t: beam(t) + X * 0.106 * s + Z * (-0.267), 0.072, base, tar, 27, 9)
    for i in range(8):
        p = beam(0.078 + 0.11 * i) - Z * 0.067
        q = V((s * 0.351, p.y, p.z - 0.129))
        line(lambda t: p.lerp(q, t), 0.031, base, wood, 11, 7)
        ring(p.lerp(q, 0.608), q - p, 0.033, base, gold, 0.008, 11)
    w = group(f"Hull.{s}")

    def station(t, v):
        y, x, z, r, h = profile(
            [
                (-0.941, 0.419, 0.608, 0.132, 0.069),
                (-0.751, 0.436, 0.601, 0.232, 0.207),
                (-0.484, 0.489, 0.592, 0.247, 0.299),
                (0.133, 0.481, 0.627, 0.261, 0.313),
                (0.623, 0.419, 0.688, 0.206, 0.276),
                (0.984, 0.291, 0.717, 0.121, 0.177),
                (1.104, 0.214, 0.779, 0.031, 0.061),
            ],
            t,
        )
        a = tau * v
        return V((s * (x + r * cos(a)), y, z + h * sin(a)))

    grid(38, 29, lambda t, v: (station(t, v), w, (v, t)), hull, s == 1)
    for i in range(9):
        t = i / 9
        line(lambda v: station(t, v), 0.0193, w, tar, 29, 6)
        line(lambda v: station(t + 0.013, v), 0.006, w, gold, 29, 6)
        for j in range(3):
            a = 0.076 + 0.145 * j
            p = station(t + 0.041, a)
            stud(p, 0.022, w, shale, 8)
            ring(p + Z * 0.016, Z, 0.013, w, pearl, 0.004, 9)
    for j in range(7):
        v = 0.051 + j * 0.061
        line(
            lambda t: station(t, v + 0.016 * sin(t * 22)),
            0.0091,
            w,
            hull if j % 2 else shale,
            36,
            5,
        )
        for i in range(4):
            p = station(rand(0.13, 0.891), v)
            q = p + V((s * 0.043, -0.062, rand(0.054, 0.136)))
            arc(
                [p, p.lerp(q, 0.39) + X * 0.019, q, q + Z * 0.017 + F * 0.031],
                lambda t: 0.0081 * (1 - 0.93 * t),
                w,
                coral,
                11,
                5,
            )
            for a in sides:
                arc(
                    [
                        p.lerp(q, 0.51),
                        q + X * 0.036 * a - Z * 0.029,
                        q + X * 0.031 * a + F * 0.016,
                    ],
                    lambda t: 0.0047 * (1 - 0.91 * t),
                    w,
                    coral,
                    8,
                    4,
                )
    w = group(f"Eye.{s}")
    c = head + V((s * 0.421, -0.149, -0.037))
    oval(c, X * 0.197, Y * 0.161, Z * 0.166, tar, w, 21, 14)
    for i in range(5):
        p = c + V(
            (s * (i - 2) * 0.066, -0.127 - 0.017 * cos(i * 2), 0.047 * cos(i * 3.21))
        )
        oval(p, X * 0.057, Y * 0.064, Z * 0.081, wake, w, 17, 11)
        loop(p + F * 0.041, X * 0.052, Z * 0.067, 0.008, w, gold, 19, 5)
        oval(p + F * 0.051, X * 0.036, Y * 0.026, Z * 0.046, glow, w, 13, 9)
        oval(p + F * 0.071, X * 0.011, Y * 0.009, Z * 0.032, tar, w, 11, 7)
        stud(p + F * 0.077 + Z * 0.019 + X * 0.016, 0.008, w, pearl)
    for j in range(7):
        p = head + V((s * (0.076 + 0.047 * j), -0.142, -0.043))
        q = p + V((s * 0.034, -0.224, -0.184 + 0.052 * sin(j * 1.7)))
        w = group(f"Feeler.{s}.{j}")
        arc(
            [p, p + F * 0.109 + X * 0.071 * s, q, q + F * 0.042 - Z * 0.061],
            lambda t: 0.013 * (1 - 0.93 * t),
            w,
            wood,
            17,
            6,
        )
        stud(q, 0.009, w, coral)
    w = group(f"Mandible.{s}")
    p = head + X * 0.201 * s

    def tusk(t):
        return path(
            [
                p,
                p + V((0.126 * s, -0.207, -0.053)),
                p + V((0.041 * s, -0.447, -0.164)),
                p + V((-0.173 * s, -0.517, -0.289)),
            ],
            t,
        )

    line(tusk, lambda t: 0.091 * (1 - 0.963 * t), w, tar, 27, 9)
    for j in range(7):
        a = tusk(0.071 + j * 0.11)
        arc(
            [a, a + X * 0.074 * s, a + X * 0.093 * s + F * 0.027 - Z * 0.059],
            lambda t: 0.017 * (1 - 0.96 * t),
            w,
            shale,
            9,
            6,
        )
w = group("Head")
p = head + F * 0.177
oval(p, X * 0.216, Y * 0.143, Z * 0.162, tar, w, 27, 15)
for j in range(9):
    c = p + X * (j - 4) * 0.037
    arc(
        [c + Z * 0.081, c + F * 0.136, c + F * 0.156 - Z * 0.119],
        lambda t: 0.019 * (1 - 0.952 * t),
        w,
        shale,
        14,
        6,
    )
# Webbed feet fan around five finger bones. Thin tissue sweeps
# inward between adjacent toes while the points stay on the ground.
for i, (a, k, h) in enumerate(legs):
    s = -1 if i < 3 else 1
    for p, q, w in ((a, k, group(f"Leg.{i}")), (k, h, group(f"Shin.{i}"))):
        line(lambda t: p.lerp(q, t), lambda t: 0.101 - 0.043 * t, w, hull, 22, 12)
        stud(p, 0.105, w, tar, 19)
        u, v = axes(q - p)
        for j in range(8):
            d = u * sin(tau * j / 8) + v * cos(tau * j / 8)
            line(lambda t: p.lerp(q, t) + d * (0.104 - 0.047 * t), 0.0089, w, wood, 16)
        for j in range(3):
            ring(
                p.lerp(q, 0.149 + 0.104 * j),
                q - p,
                0.104 - 0.004 * j,
                w,
                tar if j == 1 else gold,
                0.011,
                16,
            )
        for j in range(5):
            p0 = p.lerp(q, 0.243 + 0.144 * j)
            arc(
                [p0, p0 + X * 0.089 * s, p0 + V((s * 0.096, -0.041, 0.091))],
                lambda t: 0.017 * (1 - 0.941 * t),
                w,
                coral,
                9,
            )
    w = group(f"Foot.{i}")
    oval(h - Z * 0.041, X * 0.073, Y * 0.066, Z * 0.0418, tar, w, 15, 8)

    def fin(t, v):
        a = (v - 0.5) * 1.436 + 0.421 * (i % 3 - 1)
        r = t * (0.304 - 0.058 * sin(v * 4 * pi) ** 2)
        return h + V((r * s * cos(a), r * sin(a), -0.072 * t - 0.018 * t * (1 - t)))

    grid(14, 37, lambda t, v: (fin(t, v), w, (v, t)), hull, s < 0)
    for j in range(5):
        line(lambda t: fin(t, j / 4), lambda t: 0.017 - 0.012 * t, w, tar, 14, 6)
        line(lambda t: fin(t, j / 4) + Z * (0.013 - 0.009 * t), 0.0043, w, gold, 14, 5)
    line(lambda v: fin(1, v), 0.004, w, wood, 39, 5)
# The ridge travels along the ground and curls upward at its leading edge.
w = group("Ridge")
for j in range(7):

    def wave(t):
        x = t * 2 - 1
        return V(
            (
                0.433 * x,
                -0.746 + 0.326 * x * x + 0.023 * j,
                0.346 + 0.054 * cos(x * 7) + 0.017 * j,
            )
        )

    line(
        wave,
        lambda t: 0.017 * sin(pi * t) ** 0.731 + 0.0003,
        w,
        shale if j % 2 else wake,
        37,
        6,
    )
    for i in range(9):
        p = wave((i + 0.13 * j) / 10)
        stud(p + Z * 0.019, 0.017, w, glow if (i + j) % 5 == 0 else wake)
mesh.finish("Land Swell")


def pose(name, t, p, key, beat):
    def sea(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    part = sea(2, 15, 21, 36)
    load = sea(11, 29, 34, 46)
    push = sea(27, 41, 51, 68)
    run = sea(34, 48, 48, 63)
    knock = sea(48, 61, 69, 84)
    hit = beat("Hit", 0.024, 0.214, 0.298, 0.671)
    recoil = beat("Hit", 0.273, 0.569, 0.728, 0.921)
    shake = beat("Victory", 0.034, 0.224, 0.397, 0.624)
    sweep = beat("Victory", 0.297, 0.577, 0.717, 0.968)
    shed = beat("Yield", 0.029, 0.539)
    fall = beat("Yield", 0.339, 0.966)
    off = V(
        (
            0.014 * cos(p)
            + 0.039 * walk * sin(p)
            - 0.084 * part
            + 0.103 * load
            - 0.066 * push
            + 0.134 * knock
            + 0.127 * hit
            - 0.091 * recoil
            + 0.112 * shake
            - 0.133 * sweep
            + 0.139 * shed,
            0.011 * sin(p)
            + 0.117 * part
            - 0.209 * push
            + 0.097 * knock
            + 0.149 * hit
            - 0.084 * recoil
            + 0.086 * shake
            - 0.096 * sweep
            + 0.119 * fall,
            0.013 * sin(2 * p)
            + 0.047 * walk * (1 + cos(p * 2))
            - 0.073 * part
            + 0.122 * load
            - 0.039 * push
            + 0.061 * knock
            - 0.031 * hit
            + 0.063 * recoil
            + 0.073 * shake
            + 0.133 * sweep
            - 0.059 * shed
            - 0.043 * fall,
        )
    )
    key("Root", Q(), off)
    for i, (a, k, h) in enumerate(legs):
        phase = p + pi * (i % 2) + 0.237 * (i % 3)
        goal = h + walk * (0.191 * F * cos(phase) + 0.153 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, (k - a).normalized() + Z * 0.443)
        key(f"Leg.{i}", top, slide)
        key(f"Shin.{i}", top.inverted() @ lo)
        key(f"Foot.{i}", lo.inverted())
    turn = Q(
        Z,
        0.049 * cos(p)
        + 0.094 * walk * sin(p)
        + 0.136 * part
        - 0.153 * load
        + 0.047 * push
        - 0.164 * knock
        - 0.173 * hit
        + 0.163 * recoil
        - 0.16 * shake
        + 0.187 * sweep
        - 0.179 * fall,
    ) @ Q(
        X,
        0.037 * sin(p)
        - 0.041 * walk
        + 0.071 * part
        - 0.237 * load
        + 0.093 * push
        - 0.157 * knock
        - 0.167 * hit
        + 0.098 * recoil
        - 0.089 * shake
        - 0.192 * sweep
        + 0.049 * fall,
    )
    key("Head", turn)
    key(
        "Ridge",
        Q(
            X,
            0.048 * cos(p)
            + 0.139 * walk
            + 0.122 * part
            - 0.217 * load
            + 0.171 * push
            - 0.209 * knock
            - 0.194 * hit
            + 0.181 * shake
            + 0.197 * sweep
            + 0.123 * fall,
        ),
        (V((0, -2.114, 0.273)) - V((0, -0.721, 0.319)) - off) * run,
    )
    for s in sides:
        key(
            f"Hull.{s}",
            Q(
                Y,
                -s
                * (
                    0.068 * sin(p + s)
                    + 0.102 * walk
                    + 0.197 * part
                    + 0.313 * load
                    - 0.067 * push
                    + 0.192 * knock
                    + 0.244 * hit
                    - 0.111 * recoil
                    + 0.233 * shake
                    + 0.391 * sweep
                    - 0.167 * shed
                ),
            )
            @ Q(
                X,
                0.026 * cos(p + s)
                + 0.071 * walk
                - 0.127 * part
                + 0.09 * load
                - 0.117 * push
                + 0.091 * knock
                - 0.133 * hit
                + 0.14 * shake
                - 0.138 * sweep
                + 0.126 * fall,
            ),
        )
        key(
            f"Mandible.{s}",
            Q(
                Z,
                s
                * (
                    0.119 * sin(2 * p + s)
                    + 0.184 * walk
                    + 0.247 * part
                    + 0.361 * load
                    - 0.087 * push
                    + 0.233 * knock
                    + 0.413 * hit
                    - 0.068 * recoil
                    + 0.267 * shake
                    + 0.493 * sweep
                    + 0.129 * fall
                ),
            ),
        )
        key(
            f"Eye.{s}",
            Q(
                Z,
                0.082 * sin(p + s)
                + 0.087 * walk
                + 0.137 * part
                - 0.189 * load
                + 0.182 * push
                - 0.147 * knock
                + 0.179 * hit
                - 0.146 * shake
                + 0.198 * sweep
                - 0.209 * fall,
            ),
        )
        for j in range(7):
            key(
                f"Feeler.{s}.{j}",
                Q(
                    Y,
                    0.118 * sin(3 * p + j)
                    + 0.194 * walk
                    + 0.144 * part
                    - 0.342 * load
                    + 0.217 * push
                    - 0.166 * knock
                    + 0.377 * hit
                    - 0.139 * recoil
                    + 0.322 * shake
                    - 0.273 * sweep
                    + 0.141 * fall,
                ),
            )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
