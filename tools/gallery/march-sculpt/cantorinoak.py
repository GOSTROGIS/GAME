"""Cantor in Oak. The unvoiced choir of Hollow Abbey.
Blender 4.3.2 -- cantorinoak.py -- cantor_in_oak/model.glb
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
rng = random.Random(115549)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Cantor in Oak", bpy.data.armatures.new("Carved misericord")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0.033, 1.073))
chest = V((0, -0.203, 1.298))
head = V((0, -0.512, 1.928))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.16 * F, "Chest")
joint("Abdomen", root, root + 0.717 * Y - 0.179 * Z, "Root")
sides = (-1, 1)
legs = []
arms = {}
wings = {}
for s in sides:
    for f in sides:
        i = len(legs)
        a = V((s * 0.149, 0.216 - 0.276 * f, 1.049))
        k = V((s * (0.506 + 0.056 * f), 0.163 - 0.638 * f, 1.044 - 0.187 * f))
        h = V((s * 0.613, 0.129 - 0.852 * f, 0.109))
        legs.append((a, k, h))
        joint(f"Thigh.{i}", a, k, "Root")
        joint(f"Shin.{i}", k, h, f"Thigh.{i}")
        joint(f"Foot.{i}", h, h + F * 0.133, f"Shin.{i}")
    a = V((0.149 * s, -0.354, 1.733))
    k = V((0.306 * s, -0.504, 1.227))
    h = V((0.49 * s, -0.873, 1.503))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hook.{s}", h, h + F * 0.246 - Z * 0.684, f"Forearm.{s}")
    wings[s] = V((s * 0.124, -0.207, 1.675))
    joint(f"Wing.{s}", wings[s], wings[s] + X * 0.79 * s + Y * 0.491, "Chest")
    joint(
        f"Choir.{s}",
        wings[s] + Y * 0.352,
        wings[s] + Y * 0.352 - Z * 0.248,
        f"Wing.{s}",
    )
    joint(
        f"Antenna.{s}",
        head + X * 0.052 * s,
        head + V((0.166 * s, -0.132, 0.232)),
        "Head",
    )
    joint(f"Stole.{s}", root, root - 0.614 * Z, "Root")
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
            if cloth == "oak":
                d += 0.19 * np.sin(
                    x * 0.66 + 1.131 * octave(7) + 0.82 * octave(3)
                ) + 0.112 * np.sin(x * 1.72 + 0.35 * octave(6))
            if cloth == "mantle":
                fleck = octave(12) + 0.42 * octave(47) + 0.238 * octave(171)
                d += np.where(
                    fleck > 0.682, 0.943, np.where(fleck < -0.5, -0.437, -0.061)
                ) + 0.088 * octave(171)
            if cloth == "iron":
                d += (
                    np.maximum(octave(126) - 1, 0) * 0.25
                    + np.maximum(octave(173) - 1.96, 0) * 0.68
                )
            else:
                d += np.cos((x + y) * tau / 5) * 0.046 + np.sin(x * tau / 4) * 0.041
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


oak = mesh.front = surface(
    "Antique oak", (0.197, 0.084, 0.033), 0.106, 0.532, cloth="oak"
)
burr = surface("Knotted burr", (0.124, 0.053, 0.022), 0.089, 0.664, cloth="oak")
carve = surface("Worn edge", (0.367, 0.189, 0.081), 0.184, 0.539, cloth="iron")
beech = surface("Choir faces", (0.528, 0.343, 0.182), 0.061, 0.683, cloth="linen")
shade = surface("Oak recess", (0.034, 0.009, 0.003), 0.038, 0.821)
lip = surface("Stained mouths", (0.229, 0.081, 0.032), 0.118, 0.599)
gold = surface("Brass leaf", (0.571, 0.316, 0.098), 0.679, 0.322)
iron = surface("Tarnish", (0.299, 0.264, 0.211), 0.692, 0.417, cloth="iron")
eye = surface("Candle eyes", (0.773, 0.409, 0.155), 0.389, 0.251, 0.177)
cream = surface("Wax", (0.879, 0.634, 0.356), 0.172, 0.341)
red = surface("Red brocade", (0.261, 0.019, 0.018), 0.162, 0.662, cloth="linen")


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


def leaf(c, d, x, n, w, r, m=oak):
    # Five wavy lobes carved out of the side of every oak leaf.
    def shape(t, v):
        return (
            c
            + d * t
            + x
            * (2 * v - 1)
            * r
            * sin(pi * t) ** 0.58
            * (0.824 + 0.199 * cos(8.01 * pi * t))
            + n * r * (0.29 * sin(pi * v) + 0.33 * t * t)
        )

    grid(15, 6, lambda t, v: (shape(t, v), w, (v, t)), m)
    line(lambda t: shape(t, 0.5), 0.083 * r, w, carve, 10, 4)
    for j in range(3):
        for s in sides:
            line(
                lambda t: shape(0.12 + 0.208 * j + 0.156 * t, 0.5 + s * 0.419 * t),
                r * 0.035,
                w,
                carve,
                4,
                3,
            )


def cap(c, d, w, r):
    x, y = axes(d)
    oval(c, x * r, y * r, d * r * 0.873, burr, w, 12, 8)
    loop(c, x * r, y * r, 0.092 * r, w, carve, 15)
    loop(c + d * r * 0.693, x * r * 0.621, y * r * 0.621, 0.069 * r, w, gold, 13)
    stud(c + d * r * 0.861, r * 0.237, w, gold)


def stave(a, b, r0, r1, w):
    d = (b - a).normalized()
    x, y = axes(d)

    def at(t, v):
        r = (r0 * (1 - t) + r1 * t) * (
            0.74 + 0.26 * cos(pi * t) ** 4 + 0.042 * cos(9 * v * tau)
        )
        return a.lerp(b, t) + r * (x * cos(tau * v) + y * sin(tau * v))

    grid(18, 23, lambda t, v: (at(t, v), w, (v, t)), oak)
    for v in (0.041, 0.241, 0.46, 0.681, 0.914):
        line(
            lambda t: at(t, v),
            lambda t: 0.038 * (r0 * (1 - t) + r1 * t),
            w,
            carve,
            14,
            4,
        )
    for t in (0.118, 0.828):
        line(lambda v: at(t, v), 0.0032, w, gold, 17)


# Each singer is a true relief. Faces vary in jaw length, eyelid angle and
# the shape of the open mouth. The nose bridge flows out of the forehead.
def singer(c, x, f, z, w, r, j):
    def p(a, b, d):
        return c + r * (x * a + f * b + z * d)

    def face(t, v):
        width, depth, height, front = profile(
            [
                (0.043, 0.061, -1.02, 0.14),
                (0.486, 0.477, -0.687, 0.007),
                (0.678, 0.562, -0.071, 0),
                (0.63, 0.604, 0.342, 0.011),
                (0.524, 0.539, 0.827, 0),
                (0.031, 0.036, 1.027, 0),
            ],
            t,
        )
        a = tau * v
        return p(width * sin(a), depth * cos(a) + front, height)

    grid(12, 15, lambda t, v: (face(t, v), w, (v, t)), beech, f.cross(x).dot(z) < 0)
    for s in sides:
        a = 0.226 * s
        oval(
            p(a, 0.537, 0.093),
            x * r * 0.166,
            z * r * 0.065,
            f * r * 0.043,
            shade,
            w,
            8,
            4,
        )
        line(
            lambda t: p(
                a + s * 0.174 * (2 * t - 1),
                0.574 - 0.048 * t,
                0.106 + 0.093 * sin(pi * t) + 0.057 * t * sin(j),
            ),
            r * 0.032,
            w,
            beech,
            7,
            4,
        )
        line(
            lambda t: p(
                a + s * 0.197 * (2 * t - 1),
                0.581 - 0.084 * t,
                0.243 + 0.079 * sin(pi * t) + 0.067 * t * cos(j),
            ),
            r * 0.047,
            w,
            carve,
            6,
            4,
        )
        oval(
            p(s * 0.069, 0.724, -0.182),
            x * r * 0.038,
            z * r * 0.027,
            f * r * 0.021,
            shade,
            w,
            5,
            3,
        )
    line(
        lambda t: p(0, 0.551 + 0.164 * t, 0.271 - 0.444 * t),
        lambda t: r * (0.041 + 0.06 * t),
        w,
        beech,
        7,
        6,
    )
    gape = 0.119 + 0.068 * sin(j * 2.277)
    oval(
        p(0, 0.533, -0.497), x * r * 0.188, z * r * gape, f * r * 0.047, shade, w, 10, 6
    )
    loop(p(0, 0.558, -0.491), x * r * 0.194, z * r * gape, r * 0.032, w, lip, 12, 4)
    for s in sides:
        line(
            lambda t: p(s * (0.481 + 0.133 * sin(pi * t)), 0.211, 0.721 - 1.204 * t),
            r * 0.081,
            w,
            carve,
            7,
            4,
        )


# Clawed walking legs are sculpted in two hard, fluted sections.
for i, (a, k, h) in enumerate(legs):
    s = 1 if i >= 2 else -1
    f = 1 if i % 2 else -1
    for n, b, c, r0, r1 in [
        ("Thigh", a, k, 0.072, 0.053),
        ("Shin", k, h, 0.048, 0.029),
    ]:
        w = group(f"{n}.{i}")
        stave(b, c, r0, r1, w)
        cap(b, X * s, w, r0 * 1.281)
        if n == "Shin":
            cap(c, X * s, w, 0.043)
            ring(b.lerp(c, 0.448), c - b, 0.034, w, gold, 0.004)
            leaf(b + X * s * r0, (c - b) * 0.425, Y, X * s, w, 0.033)
    foot = group(f"Foot.{i}")
    base = h - Z * 0.049
    line(lambda t: h.lerp(base, t), 0.033, foot, burr)
    for j in (-1, 0, 1):
        out = (X * s * (0.639 + j * 0.694) + F * f * (0.851 - 0.367 * j)).normalized()
        points = [
            h,
            base + out * 0.054,
            base + out * 0.174 + Z * 0.006,
            base + out * 0.219 - Z * 0.024,
            base + out * 0.249 - Z * 0.0598,
        ]
        line(
            lambda t: path(points, t),
            lambda t: 0.022 * (1 - t * 0.991),
            foot,
            oak,
            15,
            8,
        )
        line(
            lambda t: path(points, 0.628 + 0.372 * t),
            lambda t: 0.011 * (1 - t * 0.994),
            foot,
            iron,
            8,
            7,
        )
        stud(points[2], 0.019, foot, carve)
# The bark abdomen tapers to a downturned point under a carved shingle roof.
belly = group("Abdomen")


def shell(t, v):
    y, width, height, z = profile(
        [
            (-0.113, 0.122, 0.191, 0.047),
            (0.103, 0.239, 0.214, 0.052),
            (0.42, 0.249, 0.218, 0.041),
            (0.718, 0.187, 0.172, -0.069),
            (0.982, 0.109, 0.127, -0.242),
            (1.135, 0.004, 0.012, -0.391),
        ],
        t,
    )
    return root + V((width * cos(tau * v), y, height * sin(tau * v) + z))


grid(34, 42, lambda t, v: (shell(t, v), belly, (v, t)), burr, True)
for j in range(8):
    t = 0.114 + 0.098 * j
    line(lambda v: shell(t, v), 0.011, belly, carve, 29, 5)
    for i in range(7):
        v = (i + 0.5) / 7
        n = V((cos(tau * v), 0, sin(tau * v)))
        leaf(
            shell(t, v),
            shell(t + 0.127, v) - shell(t, v) + n * 0.049,
            n.cross(Y),
            n,
            belly,
            0.047,
            oak,
        )
cw = group("Chest")
stave(root, chest, 0.159, 0.103, group("Root"))
stave(chest, head, 0.139, 0.081, cw)
for s in sides:
    cap(chest + X * s * 0.097, X * s, cw, 0.098)
    leaf(chest + X * s * 0.097 + F * 0.056, (head - chest) * 0.731, X, F, cw, 0.089)

    # Gold-threaded strips of torn brocade.
    def stole(t, v):
        return root + V(
            (
                s * (0.169 + 0.093 * sin(t * pi) + 0.029 * sin(6 * v + t)),
                0.211 * (v - 0.5) + 0.13 * t - 0.129,
                0.16 - t * (0.868 - 0.087 * v + 0.046 * sin(17 * v) * t**5),
            )
        )

    w = group(f"Stole.{s}")
    grid(27, 22, lambda t, v: (stole(t, v), w, (v, t)), red)
    for v in (0.071, 0.157, 0.859, 0.941):
        line(lambda t: stole(t, v), 0.0031, w, gold, 26, 4)
    for j in range(9):
        t = 0.051 + 0.093 * j
        line(
            lambda u: stole(t + 0.031 * sin(u * tau), 0.5 + 0.268 * cos(2 * tau * u)),
            0.0026,
            w,
            gold,
            24,
            4,
        )
        stud(stole(t, 0.5), 0.004, w, gold)
    for j in range(16):
        p = stole(1, j / 16)
        arc(
            [p, p + Y * 0.017 - Z * 0.019, p - Z * rand(0.031, 0.083)],
            0.0017,
            w,
            red,
            6,
            4,
        )
# Six ogee bays per wing. Each archivolt descends to a small hanging face
# and has its own brass finial. Adjacent bays share an upright.
for s in sides:
    c = wings[s]
    across = V((s * 0.781, 0.624, 0.02)).normalized()
    front = V((s * 0.624, -0.781, 0.103)).normalized()
    w = group(f"Wing.{s}")
    choir = group(f"Choir.{s}")

    def ridge(t):
        return (
            c
            + across * (1.378 * t)
            + Z * (0.127 + 0.266 * sin(t * pi) - 0.054 * t)
            + front * (0.052 * sin(t * pi * 2))
        )

    line(ridge, 0.038, w, burr, 42, 8)
    line(lambda t: ridge(t) + Z * 0.034, 0.009, w, gold, 43, 5)
    for j in range(7):
        a = ridge(j / 6)
        cap(a, front, w, 0.041)
        spike = a + Z * (0.113 + 0.044 * (j % 2))
        line(lambda t: a.lerp(spike, t), lambda t: 0.031 - 0.021 * t, w, oak, 9, 7)
        leaf(a + Z * 0.037, Z * 0.114, across, front, w, 0.036, carve)
        for sign in sides:
            leaf(
                a + Z * 0.039,
                sign * across * 0.061 + Z * 0.056,
                across,
                front,
                w,
                0.019,
            )
        stud(spike, 0.014, w, gold)
    for j in range(6):
        a = ridge(j / 6)
        b = ridge((j + 1) / 6)

        def arch(t):
            return ridge((j + t) / 6) - Z * (0.057 + 0.214 * (2 * abs(t - 0.5)) ** 1.68)

        grid(17, 7, lambda t, v: (arch(t).lerp(ridge((j + t) / 6), v), w, (t, v)), burr)
        line(arch, 0.018, w, oak, 16)
        line(lambda t: arch(t) + front * 0.017, 0.004, w, gold, 18, 4)
        for i in sides:
            u = ridge((j + 0.5) / 6)
            leaf(u, (across * 0.096 * i - Z * 0.076), across, front, w, 0.032)
        q = arch(0.5) - Z * 0.084
        singer(q, across, front, Z, choir, 0.107, j + 2 * s)
        if 0 < j < 5:
            singer(
                q + across * 0.084 - Z * 0.126 - front * 0.063,
                across,
                front,
                Z,
                choir,
                0.084,
                j + 3,
            )
        if j in (2, 3):
            singer(q - Z * 0.213 - front * 0.126, across, front, Z, choir, 0.074, j + 1)
    # The first branch and the rear moulding root the choir to the thorax.
    arc([c - Z * 0.139, c, ridge(0.118)], 0.047, w, burr, 11)
    arc(
        [
            c,
            ridge(0.232) - front * 0.116,
            ridge(0.51) - front * 0.139,
            ridge(0.768) - front * 0.105,
            ridge(1),
        ],
        0.021,
        w,
        oak,
        24,
    )
    for j in range(7):
        arc(
            [
                ridge(j / 6) - front * 0.081,
                ridge(j / 6) - Z * 0.064,
                ridge(j / 6) - Z * 0.154,
            ],
            0.014,
            w,
            burr,
        )
mask = group("Head")


# Deep cheek plates and a hooked central keel distinguish the insect face
# from the unfinished masks in the wings.
def skull(t, v):
    width, length, y, z = profile(
        [
            (0.004, 0.003, -0.172, -0.159),
            (0.066, 0.053, -0.101, -0.086),
            (0.14, 0.112, -0.047, 0.01),
            (0.15, 0.136, 0.008, 0.079),
            (0.077, 0.066, 0.052, 0.119),
            (0.002, 0.001, 0.057, 0.129),
        ],
        t,
    )
    return head + V((width * cos(tau * v), y + length * sin(tau * v), z))


grid(29, 37, lambda t, v: (skull(t, v), mask, (v, t)), oak)
for s in sides:
    c = head + V((s * 0.106, -0.088, 0.029))
    normal = V((0.67 * s, -0.69, 0.22)).normalized()
    u = Z.cross(normal).normalized()
    v = normal.cross(u)
    oval(c, u * 0.071, v * 0.099, normal * 0.049, eye, mask, 19, 13)
    loop(c, u * 0.071, v * 0.101, 0.009, mask, burr, 22)
    loop(c + normal * 0.012, u * 0.068, v * 0.093, 0.0032, mask, gold, 22)
    oval(c + normal * 0.049, u * 0.008, v * 0.038, normal * 0.002, burr, mask, 10, 6)
    stud(c + normal * 0.046 + v * 0.027 + u * 0.013, 0.007, mask, cream)
    arc(
        [
            head + F * 0.176 - Z * 0.153,
            c + F * 0.038 + Z * 0.081,
            c + Z * 0.097 + X * s * 0.096,
        ],
        0.013,
        mask,
        carve,
    )
    for j in range(3):
        leaf(
            c + Z * 0.091 + X * 0.018 * s * j,
            V((s * (0.103 + 0.038 * j), 0.097, 0.096 - 0.044 * j)),
            Z,
            normal,
            mask,
            0.047,
            oak,
        )
    a = head + X * s * 0.052 + F * 0.074 + Z * 0.091

    def feel(t):
        return a + V(
            (s * 0.384 * t, -0.334 * t, 0.279 * sin(pi * 0.891 * t) + 0.024 * t)
        )

    line(feel, lambda t: 0.014 - 0.0135 * t, group(f"Antenna.{s}"), burr, 39, 7)
    for j in range(19):
        t = 0.019 + 0.037 * j
        ring(
            feel(t),
            feel(t + 0.016) - feel(t),
            0.014 - 0.013 * t,
            group(f"Antenna.{s}"),
            gold,
            0.0018,
            8,
        )
for v in (0.691, 0.748, 0.809):
    line(lambda t: skull(t, v), 0.0067, mask, gold if v == 0.748 else carve, 19)
for s, (a, k, h) in arms.items():
    u = group(f"Arm.{s}")
    w = group(f"Forearm.{s}")
    l = group(f"Hook.{s}")
    stave(a, k, 0.077, 0.047, u)
    cap(a, X * s, u, 0.11)
    cap(k, X * s, w, 0.066)
    stave(k, h, 0.058, 0.047, w)
    for j in range(4):
        p = k.lerp(h, 0.119 + 0.16 * j)
        leaf(p + Z * 0.042, F * 0.081 + Z * 0.097, X, Z, w, 0.036)
    cap(h, X * s, l, 0.071)

    # Carved saints form the broad shields above weathered steel hooks.
    def claw(t, v):
        along, span, offset, height = profile(
            [
                (0, 0.06, 0, 0),
                (0.146, 0.127, 0.049, 0.06),
                (0.317, 0.109, 0.131, 0.063),
                (0.533, 0.067, 0.199, 0.043),
                (0.707, 0.048, 0.243, 0.023),
                (0.813, 0.041, 0.293, 0.018),
                (0.993, 0.057, 0.357, 0.012),
                (1.161, 0.001, 0.478, 0.002),
            ],
            t,
        )
        return h + V(
            (span * cos(v * tau) * 0.617, -offset - height * sin(v * tau), -along)
        )

    for level, m in ((0, oak), (1, iron)):
        grid(
            30,
            25,
            lambda t, v: (
                claw(t * 0.382 + 0.618, v) if level else claw(t * 0.631, v),
                l,
                (t, v),
            ),
            m,
        )
    line(
        lambda t: claw(0.571 + t * 0.429, 0.25),
        lambda t: 0.006 - 0.005 * t,
        l,
        carve,
        17,
    )
    for v in (0.051, 0.449):
        line(lambda t: claw(t * 0.634, v), 0.007, l, gold, 16)
        line(lambda t: claw(0.642 + 0.358 * t, v), 0.0027, l, iron, 17)
    singer(h + V((0, -0.114, -0.204)), X, F, Z, l, 0.073, 2 + s)
    for j in range(3):
        c = claw(0.267 + 0.104 * j, 0.217)
        for sign in sides:
            leaf(c, X * 0.066 * sign - Z * 0.127, X, F, l, 0.027, carve)
mesh.finish("The unvoiced choir")


def pose(name, t, p, key, beat):
    def strike(a, b, c, d):
        return beat("Attack", a / 91, b / 91, c / 91, d / 91)

    step = float(name == "Move")
    show = strike(3, 21, 31, 44)
    raise_ = strike(12, 32, 35, 47)
    reap = strike(32, 48, 48, 67)
    pass_ = strike(49, 61, 67, 86)
    shock = beat("Hit", 0.018, 0.203, 0.272, 0.69)
    stagger = beat("Hit", 0.311, 0.597, 0.69, 0.931)
    praise = beat("Victory", 0.038, 0.277, 0.641, 0.889)
    answer = beat("Victory", 0.341, 0.706, 0.768, 0.972)
    lower = beat("Yield", 0.039, 0.692)
    bow = beat("Yield", 0.329, 0.961)
    off = V(
        (
            0.024 * sin(p)
            + 0.037 * step * cos(p)
            - 0.067 * raise_
            + 0.063 * pass_
            - 0.071 * shock
            + 0.068 * answer
            - 0.077 * lower,
            0.011 * cos(p)
            + 0.098 * show
            - 0.226 * reap
            + 0.091 * shock
            - 0.078 * stagger
            - 0.032 * praise
            + 0.067 * lower,
            -0.038
            - 0.017 * sin(2 * p)
            - 0.093 * step
            - 0.052 * step * cos(2 * p)
            - 0.114 * show
            - 0.163 * reap
            - 0.084 * pass_
            - 0.157 * shock
            - 0.223 * stagger
            - 0.166 * answer
            - 0.27 * lower
            - 0.166 * bow,
        )
    )
    key("Root", Q(), off)
    for i, (a, k, h) in enumerate(legs):
        phase = p + pi * (i in (0, 3))
        lift = max(0, sin(phase))
        goal = h + step * (0.249 * F * cos(phase) + 0.167 * Z * lift**2)
        d = (k - a).normalized()
        top, low, slide = solve(a, k, h, a + off, goal, d)
        key(f"Thigh.{i}", top, slide)
        key(f"Shin.{i}", top.inverted() @ low)
        key(f"Foot.{i}", low.inverted())
    turn = Q(
        Z,
        -0.076
        + 0.081 * sin(p)
        + 0.126 * step * cos(p)
        + 0.561 * raise_
        - 0.413 * reap
        - 0.741 * pass_
        + 0.404 * shock
        - 0.277 * stagger
        + 0.219 * praise
        - 0.369 * answer
        + 0.184 * bow,
    ) @ Q(
        X,
        0.036
        + 0.067 * cos(p)
        + 0.105 * step
        - 0.163 * show
        + 0.461 * reap
        + 0.216 * pass_
        - 0.291 * shock
        + 0.284 * stagger
        - 0.313 * praise
        + 0.392 * answer
        + 0.631 * bow,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.146
            + 0.182 * cos(p)
            - 0.449 * raise_
            + 0.32 * reap
            + 0.616 * pass_
            - 0.491 * shock
            + 0.244 * stagger
            - 0.218 * praise
            + 0.324 * answer
            - 0.26 * bow,
        )
        @ Q(
            X,
            -0.104
            + 0.089 * sin(p)
            - 0.078 * step
            + 0.219 * raise_
            - 0.31 * reap
            + 0.287 * shock
            - 0.302 * praise
            + 0.367 * answer
            + 0.569 * bow,
        ),
    )
    key(
        "Abdomen",
        Q(
            Z,
            0.129 * sin(p)
            + 0.163 * step * cos(p)
            - 0.281 * show
            + 0.261 * reap
            - 0.286 * shock
            + 0.223 * answer
            + 0.333 * bow,
        )
        @ Q(
            X,
            0.059 * sin(p)
            + 0.067 * step
            + 0.186 * show
            + 0.256 * reap
            + 0.144 * shock
            - 0.094 * praise
            - 0.068 * lower,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Antenna.{s}",
            Q(
                Y,
                s
                * (
                    0.189 * sin(2 * p + s)
                    + 0.168 * step
                    - 0.187 * show
                    + 0.309 * reap
                    + 0.328 * shock
                    - 0.207 * praise
                    + 0.541 * bow
                ),
            ),
        )
        key(
            f"Wing.{s}",
            Q(
                Z,
                s
                * (
                    -0.077
                    + 0.081 * sin(p + s)
                    + 0.161 * step
                    - 0.397 * show
                    + 0.063 * reap
                    + 0.279 * pass_
                    + 0.333 * shock
                    - 0.578 * praise
                    + 0.228 * answer
                    + 0.412 * bow
                ),
            )
            @ Q(
                Y,
                -s
                * (
                    0.044 * sin(2 * p + s)
                    + 0.096 * step
                    + 0.21 * raise_
                    - 0.267 * reap
                    + 0.303 * shock
                    + 0.392 * praise
                    - 0.221 * answer
                    - 0.302 * lower
                ),
            ),
        )
        key(
            f"Choir.{s}",
            Q(
                X,
                0.039 * sin(2 * p + s)
                + 0.022 * step
                - 0.081 * show
                + 0.072 * reap
                + 0.088 * shock
                - 0.069 * praise
                + 0.046 * bow,
            ),
        )
        key(
            f"Stole.{s}",
            Q(
                Y,
                -s
                * (
                    0.073
                    + 0.082 * sin(p + s)
                    + 0.147 * step
                    + 0.113 * raise_
                    + 0.341 * reap
                    + 0.291 * shock
                    + 0.314 * answer
                    + 0.638 * lower
                ),
            )
            @ Q(
                X,
                0.118 * cos(p)
                + 0.27 * step
                - 0.129 * show
                + 0.213 * reap
                - 0.093 * pass_
                + 0.189 * shock
                + 0.273 * bow,
            ),
            Z * (0.05 * step + 0.109 * lower + 0.118 * bow + 0.078 * stagger),
        )
        start = chest + turn @ (a - chest)
        if s == 1:
            target = V(
                (
                    0.504
                    + 0.036 * sin(p)
                    + 0.391 * raise_
                    - 0.356 * reap
                    - 1.021 * pass_
                    + 0.218 * shock
                    + 0.419 * praise
                    - 0.199 * answer
                    + 0.179 * lower,
                    -0.886
                    + 0.049 * cos(p)
                    + 0.167 * step * cos(p)
                    + 0.336 * raise_
                    - 0.292 * reap
                    - 0.078 * pass_
                    + 0.197 * shock
                    + 0.488 * praise
                    - 0.256 * answer
                    + 0.16 * bow,
                    1.576
                    + 0.051 * sin(p)
                    + 0.552 * raise_
                    - 0.109 * reap
                    - 0.083 * pass_
                    - 0.046 * shock
                    + 0.429 * praise
                    - 0.176 * answer
                    - 0.372 * bow,
                )
            )
        else:
            target = V(
                (
                    -0.487
                    - 0.033 * cos(p)
                    - 0.371 * show
                    - 0.247 * reap
                    + 0.168 * pass_
                    - 0.191 * shock
                    - 0.443 * praise
                    + 0.198 * answer
                    - 0.104 * lower,
                    -0.827
                    - 0.052 * sin(p)
                    - 0.172 * step * cos(p)
                    - 0.157 * show
                    + 0.738 * reap
                    + 0.391 * pass_
                    + 0.217 * shock
                    + 0.411 * praise
                    - 0.241 * answer
                    + 0.091 * bow,
                    1.612
                    + 0.056 * cos(p)
                    + 0.136 * show
                    - 0.177 * reap
                    + 0.066 * pass_
                    - 0.08 * shock
                    + 0.397 * praise
                    - 0.153 * answer
                    - 0.336 * bow,
                )
            )
        v = target - start
        target -= v.normalized() * max(
            0, v.length - (k - a).length - (h - k).length + 0.001
        )
        top, low, slide = solve(a, k, h, start, target, X * s * 0.439 + Y * 0.313 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        hook = (
            Q(
                Z,
                s
                * (
                    0.064
                    + 0.073 * sin(p + s)
                    + 0.117 * step
                    - 0.539 * show
                    - 0.593 * reap
                    - 0.897 * pass_
                    + 0.354 * shock
                    + 0.391 * praise
                    - 0.607 * answer
                    + 0.529 * lower
                ),
            )
            @ Q(
                X,
                -0.126
                + 0.069 * cos(p + s)
                - 0.181 * step
                - 0.368 * raise_
                - 0.439 * reap
                - 0.683 * pass_
                - 0.527 * shock
                - 0.578 * stagger
                - 0.456 * praise
                - 0.872 * answer
                - 1.147 * bow,
            )
            @ Q(
                Y,
                -s
                * (
                    0.131
                    + 0.091 * sin(p + s)
                    + 0.207 * show
                    + 0.612 * reap
                    + 0.431 * shock
                    + 0.473 * praise
                    + 0.731 * lower
                ),
            )
        )
        if s == 1:
            tip = V((0, -0.478, -1.161))
            direction = V((0, -2.576, 1.073)) - target - off
            hook = hook.slerp(tip.rotation_difference(direction), reap)
        key(f"Hook.{s}", low.inverted() @ hook)


bake(rig, (113, 42, 91, 25, 118, 92), pose)
