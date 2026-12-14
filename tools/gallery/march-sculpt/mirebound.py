"""Mirebound Parishioner. Under the reed bells.
Blender 4.3.2 -- mirebound.py -- mirebound/model.glb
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
rng = random.Random(80311)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Mirebound Parishioner", bpy.data.armatures.new("Dunmire")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.273))
chest = V((0, 0.004, 1.484))
head = V((0, -0.134, 2.184))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.123 * s, 0.041, 1.293))
    k = V((0.117 * s, -0.124 + 0.077 * s, 0.757))
    h = V((0.113 * s, 0.035 + 0.223 * s, 0.148))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.179 * F, f"Shin.{s}")
    a = V((0.193 * s, 0.003, 2.021))
    k = V((0.348 * s, 0.017, 1.652))
    h = V((0.464 * s, -0.216, 1.371))
    if s < 0:
        k = V((-0.372, -0.106, 1.686))
        h = V((-0.481, -0.426, 1.827))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.121 * Z, f"Forearm.{s}")
    joint(
        f"Rib.{s}", V((s * 0.132, 0.072, 1.817)), V((s * 0.188, -0.044, 1.842)), "Chest"
    )
    joint(
        f"Hood.{s}", V((s * 0.128, 0.122, 2.077)), V((s * 0.387, 0.331, 1.393)), "Chest"
    )
    for j in range(6):
        parent = "Root"
        for i in range(2):
            a = V((0.157 * s + 0.081 * i * s, 0.067 + 0.042 * i, 1.326 - 0.434 * i))
            name = f"Veil.{s}.{j}.{i}"
            joint(name, a, a + V((0.101 * s, 0.094, -0.432)), parent)
            parent = name
joint("Halo", head + Y * 0.119 + Z * 0.127, head + Y * 0.119 + Z * 0.289, "Head")
coil = arms[1][-1] - Z * 0.139
joint("Wreath", coil, coil - Z * 0.377, "Hand.1")
fist = arms[-1][-1] + F * 0.134
joint("Vow", fist, fist + F * 0.097, "Hand.-1")
for j in range(3):
    joint(f"Ripple.{j}", fist, fist + Z * 0.072, "Vow")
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
    "Mire ivory", (0.239, 0.203, 0.152), 0.16, 0.628, cloth="iron"
)
damp = surface("Drowned joints", (0.076, 0.068, 0.056), 0.31, 0.54, cloth="iron")
black = surface("Wet hollow", (0.011, 0.014, 0.016), 0.19, 0.477, cloth="iron")
mud = surface("River peat", (0.064, 0.059, 0.041), 0.128, 0.657, cloth="linen")
reed = surface("Split reeds", (0.129, 0.104, 0.044), 0.443, 0.454, cloth="iron")
brass = surface("Thorn gold", (0.314, 0.232, 0.087), 0.719, 0.439, cloth="iron")
gray = surface("Sackcloth", (0.196, 0.178, 0.126), 0.039, 0.74, cloth="linen")
glass = surface("River pearl", (0.251, 0.237, 0.212), 0.463, 0.391, cloth="iron")
wet = surface("Blue rot", (0.043, 0.058, 0.064), 0.173, 0.51, cloth="linen")
fire = surface("Pale ripples", (0.224, 0.377, 0.381), 0.29, 0.375, 0.416)
gold = brass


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


face = group("Head")
hip = group("Root")
body = group("Chest")


# The parishioner has a seamless, concave funeral mask. A slim broken
# channel separates the salt-polished brow from the buried mouth.
def gaussian(x, a, w):
    return exp(-(((x - a) / w) ** 2))


def mask(t, v):
    z, x, y, d = profile(
        [
            (-0.054, 0.001, 0.001, -0.123),
            (-0.031, 0.029, 0.037, -0.093),
            (0.009, 0.071, 0.081, -0.053),
            (0.069, 0.107, 0.113, -0.019),
            (0.136, 0.113, 0.14, 0.002),
            (0.203, 0.092, 0.122, 0.008),
            (0.239, 0.047, 0.059, 0.012),
            (0.249, 0.001, 0.001, 0.008),
        ],
        t,
    )
    a = (v - 0.5) * tau
    q = x * sin(a)
    r = (
        0.012 * gaussian(abs(q), 0.053, 0.017) * gaussian(z, 0.078, 0.049)
        - 0.011 * gaussian(abs(q), 0.048, 0.027) * gaussian(z, 0.121, 0.021)
        + 0.024 * gaussian(q, 0, 0.014) * gaussian(z, 0.059, 0.058)
    )
    return head + V((q, d - y * cos(a) - r * max(0, cos(a)), z))


grid(64, 77, lambda t, v: (mask(t, v), face, (v, t)), glass)
for s in sides:
    for j in range(4):
        line(
            lambda t: mask(
                0.016 + t * (0.56 + 0.063 * j),
                0.5 + s * (0.031 * j + 0.026 * sin(t * pi * 2) + 0.079 * t),
            ),
            lambda t: 0.0029 * sin(pi * t) ** 0.62,
            face,
            damp if j % 2 else brass,
            37,
            5,
        )
    for j in range(17):
        a = rand(0.263, 0.713)
        stud(mask(a, 0.5 + s * rand(0.109, 0.29)), rand(0.0013, 0.0051), face, brass)
line(
    lambda t: mask(0.016 + 0.683 * t, 0.5 + 0.004 * sin(t * 26)),
    lambda t: 0.0031 * sin(pi * t),
    face,
    black,
    41,
)
# Nested woven halos with separate hooks and drooping cords.
w = group("Halo")
c = head + Y * 0.104 + Z * 0.101
for i in range(4):
    r = 0.149 + 0.021 * i

    def halo(t):
        a = tau * t
        return c + V((r * cos(a), 0.004 * sin(16 * a + i) + 0.009 * i, r * sin(a)))

    line(halo, 0.005, w, brass if i % 2 else reed, 109, 6)
    line(lambda t: halo(t) + F * (0.0053 * sin(29 * tau * t)), 0.0022, w, gray, 125, 4)
    for j in range(29):
        p = halo(j / 29)
        arc(
            [p, p + F * 0.014, p + (p - c).normalized() * 0.024 + F * 0.02],
            lambda t: 0.0037 * (1 - 0.97 * t),
            w,
            brass,
            7,
            5,
        )
for s in sides:
    for j in range(3):
        p = c + V((s * (0.153 + 0.023 * j), 0.01, 0))
        arc(
            [p, p + Z * (-0.171), p + V((s * 0.019, 0.035, -0.299 - 0.049 * j))],
            0.0022,
            w,
            reed,
        )
        stud(p + V((s * 0.019, 0.035, -0.299 - 0.049 * j)), 0.006, w, brass)


# Vertebrae and bowed clavicles. Light must pass between the ribs.
def spine(t):
    return path(
        [
            V((0, 0.053, 1.252)),
            V((0, 0.106, 1.593)),
            V((0, 0.149, 1.861)),
            V((0, 0.074, 2.069)),
            head + Z * 0.053,
        ],
        t,
    )


line(spine, 0.034, body, black, 42, 12)
for j in range(22):
    p = spine(j / 22)
    oval(p, X * 0.051, Y * 0.043, Z * 0.031, damp, body, 15, 9)
    stud(p + Y * 0.044, 0.015, body, bone)
for s in sides:
    arc(
        [spine(0.741), arms[s][0], V((0.036 * s, -0.107, 1.97))],
        0.029,
        body,
        damp,
        25,
        9,
    )
    w = group(f"Rib.{s}")
    for j in range(9):
        z = 1.477 + 0.0561 * j
        r = 0.119 + 0.067 * sin(0.131 + j * pi / 10)

        def rib(t):
            a = 0.173 + (pi - 0.334) * t
            return V(
                (
                    s * r * sin(a),
                    0.021 + 0.141 * cos(a),
                    z - 0.062 * sin(a) + 0.021 * cos(a),
                )
            )

        line(rib, lambda t: 0.021 - 0.011 * t, w, bone if j % 3 else damp, 26, 9)
        line(lambda t: rib(t) + Z * 0.012, 0.0029, w, brass, 24, 5)
        stud(rib(1), 0.012, w, reed)
    c = V((0.094 * s, 0, 1.304))
    oval(c, X * 0.096, Y * 0.113, Z * 0.109, damp, hip, 18, 11)
for j in range(6):

    def girdle(t):
        a = t * tau
        return V(
            (
                (0.174 + 0.006 * j) * sin(a),
                -0.183 * cos(a),
                1.409 - 0.029 * j - 0.117 * cos(a) + 0.063 * cos(a + 1.75 * j),
            )
        )

    line(girdle, 0.012, hip, reed if j % 2 else mud, 34, 6)
for s in sides:
    a, k, h = legs[s]
    for p, q, w in ((a, k, group(f"Thigh.{s}")), (k, h, group(f"Shin.{s}"))):
        line(
            lambda t: p.lerp(q, t),
            lambda t: 0.071 - 0.046 * sin(t * pi) ** 0.79 - 0.019 * t,
            w,
            damp,
            27,
            13,
        )
        for j in range(5):
            angle = tau * j / 5
            d = V((cos(angle), sin(angle), 0))
            line(
                lambda t: p.lerp(q, t) + d * (0.054 - 0.031 * sin(t * pi)),
                0.0087,
                w,
                bone,
                18,
            )
        stud(p, 0.071, w, damp, 15)
    w = group(f"Foot.{s}")
    d = (F + 0.257 * s * X).normalized()
    u = Z.cross(d)

    def arch(t, v):
        l, r, z, h0 = profile(
            [
                (-0.064, 0.001, 0.065, 0.001),
                (-0.037, 0.043, 0.085, 0.083),
                (0.021, 0.037, 0.092, 0.091),
                (0.083, 0.034, 0.068, 0.05),
                (0.146, 0.063, 0.045, 0.043),
                (0.18, 0.061, 0.034, 0.031),
                (0.201, 0.004, 0.031, 0.004),
            ],
            t,
        )
        return (
            h
            + d * l
            + u * r * cos(tau * v)
            + Z * (max(0.00029, z + h0 * sin(tau * v)) - 0.148)
        )

    grid(32, 23, lambda t, v: (arch(t, v), w, (v, t)), bone)
    for j in range(5):
        p = h + u * s * (0.024 * j - 0.048) + d * 0.153 - Z * 0.107
        q = p + d * (0.101 - 0.009 * j) - Z * 0.019
        arc(
            [h - Z * 0.04, p, p + d * 0.037, q],
            lambda t: 0.007 + 0.008 * t,
            w,
            bone,
            16,
            8,
        )
        stud(q, 0.016 - 0.001 * j, w, damp, 9)
        oval(q + Z * 0.011, u * 0.01, d * 0.013, Z * 0.004, reed, w, 8, 6)
    a, k, h = arms[s]
    for p, q, w in ((a, k, group(f"Arm.{s}")), (k, h, group(f"Forearm.{s}"))):
        line(
            lambda t: p.lerp(q, t),
            lambda t: 0.061 - 0.038 * sin(t * pi) ** 0.66,
            w,
            damp,
            26,
            11,
        )
        stud(p, 0.067, w, bone, 17)
        u, v = axes(q - p)
        for j in range(8):

            def tendon(t):
                b = tau * j / 8 + t * 0.942
                return p.lerp(q, t) + (u * cos(b) + v * sin(b)) * (
                    0.063 - 0.032 * sin(t * pi)
                )

            line(tendon, lambda t: 0.012 - 0.007 * t, w, bone if j % 3 else gray, 19, 6)
        for j in (0.141, 0.377, 0.811):
            ring(
                p.lerp(q, j), q - p, 0.058 if j != 0.377 else 0.044, w, brass, 0.005, 17
            )
    w = group(f"Hand.{s}")
    if s == 1:
        oval(h - Z * 0.078, X * 0.054, Y * 0.031, Z * 0.103, bone, w, 19, 11)
        for j in range(5):
            p = coil + X * (j - 2) * 0.021
            q = p + V(
                (
                    0.045 * (j - 2),
                    -0.055 - 0.019 * cos(j),
                    -0.189 + 0.021 * (j - 2) ** 2,
                )
            )
            arc(
                [h, p, p.lerp(q, 0.51) + Y * 0.018, q, q + F * 0.042 - Z * 0.038],
                lambda t: 0.014 - 0.007 * t,
                w,
                bone,
                21,
                8,
            )
            stud(p, 0.017, w, damp, 9)
            arc(
                [
                    q + F * 0.042 - Z * 0.038,
                    q + F * 0.059 - Z * 0.047,
                    q + F * 0.088 - Z * 0.072,
                ],
                lambda t: 0.009 * (1 - 0.96 * t),
                w,
                brass,
                8,
            )
    else:
        oval(h + F * 0.056, X * 0.063, Y * 0.087, Z * 0.053, damp, w, 18, 11)
        for j in range(4):
            p = fist + X * (0.029 * j - 0.044)
            arc(
                [
                    h,
                    p + Z * 0.044,
                    p + F * 0.047 + Z * 0.029,
                    p + F * 0.041 - Z * 0.041,
                    p - Z * 0.027,
                ],
                0.016,
                w,
                bone,
                18,
                8,
            )
            stud(p + F * 0.037 + Z * 0.031, 0.017, w, damp, 8)
        arc(
            [h + X * 0.046, fist + X * 0.061 - Z * 0.033, fist - X * 0.033 - Z * 0.053],
            0.022,
            w,
            damp,
        )
    # Six separate strips on each side follow the current in two stages.
    for j in range(6):

        def web(t, v):
            a = (
                0.019
                + 0.511 * j
                + 0.599 * v
                + 0.097 * sin(t * 5 + 0.81 * j)
                + max(0, 0.901 - 0.262 * j) * ease((t - 0.021) / 0.398)
            )
            r = (
                0.189
                + t * (0.073 + 0.301 * sin(0.3 + j * 0.41))
                + 0.041 * sin(9 * t + v + j) * t
            )
            z = 1.419 - t * (
                0.811
                - 0.103 * (j == 3)
                + 0.209 * cos(2 * j)
                + 0.134 * v
                + 0.036 * sin(7 * v)
                + 0.016 * sin(19 * v)
            )
            return V((s * r * sin(a), -r * cos(a) + 0.081 * t * t, z))

        def veil(t):
            name = f"Veil.{s}.{j}"
            if t < 0.172:
                return mix("Root", name + ".0", ease(t / 0.172))
            return mix(name + ".0", name + ".1", ease((t - 0.351) / 0.32))

        grid(
            36,
            15,
            lambda t, v: (web(t, v), veil(t), (v, t)),
            [mud, black, wet, damp][j % 4],
            s < 0,
        )
        for v in (0.016, 0.949):
            line(lambda t: web(t, v), 0.0037, veil, reed if j % 2 else gray, 31, 5)
        for k in range(11):
            a = web(1, k / 11)
            q = a + V((s * 0.021, 0.046, -rand(0.027, 0.105)))
            line(
                lambda t: a.lerp(q, t),
                lambda t: 0.003 * (1 - 0.91 * t),
                veil(1),
                mud,
                9,
                4,
            )
    w = group(f"Hood.{s}")
    for j in range(6):

        def pennon(t, v):
            return V(
                (
                    s
                    * (
                        0.101
                        + 0.027 * j
                        + 0.428 * t * t
                        + 0.032 * sin(t * 13 + j) * t
                        + 0.072 * v
                    ),
                    0.106 + 0.61 * t + 0.123 * cos(t * 6 + j) * t - 0.043 * j,
                    2.14 - 0.032 * j - t * (0.397 + 0.673 * v + 0.069 * j),
                )
            )

        grid(
            31,
            11,
            lambda t, v: (pennon(t, v), w, (t, v)),
            mud if j % 2 else wet,
            s == 1,
        )
        line(lambda t: pennon(t, 0.017), 0.0042, w, reed, 36, 5)
w = group("Wreath")
for j in range(3):

    def spiral(t):
        a = tau * (2.11 * t + 0.13 * j)
        r = 0.276 * sin(t * pi) ** 0.669
        return coil + V(
            (r * sin(a), -0.831 * r * cos(a), -0.613 * t + 0.083 * sin(a) * t)
        )

    line(spiral, lambda t: 0.0079 - 0.0056 * t, w, brass if j else reed, 89, 6)
    for i in range(23):
        a = spiral((i + 0.413) / 23)
        line(
            lambda t: a + V((0.018 * t, -0.011 * t, -0.024 * t)),
            lambda t: 0.0037 * (1 - 0.97 * t),
            w,
            damp,
            6,
            5,
        )
stud(fist + F * 0.058, 0.014, group("Vow"), fire)
for j in range(3):
    w = group(f"Ripple.{j}")
    r = 0.093 + 0.083 * j
    c = fist + F * (0.059 + 0.042 * j)
    loop(c, X * r, Z * r, 0.0042, w, fire, 61, 6)
    for i in range(23):
        a = tau * i / 23
        stud(c + r * (X * cos(a) + Z * sin(a)), 0.0056, w, glass)
mesh.finish("Under the reed bells")


def pose(name, t, p, key, beat):
    def dirge(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    pull = dirge(3, 16, 23, 39)
    hush = dirge(11, 29, 32, 44)
    call = dirge(29, 41, 49, 67)
    wave = dirge(36, 48, 48, 64)
    recoil = dirge(48, 64, 71, 84)
    hit = beat("Hit", 0.023, 0.214, 0.263, 0.588)
    fold = beat("Hit", 0.274, 0.539, 0.683, 0.958)
    listen = beat("Victory", 0.033, 0.237, 0.368, 0.581)
    rise = beat("Victory", 0.274, 0.569, 0.751, 0.957)
    drop = beat("Yield", 0.051, 0.521)
    mourn = beat("Yield", 0.416, 0.919)
    off = V(
        (
            0.031 * sin(p)
            + 0.049 * walk * cos(p)
            - 0.139 * pull
            + 0.072 * hush
            + 0.117 * call
            - 0.088 * recoil
            + 0.179 * hit
            - 0.087 * fold
            - 0.133 * listen
            + 0.091 * rise
            + 0.133 * drop,
            0.017 * cos(p)
            + 0.127 * pull
            - 0.239 * call
            + 0.143 * recoil
            + 0.133 * hit
            - 0.037 * fold
            - 0.074 * listen
            + 0.082 * rise
            + 0.137 * drop,
            -0.059
            + 0.043 * sin(p)
            - 0.064 * walk
            + 0.048 * walk * cos(p * 2)
            - 0.121 * pull
            + 0.024 * hush
            - 0.118 * call
            - 0.056 * recoil
            - 0.117 * hit
            - 0.081 * fold
            - 0.113 * listen
            + 0.036 * rise
            - 0.204 * drop
            - 0.149 * mourn,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.274 * F * cos(phase) + 0.184 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + 0.173 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        for j in range(6):
            for i in range(2):
                q = phase + 0.417 * j - 0.911 * i
                key(
                    f"Veil.{s}.{j}.{i}",
                    Q(
                        Y,
                        -s
                        * (
                            0.118
                            + 0.096 * sin(q)
                            + 0.187 * walk
                            + 0.193 * pull
                            + 0.237 * call
                            - 0.079 * recoil
                            + 0.182 * hit
                            + 0.209 * rise
                            + 0.271 * drop
                        ),
                    )
                    @ Q(
                        X,
                        0.097 * cos(q)
                        + 0.213 * walk
                        - 0.177 * pull
                        + 0.233 * call
                        - 0.126 * recoil
                        - 0.237 * hit
                        + 0.134 * listen
                        + 0.189 * rise
                        + 0.247 * mourn,
                    ),
                    Z
                    * (
                        0.081 * walk
                        + 0.067 * pull
                        + 0.074 * call
                        + 0.082 * hit
                        + 0.061 * listen
                        + 0.122 * drop
                        + 0.086 * mourn
                    ),
                )
    bend = Q(
        Z,
        0.139 * sin(p)
        - 0.166 * walk * cos(p)
        + 0.533 * pull
        - 0.344 * hush
        - 0.393 * call
        + 0.484 * recoil
        + 0.713 * hit
        - 0.388 * fold
        - 0.347 * listen
        + 0.453 * rise
        - 0.476 * mourn,
    ) @ Q(
        X,
        0.067 * cos(p)
        + 0.178 * walk
        + 0.27 * pull
        - 0.273 * hush
        + 0.327 * call
        - 0.211 * recoil
        - 0.369 * hit
        + 0.426 * fold
        + 0.29 * listen
        - 0.241 * rise
        + 0.52 * mourn,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.276 * cos(p)
            - 0.213 * walk
            - 0.784 * pull
            + 0.379 * hush
            + 0.367 * call
            - 0.497 * recoil
            - 0.814 * hit
            + 0.388 * fold
            + 0.672 * listen
            - 0.726 * rise
            + 0.464 * mourn,
        )
        @ Q(
            X,
            -0.117
            + 0.117 * sin(p)
            - 0.137 * walk
            + 0.357 * pull
            - 0.239 * hush
            - 0.211 * call
            + 0.327 * recoil
            + 0.206 * hit
            + 0.327 * listen
            - 0.351 * rise
            + 0.376 * mourn,
        ),
    )
    key(
        "Halo",
        Q(
            Y,
            0.281 * sin(p)
            + 0.174 * walk
            + 0.667 * pull
            - 0.563 * hush
            - 1.843 * call
            - 0.389 * recoil
            - 0.891 * hit
            + 0.557 * listen
            + 1.206 * rise
            + 0.554 * drop,
        ),
    )
    for s in sides:
        key(
            f"Rib.{s}",
            Q(
                Z,
                s
                * (
                    0.042 * cos(p)
                    + 0.053 * walk
                    - 0.039 * pull
                    + 0.119 * call
                    + 0.046 * recoil
                    + 0.101 * hit
                    - 0.061 * listen
                    + 0.113 * rise
                    - 0.061 * drop
                ),
            ),
        )
        key(
            f"Hood.{s}",
            bend.inverted().slerp(Q(), 0.529)
            @ Q(
                Y,
                -s
                * (
                    0.116 * sin(p + s)
                    + 0.161 * walk
                    + 0.21 * pull
                    + 0.253 * call
                    - 0.172 * recoil
                    + 0.318 * hit
                    + 0.21 * rise
                    + 0.313 * drop
                ),
            )
            @ Q(
                X,
                0.107 * cos(p + s)
                + 0.262 * walk
                - 0.134 * pull
                + 0.379 * call
                - 0.163 * recoil
                + 0.201 * hit
                + 0.14 * listen
                - 0.19 * mourn,
            ),
        )
    a, k, h = arms[-1]
    start = chest + bend @ (a - chest)
    goal = h + V(
        (
            0.079 * sin(p)
            - 0.103 * walk
            + 0.216 * pull
            - 0.217 * hush
            + 0.367 * call
            - 0.21 * recoil
            - 0.193 * hit
            + 0.337 * listen
            - 0.157 * rise
            - 0.134 * drop,
            0.036 * cos(p)
            + 0.139 * walk * cos(p)
            + 0.088 * pull
            - 0.117 * hush
            - 0.302 * call
            + 0.092 * recoil
            + 0.307 * hit
            + 0.091 * listen
            + 0.079 * rise
            + 0.106 * mourn,
            0.061 * sin(p)
            + 0.063 * walk
            - 0.397 * pull
            + 0.261 * hush
            - 0.167 * call
            - 0.399 * recoil
            + 0.163 * hit
            - 0.323 * fold
            + 0.188 * listen
            + 0.746 * rise
            - 0.456 * drop,
        )
    )
    v = goal - start
    goal -= v.normalized() * max(0, v.length - (a - k).length - (h - k).length + 0.002)
    hi, lo, slide = solve(a, k, h, start, goal, -X * 0.661 + Y * 0.114 - Z)
    key("Arm.-1", bend.inverted() @ hi)
    key("Forearm.-1", hi.inverted() @ lo)
    hand = Q(
        Z,
        0.124 * sin(p)
        + 0.186 * walk
        + 0.563 * pull
        - 0.347 * hush
        + 0.117 * call
        - 0.248 * recoil
        - 0.217 * hit
        + 0.627 * listen
        - 0.397 * rise
        + 0.293 * mourn,
    ) @ Q(
        X,
        0.098 * cos(p)
        + 0.14 * walk
        + 0.491 * pull
        - 0.314 * hush
        + 0.179 * call
        + 0.289 * recoil
        - 0.63 * hit
        - 0.526 * listen
        - 0.971 * rise
        + 0.714 * mourn,
    )
    key("Hand.-1", lo.inverted() @ hand)
    origin = goal + off + hand @ (fist - h)
    target = V((0, -2.327, 1.613))
    key(
        "Vow",
        hand.inverted().slerp(Q(), 1 - wave),
        hand.inverted() @ ((target - origin) * wave),
    )
    for j in range(3):
        key(
            f"Ripple.{j}",
            Q(
                Y,
                0.243 * sin(p + j)
                + 0.356 * walk
                + 0.173 * pull
                + 0.386 * hush
                + 1.346 * call
                - 0.733 * recoil
                + 0.523 * hit
                - 0.623 * listen
                + 0.538 * rise
                + 0.337 * drop,
            ),
            F * ((1 - j) * 0.042 * wave),
        )
    upper = Q(
        Y,
        -0.143
        + 0.118 * cos(p)
        - 0.138 * walk
        - 0.619 * pull
        - 0.251 * hush
        - 0.799 * call
        - 0.132 * recoil
        - 0.481 * hit
        - 0.673 * listen
        - 1.22 * rise
        - 0.643 * drop,
    ) @ Q(
        X,
        0.141 * sin(p)
        + 0.318 * walk * cos(p)
        - 0.413 * pull
        + 0.207 * hush
        + 0.341 * call
        - 0.479 * recoil
        + 0.213 * hit
        - 0.376 * fold
        - 0.616 * listen
        - 0.526 * rise
        - 0.313 * mourn,
    )
    lo = Q(
        Z,
        -0.233 * sin(p)
        - 0.724 * pull
        + 0.417 * hush
        + 0.334 * call
        - 0.547 * recoil
        + 0.348 * hit
        - 0.743 * listen
        + 0.539 * rise
        - 0.304 * mourn,
    )
    wrist = Q(
        Y,
        0.213 * cos(p)
        + 0.179 * walk
        + 0.441 * pull
        - 0.681 * call
        + 0.381 * recoil
        - 0.721 * hit
        + 0.659 * listen
        - 0.534 * rise
        + 0.256 * drop,
    )
    key("Arm.1", upper)
    key("Forearm.1", lo)
    key("Hand.1", wrist)
    key(
        "Wreath",
        (bend @ upper @ lo @ wrist).inverted()
        @ Q(
            Z,
            0.566 * sin(p)
            + 0.497 * walk
            + 0.776 * pull
            - 1.613 * call
            + 0.77 * recoil
            - 0.87 * hit
            + 0.376 * listen
            + 1.17 * rise
            + 0.641 * drop,
        ),
    )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
