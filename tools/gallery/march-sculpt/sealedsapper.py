"""Sealed Sapper • Denied Ground. Blender 4.3 -- model.glb."""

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
    "Sealed Sapper", bpy.data.armatures.new("March deserters")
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
rng = random.Random(9521)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0.044, 1.248))
head = V((-0.048, -0.331, 1.872))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.114, 0.057, 1.113))
    knee = V((s * 0.149, -0.11 + s * 0.039, 0.593))
    ankle = V((s * 0.18, 0.048 + s * 0.093, 0.103))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle + 0.133 * F, f"Shin.{s}")
    shoulder = V((s * 0.242, -0.101, 1.707 + 0.034 * s))
    elbow = V((-0.362, -0.031, 1.065)) if s < 0 else V((0.439, 0.016, 1.467))
    wrist = V((-0.476, -0.408, 0.333)) if s < 0 else V((0.482, -0.184, 1.126))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist + 0.104 * F, "Root")
    joint(f"Hip.{s}", hip, hip - 0.236 * Z, "Root")
joint("Visor", head, head + 0.132 * F, "Head")
rigging = V((0, 0.172, 1.544))
joint("Standard", rigging, rigging + 0.938 * Z, "Chest")
flag = rigging + V((0.204, 0.121, 0.817))
joint("Tail", flag, flag - 0.664 * Z, "Standard")
handle = arms[1][2] + V((0.056, -0.064, -0.043))
joint("Shield", handle, handle + 0.217 * Z, "Hand.1")
page = arms[-1][2] + V((0, -0.143, -0.171))
joint("Order", page, page + 0.158 * F, "Root")
joint("Seal", page, page + 0.291 * F, "Root")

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
thread = finish("Blood thread", (0.146, 0.013, 0.002))
wax = finish("Sealing wax", (0.343, 0.019, 0.004), 0.111, 0.388)
fire = finish("Ember line", (0.971, 0.104, 0.006), glow=2.69)
leather = finish("Oiled leather", (0.072, 0.031, 0.014), 0.103, 0.521)
vellum = finish("Page edge", (0.612, 0.403, 0.269))
panel = mesh.front = finish("Marching linen", (0.4, 0.25, 0.161))
panel.use_nodes = True
tree = panel.node_tree
bs = tree.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.797
y, x = np.mgrid[0:tau:384j, 0:tau:384j]
noise = np.random.default_rng(77).normal(0.842, 0.091, x.shape)
for i in range(38):
    noise += 0.027 * np.cos(x * rand(-15, 15) + y * rand(-6, 6))
noise += 0.031 * np.sin(x * 138) * np.cos(y * 106)
rgba = np.ones((384, 384, 4), np.float32)
rgba[:, :, :3] = noise[:, :, None] * [0.937, 0.798, 0.681]
im = bpy.data.images.new("Stained twill", width=384, height=384)
im.pixels.foreach_set(rgba.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], bs.inputs["Base Color"])


def beam(p, q, d, r, w, m):
    axis = (q - p).normalized()
    v = axis.cross(Y if abs(axis.y) < 0.98 else X).normalized()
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


# A hammered shell with a quilt of wire sunk into shallow channels.
def shell(c, x, y, z, w, mat=lead, rings=5, count=9):
    def panelpoint(t, v):
        a = t * pi - pi * 0.5
        b = v * tau
        return c + (x * sin(b) - y * cos(b)) * cos(a) + z * sin(a)

    grid(22, 37, lambda t, v: (panelpoint(t, v), w, (t, v)), mat)
    for j in range(count):
        for s in sides:
            tube(
                lambda t: panelpoint(
                    t, j / count + s * (0.419 * t + 0.012 * sin(t * 19 + j))
                ),
                0.0014,
                w,
                edge,
                16,
                4,
            )
        for i in range(1, rings):
            u = i / rings
            bead(
                panelpoint(u, j / count + 0.419 * u + 0.012 * sin(u * 19 + j)),
                0.0042,
                w,
                leaf,
            )
    return panelpoint


def clasp(c, w, r):
    oval(c, r * X, 0.013 * Y, r * Z, black, w, 14, 9)
    ring(c, r * X, r * Z, 0.004, w, leaf)
    bead(c + 0.013 * F, 0.012, w, edge)


def capsule(p, q, r, w):
    d = (q - p).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    tube(
        lambda t: p.lerp(q, t),
        lambda t: r * (1 - 0.172 * cos(5 * pi * t)),
        w,
        leaf,
        13,
        10,
    )
    for u in [0.02, 0.167, 0.61, 0.873, 0.971]:
        ring(p.lerp(q, u), r * a, r * b, 0.004, w, rust if u == 0.61 else edge, 13, 5)
    for a in [p, q]:
        oval(a, r * X, r * Y, r * Z, edge, w, 11, 8)


# Opaque riveted helm, no painted face behind a front panel.
def bucket(t, v):
    a = tau * v
    x, y, z = profile(
        [
            (0.081, 0.08, -0.183),
            (0.119, 0.143, -0.151),
            (0.127, 0.156, -0.089),
            (0.129, 0.147, 0.032),
            (0.124, 0.141, 0.092),
            (0.086, 0.104, 0.147),
            (0.034, 0.046, 0.171),
            (0.001, 0.002, 0.177),
        ],
        t,
    )
    return head + Q(X, 0.201) @ V(
        (x * sin(a), -y * cos(a) - z * 0.174, z + 0.011 * cos(2 * a))
    )


grid(36, 58, lambda t, v: (bucket(t, v), H, (t, v)), lead)
for t in [0.069, 0.124, 0.534, 0.559, 0.766]:
    tube(lambda v: bucket(t, v), 0.0052, H, edge if t != 0.124 else rust, 47)
for i in range(14):
    for s in sides:
        tube(lambda t: bucket(t, i / 14 + 0.243 * s * t), 0.0017, H, edge, 18, 4)
    for t in [0.108, 0.542, 0.764, 0.831]:
        bead(bucket(t, i / 14), 0.0054, H, leaf)
w = group("Visor")


def visor(t, v):
    a = (2 * v - 1) * 1.612
    h = 0.126 + 0.401 * t + 0.064 * (1 - t) * abs(2 * v - 1)
    b = bucket(h, a / tau)
    return b + V(
        (
            0.011 * sin(a),
            -0.031 * cos(a) ** 2 - 0.013 * sin(pi * t) * cos(a),
            -0.059 * cos(a) * (1 - t),
        )
    )


grid(27, 49, lambda t, v: (visor(t, v), w, (t, v)), lead)
for t in [0.024, 0.931, 0.989]:
    tube(lambda v: visor(t, v), 0.005, w, edge if t > 0.04 else rust, 48)
for j in range(10):
    v = j / 9
    for s in sides:
        tube(
            lambda t: visor(t, max(0, min(1, v + 0.193 * s * (t - 0.5)))),
            0.0018,
            w,
            edge,
            15,
            4,
        )
    for t in [0.073, 0.481, 0.962]:
        bead(visor(t, v), 0.0052, w, leaf)
for s in sides:
    m = head + s * 0.13 * X
    oval(m, 0.022 * X, 0.052 * Y, 0.054 * Z, leather, H)
    ring(m + 0.017 * s * X, 0.046 * Y, 0.046 * Z, 0.005, H, edge)
    bead(m + 0.023 * s * X, 0.017, H, leaf)

    def slit(t):
        return visor(0.811 + 0.065 * t, 0.5 + s * (0.028 + 0.211 * t)) + 0.004 * F

    tube(slit, lambda t: 0.011 * (0.246 + sin(pi * t)), w, black, 21)
    tube(
        lambda t: slit(t) + 0.012 * F,
        lambda t: 0.0026 * sin(pi * t) ** 0.73,
        w,
        fire,
        19,
    )
    for j in range(4):
        v = 0.5 + s * (0.034 + j * 0.037)
        tube(lambda t: visor(0.159 + 0.194 * t, v) + 0.003 * F, 0.0034, w, black, 8)
    tube(lambda t: visor(t, 0.5 + s * 0.189) + 0.004 * F, 0.005, w, rust, 21)
    for i in range(8):
        bead(visor(0.051 + 0.121 * i, 0.5 + s * 0.189) + 0.007 * F, 0.006, w, leaf)
tube(lambda t: visor(t, 0.5) + 0.009 * F, 0.006, w, edge, 27)


def torsoPoint(t, v):
    a = tau * v
    r, d, y, z = profile(
        [
            (0.031, 0.034, 0.034, 0.914),
            (0.156, 0.153, 0.05, 1.022),
            (0.154, 0.143, 0.051, 1.183),
            (0.203, 0.168, 0.031, 1.425),
            (0.249, 0.207, -0.044, 1.614),
            (0.229, 0.197, -0.075, 1.729),
            (0.109, 0.124, -0.142, 1.787),
            (0.076, 0.094, -0.251, 1.844),
        ],
        t,
    )
    return V((r * sin(a), y - d * cos(a), z))


def garment(t):
    return mix("Root", "Chest", ease((t - 0.102) * 3.861))


grid(47, 61, lambda t, v: (torsoPoint(t, v), garment(t), (v, t)), lead)
for i in [0.063, 0.131, 0.673, 0.716, 0.789]:
    tube(lambda v: torsoPoint(i, v), 0.008, garment(i), edge, 61)
for i in range(24):
    v = i / 24
    tube(
        lambda t: torsoPoint(0.016 + 0.794 * t, v + 0.012 * sin(7 * t)),
        0.0021,
        lambda t: garment(0.016 + 0.794 * t),
        edge,
        23,
        4,
    )
# Rows of impressions left by the missing infantry.
for j in range(5):
    t = 0.252 + 0.079 * j
    for i in range(6):
        v = (i - 2.5 + j % 2 * 0.411) * 0.041
        a = tau * v
        d = sin(a) * X + cos(a) * F
        b = cos(a) * X + sin(a) * Y
        p = torsoPoint(t, v) + 0.008 * d
        w = garment(t)
        oval(p + 0.024 * Z, 0.009 * X, 0.009 * Y, 0.011 * Z, black, w, 7, 5)
        bead(p + 0.012 * d + 0.028 * Z, 0.0036, w, leaf)
        oval(p, 0.013 * b, 0.008 * d, 0.019 * Z, black, w, 9, 6)
        for s in sides:
            tube(
                lambda u: p + 0.009 * Z + s * b * (0.008 + 0.012 * u) - 0.025 * u * Z,
                0.004,
                w,
                black,
                4,
            )
            tube(
                lambda u: p - 0.013 * Z + s * b * (0.006 + 0.003 * u) - 0.025 * u * Z,
                0.004,
                w,
                black,
                4,
            )
for s in sides:
    # A closed harness wraps around to the backplate.
    def strap(t, v):
        a = s * (0.158 + 0.042 * (v - 0.5) - 0.146 * t)
        return torsoPoint(0.223 + 0.536 * t, a) + X * s * 0.006 + 0.009 * F

    grid(28, 5, lambda t, v: (strap(t, v), garment(0.223 + 0.536 * t), (t, v)), leather)
    for v in [0.056, 0.932]:
        tube(
            lambda t: strap(t, v),
            0.0026,
            lambda t: garment(0.223 + 0.536 * t),
            leaf,
            26,
        )
    for j in range(9):
        bead(strap(j / 9, 0.5), 0.006, garment(0.223 + 0.536 * j / 9), edge)
    p = legs[s][0]
    w = group(f"Hip.{s}")
    capsule(
        p + V((0.084 * s, -0.069, 0.052)), p + V((0.164 * s, -0.021, -0.093)), 0.037, w
    )
    for j in range(3):
        a = p + V((s * (0.074 + 0.02 * j), 0.081, -0.073 * j))
        oval(a, 0.069 * X, 0.115 * Y, 0.067 * Z, leather if j % 2 else lead, w)
        ring(a, 0.068 * X, 0.119 * Y, 0.005, w, edge)
    p = arms[s][0]
    arc(
        [
            torsoPoint(0.709, 0.308 * s) + 0.041 * Y,
            p + 0.088 * Y + 0.089 * Z,
            p + 0.053 * F + 0.067 * Z,
            torsoPoint(0.587, 0.117 * s) + 0.021 * F,
        ],
        0.036,
        torso,
        leather,
        22,
        9,
    )
    capsule(
        p + 0.067 * Z - 0.031 * s * X + 0.064 * Y,
        p + 0.097 * Z - 0.104 * s * X - 0.067 * Y,
        0.027,
        torso,
    )
oval(V((-0.03, -0.207, 1.766)), 0.124 * X, 0.172 * Y, 0.117 * Z, panel, torso)
for i in range(7):
    p = head + V((0.011, 0.073 + 0.014 * i, -0.078 - 0.007 * i))
    ring(p, 0.109 * X, 0.067 * Z, 0.006, torso, leather if i % 2 else edge, 29)
w = group("Hem")
for j in range(3):
    p = V((0, -0.086 - 0.013 * j, 1.084 - 0.067 * j))
    oval(p, 0.123 * X, 0.052 * Y, 0.082 * Z, lead, w)
    ring(p + 0.041 * F, 0.11 * X, 0.062 * Z, 0.005, w, edge)
    bead(p + 0.058 * F, 0.013, w, leaf)

w = group("Standard")
beam(rigging - 0.164 * X, rigging + 0.164 * X, 0.048, 0.035, w, leather)
for s in sides:
    a = rigging + V((s * 0.141, -0.032, -0.272))
    b = rigging + V((s * 0.204, 0.121, 0.817))
    tube(lambda t: a.lerp(b, t), 0.016, w, black, 12, 10)
    for j in [0.031, 0.133, 0.227, 0.348, 0.712, 0.761, 0.883, 0.931]:
        c = a.lerp(b, j)
        ring(c, 0.019 * X, 0.019 * Y, 0.005, w, leaf)
    shell(b, 0.035 * X, 0.036 * Y, 0.045 * Z, w, lead, 3, 6)
    tube(
        lambda t: b + (0.026 + 0.143 * t) * Z,
        lambda t: 0.036 * (1.003 - t),
        w,
        edge,
        11,
        6,
    )
    for j in range(3):
        p = b + 0.037 * Z + 0.012 * X * (j - 1) + 0.018 * F
        tube(lambda t: p.lerp(b + 0.164 * Z, t), 0.002, w, leaf, 5, 4)
    arc([a + 0.011 * Z, a + 0.117 * Y + 0.241 * Z, b - 0.672 * Z], 0.009, w, leather)


def sail(t, v):
    f = sin(pi * v)
    return rigging + V(
        (
            (v - 0.5) * 0.407 * (1 - 0.914 * t),
            0.119
            + 0.107 * t
            + f * (0.028 * sin(13 * t + 5 * v) + 0.008 * sin(57 * t - v)),
            0.8 - 0.677 * t - 0.119 * (1 - t) * f + 0.009 * sin(19 * v) * t,
        )
    )


grid(39, 37, lambda t, v: (sail(t, v), w, (2 * v, 2 * t)), panel)
for v in [0.013, 0.087, 0.506, 0.915, 0.989]:
    tube(lambda t: sail(t, v), 0.003, w, thread if v == 0.506 else edge, 33)
    for i in range(17):
        bead(sail(i / 17, v), 0.0041, w, leaf)
for j in range(5):
    tube(lambda v: sail(0.016 + 0.103 * j, v), 0.004, w, leather, 27)
clasp(sail(0.026, 0.5) + 0.007 * F, w, 0.027)
w = group("Tail")


def pennant(t, v):
    return flag + V(
        (
            0.392 * t + 0.136 * sin(pi * t) * (1 - v),
            0.022 + 0.267 * t + 0.032 * sin(8 * t + 8 * v),
            -0.041
            - 0.316 * v * (1 - 0.633 * t)
            - 0.608 * t
            + 0.036 * sin(v * 18) * t**5,
        )
    )


grid(31, 27, lambda t, v: (pennant(t, v), w, (v, 2 * t)), panel)
for i in [0.021, 0.189, 0.484, 0.926, 0.973]:
    tube(lambda t: pennant(t, i), 0.003, w, thread if i == 0.484 else edge, 27)
for i in range(28):
    a = pennant(0.98, i / 28)
    b = a + V((rand(0.03, 0.107), 0.022, rand(-0.114, -0.03)))
    arc([a, a.lerp(b, 0.6) + 0.019 * Y, b], 0.0018, w, vellum)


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


def sewn(fn, weights, n, offset):
    def seam(t, u=0):
        v = offset + 0.016 * sin(13 * t) + 0.041 * u
        return fn(t, v) + 0.002 * (fn(t, v) - fn(t, v + 0.5)).normalized()

    tube(lambda t: seam(t), 0.0031, weights, thread, 47)
    for i in range(n):
        t = (i + 0.346) / n
        tube(lambda u: seam(t + 0.004 * u, 2 * u - 1), 0.0024, weights(t), thread, 6, 4)
        for s in sides:
            bead(seam(t, s), 0.0035, weights(t), rust)


def greave(fn, w, b, e):
    def steel(t, v):
        u = b + (e - b) * t
        m = fn(u, v)
        d = (m - fn(u, v + 0.5)).normalized()
        return m + d * (0.017 + 0.009 * cos(t * tau) + 0.003 * sin(7 * tau * v))

    grid(19, 31, lambda t, v: (steel(t, v), w, (t, v)), lead)
    for t in [0.026, 0.082, 0.916, 0.971]:
        tube(lambda v: steel(t, v), 0.004, w, edge, 31)
    for i in range(10):
        for s in sides:
            tube(
                lambda t: steel(t, i / 10 + s * (0.2 * t + 0.019 * cos(17 * t + i))),
                0.0014,
                w,
                edge,
                19,
                4,
            )
        for t in [0.048, 0.501, 0.952]:
            bead(steel(t, i / 10), 0.0051, w, leaf)


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.081, 0.074, 0.066, 0.061, 0.053, 0.059, 0.043, 0.039, 0.042],
        lambda u, v: (v, 3 * u),
    )
    sewn(leg, lw, 44, 0.49)
    greave(leg, group(f"Thigh.{s}"), 0.079, 0.312)
    greave(leg, group(f"Shin.{s}"), 0.587, 0.799)
    for i in [0.442, 0.467, 0.892, 0.937]:
        tube(lambda v: leg(i, v), 0.009, lw(i), leather, 27)
        bead(leg(i, 0.516) + 0.008 * F, 0.009, lw(i), edge)

    def boot(t, v):
        a = tau * v
        q = 1 - 0.517 * t * t
        return h + V(
            (
                0.079 * sin(a) * q,
                -(0.162 * q * cos(a) + 0.063 - 0.044 * t),
                -0.1026 + 0.19 * t - 0.073 * t * max(0, cos(a)),
            )
        )

    grid(11, 34, lambda t, v: (boot(t, v), shoe, (t, v)), lead)
    oval(
        h - 0.065 * Y - 0.094 * Z,
        0.078 * X,
        0.164 * Y,
        0.0084 * Z,
        leather,
        shoe,
        24,
        8,
    )
    for j in [0.047, 0.117, 0.811]:
        tube(lambda t: boot(j, t), 0.005, shoe, edge, 31)
    for j in range(8):
        tube(lambda t: boot(t, j / 8), 0.002, shoe, edge)
    for j in range(5):
        tube(
            lambda t: boot(0.064 + 0.156 * j, 0.489 * (t - 0.5)),
            0.0039,
            shoe,
            black,
            24,
        )
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, armw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.064, 0.061, 0.059, 0.053, 0.051, 0.044, 0.04, 0.039, 0.038],
        lambda t, v: (v, t * 5),
    )
    sewn(sleeve, armw, 61 if s < 0 else 32, 0.508)
    shell(a, 0.117 * X, 0.137 * Y, 0.106 * Z, group(upper))
    shell(k, 0.089 * X, 0.104 * Y, 0.125 * Z, group(lower))
    for u in [0.351, 0.39, 0.591, 0.812, 0.924, 0.968]:
        tube(lambda t: sleeve(u, t), 0.009, armw(u), leather, 32)
        tube(lambda t: sleeve(u + 0.009, t), 0.004, armw(u), edge, 32)
        bead(sleeve(u, 0.44) + 0.008 * F, 0.008, armw(u), leaf)
    for j in [0.31, 0.731]:
        p = sleeve(j, 0.211 * s)
        capsule(
            p + 0.026 * X * s + 0.041 * Z, p + 0.027 * s * X - 0.041 * Z, 0.023, armw(j)
        )


def gauntlet(pts, w, r):
    arc(pts, r * 0.832, w, black, 14)
    for p, q in zip(pts, pts[1:]):
        d = (q - p).normalized()
        a = d.orthogonal().normalized()
        b = d.cross(a)
        tube(
            lambda t: p.lerp(q, t),
            lambda t: r * (1 + 0.116 * cos(tau * t)),
            w,
            lead,
            8,
            8,
        )
        for u in [0.09, 0.849]:
            ring(p.lerp(q, u), r * a, r * b, 0.002, w, edge, 11, 4)
        bead(q, r * 1.18, w, edge)


w = group("Hand.-1")
h = arms[-1][2]
p = h + 0.046 * F - 0.066 * Z
shell(p, 0.078 * X, 0.054 * Y, 0.093 * Z, w, lead, 3, 6)
for i in range(4):
    a = p + X * (0.044 - 0.03 * i) + 0.032 * F - 0.03 * Z
    b = page + (0.061 - 0.039 * i) * X + (0.073 - 0.027 * abs(1 - i)) * F + 0.024 * Z
    gauntlet(
        [a, a + 0.034 * F - 0.024 * Z, b - 0.034 * F + 0.012 * Z, b],
        w,
        0.016 - i * 0.00077,
    )
gauntlet(
    [
        p + 0.047 * X,
        p + 0.079 * X - 0.028 * Z,
        page + 0.109 * X + 0.026 * Y + 0.039 * Z,
        page + 0.129 * X + 0.006 * Y + 0.028 * Z,
    ],
    w,
    0.017,
)
w = group("Hand.1")
oval(handle - 0.033 * X + 0.033 * Y, 0.055 * X, 0.059 * Y, 0.071 * Z, lead, w)
for i in range(4):
    a = handle + (0.031 - 0.022 * i) * Z
    gauntlet(
        [
            a - 0.039 * X + 0.023 * Y,
            a - 0.034 * X + 0.029 * F,
            a + 0.003 * X + 0.048 * F,
            a + 0.034 * X + 0.023 * F,
            a + 0.029 * X + 0.014 * Y,
        ],
        w,
        0.012,
    )
gauntlet(
    [handle + 0.058 * Y, handle + 0.034 * X + 0.04 * Z, handle + 0.028 * Y + 0.051 * Z],
    w,
    0.014,
)

w = group("Shield")
tube(lambda t: handle + (0.269 * t - 0.134) * Z, 0.019, w, leather, 11, 9)
for s in sides:
    beam(
        handle + 0.119 * s * Z,
        handle + 0.119 * s * Z + 0.138 * F + 0.039 * X,
        0.019,
        0.024,
        w,
        leaf,
    )


def buckler(t, v):
    u = v * 2 - 1
    r = (0.014 + 0.229 * (t**0.734)) * (1 - 0.087 * t**8)
    z = -0.496 + 0.859 * t - 0.083 * abs(u) * t**7
    return handle + V(
        (
            0.057 + 0.819 * r * u,
            -0.103 + 0.578 * r * u - 0.081 * (1 - u * u) * sin(pi * t),
            z,
        )
    )


def inner(t, v):
    return buckler(t, v) + 0.037 * Y - 0.026 * X


for fn in [buckler, inner]:
    grid(29, 32, lambda t, v: (fn(t, v), w, (t, v)), lead if fn == buckler else leather)
    for v in [0.018, 0.496, 0.972]:
        tube(lambda t: fn(t, v), 0.007, w, edge, 27)
        for j in range(14):
            bead(fn((j + 0.3) / 14, v), 0.008, w, leaf)
for v in [0, 1]:
    grid(28, 3, lambda t, u: (buckler(t, v).lerp(inner(t, v), u), w, (t, u)), lead)
    grid(28, 3, lambda t, u: (buckler(v, t).lerp(inner(v, t), u), w, (t, u)), edge)
    tube(lambda t: buckler(v, t), 0.009, w, edge, 24)
for i in range(7):
    for s in sides:
        tube(
            lambda t: buckler(t, (i + 0.3) / 7 + 0.051 * sin(t * 32 + i) * s),
            0.002,
            w,
            edge,
            36,
        )
for t in [0.102, 0.396, 0.694, 0.929]:
    tube(lambda v: buckler(t, v), 0.004, w, rust, 28)
    for j in range(7):
        bead(buckler(t, j / 7), 0.005, w, leaf)
clasp(buckler(0.702, 0.5) + 0.011 * F, w, 0.043)

# The page stays against the long fingers until the wrist meets the floor.
w = group("Order")


def order(t, v):
    return page + V(
        (
            (v - 0.5) * 0.519 + 0.004 * sin(t * 18),
            (0.5 - t) * 0.386 + 0.011 * cos(16 * v),
            0.005 * sin(pi * v) * cos(3 * pi * t),
        )
    )


grid(27, 37, lambda t, v: (order(t, v), w, (t, v)), panel)
for i in [0, 0.052, 0.939, 1]:
    for fn in [lambda t: order(i, t), lambda t: order(t, i)]:
        tube(fn, 0.008, w, wax if i == 0 or i == 1 else rust, 29)
        for j in range(11):
            bead(fn(j / 11), 0.009, w, leaf)
for j in range(7):
    i = 0.136 + j * 0.083
    for k in range(11):
        v = 0.096 + k * 0.068
        tube(
            lambda t: order(i + 0.006 * cos(11 * t), v + 0.043 * t) + 0.003 * Z,
            0.0022,
            w,
            rust,
            5,
            4,
        )
oval(page + 0.183 * X + 0.064 * F + 0.007 * Z, 0.043 * X, 0.044 * Y, 0.012 * Z, wax, w)
ring(page + 0.183 * X + 0.064 * F + 0.019 * Z, 0.025 * X, 0.025 * Y, 0.002, w, leaf)
w = group("Seal")
# Broken circle with a gap on the safe side and a flaming border.
for j in range(3):

    def brand(t):
        a = 0.627 + t * 5.107
        r = 0.231 + j * 0.22 + 0.024 * sin(23 * a)
        return page + X * r * cos(a) + F * (r * sin(a) + 0.54) + Z * (0.021 + 0.013 * j)

    tube(brand, 0.009, w, fire, 99)
    for i in range(17):
        p = brand(i / 16)
        arc(
            [
                p,
                p + 0.073 * Z - 0.026 * X,
                p + 0.135 * Z + 0.03 * F,
                p + 0.213 * Z + 0.007 * X,
            ],
            lambda t: 0.016 * (1.003 - t) ** 0.73,
            w,
            fire,
            11,
            4,
        )
mesh.finish("Order in ash")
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
            - 0.329 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.168 * vent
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
        -0.097
        + 0.049 * breath
        - 0.148 * step * sin(p)
        + 0.326 * inhale
        + 0.358 * vent
        - 0.217 * hit
        - 0.223 * trace,
    ) @ Q(
        X,
        0.176
        + 0.043 * sin(p)
        + 0.07 * step
        - 0.214 * inhale
        + 0.514 * vent
        - 0.253 * hit
        + 0.153 * back
        - 0.197 * trace
        + 0.283 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.038
            + 0.083 * breath
            + 0.206 * inhale
            - 0.337 * vent
            + 0.086 * hit
            + 0.243 * trace,
        )
        @ Q(
            X,
            -0.061
            + 0.043 * cos(p)
            - 0.134 * inhale
            - 0.221 * vent
            - 0.172 * trace
            + 0.217 * bow,
        ),
    )
    key(
        "Visor",
        Q(
            X,
            -0.026
            + 0.017 * breath
            - 0.14 * inhale
            + 0.027 * vent
            - 0.187 * trace
            - 0.129 * hit,
        ),
    )
    key(
        "Standard",
        turn.inverted()
        @ Q(Z, 0.133 + 0.042 * breath + 0.067 * step - 0.183 * inhale + 0.167 * vent)
        @ Q(X, -0.123 + 0.051 * breath - 0.117 * step - 0.212 * vent - 0.121 * trace),
    )
    key(
        "Tail",
        Q(
            Y,
            -0.089 * breath
            + 0.143 * inhale
            - 0.299 * step
            - 0.551 * vent
            + 0.331 * hit
            - 0.149 * trace
            - 0.244 * bow,
        )
        @ Q(X, 0.13 * sin(p * 2) - 0.18 * step + 0.46 * vent - 0.44 * hit),
    )
    plant = cue(27, 40, 50, 66)
    stamp = cue(43, 49, 49.01, 62)
    leave = cue(49, 67, 78, 97)
    drop = cue(27, 40, 66, 89)
    center = V((-0.136, -1.165, 0.016))
    for s, (a, k, h) in arms.items():
        key(
            f"Hip.{s}",
            Q(
                Y,
                -s
                * (
                    0.022
                    + 0.019 * cos(p)
                    + 0.141 * step
                    + 0.11 * vent
                    + 0.127 * kneel
                    + 0.089 * hit
                    + 0.171 * trace
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                X,
                (
                    0.042 * breath
                    + 0.271 * step * sin(p)
                    + 0.277 * inhale
                    - 0.171 * trace
                    + 0.261 * hit
                )
                * (1 - plant),
            )
            disp = V(
                (
                    -0.014 * breath
                    - 0.057 * step
                    + 0.118 * inhale
                    - 0.129 * leave
                    - 0.081 * trace,
                    -0.037 * breath
                    - 0.173 * step * cos(p)
                    - 0.413 * inhale
                    - 0.188 * hit
                    - 0.296 * kneel
                    - 0.289 * trace,
                    0.036 * breath
                    + 0.174 * step
                    + 0.767 * inhale
                    + 0.34 * leave
                    + 0.279 * hit
                    + 0.923 * trace
                    + 0.163 * kneel,
                )
            )
            target = (h + disp).lerp(center - offset - (page - h), plant)
        else:
            hand = Q(
                Z,
                0.084
                + 0.071 * breath
                - 0.262 * inhale
                - 0.411 * vent
                - 0.552 * hit
                - 0.33 * kneel,
            ) @ Q(
                X,
                0.069
                + 0.061 * step
                + 0.169 * inhale
                + 0.129 * vent
                + 0.167 * hit
                + 0.214 * trace,
            )
            disp = V(
                (
                    0.016 * breath
                    + 0.036 * step
                    - 0.101 * inhale
                    + 0.151 * vent
                    - 0.214 * hit
                    - 0.069 * trace,
                    -0.017 * breath
                    + 0.076 * step * cos(p)
                    - 0.23 * inhale
                    + 0.133 * vent
                    - 0.379 * hit
                    - 0.26 * leave
                    - 0.336 * trace,
                    0.031 * breath
                    + 0.027 * step
                    + 0.398 * inhale
                    + 0.113 * vent
                    + 0.547 * hit
                    + 0.135 * leave
                    + 0.581 * trace
                    - 0.119 * kneel,
                )
            )
            target = h + disp
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.824 * X + 0.92 * Y - 0.251 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        if s > 0:
            key("Shield", Q())
        else:
            carry = target + hand @ (page - h)
            stay = cue(41, 49, 74, 89)
            key(
                "Order", hand.slerp(Q(), stay), carry.lerp(center - offset, stay) - page
            )
            key("Seal", Q(), center - offset - page)
            for bone, scale in [
                ("Seal", 0.0001 + stamp),
                ("Order", 1 - 0.9999 * cue(53, 65, 88, 94)),
            ]:
                b = rig.pose.bones[bone]
                b.scale = V((1, 1, 1)) * scale
                b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
