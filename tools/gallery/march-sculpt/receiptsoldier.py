"""Receipt Soldier • Three meals in arrears. Blender 4.3 -- model.glb."""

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
    "Receipt Soldier", bpy.data.armatures.new("Graven March")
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
rng = random.Random(64220)
rand = rng.uniform
root = V((0, 0, 1.136))
chest = V((0, 0, 1.321))
head = V((0, -0.059, 1.981))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.151, 0, 1.131))
    knee = V((s * 0.196, -0.059, 0.644))
    ankle = V((s * 0.239, 0.019 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.296, 0, 1.823))
    elbow = V((s * 0.429, -0.023, 1.432))
    wrist = V((s * 0.501, -0.371 if s < 0 else -0.116, 1.432 if s < 0 else 1.133))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
# One ration promised per articulated stub. The third hides the second and so on.
grip = arms[-1][2] + F * 0.066 - Z * 0.058
D = -Z
N = Y
joint("Staff", grip, grip + 0.92 * Z, "Hand.-1")
joint("Crown", grip + 0.966 * Z, grip + 1.001 * Z, "Staff")
joint("Stub", grip + 0.144 * Z, grip - 0.254 * Z, "Staff")
case = arms[1][2] + V((0.033, 0, -0.118))
joint("Case", case, case - 0.817 * Z, "Hand.1")
hinge = case - 0.204 * Z - 0.116 * Y
for j in range(3):
    p = hinge - j * 0.009 * Y
    joint(("Counter", "Two", "Three")[j], p, p - 0.209 * Z, "Case")
joint("Back", chest + Y * 0.21, chest + Y * 0.233 - 0.391 * Z, "Root")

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


noise = np.random.default_rng(1952)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


def uv(x, y):
    return (x / 512, y / 512)


panel = mesh.front = weave("Linen padding", (0.167, 0.147, 0.124))
boot_hide = weave("Foot leather", (0.119, 0.102, 0.089))
mantle = weave("Blue black laminate", (0.216, 0.224, 0.252))
brass = finish("Brass wire", (0.218, 0.118, 0.066), 0.711, 0.38)
iron = finish("Boiled steel", (0.046, 0.049, 0.054), 0.662, 0.507)
ash = finish("Worn edge", (0.153, 0.134, 0.121), 0.656, 0.447)
welt = finish("Tallow thread", (0.103, 0.073, 0.049))
tar = finish("Fire hide", (0.028, 0.021, 0.016), 0.096, 0.627)
coal = finish("Cinders", (0.011, 0.009, 0.007))
copper = finish("Tax mask", (0.419, 0.177, 0.099), 0.665, 0.417)
rust = finish("Furnace dust", (0.188, 0.054, 0.019), 0.294, 0.62)
crust = finish("Scab", (0.087, 0.031, 0.019))
# A four-column ration book with a broken ink roller, central seal and torn selvage.
sheet = noise.normal(size=x.shape) * 0.053 + np.sin(y * 0.063 + x * 0.023) * 0.018
torn = (x < 19) | (x > 493) | (y < 18) | (y > 494)
sheet[torn] -= 0.154
bars = (x % 117 < 4) | (y % 89 < 3)
sheet[bars] -= 0.166
d = np.sqrt((x - 256) ** 2 + (y - 250) ** 2)
stamp = (
    (abs(d - 91) < 6)
    | (abs(d - 76) < 3)
    | ((d < 65) & (np.sin(np.arctan2(y - 250, x - 256) * 8) > 0.37))
)
sheet[stamp] -= 0.388
lines = noise.uniform(size=(24, 98)) > 0.31
sheet[(d > 99) & (y % 22 < 10) & lines[y // 22, x // 6]] -= 0.22
paper = pigment("Denied meals", sheet[:, :, None] + np.array([0.773, 0.669, 0.543]))
pulp = finish("Torn fold", (0.367, 0.252, 0.16))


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


def worn(fn, w, n=24):
    for i in range(n):
        t, v = rand(0.024, 0.976), rand(0.023, 0.975)
        a = rand(0.002, 0.017)
        b = rand(0.001, 0.008)
        p = fn(t, v)
        x = (fn(t + a, v) - fn(t - a, v)) * 0.47
        y = (fn(t, v + b) - fn(t, v - b)) * 0.37
        if min(x.length, y.length) < 0.0007:
            continue
        oval(
            p,
            x,
            y,
            x.cross(y).normalized() * rand(0.001, 0.003),
            rust if i % 4 == 0 else crust,
            w,
            6,
            4,
        )


def plate(p, x, y, z, m, w):
    def at(t, v):
        a = v * tau

        def edge(d):
            return (1 if d >= 0 else -1) * abs(d) ** 0.218

        return (
            p
            + (x * edge(sin(a)) - y * edge(cos(a))) * (1 - 0.97 * abs(t * 2 - 1) ** 28)
            + z * edge(t * 2 - 1)
        )

    grid(19, 20, lambda t, v: (at(t, v), w, (t, v)), m)


torso = group("Chest")
waist = group("Root")
mask = group("Head")


def skin(fn, w, m, n=20, k=33, flip=False):
    grid(n, k, lambda t, v: (fn(t, v), w, (v, 1 - t)), m, flip)


def studs(fn, w, n=9):
    for i in range(n):
        bead(fn(i / n), 0.007, w, brass)


def band(fn, w, m):
    tube(fn, 0.0054, w, m, 37, 6)


def coin(c, r, w, f=F):
    ring(c, 0.97 * r * X, 0.97 * r * Z, 0.0036, w, brass, 33)
    ring(c, 0.81 * r * X, 0.81 * r * Z, 0.0024, w, ash, 31)
    for j in range(8):
        a = tau * j / 8
        u = X * cos(a) + Z * sin(a)
        arc(
            [
                c + 0.16 * r * u,
                c + 0.68 * r * u,
                c + 0.4 * r * u + 0.28 * r * X * sin(a) - 0.28 * r * Z * cos(a),
            ],
            0.0027,
            w,
            brass,
            6,
        )
    bead(c, 0.012, w, brass)


# Visor pieces leave a breathing slot through to the dark inner coif.
def helm(t, v):
    a = v * tau
    z = 0.343 * t - 0.058
    return head + V(
        ((0.137 - 0.011 * t) * sin(a), -(0.153 - 0.008 * t) * cos(a) + 0.034 * t, z)
    )


oval(head + 0.104 * Z + 0.022 * Y, 0.119 * X, 0.129 * Y, 0.163 * Z, coal, mask, 29, 23)
for lo, hi in [(0, 0.541), (0.652, 0.885)]:

    def steel(t, v):
        return helm(lo + t * (hi - lo), v)

    skin(steel, mask, iron, 19, 45)
    for t in (0, 1):
        band(lambda v: steel(t, v), mask, ash)
    for i in range(8):
        v = i / 8
        tube(lambda t: steel(t, v), 0.0056, mask, brass if i % 4 == 0 else tar, 13)
        for t in (0.087, 0.89):
            bead(steel(t, v), 0.007, mask, ash)
    worn(steel, mask, 101)


def skull(t, v):
    a = v * tau
    return head + V(
        (
            0.141 * sin(a) * cos(t * 1.566),
            0.029 - 0.155 * cos(a) * cos(t * 1.566),
            0.241 + 0.072 * sin(t * 1.566),
        )
    )


skin(skull, mask, iron)
for i in range(8):
    tube(lambda t: skull(t, i / 8), 0.004, mask, ash, 21)
band(lambda v: skull(0.041, v), mask, brass)
studs(lambda v: skull(0.133, v), mask, 16)
worn(skull, mask, 51)
coin(helm(0.281, 0.051) - 0.011 * Y, 0.034, mask)
for s in sides:
    for j in range(6):
        q = helm(0.108 + 0.099 * (j % 3), s * (0.137 + 0.026 * (j // 3)))
        bead(q, 0.008, mask, coal)


# Deep back and a pointed breast, both secured by the same rolled seam.
def chestplate(t, v):
    a = tau * v
    r = 0.214 + 0.071 * sin(2.56 * t) - 0.138 * t**9
    d = 0.173 + 0.063 * sin(2.83 * t) - 0.047 * t**8 + 0.025 * max(0, cos(a)) ** 11
    return V(
        (
            r * sin(a),
            -d * cos(a),
            1.272 + 0.717 * t - 0.068 * max(0, cos(a)) ** 5 * (1 - t) ** 3,
        )
    )


skin(chestplate, torso, iron, 45, 67)
worn(chestplate, torso, 327)
for t in [0.021, 0.061, 0.893, 0.938, 0.995]:
    band(lambda v: chestplate(t, v), torso, ash if t > 0.9 else tar)
    studs(lambda v: chestplate(t + 0.012, v), torso, 19)
for v in (0, 0.152, 0.5, 0.848, 0.387, 0.613):
    tube(lambda t: chestplate(t, v), 0.006, torso, tar, 31)
    for i in range(14):
        bead(chestplate(i / 14, v), 0.006, torso, brass)
for s in sides:

    def trace(t):
        return chestplate(0.081 + 0.743 * t, 0.5 + s * (0.137 - 0.112 * t))

    tube(trace, 0.016, torso, tar, 41)
    studs(trace, torso)

    def collar(t, v):
        return V(
            (
                s * (0.103 + 0.138 * t) + 0.018 * sin(pi * v),
                -0.197 + 0.358 * v,
                1.968 - 0.103 * t + 0.046 * sin(pi * v) - 0.081 * (2 * v - 1) ** 4,
            )
        )

    skin(collar, torso, paper, 16, 26, s < 0)
    band(lambda t: collar(t, 0), torso, pulp)
coin(chestplate(0.583, 0.054) - 0.019 * Y, 0.052, torso)
coin(chestplate(0.632, 0.5) + 0.01 * Y, 0.064, torso)


def fauld(t, v):
    a = v * tau
    return root + V(
        ((0.319 - t * 0.099) * sin(a), -(0.23 - 0.037 * t) * cos(a), -0.172 + 0.372 * t)
    )


skin(fauld, waist, tar)
for t in (0.738, 0.889, 0.981):
    band(lambda v: fauld(t, v), waist, brass)
    studs(lambda v: fauld(t - 0.043, v), waist, 21)
for j in range(8):

    def skirt(t, v):
        a = (j + 0.945 * v - 0.473) * tau / 8
        return fauld(t * 0.81, a / tau) + V(
            (0.019 * sin(a), -0.029 * cos(a), 0.032 * (2 * v - 1) ** 2)
        )

    w = group(
        "Back" if j == 4 else "Hem" if j == 0 else "Tail." + str(1 if j < 4 else -1)
    )
    skin(skirt, w, iron)
    band(lambda v: skirt(0.008, v), w, ash)
    for v in [0.06, 0.94]:
        tube(lambda t: skirt(t, v), 0.005, w, brass, 11)
    worn(skirt, w, 27)
    if j in (1, 3, 5, 7):

        def flap(t, v):
            return skirt(0.777 - 0.716 * t, 0.186 + 0.619 * v) + 0.009 * V(
                (sin(tau * j / 8), -cos(tau * j / 8), 0)
            )

        skin(flap, w, paper, 13, 17, True)
        band(lambda v: flap(0.114, v), w, tar)


# The free rim of the visor overhangs the chain coif. Two cheeks carry the hinge pins.
def rim(t, v):
    return helm(0.652 + 0.121 * t, (v - 0.5) * 0.51) + F * (
        0.023 * (1 - t) * sin(pi * v)
    )


skin(rim, mask, iron, 5, 33)
band(lambda v: rim(0.01, v), mask, brass)
for s in sides:
    q = helm(0.604, s * 0.25)
    ring(q, 0.026 * Y, 0.026 * Z, 0.005, mask, brass)
    bead(q, 0.018, mask, ash)
for j in range(9):
    bead(rim(0.466, 0.087 + 0.102 * j), 0.006, mask, brass)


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

    grid(
        38,
        27,
        lambda u, v: (point(u, v), weights(u), patch(u, v)),
        panel if upper.startswith("Arm") else boot_hide,
    )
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
        [0.137, 0.129, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(173 + 32 * sin(tau * v), 586 + 78 * u),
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
                0.101 * sin(a) * q,
                -(0.177 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(242 + 33 * sin(tau * v), 598 + 46 * u)),
        boot_hide,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.104 * X, 0.18 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (193, 615))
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
        [0.112, 0.105, 0.096, 0.093, 0.107, 0.089, 0.087, 0.076, 0.061],
        lambda u, v: uv(
            473 * v,
            440 * u,
        ),
    )
    textile(a, 0.15 * X, 0.144 * Y, 0.145 * Z, group(upper), (62, 451))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(57, 438 if i < 0.55 else 492, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    # Two overlapping scales, paper folded over the exposed shins between them.
    for nlo, nhi in [
        (0.027, 0.188),
        (0.148, 0.286),
        (0.242, 0.409),
        (0.535, 0.713),
        (0.69, 0.908),
    ]:

        def shell(t, v):
            u = nhi - t * (nhi - nlo)
            c = path(legs[s], u)
            d = leg(u, v) - c
            return c + d.normalized() * (d.length + 0.018 + 0.015 * (1 - t))

        w = lw((nlo + nhi) / 2)
        skin(shell, w, iron)
        for t in [0.043, 0.894]:
            band(lambda v: shell(t, v), w, tar)
        studs(lambda v: shell(0.843, v), w)
        worn(shell, w, 16)

        def note(t, v):
            u = (1 - t) * 0.94
            pt = shell(u, 0.5 + (v - 0.5) * 0.214)
            axis = path(legs[s], nhi - u * (nhi - nlo))
            return (
                pt
                + (pt - axis).normalized() * (0.009 + 0.008 * t)
                + Z * 0.003 * sin(v * 31) * t
            )

        skin(note, w, paper, 19, 15, True)
        band(lambda v: note(0.083, v), w, tar)
    w = lw(0.5)
    oval(k + 0.029 * F, 0.117 * X, 0.115 * Y, 0.129 * Z, iron, w, 27, 19)
    ring(k + 0.091 * F, 0.098 * X, 0.113 * Z, 0.006, w, brass)
    ring(k + 0.121 * X * s, Y * 0.039, Z * 0.039, 0.006, w, brass)
    # A pleated sleeve of ledgers sewn to the elbow cap.
    for i in [0.241, 0.36, 0.557, 0.846]:
        w = sw(i + 0.056)

        def upper_slip(t, v):
            u = i + 0.122 * t
            pt = sleeve(u, (v - 0.5) * 0.351 + 0.5)
            return pt + (pt - path(arms[s], u)).normalized() * (0.011 + 0.011 * t)

        skin(upper_slip, w, paper, 14, 17)
        band(lambda v: upper_slip(0.12, v), w, tar)
    for i in range(3):

        def shoulder(t, v):
            a = tau * v
            q = 0.03 + 1.83 * t
            return arms[s][0] + V(
                (
                    s * ((0.161 - 0.014 * i) * sin(q) * sin(a) + 0.025 * i + 0.032 * t),
                    -(0.181 - 0.016 * i) * sin(q) * cos(a),
                    0.151 * cos(q) - 0.075 * i - 0.019 * t - 0.033 * sin(a) * t,
                )
            )

        w = group(upper)
        grid(16, 41, lambda t, v: (shoulder(t, v), w, (t, v)), iron, s > 0)
        for t in [0.941, 1]:
            tube(lambda v: shoulder(t, v), 0.006, w, brass if t == 1 else tar, 41)
        for j in range(13):
            bead(shoulder(0.887, j / 13), 0.008, w, brass)
        worn(shoulder, w, 66)
    w = group(lower)

    def bracer(t, v):
        u = 0.653 + t * 0.186
        r = sleeve(u, v)
        return r + (r - path([a, k, h], u)).normalized() * (
            0.022 + 0.007 * cos(t * 4.4)
        )

    grid(19, 36, lambda t, v: (bracer(t, v), w, (t, v)), iron)
    for i in [0, 0.17, 0.712, 0.957]:
        tube(lambda v: bracer(i, v), 0.006, w, ash, 31)
    for i in range(9):
        bead(bracer(0.085, i / 9), 0.008, w, brass)
    worn(bracer, w, 55)
    for i in [0.297, 0.341, 0.413, 0.47, 0.538, 0.572, 0.611]:
        tube(
            lambda v: sleeve(i + 0.017 * sin(v * tau * 3 + i * 27), v),
            0.01,
            sw(i),
            panel,
            33,
        )
    w = group(f"Hand.{s}")
    if s < 0:
        oval(grip - 0.047 * X, 0.049 * X, 0.089 * N, 0.101 * D, tar, w, 23, 13)
        for i in range(4):
            p = grip + D * ((i - 1.5) * 0.041)
            pts = [
                p + X * x + N * y
                for x, y in [
                    (-0.071, -0.023),
                    (-0.047, 0.046),
                    (-0.012, 0.053),
                    (0.032, 0.048),
                    (0.055, 0.013),
                    (0.046, -0.03),
                ]
            ]
            arc(pts, 0.023, w, tar, 17, 9)
            for q in pts[1:4]:
                bead(q, 0.023, w, tar)
            arc([pt + 0.016 * N for pt in pts[1:4]], 0.008, w, iron)
        arc(
            [
                grip - 0.071 * X - 0.073 * D,
                grip - 0.062 * N - 0.057 * D,
                grip - 0.044 * N + 0.037 * X,
                grip + 0.04 * X + 0.027 * N,
            ],
            0.028,
            w,
            tar,
            15,
            10,
        )
        plate(grip - 0.087 * X, X * 0.012, N * 0.058, D * 0.063, iron, w)
    else:
        oval(h - 0.059 * Z, 0.064 * X, 0.079 * Y, 0.082 * Z, tar, w, 21, 13)
        plate(h + 0.055 * X - 0.056 * Z, X * 0.011, Y * 0.068, Z * 0.061, iron, w)
        for i in range(4):
            q = case + Y * (i - 1.5) * 0.036
            arc(
                [
                    q + 0.046 * Z,
                    q + 0.041 * X,
                    q + 0.025 * X - 0.037 * Z,
                    q - 0.014 * X - 0.042 * Z,
                    q - 0.029 * X,
                ],
                0.02,
                w,
                tar,
                13,
                7,
            )
            bead(q + 0.041 * X, 0.021, w, ash)
        arc(
            [
                h - 0.049 * X,
                h - 0.052 * X - 0.042 * Y - 0.061 * Z,
                case - 0.027 * X - 0.066 * Y,
            ],
            0.024,
            w,
            tar,
            14,
        )

w = group("Staff")
arc([grip - 1.205 * Z, grip + 0.889 * Z], 0.029, w, tar, 32, 13)
for z in [-1.023, -0.781, -0.246, -0.163, 0.151, 0.204, 0.688, 0.767, 0.864]:
    ring(grip + Z * z, 0.032 * X, 0.032 * Y, 0.007, w, brass)
    ring(grip + Z * (z + 0.019), 0.034 * X, 0.034 * Y, 0.006, w, ash)
for j in range(3):
    a = tau * j / 3
    arc(
        [
            grip - 1.188 * Z + 0.029 * (X * sin(a) + Y * cos(a)),
            grip + 0.883 * Z + 0.029 * (X * sin(a) + Y * cos(a)),
        ],
        0.0024,
        w,
        ash,
        13,
    )
w = group("Crown")
top = grip + 0.966 * Z
arc(
    [top - 0.106 * Z, top, top + 0.126 * F, top + 0.244 * F - 0.149 * Z],
    lambda t: 0.034 * (1 - t**3) + 0.003,
    w,
    iron,
    36,
    9,
)
ring(top, 0.044 * X, 0.047 * Z, 0.006, w, brass)


def stub(t, v):
    return (
        grip
        + X * (0.037 + 0.072 * v + 0.048 * t)
        + Y * (0.014 * sin(t * 9) - 0.071 * t)
        + Z * (0.187 - 0.413 * t + 0.008 * cos(v * 17) * t)
    )


skin(stub, group("Stub"), paper)
band(lambda v: stub(0.078, v), group("Stub"), brass)
# Steel dispatch case and nested counter leaves.
w = group("Case")
arc(
    [
        case + V((0, y, z))
        for y, z in [(-0.083, -0.129), (-0.102, 0), (0.101, 0), (0.078, -0.129)]
    ],
    0.017,
    w,
    tar,
    23,
    9,
)
c = case - 0.482 * Z
plate(c, X * 0.111, Y * 0.097, Z * 0.364, iron, w)
for s in sides:
    for j in sides:
        q = c + 0.109 * s * X + 0.093 * j * Y
        arc([q - 0.358 * Z, q + 0.358 * Z], 0.008, w, brass)
        studs(lambda t: q + Z * (t - 0.5) * 0.673, w)
    for z in [0.269, 0.322, -0.283]:
        plate(c + z * Z, 0.115 * X, 0.101 * Y, 0.017 * Z, tar, w)
coin(c + 0.102 * Y, 0.077, w)


def side(t, v):
    return c + V((0.113, 0.128 * (v - 0.5), 0.173 - 0.391 * t))


skin(side, w, paper, 15, 11)
for j in range(3):
    w = group(("Counter", "Two", "Three")[j])
    p = hinge - 0.009 * j * Y
    plate(p - 0.107 * Z, 0.092 * X, 0.003 * Y, 0.106 * Z, pulp, w)

    def card(t, v):
        return p + V((0.179 * (v - 0.5), -0.004, 0.001 - 0.213 * t))

    skin(card, w, paper, 13, 16)
    band(lambda v: card(0.063, v), w, brass)
    for i in range(j + 1):
        x = 0.037 * (i - j / 2)
        q = p + x * X + 0.009 * F - 0.11 * Z
        arc([q + 0.057 * Z, q - 0.057 * Z], 0.009, w, coal)
        for s in sides:
            arc(
                [q + 0.056 * s * Z - 0.012 * X, q + 0.056 * s * Z + 0.012 * X],
                0.004,
                w,
                coal,
            )
w = group("Case")
for s in sides:

    def bandolier(t, v):
        return c + V(
            (
                (v - 0.5) * 0.229,
                0.106 * s,
                -0.098 + 0.119 * (v - 0.5) + 0.053 * (t - 0.5),
            )
        )

    skin(bandolier, w, tar, 6, 19, s > 0)
    for t in (0.031, 0.969):
        tube(lambda v: bandolier(t, v), 0.003, w, brass, 13)
    for v in [0.143, 0.854]:
        bead(bandolier(0.519, v), 0.008, w, ash)
    for j in sides:
        ring(
            c + Y * s * 0.109 + 0.295 * Z + 0.071 * j * X,
            0.02 * X,
            0.02 * Z,
            0.003,
            w,
            brass,
        )

mesh.finish("The unpaid private")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(4, 23, 32, 49)
    focus = cue(19, 35, 40, 49)
    cast = cue(38, 50, 50.01, 78)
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
            - 0.098 * cast
            - 0.093 * hit
            - 0.139 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.192 * cos(phase) * F + 0.079 * swing**2 * Z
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
        - 0.351 * gather
        + 0.568 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.172 * cast
        + 0.038 * step
        - 0.198 * hit
        + 0.091 * return_to_stance
        + 0.309 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.054
            - 0.041 * breath
            + 0.334 * gather
            - 0.458 * cast
            + 0.353 * hit
            - 0.611 * examine
            + 0.596 * exchange,
        )
        @ Q(
            X,
            0.037
            + 0.027 * sin(2 * p)
            - 0.099 * gather
            + 0.122 * cast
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
        if s < 0:
            target = h + V(
                (
                    -0.022 * sin(p)
                    - 0.169 * gather
                    + 0.044 * focus
                    - 0.148 * hit
                    + 0.057 * examine
                    - 0.216 * exchange
                    - 0.125 * bow,
                    0.129 * step * cos(p)
                    + 0.481 * gather
                    - 0.117 * focus
                    - 0.203 * settle
                    - 0.161 * hit
                    + 0.244 * examine
                    - 0.419 * exchange
                    - 0.112 * bow,
                    0.022 * cos(p)
                    + 0.086 * step
                    + 0.373 * gather
                    + 0.125 * focus
                    + 0.199 * settle
                    + 0.257 * hit
                    + 0.221 * examine
                    + 0.349 * exchange
                    + 0.048 * bow,
                )
            )
            target = target.lerp(V((-0.014, -0.759, 1.487)), cast)
            rotation = (
                Q(
                    Z,
                    (1 - cast)
                    * (
                        0.057 * breath
                        - 0.132 * gather
                        + 0.198 * focus
                        - 0.172 * hit
                        + 0.186 * examine
                    ),
                )
                @ Q(
                    X,
                    1.571 * cast
                    + (1 - cast)
                    * (
                        0.044 * sin(phase)
                        - 0.362 * gather
                        + 1.456 * focus
                        + 0.662 * settle
                        - 0.294 * hit
                        - 0.851 * examine
                        + 0.881 * exchange
                        - 0.074 * bow
                    ),
                )
                @ Q(
                    Y,
                    (1 - cast)
                    * (
                        0.027 * cos(p)
                        + 0.135 * gather
                        - 0.189 * focus
                        - 0.149 * hit
                        - 0.191 * examine
                        - 0.187 * exchange
                    ),
                )
            )
        else:
            target = h + V(
                (
                    0.059
                    + 0.014 * breath
                    + 0.021 * gather
                    + 0.085 * focus
                    + 0.241 * cast
                    + 0.099 * hit
                    - 0.131 * examine
                    + 0.095 * exchange
                    + 0.063 * bow,
                    -0.107 * step * cos(p)
                    - 0.411 * gather
                    - 0.179 * focus
                    + 0.251 * cast
                    - 0.146 * settle
                    - 0.211 * hit
                    - 0.503 * examine
                    + 0.328 * exchange
                    - 0.076 * bow,
                    0.01
                    + 0.021 * sin(p)
                    + 0.089 * step
                    + 0.328 * gather
                    + 0.174 * focus
                    + 0.258 * cast
                    + 0.238 * hit
                    + 0.617 * examine
                    - 0.177 * exchange
                    + 0.127 * bow,
                )
            )
            rotation = (
                Q(Z, 0.053 * sin(p) - 0.071 * gather + 0.135 * cast - 0.137 * hit)
                @ Q(
                    X,
                    0.026 * sin(p)
                    - 0.151 * gather
                    + 0.231 * cast
                    - 0.114 * settle
                    - 0.319 * hit
                    - 0.132 * examine
                    + 0.117 * bow,
                )
                @ Q(
                    Y,
                    0.021 * cos(p)
                    - 0.197 * gather
                    - 0.139 * cast
                    - 0.149 * hit
                    - 0.147 * exchange,
                )
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.611 + Y * 0.296 - Z * 0.791
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key(
        "Back",
        Q(
            X,
            0.049
            + 0.027 * breath
            + 0.174 * step
            + 0.153 * cast
            + 0.253 * hit
            + 0.123 * bow,
        )
        @ Q(Y, -0.044 * breath + 0.119 * focus - 0.132 * cast + 0.109 * hit),
    )
    key("Staff", Q(Z, 0.069 * breath - 0.224 * gather + 0.227 * hit - 0.323 * exchange))
    key("Crown", Q(Z, 0.049 * cos(p) + 0.141 * gleam - 0.223 * hit + 0.319 * exchange))
    key(
        "Stub",
        Q(
            X,
            0.071 * sin(p)
            - 0.212 * gather
            + 0.583 * cast
            - 0.594 * hit
            + 0.172 * exchange,
        ),
    )
    key(
        "Case",
        Q(
            X,
            0.048 * cos(p)
            - 0.192 * step * sin(p)
            - 0.106 * gather
            + 0.203 * cast
            - 0.106 * hit
            + 0.057 * bow,
        ),
    )
    for j, leaf in enumerate(("Counter", "Two", "Three")):
        flip = [0, cue(28, 38, 58, 66), cue(11, 23, 68, 77)][j]
        key(
            leaf,
            Q(
                X,
                -0.013
                - 0.009 * sin(p)
                - 0.037 * j
                - 0.084 * hit
                - flip * (1.901 + j * 0.314)
                - 0.123 * j * exchange,
            ),
        )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
