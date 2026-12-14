"""Pallid Sexton • Chronological Grave. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    oval,
    tube,
    path,
    profile,
    ease,
    joint,
    solve,
    material,
    bead,
    ink,
    umber,
    jet,
    gold,
    bronze,
    shine,
)

rig = mesh.rig = bpy.data.objects.new(
    "Pallid Sexton", bpy.data.armatures.new("Pallid Root Communion")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(4127)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0.044, 1.248))
head = V((0, -0.143, 2.356))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
fans = {}
for s in sides:
    hip = V((s * 0.129, 0.053, 1.204))
    knee = V((s * 0.298, -0.121 + s * 0.039, 0.705))
    ankle = V((s * 0.425, -0.199 + s * 0.167, 0.165))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle + 0.144 * F, f"Shin.{s}")
    shoulder = V((s * 0.227, 0.027, 2.109 + 0.027 * s))
    elbow = V((s * 0.389, -0.076 + s * 0.056, 1.773))
    wrist = V((s * 0.603, -0.279 + s * 0.097, 1.432))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.117 * Z, "Root")
    for i in range(4):
        a = wrist + V((s * (i - 1.5) * 0.036, 0.009 * (i - 1.5), -0.123))
        joint(f"Twig.{s}.{i}", a, a - 0.186 * Z, f"Hand.{s}")
    for i in range(2):
        a = hip + 0.136 * Z
        b = [V((s * 0.887, 0.243, 0.266)), V((s * 0.288, 0.741, 0.334))][i]
        fans[s, i] = (a, b)
        joint(f"Coffin.{s}.{i}", a, b, "Root")
canopy = V((0, 0.087, 2.589))
joint("Canopy", canopy, canopy + 0.203 * Z, "Chest")
for i in range(4):
    c = V(((1 - 2 * (i % 2)) * (0.281 + 0.087 * i), -0.713 - 0.612 * i, 0.103))
    joint(f"Grave.{i}", c, c + 0.117 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


H = group("Head")
torso = group("Chest")
waist = group("Root")
tar = finish("Sap", (0.018, 0.012, 0.007), 0.131, 0.546)
dark = finish("Underbark", (0.044, 0.032, 0.017), 0.229, 0.589)
rush = finish("Cambium", (0.146, 0.096, 0.052), 0.277, 0.539)
amber = finish("Raised grain", (0.326, 0.216, 0.113), 0.417, 0.452)
rot = finish("Lichen", (0.133, 0.114, 0.021), 0.239, 0.483)
pale = finish("Sapwood", (0.456, 0.344, 0.237), 0.124, 0.518)
silk = finish("Gill", (0.466, 0.407, 0.326), 0.239, 0.479)
gold = finish("Latest burial", (0.917, 0.457, 0.072), glow=1.412)


def wood(name, base, disc=False):
    m = finish(name, base, 0.15, 0.563)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    im = bpy.data.images.new(name, width=384, height=384)
    y, x = np.mgrid[:384, :384] / 384
    a = (
        x
        + 0.014 * np.cos(tau * (y * 4 + x))
        + 0.013 * np.sin(3 * tau * y)
        + 0.002 * np.sin(tau * (9 * x + 17 * y))
    )
    b = (
        y
        + 0.018 * np.sin(3 * tau * x)
        + 0.012 * np.cos(tau * (y * 3 + x * 2))
        + 0.004 * np.sin(tau * (x * 21 - y * 14))
    )
    c = np.hypot((a - 0.486) * 47, (b - 0.492) * 33) if disc else a * 47
    near = lambda d: abs(d - np.rint(d))
    f = np.random.default_rng(483).normal(0.861, 0.038, x.shape) - 0.075 * np.sin(
        c * 3.16
    )
    f -= 0.421 * np.exp(-((near(c) * 11) ** 2)) + 0.192 * np.exp(
        -((near(c * 0.317) * 11) ** 2)
    )
    rgba = np.ones((384, 384, 4), np.float32)
    rgba[:, :, :3] = np.clip(f[:, :, None] * base, 0.035, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = wood("Veneer", (0.491, 0.396, 0.311))
rings = wood("Age", (0.722, 0.607, 0.463), True)


def branch(p, q, w, d=2, r=0.017):
    e = q - p
    arc([p, p.lerp(q, 0.426) + r * X, q], lambda t: r * (1 - 0.861 * t), w, rush, 7)
    if d:
        for s in sides:
            branch(
                q,
                q + 0.429 * e + 0.028 * s * X - 0.017 * Y + 0.006 * s * Z,
                w,
                d - 1,
                r * 0.627,
            )


def scale(p, q, a, w, r, m=panel):
    n = a.cross((q - p).normalized())

    def line(t, v):
        u = 2 * v - 1
        return p.lerp(q, t) + r * (
            a * u * sin(pi * (0.14 + 0.86 * t)) ** 0.661
            + n * (0.399 * sin(t * pi) - 0.214 * u * u + 0.071 * sin(t * 19))
        )

    grid(9, 4, lambda t, v: (line(t, v), w, (v * 0.32, t * 0.376)), m)
    tube(lambda t: line(t, 0.5), lambda t: 0.0032 * (1.03 - t), w, amber, 9, 4)


# A narrow waist between the buried, shovel-shaped torso and the breast.
def trunk(t, v, d=0):
    x, y, a = profile(
        [
            (0.16, 0.137, 0.027),
            (0.201, 0.154, 0.036),
            (0.162, 0.141, 0.079),
            (0.128, 0.103, 0.064),
            (0.109, 0.104, 0.032),
            (0.136, 0.121, 0.013),
            (0.181, 0.152, -0.017),
            (0.229, 0.134, 0.009),
            (0.094, 0.089, 0.024),
        ],
        t,
    )
    return V(((x + d) * sin(tau * v), a - (y + d) * cos(tau * v), 1.064 + 1.149 * t))


def cw(t):
    return mix("Root", "Chest", ease((t - 0.143) / 0.227))


grid(41, 39, lambda t, v: (trunk(t, v), cw(t), (v, t)), dark)
for s in sides:
    for j in range(10):
        u = s * (0.017 + j * 0.051)
        tube(lambda t: trunk(t, u + 0.009 * sin(t * 9), 0.006), 0.013, cw, rush, 21)
        for i in range(7):
            t = 0.046 + 0.126 * i + 0.018 * cos(8 * j)
            p = trunk(min(1, t + 0.173), u + s * 0.013, 0.026)
            q = trunk(t, u - s * 0.039, 0.043)
            scale(
                p,
                q,
                -X * cos(tau * u) - Y * sin(tau * u),
                cw(t),
                0.043,
                panel if j % 4 else rush,
            )


def shovel(t, v):
    r = profile([(0.005,), (0.146,), (0.231,), (0.234,), (0.161,), (0.071,)], t)[0]
    return V(
        (
            r * v,
            -0.217 - 0.044 * cos(tau * t) - 0.062 * (1 - abs(v)) + 0.058 * v * v,
            0.946 + 0.664 * t,
        )
    )


w = group("Hem")
grid(31, 21, lambda t, v: (shovel(t, v * 2 - 1), w, (v, t)), rings)
for s in sides:
    tube(lambda t: shovel(t, s), 0.027, w, rush, 32, 9)
    tube(lambda t: shovel(t, s * 0.936) - 0.018 * Y, 0.009, w, amber, 29)
    for i in range(12):
        t = i / 14 + 0.087
        scale(shovel(t + 0.131, s), shovel(t, s) + 0.011 * F, X, w, 0.034)
    for j in range(5):
        tube(
            lambda t: shovel(t, s * (0.1 + 0.138 * j + 0.016 * cos(t * 19 + j))),
            0.0027,
            w,
            dark,
            26,
            4,
        )
tube(lambda t: shovel(t, 0), 0.007, w, tar, 22)


# A seamless split mask underneath the radial crown.
def face(t, v, d=0):
    r, y, u = profile(
        [
            (0.001, 0.008, -0.081),
            (0.057, 0.071, -0.048),
            (0.084, 0.089, -0.021),
            (0.096, 0.104, 0.009),
            (0.078, 0.092, 0.027),
            (0.002, 0.004, 0.039),
        ],
        t,
    )
    a = tau * v
    return head + V(((r + d) * sin(a), u - (y + d) * cos(a), -0.126 + 0.329 * t))


grid(32, 36, lambda t, v: (face(t, v), H, (v, t)), dark)
for i in range(13):

    def mask(t, v):
        return face(
            t, (i + v - 0.5) / 13 + 0.027 * sin(4 * t + i), 0.008 + 0.004 * sin(pi * v)
        )

    grid(23, 5, lambda t, v: (mask(t, v), H, (v * 0.23, t * 0.47)), panel)
    tube(lambda t: mask(t, 0.0), 0.0024, H, tar, 26)
    for j in range(4):
        t = 0.197 + 0.135 * j + 0.052 * sin(i)
        p = mask(t, 0.074)
        q = mask(t + 0.076, 0.176)
        arc(
            [
                p,
                q + (p - head).normalized() * 0.008,
                q + (p - head).normalized() * 0.021 + 0.021 * Z,
            ],
            lambda t: 0.005 * (1.01 - t),
            H,
            amber,
            7,
        )
for s in sides:
    for j in range(4):
        u = s * (0.027 + j * 0.043)
        scale(
            face(0.771, u, 0.008),
            face(0.306 + j * 0.074, u * 0.674, 0.013),
            -X,
            H,
            0.022,
        )


def neck(t):
    return path([V((0, 0.022, 2.139)), V((0, -0.019, 2.238)), head], t)


def nw(t):
    return mix("Chest", "Head", ease(t))


tube(neck, 0.074, nw, dark, 17, 12)
for j in range(11):
    tube(
        lambda t: neck(t)
        + 0.073 * (X * sin(j * tau / 11 + t * 2) + Y * cos(j * tau / 11 + t * 2)),
        0.014,
        nw,
        panel if j % 2 else rush,
        16,
    )

# Interwoven canopy girdled by gilled fungi.
w = group("Canopy")


def crown(v, d=0):
    a = tau * v
    return canopy + V(
        ((0.588 + d) * sin(a), -(0.527 + d) * cos(a), 0.062 + 0.024 * cos(a * 5))
    )


def stem(t):
    return V((0, 0.029, 2.149)).lerp(canopy, t)


def stemw(t):
    return mix("Chest", "Canopy", ease(t))


for s in sides:
    for j in range(3):
        c = crown(s * (0.117 + 0.14 * j))
        a = stem(0.417)
        arc(
            [a, a.lerp(c, 0.521) + 0.091 * Z, c],
            lambda t: 0.058 - 0.034 * t,
            lambda t: stemw(0.42 + 0.58 * t),
            dark,
            13,
            8,
        )
        for k in sides:
            arc([a, c + 0.053 * k * Z], 0.011, w, rush)
tube(stem, 0.073, stemw, dark, 17, 13)
tube(crown, 0.071, w, dark, 67, 13)
for i in range(9):

    def twist(v):
        a = tau * (v * 7 + i / 9)
        return crown(v, 0.066 * cos(a)) + 0.066 * Z * sin(a)

    tube(twist, 0.016, w, rush if i % 3 else rot, 126)
for i in range(21):
    v = i / 21
    p = crown(v, 0.052)
    branch(p, p - rand(0.076, 0.22) * Z + 0.023 * X, w, 1, 0.009)
    u = X * cos(v * tau) + Y * sin(v * tau)
    scale(
        crown(v - 0.042, 0.081) + 0.053 * Z,
        crown(v, 0.091) - 0.031 * Z,
        u,
        w,
        0.043,
        rush,
    )
    if i % 3 == 1:
        continue
    c = crown(v) + 0.076 * Z
    r = rand(0.038, 0.083)

    def cap(t, b):
        y, z = profile(
            [
                (0.107, -0.411),
                (0.195, 0.367),
                (0.756, 0.629),
                (1, 0.754),
                (0.919, 0.953),
                (0.603, 1.049),
                (0.001, 1.138),
            ],
            t,
        )
        return c + r * (
            y * (X * sin(b * tau) + Y * cos(b * tau))
            + (z + 0.061 * y * cos(8 * b * tau)) * Z
        )

    grid(14, 24, lambda t, b: (cap(t, b), w, (t, b)), silk)
    for j in range(9):
        tube(lambda t: cap(0.193 + 0.623 * t, j / 9), 0.0016, w, pale, 7, 4)


# Thick coffin roots with individual growth rings on a sloped cut.
def pod(a, b, w, r, side=0, gilt=False):
    u = (a - b).normalized()
    v = (F + 0.39 * side * X).normalized()
    x = u.cross(v).normalized()
    y = x.cross(u).normalized()
    c = a.lerp(b, 0.5)
    h = (a - b).length * 0.511

    def bark(t, l):
        k = sin(0.049 + 3.04 * t) ** 0.536
        n = tau * l
        return b.lerp(a, t) + r * k * (x * sin(n) + y * cos(n) * 0.826)

    grid(19, 21, lambda t, l: (bark(t, l), w, (l, t)), dark)
    for j in range(11):
        tube(
            lambda t: bark(t, j / 11 + 0.024 * sin(t * 9 + j)),
            0.019,
            w,
            rush if j % 2 else dark,
            16,
            5,
        )

    def cut(t, l):
        k = sin(0.039 + 3.07 * t) ** 0.596
        return (
            c
            + h * (1.873 * t - 0.932) * u
            + r * k * (0.731 * x * l + y * (0.91 - 0.097 * l * l))
        )

    grid(21, 14, lambda t, l: (cut(t, 2 * l - 1), w, (l, t)), rings)
    for s in sides:
        tube(lambda t: cut(t, s), 0.019, w, rush, 21)
        tube(
            lambda t: cut(t, 0.964 * s) + 0.014 * y,
            0.006,
            w,
            gold if gilt else amber,
            21,
        )
        for j in range(7):
            t = 0.04 + 0.119 * j
            scale(
                cut(t + 0.129, s) + 0.006 * y, cut(t, s) + 0.013 * y, x, w, 0.027, rush
            )
    for i in range(5):
        k = 0.156 + 0.158 * i
        tube(
            lambda l: cut(0.5 + 0.457 * k * cos(tau * l), 0.879 * k * sin(tau * l))
            + 0.002 * y,
            0.002,
            w,
            tar,
            27,
            4,
        )
    for i in range(2):
        tube(
            lambda t: cut(t, 0.117 * i + 0.038 * sin(13 * t) + 0.011 * sin(t * 57)),
            0.003,
            w,
            dark,
            29,
            4,
        )


for (s, i), (a, b) in fans.items():
    w = group(f"Coffin.{s}.{i}")
    mid = a.lerp(b, 0.524) + 0.091 * s * X
    pod(a, mid, w, 0.131, s)
    pod(mid, b, w, 0.179, s)
    branch(b + 0.028 * Z, b - 0.073 * Z + 0.083 * s * X, w, 2)


def limb(start, knee, end, upper, lower, radii, patch):
    def point(u, v):
        c = path([start, knee, end], u)
        d = (
            path([start, knee, end], min(1, u + 0.001))
            - path([start, knee, end], max(0, u - 0.001))
        ).normalized()
        a = X.cross(d).normalized()
        h = a * cos(tau * v) + d.cross(a) * sin(tau * v)
        r = mesh.smooth(radii, (len(radii) - 1) * u)
        return c + h * (
            r
            + 0.0017 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.0012 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


for s in sides:
    a, k, h = legs[s]
    pod(a, k, group(f"Thigh.{s}"), 0.157, s)
    pod(k, h, group(f"Shin.{s}"), 0.179, s, s == 1)
    oval(k, 0.084 * X, 0.091 * Y, 0.096 * Z, dark, group(f"Thigh.{s}"))
    w = group(f"Foot.{s}")
    oval(h - 0.064 * Z, 0.079 * X, 0.096 * Y, 0.079 * Z, dark, w)
    for j in [-2, -1, 0, 1, 2]:
        b = h + 0.067 * j * X + (0.177 - 0.052 * abs(j)) * F - 0.15 * Z
        arc(
            [h, h + 0.047 * j * X + 0.096 * F - 0.099 * Z, b],
            lambda t: 0.035 - 0.024 * t,
            w,
            rush if j % 2 else dark,
            13,
            7,
        )
        oval(b, 0.019 * X, 0.022 * Y, 0.0146 * Z, dark, w)
        arc(
            [b, b + 0.079 * F + 0.034 * j * X + 0.018 * Z],
            lambda t: 0.011 * (1.01 - t),
            w,
            rush,
        )
    a, k, h = arms[s]
    f, g = limb(
        a,
        k,
        h,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.078, 0.068, 0.055, 0.047, 0.044, 0.058, 0.046, 0.036, 0.031],
        lambda t, v: (v, t),
    )
    for j in range(9):
        tube(lambda t: f(t, j / 9 + 0.17 * t), 0.011, g, rush if j % 2 else dark, 22, 5)
        for i in range(5):
            t = 0.027 + 0.162 * i
            scale(f(t, j / 9), f(t + 0.172, j / 9 + 0.119), X, g(t), 0.029)
    for j in range(3):
        branch(
            k,
            k + 0.138 * s * X - 0.191 * Z + 0.041 * (j - 1) * Y,
            group(f"Forearm.{s}"),
            2,
        )

for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h - 0.062 * Z, 0.068 * X, 0.051 * Y, 0.098 * Z, dark, w)
    branch(h, h - 0.119 * s * X - 0.19 * Z, w, 1, 0.032)
    for j in range(4):
        a = h + V((s * (j - 1.5) * 0.036, 0.009 * (j - 1.5), -0.123))
        arc([h, a], 0.018, w, rush)
        q = group(f"Twig.{s}.{j}")
        b = a + 0.013 * (j - 1.5) * s * X - 0.141 * Z
        c = b - 0.07 * F - 0.064 * Z
        arc(
            [a, b + 0.037 * F + 0.043 * Z, b, c],
            lambda t: 0.018 - 0.015 * t,
            q,
            rush,
            13,
            7,
        )
        branch(b, b + 0.031 * X - 0.042 * Z, q, 1, 0.007)
        scale(a, b, -X, q, 0.017)

# Each successive grave grows an extra annual ring.
for i in range(4):
    c = V(((1 - 2 * (i % 2)) * (0.281 + 0.087 * i), -0.713 - 0.612 * i, 0.103))
    w = group(f"Grave.{i}")
    b = c + (0.519 + 0.122 * i) * Z
    pod(b, c, w, 0.141 + 0.021 * i, 0, True)
    for s in sides:
        branch(c + 0.014 * Z, c + 0.222 * s * X + 0.056 * Z, w, 2, 0.023)
    for j in range(i + 1):
        p = b - 0.117 * Z - 0.079 * j * Z
        ring(p, 0.187 * X, 0.196 * Y, 0.005, w, gold, 28)

mesh.finish("The oldest grave")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.041 * step * cos(p)
            - 0.055 * inhale
            + 0.037 * vent
            + 0.041 * hit,
            -0.008 * breath
            + 0.089 * inhale
            - 0.171 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.093 * vent
            - 0.054 * back
            - 0.057 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.206 * step * cos(phase) * F + 0.12 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    key("Hem", Q(X, -max(0, clearance - 0.095) * 1.58))
    turn = Q(
        Z,
        0.053 * breath
        + 0.129 * step * cos(p)
        - 0.199 * inhale
        + 0.133 * vent
        - 0.314 * hit
        - 0.181 * trace,
    ) @ Q(
        X,
        0.014
        + 0.031 * cos(p)
        + 0.052 * step
        - 0.168 * inhale
        + 0.343 * vent
        - 0.208 * hit
        + 0.106 * back
        - 0.149 * trace
        + 0.321 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.126
            + 0.137 * breath
            + 0.291 * inhale
            - 0.258 * vent
            + 0.143 * hit
            - 0.347 * trace,
        )
        @ Q(
            X,
            -0.064
            + 0.043 * cos(p)
            - 0.244 * inhale
            + 0.103 * vent
            - 0.217 * trace
            + 0.279 * bow,
        ),
    )
    key(
        "Canopy",
        Q(
            Y,
            0.033 * breath
            + 0.083 * step * cos(p)
            + 0.122 * inhale
            - 0.169 * vent
            + 0.121 * hit
            - 0.09 * trace,
        )
        @ Q(Z, 0.213 * breath + 0.292 * inhale - 0.331 * vent + 0.141 * trace),
    )
    for i in range(4):
        f = 19 + 10 * i
        age = cue(f - 11, f, f + 0.01, 71 + 4 * i)
        key(f"Grave.{i}", Q(Z, 0.083 * age), -(0.01 + offset.z) * Z)
        b = rig.pose.bones[f"Grave.{i}"]
        b.scale = V((1, 1, 1)) * (0.0001 + age)
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        for i in range(2):
            key(
                f"Coffin.{s}.{i}",
                Q(
                    Y,
                    -s
                    * (
                        0.049
                        + 0.039 * cos(p + i)
                        + 0.127 * step
                        + 0.085 * inhale
                        + 0.189 * vent
                        + 0.143 * hit
                        + 0.175 * trace
                        + 0.114 * bow
                    ),
                )
                @ Q(X, 0.061 + 0.031 * sin(p + s + i) + 0.138 * step + 0.029 * hit),
            )
        start = chest + turn @ (a - chest)
        rise = cue(7 + 6 * s, 28 + 6 * s, 34 + 6 * s, 49)
        hand = Q(
            Y,
            -s * (0.118 + 0.057 * breath + 0.229 * rise + 0.239 * vent + 0.271 * trace),
        ) @ Q(
            X,
            -0.097
            + 0.041 * breath
            - 0.139 * step * sin(p)
            - 1.536 * rise
            - 0.641 * vent
            - 0.217 * hit
            - 0.312 * kneel
            - 1.654 * trace,
        )
        disp = V(
            (
                s
                * (
                    0.027 * breath
                    + 0.139 * step
                    + 0.053 * rise
                    - 0.266 * vent
                    + 0.098 * hit
                    - 0.054 * trace
                ),
                -0.047 * breath
                + 0.163 * step * cos(p) * s
                - 0.223 * rise
                - 0.513 * vent
                + 0.117 * hit
                - 0.194 * kneel,
                0.031 * breath
                + 0.062 * step
                + 0.931 * rise
                + 0.215 * vent
                + 0.198 * hit
                - 0.115 * back
                + 0.926 * trace
                - 0.074 * kneel,
            )
        )
        d = h + disp - start
        target = (
            h
            + disp
            - d.normalized()
            * max(0, d.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.824 * X + 0.57 * Y - 0.558 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        for j in range(4):
            key(
                f"Twig.{s}.{j}",
                Q(
                    X,
                    0.144 * sin(p + 0.427 * j)
                    + 0.136 * step * cos(p + j)
                    - 0.663 * rise
                    + 0.447 * vent
                    - 0.187 * trace
                    + 0.316 * hit,
                )
                @ Q(Y, -s * (j - 1.5) * (0.087 + 0.137 * vent - 0.023 * rise)),
            )


bake(rig, tuple(counts.values()), pose)
