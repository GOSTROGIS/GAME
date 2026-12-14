"""Furnace-Shield Guard • Kilnforged. Blender 4.3 -- model.glb."""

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
    "Furnace-Shield Guard", bpy.data.armatures.new("Open Furnace")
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
rng = random.Random(736821)
rand = rng.uniform
root = V((0, 0, 1.263))
chest = V((0, 0, 1.51))
head = V((0, -0.081, 2.797))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.204, 0, 1.179))
    knee = V((s * 0.279, -0.086 + s * 0.126, 0.743))
    ankle = V((s * 0.338, 0.012 + s * 0.184, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.409, 0, 2.397))
    elbow = V((s * 0.586, -0.031, 1.851))
    wrist = V((s * 0.681, -0.217, 1.297))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Stack.{s}",
        V((s * 0.199, 0.169, 2.204)),
        V((s * 0.336, 0.369, 2.647)),
        "Chest",
    )
for j in range(4):
    p = arms[-1][2] - 0.145 * Z + (j - 1.5) * 0.049 * Y
    joint(f"Finger.{j}", p, p - 0.171 * Z, "Hand.-1")
grip = arms[1][2] + 0.127 * F
joint("Grip", grip, grip - 0.154 * Z, "Hand.1")
gate = grip + 0.179 * F - 0.193 * Z
joint("Bastion", gate, gate + 0.531 * Z, "Grip")
vents = []
for j in range(3):
    c = gate + (0.594 - 0.591 * j) * Z + 0.131 * F
    vents.append(c)
    joint(f"Latch.{j}", c + 0.269 * X + 0.123 * F, c + 0.376 * X + 0.123 * F, "Bastion")
    joint(f"Gate.{j}", c - 0.249 * X + 0.071 * F, c + 0.249 * X + 0.071 * F, "Bastion")
    joint(f"Heart.{j}", c, c + 0.156 * Z, "Bastion")
    joint(f"Flame.{j}", c, c + 0.14 * Z, "Root")
    joint(
        f"Coal.{j}",
        V((0, 0, 2.208 - 0.521 * j)),
        V((0, 0, 2.283 - 0.521 * j)),
        "Chest" if j < 2 else "Root",
    )

mesh.sculpt()
panel = mesh.front = paint(
    "Hammered scale",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/kilnforged/furnace-shield-guard-v5.png",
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


iron = finish("Furnace iron", (0.057, 0.049, 0.043), 0.786, 0.474)
tar = finish("Anthracite", (0.016, 0.013, 0.01), 0.563, 0.429)
silver = finish("Scorched steel", (0.243, 0.194, 0.147), 0.812, 0.359)
brass = finish("Soot on brass", (0.276, 0.144, 0.066), 0.776, 0.397)
rust = finish("Oxide", (0.149, 0.048, 0.017), 0.451, 0.627)
strap = finish("Burnished bands", (0.078, 0.059, 0.042), 0.683, 0.374)
ember = finish("Ember", (0.763, 0.071, 0.002), 0.037, 0.341, 1.13)
light = finish("Coal heart", (0.973, 0.269, 0.013), 0.131, 0.326, 1.67)
red = finish("Oxidation", (0.386, 0.039, 0.007), 0.061, 0.311, 0.36)
black = finish("Cinder", (0.006, 0.003, 0.003), 0.096, 0.911)
for m, col in [
    (ember, (0.47, 0.042, 0.003)),
    (light, (0.72, 0.186, 0.006)),
    (red, (0.128, 0.009, 0.001)),
]:
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*col, 1)
    bs.inputs["Roughness"].default_value = 0.61
    bs.inputs["Metallic"].default_value = 0.078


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


# Low-bevel forged bars. Local axes preserve the edge glint at a distance.
def block(c, x, y, z, w, m):
    def rim(t, v):
        bevel = [0.001, 0.887, 1, 1, 0.887, 0.001][round(t * 5)]
        height = [-1, -1, -0.879, 0.879, 1, 1][round(t * 5)]
        u, d = [
            (1, 0.717),
            (0.717, 1),
            (-0.717, 1),
            (-1, 0.717),
            (-1, -0.717),
            (-0.717, -1),
            (0.717, -1),
            (1, -0.717),
        ][round(v * 8) % 8]
        return (
            c + x * (u * bevel) + y * (d * bevel) + height * z,
            w,
            uv(337 + 7 * sin(tau * v), 446 + 53 * t),
        )

    grid(5, 8, rim, m, x.cross(y).dot(z) < 0)


def studs(c, x, y, r, w, n):
    for j in range(n):
        a = tau * j / n
        bead(c + x * cos(a) + y * sin(a), r, w, silver)


def bore(c, d, r, w, m, n=20):
    axis = d.normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)
    tube(lambda t: c + d * t, r, w, m, 4, n)
    for t in [0, 1]:
        oval(c + d * t, r * x, r * y, 0.004 * axis, m, w, n, 5)


def drum(c, x, y, z, w, sample):
    # Bowed barrel built over a chamber with a return lip on each end.
    def side(t, v):
        a = tau * v
        f = 0.922 + 0.106 * sin(pi * t) + 0.013 * cos(19 * a)
        return c + f * (x * sin(a) * X - y * cos(a) * Y) + (2 * t - 1) * z * Z

    grid(
        22,
        57,
        lambda t, v: (
            side(t, v),
            w,
            uv(sample[0] + 27 * sin(v * tau), sample[1] + 31 - 62 * t),
        ),
        panel,
    )
    for s in sides:
        p = c + s * z * Z
        oval(p, 0.952 * x * X, 0.952 * y * Y, 0.041 * Z, iron, w, 36, 8)
        ring(p, 0.93 * x * X, 0.93 * y * Y, 0.032, w, strap, 54)
        studs(p, 0.96 * x * X, 0.964 * y * Y, 0.014, w, 17)
        for i in [-1, 1]:
            ring(p + i * 0.027 * Z, 0.937 * x * X, 0.937 * y * Y, 0.006, w, silver, 49)
    return side


# Closed bucket helm with a coal-lit viewing slit cut into the lower course.
oval(head, 0.139 * X, 0.154 * Y, 0.157 * Z, black, H, 32, 19)
oval(head - 0.122 * Y - 0.066 * Z, 0.101 * X, 0.029 * Y, 0.028 * Z, ember, H, 23, 12)
for s in sides:
    oval(
        head + 0.061 * s * X + 0.14 * F - 0.067 * Z,
        0.023 * X,
        0.013 * Y,
        0.013 * Z,
        light,
        H,
    )
for j in range(20):
    a = (j - 10) * tau / 20
    along = cos(a) * X + sin(a) * Y
    out = sin(a) * X - cos(a) * Y
    for i in range(5):
        if i == 1 and abs(a) < 0.916:
            continue
        p = head + (0.143 - 0.006 * i) * out + (i - 2) * 0.068 * Z
        block(
            p, 0.0228 * along, 0.016 * out, 0.035 * Z, H, iron if (i + j) % 3 else strap
        )
        bead(p + 0.016 * out, 0.0056, H, brass)
    if j % 4 == 0 or abs(a) < 0.412:
        arc(
            [head + 0.161 * out - 0.156 * Z, head + 0.133 * out + 0.172 * Z],
            0.009,
            H,
            brass,
        )
for h in [-0.171, -0.096, -0.039, 0.058, 0.162]:
    r = 0.141 - 0.091 * h
    ring(head + h * Z, r * X, r * Y, 0.011, H, silver if abs(h) > 0.1 else iron, 36)
oval(head + 0.161 * Z, 0.137 * X, 0.137 * Y, 0.019 * Z, iron, H, 33, 8)
ring(head + 0.179 * Z, 0.071 * X, 0.071 * Y, 0.008, H, brass)
studs(head + 0.179 * Z, 0.113 * X, 0.113 * Y, 0.0073, H, 13)
for j in range(4):
    block(
        head + 0.158 * F - 0.061 * Z + 0.023 * (j - 1.5) * X,
        0.005 * X,
        0.009 * Y,
        0.032 * Z,
        H,
        tar,
    )
for j in range(11):
    a = tau * j / 11
    p = V((0.113 * sin(a), 0.107 * cos(a) - 0.051, 2.512))
    bore(p, 0.189 * Z, 0.023, torso, brass if j % 2 else iron, 9)

# Three suspended fireboxes. Rear faces have the same volume as the front.
for j, (z, x, y, h) in enumerate(
    [
        (2.208, 0.371, 0.341, 0.207),
        (1.645, 0.307, 0.299, 0.169),
        (1.169, 0.314, 0.264, 0.157),
    ]
):
    c = V((0, 0, z))
    w = torso if j < 2 else waist
    coal = group(f"Coal.{j}")
    surface = drum(c, x, y, h, w, [(198, 222), (191, 367), (195, 504)][j])
    for k in range(15):
        a = tau * k / 15
        out = sin(a) * X - cos(a) * Y
        along = cos(a) * X + sin(a) * Y
        # Embers seen between the hanging courses on the iron grate.
        for i in range(4):
            t = 0.189 + 0.203 * i
            p = surface(t, k / 15)
            m = rng.choice(
                [
                    red,
                    ember if i < 2 else red,
                    light if not (k + i) % 4 and i < 2 else red,
                ]
            )
            if i < 3 or k % 4:
                oval(
                    p + 0.008 * out,
                    (0.033 + 0.014 * sin(6 * i + k * 7)) * along,
                    0.012 * out,
                    (0.024 + 0.012 * cos(7 * i - k * 4)) * Z,
                    m,
                    coal,
                    9,
                    6,
                )
        tube(lambda t: surface(t, (k + 0.5) / 15) + 0.017 * out, 0.016, w, iron, 16)
        for i in [1, 2, 3]:
            p = surface(i / 4, (k + 0.5) / 15) + 0.025 * out
            bead(p, 0.012, w, brass)
        for i in range(5):

            def grille(t):
                return (
                    surface(
                        (i + 0.386 + 0.112 * cos(4 * tau * t)) / 5, (k + t - 0.5) / 15
                    )
                    + 0.021 * out
                )

            tube(grille, 0.0067, w, strap, 11, 5)
    ring(c, 1.1 * x * X, 1.1 * y * Y, 0.009, w, tar, 47)
    for s in sides:
        p = c + x * s * X
        ring(p, 0.111 * Y, 0.112 * Z, 0.016, w, iron)
        studs(p, 0.107 * Y, 0.109 * Z, 0.013, w, 8)
        bore(p, 0.047 * s * X, 0.063, w, brass, 13)
# Staggered sockets suspend the three chambers.
for j in range(10):
    a = tau * j / 10
    out = sin(a) * X - cos(a) * Y
    along = cos(a) * X + sin(a) * Y
    for height, gap in [(1.329, 0.156), (1.824, 0.179)]:
        for i in range(5):
            t = i / 4
            p = out * (0.246 + 0.031 * sin(t * pi)) + (height + t * gap) * Z
            wt = mix("Root", "Chest", t) if height < 1.5 else torso
            ring(
                p,
                0.018 * (along if i % 2 else out),
                0.032 * Z,
                0.0069,
                wt,
                brass if i % 2 else iron,
                16,
                5,
            )
for i in range(6):
    t = i / 5
    r = 0.387 - 0.187 * t
    ring(
        V((0, 0, 2.329 + 0.047 * i)),
        r * X,
        r * 0.917 * Y,
        0.036,
        torso,
        strap if i % 2 else iron,
        47,
    )
    if i in [0, 4]:
        studs(
            V((0, 0, 2.329 + 0.047 * i)),
            (r + 0.031) * X,
            (r * 0.917 + 0.026) * Y,
            0.016,
            torso,
            18,
        )
for s in sides:
    # Finned outlets on spring joints show where the rear exhaust goes.
    w = group(f"Stack.{s}")
    p = V((0.196 * s, 0.242, 2.144))
    q = V((0.252 * s, 0.458, 2.551))
    arc([p, p + 0.181 * Y, q], 0.067, w, iron, 21, 14)
    for i in range(4):
        ring(
            q - 0.051 * i * Z,
            0.075 * X,
            0.075 * Y,
            0.011,
            w,
            brass if i == 0 else strap,
        )
    oval(q, 0.059 * X, 0.061 * Y, 0.005 * Z, black, w)
    for j in range(6):
        arc(
            [
                V((0, 0.364, 1.674)),
                p + V((0.042 * cos(j), 0.097 + 0.031 * j, -0.206)),
                q - 0.128 * Z,
            ],
            0.012,
            w,
            strap,
            21,
        )


def segment(a, b, w, r):
    d = (b - a).normalized()
    x = d.cross(Y).normalized()
    y = d.cross(x)
    tube(
        lambda t: a.lerp(b, t),
        lambda t: r * (0.821 + 0.139 * sin(t * pi)),
        w,
        panel,
        22,
        19,
        lambda t, v: uv(79 + 13 * sin(v * tau), 367 + 51 * t),
    )
    for j in range(9):
        q = tau * j / 9

        def rib(t):
            return a.lerp(b, t) + r * (0.821 + 0.139 * sin(t * pi)) * (
                x * cos(q) + y * sin(q)
            )

        tube(rib, 0.007, w, iron, 17, 5)
        for u in [0.231, 0.568, 0.709]:
            bead(rib(u), 0.011, w, brass)
    for t in [0.166, 0.213, 0.823, 0.865]:
        ring(
            a.lerp(b, t),
            0.97 * r * x,
            0.97 * r * y,
            0.014,
            w,
            tar if t in [0.213, 0.865] else silver,
        )


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    segment(a, k, thigh, 0.153)
    segment(k, h, shin, 0.149)
    # Overlapping greaves and bolt heads. The knee mass is as wide as the shin.
    for c, w, r in [(a, thigh, 0.147), (k, shin, 0.188), (h + 0.169 * Z, shin, 0.157)]:
        textile(c, r * X, r * Y, r * Z, w, (132, 568), 19, 13)
        ring(c, r * X, r * Y, 0.013, w, iron)
        for v in [-1, 1]:
            p = c + s * r * 0.89 * X
            ring(p, 0.073 * Y, 0.076 * Z, 0.013, w, brass)
            bead(p, 0.041, w, iron)
    oval(k + 0.142 * F, 0.145 * X, 0.109 * Y, 0.176 * Z, iron, shin, 21, 14)
    ring(k + 0.214 * F, 0.112 * X, 0.127 * Z, 0.016, shin, brass, 32)
    studs(k + 0.232 * F, 0.094 * X, 0.114 * Z, 0.011, shin, 11)
    for j in range(3):
        block(
            k + 0.253 * F + (j - 1) * 0.039 * Z,
            0.074 * X,
            0.013 * Y,
            0.006 * Z,
            shin,
            tar,
        )
    # Each iron toe is split by a narrow channel.
    block(h + 0.063 * F - 0.061 * Z, 0.176 * X, 0.233 * Y, 0.0495 * Z, shoe, tar)
    block(h + 0.064 * Y + 0.021 * Z, 0.161 * X, 0.129 * Y, 0.117 * Z, shoe, panel)
    for t in [-1, 1]:
        p = h + 0.091 * t * X + 0.212 * F
        block(p, 0.087 * X, 0.181 * Y, 0.096 * Z, shoe, panel)
        block(p + 0.177 * F, 0.081 * X, 0.024 * Y, 0.085 * Z, shoe, iron)
        for i in [-1, 1]:
            bead(p + 0.209 * F + 0.057 * X * i, 0.014, shoe, brass)
        block(p - 0.072 * Z, 0.085 * X, 0.189 * Y, 0.031 * Z, shoe, strap)
    for j in range(4):
        c = h + (0.046 + j * 0.059) * F
        block(
            c,
            0.174 * X,
            0.039 * Y,
            (0.181 - 0.024 * j) * Z * 0.28 + 0.043 * Z,
            shoe,
            panel,
        )
        block(c + (0.137 - 0.014 * j) * Z, 0.168 * X, 0.014 * Y, 0.016 * Z, shoe, brass)
    a, k, h = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    segment(a, k, upper, 0.108)
    segment(k, h, lower, 0.101)
    bead(k, 0.106, lower, iron)
    ring(k + 0.104 * s * X, 0.066 * Y, 0.066 * Z, 0.014, lower, brass)
    # Segmented pauldrons with a return over the collar.
    c = a + 0.037 * s * X - 0.026 * Z
    textile(c, 0.203 * X, 0.226 * Y, 0.177 * Z, upper, (287, 156), 24, 16)
    for j in range(3):
        t = j * 0.028
        ring(
            c - t * Z,
            0.206 * X,
            0.229 * Y,
            0.013,
            upper,
            brass if j == 0 else strap,
            37,
        )
    for j in range(11):
        q = tau * j / 11
        tube(
            lambda t: c
            + sin(t * pi * 0.591) * (0.204 * cos(q) * X + 0.226 * sin(q) * Y)
            + 0.182 * Z * cos(t * pi * 0.591),
            0.009,
            upper,
            iron,
            19,
        )
        for i in [0.052, 0.105]:
            bead(
                c + 0.961 * (0.201 * cos(q) * X + 0.223 * sin(q) * Y) + i * Z,
                0.012,
                upper,
                brass,
            )

    w = group(f"Hand.{s}")
    bead(h, 0.094, w, iron)
    if s < 0:
        block(h - 0.079 * Z, 0.078 * X, 0.117 * Y, 0.102 * Z, w, panel)
        for j in range(4):
            p = h - 0.145 * Z + (j - 1.5) * 0.049 * Y
            digit = group(f"Finger.{j}")
            for i in range(3):
                a = p - i * 0.049 * Z + 0.013 * i * i * X
                b = p - (i + 1) * 0.049 * Z + 0.013 * (i + 1) ** 2 * X
                bead(a, 0.026, digit, brass)
                arc([a, b], 0.024 - i * 0.002, digit, iron, 5, 8)
                ring(a, 0.026 * X, 0.022 * Y, 0.004, digit, silver, 11)
        arc(
            [
                h + 0.044 * F,
                h + 0.134 * F - 0.094 * Z,
                h + 0.129 * F - 0.196 * Z + 0.064 * X,
            ],
            0.032,
            w,
            iron,
            14,
            7,
        )
    else:
        oval(
            h + 0.071 * F + 0.036 * X, 0.101 * X, 0.109 * Y, 0.114 * Z, iron, w, 17, 13
        )
        for j in range(4):
            q = grip + (j - 1.5) * 0.049 * Z
            pts = [
                q + 0.069 * X + 0.046 * Y,
                q + 0.063 * X + 0.043 * F,
                q + 0.021 * X + 0.071 * F,
                q - 0.042 * X + 0.063 * F,
                q - 0.063 * X + 0.018 * F,
            ]
            arc(pts, 0.024, w, strap, 15, 9)
            for i in [1, 2, 3]:
                bead(pts[i], 0.027, w, iron)
                bead(pts[i] + 0.021 * Y, 0.011, w, brass)
        arc(
            [
                h + 0.043 * F + 0.041 * Z,
                grip - 0.056 * X + 0.104 * Z,
                grip - 0.057 * X + 0.041 * Z,
            ],
            0.027,
            w,
            iron,
            17,
        )

# The foundry door. Behind the three little grates there is a single
# deep chamber and a reinforced handle held in the articulated fist.
shield = group("Bastion")
bar = group("Grip")
block(gate, 0.393 * X, 0.093 * Y, 0.901 * Z, shield, panel)
oval(gate + 0.873 * Z, 0.394 * X, 0.096 * Y, 0.339 * Z, iron, shield, 29, 13)
block(gate - 0.917 * Z, 0.311 * X, 0.084 * Y, 0.083 * Z, shield, iron)
for j in range(3):

    def edge(t):
        a = t * pi
        return (
            gate
            + (0.397 - 0.049 * j) * cos(a) * X
            + (0.871 + (0.369 - 0.057 * j) * sin(a)) * Z
            + 0.093 * F
        )

    tube(edge, 0.024, shield, iron if j == 1 else silver, 39)
    for i in range(12):
        bead(edge(i / 12) + 0.019 * F, 0.011, shield, brass)
for s in sides:
    p = gate + s * 0.376 * X
    arc(
        [p + 0.872 * Z, p - 0.867 * Z, p - 0.111 * s * X - 0.986 * Z],
        0.041,
        shield,
        iron,
        21,
        8,
    )
    block(p, 0.031 * X, 0.116 * Y, 0.866 * Z, shield, strap)
    for j in range(16):
        bead(p + 0.112 * F + (0.826 - 0.108 * j) * Z, 0.015, shield, silver)
    # Two deep rails cradle the grip on its reverse.
    block(
        gate + 0.112 * Y + s * 0.216 * X, 0.037 * X, 0.029 * Y, 0.861 * Z, shield, iron
    )
    for j in range(8):
        q = gate + 0.137 * Y + s * 0.216 * X + (0.797 - 0.223 * j) * Z
        bead(q, 0.018, shield, brass)
    p = grip + s * 0.213 * Z
    block(p + 0.106 * F, 0.193 * X, 0.017 * Y, 0.047 * Z, bar, iron)
    arc(
        [p + 0.084 * F - 0.129 * X, p, p + 0.084 * F + 0.129 * X],
        0.027,
        bar,
        brass,
        16,
        9,
    )
    for i in [-1, 1]:
        bead(p + 0.079 * F + 0.132 * i * X, 0.027, bar, silver)
    arc(
        [
            gate + 0.114 * Y + s * 0.218 * X + 0.729 * Z,
            gate + 0.133 * Y + s * 0.211 * X,
            gate + 0.111 * Y - s * 0.217 * X - 0.748 * Z,
        ],
        0.022,
        shield,
        silver,
        17,
    )
arc([grip + 0.22 * Z, grip - 0.22 * Z], 0.041, bar, tar, 7, 11)
for j in range(11):
    ring(grip + (0.198 - j * 0.04) * Z, 0.043 * X, 0.043 * Y, 0.009, bar, strap)
for j, c in enumerate(vents):
    # Each furnace has an arched lintel, pivot, catch and moving grate.
    w = group(f"Gate.{j}")
    bolt = group(f"Latch.{j}")
    heart = group(f"Heart.{j}")
    flame = group(f"Flame.{j}")
    block(c - 0.04 * Y - 0.287 * Z, 0.334 * X, 0.041 * Y, 0.021 * Z, shield, silver)
    block(c + 0.032 * Y, 0.273 * X, 0.023 * Y, 0.246 * Z, shield, tar)
    block(c + 0.018 * Y - 0.031 * Z, 0.219 * X, 0.011 * Y, 0.186 * Z, heart, red)
    for i in range(13):
        x = rand(-0.174, 0.174)
        b = rand(-0.211, -0.123)
        height = rand(0.129, 0.323)

        def flicker(t):
            return c + V((x + 0.021 * sin(8 * t + i), -0.008 * t, b + height * t))

        tube(
            flicker,
            lambda t: 0.041 * (1 - t**1.33),
            heart,
            light if i % 4 == 1 else ember,
            9,
            6,
        )
    for k in range(2):

        def alcove(t):
            return (
                c
                + (0.245 + 0.044 * k) * cos(t * pi) * X
                + (0.082 + (0.146 + 0.047 * k) * sin(t * pi)) * Z
                + (0.051 + 0.019 * k) * F
            )

        tube(alcove, 0.022, shield, strap if k else iron, 21, 8)
        for i in range(8):
            bead(alcove(i / 7) + 0.019 * F, 0.011, shield, silver)
    for s in sides:
        block(
            c + s * 0.267 * X + 0.061 * F - 0.079 * Z,
            0.034 * X,
            0.031 * Y,
            0.164 * Z,
            shield,
            iron,
        )
        for i in range(4):
            bead(
                c + s * 0.268 * X + 0.096 * F + (0.059 - 0.095 * i) * Z,
                0.012,
                shield,
                brass,
            )
    for i in range(7):
        q = i / 3 - 1
        upper = 0.069 + 0.14 * sqrt(max(0, 1 - q * q))
        block(
            c + 0.211 * q * X + 0.064 * F + (0.5 * upper - 0.107) * Z,
            0.014 * X,
            0.014 * Y,
            (0.5 * upper + 0.107) * Z,
            w,
            iron,
        )
    for h in [-0.219, -0.041, 0.078]:
        block(c + 0.077 * F + h * Z, 0.242 * X, 0.019 * Y, 0.016 * Z, w, strap)
        for i in [-1, 0, 1]:
            bead(c + 0.096 * F + h * Z + 0.194 * i * X, 0.011, w, silver)
    p = c - 0.277 * X + 0.052 * F
    bore(p - 0.263 * Z, 0.486 * Z, 0.041, shield, iron, 12)
    for i in range(5):
        ring(p + (0.143 - 0.073 * i) * Z, 0.046 * X, 0.046 * Y, 0.009, shield, brass)
    p = c + 0.275 * X + 0.123 * F
    arc(
        [p - 0.131 * X, p, p + 0.092 * X, p + 0.092 * X + 0.061 * Y],
        0.024,
        bolt,
        iron,
        13,
        8,
    )
    bead(p, 0.044, bolt, brass)
    ring(p + 0.032 * F, 0.041 * X, 0.039 * Z, 0.008, bolt, silver)
    # A faceted white-hot ember rises from each throat and scatters sparks.
    oval(c, 0.071 * X, 0.037 * Y, 0.091 * Z, light, flame, 11, 7)
    for k in range(13):
        d = V((rand(-0.137, 0.137), rand(-0.041, 0.033), rand(-0.146, 0.152)))
        tube(
            lambda t: c + d * (1 - 0.36 * t) + 0.164 * t * Y,
            lambda t: 0.017 * (1 - t),
            flame,
            ember if k % 2 else light,
            5,
            5,
        )
mesh.finish("Open Furnace")
counts = dict(Idle=118, Move=52, Attack=116, Hit=34, Victory=124, Yield=96)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 116, b / 116, c / 116, d / 116)

    step = float(name == "Move")
    wind = cue(2, 19, 26, 41)
    brace = cue(14, 34, 74, 108)
    kicks = [cue(29 + j * 11, 47 + j * 11, 47 + j * 11, 63 + j * 11) for j in range(3)]
    blast = sum(kicks)
    vent = cue(68, 83, 91, 109)
    hit = beat("Hit", 0, 0.213, 0.319, 0.688)
    stagger = beat("Hit", 0.187, 0.462, 0.529, 0.841)
    salute = beat("Victory", 0.082, 0.407, 0.749, 0.977)
    pump = beat("Victory", 0.311, 0.475, 0.567, 0.831)
    nod = beat("Victory", 0.521, 0.636, 0.71, 0.911)
    kneel = beat("Yield", 0.079, 0.826)
    bow = beat("Yield", 0.249, 0.939)
    breath = sin(p)
    glance = beat("Idle", 0.186, 0.394, 0.526, 0.823)
    offset = V(
        (
            0.016 * breath
            + 0.059 * step * sin(p)
            + 0.074 * wind
            - 0.059 * brace
            + 0.094 * hit,
            -0.014 * breath
            + 0.114 * wind
            - 0.204 * brace
            + 0.075 * blast
            + 0.097 * hit
            - 0.067 * stagger
            - 0.061 * bow,
            -0.071
            - 0.012 * breath
            - 0.093 * step
            - 0.022 * step * cos(2 * p)
            - 0.098 * wind
            - 0.089 * brace
            - 0.055 * blast
            - 0.117 * hit
            - 0.063 * stagger
            - 0.283 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        sway = step * max(0, sin(phase))
        to = h + step * 0.224 * cos(phase) * F + 0.169 * sway**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.221 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.11 * step - 0.204 * wind - 0.096 * blast - 0.172 * kneel))
    turn = Q(
        Z,
        -0.104
        + 0.054 * breath
        + 0.136 * step * cos(p)
        + 0.214 * wind
        - 0.397 * brace
        + 0.066 * blast
        - 0.241 * hit
        + 0.149 * stagger
        + 0.136 * glance,
    ) @ Q(
        X,
        0.013 * breath
        + 0.084 * step
        - 0.091 * wind
        + 0.116 * brace
        - 0.059 * blast
        - 0.184 * hit
        + 0.137 * stagger
        + 0.273 * kneel
        - 0.094 * salute,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.039
            - 0.108 * breath
            - 0.106 * wind
            + 0.393 * brace
            - 0.442 * glance
            + 0.114 * hit
            - 0.164 * nod,
        )
        @ Q(
            X,
            0.084
            + 0.051 * cos(p * 2)
            - 0.172 * wind
            - 0.082 * kicks[0]
            + 0.115 * kicks[2]
            + 0.147 * vent
            + 0.168 * stagger
            - 0.272 * salute
            + 0.313 * nod
            + 0.261 * bow,
        )
        @ Q(
            Y, -0.047 + 0.047 * sin(p) + 0.103 * glance + 0.081 * wind - 0.133 * stagger
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Stack.{s}",
            Q(
                X,
                0.021 * cos(2 * p + s)
                + 0.077 * step
                - 0.132 * blast
                + 0.111 * hit
                + 0.097 * bow,
            )
            @ Q(Y, -s * (0.051 + 0.024 * breath + 0.076 * wind + 0.067 * hit)),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.019
                    - 0.037 * breath
                    - 0.139 * wind
                    - 0.149 * brace
                    + 0.134 * blast
                    - 0.181 * hit
                    - 0.051 * salute,
                    -0.027
                    - 0.269 * step * cos(p)
                    + 0.146 * wind
                    + 0.213 * brace
                    - 0.087 * blast
                    - 0.431 * salute
                    - 0.218 * bow,
                    0.076
                    + 0.023 * breath
                    + 0.081 * step
                    + 0.238 * wind
                    + 0.124 * brace
                    + 0.132 * blast
                    - 0.141 * vent
                    + 0.174 * hit
                    + 0.841 * salute
                    + 0.278 * pump
                    - 0.151 * bow,
                )
            )
            rotation = Q(
                Y,
                0.083 + 0.084 * breath + 0.132 * wind - 0.167 * brace - 0.413 * salute,
            ) @ Q(
                X,
                -0.067
                + 0.039 * cos(p)
                - 0.269 * step * cos(p)
                + 0.381 * wind
                + 0.261 * blast
                - 0.389 * salute
                - 0.141 * bow,
            )
        else:
            move = V(
                (
                    0.114
                    + 0.016 * breath
                    + 0.139 * wind
                    - 0.887 * brace
                    + 0.009 * blast
                    + 0.151 * hit
                    + 0.104 * salute,
                    -0.092
                    + 0.158 * step * cos(p)
                    + 0.034 * wind
                    - 0.589 * brace
                    + 0.127 * blast
                    + 0.071 * hit
                    - 0.056 * salute
                    - 0.321 * bow,
                    0.184
                    + 0.017 * breath
                    + 0.169 * step
                    + 0.176 * wind
                    + 0.312 * brace
                    + 0.063 * blast
                    + 0.114 * hit
                    + 0.276 * salute
                    + 0.214 * pump
                    + 0.119 * bow
                    + 0.104 * kneel,
                )
            )
            rotation = (
                Q(
                    Z,
                    -0.18
                    + 0.068 * breath
                    + 0.103 * step
                    + 0.171 * wind
                    + 0.163 * brace
                    - 0.091 * blast
                    + 0.105 * hit
                    + 0.143 * salute,
                )
                @ Q(
                    Y,
                    0.023 * breath
                    + 0.054 * glance
                    - 0.068 * wind
                    + 0.049 * brace
                    + 0.045 * pump,
                )
                @ Q(
                    X,
                    0.015
                    + 0.035 * step
                    - 0.076 * wind
                    - 0.104 * brace
                    - 0.057 * blast
                    + 0.112 * bow,
                )
            )
            guard = rotation
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.831 + Y * 0.364 - Z * 0.239
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key("Grip")
    key("Bastion")
    for j, c in enumerate(vents):
        r = 7 * j
        latch = cue(4 + r, 14 + r, 86 + r, 97 + r)
        door = cue(16 + r, 31 + r, 74 + r, 86 + r)
        pulse = kicks[j]
        rattle = 0.039 * sin(2 * p + j) + 0.094 * hit + 0.146 * salute
        key(f"Latch.{j}", Q(Y, rattle - 1.346 * latch))
        key(
            f"Gate.{j}",
            Q(
                Z,
                -0.022
                - 0.031 * abs(sin(p + j))
                - 0.104 * hit
                - 1.764 * door
                - 0.315 * salute,
            ),
        )
        key(
            f"Heart.{j}",
            Q(Y, 0.031 * breath + 0.106 * door + 0.157 * hit),
            Z * (0.008 * sin(3 * p + j) + 0.018 * door),
        )
        key(
            f"Coal.{j}",
            Q(Z, 0.027 * sin(2 * p + j) + 0.071 * door + 0.024 * hit),
            0.009 * Z * sin(p + j),
        )
        closed = target + guard @ (c - h)
        destination = V((-0.392 + 0.392 * j, -2.171, 1.977 - 0.541 * j))
        point = closed.lerp(destination - offset, pulse) + 0.192 * Z * sin(pi * pulse)
        key(f"Flame.{j}", Q(Y, tau * pulse) @ guard, point - c)
    for j in range(4):
        key(
            f"Finger.{j}",
            Q(
                Y,
                -0.121
                - 0.043 * sin(p + j)
                - 0.461 * wind
                - 0.617 * blast
                - 0.221 * hit
                - 0.631 * salute
                + 0.112 * bow,
            ),
        )


bake(rig, tuple(counts.values()), pose)
