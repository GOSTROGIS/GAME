"""Salt-Veil Strider • Salt Waste Frontier. Blender 4.3 -- model.glb."""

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
    "Salt-Veil Strider", bpy.data.armatures.new("White Horizon")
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
rng = random.Random(6634)
rand = rng.uniform
root = V((0, 0, 1.083))
chest = V((0, 0, 1.326))
head = V((0, -0.084, 1.991))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + Z * 0.216, "Chest")
joint("Scarf", head - 0.038 * Z, head + Y * 0.181 - 0.192 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    a = V((s * 0.166, 0.039, 1.088))
    k = V((s * 0.241, -0.075 + s * 0.059, 0.593))
    h = V((s * 0.278, s * 0.124, 0.129))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + F * 0.172, "Shin." + str(s))
    a = V((s * 0.264, 0.034, 1.829))
    k = V((s * 0.359, 0.035, 1.397))
    h = V((s * 0.659, -0.196, 1.348))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + X * s * 0.243 + F * 0.095, f"Forearm.{s}")
    joint(
        f"Tip.{s}",
        h + X * s * 0.267 + F * 0.102,
        h + X * s * 0.308 + F * 0.116,
        f"Hand.{s}",
    )
    joint(f"Clasp.{s}", a + F * 0.129, a + F * 0.173 - 0.191 * Z, "Chest")
    joint(f"Salt.{s}", a + Y * 0.049, a + Y * 0.164 - 0.395 * Z, "Chest")
    for j in range(4):
        p = V((s * (0.167 + 0.031 * (3 - j)), 0.037 + 0.089 * j, 1.222))
        joint(f"Train{j}.{s}", p, p + V((s * 0.094, 0.139, -0.563)), "Root")
        joint(
            f"Torn{j}.{s}",
            p + V((s * 0.094, 0.139, -0.563)),
            p + V((s * 0.178, 0.219, -0.937)),
            f"Train{j}.{s}",
        )
joint("Chain", V((0, -0.213, 1.712)), V((0, -0.257, 0.816)), "Chest")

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
silk = mesh.front = finish("Dune linen", (0.266, 0.241, 0.206), 0.193, 0.741)
twilight = finish("Shadow fold", (0.123, 0.107, 0.087), 0.177, 0.686)
chalk = finish("Scoured linen", (0.421, 0.398, 0.337), 0.17, 0.563)
salt = finish("Salt flower", (0.564, 0.526, 0.464), 0.188, 0.391)
fleck = finish("Blue halite", (0.381, 0.394, 0.414), 0.27, 0.377)
bright = finish("Halite edge", (0.687, 0.639, 0.557), 0.193, 0.337)
knife = finish("Fracture", (0.249, 0.234, 0.209), 0.279, 0.471)
bronze = finish("Old gilt", (0.287, 0.154, 0.049), 0.697, 0.387)
wire = finish("Electrum", (0.433, 0.311, 0.146), 0.679, 0.354)
night = finish("Starless", (0.006, 0.012, 0.022), 0.423, 0.371)
ocean = finish("Blind horizon", (0.019, 0.052, 0.094), 0.432, 0.321)
glare = finish("Mirage", (0.166, 0.337, 0.451), 0.614, 0.294, 0.116)
shadow = finish("Underside", (0.029, 0.023, 0.019), 0.094, 0.893)


def muslin(name, c, opacity):
    m = finish(name, c, 0.111, 0.779)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Alpha"].default_value = opacity
    m.surface_render_method = "BLENDED"
    return m


gauze = muslin("Salt gauze", (0.383, 0.341, 0.287), 0.699)
mist = muslin("Salt scud", (0.591, 0.566, 0.514), 0.411)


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


def flat(fn):
    start = len(mesh.faces)
    fn()
    mesh.flat.update(range(start, len(mesh.faces)))


def chip(p, r, w, mat=None, d=Z):
    # Four-sided hoppers with alternating shallow facets.
    axis = (
        d.normalized() + V((rand(-0.41, 0.41), rand(-0.41, 0.41), rand(-0.24, 0.24)))
    ).normalized()
    a = Q(axis, rand(0, pi)) @ axis.orthogonal().normalized()
    b = axis.cross(a)
    if mat is None:
        mat = rng.choice([salt, knife, bright, chalk, fleck])
    flat(
        lambda: oval(p, r * a, r * 0.76 * b, axis * r * rand(0.87, 1.53), mat, w, 4, 2)
    )


def drift(fn, w, count, size=0.012):
    for j in range(count):
        t, v = rand(0.012, 0.989), rand(0.009, 0.991)
        p = fn(t, v)
        if j % 4 == 0:
            v = rand(0.96, 0.998) if j % 8 else rand(0.002, 0.039)
        chip(fn(t, v), rand(0.003, size), w(t) if callable(w) else w)


def crust(fn, w, n=61, r=0.011):
    tube(fn, r * 0.497, w, chalk, n, 6)
    for i in range(n):
        t = (i + 0.49) / n
        chip(fn(t), r * rand(0.47, 1.31), w(t) if callable(w) else w)


# A single faceted blue stone takes the place of the pilgrim's face.
h = group("Head")
oval(head + Z * 0.093, 0.128 * X, 0.141 * Y, 0.197 * Z, shadow, h, 33, 21)
p = head + V((0, -0.134, 0.103))
flat(lambda: oval(p, 0.076 * X, 0.064 * Y, 0.131 * Z, ocean, h, 11, 9))
for j in range(16):
    a = tau * j / 16
    q = p + X * 0.081 * sin(a) + Z * 0.139 * cos(a)
    bead(q + F * 0.012, 0.007, h, wire)
    if j % 4 == 0:
        ring(q + Z * 0.008, 0.014 * X, 0.018 * Z, 0.004, h, bronze, 14)
for r in [1, 1.097]:
    ring(p + F * 0.011, X * 0.084 * r, Z * 0.141 * r, 0.005, h, bronze, 36)
# Small discontinuous facets across the upper quadrant catch the light.
for x, z in [
    (-0.014, 0.076),
    (-0.023, 0.052),
    (0.002, 0.059),
    (-0.033, 0.031),
    (-0.006, 0.091),
    (0.024, 0.081),
]:
    q = p + V((x, -0.062 * sqrt(1 - (x / 0.076) ** 2 - (z / 0.131) ** 2), z))
    flat(
        lambda: oval(
            q,
            X * rand(0.005, 0.012),
            Y * 0.002,
            Z * rand(0.008, 0.024),
            glare if z > 0.07 else ocean,
            h,
            4,
            2,
        )
    )


def hood(t, v):
    a = v * tau
    r = 0.11 + 0.039 * sin(t * 2.903) + 0.006 * cos(13 * a + t * 5)
    return head + V(
        (
            r * sin(a) * (1 - 0.877 * t**11),
            0.027 - 1.067 * r * cos(a) * (1 - 0.814 * t**9),
            -0.176
            + 0.47 * t
            - 0.046 * cos(a) * (1 - t) ** 2
            + 0.013 * sin(7 * a) * t * (1 - t),
        )
    )


def opening(t, v):
    a = (v - 0.5) * 4.412
    p = hood(t, 0.5 + a / tau)
    return p + V(
        (
            0,
            -0.035 - 0.013 * sin(a * 17) * sin(t * pi),
            0.023 * sin(t * 8) * (1 - abs(v - 0.5) * 2),
        )
    )


grid(39, 74, lambda t, v: (opening(t, v), h, (t, v)), silk)
drift(opening, h, 114, 0.014)
for i in range(13):
    tube(lambda t: opening(t, (i + 0.524) / 13), 0.003, h, twilight, 26)
for s in sides:

    def fold(t, v):
        q = opening(t, 0 if s > 0 else 1)
        r = head + V(
            (
                s * (0.097 + 0.014 * sin(12 * t) - 0.084 * t**9),
                -0.144 - 0.012 * sin(t * 7),
                -0.114 + 0.406 * t,
            )
        )
        return q.lerp(r, v) + V(
            (s * 0.012 * sin(8 * v), -0.027 * sin(v * pi), 0.007 * cos(t * 9 + v * 3))
        )

    grid(21, 13, lambda t, v: (fold(t, v), h, (t, v)), chalk if s < 0 else silk, s > 0)
    crust(lambda t: fold(t, 0.989), h, 32, 0.009)
    drift(fold, h, 36)
for j in range(4):
    w = group("Scarf") if j < 3 else h

    def scarf(t, v):
        a = tau * v
        r = 0.233 - 0.024 * j + 0.016 * sin(t * 4.1) + 0.008 * sin(a * 13 - j)
        return V(
            (
                r * sin(a),
                -0.051 - r * 0.904 * cos(a),
                1.886
                + 0.048 * j
                + 0.057 * t
                - 0.103 * cos(a)
                + 0.034 * sin(a + 0.83 * j)
                + 0.006 * sin(a * 21),
            )
        )

    grid(
        11,
        74,
        lambda t, v: (scarf(t, v), w, (t, v)),
        [twilight, silk, twilight, chalk][j],
    )
    tube(lambda v: scarf(0.929, v), 0.008, w, chalk if j % 2 == 0 else silk, 61)
    drift(scarf, w, 36)
crust(lambda v: scarf(0.046, v), w, 48, 0.009)
oval(head + Z * 0.256 + F * 0.071, X * 0.065, Y * 0.092, Z * 0.039, silk, h, 16, 9)
for j in range(21):
    a = rand(0, pi * 2)
    chip(
        head + Z * 0.282 + F * 0.067 + X * 0.049 * sin(a) + Y * 0.069 * cos(a),
        rand(0.007, 0.021),
        h,
    )

# Hollow rib panel laced in nine chevrons. The crystals grow from the cords.
waist = group("Root")
torso = group("Chest")


def shell(t, v):
    a = (v - 0.5) * 5.137 + pi
    r = 0.214 + 0.051 * sin(pi * t * 2.67) + 0.021 * cos(a * 13 + t * 5)
    return V((r * sin(a), 0.021 - r * 0.824 * cos(a), 0.957 + 0.909 * t))


grid(
    34,
    62,
    lambda t, v: (shell(t, v), mix("Root", "Chest", ease((t - 0.194) * 2.31)), (v, t)),
    shadow,
)
for j in range(9):
    w = group("Chain")
    z = 0.864 + j * 0.104
    width = 0.134 + 0.017 * sin(1.17 * j)

    def ties(t):
        d = 2 * t - 1
        return V(
            (d * width, -0.194 - 0.029 * sin(t * pi * 1.01), z + 0.101 * abs(d) ** 1.39)
        )

    tube(ties, 0.009, w, twilight, 22)
    crust(ties, w, 17, 0.0094)
    chip(ties(0.5), 0.022, w, salt)
    if j > 0:
        arc([ties(0.5), ties(0.5) - 0.11 * Z], 0.004, w, bronze, 9)
for s in sides:
    a, k, h = legs[s]

    def wleg(t):
        return mix(f"Thigh.{s}", f"Shin.{s}", ease((t - 0.339) * 3.2))

    def boot(t, v):
        r = mesh.smooth(
            [0.092, 0.086, 0.077, 0.063, 0.049, 0.054, 0.041, 0.047, 0.061], t * 8
        )
        r *= 1 + 0.067 * sin(t * 21 + v * 19)
        return path([a, k, h], t) + r * (X * sin(v * tau) - Y * cos(v * tau))

    grid(27, 31, lambda t, v: (boot(t, v), wleg(t), (t, v)), twilight)
    for j in range(8):
        tube(lambda t: boot(t, (j + 0.431 * t) / 8), 0.006, wleg, silk, 27)
    drift(boot, wleg, 46)
    for t in [0.423, 0.542, 0.893]:
        crust(lambda v: boot(t - 0.052 * cos(v * tau), v), wleg(t), 16, 0.014)
    chip(k + F * 0.057, 0.049, wleg(0.5), chalk)
    shoe = group(f"Foot.{s}")
    oval(h + Z * 0.008, 0.062 * X, 0.067 * Y, 0.077 * Z, twilight, shoe, 21, 16)
    for t in [-0.009, 0.024]:
        crust(
            lambda v: h + t * Z + 0.061 * (X * cos(v * tau) + Y * sin(v * tau)),
            shoe,
            21,
            0.013,
        )

    def sole(t, v):
        d = tau * v
        q = 1 - 0.651 * t**2.3
        return h + V(
            (
                s * 0.026 * (1 - t) + 0.067 * q * sin(d),
                -0.064 * (1 - t) - 0.143 * q * cos(d),
                -0.1286 + t * (0.181 - 0.118 * max(0, cos(d)) * (1 - t * 0.334)),
            )
        )

    grid(16, 36, lambda t, v: (sole(t, v), shoe, (t, v)), silk)
    oval(
        h + X * 0.029 * s - 0.064 * Y - 0.122 * Z,
        0.064 * X,
        0.14 * Y,
        0.0066 * Z,
        twilight,
        shoe,
        23,
        7,
    )
    for j in range(5):
        p = h + V(((j - 1.324) * s * 0.024, -0.198 + 0.011 * j, -0.099))
        flat(
            lambda: oval(
                p, X * 0.021, Y * 0.041, Z * 0.029, salt if j % 2 else chalk, shoe, 7, 5
            )
        )
    for t in [0.251, 0.429, 0.644, 0.813]:
        tube(lambda v: sole(t, v), 0.005, shoe, chalk, 28)
    drift(lambda t, v: sole(0.278 + 0.71 * t, v), shoe, 26)
    # Tournament knot and waist rings riding the loose tails.
    for j in range(4):
        upper, lower = f"Train{j}.{s}", f"Torn{j}.{s}"

        def wt(t):
            return mix(upper, lower, ease((t - 0.346) * 2.773))

        for layer in range(2):

            def train(t, v):
                d = j + 0.45 * layer + v * 1.284
                a = 0.431 + d * 0.626 - 0.055 * t
                k = (
                    0.18
                    + 0.047 * j
                    + 0.351 * t**1.216
                    - 0.013 * j * t
                    + 0.014 * sin(39 * v + 3 * j + 7 * t)
                    + 0.032 * layer
                )
                m = 1 - 0.938 * t**3.39
                c = 0.431 + (j + 0.45 * layer + 0.701) * 0.626 - 0.055 * t
                a = c + (a - c) * m
                z = (
                    1.285
                    - t * (0.858 + 0.048 * j + 0.091 * layer)
                    + 0.051 * sin(12 * v + 4.2 * j) * t**2
                    + 0.015 * sin(47 * v) * t
                )
                return V(
                    (
                        s * k * sin(a) + s * 0.047 * t**3,
                        0.049 - 0.836 * k * cos(a) + 0.239 * t * t,
                        z,
                    )
                )

            grid(
                19,
                29,
                lambda t, v: (train(t, v), wt(t), (v, t)),
                (
                    [silk, twilight, shadow, silk][j]
                    if not layer
                    else [gauze, mist][j % 2]
                ),
                s > 0,
            )
            tube(lambda t: train(t, 0.007), 0.004, wt, chalk if not layer else silk, 23)
            for v in [0.143, 0.547, 0.932]:
                tube(
                    lambda t: train(t, v),
                    lambda t: 0.0039 * (1 - 0.813 * t),
                    wt,
                    twilight,
                    24,
                )
            drift(train, wt, 21, 0.015)
        if j < 2:
            q = train(0.069, 0.159) + F * 0.031
            ring(q, 0.037 * X, 0.041 * Z, 0.007, group(upper), bronze, 24)
            for i in range(6):
                ring(
                    q - 0.061 * Z - 0.036 * i * Z,
                    0.012 * (X if i % 2 else Y),
                    Z * 0.022,
                    0.004,
                    group(upper),
                    wire,
                    12,
                )

# Mantle scales radiate from the wrapped scarf down to the two edges.
for s in sides:
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    tip = f"Tip.{s}"

    def wt(t):
        if t < 0.629:
            return mix(upper, lower, ease((t - 0.237) * 3.153))
        if t < 0.879:
            return mix(lower, f"Hand.{s}", ease((t - 0.631) * 4.146))
        return mix(f"Hand.{s}", tip, ease((t - 0.88) / 0.12))

    def span(t, v):
        q = path([a, k, h, h + X * s * 0.281 + F * 0.108], t)
        d = (v - 0.5) * 2
        m = 1 - t**2.413
        return q + V(
            (
                s * (0.104 * d + 0.011 * cos(v * 29)) * m * (1 - t) ** 2,
                0.157 * d * m + 0.025 * m * sin(v * 8.714 + t * 4.9),
                (0.024 * sin(v * 18.47 + t * 7.81) + 0.017 * d - 0.061 * d * t) * m,
            )
        )

    for j in range(3):

        def edge(t, v):
            return span(t, v) + V(
                (s * 0.037 * j * (1 - t), 0.053 * j * (1 - t), -0.021 * j * (1 - t))
            )

        grid(
            29,
            24,
            lambda t, v: (edge(t, v), wt(t), (t, v)),
            [silk, twilight, gauze][j],
            s < 0,
        )
        for v in [0.017, 0.479, 0.912]:
            tube(
                lambda t: edge(t, v),
                lambda t: 0.006 - 0.004 * t,
                wt,
                chalk if not j else silk,
                34,
            )
        drift(edge, wt, 71, 0.016)
    crust(lambda t: span(t, 0.023), wt, 56, 0.013)
    p = h + X * s * 0.272 + F * 0.097
    flat(lambda: oval(p, X * 0.036, Y * 0.014, Z * 0.008, bright, group(tip), 7, 4))
    # Narrow outer strips crossing the lower back are split and weighted separately.
    for j in range(6):

        def shawl(t, v):
            d = (j + v * 1.353) * 0.413 + 0.533
            r = 0.166 + 0.201 * sin(t * 1.677) + 0.177 * t + 0.012 * sin(31 * v + t * 9)
            d += 0.293 * t + 0.059 * sin(pi * t)
            return V(
                (
                    s * r * sin(d) + s * 0.051 * (v - 0.5) * (1 - t),
                    0.052 - r * 0.814 * cos(d) + 0.282 * t * t,
                    1.919
                    - 0.128 * v * t
                    - 0.041 * cos(d)
                    - t * (0.783 + j * 0.069)
                    + 0.048 * sin(v * 15 + j) * t**2,
                )
            )

        def wrap(t):
            return mix("Chest", f"Salt.{s}", ease((t - 0.073) * 2.41))

        grid(
            21,
            18,
            lambda t, v: (shawl(t, v), wrap(t), (t, v)),
            [silk, gauze, twilight, mist, silk, gauze][j],
            s > 0,
        )
        tube(lambda t: shawl(t, 0.021), 0.004, wrap, chalk, 29)
        drift(shawl, wrap, 21)
    w = group(upper)

    def shellcap(t, v):
        d = v * tau
        r = 0.014 + 0.138 * sin(1.78 * t)
        return a + V(
            (
                s * r * sin(d) + s * t * 0.047,
                -1.143 * r * cos(d),
                0.071 - 0.169 * t + 0.021 * cos(3 * d) * t,
            )
        )

    grid(15, 39, lambda t, v: (shellcap(t, v), w, (t, v)), silk, s > 0)
    drift(shellcap, w, 78, 0.021)
    for t in [0.641, 0.921]:
        crust(lambda v: shellcap(t, v), w, 28, 0.014)
    for j in range(8):
        a1 = tau * j / 8
        q = shellcap(0.647, j / 8)
        d = V((s * 0.528 * sin(a1), -0.529 * cos(a1), 1.018)).normalized()
        flat(
            lambda: oval(
                q + d * 0.046,
                0.026 * X,
                0.029 * Y,
                0.084 * d,
                salt if j % 2 else fleck,
                w,
                5,
                3,
            )
        )
    w = group(f"Clasp.{s}")
    p = a + F * 0.151 - 0.036 * Z
    for j in range(2):
        ring(
            p,
            X * (0.039 - 0.01 * j),
            Z * (0.043 - 0.01 * j),
            0.005,
            w,
            wire if j else bronze,
            22,
        )
    for j in range(8):
        q = p - 0.048 * Z - j * 0.021 * Z + X * s * 0.004 * sin(j)
        ring(q, X * 0.008 if j % 2 else Y * 0.008, Z * 0.013, 0.0028, w, bronze, 12)
    chip(q - 0.022 * Z, 0.017, w, wire)

mesh.finish("White Horizon")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    drift = cue(2, 18, 23, 35)
    gather = cue(10, 31, 35, 49)
    lift = cue(23, 35, 39, 50)
    sweep = cue(35, 50, 50, 74)
    settle = cue(51, 64, 74, 94)
    hit = beat("Hit", 0.023, 0.219, 0.263, 0.883)
    regain = beat("Hit", 0.24, 0.43, 0.58, 1)
    sunrise = beat("Victory", 0.038, 0.347, 0.698, 0.991)
    glare = beat("Victory", 0.22, 0.474, 0.613, 0.879)
    kneel = beat("Yield", 0.015, 0.947)
    bow = beat("Yield", 0.324, 0.968)
    step = float(name == "Move")
    breath = sin(p)
    offset = V(
        (
            0.021 * breath
            + 0.051 * step * cos(p)
            - 0.063 * drift
            + 0.074 * gather
            + 0.094 * hit,
            -0.017 * breath + 0.067 * gather - 0.227 * sweep + 0.085 * hit,
            -0.022
            - 0.014 * breath
            - 0.049 * step
            - 0.019 * step * cos(2 * p)
            - 0.031 * gather
            - 0.103 * sweep
            - 0.084 * hit
            - 0.147 * kneel,
        )
    )
    offset.x *= 1 - sweep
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
    turn = Q(
        Z,
        (
            0.046 * breath
            + 0.081 * step * sin(p)
            + 0.318 * drift
            - 0.331 * gather
            + 0.243 * hit
            - 0.411 * sunrise
        )
        * (1 - sweep),
    ) @ Q(
        X,
        0.024 * sin(p)
        + 0.084 * step
        - 0.114 * gather
        + 0.416 * sweep
        - 0.273 * hit
        + 0.083 * regain
        - 0.126 * glare
        + 0.31 * bow,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.044 * breath
            - 0.274 * drift
            + 0.371 * gather
            + 0.171 * settle
            - 0.193 * hit
            + 0.48 * sunrise,
        )
        @ Q(
            X,
            0.064
            + 0.031 * sin(2 * p)
            + 0.147 * gather
            - 0.318 * sweep
            + 0.191 * settle
            - 0.214 * hit
            + 0.162 * regain
            - 0.239 * glare
            + 0.517 * bow,
        ),
    )
    key(
        "Scarf",
        Q(
            X,
            0.03 * breath
            + 0.11 * step
            - 0.113 * gather
            - 0.245 * sweep
            + 0.124 * settle
            + 0.177 * hit
            - 0.113 * bow,
        )
        @ Q(Z, 0.036 * cos(p) + 0.153 * gather - 0.176 * sweep - 0.174 * hit),
    )
    key(
        "Chain",
        Q(
            X,
            -0.064
            + 0.036 * breath
            - max(0, clearance - 0.111) * 1.59
            - 0.219 * sweep
            + 0.131 * settle
            - 0.071 * hit
            - 0.267 * bow,
        )
        @ Q(Y, 0.037 * cos(p) - 0.116 * gather + 0.163 * hit + 0.17 * glare),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.874 * s
        start = chest + turn @ (a - chest)
        target = h + V(
            (
                s
                * (
                    0.024 * cos(phase)
                    + 0.044 * step
                    - 0.082 * drift
                    - 0.273 * gather
                    + 0.118 * settle
                    + 0.113 * hit
                    + 0.092 * sunrise
                    - 0.206 * glare
                    - 0.184 * bow
                ),
                s * 0.181 * step * cos(p)
                + s * 0.139 * drift
                - 0.243 * gather
                + 0.141 * lift
                - 0.23 * settle
                - 0.191 * hit
                - 0.096 * sunrise
                + 0.167 * glare
                + 0.193 * bow,
                0.037 * sin(phase)
                + 0.057 * step
                + s * 0.139 * drift
                + 0.281 * gather
                + 0.366 * lift
                - 0.134 * settle
                + 0.262 * hit
                + 0.343 * sunrise
                + 0.437 * glare
                - 0.302 * bow,
            )
        )
        target = target.lerp(V((s * 0.568, -1.068, 1.347)) - offset, sweep)
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        target += reach.normalized() * max(
            0, abs((a - k).length - (k - h).length) + 0.007 - reach.length
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.633 + Y * 0.327 - Z * 0.789
        )
        rotation = (
            Q(
                Z,
                -s
                * (
                    0.073 * breath
                    + 0.437 * drift
                    + 0.636 * gather
                    + 0.183 * sweep
                    + 0.154 * settle
                    - 0.361 * hit
                    + 0.18 * sunrise
                )
                * (1 - sweep)
                - s * 0.163 * sweep,
            )
            @ Q(
                Y,
                s
                * (
                    0.041 * cos(phase)
                    - 0.364 * drift
                    - 0.861 * gather
                    - 0.483 * lift
                    + 0.344 * settle
                    - 0.536 * hit
                    - 0.171 * sunrise
                    - 0.684 * glare
                    + 0.716 * bow
                )
                * (1 - sweep),
            )
            @ Q(
                X,
                (
                    0.034 * sin(phase)
                    - 0.131 * step
                    - 0.418 * gather
                    + 0.193 * hit
                    + 0.083 * settle
                    + 0.514 * bow
                )
                * (1 - sweep),
            )
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", bottom.inverted() @ rotation)
        key(
            f"Tip.{s}",
            Q(
                Y,
                s
                * (
                    0.056 * sin(2 * phase)
                    + 0.114 * step
                    - 0.216 * gather
                    + 0.139 * hit
                    - 0.146 * glare
                )
                * (1 - sweep),
            ),
        )
        key(
            f"Salt.{s}",
            Q(
                X,
                0.052
                + 0.043 * breath
                + 0.162 * step
                + 0.13 * gather
                + 0.144 * sweep
                + 0.124 * hit
                - 0.172 * bow,
            )
            @ Q(
                Y,
                -s
                * (
                    0.074 * sin(phase)
                    + 0.168 * gather
                    + 0.166 * sweep
                    + 0.214 * hit
                    + 0.263 * sunrise
                ),
            ),
        )
        key(
            f"Clasp.{s}",
            Q(
                X,
                -0.091
                + 0.041 * sin(phase)
                - 0.219 * step
                + 0.153 * gather
                - 0.267 * sweep
                + 0.234 * settle
                + 0.227 * hit
                - 0.253 * bow,
            )
            @ Q(Y, 0.123 * cos(phase) - 0.217 * gather + 0.222 * sweep + 0.214 * hit),
        )
        for j in range(4):
            lag = cue(29 + 2 * j, 47 + j, 55 + j, 76 + 3 * j)
            swell = (
                0.097
                + 0.04 * sin(phase + j * 0.43)
                + 0.173 * step
                + 0.127 * gather
                + 0.349 * lag
                + 0.156 * hit
                + 0.163 * glare
                + 0.271 * bow
            )
            key(
                f"Train{j}.{s}",
                Q(Y, -s * swell)
                @ Q(
                    X,
                    0.041 * sin(phase + j * 0.55)
                    + 0.141 * step
                    + 0.127 * gather
                    + 0.163 * sweep
                    + 0.163 * hit
                    + 0.136 * bow,
                ),
            )
            key(
                f"Torn{j}.{s}",
                Q(
                    Z,
                    s
                    * (
                        0.132 * sin(phase - 0.441 * j)
                        + 0.217 * step
                        + 0.341 * lag
                        + 0.258 * hit
                    ),
                )
                @ Q(
                    Y,
                    -s
                    * (
                        0.044 * cos(2 * phase - j * 0.45)
                        + 0.317 * lag
                        + 0.157 * step
                        + 0.093 * hit
                        + 0.147 * sunrise
                        + 0.199 * bow
                    ),
                ),
            )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
