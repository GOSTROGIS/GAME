"""Direction Eater. The lost meridian in Salt Waste Frontier.
Blender 4.3.2 -- directioneater.py -- direction_eater/model.glb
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
rng = random.Random(771013)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Direction Eater", bpy.data.armatures.new("Dead reckoning")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0.038, 1.263))
chest = V((0, 0.025, 1.481))
mouth = V((0, -0.057, 1.693))
head = V((-0.057, -0.167, 2.264))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, mouth, "Root")
joint("Head", head, head + Z * 0.149, "Chest")
arms = {}
legs = {}
for s in (-1, 1):
    a = V((s * 0.218, 0.056, 1.308))
    k = V((s * 0.297, -0.326 - s * 0.116, 0.792))
    h = V((s * 0.328, 0.08 - s * 0.119, 0.318))
    p = V((s * 0.342, -0.059 - s * 0.119, 0.073))
    legs[s] = (a, k, h, p)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Hock.{s}", h, p, f"Shin.{s}")
    joint(f"Foot.{s}", p, p + F * 0.209, f"Hock.{s}")
    a = V((0.382 * s, -0.008, 1.958))
    k = V((0.631 * s, 0.067, 1.393))
    h = V((0.691 * s, -0.198, 0.839))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.104 * Z, f"Forearm.{s}")
    joint(f"Blade.{s}", a, a + Y * 0.173, "Chest")
    for i in range(3):
        c = h + V((s * (i - 1) * 0.061, -0.021, -0.119))
        joint(f"Digit.{s}.{i}", c, c - Z * 0.197, f"Hand.{s}")


def spoke(a):
    return V((sin(a), 0, cos(a)))


for i in range(24):
    u = spoke(i * tau / 24)
    c = mouth + 0.328 * u + F * 0.124
    joint(f"Jaw.{i}", c, c - 0.124 * u, "Chest")
start = mouth + V((0.143, 0.064, -0.212))
joint("Compass", start, start - 0.126 * X, "Chest")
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


salt = mesh.front = surface(
    "Salt scales", (0.423, 0.394, 0.348), 0.176, 0.634, cloth="iron"
)
skin = surface("Leached hide", (0.231, 0.194, 0.166), 0.148, 0.609, cloth="iron")
flake = surface("Ash crust", (0.572, 0.544, 0.491), 0.278, 0.531, cloth="iron")
chert = surface("Salt shale", (0.296, 0.274, 0.253), 0.331, 0.502, cloth="linen")
black = surface("Salt cavity", (0.036, 0.025, 0.017), 0.118, 0.683)
tooth = surface("Eroded dentine", (0.474, 0.426, 0.361), 0.372, 0.456, cloth="iron")
brine = surface("Brine drops", (0.539, 0.631, 0.679), 0.34, 0.193, 0.114)
iron = surface("Lodestone", (0.193, 0.137, 0.079), 0.604, 0.312)
gold = surface("Pyrite", (0.557, 0.346, 0.162), 0.709, 0.346)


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


def drip(c, l, w):
    line(
        lambda t: c - Z * (l * t),
        lambda t: 0.0013 + 0.003 * (1 - t) ** 4,
        w,
        brine,
        6,
        4,
    )
    oval(c - Z * l, X * 0.003, Y * 0.003, Z * 0.006, brine, w, 6, 4)


# Small broken shelves project from the skin at varying angles.
def chip(p, d, n, w, r, m=salt):
    x = n.cross(d).normalized()

    def shell(t, v):
        f = 2 * v - 1
        return p + r * (
            d * t
            + n * (0.22 * t + 0.14 * sin(t * pi) * (1 - f * f))
            + x * 0.42 * f * (0.551 + 0.326 * sin(pi * t) - 0.502 * t * t)
            + d * (0.138 * cos(12 * v) * t * t)
        )

    grid(4, 5, lambda t, v: (shell(t, v), w, (t, v)), m)
    line(
        lambda t: shell(t, 0.498), lambda t: r * 0.042 * (1 - 0.851 * t), w, flake, 5, 3
    )


def limb(a, b, r0, r1, w, count, rough=True):
    d = (b - a).normalized()
    x, y = axes(d)

    def point(t, v):
        u = x * cos(v) + y * sin(v)
        r = (
            r0 * (1 - t)
            + r1 * t
            + 0.011 * sin(pi * t) ** 2
            + 0.003 * sin(13 * v + 8 * t)
        )
        return a.lerp(b, t) + u * r

    grid(21, 23, lambda t, v: (point(t, v * tau), w, (t, v)), skin)
    for j in range(9):
        v = tau * j / 9
        line(
            lambda t: point(t, v + 0.263 * t),
            lambda t: 0.004 + 0.002 * sin(pi * t),
            w,
            salt if j % 3 else chert,
            17,
            5,
        )
    for j in range(count):
        v = rand(0, tau)
        t = rand(0.016, 0.885 if rough else 0.581)
        u = x * cos(v) + y * sin(v)
        chip(
            point(t, v) - u * 0.004,
            d,
            u,
            w,
            rand(0.043, 0.118),
            flake if j % 5 == 0 else salt,
        )
        if rough and j % 16 == 0:
            drip(point(t, v), rand(0.039, 0.126), w)


for s, (a, k, h, p) in legs.items():
    for name, b, c, r0, r1, count in (
        ("Thigh", a, k, 0.092, 0.058, 51),
        ("Shin", k, h, 0.062, 0.043, 33),
        ("Hock", h, p, 0.044, 0.032, 18),
    ):
        w = group(f"{name}.{s}")
        limb(b, c, r0, r1, w, count, name != "Hock")
        oval(b, X * r0 * 1.04, Y * r0 * 1.16, Z * r0, skin, w, 15, 10)
        for j in range(13):
            u = V((cos(tau * j / 13), sin(tau * j / 13), 0))
            chip(b + u * r0 * 0.933, -Z, u, w, 0.059)
    foot = group(f"Foot.{s}")
    oval(p - Z * 0.019, X * 0.052, Y * 0.074, Z * 0.05383, skin, foot, 17, 10)
    for i in (-1, 0, 1):
        c = p + X * 0.038 * i
        d = V((0.034 * i + 0.027 * s, -0.223 + 0.051 * abs(i), -0.071))

        def toe(t, v):
            u = X * cos(tau * v) + Z * sin(tau * v)
            q = c + d * t + u * 0.024 * (1 - t * t) + Z * 0.006 * sin(pi * t)
            q.z = max(0.00014, q.z)
            return q

        grid(16, 11, lambda t, v: (toe(t, v), foot, (v, t)), tooth)
        line(lambda t: toe(t, 0.25), lambda t: 0.003 * (1 - t), foot, chert, 9, 5)
    a, k, h = arms[s]
    for name, b, c, r0, r1, count in (
        ("Arm", a, k, 0.098, 0.061, 55),
        ("Forearm", k, h, 0.074, 0.043, 49),
    ):
        w = group(f"{name}.{s}")
        limb(b, c, r0, r1, w, count)
        oval(b, X * r0, Y * r0, Z * r0, skin, w)
        for j in range(11):
            u = V((cos(tau * j / 11), sin(tau * j / 11), 0))
            chip(b + u * r0 * 0.921, -Z, u, w, 0.071)
    palm = group(f"Hand.{s}")
    oval(h - Z * 0.068, X * 0.09, Y * 0.047, Z * 0.116, skin, palm, 17, 12)
    for i in range(3):
        c = h + V((s * (i - 1) * 0.061, -0.021, -0.119))
        w = group(f"Digit.{s}.{i}")
        a0 = c + V((s * (i - 1) * 0.021, -0.041, -0.116))
        arc(
            [
                c + F * 0.018,
                h + V((s * (i - 1) * 0.063, -0.039, -0.051)),
                h + F * 0.041 + Z * 0.038,
            ],
            0.0072,
            palm,
            salt,
            12,
        )
        chip(c + F * 0.021 + Z * 0.093, -Z, F, palm, 0.081)
        b = a0 + V((-s * (i - 1) * 0.024, -0.066, -0.105 + 0.034 * abs(i - 1)))
        limb(c, a0, 0.026, 0.021, w, 5, False)
        line(
            lambda t: a0.lerp(b, t) - Y * 0.013 * sin(pi * t),
            lambda t: 0.022 * (1 - 0.987 * t),
            w,
            tooth,
            12,
            10,
        )
        arc(
            [c, h + X * ((i - 1) * s * 0.041) - Z * 0.043 + Y * 0.036, h],
            0.008,
            palm,
            salt,
        )
    # Paired shoulder blades overhang the back.
    w = group(f"Blade.{s}")
    for j in range(6):

        def scap(t, v):
            return a + V(
                (
                    s * (-0.231 + 0.339 * t + 0.081 * v + 0.063 * j * 0.31),
                    0.083 + 0.119 * sin(t * pi) + 0.072 * sin(v * pi) + 0.027 * j,
                    0.24 - 0.38 * t * t - 0.069 * j + 0.049 * sin(v * pi),
                )
            )

        grid(13, 11, lambda t, v: (scap(t, v), w, (v, t)), salt if j % 2 else skin)
        line(lambda t: scap(t, 0.514), 0.006, w, flake, 14)
        for i in range(7):
            t = rand(0.058, 0.901)
            chip(scap(t, rand(0.23, 0.834)), V((0.56 * s, 0.082, -0.711)), Y, w, 0.107)
# An oval throat is open through the entire body. The winding flanks sweep
# rearward beneath separated shoulder blades instead of ending at a flat rim.
cw = group("Chest")


def torso(t, v):
    a = t * tau
    r, z = profile(
        [
            (0.326, -0.213),
            (0.289, -0.138),
            (0.281, -0.041),
            (0.327, 0.141),
            (0.362, 0.197),
            (0.424, 0.147),
            (0.465, 0.014),
            (0.431, -0.171),
            (0.371, -0.246),
            (0.326, -0.213),
        ],
        v,
    )
    u = spoke(a)
    return (
        mouth
        + u * (r + 0.007 * sin(29 * a + v))
        + Y * (z + 0.069 * cos(a) + 0.052 * cos(2 * a) + 0.023 * sin(a * 4))
        + Z * 0.037 * cos(a)
    )


for i, m in enumerate([black, skin, skin, salt]):
    grid(87, 12, lambda t, v: (torso(t, (i + v) / 4), cw, (t, v)), m)
for v in (0.011, 0.062, 0.246, 0.432, 0.594, 0.951):
    line(lambda t: torso(t, v), 0.009, cw, chert, 93)
for j in range(217):
    t = rand(0.001, 0.999)
    v = rand(0.436, 0.992)
    p = torso(t, v)
    n = spoke(t * tau) * sin((v - 0.432) * pi * 1.79) + Y * cos((v - 0.432) * pi * 1.79)
    chip(
        p,
        (-Z + spoke(t * tau) * 0.27 + X * 0.18 * sin(j)).normalized(),
        n,
        cw,
        rand(0.043, 0.136),
        flake if j % 3 == 0 else salt,
    )
    if j % 14 == 0:
        drip(p, rand(0.053, 0.18), cw)
# Twenty-four distinct recessed wedges make an independently folding iris.
for i in range(24):
    a = i * tau / 24
    u = spoke(a)
    v = spoke(a + pi / 2)
    w = group(f"Jaw.{i}")
    anchor = mouth + u * 0.328 + 0.124 * F
    base = torso(i / 24, 0.067) + u * 0.029
    tip = (
        anchor
        - u * (0.147 + 0.024 * sin(i * 13.56))
        + v * 0.014
        + Y * (0.009 + 0.039 * cos(i * 7))
    )

    def crown(t, q):
        a = q * tau
        width = 0.039 * (1 - t**1.54) + 0.004
        return (
            base.lerp(tip, t)
            + v * (width * cos(a))
            + Y * (0.071 * (1 - 0.92 * t) * sin(a) - 0.023 * sin(pi * t))
            + 0.0035 * sin(12 * a + 8 * t) * u
        )

    grid(17, 14, lambda t, v: (crown(t, v), w, (v, t)), tooth)
    for q in (0.092, 0.268, 0.507, 0.618, 0.733):
        line(lambda t: crown(t, q), lambda t: 0.0033 * (1 - 0.93 * t), w, chert, 13, 4)
    if i % 5 == 0:
        drip(crown(0.472, 0.701), 0.068, w)
# The ancient north mark hovers on a pale, twisted tongue.
cw2 = group("Compass")
d = V((-0.559, -0.343, 0.753)).normalized()
u, v = axes(d)
line(
    lambda t: start + d * 0.251 * t + u * 0.026 * sin(t * pi),
    lambda t: 0.016 + 0.013 * sin(pi * t),
    cw2,
    chert,
    16,
    9,
)
for i in range(4):
    q = tau * i / 4
    line(
        lambda t: start
        + d * 0.251 * t
        + u * 0.026 * sin(t * pi)
        + (u * cos(q + 4 * t) + v * sin(q + 4 * t)) * 0.024,
        0.004,
        cw2,
        iron,
    )
c = start + d * 0.229
oval(c, u * 0.049, v * 0.049, d * 0.061, iron, cw2, 8, 5)
line(lambda t: c + 0.124 * d * t, lambda t: 0.043 * (1 - 0.984 * t), cw2, tooth, 11, 7)
for j in (-1, 1):
    arc(
        [c + d * 0.09, c + 0.026 * d + u * 0.047 * j, c - 0.048 * d + u * 0.058 * j],
        lambda t: 0.01 * (1 - 0.691 * t),
        cw2,
        gold,
        7,
        5,
    )
# Long round cranium. Salt sweat trickles from an almost seamless face.
w = group("Head")
line(
    lambda t: mouth.lerp(head, 0.607 + 0.394 * t) + Y * 0.086 * sin(t * pi),
    lambda t: 0.126 - 0.052 * sin(t * pi),
    lambda t: mix("Chest", "Head", ease(t)),
    skin,
    23,
    15,
)


def skull(t, v):
    a = tau * v
    r = sin(pi * t) ** 0.518
    n = V((0.172 * r * cos(a), 0.191 * r * sin(a), 0.224 * (2 * t - 1)))
    n += V((0.003, 0.003, 0.003)) * sin(41 * a + 2 * t) * sin(pi * t)
    return head + Q(X, -0.491) @ n


grid(43, 51, lambda t, v: (skull(t, v), w, (v, t)), salt)
for i in range(84):
    t = rand(0.072, 0.95)
    a = rand(-0.118, 0.613)
    c = skull(t, a)
    chip(
        c, -Z, (c - head).normalized(), w, rand(0.017, 0.067), flake if i % 3 else chert
    )
for i in range(17):
    t = rand(0.061, 0.726)
    v = rand(0.606, 0.92)
    p = skull(t, v)
    arc([p, skull(t + 0.049, v + 0.012), skull(t + 0.074, v - 0.014)], 0.0017, w, flake)
    if i % 3 == 0:
        drip(p, rand(0.056, 0.181), w)
for j in range(3):
    drip(skull(0.076 + j * 0.019, 0.671 + j * 0.066), 0.182 - 0.013 * j, w)
mesh.finish("The lost meridian")


def pose(name, t, p, key, beat):
    def tide(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    step = float(name == "Move")
    pull = tide(3, 21, 27, 41)
    split = tide(13, 32, 49, 67)
    expel = tide(31, 44, 44, 58)
    recoil = tide(47, 61, 67, 83)
    spasm = beat("Hit", 0.031, 0.234, 0.309, 0.674)
    brace = beat("Hit", 0.241, 0.603, 0.72, 0.939)
    lift = beat("Victory", 0.036, 0.392, 0.612, 0.842)
    twist = beat("Victory", 0.373, 0.675, 0.818, 0.973)
    sag = beat("Yield", 0.031, 0.603)
    fold = beat("Yield", 0.371, 0.968)
    off = V(
        (
            0.019 * sin(p)
            + 0.081 * step * cos(p)
            - 0.063 * pull
            + 0.087 * recoil
            - 0.087 * spasm
            + 0.109 * twist
            - 0.106 * sag,
            0.021 * cos(p)
            + 0.126 * pull
            - 0.296 * expel
            + 0.071 * recoil
            + 0.108 * spasm
            - 0.128 * brace
            + 0.048 * lift
            + 0.082 * sag,
            -0.061
            - 0.031 * sin(p)
            - 0.121 * step
            - 0.069 * step * cos(2 * p)
            - 0.101 * pull
            - 0.211 * expel
            - 0.126 * recoil
            - 0.091 * spasm
            - 0.161 * brace
            + 0.016 * lift
            - 0.132 * twist
            - 0.267 * sag
            - 0.241 * fold,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h, f) in legs.items():
        phase = p + pi * (s < 0)
        walk = max(0, sin(phase))
        heel = Q(
            X,
            0.071 * sin(p + s)
            + 0.131 * walk * step
            + 0.194 * pull
            - 0.119 * expel
            + 0.284 * spasm
            + 0.136 * twist
            - 0.313 * sag,
        )
        toes = f + step * (0.247 * F * cos(phase) + 0.168 * Z * walk**2)
        target = toes + heel @ (h - f)
        top, low, slide = solve(a, k, h, a + off, target, F + 0.359 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Hock.{s}", low.inverted() @ heel)
        key(f"Foot.{s}", heel.inverted() @ Q(X, 0.269 * walk**3 * step))
    turn = (
        Q(
            Z,
            0.084
            + 0.113 * sin(p)
            + 0.164 * step * cos(p)
            - 0.574 * pull
            - 0.069 * expel
            + 0.313 * recoil
            + 0.481 * spasm
            - 0.391 * brace
            + 0.386 * lift
            - 0.669 * twist
            + 0.574 * sag,
        )
        @ Q(
            X,
            0.081
            + 0.038 * cos(p)
            + 0.139 * step
            - 0.248 * pull
            + 0.305 * expel
            - 0.096 * recoil
            - 0.383 * spasm
            + 0.283 * brace
            - 0.232 * lift
            + 0.438 * twist
            + 0.797 * fold,
        )
        @ Q(
            Y,
            -0.048
            + 0.081 * sin(p)
            + 0.237 * pull
            - 0.237 * spasm
            + 0.386 * twist
            - 0.553 * fold,
        )
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.169
            + 0.124 * sin(p)
            + 0.34 * pull
            + 0.214 * expel
            - 0.59 * recoil
            - 0.311 * spasm
            + 0.412 * lift
            - 0.17 * sag,
        )
        @ Q(
            X,
            0.077
            + 0.089 * cos(p)
            - 0.067 * step
            + 0.469 * pull
            - 0.354 * expel
            + 0.427 * recoil
            + 0.381 * spasm
            - 0.419 * lift
            + 0.551 * twist
            + 0.248 * fold,
        ),
    )
    for s in (-1, 1):
        up = Q(
            Y,
            -s
            * (
                0.109 * sin(p + s)
                + 0.086 * step
                + 0.512 * pull
                + 0.231 * split
                + 0.413 * expel
                - 0.091 * recoil
                + 0.47 * spasm
                + 0.903 * lift
                - 0.041 * twist
                + 0.181 * sag
            ),
        ) @ Q(
            X,
            -0.014
            + 0.075 * sin(p + s)
            + s * 0.417 * step * cos(p)
            + 0.157 * pull
            - 0.573 * expel
            - 0.319 * recoil
            + 0.286 * spasm
            - 0.291 * lift
            - 0.478 * twist
            - 0.618 * fold,
        )
        # The collapsing torso turns over outstretched hands.
        a, k, h = arms[s]
        kneel = beat("Yield", 0.188, 0.732)
        hold = (k - a).rotation_difference(V((s * 0.579, -0.632, -0.514)))
        up = up.slerp(turn.inverted() @ hold, kneel)
        key(f"Arm.{s}", up)
        key(
            f"Blade.{s}",
            up.slerp(Q(), 0.526)
            @ Q(X, 0.113 * sin(p + s) + 0.281 * split + 0.33 * lift - 0.304 * sag),
        )
        low = Q(
            X,
            0.103 * cos(p + s)
            - 0.326 * step
            - 0.341 * pull
            - 0.396 * expel
            + 0.119 * recoil
            + 0.19 * spasm
            - 0.624 * lift
            - 0.624 * twist
            - 0.493 * fold,
        ) @ Q(
            Y,
            s
            * (
                0.087 * sin(p + s)
                + 0.142 * step
                - 0.144 * split
                + 0.341 * spasm
                + 0.393 * twist
                - 0.521 * fold
            ),
        )
        brace_low = (h - k).rotation_difference(V((s * 0.113, -0.969, -0.124)))
        low = low.slerp((turn @ up).inverted() @ brace_low, kneel)
        key(f"Forearm.{s}", low)
        hand = Q(
            X,
            -0.073
            + 0.107 * sin(p + s)
            - 0.417 * pull
            + 0.358 * expel
            - 0.238 * spasm
            - 0.319 * lift
            + 0.366 * sag,
        )
        key(f"Hand.{s}", hand.slerp((turn @ up @ low).inverted() @ Q(X, -1.457), kneel))
        for i in range(3):
            key(
                f"Digit.{s}.{i}",
                Q(
                    X,
                    0.113
                    + 0.183 * sin(p + s + i)
                    + 0.364 * pull
                    - 0.391 * expel
                    + 0.381 * spasm
                    - 0.281 * lift
                    + 0.407 * fold,
                )
                @ Q(
                    Y,
                    s * (1 - i) * (0.113 + 0.201 * split + 0.136 * lift - 0.173 * fold),
                ),
            )
    for i in range(24):
        a = tau * i / 24
        u = spoke(a)
        axis = spoke(a + pi / 2)
        pulse = (
            0.138
            + 0.107 * sin(p * 2 + 0.783 * i)
            + 0.083 * step
            + 0.697 * split
            - 0.154 * expel
            + 0.313 * spasm
            - 0.129 * brace
            + 0.534 * lift
            + 0.349 * twist
            - 0.128 * fold
        )
        key(f"Jaw.{i}", Q(axis, -pulse) @ Q(Z, 0.031 * sin(p + i)), u * 0.017 * pulse)
    q = Q(
        Z,
        0.144 * sin(p)
        - 0.307 * pull
        + 0.263 * recoil
        - 0.131 * spasm
        + 0.631 * lift
        + 0.351 * fold,
    ) @ Q(
        Y, 0.097 * cos(p) + 0.141 * step - 0.196 * pull - 0.216 * spasm + 0.374 * twist
    )
    point = chest + turn @ (start - chest)
    target = point.lerp(V((0.007, -1.82, 1.656)), expel)
    key(
        "Compass",
        q.slerp(turn.inverted() @ d.rotation_difference(F), expel),
        turn.inverted() @ (target - point),
    )


bake(rig, (109, 38, 88, 26, 99, 89), pose)
