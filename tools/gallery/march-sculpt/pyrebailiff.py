"""Pyre Bailiff • The old crematory. Blender 4.3 -- model.glb."""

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
    "Pyre Bailiff", bpy.data.armatures.new("Hearth Levy")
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
rng = random.Random(19743)
rand = rng.uniform
root = V((0, 0, 1.136))
chest = V((0, 0, 1.321))
head = V((0, -0.039, 2.087))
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
    shoulder = V((s * 0.311, 0, 1.886))
    elbow = V((s * 0.459, 0.025, 1.496))
    wrist = V((s * 0.532, -0.174 if s < 0 else -0.123, 1.181))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
# A balanced ash seal, knuckles curled about its centre and a helical guild device below.
grip = arms[-1][2] + F * 0.072 - Z * 0.075
D = F * 0.56 - Z * sqrt(1 - 0.56**2)
N = X.cross(D)
base = grip + D * 1.032
joint("Staff", grip, base, "Hand.-1")
joint("Seal", base, base + D * 0.066, "Staff")
joint("Heat", base, base + X * 0.121, "Seal")
for s in sides:
    p = V((s * 0.227, -0.184, 1.394))
    joint("Dies" if s > 0 else "Hook", p, p - Z * 0.383, "Root")
    p = V((s * 0.155, -0.157, 2.067))
    joint(f"Lapels.{s}", p, p + X * s * 0.082 - Z * 0.188, "Chest")
for j in range(4):
    p = arms[1][2] + V((0, -0.073 + 0.038 * j, -0.104))
    joint(f"Finger{j}", p, p - Z * 0.113, "Hand.1")
joint("Back", chest + 0.193 * Y, chest + 0.312 * Y - 0.871 * Z, "Root")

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


noise = np.random.default_rng(1821)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


def uv(x, y):
    return (x / 512, y / 512)


panel = mesh.front = weave("Burnt lambswool", (0.167, 0.147, 0.124))
boot_hide = weave("Foot leather", (0.119, 0.102, 0.089))
mantle = weave("Weathered soot", (0.196, 0.169, 0.147))
brass = finish("Scorched brass", (0.218, 0.118, 0.066), 0.711, 0.38)
iron = finish("Ash iron", (0.049, 0.042, 0.036), 0.662, 0.507)
ash = finish("Worn edge", (0.153, 0.134, 0.121), 0.656, 0.447)
welt = finish("Tallow thread", (0.103, 0.073, 0.049))
tar = finish("Fire hide", (0.028, 0.021, 0.016), 0.096, 0.627)
coal = finish("Cinders", (0.011, 0.009, 0.007))
copper = finish("Tax mask", (0.419, 0.177, 0.099), 0.665, 0.417)
rust = finish("Furnace dust", (0.188, 0.054, 0.019), 0.294, 0.62)
crust = finish("Scab", (0.087, 0.031, 0.019))
red = finish("Cooling slag", (0.321, 0.037, 0.003), 0.433, 0.53, 0.177)
heat = finish("Live embers", (0.81, 0.104, 0.009), 0.213, 0.34, 1.56)
core = finish("Furnace heart", (1, 0.24, 0.018), 0.249, 0.351, 3.17)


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
# Crown chimney and the full riveted copper blank. The face has no aperture.
oval(head + Z * 0.088, X * 0.117, Y * 0.135, Z * 0.166, tar, mask, 38, 23)


def visor(t, v):
    a = (v - 0.5) * 2.93
    w = 0.066 + 0.044 * sin(pi * t * 0.921) + 0.012 * t - 0.051 * (1 - t) ** 9
    return head + V(
        (
            w * sin(a),
            -0.041
            - (0.093 + 0.029 * sin(t * 2.74)) * cos(a)
            - 0.012 * (1 - abs(sin(a))) ** 7,
            0.256 * t
            - 0.046
            + 0.054 * abs(sin(a)) ** 2 * (1 - t) ** 2
            - 0.013 * t * cos(a * 2),
        )
    )


grid(38, 63, lambda t, v: (visor(t, v), mask, (t, v)), copper)
for t in [0.039, 0.967]:
    tube(lambda v: visor(t, v), 0.0039, mask, brass, 39)
for v in [0.019, 0.107, 0.891, 0.981]:
    tube(lambda t: visor(t, v), 0.0032, mask, brass if 0.1 < v < 0.9 else ash, 25)
    for i in range(6):
        bead(visor(0.067 + i * 0.167, v), 0.0038, mask, iron)
for j in range(28):
    t, v = rand(0.05, 0.97), rand(0.011, 0.981)
    if 0.18 < v < 0.83 and j % 4:
        continue
    tube(lambda u: visor(t + u * 0.024, v - 0.005 * u), 0.0011, mask, brass, 5)
for s in sides:
    p = head + X * s * 0.114 + Z * 0.102
    oval(p, X * 0.028, Y * 0.052, Z * 0.057, iron, mask, 23, 16)
    for i, m in enumerate([ash, brass, coal]):
        r = 0.047 - i * 0.016
        ring(p + X * s * (0.017 + i * 0.007), Y * r, Z * r, 0.005, mask, m)


def cap(t, v):
    a = tau * v
    r = 0.099 + 0.011 * t + 0.006 * cos(a * 2)
    return head + V(
        (r * sin(a), 0.001 - r * 1.133 * cos(a), 0.194 + 0.069 * t + 0.008 * cos(a))
    )


grid(14, 48, lambda t, v: (cap(t, v), mask, (t, v)), iron)
for t in [0, 0.96]:
    tube(lambda v: cap(t, v), 0.005, mask, ash, 48)
oval(head + Z * 0.257, 0.108 * X, 0.131 * Y, 0.014 * Z, iron, mask, 36, 12)
for i in range(19):
    bead(cap(0.55, i / 19), 0.005, mask, ash)
worn(cap, mask, 64)


# Closed barrel beneath articulated lames.
def barrel(z, a, e=0):
    t = min(1, max(0, (z - 1.282) / 0.701))
    r = 0.284 + 0.056 * sin(2.27 * t) - 0.141 * t**12 + e
    d = 0.213 + 0.059 * sin(2.69 * t) - 0.101 * t**12 + e
    return V((r * sin(a), -0.008 - d * cos(a), z))


grid(
    32,
    68,
    lambda t, v: (
        barrel(1.133 + 0.851 * t, v * tau),
        mix("Root", "Chest", ease((t - 0.17) * 4)),
        (t, v),
    ),
    panel,
)
oval(V((0, 0, 1.974)), 0.181 * X, 0.167 * Y, 0.119 * Z, iron, torso, 31, 19)
for j in range(6):
    z = 1.342 + 0.095 * j

    def breast(t, v):
        a = (v - 0.5) * 2.093
        return barrel(z + t * 0.117 - 0.009 * cos(a), a, 0.009 + 0.013 * (1 - t))

    grid(7, 43, lambda t, v: (breast(t, v), torso, (t, v)), iron)
    tube(lambda v: breast(0.011, v), 0.007, torso, ash if j == 5 else coal, 38)
    for v in [0.272, 0.5, 0.728]:
        bead(breast(0.119, v), 0.009, torso, ash)
    worn(breast, torso, 22)
# Greatcoat panels. Full dorsal pleats, fitted fronts under the lifted collar.
for s in sides:

    def jacket(t, v):
        a = s * (0.416 + 0.066 * sin(pi * t) + (pi - 0.416 - 0.066 * sin(pi * t)) * v)
        return barrel(
            1.303 + 0.683 * t,
            a,
            0.049
            + 0.007 * sin(31 * a + 0.83 * t)
            + 0.013 * sin(21 * a) * t
            + 0.006 * cos(37 * t + 13 * a),
        )

    grid(43, 57, lambda t, v: (jacket(t, v), torso, (t, v)), mantle, s < 0)
    for v in [0, 0.047, 0.413, 0.79]:
        tube(lambda t: jacket(t, v), 0.009 if v == 0 else 0.004, torso, tar, 38)
        stitch(lambda t: jacket(t, v + 0.011), torso, welt, 31, 0.002)
    for i in range(8):
        bead(jacket(i * 0.114 + 0.099, 0.024), 0.008, torso, brass)
    worn(jacket, torso, 106)

    def lapel(t, v):
        return V(
            (
                s * (0.119 + 0.027 * t + 0.156 * v),
                -0.253 + 0.096 * t - 0.061 * v + 0.103 * v * v,
                1.953 + 0.184 * t - 0.135 * v + 0.013 * cos(v * 8),
            )
        )

    w = group(f"Lapels.{s}")
    grid(19, 18, lambda t, v: (lapel(t, v), w, (t, v)), mantle, s < 0)
    for t in [0, 1]:
        tube(lambda v: lapel(t, v), 0.008, w, tar, 18)
    for v in [0, 1]:
        tube(lambda t: lapel(t, v), 0.007, w, tar, 21)
    worn(lapel, w, 32)


def collar(t, v):
    a = (v - 0.5) * tau
    r = 0.137 + 0.046 * t
    return V((r * sin(a), -0.014 - r * cos(a), 1.916 + t * (0.181 - 0.061 * cos(a))))


grid(19, 48, lambda t, v: (collar(t, v), torso, (t, v)), iron)
for t in [0.492, 0.989]:
    tube(lambda v: collar(t, v), 0.006, torso, ash, 49)
for j in range(8):

    def lames(t, v):
        a = 0.39 * (v - 0.5) * 2
        return V(
            (
                (0.301 + 0.043 * t) * sin(a),
                -(0.314 + 0.011 * t - 0.006 * j) * cos(a),
                0.679 + 0.087 * j + t * 0.119,
            )
        )

    w = group("Hem")
    grid(7, 29, lambda t, v: (lames(t, v), w, (t, v)), iron)
    tube(lambda v: lames(0.011, v), 0.005, w, coal, 25)
    for v in [0.082, 0.919]:
        bead(lames(0.094, v), 0.008, w, ash)
    worn(lames, w, 14)
for s in sides:

    def tail(t, v):
        a = s * (0.418 + 0.109 * (1 - t) + (pi - 0.418 - 0.109 * (1 - t)) * v)
        crease = (0.009 + 0.021 * (1 - t)) * (
            sin(13 * a + 0.811 * t)
            + 0.387 * sin(22 * a - 0.68 * t)
            + 0.352 * cos(31 * a)
        )
        r = 0.316 + 0.163 * (1 - t) ** 1.226 + crease
        d = 0.282 + 0.144 * (1 - t) + crease
        return V(
            (
                sin(a) * r,
                -cos(a) * d + 0.063 * (1 - t),
                0.292
                + 1.087 * t
                + (0.087 * cos(a) + 0.013 * sin(7 * a) + 0.006 * cos(a * 29))
                * (1 - t) ** 6,
            )
        )

    def train(t, v):
        return (
            mix(f"Tail.{s}", "Back", ease((v - 0.419) * 4.11))
            if t < 0.73
            else mix(
                f"Tail.{s}" if v < 0.56 else "Back", "Root", ease((t - 0.73) / 0.25)
            )
        )

    grid(41, 96, lambda t, v: (tail(t, v), train(t, v), (v, t)), mantle, s < 0)
    for v in [0, 0.031, 0.389, 0.607, 0.843, 0.995]:
        tube(
            lambda t: tail(t, v),
            0.007 if v == 0 else 0.003,
            lambda t: train(t, v),
            tar,
            39,
        )
        stitch(lambda t: tail(t, v + 0.004), lambda t: train(t, v), welt, 39, 0.0018)
    for t in [0.013, 0.04]:
        tube(lambda v: tail(t, v), 0.005, lambda v: train(t, v), tar, 72)
    for i in range(8):
        v = i / 8
        worn(lambda t, u: tail(0.193 * t, v + u * 0.125), train(0.14, v), 19)


def belt(t, v):
    a = tau * v
    return V((0.354 * sin(a), -0.302 * cos(a), 1.293 + 0.081 * t))


grid(8, 68, lambda t, v: (belt(t, v), waist, (t, v)), tar)
for t in [0, 1]:
    tube(lambda v: belt(t, v), 0.007, waist, coal, 66)
for i in range(14):
    v = (i + 0.5) / 14
    tube(lambda t: belt(t, v), 0.013, waist, iron, 9, 7)
plate(V((0, -0.309, 1.334)), 0.069 * X, 0.014 * Y, 0.061 * Z, ash, waist)
plate(V((0, -0.326, 1.334)), 0.049 * X, 0.011 * Y, 0.044 * Z, tar, waist)
arc([V((x, -0.341, 1.335)) for x in [-0.062, 0.01]], 0.008, waist, iron)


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
        [0.127, 0.123, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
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
        [0.143, 0.131, 0.129, 0.118, 0.107, 0.089, 0.087, 0.076, 0.061],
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

    for i in range(3):

        def shoulder(t, v):
            a = tau * v
            q = 0.03 + 1.83 * t
            return arms[s][0] + V(
                (
                    s * ((0.183 - 0.021 * i) * sin(q) * sin(a) + 0.049 * i + 0.037 * t),
                    -(0.205 - 0.018 * i) * sin(q) * cos(a),
                    0.184 * cos(q) - 0.088 * i - 0.04 * t - 0.041 * sin(a) * t,
                )
            )

        w = group(upper)
        grid(
            16,
            41,
            lambda t, v: (shoulder(t, v), w, (t, v)),
            iron if i else mantle,
            s > 0,
        )
        for t in [0.941, 1]:
            tube(lambda v: shoulder(t, v), 0.006, w, ash if i and t == 1 else tar, 41)
        for j in range(13):
            bead(shoulder(0.887, j / 13), 0.008, w, brass)
        worn(shoulder, w, 66)
    w = group(lower)

    def bracer(t, v):
        u = 0.659 + t * 0.301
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
        oval(h - 0.049 * Z, 0.059 * X, 0.084 * Y, 0.094 * Z, tar, w, 21, 13)
        plate(h + 0.054 * X - 0.056 * Z, X * 0.013, Y * 0.069, Z * 0.061, iron, w)
        for i in range(4):
            w = group(f"Finger{i}")
            p = h + V((0, -0.073 + 0.038 * i, -0.104))
            pts = [
                p + 0.015 * X + 0.036 * Z,
                p + 0.019 * X,
                p + 0.016 * X - 0.059 * Z,
                p - 0.008 * X - Z * 0.091,
                p - 0.052 * X - 0.111 * Z + 0.013 * i * Z,
            ]
            arc(pts, 0.021, w, tar, 16, 8)
            bead(pts[1], 0.024, w, iron)
            bead(pts[4], 0.021, w, tar)
        arc(
            [
                h - 0.039 * X,
                h - 0.071 * X - 0.064 * Y - 0.06 * Z,
                h - 0.081 * X - 0.079 * Y - 0.131 * Z,
            ],
            0.029,
            group("Hand.1"),
            tar,
            13,
        )
    for i in [0.551, 0.671, 0.854]:
        tube(lambda v: leg(i, v), 0.013, lw(i), iron, 31)
    h = legs[s][2]
    for j in range(3):
        tube(lambda v: boot(0.371 + 0.179 * j, v), 0.005, shoe, tar, 39)

# Hanging weights for each grade of fuel tax.
for i in range(3):
    w = group("Dies")
    p = V((0.159 + 0.069 * i, -0.289 + 0.038 * i, 1.288 - 0.046 * i))
    d = Z * (0.349 + 0.053 * i)
    arc([p, p - d], 0.027, w, brass, 11, 12)
    for t in [0, 0.399, 0.943]:
        plate(p - t * d, X * 0.042, Y * 0.057, Z * 0.052, iron if t else brass, w)
        bead(p - t * d + F * 0.056, 0.009, w, ash)
    for t in [0.147, 0.21, 0.679]:
        ring(p - t * d, X * 0.032, Y * 0.032, 0.007, w, ash)
w = group("Hook")
p = V((-0.181, -0.284, 1.342))
for i in range(6):
    ring(
        p - i * 0.043 * Z,
        X * 0.021 if i % 2 == 0 else Y * 0.022,
        Z * 0.029,
        0.006,
        w,
        ash,
        15,
    )
ring(p - 0.273 * Z, 0.048 * X, 0.054 * Z, 0.013, w, iron)
# Tubular shaft and the flared stamping foot with a live hearth sigil.
w = group("Staff")
tube(lambda t: grip + D * (1.48 * t - 0.458), 0.034, w, iron, 24, 19)
for j in range(22):
    z = -0.45 + j * 0.063
    ring(grip + D * z, X * 0.036, N * 0.036, 0.004, w, ash if j % 4 == 0 else tar, 23)
for z, r, m in [
    (-0.439, 0.047, ash),
    (0.503, 0.057, iron),
    (0.557, 0.081, brass),
    (0.612, 0.049, ash),
    (0.784, 0.091, iron),
    (0.906, 0.124, brass),
    (0.987, 0.169, ash),
]:
    ring(grip + D * z, X * r, N * r, 0.014, w, m, 31)
oval(grip - 0.46 * D, 0.049 * X, 0.049 * N, 0.026 * D, iron, w)


def die(t, v):
    r = 0.047 + 0.146 * t**2.64 + 0.012 * sin(6.283 * t * 2)
    return grip + D * (0.541 + 0.477 * t) + r * (X * sin(v * tau) + N * cos(v * tau))


grid(31, 54, lambda t, v: (die(t, v), w, (t, v)), iron)
worn(die, w, 236)
for t in [0.048, 0.087, 0.562, 0.643, 0.904, 0.977]:
    tube(lambda v: die(t, v), 0.009, w, red if t in [0.087, 0.904] else ash, 56)
for j in range(18):
    bead(die(0.951, j / 18), 0.011, w, brass)
w = group("Seal")
oval(base, 0.194 * X, 0.194 * N, 0.021 * D, red, w, 48, 17)
for i, r in enumerate([0.193, 0.181, 0.163, 0.125]):
    ring(
        base + D * (0.007 + i * 0.005),
        X * r,
        N * r,
        0.009,
        w,
        [iron, heat, core, heat][i],
        53,
    )
w = group("Heat")
q = base + 0.027 * D
for s in sides:
    arc(
        [
            q + x * X * s + y * N
            for x, y in [
                (0, -0.091),
                (0.067, -0.068),
                (0.08, 0.004),
                (0.049, 0.031),
                (0.037, 0.076),
                (0, 0.094),
            ]
        ],
        0.009,
        w,
        heat,
        18,
    )
    arc(
        [q + 0.025 * s * X - 0.04 * N, q + 0.029 * s * X - 0.007 * N, q + 0.041 * N],
        0.007,
        w,
        core,
    )
for i in range(17):
    a = i * tau / 17
    b = X * sin(a) + N * cos(a)
    arc([q + 0.138 * b, q + 0.152 * b], 0.004, w, heat, 3)

mesh.finish("The hearth levy")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(4, 23, 32, 49)
    focus = cue(19, 35, 40, 49)
    cast = cue(38, 50, 51, 78)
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
            - 0.156 * cast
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
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 1.947)))
    turn = Q(
        Z,
        0.031 * breath
        + 0.083 * step * sin(p)
        - 0.344 * gather
        + 0.462 * cast
        - 0.084 * settle
        - 0.217 * hit
        - 0.233 * exchange,
    ) @ Q(
        X,
        0.019 * sin(p)
        - 0.114 * focus
        + 0.381 * cast
        + 0.063 * step
        - 0.239 * hit
        + 0.056 * return_to_stance
        + 0.267 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.026
            - 0.041 * breath
            + 0.271 * gather
            - 0.318 * cast
            + 0.257 * hit
            - 0.422 * examine
            + 0.577 * exchange,
        )
        @ Q(
            X,
            0.031
            + 0.009 * sin(2 * p)
            - 0.108 * gather
            + 0.084 * cast
            + 0.137 * settle
            - 0.245 * hit
            + 0.161 * return_to_stance
            - 0.059 * examine
            + 0.417 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.512 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.027
                    + 0.017 * sin(phase)
                    + 0.134 * step
                    + 0.081 * kneel
                    + 0.163 * cast
                    + 0.071 * hit
                ),
            )
            @ Q(X, -0.047 + 0.019 * cos(phase) - max(0, clearance - 0.168) * 1.56),
        )
        key(
            f"Lapels.{s}",
            Q(
                Y,
                -s
                * (
                    0.031
                    + 0.024 * sin(phase)
                    + 0.091 * step
                    + 0.184 * cast
                    + 0.129 * hit
                ),
            )
            @ Q(
                X,
                0.041 * cos(phase)
                - 0.11 * gather
                - 0.244 * cast
                + 0.077 * settle
                - 0.104 * bow,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = h + V(
                (
                    -0.009 * sin(p)
                    - 0.102 * gather
                    + 0.243 * focus
                    - 0.122 * hit
                    + 0.159 * examine
                    - 0.25 * exchange
                    - 0.093 * bow,
                    0.126 * step * cos(p)
                    + 0.083 * gather
                    - 0.593 * focus
                    - 0.146 * settle
                    - 0.116 * hit
                    - 0.317 * examine
                    + 0.21 * exchange
                    - 0.147 * bow,
                    0.016 * cos(p)
                    + 0.064 * step
                    + 0.369 * gather
                    + 0.375 * focus
                    + 0.083 * settle
                    + 0.261 * hit
                    + 0.497 * examine
                    + 0.23 * exchange
                    + 0.118 * bow,
                )
            )
            # During the last drop, transfer the endpoint to the floor with the die held flat.
            target = target.lerp(V((0.01, -1.085, 1.1754)) - offset, cast) + Z * (
                0.391 * cast * (1 - cast) + 0.076 * settle
            )
            rotation = (
                Q(
                    Z,
                    (1 - cast)
                    * (
                        0.036 * breath
                        - 0.148 * gather
                        + 0.236 * focus
                        - 0.167 * hit
                        + 0.194 * examine
                    ),
                )
                @ Q(
                    X,
                    0.5943858 * cast
                    + (1 - cast)
                    * (
                        0.035 * sin(phase)
                        - 0.473 * gather
                        - 0.241 * focus
                        + 0.127 * settle
                        - 0.328 * hit
                        - 0.839 * examine
                        + 0.734 * exchange
                        - 0.072 * bow
                    ),
                )
                @ Q(
                    Y,
                    (1 - cast)
                    * (
                        0.028 * cos(p)
                        + 0.156 * gather
                        - 0.219 * focus
                        - 0.142 * hit
                        + 0.198 * examine
                        - 0.276 * exchange
                    ),
                )
            )
        else:
            target = h + V(
                (
                    0.029 * breath
                    - 0.113 * gather
                    - 0.166 * focus
                    + 0.188 * cast
                    + 0.081 * hit
                    - 0.067 * examine
                    - 0.451 * exchange
                    + 0.03 * bow,
                    -0.169 * step * cos(p)
                    - 0.311 * gather
                    - 0.067 * focus
                    + 0.313 * cast
                    - 0.154 * settle
                    - 0.161 * hit
                    - 0.198 * examine
                    - 0.307 * exchange
                    - 0.067 * bow,
                    0.024 * sin(p)
                    + 0.068 * step
                    + 0.204 * gather
                    + 0.359 * focus
                    + 0.166 * cast
                    + 0.261 * hit
                    + 0.086 * examine
                    + 0.414 * exchange
                    - 0.062 * bow,
                )
            )
            rotation = (
                Q(Z, 0.073 * sin(p) - 0.387 * gather + 0.216 * cast - 0.193 * hit)
                @ Q(
                    X,
                    0.029 * sin(p)
                    - 0.894 * gather
                    - 0.367 * focus
                    + 0.429 * cast
                    - 0.234 * settle
                    - 0.449 * hit
                    - 0.178 * examine
                    - 0.563 * exchange
                    + 0.196 * bow,
                )
                @ Q(
                    Y,
                    0.041 * cos(p)
                    + 0.591 * gather
                    - 0.237 * cast
                    + 0.257 * hit
                    + 0.786 * exchange,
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
    key(
        "Dies",
        Q(
            Y,
            -0.086 * sin(p) - 0.149 * gather - 0.139 * cast - 0.185 * hit - 0.155 * bow,
        )
        @ Q(X, -0.061 - 0.168 * step + 0.026 * breath - 0.173 * cast - 0.074 * settle),
    )
    key(
        "Hook",
        Q(Y, 0.129 * sin(p) + 0.121 * gather + 0.117 * cast + 0.115 * hit + 0.196 * bow)
        @ Q(X, -0.143 - 0.22 * step + 0.049 * breath - 0.361 * cast - 0.052 * settle),
    )
    key(
        "Staff",
        Q(
            D,
            0.063 * breath
            - 0.426 * gather
            + 0.284 * cast
            + 0.168 * hit
            - 0.333 * exchange,
        ),
    )
    key(
        "Seal",
        Q(
            D,
            0.067 * cos(p)
            + 0.43 * gleam
            + 0.141 * cast
            - 0.217 * hit
            + 0.522 * exchange,
        ),
    )
    key(
        "Heat",
        Q(
            D,
            0.047 * breath
            - 0.811 * gleam
            + 0.223 * cast
            + 0.471 * hit
            - 0.217 * exchange,
        ),
    )
    pulse = rig.pose.bones["Heat"]
    pulse.scale = (1 + 0.073 * breath + 0.134 * gleam + 0.122 * exchange,) * 3
    pulse.keyframe_insert("scale", frame=round(t * counts[name]))
    for j in range(4):
        key(
            f"Finger{j}",
            Q(
                Y,
                0.081 * sin(p + 0.431 * j)
                + 0.331 * gather
                - 0.468 * focus
                - 0.523 * cast
                + 0.481 * hit
                - 0.394 * exchange
                + 0.184 * settle,
            ),
        )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
