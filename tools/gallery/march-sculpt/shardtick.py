"""Shard Tick. The pressure of borrowed glass.
Blender 4.3.2 -- shardtick.py -- shard_tick/model.glb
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
rng = random.Random(81213)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Shard Tick", bpy.data.armatures.new("Shell Burst")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0.016, 0.477))
chest = V((0, -0.283, 0.492))
head = V((0, -0.541, 0.482))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + F * 0.297, "Chest")
sides = (-1, 1)
legs = []
core = V((0, 0.191, 0.677))
joint("Sac", core, core + Y * 0.388, "Root")
for s in sides:
    for j in range(4):
        a = V(((0.189 + 0.043 * sin(j)) * s, -0.376 + 0.261 * j, 0.428))
        k = V(
            (
                (0.549 + 0.07 * sin(j)) * s,
                -0.627 + 0.426 * j,
                0.609 + 0.039 * cos(2 * j),
            )
        )
        h = V(((0.629 + 0.196 * sin(j)) * s, -0.771 + 0.537 * j, 0.057))
        i = len(legs)
        legs.append((a, k, h))
        joint(f"Leg.{i}", a, k, "Root")
        joint(f"Shin.{i}", k, h, f"Leg.{i}")
        joint(f"Foot.{i}", h, h + F * 0.089, f"Shin.{i}")
    p = head + X * 0.107 * s
    joint(f"Hinges.{s}", p, p + F * 0.361 + X * 0.147 * s, "Head")
    for j in range(5):
        p = core + V((s * 0.16, -0.369 + 0.191 * j, 0.336))
        joint(f"Plate.{s}.{j}", p, p + X * 0.201 * s, "Sac")
for j in range(14):
    p = core + V(((-1) ** j * 0.25, -0.339 + 0.052 * j, 0.236))
    joint(f"Seed.{j}", p, p + Z * 0.065, "Sac")
    p = core + V(((-1) ** j * 0.226, -0.299 + 0.042 * j, 0.259))
    joint(f"Burst.{j}", p, p + Z * 0.041, "Sac")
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


shell = mesh.front = surface(
    "Night chitin", (0.042, 0.036, 0.046), 0.601, 0.303, cloth="iron"
)
pitch = surface("Pitch", (0.009, 0.007, 0.012), 0.427, 0.261, cloth="iron")
slate = surface("Glass bloom", (0.061, 0.067, 0.104), 0.589, 0.33, cloth="iron")
lead = surface("Obsidian", (0.033, 0.031, 0.044), 0.31, 0.255)
rim = surface("Splinter", (0.162, 0.134, 0.126), 0.717, 0.301, cloth="iron")
gold = surface("Resin", (0.306, 0.139, 0.021), 0.607, 0.329, cloth="iron")
amber = surface("Pine amber", (0.396, 0.151, 0.016), 0.361, 0.354, cloth="iron")
lit = surface("Window light", (0.427, 0.117, 0.006), 0.2, 0.28, 0.382)
fire = surface("Fire seeds", (0.926, 0.421, 0.028), 0.254, 0.216, 1.064)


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


# A heavy central bulb held in open galleries of overlapping
# polygonal glass. The rear plates overlap the centre in turn.
base = group("Root")
sac = group("Sac")
oval(root + Y * 0.071, X * 0.391, Y * 0.677, Z * 0.227, pitch, base, 38, 21)
oval(chest, X * 0.307, Y * 0.346, Z * 0.204, shell, group("Chest"), 27, 16)


def bulb(a, b, r=0):
    return core + V(
        (
            (0.433 + r) * sin(a) * cos(b),
            (0.613 + r) * sin(b),
            (0.402 + r) * cos(a) * cos(b),
        )
    )


grid(61, 47, lambda t, v: (bulb(t * tau, (v - 0.5) * pi), sac, (t, v)), amber)
for s in sides:
    for i in range(16):
        a = s * (0.461 + 0.071 * i)
        line(
            lambda t: bulb(a + 0.044 * sin(9 * t + i), -1.19 + 2.311 * t, 0.002),
            0.0031,
            sac,
            lit if i % 4 else gold,
            27,
            5,
        )
    for j in range(5):
        w = group(f"Plate.{s}.{j}")
        b0 = -1.427 + j * 0.574

        # Alternating large loose flakes expose the warm lower window.
        def plate(t, v):
            b = b0 + 0.771 * t + 0.153 * sin(v * pi) * sin((j + 1) * 1.37)
            a = s * (
                -0.112
                + 0.241 * (s == (-1) ** j)
                + v * (0.692 + 0.803 * (j > 1) + 0.237 * cos(t * tau + 1.11 * j))
            )
            return bulb(a, b, 0.024 + 0.047 * sin(v * pi) + 0.019 * t)

        grid(
            14,
            12,
            lambda t, v: (plate(t, v), w, (t, v)),
            shell if j % 3 else slate,
            s > 0,
        )
        for v in (0.018, 0.982):
            line(lambda t: plate(t, v), 0.007, w, pitch, 18, 5)
        for t in (0.016, 0.979):
            line(lambda v: plate(t, v), 0.006, w, rim, 14, 5)
        for i in range(4):
            a = 0.117 + i * 0.233
            line(
                lambda t: plate(t, a + 0.037 * sin(t * 9)),
                0.0028,
                w,
                lead if i % 2 else rim,
                14,
                4,
            )
        for i in range(9):
            p = plate(rand(0.062, 0.902), rand(0.029, 0.951))
            stud(p, rand(0.004, 0.012), w, pitch if i % 2 else rim)
        for i in range(3):
            p = plate(0.81, 0.092 + 0.344 * i)
            d = (p - core).normalized()
            arc(
                [p, p + d * 0.029, p + d * 0.051 + Y * 0.071],
                lambda t: 0.019 * (1 - 0.983 * t),
                w,
                lead,
                11,
                6,
            )
    for j in range(7):
        w = group(f"Seed.{2*j+(s==1)}")
        b = -1.048 + 0.212 * j
        p = bulb(s * (0.943 + 0.268 * sin(j)), b, 0.012)
        d = (p - core).normalized()
        u, v = axes(d)
        r = 0.017 + 0.021 * (0.5 + 0.5 * sin(j * 4.13))
        oval(p, u * r, v * r, d * r * 0.81, lit, w, 15, 9)
        loop(p + d * 0.01, u * r, v * r, 0.004, w, gold, 16, 6)
        stud(p + Z * 0.008 + d * 0.76 * r, r * 0.237, w, fire)
for j in range(14):
    w = group(f"Burst.{j}")
    p = core + V(((-1) ** j * 0.226, -0.299 + 0.042 * j, 0.259))
    d = V((0.036 * (-1) ** j, -0.051, 0.013 * sin(j)))
    line(lambda t: p + d * t, lambda t: 0.018 * (1 - 0.961 * t), w, fire, 6, 5)
    stud(p, 0.014, w, lit)
# A projecting face plate descends to the hooked rostrum.
face = group("Head")


def beak(t, v):
    y, x, z, h = profile(
        [
            (0.196, 0.194, 0.061, 0.169),
            (0.051, 0.225, 0.073, 0.181),
            (-0.142, 0.159, 0.016, 0.124),
            (-0.294, 0.094, -0.017, 0.071),
            (-0.393, 0.031, -0.062, 0.026),
            (-0.41, 0.001, -0.126, 0.001),
        ],
        t,
    )
    a = v * tau
    return head + V((x * sin(a), y, z + h * cos(a)))


grid(31, 36, lambda t, v: (beak(t, v), face, (v, t)), pitch)
for s in sides:
    for j in range(4):
        line(
            lambda t: beak(t, (0.023 + 0.049 * j) * s),
            lambda t: 0.018 * (1 - 0.97 * t) + 0.002,
            face,
            shell if j % 2 else slate,
            31,
            7,
        )
    for j in range(4):
        p = beak(0.263 + 0.071 * j, s * 0.181)
        n = V((s * 0.637, -0.526, 0.387)).normalized()
        u, v = axes(n)
        r = 0.041 - 0.005 * j
        oval(p, u * r, v * r, n * r, rim, face, 13, 9)
        oval(
            p + n * 0.71 * r,
            u * 0.779 * r,
            v * 0.779 * r,
            n * 0.748 * r,
            pitch,
            face,
            16,
            11,
        )
        stud(p + n * 1.39 * r + Z * 0.01, r * 0.172, face, lit, 9)
    for j in range(3):
        p = beak(0.214, s * (0.053 + 0.038 * j))
        arc(
            [p, p + Y * 0.137 + Z * 0.041, p + Y * 0.316 + X * 0.029 * s + Z * 0.261],
            lambda t: 0.027 * (1 - 0.928 * t),
            face,
            shell,
            17,
            6,
        )
    w = group(f"Hinges.{s}")
    p = head + X * s * 0.104

    def palp(t):
        return path(
            [
                p,
                p + V((s * 0.092, -0.156, -0.094)),
                p + V((s * 0.133, -0.309, -0.169)),
                p + V((s * 0.028, -0.47, -0.222)),
            ],
            t,
        )

    line(palp, lambda t: 0.054 * (1 - 0.988 * t**3), w, slate, 23, 8)
    for j in range(5):
        p0 = palp(0.19 + 0.143 * j)
        arc(
            [p0, p0 - X * 0.041 * s, p0 - X * 0.071 * s - Y * 0.027],
            lambda t: 0.017 * (1 - 0.981 * t),
            w,
            rim,
            9,
            6,
        )
    ring(palp(0.317), palp(0.371) - palp(0.317), 0.054, w, gold, 0.006, 12)
for i, (a, k, h) in enumerate(legs):
    s = -1 if i < 4 else 1
    w = group(f"Leg.{i}")
    q = group(f"Shin.{i}")
    foot = group(f"Foot.{i}")

    # Clear space beneath the shell, then turn the knee away from the body.
    def thigh(t):
        return a.lerp(k, t) - Z * 0.123 * sin(pi * t)

    line(thigh, lambda t: 0.062 + 0.012 * cos(t * 16), w, pitch, 27, 8)
    for j in range(5):
        p = thigh(0.181 + 0.144 * j)
        ring(p, thigh(0.21 + 0.144 * j) - p, 0.067, w, slate, 0.009, 13)

    def hook(t):
        return k.lerp(h, t) + V(
            (
                s * 0.083 * sin(t * pi),
                0.071 * (i % 4 - 1.5) * sin(t * pi),
                0.029 * sin(t * pi),
            )
        )

    line(hook, lambda t: 0.069 - 0.041 * t, q, shell, 25, 9)
    for j in range(3):
        line(
            lambda t: hook(t)
            + V((s * 0.041 * cos(j), 0.039 * sin(j), 0.02)) * (1 - 0.73 * t),
            0.0087,
            q,
            slate,
            19,
            5,
        )
    for j in range(6):
        p = hook(0.026 + 0.119 * j)
        arc(
            [p, p + X * 0.063 * s, p + X * 0.104 * s + Z * 0.063],
            lambda t: 0.026 * (1 - 0.99 * t),
            q,
            lead,
            9,
            6,
        )
    stud(k, 0.079, q, slate, 13)
    stud(k + X * 0.071 * s, 0.019, q, gold, 9)
    oval(h - Z * 0.027, X * 0.024, Y * 0.022, Z * 0.0298, pitch, foot, 13, 8)
    for j in sides:
        arc(
            [
                h,
                h + V((0.018 * j, -0.046, -0.029)),
                h + V((-0.021 * s, -0.094, -0.054)),
            ],
            lambda t: 0.014 * (1 - 0.991 * t),
            foot,
            lead,
            11,
            7,
        )
mesh.finish("The pressure of borrowed glass")


def pose(name, t, p, key, beat):
    def boil(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    fill = boil(4, 19, 29, 43)
    split = boil(17, 33, 41, 56)
    hiss = boil(32, 43, 51, 72)
    burst = boil(36, 48, 48, 63)
    after = boil(51, 67, 71, 84)
    hit = beat("Hit", 0.026, 0.169, 0.237, 0.61)
    flinch = beat("Hit", 0.296, 0.536, 0.711, 0.958)
    drink = beat("Victory", 0.023, 0.209, 0.413, 0.58)
    shine = beat("Victory", 0.243, 0.571, 0.794, 0.942)
    fold = beat("Yield", 0.073, 0.531)
    empty = beat("Yield", 0.414, 0.926)
    off = V(
        (
            0.016 * sin(p)
            + 0.039 * walk * cos(p)
            + 0.057 * fill
            - 0.084 * split
            + 0.082 * after
            - 0.134 * hit
            + 0.051 * flinch
            - 0.081 * drink
            + 0.066 * shine
            + 0.083 * empty,
            0.019 * cos(p)
            + 0.102 * fill
            - 0.161 * hiss
            + 0.069 * after
            + 0.134 * hit
            - 0.039 * flinch
            - 0.11 * drink
            + 0.052 * shine
            + 0.094 * fold,
            0.014 * sin(p * 2)
            + 0.038 * walk * cos(p * 2)
            - 0.074 * fill
            + 0.046 * split
            - 0.081 * hiss
            - 0.029 * after
            - 0.066 * hit
            - 0.039 * flinch
            - 0.012 * drink
            + 0.071 * shine
            - 0.092 * fold
            - 0.037 * empty,
        )
    )
    key("Root", Q(), off)
    for i, (a, k, h) in enumerate(legs):
        phase = p + pi * ((i + i // 4) % 2) + 0.146 * (i % 4)
        goal = h + walk * (0.213 * F * cos(phase) + 0.139 * Z * max(0, sin(phase)) ** 2)
        top, low, slide = solve(a, k, h, a + off, goal, (k - a).normalized())
        key(f"Leg.{i}", top, slide)
        key(f"Shin.{i}", top.inverted() @ low)
        key(f"Foot.{i}", low.inverted())
    bend = Q(
        X,
        0.038 * sin(p)
        - 0.059 * walk
        - 0.117 * fill
        + 0.144 * hiss
        - 0.173 * hit
        + 0.093 * flinch
        + 0.131 * drink
        - 0.102 * shine
        + 0.091 * empty,
    ) @ Q(
        Z,
        0.046 * cos(p)
        + 0.079 * walk * cos(p)
        - 0.167 * fill
        + 0.145 * split
        - 0.073 * after
        + 0.195 * hit
        - 0.137 * drink
        + 0.264 * fold,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            X,
            0.062 * sin(p)
            + 0.107 * walk
            - 0.191 * fill
            + 0.094 * split
            - 0.136 * hiss
            + 0.129 * after
            - 0.179 * hit
            + 0.146 * flinch
            + 0.19 * drink
            - 0.247 * shine
            + 0.116 * fold,
        )
        @ Q(
            Z,
            0.087 * sin(p)
            + 0.093 * walk * cos(p)
            + 0.157 * fill
            - 0.206 * split
            + 0.109 * after
            - 0.327 * hit
            + 0.163 * drink
            - 0.266 * empty,
        ),
    )
    roll = Q(
        X,
        0.032 * cos(p)
        + 0.066 * walk
        + 0.13 * fill
        + 0.163 * split
        - 0.193 * hiss
        + 0.081 * after
        - 0.177 * hit
        + 0.122 * flinch
        + 0.155 * drink
        + 0.302 * shine
        - 0.121 * fold,
    ) @ Q(
        Y,
        0.051 * sin(p)
        + 0.074 * walk * cos(p)
        - 0.143 * fill
        + 0.174 * split
        - 0.091 * after
        + 0.23 * hit
        - 0.131 * drink
        + 0.197 * shine
        - 0.373 * empty,
    )
    key("Sac", roll)
    for s in sides:
        key(
            f"Hinges.{s}",
            Q(
                Z,
                s
                * (
                    0.076 * sin(2 * p + s)
                    + 0.113 * walk
                    + 0.179 * fill
                    + 0.296 * split
                    + 0.418 * hiss
                    + 0.126 * after
                    + 0.271 * hit
                    + 0.174 * drink * sin(5 * p)
                    + 0.319 * shine
                    - 0.114 * empty
                ),
            ),
        )
        for j in range(5):
            key(
                f"Plate.{s}.{j}",
                Q(
                    Y,
                    -s
                    * (
                        0.041 * sin(p + 0.39 * j)
                        + 0.049 * walk
                        + 0.137 * fill
                        + 0.273 * split
                        + 0.57 * hiss
                        + 0.091 * after
                        + 0.237 * hit
                        + 0.191 * drink
                        + 0.446 * shine
                        + 0.136 * empty
                    ),
                ),
            )
    for j in range(14):
        a = j * tau / 14
        # Sap runs up the side just before it fragments.
        speed = sin((2 if name != "Attack" else 8) * p + a)
        key(
            f"Seed.{j}",
            Q(
                Y,
                0.139 * sin(p + j)
                + 0.116 * walk
                + 0.137 * split
                + 0.338 * hiss
                - 0.211 * hit
                + 0.227 * drink
                - 0.117 * empty,
            ),
            V(
                (
                    (-1) ** j * 0.026 * speed,
                    0.047 * cos(p + a),
                    0.041 * speed
                    + 0.089 * speed * fill
                    + 0.082 * split
                    + 0.073 * shine
                    - 0.052 * empty,
                )
            ),
        )
        pivot = core + V(((-1) ** j * 0.226, -0.299 + 0.042 * j, 0.259))
        world = core + off + roll @ (pivot - core)
        target = V(
            (0.657 * sin(a), -1.893 - 0.168 * cos(a), 0.577 + 0.327 * sin(a * 3))
        )
        key(
            f"Burst.{j}",
            Q(
                Y,
                0.086 * cos(p + j)
                + 0.341 * walk
                + 0.139 * fill
                + 1.171 * hiss
                - 0.183 * hit
                + 0.374 * shine
                + 0.239 * fold,
            ),
            roll.inverted() @ ((target - world) * burst),
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
