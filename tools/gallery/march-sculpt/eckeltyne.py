"""Eckel Tyne • Night apothecary. Blender 4.3 -- model.glb."""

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
    "Eckel Tyne", bpy.data.armatures.new("Court of Hide and Horn")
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
rng = random.Random(62216)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.927))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.177, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.208, 0, 1.656))
    elbow = V((s * 0.337, 0.01, 1.329))
    wrist = V((s * 0.411, -0.241, 1.089)) if s < 0 else V((0.438, -0.263, 1.144))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
ringp = arms[1][2] - 0.086 * Y - 0.059 * Z
beam = ringp - 0.147 * Z
spoon = arms[-1][2] - 0.074 * Y - 0.063 * Z
moth = beam + 0.114 * X - 0.169 * Z
joint("Steelyard", ringp, beam, "Hand.1")
joint("Spoon", spoon, spoon - 0.169 * Z, "Hand.-1")
joint("Beam", beam, beam + 0.134 * X, "Steelyard")
joint("Jaw", head - 0.103 * Y - 0.047 * Z, head - 0.167 * Y - 0.069 * Z, "Head")
joint("Cape", chest + 0.151 * Y, chest + 0.351 * Y - 0.779 * Z, "Root")
for s in sides:
    p = beam + 0.114 * s * X
    joint(f"Pan.{s}", p, p - 0.209 * Z, "Beam")
    p = head + V((s * 0.084, -0.017, 0.037))
    joint(f"Ear.{s}", p, p + 0.159 * s * X + 0.221 * Z, "Head")
    p = V((s * 0.153, 0.109, 1.596))
    q = V((s * 0.437, 0.231, 2.043))
    joint(f"Wing.{s}", p, q, "Chest")
    joint(f"Fold.{s}", q, q + 0.299 * s * X - 0.627 * Z, f"Wing.{s}")
    p = V((s * 0.137, -0.171, 1.213))
    joint(f"Vial.{s}", p, p - 0.193 * Z, "Root")
joint("Moth", moth, moth + 0.041 * Z, "Pan.1")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/pelt_court/eckel_tyne.png"
panel = mesh.front = paint(
    "Apothecary brocade", source if source.exists() else base / source.name
)
texture = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
texture.scale(640, 960)
texture.pack()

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
    return (x / 1024, 1 - y / 1536)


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


skin = finish("Soot shadow", (0.344, 0.224, 0.167))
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
mm = 0.000468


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


noise = np.random.default_rng(7412)
velvet = finish("Burgundy", (0.086, 0.027, 0.029), 0.026, 0.716)
welt = finish("Saddle stitch", (0.196, 0.124, 0.069))
tar = finish("Oiled hide", (0.049, 0.031, 0.022))
cream = finish("Cotton", (0.459, 0.349, 0.247))
grey = finish("Iron grey", (0.211, 0.181, 0.159))
white = finish("Snow at the temples", (0.384, 0.338, 0.319))
golden = finish("Brass", (0.521, 0.321, 0.135), 0.621, 0.389)
rose = finish("Distillate", (0.589, 0.109, 0.186), 0.279, 0.262, 0.087)
ruby = finish("Wineglass", (0.191, 0.027, 0.045), 0.113, 0.217, 0.27)
mirror = finish("Flare", (0.631, 0.179, 0.235), 0.153, 0.261, 0.17)

umber = finish("Umber underfur", (0.076, 0.027, 0.011))
tuft = finish("Guard tips", (0.166, 0.076, 0.031))
membrane = finish("Pinna", (0.306, 0.104, 0.081), 0.041, 0.519)
flush = finish("Wrinkled rostrum", (0.331, 0.111, 0.089), 0.043, 0.269)
iris = finish("Moon iris", (0.011, 0.006, 0.003), 0.107, 0.113)
night = finish("Midnight teal", (0.013, 0.029, 0.034))
velvet = finish("Flight", (0.129, 0.041, 0.021), 0.119, 0.376)
lapis = finish("Grain of sleep", (0.013, 0.071, 0.521), 0.211, 0.201, 1.13)
mint = finish("Dream phial", (0.071, 0.411, 0.341), 0.16, 0.176, 0.631)
leathercoat = finish("Sealed hide", (0.119, 0.039, 0.024), 0.219, 0.296)
linen = finish("Ruffle", (0.476, 0.339, 0.199))
moon = finish("Pale Measure", (0.439, 0.497, 0.451), 0.213, 0.269, 0.319)


# Nose leaf, paired pads, tragus and whiskers sit on a short broad muzzle.
def fur(t, v):
    a = v * tau
    b = pi * t
    return (
        head + V((0.123 * sin(a) * sin(b), -0.103 * cos(a) * sin(b), 0.133 * cos(b))),
        H,
        uv(481 + 18 * sin(5 * a), 151 + 39 * t),
    )


grid(29, 44, fur, panel, True)
oval(head - 0.113 * Y - 0.029 * Z, 0.079 * X, 0.047 * Y, 0.047 * Z, tuft, H, 21, 14)
oval(head - 0.128 * Y - 0.061 * Z, 0.059 * X, 0.03 * Y, 0.023 * Z, sable, H, 19, 9)
oval(head - 0.138 * Y - 0.084 * Z, 0.051 * X, 0.031 * Y, 0.027 * Z, umber, group("Jaw"))
oval(head - 0.166 * Y - 0.061 * Z, 0.023 * X, 0.007 * Y, 0.009 * Z, flush, group("Jaw"))
for j in range(237):
    a = rand(0, tau)
    b = rand(0.041, 2.93)
    v = V((sin(a) * sin(b), -cos(a) * sin(b), cos(b)))
    p = head + V((v.x * 0.117, v.y * 0.099, v.z * 0.124))
    d = p + v * rand(0.015, 0.027) + 0.021 * Y - 0.011 * Z
    if v.y < -0.379 and b > 1.016:
        continue
    arc(
        [p, p.lerp(d, 0.5) + 0.009 * Z, d],
        lambda t: 0.0049 * (1 - t),
        H,
        tuft if j % 5 == 0 else umber,
        6,
        4,
    )
for s in sides:
    q = head + V((s * 0.061, -0.093, 0.006))
    oval(q, 0.031 * X, 0.026 * Y, 0.031 * Z, sable, H, 21, 11)
    ring(q - 0.013 * Y, 0.026 * X, 0.025 * Z, 0.004, H, leather)
    oval(q - 0.009 * Y, 0.024 * X, 0.026 * Y, 0.024 * Z, iris, H, 23, 12)
    bead(q + 0.008 * Z - 0.0325 * Y - 0.006 * X, 0.0031, H, moon)
    bead(q - 0.003 * Z - 0.033 * Y + 0.007 * X, 0.0014, H, pearl)
    for j in range(31):
        p = q + V((0.004 * s, 0.007, 0.027))
        r = p + V((s * rand(0.037, 0.093), 0.029, rand(-0.076, 0.057)))
        arc(
            [p, p.lerp(r, 0.5) + 0.021 * Z, r],
            lambda t: 0.0039 * (1 - t),
            H,
            tuft if j % 4 == 0 else umber,
            11,
            4,
        )
    c = head + V((s * 0.017, -0.164, -0.013))
    oval(c, 0.023 * X, 0.015 * Y, 0.027 * Z, flush, H, 17, 11)
    oval(c - 0.013 * Y, 0.008 * X, 0.006 * Y, 0.013 * Z, sable, H)
    for j in range(3):
        arc(
            [
                c - 0.011 * Y + 0.017 * Z,
                c + 0.019 * s * X - 0.011 * Y,
                c + 0.029 * s * X - 0.003 * Y - 0.024 * Z - 0.004 * j * Z,
            ],
            0.0026,
            H,
            membrane,
            11,
        )
    arc(
        [
            c - 0.017 * s * X + 0.034 * Z,
            c - 0.009 * s * X + 0.021 * Z,
            c + 0.004 * s * X - 0.019 * Z,
        ],
        0.004,
        H,
        flush,
    )
    p = head + V((s * 0.035, -0.153, -0.047))
    arc([p, p - 0.019 * Z - 0.006 * Y], lambda t: 0.0046 * (1 - t), H, linen)
    for j in range(13):
        p = head + V((s * 0.043, -0.14, rand(-0.056, -0.023)))
        r = p + V((s * rand(0.094, 0.159), rand(-0.057, 0.011), rand(-0.071, 0.036)))
        arc(
            [p, p.lerp(r, 0.5) + 0.016 * Z, r],
            lambda t: 0.0011 * (1 - t),
            H,
            whisker,
            11,
            4,
        )
    w = group(f"Ear.{s}")

    def pinna(t, v):
        a = pi * t
        width = 0.081 * sin(a) ** 0.637
        return head + V(
            (
                s * (0.067 + 0.167 * t + width * (2 * v - 1)),
                0.011
                + 0.086 * t
                - 0.136 * sin(a) * (v - 0.5) ** 2
                - 0.037 * v
                - 0.021 * sin(pi * 2 * t),
                -0.024 + 0.304 * t - 0.081 * (v - 0.5) * sin(a),
            )
        )

    grid(
        31,
        21,
        lambda t, v: (pinna(t, v), w, uv(349 + 52 * v, 119 + 71 * (1 - t))),
        panel,
        s < 0,
    )
    for v in (0, 1):
        tube(lambda t: pinna(t, v), lambda t: 0.008 * (1 - 0.49 * t), w, tuft, 24, 5)
    for j in range(7):
        tube(
            lambda v: pinna(0.186 + 0.089 * j + 0.046 * sin(pi * v), v) - 0.002 * Y,
            0.0023,
            w,
            leather,
            17,
            4,
        )
    p = head + V((s * 0.111, -0.037, 0.02))
    arc(
        [p, p + 0.059 * s * X + 0.024 * Z, p + 0.061 * s * X + 0.089 * Z],
        lambda t: 0.021 * (1 - t),
        w,
        membrane,
        18,
    )
for i in range(187):
    a = rand(-0.881, 0.881)
    b = rand(0.381, 1.397)
    p = fur(b / pi, a / tau)[0]
    d = V(
        (0.026 * sin(a) + rand(-0.004, 0.004), -0.009 + 0.036 * cos(b), 0.026 * sin(b))
    )
    arc(
        [p + 0.007 * Y, p - 0.004 * Y, p + d],
        lambda t: 0.0041 * (1 - t * 0.981),
        H,
        tuft if i % 3 == 0 else umber,
        6,
        4,
    )
for s in sides:
    for j in range(44):
        p = head + V(
            (s * rand(0.036, 0.065), rand(-0.114, -0.079), rand(-0.061, -0.013))
        )
        q = p + V((s * rand(0.031, 0.083), 0.001, rand(-0.017, 0.026)))
        arc(
            [p, p.lerp(q, 0.397) - 0.017 * Y, q],
            lambda t: 0.005 * (1 - t),
            H,
            tuft if j % 4 else umber,
            6,
            4,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.251, 0.192, 0.999),
            (0.249, 0.197, 1.087),
            (0.159, 0.124, 1.279),
            (0.185, 0.145, 1.411),
            (0.211, 0.157, 1.519),
            (0.208, 0.138, 1.608),
            (0.196, 0.121, 1.683),
            (0.097, 0.098, 1.726),
        ],
        u,
    )
    fold = 0.007 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
    return V(
        (
            (x + fold) * sin(a),
            -(y + fold) * cos(a) - 0.017 - 0.018 * u,
            z + 0.044 * (1 - u) ** 7 * sin(3 * a),
        )
    )


def jw(t):
    return mix("Hem", "Chest", ease((t - 0.19) / 0.33))


grid(
    36,
    76,
    lambda u, v: (
        jerkin(u, tau * v),
        jw(u),
        uv(514 + 19 * sin(v * tau), 531 - 113 * u),
    ),
    panel,
)
grid(
    17,
    43,
    lambda t, v: (
        head
        + V((0.059 * sin(tau * v), 0.007 - 0.059 * cos(tau * v), 0.246 * t - 0.306)),
        torso,
        (t, v),
    ),
    skin,
)


for j in range(3):
    w = group("Chest")

    def ruff(t, v):
        a = tau * v
        r = 0.079 + 0.06 * t + 0.019 * j + 0.007 * sin(29 * a)
        return head + V(
            (
                r * sin(a),
                -r * cos(a),
                -0.246 + 0.096 * t + 0.011 * j + 0.017 * sin(21 * a),
            )
        )

    grid(9, 112, lambda t, v: (ruff(t, v), w, (t, v)), linen)
    tube(lambda v: ruff(1, v), 0.004, w, leather, 87, 4)
for j in range(9):
    c = jerkin(0.317 + 0.057 * j, 0.163, 0.016)
    bead(c, 0.013, torso, brass)
for j in range(3):
    t = 0.271 + 0.031 * j
    tube(lambda v: jerkin(t, tau * v, 0.016), 0.023, waist, leathercoat, 37, 6)
c = jerkin(0.301, 0.047, 0.044)
arc(
    [
        c + a * 0.051 * X + b * 0.036 * Z
        for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]
    ],
    0.007,
    waist,
    brass,
    23,
)
c = jerkin(0.506, -0.311, 0.017)
ring(c, 0.056 * X, 0.056 * Z, 0.006, torso, brass)
for j in range(12):
    d = cos(j * tau / 12) * X + sin(j * tau / 12) * Z
    arc([c + 0.043 * d, c + 0.056 * d], 0.003, torso, brass, 6, 4)
arc(
    [c + 0.039 * X + 0.019 * Z, c, c - 0.019 * X + 0.041 * Z],
    0.003,
    torso,
    brass,
    11,
    5,
)
for s in sides:
    w = group(f"Vial.{s}")
    for j in range(4):
        p = V((s * (0.081 + 0.051 * j), -0.217 + 0.019 * j, 1.17 - 0.017 * j))
        m = mint if j % 2 else lapis
        arc([p - 0.107 * Z, p], 0.021, w, m)
        bead(p - 0.111 * Z, 0.021, w, m)
        for i in range(3):
            ring(p - 0.021 * i * Z, 0.021 * X, 0.021 * Y, 0.004, w, brass, 13, 4)
        bead(p, 0.019, w, wood)
    w = group(f"Tail.{s}")
    c = V((s * 0.236, -0.073, 1.06))
    oval(c, 0.06 * X, 0.103 * Y, 0.157 * Z, leathercoat, w, 13, 11)
    ring(c - 0.029 * Y, 0.059 * X, 0.164 * Z, 0.006, w, wood)
    bead(c - 0.107 * Y, 0.017, w, brass)


def cloak(t, v):
    a = (v - 0.5) * 3.989
    r = 0.208 + 0.241 * t + 0.031 * sin(17 * a + t * 6)
    return V(
        (
            r * sin(a),
            0.063 + r * cos(a),
            1.569 - 1.25 * t + 0.041 * cos(11 * a) + 0.043 * t * sin(19 * a),
        )
    )


def weight(t):
    return mix("Chest", "Cape", ease((t - 0.079) / 0.473))


grid(
    29,
    81,
    lambda t, v: (cloak(t, v), weight(t), uv(177 + 56 * sin(tau * v), 829 + 437 * t)),
    panel,
)
for i in range(13):
    tube(lambda t: cloak(t, i / 12), 0.008, weight, leathercoat, 24, 5)
for s in sides:
    p = V((s * 0.153, 0.109, 1.596))
    q = V((s * 0.437, 0.231, 2.043))
    w = group(f"Wing.{s}")
    arc(
        [p, p + 0.081 * s * X + 0.141 * Y, q - 0.133 * s * X - 0.183 * Z, q],
        lambda t: 0.057 - 0.026 * t,
        w,
        leathercoat,
        21,
    )
    bead(q, 0.044, w, leather)
    arc(
        [q, q + 0.086 * Z - 0.041 * s * X, q + 0.101 * Z - 0.106 * s * X],
        lambda t: 0.026 * (1 - t),
        w,
        sable,
        13,
    )

    def ray(i, t):
        stop = V(
            (
                s * (0.253 + 0.144 * i),
                0.437 - 0.031 * i,
                [0.947, 1.213, 1.183, 1.277, 1.271][i],
            )
        )
        return q.lerp(stop, t) + V(
            (
                0.046 * s * sin(pi * t) * i * 0.65,
                0.047 * sin(pi * t),
                0.097 * sin(t * pi),
            )
        )

    for i in range(4):

        def flight(t, v):
            return ray(i, t).lerp(ray(i + 1, t), v) + V(
                (0, 0.069 * sin(v * pi) * sin(t * pi), 0.146 * t * t * sin(pi * v))
            )

        def foldweight(t, v=0):
            if i == 0:
                return mix(f"Wing.{s}", f"Fold.{s}", v * ease(t / 0.411))
            return mix(f"Wing.{s}", f"Fold.{s}", ease(t / 0.411))

        grid(
            17,
            16,
            lambda t, v: (
                flight(t, v),
                foldweight(t, v),
                uv(106 + 33 * sin(v * pi), 221 + 211 * t),
            ),
            panel,
            s < 0,
        )
        tube(
            lambda t: ray(i, t), lambda t: 0.024 - 0.016 * t, foldweight, leather, 17, 6
        )
        for j in [1, 2, 3]:
            tube(
                lambda t: flight(t, j / 4),
                0.0024,
                lambda t: foldweight(t, j / 4),
                velvet,
                16,
                4,
            )
    tube(
        lambda t: ray(4, t), lambda t: 0.024 - 0.016 * t, foldweight, leathercoat, 17, 6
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
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(604 + 17 * sin(v * tau), 941 + 183 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.006, lw(i), tar, 32)
    for i in [0.712, 0.877]:
        ring(leg(i, 0.5), X * 0.021, Z * 0.013, 0.004, lw(i), brass, 16, 5)

    def boot(t, v):
        a = tau * v
        q = 1 - 0.55 * t * t
        return h + V(
            (
                0.081 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(529 + 32 * sin(v * tau), 1228 + 137 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (413, 1339))
    for i in range(3):
        arc(
            [
                h
                + V(
                    (
                        0.059 * k,
                        -0.116 + 0.019 * i,
                        0.025 - 0.011 * i + 0.028 * (1 - k * k),
                    )
                )
                for k in [-1, 0, 1]
            ],
            0.005,
            shoe,
            tar,
            9,
        )
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.093, 0.091, 0.085, 0.094, 0.094, 0.078, 0.067, 0.055, 0.043],
        lambda u, v: uv(
            251 + 13 * sin(tau * v),
            573 + 51 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (387, 421))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(211, 607 if i < 0.55 else 631, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    for j in range(3):
        tube(
            lambda t: sleeve(0.811 + 0.029 * j + 0.016 * sin(t * tau * 9), t),
            0.009,
            sw(0.869),
            linen,
            41,
            6,
        )
    w = group(f"Hand.{s}")
    c = ringp if s > 0 else spoon
    arc([h, c], 0.037, w, umber)
    for j in range(4):
        q = c + X * (j - 1.5) * 0.023
        arc(
            [
                q + 0.021 * Y + 0.041 * Z,
                q - 0.023 * Y + 0.041 * Z,
                q - 0.041 * Y,
                q - 0.023 * Y - 0.021 * Z,
            ],
            0.011,
            w,
            leather,
            16,
        )
        arc(
            [q - 0.041 * Y, q - 0.041 * Y - 0.029 * Z, q - 0.009 * Y - 0.041 * Z],
            lambda t: 0.007 * (1 - t),
            w,
            sable,
        )
    arc(
        [h - 0.033 * s * X, c - 0.061 * s * X, c - 0.019 * s * X - 0.048 * Z],
        0.014,
        w,
        leather,
        11,
    )

w = group("Spoon")
d = V((0.079, -0.067, -0.244))
arc([spoon - d * 0.35, spoon + d], 0.008, w, moon)
oval(spoon + d, 0.037 * X, 0.017 * Y, 0.056 * Z, moon, w, 17, 9)
oval(spoon + d - 0.011 * Y, 0.031 * X, 0.009 * Y, 0.047 * Z, copper, w, 17, 9)
w = group("Steelyard")
ring(ringp, 0.029 * X, 0.029 * Z, 0.004, w, brass)
arc([ringp, beam], 0.007, w, brass)
w = group("Beam")
for j in range(3):
    arc([beam + s * 0.114 * X + 0.009 * j * Z for s in sides], 0.005, w, brass)
bead(beam, 0.021, w, brass)
for s in sides:
    w = group(f"Pan.{s}")
    p = beam + 0.114 * s * X
    q = p - 0.209 * Z
    for i in range(3):
        arc(
            [p, q + 0.081 * (cos(tau * i / 3) * X + sin(tau * i / 3) * Y)],
            0.0026,
            w,
            brass,
        )
    oval(q, 0.079 * X, 0.079 * Y, 0.019 * Z, copper, w, 19, 8)
    ring(q + 0.009 * Z, 0.077 * X, 0.077 * Y, 0.004, w, brass)
    if s < 0:
        for j in range(41):
            a = rand(0, tau)
            r = rand(0, 0.054)
            bead(
                q + V((r * sin(a), r * cos(a), rand(0.019, 0.037) + 0.036 - r * 0.56)),
                0.007,
                w,
                lapis,
            )
w = group("Moth")
for s in sides:
    oval(
        moth + 0.026 * s * X + 0.021 * Z,
        0.041 * (s * X + 0.517 * Z),
        0.009 * Y,
        0.019 * Z,
        moon,
        w,
    )
    arc([moth, moth + 0.054 * s * X + 0.039 * Z], 0.002, w, linen)

mesh.finish("Hour borrowed")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(3, 19, 26, 46)
    focus = cue(11, 30, 36, 49)
    cast = cue(34, 50, 50.01, 81)
    settle = cue(52, 64, 75, 94)
    gleam = cue(27, 44, 55, 72)
    hit = beat("Hit", 0.012, 0.232, 0.291, 0.833)
    return_to_stance = beat("Hit", 0.223, 0.441, 0.57, 1)
    examine = beat("Victory", 0.031, 0.33, 0.716, 0.991)
    exchange = beat("Victory", 0.302, 0.537, 0.612, 0.859)
    kneel = beat("Yield", 0.012, 0.936)
    bow = beat("Yield", 0.391, 0.961)
    breath = sin(p)
    offset = V(
        (
            0.013 * breath
            + 0.052 * step * cos(p)
            - 0.032 * gather
            + 0.014 * cast
            + 0.072 * hit,
            -0.01 * breath + 0.039 * gather - 0.168 * cast + 0.063 * hit,
            -0.019
            - 0.011 * breath
            - 0.062 * step
            - 0.023 * step * cos(p * 2)
            - 0.019 * gather
            - 0.057 * cast
            - 0.093 * hit
            - 0.081 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.208 * cos(phase) * F + 0.086 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.211 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.079) * 1.9)))
    turn = Q(
        Z,
        0.028 * breath
        + 0.052 * step * sin(p)
        + 0.263 * gather
        - 0.279 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.197 * cast
        + 0.034 * step
        - 0.198 * hit
        + 0.091 * return_to_stance
        + 0.309 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Y,
            -0.174
            + 0.114 * sin(p)
            + 0.187 * gather
            - 0.217 * cast
            + 0.364 * hit
            - 0.311 * examine
            + 0.247 * exchange,
        )
        @ Q(
            Z,
            0.097
            + 0.11 * breath
            + 0.306 * focus
            - 0.161 * cast
            + 0.311 * hit
            - 0.466 * examine,
        )
        @ Q(X, 0.071 * breath + 0.153 * cast - 0.189 * hit + 0.26 * bow),
    )
    key(
        "Jaw",
        Q(
            X,
            0.079
            + 0.069 * sin(p)
            + 0.156 * step
            + 0.243 * focus
            + 0.319 * cast
            + 0.197 * hit
            + 0.037 * examine
            + 0.113 * bow,
        ),
    )
    key(
        "Cape",
        Q(
            X,
            0.037 * cos(p)
            + 0.156 * step
            + 0.114 * gather
            + 0.149 * cast
            + 0.181 * hit
            + 0.317 * examine
            + 0.117 * bow,
        ),
    )
    key(
        "Moth",
        Q(
            Y,
            0.191 * sin(3 * p)
            + 0.32 * step
            + 0.56 * gather
            - 0.28 * cast
            + 0.67 * hit
            - 0.39 * examine,
        ),
        Z * (0.009 * sin(p) + 0.133 * cast + 0.051 * hit + 0.087 * exchange),
    )
    tilt = (
        0.159 * sin(p)
        + 0.114 * step
        + 0.217 * gather
        - 0.316 * cast
        + 0.286 * hit
        - 0.213 * examine
        + 0.141 * bow
    )
    key("Beam", Q(Y, tilt))
    key(
        "Spoon",
        Q(
            X,
            0.093 * sin(p)
            + 0.144 * step
            - 0.271 * gather
            - 0.186 * cast
            + 0.219 * hit
            - 0.236 * exchange
            + 0.176 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.819 * s
        key(f"Pan.{s}", Q(Y, -tilt))
        key(
            f"Vial.{s}",
            Q(
                X,
                0.071 * cos(phase)
                + 0.241 * step * cos(p)
                - 0.163 * gather
                + 0.187 * cast
                - 0.131 * hit
                + 0.267 * examine
                + 0.141 * bow,
            ),
        )
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.153 * sin(phase)
                    - 0.146 * step
                    + 0.317 * gather
                    - 0.146 * cast
                    + 0.34 * hit
                    - 0.217 * examine
                    + 0.294 * bow
                ),
            ),
        )
        wing = (
            0.091 * cos(phase)
            + 0.174 * step * sin(2 * p)
            + 0.273 * gather
            - 0.511 * cast
            + 0.319 * hit
            - 0.339 * examine
            + 0.411 * bow
        )
        key(
            f"Wing.{s}",
            Q(Z, s * wing)
            @ Q(
                Y,
                s
                * (
                    0.037 * breath
                    + 0.19 * focus
                    - 0.164 * cast
                    + 0.271 * hit
                    - 0.119 * exchange
                    + 0.133 * bow
                ),
            ),
        )
        key(
            f"Fold.{s}",
            Q(
                Z,
                s
                * (
                    0.167 * cos(phase)
                    + 0.181 * step
                    + 0.339 * gather
                    - 0.381 * cast
                    + 0.328 * hit
                    - 0.416 * examine
                    + 0.423 * bow
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            target = V(
                (
                    0.479
                    + 0.041 * sin(p)
                    - 0.149 * gather
                    + 0.181 * cast
                    - 0.163 * hit
                    - 0.269 * examine,
                    -0.419
                    + 0.113 * step * cos(p)
                    - 0.093 * gather
                    + 0.116 * cast
                    - 0.119 * hit
                    - 0.083 * examine,
                    1.94
                    + 0.047 * breath
                    - 0.211 * step
                    - 0.189 * gather
                    - 0.441 * cast
                    - 0.214 * hit
                    + 0.167 * examine
                    - 0.439 * bow,
                )
            )
            rotation = Q(
                Z,
                0.091 * sin(p)
                + 0.134 * step
                + 0.171 * gather
                - 0.436 * cast
                + 0.311 * hit
                - 0.249 * examine
                + 0.237 * bow,
            )
            key("Steelyard", rotation.inverted() @ Q(Z, 0.069 * sin(p) + 0.417 * cast))
        else:
            target = h + V(
                (
                    s
                    * (
                        0.049 * sin(phase)
                        - 0.19 * gather
                        + 0.106 * focus
                        - 0.241 * cast
                        + 0.184 * hit
                        - 0.176 * examine
                        - 0.123 * bow
                    ),
                    s * 0.136 * step * cos(p)
                    - 0.191 * gather
                    - 0.109 * focus
                    - 0.719 * cast
                    - 0.194 * hit
                    - 0.261 * examine
                    - 0.171 * bow,
                    0.023 * sin(p)
                    + 0.073 * step
                    + 0.393 * gather
                    + 0.117 * focus
                    + 0.39 * cast
                    + 0.173 * settle
                    + 0.251 * hit
                    + 0.541 * examine
                    + 0.138 * exchange
                    + 0.126 * bow,
                )
            )
            rotation = Q(
                Z,
                0.091 * sin(p)
                - 0.317 * gather
                + 0.081 * cast
                - 0.276 * hit
                + 0.396 * examine,
            ) @ Q(
                X,
                0.061 * sin(p)
                - 0.594 * gather
                - 0.719 * focus
                - 1.279 * cast
                - 0.57 * settle
                - 0.693 * hit
                - 1.171 * examine
                + 0.189 * bow,
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.007
        )
        top, low, slide = solve(
            a, k, h, start, target, s * 0.719 * X + 0.221 * Y - 0.713 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.071
                    + 0.028 * sin(phase)
                    + 0.123 * step
                    + 0.249 * cast
                    + 0.183 * hit
                    + 0.111 * bow
                ),
            ),
        )


bake(rig, (116, 48, 94, 26, 112, 76), pose)
