"""Reliquary Beetle • Reliquary. Blender 4.3 -- model.glb."""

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
    "Reliquary Beetle", bpy.data.armatures.new("Chipped Crown")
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
rng = random.Random(929156)
rand = rng.uniform
root = V((0, 0, 0.591))
head = V((0, -0.681, 0.511))
casket = V((0, 0.176, 0.845))
tooth = casket + 0.266 * Z + 0.016 * Y
bones["Root"].head = root
bones["Root"].tail = root + 0.172 * Z
joint("Head", head, head + 0.22 * F, "Root")
joint("Tooth", tooth, tooth + 0.269 * Z, "Root")
legs = {}
points = {}
for s in sides:
    pivot = V((s * 0.331, 0.138, 0.754))
    jaw = head + 0.094 * s * X + 0.184 * F - 0.037 * Z
    points[s] = (jaw, jaw - 0.05 * s * X + 0.483 * F - 0.156 * Z)
    joint(f"Wing.{s}", pivot, pivot + 0.469 * Z, "Root")
    joint(f"Mandible.{s}", jaw, jaw + 0.211 * F, "Head")
    joint(f"Hook.{s}", points[s][1], points[s][1] + 0.053 * F, f"Mandible.{s}")
    for i in range(3):
        id = f".{i}.{s}"
        a = V((s * 0.214, -0.434 + 0.346 * i, 0.515))
        k = V((s * (0.566 if i != 1 else 0.83), a.y + 0.198 * (i - 1), 0.627))
        h = V((s * (0.796 if i != 1 else 1.123), a.y + 0.542 * (i - 1), 0.059))
        legs[id] = (a, k, h, i, s)
        joint("Leg" + id, a, k, "Root")
        joint("Shin" + id, k, h, "Leg" + id)
        joint("Claw" + id, h, h + 0.113 * s * X, "Shin" + id)

mesh.sculpt()
panel = mesh.front = paint(
    "Votive pearl",
    Path(__file__).resolve().parents[3]
    / "site/infirmary/procession/reliquary_beetle.webp",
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
T = group("Tooth")
panel.surface_render_method = "BLENDED"
shader.inputs["Alpha"].default_value = 0.861
shader.inputs["Roughness"].default_value = 0.245
shader.inputs["Metallic"].default_value = 0.221
enamel = finish("Lost crown", (0.841, 0.682, 0.443), 0.069, 0.316)
dentin = finish("Roots", (0.427, 0.272, 0.149), 0.081, 0.439)
gold = finish("Gilt", (0.503, 0.241, 0.078), 0.811, 0.256)
bone = finish("Cambric", (0.523, 0.337, 0.171), 0.214, 0.538)
opal = finish("Bead", (0.852, 0.648, 0.506), 0.395, 0.184)
black = finish("Jet", (0.017, 0.008, 0.006), 0.348, 0.149)
wine = finish("Chitin", (0.124, 0.033, 0.016), 0.361, 0.298)
umber = finish("Cavity", (0.067, 0.026, 0.012))
shell = finish("Rose", (0.497, 0.294, 0.239), 0.233, 0.312)


def uv(x, y):
    return (x / 710, 1 - y / 710)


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


def patch(x, y, w=31, h=29):
    return lambda t, v: uv(x + w * cos(tau * v), y + h * t)


def taper(t):
    return 0.045 + 0.955 * (1 - t) ** 0.791


def jewel(p, w, r):
    oval(p, r * X, r * Y, r * Z, opal, w, 12, 7)
    ring(p, r * 1.18 * X, r * 1.18 * Z, 0.007, w, gold)


oval(head, 0.218 * X, 0.246 * Y, 0.18 * Z, umber, H, 22, 13)
oval(
    head + 0.087 * F + 0.033 * Z,
    0.191 * X,
    0.21 * Y,
    0.14 * Z,
    panel,
    H,
    32,
    17,
    uv(278, 423),
)
for s in sides:
    r = s * X
    p = head + 0.166 * r + 0.163 * F + 0.009 * Z
    oval(p, 0.074 * X, 0.076 * Y, 0.081 * Z, gold, H)
    oval(p + 0.013 * F + 0.011 * r, 0.069 * X, 0.078 * Y, 0.076 * Z, black, H)
    bead(p + 0.041 * r + 0.071 * F + 0.041 * Z, 0.008, H, opal)
    arc(
        [
            p + 0.027 * r + 0.021 * Y,
            p + 0.061 * r + 0.091 * Z,
            head + 0.189 * Z + 0.092 * F,
            head + 0.119 * r + 0.263 * F,
        ],
        0.013,
        H,
        gold,
    )
    jewel(head + 0.174 * Z + 0.11 * F + 0.139 * r, H, 0.027)
    for j in range(13):
        q = head + 0.223 * F + r * rand(0.014, 0.081) - rand(0.028, 0.117) * Z
        arc(
            [q, q + 0.071 * F, q - 0.078 * Z + 0.087 * F],
            lambda t: 0.008 * taper(t),
            H,
            rng.choice([gold, bone, wine]),
            6,
            4,
        )
    jaw, tip = points[s]
    w = group(f"Mandible.{s}")
    fa = [
        jaw,
        jaw + 0.129 * r + 0.132 * F - 0.029 * Z,
        jaw + 0.152 * r + 0.267 * F - 0.093 * Z,
        jaw + 0.079 * r + 0.419 * F - 0.146 * Z,
        tip,
    ]
    arc(fa, lambda t: 0.054 * taper(t), w, wine, 27, 10)
    tube(
        lambda t: path(fa, 0.484 * t),
        lambda t: 0.064 - 0.027 * t,
        w,
        panel,
        16,
        12,
        patch(223, 472, 17, 22),
    )
    for j in range(4):
        t = 0.22 + 0.159 * j
        p = path(fa, t)
        arc(
            [p, p - 0.071 * r + 0.023 * F, p - 0.116 * r - 0.008 * Y],
            lambda u: (0.026 - 0.003 * j) * taper(u),
            w,
            wine,
            9,
            7,
        )
        arc(
            [
                p + 0.021 * Z,
                p - 0.036 * r + 0.024 * Z + 0.027 * F,
                p - 0.097 * r + 0.002 * Z,
            ],
            lambda u: 0.007 * taper(u),
            w,
            gold,
            9,
            6,
        )
    bead(tip, 0.006, group(f"Hook.{s}"), wine)
    for i in range(9):
        p = path(fa, 0.201 + 0.05 * i)
        arc([p, p + 0.067 * r - 0.03 * Z], lambda t: 0.008 * taper(t), w, bone, 5, 5)
jewel(head + 0.104 * F + 0.183 * Z, H, 0.034)
arc(
    [
        head + 0.098 * F + 0.189 * Z,
        head + 0.231 * F + 0.14 * Z,
        head + 0.296 * F + 0.048 * Z,
    ],
    0.01,
    H,
    gold,
)

oval(V((0, 0.097, 0.647)), 0.469 * X, 0.702 * Y, 0.293 * Z, umber, B, 32, 17)
oval(
    V((0, -0.421, 0.674)),
    0.346 * X,
    0.284 * Y,
    0.211 * Z,
    panel,
    B,
    36,
    18,
    uv(315, 357),
)
for s in sides:
    r = s * X
    arc(
        [
            V((s * 0.311, -0.468, 0.732)),
            V((s * 0.184, -0.442, 0.871)),
            V((0, -0.407, 0.89)),
            V((0, -0.624, 0.79)),
        ],
        0.011,
        B,
        gold,
    )
    jewel(V((s * 0.314, -0.473, 0.747)), B, 0.034)
    w = group(f"Wing.{s}")

    # The two edges meet only at the hinge and at the rear finial of each half.
    def valve(t, v):
        y = 0.112 + 0.636 * (2 * t - 1)
        f = 0.013 + sin(pi * t) ** 0.664
        a = -0.874 + 2.788 * v
        width = 0.313 - 0.171 * t + f * (0.371 * cos(a) + 0.068 * v)
        z = 0.769 + 0.761 * t + f * (0.431 * sin(a) - 0.081)
        return V((s * width, y, z))

    def pearl(t, v):
        return (
            valve(t, v),
            w,
            uv(517 + 45 * sin(v * 3.1 - 0.66) + 21 * t, 289 - 153 * t - 72 * v),
        )

    grid(41, 29, pearl, panel, s > 0)
    for edge in (0, 1):
        tube(lambda t: valve(t, edge), 0.014, w, gold, 42, 7)
        for j in range(5):
            t = 0.067 + 0.211 * j
            p = valve(t, edge)
            jewel(p, w, 0.024)
            ring(p, 0.048 * X, 0.063 * Z, 0.006, w, gold)
    for j in range(3):
        t = 0.186 + 0.31 * j
        tube(lambda v: valve(t + 0.047 * sin(7 * v), v), 0.009, w, gold, 31, 6)
        p = valve(t + 0.047 * sin(3.15), 0.45)
        ring(p, 0.079 * Y, 0.087 * Z, 0.009, w, gold)
        jewel(p, w, 0.049 if j == 1 else 0.026)
    for j in range(9):
        v = 0.016 + 0.119 * j
        tube(
            lambda t: valve(t, v + 0.017 * sin(15 * t + j)) - 0.017 * r,
            0.004,
            w,
            bone,
            28,
            5,
        )
    jewel(valve(0.998, 0.517), w, 0.023)
# The ventral case rises at the tail to a hinge set with three pearls.
for i in range(4):
    h = 0.314 + 0.104 * i
    width = (0.291, 0.394, 0.452, 0.469)[i]
    depth = (0.411, 0.547, 0.62, 0.701)[i]

    def seam(t):
        a = pi * (t - 0.5)
        return V((width * sin(a), 0.097 + depth * cos(a), h - 0.034 * cos(a)))

    tube(seam, 0.013, B, gold, 34, 6)

    def casing(t, v):
        a = pi * (v - 0.5)
        return (
            seam(v)
            + V(
                (
                    (0.031 * sin(pi * t) + (0.104, 0.058, 0.017, -0.077)[i] * t)
                    * sin(a),
                    (0.039 * sin(pi * t) + (0.136, 0.073, 0.081, -0.091)[i] * t)
                    * cos(a),
                    0.121 * t,
                )
            ),
            B,
            uv(519 + 34 * sin(a), 261 - 39 * t),
        )

    grid(8, 31, casing, panel, True)
    for j in range(7):
        f = 0.146 + 0.118 * j
        bead(seam(f), 0.019, B, gold)
for s in sides:
    p = V((s * 0.211, 0.687, 0.71))
    arc(
        [
            V((0, 0.531, 0.311)),
            p,
            V((s * 0.343, 0.613, 0.941)),
            V((s * 0.409, 0.447, 1.149)),
        ],
        0.011,
        B,
        gold,
        21,
        7,
    )
    jewel(p, B, 0.039)


def strut(a, b, r, w):
    d = (b - a).normalized()
    e = d.orthogonal().normalized()
    f = d.cross(e)
    tube(
        lambda t: a.lerp(b, t),
        lambda t: r * (0.74 + 0.229 * sin(pi * t) + 0.134 * sin(6 * pi * t)),
        w,
        panel,
        23,
        13,
        patch(413, 443, 8, 38),
    )
    tube(
        lambda t: a.lerp(b, t),
        lambda t: r * (0.691 + 0.187 * sin(pi * t)),
        w,
        shell,
        14,
        8,
    )
    for t in [0.121, 0.713]:
        ring(a.lerp(b, t), 1.035 * r * e, 1.035 * r * f, 0.008, w, gold, 18, 6)
        if r < 0.042 and t > 0.5:
            continue
        for j in range(5):
            n = cos(tau * j / 5) * e + sin(tau * j / 5) * f
            p = a.lerp(b, t)
            arc(
                [
                    p + n * 0.83 * r,
                    p + n * 1.31 * r + 0.021 * d,
                    p + n * 1.73 * r + 0.064 * d,
                ],
                lambda u: 0.008 * taper(u),
                w,
                gold,
                7,
                5,
            )


for id, (a, k, h, i, s) in legs.items():
    w = group("Leg" + id)
    v = group("Shin" + id)
    g = group("Claw" + id)
    strut(a, k, 0.068, w)
    bead(k, 0.064, v, wine)
    mid = k.lerp(h, 0.631)
    strut(k, mid, 0.059, v)
    strut(mid, h, 0.034, v)
    bead(mid, 0.04, v, wine)
    for j in range(6):
        p = k.lerp(h, 0.433 + 0.057 * j)
        arc(
            [p, p + 0.04 * s * X - 0.056 * Z, p + 0.064 * s * X - 0.084 * Z],
            lambda t: 0.017 * taper(t),
            v,
            wine,
            8,
            6,
        )
    oval(h, 0.027 * X, 0.028 * Y, 0.059 * Z, wine, g, 12, 8)
    for j in sides:
        p = h + 0.104 * s * X + 0.041 * j * Y
        arc(
            [h, h + 0.053 * s * X + 0.019 * j * Y + 0.021 * Z, p - 0.036 * Z],
            lambda t: 0.019 * taper(t),
            g,
            wine,
            11,
            6,
        )


# Four distinct cusps around a stained fissure. One cusp has lost a flake.
def cusp(t, v):
    a = tau * v
    z, r = profile(
        [
            (-0.094, 0.027),
            (-0.048, 0.089),
            (0.023, 0.118),
            (0.107, 0.143),
            (0.164, 0.121),
            (0.181, 0.078),
            (0.163, 0.037),
            (0.152, 0.003),
        ],
        t,
    )
    ripple = sin(2 * a) ** 2
    chip = exp(-(((a - 0.743) / 0.214) ** 2))
    return (
        tooth
        + V(
            (
                0.977 * r * cos(a),
                r * sin(a),
                z + max(0, z) * (0.267 * ripple - 0.47 * chip),
            )
        ),
        T,
        uv(414 + 27 * cos(a), 194 + 17 * sin(a)),
    )


grid(34, 63, cusp, enamel)
for s in sides:
    for j in sides:
        p = tooth + V((0.055 * s, 0.044 * j, 0))
        q = p + V((0.059 * s, 0.049 * j, -0.232))
        arc([p, p - 0.113 * Z, q], lambda t: 0.054 * taper(t), T, dentin, 13, 12)
    arc(
        [
            tooth + 0.154 * Z,
            tooth + 0.169 * Z + 0.057 * s * X,
            tooth + 0.158 * Z + 0.128 * s * X,
        ],
        0.003,
        T,
        dentin,
    )
    arc(
        [
            tooth + 0.152 * Z,
            tooth + 0.176 * Z + 0.053 * s * Y,
            tooth + 0.161 * Z + 0.117 * s * Y,
        ],
        0.002,
        T,
        dentin,
    )
oval(casket, 0.361 * X, 0.442 * Y, 0.218 * Z, umber, B, 27, 13)
for j in range(86):
    r = rand(0.151, 0.346)
    h = rand(0.064, 0.217)
    a = rand(0, tau)

    def floss(u):
        f = a + u * 2.014
        d = r + 0.018 * sin(44 * u + a)
        return casket + V(
            (
                d * cos(f),
                1.11 * d * sin(f),
                h + 0.016 * sin(f * 17) + 0.014 * cos(63 * u),
            )
        )

    tube(floss, rand(0.0025, 0.0075), B, rng.choice((bone, bone, opal, gold)), 48, 5)

mesh.finish("Chipped Crown")
counts = dict(Idle=116, Move=48, Attack=114, Hit=28, Victory=118, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 114, b / 114, c / 114, d / 114)

    walk = float(name == "Move")
    peer = beat("Idle", 0.061, 0.314, 0.417, 0.716)
    shut = cue(1, 18, 28, 38)
    flare = cue(27, 39, 53, 71)
    wide = cue(19, 32, 41, 50)
    clamp = cue(39, 51, 61, 78)
    settle = cue(59, 73, 86, 108)
    hit = beat("Hit", 0, 0.233, 0.301, 0.584)
    back = beat("Hit", 0.254, 0.529, 0.689, 0.897)
    fan = beat("Victory", 0.053, 0.334, 0.681, 0.976)
    shake = beat("Victory", 0.254, 0.491, 0.578, 0.827)
    sink = beat("Yield", 0.066, 0.623)
    close = beat("Yield", 0.413, 0.914)
    shift = V(
        (
            0.021 * sin(p)
            + 0.051 * walk * cos(p)
            + 0.041 * shut
            - 0.071 * hit
            + 0.047 * fan * sin(2 * p),
            0.012 * cos(p)
            + 0.137 * shut
            - 0.583 * clamp
            + 0.084 * settle
            + 0.089 * hit
            - 0.039 * back
            - 0.067 * sink,
            -0.017
            + 0.013 * cos(p)
            + 0.023 * walk * sin(2 * p)
            - 0.086 * shut
            + 0.055 * flare
            - 0.109 * clamp
            - 0.042 * hit
            + 0.094 * fan
            - 0.193 * sink,
        )
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(
            Z,
            0.062 * sin(p)
            + 0.217 * peer
            - 0.153 * shut
            + 0.146 * settle
            + 0.236 * hit
            - 0.107 * back
            + 0.141 * shake * sin(2 * p),
        )
        @ Q(
            X,
            0.034 * cos(p)
            + 0.073 * walk * sin(2 * p)
            + 0.143 * shut
            - 0.137 * flare
            + 0.081 * clamp
            + 0.136 * hit
            - 0.216 * fan
            + 0.084 * sink,
        ),
    )
    key(
        "Tooth",
        Q(
            Y,
            0.028 * sin(2 * p)
            + 0.041 * walk
            - 0.036 * shut
            + 0.104 * flare
            - 0.143 * clamp
            + 0.143 * hit
            + 0.091 * fan * sin(3 * p)
            + 0.068 * close,
        ),
        (0.005 * sin(p) + 0.038 * flare - 0.021 * clamp + 0.041 * fan - 0.038 * close)
        * Z,
    )
    for s in sides:
        key(
            f"Wing.{s}",
            Q(
                Y,
                s
                * (
                    0.028 * sin(p + 0.251 * s)
                    + 0.084 * peer
                    + 0.071 * walk * sin(2 * p)
                    - 0.134 * shut
                    + 0.667 * flare
                    - 0.085 * settle
                    - 0.083 * hit
                    + 0.241 * back
                    + 0.451 * fan
                    + 0.079 * shake * sin(4 * p)
                    - 0.131 * close
                ),
            )
            @ Q(
                X,
                0.011 * cos(p)
                + 0.044 * walk
                + 0.061 * clamp
                + 0.101 * hit
                - 0.078 * fan
                + 0.027 * close,
            ),
        )
        key(
            f"Mandible.{s}",
            Q(
                Z,
                s
                * (
                    0.016 * sin(2 * p)
                    - 0.044 * peer
                    + 0.112 * walk
                    - 0.061 * shut
                    + 0.612 * wide
                    - 0.051 * clamp
                    + 0.162 * settle
                    + 0.234 * hit
                    + 0.287 * fan
                    - 0.052 * close
                ),
            ),
        )
        key(f"Hook.{s}", Q())
    for id, (a, k, h, i, s) in legs.items():
        phase = p + pi * ((i + (s > 0)) % 2)
        lift = max(0, sin(phase)) ** 2
        target = h + walk * (0.197 * cos(phase) * Y + 0.161 * lift * Z)
        upper, lower, slide = solve(a, k, h, a + shift, target, Z + 0.047 * s * X)
        key("Leg" + id, upper, slide)
        key("Shin" + id, upper.inverted() @ lower)
        key("Claw" + id, lower.inverted())


bake(rig, tuple(counts.values()), pose)
