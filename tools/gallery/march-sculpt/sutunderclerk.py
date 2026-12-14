"""Sut the Underclerk • Receiver of rolls. Blender 4.3 -- model.glb."""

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
    "Sut the Underclerk", bpy.data.armatures.new("Pit of the Ninth Hour")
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
rng = random.Random(66237)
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
    wrist = V((s * 0.493, -0.297, 1.379)) if s < 0 else V((0.543, -0.231, 1.119))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
chin = head - 0.101 * Y - 0.113 * Z
stamp = arms[-1][2] - 0.087 * Y
scroll = arms[1][2] - 0.127 * Y
joint("Quill", chin, chin - 0.391 * Z, "Head")
joint("Drip", chin - 0.371 * Z, chin - 0.551 * Z, "Quill")
joint("Halo", head + 0.161 * Z, head + 0.267 * Z, "Head")
joint("Scroll", scroll, scroll - 0.301 * Z, "Hand.1")
joint("List", scroll - 0.237 * Z, scroll - 0.671 * Z, "Scroll")
joint("Seal", stamp, stamp + 0.371 * Z, "Hand.-1")
joint("Mantle", root + 0.213 * Y, root + 0.31 * Y - 0.791 * Z, "Root")
for s in sides:
    p = V((s * 0.166, -0.147, 1.711))
    joint(f"Stole.{s}", p, p - 0.369 * Z, "Chest")
    p = V((s * 0.297, -0.119, 1.623))
    joint(f"Bell.{s}", p, p - 0.241 * Z, "Chest")
    p = arms[s][2]
    joint(f"Cuff.{s}", p, p - 0.549 * Z, f"Forearm.{s}")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/ninth_hour/sut_the_underclerk.png"
if not source.exists():
    source = base / source.name
panel = mesh.front = paint("Hospice rolls", source)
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


iron = finish("Pit iron", (0.051, 0.027, 0.019), 0.676, 0.336)
gold = finish("Office", (0.429, 0.171, 0.043), 0.69, 0.319)
leather = finish("Cinder", (0.079, 0.024, 0.017), 0.216, 0.486)
red = finish("Kiln robes", (0.141, 0.013, 0.014))
shell = finish("Wax", (0.231, 0.026, 0.019), 0.23, 0.283)
parchment = finish("Skin parchment", (0.417, 0.224, 0.133), 0.03, 0.524)
vellum = finish("Stolen pages", (0.473, 0.271, 0.134))
black = finish("Soot", (0.011, 0.006, 0.004))
nib = finish("Signed", (0.636, 0.311, 0.071), 0.729, 0.271)
ink = finish("Black ink", (0.011, 0.007, 0.011), 0.413, 0.129)
tooth = finish("Plated teeth", (0.419, 0.237, 0.111), 0.791, 0.303)
pupil = finish("Furnace", (0.966, 0.041, 0.006), 0.219, 0.174, 2.62)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


w = group("Head")


def mask(t, v):
    a = v * tau
    u = sin(a)
    x = mesh.smooth(
        [0.017, 0.041, 0.056, 0.071, 0.088, 0.081, 0.069, 0.039, 0.001], 8 * t
    )
    y = mesh.smooth(
        [0.021, 0.049, 0.069, 0.089, 0.097, 0.091, 0.081, 0.066, 0.001], 8 * t
    )
    return head + V((x * u, -y * cos(a) - 0.081 * (1 - t) ** 3, -0.144 + 0.251 * t))


grid(
    46,
    58,
    lambda t, v: (mask(t, v), w, uv(514 + 43 * sin(tau * v), 227 - 129 * t)),
    panel,
)
for s in sides:
    c = head + V((s * 0.034, -0.092, 0.013))
    oval(c, 0.031 * X, 0.014 * Y, 0.014 * Z, black, w, 19, 9)
    bead(c - 0.014 * Y, 0.005, w, pupil)
    bead(c - 0.019 * Y, 0.002, w, black)
    arc(
        [
            c - 0.031 * s * X - 0.006 * Y,
            c + 0.014 * s * X + 0.024 * Z,
            head + 0.079 * s * X + 0.043 * Z,
        ],
        lambda t: 0.016 * (1 - 0.69 * t),
        w,
        parchment,
        16,
    )
    arc(
        [c - 0.023 * s * X - 0.011 * Z, c - 0.026 * Z, c + 0.031 * s * X - 0.012 * Z],
        0.004,
        w,
        leather,
        13,
    )
    arc(
        [
            c + 0.041 * s * X + 0.037 * Y,
            c + 0.044 * s * X - 0.024 * Z + 0.013 * Y,
            c + 0.011 * s * X - 0.043 * Z,
        ],
        0.006,
        w,
        parchment,
    )

    def horn(t):
        return head + V(
            (
                s * (0.047 + 0.164 * t + 0.053 * sin(4.814 * t)),
                0.076 * sin(pi * t) - 0.056 * t,
                0.046 + 0.089 * sin(5.717 * t) - 0.079 * t,
            )
        )

    tube(horn, lambda t: 0.057 * (1 - t**1.4), w, leather, 33, 9)
    for i in range(25):
        t = (i + 0.5) / 26
        r = 0.057 * (1 - t**1.4)
        d = (horn(t + 0.01) - horn(t - 0.01)).normalized()
        u = d.cross(Y).normalized()
        ring(horn(t), u * r, d.cross(u) * r, 0.004, w, iron, 11, 4)
for i in range(4):
    arc(
        [
            head
            + V(
                (
                    x,
                    -0.089 + 0.011 * i + 0.031 * abs(x),
                    0.037 + i * 0.011 + 0.004 * sin(137 * x),
                )
            )
            for x in [-0.039, -0.021, 0, 0.027, 0.039]
        ],
        0.0017,
        w,
        leather,
        14,
        5,
    )
arc(
    [head - 0.097 * Y, head - 0.123 * Y - 0.041 * Z],
    lambda t: 0.007 + 0.006 * t,
    w,
    parchment,
)
for i in range(-6, 7):
    p = head + V(
        (0.0071 * i, -0.11 + 0.016 * (i / 6) ** 2, -0.071 + 0.023 * (i / 6) ** 2)
    )
    oval(p, 0.006 * X, 0.004 * Y, 0.013 * Z, black, w, 7, 5)
    oval(p - 0.003 * Y, 0.0031 * X, 0.004 * Y, 0.009 * Z, tooth, w, 6, 4)
w = group("Halo")
p = head + 0.213 * Z
for i in range(5):
    ring(p + 0.007 * i * Z, X * 0.356, Y * 0.311, 0.008, w, iron, 65, 5)
for i in range(9):
    a = tau * i / 9
    q = p + V((0.356 * sin(a), -0.311 * cos(a), 0))
    bead(q, 0.016, w, gold)
    arc([q, q - 0.161 * Z], lambda t: 0.019 * (1 - t), w, iron)
w = group("Quill")


def vane(t):
    return chin + V((0.013 * sin(pi * t), -0.191 * sin(1.727 * t), -0.371 * t))


tube(vane, 0.007, w, ink, 27)
for s in sides:
    for j in range(33):
        t = 0.031 + 0.016 * j
        q = vane(t + 0.131) + s * 0.049 * sin(j * pi / 33 + 0.199) * X
        arc(
            [vane(t), q + 0.011 * Y, q - 0.037 * Z],
            lambda u: 0.008 * (1 - u),
            w,
            ink if j % 5 else iron,
            11,
            4,
        )
oval(vane(0.939), 0.016 * X, 0.016 * Y, 0.057 * Z, nib, w, 7, 6)
for i in range(2):
    bead(vane(1) - (0.061 + 0.047 * i) * Z, 0.008, group("Drip"), ink)

w = group("Chest")
oval(head - 0.21 * Z, 0.099 * X, 0.084 * Y, 0.216 * Z, leather, w)
for i in range(7):
    t = i / 7
    p = V((0, 0, 1.187 + 0.074 * i))
    r = 0.181 + 0.126 * t
    oval(p, r * X, 0.174 * Y, 0.101 * Z, iron, w, 21, 9)
    ring(p - 0.029 * Z, r * X, 0.177 * Y, 0.006, w, gold)
    for s in sides:
        arc(
            [
                p + 0.191 * s * X + 0.063 * Z,
                p - 0.151 * Y + 0.139 * s * X,
                p - 0.193 * Y - 0.087 * Z,
            ],
            0.018,
            w,
            iron,
        )
for s in sides:
    w = group(f"Stole.{s}")

    def sheet(t, v):
        return V(
            (
                s * (0.103 + 0.143 * v + 0.047 * t),
                -0.196 - 0.051 * t - 0.019 * sin(23 * t + 3 * v),
                1.746 - 0.846 * t + 0.067 * v,
            )
        )

    for j in range(8):
        t = j * 0.114
        grid(
            8,
            18,
            lambda u, v: (
                sheet(t + 0.163 * u, v)
                - 0.009 * (8 - j) * Y
                - 0.017 * u * Y
                + 0.007 * Z * sin(21 * v),
                w,
                uv(369 + 57 * v, 418 + 94 * u),
            ),
            panel,
        )
        for i in range(5):
            a = 0.181 + i * 0.154
            arc(
                [
                    sheet(t + 0.086, a) - (0.016 + 0.009 * (8 - j)) * Y,
                    sheet(t + 0.156, a + 0.041) - (0.021 + 0.009 * (8 - j)) * Y,
                ],
                0.0017,
                w,
                leather,
                7,
                4,
            )
    w = group(f"Bell.{s}")
    q = V((s * 0.297, -0.119, 1.623))
    for j in range(11):
        ring(
            q - 0.026 * j * Z,
            0.011 * (X if j % 2 else Y),
            0.019 * Z,
            0.004,
            w,
            gold,
            11,
            4,
        )
    b = q - 0.321 * Z
    oval(b, 0.037 * X, 0.037 * Y, 0.061 * Z, gold, w)
    ring(b - 0.041 * Z, 0.046 * X, 0.046 * Y, 0.009, w, nib)
    bead(b - 0.069 * Z, 0.017, w, iron)


def skirt(t, v):
    a = tau * v
    r = 0.219 + 0.267 * t + 0.031 * sin(23 * a + 3 * t)
    return V(
        (
            r * sin(a),
            -r * cos(a) + 0.084 * t,
            1.181 - 0.888 * t + 0.039 * sin(13 * a) * t + 0.039 * t * sin(26 * a),
        )
    )


def cloak(v):
    if v < 0.151 or v > 0.849:
        return group("Hem")
    if 0.341 < v < 0.659:
        return group("Mantle")
    if v <= 0.341:
        return group("Thigh.1")
    return group("Thigh.-1")


grid(
    31,
    127,
    lambda t, v: (skirt(t, v), cloak(v), uv(422 + 37 * sin(tau * v), 903 + 336 * t)),
    panel,
)
for j in range(29):
    v = j / 29
    tube(lambda t: skirt(t, v), 0.009, cloak(v), red, 21, 5)
for i in range(7):
    p = V((0, -0.232 - 0.021 * i, 1.141 - 0.079 * i))
    w = group("Hem")

    def scale(t, v):
        return p + V(
            (
                0.124 * (2 * v - 1) * (1 - 0.294 * t),
                -0.041 * t - 0.061 * sin(v * pi),
                -0.079 * t - 0.084 * t * sin(v * pi),
            )
        )

    grid(7, 21, lambda t, v: (scale(t, v), w, uv(479 + 86 * v, 676 + 121 * t)), panel)
    tube(lambda v: scale(1, v), 0.004, w, gold, 21)
    tube(lambda t: scale(t, 0.5), 0.005, w, iron, 11)
    for s in sides:
        bead(scale(0.741, 0.5 + 0.327 * s), 0.007, w, gold)
for j in range(5):
    w = group("Chest")
    p = head - 0.129 * Z - 0.034 * j * Z
    r = 0.107 + 0.026 * j
    ring(p, r * X, 0.109 * Y, 0.023, w, red)
    ring(p + 0.013 * Z, r * X, 0.12 * Y, 0.009, w, iron)
    for s in sides:
        arc(
            [
                p + s * r * X,
                p - 0.151 * Y + s * 0.116 * X - 0.069 * Z,
                p - 0.163 * Y - 0.121 * Z,
            ],
            0.019,
            w,
            iron,
            17,
        )
        arc(
            [
                p + s * r * X,
                p - 0.169 * Y + s * 0.116 * X - 0.069 * Z,
                p - 0.178 * Y - 0.121 * Z,
            ],
            0.004,
            w,
            gold,
            17,
        )
        c = p + 0.09 * s * X + 0.126 * Y
        arc([p + s * r * X, c, p + 0.149 * Y - 0.057 * Z], 0.012, w, leather, 15)
        ring(c, 0.024 * X, 0.023 * Z, 0.004, w, gold, 13, 5)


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
        panel if bare else iron,
    )
    for i in range(4 if leg else 2):
        t = 0.147 + 0.211 * i
        tube(lambda b: skin(t, b), 0.006, w, gold, 18, 6)
    if not bare:
        for j in [1, 5, 9, 13]:
            tube(lambda t: skin(t, j / 14), 0.004, w, leather if leg else iron, 21, 5)
    bead(q, r * 0.861, w, iron)
    bead(k, r * 0.627, w, iron)


for s in sides:
    a, k, h = legs[s]
    plate_limb(a, k, 0.109, group(f"Thigh.{s}"), True)
    plate_limb(k, h, 0.091, group(f"Shin.{s}"), True)
    w = group(f"Foot.{s}")
    oval(h - 0.067 * Z - 0.047 * Y, 0.091 * X, 0.191 * Y, 0.044 * Z, iron, w, 24, 12)
    oval(h - 0.021 * Y - 0.039 * Z, 0.083 * X, 0.169 * Y, 0.067 * Z, iron, w, 24, 12)
    for i in range(4):
        p = h - 0.049 * i * Y - 0.017 * Z
        arc(
            [p - 0.079 * X - 0.043 * Z, p + 0.031 * Z, p + 0.079 * X - 0.043 * Z],
            0.009,
            w,
            gold,
        )
    a, k, h = arms[s]
    plate_limb(a, k, 0.113, group(f"Arm.{s}"), bare=True)
    plate_limb(k, h, 0.079, group(f"Forearm.{s}"))
    w = group(f"Arm.{s}")
    for j in range(3):
        p = a + V((s * (0.046 + 0.056 * j), 0, 0.017 - 0.07 * j))
        oval(p, 0.173 * X, 0.177 * Y, 0.137 * Z, iron, w, 19, 11)
        for i in range(8):
            d = X * sin(i * 0.785) + Y * cos(i * 0.785)
            arc(
                [
                    p + 0.147 * Z,
                    p + 0.121 * d + 0.113 * Z,
                    p + 0.174 * d,
                    p + 0.189 * d - 0.074 * Z,
                ],
                0.007,
                w,
                gold,
                17,
            )
        arc([p + 0.084 * Z, p + 0.246 * Z], lambda t: 0.034 * (1 - t), w, iron)
    w = group(f"Cuff.{s}")
    p = h + 0.091 * Y

    def cuff(t, v):
        return p + V(
            (
                0.079 * s * t + 0.099 * sin(v * tau),
                0.201 * t + 0.094 * cos(v * tau),
                0.049 - 0.511 * t + 0.071 * sin(31 * v) * t,
            )
        )

    grid(
        17,
        38,
        lambda t, v: (cuff(t, v), w, uv(246 + 14 * sin(3 * v), 616 + 181 * t)),
        panel,
    )
    ring(p, 0.094 * X, 0.094 * Y, 0.011, w, gold)
    w = group(f"Hand.{s}")
    c = stamp if s < 0 else scroll
    r = 0.023 if s < 0 else 0.091
    arc([h, c + (r + 0.017) * Y], 0.041, w, parchment)
    for j in range(4):
        q = c + Z * (j - 1.5) * 0.027
        arc(
            [
                q + (r + 0.016) * Y,
                q + s * (r + 0.011) * X,
                q - (r + 0.009) * Y,
                q - 0.043 * s * X - r * Y,
            ],
            lambda t: 0.015 * (1 - t * 0.319),
            w,
            parchment,
            19,
        )
        bead(q - 0.041 * s * X - r * Y, 0.01, w, leather)
    arc(
        [
            c + (r + 0.021) * Y,
            c - (r + 0.014) * s * X + 0.043 * Z,
            c - (r + 0.009) * s * X + 0.071 * Z,
        ],
        0.015,
        w,
        parchment,
        13,
    )

w = group("Seal")
arc([stamp - 1.203 * Z, stamp + 0.273 * Z], 0.024, w, iron)
for j in range(8):
    p = stamp + (0.17 - j * 0.186) * Z
    ring(p, X * 0.039, Y * 0.039, 0.007, w, gold)
p = stamp + 0.376 * Z
oval(p, 0.161 * X, 0.121 * Y, 0.161 * Z, gold, w, 31, 19)
for j in range(5):
    ring(p - (0.091 + 0.008 * j) * Y, 0.134 * X, 0.134 * Z, 0.011, w, gold)
p -= 0.129 * Y
oval(p, 0.134 * X, 0.011 * Y, 0.134 * Z, leather, w, 24, 8)
for j in range(4):
    a = j * tau / 4
    d = sin(a) * X + cos(a) * Z
    ring(p - 0.016 * Y + 0.071 * d, 0.043 * X, 0.043 * Z, 0.006, w, nib)
    arc([p - 0.016 * Y, p - 0.016 * Y + 0.077 * d], 0.009, w, gold)
w = group("Scroll")
grid(
    27,
    39,
    lambda t, v: (
        scroll
        + V(
            (
                0.093 * sin(v * tau),
                -0.093 * cos(v * tau),
                0.549 * (t - 0.5) + 0.013 * sin(v * 29),
            )
        ),
        w,
        uv(792 + 41 * sin(v * tau), 647 - 219 * t),
    ),
    panel,
)
for s in sides:
    d = scroll + s * 0.269 * Z
    oval(d, 0.091 * X, 0.091 * Y, 0.009 * Z, leather, w)
    tube(
        lambda t: d
        + (X * sin(29 * t) + Y * cos(29 * t)) * (0.017 + 0.086 * t)
        + 0.011 * s * Z,
        0.007,
        w,
        vellum,
        71,
        5,
    )
for j in [-1, 0, 1]:
    p = scroll + 0.166 * j * Z
    ring(p, 0.09 * X, 0.09 * Y, 0.014, w, leather)
    oval(p - 0.09 * Y, 0.039 * X, 0.019 * Y, 0.039 * Z, shell, w, 13, 6)
    ring(p - 0.107 * Y, 0.026 * X, 0.026 * Z, 0.005, w, shell)
w = group("List")


def page(t, v):
    return scroll + V(
        (
            0.209 * (v - 0.5) + 0.031 * sin(8 * t),
            0.087 - 0.091 * t - 0.091 * sin(8 * t),
            -0.219 - 0.564 * t + 0.017 * sin(26 * v) * t,
        )
    )


grid(33, 29, lambda t, v: (page(t, v), w, uv(732 + 83 * v, 709 + 367 * t)), panel)
oval(page(0.917, 0.517) - 0.011 * Y, 0.036 * X, 0.017 * Y, 0.036 * Z, shell, w)
w = group("Seal")
for i in range(19):
    a = tau * i / 19
    d = cos(a) * X + sin(a) * Z
    bead(stamp + 0.376 * Z + 0.123 * d + 0.081 * Y, 0.011, w, gold)

mesh.finish("Receiver of rolls")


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
            Z,
            0.117
            + 0.093 * breath
            + 0.239 * gather
            - 0.367 * cast
            + 0.296 * hit
            - 0.411 * examine
            + 0.281 * exchange,
        )
        @ Q(
            X,
            0.073
            + 0.036 * cos(p)
            + 0.176 * focus
            - 0.144 * cast
            - 0.211 * hit
            + 0.117 * exchange
            + 0.311 * bow,
        ),
    )
    key(
        "Halo",
        Q(
            Y,
            0.044 * cos(p)
            + 0.083 * step
            + 0.116 * gather
            - 0.164 * cast
            + 0.181 * hit
            - 0.197 * exchange
            + 0.141 * bow,
        ),
    )
    key(
        "Quill",
        Q(
            X,
            -0.056
            + 0.061 * breath
            + 0.123 * step
            - 0.231 * gather
            - 0.239 * cast
            - 0.191 * hit
            - 0.134 * exchange
            - 0.217 * bow,
        )
        @ Q(
            Y,
            0.103 * cos(p)
            + 0.147 * step
            - 0.219 * gather
            + 0.136 * cast
            - 0.194 * hit
            + 0.261 * examine
            - 0.163 * bow,
        ),
    )
    key(
        "Drip",
        Q(),
        -Z
        * (
            0.017 * breath
            + 0.113 * cue(7, 18, 21, 29)
            + 0.231 * cue(27, 41, 47, 74)
            + 0.127 * hit
            + 0.081 * examine
        ),
    )
    key(
        "Mantle",
        Q(
            X,
            0.061 * cos(p)
            + 0.133 * step
            + 0.213 * cast
            + 0.126 * hit
            + 0.231 * examine
            + 0.173 * bow,
        ),
    )
    key("Seal", Q())
    key(
        "Scroll",
        Q(
            Y,
            0.077 * sin(p)
            + 0.147 * focus
            - 0.214 * cast
            + 0.123 * hit
            + 0.317 * examine,
        ),
    )
    key(
        "List",
        Q(
            X,
            0.113 * cos(p)
            + 0.173 * step
            + 0.227 * gather
            - 0.319 * cast
            + 0.221 * hit
            - 0.356 * examine
            + 0.213 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.813 * s
        key(
            f"Stole.{s}",
            Q(
                X,
                0.046 * sin(phase)
                - 0.043
                - 0.161 * step
                - 0.141 * gather
                - 0.173 * cast
                - 0.181 * hit
                - 0.251 * examine
                - 0.161 * bow,
            ),
        )
        key(
            f"Bell.{s}",
            Q(
                X,
                0.144 * sin(phase)
                + 0.217 * step
                + 0.221 * gather
                - 0.396 * cast
                + 0.319 * hit
                - 0.341 * exchange
                + 0.263 * bow,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = V(
                (
                    -0.573 + 0.033 * sin(p) + 0.279 * cast - 0.146 * hit,
                    -0.357
                    + 0.069 * step * cos(p)
                    + 0.163 * gather
                    - 0.517 * cast
                    - 0.147 * examine,
                    1.559
                    + 0.027 * sin(p)
                    + 0.043 * step
                    + 0.266 * gather
                    - 0.017 * cast
                    + 0.123 * hit
                    + 0.276 * examine
                    + 0.049 * bow,
                )
            )
            rotation = Q(Z, 0.036 * sin(p) - 0.116 * cast + 0.093 * gather) @ Q(
                X,
                0.071 * sin(p)
                + 0.101 * step
                - 0.779 * gather
                + 1.616 * cast
                - 0.181 * hit
                + 0.141 * examine
                - 0.191 * bow,
            )
        else:
            target = V(
                (
                    0.513
                    + 0.031 * sin(phase)
                    - 0.114 * gather
                    + 0.139 * cast
                    - 0.134 * hit
                    - 0.171 * examine
                    - 0.217 * bow,
                    -0.367
                    + 0.119 * step * cos(p)
                    - 0.116 * gather
                    + 0.121 * cast
                    - 0.074 * hit
                    - 0.197 * examine
                    - 0.151 * bow,
                    1.384
                    + 0.046 * cos(p)
                    - 0.053 * step
                    + 0.121 * gather
                    - 0.137 * cast
                    + 0.117 * hit
                    + 0.216 * examine
                    - 0.059 * bow,
                )
            )
            rotation = Q(
                Y,
                0.236
                + 0.131 * breath
                - 0.174 * gather
                + 0.219 * cast
                - 0.149 * hit
                - 0.361 * examine
                + 0.167 * bow,
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.007
        )
        top, low, slide = solve(
            a, k, h, start, target, s * 0.571 * X + 0.211 * Y - 0.951 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)
        key(
            f"Cuff.{s}",
            low.inverted()
            @ Q(
                X,
                0.096 * cos(phase)
                + 0.173 * step
                + 0.146 * gather
                + 0.411 * cast
                - 0.241 * hit
                + 0.261 * examine
                - 0.119 * bow,
            ),
        )


bake(rig, (116, 48, 94, 26, 112, 76), pose)
