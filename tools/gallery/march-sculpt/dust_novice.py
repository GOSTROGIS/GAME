"""Dust Novice • Hush Order. Blender 4.3 -- model.glb."""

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
    "Dust Novice", bpy.data.armatures.new("Silent Completion")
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
rng = random.Random(77717)
rand = rng.uniform
root = V((0, 0.021, 1.126))
chest = V((0, 0, 1.603))
head = V((0, -0.074, 2.138))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.249 * Z, "Chest")
arms = {}
legs = {}
gaps = {}


def halo(label, s, p, parent):
    n = f"{label}.{s}"
    gaps[n] = (p, parent)
    joint(n, p, p + 0.057 * Z, parent)


for s in sides:
    a = V((s * 0.193, -0.014 + s * 0.083, 2.019))
    k = V((s * 0.466, 0.168 + s * 0.117, 1.568))
    h = V((s * 0.364, -0.127 + s * 0.119, 1.211))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.141 * Z, "Root")
    joint(f"Sleeve.{s}", h, h - 0.611 * Z, "Root")
    for j in range(4):
        p = (
            h
            + (0.171 - 0.021 * j) * Z
            + (j - 1.5) * 0.037 * Y
            - (0.016 + 0.007 * j) * s * X
        )
        joint(f"Finger.{s}.{j}", p, p - 0.072 * s * X, f"Hand.{s}")
    halo("Collar", s, a, "Chest")
    halo("Elbow", s, k, f"Forearm.{s}")
    halo("Cuff", s, h, f"Hand.{s}")
    a = V((s * 0.466, -0.081 + s * 0.097, 0.937))
    k = V((s * 0.414, 0.141 - s * 0.099, 0.567))
    h = V((s * 0.297, 0.038 - s * 0.137, 0.231))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h - 0.109 * Z, f"Shin.{s}")
    halo("Belt", s, a, f"Thigh.{s}")
    halo("Knee", s, k, f"Shin.{s}")
    halo("Heel", s, h, f"Foot.{s}")
joint("Print", root, root + 0.114 * F, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Prayer shroud",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/hush-order/dust-novice-v1.png",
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


thread = finish("Abbey twine", (0.188, 0.103, 0.046), 0.046, 0.826)
strand = finish("Reed", (0.396, 0.279, 0.161), 0.052, 0.739)
ash = finish("Tablet clay", (0.393, 0.339, 0.289), 0.186, 0.477)
dust = finish("Prayer dust", (0.622, 0.551, 0.416), 0.201, 0.476)
bone = finish("Footprint", (0.737, 0.633, 0.445), 0.162, 0.469)
gold = finish("Salted brass", (0.248, 0.164, 0.084), 0.747, 0.386)
cloth = finish("Haircloth", (0.216, 0.184, 0.137), 0.079, 0.617)
blank = finish("Erasure", (0.006, 0.004, 0.003), 0.056, 0.808)
light = finish("Silent letter", (0.993, 0.599, 0.224), 0.173, 0.351, 1.17)
light.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.482,
    0.187,
    0.041,
    1,
)
H = group("Head")
R = group("Root")


def uv(x, y):
    return (x / 467, 1 - y / 700)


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


def twist(knots, r, a, b, turns, n=44):
    # An actual three-ply rope. Use a transported local frame along
    # the spline so that a tightly turned cord cannot invert a strand.
    fn = lambda t: path(knots, t)
    basis = []
    for i in range(n + 1):
        t = i / n
        axis = (fn(min(1, t + 0.002)) - fn(max(0, t - 0.002))).normalized()
        if i == 0:
            u = axis.orthogonal().normalized()
        v = axis.cross(u).normalized()
        u = v.cross(axis)
        basis.append((u, v))

    def w(t):
        return mix(a, b, ease(t)) if a != b else group(a)

    tube(fn, r * 0.714, w, thread, n, 7)
    for j in range(3):

        def cable(t):
            u, v = basis[round(t * n)]
            a = tau * (turns * t + j / 3)
            return fn(t) + r * 0.632 * (u * sin(a) + v * cos(a))

        tube(cable, r * 0.458, w, strand if j == 0 else thread, n, 6)
        for k in range(2):

            def fibre(t):
                a = tau * (turns * t + j / 3 + 0.038 - 0.076 * k)
                u, v = basis[round(t * n)]
                return fn(t) + r * (1.02 + 0.034 * cos(87 * t)) * (
                    u * sin(a) + v * cos(a)
                )

            tube(fibre, r * 0.063, w, gold if k else cloth, n, 4)


# A deep hood surrounding an absence. The inner and outer folds meet
# around a double braid without covering the void below the chin.
def hood(t, v):
    a = pi * (v - 0.5)
    d = 0.179 - 0.088 * t + 0.009 * cos(11 * a - 6 * t)
    return head + V(
        (
            d * sin(a),
            -0.148 + 0.338 * t + 0.024 * sin(7 * a) * t,
            0.225 * cos(a) - 0.144 * t - 0.047 * sin(a) ** 2,
        )
    )


grid(
    25,
    53,
    lambda t, v: (hood(t, v), H, uv(196 + 9 * sin(v * 6 * tau), 139 + 36 * t)),
    cloth,
)
oval(head + 0.124 * Y - 0.009 * Z, 0.121 * X, 0.067 * Y, 0.176 * Z, cloth, H)
oval(head + 0.077 * Y - 0.009 * Z, 0.102 * X, 0.021 * Y, 0.139 * Z, blank, H)
for i in range(5):
    tube(lambda v: hood(0.202 * i, v), 0.009, H, gold if i == 1 else ash, 39, 6)
for j in range(13):
    tube(lambda t: hood(t, j / 12), 0.006, H, cloth, 21, 4)
twist([hood(0, i / 12) for i in range(13)], 0.024, "Head", "Head", 5.9, 76)
for s, (a, k, h) in arms.items():
    edge = hood(0, 0 if s < 0 else 1)
    twist([edge, edge - 0.057 * Z, a + 0.068 * Z], 0.027, "Head", "Chest", 1.8, 21)
    twist(
        [
            a - 0.064 * Z,
            a + 0.142 * s * X - 0.148 * Z,
            k + 0.062 * s * X + 0.117 * Z,
            k + 0.059 * Z,
        ],
        0.032,
        f"Arm.{s}",
        f"Arm.{s}",
        4.287,
        53,
    )
    twist(
        [
            k - 0.058 * Z,
            k + 0.037 * s * X - 0.106 * Z,
            h + 0.018 * s * X + 0.115 * Z,
            h + 0.052 * Z,
        ],
        0.031,
        f"Forearm.{s}",
        f"Forearm.{s}",
        3.19,
        46,
    )
    hip, knee, heel = legs[s]
    twist(
        [h - 0.049 * Z, h + 0.066 * s * X - 0.092 * Z, hip + 0.056 * Z],
        0.033,
        f"Hand.{s}",
        f"Thigh.{s}",
        1.9,
        28,
    )
    twist(
        [hip - 0.056 * Z, hip + 0.041 * s * X - 0.149 * Z, knee + 0.061 * Z],
        0.037,
        f"Thigh.{s}",
        f"Thigh.{s}",
        3.36,
        41,
    )
    twist(
        [knee - 0.059 * Z, knee - 0.042 * s * X - 0.133 * Z, heel + 0.064 * Z],
        0.032,
        f"Shin.{s}",
        f"Shin.{s}",
        2.66,
        39,
    )
twist(
    [
        legs[-1][-1] + 0.051 * X,
        V((-0.196, 0.134, 0.104)),
        V((0, 0.204, 0.069)),
        V((0.204, 0.128, 0.11)),
        legs[1][-1] - 0.059 * X,
    ],
    0.031,
    "Foot.-1",
    "Foot.1",
    4.467,
    63,
)
for j in range(5):
    t = j / 5
    tube(
        lambda u: head
        + V(
            (
                0.116 * cos(pi * u),
                0.124 + 0.065 * sin(pi * u),
                0.071 - 0.037 * j + 0.042 * cos(tau * u),
            )
        ),
        0.008,
        H,
        ash if j % 2 else gold,
        22,
    )
for s in sides:
    p = head + 0.119 * s * X + 0.109 * Y
    arc([p + 0.116 * Z, p + 0.067 * Y, p - 0.11 * Z], 0.008, H, dust)

# At each break the strands stop short, held in register by twin
# rings of compressed dust and a cloud of uncompressed specks.
for n, (pivot, parent) in gaps.items():
    s = int(n.split(".")[-1])
    w = group(n)
    x = 0.068 * X + 0.012 * s * Y
    z = 0.069 * Z + 0.016 * Y
    if n.startswith("Cuff"):
        x = 0.089 * X
        z = 0.074 * Y + 0.017 * Z
    ring(pivot, x, z, 0.022, w, ash, 27, 7)
    ring(pivot + 0.008 * F, x, z, 0.016, w, dust, 23, 6)
    for t in [-1, 1]:
        ring(pivot, (1 + 0.256 * t) * x, (1 + 0.256 * t) * z, 0.005, w, gold, 23, 5)
    for j in range(32):
        a = tau * j / 32
        p = pivot + sin(a) * x + cos(a) * z
        bead(p + 0.019 * F, rand(0.002, 0.006), w, bone)
        if j % 2:
            q = 1.44 * (p - pivot)
            bead(pivot + q + rand(-0.038, 0.038) * Y, 0.003, w, dust)
for s, (a, k, h) in arms.items():
    # Frayed tablet cloth at each shoulder. Cloth on each wrist
    # carries the stolen impressions of three pilgrims.
    w = group(f"Arm.{s}")
    p = a + 0.115 * s * X - 0.131 * Z
    for i in range(6):

        def band(t):
            angle = tau * t
            return (
                p
                + (s * (0.054 * cos(angle) + 0.016 * i - 0.026)) * X
                + 0.061 * sin(angle) * Y
                + (0.045 * cos(angle) - 0.018 * i + 0.056) * Z
            )

        tube(band, 0.016, w, ash if i % 2 else cloth, 21, 6)
        if i % 2:
            tube(lambda t: band(t) + 0.015 * F, 0.003, w, gold, 21, 4)
        c = band(0.761)
        arc(
            [
                c,
                c + 0.061 * F - 0.048 * Z,
                c + 0.029 * F - (0.11 + 0.038 * cos(i * 3)) * Z,
            ],
            lambda t: 0.014 * (1 - 0.984 * t),
            w,
            cloth,
        )
    w = group(f"Sleeve.{s}")

    def clothface(t, u):
        drop = t * (0.646 + 0.071 * sin(18 * u) + 0.032 * cos(29 * u))
        return (
            h
            + 0.169 * s * (u - 0.5) * X
            - 0.053 * X * s
            + 0.022 * Y
            + 0.103 * Y * t
            - (0.031 + drop) * Z
            + 0.008 * F * cos(32 * u)
        )

    grid(
        21,
        43,
        lambda t, v: (
            clothface(1 - t, v),
            w,
            uv(142 + 11 * (2 * v - 1), 389 + 112 * (1 - t)),
        ),
        panel,
        s < 0,
    )
    for j in range(6):
        tube(
            lambda t: clothface(t, j / 5), 0.003, w, gold if j in [0, 5] else ash, 23, 5
        )
    for j in range(16):
        p = clothface(1, j / 15)
        arc([p, p + 0.012 * F - 0.052 * Z], 0.0017, w, dust)


def printmark(c, m, w, size, q=Q()):
    x = size * (q @ X)
    y = size * (q @ Y)
    z = size * (q @ Z)
    oval(c - 0.169 * z, 0.197 * x, 0.086 * y, 0.356 * z, m, w, 13, 7)
    oval(c + 0.157 * z, 0.281 * x, 0.113 * y, 0.224 * z, m, w, 13, 7)
    for i in range(5):
        p = c + 0.128 * (i - 2) * x + (0.402 - 0.026 * abs(i - 1)) * z
        oval(p, (0.079 - 0.009 * i) * x, 0.057 * y, (0.116 - 0.013 * i) * z, m, w, 7, 5)


for s, (a, k, h) in arms.items():
    w = group(f"Sleeve.{s}")
    for j in range(3):
        c = h - 0.061 * s * X + (0.079 + 0.015 * j) * Y - (0.239 + 0.091 * j) * Z
        q = Q(Y, 0.276 * s - 0.112 * j)
        printmark(c + 0.023 * F, cloth, w, 0.093, q)
        printmark(c + 0.029 * F, bone, w, 0.082, q)

for s, (a, k, h) in legs.items():
    w = group(f"Foot.{s}")
    c = h - 0.164 * Z + 0.036 * s * X
    tube(lambda t: h.lerp(c, t), lambda t: 0.041 + 0.027 * t, w, ash, 12, 11)
    oval(c, 0.066 * X, 0.091 * Y, 0.0667 * Z, ash, w, 17, 10)
    q = Q(Z, 0.402 * s)
    x = q @ X * s
    y = q @ F
    oval(c + 0.089 * y - 0.009 * Z, 0.073 * x, 0.127 * y, 0.057 * Z, ash, w, 19, 10)
    for j in range(5):
        p = c + (0.031 * j - 0.061) * x + 0.158 * y - 0.023 * Z
        end = p + (0.084 - 0.008 * j) * y - 0.019 * Z
        arc(
            [p - 0.056 * y, p + 0.038 * y + 0.021 * Z, end],
            lambda t: 0.021 - 0.002 * j,
            w,
            ash,
            12,
            7,
        )
        oval(end, 0.021 * x, 0.024 * y, 0.022 * Z, ash, w, 9, 6)
        oval(end + 0.021 * Z, 0.014 * x, 0.013 * y, 0.003 * Z, dust, w, 7, 4)
        arc([h - 0.061 * Z, p - 0.122 * y + 0.061 * Z, p + 0.027 * Z], 0.004, w, dust)
    ring(h - 0.068 * Z, 0.056 * X, 0.055 * Y, 0.008, w, gold)

for s, (a, k, h) in arms.items():
    w = group(f"Hand.{s}")
    oval(h + 0.091 * Z, 0.052 * X, 0.083 * Y, 0.109 * Z, ash, w, 22, 13)
    oval(h, 0.041 * X, 0.053 * Y, 0.072 * Z, ash, w, 12, 9)
    for j in range(4):
        p = (
            h
            + (0.171 - 0.021 * j) * Z
            + (j - 1.5) * 0.037 * Y
            - (0.016 + 0.007 * j) * s * X
        )
        mid = p + (0.108 - 0.025 * j) * Z - 0.063 * s * X + 0.019 * (j - 1) * Y
        end = (
            p
            + (0.106 - 0.03 * j) * Z
            - (0.159 - 0.006 * j) * s * X
            + 0.021 * (j - 1) * Y
        )
        arc(
            [h + 0.035 * Z + 0.033 * s * X, p + 0.038 * s * X - 0.054 * Z, p],
            0.008,
            w,
            dust,
        )
        f = group(f"Finger.{s}.{j}")
        arc(
            [p - 0.029 * Z, p + 0.032 * Z, mid, end + 0.016 * Z + 0.033 * s * X, end],
            lambda t: 0.019 - 0.007 * t,
            f,
            ash,
            19,
            9,
        )
        for z in [p, mid]:
            oval(z, 0.019 * X, 0.019 * Y, 0.019 * Z, ash, f, 10, 6)
        oval(end, 0.013 * X, 0.014 * Y, 0.014 * Z, ash, f, 8, 5)
        oval(end + 0.011 * Z + 0.007 * s * X, 0.014 * X, 0.011 * Y, 0.004 * Z, dust, f)
    arc(
        [
            h + 0.046 * Z + 0.044 * F,
            h + 0.081 * Z + 0.104 * F - 0.046 * s * X,
            h + 0.123 * Z + 0.117 * F - 0.123 * s * X,
        ],
        lambda t: 0.026 - 0.009 * t,
        w,
        ash,
        14,
        9,
    )
    thumb = h + 0.123 * Z + 0.117 * F - 0.123 * s * X
    oval(thumb, 0.017 * X, 0.017 * Y, 0.018 * Z, ash, w, 12, 8)
    oval(thumb + 0.014 * F, 0.013 * X, 0.003 * Y, 0.012 * Z, dust, w, 11, 6)
    arc(
        [
            thumb + 0.011 * s * X + 0.014 * F,
            thumb + 0.027 * s * X + 0.016 * F - 0.019 * Z,
        ],
        0.0017,
        w,
        cloth,
    )
    for j in range(3):
        p = h + (0.061 + 0.023 * j) * Z
        arc(
            [
                p + 0.039 * F - 0.033 * s * X,
                p + 0.078 * F + 0.021 * Z,
                p + 0.012 * Z + 0.04 * s * X,
            ],
            0.0017,
            w,
            cloth,
            13,
            6,
        )

# A stolen impression is lifted clear of the pilgrim's tablet.
w = group("Print")
printmark(root, light, w, 0.156)
for j in range(17):
    a = j * tau / 17
    bead(root + 0.079 * sin(a) * X + 0.109 * cos(a) * Z, 0.005, w, dust)
mesh.finish("Silent Completion")
counts = dict(Idle=116, Move=48, Attack=100, Hit=28, Victory=118, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 100, b / 100, c / 100, d / 100)

    step = float(name == "Move")
    read = cue(0, 22, 28, 47)
    tighten = cue(14, 32, 55, 79)
    reach = cue(26, 45, 51, 74)
    thrust = cue(36, 56, 56, 81)
    release = cue(55, 68, 76, 96)
    hit = beat("Hit", 0, 0.211, 0.279, 0.714)
    stagger = beat("Hit", 0.143, 0.518, 0.604, 0.929)
    prayer = beat("Victory", 0.084, 0.372, 0.731, 0.973)
    lower = beat("Victory", 0.381, 0.551, 0.633, 0.874)
    sink = beat("Yield", 0.063, 0.711)
    bow = beat("Yield", 0.252, 0.93)
    watch = beat("Idle", 0.177, 0.369, 0.533, 0.857)
    b = sin(p)
    shift = V(
        (
            0.041 * b
            + 0.071 * step * cos(p)
            - 0.053 * read
            + 0.072 * thrust
            + 0.084 * hit,
            0.017 * cos(p)
            + 0.077 * read
            - 0.136 * thrust
            + 0.134 * hit
            + 0.046 * prayer
            + 0.07 * sink,
            -0.021
            + 0.019 * b
            - 0.028 * step * cos(2 * p)
            - 0.059 * read
            - 0.073 * thrust
            - 0.074 * hit
            + 0.031 * prayer
            - 0.119 * sink,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        tip = (
            h
            + 0.149 * F * step * cos(phase)
            + 0.12 * Z * step * max(0, sin(phase)) ** 2
        )
        top, bottom, slide = solve(a, k, h, a + shift, tip, Y + 0.109 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    lean = Q(
        Z,
        0.071 * b
        + 0.189 * step * cos(p)
        + 0.136 * read
        - 0.251 * thrust
        + 0.231 * hit
        - 0.112 * stagger
        + 0.147 * watch,
    ) @ Q(
        X,
        0.04 * cos(p)
        + 0.103 * step
        + 0.141 * read
        + 0.119 * thrust
        - 0.231 * hit
        + 0.187 * stagger
        - 0.097 * prayer
        + 0.279 * sink,
    )
    key("Chest", lean)
    key(
        "Head",
        Q(
            Z,
            -0.061 * b
            - 0.393 * watch
            - 0.263 * read
            + 0.189 * reach
            + 0.239 * hit
            - 0.161 * prayer,
        )
        @ Q(
            X,
            0.079 * b
            + 0.281 * read
            - 0.089 * thrust
            + 0.141 * release
            + 0.215 * stagger
            - 0.179 * prayer
            + 0.384 * lower
            + 0.338 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = chest + lean @ (a - chest)
        stretch = reach if s < 0 else read
        fan = prayer if s < 0 else lower
        shiftarm = V(
            (
                s
                * (
                    0.034 * b
                    + 0.079 * step * sin(p)
                    - 0.171 * read
                    + 0.093 * stretch
                    - 0.189 * prayer
                    + 0.179 * hit
                    - 0.083 * bow
                ),
                -0.051
                + 0.134 * s * step * cos(p)
                - 0.413 * stretch
                - 0.151 * reach
                - 0.261 * prayer
                + 0.054 * hit
                - 0.116 * bow,
                0.162
                + 0.076 * s * cos(p)
                + 0.086 * step
                + 0.139 * read
                + 0.021 * stretch
                + 0.124 * reach
                + 0.181 * hit
                + 0.281 * prayer
                - 0.143 * fan
                + 0.062 * bow,
            )
        )
        delta = h + shiftarm - start
        target = (
            h
            + shiftarm
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.003)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, 0.786 * s * X + 0.286 * Y - 0.416 * Z
        )
        key(f"Arm.{s}", lean.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        rot = Q(
            X,
            0.091
            + 0.114 * cos(p + s)
            + 0.431 * read
            + 1.113 * stretch
            + 0.297 * reach
            + 0.312 * hit
            + 0.144 * prayer
            + 0.316 * bow,
        ) @ Q(
            Y,
            s
            * (
                0.146 * b
                - 0.119 * read
                + 0.166 * stretch
                + 0.122 * hit
                + 0.314 * prayer
            ),
        )
        key(f"Hand.{s}", rot, target - h)
        trail = Q(
            X,
            -0.169
            + 0.143 * sin(p + s)
            - 0.216 * step * cos(p)
            - 0.419 * stretch
            + 0.144 * hit
            - 0.208 * prayer,
        )
        key(f"Sleeve.{s}", trail, target - h)
        if s < 0:
            source = target + trail @ V((0.061, 0.042, -0.239))
            goal = V((-0.231, -2.213, 1.147))
            point = source.lerp(goal - shift, thrust) + 0.183 * sin(pi * thrust) * Z
            key("Print", Q(Y, tau * thrust) @ trail, point - root)
            stamp = rig.pose.bones["Print"]
            stamp.scale = (0.51 + 0.791 * thrust,) * 3
            stamp.keyframe_insert("scale", frame=round(t * counts[name]))
        for j in range(4):
            key(
                f"Finger.{s}.{j}",
                Q(
                    Y,
                    -s
                    * (
                        0.117 * sin(p + j)
                        + 0.513 * read
                        - 0.329 * stretch
                        + 0.34 * hit
                        + 0.136 * prayer
                        + 0.372 * bow
                    ),
                ),
            )
    for n in gaps:
        key(n, Q(Y, 0.067 * sin(2 * p) + 0.261 * reach - 0.117 * hit + 0.14 * prayer))
        value = (
            1
            + 0.038 * b
            - 0.318 * tighten
            + 0.067 * release
            + 0.122 * hit
            - 0.139 * prayer
            - 0.201 * sink
        )
        joint = rig.pose.bones[n]
        joint.scale = (value,) * 3
        joint.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
