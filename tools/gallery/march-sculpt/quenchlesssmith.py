"""Quenchless Smith • Kilnforged. Blender 4.3 -- model.glb."""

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
    "Quenchless Smith", bpy.data.armatures.new("Kilnforged")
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
rng = random.Random(66126)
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
    shoulder = V((s * 0.263, 0, 1.681))
    elbow = V((s * 0.421, -0.056 * s, 1.316))
    wrist = V((s * 0.478, 0.013, 0.974)) if s < 0 else V((0.491, -0.261, 1.063))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

core = V((0, 0, 1.294))
joint("Core", core, core + Z * 0.214, "Root")
for s in sides:
    p = arms[s][0]
    joint(f"Mantle.{s}", p, p + X * s * 0.159, f"Arm.{s}")
    p = root + V((0.239 * s, 0.078, 0))
    joint(f"Chain.{s}", p, p - Z * 0.307, "Root")
tip = arms[1][2]
joint("Blue", tip, tip - Z * 0.463, "Hand.1")
for i in range(3):
    p = arms[-1][2] + V((0, 0.046 * (i - 1), -0.124))
    joint(f"Claw.{i}", p, p - Z * 0.116, "Hand.-1")

mesh.sculpt()
panel = mesh.front = paint(
    "Mottled foundry shell",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/kilnforged/quenchless-smith-v5.png",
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
pits = noise.normal(size=x.shape) * 0.039
scale = (
    np.sin(x * 0.237) * np.cos(y * 0.212)
    + 0.674 * np.sin(x * 0.476 + y * 0.39)
    + 0.547 * np.cos(x * 0.029 - y * 0.036)
)
iron = pigment(
    "Pot iron",
    np.array((0.163, 0.141, 0.127)) + (pits + 0.036 * scale)[:, :, None],
    0.507,
)
black = finish("Slag", (0.013, 0.011, 0.01), 0.321, 0.396)
ore = finish("Oxidised hoops", (0.116, 0.064, 0.036), 0.641, 0.441)
cinder = finish("Cinder", (0.369, 0.044, 0.004), 0.091, 0.387, 0.914)
bright = finish("White temper", (0.679, 0.352, 0.207), 0.083, 0.41, 0.951)
ember = finish("Live embers", (0.897, 0.184, 0.017), 0.126, 0.257, 1.243)
blue = finish("Blue temper", (0.114, 0.436, 0.864), 0.239, 0.28, 1.592)
void = finish("Void", (0.002, 0.001, 0.001), 0.02, 0.616)


def furnace(c, r, h, n, w, opening=False):
    # The nested cylinders expose a smaller heated core behind each
    # grate. Open spaces between the staves continue around the back.
    def shell(t, v, radius):
        a = tau * v
        return c + radius * (sin(a) * X - cos(a) * Y) + (t - 0.5) * h * Z

    grid(17, 57, lambda t, v: (shell(t, v, r * 0.747), w, (v, t)), cinder)
    for i in range(n * 3):
        p = shell(rand(0.093, 0.916), rand(0, 1), r * 0.757)
        bead(p, rand(0.004, 0.019), w, ember if i % 4 else bright)
    for i in range(n):
        v = i / n
        a = tau * v
        u = X * cos(a) + Y * sin(a)
        d = X * sin(a) - Y * cos(a)
        span = 0.671 / n if not opening else 0.751 / n
        for k in [-1, 1]:
            grid(
                7,
                4,
                lambda t, j: (
                    shell(t, v + span * (j - 0.5), r + k * 0.009),
                    w,
                    (v + span * (j - 0.5), t),
                ),
                iron,
                k < 0,
            )
            grid(
                6,
                3,
                lambda t, j: (
                    shell(t, v + k * 0.5 * span, r + 0.009 * (j * 2 - 1)),
                    w,
                    (t, j),
                ),
                black,
                k > 0,
            )
            bead(shell(0.5 + k * 0.341, v, r + 0.009), 0.007, w, ore)
    for s in sides:
        p = c + Z * h * 0.5 * s
        for j in range(3):
            ring(
                p - Z * j * 0.008 * s,
                X * (r + 0.006),
                Y * (r + 0.006),
                0.013 if j == 0 else 0.008,
                w,
                ore if j == 1 else black,
                47,
                7,
            )
        grid(
            5,
            47,
            lambda t, v: (p + t * r * (sin(tau * v) * X - cos(tau * v) * Y), w, (v, t)),
            iron,
            s < 0,
        )
    ring(c, X * (r + 0.004), Y * (r + 0.004), 0.006, w, black, 49, 6)


low = V((0, 0, 0.968))
high = V((0, 0, 1.572))
furnace(low, 0.244, 0.187, 28, waist)
furnace(core, 0.189, 0.176, 24, group("Core"))
furnace(high, 0.211, 0.182, 26, torso)
furnace(head, 0.084, 0.167, 18, H, True)
for i in range(11):
    a = i * tau / 11
    u = X * cos(a) + Y * sin(a)
    d = X * sin(a) - Y * cos(a)
    for k, (p, q, r0, r1, parent, child) in enumerate(
        [
            (low, core, 0.23, 0.177, "Root", "Core"),
            (core, high, 0.181, 0.201, "Core", "Chest"),
            (high, head, 0.119, 0.076, "Chest", "Head"),
        ]
    ):
        start = p + 0.089 * Z + r0 * d
        end = q - 0.082 * Z + r1 * d

        def chain(t):
            return start.lerp(end, t) + u * (0.039 * sin(pi * t) * (-1 if i % 2 else 1))

        for j in range(6):
            v = j / 5
            c = chain(v)
            axis = (chain(v + 0.01) - chain(v - 0.01)).normalized()
            ring(
                c,
                axis * 0.021,
                (u if j % 2 else d) * 0.011,
                0.0038,
                mix(parent, child, v),
                black,
                10,
                4,
            )
for i in range(27):

    def flange(t, v):
        a = tau * (i + 0.81 * v) / 27
        return V(
            (
                (0.11 + 0.199 * t) * sin(a),
                -(0.109 + 0.163 * t) * cos(a),
                1.841 - 0.169 * t + 0.021 * sin(3.17 * t),
            )
        )

    grid(15, 7, lambda t, v: (flange(t, v), torso, (v, t)), iron)
    for j in range(4):
        tube(lambda v: flange(0.237 + j * 0.231, v), 0.006, torso, black, 7, 5)
    tube(lambda t: flange(t, 0), 0.005, torso, ore, 13, 4)
for i in range(4):
    ring(
        V((0, 0, 1.806 + i * 0.023)),
        0.126 * X,
        0.126 * Y,
        0.014,
        torso,
        black if i % 2 else ore,
        34,
    )
# A lowered visor interrupts the rim. Heat behind each drilled aperture
# is visible across the turn even when the head tilts down.
for s in sides:
    p = head + V((s * 0.033, -0.083, 0.011))
    oval(p, X * 0.028, Y * 0.013, Z * 0.013, black, H, 13, 9)
    oval(
        p + F * 0.009,
        X * 0.023 + Z * s * 0.006,
        Y * 0.006,
        Z * 0.0057,
        ember,
        H,
        15,
        11,
    )
    bead(p + 0.014 * F, 0.0039, H, bright)
    arc(
        [
            p + 0.024 * X * s + 0.017 * Z,
            p + F * 0.009 + 0.013 * Z,
            p - 0.029 * X * s + 0.009 * Z,
        ],
        0.007,
        H,
        ore,
        11,
        6,
    )


def riveted_limb(a, b, r, w, heat=False):
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)

    def at(t, j):
        rad = r * (0.82 + 0.169 * cos(t * pi) + 0.059 * sin(12 * t))
        return a.lerp(b, t) + rad * (u * cos(j * tau) + v * sin(j * tau))

    grid(
        24,
        24,
        lambda t, j: (at(t, j), w, uv(412 + 57 * j, 947 + 217 * t)),
        panel if not heat else void,
    )
    for i in range(6 if heat else 9):
        j = i / (6 if heat else 9)
        tube(
            lambda t: at(t, j + 0.019 * sin(11 * t + i)),
            0.0036 if heat else 0.008,
            w,
            cinder if heat else black,
            21,
            5,
        )
    for j in [0.043, 0.113, 0.741, 0.957]:
        tube(lambda t: at(j, t), 0.009, w, iron if not heat else black, 26, 6)


for s in sides:
    a, k, h = legs[s]
    w = group(f"Thigh.{s}")
    w2 = group(f"Shin.{s}")
    riveted_limb(a, k, 0.126, w)
    riveted_limb(k, h, 0.134, w2)
    oval(k, X * 0.116, Y * 0.121, Z * 0.123, black, w2, 24, 13)
    oval(k + F * 0.084, X * 0.111, Y * 0.062, Z * 0.106, iron, w2, 24, 13)
    for i in range(9):
        c = k + F * 0.126 + 0.077 * (X * cos(i * tau / 9) + Z * sin(i * tau / 9))
        bead(c, 0.009, w2, ore)
    # A square split toe and full heel with an unbroken heavy tread.
    w = group(f"Foot.{s}")

    def toe(t, v, dx=0):
        def sq(n):
            return (1 if n > 0 else -1) * abs(n) ** 0.416

        u = tau * v
        return h + V(
            (
                dx + 0.067 * sq(sin(u)),
                0.113 - 0.342 * t,
                0.064 * sq(cos(u)) - 0.011 + 0.026 * (1 - t) ** 3 - 0.027 * t**7,
            )
        )

    for i in sides:
        x = 0.069 * i
        for j in [0, 1]:
            grid(
                5,
                27,
                lambda t, v: (
                    toe(j, v, x).lerp(
                        h + X * x + Y * (0.113 - 0.342 * j) - Z * 0.043, t
                    ),
                    w,
                    (v, t),
                ),
                iron,
                j > 0,
            )
        grid(25, 27, lambda t, v: (toe(t, v, x), w, (v, t)), iron)
        for j in [0.092, 0.587, 0.891]:
            tube(lambda v: toe(j, v, x), 0.008, w, black, 29)
        for j in range(4):
            bead(toe(0.921, 0.061 * (j - 1.5), x), 0.009, w, ore)

    def sole(t, v):
        a = tau * v

        def q(x):
            return (1 if x > 0 else -1) * abs(x) ** 0.419

        return V(
            (
                h.x + 0.139 * q(cos(a)),
                h.y - 0.057 + 0.179 * q(sin(a)),
                0.000 + 0.039 * t,
            )
        )

    grid(4, 42, lambda t, v: (sole(t, v), w, (v, t)), black)
    grid(
        7,
        42,
        lambda t, v: (sole(0, v).lerp(V((h.x, h.y - 0.057, 0.000)), t), w, (v, t)),
        black,
    )
    a, k, h = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    w = group(f"Mantle.{s}")
    riveted_limb(a, k, 0.061, upper, True)
    riveted_limb(k, h, 0.049, lower, True)
    oval(k, X * 0.063, Y * 0.059, Z * 0.061, void, lower)
    oval(a, X * 0.127, Y * 0.139, Z * 0.107, iron, upper, 25, 14)
    for j in range(4):
        p = a + X * s * 0.037 * j - 0.046 * Z * j

        def flap(t, v):
            u = pi * (v - 0.5)
            return p + V(
                (
                    s * (t * 0.056 + 0.026 * cos(u)),
                    0.127 * sin(u),
                    0.127 * cos(u) - 0.044 * t,
                )
            )

        grid(9, 29, lambda t, v: (flap(t, v), w, (v, t)), iron, s > 0)
        tube(lambda v: flap(0.941, v), 0.008, w, ore, 29, 7)
        for i in range(7):
            bead(flap(0.694, i / 6), 0.007, w, black)
    w = group(f"Chain.{s}")
    for i in range(23):
        p = root + V((s * (0.239 + 0.067 * sin(i * 0.127)), 0.078, -0.021 * i))
        ring(p, Z * 0.021, (Y if i % 2 else X) * 0.014, 0.0041, w, black, 10, 4)
    w = group(f"Hand.{s}")
    oval(h, X * 0.047, Y * 0.046, Z * 0.052, void, w)
    if s < 0:
        oval(h - Z * 0.063, X * 0.047, Y * 0.071, Z * 0.087, void, w)
        for j in range(3):
            p = h + V((0, 0.046 * (j - 1), -0.124))
            q = p + F * 0.056 - 0.104 * Z + 0.041 * X
            g = group(f"Claw.{j}")
            arc(
                [p, p - Z * 0.062 - X * 0.011, q],
                lambda t: 0.021 * (1 - t**3),
                g,
                void,
                19,
                7,
            )
            arc(
                [p - 0.019 * X, p - Z * 0.062 - X * 0.029, q],
                lambda t: 0.004 * (1 - t**3),
                g,
                ember,
                19,
                5,
            )
        arc(
            [h - F * 0.039, h + X * 0.052 - 0.043 * Z, h + X * 0.054 - 0.117 * Z],
            0.012,
            w,
            cinder,
        )
w = group("Blue")


def edge(t, v):
    return tip + V(
        (
            0.146 * t * t + 0.026 * sin(t * pi) + 0.016 * cos(v * tau) * (1 - t),
            0.158 * t * t + 0.051 * sin(v * tau) * (1 - t**3),
            -0.486 * t,
        )
    )


# A continuous cooling front from furnace red into a blue afterimage.
y, x = np.mgrid[0:512, 0:512]
rows = np.linspace(0, 1, 512)
stops = [0, 0.19, 0.48, 0.637, 0.814, 1]
ramp = np.stack(
    [
        np.interp(rows, stops, c)
        for c in [
            (1, 0.86, 0.69, 0.771, 0.282, 0.139),
            (0.129, 0.254, 0.431, 0.762, 0.581, 0.433),
            (0.054, 0.141, 0.394, 0.853, 0.892, 0.911),
        ]
    ],
    axis=1,
)
glow = ramp[:, None, :] * (
    0.67
    + 0.169 * np.cos(x[:, :, None] * 0.02454)
    + 0.062 * np.sin(x[:, :, None] * 0.057 + y[:, :, None] * 0.09)
)
warm = pigment("Temper cycle", glow, 0.381)
nodes = warm.node_tree
bs = nodes.nodes["Principled BSDF"]
nodes.links.new(
    nodes.nodes["Image Texture"].outputs["Color"], bs.inputs["Emission Color"]
)
bs.inputs["Emission Strength"].default_value = 0.481
grid(47, 24, lambda t, v: (edge(t, v), w, (v, t)), warm)
for k in [0.25, 0.75]:
    tube(lambda t: edge(t, k), 0.004, w, warm, 51, 6, lambda t, v: (0.01, t))

mesh.finish("The seven rings")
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
        dest = h + step * 0.191 * cos(phase) * F + 0.112 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.161 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    turn = Q(
        Z,
        0.069 * breath
        + 0.124 * step * sin(p)
        + 0.421 * heat
        - 0.489 * cast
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
            - 0.194 * heat
            + 0.146 * cast
            + 0.093 * hiss
            - 0.247 * hit
            + 0.102 * recover
            - 0.217 * raise_up
            + 0.497 * bow,
        ),
    )
    key(
        "Core",
        Q().slerp(turn, 0.314)
        @ Q(
            Z,
            0.082 * sin(p)
            + 0.211 * heat
            - 0.171 * cast
            - 0.127 * hit
            + 0.187 * turn_in,
        ),
        Z
        * (
            0.008 * sin(2 * p)
            + 0.013 * heat
            - 0.009 * cast
            - 0.014 * hit
            + 0.018 * turn_in
            - 0.013 * kneel
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.614 * s
        start = chest + turn @ (a - chest)
        if s < 0:
            target = h + V(
                (
                    0.016 * sin(p)
                    + 0.239 * heat
                    + 0.138 * cock
                    - 0.227 * cast
                    - 0.182 * hit
                    + 0.246 * raise_up
                    - 0.119 * turn_in
                    + 0.133 * bow,
                    0.137 * step * cos(p)
                    - 0.434 * heat
                    - 0.116 * cock
                    + 0.064 * cast
                    - 0.113 * hiss
                    - 0.214 * hit
                    - 0.274 * raise_up
                    - 0.119 * turn_in
                    - 0.206 * bow,
                    0.022 * cos(p)
                    + 0.069 * step
                    + 0.461 * heat
                    + 0.177 * cock
                    + 0.367 * cast
                    + 0.174 * hiss
                    + 0.341 * hit
                    + 0.388 * raise_up
                    + 0.268 * turn_in
                    + 0.121 * bow,
                )
            )
            rotation = Q(
                Z,
                0.043 * breath
                + 0.618 * heat
                - 0.366 * cast
                - 0.384 * hit
                + 0.711 * raise_up,
            ) @ Q(
                X,
                0.056 * sin(phase)
                - 1.329 * heat
                - 0.391 * cock
                + 0.491 * cast
                - 0.714 * hit
                - 1.417 * raise_up
                - 0.862 * turn_in
                + 0.127 * bow,
            )
        else:
            target = h + V(
                (
                    0.031 * breath
                    + 0.171 * heat
                    - 0.282 * cock
                    + 0.154 * hit
                    + 0.189 * raise_up
                    - 0.244 * turn_in
                    + 0.011 * bow,
                    -0.083 * step * cos(p)
                    + 0.106 * heat
                    - 0.181 * cock
                    - 0.148 * hiss
                    - 0.041 * hit
                    - 0.127 * raise_up
                    - 0.149 * turn_in
                    - 0.143 * bow,
                    0.032 * sin(p)
                    + 0.067 * step
                    + 0.436 * heat
                    + 0.331 * cock
                    + 0.164 * hiss
                    + 0.167 * hit
                    + 0.614 * raise_up
                    + 0.361 * turn_in
                    - 0.106 * bow,
                )
            )
            target = target.lerp(V((0.021, -0.843, 1.321)), cast)
            rotation = (
                Q(
                    Z,
                    0.073 * sin(p)
                    - 0.173 * heat
                    - 0.261 * cock
                    + 0.023 * cast
                    - 0.181 * hit
                    - 0.121 * raise_up
                    + 0.267 * turn_in,
                )
                @ Q(
                    X,
                    0.074 * sin(p)
                    - 0.436 * heat
                    - 0.761 * cock
                    - 1.832 * cast
                    - 0.576 * hiss
                    - 0.417 * hit
                    - 1.811 * raise_up
                    - 0.996 * turn_in
                    - 0.341 * bow,
                )
                @ Q(
                    Y,
                    0.036 * cos(p)
                    - 0.421 * heat
                    + 0.536 * cock
                    + 0.113 * cast
                    + 0.164 * hit
                    - 0.132 * turn_in,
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
            f"Mantle.{s}",
            Q().slerp(top.inverted() @ turn, 0.423)
            @ Q(
                X,
                0.039 * breath
                + 0.069 * step * sin(phase)
                - 0.044 * heat
                - 0.094 * cast
                + 0.11 * hit
                + 0.079 * turn_in,
            ),
        )
        key(
            f"Chain.{s}",
            Q(
                Y,
                -s
                * (
                    0.079
                    + 0.052 * sin(phase)
                    + 0.151 * step
                    + 0.086 * cast
                    + 0.117 * hit
                    + 0.128 * kneel
                ),
            )
            @ Q(
                X,
                0.147 * sin(phase)
                + 0.179 * step * cos(phase)
                + 0.217 * heat
                - 0.186 * cast
                + 0.243 * hit
                + 0.171 * turn_in,
            ),
        )
    for j in range(3):
        key(
            f"Claw.{j}",
            Q(
                Y,
                -0.143
                - 0.089 * cos(p + 0.398 * j)
                - 0.459 * heat
                + 0.167 * cast
                - 0.437 * hit
                - 0.511 * turn_in
                - 0.087 * bow,
            ),
        )
    key(
        "Blue",
        Q(
            Y,
            0.021 * breath
            + 0.054 * heat
            - 0.039 * cast
            - 0.081 * hit
            + 0.091 * turn_in,
        ),
    )


bake(rig, tuple(counts.values()), pose)
