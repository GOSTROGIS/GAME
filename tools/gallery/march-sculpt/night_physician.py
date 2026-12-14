"""Night Physician • Shuttered ward. Blender 4.3 -- model.glb."""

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
    "Night Physician", bpy.data.armatures.new("Architectural Excision")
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
rng = random.Random(58125)
rand = rng.uniform
root = V((0, 0.014, 1.156))
chest = V((0, 0, 1.362))
head = V((0, -0.029, 1.976))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.281 * Z, "Chest")
arms = {}
legs = {}
for s in sides:
    a = V((0.281 * s, 0.047, 1.874))
    k = V((0.417 * s, -0.112, 1.573))
    h = V((0.288 * s, -0.46, 1.497))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.127 * s * X, "Root")
    elbow = h + 0.331 * s * X - 0.039 * Z
    top = elbow + 0.136 * s * X + 0.133 * Z + 0.052 * Y
    joint(f"Reverse.{s}", h, elbow, f"Hand.{s}")
    joint(f"Cuff.{s}", elbow, top, f"Reverse.{s}")
    joint(
        f"Train.{s}", V((0.279 * s, 0.113, 1.202)), V((0.481 * s, 0.177, 0.191)), "Root"
    )
    joint(f"Fall.{s}", h, h - 0.534 * Z, f"Hand.{s}")
    joint(
        f"Lantern.{s}",
        V((0.546 * s, 0.168, 1.78)),
        V((0.577 * s, 0.161, 1.374)),
        "Chest",
    )
    joint(
        f"Drop.{s}",
        V((0.331 * s, -0.291, 1.439)),
        V((0.361 * s, -0.301, 0.791)),
        f"Forearm.{s}",
    )
    a = V((s * 0.124, 0, 1.097))
    k = V((s * 0.145, -0.073, 0.593))
    h = V((s * 0.179, 0.033 + s * 0.114, 0.123))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.128 * F, f"Shin.{s}")


def line(t):
    return V(
        (0.288 * (2 * t - 1), -0.46 - 0.071 * sin(t * pi), 1.497 - 0.172 * sin(t * pi))
    )


for i in range(33):
    p = line(i / 32)
    joint(f"Cord.{i}", p, p + 0.061 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Pleurisy",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/shuttered-ward/night-physician-v3.png",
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


coat = finish("Surgical cloth", (0.267, 0.206, 0.164), 0.092, 0.649)
canvas = finish("Husk", (0.534, 0.446, 0.338), 0.043, 0.576)
silk = finish("Tallow", (0.679, 0.594, 0.473), 0.043, 0.61)
leather = finish("Oiled leather", (0.041, 0.021, 0.012), 0.169, 0.427)
strap = finish("Belting", (0.138, 0.079, 0.047), 0.243, 0.519)
iron = finish("Latch", (0.098, 0.084, 0.063), 0.681, 0.484)
gold = finish("Oxidized gilt", (0.299, 0.164, 0.078), 0.773, 0.361)
blank = finish("Room without doors", (0.003, 0.002, 0.001), 0.009, 0.937)
skin = finish("Waxen flesh", (0.472, 0.306, 0.201), 0.086, 0.543)
shade = finish("Palm line", (0.259, 0.143, 0.094), 0.067, 0.614)
red = finish("Examination red", (0.449, 0.013, 0.007), 0.027, 0.438, 0.42)
light = finish("Night round", (0.992, 0.576, 0.167), 0.101, 0.391, 2.129)
for m, c in [(red, (0.346, 0.015, 0.008)), (light, (0.831, 0.323, 0.082))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
H = group("Head")
R = group("Root")
B = group("Chest")


def uv(x, y):
    return (x / 479, 1 - y / 719)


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


# An oval cut away low on the front. The turn of the lining at
# the edge lets the camera see into the empty neck from above.
def collar(t, v, inner=False):
    a = tau * v
    radius = (
        0.169
        - 0.026 * t
        + 0.008 * cos(9 * a + 6 * t)
        + 0.003 * cos(24 * a - t * 4)
        - 0.016 * inner
    )
    return head + V(
        (
            radius * sin(a),
            -(radius + 0.027) * cos(a) - 0.061 * t,
            -0.123
            + 0.318 * t
            - t * (0.094 * cos(a) + 0.038 * sin(a) - 0.009 * sin(4 * a)),
        )
    )


grid(
    27,
    72,
    lambda t, v: (collar(t, v), H, uv(194 + 5 * cos(tau * v), 147 - 75 * t)),
    panel,
)
grid(
    18,
    72,
    lambda t, v: (collar(t, v, True), H, uv(215 + 3 * sin(tau * v), 76 + 16 * t)),
    leather,
    True,
)
grid(1, 72, lambda t, v: (collar(1, v, t), H, uv(213, 71)), gold)
for i in range(4):
    tube(
        lambda t: collar(1 - 0.054 * i, t), 0.006, H, gold if i % 2 == 0 else strap, 61
    )
    tube(lambda t: collar(1 - 0.047 * i, t, True), 0.004, H, strap, 61)
for j in range(37):
    p = collar(0.937, j / 37)
    q = collar(0.949, (j + 0.57) / 37)
    arc([p, q], 0.0024, H, silk, 3, 4)
    if j % 3 == 1:
        bead(collar(0.864, j / 37), 0.008, H, gold)
oval(head - 0.041 * Z - 0.026 * Y, 0.142 * X, 0.164 * Y, 0.045 * Z, blank, H, 31, 12)
for j in range(13):
    tube(lambda t: collar(0.847 * t, j / 13), 0.006, H, coat, 17, 5)


# The coat has a fitted upper body and a skirt of knife pleats with
# a return at each lapel. Leave the low front opening for the feet.
def field(t, a):
    x, y, z = profile(
        [
            (0.433, 0.338, 0.183),
            (0.361, 0.286, 0.531),
            (0.309, 0.232, 0.919),
            (0.256, 0.187, 1.294),
            (0.259, 0.194, 1.536),
            (0.29, 0.187, 1.789),
            (0.269, 0.142, 1.897),
            (0.127, 0.119, 1.964),
        ],
        t,
    )
    dr = (0.033 - 0.025 * t) * cos(a * 19 + 1.01 * sin(a * 6 + t * 3)) + 0.007 * sin(
        a * 41 - 3 * t
    )
    return V(
        (
            (x + dr) * sin(a),
            -(y + dr) * cos(a) + 0.11 * (1 - t) ** 2,
            z + (1 - t) ** 4 * (0.031 * cos(a * 11) + 0.022 * sin(37 * a)),
        )
    )


def wt(t):
    return mix("Root", "Chest", ease((t - 0.366) / 0.273))


grid(
    63,
    143,
    lambda t, v: (
        field(t, tau * v),
        wt(t),
        uv(237 + 5 * sin(v * tau * 11), 512 - 335 * t),
    ),
    leather,
)
for j in range(12):
    t = 0.489 + 0.043 * j
    tube(
        lambda u: field(t, tau * u) + 0.006 * F,
        0.008,
        wt(t),
        strap if j % 3 else iron,
        61,
        5,
    )
for s in sides:
    # Overlapping hems. The front and back share the same folded surface.
    def fold(t, u):
        a = 0.17 + 0.023 * sin(t * pi * 2) + 0.043 * t + (pi - 0.168) * u
        out = V((sin(a) * s, -cos(a), 0))
        return field(t, a * s) + out * (0.053 - 0.024 * t + 0.011 * cos(a * 36))

    def drape(t):
        return (
            mix(f"Train.{s}", "Root", ease((t - 0.189) / 0.176)) if t < 0.372 else wt(t)
        )

    grid(
        57,
        123,
        lambda t, u: (
            fold(t, u),
            drape(t),
            uv(167 + 11 * cos(29 * u * tau), 498 - 326 * t),
        ),
        panel,
        s < 0,
    )
    for j in range(12):
        u = (j + 0.11) / 12
        tube(lambda t: fold(t, u), lambda t: 0.021 - 0.014 * t, drape, coat, 51, 6)
        if j % 3 == 0:
            tube(lambda t: fold(t, u + 0.012), 0.005, drape, strap, 46, 4)
    for j in range(3):
        tube(
            lambda t: fold(t, 0.011 * j) + 0.013 * F,
            0.012 if j == 0 else 0.006,
            drape,
            strap if j == 0 else gold,
            52,
            6,
        )
    # Seam stitches and separate torn ribbons cross the back.
    for j in range(39):
        p = fold(j / 39, 0.018) + 0.022 * F
        bead(p, 0.004, drape(j / 39), canvas)
    for j in range(7):
        u = 0.361 + 0.084 * j

        def ribbon(t, v):
            f = 0.811 - 0.722 * t
            a = (
                u
                + 0.032 * t
                + 0.011 * sin(pi * t * 3 + j)
                + 0.052 * v * (1 - 0.96 * t**6)
            )
            p = fold(f, a)
            q = V((s * sin(a * pi), -cos(a * pi), 0))
            return p + 0.083 * (t + 0.174 * sin(pi * v)) * q

        grid(
            33,
            5,
            lambda t, v: (
                ribbon(t, v),
                drape(0.811 - 0.722 * t),
                uv(313 + 9 * v, 181 + 353 * t),
            ),
            panel,
            s > 0,
        )
        tube(
            lambda t: ribbon(t, 0.661),
            0.005,
            lambda t: drape(0.811 - 0.722 * t),
            coat,
            29,
            4,
        )
    # Shoulder braces meet the scales above each shoulder.
    points = [
        V((s * 0.219, -0.179, 1.373)),
        V((s * 0.193, -0.203, 1.652)),
        V((s * 0.174, -0.097, 1.957)),
        V((s * 0.181, 0.111, 1.946)),
        V((s * 0.223, 0.149, 1.694)),
        V((s * 0.153, 0.239, 1.343)),
    ]
    for i in range(4):
        tube(
            lambda t: path(points, t) + X * (i - 1.5) * 0.016,
            0.015,
            B,
            strap if i % 3 == 0 else leather,
            39,
        )
    for j in range(19):
        p = path(points, j / 19)
        bead(p + 0.022 * (F if j < 10 else Y), 0.007, B, gold)
for i in range(4):
    ring(
        V((0, 0.006, 1.278 - i * 0.019)),
        0.324 * X,
        0.268 * Y,
        0.016,
        R,
        leather if i % 2 else strap,
        53,
    )
for j in range(3):
    p = V((0.034 + j * 0.062, -0.229, 1.237))
    q = p + V((-0.091 + j * 0.059, -0.058, -0.411 + 0.093 * j))
    arc([p, q], 0.006, R, gold)
    for i in range(17):
        bead(p.lerp(q, i / 16), 0.009, R, iron)
    oval(q, 0.036 * X, 0.014 * Y, 0.046 * Z, leather, R)
    ring(q + 0.014 * F, 0.031 * X, 0.041 * Z, 0.006, R, gold)
    arc([q + 0.026 * F + 0.034 * Z, q + 0.026 * F - 0.026 * Z], 0.004, R, gold)

for s, (a, k, h) in legs.items():
    for n, p, q, r in [("Thigh", a, k, 0.081), ("Shin", k, h, 0.062)]:
        w = group(f"{n}.{s}")
        tube(lambda t: p.lerp(q, t), r, w, leather, 9, 8)
        oval(p, r * X, r * Y, r * Z, leather, w)
    w = group(f"Foot.{s}")
    oval(h, 0.068 * X, 0.072 * Y, 0.087 * Z, leather, w)
    p = h + 0.063 * F - 0.066 * Z
    oval(p, 0.067 * X, 0.157 * Y, 0.0567 * Z, strap, w, 21, 10)
    ring(p - 0.014 * Z, 0.067 * X, 0.151 * Y, 0.009, w, iron)
    for i in range(4):
        ring(p + 0.038 * i * F, 0.065 * X, 0.051 * Z, 0.005, w, leather, 21)
for s, (a, k, h) in arms.items():
    up = group(f"Arm.{s}")
    low = group(f"Forearm.{s}")
    cuff = group(f"Cuff.{s}")
    rev = group(f"Reverse.{s}")
    oval(a, 0.117 * X, 0.109 * Y, 0.116 * Z, coat, up)
    oval(k, 0.106 * X, 0.112 * Y, 0.111 * Z, canvas, low)
    for u, v, w, r in [(a, k, up, 0.117), (k, h + 0.059 * Y, low, 0.122)]:
        axis = (v - u).normalized()
        x = axis.orthogonal().normalized()
        y = axis.cross(x)

        def sleeve(t, f):
            b = tau * f
            bulge = 0.009 * cos(t * 44 + b * 4) + 0.005 * cos(b * 16)
            return u.lerp(v, t) + (r + bulge - 0.011 * t) * (x * sin(b) + y * cos(b))

        grid(
            26,
            28,
            lambda t, f: (sleeve(t, f), w, uv(132 + 14 * sin(f * tau), 138 + t * 68)),
            panel,
            True,
        )
        for i in range(9):
            t = 0.131 + 0.106 * i
            tube(
                lambda f: sleeve(t + 0.024 * sin(2 * tau * f), f),
                0.009,
                w,
                canvas if i % 3 else coat,
                24,
                5,
            )
    oval(h + 0.063 * Y, 0.106 * X, 0.018 * Y, 0.111 * Z, blank, low)
    ring(h + 0.064 * Y, 0.107 * X, 0.109 * Z, 0.011, low, strap, 29)
    # Skin emerges from the far cuffs and bends back into the coat.
    elbow = h + 0.331 * s * X - 0.039 * Z
    top = elbow + 0.136 * s * X + 0.133 * Z + 0.052 * Y
    tube(
        lambda t: h.lerp(elbow, t),
        lambda t: 0.041 + 0.022 * t + 0.011 * sin(t * pi),
        rev,
        skin,
        17,
        13,
    )
    oval(elbow, 0.068 * X, 0.063 * Y, 0.066 * Z, skin, cuff, 19, 9)
    tube(lambda t: elbow.lerp(top, t), lambda t: 0.061 + 0.026 * t, cuff, skin, 11, 12)
    for j in range(4):
        arc(
            [
                h + 0.037 * F + 0.023 * (j - 1.5) * Z,
                h + 0.117 * s * X + 0.049 * F + 0.022 * (j - 1.5) * Z,
                elbow + 0.048 * F + 0.016 * (j - 1.5) * Z,
            ],
            0.004,
            rev,
            shade,
        )
    axis = (top - elbow).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)
    for i in range(5):
        p = top - 0.034 * axis + 0.023 * i * axis
        ring(
            p, 0.092 * x, 0.103 * y, 0.024, cuff, coat if i % 3 == 0 else canvas, 26, 7
        )
        ring(p + 0.019 * axis, 0.109 * x, 0.119 * y, 0.004, cuff, strap, 26, 5)
    oval(top + 0.052 * axis, 0.093 * x, 0.107 * y, 0.012 * axis, leather, cuff)
    w = group(f"Fall.{s}")
    for i in range(5):
        p = h + 0.091 * Y + 0.048 * (i - 2) * X

        def clothpanel(t, f):
            return (
                p
                + 0.04 * (f - 0.5) * X
                + 0.082 * t * s * X
                + (0.181 * t + 0.016 * cos(19 * t) + 0.01 * sin(7 * f)) * Y
                - (0.446 + 0.164 * sin(i * 2 + 1.174)) * t * Z
            )

        grid(
            19,
            5,
            lambda t, f: (clothpanel(1 - t, f), w, uv(147 + 6 * f, 237 + 61 * (1 - t))),
            panel,
        )
        tube(lambda t: clothpanel(t, 0.11), 0.006, w, strap, 17, 5)

    # Four curling fingers and an opposed thumb close on the line.
    hand = group(f"Hand.{s}")
    oval(h + 0.016 * Y + 0.028 * Z, 0.081 * X, 0.047 * Y, 0.049 * Z, skin, hand, 21, 11)
    for j in range(4):
        p = h + s * (0.032 * j - 0.051) * X
        top = p + 0.051 * F + 0.043 * Z
        hook = p + 0.044 * F - 0.016 * Z
        end = p + 0.013 * Y - 0.037 * Z
        arc(
            [p + 0.036 * Y + 0.051 * Z, top, hook, end],
            lambda t: 0.019 - 0.006 * t,
            hand,
            skin,
            17,
            8,
        )
        oval(top, 0.018 * X, 0.018 * Y, 0.017 * Z, skin, hand)
        oval(end, 0.013 * X, 0.014 * Y, 0.013 * Z, skin, hand)
        oval(hook + 0.016 * F, 0.009 * X, 0.003 * Y, 0.014 * Z, canvas, hand, 8, 5)
        arc(
            [top - 0.009 * X + 0.016 * F, top + 0.011 * X + 0.016 * F],
            0.0013,
            hand,
            shade,
        )
    end = h - 0.021 * s * X - 0.041 * Z + 0.022 * Y
    arc(
        [
            h + 0.051 * Y + 0.026 * Z - 0.048 * s * X,
            h - 0.072 * s * X + 0.019 * Y - 0.019 * Z,
            end,
        ],
        0.021,
        hand,
        skin,
        13,
        8,
    )
    oval(end, 0.02 * X, 0.019 * Y, 0.018 * Z, skin, hand)
    # A vented three-layer cape crosses the shoulder seam.
    for j in range(3):

        def cap(t, v):
            angle = tau * v
            rise = 0.134 - 0.113 * t - 0.037 * j
            r = (
                0.046
                + 0.062 * sin(pi * t / 2)
                + 0.022 * j
                + 0.007 * cos(9 * angle + t * 7)
            )
            return a + V(
                (r * sin(angle), r * cos(angle), rise - 0.029 * t * cos(angle * 2))
            )

        grid(
            9,
            32,
            lambda t, v: (cap(t, v), up, uv(161 + 6 * sin(tau * v), 139 + 34 * t)),
            panel,
        )
        tube(lambda v: cap(1, v), 0.008, up, strap if j == 1 else canvas, 37)
        for i in range(13):
            bead(cap(0.956, i / 13), 0.005, up, gold)
    oval(a + 0.118 * Z, 0.061 * X, 0.069 * Y, 0.024 * Z, strap, up)
    for i in [-1, 1]:
        arc(
            [
                elbow + 0.051 * F - 0.029 * Z + i * 0.01 * X,
                elbow + 0.063 * F,
                elbow + 0.052 * F + 0.031 * Z + i * 0.01 * X,
            ],
            0.002,
            cuff,
            shade,
        )


def lamp(c, w):
    oval(c, 0.033 * X, 0.033 * Y, 0.056 * Z, light, w, 18, 9)
    for i in sides:
        for j in [0, 1]:
            ring(
                c + (0.056 + 0.013 * j) * i * Z,
                0.046 * X,
                0.046 * Y,
                0.009,
                w,
                gold if j == 1 else iron,
                17,
            )
        oval(c + 0.077 * i * Z, 0.047 * X, 0.047 * Y, 0.016 * Z, iron, w)
    for j in range(6):
        p = c + 0.046 * (sin(tau * j / 6) * X + cos(tau * j / 6) * Y)
        arc([p + 0.063 * Z, p - 0.063 * Z], 0.005, w, iron)
    ring(c - 0.098 * Z, 0.018 * X, 0.021 * Z, 0.005, w, gold, 14)


for s in sides:
    hook = V((0.546 * s, 0.168, 1.78))
    anchor = V((0.331 * s, -0.291, 1.439))
    p = V((0.196 * s, 0.149, 1.473))
    q = V((0.487 * s, 0.156, 1.951))
    arc([p, q], 0.026, B, leather)
    arc([p + 0.008 * Z, q + 0.019 * Z, hook], 0.009, B, gold)
    ring(q, 0.026 * X, 0.032 * Z, 0.009, B, iron)
    arc([p + 0.241 * Z, hook], 0.018, B, iron)
    for i in range(7):
        ring(p.lerp(q, i / 7), 0.028 * X, 0.029 * Y, 0.006, B, gold, 13)
    for n, start, length in [("Lantern", hook, 0.397), ("Drop", anchor, 0.591)]:
        w = group(f"{n}.{s}")
        for j in range(17):
            ring(
                start - j * length / 17 * Z,
                0.008 * (X if j % 2 else Y),
                0.019 * Z,
                0.003,
                w,
                gold,
                11,
                4,
            )
        lamp(start - (length + 0.071) * Z, w)


def weight(t):
    i = min(31, int(t * 32))
    return mix(f"Cord.{i}", f"Cord.{i+1}", 32 * t - i)


tube(line, 0.013, weight, red, 96, 8)
for s in sides:
    tube(
        lambda t: line(t) + 0.009 * s * (sin(t * 37 * tau) * Y + cos(t * 37 * tau) * Z),
        0.005,
        weight,
        strap,
        199,
        4,
    )
for i in range(33):
    bead(line(i / 32), 0.014, group(f"Cord.{i}"), red)
mesh.finish("Architectural Excision")
counts = dict(Idle=116, Move=48, Attack=100, Hit=28, Victory=118, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 100, b / 100, c / 100, d / 100)

    step = float(name == "Move")
    measure = cue(1, 19, 23, 39)
    spread = cue(16, 36, 42, 59)
    cast = cue(21, 57, 57, 83)
    close = cue(44, 57, 61, 77)
    release = cue(58, 74, 78, 98)
    hit = beat("Hit", 0, 0.198, 0.308, 0.611)
    stagger = beat("Hit", 0.174, 0.504, 0.592, 0.914)
    weighing = beat("Victory", 0.063, 0.386, 0.716, 0.938)
    incline = beat("Victory", 0.294, 0.537, 0.601, 0.853)
    kneel = beat("Yield", 0.061, 0.753)
    sink = beat("Yield", 0.203, 0.894)
    follow = beat("Idle", 0.171, 0.389, 0.502, 0.851)
    b = sin(p)
    offset = V(
        (
            0.018 * b + 0.027 * step * cos(p) + 0.054 * measure - 0.084 * hit,
            0.021 * cos(p)
            + 0.066 * measure
            - 0.117 * close
            + 0.096 * hit
            - 0.032 * weighing,
            -0.021
            + 0.011 * b
            - 0.024 * step * cos(2 * p)
            - 0.037 * measure
            - 0.049 * close
            - 0.059 * hit
            + 0.014 * weighing
            - 0.054 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = (
            h
            + 0.114 * step * cos(phase) * Y
            + 0.071 * Z * step * max(0, sin(phase)) ** 2
        )
        top, bottom, slide = solve(a, k, h, a + offset, target, F + 0.53 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Train.{s}",
            Q(
                X,
                -0.019
                + 0.028 * sin(2 * p + s)
                + 0.111 * step * cos(phase)
                - 0.041 * measure
                - 0.079 * close
                + 0.052 * hit
                - 0.036 * weighing,
            )
            @ Q(
                Y,
                -s
                * (0.037 + 0.024 * b + 0.059 * step + 0.061 * spread + 0.121 * kneel),
            ),
        )
    lean = Q(
        Z,
        0.057 * b
        - 0.144 * step * cos(p)
        + 0.157 * measure
        - 0.127 * spread
        + 0.141 * close
        + 0.179 * hit
        - 0.189 * stagger
        + 0.126 * follow,
    ) @ Q(
        X,
        0.026 * cos(p)
        + 0.047 * step
        - 0.109 * measure
        + 0.181 * close
        - 0.157 * hit
        + 0.123 * stagger
        - 0.106 * weighing
        + 0.328 * kneel,
    )
    key("Chest", lean)
    key(
        "Head",
        Q(
            Z,
            0.111 * b
            - 0.389 * follow
            - 0.114 * measure
            + 0.168 * spread
            - 0.219 * hit
            + 0.071 * incline,
        )
        @ Q(
            X,
            0.091
            + 0.064 * cos(p)
            + 0.151 * measure
            + 0.117 * close
            - 0.151 * release
            - 0.168 * hit
            + 0.119 * stagger
            - 0.211 * weighing
            + 0.321 * incline
            + 0.389 * sink,
        ),
    )
    tips = {}
    for s, (a, k, h) in arms.items():
        start = chest + lean @ (a - chest)
        move = V(
            (
                s
                * (
                    0.011 * b
                    + 0.037 * step * cos(p)
                    + 0.163 * spread
                    - 0.116 * close
                    + 0.077 * hit
                    + 0.144 * weighing
                    - 0.124 * incline
                    - 0.119 * sink
                ),
                0.051
                + 0.079 * s * step * cos(p)
                + 0.113 * measure
                - 0.142 * spread
                - 0.219 * close
                + 0.041 * hit
                - 0.061 * weighing
                + 0.111 * kneel,
                0.036
                + 0.038 * sin(p + s)
                + 0.037 * step
                + 0.161 * measure
                + 0.061 * spread
                - 0.101 * close
                + 0.135 * hit
                - 0.082 * stagger
                + 0.242 * weighing
                + 0.096 * s * incline
                - 0.132 * kneel,
            )
        )
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        tips[s] = target
        top, bottom, slide = solve(
            a, k, h, start, target, s * X * 0.81 + 0.116 * Y - 0.271 * Z
        )
        key(f"Arm.{s}", lean.inverted() @ top, slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        grip = Q(
            X,
            0.046 * b
            - 0.141 * measure
            + 0.19 * close
            - 0.119 * weighing
            + 0.139 * hit
            + 0.211 * sink,
        )
        key(f"Hand.{s}", grip, target - h)
        key(
            f"Reverse.{s}",
            Q(
                Z,
                s
                * (
                    0.083 * b
                    + 0.174 * step * cos(p)
                    - 0.392 * spread
                    + 0.229 * close
                    - 0.272 * hit
                    - 0.231 * weighing
                ),
            )
            @ Q(
                Y,
                -s
                * (
                    0.116 * sin(p + s)
                    + 0.231 * measure
                    - 0.346 * close
                    + 0.176 * hit
                    + 0.269 * weighing
                    - 0.238 * sink
                ),
            ),
        )
        key(
            f"Cuff.{s}",
            Q(
                Y,
                s
                * (
                    0.117 * sin(2 * p + s)
                    - 0.219 * measure
                    - 0.379 * spread
                    + 0.297 * close
                    - 0.213 * hit
                    - 0.436 * weighing
                    + 0.378 * sink
                ),
            ),
        )
        sway = Q(
            X,
            0.037 * sin(p + s)
            - 0.131 * step * cos(p)
            + 0.264 * spread
            - 0.211 * close
            + 0.186 * hit
            - 0.094 * weighing
            - 0.177 * sink,
        ) @ Q(Y, s * 0.104 * sin(p))
        key(f"Fall.{s}", grip.inverted() @ sway)
        key(f"Lantern.{s}", lean.inverted() @ sway)
        key(f"Drop.{s}", bottom.inverted() @ sway)
    # Keep both ends seated in the curled fingers. A falling loop
    # lays a 24-sided circle on the floor exactly at the damage beat.
    points = []
    for j in range(33):
        u = j / 32
        rest = tips[-1].lerp(tips[1], u) + sin(pi * u) * (
            0.071 * F
            - (
                0.177
                + 0.027 * b
                - 0.117 * spread
                + 0.039 * measure
                + 0.039 * hit
                - 0.071 * weighing
            )
            * Z
        )
        angle = tau * (j - 4) / 24
        center = V((0, -2.047, 0.052)) - offset
        near = center + 0.742 * Y
        if j < 4:
            end = tips[-1].lerp(near, j / 4)
        elif j > 28:
            end = tips[1].lerp(near, (32 - j) / 4)
        else:
            end = center + 0.742 * (Y * cos(angle) - X * sin(angle))
        point = rest.lerp(end, cast) + 0.173 * sin(pi * u) * sin(pi * cast) * Z
        points.append(point)
    for j, point in enumerate(points):
        left, right = max(0, j - 1), min(32, j + 1)
        tangent = line(right / 32) - line(left / 32)
        twist = tangent.rotation_difference(points[right] - points[left])
        key(f"Cord.{j}", twist, point - line(j / 32))


bake(rig, tuple(counts.values()), pose)
