"""Buoy Corpse • Buoy Corpse. Blender 4.3 -- model.glb."""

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
    "Buoy Corpse", bpy.data.armatures.new("anchored-quarantine")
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
rng = random.Random(77336)
rand = rng.uniform
hub = V((0, 0, 1.719))
bones["Root"].head = hub
bones["Root"].tail = hub + 0.413 * Z
joint("Head", hub, hub + 0.351 * Z, "Root")
base = hub - 0.673 * Z
joint("Bell", base, base - 0.249 * Z, "Root")
joint("Waterline", hub, hub + 0.327 * Z, "Root")
spikes = []
for i in range(3):
    a = tau * i / 3
    outward = V((sin(a), -cos(a), 0))
    q = base + 0.236 * outward
    p = q + 0.167 * outward - 0.361 * Z
    n = f"Strut.{i}"
    spikes.append((n, q, p, outward))
    joint(n, q, p, "Root")
    joint(f"Spike.{i}", p, p - 0.313 * Z, n)
    c = hub + V((0, -0.401, 0.316 * (i - 1)))
    joint(f"Knock.{i}", c, c - 0.081 * Y, "Head")
for s in sides:
    c = hub + V((s * 0.417, 0, -0.037))
    q = c + V((s * 0.201, 0, -0.441 - 0.067 * s))
    joint(f"Chain.{s}", c, q, "Head")
    joint(f"Ballast.{s}", q, q - 0.137 * Z, f"Chain.{s}")

mesh.sculpt()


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


noise = np.random.default_rng(77896)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.024
salt = (
    0.014 * np.cos(x * 0.713 + y * 0.072)
    + 0.029 * np.sin(x * 0.084 + y * 0.031)
    + 0.039 * np.cos(0.114 * x)
)
shell = mesh.front = pigment(
    "Drowned iron", np.array((0.146, 0.134, 0.111)) + (grain + salt)[:, :, None], 0.581
)
edge = finish("Frosted brass", (0.317, 0.214, 0.123), 0.473, 0.489)
red = finish("Signal red", (0.487, 0.049, 0.031), 0.331, 0.386)
chip = finish("Flaked paint", (0.219, 0.116, 0.061), 0.459, 0.534)
dark = finish("Plumb", (0.029, 0.026, 0.021), 0.523, 0.416)
rivet = finish("Rivets", (0.227, 0.237, 0.216), 0.493, 0.374)
light = finish("Fog light", (0.796, 0.561, 0.249), 0.184, 0.229, 0.751)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


w = group("Head")


def skin(t, a):
    r = mesh.smooth(
        [0.306, 0.389, 0.419, 0.43, 0.426, 0.401, 0.346, 0.234, 0.076], t * 8
    )
    return hub + V((r * sin(a * tau), -r * cos(a * tau), -0.651 + 1.426 * t))


grid(46, 72, lambda t, v: (skin(t, v), w, (v, t)), shell)


def band(t, v):
    a = v * tau
    return skin(0.364 + 0.114 * t, v) + 0.004 * V((sin(a), -cos(a), 0))


grid(11, 79, lambda t, v: (band(t, v), w, (v, t)), red)
for i in range(12):
    v = (i + 0.5) / 12
    tube(lambda t: skin(t, v), 0.013, w, edge if i % 3 == 0 else dark, 31, 8)
    for j in range(13):
        t = 0.067 + 0.071 * j
        bead(skin(t, v), 0.014, w, rivet)
for t in [0.006, 0.051, 0.116, 0.363, 0.479, 0.739, 0.761, 0.946, 0.979]:
    tube(lambda v: skin(t, v), 0.018 if t in [0.051, 0.739] else 0.011, w, edge, 63, 7)
for i in range(196):
    t = rand(0.016, 0.989)
    v = rand(0, 1)
    q = band(t, v)
    n = V((sin(v * tau), -cos(v * tau), 0))
    r = rand(0.006, 0.023)
    oval(
        q,
        r * n.cross(Z),
        0.006 * n,
        r * 0.643 * Z,
        chip if i % 3 == 0 else dark,
        w,
        7,
        5,
    )
    if i % 4 == 0:
        arc(
            [q, q - 0.021 * Z + n * 0.002, q - 0.049 * Z],
            lambda t: 0.003 * (1 - t),
            w,
            rivet,
        )
for i in range(32):
    t = rand(0.156, 0.906)
    v = rand(0, 1)
    arc(
        [skin(t, v), skin(t - 0.044, v + 0.002), skin(t - 0.118, v - 0.001)],
        lambda t: 0.009 * (1 - t),
        w,
        chip,
        8,
        4,
    )
p = skin(1, 0)
oval(p, 0.101 * X, 0.101 * Y, 0.047 * Z, edge, w, 22, 12)
ring(p + 0.109 * Z, 0.061 * X, 0.077 * Z, 0.016, w, rivet, 34)

# Three movable knock plates with lips and twelve peened rivets each.
for i in range(3):
    q = hub + V((0, -0.401, 0.316 * (i - 1)))
    w = group("Head")
    ring(q, 0.133 * X, 0.141 * Z, 0.017, w, dark, 38)
    oval(q, 0.133 * X, 0.047 * Y, 0.137 * Z, dark, w)
    w = group(f"Knock.{i}")
    oval(q - 0.031 * Y, 0.121 * X, 0.033 * Y, 0.123 * Z, shell, w, 27, 12)
    ring(q - 0.041 * Y, 0.116 * X, 0.117 * Z, 0.008, w, edge)
    for j in range(12):
        a = tau * j / 12
        bead(q - 0.051 * Y + 0.107 * (sin(a) * X + cos(a) * Z), 0.011, w, rivet)
    for j in range(i + 1):
        p = q - 0.064 * Y + (j - i * 0.5) * 0.029 * X
        arc([p - 0.029 * Z, p + 0.034 * Z], 0.005, w, chip)
# Hollow underside bell and a captured iron tongue.
w = group("Bell")


def lip(t, v):
    r = 0.086 + 0.047 * t**3
    return base + V((r * sin(tau * v), -r * cos(tau * v), -0.246 * t))


grid(21, 37, lambda t, v: (lip(t, v), w, (v, t)), shell)
for t in [0.079, 0.27, 0.81, 0.996]:
    tube(lambda v: lip(t, v), 0.009, w, edge, 38)
arc([base, base - 0.216 * Z], 0.029, w, dark)
bead(base - 0.236 * Z, 0.043, w, light)

for n, q, p, r in spikes:
    w = group(n)
    arc([q, p], 0.027, w, shell)
    for v in [p, q]:
        bead(v, 0.054, w, edge)
        ring(v, 0.051 * X, 0.051 * Y, 0.007, w, dark)
    for j in range(5):
        a = q.lerp(p, 0.119 + 0.164 * j)
        ring(a, 0.041 * X, 0.041 * Y, 0.011, w, edge)
    w = group(n.replace("Strut", "Spike"))
    end = p - 0.483 * Z + 0.034 * r
    tube(lambda t: p.lerp(end, t), lambda t: 0.046 * (1 - t * t), w, dark, 17, 9)
    for s in sides:
        axis = Z.cross(r)
        for j in sides:
            a = p + 0.079 * s * axis - 0.093 * Z + 0.029 * j * r
            arc([p, a, end], lambda t: 0.016 * (1 - t), w, edge, 17, 6)
        bead(p + 0.043 * r - 0.071 * Z, 0.019, w, rivet)
for s in sides:
    w = group(f"Chain.{s}")
    c = hub + V((s * 0.417, 0, -0.037))
    q = c + V((s * 0.201, 0, -0.441 - 0.067 * s))
    for i in range(12):
        p = c.lerp(q, i / 11)
        ring(
            p,
            (q - c) * 0.071,
            0.024 * (Y if i % 2 else X),
            0.006,
            w,
            edge if i % 3 == 0 else dark,
            16,
            6,
        )
    r = 0.107 + 0.016 * s
    w = group(f"Ballast.{s}")
    p = q - 0.117 * Z
    oval(p, r * X, r * Y, r * Z, shell, w, 27, 14)
    for j in range(2):
        ring(p + 0.031 * j * Z, r * X, r * Y, 0.011, w, edge)
    for i in range(8):
        a = tau * i / 8
        tube(
            lambda t: p
            + r * (sin(t * pi) * (sin(a) * X + cos(a) * Y) + cos(t * pi) * Z),
            0.006,
            w,
            dark,
            19,
            5,
        )
    bead(p - r * Z, 0.021, w, edge)
w = group("Waterline")
for j in range(17):

    def wake(t):
        a = tau * (j + 0.844 * t) / 17
        r = 0.497 + 0.023 * sin(a * 8)
        return hub + V((r * sin(a), -r * cos(a), 0.013 * cos(6 * a)))

    tube(wake, 0.004, w, light, 6, 5)
    bead(wake(0.171), 0.009, w, rivet)

mesh.finish("The inland tide")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    pull = cue(3, 17, 25, 47)
    raise_up = cue(14, 32, 39, 56)
    hook = cue(32, 50, 50.01, 81)
    drain = cue(51, 68, 79, 93)
    hit = beat("Hit", 0.027, 0.261, 0.349, 0.731)
    recover = beat("Hit", 0.219, 0.524, 0.643, 0.997)
    toll = beat("Victory", 0.051, 0.331, 0.624, 0.927)
    turn = beat("Victory", 0.217, 0.537, 0.664, 0.991)
    lose = beat("Yield", 0.029, 0.911)
    fail = beat("Yield", 0.276, 0.989)
    shift = V(
        (
            0.036 * cos(p)
            + 0.076 * step * sin(p)
            - 0.117 * pull
            + 0.073 * hit
            - 0.061 * turn,
            0.046 * sin(p)
            - 0.061 * step * cos(p)
            + 0.157 * pull
            - 0.967 * hook
            + 0.217 * hit
            - 0.076 * toll,
            0.051 * sin(p)
            + 0.071 * step
            + 0.067 * step * cos(2 * p)
            + 0.224 * raise_up
            + 0.101 * hook
            + 0.133 * hit
            + 0.189 * toll
            - 0.049 * lose,
        )
    )
    body = Q(
        Z,
        0.073 * sin(p)
        + 0.123 * step * cos(p)
        - 0.191 * pull
        + 0.163 * hook
        + 0.276 * hit
        + 1.493 * turn
        - 0.319 * lose,
    ) @ Q(
        X,
        0.041 * cos(p)
        - 0.079 * step
        + 0.191 * raise_up
        - 0.284 * hook
        + 0.274 * hit
        - 0.193 * toll
        + 0.241 * fail,
    )
    key("Root", body, shift)
    key(
        "Head",
        Q(
            Y,
            0.029 * cos(p)
            + 0.087 * step * sin(p)
            - 0.139 * pull
            + 0.161 * hook
            - 0.197 * hit
            + 0.119 * turn
            - 0.231 * fail,
        )
        @ Q(
            X,
            0.049 * sin(p)
            + 0.077 * step
            - 0.133 * pull
            + 0.191 * hook
            - 0.271 * hit
            + 0.143 * toll
            + 0.149 * lose,
        ),
    )
    key(
        "Bell",
        Q(
            X,
            0.197 * sin(p)
            + 0.267 * step
            + 0.374 * raise_up
            - 0.741 * hook
            + 0.513 * drain
            + 0.461 * hit
            - 0.277 * recover
            + 0.719 * turn
            - 0.393 * fail,
        ),
    )
    key(
        "Waterline",
        Q(
            Z,
            p
            + 0.216 * step
            + 0.731 * pull
            + 1.194 * hook
            + 0.413 * hit
            + 1.271 * turn
            - 0.316 * lose,
        ),
        Z
        * (
            -0.263
            + 0.036 * sin(p)
            + 0.036 * step
            + 0.436 * raise_up
            + 0.218 * hook
            + 0.191 * hit
            + 0.539 * toll
            - 0.173 * lose
        ),
    )
    for i, (n, q, k, r) in enumerate(spikes):
        phase = p + tau * i / 3
        knock = cue(1 + i * 11, 6 + i * 11, 7 + i * 11, 13 + i * 11)
        key(
            n,
            Q(
                X,
                0.097 * sin(phase)
                + 0.231 * step * cos(phase)
                + 0.194 * knock
                - 0.973 * hook
                + 0.341 * drain
                - 0.316 * hit
                + 0.489 * turn
                + 0.431 * fail,
            )
            @ Q(
                Y,
                (i - 1)
                * (
                    0.066 * cos(p)
                    + 0.119 * step
                    + 0.341 * raise_up
                    - 0.197 * hook
                    + 0.163 * hit
                    + 0.391 * toll
                    - 0.187 * lose
                ),
            ),
        )
        key(
            f"Spike.{i}",
            Q(
                X,
                0.107 * cos(phase)
                + 0.233 * step
                + 0.539 * raise_up
                - 0.247 * hook
                - 0.411 * hit
                + 0.441 * recover
                - 0.673 * toll
                + 0.617 * lose,
            ),
        )
        key(
            f"Knock.{i}",
            Q(
                X,
                0.037 * sin(phase)
                + 0.061 * step
                + 0.109 * knock
                - 0.067 * hook
                + 0.137 * hit
                + 0.116 * toll
                - 0.083 * fail,
            ),
            F
            * (
                0.013
                + 0.009 * cos(phase)
                + 0.014 * step
                + 0.067 * knock
                + 0.037 * hook
                + 0.047 * hit
                + 0.029 * turn
                - 0.006 * lose
            ),
        )
    for s in sides:
        key(
            f"Chain.{s}",
            Q(
                Y,
                -s
                * (
                    0.077 * sin(p)
                    + 0.136 * step
                    + 0.318 * raise_up
                    + 0.171 * hook
                    + 0.427 * hit
                    + 0.611 * toll
                    - 0.267 * lose
                ),
            )
            @ Q(
                X,
                0.161 * sin(p + s)
                + s * 0.347 * step * cos(p)
                + 0.537 * pull
                - 1.061 * hook
                + 0.416 * drain
                - 0.436 * hit
                + 0.487 * recover
                + 0.731 * turn
                - 0.281 * fail,
            ),
        )
        key(
            f"Ballast.{s}",
            Q(
                X,
                0.163 * cos(p + s)
                + 0.171 * step
                - 0.334 * pull
                - 0.441 * hook
                + 0.364 * drain
                + 0.417 * hit
                - 0.571 * turn
                + 0.419 * lose,
            ),
        )


bake(rig, tuple(counts.values()), pose)
