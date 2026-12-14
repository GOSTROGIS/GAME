"""Chain Stoker • Kilnforged. Blender 4.3 -- model.glb."""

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
    "Chain Stoker", bpy.data.armatures.new("Cinderward")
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
rng = random.Random(3213)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0.007, 1.351))
head = V((0.061, -0.099, 2.067))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
# A repeated pin pitch is more important than an exact cubic interpolant.
# Sample the guide, then place each hinge one step along the resulting tangent.
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.155, 0.03 + s * 0.046, 1.107))
    knee = V((s * 0.321, -0.094 + s * 0.066, 0.591))
    ankle = V((s * 0.358, 0.031 + s * 0.131, 0.134))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle + 0.213 * F, f"Shin.{s}")
    a = V((s * 0.318, -0.021, 1.714 - 0.031 * s))
    k = V((s * 0.521, -0.029, 1.327))
    h = V((s * 0.701, -0.216, 0.999 - 0.041 * s))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.118 * Z, "Root")
joint("Cowl", V((0, -0.038, 1.812)), V((0, -0.036, 1.951)), "Chest")
hook = arms[-1][2] + V((-0.017, -0.042, -0.114))
fork = arms[1][2] + V((0.017, -0.042, -0.114))
joint("Hook", hook, hook - 0.264 * Z, "Hand.-1")
joint("Rake", fork, fork - 0.286 * Z, "Hand.1")
joint("Jaw", hook - 0.218 * Z, hook - 0.463 * Z, "Hook")
joint("Ash", root - 0.228 * Z, root - 0.491 * Z, "Root")
joint("Flame", head, head + 0.121 * Z, "Head")
pin = V((-0.041, 0.159, 1.989))
pitch = 0.073
N = 45
restline = [
    pin,
    V((-0.391, 0.275, 2.145)),
    V((-0.33, 0.241, 2.312)),
    V((0.161, 0.178, 2.499)),
    V((0.712, 0.117, 2.331)),
    V((1.031, 0.053, 1.917)),
    V((0.952, -0.177, 1.487)),
    V((0.685, -0.441, 1.253)),
    V((0.617, -0.551, 0.889)),
]


def tension(guide):
    points = [path(guide, i / 80) for i in range(81)]
    points.append(points[-1] + 4 * (points[-1] - points[-2]).normalized())
    i = 1
    hinges = [guide[0]]
    frames = []
    previous = Y.copy()
    q = Q()
    for j in range(N):
        p = hinges[-1]
        while (points[i] - p).length < pitch:
            i += 1
        a = points[i - 1] - p
        d = (points[i] - points[i - 1]).normalized()
        c = d.dot(a)
        h = a + (sqrt(max(0, pitch * pitch + c * c - a.length_squared)) - c) * d
        h.normalize()
        q = previous.rotation_difference(h) @ q
        hinges.append(p + h * pitch)
        frames.append(q)
        previous = h
    return hinges, frames


chain, axes = tension(restline)
for j in range(N):
    joint(f"Link.{j}", chain[j], chain[j + 1], "Root")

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
black = finish("Recesses", (0.018, 0.012, 0.009), 0.371, 0.363)
lead = finish("Worn steel", (0.095, 0.084, 0.074), 0.781, 0.372)
edge = finish("Burnished rim", (0.425, 0.332, 0.225), 0.781, 0.332)
leaf = finish("Brass tack", (0.446, 0.22, 0.076), 0.713, 0.344)
rust = finish("Oxide", (0.133, 0.039, 0.015), 0.458, 0.554)
coals = finish("Coals", (0.348, 0.021, 0.004), glow=0.81)
fire = finish("Cinder", (0.997, 0.166, 0.008), glow=2.11)
heat = finish("White heat", (0.986, 0.602, 0.201), glow=2.69)
panel = mesh.front = finish("Hammer slag", (0.14, 0.102, 0.073), 0.655, 0.418)
panel.use_nodes = True
tree = panel.node_tree
bs = tree.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.503
bs.inputs["Metallic"].default_value = 0.701
y, x = np.mgrid[0:tau:384j, 0:tau:384j]
noise = np.random.default_rng(482).normal(0.59, 0.152, x.shape)
for i in range(46):
    noise += 0.021 * np.cos(x * round(rand(-22, 21)) + y * round(rand(-21, 23)))
rgba = np.ones((384, 384, 4), np.float32)
rgba[:, :, :3] = np.clip(noise[:, :, None] * [0.621, 0.523, 0.444], 0.02, 1)
im = bpy.data.images.new("Hammer scale", width=384, height=384)
im.pixels.foreach_set(rgba.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], bs.inputs["Base Color"])


def beam(p, q, d, r, w, m):
    axis = (q - p).normalized()
    v = axis.cross(Y if abs(axis.y) < 0.98 else Z).normalized()
    b = axis.cross(v).normalized()
    outline = [
        (-0.83, -1),
        (0.83, -1),
        (1, -0.83),
        (1, 0.83),
        (0.83, 1),
        (-0.83, 1),
        (-1, 0.83),
        (-1, -0.83),
        (-0.83, -1),
    ]

    def section(u, t):
        l = [0, 0.01, 0.04, 0.96, 0.99, 1][round(5 * u)]
        k = [0.001, 0.93, 1, 1, 0.93, 0.001][round(5 * u)]
        a, c = outline[round(8 * t)]
        return p.lerp(q, l) + k * (a * d * v + c * r * b)

    grid(5, 8, lambda u, t: (section(u, t), w, (u, t)), m)


def cylinder(a, b, r, w, m, n=21):
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def face(t, v):
        k = [0.001, 0.928, 1, 1, 0.928, 0.001][round(5 * t)]
        h = [0, 0.009, 0.048, 0.952, 0.991, 1][round(5 * t)]
        return a.lerp(b, h) + k * r * (x * cos(v * tau) + y * sin(v * tau))

    grid(5, n, lambda t, v: (face(t, v), w, (t, v)), m)


def course(a, b, r, w, n=12, layers=4, grate=False):
    d = (b - a).normalized()
    x = (X - X.dot(d) * d).normalized()
    y = d.cross(x)
    length = (b - a).length

    def skin(t, v, off=0):
        angle = tau * v
        return a.lerp(b, t) + (r + off) * (x * sin(angle) - y * cos(angle))

    cylinder(a, b, 0.769 * r, w, black)
    for k in range(layers):
        for i in range(n):
            if grate and ((i - n // 2) % n in [0, 1, n - 1]) and 0 < k < layers - 1:
                continue
            if grate and i in [0, 1, n - 1] and k == layers // 2:
                continue
            off = rand(-0.006, 0.004)

            def tile(t, v):
                border = [0, 0.038, 0.095, 0.905, 0.962, 1]
                u = border[round(5 * t)]
                rise = off - 0.009 * (abs(2 * v - 1) ** 8 + abs(2 * t - 1) ** 6)
                return skin(
                    (k + 0.029 + 0.942 * u + 0.036 * sin(5 * v + i)) / layers,
                    (i + 0.026 + 0.948 * v + 0.47 * (k % 2) + 0.016 * sin(5 * t + i))
                    / n,
                    rise,
                )

            grid(
                5,
                5,
                lambda t, v: (tile(t, v), w, (t, v)),
                panel if rand(0, 1) > 0.13 else lead,
            )
    for t in [0.042, 0.956]:
        tube(lambda v: skin(t, v), 0.016, w, black, 43, 6)
        for f in [-1, 1]:
            tube(lambda v: skin(t + 0.041 * f, v, 0.01), 0.004, w, edge, 37, 5)
        for j in range(n):
            bead(skin(t, j / n, 0.016), 0.0068, w, leaf)
    for j in range(5):
        v = 0.2 * j
        beam(skin(0.037, v, 0.009), skin(0.969, v, 0.009), 0.009, 0.009, w, lead)
        for u in [0.097, 0.488, 0.917]:
            bead(skin(u, v, 0.017), 0.005, w, leaf)
    if grate:
        cylinder(a.lerp(b, 0.16), a.lerp(b, 0.86), 0.865 * r, w, coals, 28)
        for s in [0, 0.5]:
            for j in range(-3, 4):
                v = s + j / (n * 2.49)
                beam(skin(0.147, v), skin(0.832, v), 0.008, 0.009, w, black)
                arc(
                    [
                        skin(0.34, v + 0.013, -0.018),
                        skin(0.52, v + 0.014, -0.016),
                        skin(0.674 + rand(-0.087, 0.054), v + 0.013, -0.027),
                    ],
                    0.006,
                    w,
                    fire,
                )
    return skin


def hinge(p, x, r, w):
    cylinder(p - 0.043 * x, p + 0.043 * x, r, w, black, 17)
    for s in sides:
        a = p + 0.046 * s * x
        cylinder(a - 0.008 * x, a + 0.008 * x, 0.861 * r, w, edge, 16)
        cylinder(a - 0.012 * x, a + 0.012 * x, 0.616 * r, w, lead, 11)
        cylinder(a - 0.016 * x, a + 0.016 * x, 0.231 * r, w, leaf, 6)


# Roller chain side plates and actual pin crosspieces.
def link(a, b, x, w, scale=1, glimmer=False):
    d = (b - a).normalized()
    x = (x - x.dot(d) * d).normalized()
    c = (a + b) * 0.5
    y = d.cross(x)
    cylinder(a - 0.027 * x * scale, a + 0.027 * x * scale, 0.021 * scale, w, black, 10)
    for s in sides:
        v = 0.026 * s * x * scale

        # Two chamfered plates, each with its own raised pin head.
        def side(t, u):
            m = sin(u * tau)
            return (
                c
                + v
                + x * scale * 0.005 * (2 * t - 1)
                + d * (0.47 * (b - a).length + 0.013 * scale) * cos(u * tau)
                + y * (0.023 * scale * m * (1.231 - 0.633 * m * m))
            )

        grid(2, 13, lambda t, u: (side(t, u), w, (t, u)), lead)
        ring(a + v, 0.019 * y * scale, 0.019 * d * scale, 0.005 * scale, w, edge, 11, 4)
        cylinder(a + v, a + 1.431 * v, 0.011 * scale, w, leaf, 7)
        beam(a + v, b + v, 0.012 * scale, 0.007 * scale, w, panel)
    beam(a, b, 0.014 * scale, 0.02 * scale, w, lead)
    if glimmer:
        bead(c + 0.015 * y, 0.009, w, fire)


p = head
axis = V((0.237, -0.131, 1)).normalized()
visor = course(p - 0.148 * axis, p + 0.156 * axis, 0.139, H, 13, 6, True)
cylinder(p + 0.151 * axis, p + 0.169 * axis, 0.137, H, panel, 28)
for j in range(6):
    t = j * tau / 6
    x = V((1, 0, -0.237)).normalized()
    y = axis.cross(x).normalized()
    a = p + 0.172 * axis
    beam(a, a + 0.119 * (cos(t) * x + sin(t) * y), 0.008, 0.007, H, lead)
    bead(a + 0.099 * (cos(t) * x + sin(t) * y), 0.007, H, edge)
for s in sides:
    a = visor(0.276, 0, 0.024)
    b = visor(0.631, 0.127 * s, 0.014)
    q = visor(0.577, 0.017 * s, 0.019)
    arc([a, q, b], 0.016, H, black)
    arc([a + 0.016 * F, q + 0.016 * F, b + 0.014 * F], 0.006, group("Flame"), fire)
    bead(q + 0.02 * F, 0.008, group("Flame"), heat)
    arc(
        [a, visor(0.34, 0.093 * s, 0.029), visor(0.471, 0.166 * s, 0.013)],
        0.011,
        H,
        edge,
    )
    hinge(p + 0.137 * s * X, X, 0.057, H)

p = V((0, -0.013, 1.568))
course(
    p + V((-0.071, -0.027, -0.184)),
    p + V((0.036, 0.014, 0.187)),
    0.226,
    torso,
    19,
    5,
    True,
)
course(V((0, 0, 0.993)), V((0.023, 0, 1.223)), 0.216, waist, 17, 4, True)
course(
    root - 0.46 * Z - 0.049 * F,
    root - 0.247 * Z + 0.059 * F,
    0.169,
    group("Ash"),
    14,
    4,
    True,
)
for z, w in [
    (1.217, waist),
    (1.397, torso),
    (1.73, torso),
    (0.799, group("Ash")),
    (0.998, waist),
]:
    p = V((0, 0, z))
    for j in range(3):
        ring(
            p, 0.135 * X + 0.019 * j * X, 0.135 * Y + 0.019 * j * Y, 0.009, w, black, 26
        )
    for j in range(10):
        d = X * cos(tau * j / 10) + Y * sin(tau * j / 10)
        beam(p + 0.079 * d, p + 0.168 * d, 0.009, 0.009, w, lead)
# Deep grate at the collar and a receiver on the rear flue.
c = V((0.021, -0.031, 1.841))
cylinder(c - 0.149 * Z, c + 0.132 * Z, 0.107, torso, coals)
for j in range(5):
    ring(c + (0.088 - 0.039 * j) * Z, 0.119 * X, 0.119 * Y, 0.008, torso, black, 29)
w = group("Cowl")
for j in range(8):
    r = 0.148 + 0.027 * j
    ring(c - 0.023 * j * Z, r * X, r * Y, 0.011, w, lead, 49, 6)
for i in range(24):
    a = tau * i / 24
    d = X * sin(a) + F * cos(a)
    p = c + 0.142 * d
    q = c + 0.356 * d - 0.167 * Z
    beam(p, q, 0.012, 0.011, w, black)
    for j in range(3):
        bead(p.lerp(q, 0.428 * j) + 0.011 * Z, 0.007, w, leaf)
cylinder(pin - 0.107 * Y, pin + 0.023 * Y, 0.078, torso, lead)
hinge(pin, X, 0.053, torso)
for s in sides:
    p = legs[s][0]
    hinge(p + 0.045 * s * X, X, 0.076, waist)
    a = arms[s][0]
    cylinder(0.42 * a + 0.58 * V((0, 0, 1.718)), a + 0.028 * s * X, 0.077, torso, lead)
    oval(a, 0.143 * X, 0.148 * Y, 0.139 * Z, panel, group(f"Arm.{s}"), 22, 15)
    for j in range(6):
        r = 0.118 + 0.018 * sin(j * 0.61)
        ring(a + 0.031 * (j - 2) * X, r * Y, r * Z, 0.007, group(f"Arm.{s}"), lead, 23)
    hinge(a + 0.087 * s * X, X, 0.113, group(f"Arm.{s}"))
    for i in range(9):
        d = F * cos(i * tau / 9) + Z * sin(i * tau / 9)
        bead(a + 0.135 * s * X + 0.086 * d, 0.008, group(f"Arm.{s}"), leaf)

for s in sides:
    a, k, h = legs[s]
    upper, lower, shoe = group(f"Thigh.{s}"), group(f"Shin.{s}"), group(f"Foot.{s}")
    course(a, k, 0.074, upper, 9, 5)
    for d in [X, Y, F]:
        beam(a + 0.064 * d, k + 0.064 * d, 0.009, 0.011, upper, edge)
    hinge(k, X, 0.092, lower)
    course(h, k, 0.139, lower, 14, 6)
    for d in [X, Y, F]:
        beam(h + 0.144 * d, k + 0.144 * d, 0.011, 0.01, lower, lead)
    # A two-toe block sole bevelled all around its footprint.
    beam(
        h + 0.112 * Y - 0.074 * Z, h - 0.202 * Y - 0.074 * Z, 0.142, 0.0595, shoe, black
    )
    for j in sides:
        p = h + 0.076 * j * X
        beam(
            p + 0.144 * Y - 0.069 * Z,
            p + 0.349 * F - 0.069 * Z,
            0.071,
            0.0646,
            shoe,
            panel,
        )
        for n in range(4):
            q = p + F * (0.079 + n * 0.069)
            beam(q + 0.064 * X, q - 0.064 * X, 0.011, 0.026, shoe, lead)
            for f in sides:
                bead(q + 0.053 * X * f + 0.014 * Z, 0.005, shoe, leaf)
        beam(
            p + 0.335 * F - 0.028 * Z,
            p + 0.011 * Y + 0.076 * Z,
            0.058,
            0.028,
            shoe,
            panel,
        )
    cylinder(h - 0.092 * Z, h + 0.047 * Z, 0.145, shoe, lead)
    ring(h + 0.02 * Z, 0.145 * X, 0.145 * Y, 0.011, shoe, edge)
    a, k, h = arms[s]
    upper, lower = group(f"Arm.{s}"), group(f"Forearm.{s}")
    course(a, k, 0.069, upper, 8, 5)
    course(k, h, 0.103, lower, 11, 4)
    hinge(k, X, 0.083, lower)
    for j in [-1, 1]:
        p = a + 0.077 * j * X
        arc([p, p.lerp(k, 0.68) + 0.06 * s * X, k + 0.094 * j * X], 0.014, upper, lead)
        p = k + 0.093 * j * X
        arc([p, p.lerp(h, 0.65) + 0.056 * s * X, h + 0.121 * j * X], 0.009, lower, edge)

for s in sides:
    a, k, h = arms[s]
    p = hook if s < 0 else fork
    w = group(f"Hand.{s}")
    oval(h - 0.051 * Z, 0.088 * X, 0.07 * Y, 0.109 * Z, panel, w)
    for j in range(4):
        b = p + X * (0.042 - j * 0.028)
        q = b + 0.046 * F
        arc(
            [b + 0.072 * Z, q + 0.038 * Z, q, q + 0.027 * Y - 0.018 * Z],
            0.017,
            w,
            black,
            13,
        )
        for t in [0, 0.029]:
            bead(q + t * Z, 0.019, w, lead)
    arc(
        [h, h + 0.082 * X * s + 0.046 * F, p + 0.056 * X * s + 0.04 * F], 0.026, w, edge
    )
w = group("Hook")
pivot = hook - 0.218 * Z
beam(hook + 0.056 * Z, pivot, 0.038, 0.041, w, panel)
hinge(pivot, Y, 0.069, w)
for s in sides:
    v = group("Jaw") if s < 0 else w

    def beak(t):
        return pivot + V((s * (0.032 + 0.091 * sin(pi * t) - 0.019 * t), 0, -0.246 * t))

    tube(beak, lambda t: 0.042 * (1.008 - t) ** 0.661, v, panel, 24, 8)
    tube(
        lambda t: beak(t) + F * 0.034 * (1.01 - t) ** 0.721,
        lambda t: 0.004 * (1 - t),
        v,
        edge,
        21,
    )
w = group("Rake")
q = fork + V((0.023, -0.053, -0.231))
arc([fork + 0.047 * Z, fork + 0.019 * X - 0.097 * Z, q], 0.03, w, panel, 16, 9)
for j in range(6):
    ring(fork.lerp(q, (j + 0.5) / 6), 0.032 * X, 0.032 * Y, 0.005, w, lead)
hinge(q, Y, 0.053, w)
beam(q - 0.164 * X, q + 0.164 * X, 0.038, 0.033, w, panel)
for j in [-3, -1, 1, 3]:
    p = q + 0.049 * j * X
    tube(
        lambda t: p + V((0.006 * j * t, -0.047 * t * t, -0.253 * t)),
        lambda t: 0.029 * (1.011 - t) ** 0.49,
        w,
        panel,
        11,
        6,
    )
    bead(p + 0.036 * F, 0.011, w, edge)

# A second, captive drive feeds the two chambers from the bottom up.
for s in sides:
    for i in range(8):
        p = V((-0.028 + 0.012 * s, 0.136 * s, 0.974 + 0.065 * i))
        link(p, p + 0.065 * Z, X, mix("Root", "Chest", ease((i - 3) / 4)), 0.829, True)
for j in range(3):
    p = V((0, -0.036, 0.791 + 0.065 * j))
    link(p, p + 0.065 * Z, X, group("Ash"), 0.948)
w = group("Hem")


def belt(t):
    return path(
        [
            V((0.012, -0.013, 0.718)),
            V((0.021, -0.038, 0.364)),
            V((0.083, 0.034, 0.257)),
            V((0.184, 0.013, 0.337)),
            V((0.216, 0.036, 0.819)),
            V((0.192, 0.024, 1.036)),
        ],
        t,
    )


for i in range(22):
    link(belt(i / 22), belt((i + 1) / 22), X, w, 0.726)

for j in range(N):
    w = group(f"Link.{j}")
    link(chain[j], chain[j + 1], axes[j] @ X, w, 1, True)
p = chain[-1]
d = (chain[-1] - chain[-2]).normalized()
cylinder(p, p + 0.066 * d, 0.048, w, panel)
tube(
    lambda t: p + (0.056 + 0.148 * t) * d, lambda t: 0.052 * (1.001 - t), w, lead, 9, 7
)
mesh.finish("The last firing")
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
            - 0.154 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.038 * inhale
            - 0.092 * vent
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
    key(
        "Hem",
        Q(
            Y,
            0.041 * breath
            + 0.091 * step
            + 0.108 * vent
            - 0.114 * inhale
            + 0.126 * hit
            - 0.096 * trace,
        ),
    )
    turn = Q(
        Z,
        -0.136
        + 0.036 * breath
        - 0.111 * step * sin(p)
        - 0.431 * inhale
        + 0.512 * vent
        - 0.258 * hit
        + 0.235 * trace,
    ) @ Q(
        X,
        0.042
        + 0.03 * sin(p)
        + 0.079 * step
        - 0.139 * inhale
        + 0.254 * vent
        - 0.227 * hit
        + 0.123 * back
        - 0.137 * trace
        + 0.271 * kneel,
    )
    key("Chest", turn)
    key(
        "Cowl",
        Q(
            Y,
            0.033 * breath + 0.069 * step - 0.087 * inhale + 0.089 * vent - 0.093 * hit,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.071
            + 0.092 * breath
            + 0.193 * inhale
            - 0.351 * vent
            + 0.117 * hit
            + 0.271 * trace,
        )
        @ Q(
            X,
            -0.018
            + 0.031 * cos(p)
            + 0.056 * inhale
            - 0.05 * vent
            - 0.184 * trace
            + 0.178 * bow,
        ),
    )
    key(
        "Flame",
        Q(X, 0.032 * sin(7 * p) + 0.059 * inhale - 0.073 * vent - 0.091 * trace),
    )
    key(
        "Ash",
        Q(X, 0.184 + 0.053 * sin(p) + 0.147 * step - 0.146 * vent + 0.112 * trace)
        @ Q(Z, 0.146 * breath + 0.269 * inhale - 0.337 * vent),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        hand = Q(
            Y,
            -s
            * (
                0.066 * breath
                + 0.229 * inhale
                + 0.216 * step
                + 0.081 * hit
                - 0.07 * trace
            ),
        ) @ Q(
            X,
            -0.103
            + 0.056 * breath
            - 0.209 * step * cos(p) * s
            - 0.416 * inhale
            - 0.64 * vent
            - 0.434 * hit
            - 0.411 * kneel
            - (1.694 if s < 0 else 0.416) * trace,
        )
        target = h + V(
            (
                s
                * (
                    0.021 * breath
                    + 0.059 * step
                    + 0.092 * inhale
                    + 0.15 * vent
                    + 0.078 * hit
                    + 0.113 * trace
                ),
                0.036 * breath
                + 0.213 * step * cos(p) * s
                + 0.108 * inhale
                - 0.393 * vent
                - 0.136 * hit
                - 0.183 * kneel
                - (0.263 if s < 0 else 0.149) * trace,
                0.011 * breath
                + 0.037 * step
                + 0.471 * inhale
                + 0.192 * vent
                + 0.159 * hit
                + 0.063 * kneel
                + (0.867 if s < 0 else 0.216) * trace,
            )
        )
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.682 * X + 0.93 * Y - 0.241 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        if s > 0:
            key("Rake", Q())
        else:
            key("Hook", Q())
            key(
                "Jaw",
                Q(
                    Y,
                    0.079
                    + 0.045 * breath
                    + 0.341 * inhale
                    + 0.146 * hit
                    + 0.372 * trace
                    + 0.076 * sin(7 * p) * trace,
                ),
            )
    # The receiver moves with the shoulder block. A set of guide curves
    # describes the wind, the launch and the return. Constrain all pin
    # distances before keying the local transform of each rigid link.
    mount = chest + turn @ (pin - chest)
    lash = [
        pin,
        V((-0.196, 0.298, 2.312)),
        V((-0.242, 0.209, 2.573)),
        V((-0.094, -0.168, 2.508)),
        V((-0.063, -0.571, 2.437)),
        V((-0.074, -1.212, 2.201)),
        V((-0.097, -1.715, 1.808)),
        V((-0.116, -2.338, 1.266)),
        V((-0.117, -2.811, 0.921)),
    ]
    guide = []
    for i, v in enumerate(restline):
        u = i / 8
        swing = Q(
            Z,
            0.143 * breath
            + 0.094 * step
            - 0.638 * inhale
            + 0.322 * hit
            - 0.276 * trace
            - 0.265 * bow,
        ) @ (v - pin)
        drag = (
            V(
                (
                    0.068 * sin(9 * u + 2 * p) + 0.166 * inhale + 0.287 * step,
                    0.083 * cos(7 * u + 2 * p) + 0.283 * inhale + 0.186 * hit,
                    0.147 * cos(10 * u + p)
                    + 0.291 * inhale
                    + 0.233 * trace
                    + 0.063 * step,
                )
            )
            * u
        )
        d = (swing + drag).lerp(lash[i] - pin, cue(25 + 11 * u, 49, 49.01, 73 + 12 * u))
        guide.append(mount + d)
    nodes, rot = tension(guide)
    for j in range(N):
        key(f"Link.{j}", rot[j] @ axes[j].inverted(), nodes[j] - chain[j])


bake(rig, tuple(counts.values()), pose)
