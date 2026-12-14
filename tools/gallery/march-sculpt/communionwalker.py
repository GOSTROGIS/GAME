"""Communion Walker • Graven March. Blender 4.3 -- model.glb."""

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
    "Communion Walker", bpy.data.armatures.new("Gaze planting")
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
rng = random.Random(646616)
rand = rng.uniform
root = Z * 2.483
bones["Root"].head = root
bones["Root"].tail = root + 0.141 * Z
head = root + 0.836 * F - 0.319 * Z
joint("Head", head, head - 0.299 * Z, "Root")
edge = V((0, -2.198, 0.023))
joint("Twig", edge, edge + 0.116 * Z, "Root")
joint("Shoot", head, edge, "Root")
limbs = {}
for s in sides:
    a = root + 0.481 * s * X + 0.379 * s * F
    b = 0.584 * s * X + 0.561 * s * F + 1.233 * Z
    h = 0.713 * s * X + 0.574 * s * F + 0.146 * Z
    limbs[s] = a, b, h
    joint(f"Leg.{s}", a, b, "Root")
    joint(f"Shin.{s}", b, h, f"Leg.{s}")
    joint(f"Foot.{s}", h, h + 0.173 * F, f"Shin.{s}")
singers = []
for j in range(8):
    a = tau * (j + 0.68) / 8 - 0.463 + (0.252 if j == 6 else -0.093 if j == 5 else 0)
    q = root + 0.966 * cos(a) * X + 0.883 * sin(a) * Y + rand(-0.071, 0.031) * Z
    joint(f"Singer.{j}", q, q - 0.514 * Z, "Root")
    singers.append((q, a))

mesh.sculpt()
panel = mesh.front = paint(
    "Barrow bark",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/pallid-root-communion/communion-walker-v1.png",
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


B = group("Root")
H = group("Head")
void = finish("Void", (0.009, 0.007, 0.004), 0.029, 0.866)
chalk = finish("Chalk", (0.411, 0.361, 0.283), 0.021, 0.722)
rust = finish("Russet", (0.161, 0.094, 0.034), 0.089, 0.738)
sap = finish("Resin", (0.117, 0.139, 0.054), 0.057, 0.693)
spore = finish("Spore", (0.723, 0.614, 0.333), 0.101, 0.436, 0.473)
spore.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.723,
    0.614,
    0.333,
    1,
)
shader.inputs["Roughness"].default_value = 0.767


def uv(x, y):
    return (x / 480, 1 - y / 720)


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


def radial(a, x=X, y=Y):
    return cos(a) * x + sin(a) * y


def bark(line, r, w, n=12, k=7):
    seed = rand(0.3, 1)
    arc(
        line,
        r,
        w,
        panel,
        n,
        k,
        lambda t, u: uv(231 + 15 * cos(tau * u), 298 + 181 * t * seed),
    )


def singer(o, a, w, r):
    x = r * radial(a + pi / 2)
    f = r * radial(a)
    z = r * Z

    # A stepped jaw and narrow forehead grow directly from the hanging wood.
    def face(t, v):
        height, rx, ry, dy = profile(
            [
                (-1.143, 0.116, 0.124, 0.169),
                (-0.864, 0.459, 0.421, 0.147),
                (-0.436, 0.692, 0.549, 0.054),
                (0.011, 0.731, 0.611, 0.026),
                (0.441, 0.763, 0.697, -0.034),
                (0.827, 0.609, 0.593, -0.117),
                (1.077, 0.144, 0.137, -0.148),
            ],
            t,
        )
        return o + z * height + rx * x * cos(tau * v) + f * (dy - ry * sin(tau * v))

    grid(
        14,
        18,
        lambda t, v: (face(t, v), w, uv(292 + 9 * cos(tau * v), 322 - 53 * t)),
        panel,
    )
    for s in sides:
        p = o + 0.239 * s * x + 0.578 * f
        arc(
            [p - 0.123 * x - 0.046 * z, p - 0.074 * z, p + 0.118 * x],
            r * 0.041,
            w,
            void,
            7,
            5,
        )
        arc(
            [p - 0.163 * x + 0.049 * z, p + 0.103 * z, p + 0.168 * x + 0.066 * z],
            r * 0.063,
            w,
            chalk,
            7,
            5,
        )
        bead(p - 0.029 * z + 0.03 * f, r * 0.042, w, spore)
        q = o + 0.461 * s * x
        bark(
            [q - 0.674 * z + 0.419 * f, q + 0.191 * z + 0.451 * f, q + 0.847 * z],
            r * 0.076,
            w,
        )
    oval(o + 0.614 * f - 0.193 * z, 0.083 * x, 0.144 * f, 0.241 * z, chalk, w, 9, 6)
    oval(o + 0.542 * f - 0.587 * z, 0.117 * x, 0.036 * f, 0.157 * z, void, w, 9, 7)
    arc(
        [
            o - 0.197 * x + 0.544 * f - 0.557 * z,
            o + 0.573 * f - 0.526 * z,
            o + 0.197 * x + 0.544 * f - 0.557 * z,
        ],
        r * 0.031,
        w,
        chalk,
        6,
        4,
    )
    for i in range(6):
        a = i * pi / 3
        q = o + 0.606 * radial(a, x, f)
        bark([q - 0.173 * f, q + 0.671 * z, o + 1.923 * z], r * 0.122, w, 9, 6)


singer(head, -pi / 2, H, 0.162)
bark([head + 0.135 * Z, root + 0.789 * F], 0.049, B)
for j, (q, a) in enumerate(singers):
    w = group(f"Singer.{j}")
    o = q - rand(0.301, 0.631) * Z
    singer(o, a, w, rand(0.078, 0.107))
    bark([q, q - 0.148 * Z, o], 0.033, w)
    length = rand(0.883, 1.147)
    f = radial(a)
    x = radial(a + pi / 2)
    for i in range(10):
        angle = tau * i / 10
        h = o - 0.16 * Z + 0.079 * radial(angle, x, f)
        p = h - 0.211 * Z
        end = (
            o
            + rand(-0.218, 0.218) * x
            + rand(-0.116, 0.16) * f
            - (length + rand(-0.151, 0.201)) * Z
        )
        bark(
            [o - 0.079 * Z, h, p, p.lerp(end, 0.449) - 0.031 * f, end],
            lambda t: 0.021 * (1.06 - t**3),
            w,
            14,
            6,
        )
        if i % 3 == 0:
            bark(
                [p.lerp(end, 0.67), end + 0.074 * f - 0.047 * x],
                lambda t: 0.011 * (1.02 - t),
                w,
                7,
                5,
            )
    for s in sides:
        arm = o - 0.241 * Z + 0.093 * s * x
        bark(
            [o - 0.134 * Z, arm, arm - 0.191 * Z + 0.06 * f, arm - 0.443 * Z],
            lambda t: 0.023 * (1.18 - 0.911 * t),
            w,
        )


def crown(a, t):
    r = t * (1 + 0.026 * sin(18 * a + 3 * t) + 0.073 * cos(7 * a))
    return (
        root
        + r * radial(a, 1.059 * X, 0.954 * Y)
        + (
            0.786 * (1 - t**0.719)
            + 0.023 * sin(12 * a - 7 * t)
            + 0.017 * cos(6 * a + 11 * t)
        )
        * Z
    )


for j in range(18):
    a = tau * j / 18
    h = crown(a, 0.957)
    oval(h, 0.039 * X, 0.039 * Y, 0.04 * Z, panel, B, 9, 6, uv(209, 289))
    bark(
        [root + 0.109 * Y - 0.086 * Z, root + 0.614 * radial(a) + 0.117 * Z, h],
        0.034,
        B,
    )
    for s in sides:
        tube(
            lambda t: crown(a + s * t * 0.436, t),
            lambda t: 0.016 + 0.012 * t,
            B,
            panel,
            19,
            6,
            lambda t, v: uv(219 + 11 * v, 103 + 53 * t),
        )
        q = crown(a + s * 0.436, 1)
        oval(q, 0.032 * X, 0.032 * Y, 0.033 * Z, panel, B, 9, 6, uv(228, 316))
        bark([q, h, crown(a, 0.906)], 0.019, B, 6, 5)
    for k in range(4):
        t = 0.219 + 0.229 * k
        tube(
            lambda v: crown(a + tau * v / 18, t),
            0.019,
            B,
            panel,
            6,
            6,
            lambda t, v: uv(237 + 21 * v, 109 + 27 * t),
        )
for q, a in singers:
    for j in range(3):
        bark(
            [q, crown(a + 0.207 * (j - 1), 0.713), crown(a + 0.461 * (j - 1), 0.517)],
            0.031,
            B,
        )
for i in range(51):
    a = rand(0, tau)
    t = rand(0.071, 0.921)
    o = crown(round(a * 18 / tau) * tau / 18 + (-1 if i % 2 else 1) * t * 0.436, t)
    p = o + rand(0.047, 0.113) * Z + rand(-0.033, 0.033) * X
    r = rand(0.024, 0.069)
    arc([o, p], 0.012, B, chalk, 5, 6)
    grid(
        6,
        12,
        lambda t, v: (
            p
            + Z * r * (1.091 - sin(t * pi / 2) ** 3 + 0.081 * cos(tau * v * 6))
            + radial(tau * v) * r * t,
            B,
            uv(271, 122),
        ),
        chalk,
        True,
    )
    oval(p, 0.883 * r * X, 0.883 * r * Y, 0.171 * r * Z, rust, B, 12, 5)
    for j in range(5):
        bead(p + r * 0.819 * radial(tau * j / 5), r * 0.136, B, spore)
for i in range(21):
    a = rand(-0.263, 1.113)
    h = crown(a, 0.906)
    z = rand(0.087, 0.516)
    arc([h, h + 0.026 * Y - 0.317 * z * Z, h - 0.063 * X - z * Z], 0.006, B, sap, 9, 5)
    for j in range(7):
        p = path([h, h + 0.026 * Y - 0.317 * z * Z, h - 0.063 * X - z * Z], j / 7)
        bead(p, 0.018, B, sap)
for s, (a, b, h) in limbs.items():
    u = group(f"Leg.{s}")
    v = group(f"Shin.{s}")
    w = group(f"Foot.{s}")
    for j in range(9):
        d = radial(tau * j / 9)
        o = a + 0.103 * d
        k = b + 0.058 * d
        q = h + 0.067 * d
        bark(
            [o, a.lerp(b, 0.281) + 0.063 * d, a.lerp(b, 0.716) + 0.086 * d, k], 0.031, u
        )
        bark(
            [k, b.lerp(h, 0.342) + 0.073 * d, b.lerp(h, 0.511) + 0.052 * d, q], 0.026, v
        )
        tip = h + 0.307 * d - 0.137 * Z
        bend = h + 0.114 * d - 0.048 * Z
        bark(
            [q, bend, h + 0.213 * d - 0.061 * Z, tip],
            lambda t: 0.033 * (1 - 0.921 * t),
            w,
            11,
            7,
        )
        p = h + 0.266 * d - 0.124 * Z
        oval(p, 0.024 * X, 0.024 * Y, 0.0217 * Z, rust, w, 10, 6)
    for j in range(4):
        bark([a, crown(tau * j / 4, 0.477), root + 0.186 * Z], 0.024, B)

# A ninth branch follows the lead face. The base is fixed beneath that face and the tip grows toward the marked ground.
w = group("Shoot")
for j in range(8):
    d = 0.053 * radial(tau * j / 8)
    bark(
        [
            head + d,
            head.lerp(edge, 0.391) + d - 0.036 * Z,
            head.lerp(edge, 0.633) + d + 0.043 * Z,
            edge,
        ],
        lambda t: 0.029 * (1.066 - t * t),
        w,
        12,
        6,
    )
for j in range(15):
    d = radial(tau * j / 15)
    p = edge + rand(0.131, 0.376) * d
    bark(
        [edge, edge + 0.18 * Z + 0.13 * d, p],
        lambda t: 0.021 * (1 - 0.841 * t),
        group("Twig"),
        9,
        5,
    )
    bead(p, 0.017, group("Twig"), spore)
mesh.finish("Gaze planting")
counts = dict(Idle=134, Move=62, Attack=98, Hit=33, Victory=127, Yield=96)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    walk = float(name == "Move")
    scan = beat("Idle", 0.073, 0.289, 0.543, 0.844)
    gaze = cue(4, 24, 51, 77)
    bud = cue(17, 31, 37, 49)
    plant = cue(33, 49, 56, 78)
    wave = cue(49, 62, 71, 89)
    hit = beat("Hit", 0.018, 0.149, 0.263, 0.581)
    rock = beat("Hit", 0.181, 0.421, 0.566, 0.903)
    hymn = beat("Victory", 0.031, 0.282, 0.638, 0.961)
    turn = beat("Victory", 0.269, 0.479, 0.563, 0.799)
    sink = beat("Yield", 0.062, 0.736)
    drop = beat("Yield", 0.281, 0.946)
    shift = V(
        (
            0.021 * sin(p) + 0.086 * walk * cos(p) - 0.077 * hit + 0.049 * bud,
            0.012 * cos(p) + 0.069 * bud - 0.271 * plant + 0.079 * hit - 0.076 * sink,
            -0.026
            + 0.018 * sin(p)
            - 0.071 * walk
            - 0.034 * walk * cos(2 * p)
            - 0.036 * bud
            - 0.131 * plant
            - 0.077 * hit
            - 0.229 * sink,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in limbs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.301 * cos(phase) * Y + 0.215 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, delta = solve(a, k, h, a + shift, target, F + 0.721 * s * X)
        key(f"Leg.{s}", uq, delta)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
    key(
        "Head",
        Q(
            Z,
            (-0.463 + 0.237 * sin(p) + 0.318 * scan - 0.341 * hit - 0.281 * hymn)
            * (1 - gaze),
        )
        @ Q(
            X,
            0.073 * cos(2 * p)
            + 0.496 * gaze
            - 0.137 * plant
            - 0.207 * hit
            - 0.296 * hymn
            + 0.361 * drop,
        ),
    )
    for i in range(8):
        a = (
            0.137 * sin(2 * p + 0.791 * i)
            + 0.164 * walk * cos(p + 0.691 * i)
            + 0.286 * gaze
            - 0.423 * bud
            + 0.441 * wave
            + 0.376 * hit
            - 0.147 * rock
            + 0.513 * hymn
            - 0.469 * turn
            + 0.179 * drop
        )
        key(
            f"Singer.{i}",
            Q(Z, a)
            @ Q(
                X,
                0.079 * sin(p + i)
                + 0.137 * walk * cos(p + i)
                - 0.117 * bud
                + 0.193 * plant
                - 0.146 * hit
                + 0.182 * hymn
                + 0.221 * sink,
            ),
        )
    origin = head + shift
    scale = (edge - origin).length / (edge - head).length
    key("Shoot", (edge - head).rotation_difference(edge - origin))
    key("Twig", Q(), -shift)
    for bone, q in [
        ("Shoot", scale * cue(32, 49, 55, 69)),
        ("Twig", cue(46, 49, 61, 74)),
    ]:
        b = rig.pose.bones[bone]
        b.scale = (0.002 + 0.998 * q,) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
