"""Root Fingerling. The orchard under Graven March.
Blender 4.3.2 -- rootfingerling.py -- root_fingerling/model.glb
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
rng = random.Random(310058)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Root Fingerling", bpy.data.armatures.new("Pallid root")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
seed = V((0, 0.036, 0.402))
chest = V((0, 0.051, 1.234))
head = V((0.074, 0.043, 1.496))
b = bones.new("Root")
b.head = seed
b.tail = seed + Z * 0.187
joint("Chest", chest, head, "Root")
joint("Head", head, head + V((0.224, 0.063, 0.256)), "Chest")
joint("Pod", seed, seed + Z * 0.237, "Root")
angles = (-1.914, -0.734, -0.079, 0.674, 1.948)
fingers = []
for i in range(5):
    t = angles[i]
    u = V((sin(t), -cos(t), 0))
    a = chest + u * 0.147 + Z * (0.045 * cos(t))
    k = seed + u * 0.322 + Z * (0.638 + 0.079 * sin(t))
    h = seed + u * (0.427 + 0.047 * cos(t)) + Z * (0.304 + 0.037 * sin(t))
    tip = seed + u * (0.523 + 0.038 * abs(i - 2)) + Z * (-0.157 + 0.068 * abs(i - 2))
    fingers.append([a, k, h, tip])
    joint(f"Finger.{i}", a, k, "Chest")
    joint(f"Middle.{i}", k, h, f"Finger.{i}")
    joint(f"End.{i}", h, tip, f"Middle.{i}")
    joint(f"Rootlet.{i}", tip, tip - 0.138 * Z, f"End.{i}")
    a = (i - 2) * 1.141 - 0.218
    u = V((sin(a), -cos(a), 0))
    joint(f"Scale.{i}", seed + u * 0.18, seed + u * 0.19 + Z * 0.205, "Pod")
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


pallid = mesh.front = surface(
    "Pallid bark", (0.443, 0.367, 0.264), 0.115, 0.623, cloth="iron"
)
oak = surface("Oak scales", (0.165, 0.083, 0.034), 0.134, 0.614, cloth="iron")
rind = surface("Root rind", (0.237, 0.157, 0.091), 0.13, 0.709, cloth="linen")
moss = surface("Bitter moss", (0.145, 0.133, 0.039), 0.085, 0.746, cloth="iron")
amber = surface("Amber sap", (0.757, 0.318, 0.046), 0.232, 0.231, 0.622)
wood = surface("Heartwood", (0.067, 0.031, 0.009), 0.041, 0.876)
cap = surface("Field mushrooms", (0.613, 0.493, 0.311), 0.134, 0.657)
ivory = surface("White grain", (0.642, 0.579, 0.438), 0.179, 0.561)
gold = surface("Sprout", (0.396, 0.278, 0.064), 0.257, 0.57)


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


def rootlet(p, d, w, m, r=0.004):
    # Fine side roots make a narrow, irregular fork in their final third.
    u, v = axes(d)
    x = rand(-1.77, 2.039)

    def branch(t):
        return (
            p
            + d * t
            + (d.length * 0.041)
            * (u * sin(t * 12 + x) + v * cos(t * 9 + x))
            * sin(pi * t)
        )

    line(branch, lambda t: r * (1 - 0.921 * t), w, m, 9, 4)
    for i in (1, -1):
        c = branch(rand(0.428, 0.77))
        arc(
            [
                c,
                c + d * 0.109 + u * 0.008 * i,
                c + d * 0.226 + u * 0.021 * i + v * 0.007,
            ],
            lambda t: r * 0.57 * (1 - 0.942 * t),
            w,
            m,
            4,
            3,
        )


def shelf(c, r, d, w):
    # A fan of pale lamellae supports the dark cap.
    u, v = axes(d)
    p = c + d * r * 0.712

    def hood(t, a):
        return (
            p
            + (u * cos(a * tau) + v * sin(a * tau))
            * t
            * r
            * (1 + 0.052 * cos(7 * tau * a))
            + d * r * (0.26 - 0.421 * t * t + 0.037 * t * sin(9 * a * tau))
        )

    grid(6, 14, lambda t, a: (hood(t, a), w, (a, t)), oak, True)
    for i in range(9):
        line(lambda t: hood(t, i / 9) - d * 0.004, 0.0019, w, cap, 5, 4)
    line(lambda a: hood(1, a), 0.0028, w, cap, 16, 4)
    line(lambda t: c.lerp(p, t), lambda t: r * (0.128 + 0.061 * t), w, rind, 6, 6)


# Rounded seed with a faceted central heart, five hinged scales and
# alternating chains of tessellated seed coats across the reverse.
pod = group("Pod")


def core(t, v):
    r = (
        0.183
        * max(0, sin(t * pi)) ** 0.541
        * (0.878 + 0.122 * t + 0.027 * cos(16 * v * tau + 4 * t))
    )
    return seed + V((r * sin(v * tau), -r * 0.923 * cos(v * tau), 0.316 * (2 * t - 1)))


grid(36, 53, lambda t, v: (core(t, v), pod, (v, t)), wood)
for j in range(5):
    w = group(f"Scale.{j}")
    a = (j - 2) * 1.141 - 0.218

    def hull(t, v, offset=0):
        q = a + (v - 0.5) * (1.183 + 0.542 * (j in (0, 4))) + 0.188 * (t - 0.5)
        u = 0.016 + 0.972 * t
        return core(u, q / tau) + V((sin(q), -cos(q), 0)) * (
            (0.014 + 0.021 * sin(pi * v) + offset) * sin(pi * t) ** 0.382
        )

    grid(19, 18, lambda t, v: (hull(t, v), w, (t, v)), oak)
    for i in range(7):
        for k in range(3):

            def tile(t, v):
                y = (k + 0.104 + 0.792 * v) / 3
                x = (i + 0.077 + 0.846 * t + 0.07 * cos(pi * v)) / 7
                return hull(x, y, 0.009 + 0.022 * sin(t * pi) * sin(v * pi))

            grid(
                6, 6, lambda t, v: (tile(t, v), w, (v, t)), oak if (i + k) % 3 else rind
            )
            line(lambda v: tile(0.129, v), 0.0027, w, wood, 6, 4)
    for v in (0.044, 0.489, 0.944):
        line(
            lambda t: hull(t, v, 0.018), lambda t: 0.0054 * sin(pi * t), w, wood, 19, 5
        )
    for i in range(7):
        stud(hull((i + 0.31) / 7, 0.063, 0.014), 0.0082, w, amber if i % 2 else rind)
    rootlet(hull(0.108, 0.127), V((0.026 * sin(a), -0.023 * cos(a), -0.071)), w, oak)
for i in range(6):
    a = tau * i / 6
    line(lambda t: core(0.056 + 0.894 * t, i / 6), 0.004, pod, amber, 14, 4)
# A single pulled stump broadens into five knuckles.
crown = group("Head")
wrist = group("Chest")


def stump(t, v):
    r, y, z, x = profile(
        [
            (0.053, 0.041, 1.161, 0.019),
            (0.221, 0.019, 1.252, 0.011),
            (0.201, 0.045, 1.392, 0.021),
            (0.176, 0.057, 1.553, 0.069),
            (0.187, 0.086, 1.664, 0.176),
            (0.162, 0.064, 1.721, 0.298),
            (0.143, 0.045, 1.688, 0.417),
        ],
        t,
    )
    a = v * tau - 0.384 * t
    d = V((sin(a), -cos(a), 0))
    d = Q(Y, 1.689 * ease(t - 0.138)) @ d
    return V((x, y, z)) + d * r * (
        1 + 0.049 * cos(13 * a + t) + 0.031 * sin(a * 8 - 5 * t)
    )


def attach(t):
    return mix("Chest", "Head", ease(3.72 * (t - 0.231)))


grid(44, 61, lambda t, v: (stump(t, v), attach(t), (v, t)), pallid)
for j in range(25):
    v = j / 25
    line(
        lambda t: stump(t, v + 0.019 * sin(7 * t + j)),
        lambda t: 0.005 + 0.002 * sin(13 * t),
        attach,
        rind if j % 4 else ivory,
        39,
        5,
    )
    for i in range(4):
        t = 0.041 + 0.218 * i + rand(0.017, 0.169)
        a = stump(t, v)
        arc(
            [a, stump(t + 0.016, v + 0.026), stump(t + 0.073, v + 0.037)],
            0.0021,
            attach(t),
            rind,
            6,
            4,
        )
        if j % 2 == 0:
            stud(a, rand(0.004, 0.013), attach(t), moss)
end = V((0.417, 0.045, 1.688))
axis = V((0.996, -0.011, -0.079)).normalized()
for j, m in enumerate((rind, wood, oak, wood)):
    oval(
        end + X * 0.01 * j,
        X * 0.019,
        Y * (0.149 - 0.029 * j),
        Z * (0.149 - 0.029 * j),
        m,
        crown,
        21,
        9,
    )
for j in range(5):
    loop(
        end + X * 0.047,
        Y * (0.023 + j * 0.019),
        Z * (0.022 + j * 0.018),
        0.002,
        crown,
        gold,
    )
for j in range(21):
    v = (j + 0.5) / 21
    t = rand(0.761, 1)
    c = stump(t, v)
    d = (c - V((0.327, 0.059, 1.693))).normalized()
    if j % 3:
        shelf(c, rand(0.031, 0.074), (d + 0.527 * Z).normalized(), crown)
    rootlet(
        c,
        V((rand(0.011, 0.044), rand(-0.023, 0.031), -rand(0.068, 0.228))),
        crown,
        moss,
        0.0049,
    )
for j in range(19):
    c = stump(rand(0.61, 0.97), rand(0.157, 0.813))
    stud(c, rand(0.009, 0.028), crown, moss, 7)
# A shield of exposed wood follows the back of the palm.
for s in (-1, 1):
    c = chest + V((s * 0.057, s * 0.164, 0.207))
    u = V((0.391, 0, 0.924))
    oval(c, X * 0.092, Y * 0.044, u * 0.157, cap, wrist, 20, 11)
    for i in range(8):
        line(
            lambda t: c
            + u * (0.291 * t - 0.145)
            + V(
                (
                    (i - 3.5) * 0.018 * sin(pi * t),
                    s * 0.042 * sin(pi * t) * (1 - 0.04 * (i - 3.5) ** 2),
                    0,
                )
            ),
            0.0029,
            wrist,
            rind,
            13,
            4,
        )
# Each tapered digit is skinned around three hinges. Finer brown root hairs
# break away from the larger ivory tendons along the finger.
for i, row in enumerate(fingers):
    a, k, h, tip = row
    pts = [a.lerp(chest, 0.31) + Z * 0.11, a, k, h, tip]
    names = ["Chest", f"Finger.{i}", f"Finger.{i}", f"Middle.{i}", f"End.{i}"]

    def skin(t):
        q = min(4, max(0, 4 * t + 0.48))
        j = min(3, int(q))
        return (
            mix(names[j], names[j + 1], ease(q - j))
            if names[j] != names[j + 1]
            else group(names[j])
        )

    def digit(t, v):
        c = path(pts, t)
        d = (path(pts, min(t + 0.002, 1)) - path(pts, max(0, t - 0.002))).normalized()
        x = Y.cross(d).normalized()
        y = d.cross(x)
        angle = tau * v + 0.437 * cos(9 * t + i)
        r = profile(
            [
                (0.094,),
                (0.113,),
                (0.074,),
                (0.068,),
                (0.056,),
                (0.033,),
                (0.019,),
                (0.002,),
            ],
            t,
        )[0]
        r *= 1 + 0.056 * cos(angle * 9 + 9 * t) + 0.023 * sin(t * 93)
        return c + r * (x * cos(angle) + y * sin(angle))

    grid(43, 26, lambda t, v: (digit(t, v), skin(t), (v, t)), pallid)
    for j in range(13):
        v = j / 13
        line(
            lambda t: digit(t, v),
            lambda t: 0.0053 * (1 - 0.927 * t),
            skin,
            rind if j % 3 else ivory,
            37,
            5,
        )
        for m in range(4):
            t = rand(0.157, 0.87)
            c = digit(t, v)
            out = (c - path(pts, t)).normalized()
            if (j + i + m) % 3:
                arc(
                    [c, digit(t + 0.032, v + 0.056), digit(t + 0.068, v + 0.051)],
                    0.0018,
                    skin(t),
                    rind,
                    7,
                    4,
                )
            else:
                rootlet(
                    c,
                    out * 0.037 - Z * rand(0.037, 0.149),
                    skin(t),
                    rind if j % 2 else moss,
                    0.0032,
                )
    for j in range(5):
        rw = group(f"Rootlet.{i}")
        rootlet(
            tip,
            V((rand(-0.033, 0.033), rand(-0.023, 0.023), -rand(0.033, 0.102))),
            rw,
            rind,
            0.0032,
        )
# Wisps running across the grain repeat the fine veins of the stalk.
for j in range(53):
    v = rand(0, 1)
    t = rand(0.38, 0.88)
    a = stump(t, v)
    for sign in (-1, 1):
        arc(
            [a, stump(t + 0.027, v + sign * 0.023), stump(t + 0.079, v + sign * 0.043)],
            0.0022,
            attach(t),
            moss if j % 3 else rind,
            8,
            4,
        )
    if j % 3 == 0:
        rootlet(
            a,
            V((rand(-0.03, 0.03), -0.027, -rand(0.076, 0.223))),
            attach(t),
            moss,
            0.0042,
        )
for s in (-1, 1):
    c = chest + V((s * 0.057, s * 0.164, 0.207))
    u = V((0.391, 0, 0.924))
    for i in range(7):
        line(
            lambda t: c
            + u * (0.29 * t - 0.145)
            + V(
                (
                    (i - 3) * 0.019 * sin(pi * t),
                    s * 0.049 * sin(pi * t) * (1 - 0.042 * (i - 3) ** 2),
                    0,
                )
            ),
            0.0023,
            wrist,
            rind,
            11,
            4,
        )
mesh.finish("The orchard below")


def pose(name, t, p, key, beat):
    def seedtime(a, b, c, d):
        return beat("Attack", a / 89, b / 89, c / 89, d / 89)

    step = float(name == "Move")
    draw = seedtime(3, 22, 26, 41)
    split = seedtime(14, 34, 51, 73)
    launch = seedtime(27, 46, 46, 62)
    settle = seedtime(50, 65, 68, 84)
    hit = beat("Hit", 0.022, 0.209, 0.28, 0.714)
    shake = beat("Hit", 0.263, 0.513, 0.648, 0.946)
    wreath = beat("Victory", 0.076, 0.397, 0.614, 0.896)
    bloom = beat("Victory", 0.401, 0.689, 0.752, 0.977)
    wither = beat("Yield", 0.023, 0.697)
    wilt = beat("Yield", 0.349, 0.956)
    off = V(
        (
            0.018 * sin(p)
            + 0.081 * step * cos(p)
            - 0.084 * draw
            + 0.084 * launch
            + 0.083 * hit
            - 0.051 * wreath
            + 0.121 * wilt,
            0.023 * cos(p)
            + 0.067 * step * sin(2 * p)
            + 0.121 * draw
            - 0.354 * launch
            + 0.132 * hit
            - 0.091 * shake
            - 0.084 * bloom
            + 0.042 * wither,
            0.077
            + 0.038 * sin(p)
            + 0.088 * step * (0.71 + 0.58 * cos(2 * p))
            + 0.177 * draw
            + 0.277 * split
            - 0.093 * launch
            + 0.057 * settle
            + 0.097 * hit
            + 0.079 * shake
            + 0.198 * wreath
            + 0.064 * bloom
            - 0.039 * wilt,
        )
    )
    key("Root", Q(), off)
    turn = (
        Q(
            Z,
            0.161 * sin(p)
            + 0.211 * step * cos(p)
            + 0.537 * draw
            - 0.283 * launch
            - 0.261 * settle
            - 0.521 * hit
            + 0.394 * shake
            + 0.974 * wreath
            - 0.593 * bloom
            - 0.561 * wither,
        )
        @ Q(
            X,
            0.049 * sin(p)
            + 0.117 * step
            - 0.173 * draw
            - 0.146 * split
            + 0.259 * launch
            - 0.197 * hit
            + 0.116 * shake
            + 0.618 * wilt,
        )
        @ Q(
            Y,
            0.034 * cos(p)
            + 0.141 * draw
            - 0.149 * launch
            + 0.149 * hit
            + 0.243 * wreath
            - 0.673 * wilt,
        )
    )
    key(
        "Chest",
        turn,
        V((0, 0, 0.027 * cos(p) + 0.061 * draw + 0.078 * hit - 0.061 * wilt)),
    )
    key(
        "Head",
        Q(
            Z,
            0.141 * cos(p)
            + 0.091 * step
            - 0.206 * draw
            + 0.162 * split
            - 0.133 * launch
            + 0.262 * hit
            - 0.154 * wreath
            + 0.304 * wilt,
        )
        @ Q(
            Y,
            -0.081 * sin(p)
            - 0.253 * draw
            + 0.308 * launch
            + 0.366 * hit
            - 0.376 * wreath
            + 0.274 * bloom
            + 0.673 * wilt,
        ),
    )
    drift = Q(
        Z,
        -0.197 * sin(p)
        - 0.299 * step
        - 0.741 * draw
        + 0.427 * launch
        + 1.014 * settle
        - 0.701 * hit
        - 0.563 * wreath
        + 0.524 * bloom
        + 0.543 * wither,
    ) @ Q(X, 0.108 * step + 0.553 * launch + 0.367 * hit - 0.24 * wreath + 0.671 * wilt)
    key(
        "Pod",
        drift,
        V(
            (
                -0.019 * sin(p) - 0.074 * launch,
                0.013 * cos(p) - 1.507 * launch,
                0.017 * sin(p)
                + 0.053 * draw
                + 0.077 * launch
                - 0.046 * hit
                + 0.093 * bloom,
            )
        ),
    )
    for i in range(5):
        a = (i - 2) * 1.141 - 0.218
        tangent = V((cos(angles[i]), sin(angles[i]), 0))
        out = V((sin(a), -cos(a), 0))
        phase = p + i * 1.171
        q = (
            0.063 * sin(phase)
            + 0.107 * step * cos(phase)
            + 0.057 * draw
            - 0.439 * split
            - 0.291 * launch
            + 0.143 * settle
            - 0.174 * hit
            + 0.089 * shake
            - 0.231 * wreath
            - 0.254 * bloom
            + 0.189 * wither
        )
        key(
            f"Finger.{i}",
            Q(tangent, q)
            @ Q(
                Z,
                0.063 * cos(phase)
                + 0.074 * step
                + 0.127 * draw
                + 0.104 * launch
                + 0.183 * hit
                - 0.116 * wreath
                + 0.207 * wilt,
            ),
        )
        key(
            f"Middle.{i}",
            Q(
                tangent,
                0.079 * sin(phase - 0.4)
                + 0.076 * step
                + 0.121 * draw
                - 0.368 * split
                - 0.271 * launch
                + 0.204 * settle
                + 0.192 * hit
                - 0.084 * shake
                + 0.229 * wreath
                - 0.298 * bloom
                + 0.302 * wilt,
            ),
        )
        key(
            f"End.{i}",
            Q(
                tangent,
                0.112 * sin(phase - 0.83)
                + 0.054 * step
                - 0.082 * draw
                + 0.226 * split
                - 0.496 * launch
                - 0.129 * settle
                + 0.216 * hit
                + 0.101 * shake
                + 0.284 * wreath
                + 0.184 * wilt,
            ),
        )
        key(
            f"Rootlet.{i}",
            Q(
                X,
                0.194 * cos(phase)
                + 0.037 * step
                + 0.146 * draw
                + 0.277 * launch
                + 0.197 * hit
                - 0.176 * wreath
                + 0.388 * wilt,
            ),
        )
        key(
            f"Scale.{i}",
            Q(
                tangent,
                0.041 * sin(phase)
                + 0.041 * step
                - 0.088 * draw
                + 0.221 * split
                - 0.138 * launch
                + 0.187 * hit
                + 0.311 * bloom
                - 0.058 * wilt,
            ),
            out
            * (
                0.006 * sin(phase)
                + 0.009 * step
                + 0.011 * draw
                + 0.051 * split
                - 0.051 * launch
                + 0.022 * hit
                + 0.049 * bloom
            ),
        )


bake(rig, (121, 53, 89, 27, 111, 91), pose)
