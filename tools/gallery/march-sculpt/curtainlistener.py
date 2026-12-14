"""Curtain Listener • Curtain Listener. Blender 4.3 -- model.glb."""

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
    "Curtain Listener", bpy.data.armatures.new("shuttered-ward")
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
rng = random.Random(75955)
rand = rng.uniform
base = V((0, 0, 0.165))
bones["Root"].head = base
bones["Root"].tail = base + 0.173 * Z
high = 2.243
drop = 1.797


def fold(t, v):
    a = tau * v
    return V(
        (
            (2 * v - 1) * (0.531 + 0.021 * t),
            -0.024
            + (0.059 + 0.021 * t) * sin(a * 5.5 + 0.129 * sin(13 * t))
            + 0.011 * sin(11 * a + 2 * t),
            high
            - t * drop
            + 0.029 * (0.389 + t) * sin(11 * a + 0.721)
            + 0.023 * t * t * sin(31 * a)
            + 0.007 * sin(14 * a + 11 * t),
        )
    )


for i in range(4):
    q = V((0, 0, high - drop * i / 4))
    joint(f"Fold.{i}", q, q - 0.449 * Z, f"Fold.{i-1}" if i else "Root")
tip = fold(0.389, 0.503) - 0.021 * Y
joint("Head", tip, tip - 0.083 * Y, "Fold.1")
wheels = []
for s in sides:
    pole = V((s * 0.653, 0, 0.165))
    q = pole + Z * (1.123 + 0.175 * s)
    joint(f"Ear.{s}", q, q + s * 0.187 * X, "Root")
    for i in range(2):
        q = pole + Y * (i - 0.5) * 0.586
        n = f"Wheel.{s}.{i}"
        wheels.append((n, q, s, i))
        joint(n, q, q + 0.081 * X, "Root")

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


noise = np.random.default_rng(76505)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


threads = 0.031 * np.sin(1.316 * y) * np.sin(1.076 * x) + 0.011 * np.sin(1.897 * y)
mildew = 0.039 * np.sin(0.055 * x + 0.071 * y) * np.sin(0.079 * y) + 0.037 * np.sin(
    0.173 * x + 0.03 * y
)
stain = (
    0.047 * np.cos(x * 0.094 + y * 0.021)
    + 0.146 * np.sin(x * 0.0691)
    - 0.231 * (y / 512) ** 4
)
linen = mesh.front = pigment(
    "Ward linen",
    np.array((0.571, 0.461, 0.336))
    + (noise.normal(size=x.shape) * 0.051 + threads + mildew + stain)[:, :, None],
    0.832,
)
seam = finish("Seam", (0.143, 0.117, 0.079), 0.071, 0.753)
shaft = finish("Gold rush", (0.536, 0.311, 0.131), 0.661, 0.314)
iron = finish("Cast iron", (0.073, 0.061, 0.049), 0.522, 0.519)
spoke = finish("Bell spoke", (0.231, 0.173, 0.106), 0.536, 0.483)
skin = finish("Pinna", (0.544, 0.396, 0.261), 0.169, 0.527)
canal = finish("Ear canal", (0.097, 0.056, 0.037), 0.119, 0.741)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


w = group("Root")
for s in sides:
    c = base + 0.653 * s * X
    for u in sides:
        q = c + 0.293 * u * Y
        arc([c, q], 0.024, w, iron)
        arc([q - 0.106 * s * X, q + 0.071 * s * X], 0.019, w, spoke)
        arc([q, c + u * 0.196 * Y + 0.041 * Z, c + 0.156 * Z], 0.011, w, spoke)
    arc([c, c + 2.216 * Z], 0.016, w, spoke, 22, 12)
    for z in [0, 0.096, 0.316, 1.073, 1.903, 2.134, 2.223]:
        bead(c + z * Z, 0.032, w, shaft)
        ring(c + (z - 0.024) * Z, 0.031 * X, 0.031 * Y, 0.004, w, iron)
    arc([c + 2.224 * Z, c + 2.327 * Z], lambda t: 0.019 * (1 - t), w, shaft)
for z in [0.183, 2.341]:
    tube(lambda t: V(((2 * t - 1) * 0.653, 0, z)), 0.014, w, spoke, 23, 10)
for n, c, s, i in wheels:
    w = group(n)
    ring(c, 0.151 * Y, 0.151 * Z, 0.014, w, iron, 64, 8)
    ring(c + 0.012 * s * X, 0.147 * Y, 0.147 * Z, 0.005, w, shaft, 64)
    for j in range(8):
        a = j * tau / 8
        q = c + 0.149 * (sin(a) * Y + cos(a) * Z)
        tube(
            lambda t: c.lerp(q, t) + 0.011 * X * sin(pi * t),
            lambda t: 0.006 + 0.004 * cos(t * tau),
            w,
            spoke,
            13,
            6,
        )
        bead(q, 0.009, w, shaft)
    oval(c, 0.061 * X, 0.033 * Y, 0.033 * Z, iron, w, 15, 9)
    bead(c + 0.061 * s * X, 0.018, w, shaft)


def fabric(t):
    f = t * 4
    i = min(3, int(f))
    if i == 0 and f < 0.241:
        return mix("Root", "Fold.0", ease(f / 0.241))
    if i == 3:
        return group("Fold.3")
    return mix(f"Fold.{i}", f"Fold.{i+1}", ease((f - i - 0.776) / 0.224))


grid(74, 134, lambda t, v: (fold(t, v), fabric(t), (v, t)), linen)
for t in [0.017, 0.026, 0.956, 0.968]:
    tube(lambda v: fold(t, v), 0.0035, fabric(t), seam, 137, 5)
for v in [0.011, 0.989]:
    tube(lambda t: fold(t, v), 0.006, fabric, seam, 34)
w = group("Root")
for j in range(13):
    v = (j + 0.527) / 13
    q = fold(0, v)
    c = V((q.x, 0, 2.341))
    ring(c, 0.021 * Y, 0.029 * Z, 0.004, w, shaft)
    tube(lambda t: c.lerp(q, t), 0.004, w, spoke)
    bead(q, 0.013, w, seam)
for i in range(111):
    v = rand(0.011, 0.989)
    q = fold(0.961, v)
    arc(
        [q, fold(0.999, v), q - Z * rand(0.093, 0.151)],
        lambda t: 0.0036 * (1 - t),
        fabric(0.967),
        seam,
        7,
        4,
    )


# Returning helix, two ascending branches of the antihelix, a real hollow
# above the tragus. Each ear repeats on the reverse as a running stitch.
def ear(c, u, v, h, w, r):
    def at(a, b, d):
        return c + r * (a * u + b * v + d * h)

    def curl(t):
        a = t * tau * 0.949 + 0.231
        return at(
            0.604 * sin(a) * (0.849 + 0.147 * cos(a)),
            cos(a) + 0.123 * sin(a),
            0.156 + 0.133 * cos(a),
        )

    oval(c, 0.549 * r * u, 0.879 * r * v, 0.174 * r * h, skin, w, 18, 13)
    oval(
        at(-0.069, 0.014, 0.163), 0.293 * r * u, 0.556 * r * v, 0.057 * r * h, canal, w
    )
    tube(curl, lambda t: r * (0.149 + 0.041 * sin(7 * t)), w, skin, 29, 7)
    arc(
        [
            at(0.019, -0.706, 0.138),
            at(0.239, -0.201, 0.341),
            at(0.281, 0.147, 0.341),
            at(0.159, 0.511, 0.299),
            at(-0.163, 0.653, 0.287),
        ],
        r * 0.081,
        w,
        skin,
        17,
        6,
    )
    arc([at(0.281, 0.147, 0.341), at(-0.064, 0.354, 0.371)], r * 0.067, w, skin)
    oval(at(-0.327, -0.162, 0.237), 0.14 * r * u, 0.241 * r * v, 0.119 * r * h, skin, w)
    oval(at(-0.139, -0.829, 0.11), 0.241 * r * u, 0.279 * r * v, 0.149 * r * h, skin, w)
    for i in range(7):
        a = tau * (i + 0.149) / 7
        tube(
            lambda t: at(
                0.641 * sin(a + t * 0.274), 1.069 * cos(a + t * 0.274), -0.166
            ),
            0.0026,
            w,
            seam,
            4,
            4,
        )


ear(tip, X, Z, -Y, group("Head"), 0.117)
for s in sides:
    q = base + s * 0.653 * X + Z * (1.123 + 0.175 * s)
    w = group(f"Ear.{s}")
    p = q + 0.103 * s * X
    tube(lambda t: q.lerp(p, t), 0.014, w, shaft)
    ear(
        p,
        s * 0.908 * X - 0.419 * Y,
        0.231 * s * X + 0.969 * Z,
        -Y,
        w,
        0.137 if s > 0 else 0.081,
    )

for j in range(6):
    for k in range(5):
        t = 0.074 + 0.179 * k + 0.046 * (j % 2)
        v = 0.053 + 0.171 * j + 0.017 * (k % 2)
        if abs(t - 0.389) < 0.127 and abs(v - 0.503) < 0.126:
            continue
        h = fold(t, v + 0.013) - fold(t, v - 0.013)
        h.normalize()
        ear(
            fold(t, v),
            h * (-1 if j % 2 else 1),
            Z,
            h.cross(Z),
            fabric(t),
            rand(0.063, 0.093),
        )

mesh.finish("Ward of whispers")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    hear = cue(1, 16, 25, 44)
    recoil = cue(17, 33, 37, 49)
    rush = cue(35, 50, 50.01, 79)
    flutter = cue(52, 61, 68, 91)
    hit = beat("Hit", 0.014, 0.189, 0.341, 0.736)
    sway = beat("Hit", 0.183, 0.493, 0.611, 0.979)
    rise = beat("Victory", 0.023, 0.272, 0.617, 0.909)
    wave = beat("Victory", 0.231, 0.531, 0.659, 0.987)
    sag = beat("Yield", 0.011, 0.914)
    away = beat("Yield", 0.379, 0.961)
    dist = (
        0.009 * sin(p)
        + 0.091 * step * cos(2 * p)
        - 0.117 * recoil
        + 0.671 * rush
        - 0.184 * hit
        + 0.117 * rise
        - 0.085 * sag
    )
    key("Root", Q(), -dist * Y)
    for n, c, s, i in wheels:
        key(n, Q(X, dist / 0.165 + p * step))
    for i in range(4):
        phase = p - 0.531 * i
        motion = [-0.071, -0.147, -0.363, -0.544][i]
        crest = cue(14 + i * 3, 24 + i * 3, 33 + i * 2, 46 + i)
        key(
            f"Fold.{i}",
            Q(
                X,
                0.017 * sin(phase)
                + 0.043 * step * cos(phase)
                + 0.137 * crest
                + motion * rush
                + 0.134 * flutter
                + 0.091 * hit
                - 0.127 * sway
                - 0.137 * rise
                + 0.116 * wave
                + 0.091 * sag
                - 0.049 * away,
            )
            @ Q(
                Y,
                0.007 * cos(phase)
                + 0.013 * step * sin(phase)
                + 0.019 * hear
                - 0.021 * rush
                + 0.017 * sway
                - 0.017 * wave
                + 0.014 * away,
            ),
        )
    key(
        "Head",
        Q(
            Z,
            0.137 * sin(p)
            + 0.321 * step
            - 0.819 * hear
            + 0.261 * recoil
            - 0.293 * rush
            + 0.614 * hit
            - 0.781 * rise
            + 0.317 * sag,
        )
        @ Q(
            X,
            0.079 * cos(p)
            + 0.131 * step
            - 0.174 * recoil
            + 0.314 * rush
            + 0.177 * sway
            + 0.341 * wave
            - 0.399 * away,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Z,
                s
                * (
                    0.163 * cos(p)
                    + 0.317 * step
                    - 0.616 * hear
                    - 0.291 * rush
                    + 0.391 * hit
                    - 0.276 * rise
                    - 0.271 * away
                ),
            )
            @ Q(
                Y,
                s
                * (
                    0.133 * sin(p)
                    + 0.211 * step
                    - 0.283 * recoil
                    + 0.147 * rush
                    + 0.423 * sway
                    - 0.716 * wave
                    + 1.126 * sag
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
