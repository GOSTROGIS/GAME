"""Sable Trine • Keeper of the blue return. Blender 4.3 -- model.glb."""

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
    "Sable Trine", bpy.data.armatures.new("The Black Signal")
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
rng = random.Random(66903)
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
    hip = V((s * 0.146, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.193, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.233, 0, 1.703))
    elbow = V((s * 0.389, -0.024, 1.329))
    wrist = V((s * 0.493, -0.167, 1.063)) if s < 0 else V((0.543, -0.297, 1.409))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
eye = head + V((0, -0.073, 0.031))
joint("Lens", eye, eye - 0.071 * Y, "Head")
joint("Jaw", head - 0.046 * Z, head - 0.121 * Z, "Head")
for i in range(3):
    p = head + Z * (0.069 + 0.046 * i)
    joint(f"Arc.{i}", p, p + 0.116 * Z, "Head")
grip = arms[1][2] - 0.093 * Y
palm = arms[-1][2] - 0.093 * Y
joint("Scepter", grip, grip + 0.556 * Z, "Hand.1")
joint("Shard", grip + 0.214 * Z, grip + 0.661 * Z, "Scepter")
joint("Rain", palm + 0.059 * Z, palm + 0.361 * Z, "Hand.-1")
for i in range(5):
    p = palm + 0.039 * (i - 2) * X - 0.038 * Y
    joint(f"Talon.{i}", p, p + 0.136 * Z, "Hand.-1")
for s in sides:
    p = arms[s][0]
    joint(f"Wire.{s}", p, p + 0.161 * s * X, "Chest")
    p = root + 0.166 * s * X
    joint(f"Pennant.{s}", p, p - 0.716 * Z + 0.217 * s * X, "Root")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/black_signal/sable_trine.png"
if not source.exists():
    source = base / source.name
panel = mesh.front = paint("Mirror theatre", source)
texture = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
texture.scale(640, 960)
texture.pack()


def uv(x, y):
    return x / 1024, 1 - y / 1536


def finish(name, rgb, metal=0, rough=0.486, glow=0):
    m = material(name, rgb)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = glow
    return m


jet = finish("Vacant sky", (0.021, 0.021, 0.037), 0.761, 0.159)
black = finish("Ash wool", (0.021, 0.012, 0.019))
mail = finish("Funeral iron", (0.041, 0.036, 0.059), 0.639, 0.341)
edge = finish("Pale pewter", (0.241, 0.227, 0.249), 0.737, 0.274)
seam = finish("Unpicked seam", (0.211, 0.039, 0.068), 0.233, 0.487)
plum = finish("Damson", (0.136, 0.013, 0.043))
pink = finish("Rose wire", (0.923, 0.009, 0.257), 0.319, 0.217, 1.511)
violet = finish("Blue return", (0.004, 0.721, 0.927), 0.137, 0.246, 1.479)
frost = finish("Cold glass", (0.041, 0.176, 0.213), 0.413, 0.267)
mist = finish("Last breath", (0.284, 0.624, 0.701), 0.219, 0.331, 0.349)
bone = finish("Salt porcelain", (0.573, 0.527, 0.481), 0.131, 0.359)
iris = finish("Aquifer", (0.018, 0.276, 0.359), 0.161, 0.133, 0.673)
pupil = finish("Oculus", (0.001, 0.001, 0.003), 0.19, 0.349)
rain = finish("Cistern", (0.116, 0.934, 0.979), 0.19, 0.091, 2.741)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


w = group("Head")
oval(head, 0.104 * X, 0.091 * Y, 0.111 * Z, bone, w, 31, 19)
oval(head - 0.039 * Z - 0.027 * Y, 0.097 * X, 0.079 * Y, 0.063 * Z, black, w, 27, 15)
ring(eye, 0.081 * X, 0.066 * Z, 0.014, w, jet, 41, 7)
ring(eye - 0.013 * Y, 0.076 * X, 0.063 * Z, 0.003, w, edge, 51)
for s in sides:
    arc(
        [
            head - 0.114 * Z - 0.087 * Y,
            head + V((s * 0.103, -0.061, -0.017)),
            eye + 0.087 * s * X,
            head + 0.099 * Z,
        ],
        0.014,
        w,
        bone,
        21,
    )
    for j in range(5):
        c = head + 0.079 * s * X + (0.047 - 0.021 * j) * Z
        d = c + V((s * (0.169 - 0.017 * j), 0.067, 0.101 - 0.019 * j))
        arc(
            [c, c + 0.036 * s * X - 0.016 * Z, d - 0.044 * s * X, d],
            lambda t: 0.016 * (1 - t),
            w,
            jet,
            19,
        )
        p = c.lerp(d, 0.57)
        arc([p, p - 0.039 * Z + 0.041 * s * X], lambda t: 0.009 * (1 - t), w, mail, 6)
    for j in range(4):
        p = head + s * (0.084 + 0.017 * j) * X - 0.031 * Z
        arc(
            [p, p - 0.177 * Z + 0.041 * Y, p - 0.216 * Z + 0.019 * s * X],
            lambda t: 0.004 * (1 - t),
            w,
            jet,
            11,
        )
        bead(p - 0.216 * Z + 0.019 * s * X, 0.005, w, iris)
w = group("Lens")
oval(eye, 0.071 * X, 0.051 * Y, 0.063 * Z, iris, w, 31, 21)
for i in range(49):
    a = i * tau / 49
    d = X * sin(a) + Z * cos(a)
    arc(
        [
            eye + d * 0.016 - 0.051 * Y,
            eye + d * 0.041 - 0.041 * Y,
            eye + d * 0.061 - 0.021 * Y,
        ],
        lambda t: 0.0017 * sin(pi * t),
        w,
        violet if i % 3 else frost,
        11,
        4,
    )
c = eye - 0.053 * Y
oval(c, 0.019 * X, 0.002 * Y, 0.019 * Z, pupil, w, 21, 7)
for j in range(8):
    d = sin(j * tau / 8) * X + cos(j * tau / 8) * Z
    arc(
        [c, c + d * 0.026 + 0.002 * Y, c + d * 0.049 + 0.014 * Y],
        lambda t: 0.011 * (1 - t),
        w,
        pupil,
        13,
        5,
    )
bead(c + 0.039 * Z - 0.016 * X + 0.006 * Y, 0.004, w, rain)
for i in range(3):
    w = group(f"Arc.{i}")

    def moon(t):
        a = (t - 0.5) * pi
        return head + V(
            (
                (0.241 - 0.037 * i) * sin(a),
                0.019 + 0.011 * i,
                0.179 + 0.051 * i - 0.139 * cos(a),
            )
        )

    tube(moon, lambda t: 0.011 * sin(pi * t) ** 0.531, w, violet, 41)
    tube(
        lambda t: moon(t) - 0.006 * Y,
        lambda t: 0.004 * sin(pi * t) ** 0.41,
        w,
        rain,
        51,
        5,
    )
w = group("Jaw")
arc(
    [
        head
        + V(
            (
                sin(a * 0.151) * 0.094,
                -0.091 + 0.039 * abs(a) / 9,
                -0.119 + 0.083 * (a / 9) ** 2,
            )
        )
        for a in range(-9, 10)
    ],
    0.013,
    w,
    bone,
    33,
)
for j in range(-6, 7):
    c = head + V(
        (j * 0.013, -0.109 + 0.037 * (j / 7) ** 2, -0.039 + 0.031 * (j / 7) ** 2)
    )
    r = c - (0.071 - 0.034 * (j / 7) ** 2) * Z
    arc(
        [c, c - 0.037 * Z - 0.009 * Y, c - 0.067 * Z],
        lambda t: 0.007 * (1 - t),
        group("Head"),
        edge if j % 2 else jet,
        9,
    )
    arc(
        [r, r + 0.024 * Z - 0.011 * Y, r + 0.051 * Z],
        lambda t: 0.006 * (1 - t),
        w,
        jet,
        9,
    )

for j in range(12):
    p = head - (0.077 + 0.015 * j) * Z
    w = group("Chest")
    ring(p, 0.054 * X, 0.051 * Y, 0.011, w, jet)
    ring(p, 0.056 * X, 0.056 * Y, 0.003, w, edge)


# Incised back plates lead the throat into fluting on both faces of the shell.
def suit(t, a):
    r = mesh.smooth([0.209, 0.177, 0.121, 0.129, 0.147, 0.209, 0.214, 0.081], 7 * t)
    d = mesh.smooth([0.162, 0.123, 0.107, 0.111, 0.119, 0.146, 0.111, 0.074], 7 * t)
    f = 0.011 * sin(19 * a - 3 * t)
    return V(
        (
            (r + f) * sin(a),
            -(d + f) * cos(a),
            1.013 + 0.737 * t - 0.079 * cos(a) * sin(pi * t),
        )
    )


def torso(t):
    return mix("Root", "Chest", ease((t - 0.103) / 0.267))


grid(
    28,
    91,
    lambda t, v: (
        suit(t, tau * v),
        torso(t),
        uv(579 + 24 * sin(v * tau), 512 - 139 * t),
    ),
    panel,
)
for j in range(26):
    a = j * tau / 26
    tube(
        lambda t: suit(t, a + 0.203 * t),
        0.006,
        torso,
        edge if j % 5 == 0 else jet,
        26,
        5,
    )
for j in range(4):
    t = 0.071 + 0.081 * j
    tube(lambda v: suit(t, tau * v), 0.011, torso(t), mail, 59)
for j in range(11):
    p = suit(0.871 - 0.063 * j, pi)
    oval(p, 0.047 * X, 0.041 * Y, 0.057 * Z, mail, torso(0.871 - 0.063 * j), 6, 5)
    bead(p + 0.039 * Y, 0.009, torso(0.871 - 0.063 * j), pink if j % 2 else iris)
for s in sides:
    for i in range(4):
        p = suit(0.572 + 0.056 * i, s * 0.689)
        w = group("Chest")

        def scale(t, v):
            return p + V(
                (
                    s * (0.171 * v - 0.091 + 0.029 * sin(t * pi)),
                    -0.039 - 0.049 * sin(v * pi) - 0.044 * t * t,
                    -0.124 + 0.167 * t + 0.19 * v - 0.031 * sin(pi * v),
                )
            )

        grid(13, 21, lambda t, v: (scale(t, v), w, (v, t)), mail, s < 0)
        tube(lambda v: scale(1, v), 0.006, w, edge, 21)
        tube(lambda t: scale(t, 0.316), 0.004, w, jet, 15)
    w = group("Pennant." + str(s))
    for j in range(6 if s < 0 else 4):
        p = V((s * (0.084 + 0.027 * j), -0.147 + 0.061 * j, 1.173))
        q = V(
            (
                s * rand(0.291, 0.881 if s < 0 else 0.486),
                rand(0.186, 0.513),
                rand(0.264, 0.594),
            )
        )

        def streamer(t, v):
            return p.lerp(q, t) + V(
                (
                    0.058 * (2 * v - 1) + 0.047 * sin(16 * t + j),
                    0.047 * sin(t * 11 + j) + 0.073 * v,
                    0.111 * sin(v * 9 + j) * t * t,
                )
            )

        grid(
            29,
            11,
            lambda t, v: (streamer(t, v), w, uv(121 + 93 * v, 990 + t * 269)),
            panel,
        )
        tube(lambda t: streamer(t, 0.031), 0.003, w, edge if j % 3 else plum, 28, 4)
w = group("Hem")
for i in range(3):
    for s in sides:
        p = V((s * 0.116, -0.011, 1.241 - i * 0.067))

        def fin(t, v):
            a = v * 2.647
            return p + V(
                (
                    s * (0.034 + 0.229 * t) * sin(a),
                    -(0.076 + 0.127 * t) * cos(a),
                    -0.151 * t - 0.121 * t * sin(a) ** 2,
                )
            )

        grid(11, 21, lambda t, v: (fin(t, v), w, (t, v)), jet)
        tube(lambda v: fin(1, v), 0.004, w, edge, 21)
        tube(lambda t: fin(t, 0.569), 0.006, w, edge, 11)
for s in sides:
    for j in range(8 if s < 0 else 4):
        p = V((s * (0.017 + 0.029 * j), -0.161 + 0.013 * j, 1.171))
        q = V(
            (
                -0.084 + s * (0.157 + 0.071 * j),
                -0.267 + 0.074 * j,
                0.254 + 0.153 * abs(cos(7.46 * j)),
            )
        )

        def fray(t, v):
            return p.lerp(q, t) + V(
                (
                    0.071 * (2 * v - 1) + 0.061 * sin(11 * t + j),
                    0.047 * cos(9 * t + j) + 0.051 * v,
                    0.084 * sin(v * 6 + t * 9 + j) * t * t,
                )
            )

        def wave(t):
            return mix("Hem", f"Pennant.{s}", ease(t / 0.579))

        grid(
            27,
            11,
            lambda t, v: (fray(t, v), wave(t), uv(103 + 143 * v, 981 + 217 * t)),
            panel,
        )
        tube(lambda t: fray(t, 0.09), 0.003, wave, jet if j % 2 else seam, 22, 4)
    for i in range(4):
        d = s * (0.423 + 0.089 * i)

        def cable(t):
            return path(
                [
                    V((s * 0.11, 0.113, 1.59)),
                    V((d, 0.27, 1.396)),
                    V((d * 0.5, 0.419, 1.063)),
                    V((0.131 * s, 0.199, 0.947)),
                ],
                t,
            ) + V((0.016 * sin(19 * t), 0.031 * cos(11 * t), 0.061 * sin(t * 13 + i)))

        tube(
            cable,
            0.0034,
            lambda t: mix("Chest", f"Pennant.{s}", ease(t)),
            pink if i % 3 else violet,
            41,
            4,
        )
    for j in range(3):
        p = legs[s][1] - 0.074 * Y + 0.011 * Z - 0.061 * j * Z
        w = group(f"Shin.{s}")
        oval(p, 0.096 * X, 0.039 * Y, 0.111 * Z, mail, w, 6, 6)
        arc(
            [p + 0.077 * X, p - 0.043 * Y - 0.119 * Z, p - 0.077 * X],
            0.005,
            w,
            edge,
            16,
        )
w = group("Head")
for j in range(11):
    a = 0.186 * (j - 5)
    p = head + 0.084 * Z + 0.044 * Y
    q = head + V((0.081 * sin(a), 0.096 * cos(a), -0.009))
    arc(
        [p, q + 0.044 * Z, q, q - 0.056 * Z, head - 0.097 * Z + 0.059 * Y],
        0.006,
        w,
        mail if j % 3 else edge,
        19,
    )
for j in range(6):
    bead(head + 0.091 * Y + (0.06 - j * 0.019) * Z, 0.008, w, iris if j % 2 else jet)


def plate_limb(q, k, r, w, leg=False, bare=False):
    d = (k - q).normalized()
    u = d.cross(Y).normalized()
    v = d.cross(u)

    def skin(t, b):
        a = tau * b
        width = (1.041 - 0.397 * t + 0.109 * cos(11 * t)) * r
        return q.lerp(k, t) + width * (cos(a) * u + sin(a) * v)

    grid(
        19,
        18,
        lambda t, b: (skin(t, b), w, uv(311 + 14 * sin(b * tau), 264 + 181 * t)),
        panel if bare else mail,
    )
    for i in range(4 if leg else 2):
        t = 0.147 + 0.211 * i
        tube(lambda b: skin(t, b), 0.006, w, edge, 18, 6)
    if not bare:
        for j in [1, 5, 9, 13]:
            tube(lambda t: skin(t, j / 14), 0.004, w, plum if leg else violet, 21, 5)
    bead(q, r * 0.861, w, mail)
    bead(k, r * 0.627, w, jet)


for s in sides:
    a, k, h = legs[s]
    plate_limb(a, k, 0.091, group(f"Thigh.{s}"), True)
    plate_limb(k, h, 0.071, group(f"Shin.{s}"), True)
    w = group(f"Foot.{s}")
    oval(h - 0.067 * Z - 0.047 * Y, 0.071 * X, 0.229 * Y, 0.044 * Z, jet, w, 24, 12)
    oval(h - 0.021 * Y - 0.039 * Z, 0.066 * X, 0.169 * Y, 0.067 * Z, mail, w, 24, 12)
    for i in range(4):
        p = h - 0.049 * i * Y - 0.017 * Z
        arc(
            [p - 0.079 * X - 0.043 * Z, p + 0.031 * Z, p + 0.079 * X - 0.043 * Z],
            0.009,
            w,
            edge,
        )
    a, k, h = arms[s]
    plate_limb(a, k, 0.073, group(f"Arm.{s}"), bare=True)
    plate_limb(k, h, 0.067, group(f"Forearm.{s}"))
    w = group(f"Arm.{s}")
    for i in range(3):
        p = a - 0.059 * i * Z + s * 0.019 * i * X
        r = 0.129 - 0.018 * i
        oval(p, r * X, r * Y, 0.081 * Z, mail, w, 21, 12)
        ring(p, r * X, r * Y, 0.009, w, edge)
        for j in range(6):
            d = V((sin(j * 1.047), cos(j * 1.047), 0.366))
            arc(
                [p + d * r * 0.871, p + d * (r + 0.113 - 0.024 * i)],
                lambda t: 0.021 * (1 - t),
                w,
                edge,
                7,
            )
    for i in range(4):
        c = k.lerp(h, 0.173 + 0.239 * i)
        ring(c, 0.066 * X, 0.066 * Y, 0.009, group(f"Forearm.{s}"), edge)
    w = group(f"Wire.{s}")
    for j in range(4):
        c = V((s * 0.144, -0.081 + 0.029 * j, 1.649 + 0.027 * j))
        q = V((s * 0.304, -0.083 + 0.043 * j, 1.701))
        arc(
            [
                c,
                c - 0.081 * Y - 0.096 * Z,
                q - 0.113 * Y - 0.071 * Z,
                q - 0.103 * Y + 0.103 * Z,
                c + 0.061 * Y + 0.113 * Z,
                c,
            ],
            0.006,
            w,
            pink if j % 2 else frost,
            29,
            6,
        )
        end = k + 0.011 * j * Z
        tube(
            lambda t: q.lerp(end, t) + (0.101 * s * X + 0.031 * j * Y) * sin(pi * t),
            0.005,
            lambda t: mix(f"Wire.{s}", f"Forearm.{s}", ease(t)),
            frost if j % 2 else pink,
            21,
            5,
        )
    w = group(f"Hand.{s}")
    c = grip if s > 0 else palm
    arc([h, c], 0.035, w, mail)
    if s < 0:
        oval(c, 0.091 * X, 0.069 * Y, 0.024 * Z, jet, w, 19, 9)
        for j in range(5):
            p = palm + 0.039 * (j - 2) * X - 0.038 * Y
            d = V(((j - 2) * 0.018, -0.031, 0.071))
            v = group(f"Talon.{j}")
            arc([p, p + d, p + d * 2 + 0.024 * Y], 0.012, v, jet, 13)
            for i in (0, 1, 2):
                bead(p + i * d, 0.016, v, edge)
            q = p + d * 2 + 0.024 * Y
            arc(
                [q, q + 0.046 * Z, q + 0.061 * Z + 0.051 * Y],
                lambda t: 0.014 * (1 - t),
                v,
                jet,
                11,
            )
    else:
        for j in range(4):
            q = c + Z * (j - 1.5) * 0.026
            arc(
                [
                    q - 0.027 * X + 0.037 * Y,
                    q - 0.039 * X,
                    q - 0.035 * Y,
                    q + 0.031 * X - 0.019 * Y,
                    q + 0.019 * Y + 0.029 * X,
                ],
                0.013,
                w,
                mail,
                15,
            )
            bead(q - 0.031 * Y, 0.011, w, edge)
        arc(
            [h + 0.023 * X, c + 0.041 * X + 0.031 * Z, c - 0.014 * Y + 0.057 * Z],
            0.014,
            w,
            jet,
        )

w = group("Rain")
for j in range(17):
    p = palm + V((rand(-0.097, 0.096), rand(-0.069, 0.077), rand(0.133, 0.424)))
    bead(p, 0.011, w, iris)
    arc([p, p + 0.061 * Z], lambda t: 0.007 * (1 - t), w, violet, 7)
w = group("Scepter")
arc([grip - 1.231 * Z, grip + 0.241 * Z], 0.014, w, jet)
for j in range(6):
    p = grip + (0.143 - 0.241 * j) * Z
    ring(p, 0.021 * X, 0.021 * Y, 0.006, w, edge, 17)
    ring(p - 0.014 * Z, 0.019 * X, 0.019 * Y, 0.003, w, seam, 17)
arc([grip - 1.061 * Z, grip - 1.266 * Z], lambda t: 0.029 * (1 - t), w, mail)
for s in sides:
    arc(
        [
            grip + 0.121 * Z,
            grip + 0.213 * Z + 0.031 * s * X,
            grip + 0.267 * Z + 0.081 * s * X,
        ],
        lambda t: 0.021 * (1 - t),
        w,
        mail,
        16,
    )
w = group("Shard")
d = grip + 0.447 * Z
for s in sides:
    c = d + 0.111 * s * X
    for j in sides:
        p = d + 0.229 * j * Z
        q = p.lerp(c, 0.5)
        direction = (c - p).normalized()
        axis = direction.cross(Y)
        oval(q, 0.039 * axis, 0.043 * Y, 0.151 * direction, plum, w, 5, 4)
        for i in range(4):
            u = i * tau / 4
            arc(
                [p, q + 0.033 * axis * sin(u) + 0.039 * Y * cos(u), c],
                0.005,
                w,
                pink,
                13,
                5,
            )
for j in range(17):
    a = tau * j / 17
    p = d + V((0.167 * sin(a), 0.079 * cos(a * 3), 0.203 * cos(a)))
    oval(p, 0.009 * X, 0.009 * Y, 0.029 * Z, pink, w, 5, 4)

mesh.finish("Blue return")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(3, 19, 26, 46)
    focus = cue(11, 30, 36, 49)
    cast = cue(34, 50, 50.01, 81)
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
            - 0.043 * cast
            - 0.046 * hit
            - 0.069 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.208 * cos(phase) * F + 0.086 * swing**2 * Z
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
        + 0.263 * gather
        - 0.191 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.197 * cast
        + 0.034 * step
        - 0.198 * hit
        + 0.091 * return_to_stance
        + 0.309 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Y,
            -0.136
            + 0.079 * breath
            - 0.269 * gather
            + 0.226 * cast
            + 0.319 * hit
            - 0.233 * examine
            + 0.306 * bow,
        )
        @ Q(
            X,
            -0.101
            + 0.083 * sin(p)
            - 0.131 * focus
            + 0.193 * cast
            - 0.174 * hit
            - 0.117 * exchange
            + 0.271 * bow,
        ),
    )
    key(
        "Lens",
        Q(
            Z,
            0.156 * sin(p)
            + 0.161 * step
            + 0.321 * gather
            - 0.211 * cast
            + 0.319 * hit
            - 0.431 * examine
            + 0.163 * bow,
        )
        @ Q(
            X,
            0.059 * cos(p)
            + 0.141 * focus
            - 0.177 * cast
            - 0.279 * hit
            + 0.316 * exchange
            - 0.169 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.051
            + 0.041 * breath
            + 0.181 * gather
            + 0.417 * cast
            + 0.281 * hit
            + 0.253 * examine
            - 0.137 * bow,
        ),
    )
    for i in range(3):
        phase = p + i * 1.327
        key(
            f"Arc.{i}",
            Q(
                Z,
                0.064 * sin(phase)
                + 0.114 * step
                - 0.263 * gather
                + 0.337 * cast
                - 0.291 * hit
                + 0.437 * exchange
                - 0.244 * bow,
            )
            @ Q(
                Y,
                (i - 1)
                * (
                    0.061 * cos(phase)
                    + 0.184 * focus
                    - 0.248 * cast
                    + 0.221 * hit
                    - 0.371 * exchange
                    + 0.237 * bow
                ),
            ),
        )
    key("Scepter", Q())
    key(
        "Shard",
        Q(
            Z,
            0.439 * sin(p)
            + 0.691 * step * cos(p)
            + 1.467 * gather
            - 1.333 * cast
            + 0.729 * hit
            + 1.761 * examine
            - 0.419 * bow,
        ),
        Z
        * (
            0.031 * breath
            + 0.119 * gather
            + 0.294 * cast
            + 0.069 * hit
            + 0.171 * exchange
        ),
    )
    key(
        "Rain",
        Q(
            Z,
            0.217 * sin(p)
            - 0.239 * step
            + 0.676 * gather
            - 0.513 * cast
            + 0.671 * hit
            - 0.801 * examine
            + 0.316 * bow,
        ),
        Z
        * (
            0.039 * breath
            + 0.176 * gather
            + 0.353 * cast
            + 0.081 * hit
            + 0.119 * exchange
        ),
    )
    for i in range(5):
        phase = p + i * 0.917
        key(
            f"Talon.{i}",
            Q(
                X,
                0.151 * sin(phase)
                + 0.171 * step
                + 0.571 * gather
                - 0.891 * cast
                + 0.419 * hit
                + 0.316 * examine
                + 0.494 * bow,
            ),
        )
    for s, (a, k, h) in arms.items():
        phase = p + 0.821 * s
        key(
            f"Wire.{s}",
            Q(
                Y,
                -s
                * (
                    0.083 * sin(phase)
                    + 0.157 * step
                    + 0.139 * gather
                    + 0.317 * cast
                    + 0.247 * hit
                    + 0.519 * examine
                    - 0.061 * bow
                ),
            ),
        )
        key(
            f"Pennant.{s}",
            Q(
                Y,
                -s
                * (
                    0.089
                    + 0.063 * sin(phase)
                    + 0.121 * step
                    + 0.176 * focus
                    + 0.214 * cast
                    + 0.176 * hit
                    + 0.216 * exchange
                    + 0.073 * bow
                ),
            )
            @ Q(
                X,
                0.061
                + 0.086 * cos(phase)
                + 0.173 * step
                + 0.214 * gather
                + 0.369 * cast
                + 0.073 * hit
                + 0.113 * examine,
            ),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            target = V(
                (
                    0.561
                    + 0.029 * sin(p)
                    - 0.319 * cast
                    + 0.131 * hit
                    - 0.111 * examine,
                    -0.341
                    + 0.093 * step * cos(p)
                    + 0.211 * gather
                    - 0.596 * cast
                    - 0.091 * hit
                    - 0.131 * examine,
                    1.469
                    + 0.026 * breath
                    + 0.067 * step
                    + 0.241 * gather
                    + 0.069 * cast
                    + 0.216 * hit
                    + 0.327 * examine
                    + 0.059 * bow,
                )
            )
            rotation = Q(
                X,
                0.091 * sin(p)
                + 0.051 * step
                - 0.711 * gather
                + 1.543 * cast
                - 0.241 * hit
                + 0.161 * examine
                + 0.094 * bow,
            )
        else:
            target = V(
                (
                    -0.566
                    + 0.041 * sin(phase)
                    + 0.211 * gather
                    - 0.206 * cast
                    + 0.173 * hit
                    + 0.121 * examine,
                    -0.413
                    + 0.113 * step * cos(p)
                    - 0.231 * gather
                    + 0.216 * cast
                    - 0.211 * hit
                    - 0.073 * examine
                    + 0.149 * bow,
                    1.611
                    + 0.051 * cos(p)
                    - 0.103 * step
                    + 0.249 * gather
                    - 0.393 * cast
                    - 0.119 * hit
                    + 0.371 * examine
                    - 0.461 * bow,
                )
            )
            rotation = Q(
                Z,
                -0.677
                + 0.117 * breath
                + 0.413 * gather
                - 0.496 * cast
                + 0.341 * hit
                + 0.391 * examine,
            ) @ Q(
                X,
                -0.071
                - 0.096 * cos(p)
                - 0.317 * gather
                + 0.139 * cast
                + 0.176 * hit
                - 0.281 * examine
                + 0.489 * bow,
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.007
        )
        top, low, slide = solve(
            a, k, h, start, target, s * 0.573 * X + 0.171 * Y - 0.913 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)


bake(rig, (116, 48, 94, 26, 112, 76), pose)
