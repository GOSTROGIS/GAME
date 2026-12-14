"""Cyr Malvek • Mirror bailiff. Blender 4.3 -- model.glb."""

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
    "Cyr Malvek", bpy.data.armatures.new("The Black Signal")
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
rng = random.Random(79101)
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
    wrist = V((s * 0.493, -0.167, 1.063)) if s < 0 else V((0.543, -0.231, 1.119))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
pane = arms[1][-1] + V((0, -0.097, -0.029))
blade = arms[-1][-1] + V((0.006, -0.091, -0.041))
joint("Pane", pane, pane - 0.977 * Z, "Hand.1")
joint("Witness", pane - 0.364 * Z, pane - 0.459 * Z, "Pane")
joint("Fracture", blade, blade - 0.491 * Z, "Hand.-1")
joint("Flash", blade - 0.143 * Z, blade - 0.363 * Z, "Fracture")
joint("Train", root + 0.144 * Y, root + 0.413 * Y - 0.691 * Z, "Root")
joint("Vial", root - 0.177 * Y, root - 0.179 * Y - 0.286 * Z, "Hem")
for s in sides:
    p = head + V((0.024 * s, -0.107, 0))
    joint(f"Grille.{s}", p, p + 0.101 * Z, "Head")
    p = arms[s][0]
    joint(f"Wire.{s}", p, p + 0.161 * s * X, "Chest")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/black_signal/cyr_malvek.png"
if not source.exists():
    source = base / source.name
panel = mesh.front = paint("Court of glass", source)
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


jet = finish("Polished jet", (0.021, 0.012, 0.024), 0.761, 0.159)
black = finish("Ash wool", (0.021, 0.012, 0.019))
mail = finish("Funeral iron", (0.083, 0.031, 0.061), 0.639, 0.341)
edge = finish("Pale pewter", (0.314, 0.196, 0.17), 0.737, 0.274)
seam = finish("Unpicked seam", (0.211, 0.039, 0.068), 0.233, 0.487)
plum = finish("Damson", (0.136, 0.013, 0.043))
pink = finish("Rose wire", (0.714, 0.024, 0.311), 0.319, 0.217, 0.411)
violet = finish("Violet grille", (0.446, 0.013, 0.836), 0.137, 0.246, 1.479)
frost = finish("Cold glass", (0.041, 0.176, 0.213), 0.413, 0.267)
mist = finish("Last breath", (0.284, 0.624, 0.701), 0.219, 0.331, 0.349)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


# A teardrop of black jet. The three glowing strips follow its exact surface
# and the outer wires part at the judgement, leaving one vertical slit.
w = group("Head")


def mask(t, a):
    r = mesh.smooth(
        [0.003, 0.042, 0.063, 0.081, 0.094, 0.099, 0.091, 0.067, 0.003], 8 * t
    )
    return head + V(
        (r * sin(a), -0.017 - 0.029 * (1 - t) - 1.113 * r * cos(a), -0.141 + 0.269 * t)
    )


grid(34, 42, lambda t, v: (mask(t, tau * v), w, (v, t)), jet)
for s in sides:
    for i in range(4):
        tube(
            lambda t: mask(t, s * (0.897 + 0.213 * i)),
            0.0029,
            w,
            edge if i == 3 else mail,
            29,
            5,
        )
    for j in range(5):
        bead(mask(0.233 + j * 0.097, s * 1.349), 0.004, w, edge)
for s in [-1, 0, 1]:
    g = group(f"Grille.{s}") if s else w

    def slit(t):
        return mask(0.071 + 0.904 * t, s * 0.164) - 0.003 * Y

    tube(slit, lambda t: 0.005 * sin(t * pi) ** 0.231, g, jet, 36, 6)
    tube(
        lambda t: slit(t) - 0.003 * Y,
        lambda t: 0.003 * sin(t * pi) ** 0.231,
        g,
        violet,
        36,
        6,
    )
w = group("Chest")
for i in range(9):
    r = 0.091 - 0.003 * i
    c = V((0, 0, 1.746 + i * 0.013))
    ring(c, r * X, (r + 0.016) * Y, 0.012, w, mail if i % 3 else edge)
for s in sides:
    c = V((0.113 * s, 0.033, 1.741))
    arc(
        [c, c + 0.084 * Z, c + 0.04 * Y + 0.161 * Z],
        lambda t: 0.046 * (1 - t),
        w,
        mail,
        13,
    )
    arc(
        [c - 0.029 * Y, c - 0.031 * Y + 0.084 * Z, c + 0.04 * Y + 0.161 * Z],
        0.004,
        w,
        edge,
    )


# Nested cuirass, clasp tongues, keyed seams. The front cloth is split
# inside the greaves, with its own moving chain weight and vial.
def cuirass(t, a):
    r = mesh.smooth([0.186, 0.149, 0.134, 0.163, 0.221, 0.254, 0.234, 0.114], 7 * t)
    d = mesh.smooth([0.131, 0.108, 0.106, 0.114, 0.149, 0.131, 0.116, 0.081], 7 * t)
    return V((r * sin(a), -d * cos(a), 1.021 + 0.736 * t))


def torso(t):
    return mix("Root", "Chest", ease((t - 0.117) / 0.314))


grid(
    35,
    36,
    lambda t, v: (
        cuirass(t, tau * v),
        torso(t),
        uv(546 + 36 * sin(v * tau), 591 - 431 * t),
    ),
    panel,
)
for j in range(7):
    t = 0.143 + 0.111 * j
    w = torso(t)

    def plate(u, v):
        a = v * tau
        return cuirass(t + 0.124 * u - 0.083 * abs(sin(a)), a) + (
            0.013 + 0.019 * (1 - u)
        ) * V((sin(a), -cos(a), 0))

    grid(6, 41, lambda u, v: (plate(u, v), w, (u, v)), mail)
    tube(lambda v: plate(0.011, v), 0.006, w, edge, 41, 5)
    p = plate(0.037, 0)
    oval(p, 0.031 * X, 0.023 * Y, 0.027 * Z, jet, w)
    ring(p - 0.019 * Y, 0.021 * X, 0.021 * Z, 0.004, w, edge)
    bead(p - 0.026 * Y, 0.008, w, pink)
    for s in sides:
        for i in range(3):
            bead(plate(0.133, s * (0.069 + 0.071 * i)), 0.008, w, edge)
w = group("Train")


def cloak(t, v):
    a = (v - 0.5) * 3.971
    r = 0.186 + 0.257 * t + 0.031 * sin(16 * a + 5 * t)
    return V(
        (
            r * sin(a),
            (0.223 + 0.391 * t) * cos(a) + 0.036 * sin(11 * a) + 0.041,
            1.126
            - 0.926 * t
            + 0.063 * t * sin(7 * a)
            + 0.109 * t * (v * 2 - 1) ** 4
            + 0.019 * t**7 * sin(29 * a),
        )
    )


grid(
    33,
    71,
    lambda t, v: (cloak(t, v), w, uv(471 + 53 * sin(8 * v), 528 + 777 * t)),
    panel,
)
for j in range(15):
    tube(lambda t: cloak(t, j / 14), 0.004, w, plum if j % 2 else black, 25, 4)
tube(lambda v: cloak(0.996, v), 0.007, w, seam, 76, 5)
w = group("Hem")
for s in sides:

    def train(t, v):
        return V(
            (
                s * (0.006 + 0.161 * v + 0.029 * v * t + 0.021 * t * t),
                -0.136 - 0.077 * t - 0.03 * sin(11 * v + t) + 0.067 * v * v,
                1.097 - 0.883 * t + 0.319 * t * v * v + 0.083 * t * t * cos(8 * v),
            )
        )

    grid(
        31,
        27,
        lambda t, v: (train(t, v), w, uv(534 + s * v * 39, 579 + t * 764)),
        panel,
    )
    for v in [0.011, 0.899, 0.991]:
        tube(lambda t: train(t, v), 0.005, w, seam, 19, 5)
    for i in range(6):
        p = train(0.089 + 0.129 * i, 0.769)
        ring(p - 0.013 * Y, 0.014 * X, 0.027 * Z, 0.004, w, edge)
w = group("Vial")
q = root - 0.177 * Y
for j in range(12):
    ring(
        q - 0.021 * j * Z,
        0.011 * (X if j % 2 else Y),
        0.015 * Z,
        0.0035,
        w,
        edge,
        12,
        5,
    )
p = q - 0.287 * Z
oval(p, 0.029 * X, 0.029 * Y, 0.053 * Z, pink, w)
for i in range(5):
    ring(
        p,
        0.039 * (cos(i * pi / 5) * X + sin(i * pi / 5) * Y),
        0.076 * Z,
        0.004,
        w,
        edge,
        17,
        5,
    )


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
    plate_limb(a, k, 0.109, group(f"Thigh.{s}"), True)
    plate_limb(k, h, 0.091, group(f"Shin.{s}"), True)
    w = group(f"Foot.{s}")
    oval(h - 0.067 * Z - 0.047 * Y, 0.091 * X, 0.191 * Y, 0.044 * Z, jet, w, 24, 12)
    oval(h - 0.021 * Y - 0.039 * Z, 0.083 * X, 0.169 * Y, 0.067 * Z, mail, w, 24, 12)
    for i in range(4):
        p = h - 0.049 * i * Y - 0.017 * Z
        arc(
            [p - 0.079 * X - 0.043 * Z, p + 0.031 * Z, p + 0.079 * X - 0.043 * Z],
            0.009,
            w,
            edge,
        )
    a, k, h = arms[s]
    plate_limb(a, k, 0.067, group(f"Arm.{s}"), bare=True)
    plate_limb(k, h, 0.084, group(f"Forearm.{s}"))
    w = group(f"Arm.{s}")
    for i in range(3):
        p = a - 0.059 * i * Z + s * 0.019 * i * X
        r = 0.151 - 0.021 * i
        oval(p, r * X, r * Y, 0.081 * Z, mail, w, 21, 12)
        ring(p, r * X, r * Y, 0.009, w, edge)
        for j in range(6):
            d = V((sin(j * 1.047), cos(j * 1.047), 0.366))
            arc(
                [p + d * r * 0.871, p + d * (r + 0.076 - 0.017 * i)],
                lambda t: 0.021 * (1 - t),
                w,
                edge,
                7,
            )
    for i in range(4):
        c = k.lerp(h, 0.173 + 0.239 * i)
        ring(c, 0.083 * X, 0.083 * Y, 0.009, group(f"Forearm.{s}"), edge)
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
    c = pane if s > 0 else blade
    arc([h, c], 0.039, w, mail)
    for j in range(4):
        q = c + X * (j - 1.5) * 0.024
        arc(
            [
                q + 0.039 * Y + 0.021 * Z,
                q + 0.034 * Z,
                q - 0.039 * Y + 0.016 * Z,
                q - 0.046 * Y - 0.021 * Z,
                q - 0.023 * Y - 0.046 * Z,
            ],
            0.011,
            w,
            jet,
            19,
            7,
        )
        bead(q - 0.031 * Y + 0.021 * Z, 0.014, w, edge)
        bead(q - 0.046 * Y - 0.016 * Z, 0.011, w, mail)
    arc(
        [
            h - 0.039 * s * X,
            c - 0.061 * s * X - 0.011 * Z,
            c - 0.021 * s * X - 0.054 * Z,
        ],
        0.014,
        w,
        edge,
    )

# Fit the salt pane to the six corners of the painted reflection. Depth
# of the trapped face and hand pulls forward on the final summons.
w = group("Pane")


def pane_pos(t, v, reverse=False):
    d = (v * 2 - 1) * mesh.smooth(
        [0.031, 0.167, 0.201, 0.204, 0.169, 0.101, 0.023], 6 * t
    )
    n = 1 if reverse else -1
    brow = 0.021 * exp(-(((t - 0.284) / 0.119) ** 2) - ((d - 0.033) / 0.074) ** 2)
    palm = 0.013 * exp(-(((t - 0.417) / 0.091) ** 2) - ((d + 0.103) / 0.049) ** 2)
    return pane + V((d, n * (0.026 + brow + palm), -1.024 * t))


def scene(t, v):
    # Map from the 1024 x 1536 source painting.
    x = mesh.smooth([876, 851, 844, 824, 814, 802, 813], t * 6)
    r = mesh.smooth([11, 99, 119, 119, 89, 53, 9], t * 6)
    return uv(x + (v * 2 - 1) * r, 176 + 702 * t)


grid(37, 23, lambda t, v: (pane_pos(t, v), w, scene(t, v)), panel)
grid(26, 13, lambda t, v: (pane_pos(t, v, True), w, (t, v)), jet, True)
for s in sides:
    v = (s + 1) / 2
    grid(
        33,
        1,
        lambda t, b: (pane_pos(t, v).lerp(pane_pos(t, v, True), b), w, (t, b)),
        mail,
        s > 0,
    )
    for flip in (False, True):
        tube(lambda t: pane_pos(t, v, flip), 0.014, w, edge, 47, 7)
    for t in [0.161, 0.271, 0.536, 0.671, 0.861]:
        q = pane_pos(t, v)
        bead(q, 0.019, w, mail)
        arc(
            [q, q + 0.049 * s * X + 0.029 * Z, q + 0.061 * s * X + 0.084 * Z],
            lambda u: 0.013 * (1 - u),
            w,
            edge,
            8,
        )
    p = pane_pos(0.737, v, True)
    arc([pane_pos(0.217, 0.5, True), p, pane_pos(0.931, 0.5, True)], 0.006, w, frost)
arc([pane_pos(1, 0), pane_pos(1, 1)], 0.019, w, edge)
for t in [0.347, 0.586]:
    ring(pane_pos(t, 0.5, True) + 0.003 * Y, 0.067 * X, 0.093 * Z, 0.006, w, edge)
w = group("Witness")
p = pane_pos(0.389, 0.164) - 0.004 * Y
for j in range(5):
    q = p + (j - 2) * 0.016 * X
    arc(
        [
            p - 0.061 * Z,
            q,
            q + (j - 2) * 0.013 * X + (0.047 - 0.011 * abs(j - 2)) * Z - 0.026 * Y,
        ],
        lambda t: 0.007 - 0.004 * t,
        w,
        mist,
        9,
        5,
    )
for j in range(7):
    q = pane_pos(0.316 + j * 0.017, 0.569)
    arc(
        [q, q - 0.019 * Y + 0.031 * X, q + 0.061 * X - 0.163 * Z],
        lambda t: 0.003 * (1 - t),
        w,
        frost,
    )
w = group("Fracture")
arc([blade + 0.087 * Z, blade - 0.159 * Z], 0.027, w, jet)
for i in range(4):
    ring(blade - (0.071 + 0.022 * i) * Z, 0.041 * X, 0.041 * Y, 0.006, w, edge)
for s in sides:

    def shard(t, v):
        a = (v * 2 - 1) * (0.061 + 0.049 * t)
        return blade + V((a, -s * 0.016, -0.146 - 0.527 * t - 0.19 * a))

    grid(
        13,
        7,
        lambda t, v: (shard(t, v), w, uv(216 + 63 * t + (v - 0.5) * 61, 859 + 359 * t)),
        panel,
        s < 0,
    )
    tube(lambda t: shard(t, (s + 1) / 2), 0.006, w, pink, 19)
    for j in range(8):
        q = shard(0.041 + 0.124 * j, (s + 1) / 2)
        arc(
            [q, q + s * 0.029 * X + 0.021 * Z, q + s * 0.049 * X + 0.061 * Z],
            lambda t: 0.011 * (1 - t),
            w,
            pink,
            5,
        )
w = group("Flash")
for i in range(7):
    q = blade + V((rand(-0.047, 0.047), -0.018, -0.187 - i * 0.067))
    arc([q, q + 0.024 * X - 0.021 * Z, q - 0.017 * X - 0.063 * Z], 0.003, w, violet, 7)

mesh.finish("Fault witness")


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
        - 0.441 * cast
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
            0.163
            + 0.087 * breath
            + 0.381 * gather
            - 0.513 * cast
            - 0.361 * hit
            + 0.377 * examine
            - 0.491 * exchange,
        )
        @ Q(
            X,
            -0.083
            + 0.044 * sin(2 * p)
            + 0.119 * gather
            + 0.119 * cast
            + 0.071 * settle
            - 0.214 * hit
            + 0.079 * return_to_stance
            + 0.251 * examine
            + 0.419 * bow,
        ),
    )
    key(
        "Train",
        Q(
            X,
            0.051 * breath
            + 0.219 * step
            + 0.281 * gather
            + 0.417 * cast
            + 0.264 * hit
            + 0.173 * examine
            + 0.341 * bow,
        ),
        Z * (0.044 * step + 0.012 * hit + 0.019 * kneel + 0.015 * cast),
    )
    key(
        "Vial",
        Q(
            Y,
            0.113 * breath
            + 0.216 * step * cos(p)
            + 0.191 * focus
            - 0.281 * cast
            + 0.416 * hit
            - 0.349 * exchange
            + 0.237 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Wire.{s}",
            Q(
                Y,
                s
                * (
                    0.069 * sin(p + s)
                    + 0.139 * step
                    - 0.137 * gather
                    + 0.187 * cast
                    + 0.219 * hit
                    - 0.219 * examine
                    + 0.211 * bow
                ),
            ),
        )
        key(
            f"Grille.{s}",
            Q(
                Z,
                0.034 * cos(p + s)
                + 0.063 * step
                + 0.116 * focus
                - 0.069 * cast
                + 0.107 * hit
                - 0.119 * exchange
                + 0.057 * kneel,
            ),
            s
            * X
            * (
                0.002 * sin(p)
                + 0.004 * step
                + 0.009 * gather
                + 0.023 * gleam
                + 0.006 * hit
                + 0.011 * exchange
                - 0.003 * bow
            ),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            target = V(
                (
                    0.549
                    + 0.019 * breath
                    - 0.119 * focus
                    + 0.046 * cast
                    + 0.076 * hit
                    - 0.163 * examine,
                    0.061 * step * cos(p)
                    - 0.257
                    - 0.174 * gather
                    - 0.249 * focus
                    + 0.089 * hit
                    - 0.244 * examine,
                    1.851
                    + 0.021 * breath
                    - 0.048 * step
                    + 0.033 * focus
                    - 0.116 * cast
                    - 0.161 * hit
                    + 0.104 * examine
                    - 0.296 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.111 * breath
                    + 0.093 * step
                    - 0.481 * focus
                    + 0.319 * cast
                    - 0.241 * hit
                    - 0.673 * examine
                    + 0.117 * bow,
                )
                @ Q(
                    X,
                    0.039 * sin(p)
                    - 0.163 * step
                    - 0.119 * gather
                    - 0.211 * cast
                    + 0.174 * hit
                    - 0.331 * examine
                    - 0.291 * bow,
                )
                @ Q(
                    Y,
                    0.077
                    + 0.054 * cos(p)
                    - 0.157 * gather
                    + 0.193 * cast
                    - 0.219 * hit
                    + 0.241 * exchange
                    - 0.317 * bow,
                )
            )
        else:
            target = V(
                (
                    -0.486
                    + 0.026 * breath
                    + 0.037 * step
                    - 0.137 * gather
                    + 0.227 * cast
                    - 0.071 * hit
                    + 0.256 * examine,
                    -0.176
                    + 0.106 * step * cos(p)
                    - 0.316 * focus
                    - 0.761 * cast
                    - 0.231 * settle
                    + 0.096 * hit
                    - 0.247 * examine,
                    1.137
                    + 0.023 * sin(p)
                    + 0.176 * gather
                    + 0.319 * focus
                    + 0.194 * cast
                    + 0.296 * hit
                    + 0.131 * examine
                    - 0.139 * bow,
                )
            )
            rotation = (
                Q(Z, -0.017 + 0.147 * focus - 0.139 * hit + 0.319 * examine)
                @ Q(
                    X,
                    -0.391
                    + 0.091 * breath
                    + 0.127 * step * cos(p)
                    - 0.247 * gather
                    - 0.719 * focus
                    - 1.193 * cast
                    - 0.366 * hit
                    - 0.391 * examine
                    - 0.217 * bow,
                )
                @ Q(
                    Y,
                    -0.219
                    + 0.117 * breath
                    + 0.247 * gather
                    - 0.116 * cast
                    + 0.431 * hit
                    - 0.441 * examine
                    + 0.259 * bow,
                )
            )
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.009
        )
        top, low, slide = solve(
            a, k, h, start, target, s * 0.716 * X + 0.347 * Y - 0.671 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)
    key(
        "Pane",
        Q(
            X,
            0.076 * sin(p)
            + 0.119 * step
            + 0.097 * focus
            - 0.127 * cast
            + 0.186 * hit
            - 0.121 * exchange
            - 0.133 * bow,
        ),
    )
    key(
        "Witness",
        Q(
            Z,
            0.044 * cos(p)
            + 0.073 * step
            - 0.171 * focus
            + 0.149 * cast
            - 0.117 * hit
            + 0.174 * examine
            + 0.113 * kneel,
        ),
        F * (0.006 * sin(p) + 0.031 * gleam + 0.011 * hit + 0.029 * exchange),
    )
    key(
        "Fracture",
        Q(
            Y,
            0.027 * sin(p)
            - 0.061 * step
            + 0.117 * focus
            - 0.069 * cast
            + 0.096 * hit
            + 0.136 * exchange
            + 0.087 * bow,
        ),
    )
    key(
        "Flash",
        Q(
            Z,
            0.067 * cos(p)
            + 0.093 * step
            + 0.157 * gleam
            - 0.113 * hit
            + 0.114 * examine
            + 0.086 * bow,
        ),
        Z * (-0.011 * sin(p) - 0.187 * cast - 0.041 * hit - 0.071 * exchange),
    )


bake(rig, (116, 48, 94, 26, 112, 76), pose)
