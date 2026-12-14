"""Clapper Squire • bell-revenants. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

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
    "Clapper Squire", bpy.data.armatures.new("bell-revenants")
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
rng = random.Random(78061)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.952))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.184, 0, 1.05))
    knee = V((s * 0.267, -0.051, 0.578))
    ankle = V((s * 0.316, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.235, 0, 1.656))
    elbow = V((s * 0.486, -0.039, 1.311))
    wrist = V((s * 0.103, -0.178, 1.161)) if s < 0 else V((0.103, -0.215, 1.049))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

pivot = V((0, -0.043, 1.627))
shaft = V((0, -0.294, -0.956)).normalized()
normal = shaft.cross(X)
joint("Bell", pivot, pivot + shaft * 0.961, "Chest")
joint("Clapper", pivot + shaft * 0.983, pivot + shaft * 1.317, "Bell")
joint("Echo", pivot + shaft * 1.176, pivot + shaft * 1.367, "Bell")
for s in sides:
    q = root + V((s * 0.199, 0.078, 0.091))
    joint(f"Tab.{s}", q, q - 0.363 * Z, "Root")
# The arms solve toward the spindle. Parenting the grips here also keeps
# both hand transforms locked during interpolation between authored poses.
for s in sides:
    bones[f"Hand.{s}"].parent = bones["Bell"]

mesh.sculpt()
panel = mesh.front = paint(
    "Unrung Toll",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/bell-revenants/clapper-squire-v1.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.79
shader.inputs["Specular IOR Level"].default_value = 0.206


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Harbour ice", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 1024, 1 - y / 1000)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


skin = finish("Soot shadow", (0.017, 0.014, 0.013))
blush = finish("Warm ochre", (0.213, 0.093, 0.067))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Coal", (0.024, 0.017, 0.013))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000485


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


import numpy as np


# Bake dye, seams and patina into portable textures so the exported
# player keeps them in the Yard without any procedural shaders.
def pigment(name, pixels, rough=0.76):
    image = bpy.data.images.new(
        name, width=pixels.shape[1], height=pixels.shape[0], alpha=False
    )
    image.colorspace_settings.name = "sRGB"
    rgba = np.ones((*pixels.shape[:2], 4), dtype="float32")
    rgba[:, :, :3] = np.clip(pixels, 0, 1)
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    mat = finish(name, (0.18, 0.1, 0.07), rough=rough)
    mat.use_nodes = True
    bs = mat.node_tree
    tex = bs.nodes.new("ShaderNodeTexImage")
    tex.image = image
    bs.links.new(tex.outputs["Color"], bs.nodes["Principled BSDF"].inputs["Base Color"])
    bs.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.197
    return mat


noise = np.random.default_rng(80937)
y, x = np.mgrid[0:512, 0:512]
dust = noise.normal(size=x.shape) * 0.036
oxide = (
    np.sin(0.127 * x + np.sin(0.426 * y))
    + 0.541 * np.cos(0.134 * y - 0.087 * x)
    + 0.489 * np.cos(0.314 * x - 0.418 * y)
)
patina = pigment(
    "Bell metal",
    np.array((0.171, 0.159, 0.133)) + (dust + 0.041 * oxide)[:, :, None],
    0.43,
)
iron = finish("Case hardened", (0.061, 0.057, 0.048), 0.593, 0.413)
brass = finish("Lathe cut", (0.461, 0.284, 0.121), 0.683, 0.297)
scale = finish("Solder", (0.146, 0.181, 0.163), 0.461, 0.517)
deep = finish("Empty visor", (0.006, 0.008, 0.007), 0.261, 0.716)
glow = finish("Acoustic fringe", (0.746, 0.364, 0.091), 0.361, 0.277, 0.751)


def flakes(fn, w, n, amount=1):
    for i in range(n):
        t, v = rand(0.026, 0.974), rand(0, 1)
        p = fn(t, v)
        r = rand(0.003, 0.019) * amount
        oval(p, X * r, Y * 0.579 * r, Z * 0.881 * r, scale if i % 3 else brass, w, 7, 5)


# A bored shell with actual narrow openings under the crown. Complete each
# opening with material returns so that copper catches along the deep edge.
def bell(p, h, r, w, slits=False, d=-Z):
    u = X
    v = d.cross(X)

    def piece(t, b, thick=0):
        rad = (
            mesh.smooth([0.193, 0.449, 0.551, 0.596, 0.697, 0.773, 1], 6 * t) * r
            - 0.008 * thick
        )
        return p + t * h * d + rad * (sin(tau * b) * u + cos(tau * b) * v)

    for side in [0, 1]:

        def span(f, l, b, e):
            grid(
                round((l - f) * 26) + 1,
                round((e - b) * 72) + 2,
                lambda t, a: (piece(f + t * (l - f), b + a * (e - b), side), w, (a, t)),
                deep if side else patina,
                side == 1,
            )

        if slits:
            span(0, 0.289, 0, 1)
            span(0.741, 1, 0, 1)
            for j in range(12):
                span(0.289, 0.741, (j + 0.081) / 12, (j + 0.919) / 12)
        else:
            span(0, 1, 0, 1)
    if slits:
        for j in range(12):
            for s in sides:
                grid(
                    12,
                    1,
                    lambda t, a: (
                        piece(0.289 + 0.452 * t, (j + 0.081 * s) / 12, a),
                        w,
                        (t, a),
                    ),
                    brass,
                )
            for t in [0.289, 0.741]:
                grid(
                    3,
                    1,
                    lambda a, b: (piece(t, (j - 0.081 + 0.162 * a) / 12, b), w, (a, b)),
                    brass,
                )
            bead(piece(0.832, j / 12), 0.006, w, brass)
    for t in [0.01, 0.184, 0.243, 0.789, 0.884, 0.986]:
        tube(
            lambda v: piece(t, v),
            0.056 * r if t == 0.986 else 0.036 * r,
            w,
            brass if t in [0.986, 0.243, 0.884] else iron,
            66,
            7,
        )
    oval(p, 0.217 * r * u, 0.217 * r * v, 0.112 * r * d, iron, w)
    if slits:
        flakes(lambda t, v: piece(0.197 * t, v), w, 34, 0.591)


w = group("Head")
bell(head + 0.167 * Z, 0.337, 0.204, w, True)
oval(head - 0.021 * Z, 0.083 * X, 0.083 * Y, 0.117 * Z, deep, w, 19, 11)
for s in sides:
    tube(
        lambda t: head + V((s * 0.031, -0.079, 0.011 - 0.044 * t)), 0.004, w, glow, 5, 5
    )
ring(head + 0.201 * Z, 0.026 * X, 0.038 * Z, 0.011, w, brass)
# Forked breast yoke. Keep the shaft and both sides of the aperture open.
w = group("Chest")
bell(pivot + 0.171 * Z, 0.172, 0.239, w)
for s in sides:
    for sign in sides:
        q = pivot + V((s * 0.196, 0.046 + 0.067 * sign, -0.011))
        k = root + V((s * 0.177, 0.096 * sign, 0.042))

        def rib(t):
            return q.lerp(k, t) + s * 0.059 * X * sin(pi * t)

        tube(rib, lambda t: 0.027 + 0.022 * cos(t * pi) ** 2, w, patina, 22, 11)
        tube(lambda t: rib(t) - 0.029 * Y, 0.007, w, brass)
        for i in [0.173, 0.577, 0.817]:
            bead(rib(i) + 0.033 * s * X, 0.009, w, iron)
w = group("Root")
ring(root + 0.039 * Z, 0.241 * X, 0.136 * Y, 0.038, w, iron, 47, 9)
for j in range(19):
    a = tau * j / 19
    bead(root + V((0.249 * sin(a), -0.161 * cos(a), 0.039)), 0.014, w, brass)
for s in sides:
    w = group(f"Tab.{s}")
    q = root + V((s * 0.199, 0.078, 0.091))
    for i in range(8):
        ring(
            q - 0.049 * i * Z,
            0.034 * (X if i % 2 else Y),
            0.036 * Z,
            0.006,
            w,
            iron if i % 2 else brass,
        )
    arc(
        [q - 0.329 * Z, q - 0.419 * Z, q - 0.603 * Z],
        lambda t: 0.036 * (1 - t),
        w,
        patina,
        9,
        8,
    )
# Broad spindle head, ferrous bearings, six tension hoops on the shaft.
w = group("Bell")
tube(
    lambda t: pivot + t * 1.171 * shaft,
    lambda t: 0.036 + 0.003 * cos(36 * t),
    w,
    patina,
    56,
    17,
)
for t in [0.034, 0.076, 0.169, 0.331, 0.379, 0.664, 0.797, 0.831, 0.864, 0.893]:
    ring(pivot + t * shaft, 0.041 * X, 0.041 * normal, 0.009, w, brass, 24, 6)
bell(pivot + 0.037 * shaft, 0.219, 0.14, w, False, shaft)
bell(pivot + 0.881 * shaft, 0.311, 0.284, w, False, shaft)
w = group("Clapper")
arc([pivot + 0.983 * shaft, pivot + shaft * 1.369], 0.027, w, brass)
oval(pivot + 1.219 * shaft, 0.126 * X, 0.126 * normal, 0.161 * shaft, iron, w, 28, 15)
ring(pivot + 1.249 * shaft, 0.127 * X, 0.127 * normal, 0.011, w, brass)
bead(pivot + 1.389 * shaft, 0.019, w, brass)
w = group("Echo")
for j in range(12):
    tube(
        lambda t: pivot
        + 1.181 * shaft
        + 0.311
        * (
            X * sin(tau * (j + 0.817 * t) / 12)
            + normal * cos(tau * (j + 0.817 * t) / 12)
        ),
        0.004,
        w,
        glow,
        9,
        5,
    )


def pipe(a, b, r, w):
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)

    def at(t, j):
        rad = r * (0.881 + 0.189 * cos(2 * t * pi) + 0.043 * cos(31 * t))
        return a.lerp(b, t) + rad * (u * cos(j * tau) + v * sin(j * tau))

    grid(28, 23, lambda t, j: (at(t, j), w, uv(416 + 93 * j, 321 + 111 * t)), panel)
    for j in [0.024, 0.081, 0.136, 0.481, 0.753, 0.826, 0.941]:
        tube(lambda t: at(j, t), 0.0067, w, brass if j in [0.481, 0.081] else iron, 21)
    for j in range(5):
        tube(lambda t: at(t, j / 5 + 0.031 * cos(11 * t)), 0.004, w, patina, 21, 5)
    flakes(at, w, 63, 0.71)


for s in sides:
    a, k, h = legs[s]
    pipe(a, k, 0.061, group(f"Thigh.{s}"))
    pipe(k, h, 0.052, group(f"Shin.{s}"))
    for p, w in [(a, group(f"Thigh.{s}")), (k, group(f"Shin.{s}"))]:
        oval(p, 0.078 * X, 0.079 * Y, 0.083 * Z, iron, w, 25, 13)
        ring(p + 0.057 * F, X * 0.056, Z * 0.059, 0.009, w, brass)
        bead(p + 0.079 * F, 0.032, w, patina)
    w = group(f"Foot.{s}")
    bell(h + 0.047 * Z, 0.133, 0.088, w)
    oval(h - 0.069 * Z + F * 0.019, 0.087 * X, 0.126 * Y, 0.042 * Z, iron, w, 23, 14)
    ring(h - 0.092 * Z + F * 0.019, 0.083 * X, 0.128 * Y, 0.009, w, brass)
    for i in range(2):
        p = h + V((s * (i - 0.5) * 0.081, -0.067, -0.029))
        arc(
            [p, p - 0.061 * Y - 0.019 * Z, p - 0.117 * Y - 0.059 * Z],
            lambda t: 0.029 - 0.017 * t,
            w,
            patina,
            9,
            8,
        )
    a, k, h = arms[s]
    pipe(a, k, 0.039, group(f"Arm.{s}"))
    pipe(k, h, 0.043, group(f"Forearm.{s}"))
    for p, w in [(a, group(f"Arm.{s}")), (k, group(f"Forearm.{s}"))]:
        bead(p, 0.068, w, patina)
        ring(p + 0.051 * s * X, 0.048 * Z, 0.048 * Y, 0.007, w, brass)
        bead(p + 0.067 * s * X, 0.016, w, iron)
    w = group(f"Hand.{s}")
    c = pivot + shaft * (0.493 if s < 0 else 0.606)
    q = c + 0.066 * s * X
    arc([h, q], 0.034, w, iron)
    oval(q, 0.029 * X, 0.036 * normal, 0.049 * shaft, patina, w, 19, 12)
    for j in range(4):
        knuckle = q + (j - 1.5) * 0.024 * shaft
        a = knuckle + normal * 0.029 - 0.017 * s * X
        b = a + 0.023 * normal - 0.043 * s * X
        e = b - 0.024 * normal - 0.037 * s * X
        arc([knuckle, a, b, e], 0.008, w, patina, 16, 6)
        for p in [a, b]:
            bead(p, 0.011, w, brass)
        bead(e, 0.009, w, iron)
    arc(
        [
            q - 0.029 * shaft,
            q - 0.063 * normal - 0.029 * shaft,
            c - 0.056 * normal - 0.031 * shaft,
            c - 0.044 * normal - 0.04 * s * X,
        ],
        0.011,
        w,
        scale,
        18,
        6,
    )

mesh.finish("Delayed toll")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    heat = cue(4, 19, 28, 47)
    cock = cue(16, 32, 38, 49)
    cast = cue(37, 50, 50.01, 76)
    hiss = cue(52, 67, 77, 92)
    hit = beat("Hit", 0.012, 0.212, 0.291, 0.747)
    recover = beat("Hit", 0.218, 0.441, 0.614, 1)
    raise_up = beat("Victory", 0.031, 0.326, 0.624, 0.927)
    turn_in = beat("Victory", 0.267, 0.583, 0.702, 0.979)
    kneel = beat("Yield", 0.012, 0.936)
    bow = beat("Yield", 0.316, 0.961)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.061 * step * cos(p)
            - 0.061 * heat
            + 0.041 * cast
            + 0.057 * hit,
            -0.01 * breath
            + 0.039 * heat
            - 0.154 * cast
            - 0.023 * cue(45, 50, 50.01, 54)
            + 0.092 * hit,
            -0.019
            - 0.011 * breath
            - 0.067 * step
            - 0.023 * step * cos(p * 2)
            - 0.049 * heat
            - 0.067 * cast
            - 0.083 * hit
            - 0.132 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.226 * cos(phase) * F + 0.119 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.161 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    turn = Q(
        Z,
        0.069 * breath
        + 0.124 * step * sin(p)
        + -0.227 * heat
        + 0.138 * cast
        - 0.171 * hiss
        - 0.317 * hit
        - 0.348 * turn_in,
    ) @ Q(
        X,
        0.014 * sin(p)
        - 0.093 * cock
        + 0.054 * cast
        + 0.039 * step
        - 0.176 * hit
        + 0.091 * recover
        + 0.147 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.097
            + 0.095 * breath
            - 0.218 * heat
            + 0.362 * cast
            - 0.341 * hit
            + 0.476 * raise_up
            - 0.491 * turn_in,
        )
        @ Q(
            X,
            0.061
            + 0.073 * sin(2 * p)
            + 0.131 * heat
            - 0.187 * cast
            + 0.093 * hiss
            - 0.247 * hit
            + 0.102 * recover
            - 0.217 * raise_up
            + 0.497 * bow,
        ),
    )
    # Both palms rigid to the same spindle, including through recoil. Strike
    # precedes the delayed wave travelling down the bell.
    delay = cue(50, 66, 66.01, 89)
    toll = Q(
        X,
        0.036 * sin(p)
        + 0.113 * step * cos(p)
        + 0.101 * heat
        - 0.146 * cock
        - 1.167 * cast
        - 0.251 * hiss
        + 0.157 * hit
        - 0.316 * recover
        - 0.987 * raise_up
        - 0.193 * turn_in
        - 0.106 * bow,
    ) @ Q(
        Y, 0.058 * cos(p) + 0.191 * heat - 0.143 * cast - 0.171 * hit + 0.231 * turn_in
    )
    key("Bell", toll)
    key(
        "Clapper",
        Q(
            X,
            0.081 * sin(p - 0.412)
            + 0.119 * step
            + 0.174 * cock
            - 0.124 * cast
            + 0.228 * hiss
            + 0.114 * hit
            + 0.211 * raise_up
            - 0.167 * turn_in
            + 0.126 * bow,
        ),
    )
    key(
        "Echo",
        Q(
            Y,
            0.311 * sin(p)
            + 0.481 * step
            + 0.617 * heat
            + 0.531 * cast
            + 1.91 * delay
            + 0.497 * hit
            + 0.717 * raise_up
            + 0.341 * bow,
        ),
        shaft * (0.011 * cos(p) + 0.292 * delay),
    )
    r = (
        0.838
        + 0.019 * sin(p)
        + 0.051 * step
        + 0.143 * cock
        + 0.791 * delay
        + 0.121 * hit
        + 0.171 * raise_up
        - 0.151 * bow
    )
    bone = rig.pose.bones["Echo"]
    bone.scale = (r, 1, r)
    bone.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        target = chest + turn @ (pivot - chest + toll @ (h - pivot))
        top, bottom, slide = solve(
            a, k, h, start, target, X * s + 0.097 * Y - 0.281 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", Q())
        key(
            f"Tab.{s}",
            Q(
                X,
                0.071 * sin(p)
                + 0.239 * s * step * cos(p)
                + 0.341 * heat
                - 0.671 * cast
                + 0.477 * delay
                + 0.413 * hit
                - 0.361 * recover
                + 0.461 * raise_up
                - 0.314 * bow,
            ),
        )


bake(rig, tuple(counts.values()), pose)
