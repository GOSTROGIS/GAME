"""Pale-Salt Diviner. White Prediction, Dunmire.
Blender 4.3.2 -- palesaltdiviner.py -- pale_salt_diviner/model.glb
"""

import bpy, sys
from math import sin, cos, pi, tau, sqrt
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
rng = random.Random(2397)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Pale-Salt Diviner", bpy.data.armatures.new("The echo in the fen")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.003))
chest = V((0, 0.004, 1.205))
head = V((0, -0.012, 1.865))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.097 * s, 0.005, 1.039))
    k = V((0.146 * s, -0.073 + 0.088 * s, 0.566))
    h = V((0.154 * s, 0.04 + 0.187 * s, 0.117))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + F * 0.16, f"Shin.{s}")
    a = V((0.224 * s, 0, 1.638))
    k = V((0.33 * s, 0.014, 1.312))
    h = V((0.431 * s, -0.229, 1.006))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + F * 0.13, "Root")
for s in sides:
    ear = head + X * s * 0.107 + 0.014 * Y + 0.051 * Z
    joint(f"Cord.{s}", ear, ear - 0.394 * Z, "Head")
    elbow = arms[s][1]
    wrist = arms[s][2]
    joint(f"Cage.{s}", wrist + F * 0.177, wrist + F * 0.177 - Z * 0.184, f"Hand.{s}")
for j in range(11):
    a = (j + 0.5) * tau / 11
    c = V((0.157 * sin(a), -0.126 * cos(a), 1.213))
    joint(f"Rush.{j}", c, c - 0.351 * Z, "Root")
phantom = V((0.879, -1.014, 0.896))
joint("Double", phantom, phantom + Z * 0.48, "Root")
joint("Hush", phantom + Z * 0.504, phantom + Z * 0.711, "Double")
links = {}
for s in sides:
    shoulder = phantom + X * 0.127 * s + Z * 0.428
    elbow = phantom + X * 0.256 * s + Z * 0.204
    wrist = phantom + X * 0.302 * s - Z * 0.009
    hip = phantom + X * 0.077 * s
    knee = phantom + X * 0.128 * s - Z * 0.314
    ankle = phantom + X * 0.18 * s - Z * 0.618
    links[s] = (shoulder, elbow, wrist, hip, knee, ankle)
    joint(f"EchoArm.{s}", shoulder, elbow, "Double")
    joint(f"EchoHand.{s}", elbow, wrist, f"EchoArm.{s}")
    joint(f"EchoKnee.{s}", hip, knee, "Double")
    joint(f"EchoFoot.{s}", knee, ankle, f"EchoKnee.{s}")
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
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


bark = mesh.front = surface(
    "Sodden willow", (0.116, 0.071, 0.035), 0.138, 0.695, cloth="linen"
)
pit = surface("Briar heart", (0.036, 0.021, 0.008), 0.165, 0.57)
brush = surface("Cut reed", (0.385, 0.246, 0.091), 0.079, 0.62)
lichen = surface("Pond stain", (0.122, 0.129, 0.044), 0.09, 0.664)
basalt = surface("Fen bronze", (0.095, 0.076, 0.059), 0.52, 0.431, cloth="iron")
brass = surface("Brass tally", (0.486, 0.262, 0.092), 0.72, 0.402)
brine = surface("Encrusted silver", (0.595, 0.618, 0.564), 0.518, 0.435)
tin = surface("Tin plate", (0.252, 0.307, 0.289), 0.653, 0.356)
silk = surface("Peat gauze", (0.088, 0.072, 0.045), 0.053, 0.968, cloth="linen")
scum = surface("Mineral silk", (0.374, 0.384, 0.305), 0.196, 0.72)
water = surface("Bog glass", (0.074, 0.135, 0.133), 0.66, 0.168)
salt = surface("Fleur de sel", (0.796, 0.841, 0.799), 0.087, 0.612, 0.239)
shine = surface("Predicted light", (0.908, 0.953, 0.839), 0.016, 0.81, 0.878)


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=brass):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def shell(c, rows, w, m, n=20, k=36):
    def at(t, a):
        z, xr, yr, dy = profile(rows, t)
        return c + V((xr * sin(a), dy - yr * cos(a), z))

    grid(n, k, lambda t, v: (at(t, tau * v), w, (v, t)), m)
    return at


torso = group("Chest")
hip = group("Root")


def thorns(fn, tangent, length, w, m, count):
    for i in range(count):
        t = (i + 0.53) / count
        q = fn(t)
        dl = length * rand(0.435, 1.137)
        arc(
            [q, q + tangent * (dl * 0.69) + Z * 0.007, q + tangent * dl],
            lambda u: 0.0059 * (1 - u) + 0.00021,
            w,
            m,
            4,
            4,
        )


# A cut rush unfurls in layers, narrowing to the torn end.
def rush(a, b, curve, width, w, m, axis=X, n=16):
    def leaf(t, v):
        span = width * (0.063 + 0.937 * sin(pi * t) ** 0.54) * (1.29 - 0.69 * t)
        return (
            a.lerp(b, t)
            + curve * sin(pi * t)
            + axis * (span * (v - 0.5))
            + F * span * (0.159 - 0.308 * abs(v - 0.5))
        )

    grid(n, 4, lambda t, v: (leaf(t, v), w, (v, t)), m)
    line(
        lambda t: leaf(t, 0.5),
        lambda t: 0.0025 * (1 - t) + 0.00026,
        w,
        brush if m != brush else pit,
        n,
        4,
    )
    line(lambda t: leaf(t, 0), 0.0012, w, pit, n, 4)


def reliquary(c, w, size):
    # Open lattice protects a loose, pale kernel.
    oval(c, X * size * 0.41, Y * size * 0.41, Z * size * 0.753, water, w, 11, 7)
    for j in range(6):
        a = tau * j / 6

        def wire(t):
            return c + size * (
                1.32 * Z * cos(pi * t)
                + sin(pi * t) * (X * cos(a + t) + Y * sin(a + t)) * 0.708
            )

        line(wire, 0.0025, w, brass, 10, 4)
        stud(wire(0.47), 0.0039, w, brine, 6)
    loop(c, X * 0.717 * size, Y * 0.717 * size, 0.0025, w, brass, 13, 4)
    stud(c + Z * size * 1.293, 0.009, w, brass)
    stud(c - Z * size * 1.293, 0.007, w, brass)


# Swollen, woven rib basket. A braid of reeds binds each pair at the sternum.
trunk = shell(
    V((0, 0, 0)),
    [
        (0.966, 0.099, 0.093, 0),
        (1.032, 0.141, 0.129, 0.018),
        (1.178, 0.124, 0.118, 0.009),
        (1.306, 0.133, 0.127, -0.006),
        (1.426, 0.186, 0.156, 0.001),
        (1.564, 0.215, 0.181, 0.004),
        (1.658, 0.203, 0.166, 0.023),
        (1.735, 0.111, 0.098, 0.046),
        (1.805, 0.069, 0.077, 0.02),
        (1.91, 0.067, 0.067, 0.016),
    ],
    torso,
    bark,
    48,
    64,
)
for s in sides:
    for j in range(8):
        height = 0.331 + j * 0.039

        def rib(t):
            return (
                trunk(height + 0.061 * sin(t * pi) + 0.033 * t, s * (0.109 + t * 2.933))
                + 0.003 * Z
            )

        line(rib, 0.009, torso, basalt, 33)
        line(lambda t: rib(t) + Z * 0.0067, 0.0023, torso, brass, 36, 4)
        studs(
            lambda t: rib(t * 0.86) + V((s * 0.004, -0.003, 0.005)),
            torso,
            6,
            0.0031,
            brine,
        )
    for j in range(7):
        a = rand(0.303, 2.95)
        fn = (
            lambda t: trunk(0.224 + t * 0.519, s * (a + 0.143 * sin(pi * t * 2)))
            + X * 0.009 * s
        )
        line(fn, 0.0045, torso, brush if j % 2 else pit, 22)
        line(
            lambda t: fn(t) + V((s * 0.002, 0.002, -0.003)), 0.002, torso, lichen, 18, 4
        )
    for j in range(4):
        c = trunk(0.421 + j * 0.066, 0.314 * s) + F * 0.026
        reliquary(c, torso, 0.028)
    for j in range(11):
        t = j / 10
        a = trunk(0.701, 0.356 * s + 2.369 * s * t)
        b = a + V(
            (
                s * (0.072 + 0.126 * sin(pi * t)),
                0.138 * t - 0.037,
                -0.097 - 0.142 * abs(t - 0.5),
            )
        )
        rush(
            a,
            b,
            Z * 0.053,
            0.069,
            torso,
            [pit, bark, silk, lichen][j % 4],
            Y * 0.886 + X * 0.464,
        )
for j in range(8):
    a = 0.163 + j * 0.016
    line(
        lambda t: trunk(a + 0.017 * sin(t * tau * 4), tau * t)
        + V((sin(t * tau), -cos(t * tau), 0)) * 0.014,
        0.0073,
        torso,
        brass if j == 4 else pit if j % 2 else brush,
        50,
        5,
    )
for j in range(11):
    a = (j + 0.5) * tau / 11
    c = trunk(0.211, a)
    w = group(f"Rush.{j}")
    out = V((sin(a), -cos(a), 0))
    dx = V((cos(a), sin(a), 0))
    d = 0.449 + 0.302 * abs(sin(a)) + 0.163 * cos(a + 1.3)
    end = c + out * (0.087 + 0.101 * abs(sin(a))) + Y * 0.127 - d * Z
    rush(c, end, out * 0.031, 0.152, w, silk if j % 3 else bark, dx, 30)
    for k in sides:
        a0 = c + dx * k * 0.029
        arc(
            [a0, a0 + out * 0.079 + Y * 0.016 - Z * d * 0.287, end + dx * 0.01 * k],
            0.0033,
            w,
            pit if k < 0 else brush,
            25,
            5,
        )
        rush(
            a0,
            end + dx * 0.071 * k + out * 0.037 + Z * 0.137,
            out * 0.077,
            0.039,
            w,
            lichen if j % 2 else bark,
            dx,
            19,
        )
    if j % 2:
        reliquary(c + out * 0.061 - 0.114 * Z, w, 0.032)

# The divining hood follows a bowed human skull, then tapers into a long root.
mask = group("Head")
hood = shell(
    head,
    [
        (-0.202, 0.012, 0.018, -0.168),
        (-0.118, 0.057, 0.052, -0.133),
        (-0.052, 0.087, 0.081, -0.078),
        (0.019, 0.108, 0.113, -0.041),
        (0.089, 0.118, 0.125, -0.009),
        (0.176, 0.114, 0.145, 0.006),
        (0.224, 0.086, 0.111, 0.029),
        (0.269, 0.052, 0.089, 0.049),
        (0.297, 0.003, 0.017, 0.067),
    ],
    mask,
    basalt,
    44,
    56,
)
for i in range(15):
    a = (i - 7) * 0.172

    def reed(t):
        return (
            hood(0.096 + 0.792 * t, a * (0.869 + 0.113 * cos(3 * pi * t))) + 0.004 * F
        )

    line(reed, 0.0044, mask, bark, 29)
    line(lambda t: reed(t) + 0.004 * F, 0.00115, mask, brush, 29, 4)
for s in sides:
    # Salt branches meet at the mask's central ridge. Each intersection is a tiny crystal.
    for j in range(5):

        def crack(t):
            h = 0.128 + 0.111 * j + 0.146 * t + 0.009 * sin(j * 1.79 + t * 7.17)
            return (
                hood(h, s * (0.023 + 1.132 * t))
                + 0.012 * V((sin(t * s), -cos(t * s), 0))
                + Z * 0.006 * sin(t * 6 * pi + j)
            )

        line(crack, 0.0026, mask, salt, 23, 5)
        for i in range(8):
            t = (i + 0.5) / 8
            q = crack(t)
            stud(q, 0.0041, mask, salt, 6)
            dl = 0.017 * Z + X * s * rand(-0.019, 0.02)
            if i % 2:
                branch = q + 0.49 * dl + F * 0.006
                arc([q, branch, q + dl + F * 0.012], 0.0013, mask, salt, 6, 4)
                arc(
                    [
                        branch,
                        branch + X * s * 0.009 + Z * 0.003,
                        branch + X * s * 0.017 + Z * 0.009,
                    ],
                    0.00087,
                    mask,
                    brine,
                    5,
                    4,
                )
    for i in range(10):
        t = i / 9
        a = hood(0.85, s * (1 + t * 1.93))
        q = hood(0.36, s * (1 + t * 1.84))
        end = q + V((0.123 * s * t, 0.224 * t, -0.186 - 0.247 * t))
        arc(
            [a, hood(0.636, s * (1.46 + t * 1.263)) + X * 0.022 * s, q, end],
            lambda u: 0.0115 * (1 - u) + 0.001,
            mask,
            bark if i % 2 else pit,
            25,
            6,
        )
        arc(
            [
                a,
                hood(0.636, s * (1.46 + t * 1.263)) + X * 0.026 * s,
                q + X * 0.004 * s,
                end,
            ],
            0.002,
            mask,
            brush if i % 3 else brass,
            23,
            4,
        )
    for i in range(5):
        a = hood(0.826, s * (0.43 + i * 0.26))
        rush(
            a,
            a + V((0.074 * s, 0.17 + 0.027 * i, -0.344)),
            X * 0.021 * s + Z * 0.054,
            0.038,
            mask,
            pit if i % 2 else bark,
            Y,
        )
    ear = head + X * s * 0.107 + 0.014 * Y + 0.051 * Z
    w = group(f"Cord.{s}")
    for j in range(2):

        def rope(t):
            return ear + V(
                (
                    s * (0.081 * t + 0.011 * sin(t * 14 + j * pi)),
                    -0.18 * t - 0.087 * sin(t * pi),
                    -0.439 * t,
                )
            )

        line(rope, 0.0061, w, brush if j else pit, 28, 5)
    for i in range(3):
        reliquary(rope(0.31 + 0.325 * i), w, 0.031 + i * 0.004)
line(lambda t: hood(0.052 + 0.711 * t, 0) + F * 0.013, 0.0032, mask, salt, 32, 5)
# Broken halo of seed heads above the knot.
peak = head + Z * 0.27 + Y * 0.091 - X * 0.009
for i in range(11):
    a = (i - 5) * 0.286 + 0.061 * sin(i * 7)
    direction = X * sin(a) + Z * cos(a)
    c = peak + direction * (0.068 + 0.078 * (i % 2) + 0.013 * cos(i * 19))
    arc(
        [peak, c + Y * 0.039, c + Y * 0.078],
        lambda t: 0.006 * (1 - t) + 0.001,
        mask,
        brass,
        8,
        5,
    )
    stud(c + Y * 0.078, 0.004, mask, brine)
for i in range(6):
    tip = peak + Z * (0.118 + 0.021 * sin(4 * i)) + X * 0.033 * (i - 3)
    c = peak + X * 0.012 * (i - 3) - Z * 0.023
    arc([c, c.lerp(tip, 0.61) + Y * 0.037, tip], 0.0029, mask, pit, 9, 4)
    for j in range(3):
        stud(tip - Z * (j * 0.009), 0.0044, mask, brush)
for i in range(5):
    loop(
        peak + 0.013 * i * Z,
        X * (0.086 - i * 0.01),
        Y * (0.094 - i * 0.012),
        0.005,
        mask,
        brush if i % 2 else pit,
        22,
    )


def fasces(a, b, r, w, n):
    z = (b - a).normalized()
    x = (X - z * X.dot(z)).normalized()
    y = x.cross(z)

    def tendon(t, v):
        angle = t * 0.791 + v * tau
        return a.lerp(b, t) + (sin(angle) * x + cos(angle) * y) * (
            r * (0.891 + 0.13 * cos(t * tau) + 0.067 * sin(3 * tau * t))
        )

    line(lambda t: a.lerp(b, t), r * 0.713, w, pit, 10, 10)
    for j in range(n):
        line(
            lambda t: tendon(t, j / n),
            r * 0.224,
            w,
            [bark, basalt, brush, bark, lichen, pit][j % 6],
            17,
            6,
        )
        line(
            lambda t: tendon(t, j / n) + F * 0.006,
            0.0015,
            w,
            brine if j == 1 else brass,
            12,
            4,
        )
    for t in [0.134, 0.194, 0.765, 0.789, 0.816]:
        line(
            lambda u: tendon(t, u),
            0.007,
            w,
            brass if t == 0.194 or t == 0.816 else bark,
            23,
            5,
        )
    for i in range(5):
        a0 = tendon(0.236, i * 0.2)
        end = tendon(0.484, i * 0.2) + 0.024 * (a0 - a.lerp(b, 0.236)).normalized()
        rush(a0, end, 0.01 * F, 0.027, w, bark if i % 2 else pit, x, 8)


# Long reed fingers and boots fan away from the hollow shins.
fingers = {}
for s in sides:
    a, k, h = legs[s]
    up = group(f"Thigh.{s}")
    lo = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    fasces(a, k, 0.069, up, 11)
    fasces(k, h, 0.044, lo, 9)
    oval(k, 0.066 * X, 0.071 * Y, 0.082 * Z, basalt, lo, 16, 12)
    for i in range(4):
        c = k + F * 0.064 + Z * (0.023 - 0.019 * i)
        arc(
            [c - 0.045 * X, c + 0.013 * F - 0.018 * Z, c + 0.045 * X],
            0.006,
            lo,
            brass if i == 1 else bark,
        )
    for j in range(5):
        v = (j - 2) * 0.024
        c = h + 0.47 * v * X
        toe = c + V((v + 0.029 * s, -0.193 + 0.025 * abs(j - 2), -0.098))
        arc(
            [c, c + 0.049 * F - 0.037 * Z, toe],
            lambda t: 0.015 + 0.004 * sin(2 * t * pi),
            foot,
            bark if j % 2 else pit,
            13,
            7,
        )
        arc(
            [c + 0.016 * Z, c + 0.046 * F - 0.013 * Z, toe + 0.015 * Z],
            0.004,
            foot,
            brass,
            13,
            5,
        )
        oval(toe, X * 0.019, F * 0.037, Z * 0.019, basalt, foot, 10, 7)
    oval(h - 0.057 * Z + F * 0.028, 0.056 * X, 0.076 * Y, 0.06 * Z, pit, foot, 18, 10)
    for i in range(7):
        loop(
            h + Z * (0.013 * i - 0.023),
            X * (0.054 - 0.001 * i),
            Y * (0.057 - 0.002 * i),
            0.0046,
            foot,
            brass if i == 2 else bark,
            15,
        )
    for i in range(4):
        c = h + 0.046 * F - 0.019 * Z + (0.023 * F - 0.015 * Z) * i
        arc(
            [c - X * 0.058, c + 0.017 * Z, c + X * 0.058],
            0.006,
            foot,
            brush if i == 0 else brass,
            10,
            5,
        )
    a, k, h = arms[s]
    arm = group(f"Arm.{s}")
    fore = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    fasces(a, k, 0.051, arm, 9)
    fasces(k, h, 0.04, fore, 8)
    oval(a, 0.081 * X, 0.079 * Y, 0.09 * Z, bark, arm, 14, 9)
    oval(k, 0.058 * X, 0.058 * Y, 0.049 * Z, basalt, fore, 11, 8)
    for i in range(9):
        t = i / 8
        stem = a.lerp(k, t * 0.45) + V((s * 0.026, t * 0.117 - 0.062, 0.04))
        rush(
            stem,
            stem + V((s * 0.135, 0.018, -0.168)),
            0.044 * s * X + 0.027 * Z,
            0.054,
            arm,
            bark if i % 2 else basalt,
            Y,
            12,
        )
    palm = h + F * 0.091
    oval(palm, 0.048 * X, 0.099 * Y, 0.026 * Z, pit, hand, 13, 9)
    for j in range(5):
        v = (j - 2) * 0.021
        c = palm + X * v + F * 0.046
        tip = c + V(
            (v * 1.17, -0.139 + 0.026 * abs(j - 2), -0.031 - 0.011 * abs(j - 2))
        )
        arc(
            [h, c, tip],
            lambda t: 0.0081 * (1 - 0.638 * t),
            hand,
            brush if j % 2 else brass,
            12,
            6,
        )
        stud(c, 0.011, hand, brass)
        fingers[s, j] = tip
        if j == 2:
            arc(
                [c, tip, tip + F * 0.211 - 0.04 * Z],
                lambda t: 0.014 * (1 - t) + 0.0003,
                hand,
                basalt,
                16,
                8,
            )
            arc(
                [c + 0.012 * Z, tip + 0.008 * Z, tip + F * 0.209 - 0.04 * Z],
                0.0021,
                hand,
                brass,
                14,
                4,
            )
    w = group(f"Cage.{s}")
    c = h + 0.177 * F
    line(lambda t: c - Z * t * 0.207, 0.004, w, brush, 10)
    reliquary(c - 0.186 * Z, w, 0.041)

# Fine salt effigy, fully articulated with a negative-space torso.
double = group("Double")
ghost = group("Hush")


# The double is drawn as an unbroken line across each joint. Shared cuff
# vertices receive identical weights on the two sides of the articulation.
def stroke(rows):
    points = [p for p, b in rows]

    def wt(t):
        z = t * (len(rows) - 1)
        j = min(int(z), len(rows) - 2)
        a, b = rows[j][1], rows[j + 1][1]
        return group(a) if a == b else mix(a, b, ease(z - j))

    def fn(t):
        return path(points, t)

    line(fn, lambda t: 0.0039 + 0.00075 * sin(39.19 * t), wt, shine, len(rows) * 5, 6)
    for j in range(len(rows) * 4):
        t = rand(0.001, 0.999)
        stud(
            fn(t) + V((rand(-0.009, 0.009), rand(-0.004, 0.004), rand(-0.007, 0.007))),
            rand(0.0016, 0.0046),
            wt(t),
            salt,
            5,
        )


for s in sides:
    a, k, h, g, q, u = links[s]
    outer = a + X * 0.035 * s
    inner = a - X * 0.024 * s - Z * 0.073
    crown = phantom + Z * 0.739
    outline = [
        (crown, "Hush"),
        (phantom + Z * 0.727 + X * 0.051 * s, "Hush"),
        (phantom + Z * 0.679 + X * 0.081 * s, "Hush"),
        (phantom + Z * 0.623 + X * 0.079 * s, "Hush"),
        (phantom + Z * 0.563 + X * 0.056 * s, "Hush"),
        (phantom + Z * 0.523 + X * 0.023 * s, "Hush"),
        (phantom + Z * 0.484 + X * 0.038 * s, "Double"),
        (a + Z * 0.032, "Double"),
        (outer, f"EchoArm.{s}"),
    ]
    stroke(outline)
    for i in sides:
        top = outer if i > 0 else inner
        dx = X * s * i
        fore = f"EchoHand.{s}"
        arm = f"EchoArm.{s}"
        stroke(
            [
                (top, arm),
                (a.lerp(k, 0.392) + dx * 0.034, arm),
                (k + dx * 0.022, fore),
                (k.lerp(h, 0.308) + dx * 0.031, fore),
                (h + dx * 0.012, fore),
                (h + dx * 0.018 - Z * 0.042, fore),
                (h + 0.007 * dx - Z * 0.077, fore),
                (h - Z * 0.097, fore),
            ]
        )
        start = g + s * 0.046 * X if i > 0 else phantom
        shin = f"EchoFoot.{s}"
        leg = f"EchoKnee.{s}"
        stroke(
            [
                (start, "Double"),
                (g.lerp(q, 0.208) + dx * 0.059, leg),
                (g.lerp(q, 0.506) + dx * 0.048, leg),
                (q + dx * 0.028, shin),
                (q.lerp(u, 0.389) + dx * 0.041, shin),
                (u + dx * 0.018, shin),
                (u + 0.033 * X * s + dx * 0.018 - 0.049 * Z, shin),
                (u + 0.086 * X * s - 0.069 * Z, shin),
            ]
        )
    stroke(
        [
            (inner, f"EchoArm.{s}"),
            (phantom + X * 0.106 * s + Z * 0.298, "Double"),
            (phantom + X * 0.086 * s + Z * 0.176, "Double"),
            (phantom + X * 0.119 * s + Z * 0.072, "Double"),
            (g + s * 0.046 * X, "Double"),
        ]
    )


# Each thread is a linear blend of its two animated endpoints. Both ends
# stay pinned as the body twists, the fingers open, and the effigy runs.
def thread(a, b, lead, follow):
    line(lambda t: a.lerp(b, t), 0.0017, lambda t: mix(lead, follow, t), scum, 26, 4)
    for j in range(16):
        t = (j + 0.34) / 16
        stud(a.lerp(b, t), 0.0026, mix(lead, follow, t), salt, 4)


for s in sides:
    a, k, h, g, q, u = links[s]
    thread(fingers[1, 1 + s], k, "Hand.1", f"EchoHand.{s}")
    thread(fingers[-1, 2 + s], q, "Hand.-1", f"EchoKnee.{s}")
    thread(hood(0.194, s * 0.715) + F * 0.012, a, "Head", "Double")
thread(fingers[1, 4], phantom + Z * 0.546, "Hand.1", "Hush")
thread(fingers[-1, 4], phantom, "Hand.-1", "Double")
mesh.finish("What the marsh remembers")


def pose(name, t, p, key, beat):
    def pulse(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    walk = float(name == "Move")
    gather = pulse(3, 18, 30, 48)
    read = pulse(14, 32, 43, 53)
    mark = pulse(30, 52, 52, 79)
    drift = pulse(53, 68, 72, 95)
    shock = beat("Hit", 0, 0.194, 0.237, 0.588)
    catch = beat("Hit", 0.243, 0.578, 0.642, 1)
    rise = beat("Victory", 0.016, 0.271, 0.685, 0.927)
    nod = beat("Victory", 0.299, 0.498, 0.787, 0.983)
    collapse = beat("Yield", 0.056, 0.617)
    sink = beat("Yield", 0.429, 0.932)
    inhale = sin(p)
    hush = cos(2 * p)
    off = V(
        (
            0.021 * inhale
            + 0.05 * walk * cos(p)
            - 0.081 * gather
            + 0.076 * mark
            - 0.071 * shock
            + 0.069 * rise
            + 0.112 * collapse,
            0.019 * hush
            - 0.093 * walk
            + 0.085 * gather
            - 0.17 * mark
            + 0.075 * drift
            + 0.092 * shock
            - 0.051 * catch
            - 0.046 * rise
            + 0.047 * collapse,
            -0.052
            - 0.013 * inhale
            - 0.058 * walk
            - 0.027 * walk * cos(2 * p)
            - 0.074 * gather
            - 0.146 * mark
            - 0.035 * drift
            - 0.084 * shock
            - 0.061 * catch
            - 0.327 * collapse
            - 0.114 * sink,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        swing = max(0, sin(phase))
        target = h + walk * (0.18 * cos(phase) * F + 0.117 * swing**2 * Z)
        thigh, shin, slide = solve(
            a, k, h, a + off, target, F + X * s * (0.275 + 0.55 * sink)
        )
        key(f"Thigh.{s}", thigh, slide)
        key(f"Shin.{s}", thigh.inverted() @ shin)
        key(f"Foot.{s}", shin.inverted() @ Q(X, 0.194 * walk * swing**2 * cos(phase)))
    turn = (
        Q(
            Z,
            -0.064
            + 0.051 * inhale
            + 0.203 * walk * sin(p)
            + 0.527 * gather
            - 0.428 * mark
            - 0.116 * drift
            - 0.346 * shock
            + 0.124 * catch
            + 0.514 * rise
            - 0.294 * nod
            + 0.236 * collapse,
        )
        @ Q(
            X,
            0.079
            + 0.046 * cos(p)
            + 0.131 * walk
            - 0.154 * gather
            + 0.257 * mark
            - 0.248 * shock
            + 0.213 * catch
            - 0.152 * rise
            + 0.46 * sink,
        )
        @ Q(
            Y,
            0.039 * sin(p)
            - 0.176 * read
            + 0.184 * mark
            + 0.231 * shock
            - 0.313 * collapse,
        )
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.217
            + 0.091 * sin(p)
            - 0.096 * walk
            - 0.34 * gather
            - 0.438 * read
            + 0.231 * mark
            + 0.421 * drift
            + 0.26 * shock
            - 0.61 * nod
            + 0.19 * collapse,
        )
        @ Q(
            X,
            0.078
            + 0.073 * cos(p)
            + 0.195 * read
            - 0.164 * mark
            + 0.227 * drift
            - 0.263 * shock
            + 0.263 * catch
            - 0.24 * rise
            + 0.457 * nod
            + 0.462 * sink,
        ),
    )
    for j in range(11):
        a = (j + 0.5) * tau / 11
        key(
            f"Rush.{j}",
            Q(X * cos(a) + Y * sin(a), -0.873 * collapse - 0.258 * sink)
            @ Q(
                X,
                -0.052
                + 0.089 * sin(p + a)
                + walk * (-0.271 + 0.193 * cos(p + 2 * a))
                - 0.152 * gather
                - 0.313 * mark
                + 0.121 * drift
                + 0.098 * shock,
            )
            @ Q(
                Y,
                -sin(a)
                * (
                    0.099
                    + 0.061 * cos(p + a)
                    + 0.162 * walk
                    + 0.251 * read
                    + 0.217 * shock
                    + 0.149 * rise
                ),
            ),
        )
    for s, (a, k, h) in arms.items():
        key(
            f"Cord.{s}",
            Q(
                X,
                -0.011
                + 0.054 * hush
                - 0.168 * walk
                - 0.162 * read
                + 0.154 * drift
                + 0.183 * shock
                - 0.218 * rise
                - 0.229 * nod
                - 0.521 * sink,
            )
            @ Q(
                Y,
                -s
                * (
                    0.056
                    + 0.063 * sin(p)
                    + 0.214 * walk
                    + 0.131 * gather
                    + 0.218 * shock
                    + 0.159 * rise
                    + 0.14 * collapse
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            target = V(
                (
                    0.461
                    + 0.066 * inhale
                    - 0.217 * gather
                    - 0.47 * mark
                    + 0.173 * drift
                    - 0.147 * shock
                    + 0.143 * rise
                    - 0.114 * sink,
                    -0.407
                    - 0.062 * hush
                    + 0.162 * walk * cos(p)
                    - 0.074 * gather
                    - 0.293 * mark
                    + 0.186 * shock
                    - 0.053 * catch
                    + 0.04 * rise
                    - 0.061 * sink,
                    1.279
                    + 0.063 * inhale
                    + 0.353 * gather
                    + 0.218 * read
                    - 0.155 * mark
                    - 0.124 * drift
                    + 0.149 * shock
                    - 0.163 * catch
                    + 0.443 * rise
                    - 0.099 * nod
                    - 0.224 * sink,
                )
            )
            palm = Q(
                Z,
                0.36
                + 0.134 * inhale
                - 0.574 * gather
                - 0.455 * mark
                + 0.768 * rise
                - 0.358 * nod,
            ) @ Q(
                X,
                0.871
                + 0.122 * inhale
                - 0.933 * gather
                - 1.118 * read
                - 0.634 * mark
                + 0.224 * drift
                - 0.41 * shock
                - 0.89 * rise
                - 0.383 * sink,
            )
        else:
            target = V(
                (
                    -0.474
                    - 0.041 * inhale
                    - 0.145 * gather
                    + 0.241 * read
                    + 0.505 * mark
                    - 0.21 * shock
                    + 0.088 * catch
                    + 0.225 * rise
                    - 0.061 * sink,
                    -0.23
                    + 0.037 * hush
                    - 0.182 * walk * cos(p)
                    - 0.137 * read
                    - 0.469 * mark
                    + 0.069 * shock
                    - 0.093 * rise
                    - 0.161 * collapse,
                    1.129
                    + 0.038 * hush
                    + 0.124 * gather
                    + 0.57 * read
                    + 0.41 * mark
                    + 0.133 * drift
                    + 0.312 * shock
                    - 0.07 * catch
                    + 0.577 * rise
                    + 0.111 * nod
                    + 0.196 * collapse,
                )
            )
            palm = Q(
                Z,
                -0.519
                + 0.125 * inhale
                + 0.67 * read
                + 0.684 * mark
                + 0.367 * catch
                + 1.34 * rise
                - 0.412 * collapse,
            ) @ Q(
                X,
                0.793
                + 0.132 * hush
                - 0.283 * walk
                - 1.186 * read
                - 0.434 * mark
                - 0.261 * shock
                - 0.774 * rise
                - 0.415 * sink,
            )
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (k - h).length + 0.0014
        )
        top, low, slide = solve(a, k, h, start, target, s * 0.628 * X + 0.511 * Y - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", palm, target - h)
        key(
            f"Cage.{s}",
            palm.inverted()
            @ Q(
                X,
                0.16 * cos(p + s)
                - 0.29 * walk
                - 0.218 * gather
                + 0.226 * mark
                + 0.262 * shock
                - 0.126 * nod
                + 0.285 * collapse,
            ),
        )
    # The suspended double anticipates the next step before its keeper follows.
    waiting = phantom + V(
        (
            0.059 * inhale
            - 0.133 * gather
            + 0.073 * drift
            + 0.136 * shock
            - 0.253 * rise
            + 0.169 * sink,
            0.065 * cos(p)
            - 0.129 * walk
            + 0.118 * read
            - 0.196 * shock
            - 0.231 * rise
            + 0.288 * collapse,
            0.062
            + 0.05 * hush
            + 0.226 * read
            + 0.13 * drift
            + 0.113 * shock
            + 0.436 * rise
            - 0.072 * collapse
            - 0.324 * sink,
        )
    )
    target = waiting.lerp(V((0, -2.116, 0.926)), mark)
    tilt = Q(
        Z,
        -0.618
        + 0.115 * inhale
        + 0.156 * walk
        + 0.392 * gather
        + 0.704 * mark
        - 0.308 * shock
        + 0.43 * rise
        + 0.299 * collapse,
    ) @ Q(
        Y,
        0.191
        + 0.113 * cos(p)
        - 0.497 * read
        - 0.246 * mark
        + 0.443 * shock
        - 0.236 * rise
        + 1.154 * sink,
    )
    key("Double", tilt, target - phantom - off)
    key(
        "Hush",
        Q(
            Y,
            0.158 * sin(p)
            - 0.276 * read
            + 0.24 * mark
            - 0.133 * drift
            + 0.363 * shock
            + 0.218 * nod
            - 0.343 * sink,
        )
        @ Q(X, 0.126 * hush - 0.124 * rise + 0.379 * nod + 0.561 * collapse),
    )
    for s in sides:
        swing = s * sin(p + 0.758)
        key(
            f"EchoArm.{s}",
            Q(
                Y,
                -s
                * (
                    0.177
                    + 0.103 * swing
                    + 0.256 * gather
                    + 0.502 * mark
                    + 0.523 * shock
                    + 0.869 * rise
                    - 0.289 * sink
                ),
            )
            @ Q(
                X,
                0.261 * swing
                + 0.431 * walk * swing
                - 0.433 * read
                - 0.294 * mark
                + 0.323 * shock,
            ),
        )
        key(
            f"EchoHand.{s}",
            Q(
                X,
                -0.351
                + 0.192 * swing
                - 0.351 * walk
                - 0.422 * gather
                + 0.439 * mark
                - 0.291 * shock
                - 0.329 * rise
                + 0.511 * sink,
            )
            @ Q(Y, 0.161 * s * inhale + 0.227 * drift),
        )
        key(
            f"EchoKnee.{s}",
            Q(
                X,
                -0.347
                + 0.267 * swing
                + 0.457 * walk * swing
                - 0.085 * gather
                + 0.485 * s * mark
                - 0.279 * shock
                - 0.201 * rise
                - 0.642 * collapse,
            )
            @ Q(Y, -s * (0.078 + 0.087 * inhale + 0.211 * mark + 0.243 * shock)),
        )
        key(
            f"EchoFoot.{s}",
            Q(
                X,
                0.633
                - 0.219 * swing
                + 0.342 * walk * (1 - swing)
                + 0.243 * read
                - 0.271 * mark
                + 0.382 * shock
                + 0.087 * rise
                + 0.326 * collapse,
            ),
        )


bake(rig, (124, 50, 98, 29, 110, 91), pose)
