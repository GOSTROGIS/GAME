"""Coral Reeve • Veil Coast. Blender 4.3 -- model.glb."""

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
    "Coral Reeve", bpy.data.armatures.new("Reef Verdict")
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
rng = random.Random(86355)
rand = rng.uniform
root = V((0, 0.031, 0.911))
bones["Root"].head = root
bones["Root"].tail = root + 0.21 * Z
reef = V((0, 0.328, 0.964))
seat = V((0, 0.263, 1.309))
chest = seat + 0.136 * Z
head = V((0, 0.149, 1.965))
joint("Reef", reef, reef + 1.88 * Z, "Root")
joint("Chest", chest, head, "Reef")
joint("Head", head, head + 0.281 * Z, "Chest")
jaw = head - 0.083 * Z + 0.067 * F
joint("Jaw", jaw, jaw + 0.136 * F, "Head")
lamp = V((0, -0.493, 0.736))
joint("Lamp", lamp, lamp + 0.164 * Z, "Root")
joint("Verdict", lamp, lamp + 0.142 * F, "Root")
arms = {}
for s in sides:
    p = V((s * 0.206, 0.201, 1.794))
    k = V((s * 0.332, 0.047, 1.563))
    h = V((s * 0.267, -0.164, 1.521))
    arms[s] = p, k, h
    joint(f"Arm.{s}", p, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.177 * Z, f"Forearm.{s}")
    joint(f"Fan.{s}", head + s * 0.065 * X, head + s * 0.204 * X, "Head")
    joint(
        f"Tassel.{s}", V((0.417 * s, 0.106, 1.397)), V((0.419 * s, 0.023, 1.13)), "Reef"
    )
center = V((0, -0.321, 0.653))


def wreath(a):
    return center + 0.773 * sin(a) * X + cos(a) * (0.631 * Y + 0.321 * Z)


mouths = []
pads = []
for j in range(8):
    a = tau * j / 8
    c = wreath(a) if j else V((0, -0.26, 0.974))
    out = sin(a) * X + cos(a) * Y
    axis = (
        (out * 0.438 + Z - 0.581 * Y).normalized()
        if j
        else (Z - 0.836 * Y).normalized()
    )
    v = axis.cross(X).normalized()
    u = v.cross(axis)
    mouths.append((c, u, v, axis))
    joint(f"Polyp.{j}", c, c + 0.179 * axis, "Root")
    if j != 7:
        for i in range(4):
            b = tau * i / 4
            base = c + 0.103 * axis + 0.138 * (u * cos(b) + v * sin(b))
            joint(f"Valve.{j}.{i}", base, base + 0.128 * axis, f"Polyp.{j}")
    tip = V((0.829 * sin(a), 0.736 * cos(a) - 0.106, 0.0594))
    bend = tip - 0.214 * out + 0.264 * Z
    start = root + 0.251 * out - 0.176 * Z
    pads.append((start, bend, tip, out))
    joint(f"Leg.{j}", start, bend, "Root")
    joint(f"Shin.{j}", bend, tip, f"Leg.{j}")
    joint(f"Foot.{j}", tip, tip + 0.092 * out, f"Shin.{j}")

mesh.sculpt()
panel = mesh.front = paint(
    "Reef plates",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/veil-coast/coral-reeve-v1.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.582
shader.inputs["Specular IOR Level"].default_value = 0.244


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


red = finish("Red reef", (0.289, 0.039, 0.024), 0.231, 0.509)
rust = finish("Red mantle", (0.099, 0.017, 0.012), 0.185, 0.548)
bronze = finish("Abyssal bronze", (0.249, 0.136, 0.051), 0.782, 0.423)
ink = finish("Throat", (0.009, 0.004, 0.003), 0.121, 0.389)
bone = finish("Dissenter", (0.537, 0.486, 0.417), 0.349, 0.54)
shell = finish("Conch", (0.549, 0.284, 0.142), 0.293, 0.51)
slate = finish("Blue slate", (0.031, 0.094, 0.114), 0.496, 0.39)
aqua = finish("Ocean glass", (0.046, 0.383, 0.479), 0.471, 0.219)
light = finish("Verdict", (0.024, 0.731, 0.952), 0.112, 0.256, 2.415)
light.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.012,
    0.271,
    0.404,
    1,
)
R = group("Root")
T = group("Reef")
H = group("Head")
B = group("Chest")


def uv(x, y):
    return (x / 493, 1 - y / 740)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def spur(c, d, r, w, m):
    tube(
        lambda t: c + d * t + 0.118 * Z * d.length * sin(pi * t),
        lambda t: r * (1 - 0.987 * t),
        w,
        m,
        6,
        5,
    )


def branch(points, r, w, m, jets=5):
    arc(points, lambda t: r * (1 - 0.956 * t), w, m, 15, 8)
    for j in range(jets):
        t = (j + 0.3) / jets
        d = V((rand(-0.097, 0.097), rand(-0.063, 0.063), rand(0.031, 0.167)))
        c = path(points, t)
        spur(c, d, r * (0.43 - 0.269 * t), w, m)
        spur(c + d * 0.638, -0.431 * d.x * X + 0.041 * Z, 0.101 * r, w, bronze)


def scales(c, x, y, z, w, m):
    oval(c, x, y, z, m, w, 17, 9)
    for i in range(6):
        for j in range(9):
            a = tau * (j + 0.5 * (i % 2)) / 9
            u = sin(a) * x - cos(a) * y
            v = cos(a) * x + sin(a) * y
            t = 0.407 + i * 0.459
            p = c + sin(t) * u + cos(t) * z
            oval(
                p,
                0.332 * v,
                0.093 * u,
                0.244 * z - 0.073 * u,
                slate if j % 4 else bronze,
                w,
                6,
                3,
            )


# The original reeve became an amphibian. The jaw works between
# folded fins and the radiating flutes of the judge's crown.
oval(head, 0.132 * X, 0.147 * Y, 0.156 * Z, slate, H, 27, 19)
oval(head + 0.116 * F - 0.031 * Z, 0.119 * X, 0.069 * Y, 0.062 * Z, slate, H, 22, 13)
oval(head + 0.146 * F - 0.056 * Z, 0.086 * X, 0.049 * Y, 0.029 * Z, ink, H)
oval(jaw + 0.076 * F, 0.091 * X, 0.059 * Y, 0.039 * Z, slate, group("Jaw"), 24, 12)
for s in sides:
    p = head + s * 0.067 * X + 0.129 * F + 0.023 * Z
    oval(p, 0.054 * X, 0.037 * Y, 0.036 * Z, ink, H, 17, 9)
    oval(p + 0.026 * F, 0.042 * X, 0.018 * Y, 0.021 * Z, light, H, 17, 8)
    oval(p + 0.044 * F, 0.026 * X, 0.003 * Y, 0.009 * Z, ink, H)
    bead(p + 0.047 * F + 0.009 * s * X + 0.004 * Z, 0.004, H, light)
    arc(
        [
            p + 0.057 * X * s + 0.032 * Y + 0.011 * Z,
            p + 0.031 * X * s + 0.039 * Z,
            p - 0.048 * X * s + 0.028 * F + 0.009 * Z,
        ],
        0.018,
        H,
        slate,
    )
    bead(head + s * 0.023 * X + 0.179 * F - 0.013 * Z, 0.008, H, ink)
    for j in range(4):
        spur(
            head + 0.017 * s * j * X + 0.186 * F - 0.047 * Z,
            -0.017 * Z,
            0.004,
            H,
            shell,
        )
    w = group(f"Fan.{s}")
    for j in range(7):
        p = head + s * 0.104 * X + (0.083 - 0.032 * j) * Z
        q = p + 0.138 * s * X + 0.054 * Y + (0.116 - 0.019 * j) * Z
        arc(
            [p, p.lerp(q, 0.53) + 0.043 * Z, q],
            lambda t: 0.017 * (1 - 0.966 * t),
            w,
            slate if j % 2 else bronze,
            9,
        )
# Tall fluted mitre, ribbed on both sides.
c = head + 0.049 * Z


def mitre(t, v):
    a = tau * v
    r = (0.139 + 0.071 * sin(1.46 * pi * t)) * (1 - t**2.21) + 0.007 * cos(13 * a)
    return (
        c
        + r * (sin(a) * X - 0.932 * cos(a) * Y)
        + Z * (0.358 * t + 0.093 * abs(sin(a)) * (1 - t))
    )


grid(
    24,
    39,
    lambda t, v: (mitre(t, v), H, uv(246 + 17 * sin(v * tau), 282 - t * 37)),
    panel,
)
for j in range(13):
    tube(
        lambda t: mitre(t, j / 13),
        lambda t: 0.011 - 0.01 * t,
        H,
        bronze if j % 2 else slate,
        21,
        6,
    )
    if j % 2:
        branch(
            [
                mitre(0.067, j / 13),
                mitre(0.446, j / 13) + 0.034 * Z,
                mitre(0.692, j / 13) + 0.128 * Z,
            ],
            0.012,
            H,
            bronze,
            2,
        )
spur(mitre(0.944, 0), 0.148 * Z, 0.021, H, bronze)
scales(chest + 0.141 * Z, 0.191 * X, 0.147 * Y, 0.283 * Z, B, slate)
for i in range(4):
    tube(
        lambda t: V(
            (
                0.232 * sin(t * tau),
                0.211 - 0.154 * cos(t * tau),
                1.777 - 0.046 * cos(t * tau) - 0.031 * i,
            )
        ),
        0.009,
        B,
        bronze,
        37,
    )
for s, (p, k, h) in arms.items():
    arm = group(f"Arm.{s}")
    wrist = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    for a, b, w in [(p, k, arm), (k, h, wrist)]:
        tube(lambda t: a.lerp(b, t), lambda t: 0.078 - 0.029 * t, w, slate, 12, 9)
        oval(a, 0.079 * X, 0.071 * Y, 0.072 * Z, slate, w)
        u = (b - a).orthogonal().normalized()
        v = (b - a).normalized().cross(u)
        for j in range(5):
            r = 0.084 - 0.006 * j
            ring(
                a.lerp(b, 0.201 * j),
                r * u,
                r * v,
                0.009,
                w,
                bronze if j % 3 == 0 else slate,
                14,
                5,
            )
    for j in range(7):
        a = tau * j / 7
        u = sin(a) * X + cos(a) * Y
        v = cos(a) * X - sin(a) * Y
        oval(
            p + 0.088 * u, 0.085 * v, 0.117 * u - 0.073 * Z, 0.031 * Z, slate, arm, 9, 5
        )
        spur(p + 0.124 * u, u * 0.091 + 0.07 * Z, 0.024, arm, bronze)
    oval(h + 0.014 * F, 0.076 * X, 0.039 * Y, 0.081 * Z, slate, hand)
    for i in range(5):
        u = h + 0.027 * s * (i - 2) * X + 0.026 * F
        v = u + (i - 2) * 0.014 * s * X - (0.129 + 0.023 * cos(i * 3)) * Z
        arc(
            [u, u.lerp(v, 0.5) + 0.047 * F, v], lambda t: 0.021 - 0.013 * t, hand, slate
        )
        spur(v, 0.013 * Y - 0.037 * Z, 0.011, hand, shell)
    knee = V((0.163 * s, -0.127, 1.388))
    heel = V((0.204 * s, -0.142, 1.061))
    tube(lambda t: seat.lerp(knee, t), 0.098, T, slate)
    tube(lambda t: knee.lerp(heel, t), lambda t: 0.084 - 0.029 * t, T, slate)
    scales(knee, 0.089 * X, 0.096 * Y, 0.091 * Z, T, slate)
    for j in range(4):
        arc(
            [
                heel,
                heel + 0.109 * F - 0.047 * Z,
                heel + 0.136 * F - 0.122 * Z + 0.033 * (j - 1.5) * X,
            ],
            0.013,
            T,
            slate,
        )
    for j in range(6):
        p = V((s * (0.264 + 0.036 * j), -0.044 + 0.056 * j, 1.492))
        arc(
            [p, p + 0.073 * F - 0.229 * Z, p - 0.073 * s * X - 0.415 * Z],
            lambda t: 0.036 - 0.029 * t,
            T,
            bronze if j % 2 else slate,
        )
        branch(
            [p, p + 0.143 * s * X - 0.083 * Z, p + 0.189 * s * X - 0.193 * Z],
            0.024,
            group(f"Tassel.{s}"),
            bronze,
            2,
        )

# The court is a deep half barrel. A rear shell, inner lancets
# and a second rank of branching buttresses grow from a single seat.
oval(seat - 0.139 * Z, 0.532 * X, 0.314 * Y, 0.148 * Z, rust, T, 29, 12)
for j in range(4):
    ring(
        seat - 0.06 * Z - 0.041 * j * Z,
        0.529 * X,
        0.314 * Y,
        0.026,
        T,
        bronze if j == 0 else rust,
        37,
    )


def vault(t, v):
    a = (v - 0.5) * pi
    r = 0.58 + 0.041 * cos(13 * a) - 0.288 * t**3
    return V(
        (
            r * sin(a),
            0.211 + 0.477 * cos(a) + 0.126 * t,
            1.211 + t * (1.084 + 0.549 * cos(a) ** 2),
        )
    )


grid(
    24,
    64,
    lambda t, v: (vault(t, v), T, uv(174 + 22 * sin(v * tau * 4), 362 - 145 * t)),
    panel,
    True,
)
for j in range(11):
    v = j / 10
    c = vault(1, v)
    tube(
        lambda t: vault(t, v),
        lambda t: 0.059 - 0.024 * t,
        T,
        rust if j % 2 else red,
        24,
    )
    tube(lambda t: vault(t, v) + 0.053 * Y, 0.011, T, bronze, 24)
    branch(
        [c - 0.167 * Z, c + 0.122 * Z, c + 0.251 * Z + (0.216 * v - 0.101) * X],
        0.046,
        T,
        red,
        7,
    )
for s in sides:
    for j in range(4):
        y = 0.071 + j * 0.189
        points = [
            V((s * 0.441, y, 1.201)),
            V((s * 0.531, y, 1.83)),
            V((s * 0.376, y, 2.407)),
            V((s * 0.167, y, 2.61)),
            V((0, y, 2.763 + 0.074 * j)),
        ]
        arc(points, 0.049, T, red if j % 2 else rust, 32, 9)
        arc([p + 0.039 * F - 0.026 * s * X for p in points], 0.01, T, bronze, 31)
        for i in range(4):
            c = path(points, 0.091 + 0.201 * i)
            branch(
                [
                    c,
                    c + 0.144 * s * X + 0.101 * Z,
                    c + 0.227 * s * X + 0.214 * Z,
                    c + 0.189 * s * X + 0.406 * Z,
                ],
                0.043,
                T,
                red if i % 2 else rust,
                6,
            )
            if i in (1, 2):
                p = c + 0.221 * s * X + 0.182 * Z
                arc([p, p - 0.337 * Z], 0.004, T, bronze)
                for k in range(5):
                    oval(
                        p - (0.181 + 0.034 * k) * Z,
                        0.014 * X,
                        0.014 * Y,
                        0.021 * Z,
                        bronze,
                        T,
                        7,
                        4,
                    )
    c = V((s * 0.214, 0.49, 2.55))
    branch(
        [c, c - 0.131 * s * X + 0.229 * Z, c - 0.228 * s * X + 0.572 * Z],
        0.056,
        T,
        red,
        9,
    )
for j in range(3):
    tube(
        lambda t: vault(0.134 + 0.286 * j + 0.048 * sin(5 * tau * t), t) + 0.034 * Y,
        0.021,
        T,
        bronze,
        47,
        7,
    )
# The annular reef carries eight mouths and protects the blue pearl.
tube(lambda t: wreath(t * tau), 0.141, R, rust, 67, 13)
tube(lambda t: wreath(t * tau) + 0.131 * Z, 0.023, R, bronze, 62)
for i in range(79):
    a = tau * i / 79
    u = sin(a) * X + cos(a) * Y
    v = Z.cross(u)
    p = wreath(a) + u * 0.145
    ring(p, 0.047 * v, 0.051 * Z, 0.009, R, bronze, 9, 5)
    spur(p, u * 0.091 + 0.071 * Z, 0.033, R, red)
for j, (c, u, v, axis) in enumerate(mouths):
    w = group(f"Polyp.{j}")
    radius = 0.168 if j else 0.124
    oval(
        c,
        radius * 1.19 * u,
        radius * 1.19 * v,
        0.177 * axis,
        bone if j == 7 else red,
        w,
        23,
        12,
    )
    for i in range(4):
        q = c + (0.021 + 0.037 * i) * axis
        r = 0.187 - 0.005 * i
        ring(q, r * u, r * v, 0.014, w, bronze if i == 1 else rust, 31)
    for i in range(19):
        a = tau * i / 19
        out = u * cos(a) + v * sin(a)
        p = c + 0.179 * out + 0.037 * axis
        spur(p, 0.079 * axis + 0.021 * out, 0.016, w, red if j != 7 else bone)
    if j == 7:
        # One calcareous mouth is sealed even at the height of the vote.
        oval(c + 0.126 * axis, 0.164 * u, 0.164 * v, 0.119 * axis, bone, w, 27, 12)
        for i in range(9):
            a = tau * i / 9
            tube(
                lambda t: c
                + 0.126 * axis
                + 0.122 * cos(t * pi * 0.5) * axis
                + 0.161 * sin(t * pi * 0.5) * (u * cos(a) + v * sin(a)),
                0.006,
                w,
                bronze,
                12,
            )
        continue
    oval(c + 0.145 * axis, 0.164 * u, 0.162 * v, 0.048 * axis, ink, w, 21, 8)
    for i in range(4):
        b = tau * i / 4
        w = group(f"Valve.{j}.{i}")

        def lip(t, q):
            a = b + (q - 0.5) * 1.59
            away = u * cos(a) + v * sin(a)
            r = 0.163 - 0.15 * t + 0.051 * sin(pi * t)
            return (
                c
                + away * r
                + (0.111 + 0.121 * t + 0.026 * sin(pi * t) + 0.007 * cos(q * 14)) * axis
            )

        grid(10, 9, lambda t, q: (lip(t, q), w, uv(58 + 31 * q, 521 + t * 41)), panel)
        for q in [0, 0.5, 1]:
            tube(lambda t: lip(t, q), 0.009, w, red if q == 0.5 else rust, 12, 5)
        tube(lambda q: lip(0.641, q), 0.009, w, shell, 13, 5)
        tube(lambda q: lip(0.842, q), 0.011, w, red, 13, 5)
        for z in [0.26, 0.71]:
            bead(lip(0.579, z), 0.013, w, rust)
# Interwoven roots attach the sphere to the ring. A smaller luminous
# core can leave the cup while its envelope stays rooted.
L = group("Lamp")
oval(lamp, 0.173 * X, 0.173 * Y, 0.173 * Z, aqua, L, 26, 17)
for j in range(9):
    a = tau * j / 9
    out = X * sin(a) + Y * cos(a)
    start = wreath(a)
    arc(
        [start, start.lerp(lamp, 0.431) - 0.154 * Z, lamp + 0.098 * out - 0.146 * Z],
        0.019,
        R,
        bronze,
        14,
    )
    tube(
        lambda t: lamp
        - 0.18 * cos(t * pi * 0.924) * Z
        + 0.181 * sin(t * pi * 0.924) * (sin(a + t) * X + cos(a + t) * Y),
        0.008,
        L,
        bronze,
        21,
    )
for j in range(4):
    a = 0.54 + j * 0.63
    ring(
        lamp - 0.181 * cos(a) * Z, 0.18 * sin(a) * X, 0.18 * sin(a) * Y, 0.006, L, slate
    )
oval(lamp + 0.141 * F, 0.084 * X, 0.063 * Y, 0.081 * Z, light, L)
w = group("Verdict")
oval(lamp, 0.117 * X, 0.117 * Y, 0.117 * Z, light, w, 23, 13)
for i in range(3):
    q = Q(Z, i * pi / 3)
    ring(lamp, q @ X * 0.147, 0.143 * Z, 0.011, w, aqua)
# Buttressed cup at the base of the throne: shell plates connect
# the front tendrils to the rear half of the sloping gallery.
for i in range(24):
    a = tau * i / 24
    out = sin(a) * X + cos(a) * Y
    u = Z.cross(out)
    start = root - 0.229 * Z
    arc(
        [
            start - 0.241 * Z,
            start + 0.494 * out - 0.021 * Z,
            start + 0.364 * out + 0.246 * Z,
        ],
        0.023,
        R,
        bronze if i % 3 == 0 else rust,
        11,
    )
    c = start + 0.451 * out
    oval(c, 0.081 * u, 0.039 * out, 0.168 * Z, red if i % 3 else bronze, R, 7, 5)
    bead(c + 0.041 * out, 0.026, R, shell)
for i in range(3):
    ring(
        root - 0.232 * Z + (0.116 * i - 0.116) * Z, 0.509 * X, 0.436 * Y, 0.021, R, rust
    )

# Eight planted rootlets propel the courthouse without tilting its seat.
oval(root - 0.223 * Z, 0.493 * X, 0.426 * Y, 0.313 * Z, rust, R, 24, 11)
for j, (a, b, c, out) in enumerate(pads):
    for st, u, v, r in [("Leg", a, b, 0.089), ("Shin", b, c, 0.068)]:
        w = group(f"{st}.{j}")
        oval(u, r * X, r * Y, r * Z, red, w, 11, 7)
        tube(lambda t: u.lerp(v, t), lambda t: r * (1 - 0.377 * t), w, rust, 9, 9)
        along = (v - u).normalized()
        x = along.orthogonal().normalized()
        y = along.cross(x)
        for i in range(3):
            t = 0.243 * i
            ring(
                u.lerp(v, t),
                r * (1 - 0.29 * t) * x,
                r * (1 - 0.29 * t) * y,
                0.011,
                w,
                red,
                11,
                5,
            )
    w = group(f"Foot.{j}")
    oval(c, 0.106 * out, 0.068 * Z.cross(out), 0.059 * Z, rust, w, 14, 8)
    for s in [-1, 0, 1]:
        p = c + 0.047 * s * Z.cross(out)
        arc(
            [p, p + 0.099 * out - 0.019 * Z, p + 0.143 * out - 0.049 * Z],
            lambda t: 0.026 - 0.017 * t,
            w,
            bronze,
            8,
        )
mesh.finish("Reef Verdict")
counts = dict(Idle=118, Move=52, Attack=116, Hit=34, Victory=124, Yield=96)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 116, b / 116, c / 116, d / 116)

    step = float(name == "Move")
    ask = cue(1, 21, 25, 46)
    open_vote = cue(19, 44, 57, 82)
    charge = cue(37, 52, 57, 79)
    strike = cue(51, 68, 68, 97)
    cool = cue(65, 78, 82, 111)
    hit = beat("Hit", 0, 0.237, 0.317, 0.641)
    tilt = beat("Hit", 0.229, 0.531, 0.588, 0.926)
    rise = beat("Victory", 0.079, 0.388, 0.674, 0.973)
    seal = beat("Victory", 0.321, 0.524, 0.595, 0.856)
    sink = beat("Yield", 0.087, 0.722)
    tuck = beat("Yield", 0.331, 0.918)
    nod = beat("Idle", 0.257, 0.417, 0.556, 0.862)
    b = sin(p)
    shift = V(
        (
            0.016 * b
            + 0.057 * step * cos(p)
            + 0.051 * ask
            - 0.043 * strike
            - 0.059 * hit,
            0.021 * cos(p) + 0.041 * ask - 0.103 * strike + 0.061 * hit,
            0.013 * b
            + 0.027 * step * sin(p * 2)
            + 0.049 * charge
            - 0.047 * strike
            - 0.074 * hit
            + 0.068 * rise
            - 0.117 * sink,
        )
    )
    key("Root", Q(), shift)
    key(
        "Reef",
        Q(
            Z,
            0.037 * b
            + 0.081 * step * cos(p)
            + 0.107 * ask
            - 0.141 * strike
            + 0.086 * hit
            + 0.19 * seal,
        )
        @ Q(
            X,
            0.024 * cos(p)
            + 0.064 * step
            - 0.107 * ask
            + 0.109 * strike
            - 0.095 * hit
            + 0.061 * tilt
            - 0.082 * rise
            + 0.157 * tuck,
        ),
    )
    key(
        "Chest",
        Q(
            Z,
            0.051 * b
            - 0.116 * ask
            + 0.047 * strike
            + 0.167 * hit
            - 0.093 * tilt
            + 0.072 * seal,
        )
        @ Q(
            X,
            0.031 * b
            + 0.113 * nod
            + 0.099 * ask
            - 0.138 * charge
            + 0.121 * strike
            - 0.179 * hit
            + 0.181 * tilt
            - 0.136 * rise
            + 0.241 * tuck,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.128 * sin(2 * p)
            - 0.271 * nod
            + 0.151 * ask
            - 0.19 * strike
            + 0.27 * hit
            + 0.156 * seal,
        )
        @ Q(
            X,
            0.073 * b
            + 0.088 * step
            + 0.155 * ask
            - 0.16 * charge
            + 0.211 * strike
            - 0.139 * hit
            + 0.126 * tilt
            - 0.231 * rise
            + 0.46 * tuck,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.134
            + 0.092 * sin(4 * p)
            + 0.204 * ask
            + 0.498 * strike
            + 0.193 * hit
            + 0.328 * seal,
        ),
    )
    for s in sides:
        key(
            f"Arm.{s}",
            Q(
                Y,
                -s
                * (
                    0.059 * b
                    + 0.107 * ask
                    + 0.143 * charge
                    + 0.295 * rise
                    - 0.076 * tuck
                ),
            )
            @ Q(
                X,
                -0.081 * step
                + 0.126 * ask
                - 0.229 * charge
                - 0.067 * strike
                + 0.142 * hit
                - 0.097 * rise,
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                X,
                -0.081 * cos(p + s)
                + 0.107 * ask
                - 0.348 * charge
                + 0.164 * strike
                + 0.329 * hit
                - 0.366 * rise
                + 0.229 * seal
                + 0.126 * tuck,
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                X,
                0.094 * b
                - 0.288 * charge
                - 0.56 * strike
                + 0.227 * tilt
                + 0.314 * seal
                + 0.179 * tuck,
            ),
        )
        key(
            f"Fan.{s}",
            Q(
                Z,
                s
                * (
                    0.139 * sin(p * 2)
                    + 0.214 * ask
                    + 0.433 * strike
                    - 0.136 * hit
                    + 0.377 * rise
                    - 0.441 * tuck
                ),
            ),
        )
        key(
            f"Tassel.{s}",
            Q(
                X,
                0.088 * sin(2 * p + s)
                + 0.127 * step
                + 0.214 * strike
                - 0.083 * hit
                - 0.179 * seal,
            ),
        )
    key(
        "Lamp",
        Q(Y, 0.069 * b + 0.228 * open_vote - 0.391 * strike + 0.22 * rise),
        0.017 * b * Z,
    )
    dest = V((0, -2.376, 1.091))
    point = lamp.lerp(dest - shift, strike) + 0.289 * sin(pi * strike) * Z
    key("Verdict", Q(X, 2 * tau * strike + 0.046 * b + 0.29 * hit), point - lamp)
    for j, (c, u, v, axis) in enumerate(mouths):
        # The last pale mouth refuses to open.
        n = 5 * j
        vote = cue(3 + n, 13 + n, 69 + n, 79 + n)
        f = (
            0.051 * sin(p + j)
            + 0.141 * vote
            - 0.104 * cool
            + 0.171 * hit
            - 0.106 * sink
        )
        key(
            f"Polyp.{j}",
            Q(u, f)
            @ Q(v, 0.061 * cos(p + j) + 0.14 * charge + 0.116 * tilt - 0.106 * seal),
        )
        if j == 7:
            continue
        for i in range(4):
            a = tau * i / 4
            angle = (
                0.283
                + 0.081 * sin(p * 2 + j)
                + 0.216 * step * max(0, sin(p - 0.639 * j))
                + 0.964 * vote
                + 0.267 * hit
                + 0.514 * rise
                + 0.129 * seal
            )
            key(f"Valve.{j}.{i}", Q(v * cos(a) - u * sin(a), angle))
    for j, (start, bend, tip, out) in enumerate(pads):
        phase = p - j * pi / 2
        travel = step * (0.118 * cos(phase) * F + 0.094 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(
            start, bend, tip, start + shift, tip + travel, -out + 0.163 * Z.cross(out)
        )
        key(f"Leg.{j}", top, slide)
        key(f"Shin.{j}", top.inverted() @ bottom)
        key(f"Foot.{j}", bottom.inverted())


bake(rig, tuple(counts.values()), pose)
