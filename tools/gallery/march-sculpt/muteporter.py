"""Mute Porter • hush-order. Blender 4.3 -- model.glb."""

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
    "Mute Porter", bpy.data.armatures.new("hush-order")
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
rng = random.Random(56621)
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
    hip = V((s * 0.359, 0, 1.095))
    knee = V((s * 0.454, -0.051, 0.578))
    ankle = V((s * 0.343, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.276, 0, 1.692))
    elbow = V((s * 0.433, -0.129, 1.439))
    wrist = V((s * 0.156, -0.238, 1.381)) if s < 0 else V((0.192, -0.293, 1.446))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

joint("Veil", head + 0.052 * Y, head + 0.052 * Y - Z * 0.236, "Head")
pivot = V((0, 0, 1.686))
joint("Door", pivot, pivot - 0.961 * Z, "Chest")
for i in range(4):
    p = V((0, 0.068 * i, 0.89))
    joint(f"Corridor.{i}", p, p + 0.134 * Y, "Door")
fingers = {}
for s in sides:
    a, k, h = arms[s]
    joint(f"Rag.{s}", a, a - 0.168 * Z, f"Arm.{s}")
    p = legs[s][0]
    joint(f"Husk.{s}", p, p - 0.478 * Z, f"Thigh.{s}")
    for i in range(5):
        q = h + V((-s * 0.041, -0.071 + i * 0.034, 0.113 - 0.023 * abs(i - 2)))
        fingers[s, i] = q
        joint(f"Finger.{s}.{i}", q, q + 0.091 * Z, f"Hand.{s}")

mesh.sculpt()
panel = mesh.front = paint(
    "House of knots",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/hush-order/mute-porter-v1.png",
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


noise = np.random.default_rng(55613)
y, x = np.mgrid[0:384, 0:384]
dust = noise.normal(size=x.shape) * 0.037
fiber = np.sin(2.102 * y + np.sin(x * 0.067)) * 0.046 + np.cos(x * 0.077) * 0.031
hemp = pigment(
    "Belfry hemp", np.array((0.413, 0.317, 0.197)) + (dust + fiber)[:, :, None]
)
stone = pigment(
    "Lime burn",
    np.array((0.572, 0.527, 0.479))
    + (dust + 0.277 * fiber + 0.039 * np.sin(x * 0.165 + y * 0.089))[:, :, None],
)
mortar = finish("Mortar", (0.049, 0.036, 0.028))
pit = finish("Shut", (0.004, 0.003, 0.002))
linen = finish("Dust", (0.231, 0.166, 0.091))
flax = finish("Tarred braid", (0.073, 0.044, 0.023))
wire = finish("Verge", (0.421, 0.238, 0.074), 0.513, 0.298)
sun = finish("Other side", (0.884, 0.432, 0.147), 0.236, 0.313, 1.32)
grey = finish("Chiselled clay", (0.206, 0.177, 0.154))


def rope(fn, w, r, twists, n):
    tube(fn, r * 0.766, w, flax, n, 7)
    for i in range(3):

        def ply(t):
            d = (fn(min(1, t + 0.001)) - fn(max(0, t - 0.001))).normalized()
            v = d.cross(Y).normalized()
            a = tau * (i / 3 + twists * t)
            return fn(t) + r * 0.457 * (cos(a) * v + sin(a) * d.cross(v))

        tube(ply, r * 0.573, w, hemp, n, 7)
        tube(
            lambda t: fn(t) + 1.99 * (ply(t) - fn(t)),
            r * 0.057,
            w,
            linen if i == 2 else flax,
            n,
            4,
        )


def knot(c, w, r):
    for i in range(3):
        a = tau * i / 3
        ring(
            c + Y * 0.014 * sin(a),
            V((r * cos(a), 0, r * sin(a))),
            Y * 0.93 * r,
            0.366 * r,
            w,
            hemp,
            19,
        )


# No mask or eyes. A doubled hanging loop frames the empty hood.
def arch(t):
    return path(
        [
            V((-0.256, 0, 1.706)),
            V((-0.127, -0.031, 1.843)),
            V((-0.089, -0.023, 2.047)),
            V((0, -0.014, 2.109)),
            V((0.089, -0.023, 2.047)),
            V((0.127, -0.031, 1.843)),
            V((0.256, 0, 1.706)),
        ],
        t,
    )


rope(arch, H, 0.023, 8, 122)
rope(lambda t: arch(t) + 0.042 * Y, H, 0.018, 9, 138)
knot(arch(0.797), H, 0.044)


def hood(u, v):
    q = arch(0.081 + 0.838 * u)
    return q + V(
        (
            -0.039 * sin(tau * (u - 0.473)) * v,
            0.164 * v - 0.012 * sin(tau * 9 * u) * v,
            -(0.151 + 0.136 * sin(u * pi)) * v**2,
        )
    )


grid(
    66,
    18,
    lambda t, v: (hood(t, v), mix("Head", "Veil", v), uv(492 + 61 * t, 108 + 43 * v)),
    panel,
)
for i in range(19):
    j = (i + 0.41) / 19
    tube(lambda t: hood(j, t), 0.0023, lambda t: mix("Head", "Veil", t), flax, 11, 4)


# Two concentric limestones, full depth chamfers and inset metal keys
def frame(w, c, a, b, r, d, m):
    corners = [(-a, -b), (a, -b), (a, b), (-a, b), (-a, -b)]

    def z(t, v):
        i = min(3, int(4 * t))
        h = t * 4 - i
        u, k = corners[i]
        u2, k2 = corners[i + 1]
        rr, dd = [
            (r, d * 0.738),
            (0.738 * r, d),
            (-0.738 * r, d),
            (-r, 0.738 * d),
            (-r, -0.738 * d),
            (-0.738 * r, -d),
            (0.738 * r, -d),
            (r, -0.738 * d),
            (r, d * 0.738),
        ][round(v * 8)]
        return c + V(
            (
                (u * (1 - h) + u2 * h) * (1 + rr / a),
                dd,
                (k * (1 - h) + k2 * h) * (1 + rr / b),
            )
        )

    grid(48, 8, lambda t, v: (z(t, v), w, (t * 4, v)), m)


door = group("Door")
c = V((0, 0, 0.89))
frame(door, c, 0.163, 0.371, 0.023, 0.072, stone)
for s in sides:
    frame(door, c + s * 0.073 * Y, 0.163, 0.371, 0.009, 0.004, grey)
    frame(door, c + s * 0.074 * Y, 0.173, 0.381, 0.002, 0.004, wire)
    for j in sides:
        for k in sides:
            bead(c + V((0.163 * j, 0.081 * s, 0.371 * k)), 0.0091, door, wire)
for i in range(4):
    w = group(f"Corridor.{i}")
    frame(
        w, c + Y * 0.068 * i, 0.116 - 0.024 * i, 0.296 - 0.061 * i, 0.0021, 0.003, wire
    )
    frame(
        w,
        c + Y * (0.068 * i - 0.004),
        0.116 - 0.024 * i,
        0.296 - 0.061 * i,
        0.0011,
        0.001,
        sun,
    )
for s in sides:
    a, k, h = arms[s]
    rope(
        lambda t: a.lerp(c + V((s * 0.149, 0, 0.375)), t),
        lambda t: mix("Chest", "Door", t),
        0.011,
        5,
        69,
    )
    u, j, f = legs[s]
    rope(
        lambda t: path([a, a + V((s * 0.031, 0.096, -0.164)), u], t),
        lambda t: mix("Chest", "Root", t),
        0.039,
        5,
        74,
    )
    for start, end, bn in [
        (a, k, "Arm"),
        (k, h, "Forearm"),
        (u, j, "Thigh"),
        (j, f, "Shin"),
    ]:
        w = group(f"{bn}.{s}")
        rope(
            lambda t: start.lerp(end, t) + s * 0.012 * X * sin(pi * t),
            w,
            0.034 if bn in ("Arm", "Forearm") else 0.039,
            4,
            57,
        )
        bead(start, 0.035, w, flax)
    for p, q in [(a, "Arm"), (h, "Hand"), (f, "Foot")]:
        knot(p, group(f"{q}.{s}"), 0.043)
    for bn, z, l, d in [("Husk", u, 0.609, 0.145), ("Rag", a, 0.148, 0.111)]:
        w = group(f"{bn}.{s}")

        def flag(t, v):
            return z + V(
                (
                    s * (0.012 - d * v + 0.082 * t),
                    0.012 + 0.084 * t + 0.019 * sin(v * 14 + t * 3),
                    -l * t * (0.884 + 0.069 * sin(v * 11) + 0.049 * cos(v * 17)),
                )
            )

        grid(
            29, 26, lambda t, v: (flag(t, v), w, uv(332 + 29 * v, 573 + 104 * t)), panel
        )
        tube(lambda t: flag(t, 0.923), 0.003, w, wire, 16)
        for i in range(8):
            v = rand(0.081, 0.971)
            p = flag(1, v)
            tube(
                lambda t: p + V((0.015 * sin(t * pi), 0, -0.041 * t)),
                0.0015,
                w,
                linen,
                6,
                4,
            )
    w = group(f"Foot.{s}")
    axis = (s * 0.714 * X - 0.721 * Y).normalized()
    side = Z.cross(axis)
    oval(f - 0.031 * Z, 0.053 * side, 0.071 * axis, 0.080 * Z, grey, w)
    oval(f + 0.073 * axis - 0.056 * Z, 0.059 * side, 0.107 * axis, 0.041 * Z, stone, w)
    for i in range(5):
        q = f + axis * (0.169 - 0.006 * i) + (0.038 - 0.019 * i) * s * side - 0.072 * Z
        oval(q, side * (0.015 - 0.001 * i), axis * 0.037, Z * 0.021, stone, w, 10, 7)
rope(
    lambda t: V(
        (
            0.686 * (t - 0.5),
            0.025 + 0.076 * (2 * t - 1) + 0.119 * sin(pi * t),
            0.113 - 0.079 * sin(pi * t),
        )
    ),
    lambda t: mix("Foot.-1", "Foot.1", t),
    0.026,
    8,
    114,
)

for s in sides:
    w = group(f"Hand.{s}")
    h = arms[s][2]
    palm = h + V((-s * 0.017, -0.006, 0.067))
    oval(palm, 0.034 * X, 0.067 * Y, 0.077 * Z, stone, w, 22, 13)
    for i in range(5):
        q = fingers[s, i]
        tube(lambda t: palm.lerp(q, t), 0.017, w, stone, 8, 8)
        bead(q, 0.016, w, grey)
        v = group(f"Finger.{s}.{i}")
        d = [0.077, 0.124, 0.141, 0.133, 0.099][i]

        def digit(t):
            return q + V(
                (
                    -s * (0.041 * t**2 if s > 0 else 0.008 * t)
                    + s * 0.032 * (i == 0) * sin(pi * t),
                    0.011 * (i - 2) * t,
                    d * t - 0.032 * t**3 * (s > 0),
                )
            )

        tube(
            digit,
            lambda t: 0.014 - 0.005 * t + 0.002 * sin(tau * t * 3),
            v,
            stone,
            16,
            9,
        )
        bead(digit(1), 0.009, v, stone)
        oval(
            digit(0.906) + X * s * 0.009, X * 0.003, Y * 0.006, Z * 0.01, grey, v, 8, 5
        )
        for j in [0.38, 0.746]:
            ring(digit(j), X * 0.012, Y * 0.012, 0.0017, v, mortar, 12, 4)

mesh.finish("House of knots")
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
            + -0.075 * step * cos(p)
            - 0.061 * heat
            + 0.041 * cast
            + 0.057 * hit,
            -0.01 * breath + 0.039 * heat - 0.154 * cast + 0.092 * hit,
            -0.019
            - 0.011 * breath
            - 0.067 * step
            - 0.023 * step * cos(p * 2)
            - 0.049 * heat
            - 0.068 * cast
            - 0.083 * hit
            - 0.119 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.096 * cos(phase) * X + 0.094 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.161 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    turn = Q(
        Z,
        0.069 * breath
        + 0.124 * step * sin(p)
        + 0.231 * heat
        - 0.164 * cast
        - 0.171 * hiss
        - 0.317 * hit
        - 0.348 * turn_in,
    ) @ Q(
        X,
        0.014 * sin(p)
        - 0.061 * cock
        + 0.179 * cast
        + 0.039 * step
        - 0.176 * hit
        + 0.091 * recover
        + 0.113 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.074 * cos(p)
            + 0.176 * step * sin(p)
            - 0.364 * heat
            + 0.379 * cast
            - 0.293 * hit
            + 0.631 * raise_up
            - 0.729 * turn_in,
        )
        @ Q(
            X,
            0.079
            + 0.041 * sin(2 * p)
            + 0.116 * heat
            - 0.231 * cast
            + 0.174 * hiss
            - 0.216 * hit
            - 0.189 * raise_up
            + 0.367 * bow,
        ),
    )
    key(
        "Veil",
        Q(
            X,
            0.101
            + 0.123 * sin(p)
            + 0.153 * step
            + 0.142 * heat
            + 0.193 * cast
            - 0.147 * hit
            + 0.26 * raise_up
            + 0.193 * bow,
        ),
    )
    hinge = Q(
        X,
        0.044 * sin(p)
        + 0.069 * step
        - 0.097 * heat
        - 0.817 * cast
        + 0.124 * hit
        - 0.079 * raise_up
        + 0.211 * bow,
    ) @ Q(Z, 0.061 * breath - 0.144 * step - 0.089 * heat + 0.164 * cast - 0.221 * hit)
    key("Door", turn.inverted() @ hinge)
    center = chest + offset + turn @ (pivot - chest)
    for i in range(4):
        mount = V((0, 0.068 * i, 0.89))
        goal = V((0, -1.463 + i * 0.213, 0.908 + 0.047 * i))
        key(
            f"Corridor.{i}",
            hinge.inverted()
            @ Q(
                Y,
                0.031 * sin(p + i * 0.461)
                + 0.081 * step
                + 0.116 * hit
                + 0.214 * raise_up
                - 0.132 * bow,
            ),
            hinge.inverted() @ (goal - center - hinge @ (mount - pivot)) * cast,
        )
        r = (
            0.001
            + 0.999 * cue(7 + i * 5, 14 + i * 5, 51 + i * 2, 58 + i * 3)
            + 0.911 * raise_up
        )
        b = rig.pose.bones[f"Corridor.{i}"]
        b.scale = (r,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        phase = p + 0.711 * s
        start = chest + turn @ (a - chest)
        target = h + V(
            (
                s
                * (
                    0.017 * breath
                    + 0.087 * step
                    - 0.089 * heat
                    + 0.281 * cast
                    + 0.198 * hit
                    - 0.023 * raise_up
                    + 0.151 * turn_in
                    + 0.039 * bow
                ),
                s * 0.053 * step * cos(p)
                - 0.084 * heat
                - 0.031 * cock
                - 0.212 * cast
                - 0.019 * hiss
                - 0.031 * hit
                - 0.098 * raise_up
                - 0.097 * turn_in
                - 0.059 * bow,
                0.021 * sin(phase)
                + 0.027 * step
                + 0.191 * heat
                + 0.144 * cock
                - 0.142 * cast
                - 0.075 * hiss
                - 0.129 * hit
                + 0.276 * raise_up
                + 0.113 * turn_in
                - 0.114 * bow,
            )
        )
        rotation = (
            Q(
                Z,
                s
                * (
                    0.083 * breath
                    + 0.347 * heat
                    - 0.711 * cast
                    - 0.377 * hit
                    + 0.288 * raise_up
                ),
            )
            @ Q(
                X,
                0.084 * sin(phase)
                - 0.171 * heat
                - 0.126 * cock
                + 0.988 * cast
                + 0.351 * hiss
                - 0.271 * hit
                - 0.159 * raise_up
                + 0.316 * turn_in
                + 0.323 * bow,
            )
            @ Q(
                Y,
                s
                * (
                    0.077
                    + 0.071 * sin(phase)
                    + 0.139 * heat
                    + 0.248 * cast
                    + 0.316 * hit
                    + 0.111 * raise_up
                ),
            )
        )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.691 + Y * 0.333 - Z * 0.651
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", bottom.inverted() @ rotation)
        key(
            f"Rag.{s}",
            top.inverted()
            @ Q(
                X,
                0.116
                + 0.081 * cos(phase)
                + 0.184 * step
                + 0.162 * cast
                + 0.138 * hit
                - 0.127 * raise_up
                + 0.294 * bow,
            )
            @ Q(
                Y,
                -s
                * (
                    0.024
                    + 0.086 * sin(phase)
                    + 0.081 * heat
                    + 0.117 * cast
                    + 0.226 * hit
                ),
            ),
        )
        key(
            f"Husk.{s}",
            Q(
                Y,
                -s
                * (
                    0.081
                    + 0.042 * sin(phase)
                    + 0.131 * step
                    + 0.081 * cast
                    + 0.114 * hit
                    + 0.137 * kneel
                ),
            )
            @ Q(
                X,
                -0.063
                + 0.059 * sin(phase)
                - 0.274 * step
                - 0.119 * heat
                - 0.169 * cast
                - 0.183 * hit
                - 0.197 * kneel,
            ),
        )
        for i in range(5):
            curl = cue(4 + 3 * i, 14 + 3 * i, 34 + 2 * i, 47)
            key(
                f"Finger.{s}.{i}",
                Q(
                    Y,
                    s
                    * (
                        0.047 * sin(phase + i * 0.64)
                        - 0.713 * curl
                        + 0.149 * cast
                        - 0.287 * hit
                        - 0.226 * raise_up
                        - 0.381 * bow
                    ),
                )
                @ Q(
                    X,
                    0.071 * sin(p)
                    + 0.062 * (i - 2) * cast
                    + 0.129 * heat
                    - 0.211 * hit
                    + 0.247 * bow,
                ),
            )


bake(rig, tuple(counts.values()), pose)
