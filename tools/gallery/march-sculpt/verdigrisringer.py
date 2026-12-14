"""Verdigris Ringer • bell-revenants. Blender 4.3 -- model.glb."""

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
    "Verdigris Ringer", bpy.data.armatures.new("bell-revenants")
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
rng = random.Random(53859)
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
    knee = V((s * 0.203, -0.051, 0.578))
    ankle = V((s * 0.219, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.235, 0, 1.656))
    elbow = V((s * 0.422, -0.03 * s, 1.308))
    wrist = V((s * 0.514, -0.146, 0.962)) if s < 0 else V((0.509, -0.217, 0.963))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

lip = V((0, 0, 1.653))
joint("Bell", lip, lip - Z * 0.297, "Chest")
joint("Clapper", lip - 0.286 * Z, lip - 0.392 * Z, "Bell")
for i in range(11):
    p = head + 0.129 * X - 0.057 * Z
    joint(f"Flake.{i}", p, p + 0.041 * Z, "Head")
for s in sides:
    wrist = arms[s][-1]
    joint(f"Chain.{s}", wrist, wrist - 0.41 * Z, f"Hand.{s}")
    p = root + V((s * 0.212, 0.039, 0.066))
    joint(f"Link.{s}", p, p - Z * 0.349, "Root")
    joint(f"Drop.{s}", p - Z * 0.349, p - Z * 0.609, f"Link.{s}")
    for i in range(5):
        p = wrist + V(
            (
                -0.023 * s if i == 0 else s * 0.006,
                0.028 * (i - 2),
                -0.057 if i == 0 else -0.116,
            )
        )
        joint(f"Finger.{s}.{i}", p, p - Z * 0.091, f"Hand.{s}")

mesh.sculpt()
panel = mesh.front = paint(
    "Marsh copper",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/bell-revenants/verdigris-ringer-v2.png",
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
y, x = np.mgrid[0:512, 0:512]
dust = noise.normal(size=x.shape) * 0.036
oxide = (
    np.sin(0.127 * x + np.sin(0.426 * y))
    + 0.541 * np.cos(0.134 * y - 0.087 * x)
    + 0.489 * np.cos(0.314 * x - 0.418 * y)
)
patina = pigment(
    "Marsh patina",
    np.array((0.156, 0.268, 0.243)) + (dust + 0.054 * oxide)[:, :, None],
    0.536,
)
iron = finish("Boiler black", (0.039, 0.033, 0.031), 0.592, 0.372)
brass = finish("Burnished lip", (0.311, 0.164, 0.071), 0.643, 0.347)
scale = finish("Peeling copper", (0.069, 0.222, 0.156), 0.431, 0.581)
deep = finish("Cavity", (0.012, 0.017, 0.016), 0.38, 0.607)
glow = finish("Green toll", (0.162, 0.419, 0.241), 0.171, 0.359, 0.687)


def flakes(fn, w, n, amount=1):
    for i in range(n):
        t, v = rand(0.026, 0.974), rand(0, 1)
        p = fn(t, v)
        r = rand(0.003, 0.019) * amount
        oval(p, X * r, Y * 0.579 * r, Z * 0.881 * r, scale if i % 3 else brass, w, 7, 5)


def bell(p, h, r, w, large):
    def flare(t, v, j=0):
        a = tau * v
        radius = (
            mesh.smooth([0.24, 0.606, 0.699, 0.692, 0.727, 0.774, 1.03], 6 * t) * r
            - 0.009 * j
        )
        return p + V((radius * sin(a), -radius * cos(a), -h * t))

    for j in [0, 1]:
        grid(
            36,
            47,
            lambda t, v: (flare(t, v, j), w, (v, t)),
            deep if j else patina,
            j == 1,
        )
    for j in [0.101, 0.231, 0.741, 0.861, 0.979]:
        tube(
            lambda v: flare(j, v),
            r * 0.057,
            w,
            brass if j in [0.231, 0.979] else iron,
            41,
            7,
        )
    oval(p, 0.271 * r * X, 0.271 * r * Y, 0.129 * r * Z, brass, w)
    for i in range(17):
        arc(
            [
                flare(0.269, i / 17),
                flare(0.613, (i + 0.179) / 17),
                flare(0.726, i / 17),
            ],
            r * 0.019,
            w,
            iron,
            11,
            5,
        )
        bead(flare(0.836, i / 17), r * 0.036, w, brass)
    if large:
        flakes(flare, w, 97, 0.72)


def link(p, q, n, r, w):
    for i in range(n):
        t = (i + 0.5) / n
        c = p.lerp(q, t)
        ring(
            c,
            (q - p) * (0.741 / n),
            (X if i % 2 else Y) * r,
            0.0031,
            w,
            iron if i % 4 else brass,
            11,
            5,
        )


# Extrude the cavity through both faces. Front and rear jambs share
# a continuous inner wall, leaving a clear view of the moving bell.
pathpoints = [
    (0, 1.683),
    (0.088, 1.661),
    (0.143, 1.603),
    (0.154, 1.519),
    (0.154, 1.216),
    (0.137, 1.172),
    (0, 1.162),
    (-0.137, 1.172),
    (-0.154, 1.216),
    (-0.154, 1.519),
    (-0.143, 1.603),
    (-0.088, 1.661),
    (0, 1.683),
]
shape = [V((a, 0, b)) for a, b in pathpoints]


def well(t, v):
    p = path(shape, v)
    d = p - V((0, 0, 1.409))
    return p + V((0.079 * d.x / 0.154, 0, 0.083 * d.z / 0.274)) * t


for side in sides:

    def rim(t, v):
        return well(t, v) + Y * side * (0.139 + 0.012 * sin(t * pi))

    grid(17, 79, lambda t, v: (rim(t, v), torso, (v, t)), patina, side > 0)
    for k in [0.019, 0.161, 0.826, 0.961]:
        tube(lambda v: rim(k, v), 0.006, torso, brass if k == 0.161 else iron, 73, 7)
    for i in range(53):
        p = rim(0.484, i / 53)
        bead(p, 0.008, torso, brass)
    flakes(rim, torso, 133)
for j in [0, 1]:

    def wall(t, v):
        return well(j, v) + Y * (t - 0.5) * 0.278

    grid(
        31, 91, lambda t, v: (wall(t, v), torso, (v, t)), patina if j else deep, j == 0
    )
    if j:
        flakes(wall, torso, 116)
for i in range(5):
    p = V((0.117 * sin(tau * i / 5), 0.081 * cos(tau * i / 5), 1.72))
    link(p, p + Z * 0.193, 9, 0.009, torso)
ring(V((0, -0.163, 1.724)), X * 0.027, Z * 0.027, 0.007, torso, brass)
ring(head + 0.149 * Z, X * 0.036, Z * 0.038, 0.009, H, brass)
bell(head + 0.113 * Z, 0.273, 0.149, H, True)
w = group("Bell")
p = lip - 0.232 * Z
link(lip, p, 13, 0.009, w)
bell(p, 0.143, 0.084, w, False)
w = group("Clapper")
arc([lip - Z * 0.289, lip - Z * 0.403], 0.007, w, brass)
bead(lip - Z * 0.403, 0.019, w, iron)
for i in range(11):
    p = head + 0.129 * X - 0.057 * Z
    w = group(f"Flake.{i}")
    oval(p, 0.012 * X, 0.008 * Y, 0.017 * Z, glow if i % 4 == 0 else scale, w, 9, 5)


def pipe(a, b, r, w):
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)

    def at(t, j):
        rad = r * (0.881 + 0.189 * cos(2 * t * pi) + 0.043 * cos(31 * t))
        return a.lerp(b, t) + rad * (u * cos(j * tau) + v * sin(j * tau))

    grid(28, 23, lambda t, j: (at(t, j), w, uv(434 + 79 * j, 893 + 231 * t)), panel)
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
    bell(h + 0.047 * Z, 0.133, 0.088, w, False)
    oval(h - 0.069 * Z + F * 0.019, 0.087 * X, 0.126 * Y, 0.042 * Z, iron, w, 23, 14)
    ring(h - 0.092 * Z + F * 0.019, 0.083 * X, 0.128 * Y, 0.009, w, brass)
    p = root + V((s * 0.212, 0.039, 0.066))
    q = p - Z * 0.349
    link(p, q, 19, 0.011, group(f"Link.{s}"))
    w = group(f"Drop.{s}")
    link(q, q - 0.253 * Z, 14, 0.011, w)
    bell(q - 0.253 * Z, 0.069, 0.032, w, False)
    a, k, h = arms[s]
    pipe(a, k, 0.041, group(f"Arm.{s}"))
    pipe(k, h, 0.047, group(f"Forearm.{s}"))
    for p, w in [(a, group(f"Arm.{s}")), (k, group(f"Forearm.{s}"))]:
        bead(p, 0.063, w, iron)
        ring(p + F * 0.036, 0.051 * X, 0.051 * Z, 0.008, w, brass)
        bead(p + F * 0.056, 0.021, w, patina)
    w = group(f"Hand.{s}")
    oval(h - 0.053 * Z, X * 0.037, Y * 0.071, Z * 0.087, patina, w, 21, 11)
    for i in range(5):
        p = h + V(
            (
                -0.023 * s if i == 0 else s * 0.006,
                0.028 * (i - 2),
                -0.057 if i == 0 else -0.116,
            )
        )
        u = group(f"Finger.{s}.{i}")
        a = p + V((s * (-0.041 if i == 0 else 0.009), 0.009 * (i - 2), -0.059))
        b = a + V((s * (-0.034 if i == 0 else -0.024), 0.006 * (i - 2), -0.057))
        c = b + V((-0.026 * s, 0.004 * (i - 2), -0.026 - 0.014 * (i % 2)))
        arc([p, a, b, c], lambda t: 0.011 * (1 - 0.697 * t), u, patina, 23, 7)
        for d in [a, b]:
            bead(d, 0.011, u, iron)
            ring(d, X * 0.011, Y * 0.011, 0.002, u, brass, 8, 5)
        bead(c, 0.005, u, brass)
        arc([p, h + 0.019 * s * X - 0.029 * Z], 0.007, w, brass)
    w = group(f"Chain.{s}")
    link(h, h - Z * (0.494 if s > 0 else 0.341), 28 if s > 0 else 19, 0.009, w)

mesh.finish("Green toll")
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
            -0.01 * breath + 0.039 * heat - 0.154 * cast + 0.092 * hit,
            -0.019
            - 0.011 * breath
            - 0.067 * step
            - 0.023 * step * cos(p * 2)
            - 0.049 * heat
            - 0.103 * cast
            - 0.083 * hit
            - 0.182 * kneel,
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
        + 0.317 * cast
        - 0.171 * hiss
        - 0.317 * hit
        - 0.348 * turn_in,
    ) @ Q(
        X,
        0.014 * sin(p)
        - 0.093 * cock
        + 0.179 * cast
        + 0.039 * step
        - 0.176 * hit
        + 0.091 * recover
        + 0.274 * kneel,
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
    toll = Q(
        X,
        0.143 * sin(p)
        + 0.23 * step * cos(p)
        + 0.61 * heat
        + 0.379 * cock
        - 0.845 * cast
        + 0.337 * hiss
        + 0.448 * hit
        - 0.319 * recover
        + 0.723 * raise_up
        - 0.986 * turn_in
        + 0.266 * bow,
    ) @ Q(Y, 0.047 * cos(p) - 0.086 * heat + 0.087 * cast - 0.097 * hit)
    key("Bell", toll)
    key(
        "Clapper",
        Q(
            X,
            0.193 * sin(p - 0.412)
            + 0.314 * step
            + 0.671 * cock
            - 0.661 * cast
            + 0.516 * hiss
            + 0.448 * hit
            + 0.714 * raise_up
            - 0.871 * turn_in
            + 0.261 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.617 * s
        start = chest + turn @ (a - chest)
        target = h + V(
            (
                s
                * (
                    0.027 * breath
                    - 0.124 * heat
                    - 0.217 * cock
                    + 0.097 * cast
                    + 0.129 * hit
                    + 0.102 * raise_up
                    - 0.213 * turn_in
                    - 0.044 * bow
                ),
                s * 0.143 * step * cos(p)
                - 0.151 * heat
                - 0.237 * cock
                - 0.329 * cast
                - 0.119 * hiss
                - 0.251 * hit
                - 0.144 * raise_up
                - 0.314 * turn_in
                - 0.221 * bow,
                0.022 * sin(phase)
                + 0.061 * step
                + 0.421 * heat
                + 0.236 * cock
                + 0.541 * cast
                + 0.179 * hiss
                + 0.316 * hit
                + 0.611 * raise_up
                + 0.286 * turn_in
                + 0.156 * bow,
            )
        )
        rotation = Q(
            Z,
            s
            * (
                0.053 * breath
                - 0.319 * heat
                - 0.127 * cast
                + 0.277 * hit
                + 0.551 * raise_up
            ),
        ) @ Q(
            X,
            0.061 * sin(phase)
            - 1.171 * heat
            - 0.872 * cock
            - 1.246 * cast
            - 0.376 * hiss
            - 0.637 * hit
            - 1.743 * raise_up
            - 0.816 * turn_in
            + 0.274 * bow,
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
            f"Chain.{s}",
            rotation.inverted()
            @ Q(
                X,
                0.114 * cos(phase)
                + 0.169 * step
                + 0.49 * cock
                - 0.731 * cast
                + 0.327 * hiss
                + 0.268 * hit
                - 0.336 * turn_in,
            ),
        )
        key(
            f"Link.{s}",
            Q(
                Y,
                -s
                * (
                    0.124
                    + 0.054 * sin(phase)
                    + 0.211 * step
                    + 0.139 * cast
                    + 0.217 * hit
                    + 0.184 * kneel
                ),
            )
            @ Q(
                X,
                0.174 * sin(phase)
                + 0.201 * step * cos(phase)
                + 0.148 * heat
                - 0.247 * cast
                + 0.343 * hit
                + 0.171 * turn_in,
            ),
        )
        key(
            f"Drop.{s}",
            Q(
                X,
                0.189 * sin(phase - 0.677)
                + 0.184 * step * cos(phase)
                + 0.217 * heat
                - 0.237 * cast
                + 0.377 * hit
                + 0.191 * turn_in,
            ),
        )
        for i in range(5):
            key(
                f"Finger.{s}.{i}",
                Q(
                    Y,
                    s
                    * (
                        0.081 * sin(phase + i * 0.556)
                        + 0.273 * heat
                        + 0.319 * cock
                        - 0.284 * cast
                        + 0.347 * hit
                        - 0.464 * raise_up
                        + 0.331 * turn_in
                    ),
                ),
            )
    # Oxide rises from the crown in idle and travels toward the listener.
    qhead = Q(
        Z,
        -0.097
        + 0.095 * breath
        - 0.218 * heat
        + 0.362 * cast
        - 0.341 * hit
        + 0.476 * raise_up
        - 0.491 * turn_in,
    ) @ Q(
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
    )
    for i in range(11):
        u = (t + i / 11) % 1
        floatup = V((0.037 + 0.047 * sin(7 * u + i), 0.094 * cos(8 * u), 0.291 * u))
        flight = cue(33 + i, 50 + i, 50.01 + i, 69 + i)
        source = (
            chest + offset + turn @ (head - chest + qhead @ (0.129 * X - 0.057 * Z))
        )
        dest = V((0.086 * sin(i * 2.214), -1.531 + 0.041 * i, 1.387 + 0.044 * i))
        n = f"Flake.{i}"
        key(
            n,
            Q(Y, 2 * p + i),
            ((0.5 - 0.5 * cos(tau * u)) * floatup).lerp(
                (turn @ qhead).inverted() @ (dest - source), flight
            ),
        )
        r = max(0.002, sin(pi * u)) * (1 + 0.441 * heat + 1.796 * flight)
        b = rig.pose.bones[n]
        b.scale = (r,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
