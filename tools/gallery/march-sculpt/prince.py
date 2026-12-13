"""Prince of Thirteen Throats • Choir of the Unswallowed. Blender 4.3 -- model.glb."""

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
    "Prince of Thirteen Throats", bpy.data.armatures.new("Charnel Night")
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
rng = random.Random(13013)
rand = rng.uniform
# A narrow arch of lacquered ribs. The seventh pair of votes is missing.
root = V((0, 0, 1.562))
chest = V((0, 0.012, 1.916))
head = V((0, -0.021, 3.454))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.286 * Z, "Chest")
arms = {}
legs = {}
ends = {}
for s in sides:
    a, k, h = (
        V((s * 0.166, 0, 1.576)),
        V((s * 0.204, -0.048, 0.859)),
        V((s * 0.215, 0.042 * s, 0.135)),
    )
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, f"Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.157 * F, f"Shin.{s}")
    a, k, h = (
        V((s * 0.403, 0, 2.643)),
        V((s * 0.529, 0.034, 2.217)),
        V((s * 0.607, -0.162, 1.789)),
    )
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.193 * Z, f"Forearm.{s}")
    for i in range(5):
        c = h + V((s * (i - 2) * 0.033, -0.035, -0.118 if i else -0.064))
        ends[s, i] = c
        joint(f"Digit.{s}.{i}", c, c - 0.135 * Z, f"Hand.{s}")
    for j in range(4):
        c = V((s * 0.173, 0.13 * j, 1.978))
        joint(f"Train.{s}.{j}", c, c - 1.44 * Z, "Root")

# Six voices on each side of the vacant breast. The unpaired sun is borne
# at the sternum. Its rim is gold, the twelve others have silver lips.
necks = []
for s in sides:
    for i, (x, y, z, dx, dz) in enumerate(
        [
            (0.393, -0.25, 3.492, 0.327, 0.169),
            (0.686, -0.171, 3.204, 0.56, 0.223),
            (0.802, -0.252, 2.881, 0.605, 0.147),
            (0.821, -0.162, 2.417, 0.735, -0.032),
            (0.227, -0.527, 2.775, 0.083, 0.078),
            (0.267, -0.562, 2.346, 0.128, -0.113),
        ]
    ):
        base = V((s * (0.16 if i in [0, 4, 5] else 0.263), 0.025, 2.86 - 0.105 * i))
        tip = V((s * x, y, z + 0.031 * s * sin(i * 1.26)))
        aim = (F + X * s * dx + Z * dz).normalized()
        hinge = base.lerp(tip, 0.48) + V((0.056 * s, 0.135, -0.116 if i < 3 else 0.015))
        necks.append((base, hinge, tip, aim))
necks.append((V((0, 0.067, 2.04)), V((0, -0.173, 2.082)), V((0, -0.418, 2.07)), F))
for i, (base, k, c, d) in enumerate(necks):
    joint(f"Neck.{i}", base, k, "Chest")
    joint(f"Vote.{i}", k, c, f"Neck.{i}")
    joint(f"Jaw.{i}", c, c + 0.061 * d, f"Vote.{i}")
mesh.sculpt()
silk = mesh.front = paint(
    "The voting circle",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/charnel-princes/prince-thirteen-throats-v1.png",
)


def enamel(n, rgb, metal, rough):
    m = material(n, rgb)
    m.metallic = metal
    m.roughness = rough
    return m


silver = enamel("Tarnished quicksilver", (0.28, 0.216, 0.19), 0.81, 0.311)
iron = enamel("Marrow black", (0.022, 0.018, 0.021), 0.67, 0.292)
shell = enamel("Blister", (0.048, 0.026, 0.029), 0.419, 0.33)
wing = enamel("Peacock black", (0.031, 0.031, 0.043), 0.762, 0.267)
ash = enamel("Mourning gauze", (0.041, 0.036, 0.04), 0.183, 0.64)
dark = enamel("Night", (0.001, 0.0004, 0.00065), 0, 0.62)
wet = enamel("Vermilion enamel", (0.198, 0.019, 0.011), 0.19, 0.197)
sun = enamel("Sun in eclipse", (0.637, 0.209, 0.044), 0.65, 0.233)
stain = enamel("Carmine glaze", (0.087, 0.008, 0.013), 0.37, 0.19)
ivory = enamel("Porcelain dentition", (0.595, 0.413, 0.267), 0.42, 0.312)


def band(c, a, b, r, w, m, n=24, k=5):
    tube(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def arc(points, r, w, m, n=12, k=7):
    tube(lambda t: path(points, t), r, w, m, n, k)


def thorn(a, d, r, w, m):
    arc([a, a + d * 0.67, a + d + 0.018 * F], lambda t: r * (1 - 0.976 * t), w, m, 8, 6)


def arcW(n1, n2, u):
    return mix(n1, n2, ease((u - 0.345) * 3.22))


seat = group("Root")
torso = group("Chest")
crown = group("Head")
for s in sides:
    a, k, h = legs[s]
    thigh, shin, foot = (group(f"{n}.{s}") for n in ("Thigh", "Shin", "Foot"))
    for b, e, w, r in [(a, k, thigh, 0.116), (k, h, shin, 0.092)]:
        curve = lambda t: b.lerp(e, t) + V((0.027 * s, 0.041, 0)) * sin(t * pi)
        tube(
            curve,
            lambda t: r * (0.88 + 0.238 * sin(t * 5) - 0.265 * t),
            w,
            iron,
            32,
            15,
        )
        for j in range(6):

            def sinew(t):
                q = j * tau / 6 + 0.91 * t
                return curve(t) + (r * (0.91 + 0.21 * sin(t * 5) - 0.24 * t)) * V(
                    (sin(q), cos(q), 0)
                )

            tube(
                sinew,
                lambda t: 0.004 + 0.008 * sin(pi * t),
                w,
                wing if j % 2 else shell,
                22,
                5,
            )
    oval(k, 0.092 * X, 0.103 * Y, 0.105 * Z, shell, shin)
    thorn(k + 0.064 * F, Z * 0.153 + 0.068 * F, 0.051, shin, wing)
    # Weight-bearing heel and four separate hooked toes.
    oval(
        h - 0.057 * Z + 0.046 * F, 0.081 * X, 0.112 * Y, 0.0776 * Z, iron, foot, 18, 12
    )
    oval(h, 0.069 * X, 0.064 * Y, 0.082 * Z, iron, foot)
    for j in range(4):
        side = (j - 1.5) * 0.045 * s * X
        start = h - 0.056 * Z + 0.056 * F + side * 0.56
        toe = h + side + 0.229 * F - 0.095 * Z + 0.023 * F * cos(j - 1.45)
        arc(
            [start, start + 0.042 * F + 0.017 * Z, toe],
            lambda t: 0.031 - 0.014 * t,
            foot,
            shell,
        )
        tip = toe + 0.078 * F - 0.038 * Z + side * 0.35
        arc(
            [toe, toe + 0.033 * F, tip], lambda t: 0.019 * (1 - 0.968 * t), foot, silver
        )
    a, k, h = arms[s]
    arm, fore, hand = (group(f"{n}.{s}") for n in ("Arm", "Forearm", "Hand"))
    for b, e, w in [(a, k, arm), (k, h, fore)]:
        tube(
            lambda t: b.lerp(e, t),
            lambda t: 0.057 + 0.021 * sin(5.1 * t),
            w,
            iron,
            22,
            13,
        )
        for j in range(8):

            def cable(t):
                angle = j * tau / 8 + 0.71 * sin(pi * t)
                return b.lerp(e, t) + (0.056 + 0.022 * sin(5.1 * t)) * (
                    X * cos(angle) + Y * sin(angle)
                )

            tube(
                cable,
                lambda t: 0.008 + 0.007 * sin(pi * t),
                w,
                wing if j % 3 else shell,
                18,
                6,
            )
        for t in [0.076, 0.896, 0.942]:
            band(b.lerp(e, t), 0.069 * X, 0.068 * Y, 0.005, w, silver)
    oval(k, 0.074 * X, 0.082 * Y, 0.078 * Z, iron, fore)
    thorn(k, 0.136 * Y + 0.073 * s * X, 0.031, fore, shell)
    oval(h - 0.065 * Z - 0.021 * Y, 0.078 * X, 0.044 * Y, 0.104 * Z, iron, hand)
    for j in range(5):
        c = ends[s, j]
        w = group(f"Digit.{s}.{j}")
        d = V(((j - 2) * 0.029 * s, -0.08, -0.136 - 0.033 * cos(j - 2)))
        if not j:
            d = V((s * -0.081, -0.084, -0.068))
        arc([h + 0.029 * Y, c + 0.022 * Y, c], 0.011, hand, silver if j == 2 else wing)
        arc([c, c + d * 0.5 + 0.018 * Y, c + d], lambda t: 0.018 - 0.007 * t, w, shell)
        bead(c, 0.0185, w, wing)
        bead(c + 0.55 * d + 0.012 * Y, 0.015, w, iron)
        arc(
            [
                c + d,
                c + d + 0.041 * F - 0.023 * Z,
                c + d + 0.084 * F - 0.021 * Z - 0.012 * X * s,
            ],
            lambda t: 0.012 * (1 - 0.974 * t),
            w,
            silver,
        )

    # Two curved ascending ribs carry the jointed collars and sink into the hips.
    def rib(t):
        return path(
            [
                V((s * 0.119, 0.048, 1.372)),
                V((s * 0.188, 0.02, 1.903)),
                V((s * 0.254, 0, 2.391)),
                V((s * 0.304, 0.043, 2.717)),
                V((s * 0.227, 0.045, 2.99)),
                V((s * 0.084, 0.019, 3.177)),
            ],
            t,
        )

    def core(t):
        return mix("Root", "Chest", ease((t - 0.119) * 2.86))

    tube(rib, lambda t: 0.076 + 0.081 * sin(pi * t), core, iron, 51, 17)
    for j in range(11):

        def vein(t):
            a = tau * j / 11 + t * 2.4
            return rib(t) + (0.071 + 0.085 * sin(pi * t)) * (cos(a) * X + sin(a) * Y)

        tube(
            vein,
            lambda t: 0.015 + 0.004 * sin(19 * t),
            core,
            wing if j % 3 else shell,
            35,
            5,
        )
    for j in range(12):
        t = 0.235 + j * 0.048
        c = rib(t)
        arc(
            [
                c - 0.135 * s * X,
                c + 0.127 * F - 0.073 * s * X + 0.031 * Z,
                c + 0.16 * F + 0.037 * s * X + 0.113 * Z,
                c + 0.131 * s * X + 0.143 * Z,
                c + 0.145 * Y + 0.045 * s * X + 0.11 * Z,
            ],
            lambda u: 0.005 + 0.016 * sin(pi * u),
            core(t),
            silver if not j % 5 else wing,
            20,
            7,
        )
    oval(a, 0.111 * X, 0.128 * Y, 0.123 * Z, iron, arm)
# Short back bridge. Keep a vertical opening beneath the voting ring.
oval(root + 0.13 * Z, 0.245 * X, 0.159 * Y, 0.227 * Z, iron, seat)
for j in range(8):
    c = root + 0.024 * Z * j
    band(
        c,
        (0.253 + 0.008 * sin(j)) * X,
        0.161 * Y,
        0.015,
        seat,
        wing if j % 3 else silver,
    )
# Two ranks of overlapping train panels. Each panel has sculpted folds,
# a torn outer selvage and a different depth profile in side view.
for s in sides:
    for j in range(4):

        def train(t, v):
            a = 0.041 + j * 0.69 + v * 0.96
            r = 0.228 + 0.106 * t + 0.086 * j * t**3 + 0.022 * cos(13 * v + 3 * t + j)
            side = 0.048 + 0.063 * t + 0.271 * t**4 * (1 + 0.061 * j)
            return V(
                (
                    s * (side + r * sin(a)),
                    0.049 - r * cos(a) + (0.056 + 0.045 * j) * t * t,
                    2.171
                    - t
                    * (1.538 + 0.075 * j + 0.176 * sin(pi * v) + 0.069 * cos(v * 4 + j))
                    + 0.052 * sin(9 * v + j) * t**3
                    + 0.187 * t**2 * v,
                )
            )

        def tw(t):
            return mix("Chest", f"Train.{s}.{j}", ease((t - 0.026) * 2.68))

        grid(
            34,
            15,
            lambda t, v: (
                train(t, v),
                tw(t),
                (
                    (317 + 28 * sin(v * 5) + 12 * sin(t * 28)) / 1024,
                    1 - (728 + 563 * t) / 1536,
                ),
            ),
            silk,
            reverse=s == 1,
        )
        for v in (0, 0.111, 0.83, 1):
            tube(
                lambda t: train(t, v),
                lambda t: 0.011 - 0.007 * t,
                tw,
                silver if v == 0 else wing,
                42,
                5,
            )
        for z in range(5):
            p = 0.25 + 0.14 * z
            tube(
                lambda t: train(p + 0.082 * t, 0.88 - 0.72 * t),
                0.004,
                lambda t: tw(p + 0.082 * t),
                shell,
                16,
                4,
            )
# Layered shoulder quills and pennons with a ribbed underside. They climb
# out of the arm, so the full fan follows the prince's vote.
for s in sides:
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    for j in range(8):
        u = j / 7
        c = a.lerp(k, 0.011 + 0.42 * u) + Y * (0.183 * u - 0.118)

        def feather(t, v):
            return c + V(
                (
                    s * (0.036 + 0.175 * t + 0.057 * sin(pi * t) * sin(pi * v)),
                    0.058 * sin(t * pi) * cos(pi * v) + 0.162 * t,
                    0.103 * t - 0.304 * t * t - 0.104 * u * t,
                )
            )

        grid(15, 6, lambda t, v: (feather(t, v), w, (t, v)), shell if j % 2 else wing)
        tube(
            lambda t: feather(t, 0.5),
            lambda t: 0.009 * (1 - 0.93 * t),
            w,
            silver,
            18,
            4,
        )
        tube(lambda t: feather(t, 0), lambda t: 0.013 * (1 - 0.96 * t), w, iron, 15, 5)
    for j in range(6):
        c = V((s * 0.161, 0.181, 1.997 - j * 0.094))
        end = V((s * (0.319 + 0.038 * j), 0.451 + 0.054 * j, 0.612 + 0.08 * j))

        def dart(t, v):
            u = cos(pi * v) * sin(pi * t) ** 0.63
            return c.lerp(end, t) + V(
                (
                    s * (0.07 * u - 0.131 * sin(pi * t)),
                    0.082 * sin(v * pi) * sin(pi * t) + 0.126 * sin(t * pi),
                    0.112 * sin(pi * t * 2),
                )
            )

        def cloth(t):
            return mix("Chest", f"Train.{s}.3", ease(2 * t + 0.13))

        grid(
            26, 8, lambda t, v: (dart(t, v), cloth(t), (t, v)), wing if j % 2 else iron
        )
        tube(
            lambda t: dart(t, 0.5),
            lambda t: 0.015 - 0.014 * t,
            cloth,
            stain if j == 1 else shell,
            23,
        )
# Connect both halves of the raised gorget behind the open panel.
for j in range(5):
    c = V((0, 0.154 + 0.009 * j, 2.988 - 0.057 * j))
    for s in sides:
        arc(
            [
                c + 0.126 * X * s,
                c + 0.087 * Y + 0.087 * s * X,
                c + 0.095 * Y - 0.026 * Z,
            ],
            0.014,
            torso,
            wing,
            9,
            5,
        )
        arc([c + 0.195 * X * s - 0.116 * Y, c + 0.126 * X * s], 0.018, torso, iron)
        bead(c + 0.096 * Y - 0.026 * Z, 0.017, torso, silver)
# Split halo, interrupted at noon and six. The two ends never meet.
for s in sides:

    def hoop(t):
        a = 0.079 + (pi - 0.158) * t
        return head + 0.347 * (s * X * sin(a) + Z * cos(a))

    tube(hoop, 0.033, crown, iron, 70, 12)
    for d in [-0.018, 0.018]:
        tube(
            lambda t: hoop(t) + 0.026 * F + d * (hoop(t) - head).normalized(),
            0.0034,
            crown,
            wing,
            70,
            5,
        )
    for t in (0, 1):
        c = hoop(t)
        oval(c, 0.006 * X, 0.034 * Y, 0.034 * Z, wing, crown)
    for i in range(24):
        a = (i + 0.54) / 24
        c = hoop(a) + 0.034 * F
        d = (hoop(a) - head).normalized()
        arc(
            [c - d * 0.007, c + d * 0.009],
            0.0018,
            crown,
            silver if i % 6 == 2 else wing,
            3,
            4,
        )
for i, (a, b, c, d) in enumerate(necks):
    solar = i == 12
    ne = f"Neck.{i}"
    vo = f"Vote.{i}"
    ja = f"Jaw.{i}"
    w = group(vo)
    J = group(ja)
    r = 0.128 if solar else (0.097 + 0.007 * cos(2.13 * i))
    up = (Z - d * d.z).normalized()
    side = up.cross(d).normalized()

    def uv(t):
        return (
            mix("Chest", ne, ease(t * 4))
            if t < 0.30
            else mix(ne, vo, ease((t - 0.30) * 1.66))
        )

    def neck(t):
        return path([a, a.lerp(b, 0.48) + 0.024 * Y, b, c - 0.105 * d, c], t)

    oval(a, 0.101 * X, 0.117 * Y, 0.117 * Z, shell, torso, 15, 10)
    tube(
        neck,
        lambda t: r * (1.04 - 0.216 * sin(t * pi) + 0.057 * cos(t * 52)),
        uv,
        iron,
        36,
        14,
    )
    # Nine raised flanges. Follow the local throat tangent all the way to the lip.
    for j in range(9):
        t = 0.093 + 0.106 * j
        e = (neck(t + 0.001) - neck(t - 0.001)).normalized()
        R = e.orthogonal().normalized()
        S = e.cross(R).normalized()
        p = neck(t)
        rr = r * (1.13 - 0.206 * sin(t * pi))
        band(
            p,
            R * rr,
            S * rr,
            0.0066,
            uv(t),
            sun if solar else silver if j in (2, 7) else wing,
            16,
            5,
        )
        for k in range(3):
            angle = k * tau / 3 + j * 0.37
            spike = R * cos(angle) + S * sin(angle)
            arc(
                [p + rr * spike, p + rr * spike * 1.21 - e * 0.041],
                lambda x: 0.012 * (1 - 0.954 * x),
                uv(t),
                wing,
                4,
                4,
            )

    def plane(t):
        return side * cos(t * tau) + up * sin(t * tau)

    band(c, side * r * 1.09, up * r * 1.09, 0.013, w, sun if solar else iron, 27, 7)
    band(c + 0.012 * d, side * r, up * r, 0.009, w, silver, 27, 6)

    # Each vote is a wet radial fold, with hooked teeth on two staggered
    # rows. The dark throat sits behind the teeth instead of atop the lip.
    def edge(v):
        return side * cos(v * tau) + up * sin(v * tau) * (
            1.068 + 0.052 * cos(6 * v * tau)
        )

    def opening(t, v):
        k = 0.236 + 0.671 * t + 0.049 * sin(t * pi) * cos(21 * tau * v + i)
        return (
            c + edge(v) * k * r + d * (0.003 + 0.037 * t * t + 0.004 * sin(v * tau * 8))
        )

    grid(8, 64, lambda t, v: (opening(t, v), J, (t, v)), dark)
    for k in [0.24, 0.44, 0.62, 0.83]:
        tube(lambda v: opening(k, v), 0.0028, J, stain if k > 0.5 else dark, 46, 4)
    tube(lambda v: opening(1, v), 0.0115, J, wet if not solar else sun, 46, 7)
    for k in range(22):
        angle = (k + 0.37) / 22
        z = opening(1, angle)
        length = 0.33 + 0.105 * cos(i + k * 1.972)
        arc(
            [
                z,
                z + d * 0.015 - edge(angle) * 0.009,
                z + d * 0.012 - edge(angle) * r * length,
            ],
            lambda t: 0.0078 * (1 - 0.955 * t),
            J,
            ivory if not solar else sun,
            5,
            5,
        )
        a0 = opening(0.73, angle - 0.023)
        arc(
            [
                a0,
                a0 + 0.007 * d - 0.009 * edge(angle),
                a0 + 0.004 * d - 0.017 * edge(angle),
            ],
            lambda t: 0.0046 * (1 - 0.938 * t),
            J,
            ivory,
            4,
            4,
        )
        if k % 2 == 0:
            bead(
                c + 0.019 * d + plane(angle) * r * 1.085,
                0.0052,
                w,
                sun if solar else silver,
            )
    # Six continuous curled tendons follow the bend and tighten toward the lip.
    for k in range(6):

        def muscle(t):
            a = tau * k / 6 + 0.75 * sin(pi * t * 1.8) + 0.23 * t
            return neck(t) + r * (0.991 - 0.127 * sin(pi * t) + 0.021 * sin(27 * t)) * (
                side * cos(a) + up * sin(a)
            )

        tube(
            muscle,
            lambda t: 0.004 + 0.007 * sin(pi * t),
            uv,
            shell if k % 2 else wing,
            26,
            5,
        )
    for j in range(5):
        v = j / 5 + 0.027 * i

        def bract(t):
            return (
                c
                - 0.168 * d * t
                + plane(v + 0.066 * t) * r * (1.01 + 0.53 * t)
                + 0.041 * t * t * Z
            )

        tube(bract, lambda t: 0.019 * (1 - 0.985 * t), w, wing if j % 2 else iron, 9, 6)
    if solar:
        for k in range(12):
            a = k / 12
            tube(
                lambda t: c
                + d * 0.012
                + plane(a + 0.05 * t) * (0.109 + 0.088 * t)
                - 0.062 * t * t * d,
                lambda t: 0.009 * (1 - 0.985 * t),
                w,
                sun,
                9,
                5,
            )
mesh.finish("One deliberate rest")
counts = (120, 56, 104, 29, 108, 94)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 104, b / 104, c / 104, d / 104)

    walk = float(name == "Move")
    inhale = cue(1, 25, 29, 47)
    call = cue(21, 37, 39, 56)
    slam = cue(37, 55, 55.02, 82)
    pause = cue(55, 73, 77, 103)
    recoil = beat("Hit", 0, 0.26, 0.3, 0.77)
    lift = beat("Victory", 0.052, 0.42, 0.67, 0.935)
    kneel = beat("Yield", 0.029, 0.854)
    end = beat("Yield", 0.37, 0.98)
    shift = V(
        (
            0.014 * sin(p)
            + 0.044 * walk * cos(p)
            - 0.052 * inhale
            + 0.138 * call
            - 0.052 * slam,
            0.02 * cos(p) + 0.068 * inhale - 0.189 * slam + 0.109 * recoil,
            -0.047
            + 0.018 * cos(p)
            - 0.073 * walk
            - 0.028 * walk * cos(p * 2)
            - 0.088 * inhale
            - 0.116 * slam
            - 0.157 * recoil
            - 0.166 * kneel,
        )
    )
    key("Root", Q(), shift)
    turn = Q(
        Z,
        0.036 * sin(p)
        + 0.211 * walk * sin(p)
        - 0.325 * inhale
        + 0.267 * call
        - 0.153 * slam
        + 0.143 * recoil,
    ) @ Q(
        X,
        0.019 * cos(p)
        - 0.159 * inhale
        + 0.157 * call
        + 0.239 * slam
        - 0.316 * recoil
        - 0.089 * lift
        + 0.32 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Y,
            0.082 * sin(p)
            + 0.387 * inhale
            - 0.43 * call
            + 0.735 * slam
            - 0.256 * pause
            + 0.782 * recoil
            + pi * lift
            + 1.4 * end,
        )
        @ Q(X, 0.068 * sin(p) - 0.137 * inhale + 0.133 * slam + 0.257 * end),
    )
    for s, (a, k, h) in legs.items():
        f = p + pi * (s < 0)
        heel = h + walk * (0.194 * F * cos(f) + 0.119 * Z * max(0, sin(f)) ** 2)
        top, bottom, slide = solve(a, k, h, a + shift, heel, F + 0.237 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Arm.{s}",
            Q(
                Y,
                -s
                * (
                    0.06
                    + 0.091 * cos(p)
                    - 0.073 * inhale
                    + 0.795 * call
                    + 0.254 * slam
                    + 1.282 * lift
                    + 0.26 * recoil
                    + 0.11 * kneel
                ),
            )
            @ Q(
                X,
                0.077 * sin(p)
                + 0.311 * walk * cos(f)
                - 0.52 * inhale
                - 0.35 * call
                - 1.045 * slam
                - 0.221 * pause
                + 0.57 * recoil
                + 0.23 * end,
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                X,
                -0.112
                + 0.055 * sin(f)
                - 0.186 * walk
                - 0.424 * inhale
                + 0.34 * call
                + 0.099 * slam
                - 0.517 * lift
                - 0.49 * end,
            )
            @ Q(Y, 0.17 * s * slam),
        )
        key(
            f"Hand.{s}",
            Q(
                X,
                -0.133 * cos(p)
                + 0.246 * inhale
                - 0.391 * call
                + 0.42 * slam
                - 0.236 * lift
                + 0.213 * end,
            )
            @ Q(Z, s * (0.28 * sin(p) + 0.855 * call - 0.514 * slam)),
        )
        for j in range(5):
            curl = (
                0.113
                + 0.08 * sin(2 * p + j * 0.44)
                + 0.68 * inhale
                - 0.26 * call
                + 0.68 * slam
                + 0.226 * recoil
                + 0.591 * end
            )
            key(
                f"Digit.{s}.{j}",
                Q(X, -curl)
                @ Q(
                    Y,
                    s * (2 - j) * (0.02 + 0.029 * cos(p) + 0.125 * call + 0.047 * lift),
                ),
            )
        for j in range(4):
            key(
                f"Train.{s}.{j}",
                Q(
                    Y,
                    -s
                    * (
                        0.05
                        + 0.031 * sin(p + j)
                        + 0.08 * walk
                        + 0.094 * call
                        + 0.12 * slam
                        + 0.157 * lift
                        + 0.189 * kneel
                    ),
                )
                @ Q(
                    X,
                    0.087
                    + 0.023 * cos(p + j)
                    - 0.067 * walk * cos(f)
                    + 0.17 * walk
                    + 0.234 * slam
                    + 0.096 * recoil
                    + 0.331 * kneel,
                ),
            )
    for i, (a, b, c, d) in enumerate(necks):
        side = 1 if c.x > 0 else -1
        phase = p + i * 1.731
        vote = cue(4 + 2 * i, 18 + 2 * i, 25 + 2 * i, 38 + 2 * i) if i < 12 else slam
        # The twelve taken voices answer in order. After the rest, the thirteenth
        # reaches through the open ribs and turns its golden inner mouth.
        advance = (
            0.089 * vote
            + 0.091 * call
            + 0.177 * slam
            + 0.019 * sin(phase)
            + 0.033 * lift
        )
        if i == 12:
            advance = (
                0.027 * sin(phase)
                + 1.275 * slam
                - 0.072 * inhale
                + 0.157 * lift
                - 0.037 * end
            )
        key(
            f"Neck.{i}",
            Q(
                X,
                0.064 * sin(phase)
                + 0.194 * inhale
                - 0.138 * vote
                - 0.267 * lift
                + 0.27 * end,
            )
            @ Q(Z, side * (0.055 * cos(phase) - 0.22 * vote + 0.135 * call)),
            F * advance * 0.41,
        )
        key(
            f"Vote.{i}",
            Q(Y, 0.127 * cos(phase) + 0.29 * vote)
            @ Q(X, -0.068 * sin(phase) + 0.127 * call - 0.13 * slam + 0.13 * recoil),
            F * advance * 0.59,
        )
        key(
            f"Jaw.{i}",
            Q(
                d,
                0.277 * cos(2 * phase)
                + 0.672 * vote
                + 1.107 * slam
                + 0.301 * recoil
                + 0.53 * lift,
            ),
            d * (0.0036 * sin(phase) + 0.011 * vote + 0.012 * slam),
        )


bake(rig, counts, pose)
