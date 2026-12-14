"""Drawerling • Grid Slide. Blender 4.3 -- model.glb."""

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
    "Drawerling", bpy.data.armatures.new("Graven March")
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
rng = random.Random(4410)
rand = rng.uniform
root = V((0, 0, 0.358))
head = V((0, -0.771, 0.691))
bones["Root"].head = root
bones["Root"].tail = root + 0.331 * Z
joint("Chest", root, root + 0.496 * Z, "Root")
joint("Head", head, head + 0.209 * F, "Chest")
joint("Pull", head + 0.063 * F, head + 0.203 * F, "Head")
for j in range(5):
    p = head + 0.211 * (j - 2) * X + 0.131 * Z
    joint(f"Label.{j}", p, p + 0.127 * F, "Head")
casters = {}
for s in sides:
    for e in sides:
        c = V((s * 0.633, e * 0.673, 0.1474))
        casters[s, e] = c
        joint(f"Wheel.{s}.{e}", c, c + 0.121 * X, "Root")
        for j in range(5):
            q = c + (0.043 * (j - 2)) * X + 0.112 * Z
            joint(f"Finger.{s}.{e}.{j}", q, q + 0.154 * F, "Root")
        p = V((s * 0.731, e * 0.794, 0.012))
        joint(f"Grid.{s}.{e}", p, p + 0.201 * s * X, "Root")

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


def plank():
    m = finish("Ledger ash", (0.114, 0.063, 0.039), 0.131, 0.613)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.612
    bs.inputs["Metallic"].default_value = 0.229
    im = bpy.data.images.new("The unclaimed", width=512, height=512)
    y, x = np.mgrid[:512, :512] / 512
    q = (
        y
        + 0.021 * np.cos(x * 8)
        + 0.014 * np.sin(21 * y + 12 * x)
        + 0.013 * np.cos(41 * y - 7 * x)
    )
    seed = np.random.default_rng(811)
    f = (
        0.694
        + 0.074 * np.sin(471 * q)
        + 0.067 * np.cos(147 * q)
        + 0.071 * np.cos(946 * q)
    )
    f += seed.normal(0.0, 0.061, x.shape)
    for j in range(521):
        a, b = seed.random(2)
        f += 0.747 * np.exp(-(((x - a) / 0.031) ** 2 + ((y - b) / 0.0013) ** 2))
    rgba = np.ones((512, 512, 4), np.float32)
    rgba[:, :, :3] = np.clip(f[:, :, None] * (0.309, 0.246, 0.193), 0.024, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = plank()
paper = finish("Label", (0.454, 0.361, 0.242), 0.079, 0.718)
bone = finish("Bone rail", (0.533, 0.436, 0.314), 0.179, 0.491)
gold = finish("Furniture brass", (0.224, 0.127, 0.057), 0.761, 0.387)
ink = finish("Seal", (0.018, 0.027, 0.071), 0.513, 0.19)
knob = finish("Polished knob", (0.366, 0.209, 0.072), 0.841, 0.293)
chalk = finish("Chalk", (0.713, 0.634, 0.548), rough=0.81)
tar = finish("Tar", (0.021, 0.014, 0.009), 0.219, 0.589)
ivory = finish("Finger", (0.412, 0.319, 0.199), 0.141, 0.46)
W = group("Chest")
H = group("Head")
R = group("Root")


def block(p, x, y, z, m=panel, w=W):
    # Side panels receive different grain origins.
    for a, b, c in [(x, y, z), (z, x, y), (y, z, x)]:
        for s in sides:
            j = rand(0.001, 0.087)
            base = len(mesh.faces)
            grid(
                1,
                1,
                lambda t, v: (
                    p + c * s + (2 * v - 1) * a + (2 * t - 1) * s * b,
                    w,
                    (j + 0.901 * v, j + 0.901 * t),
                ),
                m,
            )
            mesh.flat.add(base)


def panelrim(p, x, y, w, r=0.006):
    for s in sides:
        arc([p + s * x - y, p + s * x + y], r, w, gold, 5)
        arc([p + s * y - x, p + s * y + x], r, w, gold, 5)
        for v in sides:
            bead(p + 0.962 * s * x + 0.953 * v * y, 0.009, w, knob)


# Paired sidewalls leave a real cavity behind the inventory drawer.
for z in [0.391, 0.943]:
    block(z * Z, 0.759 * X, 0.789 * Y, 0.052 * Z, bone)
    for s in sides:
        p = z * Z + 0.789 * s * Y
        panelrim(p, 0.759 * X, 0.051 * Z, W)
        panelrim(z * Z + 0.759 * s * X, 0.788 * Y, 0.051 * Z, W)
        for t in [-0.677, 0, 0.677]:
            block(p + t * X, 0.029 * X, 0.014 * Y, 0.061 * Z, gold)
            bead(p + t * X + 0.017 * s * Y, 0.011, W, knob)
            block(z * Z + t * Y + 0.759 * s * X, 0.014 * X, 0.029 * Y, 0.061 * Z, gold)
            bead(z * Z + t * Y + 0.779 * s * X, 0.011, W, knob)
    for i in range(57):
        t = rand(-0.661, 0.661)
        p = z * Z + 0.791 * F + t * X
        arc(
            [p + 0.041 * Z, p + 0.017 * Z + 0.013 * X, p + 0.009 * Z + 0.007 * X],
            0.0016,
            W,
            gold,
            5,
            4,
        )
block(0.674 * Z + 0.733 * Y, 0.699 * X, 0.034 * Y, 0.231 * Z)
panelrim(0.674 * Z + 0.768 * Y, 0.681 * X, 0.211 * Z, W)
for s in sides:
    block(0.672 * Z + 0.687 * s * X, 0.057 * X, 0.759 * Y, 0.233 * Z)
    panelrim(0.672 * Z + 0.747 * s * X, 0.714 * Y, 0.217 * Z, W)
    for t in [-0.487, 0.473]:
        p = 0.674 * Z + 0.754 * s * X + t * Y
        block(p, 0.017 * X, 0.024 * Y, 0.227 * Z, gold)
        for i in range(4):
            bead(p + 0.021 * s * X + (0.193 - 0.129 * i) * Z, 0.009, W, knob)
    p = V((s * 0.764, 0.117, 0.59))
    ring(p, 0.059 * Y, 0.059 * Z, 0.009, W, gold)
    bead(p, 0.021, W, knob)
    arc(
        [p, p + 0.036 * s * X - 0.029 * Z, p + 0.031 * s * X - 0.147 * Z],
        0.009,
        W,
        gold,
    )
    for e in sides:
        p = V((s * 0.693, e * 0.737, 0.669))
        block(p, 0.063 * X, 0.059 * Y, 0.324 * Z, gold)
        for i in [-1, 1]:
            q = p + 0.281 * i * Z
            block(q, 0.082 * X, 0.077 * Y, 0.069 * Z, gold)
            panelrim(q + 0.079 * e * Y, 0.063 * X, 0.057 * Z, W)
            bead(q + 0.083 * e * Y, 0.019, W, knob)
        oval(p + 0.061 * e * Y, 0.041 * X, 0.034 * Y, 0.129 * Z, ink, W, 9, 6)
        ring(p + 0.064 * e * Y, 0.044 * X, 0.123 * Z, 0.008, W, knob, 29)
        bead(p + 0.359 * Z, 0.031, W, knob)
for j in range(7):
    t = (j - 3) * 0.203
    block(0.999 * Z + t * X, 0.099 * X, 0.726 * Y, 0.007 * Z, bone)
    arc(
        [
            1.007 * Z + t * X - 0.099 * X - 0.713 * Y,
            1.007 * Z + t * X - 0.099 * X + 0.713 * Y,
        ],
        0.003,
        W,
        gold,
    )
for j in range(83):
    p = V((rand(-0.71, 0.71), rand(-0.695, 0.695), 1.007))
    arc([p, p + 0.017 * X + 0.017 * Y, p + 0.039 * Y], 0.0013, W, gold, 4, 4)

block(head, 0.587 * X, 0.053 * Y, 0.146 * Z, panel, H)
panelrim(head + 0.056 * F, 0.579 * X, 0.139 * Z, H, 0.011)
panelrim(head + 0.055 * F, 0.553 * X, 0.119 * Z, H, 0.003)
block(head + 0.661 * Y - 0.141 * Z, 0.567 * X, 0.659 * Y, 0.023 * Z, panel, H)
for s in sides:
    block(head + 0.674 * Y + s * 0.551 * X, 0.018 * X, 0.646 * Y, 0.143 * Z, panel, H)
    arc(
        [head + s * 0.553 * X + 0.132 * Z, head + s * 0.553 * X + 0.132 * Z + 1.32 * Y],
        0.009,
        H,
        gold,
    )
block(head + 1.312 * Y, 0.567 * X, 0.019 * Y, 0.143 * Z, panel, H)
p = head + 0.066 * F
for r in [0.047, 0.065, 0.079]:
    ring(p, r * X, r * Z, 0.007, H, gold)
pw = group("Pull")
arc([p, p + 0.109 * F], 0.027, pw, gold)
oval(p + 0.123 * F, 0.067 * X, 0.041 * Y, 0.067 * Z, knob, pw, 22, 14)
for i in range(13):
    a = i * tau / 13
    arc(
        [
            p + 0.106 * F + 0.066 * (X * sin(a) + Z * cos(a)),
            p + 0.161 * F + 0.024 * (X * sin(a) + Z * cos(a)),
        ],
        0.003,
        pw,
        gold,
    )
for j in range(5):
    p = head + 0.211 * (j - 2) * X + 0.131 * Z
    w = group(f"Label.{j}")
    for k in range(4):
        q = p - 0.026 * k * Z

        def page(t, v):
            x = (v - 0.5) * 0.19
            return (
                q
                + x * X
                + (0.361 * t - 0.297) * F
                + Z
                * (
                    0.044 * t
                    + 0.013 * sin(16 * x + 1.4 * j + t)
                    + 0.007 * t**4 * sin(23 * v + j)
                )
            )

        grid(7, 16, lambda t, v: (page(t, v), w, (t, v)), paper)
        for i in range(7):
            t = 0.937 - 0.116 * i
            arc(
                [page(t, 0.161) + 0.003 * Z, page(t, rand(0.411, 0.88)) + 0.003 * Z],
                0.0015,
                w,
                tar,
                6,
                4,
            )
        bead(page(0.939, 0.829), 0.009, w, ink)


# Five knuckled digits on each yoke encircle a narrow rolling drum.
for (s, e), c in casters.items():
    w = group(f"Wheel.{s}.{e}")
    block(c + 0.157 * Z, 0.107 * X, 0.091 * Y, 0.067 * Z, gold, R)
    arc([c - 0.136 * X, c + 0.136 * X], 0.097, w, tar, 9, 21)
    for k in [-1, 1]:
        p = c + 0.122 * k * X
        ring(p, 0.091 * Y, 0.091 * Z, 0.011, w, gold)
        oval(p, 0.039 * X, 0.081 * Y, 0.081 * Z, tar, w, 16, 13)
        bead(p + 0.034 * k * X, 0.036, w, knob)
        ring(p + 0.034 * k * X, 0.041 * Y, 0.041 * Z, 0.008, w, gold)
        for j in range(6):
            a = j * pi / 3
            bead(p + 0.024 * k * X + 0.063 * (Y * cos(a) + Z * sin(a)), 0.008, w, knob)
    for i in range(5):
        x = (i - 2) * 0.043
        p = c + x * X
        ring(p, 0.128 * Y, 0.128 * Z, 0.019, w, tar, 88, 8)
        f = group(f"Finger.{s}.{e}.{i}")
        start = p + 0.163 * Z
        for j in range(4):
            a = j * pi / 4.07
            b = (j + 1) * pi / 4.07
            q = p + 0.162 * (Z * cos(a) + F * sin(a))
            h = p + 0.162 * (Z * cos(b) + F * sin(b))
            if j > 1:
                q += Z * 0.033 * (j - 2)
                h += Z * 0.033 * (j - 1)
            if j == 1:
                h += 0.004 * Z
            if j == 3:
                h += 0.043 * Y + 0.041 * Z
            arc([q, h], lambda t: 0.022 - 0.008 * sin(pi * t), f, ivory, 9, 9)
            oval(q, 0.021 * X, 0.028 * Y, 0.026 * Z, bone, f, 11, 9)
            d = (h - q).normalized()
            v = X.cross(d).normalized()
            ring(q + 0.021 * d, 0.021 * X, 0.021 * v, 0.0027, f, gold, 15, 4)
            if j == 3:
                oval(h, 0.018 * X, 0.029 * Y, 0.017 * Z, ivory, f)
        # Smaller opposing thumb bones return around the trailing side.
        a = p + 0.147 * Z
        b = p + 0.149 * Y + 0.044 * Z
        arc([a, p + 0.117 * Y + 0.112 * Z, b], 0.014, R, ivory, 9, 8)
        bead(b, 0.019, R, bone)

for s, e in casters:
    p = V((s * 0.731, e * 0.794, 0.012))
    w = group(f"Grid.{s}.{e}")
    for d in [s * 0.571 * X, e * 1.061 * Y]:
        arc([p, p + d], 0.007, w, chalk, 3)
        for i in range(5):
            q = p + d * (0.126 + 0.201 * i)
            u = d.normalized().cross(Z)
            arc([q - 0.027 * u, q + 0.027 * u], 0.004, w, chalk, 3)
    ring(p, 0.054 * X, 0.054 * Y, 0.004, w, chalk)
mesh.finish("Inventory of the unclaimed")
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
    distance = (
        0.028 * breath
        - 0.107 * inhale
        + 0.372 * vent
        - 0.112 * recover
        - 0.217 * hit
        + 0.127 * trace
        + 0.09 * kneel
    )
    key("Root", Q(), distance * F)
    key(
        "Chest",
        Q(
            X,
            0.009 * breath
            + 0.027 * step * cos(p * 4)
            + 0.027 * inhale
            - 0.031 * vent
            + 0.038 * hit
            - 0.02 * trace
            + 0.017 * bow,
        ),
    )
    drawer = (
        0.013
        + 0.011 * breath
        + 0.051 * step
        + 0.103 * inhale
        + 0.694 * vent
        + 0.173 * hit
        + 0.311 * trace
        + 0.394 * bow
    )
    key("Head", Q(), drawer * F)
    key(
        "Pull",
        Q(
            Y,
            0.109 * breath
            + 0.163 * step
            - 0.357 * inhale
            + 0.176 * vent
            + 0.279 * hit
            + 0.396 * listen
            + 0.172 * bow,
        ),
    )
    for i in range(5):
        key(
            f"Label.{i}",
            Q(
                X,
                0.049 * sin(p + i)
                + 0.033 * step
                + 0.091 * inhale
                - 0.179 * vent
                + 0.081 * hit
                + 0.104 * trace
                + 0.266 * bow,
            ),
        )
    for s, e in casters:
        key(f"Wheel.{s}.{e}", Q(X, p * step + distance / 0.147))
        for j in range(5):
            key(
                f"Finger.{s}.{e}.{j}",
                Q(
                    X,
                    0.018 * sin(3 * p + j)
                    + 0.068 * step * cos(2 * p + j)
                    + 0.057 * inhale
                    - 0.067 * vent
                    + 0.046 * hit
                    + 0.051 * trace
                    + 0.042 * bow,
                ),
            )
        n = f"Grid.{s}.{e}"
        b = rig.pose.bones[n]
        key(n, Q(), -distance * F)
        b.scale = V((1, 1, 1)) * (0.0001 + cue(1, 22, 49, 69))
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
