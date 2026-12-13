"""Grainshell of the Hourglass Limpets. Blender -- model.glb, 24 fps."""

import bpy, sys, random
from math import sin, cos, pi, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as glass
from harbor_mesh import (
    P,
    grid,
    oval,
    tube,
    bead,
    material,
    group,
    mix,
    path,
    profile,
    joint,
    solve,
    ink,
    ease,
)

front = glass.front = paint(
    "Amber skin",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/hourglass_limpets/grainshell-v1.png",
)
front.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.684
rig = glass.rig = bpy.data.objects.new(
    "Minute shells", bpy.data.armatures.new("Glass and foot")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = glass.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, 55 * pi / 180)
R = glass.R = turn @ X
F = glass.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(427)


def uv(x, y):
    return x / 786, 1 - y / 524


def tex(x, y, w, h):
    return lambda t, v: uv(x + w * t, y + v * h)


black = material("Matted sable", (0.012, 0.007, 0.004))


def glaze(name, color, alpha):
    mat = material(name, color)
    mat.use_nodes = True
    bs = mat.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Alpha"].default_value = alpha
    bs.inputs["Metallic"].default_value = 0.174
    bs.inputs["Roughness"].default_value = 0.294
    mat.surface_render_method = "BLENDED"
    return mat


clear = glaze("Hourglass", (0.167, 0.193, 0.243), 0.205)
inner = glaze("Inner chamber", (0.417, 0.311, 0.157), 0.067)
rim = glaze("Amber lip", (0.276, 0.188, 0.088), 0.509)
glint = glaze("Reflection", (0.967, 0.923, 0.854), 0.496)
silk = material("Dew", (0.953, 0.91, 0.811))
flame = material("Deep orange", (0.441, 0.104, 0.018))
gold = material("Gold sand", (0.821, 0.403, 0.068))
ochre = material("Old gold", (0.491, 0.203, 0.03))
light = material("Sunlit sand", (0.992, 0.697, 0.253))
rust = material("Earth", (0.196, 0.051, 0.009))
chalk = material("Concretion", (0.354, 0.229, 0.135))
agate = material("Pearl", (0.512, 0.37, 0.224))
night = material("Midnight grain", (0.009, 0.004, 0.003))
for m in (glint, rim, silk, flame, black, night):
    m.roughness = 0.154
    m.metallic = 0.126
origin = P(0, 0, 0.102)
head = P(0, 0.336, 0.201)
muzzle = P(0, 0.574, 0.187)
cap = P(0, -0.067, 0.284)
throat = P(0, -0.118, 0.707)
top = P(0, -0.321, 0.901)
fall = P(0, -0.028, 0.508)
first = throat + P(-0.125, -0.149, 0.173)
glass.root_at(origin, head)
joint("Shell", cap, throat, "Root")
joint("Upper", throat, top, "Shell")
joint("Lower", cap, fall, "Shell")
joint("Midnight", first, first + Z * 0.054, "Shell")
for i in range(14):
    p = throat.lerp(fall, (i + 1) / 15)
    joint(f"Grain.{i}", p, p - Z * 0.017, "Shell")
for j in range(9):
    p = P(0, -0.622 + 0.134 * j, 0.001)
    joint(f"Sole.{j}", p, p + Z * 0.084, "Root")
for s in sides:
    p = muzzle + P(s * 0.083, 0.009, 0.021)
    joint(f"Eye.{s}", p, p + P(s * 0.171, 0.208, 0.186), "Head")
    p = muzzle + P(s * 0.067, 0.007, -0.029)
    joint(f"Probe.{s}", p, p + P(s * 0.069, 0.126, -0.123), "Head")
glass.sculpt()
skull = group("Head")
shell = group("Shell")


def bind(t):
    i = min(7, int(t * 8))
    return mix(f"Sole.{i}", f"Sole.{i+1}", t * 8 - i)


# A continuous foot with a frilled skirt. The nine transverse sections
# compress and release independently without lifting the entire animal.
def sole(t, v):
    a = tau * v
    d, r, z, h = profile(
        [
            (-0.722, 0.002, 0.061, 0.004),
            (-0.582, 0.251, 0.114, 0.106),
            (-0.399, 0.334, 0.132, 0.131),
            (-0.193, 0.351, 0.162, 0.161),
            (0.046, 0.367, 0.165, 0.165),
            (0.183, 0.297, 0.156, 0.154),
            (0.309, 0.24, 0.157, 0.148),
            (0.404, 0.199, 0.165, 0.094),
            (0.489, 0.121, 0.177, 0.044),
        ],
        t,
    )
    p = P(r * sin(a), d, z + h * cos(a))
    p.z = max(0.0, p.z)
    return (
        p,
        bind(t),
        uv(191 + 283 * t - 31 * cos(a), 399 + 13 * sin(4 * a) - 27 * cos(a)),
    )


grid(47, 42, sole, front, True)
for s in sides:

    def mantle(t, v):
        d, x, z = profile(
            [
                (-0.743, 0.011, 0.052),
                (-0.657, 0.166, 0.128),
                (-0.539, 0.283, 0.139),
                (-0.347, 0.356, 0.175),
                (-0.164, 0.397, 0.192),
                (0.047, 0.389, 0.193),
                (0.229, 0.328, 0.186),
                (0.338, 0.244, 0.179),
                (0.432, 0.157, 0.172),
                (0.442, 0.094, 0.153),
            ],
            t,
        )
        f = sin(168 * t + 6 * sin(27 * t) + s)
        curl = 0.012 + 0.016 * sin(49 * t + 1.114 * s) ** 2
        r = x * (0.393 + 0.637 * v + 0.041 * f * v + 0.033 * sin(44 * t) * v)
        dz = (
            z * (1 - v) ** 1.4
            + (curl + 0.008 * f) * v
            + 0.049 * ease((t - 0.573) / 0.263)
        )
        p = P(s * r, d + 0.015 * v * f, dz)
        return (
            p,
            bind(t),
            uv(198 + 213 * t + 6 * sin(34 * t), 398 + 39 * v - 29 * t + 6 * f),
        )

    grid(143, 12, mantle, front, s > 0)
    tube(
        lambda t: mantle(t, 1)[0],
        0.003,
        lambda t: bind(t),
        front,
        128,
        5,
        tex(248, 427, 122, 8),
    )
    for i in range(31):
        t = 0.031 + i * 0.0296
        tube(
            lambda v: mantle(t + 0.007 * v, v)[0],
            lambda v: 0.007 * (1 - 0.74 * v),
            bind(t),
            front,
            8,
            4,
            tex(341 + 39 * sin(i), 403, 18, 19),
        )


# A flexible girdle bridges the inner lip as the glass leans over the foot.
def girdle(t, v):
    a = tau * v
    p = P(
        (0.362 + 0.029 * t) * cos(a),
        -0.071 - (0.48 + 0.024 * t) * sin(a),
        0.114 + 0.151 * t - 0.039 * sin(a),
    )
    return (
        p,
        mix("Root", "Shell", t),
        uv(371 - 79 * sin(a), 413 - 32 * t + 7 * cos(19 * a)),
    )


grid(11, 49, girdle, front)


# Uneven ridges of weathered shell below the transparent chamber.
def skirt(t, v):
    a = tau * v
    x, d, z = profile(
        [
            (0.418, 0.528, 0.201),
            (0.452, 0.542, 0.212),
            (0.418, 0.527, 0.244),
            (0.389, 0.489, 0.302),
            (0.351, 0.452, 0.359),
            (0.301, 0.406, 0.404),
            (0.292, 0.386, 0.447),
        ],
        t,
    )
    bark = (
        0.012 * sin(27 * a + t * 4)
        + 0.012 * sin(14 * a + 2 * t)
        + 0.006 * sin(51 * a + t)
    )
    p = P(
        (x + bark) * cos(a),
        -0.062 - (d + bark) * sin(a),
        z
        - 0.076 * sin(a) * (1 - 0.472 * t)
        + bark * (1 - 0.29 * t)
        + 0.026 * cos(a * 4 + t),
    )
    return (
        p,
        shell,
        uv(
            318 - 147 * sin(a) + 21 * sin(9 * a),
            354 - 67 * t + 34 * sin(a) + 12 * cos(9 * a + t),
        ),
    )


grid(19, 111, skirt, front)
for k in range(134):
    t = rng.uniform(0.068, 0.698)
    v = rng.random()
    p, w, st = skirt(t, v)
    d = P(cos(tau * v), -sin(tau * v), 0.336)
    r = rng.uniform(0.006, 0.016)
    oval(p, R * r, -F * r, Z * r * 1.157, front, w, 6, 4, st)
    if k % 3 == 0:
        bead(p + d * r, r * 0.411, w, chalk)
for k in range(48):
    v = k / 48
    tube(
        lambda t: skirt(t * 0.792, v + 0.002 * sin(t * 11 + k))[0],
        lambda t: 0.009 * (1 - 0.824 * t),
        shell,
        front,
        9,
        4,
        tex(257 + 48 * sin(k), 331, 17, -31),
    )
oval(
    P(0, -0.069, 0.239),
    R * 0.394,
    -F * 0.491,
    Z * 0.156,
    front,
    shell,
    32,
    19,
    uv(428, 386),
)
oval(
    P(0, -0.536, 0.115),
    R * 0.222,
    -F * 0.151,
    Z * 0.103,
    front,
    group("Sole.1"),
    22,
    10,
    uv(336, 426),
)
# The two blown walls are evaluated around tilted elliptical rings.
rows = [
    (0.361, 0.473, 0.348, -0.051, 0.109),
    (0.332, 0.419, 0.414, -0.051, 0.121),
    (0.283, 0.334, 0.522, -0.047, 0.193),
    (0.203, 0.242, 0.598, -0.053, 0.266),
    (0.103, 0.134, 0.661, -0.092, 0.464),
    (0.068, 0.076, 0.707, -0.118, 0.628),
    (0.079, 0.091, 0.751, -0.149, 0.664),
    (0.171, 0.197, 0.81, -0.197, 0.701),
    (0.243, 0.269, 0.864, -0.271, 0.673),
    (0.267, 0.289, 0.911, -0.321, 0.573),
    (0.248, 0.278, 0.936, -0.333, 0.569),
    (0.166, 0.182, 0.949, -0.337, 0.561),
    (0.002, 0.003, 0.961, -0.342, 0.557),
]


def pane(t, v, inner_side=False):
    a = tau * v
    x, d, z, f, bend = profile(rows, t)
    ripple = 1 + 0.009 * sin(18 * t + 6 * a) + 0.006 * cos(5 * a + 33 * t)
    r = (0.939 if inner_side else 1) * ripple
    p = P(
        r * x * cos(a), f - r * d * cos(bend) * sin(a), z - r * d * sin(bend) * sin(a)
    )
    return p, shell, (t, v)


grid(62, 57, pane, clear)
grid(48, 49, lambda t, v: pane(t, v, True), inner, True)
for t, r, m in [
    (0.747, 0.014, rim),
    (0.778, 0.009, rim),
    (0.81, 0.004, glint),
    (0.719, 0.0023, chalk),
    (0.437, 0.003, rim),
]:
    tube(lambda v: pane(t, v)[0], r, shell, m, 62, 6)
for j in range(24):
    v = (0.376 + 0.265 * rng.random()) if j % 2 else (0.9 + 0.195 * rng.random())
    start = rng.uniform(0.04, 0.824)
    span = min(0.914 - start, rng.uniform(0.039, 0.338))
    tube(
        lambda t: pane(start + span * t, v + 0.011 * sin(t * pi + j))[0],
        lambda t: 0.0034 * sin(pi * t) + 0.0001,
        shell,
        glint if j % 5 == 0 else rim,
        14,
        4,
    )
for j in range(76):
    t = rng.choice([0.118, 0.744]) + rng.uniform(-0.058, 0.067)
    p, _, _ = pane(t, rng.random())
    bead(p, rng.uniform(0.0022, 0.0051), shell, agate if j % 3 == 0 else rim)


# Gold lies under the clear lip and climbs into a narrow funnel.
def bottom(t, v):
    a = tau * v
    f = 0.024 * sin(4 * a + 8 * t) + 0.014 * cos(a * 7 + 11 * t)
    p = fall + P(
        0.315 * t * cos(a), -0.392 * t * sin(a) - 0.026 * t, -0.147 * t + f * t
    )
    return p, group("Lower"), uv(325 - 88 * sin(a) * t, 244 + 33 * t)


def funnel(t, v):
    a = tau * v
    p = (throat + Z * 0.018).lerp(
        pane(0.668 + 0.026 * sin(a), v, True)[0], t * 0.914
    ) + Z * 0.007 * sin(7 * a) * t
    return p, group("Upper"), uv(247 + 55 * t * sin(a), 128 + 9 * cos(a) - 5 * t)


for func in (funnel, bottom):
    grid(19, 42, func, gold if func == funnel else front, True)
    for i in range(243):
        t = rng.uniform(0.063, 0.999) ** 0.742
        v = rng.random()
        p, w, st = func(t, v)
        r = rng.uniform(0.002, 0.0066)
        bead(p, r, w, rng.choice([gold, gold, light, ochre]))
for i in range(14):
    p = throat.lerp(fall, (i + 1) / 15)
    w = group(f"Grain.{i}")
    for k in range(6):
        bead(
            p + P(0.008 * sin(k * 2.39 + i), 0.007 * cos(k * 2.39 + i), 0.002 * k),
            rng.uniform(0.002, 0.0048),
            w,
            light if k % 2 else gold,
        )
oval(first, R * 0.036, -F * 0.038, Z * 0.037, night, group("Midnight"), 14, 10)
bead(first + P(-0.021, 0.009, 0.017), 0.0054, group("Midnight"), silk)
# A thread of bright leaf clings to the equator of the one dark grain.
for axis in (R, F):
    tube(
        lambda t: first + axis * 0.0385 * cos(t * tau) + Z * 0.038 * sin(t * tau),
        0.0043,
        group("Midnight"),
        light,
        19,
        5,
    )


# A puckered orange face between two pairs of flexible tentacles.
def head_skin(t, v):
    a = tau * v
    d, z, r, h = profile(
        [
            (0.242, 0.153, 0.194, 0.139),
            (0.344, 0.184, 0.202, 0.144),
            (0.432, 0.212, 0.171, 0.113),
            (0.513, 0.209, 0.142, 0.096),
            (0.584, 0.193, 0.119, 0.077),
            (0.637, 0.191, 0.087, 0.068),
            (0.662, 0.188, 0.014, 0.032),
        ],
        t,
    )
    f = 1 + 0.028 * sin(14 * a + 39 * t) + 0.024 * cos(17 * a + 21 * t)
    p = P(r * sin(a) * f, d, z + h * cos(a) * f)
    return (
        p,
        mix("Sole.7", "Head", ease(t / 0.449)),
        uv(417 + 91 * t + 12 * sin(a * 2), 381 - 23 * cos(a) + 6 * cos(7 * a)),
    )


grid(26, 31, head_skin, front, True)
for i in range(228):
    p, w, st = head_skin(rng.uniform(0.174, 0.902), rng.random())
    r = rng.uniform(0.003, 0.01)
    oval(p, R * r, -F * r * 1.244, Z * r, front, w, 6, 4, st)
oval(P(0, 0.638, 0.173), R * 0.067, -F * 0.027, Z * 0.044, rust, skull, 15, 10)
for i in range(27):
    a = tau * i / 27
    p = P(0.065 * cos(a), 0.649, 0.173 + 0.047 * sin(a))
    tube(
        lambda t: p
        + P(
            cos(a) * (0.019 - 0.051 * t),
            0.015 * sin(t * pi),
            sin(a) * (0.022 - 0.043 * t),
        ),
        lambda t: 0.009 * (0.581 + sin(pi * t)),
        skull,
        front,
        6,
        4,
        tex(528, 431, 19, 15),
    )
for s in sides:
    root = muzzle + P(s * 0.083, 0.009, 0.021)
    w = group(f"Eye.{s}")
    aim = P(s * 0.166, 0.208, 0.186)

    def stalk(t):
        return root + aim * t + P(s * 0.018 * sin(pi * t), 0, -0.01 * sin(pi * t))

    tube(
        stalk,
        lambda t: 0.058 * (1 - t) ** 4 + 0.011 + 0.006 * t * t,
        w,
        front,
        24,
        10,
        tex(553, 376, 14, 18),
    )
    for i in range(8):
        a = tau * i / 8
        tube(
            lambda t: stalk(t)
            + P(
                cos(a) * (0.013 + 0.052 * (1 - t) ** 4),
                sin(a) * 0.013,
                sin(a) * (0.011 + 0.041 * (1 - t) ** 4),
            ),
            lambda t: 0.004 * (1 - 0.792 * t),
            w,
            front,
            12,
            4,
            tex(512, 391, 27, 13),
        )
    p = stalk(1)
    d = P(s * 0.279, 0.897, 0.286).normalized()
    x = d.cross(Z).normalized()
    u = x.cross(d).normalized()
    oval(p, x * 0.027, d * 0.034, u * 0.026, front, w, 18, 12, uv(604, 283))
    oval(p + d * 0.017, x * 0.023, d * 0.019, u * 0.023, ochre, w, 16, 10)
    oval(p + d * 0.029, x * 0.019, d * 0.013, u * 0.018, black, w, 15, 9)
    bead(p + d * 0.041 + x * 0.006 + u * 0.005, 0.0048, w, silk)
    tube(
        lambda t: p + d * 0.032 + x * 0.02 * cos(t * tau) + u * 0.02 * sin(t * tau),
        0.0026,
        w,
        glint,
        23,
        4,
    )
    root = muzzle + P(s * 0.067, 0.007, -0.029)
    w = group(f"Probe.{s}")

    def probe(t):
        return root + P(
            s * 0.114 * t + 0.011 * s * sin(t * pi), 0.155 * t, -0.104 * t * t
        )

    tube(
        probe,
        lambda t: 0.031 * (1 - t) ** 2 + 0.006,
        w,
        front,
        16,
        9,
        tex(533, 401, 17, 39),
    )
    bead(probe(1), 0.0081, w, ochre)
glass.finish("Grainshell")
counts = dict(Idle=108, Move=42, Attack=66, Hit=20, Victory=80, Yield=68)


def pose(name, t, phase, key, beat):
    f = round(t * counts[name])
    calm = name == "Idle"
    creep = name == "Move"
    watch = beat("Idle", 0.115, 0.356, 0.429, 0.81)
    cock = beat("Attack", 0.018, 0.307, 0.394, 0.552)
    release = beat("Attack", 0.421, 39 / 66, 39 / 66, 0.839)
    surge = beat("Attack", 0.436, 0.536, 0.611, 0.761)
    draw = beat("Attack", 0.633, 0.806, 0.853, 1)
    flinch = beat("Hit", 0, 0.179, 0.267, 0.638)
    rebound = beat("Hit", 0.194, 0.519, 0.577, 1)
    rise = beat("Victory", 0.039, 0.382, 0.771, 0.974)
    fan = beat("Victory", 0.247, 0.445, 0.552, 0.818)
    fold = beat("Yield", 0.067, 0.514)
    lean = beat("Yield", 0.34, 0.946)
    key(
        "Root",
        Q(),
        F * (1.758 * release - 0.173 * cock + 0.109 * draw - 0.129 * flinch),
    )

    def scale(n, x, y, z):
        b = rig.pose.bones[n]
        b.scale = (x, y, z)
        b.keyframe_insert("scale", frame=f)

    # Adhesion moves from tail to head in waves. At rest the lip probes first.
    for i in range(9):
        n = f"Sole.{i}"
        w = sin(phase * 2 - i * 0.934) * creep
        pulse = cos(phase - i * 0.711) * calm
        flex = release * sin(phase * 3 - i * 0.422) + draw * sin(phase * 2 - i * 0.577)
        scale(
            n,
            1 + 0.053 * w + 0.089 * cock - 0.051 * flex + 0.116 * fold,
            1
            + 0.146 * w
            + 0.038 * pulse
            - 0.159 * cock
            - 0.109 * flex
            + 0.097 * rise
            - 0.187 * flinch
            - 0.243 * fold,
            1,
        )
        key(
            n,
            Q(),
            P(
                0.015 * w + 0.009 * pulse + 0.016 * flex,
                0.062 * creep * cos(phase * 2 - i * 0.934)
                + 0.051 * flex
                + 0.027 * (4 - i) * cock
                - 0.013 * (4 - i) * surge
                + 0.019 * (4 - i) * fold,
                0,
            ),
        )
    yaw = (
        0.123 * watch
        + 0.087 * creep * sin(phase)
        + 0.042 * cock
        - 0.191 * flinch
        + 0.126 * rebound
        + 0.176 * rise * sin(phase * 2)
        - 0.187 * fold
    )
    headturn = Q(Z, yaw) @ Q(
        R,
        -0.124 * watch
        + 0.052 * creep * sin(phase * 2)
        + 0.127 * cock
        - 0.092 * surge
        - 0.181 * flinch
        + 0.083 * rebound
        - 0.362 * rise
        + 0.159 * fold,
    )
    key(
        "Head",
        headturn,
        P(
            0.024 * watch - 0.023 * flinch,
            -0.091 * cock
            + 0.103 * surge
            + 0.024 * creep * cos(2 * phase)
            - 0.092 * flinch
            - 0.131 * fold,
            0.009 * calm * sin(phase)
            - 0.019 * cock
            + 0.013 * surge
            + 0.055 * rise
            - 0.032 * fold,
        ),
    )
    for s in sides:
        swivel = s * (
            0.191 * calm * sin(phase * 2 + s)
            + 0.214 * creep * cos(phase * 2 + s)
            + 0.494 * cock
            - 0.695 * surge
            + 0.361 * draw
            + 0.463 * flinch
            - 0.24 * rebound
            + 0.51 * fan
            + 0.91 * fold
        )
        pitch = (
            0.109 * calm * sin(phase * 3 + s)
            + 0.134 * creep * cos(phase * 2 + s)
            - 0.196 * cock
            + 0.424 * surge
            - 0.249 * flinch
            - 0.237 * fan
            + 0.261 * fold
        )
        key(f"Eye.{s}", Q(Z, swivel) @ Q(R, pitch))
        key(
            f"Probe.{s}",
            Q(
                Z,
                s
                * (
                    0.22 * sin(phase * 2 + s) * calm
                    + 0.28 * creep * cos(phase + s)
                    - 0.21 * release
                    + 0.46 * flinch
                    + 0.21 * fan
                    + 0.419 * fold
                ),
            )
            @ Q(R, -0.201 * cock - 0.154 * surge - 0.283 * fold - 0.222 * flinch),
        )
    tip = (
        0.042 * calm * sin(phase)
        + 0.049 * creep * sin(phase * 2)
        - 0.119 * cock
        + 0.207 * surge
        - 0.073 * draw
        - 0.201 * flinch
        + 0.157 * rebound
        + 0.417 * rise
        - 0.297 * lean
    )
    roll = (
        0.046 * watch
        + 0.081 * creep * cos(phase)
        + 0.114 * cock
        - 0.042 * surge
        + 0.197 * flinch
        - 0.119 * rebound
        + 0.137 * rise * sin(phase * 3)
        + 0.421 * lean
    )
    shift = P(
        0.033 * watch - 0.028 * creep * sin(phase) - 0.058 * flinch - 0.071 * lean,
        0.037 * creep * cos(2 * phase)
        - 0.027 * cock
        + 0.074 * surge
        - 0.064 * flinch
        - 0.052 * lean,
        0.011 * calm * sin(phase * 2)
        - 0.029 * cock
        + 0.026 * surge
        + 0.041 * flinch
        + 0.057 * rise
        + 0.105 * lean,
    )
    tilt = Q(F, roll) @ Q(R, tip)
    key("Shell", tilt, shift)
    key("Upper", Q(R, -0.188 * tip) @ Q(F, -0.159 * roll))
    key(
        "Lower",
        Q(F, -0.056 * roll),
        Z * (0.004 * sin(2 * phase) + 0.009 * surge - 0.013 * rise),
    )
    # Recycle the tiny grains only once they are buried in the lower pile.
    for i in range(14):
        p = throat.lerp(fall, (i + 1) / 15)
        q = (i / 14 + t * (3 if name in ("Attack", "Victory") else 2)) % 1
        u = q**1.31
        dst = (throat + Z * 0.047).lerp(fall - Z * 0.026, u) + P(
            0.006 * sin(i * 3 + 7 * u), 0.017 * sin(pi * u), 0
        )
        size = 0.004 + ease(min(q, 1 - q) * 8)
        n = f"Grain.{i}"
        scale(n, size, size, size)
        key(n, Q(), dst - p)
    # The unique dark grain slides into the throat on 26, falls through on
    # 27–36, then disappears under the pile before its return to the top.
    if name == "Attack":
        pass_throat = beat("Attack", 0.059, 26 / 66, 0.871, 0.983)
        sink = beat("Attack", 26 / 66, 36 / 66, 0.81, 0.864)
        target = (
            first.lerp(throat, pass_throat) + R * 0.045 * sin(pi * pass_throat)
        ).lerp(fall - Z * 0.044, sink)
        size = 1 - 0.999 * beat("Attack", 0.544, 0.583, 0.982, 1)
    else:
        target = first + P(
            0.012 * sin(phase),
            0.008 * cos(phase),
            0.009 * sin(phase * 2) + 0.009 * rise,
        )
        size = 1
    scale("Midnight", size, size, size)
    key("Midnight", Q(F, phase * 2), target - first)


bake(rig, tuple(counts.values()), pose)
