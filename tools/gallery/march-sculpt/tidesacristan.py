"""Tide Sacristan • drowned-parish. Blender 4.3 -- model.glb."""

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
    "Tide Sacristan", bpy.data.armatures.new("drowned-parish")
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
rng = random.Random(55240)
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
    shoulder = V((s * 0.221, 0, 1.656))
    elbow = V((s * 0.381, -0.047, 1.311))
    wrist = V((s * 0.613, -0.293, 1.416)) if s < 0 else V((0.624, -0.313, 1.456))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

halo = head + 0.089 * Y
joint("Halo", halo, halo + Z * 0.161, "Head")
joint("Vigil", V((0, -0.104, 1.421)), V((0, -0.209, 1.421)), "Chest")
joint("Train", V((0, 0.142, 1.662)), V((0, 0.471, 0.774)), "Chest")
wicks = {}
for s in sides:
    p = V((s * 0.189, 0.046, 1.089))
    joint(f"Kirtle.{s}", p, p - Z * 0.44, "Root")
    k = arms[s][1]
    joint(f"Shawl.{s}", k, k - Z * 0.311, f"Arm.{s}")
    q = arms[s][2]
    for i in range(5):
        c = q + V((s * (i - 1.677) * 0.041, -0.035, 0.139 - 0.014 * abs(i - 2)))
        f = f"Finger.{s}.{i}"
        joint(f, c, c + 0.111 * Z, f"Hand.{s}")
        q0 = c + V(
            (s * (i - 2) * 0.024, -0.033, [0.126, 0.169, 0.196, 0.183, 0.161][i])
        )
        wicks[s, i] = c, q0
        joint(f"Wick.{s}.{i}", q0, q0 + 0.133 * Z, f)
joint("Spill", V((0, -0.147, 1.481)), V((0, -0.29, 1.481)), "Chest")

mesh.sculpt()
panel = mesh.front = paint(
    "Cold vigil",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/drowned-parish/tide-sacristan-v5.png",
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
dust = noise.normal(size=x.shape) * 0.023
ripple = (
    np.sin(x * 0.076 + 1.437 * np.cos(y * 0.022)) * 0.029 + np.cos(y * 2.815) * 0.017
)
cloak = pigment(
    "Chapel weeds", np.array((0.213, 0.201, 0.164)) + (dust + ripple)[:, :, None]
)
tissue = pigment(
    "River ivory", np.array((0.438, 0.411, 0.383)) + (dust + 0.581 * ripple)[:, :, None]
)
deep = finish("Marrow", (0.026, 0.021, 0.013))
brass = finish("Halo bronze", (0.183, 0.127, 0.071), 0.677, 0.409)
rim = finish("Scale", (0.082, 0.064, 0.047), 0.639, 0.441)
cold = finish("Risen water", (0.047, 0.212, 0.371), 0.203, 0.263, 0.871)
fire = finish("Tidal light", (0.496, 0.813, 1), 0.169, 0.241, 2.183)
salt = finish("Chalk", (0.319, 0.286, 0.237), 0.171, 0.339)


# Narrow blank funeral mask, a vertical seam where the mouth was.
def skull(t, v):
    a = tau * v
    r = mesh.smooth([0.0001, 0.066, 0.094, 0.097, 0.091, 0.072, 0.051, 0.012], t * 7)
    y = mesh.smooth([0.0001, 0.073, 0.099, 0.105, 0.114, 0.116, 0.091, 0.014], t * 7)
    return head + V(
        (
            r * sin(a),
            -0.017 - y * cos(a) - 0.041 * t,
            0.116 - 0.269 * t + 0.0157 * sin(pi * min(1, 5 * t)),
        )
    )


grid(44, 49, lambda t, v: (skull(t, v), H, (v, t)), tissue)
tube(lambda t: skull(0.406 + 0.593 * t, 0.002), 0.0017, H, deep, 27)
for i in range(43):
    t = rand(0.041, 0.781)
    p = skull(t, rand(0.126, 0.812))
    bead(p, rand(0.001, 0.004), H, rim if i % 3 == 0 else salt)
for s in sides:

    def plane(t):
        return skull(0.477 - 0.206 * t, s * (0.043 + 0.164 * t))

    tube(plane, lambda t: 0.0037 * sin(pi * t), H, rim, 29)
    arc(
        [
            skull(0.263, s * 0.236),
            skull(0.442, s * 0.226),
            skull(0.57, s * 0.164),
            skull(0.812, s * 0.047),
        ],
        0.003,
        H,
        salt,
    )
# Pierced nimbus, with alternating radial spines and inset links.
w = group("Halo")
for r in [0.151, 0.163, 0.181, 0.217]:
    ring(halo, r * X, r * Z, 0.006, w, brass if r < 0.203 else rim, 61, 8)
for i in range(37):
    a = tau * i / 37
    d = X * sin(a) + Z * cos(a)
    u = X * cos(a) - Z * sin(a)
    c = halo + 0.191 * d
    ring(c, u * 0.013, d * 0.027, 0.0034, w, brass, 13, 5)
    arc(
        [c + 0.019 * d, c + 0.036 * d, c + 0.059 * d + 0.012 * u],
        lambda t: 0.007 * (1 - t),
        w,
        rim,
        7,
        5,
    )
    if i % 3 == 1:
        arc([c, c - Y * 0.007, c - Z * (0.123 + 0.067 * sin(a) ** 2)], 0.0019, w, brass)
        bead(c - Z * (0.123 + 0.067 * sin(a) ** 2), 0.0047, w, rim)
# Open sternum. Twelve pairs of ribs wrap the void around a moving,
# illuminated water column. The ribs leave the light exposed.
spine = V((0, 0.066, 1.356))
arc(
    [spine - 0.314 * Z, spine, spine + 0.333 * Z, head - 0.106 * Z],
    0.034,
    torso,
    tissue,
    31,
    11,
)
for s in sides:
    for j in range(12):
        z = 1.111 + 0.049 * j
        x = 0.089 + 0.091 * sin((j + 0.2) * pi / 13)

        def rib(t):
            return path(
                [
                    V((0, 0.073, z)),
                    V((s * x, 0.016, z + 0.021)),
                    V((s * x, -0.084, z - 0.021)),
                    V((s * 0.064, -0.137, z - 0.027)),
                ],
                t,
            )

        tube(rib, lambda t: 0.018 - 0.008 * t, torso, tissue, 31, 8)
        tube(lambda t: rib(t) - 0.011 * Z, 0.0042, torso, rim, 24, 6)
        bead(rib(0.991), 0.011, torso, salt)
    arc(
        [
            head + X * s * 0.066 - Z * 0.131,
            V((s * 0.088, -0.054, 1.711)),
            V((s * 0.227, -0.012, 1.663)),
        ],
        0.029,
        torso,
        tissue,
        23,
        8,
    )
w = group("Vigil")
for i in range(4):

    def stream(t):
        a = i * pi / 2 + 14 * t
        return V((0.034 * sin(a), -0.067 + 0.029 * cos(a), 1.017 + 0.739 * t))

    tube(
        stream, lambda t: 0.005 + 0.003 * sin(24 * t + i), w, cold if i else fire, 41, 7
    )
    for j in range(14):
        bead(
            stream((j + 0.41) / 14), rand(0.005, 0.011), w, fire if j % 5 == 1 else cold
        )
w = group("Spill")
for j in range(7):
    p = V((0.013 * sin(j * 1.614), -0.147 + 0.023 * j, 1.481 + 0.027 * cos(j * 1.614)))
    bead(p, 0.019 - 0.0014 * j, w, fire if j % 3 else cold)


def armature(a, b, r0, r1, w):
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)

    def form(t, j):
        rad = (r0 * (1 - t) + r1 * t) * (
            0.896 + 0.099 * cos(11 * t) + 0.067 * sin(7 * j + t)
        )
        return a.lerp(b, t) + rad * (u * cos(j * tau) + v * sin(j * tau))

    grid(33, 23, lambda t, v: (form(t, v), w, (v, t)), tissue)
    for j in [0, 0.187, 0.539]:
        tube(lambda t: form(t, j + 0.039 * sin(9 * t + j)), 0.0027, w, salt, 22, 5)


for s in sides:
    a, k, h = legs[s]
    armature(a, k, 0.069, 0.054, group(f"Thigh.{s}"))
    armature(k, h, 0.061, 0.036, group(f"Shin.{s}"))
    oval(k, 0.061 * X, 0.063 * Y, 0.056 * Z, tissue, group(f"Shin.{s}"), 23, 11)
    w = group(f"Foot.{s}")
    oval(h - 0.043 * Z, 0.057 * X, 0.063 * Y, 0.068 * Z, tissue, w, 26, 16)
    oval(h - 0.064 * Z - 0.073 * Y, 0.064 * X, 0.109 * Y, 0.045 * Z, tissue, w, 26, 16)
    for i in range(5):
        p = h + X * s * (0.026 * (i - 2)) - 0.119 * Y - 0.079 * Z
        q = p - F * (-0.087 + 0.009 * i) - 0.011 * Z
        arc(
            [p, p + F * 0.046 + 0.004 * Z, q],
            lambda t: 0.015 - 0.005 * t,
            w,
            tissue,
            15,
            7,
        )
        oval(q, 0.011 * X, 0.019 * Y, 0.011 * Z, tissue, w, 12, 7)
        arc(
            [h + X * s * 0.018 * (i - 2), p + 0.023 * Z, q + 0.007 * Z],
            0.0033,
            w,
            salt,
            11,
            5,
        )
    a, k, h = arms[s]
    armature(a, k, 0.051, 0.041, group(f"Arm.{s}"))
    armature(k, h, 0.049, 0.036, group(f"Forearm.{s}"))
    oval(a, 0.079 * X, 0.081 * Y, 0.083 * Z, tissue, group(f"Arm.{s}"), 23, 11)
    oval(k, 0.049 * X, 0.053 * Y, 0.048 * Z, tissue, group(f"Forearm.{s}"), 18, 12)
    w = group(f"Hand.{s}")
    oval(
        h + V((s * 0.012, -0.019, 0.071)),
        0.083 * X,
        0.029 * Y,
        0.096 * Z,
        tissue,
        w,
        27,
        16,
    )
    for i in range(5):
        p, q = wicks[s, i]
        arc(
            [h, h + V((s * 0.014 * (i - 2), -0.049, 0.054)), p], 0.011, w, tissue, 16, 8
        )
        u = group(f"Finger.{s}.{i}")
        arc(
            [p, p.lerp(q, 0.533) + F * 0.009, q],
            lambda t: 0.016 - 0.007 * t,
            u,
            tissue,
            21,
            9,
        )
        for j in [0.131, 0.471, 0.739, 0.951]:
            c = p.lerp(q, j) + F * 0.009 * sin(pi * j)
            ring(
                c,
                X * (0.018 - 0.007 * j),
                Y * (0.018 - 0.007 * j),
                0.0027,
                u,
                rim,
                11,
                5,
            )
        bead(q, 0.017, u, brass)
        ring(q + 0.007 * Z, 0.021 * X, 0.021 * Y, 0.004, u, salt, 15)
        v = group(f"Wick.{s}.{i}")

        def flame(t, b, outer):
            r = (0.014 if outer else 0.009) * sin(t * pi) ** 0.581 * (1.26 - 0.867 * t)
            return q + V(
                (
                    r * sin(b * tau) + s * 0.008 * sin(5 * t) * t,
                    r * cos(b * tau),
                    0.009 + (0.099 + 0.021 * (i % 3)) * t,
                )
            )

        grid(23, 17, lambda t, b: (flame(t, b, True), v, (b, t)), cold)
        tube(
            lambda t: flame(t, 0.5, True),
            lambda t: 0.006 * sin(t * pi) ** 0.77,
            v,
            fire,
            23,
            7,
        )
        for j in [0, 0.178, 0.354, 0.621]:
            p2 = flame(0.327, j, True)
            bead(p2 + 0.004 * F, 0.0037, v, fire)
    # Damp shoulder linen lies over an exposed upper arm and hangs
    # from the elbow independently of the palms and their ten lights.
    w = group(f"Shawl.{s}")
    for j in range(7):

        def stole(t, v):
            p = V((s * 0.102, 0.084, 1.768))
            q = V((s * (0.239 + 0.009 * j), 0.026 - 0.019 * j, 1.732))
            r = k + V((s * 0.016 * j, 0.067 - 0.021 * j, 0.043))
            end = V(
                (
                    s * (0.614 + 0.034 * j),
                    0.311 + 0.079 * sin(j * 1.41),
                    0.741 + 0.141 * cos(j * 2.19),
                )
            )
            c = path([p, q, r, r.lerp(end, 0.411) + V((-0.063 * s, 0.072, 0)), end], t)
            return c + V(
                (
                    0.012 * s * sin(26 * t + j),
                    0.043 * (2 * v - 1) + 0.026 * cos(t * 19 + j),
                    0.018 * sin(v * 5 + t * 12) + 0.036 * (v - 0.5),
                )
            )

        def drape(t):
            return mix("Chest", f"Shawl.{s}", ease((t - 0.157) / 0.372))

        grid(53, 13, lambda t, v: (stole(t, v), drape(t), (v, t)), cloak)
        tube(lambda t: stole(t, 0.033), 0.0037, drape, rim, 41, 5)
        for i in range(4):
            c = stole(1, i * 0.25)
            arc(
                [c, c - 0.019 * Z, c - 0.061 * Z - 0.017 * Y],
                lambda t: 0.0031 * (1 - t),
                w,
                cloak,
                9,
                4,
            )
    for j in range(10):

        def skirt(t, v):
            a = 0.034 + 0.309 * j + 0.411 * v
            r = 0.169 + 0.213 * t + 0.041 * sin(11 * t + j)
            length = (
                0.611 + 0.116 * sin(4 * j + 0.611 * s) + 0.076 * v - 0.113 * cos(2 * j)
            )
            return V(
                (
                    s * r * sin(a),
                    0.057 * t - 0.971 * r * cos(a) + 0.057 * sin(t * 12 + j),
                    1.157 - t * length + 0.036 * sin(v * 5 + 4 * t),
                )
            )

        def bind(t):
            f = ease(t / 0.312)
            return mix("Root", f"Kirtle.{s}" if j < 6 else "Train", f)

        grid(38, 13, lambda t, v: (skirt(t, v), bind(t), (v, t)), cloak)
        for v in [0, 0.961]:
            tube(lambda t: skirt(t, v), 0.0031, bind, rim, 41, 5)
        for i in range(9):
            c = skirt(1, i / 9)
            arc(
                [
                    c,
                    c + F * 0.013 - Z * 0.016,
                    c + X * s * 0.027 - Z * rand(0.023, 0.059),
                ],
                lambda t: 0.0024 * (1 - t),
                bind(1),
                cloak,
                9,
                5,
            )
for j in range(4):

    def belt(t):
        return V(
            (
                0.162 * sin(t * tau),
                -0.174 * cos(t * tau),
                1.073 + 0.031 * j - 0.057 * cos(t * tau),
            )
        )

    tube(belt, 0.017, waist, cloak, 42, 7)

mesh.finish("Cold vigil")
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
            - 0.068 * cast
            - 0.083 * hit
            - 0.119 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * -0.171 * cos(phase) * F + 0.104 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.161 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    turn = Q(
        Z,
        0.069 * breath
        + 0.124 * step * sin(p)
        + 0.231 * heat
        - 0.317 * cast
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
        "Halo",
        Q(
            Y,
            0.103 * sin(p)
            - 0.147 * step
            - 0.394 * heat
            + 0.529 * cast
            + 0.281 * hit
            + 0.739 * raise_up
            - 0.243 * turn_in
            + 0.184 * kneel,
        ),
    )
    key(
        "Vigil",
        Q(
            Z,
            0.061 * cos(p)
            + 0.113 * step
            - 0.233 * heat
            + 0.141 * cast
            + 0.139 * hit
            - 0.241 * turn_in,
        )
        @ Q(
            X, 0.069 * sin(p) - 0.197 * heat + 0.181 * cast - 0.123 * hit + 0.161 * bow
        ),
    )
    key(
        "Train",
        Q(
            X,
            0.127
            + 0.059 * breath
            + 0.108 * step
            + 0.147 * cast
            + 0.137 * hit
            + 0.219 * bow,
        )
        @ Q(Y, 0.041 * sin(p) - 0.132 * heat + 0.105 * cast + 0.063 * hit),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.711 * s
        start = chest + turn @ (a - chest)
        target = h + V(
            (
                s
                * (
                    0.023 * breath
                    - 0.279 * heat
                    - 0.019 * cock
                    - 0.244 * cast
                    - 0.187 * hit
                    - 0.122 * raise_up
                    - 0.157 * turn_in
                    - 0.146 * bow
                ),
                s * 0.083 * step * cos(p)
                - 0.146 * heat
                - 0.114 * cock
                - 0.347 * cast
                - 0.081 * hiss
                - 0.114 * hit
                - 0.121 * raise_up
                - 0.196 * turn_in
                - 0.117 * bow,
                0.041 * sin(phase)
                + 0.033 * step
                + 0.141 * heat
                + 0.107 * cock
                + 0.057 * cast
                - 0.106 * hiss
                - 0.071 * hit
                + 0.286 * raise_up
                + 0.187 * turn_in
                - 0.247 * bow,
            )
        )
        rotation = (
            Q(
                Z,
                s
                * (
                    0.101 * breath
                    + 0.327 * heat
                    + 0.141 * cast
                    - 0.211 * hit
                    + 0.288 * raise_up
                ),
            )
            @ Q(
                X,
                0.074 * sin(phase)
                - 0.374 * heat
                - 0.167 * cock
                + 0.449 * cast
                + 0.351 * hiss
                - 0.271 * hit
                - 0.193 * raise_up
                + 0.316 * turn_in
                + 0.446 * bow,
            )
            @ Q(
                Y,
                s
                * (
                    0.087
                    + 0.071 * sin(phase)
                    - 0.271 * heat
                    + 0.194 * cast
                    + 0.316 * hit
                    + 0.193 * raise_up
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
            f"Shawl.{s}",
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
            f"Kirtle.{s}",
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
            j = 4 - i
            light = cue(3 + j * 4, 7 + j * 4, 58 + j * 3, 69 + j * 3)
            dim = cue(0.1, 3, 3 + j * 4, 7 + j * 4)
            bend = Q(
                Y,
                s
                * (
                    0.073 * sin(phase + i * 0.64)
                    + 0.081 * (i - 2) * light
                    - 0.173 * cast
                    + 0.139 * hit
                    - 0.142 * raise_up
                ),
            ) @ Q(
                X,
                0.033 * cos(p)
                + 0.137 * heat
                - 0.119 * light
                + 0.087 * hit
                + 0.223 * bow,
            )
            key(f"Finger.{s}.{i}", bend)
            wick = f"Wick.{s}.{i}"
            key(
                wick,
                (rotation @ bend).inverted()
                @ Q(
                    Y,
                    0.084 * sin(3 * p + i)
                    + 0.091 * step
                    + 0.083 * cast
                    - 0.163 * hit
                    + 0.094 * raise_up,
                ),
            )
            r = (
                1
                + 0.073 * sin(5 * p + i)
                + 0.411 * light
                - 0.227 * cast
                + 0.193 * raise_up
                - 0.957 * bow
            )
            r += (0.002 - r) * dim
            b = rig.pose.bones[wick]
            b.scale = (max(0.002, r),) * 3
            b.keyframe_insert("scale", frame=round(t * counts[name]))
    mount = V((0, -0.147, 1.481))
    center = chest + offset + turn @ (mount - chest)
    key(
        "Spill",
        Q(X, 0.081 * breath - 0.113 * heat + 0.376 * cast + 0.167 * hit),
        turn.inverted() @ (V((0, -1.583, 1.133)) - center) * cast,
    )
    r = 1 + 0.741 * heat + 1.391 * cast
    r += (0.001 - r) * cue(50, 54, 77, 91)
    b = rig.pose.bones["Spill"]
    b.scale = (r,) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
