"""Pippa Valeglass • Shade seamstress. Blender 4.3 -- model.glb."""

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
    "Pippa Valeglass", bpy.data.armatures.new("Court of Hide and Horn")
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
rng = random.Random(23533)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.898))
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
    elbow = V((s * 0.384, -0.017, 1.299))
    wrist = V((s * 0.466, -0.276, 1.521)) if s < 0 else V((0.449, -0.282, 1.184))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.097 * Y
hub = grip + 1.085 * Z
spool = arms[1][2] - 0.091 * Y + 0.054 * Z
joint("Parasol", grip, hub, "Hand.-1")
joint("Canopy", hub, hub + 0.136 * Z, "Parasol")
joint("Bobbin", spool, spool + 0.073 * Z, "Hand.1")
joint("Thread", spool + 0.043 * X, spool + 0.438 * X, "Bobbin")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
joint("Brush", root + 0.219 * Y, root + 0.419 * Y - 0.426 * Z, "Root")
joint(
    "Tip",
    root + 0.419 * Y - 0.426 * Z,
    root + 0.476 * X + 0.443 * Y - 0.726 * Z,
    "Brush",
)
for s in sides:
    p = head + V((0.078 * s, 0.012, 0.063))
    joint(f"Ear.{s}", p, p + 0.193 * s * X + 0.269 * Z, "Head")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/pelt_court/pippa_valeglass.png"
panel = mesh.front = paint(
    "Shade seamstress cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.511, 0.271, 0.141))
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

cream = finish("Pale fennec", (0.557, 0.336, 0.204))
sand = finish("Cheek ruff", (0.347, 0.181, 0.071))
shell = finish("Luminous pinna", (0.772, 0.273, 0.139), 0.013, 0.551, 0.266)
straw = finish("Salt threads", (0.637, 0.483, 0.321))
dark = finish("Black brush", (0.021, 0.011, 0.007))
rose = finish("Dusty rose", (0.209, 0.027, 0.032))
petal = finish("Petal stitch", (0.397, 0.082, 0.076))
well = finish("Water stops", (0.114, 0.534, 1), 0.084, 0.183, 3.41)
iris = finish("Amber eye", (0.127, 0.047, 0.012), 0.114, 0.127)
oval(head, 0.116 * X, 0.11 * Y, 0.116 * Z, cream, H, 39, 21)
q = head + V((0, -0.179, -0.069))
arc([head - 0.049 * Y, q], lambda t: 0.081 - 0.061 * t, H, cream, 31, 19)
oval(q - 0.011 * Y, 0.019 * X, 0.014 * Y, 0.014 * Z, tear, H, 21, 11)
arc(
    [q + 0.018 * Y - 0.021 * Z, q + 0.031 * Y - 0.033 * Z, head - 0.071 * Z],
    lambda t: 0.021 + 0.013 * t,
    H,
    straw,
    21,
    12,
)
for s in sides:
    p = head + V((0.048 * s, -0.096, 0.011))
    c = q + 0.036 * Y + 0.018 * s * X - 0.013 * Z
    oval(c, 0.028 * X, 0.037 * Y, 0.029 * Z, straw, H, 23, 13)
    arc(
        [q - 0.016 * Z, c - 0.021 * Z, c + 0.026 * s * X + 0.016 * Y - 0.007 * Z],
        0.002,
        H,
        dark,
    )
    for i in range(6):
        k = c + 0.022 * s * X + Z * rand(-0.017, 0.012)
        arc(
            [
                k,
                k + 0.071 * s * X - 0.027 * Y,
                k + 0.161 * s * X + Y * rand(-0.096, 0.017) + Z * rand(-0.044, 0.041),
            ],
            lambda t: 0.00087 * (1 - t),
            H,
            straw if i % 2 else dark,
            15,
            4,
        )
    for j in range(81):
        b = rand(-0.61, 0.43)
        a = rand(0.541, 1.631)
        x = head + V(
            (s * 0.109 * sin(a) * cos(b), -0.104 * cos(a) * cos(b), 0.116 * sin(b))
        )
        y = x + V((s * rand(0.011, 0.046), 0.039, 0.019 + 0.019 * b))
        arc(
            [x, x.lerp(y, 0.53) - 0.009 * Z, y],
            lambda t: 0.0071 * (1 - t),
            H,
            cream if j % 4 else straw,
            7,
            4,
        )
    w = group(f"Ear.{s}")
    base = head + 0.067 * s * X + 0.047 * Z

    def ear(t, v):
        r = sin(pi * t) ** 0.611
        return base + V(
            (
                s * (0.213 * t + 0.017 * sin(t * pi)) + r * 0.087 * cos(v * tau),
                0.016 + 0.041 * t + 0.039 * sin(v * tau) * r,
                0.316 * t - 0.069 * r * cos(v * tau) * s,
            )
        )

    grid(29, 39, lambda t, v: (ear(t, v), w, (t, v)), cream)

    def inside(t, v):
        p = ear(0.103 + t * 0.857, 0.541 + v * 0.413)
        return p - 0.003 * Y

    grid(27, 23, lambda t, v: (inside(t, v), w, (t, v)), shell)
    for i in range(51):
        t = rand(0.049, 0.891)
        v = 0.057 if i % 2 else 0.943
        p = inside(t, v)
        arc(
            [
                p,
                p - 0.006 * Y + 0.009 * Z,
                inside(t + 0.081, v - 0.193 * (v - 0.5)) - 0.011 * Y,
            ],
            lambda t: 0.004 * (1 - t),
            w,
            straw,
            6,
            4,
        )
    if s > 0:
        p = head + V((0.051, -0.093, 0.012))
        oval(p, 0.031 * X, 0.022 * Y, 0.026 * Z, dark, H, 31, 17)
        oval(p + 0.012 * F, 0.026 * X, 0.014 * Y, 0.022 * Z, iris, H, 27, 14)
        oval(p + 0.022 * F - 0.003 * X, 0.014 * X, 0.007 * Y, 0.017 * Z, tear, H)
        bead(p + 0.029 * F - 0.007 * X + 0.01 * Z, 0.004, H, pearl)
        arc(
            [
                p - 0.028 * X - 0.013 * Z,
                p + 0.017 * F + 0.024 * Z,
                p + 0.052 * X + 0.022 * Z + 0.016 * Y,
            ],
            lambda t: 0.0057 * (1 - t**2),
            H,
            dark,
            23,
        )
        arc(
            [
                p - 0.028 * X + 0.029 * Z,
                p + 0.041 * Z,
                p + 0.044 * X + 0.021 * Y + 0.041 * Z,
            ],
            lambda t: 0.007 * sin(pi * t),
            H,
            sand,
            21,
        )
    else:
        p = head + V((-0.051, -0.107, 0.009))
        oval(p, 0.057 * X, 0.018 * Y, 0.048 * Z, rose, H, 28, 15)
        tube(
            lambda t: p + V((0.041 * t * sin(t * 24), -0.024, 0.041 * t * cos(t * 24))),
            0.004,
            H,
            petal,
            80,
        )
        arc(
            [
                p - 0.091 * X - 0.111 * Z,
                p - 0.071 * X - 0.036 * Z,
                p,
                p + 0.056 * X - 0.008 * Y + 0.051 * Z,
                head + 0.073 * X - 0.047 * Y + 0.096 * Z,
                head + 0.117 * Y,
            ],
            0.009,
            H,
            rose,
            43,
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
        uv(544 + 22 * sin(v * tau), 563 - 121 * u),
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


for j in range(5):
    p = jerkin(0.39 + 0.086 * j, 0, 0.011)
    arc([p - 0.043 * X, p + 0.043 * X], 0.005, torso, straw)
    for k in sides:
        for s in sides:
            bead(p + s * 0.034 * X + 0.009 * k * Z, 0.007, torso, straw)
for j in range(6):
    ring(
        head - 0.17 * Z - 0.013 * j * Z,
        X * (0.131 + 0.021 * j) + Z * (0.049 * sin(6 * j)),
        Y * (0.124 + 0.012 * j),
        0.023,
        torso,
        straw if j % 3 else cream,
        43,
    )
for s in sides:
    for j in range(4):
        p = head + 0.12 * s * X - 0.174 * Z - 0.04 * Y
        q = p + V(
            (0.277 * s + rand(0.016, 0.219), rand(0.241, 0.593), rand(-0.453, -0.076))
        )

        def scarf(t, v):
            return p.lerp(q, t) + V(
                (
                    0.027 * sin(t * 11 + j),
                    0.019 * sin(v * 16),
                    0.089 * (v - 0.5) + 0.046 * cos(t * 9 + j),
                )
            )

        grid(
            31,
            9,
            lambda t, v: (scarf(t, v), torso, uv(606 + 23 * v, 361 + 58 * t)),
            panel,
        )
        tube(lambda t: scarf(t, 1), 0.002, torso, straw, 29)
for j in range(5):
    tube(
        lambda t: jerkin(0.149 + 0.034 * j, t * tau, 0.009),
        0.019,
        waist,
        rose if j % 2 else petal,
        51,
    )


def skirt(t, v):
    a = tau * v
    r = 0.263 + 0.243 * t + 0.034 * sin(a * 19 + t) + 0.013 * cos(a * 31 - t)
    return root + V(
        (
            r * sin(a),
            -0.937 * r * cos(a),
            0.094 - 0.828 * t + 0.039 * sin(15 * a) * t + 0.059 * cos(6 * a) * t,
        )
    )


def swt(t, v):
    return mix("Root", "Hem" if cos(tau * v) > 0.47 else "Wrap", ease(t / 0.56))


grid(
    36,
    181,
    lambda t, v: (
        skirt(t, v),
        swt(t, v),
        uv(417 + 36 * sin(7 * v * tau), 813 + 312 * t),
    ),
    panel,
)
for j in range(89):
    a = j / 89
    q = skirt(1, a)
    arc(
        [
            q,
            q.lerp(skirt(1, a + 0.011), 0.4) - Z * rand(0.011, 0.077),
            skirt(1, a + 0.011),
        ],
        0.007,
        swt(1, a),
        straw if j % 2 else sand,
        5,
        4,
    )
for j in range(3):

    def sash(t, v):
        return V(
            (
                0.163 + 0.117 * t + 0.111 * (v - 0.5) + 0.018 * sin(9 * t + j),
                -0.229 - 0.16 * t + 0.016 * cos(4 * t + 7 * v + j),
                1.14 - 0.526 * t + 0.071 * j + 0.066 * sin(6 * v) * t,
            )
        )

    grid(
        31,
        17,
        lambda t, v: (sash(t, v), group("Hem"), uv(621 + 38 * v, 656 + 296 * t)),
        panel,
    )
    tube(lambda t: sash(t, 1), 0.004, group("Hem"), brass, 26)
q = V((-0.043, -0.259, 0.997))
textile(q, 0.081 * X, 0.054 * Y, 0.104 * Z, group("Hem"), (549, 804))
ring(q - 0.043 * Y, 0.064 * X, 0.077 * Z, 0.006, group("Hem"), brass)
for s in sides:
    ring(
        q - 0.017 * Z - 0.063 * Y + s * 0.023 * X,
        0.017 * X,
        0.024 * Z,
        0.004,
        group("Hem"),
        petal,
    )
for j in range(3):
    p = q - X * (0.121 + 0.041 * j)
    arc([p + 0.117 * Z, p], 0.004, group("Hem"), brass)
    bead(p, 0.026, group("Hem"), copper)
# White guard hairs end abruptly in the black tip.
line = [
    V(a)
    for a in [
        (0, 0.213, 1.071),
        (0.053, 0.421, 0.847),
        (0.223, 0.569, 0.591),
        (0.529, 0.534, 0.439),
        (0.697, 0.307, 0.371),
        (0.747, -0.023, 0.362),
        (0.718, -0.216, 0.447),
    ]
]


def bw(t):
    return mix("Brush", "Tip", ease((t - 0.246) / 0.283))


def radius(t):
    return 0.071 * (1 - t) + 0.134 * sin(pi * t) ** 0.631


tube(lambda t: path(line, t), radius, bw, cream, 61, 24)
for i in range(418):
    t = rand(0.093, 0.933)
    a = i * 2.396
    d = (path(line, t + 0.01) - path(line, t)).normalized()
    n = d.cross(Z).normalized()
    n = cos(a) * n + sin(a) * n.cross(d)
    p = path(line, t) + 0.946 * radius(t) * n
    q = path(line, min(1, t + 0.089)) + 1.17 * radius(min(1, t + 0.089)) * n
    arc(
        [p, p.lerp(q, 0.6) + 0.013 * n, q],
        lambda v: 0.027 * (1 - v),
        bw(t),
        dark if t > 0.733 else straw if i % 3 else sand,
        7,
        5,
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
        lambda u, v: (boot(u, v), shoe, uv(573 + 14 * sin(v * tau), 1322 + 103 * u)),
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
            435 + 11 * sin(tau * v),
            412 + 119 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (443, 451))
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
        arc([h, grip + 0.027 * Y, grip + 0.041 * X], 0.046, w, cream)
        for j in range(4):
            p = grip + Z * (0.026 * j - 0.039)
            arc(
                [
                    p - 0.033 * X,
                    p - 0.049 * Y,
                    p + 0.039 * X - 0.031 * Y,
                    p + 0.037 * X,
                ],
                0.014,
                w,
                cream,
            )
        arc(
            [
                h + 0.031 * X,
                grip + 0.047 * X + 0.046 * Z,
                grip + 0.014 * X + 0.026 * Z - 0.038 * Y,
            ],
            0.017,
            w,
            cream,
        )
    else:
        arc([h, spool - 0.031 * Z], 0.049, w, cream)
        for j in range(4):
            p = spool - 0.041 * Z + j * 0.023 * Z
            arc(
                [p + 0.059 * X, p + 0.046 * X - 0.046 * Y, p + 0.014 * X - 0.056 * Y],
                0.013,
                w,
                cream,
            )
            arc(
                [p + 0.014 * X - 0.056 * Y, p - 0.004 * X - 0.053 * Y],
                lambda t: 0.009 * (1 - t),
                w,
                dark,
            )
        arc(
            [h - 0.027 * X, spool - 0.064 * X, spool - 0.059 * X + 0.029 * Z],
            0.014,
            w,
            cream,
        )
    for j in range(3):
        tube(lambda t: sleeve(0.73 + j * 0.066, t), 0.021, group(lower), straw, 31)

w = group("Parasol")
arc([grip - 0.331 * Z, hub], 0.017, w, wood)
for j in range(6):
    ring(grip + (0.211 * j - 0.313) * Z, 0.026 * X, 0.026 * Y, 0.008, w, brass)
w = group("Canopy")
arc([hub, hub + 0.177 * Z], lambda t: 0.041 * (1 - t), w, brass)


def silk(t, v):
    a = v * tau
    r = t * (0.585 + 0.026 * cos(a * 13))
    return hub + V((r * sin(a), r * cos(a), -0.215 * t**2 + 0.021 * cos(13 * a) * t))


grid(
    31,
    169,
    lambda t, v: (
        silk(t, v),
        w,
        uv(221 + 149 * t * sin(tau * v), 217 + 142 * t * cos(tau * v)),
    ),
    panel,
)
for i in range(13):
    v = i / 13
    tube(lambda t: silk(t, v) - 0.009 * Z, 0.005, w, copper, 29, 6)
    tube(lambda t: silk(1, v + t / 13), 0.004, w, brass, 19)
    p = silk(1, v)
    arc([p, p - 0.041 * Z], 0.003, w, brass)
    for k in range(5):
        a = k * 1.257
        arc(
            [p - 0.041 * Z, p - 0.076 * Z + 0.019 * (X * cos(a) + Y * sin(a))],
            0.004,
            w,
            floss,
            5,
        )
    bead(p - 0.041 * Z, 0.012, w, brass)

    def route(t):
        return silk(0.513 + 0.251 * cos((v + t / 13) * 19), v + t / 13)

    for s in sides:
        bead(route(0) + s * 0.012 * Z, 0.011, w, well)
        stitch(lambda t: route(t) + s * 0.009 * Z, w, brass, 13, 0.0024)
w = group("Bobbin")
for i in range(21):
    ring(
        spool + (0.006 * i - 0.06) * Z,
        0.044 * X,
        0.044 * Y,
        0.006,
        w,
        rose if i % 3 else petal,
        21,
    )
for s in sides:
    oval(spool + s * 0.069 * Z, 0.064 * X, 0.064 * Y, 0.011 * Z, brass, w)
ring(spool, 0.032 * X, 0.032 * Y, 0.022, w, wood)
tube(
    lambda t: spool
    + V((0.041 + 0.376 * t, 0.061 * sin(7 * t), 0.076 * sin(10 * t) - 0.187 * t)),
    0.003,
    group("Thread"),
    petal,
    61,
)
mesh.finish("One well followed")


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
        + -0.419 * gather
        + 0.369 * cast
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
            0.097
            - 0.109 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            + 0.413 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.109
            + 0.057 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            - 0.18 * examine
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
    key("Parasol", Q())
    key(
        "Canopy",
        Q(
            Z,
            0.173 * sin(p)
            + 0.271 * step * cos(p)
            - 0.479 * gather
            + 2.41 * cast
            + 0.217 * hit
            + 2.72 * exchange
            + 0.316 * bow,
        ),
    )
    key(
        "Bobbin",
        Q(
            Y,
            0.121 * sin(p)
            + 0.311 * step
            + 0.439 * focus
            - 0.431 * cast
            + 0.261 * hit
            - 0.441 * exchange,
        ),
    )
    key(
        "Thread",
        Q(
            Y,
            0.246 * sin(2 * p)
            - 0.271 * step
            - 0.611 * gather
            + 0.177 * cast
            + 0.414 * hit
            - 0.869 * examine,
        ),
    )
    key(
        "Brush",
        Q(
            Z,
            0.136 * sin(p)
            + 0.186 * step * cos(p)
            - 0.117 * gather
            + 0.261 * cast
            + 0.111 * hit
            - 0.411 * examine,
        ),
    )
    key(
        "Tip",
        Q(
            X,
            0.144 * sin(p + 0.7)
            + 0.191 * step * sin(p)
            - 0.283 * gather
            - 0.137 * cast
            - 0.21 * hit
            - 0.327 * exchange
            - 0.129 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.077 * cos(phase)
                    + 0.211 * step
                    - 0.209 * gather
                    + 0.241 * cast
                    + 0.341 * hit
                    - 0.173 * exchange
                    + 0.247 * bow
                ),
            ),
        )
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
        start = chest + turn @ (a - chest)
        if s < 0:
            target = V(
                (
                    -0.527
                    + 0.019 * sin(phase)
                    - 0.181 * gather
                    + 0.231 * cast
                    - 0.123 * hit
                    - 0.077 * examine,
                    -0.437
                    + 0.061 * step * cos(p)
                    + 0.286 * gather
                    - 0.651 * cast
                    - 0.133 * hit
                    - 0.131 * examine,
                    1.491
                    + 0.027 * sin(phase)
                    + 0.073 * step
                    + 0.196 * gather
                    - 0.179 * cast
                    - 0.156 * hit
                    + 0.252 * examine
                    - 0.297 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.697
                + 0.033 * sin(phase)
                - 0.083 * gather
                + 0.675 * cast
                + 0.136 * hit
                - 0.061 * examine,
            ) @ Q(
                X,
                -0.611
                + 0.071 * breath
                + 0.061 * step
                - 0.397 * gather
                + 2.109 * cast
                + 0.371 * hit
                + 0.129 * examine
                + 0.176 * bow,
            )
        else:
            target = V(
                (
                    0.483
                    + 0.039 * sin(phase)
                    - 0.221 * gather
                    + 0.129 * cast
                    - 0.169 * hit
                    - 0.361 * examine
                    - 0.154 * bow,
                    -0.317
                    + 0.126 * step * cos(p)
                    - 0.211 * gather
                    + 0.191 * cast
                    - 0.17 * hit
                    - 0.336 * examine
                    - 0.211 * bow,
                    1.133
                    + 0.036 * sin(p)
                    + 0.079 * step
                    + 0.177 * gather
                    - 0.081 * cast
                    + 0.087 * settle
                    + 0.269 * hit
                    + 0.261 * examine
                    + 0.143 * exchange
                    + 0.081 * bow,
                )
            )
            rotation = Q(
                Z,
                0.081 * sin(phase)
                - 0.113 * gather
                + 0.249 * cast
                + 0.191 * hit
                - 0.133 * examine,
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
