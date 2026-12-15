"""Dessa Cawl • Quay copyist. Blender 4.3 -- model.glb."""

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
    "Dessa Cawl", bpy.data.armatures.new("Court of Hide and Horn")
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
rng = random.Random(89163)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.966))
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
    elbow = V((s * 0.446, -0.067, 1.334))
    wrist = V((s * 0.407, -0.397, 1.271)) if s < 0 else V((0.514, -0.178, 1.062))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
folio = arms[-1][2] + 0.046 * X - 0.061 * Y + 0.096 * Z
strap = arms[1][2] - 0.106 * Y
quill = folio + V((0.061, -0.051, 0.336))
joint("Folio", folio, folio + 0.184 * Z, "Hand.-1")
joint("Strap", strap, strap - 0.081 * Z, "Hand.1")
joint("Copy", strap, strap - 0.431 * Z, "Strap")
joint("Ghost", folio + 0.19 * Z, quill, "Folio")
joint("Quill", quill, quill + 0.117 * Z, "Ghost")
joint("Bill", head - 0.073 * Y, head - 0.255 * Y - 0.046 * Z, "Head")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
for s in sides:
    p = V((s * 0.247, 0.143, 1.617))
    joint(f"Wing.{s}", p, p + s * 0.291 * X - 0.811 * Z, "Chest")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/pelt_court/dessa_cawl.png"
panel = mesh.front = paint(
    "Quay copyist cloth", source if source.exists() else base / source.name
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
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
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


skin = finish("Soot shadow", (0.441, 0.381, 0.327))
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
mm = 0.000519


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

white = finish("Gull down", (0.639, 0.566, 0.497))
slate = finish("Storm", (0.157, 0.146, 0.141))
seal = finish("Red fleck", (0.391, 0.027, 0.007))
bill = finish("Bill", (0.721, 0.356, 0.039))
tarhat = finish("Tar felt", (0.009, 0.011, 0.016), 0.171, 0.294)
green = finish("Drowned hand", (0.093, 0.429, 0.331), 0.116, 0.323, 0.619)
yellow = finish("Fury", (0.594, 0.337, 0.039), 0.147, 0.234, 0.71)
webskin = finish("Mud reed", (0.279, 0.131, 0.093))
arc(
    [head - 0.297 * Z, head + 0.026 * Z],
    lambda t: 0.089 + 0.021 * cos(t * tau),
    torso,
    white,
    28,
    21,
)
oval(head, 0.096 * X, 0.137 * Y, 0.106 * Z, white, H, 29, 17)
for i in range(117):
    a = i * 2.399
    v = rand(0.016, 0.243)
    p = head + 0.089 * (X * sin(a) + Y * cos(a)) - v * Z
    arc(
        [
            p,
            p - 0.029 * Z + 0.016 * (X * sin(a) + Y * cos(a)),
            p - 0.076 * Z + 0.027 * (X * sin(a) + Y * cos(a)),
        ],
        lambda t: 0.013 * (1 - t),
        torso,
        white if i % 5 else linen,
        8,
        5,
    )
p = head - 0.113 * Y - 0.019 * Z
arc(
    [p + 0.056 * Y, p, p - 0.123 * Y - 0.006 * Z, p - 0.157 * Y - 0.047 * Z],
    lambda t: 0.034 * (1 - t**2),
    H,
    bill,
    25,
    11,
)
w = group("Bill")
arc(
    [p + 0.036 * Y - 0.023 * Z, p - 0.121 * Y - 0.036 * Z],
    lambda t: 0.021 - 0.009 * t,
    w,
    bill,
)
arc([p - 0.024 * Z, p - 0.127 * Y - 0.029 * Z], 0.004, w, wood)
for s in sides:
    q = head + V((s * 0.061, -0.086, 0.023))
    oval(q, 0.021 * X, 0.024 * Y, 0.024 * Z, fold, H)
    d = V((s * 0.733, -0.697, 0))
    oval(q + 0.011 * d, 0.016 * X, 0.016 * Y, 0.017 * Z, yellow, H)
    oval(q + 0.024 * d, 0.009 * X, 0.009 * Y, 0.011 * Z, tear, H)
    bead(q + 0.031 * d + 0.007 * Z, 0.0021, H, pearl)
    arc(
        [
            q + 0.039 * Y + 0.036 * Z + 0.021 * s * X,
            q + 0.023 * Z + 0.009 * d,
            q - 0.027 * Y + 0.013 * Z - 0.009 * s * X,
        ],
        0.011,
        H,
        white,
    )
    oval(
        p - 0.051 * Y + 0.022 * s * X + 0.009 * Z,
        0.003 * X,
        0.016 * Y,
        0.003 * Z,
        fold,
        H,
    )
    oval(
        p - 0.117 * Y - 0.037 * Z + 0.009 * s * X,
        0.007 * X,
        0.019 * Y,
        0.011 * Z,
        seal,
        w,
    )
c = head + 0.123 * Z + 0.057 * Y
oval(c, 0.193 * X, 0.181 * Y, 0.081 * Z, tarhat, H)


def hat(t, v):
    a = v * tau
    r = 0.119 + 0.231 * t
    return c + V(
        (r * sin(a), -r * cos(a), 0.043 * sin(3 * a) * t - 0.041 * t + 0.033 * cos(a))
    )


grid(
    11,
    91,
    lambda t, v: (hat(t, v), H, uv(331 + 16 * sin(v * tau), 141 + 19 * t)),
    panel,
)
tube(lambda t: hat(1, t), 0.009, H, tarhat, 91)
q = c - 0.103 * X - 0.131 * Y
arc([q, q + 0.217 * X + 0.216 * Z], 0.011, H, leather)
arc(
    [q + 0.217 * X + 0.216 * Z, q + 0.261 * X + 0.26 * Z],
    lambda t: 0.014 * (1 - t),
    H,
    brass,
)


def box(c, x, y, z, w, m):
    for u, v, r in [(x, y, z), (y, z, x), (z, x, y)]:
        for s in sides:
            grid(
                2,
                2,
                lambda a, b: (c + u * (2 * a - 1) + v * (2 * b - 1) + s * r, w, (a, b)),
                m,
                s < 0,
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
        uv(481 + 16 * sin(v * tau), 523 - 164 * u),
    ),
    panel,
)
grid(
    17,
    43,
    lambda t, v: (
        head
        + V((0.059 * sin(tau * v), 0.007 - 0.059 * cos(tau * v), 0.281 * t - 0.341)),
        torso,
        (t, v),
    ),
    skin,
)


for i in range(11):
    p = jerkin(0.159 + i * 0.059, 0, 0.019)
    arc([p - 0.034 * X, p + 0.034 * X], 0.006, torso, leather)
    bead(p, 0.009, torso, brass)
for i in range(25):
    a = i * tau / 25
    ring(
        jerkin(0.837 - 0.107 * cos(a), a, 0.061),
        0.031 * V((cos(a), sin(a), 0)),
        0.019 * Z if i % 2 else V((-0.019 * sin(a), 0.019 * cos(a), 0.011)),
        0.005,
        torso,
        brass,
        17,
    )


def cape(t, v):
    a = tau * v
    return V(
        (
            (0.106 + 0.21 * t) * sin(a),
            -(0.129 + 0.116 * t) * cos(a) - 0.027,
            1.801 - 0.249 * t**2 + 0.013 * sin(13 * a) * t,
        )
    )


grid(
    13,
    83,
    lambda t, v: (cape(t, v), torso, uv(361 + 33 * sin(tau * v), 321 + 113 * t)),
    panel,
)
tube(lambda t: cape(1, t), 0.009, torso, copper, 111)
for s in sides:

    def tunic(t, v):
        a = s * (pi * v + 0.387 * t**2 * (1 - v))
        fold = 0.016 * sin(a * 17 + 2 * t)
        return root + V(
            (
                (0.217 + 0.304 * t + fold) * sin(a),
                -(0.219 + 0.18 * t + fold) * cos(a),
                0.111 - 0.883 * t + 0.047 * t * sin(a * 11) + 0.227 * t * (1 - v) ** 6,
            )
        )

    def wt(t, v):
        return mix(
            "Root",
            "Hem" if v < 0.327 else f"Tail.{s}" if v < 0.619 else "Wrap",
            ease(t * 1.511),
        )

    grid(
        28,
        91,
        lambda t, v: (tunic(t, v), wt(t, v), uv(346 + 51 * sin(pi * v), 706 + 447 * t)),
        panel,
        s < 0,
    )
    tube(lambda t: tunic(t, 0), 0.007, lambda t: wt(t, 0), copper, 49)
    w = group(f"Wing.{s}")
    p = V((s * 0.247, 0.149, 1.616))
    oval(p - 0.192 * Z + 0.074 * s * X, 0.145 * X, 0.141 * Y, 0.257 * Z, tarhat, w)
    for row in range(3):
        for i in range(15):
            t = i / 14
            c = p + V(
                (
                    s * (0.021 + 0.127 * t),
                    0.133 * cos(pi * t) - 0.053 * row,
                    -0.106 - 0.087 * i / 15 + 0.021 * row,
                )
            )
            d = V(
                (
                    s * (0.118 * t + 0.081),
                    0.319 - 0.257 * t,
                    -0.867 - 0.217 * t + 0.281 * row,
                )
            )
            side = 0.061 * V((s * 0.811, 0.793, 0))
            grid(
                13,
                7,
                lambda u, v: (
                    c
                    + u * d
                    + side * (v * 2 - 1) * sin(pi * u) ** 0.6
                    + V((s * 0.049, -0.057, 0)) * sin(u * pi),
                    w,
                    (u, v),
                ),
                [tarhat, slate, white][(row + (1 if i % 7 == 0 else 0)) % 3],
                s < 0,
            )
            arc(
                [c, c + 0.5 * d + V((s * 0.049, -0.057, 0)), c + d],
                lambda t: 0.007 - 0.006 * t,
                w,
                slate,
                13,
                5,
            )
for i in range(2):
    tube(lambda t: jerkin(0.106 + 0.071 * i, tau * t, 0.031), 0.017, waist, tar, 61)
for i in range(4):
    p = root + V((0.131 + 0.028 * i, -0.227, 0.09 - 0.019 * i))
    ring(p, 0.019 * X, 0.026 * Z, 0.005, waist, brass, 13)
    arc([p - 0.019 * Z, p - 0.134 * Z, p - 0.134 * Z + 0.023 * X], 0.006, waist, brass)
    p = root + V((-0.084 - 0.043 * i, -0.247, -0.049 + 0.017 * i))
    oval(p, 0.029 * X, 0.031 * Y, 0.049 * Z, ruby if i % 2 else tear, waist)
    ring(p + 0.029 * Z, 0.024 * X, 0.024 * Y, 0.009, waist, copper)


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
    arc([a, k], lambda t: 0.097 - 0.041 * t, group(f"Thigh.{s}"), tarhat, 14)
    w = group(f"Shin.{s}")
    arc([k, h], lambda t: 0.023 + 0.012 * (1 - t) ** 3 + 0.008 * t**7, w, webskin, 18)
    for j in range(24):
        t = j / 24
        r = 0.023 + 0.012 * (1 - t) ** 3 + 0.008 * t**7
        ring(k.lerp(h, t), r * X, r * Y, 0.002, w, sclera, 14, 5)
    oval(h - 0.055 * Z, 0.031 * X, 0.041 * Y, 0.054 * Z, webskin, shoe)
    oval(h - 0.099 * Z, 0.037 * X, 0.051 * Y, 0.0117 * Z, webskin, shoe, 16, 10)

    def toe(t, i):
        return h + V((0.133 * t * i, -(0.254 - 0.051 * abs(i)) * t, -0.082 - 0.019 * t))

    for j in [-1, 0]:
        grid(
            8,
            13,
            lambda t, v: (
                toe(t * (0.976 - 0.211 * sin(pi * v)), j + v)
                + 0.009 * sin(t * pi) * sin(v * pi) * Z,
                shoe,
                (v, t),
            ),
            webskin,
        )
    for i in [-1, 0, 1]:
        tube(lambda t: toe(t, i), lambda t: 0.015 - 0.008 * t, shoe, webskin, 13)
        arc([toe(0.95, i), toe(1.081, i)], lambda t: 0.006 * (1 - t), shoe, sable)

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
            216 + 17 * sin(tau * v),
            411 + 63 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (454, 414))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(337, 511 if i < 0.55 else 556, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    w = group(f"Hand.{s}")
    if s < 0:
        arc(
            [h, folio - 0.151 * Z, folio + 0.041 * X - 0.146 * Z - 0.057 * Y],
            0.039,
            w,
            tarhat,
        )
        for i in range(4):
            p = folio + 0.027 * (i - 1) * X - 0.061 * Y - 0.134 * Z
            arc(
                [p - 0.031 * X - 0.041 * Z, p, p + 0.071 * X + 0.02 * Z],
                lambda t: 0.016 - 0.009 * t,
                w,
                tarhat,
            )
        arc(
            [
                h,
                folio - 0.071 * X - 0.069 * Y - 0.131 * Z,
                folio - 0.083 * X - 0.071 * Y - 0.038 * Z,
            ],
            0.017,
            w,
            tarhat,
        )
    else:
        arc([h, strap], 0.043, w, tarhat)
        for i in range(4):
            p = strap + (0.023 * i - 0.034) * X
            arc([p + 0.043 * Z, p - 0.039 * Y, p - 0.041 * Z], 0.014, w, tarhat)
        arc(
            [h - 0.031 * X, strap - 0.056 * X, strap - 0.017 * X - 0.049 * Y],
            0.017,
            w,
            tarhat,
        )
    for i in range(4):
        tube(lambda t: sleeve(0.739 + 0.043 * i, t), 0.016, group(lower), white, 23)


def volume(w, c):
    box(c, 0.129 * X, 0.045 * Y, 0.176 * Z, w, linen)
    box(c - 0.128 * X, 0.052 * Y, 0.019 * X, 0.184 * Z, w, wood)
    for i in range(5):
        box(
            c - 0.121 * X + (0.067 * i - 0.143) * Z,
            0.031 * X,
            0.062 * Y,
            0.009 * Z,
            w,
            leather,
        )
        bead(c - 0.119 * X + (0.067 * i - 0.143) * Z - 0.065 * Y, 0.011, w, brass)
    for s in sides:
        p = c + 0.053 * s * Y
        box(p, 0.146 * X, 0.009 * Y, 0.182 * Z, w, velvet)
        p += 0.011 * s * Y
        for i in range(2):
            ring(p, (0.051 + 0.011 * i) * X, (0.051 + 0.011 * i) * Z, 0.002, w, copper)
            ring(p + 0.027 * (1 - 2 * i) * X, 0.019 * X, 0.019 * Z, 0.002, w, brass)
        for j in sides:
            arc(
                [p + 0.127 * j * X - 0.157 * Z, p + 0.127 * j * X + 0.157 * Z],
                0.003,
                w,
                copper,
            )
            arc(
                [p + 0.157 * j * Z - 0.127 * X, p + 0.157 * j * Z + 0.127 * X],
                0.003,
                w,
                copper,
            )
            for k in sides:
                q = p + j * 0.117 * X + k * 0.151 * Z
                box(q, 0.022 * X, 0.006 * Y, 0.021 * Z, w, copper)
                bead(q + 0.006 * s * Y, 0.009, w, brass)


volume(group("Folio"), folio)
bead(strap, 0.017, group("Strap"), tar)
w = group("Copy")
book = strap - 0.411 * Z
volume(w, book)
for s in sides:
    arc([strap, book + 0.117 * s * X + 0.176 * Z], 0.017, w, tar)
w = group("Ghost")
arc([folio + 0.181 * Z, quill - 0.11 * Z, quill + 0.013 * Y], 0.026, w, green)
for i in range(4):
    p = quill + (0.017 * i - 0.029) * Z
    arc(
        [
            p - 0.043 * X + 0.021 * Y,
            p - 0.029 * X - 0.017 * Y,
            p + 0.017 * X - 0.021 * Y,
            p + 0.031 * X,
        ],
        0.011,
        w,
        green,
    )
arc(
    [quill - 0.046 * Z, quill + 0.049 * X + 0.043 * Z, quill + 0.034 * Z],
    0.013,
    w,
    green,
)
for i in range(7):
    p = folio + 0.187 * Z - rand(-0.047, 0.087) * X
    tube(
        lambda t: p
        + 0.187 * t * Z
        + V((0.037 * sin(11 * t + i), 0.043 * cos(8 * t), 0)),
        lambda t: 0.009 * (1 - t),
        w,
        green,
        23,
    )
w = group("Quill")
d = V((-0.13, 0.02, 0.181))
arc([quill - 0.483 * d, quill + d], 0.006, w, brass)
grid(
    18,
    9,
    lambda t, v: (
        quill
        + d * (0.261 + 0.841 * t)
        + V((0.037, 0, 0.023)) * sin(pi * t) * (v * 2 - 1),
        w,
        (t, v),
    ),
    tarhat,
)
for i in range(9):
    arc(
        [quill + d * (0.319 + 0.069 * i), quill + d * (0.41 + 0.069 * i) + 0.021 * X],
        0.002,
        w,
        slate,
    )
mesh.finish("Marriage of two ledgers")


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
            - 0.054 * cast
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
        + -0.263 * gather
        + 0.324 * cast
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
            Z,
            0.541
            + 0.124 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.681 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.109
            + 0.057 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.329 * examine
            - 0.147 * exchange
            + 0.319 * bow,
        ),
    )
    key(
        "Wrap",
        Q(
            X,
            0.041 * breath
            + 0.194 * step
            + 0.153 * gather
            + 0.243 * cast
            + 0.183 * hit
            + 0.136 * examine
            + 0.113 * bow,
        ),
    )
    key("Folio", Q())
    key("Strap", Q())
    key(
        "Copy",
        Q(
            Y,
            -0.053
            + 0.047 * breath
            - 0.096 * step
            + 0.161 * gather
            - 0.316 * cast
            + 0.163 * hit
            - 0.177 * examine,
        )
        @ Q(
            X,
            0.066 * sin(p)
            + 0.147 * step * cos(p)
            - 0.154 * gather
            - 0.176 * cast
            + 0.103 * hit
            + 0.173 * exchange,
        ),
    )
    key(
        "Ghost",
        Q(Z, 0.196 * sin(p) + 0.377 * cast - 0.431 * examine),
        Z * (0.026 * breath + 0.141 * cast + 0.079 * exchange),
    )
    key(
        "Quill",
        Q(
            X,
            0.17 * sin(3 * p)
            + 0.311 * step
            + 0.413 * gather
            + 0.493 * cast
            + 0.371 * hit
            - 0.433 * examine,
        ),
    )
    key(
        "Bill",
        Q(
            X,
            0.013
            + 0.017 * sin(3 * p)
            + 0.081 * gather
            + 0.117 * cast
            + 0.172 * hit
            + 0.073 * exchange,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.031
                    + 0.071 * sin(phase)
                    + 0.129 * step
                    + 0.213 * cast
                    + 0.117 * hit
                    + 0.131 * bow
                ),
            ),
        )
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.07
                    + 0.039 * sin(phase)
                    + 0.143 * step
                    + 0.227 * gather
                    + 0.617 * cast
                    + 0.296 * hit
                    + 0.381 * examine
                    + 0.133 * bow
                ),
            )
            @ Q(
                X,
                0.091 * breath
                + 0.329 * step
                + 0.113 * gather
                + 0.261 * cast
                + 0.177 * hit,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = V(
                (
                    -0.421
                    + 0.029 * sin(phase)
                    - 0.191 * gather
                    + 0.133 * cast
                    - 0.111 * hit
                    + 0.091 * examine,
                    -0.403
                    + 0.051 * step * cos(p)
                    + 0.093 * gather
                    - 0.773 * cast
                    - 0.094 * hit
                    - 0.187 * examine,
                    1.281
                    + 0.031 * sin(phase)
                    + 0.069 * step
                    + 0.119 * gather
                    - 0.017 * cast
                    - 0.089 * hit
                    + 0.097 * examine
                    - 0.081 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.191
                + 0.043 * sin(phase)
                - 0.173 * gather
                + 0.291 * cast
                + 0.132 * hit
                + 0.103 * examine,
            ) @ Q(
                X,
                -0.016
                + 0.041 * breath
                + 0.119 * step
                - 0.263 * gather
                + 1.352 * cast
                + 0.289 * hit
                + 0.271 * examine
                + 0.147 * bow,
            )
        else:
            target = V(
                (
                    0.569
                    + 0.041 * sin(phase)
                    + 0.117 * gather
                    + 0.009 * cast
                    - 0.041 * hit
                    - 0.247 * examine,
                    -0.177
                    - 0.156 * step * cos(p)
                    - 0.279 * gather
                    + 0.271 * cast
                    - 0.179 * hit
                    - 0.537 * examine
                    - 0.116 * bow,
                    1.179
                    + 0.061 * sin(p)
                    + 0.079 * step
                    + 0.167 * gather
                    - 0.013 * cast
                    + 0.137 * settle
                    + 0.171 * hit
                    + 0.422 * examine
                    + 0.079 * exchange
                    - 0.059 * bow,
                )
            )
            rotation = Q(
                Z,
                0.081 * sin(phase)
                - 0.119 * gather
                + 0.236 * cast
                + 0.17 * hit
                - 0.311 * examine,
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.007
        )
        top, low, slide = solve(
            a, k, h, start, target, s * 0.691 * X + 0.196 * Y - 0.713 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)


bake(rig, (116, 48, 94, 26, 112, 76), pose)
