"""Marrow Factor. Bone Dividend.
Blender 4.3.2 -- marrowfactor.py -- marrow_factor/model.glb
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
rng = random.Random(76931)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Marrow Factor", bpy.data.armatures.new("Borrowed inventory")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.169))
b = bones.new("Root")
b.head = root
b.tail = root + Z * 0.183
joint("Head", root, root + X * 0.217, "Root")
sides = (-1, 1)
skulls = {}
for s in sides:
    c = root + V((s * 0.981, 0.013, 0.027))
    skulls[s] = c
    joint(f"Skull.{s}", c, c + F * 0.286, "Head")
    joint(
        f"Jaw.{s}", c + V((0, -0.026, -0.078)), c + V((0, -0.234, -0.211)), f"Skull.{s}"
    )
    joint(f"Spur.{s}", c + X * s * 0.227, c + X * s * 0.443, f"Skull.{s}")
for j in range(5):
    p = root + Z * (j - 2) * 0.146 + Y * 0.024 * (j - 2) ** 2
    for k in range(3):
        c = p + X * (k * 0.139 - 0.524)
        joint(f"Pearl.{j}.{k}", c, c + Z * 0.057, "Head")
    joint(f"Lock.{j}", p + Y * 0.245, p + Y * 0.245 + Z * 0.066, "Head")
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


bone = mesh.front = surface(
    "Ossuary bone", (0.334, 0.301, 0.239), 0.093, 0.551, cloth="iron"
)
pale = surface("Brow plate", (0.421, 0.392, 0.339), 0.131, 0.497, cloth="iron")
damp = surface("Old ivory", (0.186, 0.151, 0.109), 0.261, 0.557, cloth="iron")
teeth = surface("Teeth", (0.391, 0.349, 0.251), 0.173, 0.364)
pits = surface("Pits", (0.012, 0.009, 0.007), 0.033, 0.688)
gold = surface("Counting wire", (0.269, 0.169, 0.061), 0.741, 0.363, cloth="iron")
lead = surface("Vertebrae", (0.136, 0.111, 0.089), 0.377, 0.503, cloth="iron")
pearls = surface("Marrow pearls", (0.511, 0.337, 0.256), 0.237, 0.321, cloth="iron")
red = surface("Clot", (0.173, 0.044, 0.019), 0.226, 0.448)
shine = surface("Enamel", (0.674, 0.536, 0.393), 0.332, 0.339)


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


# Five rods in a shallow fan, offset from each other in depth. The
# vertebra on each side has a fully recessed socket for each rod.
base = group("Head")


def level(j):
    return root + Z * (j - 2) * 0.146 + Y * 0.024 * (j - 2) ** 2


for j in range(5):
    p = level(j)
    line(lambda t: p + X * (t - 0.5) * 1.714, 0.016, base, gold, 29, 12)
    for s in sides:
        c = p + X * s * 0.658
        oval(c, X * 0.076, Y * 0.067, Z * 0.077, lead, base, 13, 9)
        ring(c - X * 0.051 * s, X, 0.051, base, damp, 0.018)
        ring(c - X * 0.076 * s, X, 0.032, base, gold, 0.009)
        line(lambda t: c + X * s * 0.17 * t, 0.038, base, lead, 13, 9)
        for h in sides:
            arc(
                [
                    c,
                    c + Y * 0.034 * h + Z * 0.049,
                    c - X * 0.047 * s + Y * 0.031 * h + Z * 0.087,
                ],
                lambda t: 0.021 - 0.014 * t,
                base,
                lead,
                9,
                6,
            )
    p += Y * 0.245
    w = group(f"Lock.{j}")
    ring(p, X, 0.049, w, damp, 0.018, 19)
    for s in sides:
        ring(p + X * s * 0.019, X, 0.033, w, gold, 0.009)
        arc(
            [
                p + Y * 0.031 * s,
                p + Y * 0.089 * s,
                p + X * 0.027 + Y * 0.113 * s + Z * 0.061,
            ],
            lambda t: 0.023 - 0.021 * t,
            w,
            lead,
            11,
            6,
        )
    p -= Y * 0.245
    for k in range(3):
        q = p + X * (k * 0.139 - 0.524)
        w = group(f"Pearl.{j}.{k}")
        oval(q, X * 0.067, Y * 0.069, Z * 0.069, pearls, w, 21, 13)
        for s in sides:
            ring(q + X * 0.063 * s, X, 0.021, w, damp, 0.004, 11)
        for i in range(4):
            a = rand(-0.6, 0.6)

            def vein(t):
                b = t * pi
                r = a + 0.154 * sin(9 * t + i)
                return q + V(
                    (0.067 * cos(b), -0.069 * sin(b) * cos(r), 0.069 * sin(b) * sin(r))
                )

            line(vein, 0.0018, w, damp if i % 3 else red, 16, 4)
        stud(q + V((0.014, -0.059, 0.03)), 0.009, w, shine)
for i in (-1, 0, 1):

    def spine(t):
        return path(
            [
                level(j) + Y * 0.245 * (i == 0) + X * i * 0.654 + Y * 0.026 * sin(j * 2)
                for j in range(5)
            ],
            t,
        )

    line(spine, 0.037, base, lead, 36, 9)
for s in sides:
    for j in (0, 4):
        p = level(j)
        arc(
            [p + X * s * 0.658, p + X * s * 0.451 + Y * 0.211, p + Y * 0.245],
            0.017,
            base,
            lead,
            19,
            6,
        )
for s, c in skulls.items():
    w = group(f"Skull.{s}")

    # Dome, cheekbone, temple and orbital depressions are one surface.
    def dome(t, a):
        z, x, y, d = profile(
            [
                (-0.154, 0.103, 0.097, -0.139),
                (-0.114, 0.143, 0.162, -0.103),
                (-0.081, 0.192, 0.222, -0.047),
                (-0.016, 0.246, 0.279, -0.009),
                (0.061, 0.26, 0.304, 0.006),
                (0.172, 0.264, 0.309, 0.026),
                (0.267, 0.231, 0.267, 0.044),
                (0.349, 0.146, 0.163, 0.057),
                (0.377, 0.011, 0.011, 0.058),
            ],
            t,
        )
        u = x * sin(a)
        socket = exp(-(((abs(u) - 0.114) / 0.071) ** 4) - ((z - 0.047) / 0.064) ** 4)
        nose = exp(-((u / 0.056) ** 2) - ((z + 0.036) / 0.067) ** 2)
        return c + V(
            (
                u,
                d - y * cos(a) + (0.111 * socket + 0.047 * nose) * max(0, cos(a)) ** 2,
                z,
            )
        )

    grid(64, 89, lambda t, v: (dome(t, v * tau), w, (v, t)), bone)
    for j in range(17):
        a = rand(-pi, pi)
        b = rand(0.41, 0.769)
        line(
            lambda t: dome(
                b + 0.216 * t, a + 0.057 * sin(11 * t + j) + 0.033 * cos(33 * t)
            ),
            lambda t: 0.002 * sin(pi * t),
            w,
            damp,
            21,
            5,
        )
    for h in sides:
        p = c + V((h * 0.119, -0.211, 0.05))
        oval(p, X * 0.079, Y * 0.029, Z * 0.063, pits, w, 22, 15)

        def socket(t):
            a = t * tau
            return p + V(
                (
                    0.086 * cos(a),
                    -0.049 + 0.034 * h * cos(a),
                    0.073 * sin(a) + h * 0.011 * cos(a),
                )
            )

        line(socket, lambda t: 0.016 + 0.01 * sin(t * tau), w, pale, 29, 9)
        arc(
            [
                socket(0.28),
                p + V((0.048 * h, -0.071, 0.094)),
                p + V((0.09 * h, -0.026, 0.082)),
                c + V((h * 0.231, -0.111, 0.036)),
            ],
            0.021,
            w,
            bone,
            19,
            8,
        )
        p0 = c + V((h * 0.017, -0.244, -0.043))
        oval(p0, X * 0.024, Y * 0.016, Z * 0.051, pits, w, 14, 9)
        arc(
            [
                c + V((0, -0.28, 0.048)),
                p0 + V((0.014 * h, -0.031, 0.014)),
                p0 + V((0.021 * h, 0, -0.039)),
            ],
            0.009,
            w,
            pale,
            16,
            6,
        )
        arc(
            [
                c + V((h * 0.161, -0.217, -0.031)),
                c + V((h * 0.246, -0.153, -0.007)),
                c + V((h * 0.264, 0.017, -0.039)),
                c + V((h * 0.207, 0.079, -0.041)),
            ],
            0.031,
            w,
            pale,
            23,
            8,
        )
    for j in range(13):
        a = (j - 6) * 0.196
        p = c + V(
            (0.132 * sin(a), -0.122 - 0.138 * cos(a), -0.152 + 0.009 * cos(3 * a))
        )
        oval(p, X * 0.013, Y * 0.016, Z * (0.03 + 0.004 * sin(j)), teeth, w, 11, 7)
    # Bilateral jaw branches meet a curved chin, with small gaps between teeth.
    w = group(f"Jaw.{s}")

    def chin(t):
        a = (t - 0.5) * 2.761
        return c + V((0.149 * sin(a), -0.089 - 0.174 * cos(a), -0.279 - 0.014 * cos(a)))

    line(chin, 0.041, w, damp, 33, 11)
    line(lambda t: chin(t) + F * 0.029, 0.016, w, bone, 27, 7)
    for h in sides:
        p = chin(0.5 + h * 0.5)
        arc(
            [
                p,
                p + V((h * 0.041, 0.058, 0.044)),
                c + V((h * 0.201, -0.031, -0.117)),
                c + V((h * 0.194, 0.017, -0.063)),
            ],
            0.036,
            w,
            bone,
            17,
            9,
        )
        stud(c + V((h * 0.201, 0.006, -0.096)), 0.046, w, damp, 13)
    for j in range(13):
        p = chin(0.109 + 0.065 * j) + Z * 0.043
        oval(p, X * 0.012, Y * 0.013, Z * (0.026 + 0.003 * cos(j)), teeth, w, 11, 8)
    w = group(f"Spur.{s}")
    for j in range(5):
        p = c + V((s * 0.179, 0.054, 0.077 + 0.084 * (j - 2)))
        q = p + V((s * (0.214 + 0.042 * sin(j)), 0.071, 0.069 * (j - 2)))
        line(lambda t: p.lerp(q, t), 0.014, w, gold, 12, 7)
        ring(q, q - p, 0.027, w, lead, 0.012, 13)
        for h in sides:
            stud(q + Z * 0.021 * h, 0.022, w, bone, 11)
mesh.finish("Bone Dividend")


def pose(name, t, p, key, beat):
    def count(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    weigh = count(2, 15, 21, 35)
    slide = count(11, 29, 34, 48)
    swivel = count(23, 39, 52, 73)
    bite = count(34, 48, 48, 62)
    clack = count(52, 69, 72, 85)
    hit = beat("Hit", 0.027, 0.148, 0.256, 0.631)
    rest = beat("Hit", 0.227, 0.589, 0.714, 0.973)
    boast = beat("Victory", 0.024, 0.271, 0.331, 0.527)
    sum_ = beat("Victory", 0.221, 0.559, 0.741, 0.957)
    fall = beat("Yield", 0.034, 0.526)
    end = beat("Yield", 0.294, 0.957)
    off = V(
        (
            0.041 * sin(p)
            + 0.107 * walk * cos(p)
            - 0.121 * weigh
            + 0.118 * slide
            - 0.051 * swivel
            + 0.079 * clack
            + 0.192 * hit
            - 0.137 * rest
            - 0.161 * boast
            + 0.126 * sum_
            + 0.091 * fall,
            0.019 * cos(p)
            + 0.143 * weigh
            - 0.254 * swivel
            + 0.156 * clack
            + 0.178 * hit
            - 0.083 * rest
            - 0.071 * boast
            + 0.138 * sum_
            + 0.097 * fall,
            0.047 * sin(p)
            + 0.079 * walk * cos(2 * p)
            - 0.137 * weigh
            + 0.117 * slide
            - 0.013 * swivel
            - 0.107 * clack
            - 0.139 * hit
            + 0.11 * rest
            + 0.13 * boast
            + 0.167 * sum_
            - 0.261 * fall
            - 0.231 * end,
        )
    )
    off = off.lerp(V((-0.013, -0.982, 0.014)), bite)
    key("Root", Q(), off)
    yaw = (
        0.084 * cos(p)
        + 0.223 * walk * sin(p)
        + 0.469 * weigh
        - 0.197 * slide
        - 1.416 * swivel
        + 0.477 * clack
        + 0.577 * hit
        - 0.427 * rest
        + 0.427 * boast
        - 0.654 * sum_
        + 0.411 * end
    )
    roll = (
        0.089 * sin(p)
        + 0.107 * walk * cos(p)
        - 0.147 * weigh
        + 0.311 * slide
        - 0.089 * swivel
        - 0.289 * clack
        + 0.297 * hit
        - 0.236 * rest
        - 0.284 * boast
        + 0.341 * sum_
        - 0.124 * end
    )
    turn = (Q(Z, yaw) @ Q(Y, roll)).slerp(Q(Z, -pi / 2), bite)
    key("Head", turn)
    for s in sides:
        phase = p + pi * (s < 0)
        target = 1 if s > 0 else 0
        tilt = Q(
            Z,
            s
            * (
                0.154
                + 0.077 * sin(phase)
                + 0.174 * walk
                - 0.279 * weigh
                + 0.393 * slide
                + 1.037 * swivel * target
                + 0.347 * clack
                - 0.576 * hit
                + 0.221 * rest
                + 0.364 * boast
                - 0.344 * sum_
                + 0.123 * fall
            ),
        ) @ Q(
            X,
            0.074 * sin(phase)
            + 0.141 * walk
            + 0.192 * weigh
            - 0.198 * slide
            - 0.27 * swivel
            + 0.158 * clack
            + 0.241 * hit
            - 0.217 * rest
            + 0.373 * boast
            - 0.361 * sum_
            + 0.638 * end,
        )
        key(f"Skull.{s}", tilt.slerp(Q(Z, pi / 2), bite * target))
        key(
            f"Jaw.{s}",
            Q(
                X,
                0.099
                + 0.102 * cos(phase * 2)
                + 0.198 * walk * cos(phase * 2)
                + 0.083 * weigh
                + 0.162 * slide
                + 0.396 * swivel
                - 0.663 * bite * target
                + 0.204 * clack
                + 0.327 * hit
                - 0.152 * rest
                + 0.166 * boast
                + 0.217 * sum_ * sin(6 * p)
                - 0.157 * fall,
            ),
        )
        key(
            f"Spur.{s}",
            Q(
                X,
                0.117 * sin(phase)
                + 0.197 * walk
                + 0.467 * weigh
                - 0.381 * slide
                + 0.593 * swivel
                - 0.271 * clack
                + 0.471 * hit
                - 0.256 * rest
                - 0.529 * boast
                + 0.431 * sum_
                - 0.391 * end,
            ),
        )
    for j in range(5):
        advance = count(4 + 3 * j, 13 + 3 * j, 53 + 3 * j, 64 + 3 * j)
        settle = beat(
            "Victory",
            0.184 + 0.051 * j,
            0.271 + 0.051 * j,
            0.534 + 0.049 * j,
            0.681 + 0.052 * j,
        )
        spill = beat("Yield", 0.211 + 0.051 * j, 0.492 + 0.071 * j)
        key(
            f"Lock.{j}",
            Q(
                X,
                0.134 * sin(p + j)
                + 0.33 * walk
                + 0.371 * weigh
                - 0.48 * swivel
                + 0.361 * hit
                - 0.412 * boast
                + 0.391 * end,
            ),
        )
        for k in range(3):
            trip = count(
                4 + 3 * j + 2 - k, 13 + 3 * j + 2 - k, 53 + 3 * j + k, 64 + 3 * j + k
            )
            travel = (
                0.765 * trip
                + 0.217 * hit
                + 0.769 * settle
                + 0.761 * spill
                + 0.031 * (1 + cos(2 * p + j)) * (1 - trip - settle - spill)
            )
            key(
                f"Pearl.{j}.{k}",
                Q(
                    X,
                    0.319 * sin(p + j)
                    + 0.614 * walk
                    + 0.427 * advance
                    + 3.77 * travel
                    + 0.331 * rest,
                ),
                X * travel,
            )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
