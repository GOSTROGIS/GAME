"""Wax-Seal Archer • March deserters. Blender 4.3 -- model.glb."""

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
    "Wax-Seal Archer", bpy.data.armatures.new("Ordered Volley")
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
rng = random.Random(84213)
rand = rng.uniform
root = V((0, 0, 1.191))
chest = V((0, 0, 1.354))
head = V((0, -0.043, 2.148))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.121, 0, 1.214))
    knee = V((s * 0.251, -0.103 + s * 0.121, 0.68))
    ankle = V((s * 0.372, 0.013 + s * 0.239, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.219, 0, 1.914))
    elbow = V((s * 0.352, -0.045, 1.534))
    wrist = V((s * 0.427, -0.267, 1.236))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Flag.{s}",
        chest + V((0.237 + 0.151 * s, 0.172, 1.077)),
        chest + V((0.328 + 0.161 * s, 0.21, 0.694)),
        "Chest",
    )
    joint(f"Flap.{s}", chest + s * 0.136 * X, chest + s * 0.164 * X - 0.439 * Z, "Root")
rail = arms[-1][2] + 0.087 * F
bail = arms[1][2] + 0.087 * F
joint("Crescent", rail, rail + 0.299 * Z, "Hand.-1")
joint("Decrees", bail, bail + 0.181 * Z, "Hand.1")
shield = V((0.571, 0.293, 1.36))
joint("Kite", shield, shield - 0.669 * Z, "Root")
joint(
    "Fray", chest + V((0.116, 0.169, 1.131)), chest + V((0.226, 0.169, 0.726)), "Chest"
)
emblems = []
for j in range(3):
    c = V((0, -0.222 + 0.021 * j, 1.793 - 0.233 * j))
    emblems.append(c)
    joint(f"Seal.{j}", c, c + 0.061 * Z, "Root")
    joint(f"Order.{j}", bail, bail - 0.306 * X, "Decrees")

mesh.sculpt()
panel = mesh.front = paint(
    "Deserter iron",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/march-deserters/wax-seal-archer-v5.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.512
shader.inputs["Specular IOR Level"].default_value = 0.277


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


iron = finish("Patinated iron", (0.061, 0.055, 0.049), 0.827, 0.433)
black = finish("Burnished edges", (0.023, 0.014, 0.012), 0.716, 0.361)
silver = finish("Worn steel", (0.232, 0.209, 0.192), 0.871, 0.36)
leather = finish("Straps", (0.069, 0.029, 0.014), 0.051, 0.662)
brass = finish("Weathered brass", (0.291, 0.146, 0.062), 0.761, 0.421)
gilt = finish("Copper bright", (0.488, 0.261, 0.127), 0.796, 0.291)
bone = finish("Hollow bone", (0.553, 0.409, 0.277), rough=0.824)
dark = finish("Socket", (0.009, 0.005, 0.004), 0.13, 0.425)
wax = finish("Red wax", (0.384, 0.028, 0.013), 0.216, 0.419)
red = finish("Stamp", (0.126, 0.018, 0.009), 0.181, 0.469)
fire = finish("Vermilion", (0.72, 0.098, 0.031), 0.304, 0.362, 0.469)
paper = finish("Orders", (0.492, 0.394, 0.283), rough=0.881)
silk = finish("Faded linen", (0.249, 0.192, 0.131), rough=0.889)


def uv(x, y):
    return (x / 567, 1 - y / 850)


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


H = group("Head")
torso = group("Chest")
waist = group("Root")


# Scalloped blind seal stamped with a broken mile post. The seal remains
# legible from both sides as the three charges leave the breastplate.
def stamp(c, r, along, up, w):
    out = along.cross(up).normalized()
    oval(c, 0.991 * r * along, 0.991 * r * up, 0.283 * r * out, red, w, 19, 9)

    def rim(t):
        a = t * tau
        return (
            c
            + r
            * (0.927 + 0.062 * sin(9 * a) + 0.021 * cos(16 * a))
            * (sin(a) * along + cos(a) * up)
            + 0.107 * r * out
        )

    tube(rim, r * 0.122, w, wax, 42, 6)
    oval(
        c + 0.218 * r * out, 0.814 * r * along, 0.819 * r * up, 0.107 * r * out, wax, w
    )
    ring(c + 0.317 * r * out, 0.741 * r * along, 0.741 * r * up, 0.041 * r, w, fire)
    for j in [-1, 1]:
        p = c + (0.109 * j * along + 0.347 * out) * r
        arc(
            [p + 0.491 * j * r * up, p - 0.026 * j * r * up, p - 0.193 * j * r * along],
            0.081 * r,
            w,
            red,
        )
        arc(
            [p + 0.428 * j * r * up, p + 0.304 * j * r * up - 0.377 * j * r * along],
            0.059 * r,
            w,
            fire,
        )


# Crown and tapered ventral mask fitted around two sealed orbits.
def helmet(t, v):
    a = tau * v
    x, y, z = profile(
        [
            (0.022, 0.041, -0.147),
            (0.081, 0.094, -0.112),
            (0.093, 0.109, -0.068),
            (0.094, 0.117, -0.033),
            (0.101, 0.115, 0.008),
            (0.103, 0.123, 0.047),
            (0.091, 0.107, 0.089),
            (0.064, 0.078, 0.122),
            (0.013, 0.019, 0.133),
        ],
        t,
    )
    return head + V(
        (x * sin(a), -y * cos(a) - 0.034 * max(0, cos(a)) ** 8 * (1 - t) ** 2, z)
    )


grid(
    41,
    73,
    lambda t, v: (helmet(t, v), H, uv(281 + 21 * sin(tau * v), 181 - 67 * t)),
    panel,
)
for s in sides:
    for k in range(3):
        a = s * (0.067 + 0.137 * k)
        tube(
            lambda t: helmet(t, a + 0.021 * s * sin(t * pi)),
            0.004 if k == 0 else 0.0024,
            H,
            brass if k == 0 else silver,
            29,
        )
        for i in range(7):
            bead(
                helmet(0.093 + 0.128 * i, a + 0.018 * s * sin(i * 0.467)),
                0.0047,
                H,
                brass,
            )
    c = head + V((0.045 * s, -0.119, 0.007))
    oval(c, 0.057 * X, 0.019 * Y, 0.049 * Z, black, H, 21, 16)
    stamp(c + 0.019 * F, 0.039, X + 0.179 * s * Y, Z, H)
    for k in range(2):
        arc(
            [
                c + 0.034 * F - 0.023 * Z + s * (0.011 + 0.007 * k) * X,
                c + 0.021 * F - 0.047 * Z + 0.007 * s * X,
                c - 0.005 * F - 0.072 * Z + 0.015 * s * X,
            ],
            lambda t: 0.005 * (1 - t) ** 0.49,
            H,
            wax,
            13,
        )
    # Cheek braces and tiny slit vents under the blindfold.
    arc(
        [
            c + 0.043 * s * X,
            c + 0.051 * s * X + 0.076 * Y - 0.051 * Z,
            head + 0.058 * s * X + 0.107 * F - 0.113 * Z,
        ],
        0.006,
        H,
        gilt,
        17,
    )
    for i in range(4):
        v = s * (0.016 + 0.014 * i)
        tube(lambda t: helmet(0.092 + 0.171 * t, v) + 0.006 * F, 0.0034, H, dark, 16)
    p = head + 0.102 * s * X - 0.013 * Z
    ring(p, 0.029 * Y, 0.041 * Z, 0.006, H, brass)
    bead(p, 0.019, H, iron)
    tube(
        lambda t: helmet(0.664 - 0.216 * t, s * (0.013 + 0.194 * t)),
        0.0068,
        H,
        iron,
        21,
    )
tube(lambda t: helmet(t, 0.5), 0.006, H, leather, 32)
for i in [0.079, 0.389, 0.691, 0.878]:
    tube(lambda v: helmet(i, v), 0.0038, H, brass if i < 0.65 else silver, 71)
oval(head + 0.118 * F - 0.041 * Z, 0.021 * X, 0.023 * Y, 0.059 * Z, brass, H)
for i in range(3):
    bead(head + 0.141 * F + (0.013 - 0.041 * i) * Z, 0.005, H, gilt)
# Ridges of wax have run down the respirator and set on the vents.
for s in sides:
    for j in range(3):
        q = head + V((s * (0.042 + 0.014 * (j - 1)), -0.144, -0.012))
        b = q + V((s * 0.007, 0.026, -0.049 - j * 0.016))
        arc([q, q - 0.031 * Z, b], lambda t: 0.0064 - 0.0043 * t, H, wax, 17, 7)
        bead(b, 0.005, H, red)
    arc(
        [
            head + 0.096 * X * s + 0.008 * Z,
            head + 0.079 * X * s - 0.043 * Y + 0.087 * Z,
            head + 0.046 * X * s - 0.066 * Y + 0.099 * Z,
            head + 0.009 * X * s - 0.081 * Y + 0.074 * Z,
        ],
        0.003,
        H,
        brass,
        23,
    )
bead(head + 0.133 * Z, 0.018, H, iron)


def cuirass(t, v):
    a = v * tau
    x, y, z = profile(
        [
            (0.141, 0.131, 1.121),
            (0.167, 0.131, 1.284),
            (0.155, 0.134, 1.464),
            (0.204, 0.158, 1.629),
            (0.242, 0.176, 1.786),
            (0.208, 0.156, 1.87),
            (0.122, 0.112, 1.961),
            (0.091, 0.089, 1.992),
        ],
        t,
    )
    return V((x * sin(a), -y * cos(a) - 0.021 * max(0, cos(a)) ** 8, z))


def vest(t):
    return mix("Root", "Chest", ease((t - 0.118) / 0.241))


grid(
    38,
    74,
    lambda t, v: (cuirass(t, v), vest(t), uv(289 + 23 * sin(v * tau), 326 - 55 * t)),
    panel,
)
for t in [0.114, 0.143, 0.861, 0.901, 0.949]:
    tube(lambda v: cuirass(t, v), 0.011, vest(t), leather if t < 0.8 else iron, 57, 8)
for s in sides:
    for j in range(4):

        def seam(t):
            return cuirass(t, s * (0.047 + j * 0.081 + 0.036 * sin(4 * t)))

        tube(seam, 0.006 if j != 1 else 0.013, vest, brass if j != 1 else leather, 38)
        for i in range(10):
            t = 0.117 + 0.087 * i
            bead(seam(t), 0.0096, vest(t), gilt if i % 3 == 1 else silver)
    for j in range(3):
        tube(
            lambda t: cuirass(
                0.189 + 0.219 * j + 0.037 * cos(t * pi * 6), s * (0.053 + 0.36 * t)
            ),
            0.006,
            vest(0.189 + 0.219 * j),
            iron,
            25,
        )
    # Tattered skirt cut down to a thorn on either side.
    w = group(f"Flap.{s}")

    def pennant(t, v):
        return V(
            (
                s * (0.013 + 0.149 * (1 - t**0.851) * v + 0.032 * sin(pi * t)),
                0.152 + 0.058 * t + 0.013 * sin(v * 16 + 5 * t),
                1.31 - 0.533 * t - 0.042 * v,
            )
        )

    grid(
        21,
        13,
        lambda t, v: (pennant(t, v), w, uv(393 + 28 * v, 93 + 104 * t)),
        panel,
        True,
    )
    tube(lambda t: pennant(t, 1), 0.004, w, brass, 21)


def fin(x, y, z):
    p = V((x, y, z))
    arc([p - 0.094 * Z, p], 0.012, torso, black)
    tube(lambda t: p + t * 0.131 * Z, lambda t: 0.026 * (1 - t), torso, silver, 9, 5)
    ring(p, 0.026 * X, 0.024 * Y, 0.0037, torso, brass)
    bead(p - 0.016 * Z, 0.024, torso, iron)


# Separate standards on a punched back plate.
for j, x in enumerate([0.086, 0.388]):
    for i in [1.698, 1.83]:
        arc([V((0, 0.141, i)), V((x, 0.274, i))], 0.017, torso, leather)
        ring(V((x, 0.274, i)), 0.028 * X, 0.027 * Y, 0.008, torso, brass)
    arc([V((x, 0.274, 1.526)), V((x, 0.274, 2.47))], 0.013, torso, iron)
    fin(x, 0.274, 2.47)
    for i in range(9):
        ring(V((x, 0.274, 1.558 + 0.107 * i)), 0.016 * X, 0.016 * Y, 0.005, torso, gilt)


def banner(t, v):
    return V(
        (
            0.086 + 0.302 * v,
            0.274 + 0.067 * sin(v * pi) + 0.021 * t * sin(v * 12 + 4 * t),
            2.441 - 0.104 * sin(v * pi) - (0.531 - 0.461 * v) * t,
        )
    )


def penn(t, v):
    return mix("Chest", "Fray", ease(t) * sin(v * pi))


grid(
    32,
    32,
    lambda t, v: (banner(t, v), penn(t, v), uv(345 + 57 * v, 83 + t * (65 - 31 * v))),
    panel,
    True,
)
for t in [0, 0.94, 1]:
    tube(
        lambda v: banner(t, v),
        0.004,
        lambda v: penn(t, v),
        leather if t == 0 else silk,
        37,
    )
for s in sides:
    w = group(f"Flag.{s}")

    def tail(t, v):
        return V(
            (
                0.388 + 0.159 * v * t + 0.241 * t + 0.051 * s * t * t,
                0.274 + 0.046 * sin(t * 9 + v * 3) * t + 0.126 * t - 0.089 * v * t,
                2.411
                - 0.693 * t
                + 0.061 * s * t
                - 0.153 * t * t * v
                + 0.064 * t * cos(12 * v),
            )
        )

    grid(
        36,
        14,
        lambda t, v: (tail(t, v), w, uv(433 + 14 * v + 29 * t, 131 + 71 * t)),
        panel,
        True,
    )
    for i in range(7):
        p = tail(1, i / 7)
        arc(
            [
                p,
                p + 0.026 * X - 0.071 * Z,
                p + rand(0.018, 0.081) * X - rand(0.081, 0.161) * Z,
            ],
            lambda t: 0.0036 * (1 - t),
            w,
            silk,
        )
ring(banner(0.113, 0.531) + 0.057 * F, 0.018 * X, 0.022 * Z, 0.006, torso, brass)
# Deep vaulted kite shield with diamond ribs, shell bosses and a spine.
kite = group("Kite")


def plate(t, v):
    span = 0.173 * (1 - t**1.862) + 0.003
    return shield + V(
        (
            0.107 * t + span * v,
            0.081 * v - 0.116 * (1 - v * v) * (1 - t) - 0.021 * t,
            0.165 - 0.886 * t - 0.127 * abs(v) ** 1.35 * (1 - t),
        )
    )


grid(
    32,
    41,
    lambda t, v: (
        plate(t, 2 * v - 1),
        kite,
        uv(406 + 18 * sin(v * pi) + 25 * t, 443 + 116 * t),
    ),
    panel,
    True,
)
grid(
    32,
    41,
    lambda t, v: (
        plate(t, 2 * v - 1) + 0.044 * Y,
        kite,
        uv(392 + 31 * v + 17 * t, 418 + 156 * t),
    ),
    panel,
)
for s in sides:
    tube(lambda t: plate(t, s) + 0.021 * Y, 0.026, kite, iron, 34, 7)
    tube(lambda t: plate(t, s), 0.008, kite, brass, 31)
    for j in range(9):
        t = j / 9
        bead(plate(t, s) + 0.008 * F, 0.012, kite, gilt)
        if j < 6:
            for v in [-1, 1]:
                tube(
                    lambda q: plate(
                        (j + (0.974 * q if v == 1 else 0.974 * (1 - q))) / 8, q * s
                    )
                    + 0.006 * F,
                    0.0047,
                    kite,
                    brass,
                    19,
                )
tube(lambda t: plate(t, 0), lambda t: 0.023 - 0.014 * t, kite, silver, 35)
tube(lambda t: plate(0, t * 2 - 1) + 0.022 * Y, 0.028, kite, brass, 36)
boss = plate(0.283, 0) + 0.019 * F
oval(boss, 0.123 * X, 0.086 * Y, 0.142 * Z, iron, kite, 22, 17)
ring(boss + 0.061 * F, 0.098 * X, 0.089 * Z, 0.008, kite, silver)
stamp(boss + 0.086 * F, 0.065, X, Z, kite)
for i in range(16):
    bead(
        boss
        + 0.062 * F
        + 0.106 * X * sin(tau * i / 16)
        + 0.099 * Z * cos(tau * i / 16),
        0.011,
        kite,
        brass,
    )
for s in sides:
    p = plate(0.189, s * 0.62) + 0.051 * Y
    arc(
        [p, p + 0.087 * Y - 0.097 * Z, p + 0.082 * Y - 0.218 * Z, p - 0.279 * Z],
        0.013,
        kite,
        leather,
    )
for j, c in enumerate(emblems):
    oval(c + 0.043 * Y, 0.051 * X, 0.049 * Y, 0.057 * Z, iron, torso)
    ring(c + 0.009 * Y, 0.049 * X, 0.051 * Z, 0.005, torso, brass)
    for i in range(9):
        a = tau * i / 9
        bead(c + 0.009 * Y + 0.052 * (cos(a) * X + sin(a) * Z), 0.0045, torso, gilt)


# The plate narrows to the long tattered point of the illustrated surcoat.
def point(t, v):
    return V(
        (
            v * 0.159 * (1 - t) ** 1.17 + 0.023 * sin(pi * t),
            -0.136 - 0.033 * sin(pi * t) - 0.043 * (1 - abs(v)),
            1.224 - 0.697 * t + 0.061 * (1 - t) * abs(v),
        )
    )


def drop(t):
    return mix("Root", "Hem", ease(t * 1.63))


grid(
    27,
    24,
    lambda t, v: (
        point(t, v * 2 - 1),
        drop(t),
        uv(294 + 16 * sin(tau * v), 379 - 24 * t),
    ),
    panel,
    True,
)
for i in [-1, 0, 1]:
    tube(
        lambda t: point(t, i),
        0.005 if i else 0.011,
        drop,
        iron if i == 0 else brass,
        27,
    )
    for j in range(7):
        t = 0.124 * j + 0.053
        bead(point(t, i), 0.0069, drop(t), brass)
for s in sides:
    # Articulated braided suspension from the back frame to the top rim.
    begin = V((0.271 + 0.112 * s, 0.279, 1.729 + 0.044 * s))
    end = plate(0.035, 0.769 * s) + 0.011 * Y
    arc([begin, begin + 0.119 * X], 0.011, torso, brass)

    def chain(t):
        return begin.lerp(end, t) - 0.061 * sin(pi * t) * Z

    def hold(t):
        return mix("Chest", "Kite", t)

    tube(chain, 0.011, hold, leather, 37, 9)
    tube(lambda t: chain(t) + 0.009 * Y, 0.0031, hold, gilt, 37, 5)
    for i in range(8):
        ring(chain(i / 8), 0.015 * X, 0.012 * Z, 0.0033, hold(i / 8), brass, 14, 5)
    ring(end, 0.031 * X, 0.041 * Z, 0.007, kite, brass)
# Back shape, clasped over the spine.
for j in range(13):
    c = cuirass(0.127 + j * 0.054, 0.5)
    oval(c, 0.033 * X, 0.023 * Y, 0.026 * Z, brass, vest(0.127 + j * 0.054))
    bead(c + 0.026 * Y, 0.012, vest(0.127 + j * 0.054), iron)


def limb(a, b, w, r):
    axis = (b - a).normalized()
    right = axis.cross(Y).normalized()
    across = axis.cross(right)

    def center(t):
        return a.lerp(b, t)

    tube(center, lambda t: r * (0.459 + 0.411 * abs(t - 0.5) ** 1.37), w, bone, 21, 8)
    for i in range(6):
        q = tau * i / 6
        tube(
            lambda t: center(t)
            + (0.483 * r + 0.013 * sin(t * 4) ** 2)
            * (right * cos(q) + across * sin(q)),
            0.0016,
            w,
            silk,
            13,
            4,
        )
    for lo, hi in [(0.032, 0.281), (0.781, 0.981)]:

        def sleeve(t, v):
            angle = tau * v
            return center(lo + t * (hi - lo)) + r * (
                1 + 0.074 * sin(t * pi) + 0.047 * cos(8 * angle)
            ) * (right * sin(angle) + across * cos(angle))

        grid(
            8,
            24,
            lambda t, v: (sleeve(t, v), w, uv(349 + 13 * cos(v * tau), 499 + 21 * t)),
            panel,
            True,
        )
        for t in [0, 0.094, 0.848, 1]:
            tube(
                lambda v: sleeve(t, v), 0.006, w, brass if t in [0, 1] else leather, 28
            )
        for i in range(8):
            tube(lambda t: sleeve(t, i / 8), 0.004, w, iron, 7)
            bead(sleeve(0.187, i / 8), 0.007, w, gilt)
    for p in [a, b]:
        bead(p, r * 0.906, w, iron)
        ring(p, r * 0.943 * across, r * 0.938 * axis, 0.006, w, brass)
        bead(p + r * 0.872 * right, r * 0.317, w, silver)


for s in sides:
    a, k, h = legs[s]
    limb(a, k, group(f"Thigh.{s}"), 0.078)
    limb(k, h, group(f"Shin.{s}"), 0.066)
    shoe = group(f"Foot.{s}")
    oval(h + 0.068 * F - 0.046 * Z, 0.081 * X, 0.162 * Y, 0.059 * Z, iron, shoe, 24, 13)
    oval(
        h + 0.066 * F - 0.102 * Z,
        0.089 * X,
        0.173 * Y,
        0.0089 * Z,
        leather,
        shoe,
        23,
        9,
    )
    for i in range(5):
        c = h + 0.041 * i * F - (0.008 + 0.009 * i) * Z
        textile(
            c,
            0.083 * (1 - 0.031 * i) * X,
            0.059 * Y,
            0.061 * Z,
            shoe,
            (174, 796),
            18,
            9,
        )
        ring(c, 0.083 * (1 - 0.031 * i) * X, 0.061 * Z, 0.004, shoe, brass)
    a, k, h = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    limb(a, k, upper, 0.063)
    limb(k, h, lower, 0.059)
    c = a + 0.018 * s * X
    textile(c, 0.137 * X, 0.139 * Y, 0.127 * Z, upper, (352, 207), 27, 16)
    for j in range(3):
        t = j * 0.024
        ring(
            c - t * Z, 0.137 * X, 0.139 * Y, 0.007, upper, brass if j == 0 else iron, 33
        )
    for j in range(9):
        a1 = tau * j / 9
        tube(
            lambda t: c
            + 0.139 * sin(t * pi * 0.656) * (X * cos(a1) + Y * sin(a1))
            + 0.132 * Z * cos(t * pi * 0.656),
            0.004,
            upper,
            silver,
            21,
        )
        bead(c + 0.137 * (X * cos(a1) + Y * sin(a1)), 0.009, upper, brass)

    w = group(f"Hand.{s}")
    oval(h, 0.055 * X, 0.049 * Y, 0.048 * Z, iron, w, 18, 12)
    ring(h - 0.017 * F, 0.058 * X, 0.058 * Z, 0.008, lower, red)
    c = rail if s < 0 else bail
    lateral = Z if s < 0 else (0.943 * X + 0.331 * Z)
    back = -X if s < 0 else (0.944 * Z - 0.33 * X)
    oval(h + 0.046 * F + 0.014 * back, 0.052 * X, 0.069 * Y, 0.052 * Z, iron, w)
    for j in range(4):
        q = c + (j - 1.5) * 0.025 * lateral
        pts = [
            q - 0.036 * F + 0.028 * back,
            q + 0.012 * F + 0.036 * back,
            q + 0.038 * F + 0.017 * back,
            q + 0.032 * F - 0.018 * back,
            q + 0.007 * F - 0.031 * back,
        ]
        arc(pts, lambda t: 0.0145 - 0.004 * t, w, iron, 15, 9)
        oval(pts[2] + 0.009 * F, 0.007 * lateral, 0.003 * F, 0.008 * back, brass, w)
        arc(
            [
                pts[2] - 0.009 * lateral + 0.012 * F,
                pts[2] + 0.009 * lateral + 0.012 * F,
            ],
            0.0009,
            w,
            brass,
        )
    arc(
        [
            c - 0.061 * F + 0.031 * lateral,
            c - 0.039 * F + 0.057 * lateral,
            c + 0.014 * F + 0.053 * lateral + 0.022 * back,
        ],
        0.016,
        w,
        iron,
    )

# A ceremonial crescent, held away from the planes of the floating orders.
crescent = group("Crescent")


def limbCurve(t):
    u = 2 * t - 1
    return rail + V(
        (0.218 * u * u + 0.017 * cos(u * 9) - 0.017, -0.06 * sin(5 * u), 0.658 * u)
    )


tube(limbCurve, lambda t: 0.016 + 0.017 * sin(pi * t) ** 0.85, crescent, iron, 57, 11)
for s in sides:
    tube(
        lambda t: limbCurve(t) + 0.011 * s * X + 0.021 * F * sin(pi * t),
        0.0042,
        crescent,
        gilt,
        47,
        6,
    )
for j in range(21):
    t = j / 21
    tube(
        lambda v: limbCurve(t + 0.012 * v),
        0.021 + 0.018 * sin(t * pi),
        crescent,
        brass if j % 3 == 0 else leather,
        4,
        9,
    )
for t in [0, 1]:
    p = limbCurve(t)
    bead(p, 0.024, crescent, silver)
    ring(p, 0.022 * X, 0.031 * Z, 0.004, crescent, brass)
for v in [-1, 1]:
    tube(
        lambda t: limbCurve(0).lerp(limbCurve(1), t) + 0.002 * v * F,
        0.0017,
        crescent,
        leather,
        11,
        4,
    )
# Three numbered edicts. The red seals on her breast are the three
# particles released by the attack, highest first.
for j in range(3):
    w = group(f"Order.{j}")
    direction = V((-0.977, -0.238, -0.281 - 0.126 * j)).normalized()
    p = bail + 1.072 * direction
    arc([bail, p], 0.008, w, iron, 9, 8)
    tube(
        lambda t: p + direction * (0.104 * t),
        lambda t: 0.023 * (1 - t),
        w,
        silver,
        8,
        5,
    )
    for i in range(3):
        oval(
            bail + (i * 0.033 + 0.114) * direction,
            0.009 * X,
            0.016 * Y,
            0.016 * Z,
            brass,
            w,
        )
    ring(p - 0.071 * direction, 0.017 * Y, 0.021 * Z, 0.004, w, brass)
    q = p - 0.071 * direction - 0.016 * Z

    def paperpoint(t, v):
        return q + V(
            (
                0.079 * (v - 0.5) + 0.016 * t,
                0.012 * sin(t * 4 + v * 5),
                -0.117 * t + 0.006 * v,
            )
        )

    for s in sides:
        grid(8, 5, lambda t, v: (paperpoint(t, v), w, (v, t)), paper, s < 0)
        for i in range(5):
            tube(
                lambda v: paperpoint(0.389 + 0.082 * i, 0.163 + 0.691 * v)
                + 0.001 * s * Y,
                0.001,
                w,
                leather,
                8,
                4,
            )
    stamp(q - 0.021 * Z + 0.009 * F, 0.015, X, Z, w)
    stamp(emblems[j], 0.042, X, Z, group(f"Seal.{j}"))
mesh.finish("Ordered Volley")
counts = dict(Idle=122, Move=46, Attack=104, Hit=32, Victory=112, Yield=94)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 104, b / 104, c / 104, d / 104)

    step = float(name == "Move")
    wind = cue(1, 19, 24, 36)
    raiseup = cue(11, 28, 61, 88)
    echo = [cue(22 + j * 13, 37 + j * 13, 37 + j * 13, 51 + j * 13) for j in range(3)]
    volley = sum(echo)
    recoil = cue(58, 71, 73, 98)
    hit = beat("Hit", 0, 0.173, 0.266, 0.62)
    stagger = beat("Hit", 0.172, 0.391, 0.484, 0.857)
    salute = beat("Victory", 0.071, 0.425, 0.712, 0.964)
    swing = beat("Victory", 0.264, 0.467, 0.563, 0.838)
    nod = beat("Victory", 0.614, 0.739, 0.812, 0.914)
    kneel = beat("Yield", 0.033, 0.771)
    bow = beat("Yield", 0.211, 0.929)
    breath = sin(p)
    glance = beat("Idle", 0.127, 0.384, 0.593, 0.78)
    offset = V(
        (
            0.014 * breath
            + 0.051 * step * sin(p)
            - 0.067 * wind
            + 0.052 * volley
            + 0.077 * hit,
            -0.007 * breath
            + 0.114 * wind
            - 0.102 * volley
            + 0.083 * hit
            - 0.066 * stagger
            - 0.041 * bow,
            -0.044
            - 0.008 * breath
            - 0.059 * step
            - 0.017 * step * cos(2 * p)
            - 0.067 * wind
            - 0.084 * volley
            - 0.031 * raiseup
            - 0.073 * hit
            - 0.048 * stagger
            - 0.167 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        sway = step * max(0, sin(phase))
        to = h + step * 0.195 * cos(phase) * F + 0.135 * sway**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.169 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Flap.{s}",
            Q(
                Y,
                -s
                * (
                    0.094
                    + 0.053 * sin(2 * p + s)
                    + step * (0.114 + 0.077 * cos(phase))
                    + 0.124 * wind
                    + 0.131 * volley
                    + 0.127 * kneel
                ),
            )
            @ Q(
                X,
                -0.139
                + 0.097 * cos(p + s)
                - 0.176 * step
                - 0.221 * volley
                - 0.099 * wind,
            ),
        )
    turn = Q(
        Z,
        -0.123
        + 0.051 * breath
        + 0.144 * step * cos(p)
        - 0.271 * wind
        + 0.251 * raiseup
        + 0.099 * volley
        - 0.413 * hit
        + 0.237 * stagger
        + 0.19 * glance,
    ) @ Q(
        X,
        0.011 * breath
        + 0.101 * step
        - 0.127 * wind
        + 0.118 * volley
        - 0.204 * hit
        + 0.193 * stagger
        + 0.376 * kneel
        - 0.118 * salute,
    )
    key("Chest", turn)
    key(
        "Hem",
        Q(X, -0.079 - 0.178 * step - 0.053 * wind - 0.153 * hit - 0.224 * kneel),
        0.034 * kneel * Z,
    )
    key(
        "Head",
        Q(
            Z,
            0.038
            - 0.086 * breath
            + 0.344 * wind
            - 0.221 * raiseup
            - 0.502 * glance
            + 0.097 * hit
            - 0.169 * nod,
        )
        @ Q(
            X,
            0.061
            + 0.056 * cos(p * 2)
            - 0.187 * wind
            - 0.199 * echo[0]
            + 0.163 * echo[2]
            + 0.181 * recoil
            + 0.219 * stagger
            - 0.214 * salute
            + 0.247 * nod
            + 0.326 * bow,
        )
        @ Q(Y, 0.037 * sin(p) + 0.142 * glance + 0.187 * wind - 0.149 * stagger),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Flag.{s}",
            Q(
                X,
                0.089 * cos(3 * p + s)
                + 0.351 * step
                - 0.267 * volley
                + 0.271 * hit
                + 0.299 * bow,
            )
            @ Q(Y, -s * (0.127 + 0.099 * breath + 0.216 * wind + 0.141 * hit)),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.163
                    - 0.041 * breath
                    - 0.163 * wind
                    + 0.087 * raiseup
                    + 0.189 * volley
                    - 0.112 * hit
                    - 0.174 * salute,
                    -0.053
                    - 0.141 * raiseup
                    - 0.067 * step * cos(p)
                    + 0.084 * wind
                    - 0.254 * volley
                    - 0.073 * salute
                    - 0.14 * bow,
                    0.022
                    + 0.023 * breath
                    + 0.089 * step
                    + 0.134 * wind
                    + 0.349 * raiseup
                    + 0.164 * echo[0]
                    - 0.116 * echo[2]
                    - 0.154 * recoil
                    + 0.063 * hit
                    + 0.451 * salute
                    + 0.146 * swing
                    - 0.176 * bow,
                )
            )
            rotation = (
                Q(
                    Y,
                    -0.573
                    + 0.047 * breath
                    - 0.294 * wind
                    + 0.454 * raiseup
                    + 0.054 * volley
                    + 0.176 * salute,
                )
                @ Q(
                    X,
                    0.111
                    + 0.072 * cos(p)
                    + 0.207 * step
                    + 0.245 * wind
                    - 0.089 * volley
                    + 0.171 * bow,
                )
                @ Q(Z, 0.166 - 0.147 * raiseup + 0.169 * hit)
            )
        else:
            move = V(
                (
                    -0.167
                    + 0.019 * breath
                    + 0.127 * wind
                    + 0.217 * raiseup
                    - 0.121 * volley
                    + 0.126 * hit
                    + 0.028 * salute,
                    -0.354
                    + 0.124 * raiseup
                    + 0.063 * step * cos(p)
                    + 0.087 * wind
                    - 0.129 * raiseup
                    - 0.125 * volley
                    - 0.076 * salute
                    - 0.164 * bow,
                    0.292
                    - 0.074 * raiseup
                    + 0.023 * breath
                    + 0.053 * step
                    + 0.267 * wind
                    + 0.249 * raiseup
                    + 0.127 * echo[0]
                    - 0.186 * echo[2]
                    + 0.121 * hit
                    + 0.349 * salute
                    + 0.238 * swing
                    - 0.116 * bow,
                )
            )
            rotation = Q(
                Z,
                0.093
                + 0.042 * breath
                + 0.043 * step
                + 0.171 * wind
                + 0.871 * raiseup
                + 0.261 * volley
                - 0.097 * hit
                + 0.014 * salute,
            ) @ Q(
                Y,
                0.061 * breath
                + 0.069 * glance
                - 0.077 * wind
                + 0.268 * raiseup
                + 0.121 * echo[0]
                - 0.163 * echo[2]
                + 0.202 * swing,
            )
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.811 + Y * 0.226 - Z * 0.621
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key("Crescent")
    key("Decrees")
    key(
        "Fray",
        Q(Y, 0.236 * breath - 0.272 * wind + 0.141 * volley)
        @ Q(X, 0.289 * step - 0.241 * hit + 0.121 * salute),
    )
    key(
        "Kite",
        Q(
            Z,
            0.131 * breath + 0.191 * step + 0.187 * wind + 0.365 * volley - 0.217 * hit,
        )
        @ Q(
            X,
            0.083 * cos(p)
            + 0.196 * step
            + 0.163 * wind
            - 0.116 * volley
            + 0.331 * kneel,
        )
        @ Q(Y, -0.031 * step - 0.171 * raiseup - 0.307 * salute),
        V(
            (
                0.046 * breath + 0.083 * step + 0.084 * volley + 0.049 * salute,
                0.014 * breath - 0.137 * step * cos(p) - 0.037 * raiseup + 0.083 * hit,
                0.062 * step
                + 0.018 * breath
                + 0.156 * wind
                + 0.086 * raiseup
                + 0.127 * salute,
            )
        ),
    )
    for j, c in enumerate(emblems):
        pulse = echo[j]
        body = chest + turn @ (c - chest)
        destination = V(((j - 1) * 0.375, -2.137, 1.873 - 0.531 * j))
        pos = body.lerp(destination - offset, pulse) + sin(pi * pulse) * V(
            (-0.27 + 0.24 * j, 0, 0.217)
        )
        key(f"Seal.{j}", Q(Y, 6.283 * pulse) @ turn, pos - c)
        key(
            f"Order.{j}",
            Q(
                Y,
                0.017 * sin(2 * p + j)
                + 0.119 * pulse
                + 0.063 * hit
                + 0.087 * salute * (1 - j),
            ),
        )


bake(rig, tuple(counts.values()), pose)
