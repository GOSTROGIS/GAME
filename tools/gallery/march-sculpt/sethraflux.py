"""Sethra Flux • Keeper of the first pulse. Blender 4.3 -- model.glb."""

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
    "Sethra Flux", bpy.data.armatures.new("The Black Signal")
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
rng = random.Random(4571)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.022, 2.061))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.138, 0, 1.154))
    knee = V((s * 0.16, -0.059, 0.615))
    ankle = V((s * 0.199, 0.019 + s * 0.087, 0.103))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.272, 0, 1.713))
    elbow = V((s * 0.354, -0.132, 1.353))
    wrist = V((-0.48, -0.492, 1.486)) if s < 0 else V((0.419, -0.407, 1.083))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.16 * s * X, chest + 0.246 * s * X - 0.795 * Z, "Root")
    joint(f"Temple.{s}", head + 0.082 * s * X, head + 0.111 * s * X - 0.179 * Z, "Head")
    tip = shoulder + V((0.363 * s, 0.206, 0.31))
    joint(f"Spire.{s}", shoulder, tip, "Chest")
    joint(f"Cable.{s}", tip, tip - 0.781 * Z, f"Spire.{s}")
    joint(f"Epaulette.{s}", shoulder, shoulder + 0.266 * Y, "Chest")
cage = V((0, 0, 1.483))
joint("Systole", cage, cage + 0.225 * Z, "Chest")
joint("Diastole", cage, cage - 0.225 * Z, "Chest")
joint("Jaw", head - 0.036 * Z, head - 0.164 * Z, "Head")
grip = arms[-1][2] + V((0.021, -0.081, 0.029))
joint("Vial", grip, grip + 0.297 * Z, "Hand.-1")
joint("Heart", grip + 0.173 * Z, grip + 0.247 * Z, "Vial")
talon = arms[1][2] + 0.141 * F - 0.036 * Z
joint("Ripple", talon, talon + 0.273 * F, "Hand.1")

mesh.sculpt()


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


H = group("Head")
torso = group("Chest")
waist = group("Root")
black = finish("Jet enamel", (0.014, 0.008, 0.019), 0.391, 0.248)
skin = finish("Flayed cable", (0.079, 0.009, 0.038), 0.347, 0.438)
lead = finish("Blackened silver", (0.117, 0.069, 0.131), 0.851, 0.29)
leaf = finish("Edges", (0.509, 0.281, 0.249), 0.678, 0.243)
bone = finish("Ivory teeth", (0.583, 0.451, 0.303), 0.025, 0.427)
cyan = finish("The stolen pulse", (0.002, 0.708, 1), glow=2.67)
rose = finish("Command", (0.947, 0.002, 0.188), glow=2.32)
slate = finish("Violet", (0.217, 0.013, 0.121), 0.516, 0.374)
glass = finish("Blood lens", (0.431, 0.002, 0.049), 0.452, 0.219)
vine = finish("Veins", (0.062, 0.113, 0.155), 0.713, 0.267)


def signal(s):
    return cyan if s > 0 else rose


def barb(p, q, w, m, r=0.023, a=Y):
    d = q - p
    b = a.cross(d).normalized()
    h = b.cross(d).normalized()

    def blade(t, u):
        f = r * max(0.0003, (1 - t) ** 0.752) * (0.72 + 0.5 * sin(pi * t))
        return (
            p
            + d * t
            + (b * cos(u * tau) + 0.692 * h * sin(u * tau)) * f
            + 0.045 * d.length * b * sin(t * pi)
        )

    grid(9, 6, lambda t, u: (blade(t, u), w, (t, u)), m)
    tube(lambda t: blade(t, 0), lambda t: r * 0.124 * (1 - t), w, leaf, 9, 4)


panel = mesh.front = finish("Black signal weave", (0.4, 0.25, 0.161))
panel.use_nodes = True
tree = panel.node_tree
bs = tree.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.468
y, x = np.mgrid[0:tau:384j, 0:tau:384j]
noise = np.random.default_rng(77).normal(0.842, 0.091, x.shape)
for i in range(38):
    noise += 0.027 * np.cos(x * rand(-15, 15) + y * rand(-6, 6))
noise += 0.031 * np.sin(x * 138) * np.cos(y * 106)
rgba = np.ones((384, 384, 4), np.float32)
rgba[:, :, :3] = noise[:, :, None] * [0.177, 0.019, 0.114]
im = bpy.data.images.new("Salt voile", width=384, height=384)
im.pixels.foreach_set(rgba.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], bs.inputs["Base Color"])


def beam(p, q, d, r, w, m):
    axis = (q - p).normalized()
    v = axis.cross(Y if abs(axis.y) < 0.98 else X).normalized()
    b = axis.cross(v).normalized()
    outline = [
        (-0.83, -1),
        (0.83, -1),
        (1, -0.83),
        (1, 0.83),
        (0.83, 1),
        (-0.83, 1),
        (-1, 0.83),
        (-1, -0.83),
        (-0.83, -1),
    ]

    def section(u, t):
        l = [0, 0.01, 0.04, 0.96, 0.99, 1][round(5 * u)]
        k = [0.001, 0.93, 1, 1, 0.93, 0.001][round(5 * u)]
        a, c = outline[round(8 * t)]
        return p.lerp(q, l) + k * (a * d * v + c * r * b)

    grid(5, 8, lambda u, t: (section(u, t), w, (u, t)), m)


# The gaps in the shell reveal parallel slits where sight used to be.
oval(head, 0.144 * X, 0.168 * Y, 0.192 * Z, black, H, 36, 22)
for s in sides:
    glow = signal(s)

    def face(u, v):
        a = s * (0.013 + v * (1.637 - 0.261 * u))
        r, d, z = profile(
            [
                (0.119, 0.157, -0.084),
                (0.152, 0.189, -0.032),
                (0.158, 0.194, 0.049),
                (0.141, 0.178, 0.117),
                (0.096, 0.128, 0.181),
                (0.009, 0.028, 0.211),
            ],
            u,
        )
        return head + V(
            (
                r * sin(a),
                -d * cos(a) - 0.017 * u,
                z + 0.068 * v * (1 - u) + 0.018 * sin(v * pi) * u,
            )
        )

    grid(39, 31, lambda t, u: (face(t, u), H, (t, u)), lead)
    for i in [0.013, 0.783, 0.992]:
        tube(lambda t: face(t, i), 0.0039, H, leaf, 29)
    for i in range(9):
        bead(face(0.071 + i * 0.085, 0.828), 0.0058, H, leaf)
    for k in range(3):

        def lid(t):
            return (
                face(0.203 + 0.161 * t**1.3 + 0.071 * k, 0.023 + 0.657 * t) + 0.004 * F
            )

        tube(lid, lambda t: 0.008 * (0.437 + sin(pi * t)), H, black, 27)
        tube(
            lambda t: lid(t) + 0.013 * F + 0.003 * Z,
            lambda t: 0.006 * (0.221 + sin(pi * t)),
            H,
            glow,
            27,
        )
    for j in range(3):
        b = face(0.729 - j * 0.179, 0.514 + j * 0.191)
        q = b + V((s * (0.103 + j * 0.082), 0.114 + j * 0.082, 0.362 - 0.087 * j))
        arc(
            [b, b + V((s * 0.069, -0.034, 0.16)), q - 0.07 * Z, q],
            lambda t: 0.051 * (1.001 - t) ** 0.745,
            H,
            lead,
            25,
            11,
        )
        arc(
            [
                b + 0.049 * F,
                b + V((s * 0.068, -0.068, 0.159)),
                q - 0.07 * Z + 0.015 * F,
                q,
            ],
            lambda t: 0.005 * (1.001 - t),
            H,
            glow,
            25,
        )
    ear = head + s * 0.147 * X
    oval(ear, 0.034 * X, 0.087 * Y, 0.091 * Z, black, H)
    for a, r, m in [(0.001, 0.084, leaf), (0.016, 0.067, glow), (0.028, 0.047, lead)]:
        ring(ear + a * s * X, r * Y, r * Z, 0.006, H, m)
    w = group(f"Temple.{s}")
    for j in range(4):
        b = ear + 0.031 * (j - 1) * Y
        c = (
            b
            + s * (0.074 + 0.031 * j) * X
            + (0.067 + j * 0.045) * Y
            - Z * (0.339 + 0.052 * j)
        )

        def feed(t):
            return path(
                [b, b + s * 0.062 * X + 0.095 * Y - 0.047 * Z, c + 0.11 * Z, c], t
            )

        tube(feed, 0.015, w, lead, 18, 7)
        tube(lambda t: feed(t) + 0.014 * F, 0.0022, w, glow, 18, 5)
        barb(c, c - 0.067 * Z, w, leaf, 0.014)
w = group("Jaw")
oval(head + 0.078 * F - 0.121 * Z, 0.125 * X, 0.116 * Y, 0.089 * Z, black, w, 28, 18)
for j in range(3):

    def grin(t):
        a = 2 * t - 1
        return head + V(
            (0.126 * a, -0.193 + 0.087 * a * a, -0.161 - 0.018 * j + 0.043 * a * a)
        )

    tube(grin, 0.013, w, lead, 27, 8)
    tube(lambda t: grin(t) + 0.013 * F, 0.0028, w, rose if j == 0 else leaf, 27)
for s in sides:
    for i in range(16):
        a = (i - 7.5) / 8
        p = head + V(
            (a * 0.113, -0.184 + 0.075 * a * a, -0.118 + 0.039 * s + 0.043 * a * a)
        )
        b = H if s > 0 else w
        q = p + V(
            (
                -0.002 * a,
                0.013,
                -s * (0.043 + 0.016 * sin(i * 3.45) + 0.021 * (abs(a) > 0.713)),
            )
        )
        arc(
            [p + 0.004 * Y, p + 0.009 * F, p.lerp(q, 0.41) + 0.009 * F, q],
            lambda t: 0.009 * (1.001 - t) ** 0.447,
            b,
            bone,
            10,
            6,
        )
    p = head + s * 0.107 * X + 0.106 * F - 0.123 * Z
    barb(p, p + 0.037 * s * X + 0.083 * F - 0.129 * Z, w, leaf, 0.019)


def section(t, v, shape):
    a = tau * v
    x, d, z = profile(shape, t)
    return V((x * sin(a), -d * cos(a), z))


def plate(shape, w, m=lead):
    def surface(t, v):
        return section(t, v, shape)

    grid(18, 44, lambda t, v: (surface(t, v), w, (v, t)), m)
    for i in [0.059, 0.927]:
        tube(lambda v: surface(i, v), 0.007, w, leaf, 48)
    return surface


# Mantle above the open chest cavity. Spine is visible through the ribs.
neck = plate(
    [(0.133, 0.121, 1.684), (0.091, 0.097, 1.848), (0.113, 0.104, 2.028)], torso, black
)
for j in range(10):
    tube(
        lambda v: neck(0.051 + 0.081 * j, v), 0.009, torso, lead if j % 3 else vine, 29
    )
for j in range(4):
    plate(
        [
            (0.231 - 0.032 * j, 0.178 - 0.015 * j, 1.692 + 0.041 * j),
            (0.259 - 0.033 * j, 0.162 - 0.014 * j, 1.732 + 0.041 * j),
            (0.147 - 0.017 * j, 0.124 - 0.008 * j, 1.781 + 0.036 * j),
        ],
        torso,
    )
for j in range(10):
    t = j / 9
    c = V((0, 0.126 + 0.036 * sin(t * pi), 1.204 + 0.506 * t))
    w = mix("Root", "Chest", ease(t * 4))
    oval(c, 0.051 * X, 0.037 * Y, 0.047 * Z, lead, w)
    barb(c + 0.023 * Y, c + 0.084 * Y + 0.033 * Z, w, leaf, 0.02, X)
    ring(c, 0.051 * X, 0.038 * Y, 0.003, w, rose)
for s in sides:
    for j in range(7):
        t = j / 6
        z = 1.316 + t * 0.344
        w = torso
        b = V((0.011 * s, 0.147, z))
        q = V((s * (0.174 + 0.061 * t), 0.003, z + 0.013))
        f = V((s * (0.147 - 0.114 * t), -0.123 - t * 0.052, z - 0.049 + 0.047 * t))

        def rib(u):
            return path(
                [
                    b,
                    b + X * s * (0.102 + 0.07 * t) + 0.016 * Z,
                    q,
                    q + 0.117 * F - 0.027 * s * X,
                    f,
                ],
                u,
            )

        tube(
            rib,
            lambda u: (0.016 + 0.006 * sin(pi * u)) * (1 - 0.341 * u),
            w,
            lead,
            29,
            8,
        )
        tube(lambda u: rib(u) + 0.012 * Z, 0.003, w, leaf, 27, 5)
        oval(f, 0.014 * X, 0.021 * Y, 0.02 * Z, black, w)
        bead(f + 0.015 * F, 0.012, w, signal(s))
        barb(f - 0.003 * Z, f - 0.043 * Z - 0.017 * X * s, w, bone, 0.011)
    # Rotating waveforms share a centre and counter-rotate. Separation
    # and radii keep the orbital tracks outside the chamber.
    w = group("Systole" if s > 0 else "Diastole")

    def orbit(a, r=0):
        d = sin(a) * X - cos(a) * Y
        return (
            cage
            + d * (0.282 - 0.016 * s + r)
            + Z * (s * 0.081 + 0.057 * sin(2 * a) + 0.013 * sin(5 * a))
        )

    tube(lambda t: orbit(t * tau), 0.015, w, vine, 99, 8)
    tube(lambda t: orbit(t * tau, 0.012), 0.009, w, cyan, 99, 8)
    for j in range(14):
        a = j * tau / 14
        d = sin(a) * X - cos(a) * Y
        b = orbit(a, 0.022)
        oval(b, 0.012 * X, 0.012 * Y, 0.018 * Z, leaf, w, 10, 6)
        if j % 7 == 0:
            ring(b, 0.042 * (X * cos(a) + Y * sin(a)), 0.042 * Z, 0.006, w, leaf)
            bead(b + 0.01 * d, 0.019, w, cyan)
    # Floating obelisk over each shoulder on insulated roots.
    p = arms[s][0]
    tip = p + V((0.363 * s, 0.206, 0.31))
    w = group(f"Spire.{s}")
    arc(
        [p + 0.048 * Y, p + 0.227 * Y + 0.034 * Z, tip - 0.189 * Z, tip],
        0.038,
        w,
        lead,
        18,
        9,
    )
    for j in range(3):
        b = tip - 0.169 * Z + 0.019 * j * Y
        q = tip + 0.04 * Z + V((s * (0.184 - 0.047 * j), 0.011, 0.192 + 0.139 * j))
        barb(b, q, w, lead, 0.057)
        arc(
            [b + 0.04 * F, b.lerp(q, 0.5) + 0.039 * F, q],
            lambda t: 0.009 * (1.001 - t),
            w,
            signal(s),
            16,
        )
    for i in [1, 2]:
        ring(tip, 0.057 * i * X, 0.057 * i * Z, 0.006, w, signal(s) if i == 1 else leaf)
    oval(tip, 0.052 * X, 0.071 * Y, 0.051 * Z, lead, w)
    bead(tip + 0.062 * F, 0.027, w, signal(s))
    w = group(f"Cable.{s}")
    for j in range(4):
        b = tip + 0.017 * j * Y
        q = b + s * (0.022 + 0.071 * j) * X + 0.191 * Y - Z * (1.291 - 0.167 * j)

        def tendril(t):
            return b.lerp(q, t) + 0.087 * s * X * sin(5 * t) + 0.054 * Y * sin(9 * t)

        tube(tendril, 0.011, w, black, 35)
        tube(lambda t: tendril(t) + 0.009 * F, 0.0023, w, signal(s), 35)
        for u in [0.09, 0.18, 0.27, 0.36, 0.45, 0.54, 0.63, 0.72, 0.81, 0.9]:
            ring(tendril(u), 0.013 * X, 0.013 * Y, 0.004, w, leaf, 11, 4)
        barb(tendril(1), tendril(1) - 0.131 * Z, w, lead, 0.017)


def hip(t, v):
    return section(
        t,
        v,
        [
            (0.007, 0.01, 0.912),
            (0.212, 0.141, 0.987),
            (0.251, 0.185, 1.074),
            (0.172, 0.131, 1.207),
            (0.13, 0.088, 1.29),
            (0.001, 0.001, 1.319),
        ],
    )


grid(26, 41, lambda t, v: (hip(t, v), waist, (v, t)), skin)
for j in range(5):

    def segment(t, v):
        a = tau * v
        return (
            hip(0.31 + 0.105 * j + 0.154 * t, v)
            + (0.042 - 0.027 * t) * (X * sin(a) + F * cos(a))
            - 0.057 * Z * (1 - t) * cos(2 * a)
        )

    grid(9, 48, lambda t, v: (segment(t, v), waist, (v, t)), lead if j % 2 else black)
    tube(lambda t: segment(0.031, t), 0.007, waist, leaf, 51)
    for s in sides:
        bead(segment(0.379, 0.036 * s), 0.014, waist, signal(s))
# Split tattered silk train, worn back from the knees.
for s in sides:
    w = group(f"Tail.{s}")

    def rag(t, u):
        a = s * (0.863 + 0.161 * (1 - t) + (pi - 0.853) * u)
        f = (0.029 * sin(38 * u + 9 * t) + 0.017 * cos(53 * u + 6 * t)) * (1 - 0.61 * t)
        return V(
            (
                (0.274 + 0.24 * (1 - t) + f) * sin(a),
                -(0.201 + 0.292 * (1 - t) + f) * cos(a) + 0.154 * (1 - t),
                1.11
                - (0.616 + 0.227 * u + 0.047 * cos(35 * u) + 0.029 * sin(72 * u))
                * (1 - t),
            )
        )

    grid(33, 72, lambda t, u: (rag(t, u), w, (u, t)), panel)
    for i in [0.028, 0.078, 0.14, 0.251, 0.52, 0.736, 0.915]:
        tube(lambda t: rag(t, i), 0.004, w, leaf if i != 0.078 else signal(s), 29, 5)
    for j in range(10):
        p = rag(0.001, j / 10)
        barb(p, p - 0.064 * Z - 0.016 * X * s, w, lead, 0.016)
    for j in range(4):
        a = s * (0.824 + j * 0.487)
        d = sin(a) * X + F * cos(a)
        p = V((0.241 * d.x, 0.184 * d.y, 1.136))
        q = p + d * (0.201 + 0.072 * j) - Z * (0.146 + 0.09 * j)
        barb(p, q, waist, lead, 0.112)
        oval(p + 0.029 * d, 0.03 * X, 0.034 * Y, 0.032 * Z, vine, waist)
        bead(p + 0.058 * d, 0.017, waist, signal(s))
    p = arms[s][0] + 0.009 * s * X
    w = group(f"Epaulette.{s}")
    oval(p, 0.151 * X, 0.158 * Y, 0.15 * Z, black, w, 29, 17)
    for j in range(4):

        def cap(t, v):
            a = tau * v
            r = 0.105 + 0.015 * j + 0.026 * t
            return p + V(
                (
                    s * 0.034 * j + r * sin(a),
                    -r * cos(a),
                    0.144
                    - 0.047 * j
                    - 0.081 * t
                    - 0.029 * s * sin(a)
                    + 0.017 * sin(4 * a),
                )
            )

        grid(8, 34, lambda t, v: (cap(t, v), w, (t, v)), lead)
        tube(lambda v: cap(0.944, v), 0.006, w, leaf, 39)
        for i in range(13):
            bead(cap(0.759, i / 13), 0.008, w, signal(s) if j == 2 else black)
    for j in range(5):
        b = p + V((0.071 * s, (j - 2) * 0.059, 0.093))
        q = b + V((0.148 * s, 0.029 * (j - 2), 0.142 + 0.083 * sin(j * pi / 4)))
        barb(b, q, w, lead, 0.038)
        bead(b + 0.019 * F, 0.015, w, signal(s))
# The pulse strip clears both knees on the leading step.
w = group("Hem")
for j in range(5):
    r = 0.074 - 0.009 * j
    p = V((0, -0.228 - 0.023 * j, 1.089 - 0.088 * j))
    beam(p + 0.042 * Z, p - 0.045 * Z - 0.022 * Y, r, 0.013, w, black)
    for s in sides:
        b = p + 0.018 * F + 0.008 * Z + 0.811 * r * s * X
        beam(b + 0.026 * Z, b - 0.037 * Z + 0.014 * F, 0.004, 0.005, w, leaf)
    a = p + 0.019 * F
    arc(
        [
            a - 0.673 * r * X,
            a - 0.29 * r * X,
            a + 0.023 * Z,
            a + 0.019 * r * X - 0.017 * Z,
            a + 0.186 * r * X,
            a + 0.664 * r * X,
        ],
        0.0037,
        w,
        signal((-1) ** j),
        17,
    )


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
            + 0.001 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.0009 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), skin)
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
        [0.104, 0.098, 0.092, 0.088, 0.075, 0.083, 0.066, 0.056, 0.055],
        lambda u, v: (v, u),
    )

    def boot(t, v):
        a = tau * v
        q = 1 - 0.535 * t * t
        return h + V(
            (
                0.083 * sin(a) * q,
                -(0.167 * q * cos(a) + 0.069 - 0.04 * t),
                -0.1026 + 0.164 * t - 0.057 * t * max(0, cos(a)),
            )
        )

    grid(11, 34, lambda t, v: (boot(t, v), shoe, (t, v)), black)
    oval(h - 0.068 * Y - 0.094 * Z, 0.082 * X, 0.164 * Y, 0.0084 * Z, lead, shoe, 24, 8)
    for j in [0.041, 0.123, 0.783]:
        tube(lambda t: boot(j, t), 0.004, shoe, leaf, 31)
    oval(h - 0.189 * Y - 0.056 * Z, 0.066 * X, 0.062 * Y, 0.034 * Z, leaf, shoe)
    for j in range(10):
        u = 0.08 + 0.091 * j
        w = lw(u)
        tube(lambda t: leg(u, t), 0.011, w, black if j % 3 else leaf, 24)
        if j % 2:
            bead(leg(u, 0.236), 0.016, w, signal(s))
    oval(k + 0.065 * F, 0.087 * X, 0.059 * F, 0.117 * Z, lead, group(f"Shin.{s}"), 21)
    barb(k + 0.103 * F, k + 0.146 * F + 0.166 * Z, group(f"Shin.{s}"), lead, 0.049)
    ring(k + 0.121 * F, 0.047 * X, 0.061 * Z, 0.006, group(f"Shin.{s}"), leaf)
    bead(k + 0.134 * F, 0.023, group(f"Shin.{s}"), signal(s))
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, armw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.105, 0.089, 0.082, 0.076, 0.061, 0.079, 0.067, 0.046, 0.037],
        lambda t, v: (v, t),
    )
    for fn, weight, beg, end in [
        (sleeve, armw, 0.119, 0.473),
        (sleeve, armw, 0.545, 0.997),
        (leg, lw, 0.081, 0.426),
        (leg, lw, 0.553, 0.986),
    ]:
        for j in range(5):
            u = beg + (end - beg) * j / 5
            v = min(end, beg + (end - beg) * (j + 1.303) / 5)

            def lamella(t, z):
                r = u + (v - u) * t
                p = fn(r, z)
                return p + 0.012 * (1.021 - t) * (p - fn(r, z + 0.5)).normalized()

            grid(
                6,
                24,
                lambda t, z: (lamella(t, z), weight(u + (v - u) * t), (t, z)),
                lead if j % 2 else black,
            )
            tube(
                lambda z: lamella(0.129, z),
                0.0039,
                weight(u),
                signal(s) if j in [1, 4] else leaf,
                24,
            )
            for i in range(6):
                bead(lamella(0.424, i / 6), 0.0052, weight(u), leaf)
    for j in range(3):
        p = k.lerp(h, 0.096 + j * 0.227) + 0.052 * s * X
        barb(p, p + 0.088 * s * X + 0.11 * Z, group(lower), lead, 0.033)


def finger(pts, w, r=0.012):
    arc(pts, lambda t: r * (1.124 - 0.29 * t), w, lead, 15, 7)
    for p in pts[1:-1]:
        bead(p, r * 1.123, w, leaf)
    p = pts[-1]
    barb(p, p + 0.033 * (p - pts[-2]).normalized() + 0.014 * F, w, bone, 0.009)


w = group("Hand.-1")
oval(grip + 0.04 * Y - 0.026 * X, 0.046 * X, 0.059 * Y, 0.063 * Z, lead, w)
for j in range(4):
    p = grip + (0.036 - 0.023 * j) * Z
    finger(
        [
            p - 0.04 * X + 0.026 * Y,
            p - 0.051 * X + 0.016 * F,
            p - 0.011 * X + 0.043 * F,
            p + 0.019 * X + 0.03 * F,
            p + 0.032 * X + 0.007 * F,
        ],
        w,
        0.0135 - 0.00063 * j,
    )
finger(
    [
        grip + 0.068 * Y,
        grip + 0.043 * Y + 0.036 * X,
        grip + 0.044 * X + 0.043 * Z,
        grip + 0.023 * X + 0.031 * F + 0.049 * Z,
    ],
    w,
    0.016,
)
p = arms[1][2]
w = group("Hand.1")
oval(p + 0.059 * F - 0.016 * Z, 0.059 * X, 0.081 * F, 0.043 * Z, lead, w)
for j in range(4):
    b = p + 0.086 * F + (0.043 - 0.027 * j) * X
    d = (1.5 - j) * 0.017 * X
    finger(
        [
            b,
            b + 0.059 * F + d + 0.029 * Z,
            b + 0.113 * F + 1.53 * d - 0.005 * Z,
            b + 0.127 * F + 1.831 * d - 0.054 * Z,
        ],
        w,
        0.014 - j * 0.00091,
    )
    bead(b + 0.029 * Z, 0.012, w, rose)
finger(
    [
        p + 0.021 * F,
        p + 0.067 * F - 0.061 * X,
        p + 0.114 * F - 0.091 * X - 0.052 * Z,
        p + 0.158 * F - 0.092 * X - 0.086 * Z,
    ],
    w,
    0.019,
)

# A sealed mechanical vial with a beating carmine core.
w = group("Vial")
c = grip + 0.173 * Z
tube(lambda t: grip + (0.111 * t - 0.081) * Z, 0.026, w, black, 9, 14)
for s in sides:
    b = c + 0.117 * s * Z
    oval(b, 0.064 * X, 0.064 * Y, 0.037 * Z, lead, w, 21, 13)
    for j in range(3):
        r = 0.056 - 0.01 * j
        ring(
            b + 0.014 * s * j * Z, r * X, r * Y, 0.005, w, signal(s) if j == 1 else leaf
        )
    if s > 0:
        barb(b, b + 0.127 * Z, w, leaf, 0.037)
for j in range(9):
    a = tau * j / 9 + 0.31
    d = sin(a) * X + cos(a) * Y
    arc(
        [c - 0.118 * Z + 0.037 * d, c + 0.085 * d, c + 0.118 * Z + 0.037 * d],
        0.005,
        w,
        leaf,
        18,
    )
    bead(c + 0.085 * d, 0.008, w, cyan)
for j in range(3):
    r = 0.078 + 0.012 * sin(pi * j / 2)
    ring(c + 0.047 * (j - 1) * Z, r * X, r * Y, 0.0026, w, cyan)
w = group("Heart")
for s in sides:
    oval(
        c + 0.021 * X * s + 0.011 * Z, 0.035 * X, 0.039 * Y, 0.055 * Z, rose, w, 21, 14
    )
    arc([c + 0.079 * Z, c + 0.029 * s * X + 0.048 * Z, c], 0.009, w, glass, 16)
barb(c, c - 0.084 * Z, w, rose, 0.047)
# She returns one pulse too many. The echo opens from the empty hand.
w = group("Ripple")
for j in range(7):
    c = talon + F * (0.256 + 0.294 * j)
    r = 0.103 + 0.049 * j + 0.117 * sin(pi * j / 6)

    def wave(t):
        a = t * tau + 0.37 * j
        return (
            c
            + (sin(a) * X + cos(a) * Z) * (r + 0.025 * sin(13 * a))
            + 0.036 * F * cos(4 * a)
        )

    tube(wave, 0.008, w, rose if j % 2 else cyan, 103, 6)
    for i in range(6):
        p = wave(i / 6)
        tube(lambda t: p + 0.147 * F * t, 0.006, w, cyan if j % 2 else rose, 6)
    if j:
        tube(
            lambda t: c
            + 0.27 * t * Y
            + Z * (0.041 * sin(t * tau * 2) * sin(t * pi) + 0.078 * sin(t * pi) ** 7),
            0.009,
            w,
            rose,
            24,
        )
mesh.finish("The missing beat")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.041 * step * cos(p)
            - 0.055 * inhale
            + 0.037 * vent
            + 0.041 * hit,
            -0.008 * breath + 0.089 * inhale - 0.11 * vent + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.052 * vent
            - 0.054 * back
            - 0.057 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.206 * step * cos(phase) * F + 0.12 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    key("Hem", Q(X, -max(0, clearance - 0.095) * 1.58))
    turn = Q(
        Z,
        0.033 * breath
        - 0.116 * step * sin(p)
        + 0.337 * inhale
        - 0.497 * vent
        - 0.217 * hit
        + 0.295 * trace,
    ) @ Q(
        X,
        0.019 * sin(p)
        + 0.087 * step
        - 0.124 * inhale
        + 0.193 * vent
        - 0.253 * hit
        + 0.153 * back
        - 0.147 * trace
        + 0.361 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(Z, 0.041 + 0.068 * breath + 0.237 * inhale - 0.319 * vent + 0.41 * trace)
        @ Q(
            X,
            -0.081
            + 0.046 * cos(p)
            + 0.169 * inhale
            + 0.17 * vent
            + 0.54 * bow
            - 0.16 * trace
            - 0.13 * hit,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            -0.031
            - 0.037 * breath
            - 0.159 * inhale
            - 0.49 * vent
            - 0.341 * trace
            - 0.36 * kneel
            - 0.271 * hit,
        ),
    )
    key(
        "Systole", Q(Z, p + 0.332 * breath + 1.27 * inhale + 2.714 * vent + 1.4 * trace)
    )
    key(
        "Diastole",
        Q(Z, -p - 0.175 * sin(2 * p) - 0.731 * inhale - 1.691 * vent - 1.994 * trace),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Temple.{s}",
            Q(
                Y,
                -s
                * (
                    0.049 * sin(2 * p)
                    + 0.265 * step
                    + 0.17 * vent
                    + 0.111 * hit
                    + 0.252 * trace
                ),
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.024
                    + 0.021 * sin(p + s)
                    + 0.149 * step
                    + 0.179 * kneel
                    + 0.097 * hit
                    + 0.137 * vent
                    + 0.066 * inhale
                ),
            )
            @ Q(X, 0.034 + 0.023 * cos(2 * p + s) - 0.063 * step - 0.018 * vent),
        )
        key(
            f"Spire.{s}",
            Q(
                Y,
                -s
                * (
                    0.045 * breath
                    - 0.063 * inhale
                    + 0.294 * trace
                    - 0.167 * vent
                    - 0.254 * kneel
                ),
            )
            @ Q(X, 0.036 * cos(p) + 0.163 * step),
        )
        key(
            f"Cable.{s}",
            Q(
                Y,
                -s
                * (
                    0.081
                    + 0.074 * cos(p)
                    - 0.183 * inhale
                    + 0.367 * vent
                    + 0.311 * hit
                    - 0.179 * trace
                ),
            )
            @ Q(
                X, -0.193 - 0.097 * breath - 0.213 * step - 0.179 * vent - 0.379 * kneel
            ),
        )
        key(
            f"Epaulette.{s}",
            Q(
                X,
                0.049 * breath
                + 0.162 * inhale
                + 0.211 * vent
                + 0.197 * trace
                - 0.274 * hit,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            disp = V(
                (
                    -0.029 * breath
                    - 0.031 * step
                    - 0.063 * inhale
                    - 0.196 * vent
                    + 0.111 * hit
                    + 0.379 * trace,
                    -0.033 * breath
                    + 0.082 * step * sin(p)
                    + 0.08 * inhale
                    + 0.061 * vent
                    + 0.119 * hit
                    + 0.092 * trace,
                    0.041 * breath
                    + 0.019 * step
                    + 0.491 * inhale
                    + 0.194 * sweep
                    - 0.063 * vent
                    - 0.217 * hit
                    + 0.596 * trace
                    - 0.293 * kneel,
                )
            )
            hand = Q(
                Y, -0.043 * breath - 0.113 * inhale - 0.326 * vent + 0.181 * trace
            ) @ Q(
                X,
                0.026 * breath
                - 0.079 * step * cos(p)
                + 0.219 * inhale
                - 0.079 * vent
                - 0.112 * hit
                - 0.303 * trace
                - 0.316 * kneel,
            )
        else:
            disp = V(
                (
                    0.027 * breath
                    + 0.041 * step
                    + 0.348 * inhale
                    - 0.392 * vent
                    + 0.117 * hit
                    + 0.089 * trace,
                    -0.028 * breath
                    + 0.121 * step * cos(p)
                    - 0.058 * inhale
                    - 0.121 * sweep
                    - 0.84 * vent
                    - 0.209 * back
                    - 0.317 * listen
                    - 0.232 * kneel,
                    0.024 * breath
                    + 0.041 * step
                    + 0.513 * inhale
                    + 0.196 * sweep
                    + 0.522 * vent
                    + 0.134 * hit
                    + 0.137 * back
                    + 0.71 * listen
                    + 0.098 * kneel,
                )
            )
            hand = Q(Z, -0.061 + 0.47 * inhale - 0.149 * vent - 0.343 * trace) @ Q(
                X,
                0.171
                + 0.051 * breath
                + 0.076 * step
                - 0.943 * inhale
                - 0.383 * vent
                - 0.192 * hit
                - 0.128 * back
                - 1.14 * listen
                - 0.511 * kneel,
            )
        target = h + disp
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.862 * X + 0.53 * Y - 0.711 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        if s < 0:
            key("Vial", Q())
            key("Heart", Q(Y, breath * 0.191))
            scale = 0.692 + 0.223 * cos(5 * p) + 0.184 * inhale + 0.336 * vent
            b = rig.pose.bones["Heart"]
        else:
            key("Ripple", hand.inverted())
            scale = 0.0001 + cue(39, 49, 49.01, 59)
            b = rig.pose.bones["Ripple"]
        b.scale = V((1, 1, 1)) * scale
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
