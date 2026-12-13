"""Nyx Vey • Conductor of the Black Signal. Blender 4.3 -- model.glb."""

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
    "Nyx Vey", bpy.data.armatures.new("The Black Signal")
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
rng = random.Random(72934)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.921))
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
    ankle = V((s * 0.191, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.234, 0, 1.656))
    elbow = V((s * 0.323, -0.041, 1.285))
    wrist = V((-0.446, -0.233, 1.12)) if s < 0 else V((0.341, -0.328, 1.277))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")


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


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


hub = head + 0.098 * Y + 0.036 * Z
blade = arms[-1][2] + 0.079 * F
joint("Edict", blade, blade + 0.28 * Z, "Hand.-1")
joint("Fang", blade + 0.872 * Z, blade + 0.941 * Z, "Edict")
joint("Mandible", head + 0.01 * Z, head - 0.118 * Z, "Head")
for i in range(13):
    joint(f"Ray.{i}", hub, hub + Y * 0.11, "Head")
for s in sides:
    knot = chest + 0.14 * Y + 0.436 * Z + s * 0.173 * X
    for j in range(5):
        joint(
            f"Nerve.{s}.{j}",
            knot,
            knot - Z * 0.19,
            "Chest" if not j else f"Nerve.{s}.{j-1}",
        )
        knot -= 0.19 * Z
mesh.sculpt()
night = mesh.front = finish("Salt glass", (0.012, 0.008, 0.023), 0.6, 0.234)
void = finish("Silk black", (0.005, 0.003, 0.009), 0.17, 0.53)
iron = finish("Vacuum steel", (0.083, 0.061, 0.104), 0.81, 0.31)
edge = finish("Mercury", (0.34, 0.304, 0.39), 0.87, 0.19)
bruise = finish("Graft", (0.24, 0.066, 0.105), 0.1, 0.49)
ivory = finish("Milk tooth", (0.66, 0.488, 0.397), 0.23, 0.35)
sinew = finish("Thread", (0.142, 0.009, 0.041), 0.25, 0.32)
violet = finish("Oil slick", (0.091, 0.011, 0.144), 0.48, 0.27)
pink = finish("Command", (0.96, 0.002, 0.234), 0.24, 0.31, 2.35)
ice = finish("Pain", (0.004, 0.74, 0.94), 0.11, 0.24, 2.14)
H = group("Head")
C = group("Chest")
M = group("Mandible")


def bulb(p, x, y, z, w, m, n=16):
    oval(p, X * x, Y * y, Z * z, m, w, n, n // 2)


def spike(p, d, r, w, m):
    tube(lambda u: p + d * u, lambda u: r * (1 - u) ** 0.73 + 0.00018, w, m, 6, 8)


# The mask is divided into two polished shells. Beyond the luminous cleft
# the original jaw has been pulled down and wired into the collar.
bulb(head + Y * 0.017 + 0.029 * Z, 0.113, 0.126, 0.167, H, bruise, 34)
bulb(head + 0.106 * F - 0.013 * Z, 0.071, 0.042, 0.098, H, void, 24)


def mask(s, u, v):
    z, x, d, g = profile(
        [
            (-0.107, 0.043, 0.097, 0.042),
            (-0.052, 0.092, 0.149, 0.036),
            (0.012, 0.119, 0.165, 0.012),
            (0.081, 0.123, 0.157, 0.009),
            (0.164, 0.091, 0.106, 0.006),
            (0.201, 0.031, 0.042, 0.003),
            (0.203, 0.005, 0.006, 0.001),
        ],
        u,
    )
    a = v * 3.21
    return (
        head
        + Z * z
        + s * X * (g * cos(a) + x * sin(a))
        + F * (d * cos(a) - 0.009 + 0.009 * sin(7 * a) * sin(pi * v) ** 2)
    )


for s in sides:
    light = ice if s > 0 else pink
    grid(30, 50, lambda t, v: (mask(s, t, v), H, (v, t)), night, s == 1)
    for v in (0, 0.14, 0.32, 0.451, 0.72, 0.94):
        tube(
            lambda t: mask(s, t, v), 0.003 if v else 0.004, H, iron if v else light, 38
        )
    for j in range(4):
        tube(
            lambda v: mask(s, 0.347 + 0.047 * j + 0.145 * v, 0.02 + 0.29 * v),
            lambda u: 0.0021 + 0.003 * sin(pi * u),
            H,
            light if j == 1 else iron,
            20,
        )
    for j in range(10):
        p = mask(s, 0.12 + j * 0.05, 0.231)
        bead(p, 0.005, H, edge)
    p = head + X * s * 0.117
    for i, m in enumerate((iron, night, light, void, edge)):
        bulb(
            p + s * X * i * 0.007, 0.011, 0.061 - 0.011 * i, 0.071 - 0.013 * i, H, m, 20
        )
    arc(
        [
            p + F * 0.019,
            p + s * X * 0.031 - 0.057 * Z,
            p - 0.104 * Z + 0.075 * F,
            head + 0.121 * F - 0.111 * Z,
        ],
        0.009,
        M,
        iron,
        16,
    )
    for j in range(6):
        u = (j + 0.5) / 6
        p = head + s * 0.044 * u * X + F * (0.144 - 0.027 * u * u)
        for b, w in ((-1, M), (1, H)):
            a = p + Z * (-0.062 + b * (0.042 - 0.011 * u))
            bulb(a, 0.006, 0.007, 0.011, w, sinew)
            spike(
                a,
                -Z * b * (0.019 + 0.011 * cos(j * 2) + 0.014 * u) + 0.005 * F,
                0.005,
                w,
                ivory,
            )
    for j in range(3):
        p = head + s * X * (0.082 + 0.015 * j)
        arc(
            [
                p - 0.009 * Z,
                p + 0.081 * Y - 0.151 * Z,
                p + 0.141 * Y - 0.23 * Z,
                head + s * 0.201 * X - 0.309 * Z,
            ],
            0.006,
            H,
            light if j == 1 else iron,
            18,
        )
bulb(head + 0.098 * F - 0.111 * Z, 0.059, 0.044, 0.026, M, night, 24)
arc(
    [
        head + F * 0.134 + Z * 0.162,
        head + F * 0.161 + Z * 0.064,
        head + F * 0.161 - 0.021 * Z,
    ],
    0.005,
    H,
    pink,
)
# An open fan of thirteen independent signal vanes.
for i in range(13):
    a = (i - 6) * 0.291
    L = Z * cos(a) + X * sin(a)
    B = X * cos(a) - Z * sin(a)
    w = group(f"Ray.{i}")
    r = 0.317 + 0.036 * cos(i * pi) + 0.079 * cos(a) ** 4
    A = hub + 0.142 * L + 0.065 * Y
    P = hub + r * L + 0.052 * Y
    m = ice if i > 6 else pink
    arc([hub, A, P], lambda t: 0.018 - 0.012 * t, w, iron)

    def reed(t):
        return A.lerp(P, t) + B * 0.018 * sin(t * pi) + Y * 0.054 * sin(pi * t)

    for s in sides:
        tube(
            lambda t: reed(t) + B * s * 0.027 * sin(pi * t),
            lambda t: 0.009 * (1 - t) + 0.003,
            w,
            night,
            20,
        )
    tube(lambda t: reed(t) + 0.014 * F, 0.004, w, m, 19)
    spike(P, L * (0.086 + 0.019 * cos(i * 4)), 0.013, w, edge)
    ring(P, 0.018 * B, 0.021 * L, 0.005, w, iron)
    bulb(P + 0.005 * F, 0.008, 0.01, 0.009, w, m)
    for j in range(4):
        p = reed(0.12 + 0.039 * j)
        ring(p, B * 0.018, F * 0.02, 0.0025, w, edge if j == 0 else violet, 12)
for r in (0.194, 0.204, 0.241):
    arc(
        [
            hub + 0.057 * Y + r * (Z * cos(a * 0.103) + X * sin(a * 0.103))
            for a in range(-17, 18)
        ],
        0.003 if r == 0.204 else 0.006,
        H,
        pink if r == 0.204 else iron,
        66,
    )


# Narrow corselet and dislocated ribs over the signal channel.
def body(t, a, d=0):
    z, x, y = profile(
        [
            (0.93, 0.14, 0.107),
            (1.053, 0.207, 0.133),
            (1.215, 0.141, 0.092),
            (1.314, 0.133, 0.111),
            (1.51, 0.209, 0.149),
            (1.62, 0.237, 0.118),
            (1.71, 0.173, 0.104),
            (1.77, 0.08, 0.083),
            (1.914, 0.072, 0.077),
        ],
        t,
    )
    return V(((x + d) * sin(a), -(y + d) * cos(a), z))


def bw(t):
    return mix("Root", "Chest", ease((t - 0.18) * 3))


grid(56, 52, lambda u, v: (body(u, v * tau), bw(u), (u, v)), void)
for j in range(11):
    u = 0.116 + 0.066 * j
    tube(lambda v: body(u, tau * v, 0.004), 0.006, bw(u), iron, 40)
for s in sides:
    m = pink if s < 0 else ice
    for j in range(7):
        t = 0.233 + 0.066 * j

        def rib(v, k):
            return body(
                t + 0.049 * k + 0.072 * sin(v * pi),
                s * (0.144 + 0.016 * j + v * 2.88),
                0.01 + 0.011 * sin(pi * k) + 0.009 * v,
            )

        grid(8, 28, lambda u, v: (rib(v, u), bw(t), (u, v)), night, s < 0)
        for k in (0.01, 0.99):
            tube(lambda v: rib(v, k), 0.0035, bw(t), iron if k < 0.2 else edge, 32)
        tube(lambda v: rib(v * 0.31, 0.35), 0.004, bw(t), m, 9)
        p = rib(0, 0.5)
        bulb(p, 0.014, 0.012, 0.021, bw(t), bruise)
        spike(p, F * 0.029 + Z * 0.022, 0.009, bw(t), ivory)
    tube(
        lambda u: body(u * 0.653 + 0.156, s * 0.072, 0.009),
        0.006,
        lambda u: bw(u * 0.653 + 0.156),
        m,
        36,
    )
    p = arms[s][0]
    bulb(p, 0.123, 0.131, 0.117, C, night, 24)
    for j in range(5):
        f = p + X * s * 0.018 * j + Z * (0.063 - 0.017 * j)
        arc(
            [f + F * 0.123, f + s * 0.066 * X + 0.066 * Z, f + Y * 0.123],
            0.018,
            C,
            iron,
            22,
        )
        spike(
            f + 0.046 * Z,
            s * X * (0.053 + 0.017 * j) + Z * (0.164 - 0.029 * j) + 0.044 * Y,
            0.024,
            C,
            night,
        )
        bulb(f + 0.125 * F, 0.008, 0.008, 0.013, C, m)

    # The back carries two independent optic bundles.
    def cord(u, k):
        return V(
            (
                s
                * (0.173 + 0.105 * sin(u * 3.4) + 0.011 * k + 0.027 * cos(11 * u + k)),
                0.14 + 0.156 * u + 0.062 * sin(7 * u + k * 0.44),
                1.637 - 0.951 * u,
            )
        )

    def weight(u):
        a = min(u * 5, 4)
        j = int(a)
        return mix(f"Nerve.{s}.{j}", f"Nerve.{s}.{min(4,j+1)}", a - j)

    for k in range(6):
        tube(
            lambda u: cord(u, k),
            0.005 if k % 2 else 0.01,
            weight,
            m if k == 1 else (violet if k == 3 else iron),
            48,
        )
        for j in range(4):
            u = 0.956 - j * 0.016
            bulb(cord(u, k), 0.012, 0.012, 0.016, weight(u), m if j == 2 else night, 10)
    # Split weighted panels hang from each hip.
    w = group(f"Tail.{s}")

    def silk(u, v):
        a = 0.63 + v * 2.51 + 0.125 * sin(u * 6)
        r = 0.184 + 0.126 * u + 0.082 * u * u + 0.017 * cos(v * 25 + u * 6)
        return V(
            (
                s * r * sin(a),
                -r * 0.8 * cos(a) + 0.159 * u,
                1.166 - u * (0.83 + 0.102 * sin(8 * v) + 0.042 * cos(18 * v)),
            )
        )

    grid(26, 52, lambda u, v: (silk(u, v), w, (u, v)), night, s < 0)
    for v in (0, 0.024, 0.083, 0.36, 0.461, 0.81, 0.97):
        tube(lambda t: silk(t, v), 0.003, w, m if v == 0.024 else iron, 38)
    for j in range(7):
        tube(
            lambda v: silk(0.98 - j * 0.013, v * 0.53),
            0.002,
            w,
            m if j == 2 else iron,
            38,
        )
    for isLeg, (a, b, c) in enumerate((arms[s], legs[s])):
        n1, n2, n3 = ("Thigh", "Shin", "Foot") if isLeg else ("Arm", "Forearm", "Hand")
        for j, (x, y, n) in enumerate(((a, b, n1), (b, c, n2))):
            w = group(f"{n}.{s}")
            axis = (y - x).normalized()
            e = axis.orthogonal().normalized()
            d = e.cross(axis)
            scale = (
                (0.102 if not j else 0.087) if isLeg else (0.069 if not j else 0.066)
            )

            def r(t):
                return scale * (
                    0.647 + 0.32 * sin((t + 0.09) * pi) + 0.063 * sin(t * 14)
                )

            tube(lambda u: x.lerp(y, u), r, w, sinew if not j else iron, 26, 16)
            for k in range(8):

                def line(t):
                    u = 0.076 + t * 0.82
                    v = k * tau / 8 + u * 0.746
                    return x.lerp(y, u) + (e * cos(v) + d * sin(v)) * (r(u) + 0.001)

                tube(line, scale * 0.121, w, m if k == 3 else night, 16)
            for u in (0.11, 0.146, 0.688, 0.754, 0.81, 0.89):
                ring(
                    x.lerp(y, u),
                    e * r(u) * 1.07,
                    d * r(u) * 1.07,
                    scale * 0.103,
                    w,
                    edge if u == 0.146 else iron,
                    17,
                )
            bulb(x, scale * 0.875, scale * 0.87, scale * 0.885, w, night)
        w = group(f"{n3}.{s}")
        if isLeg:
            bulb(c + 0.064 * F - 0.037 * Z, 0.081, 0.156, 0.074, w, night, 24)
            bulb(c + 0.079 * F - 0.087 * Z, 0.085, 0.171, 0.024, w, iron, 24)
            ring(c + 0.079 * F - 0.079 * Z, X * 0.084, Y * 0.168, 0.004, w, m)
            for i in range(4):
                p = c + 0.04 * (i + 1) * F
                arc(
                    [
                        p - 0.072 * X - 0.057 * Z,
                        p + Z * (0.052 - i * 0.008),
                        p + 0.072 * X - 0.057 * Z,
                    ],
                    0.014,
                    w,
                    iron,
                )
        else:
            palm = c + 0.063 * F
            bulb(palm, 0.046, 0.079, 0.066, w, night)
            for i in range(4):
                h = palm + (i - 1.5) * Z * 0.029
                pts = (
                    [
                        h + 0.037 * X * s,
                        h + 0.041 * X * s + 0.049 * F,
                        h + 0.078 * F - 0.009 * s * X,
                        h + 0.048 * F - 0.049 * X * s,
                    ]
                    if s < 0
                    else [
                        h,
                        h + 0.068 * F + 0.017 * i * X,
                        h + 0.119 * F - 0.029 * Z + 0.031 * i * X,
                        h + 0.142 * F - 0.086 * Z + 0.036 * i * X,
                    ]
                )
                arc(pts, lambda t: 0.014 - 0.009 * t, w, iron, 14)
                for q in pts[1:3]:
                    bulb(q, 0.013, 0.015, 0.012, w, edge)
                    bead(q + 0.011 * F, 0.005, w, m)
                spike(pts[-1], -0.035 * Z - 0.013 * X, 0.009, w, ivory)
            arc(
                [
                    palm - 0.03 * X * s,
                    palm - 0.061 * X * s + 0.045 * Z,
                    palm - 0.047 * X * s + 0.068 * F + 0.04 * Z,
                ],
                0.018,
                w,
                iron,
            )


# Pleated central tongue of the coat.
def tab(u, v):
    return V(
        (
            (v - 0.5) * (0.174 - 0.092 * u),
            -0.163 - 0.054 * u + 0.012 * sin(v * 15),
            1.162 - 0.465 * u + 0.081 * abs(v - 0.5),
        )
    )


grid(14, 18, lambda t, v: (tab(t, v), group("Hem"), (t, v)), violet, True)
for v in (0.09, 0.19, 0.81, 0.91):
    tube(lambda u: tab(u, v), 0.003, group("Hem"), edge, 20)
# A line of ripped organza strips hangs from the spinal buckles.
for s in sides:
    w = group(f"Tail.{s}")
    for j in range(9):

        def rag(t, v):
            u = 0.71 + j * 0.239 + v * 0.212
            r = (
                0.214
                + 0.19 * t
                + 0.018 * cos(u * 8 + v * 2.5)
                + 0.016 * cos(11 * t + j)
            )
            return V(
                (
                    s * r * sin(u),
                    -r * 0.86 * cos(u) + 0.194 * t,
                    1.079
                    - t
                    * (
                        0.201
                        + 0.55 * (j % 4) / 4
                        + 0.054 * sin(5 * v + j)
                        + 0.018 * sin(16 * v)
                    ),
                )
            )

        grid(
            21, 14, lambda t, v: (rag(t, v), w, (t, v)), void if j % 2 else iron, s < 0
        )
        tube(lambda u: rag(u, 0.03), 0.0032, w, violet if j % 2 else night, 24)
        for i in range(4):
            bead(rag(0.119 + 0.039 * i, 0.27), 0.004, w, edge)
    for j in range(4):
        p = head + 0.069 * F + 0.028 * s * X - 0.097 * Z
        arc(
            [
                p,
                p + s * X * (0.029 + j * 0.006) - 0.041 * Z,
                head + s * X * (0.086 + j * 0.011) - 0.179 * Z + 0.04 * F,
                arms[s][0] + 0.06 * Z + 0.053 * F,
            ],
            0.004,
            C,
            iron if j != 1 else violet,
            18,
        )
for j in range(8):
    u = 0.806 + j * 0.017
    tube(lambda v: body(u, v * tau, 0.004), 0.005, bw(u), iron if j % 2 else night, 32)
# Two disconnected cutting edges float between the teeth of a dark tuning fork.
w = group("Edict")
arc([blade - 0.254 * Z, blade + 0.252 * Z], 0.018, w, iron)
for i in range(12):
    ring(
        blade + Z * (-0.197 + i * 0.028),
        X * 0.019,
        Y * 0.019,
        0.004,
        w,
        pink if i % 4 == 0 else night,
        14,
    )
for s in sides:
    p = blade + 0.162 * Z
    arc(
        [p, p + 0.026 * X * s + 0.107 * F * s, p + 0.108 * Z + 0.146 * F * s],
        0.016,
        w,
        night,
    )
    spike(p + 0.108 * Z + 0.146 * F * s, 0.114 * Z - 0.051 * F * s, 0.018, w, edge)

    def knife(t):
        return (
            blade
            + Z * (0.172 + 0.7 * t)
            + s * F * (0.016 + 0.045 * sin(t * pi) + 0.017 * sin(3 * pi * t))
        )

    tube(knife, lambda t: 0.023 * (1 - t) + 0.006, w, night, 35, 10)
    tube(
        lambda t: knife(t) + F * s * (0.024 * (1 - t) + 0.006),
        lambda t: 0.012 - 0.007 * t,
        w,
        pink if s > 0 else ice,
        42,
        8,
    )
    for i in range(12):
        t = i / 15
        spike(knife(t), F * s * 0.047 + 0.055 * Z, 0.009, w, iron)
tube(lambda t: blade + Z * (0.133 + 0.738 * t), 0.006, w, pink, 12)
spike(blade + 0.869 * Z, 0.069 * Z, 0.018, group("Fang"), pink)
mesh.finish("Last transmission")
counts = dict(Idle=96, Move=40, Attack=82, Hit=28, Victory=92, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    step = float(name == "Move")
    brace = cue(2, 17, 21, 40)
    lift = cue(7, 22, 26, 41)
    show = cue(27, 43, 43.01, 66)
    settle = cue(43, 61, 65, 80)
    hit = beat("Hit", 0, 0.264, 0.281, 0.814)
    back = beat("Hit", 0.291, 0.619, 0.64, 1)
    salute = beat("Victory", 0.035, 0.387, 0.623, 0.943)
    search = beat("Victory", 0.303, 0.523, 0.725, 0.98)
    kneel = beat("Yield", 0.038, 0.894)
    bow = beat("Yield", 0.31, 0.96)
    breath = sin(p)
    offset = V(
        (
            0.01 * breath
            + 0.044 * step * cos(p)
            - 0.073 * brace
            + 0.047 * show
            - 0.083 * hit,
            -0.012 * breath + 0.053 * brace - 0.128 * show + 0.071 * hit,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.052 * show
            - 0.081 * hit
            - 0.179 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.174 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 2.06)))
    turn = Q(
        Z,
        0.088 * breath
        + 0.126 * step * sin(p)
        + -0.52 * brace
        + 0.682 * show
        + 0.227 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.203 * show
        - 0.334 * hit
        + 0.163 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.074
            - 0.092 * breath
            - 0.233 * brace
            + 0.242 * show
            + -0.209 * lift
            - 0.531 * search
            + 0.195 * hit,
        )
        @ Q(
            X,
            -0.061
            + 0.054 * sin(p * 2)
            + 0.194 * brace
            - 0.135 * show
            + 0.219 * settle
            + 0.21 * back
            - 0.186 * salute
            + 0.429 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.037
                    + 0.034 * sin(p + s)
                    + 0.123 * step
                    + 0.16 * kneel
                    + 0.061 * hit
                ),
            )
            @ Q(
                X,
                -0.043
                + 0.048 * cos(p + s)
                - 0.131 * step
                - 0.126 * show
                + 0.146 * kneel,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.037 * breath - 0.213 * brace + 0.35 * show - 0.102 * hit,
                    -0.086 * step * cos(p) + 0.079 * brace - 0.464 * show - 0.142 * bow,
                    0.018 * breath
                    + 0.112 * step
                    + 0.541 * lift
                    + 0.283 * show
                    + 0.131 * hit
                    + 0.125 * kneel
                    + 0.043 * salute,
                )
            )
            rotation = Q(
                Y, 0.031 * breath - 0.143 * brace - 0.118 * hit - 0.102 * kneel
            ) @ Q(
                X,
                0.041 * cos(p)
                + 0.177 * step
                - 0.146 * show
                + 0.149 * salute
                + 0.32 * bow,
            )
        else:
            move = V(
                (
                    0.018 * breath
                    + 0.094 * lift
                    + 0.178 * show
                    - 0.079 * search
                    + 0.088 * hit
                    + 0.041 * kneel,
                    -0.058 * step * cos(p)
                    - 0.011 * breath
                    - 0.076 * lift
                    + 0.123 * show
                    - 0.159 * settle
                    - 0.22 * salute
                    - 0.223 * bow,
                    0.017 * breath
                    + 0.049 * step
                    + 0.084 * brace
                    - 0.068 * lift
                    + 0.024 * show
                    + 0.086 * settle
                    + 0.121 * hit
                    + 0.274 * salute
                    - 0.134 * kneel,
                )
            )
            rotation = Q(Y, 0.068 * breath - 0.094 * salute + 0.169 * hit) @ Q(
                X, 0.044 * step - 0.127 * lift + 0.065 * show + 0.174 * bow
            )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.76 + Y * 0.24 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        for i in range(5):
            wave = (
                0.079 * sin(p * 2 - i * 0.59 + s)
                + 0.107 * step * cos(p - i * 0.41)
                + 0.15 * hit * cos(i)
            )
            key(
                f"Nerve.{s}.{i}",
                Q(X, 0.063 * lift + 0.081 * show + wave)
                @ Q(Y, s * (0.036 * sin(p - i * 0.4) + 0.081 * brace - 0.066 * bow)),
            )
    key(
        "Edict",
        Q(Z, 0.121 * show + 0.09 * sin(p) - 0.36 * lift)
        @ Q(
            X,
            0.34
            + 0.058 * breath
            + 0.26 * step
            - 0.772 * lift
            + 1.398 * show
            + 0.172 * hit
            + 0.62 * bow
            - 0.282 * salute,
        )
        @ Q(Y, -0.276 - 0.25 * brace + 0.269 * show + 0.171 * search),
    )
    key("Fang", Q(X, 0.047 * sin(p * 3) + 0.181 * hit - 0.059 * lift))
    key(
        "Mandible",
        Q(X, -0.053 + 0.037 * sin(2 * p) - 0.43 * show - 0.237 * hit - 0.33 * salute),
    )
    for i in range(13):
        key(
            f"Ray.{i}",
            Q(
                X,
                0.053 * sin(2 * p + i * 0.43)
                + 0.18 * brace
                - 0.169 * show
                + 0.167 * salute
                - 0.214 * bow,
            )
            @ Q(
                Y,
                (i - 6)
                * (
                    0.006 * cos(p)
                    - 0.052 * lift
                    + 0.031 * show
                    - 0.022 * hit
                    - 0.056 * kneel
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
