"""Quench Dancer. Annealing Dance.
Blender 4.3.2 -- quenchdancer.py -- quench_dancer/model.glb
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
rng = random.Random(489962)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Quench Dancer", bpy.data.armatures.new("Glasswing")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.21))
head = V((0, -0.59, 1.613))
mouth = head + V((0, -0.248, -0.127))
b = bones.new("Root")
b.head = root
b.tail = root + Y * 0.307
joint("Head", head, head + F * 0.186, "Root")
joint("Beak", mouth, mouth + F * 0.063, "Head")
segments = []
for j in range(8):
    p = V((0, 0.129 + j * 0.129, 1.213 - 0.021 * j - 0.005 * j * j))
    segments.append(p)
    joint(
        f"Chitin.{j}",
        p,
        p + Y * 0.116 - Z * (0.021 + 0.01 * j),
        "Root" if not j else f"Chitin.{j-1}",
    )
sides = (-1, 1)
legs = []
for s in sides:
    joint(f"Eye.{s}", head + X * 0.123 * s, head + X * 0.123 * s + F * 0.071, "Head")
    joint(
        f"Plume.{s}",
        head + X * 0.057 * s + Z * 0.104,
        head + X * 0.201 * s + Z * 0.426,
        "Head",
    )
    joint(
        f"Wing.{s}", V((s * 0.094, -0.194, 1.359)), V((s * 0.641, 0.106, 1.671)), "Root"
    )
    joint(
        f"Silk.{s}", V((s * 0.133, -0.037, 1.317)), V((s * 0.517, 0.396, 1.369)), "Root"
    )
    joint(f"Ruff.{s}", head + X * s * 0.059, head + X * s * 0.166 + Y * 0.179, "Head")
    for j in range(3):
        a = root + V((s * 0.112, -0.291 + j * 0.213, 0.041 - j * 0.027))
        k = V((s * (0.478 + 0.046 * j), -0.61 + j * 0.463, 0.967 + 0.079 * j))
        h = V((s * (0.673 + 0.029 * j), -0.716 + j * 0.591, 0.644 + 0.046 * j))
        i = len(legs)
        legs.append((a, k, h))
        joint(f"Leg.{i}", a, k, "Root")
        joint(f"Arm.{i}", k, h, f"Leg.{i}")
        joint(f"Claw.{i}", h, h + V((s * 0.113, -0.034, -0.092)), f"Arm.{i}")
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


hide = mesh.front = surface(
    "Lacewing", (0.183, 0.234, 0.151), 0.436, 0.344, cloth="iron"
)
chitin = surface("Chitin", (0.077, 0.089, 0.043), 0.472, 0.442, cloth="iron")
amber = surface("Amber", (0.871, 0.284, 0.024), 0.317, 0.266, 0.976)
blue = surface("Ice blue", (0.063, 0.404, 0.809), 0.317, 0.266, 0.671)
warm = surface("Amber vein", (0.463, 0.226, 0.043), 0.648, 0.374, cloth="iron")
cold = surface("Blue vein", (0.089, 0.247, 0.317), 0.613, 0.344, cloth="iron")
iris = surface("Glass eye", (0.041, 0.027, 0.026), 0.552, 0.161, cloth="iron")
rim = surface("Velvet", (0.246, 0.143, 0.091), 0.323, 0.424, cloth="linen")
ash = surface("Cocoon", (0.446, 0.37, 0.247), 0.323, 0.453, cloth="linen")
ink = surface("Char", (0.01, 0.008, 0.007), 0.342, 0.339)
film = []
for i in range(7):
    t = i / 6
    c = (0.043 + 0.101 * t, 0.097 - 0.03 * t, 0.157 - 0.129 * t)
    m = surface(f"Annealing {i}", c, 0.521, 0.258)
    film.append(m)


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=rim):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def axes(d):
    u = d.orthogonal().normalized()
    return u, d.normalized().cross(u)


def ring(c, d, r, w, m=rim, gauge=0.006, n=22):
    u, v = axes(d)
    loop(c, r * u, r * v, gauge, w, m, n, 5)


body = group("Root")
face = group("Head")
oval(root + F * 0.091, X * 0.199, Y * 0.36, Z * 0.207, hide, body, 31, 17)
arc(
    [root, root + V((0, -0.322, 0.057)), head + Y * 0.064, head],
    lambda t: 0.129 + 0.03 * cos(t * 13),
    body,
    chitin,
    31,
    13,
)
for i in range(6):
    p = (root + V((0, -0.214, 0.051))).lerp(head, i * 0.167)
    oval(p, X * (0.184 - i * 0.009), Y * 0.101, Z * 0.121, hide, body, 15, 10)
for j, c in enumerate(segments):
    w = group(f"Chitin.{j}")
    d = V((0, 0.129, -0.021 - 0.01 * j))
    n = d.cross(X).normalized()
    r = 0.183 - 0.012 * j - 0.0013 * j * j
    oval(c + d * 0.516, X * r, d * 0.89, -n * r * 0.937, chitin, w, 21, 11)

    def lip(t, v):
        a = (v * 2 - 1) * 1.94
        return (
            c
            + d * (t * 1.373 - 0.24 * v * v)
            + (X * sin(a) - n * cos(a)) * r * (0.947 + 0.16 * t)
        )

    grid(11, 20, lambda t, v: (lip(t, v), w, (v, t)), hide)
    line(lambda t: lip(1, t), 0.007, w, warm, 22, 5)
    line(lambda t: lip(t, 0.5), 0.007, w, ash, 11, 5)
    for s in sides:
        a = c + X * r * 0.913 * s
        stud(a, 0.029, w, rim)
        stud(a + X * s * 0.021, 0.016, w, amber)
# Fold the final two plates down to a tapered ovipositor.
w = group("Chitin.7")
c = segments[-1]


def tip(t):
    return path(
        [
            c,
            c + V((0, 0.081, -0.073)),
            c + V((0, 0.173, -0.142)),
            c + V((0, 0.263, -0.269)),
        ],
        t,
    )


line(tip, lambda t: 0.037 * (1 - t**1.32) + 0.001, w, chitin, 23, 11)
for j in range(7):
    a = j * tau / 7
    d = X * cos(a) + (Y + Z).normalized() * sin(a)
    line(
        lambda t: tip(t) + d * 0.037 * (1 - t**1.32),
        lambda t: 0.005 * (1 - t) + 0.0002,
        w,
        hide if j % 2 else warm,
        17,
        5,
    )


def dome(t, v):
    y, z, r, h = profile(
        [
            (-0.241, -0.106, 0.021, 0.017),
            (-0.176, -0.055, 0.077, 0.081),
            (-0.097, 0.001, 0.133, 0.124),
            (0.021, 0.019, 0.139, 0.144),
            (0.134, 0.017, 0.113, 0.112),
            (0.204, 0.002, 0.017, 0.026),
        ],
        t,
    )
    return head + V((r * sin(v * tau), y, z + h * cos(v * tau)))


grid(19, 32, lambda t, v: (dome(t, v), face, (v, t)), hide)
line(lambda t: dome(t, 0.0) + Z * 0.006, 0.011, face, ash, 21, 6)
stud(mouth, 0.029, group("Beak"), amber)
for s in sides:
    n = V((s * 0.811, -0.591, 0.073)).normalized()
    u, v = axes(n)
    p = head + V((s * 0.124, -0.068, 0.022))
    w = group(f"Eye.{s}")
    oval(p, u * 0.101, v * 0.116, n * 0.081, iris, w, 29, 17)
    loop(p, u * 0.103, v * 0.117, 0.013, w, rim, 29, 7)
    for j in range(6):
        a = j * 0.14
        for k in range(7):
            h = (k - 3) * 0.141
            q = (
                p
                + n * (0.081 * cos(a) * cos(h))
                + u * (0.103 * sin(a))
                + v * (0.116 * sin(h) * cos(a))
            )
            stud(q, 0.005, w, warm if j == 5 else ink)
    stud(p + n * 0.081 + Z * 0.023, 0.008, w, ash)
    for j in range(8):
        line(
            lambda t: dome(0.119 + t * 0.747, s * (0.054 + 0.039 * j)) + 0.011 * X * s,
            0.004,
            face,
            chitin if j % 3 else ash,
            13,
            5,
        )
    w = group(f"Plume.{s}")

    def plume(t):
        return path(
            [
                head + V((s * 0.057, -0.067, 0.106)),
                head + V((s * 0.114, -0.123, 0.39)),
                head + V((s * 0.319, -0.161, 0.659)),
                head + V((s * 0.517, -0.249, 0.711)),
                head + V((s * 0.731, -0.257, 0.609)),
                head + V((s * 0.749, -0.271, 0.428)),
            ],
            t,
        )

    line(plume, lambda t: 0.012 - 0.01 * t, w, warm, 47, 7)
    for j in range(39):
        t = 0.088 + j * 0.022
        for h in sides:
            a = plume(t)
            b = plume(t + 0.038) + (plume(t + 0.003) - a).cross(
                F
            ).normalized() * 0.068 * h * sin(pi * t)
            arc(
                [a, b.lerp(a, 0.41) + Y * 0.019, b],
                lambda t: 0.0039 - 0.0036 * t,
                w,
                ash if h < 0 else warm,
                6,
                4,
            )
    w = group(f"Ruff.{s}")
    for j in range(6):
        a = head + V((s * 0.067, 0.021, 0.102 - j * 0.041))
        b = a + V((s * (0.071 + 0.016 * j), 0.243, -0.078 - 0.017 * j))

        def fray(t, v):
            return a.lerp(b, t) + V(
                (
                    s * 0.024 * sin(8 * t + j),
                    0.012 * sin(14 * v + j) * t,
                    (v - 0.5) * 0.137 * sin(pi * t) ** 0.706,
                )
            )

        grid(11, 14, lambda t, v: (fray(t, v), w, (v, t)), ash if j % 2 else rim, s > 0)
        for h in range(6):
            line(lambda t: fray(t, h / 6), lambda t: 0.0034 - 0.002 * t, w, ash, 12, 4)
    for j, kind in enumerate(("Wing", "Silk")):
        w = group(f"{kind}.{s}")

        def wing(t, v):
            a = v * 2 - 1
            start = V((s * (0.094 + 0.039 * j), -0.194 + 0.157 * j, 1.359 - 0.042 * j))
            length = V((s * (1.476 - 0.397 * j), 0.709 + 0.484 * j, 0.691 - 0.667 * j))
            width = (
                V((-0.173 * s, 0.339, -0.138))
                if not j
                else V((-0.224 * s, 0.181, -0.139))
            )
            return (
                start
                + length * t
                + width * (a * sin(pi * t) ** 0.633 * (0.421 + 0.966 * t))
                + Z * (0.067 * sin(2 * pi * t) + 0.093 * (1 - a * a) * sin(pi * t))
            )

        # Glass cells change tone along the channels. Fine tertiary crossveins meet the forks.
        for n0 in range(13):
            for n1 in range(7):
                u = (n0 + 0.5) / 13
                v = (n1 + 0.5) / 7
                f = max(
                    0,
                    min(
                        6,
                        int(
                            6
                            * (
                                0.52
                                + (v - 0.5) * 0.938
                                + 0.263 * sin(7 * u + j)
                                + 0.11 * sin(19 * v + 2 * j)
                            )
                        ),
                    ),
                )
                grid(
                    3,
                    3,
                    lambda t, x: (wing((n0 + t) / 13, (n1 + x) / 7), w, (x, t)),
                    film[f],
                    s < 0,
                )
        for h in (0, 0.5, 1):
            line(
                lambda t: wing(t, h),
                lambda t: 0.013 - 0.009 * t,
                w,
                warm if h else cold,
                47,
                6,
            )
        for h in sides:
            for n0 in range(9):
                u = 0.067 + n0 * 0.098

                def branch(t):
                    return wing(
                        u + (0.994 - u) * (0.247 + 0.13 * sin(pi * t)) * t,
                        0.5 + h * t * 0.5,
                    )

                line(branch, 0.0043, w, warm if h > 0 else cold, 13, 5)
                line(
                    lambda t: branch(t * 0.829 + 0.057) + Z * 0.002,
                    0.0024,
                    w,
                    amber if h > 0 else blue,
                    12,
                    4,
                )
                if n0 < 8:
                    for v in (0.27, 0.52, 0.791):
                        # Trace each crossvein on the actual membrane, joining adjacent forks.
                        def bridge(t):
                            q = u + 0.098 * t
                            return wing(
                                q + (0.994 - q) * (0.247 + 0.13 * sin(pi * v)) * v,
                                0.5 + h * v * 0.5,
                            )

                        line(bridge, 0.0021, w, warm if h > 0 else cold, 7, 4)
        for h in (0.167, 0.288, 0.671, 0.814):
            line(lambda t: wing(t, h), 0.0027, w, warm if h > 0.5 else cold, 36, 5)
for i, (a, k, h) in enumerate(legs):
    s = 1 if a.x > 0 else -1
    r = 0.063 if i % 3 == 0 else 0.041
    for j, (p, q) in enumerate(((a, k), (k, h))):
        w = group(f"Arm.{i}" if j else f"Leg.{i}")
        n = (q - p).normalized()
        u, v = axes(n)
        line(
            lambda t: p.lerp(q, t),
            lambda t: r * (0.584 + 0.491 * sin(t * pi)),
            w,
            hide if not j else chitin,
            11,
            11,
        )
        oval(p, u * r, v * r, n * r * 1.41, chitin, w, 13, 8)
        ring(q - n * 0.032, n, r * 0.733, w, warm, 0.008, 13)
        for b0 in range(5):
            d = u * cos(b0 * tau / 5) + v * sin(b0 * tau / 5)
            line(
                lambda t: p.lerp(q, t) + d * r * (0.603 + 0.49 * sin(t * pi)),
                0.005,
                w,
                ash if b0 % 2 else rim,
                12,
                5,
            )
        if j == 0:
            for b0 in range(7):
                start = p.lerp(q, 0.144 + b0 * 0.107)
                end = start + Y * 0.131 - Z * (0.192 - 0.116 * b0 / 7)
                arc(
                    [start, start + Y * 0.047 - Z * 0.119, end],
                    lambda t: 0.013 - 0.011 * t,
                    w,
                    ash,
                    9,
                    5,
                )
                if b0 % 3 == 0:
                    stud(end, 0.013, w, amber)
    w = group(f"Claw.{i}")
    for j in sides:
        arc(
            [
                h,
                h + V((s * 0.037, 0, -0.053)),
                h + V((s * 0.116, j * 0.037, -0.076)),
                h + V((s * 0.139, j * 0.044, -0.113)),
            ],
            lambda t: 0.017 - 0.016 * t,
            w,
            rim,
            11,
            6,
        )
mesh.finish("Annealing Dance")


def pose(name, t, p, key, beat):
    def arc(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    sweep = arc(1, 12, 18, 33)
    cold = arc(11, 28, 35, 47)
    dive = arc(33, 48, 48, 66)
    bank = arc(49, 64, 71, 86)
    hit = beat("Hit", 0.021, 0.167, 0.239, 0.61)
    shake = beat("Hit", 0.184, 0.554, 0.694, 0.933)
    greet = beat("Victory", 0.022, 0.229, 0.332, 0.54)
    spin = beat("Victory", 0.284, 0.586, 0.721, 0.951)
    still = beat("Yield", 0.034, 0.431)
    fall = beat("Yield", 0.311, 0.964)
    wob = (
        0.083 * sin(p)
        + 0.167 * walk * cos(p)
        + 0.206 * sweep
        - 0.314 * cold
        + 0.259 * dive
        - 0.291 * bank
        + 0.314 * hit
        - 0.268 * shake
        - 0.249 * greet
        + 0.33 * spin
        + 0.241 * fall
    )
    turn = (
        Q(
            Z,
            0.113 * cos(p)
            + 0.261 * walk * sin(p)
            - 0.447 * sweep
            + 0.418 * cold
            + 0.438 * bank
            - 0.491 * hit
            + 0.269 * shake
            + 0.464 * greet
            - 0.543 * spin
            + 0.351 * still,
        )
        @ Q(Y, wob)
        @ Q(
            X,
            0.054 * sin(p)
            + 0.103 * walk
            - 0.209 * sweep
            - 0.167 * cold
            + 0.27 * dive
            - 0.164 * bank
            - 0.228 * hit
            + 0.117 * shake
            + 0.144 * greet
            - 0.219 * spin
            + 0.093 * fall,
        )
    )
    tilt = turn.slerp(Q(X, 0.241), dive)
    off = V(
        (
            0.044 * sin(p)
            + 0.191 * walk * cos(p)
            - 0.284 * sweep
            + 0.218 * cold
            + 0.267 * bank
            + 0.219 * hit
            - 0.117 * shake
            - 0.214 * greet
            + 0.187 * spin
            + 0.183 * fall,
            0.057 * cos(p)
            + 0.119 * sweep
            + 0.259 * cold
            + 0.112 * bank
            + 0.161 * hit
            - 0.134 * shake
            + 0.149 * greet
            - 0.092 * spin
            + 0.136 * still,
            0.053 * sin(p * 2)
            + 0.114 * walk * cos(p * 2)
            + 0.179 * sweep
            + 0.176 * cold
            + 0.193 * bank
            - 0.072 * hit
            + 0.141 * shake
            + 0.098 * greet
            + 0.233 * spin
            - 0.091 * still
            - 0.126 * fall,
        )
    )
    off = off.lerp(V((0, -2.147, 1.179)) - root - tilt @ (mouth - root), dive)
    key("Root", tilt, off)
    nod = Q(
        Z,
        0.128 * cos(p)
        + 0.114 * walk * sin(p)
        + 0.379 * sweep
        - 0.273 * cold
        + 0.236 * bank
        + 0.33 * hit
        - 0.251 * shake
        + 0.27 * greet
        - 0.416 * spin
        - 0.172 * fall,
    ) @ Q(
        X,
        0.084 * sin(p)
        + 0.132 * walk
        - 0.186 * sweep
        + 0.197 * cold
        - 0.228 * bank
        - 0.247 * hit
        + 0.141 * shake
        + 0.17 * greet
        - 0.276 * spin
        + 0.219 * still,
    )
    key("Head", nod.slerp(Q(), dive))
    key(
        "Beak",
        Q(
            Y,
            0.149 * sin(p)
            + 0.198 * walk
            + 0.277 * sweep
            - 0.417 * cold
            + 0.316 * dive
            - 0.263 * bank
            + 0.579 * hit
            - 0.36 * shake
            + 0.471 * greet
            - 0.477 * spin
            + 0.319 * still,
        ),
    )
    for j, c in enumerate(segments):
        phase = p - 0.391 * j
        key(
            f"Chitin.{j}",
            Q(
                Z,
                0.047 * sin(phase)
                + 0.058 * walk * cos(phase)
                + 0.074 * sweep
                - 0.087 * cold
                + 0.076 * dive
                - 0.095 * bank
                + 0.082 * hit
                - 0.074 * shake
                + 0.076 * greet
                - 0.107 * spin
                + 0.041 * fall,
            )
            @ Q(
                X,
                0.023 * cos(phase)
                + 0.024 * walk
                - 0.056 * sweep
                + 0.044 * cold
                + 0.046 * dive
                - 0.026 * bank
                - 0.064 * hit
                + 0.033 * shake
                + 0.052 * greet
                - 0.05 * spin
                - 0.032 * still,
            ),
        )
    for s in sides:
        phase = 3 * p + 0.14 * s
        stroke = (
            0.236 * sin(phase)
            + 0.191 * walk * sin(phase)
            + 0.271 * sweep
            - 0.091 * cold
            + 0.183 * dive
            - 0.227 * bank
            - 0.216 * hit
            + 0.164 * shake
            + 0.179 * greet
            - 0.116 * spin
            + 0.339 * still
        )
        if s < 0:
            stroke = stroke * (1 - cold) + 0.451 * cold
        key(
            f"Wing.{s}",
            Q(Y, -s * stroke)
            @ Q(
                Z,
                s
                * (
                    0.132 * cos(p)
                    + 0.216 * walk * sin(p)
                    + 0.198 * sweep
                    - 0.233 * cold
                    + 0.176 * dive
                    - 0.212 * bank
                    + 0.337 * hit
                    - 0.246 * shake
                    + 0.219 * greet
                    - 0.284 * spin
                    + 0.541 * fall
                ),
            ),
        )
        key(
            f"Silk.{s}",
            Q(
                Y,
                -s
                * (
                    0.156 * sin(phase - 0.478)
                    + 0.131 * walk * sin(phase - 0.478)
                    + 0.181 * sweep
                    - 0.113 * cold
                    + 0.163 * dive
                    - 0.123 * bank
                    - 0.198 * hit
                    + 0.161 * shake
                    + 0.128 * greet
                    - 0.182 * spin
                    + 0.121 * still
                ),
            )
            @ Q(
                Z,
                s
                * (
                    0.079 * cos(p)
                    - 0.103 * walk
                    + 0.198 * sweep
                    - 0.129 * cold
                    + 0.171 * dive
                    - 0.208 * bank
                    + 0.277 * hit
                    - 0.191 * shake
                    + 0.218 * greet
                    - 0.244 * spin
                    + 0.376 * fall
                ),
            ),
        )
        key(
            f"Eye.{s}",
            Q(
                Z,
                0.093 * sin(p)
                + 0.114 * walk
                + 0.171 * sweep
                - 0.201 * cold
                + 0.137 * dive
                - 0.143 * bank
                + 0.172 * hit
                - 0.129 * shake
                + 0.137 * greet
                - 0.187 * spin
                + 0.211 * fall,
            ),
        )
        key(
            f"Plume.{s}",
            Q(
                X,
                0.147 * sin(p + s)
                + 0.239 * walk
                - 0.173 * sweep
                + 0.199 * cold
                - 0.239 * dive
                + 0.251 * bank
                - 0.373 * hit
                + 0.239 * shake
                + 0.231 * greet
                - 0.269 * spin
                + 0.392 * still,
            ),
        )
        key(
            f"Ruff.{s}",
            Q(
                Y,
                s
                * (
                    0.129 * sin(2 * p + s)
                    + 0.227 * walk
                    - 0.141 * sweep
                    + 0.277 * cold
                    - 0.237 * dive
                    + 0.196 * bank
                    - 0.278 * hit
                    + 0.183 * shake
                    + 0.187 * greet
                    - 0.231 * spin
                    + 0.171 * fall
                ),
            ),
        )
    for i, (a, k, h) in enumerate(legs):
        s = 1 if a.x > 0 else -1
        q = p - i * 0.871
        pitch = (
            0.116 * sin(q)
            + 0.221 * walk * cos(q)
            + 0.127 * sweep
            - 0.184 * cold
            - 0.239 * dive
            + 0.196 * bank
            - 0.284 * hit
            + 0.213 * shake
            + 0.164 * greet
            - 0.196 * spin
            + 0.166 * still
        )
        key(
            f"Leg.{i}",
            Q(X, pitch)
            @ Q(
                Y,
                -s
                * (
                    0.102 * sin(q)
                    + 0.11 * walk * cos(q)
                    - 0.122 * sweep
                    + 0.179 * cold
                    + 0.236 * dive
                    - 0.155 * bank
                    + 0.199 * hit
                    - 0.14 * shake
                    + 0.157 * greet
                    - 0.214 * spin
                    + 0.333 * fall
                ),
            ),
        )
        key(
            f"Arm.{i}",
            Q(
                Y,
                -s
                * (
                    0.158 * cos(q)
                    + 0.17 * walk
                    + 0.127 * sweep
                    - 0.221 * cold
                    + 0.119 * dive
                    - 0.183 * bank
                    + 0.288 * hit
                    - 0.164 * shake
                    + 0.206 * greet
                    - 0.177 * spin
                    + 0.317 * still
                ),
            ),
        )
        key(
            f"Claw.{i}",
            Q(
                Z,
                s
                * (
                    0.157 * sin(q)
                    + 0.113 * walk
                    - 0.142 * sweep
                    + 0.21 * cold
                    - 0.22 * dive
                    + 0.161 * bank
                    - 0.283 * hit
                    + 0.186 * shake
                    + 0.199 * greet
                    - 0.168 * spin
                    - 0.167 * still
                ),
            ),
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
