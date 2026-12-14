"""Cradle Spider • Bedside. Blender 4.3 -- model.glb."""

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
    "Cradle Spider", bpy.data.armatures.new("Golden Thread")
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
rng = random.Random(341616)
rand = rng.uniform
root = V((0, -0.01, 1.063))
head = V((0, -0.646, 1.111))
sac = V((0, 0.294, 1.225))
pearl = V((0, 0.717, 1.553))
loom = V((0, -1.243, 0.688))
bones["Root"].head = root
bones["Root"].tail = root + 0.21 * Z
joint("Head", head, head + 0.21 * F, "Root")
joint("Sac", sac, pearl, "Root")
joint("Loom", loom, loom - 0.237 * Z, "Root")
legs = {}
hooks = {}
for s in sides:
    jaw = head + 0.153 * s * X + 0.261 * F - 0.071 * Z
    hooks[s] = jaw
    joint(f"Claw.{s}", jaw, jaw - 0.127 * Z, "Head")
    for i in range(4):
        id = f".{i}.{s}"
        a = V(
            (
                s * (0.205 + 0.037 * sin(i * pi / 3)),
                -0.48 + 0.229 * i,
                1.069 + 0.049 * i,
            )
        )
        k = V(
            (
                s * [0.958, 0.908, 1.132, 0.824][i],
                [-0.773, -0.745, 0.115, 0.565][i],
                [1.366, 1.934, 1.774, 1.798][i],
            )
        )
        h = V(
            (
                s * [0.353, 1.277, 1.584, 1.132][i],
                [-1.161, -1.223, 0.153, 1.493][i],
                [0.863, 0.051, 0.051, 0.051][i],
            )
        )
        legs[id] = (a, k, h, i, s)
        joint("Leg" + id, a, k, "Root")
        joint("Shin" + id, k, h, "Leg" + id)
        joint(("Foot" if i else "Hand") + id, h, h - 0.095 * Z, "Shin" + id)

mesh.sculpt()
panel = mesh.front = paint(
    "Cradle nacre",
    Path(__file__).resolve().parents[3]
    / "site/infirmary/procession/cradle_spider.webp",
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


H = group("Head")
B = group("Root")
S = group("Sac")
L = group("Loom")
shader.inputs["Roughness"].default_value = 0.256
shader.inputs["Metallic"].default_value = 0.152
silk = finish("Sleeper gold", (0.901, 0.466, 0.113), 0.54, 0.248, 0.527)
wick = finish("Wick", (1, 0.704, 0.284), 0.232, 0.153, 1.789)
for mat, col in [(silk, (0.901, 0.466, 0.113)), (wick, (1, 0.704, 0.284))]:
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
        *col,
        1,
    )
gold = finish("Couch braid", (0.489, 0.239, 0.068), 0.745, 0.213)
bone = finish("Inner silk", (0.649, 0.424, 0.241), 0.119, 0.327)
opal = finish("Seed pearl", (0.811, 0.674, 0.526), 0.258, 0.193)
black = finish("Pinhole", (0.013, 0.006, 0.003), 0.244, 0.104)
wine = finish("Bistre", (0.163, 0.042, 0.019), 0.387, 0.279)
umber = finish("Cavity", (0.059, 0.026, 0.015))
shell = finish("Peach", (0.537, 0.319, 0.228), 0.211, 0.311)


def uv(x, y):
    return (x / 680, 1 - y / 680)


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


oval(head + 0.044 * F, 0.279 * X, 0.326 * Y, 0.246 * Z, panel, H, 42, 26, uv(419, 280))
# Eight glass lenses sit in separately modelled rims
for s in sides:
    for j, (x, y, z, r) in enumerate(
        [
            (0.058, 0.356, 0.021, 0.043),
            (0.133, 0.313, 0.051, 0.034),
            (0.185, 0.276, 0.082, 0.028),
            (0.081, 0.291, 0.146, 0.022),
        ]
    ):
        c = head + V((x * s, -y, z))
        d = V((x * s * 3.78, -1, z * 4)).normalized()
        a = Z.cross(d).normalized()
        b = d.cross(a)
        ring(c, a * r * 1.18, b * r * 1.18, r * 0.42, H, bone, 16, 7)
        ring(c + d * r * 0.211, a * r, b * r, r * 0.134, H, gold, 16, 5)
        oval(c + d * r * 0.32, r * a, r * b, r * d, black, H, 18, 12)
        bead(c + d * r * 1.27 - 0.21 * r * a + 0.18 * r * b, r * 0.18, H, opal)
        arc(
            [
                c - 0.9 * r * a,
                c + 0.72 * r * b - 0.78 * r * a,
                c + 1.42 * r * b,
                c + 2 * r * b - 0.88 * r * d,
            ],
            0.004,
            H,
            shell,
        )
    c = hooks[s]
    w = group(f"Claw.{s}")
    oval(c, 0.073 * X, 0.086 * Y, 0.081 * Z, panel, w, 18, 12, uv(436, 317))
    hook = [
        c,
        c + 0.033 * s * X + 0.074 * F - 0.065 * Z,
        c + 0.019 * s * X + 0.092 * F - 0.155 * Z,
        c - 0.056 * s * X + 0.105 * F - 0.235 * Z,
    ]
    arc(hook, lambda t: 0.053 * (1 - t * t) + 0.001, w, bone, 16, 12)
    arc(
        [v + 0.043 * (1 - i / 3) * F for i, v in enumerate(hook)],
        lambda t: 0.012 * (1 - t) + 0.001,
        w,
        gold,
        11,
        6,
    )
    arc(
        [
            c - 0.091 * s * X,
            c - 0.087 * s * X + 0.084 * F - 0.058 * Z,
            c - 0.119 * s * X + 0.12 * F - 0.161 * Z,
        ],
        lambda t: 0.038 * (1 - t * t) + 0.001,
        H,
        shell,
    )
    for i in range(12):
        q = i / 11
        v = (
            head
            + s * X * (0.238 - 0.056 * q)
            + (0.159 + 0.013 * sin(i)) * F
            - 0.115 * Z * q
        )
        arc(
            [v, v + 0.037 * s * X - 0.051 * Z, v + 0.051 * s * X - 0.083 * Z],
            lambda t: 0.006 * (1 - 0.94 * t),
            H,
            bone,
            4,
            4,
        )
crest = head + 0.257 * F + 0.182 * Z
ring(crest, 0.051 * X, 0.037 * Y + 0.037 * Z, 0.008, H, gold)
oval(crest, 0.043 * X, 0.043 * Y, 0.043 * Z, opal, H)
arc(
    [
        crest,
        head + 0.134 * F + 0.244 * Z,
        head + 0.248 * Z,
        head + 0.218 * Y + 0.174 * Z,
    ],
    0.007,
    H,
    gold,
)

oval(root + 0.103 * Z, 0.33 * X, 0.641 * Y, 0.287 * Z, panel, B, 32, 20, uv(443, 265))
for i in range(6):
    q = root + (0.078 + i * 0.022) * Z + (0.157 * i - 0.416) * Y
    d = sin(pi * (i + 0.72) / 6.34)
    ring(q, (0.204 + d * 0.126) * X, (0.131 + d * 0.152) * Z, 0.02, B, umber)
    ring(
        q + 0.022 * Y, (0.21 + d * 0.126) * X, (0.141 + d * 0.152) * Z, 0.018, B, shell
    )


# Mother of pearl abdomen, crossed braid set with seed pearls
def shield(a, b, r=1):
    return pearl + r * (
        0.644 * X * cos(a) * sin(b) + 0.766 * Y * sin(a) * sin(b) + 0.616 * Z * cos(b)
    )


def skin(t, v):
    a, b = tau * v, pi * (1 - t)
    return (
        shield(a, b, 1 + 0.009 * sin(14 * a + 2 * b) * sin(b)),
        S,
        uv(537 + 47 * cos(a) * sin(b), 113 - 52 * cos(b) + 6 * sin(16 * a + b)),
    )


grid(42, 88, skin, panel)
for i in range(7):
    a = tau * i / 7
    for s in sides:
        tube(
            lambda t: shield(a + s * t * pi * 0.978, 0.072 + 2.96 * t, 1.013),
            0.008,
            S,
            gold,
            48,
            6,
        )
    for j in range(1, 7):
        q = shield(a + j * pi / 7, 0.072 + 2.96 * j / 6.846, 1.013)
        oval(q, 0.028 * X, 0.028 * Y, 0.028 * Z, gold, S, 9, 6)
        bead(q + 0.016 * (q - pearl).normalized(), 0.018, S, opal)
ring(pearl + 0.619 * Z, 0.094 * X, 0.094 * Y, 0.014, S, gold)
oval(pearl + 0.624 * Z, 0.066 * X, 0.066 * Y, 0.064 * Z, opal, S, 20, 13)

for id, (a, k, h, i, s) in legs.items():
    u = group("Leg" + id)
    l = group("Shin" + id)
    w = group(("Foot" if i else "Hand") + id)
    v = 0.052 if i == 0 else 0.069
    for c, r, g in [(a, v * 1.58, u), (k, v * 1.11, l), (h, 0.035 if i else 0.052, w)]:
        oval(c, 0.98 * r * X, 0.94 * r * Y, r * Z, wine, g, 16, 10)
        oval(
            c + 0.229 * r * s * X,
            0.91 * r * X,
            0.869 * r * Y,
            0.99 * r * Z,
            panel,
            g,
            14,
            9,
            uv(571, 301),
        )
    if i == 0:
        elbow = 0.448 * k + 0.552 * h - 0.254 * Z + 0.046 * s * X
        points = [a, k, elbow, h]
    else:
        elbow = 0.562 * k + 0.438 * h + 0.112 * s * X
        points = [a, k, elbow, 0.24 * k + 0.76 * h + 0.051 * s * X, h]
        oval(h - 0.02 * Z, 0.026 * X, 0.026 * Y, 0.0305 * Z, wine, w, 12, 8)
    for j, (p, q) in enumerate(zip(points, points[1:])):
        d = (q - p).normalized()
        b = d.cross(Y).normalized()
        c = d.cross(b)
        r = v * [1.11, 0.861, 0.712, 0.468][j]
        if i and j == 3:
            r = 0.027
        wt = l if j else u
        tube(
            lambda t: p.lerp(q, t),
            lambda t: r * (1.046 - 0.222 * t - 0.221 * sin(pi * t)),
            wt,
            panel,
            10,
            12,
            lambda t, w: uv(544 + 13 * w, 220 + 29 * t),
        )
        for x in [-1, 1]:
            arc(
                [
                    p + 0.82 * r * b * x,
                    p.lerp(q, 0.47) + 0.693 * r * b * x,
                    q + 0.701 * r * b * x,
                ],
                0.09 * r,
                wt,
                opal,
                6,
                4,
            )
        for t in [0.082, 0.894]:
            ring(
                p.lerp(q, t),
                b * r * (1.046 - 0.222 * t),
                c * r * (1.046 - 0.222 * t),
                r * 0.125,
                wt,
                gold,
                12,
                5,
            )
        if j > 0:
            oval(p, r * 1.18 * X, r * 1.16 * Y, r * 1.12 * Z, shell, l, 14, 9)
            for sign in [-1, 1]:
                arc(
                    [
                        p + 0.81 * sign * r * b,
                        p + 0.184 * d + 0.91 * sign * r * b,
                        p + 0.223 * d + 1.61 * sign * r * b,
                    ],
                    lambda t: 0.181 * r * (1 - 0.92 * t),
                    l,
                    wine,
                    6,
                    5,
                )

for s in sides:
    id = f".0.{s}"
    w = group("Hand" + id)
    h = legs[id][2]
    knuckle = h - 0.094 * s * X - 0.052 * Z + 0.043 * F
    oval(
        (h + knuckle) / 2,
        0.098 * s * X + 0.053 * Z,
        0.039 * Y,
        0.051 * Z,
        panel,
        w,
        16,
        10,
        uv(470, 367),
    )
    for i in range(4):
        p = knuckle + 0.013 * (i - 1.5) * s * X - 0.018 * i * Z
        q = p - (0.083 - 0.013 * i) * s * X + 0.039 * F - (0.018 + 0.003 * i) * Z
        tip = q - 0.051 * s * X - 0.041 * Z
        arc([p, q, tip], lambda t: 0.017 - 0.007 * t, w, bone, 8, 8)
        bead(q, 0.015, w, shell)
        arc(
            [tip, tip - 0.016 * s * X - 0.028 * Z, tip - 0.035 * s * X - 0.019 * Z],
            lambda t: 0.011 * (1 - 0.93 * t),
            w,
            gold,
            6,
            5,
        )
        if i == 0:
            arc([tip, (tip + loom) / 2 - 0.016 * Z, loom], 0.006, L, silk, 12, 6)
    arc(
        [h, h + 0.062 * F - 0.032 * Z, h - 0.113 * s * X + 0.061 * F - 0.134 * Z],
        lambda t: 0.029 - 0.022 * t,
        w,
        shell,
    )


# A hanging sector web, with the severable strand picked out in light
def ray(i, t):
    a = (i - 3) * 0.405
    return (
        loom
        + t * (0.609 * sin(a) * X - 0.452 * cos(a) * Z + 0.084 * F)
        + 0.061 * sin(pi * t) * Y
    )


for i in range(7):
    tube(
        lambda t: ray(i, t),
        0.0038 if i != 3 else 0.006,
        L,
        silk if i != 3 else wick,
        12,
        6,
    )
    for j in range(1, 6):
        a = ray(i, j / 5)
        bead(a, 0.009 if j != 5 else 0.017, L, wick)
        if i < 6:
            b = ray(i + 1, j / 5)
            arc(
                [a, (a + b) / 2 - 0.005 * j * Z + 0.004 * j * Y, b],
                0.0032,
                L,
                silk,
                8,
                5,
            )
oval(loom, 0.036 * X, 0.036 * Y, 0.036 * Z, wick, L)
ring(loom, 0.047 * X, 0.047 * Z, 0.005, L, silk)

mesh.finish("Golden Thread")
counts = dict(Idle=116, Move=48, Attack=114, Hit=28, Victory=118, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 114, b / 114, c / 114, d / 114)

    walk = float(name == "Move")
    peer = beat("Idle", 0.086, 0.337, 0.571, 0.821)
    draw = cue(3, 19, 32, 44)
    spread = cue(19, 36, 45, 61)
    cast = cue(34, 51, 55, 79)
    recoil = cue(56, 74, 89, 106)
    hit = beat("Hit", 0.02, 0.216, 0.283, 0.654)
    back = beat("Hit", 0.227, 0.544, 0.695, 0.927)
    fan = beat("Victory", 0.073, 0.354, 0.716, 0.969)
    shake = beat("Victory", 0.19, 0.387, 0.694, 0.837)
    sink = beat("Yield", 0.085, 0.692)
    close = beat("Yield", 0.464, 0.966)
    shift = V(
        (
            0.026 * sin(p)
            + 0.061 * walk * cos(p)
            + 0.072 * draw
            - 0.093 * hit
            + 0.062 * fan * sin(2 * p),
            0.023 * cos(p)
            + 0.113 * draw
            - 0.487 * cast
            + 0.094 * recoil
            + 0.134 * hit
            - 0.048 * back
            - 0.097 * sink,
            -0.011
            + 0.018 * cos(p)
            + 0.051 * walk * sin(2 * p)
            - 0.078 * draw
            + 0.077 * spread
            - 0.079 * cast
            - 0.052 * hit
            + 0.146 * fan
            - 0.459 * sink,
        )
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(
            Z,
            0.062 * sin(p)
            + 0.21 * peer
            - 0.132 * draw
            + 0.156 * recoil
            + 0.176 * hit
            - 0.103 * back
            + 0.136 * shake * sin(2 * p),
        )
        @ Q(
            X,
            0.019 * cos(p)
            + 0.043 * walk * sin(2 * p)
            + 0.041 * draw
            - 0.187 * spread
            - 0.047 * cast
            + 0.133 * hit
            - 0.241 * fan
            + 0.113 * sink,
        ),
    )
    key(
        "Sac",
        Q(
            Y,
            0.058 * sin(2 * p)
            + 0.078 * walk
            - 0.137 * draw
            + 0.124 * spread
            - 0.177 * cast
            + 0.143 * hit
            + 0.163 * fan * sin(3 * p)
            + 0.141 * close,
        )
        @ Q(
            X,
            0.041 * cos(p)
            + 0.226 * draw
            - 0.239 * cast
            - 0.198 * hit
            + 0.111 * fan
            - 0.356 * sink,
        ),
    )
    for s in sides:
        key(
            f"Claw.{s}",
            Q(
                Y,
                -s
                * (
                    0.079
                    + 0.077 * sin(3 * p + s)
                    + 0.164 * peer
                    + 0.126 * walk
                    - 0.042 * draw
                    + 0.541 * spread
                    - 0.082 * cast
                    + 0.167 * recoil
                    + 0.264 * hit
                    + 0.326 * fan
                    - 0.073 * close
                ),
            ),
        )
    turn = Q(
        Y,
        0.127 * sin(p)
        + 0.197 * peer
        - 0.644 * draw
        + 0.301 * spread
        - 0.071 * cast
        - 0.362 * recoil
        + 0.332 * hit
        + 0.576 * shake * sin(3 * p)
        + 0.814 * close,
    ) @ Q(
        X,
        0.04 * cos(p)
        + 0.143 * walk
        + 0.194 * draw
        - 0.261 * cast
        + 0.151 * hit
        + 0.576 * fan
        + 0.81 * sink,
    )
    delta = V(
        (
            0.013 * sin(p) + 0.046 * walk + 0.051 * draw - 0.068 * hit,
            0.031 * cos(p)
            - 0.057 * walk
            + 0.123 * draw
            - 0.679 * cast
            - 0.164 * hit
            - 0.191 * fan
            - 0.223 * sink,
            0.019 * sin(p)
            + 0.074 * draw
            + 0.076 * cast
            + 0.048 * hit
            + 0.116 * fan
            + 0.347 * sink,
        )
    )
    key("Loom", turn, delta)
    for id, (a, k, h, i, s) in legs.items():
        phase = p + pi * ((i + (s > 0)) % 2)
        lift = max(0, sin(phase)) ** 2
        target = (
            h + walk * (0.237 * cos(phase) * Y + 0.196 * lift * Z)
            if i
            else loom + delta + shift + turn @ (h - loom)
        )
        upper, lower, slide = solve(a, k, h, a + shift, target, k - a)
        key("Leg" + id, upper, slide)
        key("Shin" + id, upper.inverted() @ lower)
        key(
            ("Foot" if i else "Hand") + id,
            lower.inverted() if i else lower.inverted() @ turn,
        )


bake(rig, tuple(counts.values()), pose)
