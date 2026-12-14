"""Sealed Mirror-Bearer. The second hand of Salt Waste Frontier.
Blender 4.3.2 -- sealedmirrorbearer.py -- sealed_mirror_bearer/model.glb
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
rng = random.Random(96631)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Sealed Mirror-Bearer", bpy.data.armatures.new("Touching quicksilver")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.003))
chest = V((0, 0.004, 1.262))
head = V((0, -0.083, 1.896))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((s * 0.163, 0.015, 1.008))
    k = V((s * 0.248, -0.132 - s * 0.046, 0.559))
    h = V((s * 0.344, 0.007 - s * 0.12, 0.124))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.167 * F, f"Shin.{s}")
    a = V((0.277 * s, -0.006, 1.69))
    k = V((0.419 * s, -0.127, 1.361))
    h = V((0.448 * s, -0.453, 1.257))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.15 * F, "Root")
    joint(f"Train.{s}", k, k - 0.62 * Z, f"Forearm.{s}")
    joint(f"Hem.{s}", legs[s][0], legs[s][0] - 0.81 * Z, "Root")
# The five rays are different lengths. The thumb rolls in from behind the palm.
digits = {}
for s in sides:
    h = arms[s][2]
    for i, (u, v, length) in enumerate(
        [
            (-0.056, 0.057, 0.112),
            (-0.04, 0.143, 0.124),
            (-0.009, 0.151, 0.134),
            (0.022, 0.146, 0.126),
            (0.05, 0.131, 0.093),
        ]
    ):
        a = h + s * X * u + F * v + (0.023 if i == 0 else 0.004) * Z
        d = (
            F
            + X * s * (u * (17 if i == 0 else 4.83))
            + (0.312 if i == 0 else 0.146) * Z
        ).normalized()
        k = a + d * 0.492 * length
        b = k + d * 0.508 * length
        digits[s, i] = (a, k, b)
        joint(f"Ray.{s}.{i}", a, k, f"Hand.{s}")
        joint(f"Tip.{s}.{i}", k, b, f"Ray.{s}.{i}")
glass = head + F * 0.214
joint("Mirror", glass, glass + 0.128 * Z, "Head")
corners = {}
for s in sides:
    for j in sides:
        c = glass + X * 0.135 * s + Z * 0.19 * j + F * 0.017
        corners[s, j] = c
        joint(f"Seal.{s}.{j}", c, c + 0.075 * F, "Mirror")
inside = head + 0.036 * F - 0.062 * Z
joint("Reflection", inside, inside + 0.15 * F, "Root")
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
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


peat = mesh.front = surface(
    "Cinerary wool", (0.104, 0.076, 0.055), 0.041, 0.801, cloth="linen"
)
cloth = surface("Wind-scoured pewter", (0.211, 0.19, 0.157), 0.169, 0.73, cloth="iron")
edge = surface("Selenite nap", (0.457, 0.423, 0.367), 0.21, 0.661)
hem = surface("Thread", (0.109, 0.068, 0.041), 0.137, 0.529)
clay = surface("Ash hide", (0.232, 0.177, 0.138), 0.117, 0.639, cloth="iron")
salt = surface("Salted sinew", (0.402, 0.346, 0.299), 0.189, 0.479)
nail = surface("Moon nail", (0.579, 0.501, 0.392), 0.397, 0.385)
gold = surface("Bronze", (0.422, 0.233, 0.077), 0.719, 0.414)
wire = surface("Gilt wire", (0.748, 0.457, 0.209), 0.709, 0.351)
black = surface("Glass bed", (0.026, 0.021, 0.018), 0.129, 0.798)
tile = surface("Pale clay seals", (0.671, 0.574, 0.434), 0.23, 0.545, cloth="iron")
blue = surface("Quicksilver", (0.031, 0.096, 0.217), 0.414, 0.314, 0.197)
glint = surface("Cloud on indigo", (0.352, 0.621, 0.821), 0.728, 0.362, 0.388)
echo = surface("Afterimage", (0.362, 0.751, 1), 0.261, 0.293, 1.14)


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


# Palms are hollowed on top. The lunate nails face the backs of the five rays.
for s in sides:
    h = arms[s][2]
    palm = group(f"Hand.{s}")

    def handform(t, v):
        dist, width, depth = profile(
            [
                (-0.039, 0.039, 0.031),
                (0.008, 0.049, 0.034),
                (0.056, 0.061, 0.041),
                (0.115, 0.069, 0.031),
                (0.144, 0.062, 0.024),
                (0.156, 0.041, 0.014),
            ],
            t,
        )
        a = tau * v
        return h + V(
            (
                width * cos(a),
                -dist,
                depth * sin(a) - 0.014 * (1 - abs(cos(a))) ** 2 * sin(t * pi),
            )
        )

    grid(19, 23, lambda t, v: (handform(t, v), palm, (v, t)), clay)
    for i in range(5):
        a, k, b = digits[s, i]
        knuckle = group(f"Ray.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        r = [0.021, 0.018, 0.017, 0.016, 0.014][i]
        stud(a, r * 1.08, knuckle, clay, 12)
        stud(k, r * 0.907, tip, clay, 11)
        for start, end, w, scale in [(a, k, knuckle, 1), (k, b, tip, 0.876)]:
            line(
                lambda t: start.lerp(end, t) + 0.0038 * sin(pi * t) * Z,
                lambda t: r * scale * (0.927 + 0.052 * cos(t * tau) - 0.167 * t),
                w,
                clay,
                10,
                10,
            )
            for j in (0.13, 0.207, 0.249):
                arc(
                    [
                        start.lerp(end, j) + X * r * 0.65 + Z * r * 0.65,
                        start.lerp(end, j) + Z * r * 0.919,
                        start.lerp(end, j) - X * r * 0.65 + Z * r * 0.65,
                    ],
                    0.0012,
                    w,
                    hem,
                    5,
                    3,
                )
        oval(b, X * r * 0.733, F * r * 0.73, Z * r * 0.718, clay, tip, 12, 8)
        oval(
            b + Y * 0.005 - Z * r * 0.573,
            X * r * 0.57,
            F * r * 0.731,
            Z * r * 0.283,
            nail,
            tip,
            11,
            6,
        )
        arc(
            [a - 0.013 * Z, h.lerp(a, 0.66) - 0.027 * Z, h - 0.023 * Z],
            0.0024,
            palm,
            salt,
            12,
            5,
        )
        arc(
            [a + 0.017 * Z, h.lerp(a, 0.44) + 0.013 * Z, h + 0.018 * Z],
            0.0018,
            palm,
            hem,
            12,
            5,
        )
    for j in range(4):
        arc(
            [
                h + X * 0.056 + F * (0.042 + 0.019 * j),
                h + F * (0.037 + j * 0.021) + 0.022 * Z,
                h - X * 0.04 + F * (0.055 + 0.018 * j),
            ],
            0.0013,
            palm,
            hem,
            13,
            4,
        )

    # Joint ridges and strand of beads run across the back of either glove.
    for i in (1, 2, 3):
        a, k, b = digits[s, i]
        loop(
            a.lerp(k, 0.28),
            X * 0.019,
            Z * 0.019,
            0.0023,
            group(f"Ray.{s}.{i}"),
            gold,
            12,
            5,
        )
        stud(a.lerp(k, 0.28) - Z * 0.021, 0.004, group(f"Ray.{s}.{i}"), wire)


# Folded, curling flaps carry chipped salt scales at their edges.
def flap(fn, w, m=cloth, n=18, k=11):
    def at(t, v):
        p = fn(t, v)
        return p, w(t) if callable(w) else w, (v * 0.37, t * 0.96)

    grid(n, k, at, m)
    for v in [0, 1]:
        line(lambda t: fn(t, v), lambda t: 0.0039 - 0.0025 * t, w, edge, n, 4)
        for i in range(2, n, 2):
            t = (i + 0.1) / n
            u = fn(t, v)
            d = fn(t + 0.032, v) - u
            a = (fn(t, v) - fn(t, 0.5)).normalized()
            q = w(t) if callable(w) else w
            oval(
                u + 0.002 * a,
                d * 0.48,
                a * 0.009,
                d.cross(a).normalized() * 0.004,
                edge if i % 4 else cloth,
                q,
                5,
                3,
            )


for s in sides:
    a, k, h = legs[s]
    ft = group(f"Foot.{s}")
    # Raised toe, heel block and thick stitched sole.
    out = Q(Z, 0.149 * s)

    def shoe(t, v):
        d, width, height, sole = profile(
            [
                (-0.096, 0, 0, 0.048),
                (-0.064, 0.073, 0.15, 0.003),
                (0.057, 0.076, 0.131, 0.003),
                (0.169, 0.085, 0.08, 0.004),
                (0.247, 0.052, 0.068, 0.022),
                (0.271, 0, 0, 0.057),
            ],
            t,
        )
        z = (0.5 + 0.5 * sin(tau * v)) ** 1.41
        return h + out @ (
            F * d
            + X * width * cos(tau * v)
            + Z * (max(0.00016, sole + z * height - 0.00216) - h.z)
        )

    grid(31, 22, lambda t, v: (shoe(t, v), ft, (t, v)), peat)
    for v in (0.051, 0.45):
        line(lambda t: shoe(t, v), 0.004, ft, gold, 21)
    for j in range(7):
        line(lambda v: shoe(0.36 + 0.049 * j, v * 0.51), 0.006, ft, clay, 14)
    for b, c, name, r0, r1 in [
        (a, k, "Thigh", 0.137, 0.089),
        (k, h, "Shin", 0.092, 0.071),
        (*arms[s][:2], "Arm", 0.146, 0.103),
        (*arms[s][1:], "Forearm", 0.098, 0.061),
    ]:
        w = group(f"{name}.{s}")
        d = (c - b).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)
        line(
            lambda t: b.lerp(c, t),
            lambda t: r0 + (r1 - r0) * t + 0.009 * sin(pi * t),
            w,
            peat,
            11,
            15,
        )
        stud(b, r0 * 1.01, w, peat, 15)
        stud(c, r1 * 1.045, w, peat, 14)
        for j in range(10):
            u = (j + 0.6) * 0.1
            r = r0 + (r1 - r0) * u + 0.008 * sin(pi * u)
            line(
                lambda t: b.lerp(c, u + 0.049 * (t - 0.5))
                + r * (x * cos(tau * t) + y * sin(tau * t)),
                0.012,
                w,
                clay if j % 3 else cloth,
                18,
                6,
            )
            if j in [1, 8]:
                loop(
                    b.lerp(c, u), x * (r + 0.012), y * (r + 0.012), 0.0037, w, gold, 21
                )
    # Skirt panels point away from the leading leg on each side.
    for j in range(8):
        a0 = 0.073 + j * pi / 8
        length = 0.744 + 0.163 * cos(4 * a0) + 0.082 * j / 8

        def skirt(t, v):
            theta = s * (a0 + 0.531 * (v - 0.5) + 0.163 * t + 0.072 * sin(6 * t + j))
            r = (
                0.256
                + 0.249 * t
                + 0.024 * sin(v * tau + 1.97 * t)
                + 0.024 * sin(pi * v)
            )
            return V(
                (
                    r * sin(theta),
                    -0.767 * r * cos(theta) - 0.051 * t,
                    1.118
                    - t * (length - 0.247 * abs(v - 0.51) + 0.013 * sin(v * 27 + j)),
                )
            )

        flap(
            skirt,
            lambda t: mix("Root", f"Hem.{s}", ease(t * 1.7)),
            peat if j % 2 else cloth,
        )
    # Broader tapered vanes below the sash.
    for j in range(4):

        def vane(t, v):
            q = s * (
                0.116
                + 0.468 * j
                + 0.509 * (v - 0.5) * (0.96 - 0.67 * t)
                + 0.077 * sin(5 * t + j)
            )
            r = 0.277 + 0.343 * t + 0.033 * sin(pi * v) + 0.016 * sin(9 * t + j)
            return V(
                (
                    r * sin(q),
                    -0.78 * r * cos(q) - 0.051 * t,
                    1.107
                    - (
                        0.772
                        - 0.124 * sin(q) ** 2
                        + 0.144 * cos(q)
                        - 0.227 * abs(v - 0.5)
                    )
                    * t,
                )
            )

        flap(
            vane,
            lambda t: mix("Root", f"Hem.{s}", ease(t * 1.8)),
            cloth if j % 2 else peat,
            17,
        )
        line(
            lambda t: vane(t, 0.5),
            0.003,
            lambda t: mix("Root", f"Hem.{s}", ease(t * 1.8)),
            gold,
            18,
            4,
        )
    # Tasseled bell sleeves fall from the elbow, well behind the moving palms.
    a, k, h = arms[s]
    for j in range(8):
        angle = j * tau / 8
        length = 0.427 + 0.394 * (0.5 + 0.5 * sin(angle)) + 0.088 * cos(3 * angle)

        def sleeve(t, v):
            theta = angle + 0.854 * (v - 0.5) + 0.42 * t
            r = 0.129 + 0.148 * t + 0.026 * sin(v * pi) + 0.013 * cos(7 * t - 0.94 * j)
            return k + V(
                (
                    s * (r * cos(theta) + 0.104 * t),
                    r * sin(theta) + 0.192 * t,
                    -t * (length - 0.295 * abs(v - 0.47)) + 0.019 * cos(15 * v) * t,
                )
            )

        flap(
            sleeve,
            lambda t: mix(f"Forearm.{s}", f"Train.{s}", ease(t * 3.2)),
            cloth if j % 3 else peat,
            15,
        )
    # Stepped shoulder coverts.
    for j in range(6):

        def shoulder(t, v):
            theta = -1.54 + 0.563 * j + 0.709 * v
            return a + V(
                (
                    s * (0.266 * t + 0.163 * sin(t * 1.78) * cos(theta)),
                    0.253 * sin(theta) * (0.61 + 0.38 * t),
                    0.143
                    - 0.307 * t * t
                    + 0.037 * sin(pi * v)
                    + 0.052 * abs(v - 0.5) * t,
                )
            )

        flap(shoulder, lambda t: mix("Chest", f"Arm.{s}", 0.67 * ease(t)), cloth, 13)


def torso(t, v):
    width, depth, z = profile(
        [
            (0.192, 0.16, 0.901),
            (0.266, 0.204, 1.044),
            (0.227, 0.194, 1.206),
            (0.326, 0.242, 1.531),
            (0.319, 0.212, 1.701),
            (0.133, 0.137, 1.839),
        ],
        t,
    )
    a = tau * v
    r = 0.015 * sin(a * 13 + 3 * t)
    return V(((width + r) * sin(a), -(depth + r) * cos(a), z))


grid(
    27,
    62,
    lambda t, v: (torso(t, v), mix("Root", "Chest", ease((t - 0.23) * 2)), (t, v)),
    peat,
)
# Scalloped rings of the cowl overlap a chain sash.
for j in range(6):

    def shawl(t, v):
        a = tau * v
        r = (
            0.232
            + 0.011 * j
            + 0.029 * t
            + 0.013 * cos(15 * a + t)
            + 0.043 * sin(a) ** 2
        )
        return V(
            (
                r * sin(a),
                -0.92 * r * cos(a),
                1.703
                + j * 0.047
                - 0.156 * t
                - (0.309 - j * 0.025) * max(0, cos(a)) ** 4
                + 0.034 * sin(3 * a + j * 0.49)
                + 0.018 * cos(a * 9) * t,
            )
        )

    flap(shawl, group("Chest"), cloth if j % 2 else peat, 9, 72)
    line(lambda v: shawl(1, v), 0.004, group("Chest"), edge, 87, 4)


def chain(fn, w, count):
    for j in range(count):
        t = (j + 0.5) / count
        d = fn(t + 0.74 / count) - fn(t)
        a = d.normalized().cross(Y)
        if a.length < 0.4:
            a = d.normalized().cross(X)
        b = a.normalized() if j % 2 else d.normalized().cross(a).normalized()
        loop(fn(t), d, b * 0.012, 0.0038, w, gold, 10, 4)


for j in range(3):
    chain(
        lambda t: V(
            (
                0.268 * sin(t * tau),
                -0.227 * cos(t * tau),
                1.213 - 0.044 * j - 0.058 * cos(2 * t * tau + j),
            )
        ),
        group("Root"),
        56,
    )
for s in sides:
    chain(
        lambda t: V((s * (0.122 + 0.223 * t), -0.25 - 0.134 * t, 1.112 - 0.416 * t)),
        group("Root"),
        15,
    )
for j in range(3):
    c = V((0, -0.265 - 0.063 * j, 1.043 - 0.143 * j))
    loop(c, X * 0.042, Z * 0.054, 0.007, group("Root"), gold)
    loop(c, X * 0.027, Z * 0.039, 0.003, group("Root"), wire)
    arc([c + 0.132 * Z + 0.057 * Y, c + 0.082 * Z, c], 0.004, group("Root"), gold)
    stud(c, 0.012, group("Root"), wire)
# Diagonal strips go over the crown, shoulder to opposite shoulder.
hood = group("Head")
oval(head + 0.028 * Y, X * 0.232, Y * 0.237, Z * 0.281, black, hood, 28, 17)
for j in range(12):

    def veil(t, v):
        u = t * pi
        a = 1.513 - (j + 0.5) * 0.164 + 0.26 * (v - 0.5) + 0.21 * sin(2 * u + j * 0.238)
        r = 0.292 + 0.016 * cos(pi * 2 * v) + 0.012 * cos(2 * u * 4 + j)
        return head + V(
            (
                r * cos(u) - 0.031 * cos(a),
                0.022 + r * sin(u) * sin(a) - 0.062 * cos(u) ** 2,
                r * sin(u) * cos(a)
                - 0.246 * abs(cos(u)) ** 4
                + 0.033 * cos(v * 14) * abs(cos(u)) ** 6,
            )
        )

    flap(veil, hood, cloth if j % 3 else peat, 31, 10)
for s in sides:
    for j in range(5):

        def back(t, v):
            a = 0.053 + j * 0.326 + 0.461 * v
            r = 0.188 + 0.173 * t + 0.031 * sin(v * pi)
            return head + V(
                (
                    s * r * sin(a),
                    r * cos(a) + 0.038 + 0.023 * sin(t * 7),
                    0.187 - t * (0.511 + 0.176 * cos(2 * a) - 0.124 * abs(v - 0.4)),
                )
            )

        flap(back, hood, cloth if j % 3 else peat)
# A raised curved glass on a black bed, edged in two courses of bronze beading.
gw = group("Mirror")


def panel(t, v):
    x = t * 2 - 1
    z = 2 * v - 1
    return (
        glass
        + X * 0.135 * x
        + Z * 0.195 * z
        + F
        * (
            0.037 * (1 - x * x) * (1 - z * z)
            + 0.0011 * sin(38 * x + 14 * z) * cos(32 * z - 14 * x)
        )
    )


grid(32, 45, lambda t, v: (panel(t, v), gw, (t, v)), blue, True)
for j in range(19):
    for i in range(12):
        t = (i + 0.47 + 0.27 * (j % 2)) / 12
        v = (j + 0.5) / 19
        if abs(t - 0.369 - 0.52 * (v - 0.5)) < rand(0.039, 0.17):
            oval(panel(t, v), X * 0.009, F * 0.0019, Z * 0.012, glint, gw, 6, 4)
for s in sides:
    for a, b in [(X * 0.14 * s, Z * 0.196), (Z * 0.199 * s, X * 0.139)]:
        for d, r, m in [
            (-0.024, 0.023, black),
            (-0.006, 0.015, gold),
            (0.011, 0.004, wire),
        ]:
            line(lambda t: glass + a + b * (2 * t - 1) + F * d, r, gw, m, 9, 9)
        studs(lambda t: glass + a + b * (2 * t - 1) + F * 0.014, gw, 21, 0.0038, wire)
        line(lambda t: glass + a + b * (2 * t - 1) - Y * 0.003, 0.0032, gw, wire)
for (s, j), c in corners.items():
    w = group(f"Seal.{s}.{j}")
    u = (X * s + Z * j).normalized()
    v = F.cross(u)
    oval(c, u * 0.059, v * 0.048, F * 0.028, tile, w, 14, 8)
    loop(c + F * 0.019, u * 0.044, v * 0.034, 0.004, w, nail, 19)
    for i in (-1, 0, 1):
        line(
            lambda t: c + F * 0.028 + v * 0.008 * i + u * (t - 0.5) * 0.041,
            0.002,
            w,
            hem,
            4,
            4,
        )
    if (s, j) == (1, 1):
        oval(c + u * 0.05, u * 0.096, v * 0.046, F * 0.021, tile, w, 16, 8)
        arc(
            [c + u * 0.029 + F * 0.021, c + u * 0.106 + F * 0.016, c + u * 0.134],
            0.003,
            w,
            nail,
        )
# The glass sends a single, translucent-looking cast of the open hand forward.
rw = group("Reflection")
oval(inside, X * 0.089, F * 0.024, Z * 0.115, glint, rw, 20, 10)
for j in range(5):
    a = inside + X * (0.038 * (j - 2)) + Z * (0.064 if j else -0.021)
    b = a + X * (0.016 * (j - 2)) + Z * [0.067, 0.15, 0.174, 0.164, 0.121][j]
    line(
        lambda t: a.lerp(b, t) + F * (0.011 * sin(pi * t)),
        lambda t: 0.02 - 0.009 * t,
        rw,
        echo,
        10,
        8,
    )
    stud(b, 0.011, rw, echo)
    line(lambda t: a.lerp(inside, t) + F * 0.018, 0.0032, rw, echo, 8, 4)
loop(inside + 0.025 * F, X * 0.061, Z * 0.085, 0.004, rw, echo)
mesh.finish("Mirror wrapped in salt")


def pose(name, t, p, key, beat):
    def pulse(a, b, c, d):
        return beat("Attack", a / 84, b / 84, c / 84, d / 84)

    step = float(name == "Move")
    gather = pulse(2, 21, 25, 41)
    stamp = pulse(23, 43, 43, 67)
    after = pulse(45, 59, 64, 82)
    recoil = beat("Hit", 0.01, 0.218, 0.29, 0.734)
    shake = beat("Hit", 0.269, 0.581, 0.629, 0.97)
    crown = beat("Victory", 0.046, 0.421, 0.589, 0.949)
    fold = beat("Victory", 0.475, 0.708, 0.765, 0.962)
    sink = beat("Yield", 0.034, 0.822)
    bow = beat("Yield", 0.357, 0.957)
    off = V(
        (
            0.019 * sin(p)
            + 0.038 * step * cos(p)
            + 0.059 * gather
            - 0.048 * stamp
            - 0.083 * recoil
            + 0.05 * fold
            - 0.07 * sink,
            0.051 * gather
            - 0.091 * stamp
            + 0.114 * recoil
            - 0.033 * shake
            + 0.026 * crown
            + 0.043 * sink,
            -0.018
            + 0.011 * cos(p)
            - 0.058 * step
            - 0.025 * step * cos(2 * p)
            - 0.053 * gather
            - 0.124 * stamp
            - 0.091 * recoil
            - 0.076 * shake
            - 0.093 * fold
            - 0.374 * sink,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        lift = max(0, sin(phase))
        target = h + step * (0.184 * F * cos(phase) + 0.122 * Z * lift**2)
        top, low, slide = solve(a, k, h, a + off, target, F + 0.49 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Hem.{s}",
            Q(
                X,
                -0.068
                + 0.032 * sin(p)
                + 0.26 * step * cos(phase)
                + 0.132 * stamp
                - 0.143 * gather
                - 0.14 * recoil
                + 0.089 * fold
                - 0.33 * sink,
            )
            @ Q(
                Y,
                -s
                * (
                    0.074
                    + 0.026 * cos(p)
                    + 0.19 * stamp
                    + 0.157 * recoil
                    + 0.104 * crown
                    + 0.57 * sink
                ),
            ),
            Z * (0.365 * sink + 0.036 * step + 0.021 * stamp),
        )
    turn = Q(
        Z,
        0.101
        + 0.079 * sin(p)
        + 0.183 * step * cos(p)
        - 0.332 * gather
        - 0.108 * stamp
        + 0.217 * after
        + 0.469 * recoil
        - 0.114 * shake
        + 0.252 * crown
        - 0.483 * fold
        - 0.277 * sink,
    ) @ Q(
        X,
        0.013
        + 0.029 * cos(p)
        + 0.127 * step
        - 0.16 * gather
        + 0.306 * stamp
        - 0.27 * recoil
        + 0.168 * shake
        - 0.141 * crown
        + 0.31 * fold
        + 0.664 * bow,
    )
    key("Chest", turn)
    nod = Q(
        Z,
        -0.076
        + 0.127 * sin(p - 0.6)
        + 0.21 * gather
        + 0.072 * after
        - 0.211 * recoil
        - 0.13 * crown
        + 0.22 * fold
        + 0.31 * sink,
    ) @ Q(
        X,
        0.039
        + 0.044 * sin(p)
        - 0.106 * step
        + 0.219 * gather
        - 0.301 * stamp
        + 0.184 * recoil
        + 0.323 * shake
        - 0.261 * crown
        + 0.19 * fold
        + 0.408 * bow,
    )
    key("Head", nod)
    face = Q(
        Y,
        0.04 * sin(p)
        + 0.168 * gather
        - 0.077 * stamp
        - 0.168 * recoil
        + 0.188 * fold
        + 0.25 * bow,
    )
    key(
        "Mirror",
        face,
        F
        * (
            0.014
            + 0.009 * cos(p)
            + 0.028 * gather
            + 0.084 * stamp
            + 0.03 * recoil
            + 0.063 * crown
        ),
    )
    for (s, j), c in corners.items():
        open_ = (
            pulse(9 + (s + j) * 3, 26 + (s + j) * 3, 44, 62 + (s + j) * 2)
            + 0.61 * crown
            + 0.31 * shake
        )
        key(
            f"Seal.{s}.{j}",
            Q(Y, 0.056 * cos(p + s) + 0.43 * s * j * open_ + 0.26 * s * bow),
            open_ * (0.036 * s * X + 0.041 * j * Z + 0.028 * F),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        target = V(
            (
                s
                * (
                    0.357
                    + 0.047 * sin(p + s)
                    - 0.144 * gather
                    + 0.29 * stamp
                    - 0.046 * after
                    + 0.156 * recoil
                    - 0.091 * shake
                    + 0.35 * crown
                    - 0.393 * fold
                    + 0.23 * bow
                ),
                -0.54
                + 0.032 * cos(p)
                + 0.193 * step * s * cos(p)
                + 0.057 * gather
                - 0.104 * stamp
                + 0.15 * recoil
                + 0.282 * crown
                - 0.131 * fold
                + 0.143 * sink,
                1.67
                + 0.109 * s
                + 0.053 * sin(p + s)
                - 0.341 * step
                + 0.071 * gather
                - 0.23 * stamp
                + 0.083 * after
                - 0.257 * recoil
                + 0.298 * crown
                - 0.293 * fold
                - 0.39 * bow,
            )
        )
        palm = (
            Q(
                Z,
                s
                * (
                    0.061
                    + 0.102 * sin(p)
                    - 0.461 * gather
                    + 0.496 * stamp
                    + 0.318 * recoil
                    + 0.345 * crown
                    - 0.61 * fold
                    + 0.104 * bow
                ),
            )
            @ Q(
                X,
                -1.212
                + 0.109 * cos(p + s)
                + 0.61 * step
                - 0.151 * gather
                + 0.489 * stamp
                + 0.418 * recoil
                - 0.412 * crown
                + 0.65 * fold
                + 1.836 * bow,
            )
            @ Q(
                Y,
                s
                * (
                    0.296
                    + 0.087 * sin(p)
                    - 0.294 * gather
                    + 0.083 * stamp
                    + 0.316 * recoil
                    + 0.509 * crown
                    + 0.742 * fold
                    + 0.314 * sink
                ),
            )
        )
        v = target - start
        target -= v.normalized() * max(
            0, v.length - (a - k).length - (k - h).length + 0.001
        )
        top, low, slide = solve(a, k, h, start, target, X * 0.89 * s + 0.019 * Y - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", palm, target - h)
        key(
            f"Train.{s}",
            low.inverted()
            @ Q(
                X,
                -0.226
                + 0.079 * sin(p + s)
                - 0.162 * step
                - 0.209 * gather
                + 0.272 * stamp
                - 0.309 * recoil
                - 0.182 * crown
                + 0.349 * fold
                - 0.763 * sink,
            )
            @ Q(
                Y,
                -s
                * (
                    0.159
                    + 0.087 * cos(p)
                    + 0.169 * step
                    + 0.232 * gather
                    + 0.21 * recoil
                    + 0.12 * crown
                    + 0.55 * bow
                ),
            ),
        )
        for i in range(5):
            curl = (
                0.217
                + 0.162 * sin(p + i * 0.74 + s)
                + 0.239 * step
                + 0.678 * gather
                - 0.263 * stamp
                + 0.517 * recoil
                - 0.15 * crown
                + 0.294 * fold
                + 0.679 * bow
            )
            if i == 0:
                curl *= 0.53
            key(
                f"Ray.{s}.{i}",
                Q(
                    Z,
                    s
                    * (i - 2)
                    * (
                        0.048
                        + 0.023 * cos(p)
                        - 0.101 * gather
                        + 0.053 * stamp
                        + 0.048 * crown
                    ),
                )
                @ Q(X, -curl),
            )
            key(f"Tip.{s}.{i}", Q(X, -0.867 * curl))
    # Contract the cast into the backing before either shutter closes.
    flare = pulse(24, 34, 44, 53)
    fly = pulse(30, 43, 43, 53)
    center = chest + turn @ (head - chest + nod @ (inside - head + 0.141 * flare * F))
    target = center.lerp(V((0.012, -2.184, 1.361)), fly)
    key(
        "Reflection",
        (turn @ nod).slerp(Q(), fly) @ Q(Y, 0.115 * (1 - fly)),
        target - inside,
    )


bake(rig, (104, 38, 84, 26, 94, 85), pose)
