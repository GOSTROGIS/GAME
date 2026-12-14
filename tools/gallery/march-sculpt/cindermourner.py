"""Cinder Mourner • Ashbound. Blender 4.3 -- model.glb."""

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
    "Cinder Mourner", bpy.data.armatures.new("Ashbound")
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
rng = random.Random(88561)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.952))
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
    elbow = V((s * 0.336, 0.013, 1.322))
    wrist = V((s * 0.337, -0.151, 1.014)) if s < 0 else V((0.326, -0.148, 1.031))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
charm = V((0, -0.294, 1.548))
joint("Tag", charm, charm - 0.218 * Z, "Chest")
joint("Veil", head + V((0, -0.121, 0.068)), head + V((0, -0.161, -0.229)), "Head")
joint("Train", V((0, 0.157, 1.671)), V((0, 0.436, 0.891)), "Chest")
for s in sides:
    shoulder = arms[s][0]
    joint(f"Ruffle.{s}", shoulder, shoulder + 0.219 * s * X - Z * 0.226, f"Arm.{s}")
    p = V((s * 0.231, 0.161, 1.396))
    joint(f"Robe.{s}", p, p + V((s * 0.226, 0.186, -0.741)), "Root")
    p = charm + V((0.061 * s, -0.011, -0.129))
    joint(f"Farewell.{s}", p, p - Z * 0.193, "Tag")

mesh.sculpt()
panel = mesh.front = paint(
    "Charred canvas",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/ashbound/cinder-mourner-v1.png",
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
    return (x / 1023, 1 - y / 1000)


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
mm = 0.000473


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

# A face inferred from the shape of the muslin alone. Inset the
# gathered veil behind an arched, rolled hood rather than a flat mask.
y, x = np.mgrid[0:512, 0:512]
marl = 0.023 * np.sin(0.221 * x + 0.697 * np.sin(0.016 * y)) + 0.013 * np.cos(
    2.131 * y - 0.081 * x
)
grain = noise.normal(0, 0.026, x.shape) + 0.021 * np.sin(0.041 * y + 0.083 * x)
soot = pigment(
    "Funeral silk", np.array((0.099, 0.091, 0.089)) + (marl + grain * 0.496)[:, :, None]
)
mantle = pigment("Shroud", np.array((0.174, 0.165, 0.167)) + (marl + grain)[:, :, None])
serge = pigment("Ash", np.array((0.142, 0.133, 0.125)) + (marl + grain)[:, :, None])
dusk = finish("Inside of hood", (0.0026, 0.0021, 0.0022))
tinder = finish("Cinder", (0.341, 0.101, 0.027), 0.23, 0.396, 0.167)
clay = finish("Fired earth", (0.202, 0.083, 0.041), 0.163, 0.628)
thread = finish("Scorched piping", (0.137, 0.061, 0.026))


def hood(t, v):
    a = (0.614 + 0.116 * sin(pi * t) - 0.237 * t) * (1 - v) + pi * v
    u = min(t / 0.331, 1)
    r = 0.141 + 0.012 * t + 0.058 * t**4 + 0.007 * sin(17 * v + 6 * t)
    z = (
        0.063
        + 0.132 * cos(pi * 0.5 * u)
        - 0.348 * max(0, t - 0.331) / 0.669
        + 0.021 * cos(a) * sin(pi * t) ** 3
    )
    r *= sin(u * pi * 0.5)
    return head + V((r * sin(a), -0.023 - (r + 0.051 * sin(u * pi * 0.5)) * cos(a), z))


def neck(t):
    return mix("Head", "Chest", ease((t - 0.581) / 0.419))


oval(head + Y * 0.009 + Z * 0.021, 0.134 * X, 0.139 * Y, 0.161 * Z, mantle, H, 38, 24)
oval(head + F * 0.049, 0.104 * X, 0.097 * Y, 0.143 * Z, dusk, H, 31, 19)
for s in sides:

    def shroud(t, v):
        p = hood(t, v)
        return V((p.x * s, p.y, p.z))

    grid(48, 51, lambda t, v: (shroud(t, v), neck(t), (v, t)), mantle, s < 0)
    tube(lambda t: shroud(t, 0), 0.009, neck, serge, 44, 7)
    tube(lambda t: shroud(t, 0.023), 0.003, neck, thread, 39, 5)

    def fold_line(t, v):
        p = shroud(t, 0)
        return p + Y * (0.043 * v) + X * s * (0.027 * v)

    grid(29, 7, lambda t, v: (fold_line(t, v), neck(t), (v, t)), dusk, s > 0)


def mask(t, v):
    x = (v - 0.5) * 0.221
    bridge = 0.016 * exp(-((x / 0.024) ** 2 + ((t - 0.394) / 0.143) ** 2))
    shadow = -0.012 * exp(
        -(((abs(x) - 0.038) / 0.027) ** 2 + ((t - 0.273) / 0.053) ** 2)
    )
    y = (
        0.158
        + 0.012 * sin(pi * t)
        - 0.047 * (x / 0.112) ** 2
        + bridge
        + shadow
        + 0.004 * sin(v * 29 + t * 4)
        + 0.137 * t**3
    )
    return head + V(
        (
            x,
            -y,
            0.151
            - 0.491 * t
            - 0.019 * t * cos(6 * v)
            - 0.071 * (x / 0.111) ** 2 * (1 - t) ** 3,
        )
    )


def veilweight(t):
    return mix("Head", "Veil", ease((t - 0.217) / 0.623))


grid(63, 61, lambda t, v: (mask(t, v), veilweight(t), (v, t)), soot)
for i in [0, 0.067, 0.159, 0.781, 0.931, 1]:
    tube(
        lambda t: mask(t, i),
        lambda t: 0.0031 * (1 - 0.56 * t),
        veilweight,
        serge,
        47,
        5,
    )


def arch(t, v):
    a = (v - 0.5) * pi
    p = head + V((0.104 * sin(a), -0.197 + 0.029 * sin(a) ** 2, 0.064 + 0.096 * cos(a)))
    q = head + V((0.114 * sin(a), -0.071 + 0.028 * sin(a) ** 2, 0.071 + 0.118 * cos(a)))
    return p.lerp(q, t) + Z * 0.017 * sin(pi * t)


grid(21, 52, lambda t, v: (arch(t, v), H, (v, t)), mantle)
tube(lambda v: arch(0, v), 0.007, H, serge, 54, 7)
tube(lambda v: arch(0.051, v), 0.002, H, thread, 47, 6)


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
        uv(441 + 17 * sin(v * tau), 489 - 123 * u),
    ),
    panel,
)
grid(
    17,
    43,
    lambda t, v: (
        head
        + V((0.059 * sin(tau * v), 0.007 - 0.059 * cos(tau * v), 0.211 * t - 0.306)),
        torso,
        (t, v),
    ),
    skin,
)


# Burn each hem individually. Fold the back seam away from the
# elbows so that the open hands read separately, even in profile.
def scorch(fn, w, n):
    tube(fn, 0.0036, w, thread, n, 5)
    for i in range(n):
        t = (i + 0.5) / n
        p = fn(t)
        length = rand(0.009, 0.041)
        q = p + V((rand(-0.021, 0.021), rand(-0.013, 0.018), -length))
        arc(
            [p, p.lerp(q, 0.54) + X * 0.006, q],
            lambda t: 0.0028 * (1 - t),
            w(t),
            serge if i % 5 else thread,
            5,
            4,
        )
        if i % 4 == 1:
            bead(p, 0.0039, w(t), tinder)


for s in sides:
    for j in range(3):

        def drape(t, v):
            a = (1.439 + 0.231 * t) * (1 - v) + pi * v
            r = (
                0.172
                + 0.207 * t
                + 0.031 * j
                + 0.028 * sin(21 * v + 5 * t)
                + 0.066 * t**3
            )
            z = (
                1.733
                - (
                    1.389
                    - 0.288 * j
                    + 0.041 * s
                    + 0.083 * cos(9 * v + 2.341 * j)
                    + 0.017 * sin(114 * v) * t**9
                    + 0.023 * cos(49 * v) * t**6
                )
                * t
            )
            return V((s * r * sin(a), 0.039 - (r + 0.066 * t * t) * cos(a), z))

        def bind(t, v):
            low = ease((t - 0.131) / 0.422)
            side = ease((0.694 - v) / 0.421)
            return [
                ("Chest", 1 - low),
                ("Train", low * (1 - side)),
                (f"Robe.{s}", low * side),
            ]

        grid(
            43,
            77,
            lambda t, v: (drape(t, v), bind(t, v), (v, t * 2)),
            serge if j == 1 else mantle,
            s < 0,
        )
        scorch(lambda v: drape(1, v), lambda v: bind(1, v), 82)
        scorch(lambda t: drape(t, 0), lambda t: bind(t, 0), 32)
    for i in range(2):

        def robe(t, v):
            a = s * (-0.29 + 0.197 * t + 0.271 * i + v * 2.026)
            r = 0.181 + 0.158 * t + 0.026 * sin(27 * v - 3 * t) + 0.019 * i
            return V(
                (
                    sin(a) * r,
                    -0.017 - (r + 0.017) * cos(a),
                    1.645
                    - t
                    * (
                        1.171
                        + 0.099 * s
                        + 0.074 * sin(12 * v + 2 * i)
                        + 0.043 * cos(v * 77) * t**9
                        - 0.347 * i
                    ),
                )
            )

        def skirt(t):
            return mix("Chest", f"Tail.{s}", ease((t - 0.196) / 0.272))

        grid(
            51,
            87,
            lambda t, v: (robe(t, v), skirt(t), (v, t)),
            mantle if i else serge,
            s < 0,
        )
        scorch(lambda v: robe(1, v), lambda v: skirt(1), 57)
    a, k, h = arms[s]
    w = group(f"Ruffle.{s}")

    def sleeve_fold(t, v):
        r = 0.061 + 0.122 * t**0.652 + 0.012 * cos(17 * v)
        return a.lerp(k, 0.749 * t) + V(
            (
                r * sin(v * tau),
                -r * cos(v * tau),
                0.032
                - 0.017 * t
                + 0.019 * sin(tau * v) * s
                + 0.019 * sin(23 * v) * t**6,
            )
        )

    grid(33, 51, lambda t, v: (sleeve_fold(t, v), w, (v, t)), serge)
    scorch(lambda v: sleeve_fold(1, v), lambda v: w, 41)

    def yoke(t, v):
        a = v * pi
        r = 0.156 + 0.251 * t + 0.021 * sin(16 * v - 2 * t)
        length = (
            0.214
            + 0.193 * cos(a) ** 8
            + 0.091 * t * sin(5 * v)
            + 0.016 * sin(v * 83) * t**5
        )
        return V(
            (s * r * sin(a), 0.011 - (0.211 + 0.079 * t) * cos(a), 1.799 - length * t)
        )

    grid(28, 73, lambda t, v: (yoke(t, v), torso, (v, t)), mantle, s < 0)
    scorch(lambda v: yoke(1, v), lambda v: torso, 53)
for j in range(6):

    def cowl(v):
        a = tau * v
        return V(
            (
                (0.221 - 0.013 * j) * sin(a),
                -0.036 - (0.227 - 0.009 * j) * cos(a),
                1.648 + 0.028 * j - 0.133 * cos(a) + 0.031 * sin(3 * a + 0.849 * j),
            )
        )

    tube(cowl, 0.023, torso, serge if j % 2 else mantle, 49, 7)


def panelpoint(t, v):
    return V(
        (
            -0.047 + 0.289 * (v - 0.5),
            -0.238 - 0.142 * t + 0.008 * sin(v * 17),
            1.222 - 0.841 * t + 0.041 * sin(v * 21) * t**6,
        )
    )


w = group("Hem")
grid(41, 37, lambda t, v: (panelpoint(t, v), w, (v, t)), serge)
scorch(lambda v: panelpoint(1, v), lambda v: w, 43)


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
        lambda u, v: uv(443 + 12 * sin(v * tau), 801 + 56 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(444 + 17 * sin(v * tau), 914 + 42 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (428, 925))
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
            301 + 11 * sin(tau * v),
            451 + 97 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (398, 419))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(462, 417 if i < 0.55 else 469, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    for j in range(5):
        t = 0.804 + j * 0.044
        tube(
            lambda v: sleeve(t + 0.011 * sin(21 * v + j), v), 0.014, sw(t), serge, 33, 7
        )
    for j in range(6):
        t = 0.624 + 0.058 * j
        a, b = leg(t, 0.382), leg(t + 0.054, 0.607)
        arc([a, a.lerp(b, 0.5) + F * 0.051, b], 0.003, lw(t), welt)
        a, b = leg(t, 0.607), leg(t + 0.054, 0.382)
        arc([a, a.lerp(b, 0.5) + F * 0.051, b], 0.003, lw(t), welt)
    oval(h, 0.038 * X, 0.039 * Y, 0.044 * Z, skin, w, 18, 11)
    if s in sides:
        oval(h - 0.058 * Z, 0.033 * X, 0.049 * Y, 0.073 * Z, skin, w, 21, 13)
        for j in range(4):
            q = h + Y * (j - 1.5) * 0.021
            a = q - 0.097 * Z + X * 0.013 * s
            b = q - (0.161 - 0.011 * j) * Z - X * s * (0.003 + 0.011 * j)
            c = b - (0.039 - 0.006 * j) * Z - X * s * (0.014 + 0.006 * j)
            arc([q - 0.044 * Z, a, b, c], lambda t: 0.0129 - 0.004 * t, w, skin, 17, 8)
            bead(a, 0.0121, w, skin)
            oval(
                c + 0.007 * s * X + 0.009 * Z,
                0.003 * X,
                0.006 * Y,
                0.009 * Z,
                dusk,
                w,
                9,
                7,
            )
            if j == 1:
                ring(a - 0.023 * Z, 0.015 * X, 0.015 * Y, 0.004, w, thread, 14)
                bead(a - 0.017 * X - Z * 0.022, 0.007, w, thread)
        arc(
            [
                h,
                h + 0.009 * s * X - 0.062 * Y - 0.062 * Z,
                h - 0.021 * s * X - 0.059 * Y - 0.126 * Z,
            ],
            lambda t: 0.022 - 0.01 * t,
            w,
            skin,
            17,
            9,
        )

# The red funeral token hangs from a common knot at the sternum.
for s in sides:
    arc(
        [
            head + V((0.114 * s, 0.064, -0.153)),
            head + V((0.157 * s, -0.112, -0.187)),
            charm,
        ],
        0.0039,
        torso,
        thread,
        29,
        6,
    )
ring(charm, X * 0.014, Z * 0.022, 0.004, torso, bronze)
w = group("Tag")


def tablet(t, v, s):
    return charm + V(
        (
            (v - 0.5) * (0.119 + 0.027 * sin(pi * t) ** 0.26),
            s * 0.016 - 0.019 * t,
            -0.011 - 0.204 * t,
        )
    )


for s in sides:
    grid(27, 9, lambda t, v: (tablet(t, v, s), w, (v, t)), clay, s > 0)
    for v in [0, 1]:
        grid(
            27,
            3,
            lambda t, u: (
                (tablet(t, v, 2 * u - 1) if s < 0 else tablet(v, t, 2 * u - 1)),
                w,
                (t, u),
            ),
            clay,
        )
        tube(lambda t: tablet(t, v, s), 0.003, w, thread, 23)
    for j in range(4):
        p = tablet(0.177 + j * 0.207, 0.5, s) + s * 0.002 * Y
        arc(
            [
                p - 0.039 * X,
                p - 0.009 * X + 0.014 * Z,
                p + 0.009 * X - 0.013 * Z,
                p + 0.041 * X,
            ],
            0.0021,
            w,
            thread,
            9,
            5,
        )
for s in sides:
    p = charm + V((0.061 * s, -0.011, -0.129))
    w = group(f"Farewell.{s}")
    for j in range(13):
        a = tau * j / 13
        q = p + V((0.017 * cos(a), -0.011, 0.023 * sin(a)))
        bead(q, 0.0036, w, tinder)
        arc(
            [q, q + 0.017 * F + X * s * 0.006, q + 0.022 * F - 0.016 * Z],
            lambda t: 0.0028 * (1 - t),
            w,
            tinder,
            7,
            4,
        )

mesh.finish("Unfinished farewells")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(5, 23, 33, 49)
    focus = cue(14, 31, 38, 49)
    cast = cue(36, 47, 51, 79)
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
            - 0.063 * cast
            - 0.061 * hit
            - 0.093 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.146 * cos(phase) * F + 0.071 * swing**2 * Z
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
        + 0.152 * gather
        - 0.135 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.141 * cast
        + 0.036 * step
        - 0.198 * hit
        + 0.091 * return_to_stance
        + 0.309 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.064
            + 0.059 * breath
            - 0.121 * gather
            + 0.117 * cast
            - 0.323 * hit
            + 0.329 * examine
            - 0.423 * exchange,
        )
        @ Q(
            X,
            0.056
            + 0.031 * sin(2 * p)
            + 0.201 * gather
            - 0.276 * cast
            + 0.096 * settle
            - 0.241 * hit
            + 0.091 * return_to_stance
            + 0.196 * examine
            + 0.509 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.516 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.021
                    + 0.019 * sin(phase)
                    + 0.159 * step
                    + 0.095 * kneel
                    + 0.094 * cast
                    + 0.063 * hit
                ),
            )
            @ Q(X, 0.055 * cos(phase) - max(0, clearance - 0.107) * 1.95),
        )
        start = chest + turn @ (a - chest)
        # Close two palms over the clay tag. The second voice trails
        # the first, the shroud still pulsing after both hands fall.
        wait = cue(8, 26, 35, 48) if s < 0 else gather
        target = h + V(
            (
                s
                * (
                    0.009 * breath
                    - 0.198 * wait
                    - 0.059 * focus
                    + 0.134 * cast
                    + 0.121 * hit
                    + 0.197 * examine
                    - 0.151 * exchange
                    + 0.056 * bow
                ),
                s * 0.076 * step * cos(p)
                - 0.193 * wait
                - 0.136 * focus
                - 0.432 * cast
                - 0.251 * settle
                - 0.216 * hit
                - 0.221 * examine
                - 0.083 * exchange
                - 0.136 * bow,
                0.026 * sin(phase)
                + 0.047 * step
                + 0.418 * wait
                + 0.071 * focus
                + 0.447 * cast
                + 0.286 * settle
                + 0.213 * hit
                + 0.196 * examine
                + 0.291 * exchange
                + 0.036 * bow,
            )
        )
        rotation = (
            Q(
                Z,
                s
                * (
                    0.049 * sin(p)
                    - 0.327 * wait
                    + 0.231 * focus
                    + 0.266 * cast
                    + 0.141 * hit
                    - 0.121 * examine
                    + 0.117 * exchange
                ),
            )
            @ Q(
                X,
                0.051 * sin(p)
                - 1.993 * wait
                - 0.613 * focus
                - 1.321 * cast
                - 0.596 * settle
                - 0.394 * hit
                - 0.704 * examine
                - 1.263 * exchange
                + 0.171 * bow,
            )
            @ Q(
                Y,
                s
                * (
                    0.044 * cos(p)
                    + 0.767 * wait
                    + 0.129 * focus
                    - 0.197 * cast
                    + 0.233 * hit
                    - 0.173 * exchange
                ),
            )
        )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.679 + Y * 0.337 - Z * 0.642
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", bottom.inverted() @ rotation)
        key(
            f"Ruffle.{s}",
            Q().slerp(top.inverted() @ turn, 0.163)
            @ Q(
                X,
                0.021 * breath
                + 0.06 * step * sin(phase)
                - 0.033 * gather
                - 0.067 * cast
                + 0.093 * hit
                + 0.016 * exchange,
            ),
        )
        key(
            f"Robe.{s}",
            Q(
                Y,
                -s
                * (
                    0.059
                    + 0.036 * sin(phase)
                    + 0.083 * step
                    + 0.029 * gather
                    + 0.081 * cast
                    + 0.061 * hit
                ),
            )
            @ Q(
                X,
                0.063
                + 0.127 * step * cos(phase)
                + 0.117 * gather
                + 0.298 * cast
                + 0.134 * hit
                + 0.169 * kneel,
            ),
        )
    key(
        "Train",
        Q(
            X,
            0.164
            + 0.042 * breath
            + 0.143 * step
            + 0.236 * cast
            + 0.087 * settle
            + 0.191 * hit
            + 0.217 * exchange
            + 0.206 * bow,
        )
        @ Q(Y, 0.031 * sin(p) - 0.074 * gather + 0.111 * cast + 0.075 * hit),
    )
    tagQ = Q(
        X,
        -0.067
        + 0.041 * breath
        - 0.089 * step
        - 0.162 * gather
        - 0.241 * cast
        - 0.193 * hit
        - 0.143 * exchange
        - 0.091 * bow,
    ) @ Q(
        Y,
        0.031 * cos(p) + 0.194 * hit - 0.082 * gather + 0.081 * cast - 0.127 * examine,
    )
    key("Tag", tagQ)
    key(
        "Veil",
        Q(
            X,
            -0.051
            + 0.043 * sin(p)
            + 0.071 * step
            + 0.137 * gather
            - 0.161 * cast
            + 0.153 * hit
            + 0.124 * exchange
            - 0.227 * bow,
        )
        @ Q(Y, 0.031 * sin(p) + 0.171 * focus - 0.154 * cast - 0.113 * hit),
    )
    for s in sides:
        start = (
            chest
            + offset
            + turn @ (charm - chest + tagQ @ V((0.061 * s, -0.011, -0.129)))
        )
        end = 50 if s < 0 else 54
        flight = cue(end - 14, end, end + 0.01, end + 23)
        goal = V((s * 0.128, -1.516, 1.296 + 0.087 * s))
        key(
            f"Farewell.{s}",
            Q(Y, 0.246 * s * sin(p) + 0.751 * flight),
            (turn @ tagQ).inverted() @ (goal - start) * flight,
        )
        size = 1 + 0.293 * gather + 2.797 * flight
        size += (0.001 - size) * cue(end, end + 5, end + 23, end + 33)
        b = rig.pose.bones[f"Farewell.{s}"]
        b.scale = (size,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
