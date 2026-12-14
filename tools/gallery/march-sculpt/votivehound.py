"""Votive Hound • Survivor trail. Blender 4.3 -- model.glb."""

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
    "Votive Hound", bpy.data.armatures.new("Last Pest Cart")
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
rng = random.Random(4207)
rand = rng.uniform
root = V((0, 0.401, 1.044))
chest = V((0, -0.131, 0.976))
neck = V((0, -0.413, 1.177))
head = V((0, -0.601, 1.578))
hook = V((0, -0.784, 1.113))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + 0.261 * F + 0.179 * Z, "Neck")
joint("Jaw", head - 0.059 * Z, head + 0.219 * F + 0.109 * Z, "Head")
joint("Locket", hook, hook - 0.232 * Z, "Neck")
joint("Drop", hook - 0.144 * Z, hook - 0.214 * Z, "Locket")
legs = {}
ears = {}
candles = []
for s in sides:
    ears[s] = head + 0.099 * s * X + 0.049 * Y + 0.034 * Z
    joint(f"Ear.{s}", ears[s], ears[s] + 0.119 * s * X, "Head")
    joint(
        f"Fringe.{s}",
        V((s * 0.142, -0.274, 1.054)),
        V((s * 0.209, -0.143, 0.811)),
        "Chest",
    )
    for e in sides:
        if e > 0:
            a = V((s * 0.144, -0.397, 1.013))
            k = V((s * 0.183, -0.265, 0.642))
            h = V((s * 0.171, -0.472 + s * 0.132, 0.209))
            p = h + 0.074 * F - 0.143 * Z
        else:
            a = V((s * 0.107, 0.451, 1.089))
            k = V((s * 0.146, 0.196, 0.729))
            h = V((s * 0.158, 0.672 + s * 0.119, 0.384))
            p = h + 0.093 * F - 0.318 * Z
        l = f"{e}.{s}"
        legs[e, s] = a, k, h, p
        joint(f"Upper.{l}", a, k, "Chest" if e > 0 else "Root")
        joint(f"Lower.{l}", k, h, f"Upper.{l}")
        joint(f"Hock.{l}", h, p, f"Lower.{l}")
        joint(f"Paw.{l}", p, p + 0.129 * F, f"Hock.{l}")
trail = [
    V(v)
    for v in [
        (0, 0.491, 1.091),
        (0.039, 0.697, 1.026),
        (0.117, 0.894, 0.814),
        (0.169, 1.073, 0.618),
        (0.091, 1.271, 0.591),
        (-0.036, 1.402, 0.642),
    ]
]
for j in range(5):
    joint(
        "Tail" if j == 0 else f"Tail.{j}",
        trail[j],
        trail[j + 1],
        "Root" if j == 0 else ("Tail" if j == 1 else f"Tail.{j-1}"),
    )


def collar(v):
    return V(
        (
            0.203 * sin(tau * v),
            -0.503 - 0.198 * cos(tau * v),
            1.174 - 0.05 * cos(tau * v),
        )
    )


for i in range(9):
    p = collar(i / 9) + 0.029 * Z + 0.057 * V((sin(tau * i / 9), -cos(tau * i / 9), 0))
    q = p + (0.079 + 0.021 * sin(i * 1.71)) * Z
    candles.append((p, q))
    joint(f"Flame.{i}", q, q + 0.063 * Z, "Neck")
    a = V((0.179 * sin(i * 1.881), -0.876 - 0.243 * i, 0.024))
    joint(f"Trail.{i}", a, a + 0.083 * Z, "Root")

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
dark = finish("Ash", (0.048, 0.023, 0.018), 0.116, 0.497)
claw = finish("Claw", (0.126, 0.061, 0.034), 0.119, 0.377)
lip = finish("Rose", (0.188, 0.069, 0.042), 0.146, 0.374)
gold = finish("Oar gold", (0.537, 0.288, 0.081), 0.783, 0.351)
belt = finish("Harness", (0.158, 0.079, 0.028), 0.479, 0.419)
pearl = finish("Clock pearl", (0.716, 0.593, 0.452), 0.367, 0.217)
wax = finish("Wax", (0.853, 0.651, 0.43), 0.092, 0.448)
rope = finish("Wick", (0.19, 0.087, 0.036), 0.093, 0.575)
oak = finish("Acorn", (0.241, 0.106, 0.031), 0.411, 0.465)
strand = finish("Whisker", (0.661, 0.496, 0.316), 0.173, 0.483)
red = finish("Ribbon", (0.309, 0.074, 0.026), 0.151, 0.519)
glow = finish("Living flame", (0.976, 0.396, 0.039), glow=3.743)
glow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    1,
    0.627,
    0.147,
    1,
)


def fur(name, color, seed):
    m = finish(name, color)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.613
    im = bpy.data.images.new(name, width=384, height=384)
    y, x = np.mgrid[:384, :384] / 384
    u = x + 0.016 * np.cos(4 * tau * y) + 0.013 * np.sin(5 * tau * x + 19 * y)
    f = (
        np.random.default_rng(seed).normal(0.786, 0.069, x.shape)
        + 0.037 * np.sin(71 * y + u * 37)
        + 0.079 * np.sin(tau * u * 142)
        + 0.056 * np.cos(tau * u * 66 + 7 * y)
        + 0.083 * np.cos(tau * u * 10 + 11 * y)
    )
    rgba = np.ones((384, 384, 4), np.float32)
    rgba[:, :, :3] = np.clip(f[:, :, None] * color, 0.018, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = fur("Votive silk", (0.931, 0.814, 0.679), 411)
ruff = fur("Pale feathering", (0.864, 0.693, 0.513), 421)


def lock(p, d, w, r=0.018, m=panel):
    n = d.normalized()
    a = n.orthogonal().normalized()
    b = n.cross(a)
    phase = rand(0, tau)

    def point(t, v):
        k = phase + 1.913 * t
        axis = a * sin(k) + b * cos(k)
        return (
            p
            + t * d
            + axis * r * (sin(7 * t) + 0.376 * sin(13 * t)) * t
            + r
            * (1 - t) ** 0.74
            * ((2 * v - 1) * axis + 0.43 * sin(v * pi) * n.cross(axis))
        )

    grid(11, 4, lambda t, v: (point(t, v), w, (v * 0.261, t * 0.471)), m)
    tube(lambda t: point(t, 0.554), lambda t: 0.0019 * (1.01 - t), w, ruff, 11, 4)


def droplet(c, w, r, m):
    oval(c, r * X, r * Y, 1.34 * r * Z, m, w)
    arc([c, c + 2.7 * r * Z], lambda t: r * (1 - 0.909 * t), w, m)


def bodyPoint(t, v, d=0):
    x, z, h = profile(
        [
            (0.062, 0.079, 1.044),
            (0.159, 0.189, 1.021),
            (0.141, 0.158, 1.062),
            (0.149, 0.149, 1.091),
            (0.169, 0.196, 1.004),
            (0.209, 0.236, 1.01),
            (0.216, 0.276, 0.991),
            (0.204, 0.261, 0.997),
            (0.161, 0.214, 1.049),
            (0.112, 0.159, 1.128),
        ],
        t,
    )
    return V(((x + d) * sin(v * tau), 0.661 - 1.266 * t, h + (z + d) * cos(tau * v)))


def tw(t):
    return mix("Root", "Chest", ease((t - 0.126) / 0.374))


grid(51, 41, lambda t, v: (bodyPoint(t, v), tw(t), (v * 1.641, t * 1.619)), panel)
for s in sides:
    for j in range(69):
        t = rand(0.137, 0.817)
        v = rand(0.137, 0.449) * s
        lock(
            bodyPoint(t, v),
            V((rand(0, 0.043) * s, 0.101, rand(-0.182, 0.017))),
            tw(t),
            rand(0.011, 0.028),
            ruff if j % 3 else panel,
        )
    for i in range(2):
        tube(
            lambda t: bodyPoint(
                0.191 + 0.531 * t, s * (0.133 + 0.138 * i + 0.077 * sin(6 * t)), 0.019
            ),
            0.006,
            lambda t: tw(0.191 + 0.531 * t),
            gold,
            29,
        )
        for j in range(9):
            t = (j + 0.127) / 9
            p = bodyPoint(
                0.191 + 0.531 * t, s * (0.133 + 0.138 * i + 0.077 * sin(6 * t)), 0.019
            )
            arc(
                [
                    p,
                    p + 0.019 * s * X + 0.026 * Z,
                    p + 0.031 * s * X + 0.053 * Z + 0.041 * Y,
                ],
                lambda u: 0.007 * (1.053 - u),
                tw(0.191 + 0.531 * t),
                gold,
                8,
                5,
            )
    c = V((s * 0.177, -0.101, 1.048))
    oval(c, 0.051 * X, 0.197 * Y, 0.104 * Z, pearl, torso, 23, 15)
    ring(c + 0.034 * s * X, 0.178 * Y - 0.022 * Z, 0.091 * Z, 0.007, torso, gold, 34)


def neckline(t):
    return path(
        [V((0, -0.354, 1.018)), V((0, -0.506, 1.216)), V((0, -0.554, 1.401)), head], t
    )


def throat(t, v, d=0):
    a = tau * v
    q = neckline(min(1, t + 0.001)) - neckline(max(0, t - 0.001))
    r = mesh.smooth([0.221, 0.157, 0.131, 0.099], 3 * t) + d
    return neckline(t) + r * (X * sin(a) + X.cross(q.normalized()) * 1.156 * cos(a))


def nw(t):
    return (
        mix("Chest", "Neck", ease(t / 0.426))
        if t < 0.5
        else mix("Neck", "Head", ease((t - 0.553) / 0.451))
    )


grid(33, 31, lambda t, v: (throat(t, v), nw(t), (v, t)), panel)
for j in range(87):
    t = rand(0.039, 0.947)
    v = rand(0.113, 0.874)
    lock(
        throat(t, v),
        V((rand(-0.031, 0.031), rand(0.049, 0.127), rand(-0.169, -0.051))),
        nw(t),
        rand(0.012, 0.034),
        panel if j % 3 else ruff,
    )
for s in sides:
    for j in range(29):
        a = bodyPoint(rand(0.606, 0.861), s * rand(0.178, 0.321))
        lock(
            a,
            V((s * rand(0.03, 0.11), 0.043, -rand(0.139, 0.378))),
            group(f"Fringe.{s}"),
            rand(0.013, 0.039),
        )


# Bent-back howl. The lower lip pivots at the hinge behind the canines.
def face(x, d, h):
    return head + X * x + (F * 0.794 + Z * 0.608) * d + (Z * 0.794 - F * 0.608) * h


def skull(t, v, extra=0):
    x, z, h = profile(
        [
            (0.056, 0.061, 0.011),
            (0.126, 0.126, 0.007),
            (0.141, 0.133, 0.011),
            (0.117, 0.107, 0.016),
            (0.103, 0.069, 0.011),
            (0.073, 0.053, 0.007),
            (0.064, 0.051, 0.004),
            (0.041, 0.033, 0.003),
        ],
        t,
    )
    return face(
        (x + extra) * sin(v * tau), t * 0.473 - 0.103, h + (z + extra) * cos(v * tau)
    )


grid(46, 41, lambda t, v: (skull(t, v), H, (v, t)), panel)
jaw = group("Jaw")


def chin(t, v):
    x = [0.069, 0.079, 0.063, 0.043, 0.006]
    return face(
        mesh.smooth(x, t * 4) * sin(v * tau),
        0.041 + 0.304 * t,
        -0.089 - 0.007 * t + 0.038 * (1 - t**16) * cos(tau * v),
    )


grid(31, 31, lambda t, v: (chin(t, v), jaw, (v, t)), ruff)
arc(
    [face(0, 0.079, -0.078), face(0, 0.191, -0.082), face(0, 0.267, -0.089)],
    0.032,
    jaw,
    lip,
    21,
    10,
)
oval(face(0, 0.337, -0.096), 0.029 * X, 0.026 * Y, 0.026 * Z, ruff, jaw, 17, 13)
arc(
    [face(0, 0.133, -0.073), face(0, 0.226, -0.073), face(0, 0.317, -0.071)],
    lambda t: 0.023 - 0.008 * t,
    jaw,
    lip,
    23,
    11,
)
for i in range(17):
    t = i / 16
    p = face((t - 0.5) * 0.042, 0.263 + 0.067 * cos(3 * t), -0.125 + 0.011 * sin(5 * t))
    arc(
        [p, p + 0.011 * Y - 0.013 * Z, p + 0.019 * Y - (0.04 + 0.017 * cos(i)) * Z],
        lambda t: 0.0027 * (1.01 - t),
        jaw,
        ruff,
        9,
        4,
    )
oval(face(0, 0.349, 0.011), 0.053 * X, 0.044 * Y, 0.039 * Z, lip, H, 21, 13)
for s in sides:
    p = face(s * 0.026, 0.381, 0.018)
    oval(p, 0.014 * X, 0.014 * Y, 0.012 * Z, dark, H)
    arc([p - 0.014 * X, p + 0.011 * Z + 0.006 * F, p + 0.014 * X], 0.003, H, oak)
    c = face(s * 0.104, 0.079, 0.031)
    n = (s * X + 0.549 * F + 0.511 * Z).normalized()
    u = n.cross(Z).normalized()
    oval(c, 0.029 * n, 0.041 * u, 0.032 * Z, lip, H, 23, 14)
    b = c + 0.021 * n
    oval(b, 0.021 * n, 0.024 * u, 0.021 * Z, glow, H, 23, 16)
    oval(b + 0.009 * n, 0.016 * n, 0.018 * u, 0.019 * Z, pearl, H, 18, 11)
    for j in sides:
        arc(
            [
                b - 0.032 * u - 0.006 * Z,
                b + 0.017 * n + 0.016 * j * Z,
                b + 0.029 * u + 0.003 * Z,
            ],
            0.004,
            H,
            oak,
            12,
        )
    for j in range(12):
        t = (j + 0.24) / 13
        a = b + 0.023 * Z + 0.058 * (t - 0.5) * u
        lock(a, V((0.014 * s, 0.042, 0.038)), H, 0.009)
    arc(
        [
            face(0.066 * s, 0.089, -0.074),
            face(0.053 * s, 0.207, -0.051),
            face(0.037 * s, 0.344, -0.031),
        ],
        0.008,
        H,
        lip,
        23,
    )
    arc(
        [
            face(0.071 * s, 0.074, -0.075),
            face(0.057 * s, 0.213, -0.081),
            face(0.023 * s, 0.338, -0.088),
        ],
        0.006,
        jaw,
        lip,
        23,
    )
    for j in range(9):
        t = j / 9
        a = face((0.066 - 0.029 * t) * s, 0.123 + 0.211 * t, -0.063 + 0.029 * t)
        arc(
            [a, a - 0.017 * Z + (0.021 if j == 6 else 0.008) * F],
            lambda k: (0.008 if j == 6 else 0.005) * (1.043 - k),
            H,
            wax,
            7,
        )
    for j in range(17):
        p = skull(rand(0.691, 0.921), rand(0.161, 0.312) * s)
        bead(p, 0.0021, H, lip)
        if j % 3 == 0:
            arc(
                [
                    p,
                    p + 0.048 * s * X - 0.011 * Z,
                    p + 0.084 * s * X + 0.048 * Y - 0.031 * Z,
                ],
                lambda t: 0.00096 * (1.001 - t),
                H,
                strand,
                13,
                4,
            )
    w = group(f"Ear.{s}")

    def ear(t, v):
        p = path(
            [
                ears[s],
                ears[s] + 0.071 * s * X + 0.027 * Z,
                ears[s] + 0.123 * s * X + 0.072 * Y - 0.013 * Z,
                ears[s] + 0.133 * s * X + 0.144 * Y - 0.073 * Z,
            ],
            t,
        )
        return p + (0.089 * (1 - t) ** 0.771 + 0.003) * (
            Z * (0.681 * v - 0.131 * v * v) + Y * (0.537 * v + 0.438 * (1 - v * v))
        )

    grid(23, 12, lambda t, v: (ear(t, v * 2 - 1), w, (v, t)), ruff)
    grid(
        16,
        8,
        lambda t, v: (ear(0.731 * t, v * 1.436 - 0.812) - 0.003 * Y, w, (v, t)),
        lip,
    )
    for j in [-1, 1]:
        tube(lambda t: ear(t, j), lambda t: 0.01 * (1.031 - t), w, panel, 17)
    for j in range(14):
        p = ear(j / 14, -1)
        lock(p, 0.132 * Y - 0.108 * Z + 0.017 * s * X, w, 0.017)
    for j in range(15):
        t = rand(0.134, 0.446)
        p = skull(t, s * rand(0.136, 0.412))
        lock(p, 0.058 * Y - 0.079 * Z + 0.024 * s * X, H, 0.014)

# Iolan carries the child's acorn. A brass copy forms the keeper's pendant.
w = group("Neck")
for j in range(5):
    tube(
        lambda t: collar(t) + (0.012 * j - 0.026) * Z,
        0.011,
        w,
        belt if j not in (0, 4) else gold,
        46,
    )
for j in range(27):
    p = collar(j / 27)
    u = X * cos(tau * j / 27) + Y * sin(tau * j / 27)
    v = X * sin(tau * j / 27) - Y * cos(tau * j / 27)
    ring(p + 0.011 * v, 0.019 * u, 0.018 * Z, 0.003, w, gold, 12, 5)
    bead(p + 0.018 * v, 0.007, w, gold)
arc([collar(0), hook], 0.014, w, gold)
ring(hook, 0.028 * X, 0.029 * Z, 0.005, w, gold)
for j, (p, q) in enumerate(candles):
    arc([collar(j / 9), p], 0.009, w, gold)
    ring(p, 0.034 * X, 0.034 * Y, 0.007, w, gold, 18)
    oval(p, 0.036 * X, 0.036 * Y, 0.009 * Z, belt, w)
    arc([p, q], 0.021, w, wax, 6, 14)
    oval(q, 0.022 * X, 0.022 * Y, 0.007 * Z, wax, w)
    arc([q, q + 0.017 * Z], 0.002, w, rope)
    for i in range(3):
        a = q + 0.019 * (X * sin(i * 2.094) + Y * cos(i * 2.094))
        b = a - rand(0.021, 0.073) * Z
        arc([a, b], 0.005, w, wax)
        droplet(b, w, 0.005, wax)
    if j in [0, 1, 3, 6, 8]:
        a = p + 0.033 * (X * sin(j * tau / 9) + F * cos(j * tau / 9))
        b = a - rand(0.073, 0.192) * Z
        arc([a, b], lambda t: 0.004 * (1.19 - 0.761 * t), w, wax)
        droplet(b, w, 0.008, wax)
    fw = group(f"Flame.{j}")
    droplet(q + 0.027 * Z, fw, 0.011, glow)
    bead(q + 0.024 * Z, 0.006, fw, wax)
w = group("Locket")
c = hook - 0.079 * Z
oval(c, 0.056 * X, 0.012 * Y, 0.059 * Z, pearl, w, 23, 15)
ring(c, 0.057 * X, 0.061 * Z, 0.008, w, gold)
for i in range(12):
    a = X * sin(i * tau / 12) + Z * cos(i * tau / 12)
    arc([c + 0.011 * F + 0.041 * a, c + 0.011 * F + 0.051 * a], 0.002, w, belt)
arc([c + 0.017 * F - 0.021 * Z, c + 0.017 * F + 0.036 * Z + 0.021 * X], 0.003, w, gold)
bead(c + 0.014 * F, 0.007, w, gold)
w = group("Drop")
c = hook - 0.177 * Z
ring(c + 0.032 * Z, 0.009 * X, 0.014 * Z, 0.003, w, gold)
oval(c, 0.022 * X, 0.023 * Y, 0.031 * Z, oak, w)
oval(c + 0.016 * Z, 0.026 * X, 0.026 * Y, 0.017 * Z, gold, w)
for j in range(3):
    ring(c + (0.01 + 0.005 * j) * Z, 0.025 * X, 0.025 * Y, 0.002, w, belt, 17)
droplet(c - 0.051 * Z, w, 0.012, glow)


def tailname(i):
    return "Tail" if i == 0 else f"Tail.{i}"


def tailw(t):
    u = max(0, min(4, t * 5 - 0.5))
    j = min(3, int(u))
    return mix(tailname(j), tailname(j + 1), u - j)


def tail(t, v):
    u = (path(trail, min(1, t + 0.001)) - path(trail, max(0, t - 0.001))).normalized()
    n = u.cross(Z).normalized()
    r = 0.07 * (1 - t) ** 0.594 + 0.003
    return path(trail, t) + r * (n * sin(v * tau) + u.cross(n) * cos(v * tau))


grid(41, 18, lambda t, v: (tail(t, v), tailw(t), (v, t * 1.78)), panel)
for j in range(79):
    t = rand(0.04, 0.948)
    a = tail(t, rand(0, 1))
    lock(
        a,
        V((rand(-0.069, 0.059), rand(0.046, 0.167), rand(-0.257, 0.011))),
        tailw(t),
        rand(0.011, 0.033),
        ruff if j % 3 else panel,
    )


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


for (e, s), (a, k, h, p) in legs.items():
    l = f"{e}.{s}"
    thigh, calf = f"Upper.{l}", f"Lower.{l}"
    radii = (
        [0.121, 0.114, 0.094, 0.069, 0.061, 0.049, 0.043, 0.036, 0.032]
        if e > 0
        else [0.141, 0.126, 0.101, 0.084, 0.072, 0.064, 0.059, 0.041, 0.032]
    )
    f, g = limb(a, k, h, thigh, calf, radii, lambda u, v: (v, u * 1.164))
    oval(a, 0.111 * X, 0.132 * Y, 0.124 * Z, panel, group(thigh), 19, 13)
    for i in range(27):
        t = rand(0.049, 0.706)
        b = f(t, rand(0, 1))
        lock(b, 0.039 * Y - 0.093 * Z, g(t), 0.017, panel if i % 3 == 0 else ruff)
    for i in range(2):
        tube(lambda t: f(t, 0.197 * i + 1.931 * t), 0.003, g, gold, 44, 5)
    w = group(f"Hock.{l}")
    oval(h, 0.046 * X, 0.05 * Y, 0.041 * Z, panel, w)
    arc([h, h.lerp(p, 0.67), p], lambda t: 0.039 - 0.007 * sin(pi * t), w, ruff, 21, 13)
    for i in range(9):
        lock(h.lerp(p, i / 9), 0.046 * Y - 0.062 * Z, w, 0.014)

    w = group(f"Paw.{l}")
    c = p + 0.059 * F - 0.019 * Z
    oval(c, 0.068 * X, 0.082 * Y, 0.041 * Z, panel, w, 21, 13)
    oval(p, 0.049 * X, 0.052 * Y, 0.048 * Z, panel, w, 18, 11)
    oval(c - 0.037 * Z, 0.047 * X, 0.049 * Y, 0.0096 * Z, dark, w)
    for i in range(4):
        d = c + 0.036 * (i - 1.5) * X + (0.089 - 0.019 * abs(i - 1.5)) * F - 0.016 * Z
        oval(d, 0.021 * X, 0.041 * Y, 0.029 * Z, ruff, w, 16, 9)
        oval(d - 0.023 * Z, 0.016 * X, 0.026 * Y, 0.0076 * Z, lip, w, 14, 8)
        arc(
            [d + 0.011 * F, d + 0.037 * F, d + 0.063 * F - 0.026 * Z],
            lambda t: 0.011 * (1.02 - t),
            w,
            claw,
            9,
        )
        lock(d + 0.006 * Z, 0.031 * Y + 0.027 * Z, w, 0.011, panel)

# The scent trail appears as the dog turns from the cart.
for j in range(9):
    a = V((0.179 * sin(j * 1.881), -0.876 - 0.243 * j, 0.024))
    w = group(f"Trail.{j}")
    oval(a, 0.073 * X, 0.091 * Y, 0.022 * Z, wax, w, 21, 9)
    ring(a, 0.094 * X, 0.103 * Y, 0.005, w, glow, 23)
    droplet(a + 0.086 * Z, w, 0.038, glow)
    if j % 2:
        droplet(a + 0.116 * X + 0.042 * Z, w, 0.019, wax)

mesh.finish("The child's fare")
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
            + 0.036 * step * cos(p)
            + 0.054 * inhale
            - 0.071 * vent
            + 0.065 * hit,
            -0.019 * breath
            + 0.066 * inhale
            - 0.121 * vent
            + 0.039 * recover
            + 0.111 * hit,
            -0.017
            + 0.014 * breath
            - 0.028 * step * cos(2 * p)
            - 0.063 * inhale
            - 0.094 * vent
            - 0.118 * back
            - 0.308 * kneel,
        )
    )
    key("Root", Q(), offset)
    turn = Q(
        Z,
        0.055 * breath
        + 0.077 * step * cos(p)
        + 0.169 * inhale
        - 0.172 * vent
        - 0.139 * hit
        + 0.137 * trace,
    ) @ Q(
        X,
        0.029 * cos(p)
        + 0.037 * step * sin(2 * p)
        - 0.136 * inhale
        + 0.136 * vent
        - 0.187 * hit
        - 0.069 * trace
        + 0.276 * bow,
    )
    key("Chest", turn)
    bend = Q(
        Z, 0.137 * breath - 0.267 * inhale + 0.194 * vent - 0.229 * hit + 0.229 * trace
    ) @ Q(
        X,
        0.062 * cos(p)
        + 0.053 * step
        - 0.163 * inhale
        + 0.387 * vent
        - 0.231 * hit
        + 0.279 * trace
        + 0.313 * bow,
    )
    tilt = Q(
        Z,
        -0.084
        + 0.159 * breath
        + 0.051 * step
        - 0.113 * inhale
        + 0.039 * vent
        - 0.369 * hit
        - 0.421 * trace,
    ) @ Q(
        X,
        0.038
        + 0.066 * cos(p)
        - 0.259 * inhale
        + 0.264 * vent
        + 0.171 * hit
        + 0.391 * trace
        + 0.317 * bow,
    )
    key("Neck", bend)
    key("Head", tilt)
    key(
        "Jaw",
        Q(
            X,
            0.061
            + 0.046 * breath
            + 0.266 * inhale
            + 0.131 * vent
            + 0.169 * hit
            + 0.221 * trace
            + 0.098 * step,
        ),
    )
    wind = Q(
        X,
        -0.123
        + 0.131 * breath
        + 0.264 * step * cos(p)
        + 0.096 * inhale
        - 0.347 * vent
        + 0.206 * recover
        - 0.167 * trace
        - 0.256 * bow,
    )
    key("Locket", (turn @ bend).inverted() @ wind)
    key(
        "Drop",
        Q(
            Y,
            0.21 * sin(p + 0.5)
            + 0.141 * step
            + 0.166 * inhale
            - 0.294 * vent
            + 0.231 * hit
            + 0.196 * trace
            - 0.116 * bow,
        ),
    )
    for j in range(9):

        def size(joint, m):
            b = rig.pose.bones[joint]
            b.scale = V((1, 1, 1)) * m
            b.keyframe_insert("scale", frame=round(t * counts[name]))

        f = 17 + 4 * j
        scent = cue(f - 7, f, f + 0.01, 71 + j * 2)
        key(
            f"Flame.{j}",
            (turn @ bend).inverted()
            @ Q(Y, 0.071 * cos(p + j) + 0.091 * sin(5 * p - j) - 0.131 * hit),
        )
        size(
            f"Flame.{j}",
            0.001
            + (0.976 + 0.079 * sin(4 * p + j))
            * (1 - cue(f - 6, f, 59 + j * 2, 81 + j * 2)),
        )
        key(f"Trail.{j}", Q(), -offset.z * Z)
        size(f"Trail.{j}", 0.0001 + scent)
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.091 * breath
                    + 0.141 * step * cos(2 * p + s)
                    - 0.173 * inhale
                    + 0.413 * vent
                    + 0.211 * hit
                    - 0.219 * trace
                    + 0.227 * kneel
                ),
            )
            @ Q(Z, s * 0.133 * sin(p + s)),
        )
        key(
            f"Fringe.{s}",
            turn.inverted()
            @ Q(
                Y,
                -s
                * (
                    0.074
                    + 0.057 * sin(p + s)
                    + 0.051 * inhale
                    + 0.143 * vent
                    + 0.154 * trace
                ),
            )
            @ Q(X, -0.074 + 0.141 * step * cos(p) * s - 0.127 * hit),
        )
    for (e, s), (a, k, h, foot) in legs.items():
        phase = p + pi * (s * e < 0)
        lift = step * max(0, sin(phase)) ** 2
        to = (
            foot
            + 0.203 * step * cos(phase) * F
            + 0.143 * lift * Z
            + (0.201 * trace * Z - 0.106 * trace * Y if s == e == 1 else V((0, 0, 0)))
        )
        hock = Q(
            X,
            e
            * (
                0.316 * lift
                + 0.182 * kneel
                + 0.123 * inhale
                - 0.134 * vent
                + 0.041 * back
            ),
        )
        target = to - hock @ (foot - h)
        origin = chest + turn @ (a - chest) if e > 0 else a
        upper, lower, slide = solve(
            a, k, h, origin + offset, target, e * Y + 0.154 * s * X
        )
        base = turn if e > 0 else Q()
        key(f"Upper.{e}.{s}", base.inverted() @ upper, base.inverted() @ slide)
        key(f"Lower.{e}.{s}", upper.inverted() @ lower)
        key(f"Hock.{e}.{s}", lower.inverted() @ hock)
        key(f"Paw.{e}.{s}", hock.inverted())
    for j in range(5):
        key(
            tailname(j),
            Q(
                Z,
                0.181 * sin(p - 0.472 * j)
                + 0.141 * step * cos(p - j * 0.34)
                + 0.176 * inhale
                - 0.312 * vent
                + 0.117 * hit
                + 0.208 * trace * sin(3 * p - 0.43 * j),
            )
            @ Q(
                X,
                0.045 * sin(p - j * 0.423)
                + 0.027 * step
                + 0.084 * vent
                + 0.138 * kneel * (j == 0)
                + 0.144 * trace,
            ),
        )


bake(rig, tuple(counts.values()), pose)
