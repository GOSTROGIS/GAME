"""Stone Soprano • Hollow Abbey. Blender 4.3 -- model.glb."""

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
    "Stone Soprano", bpy.data.armatures.new("Pitch and Echo")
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
rng = random.Random(8732)
rand = rng.uniform
root = V((0, 0, 1.247))
bones["Root"].head = root
bones["Root"].tail = root + 0.188 * Z
head = root + 0.086 * Z
pin = root + 0.162 * X + 0.356 * F - 0.073 * Z
point = pin + F * 0.791 - 0.112 * Z
joint("Head", head, head + 0.286 * F, "Root")
joint("Pin", pin, point, "Head")
joint("Needle", point, point + 0.066 * F, "Pin")
paths = {
    "Hinge.-1": (V((-0.122, 0.084, 1.801)), 0.619, 0.627, 0.116, 3.244, 0.348),
    "Hinge.1": (V((0.106, -0.076, 0.708)), 0.581, 0.611, 3.476, 6.554, -0.324),
    "Tine.0": (V((0.319, 0.017, 1.943)), 0.193, 0.264, -0.873, 1.602, -0.116),
    "Tine.1": (V((-0.434, 0.154, 1.133)), 0.337, 0.417, 2.159, 4.408, 0.113),
    "Tine.2": (V((0.337, 0.194, 1.128)), 0.385, 0.516, -1.413, 1.297, 0.084),
    "Tine.3": (V((-0.163, -0.143, 0.878)), 0.411, 0.378, 2.541, 4.568, -0.278),
    "Tine.4": (V((0.117, 0.186, 0.691)), 0.358, 0.38, -1.139, 0.632, 0.168),
    "Tine.5": (V((-0.217, 0.034, 0.849)), 0.456, 0.549, 3.393, 5.199, 0.317),
}
for n, (p, rx, rz, a, b, k) in paths.items():
    joint(n, p, p + 0.161 * Y, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Choir basalt",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/echo-choir/stone-soprano-v1.png",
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
chalk = finish("Crazing", (0.371, 0.316, 0.248), 0.511, 0.251)
black = finish("Void", (0.009, 0.007, 0.011), 0.143, 0.632)
brass = finish("Moon brass", (0.391, 0.239, 0.117), 0.716, 0.294)
violet = finish("Banded flint", (0.099, 0.069, 0.113), 0.416, 0.329)
ink = finish("Pitch", (0.671, 0.384, 0.921), 0.269, 0.221, 1.746)
ink.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.671,
    0.384,
    0.921,
    1,
)
shell = finish("Weathered basalt", (0.053, 0.046, 0.069), 0.274, 0.53)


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


# Star-shaped interior contours around the waist of the paired sound holes.
# Both openings continue through a common throat to a second flared lip.
def mouth(a):
    u = sin(a)
    r = 0.037 + 0.079 * abs(u) ** 1.51
    return head + V((r * cos(a) * (1 + 0.526 * abs(u)) - 0.064 * u, 0, 0.395 * u))


def border(a):
    s = sin(a)
    d = 0.34 + 0.099 * cos(a) + 0.086 * s
    return head + V(
        (d * cos(a) - 0.136 * s - 0.057 * s**3 - 0.053, 0.028 * sin(3 * a), 0.787 * s)
    )


def shellpoint(t, a, s):
    p = mouth(a).lerp(border(a), t)
    v = 0.009 * cos(47 * a + 0.071 * sin(7 * a)) + 0.006 * sin(17 * a + 4 * t)
    d = (0.219 + 0.146 * sin(t * pi) - 0.174 * t * t) * (1 - 0.141 * sin(a) + v)
    return p + s * d * Y + 0.008 * sin(32 * a) * sin(t * pi) * X


def shelluv(t, a):
    return uv(228 + 62 * cos(a) * t - 17 * sin(a), 314 - (92 + 71 * t) * sin(a))


for s in sides:
    grid(
        39,
        132,
        lambda t, v: (shellpoint(t, tau * v, s), H, shelluv(t, tau * v)),
        panel,
        s < 0,
    )
    tube(lambda t: shellpoint(1, t * tau, s), 0.012, H, brass, 114, 6)
    tube(lambda t: shellpoint(0.006, t * tau, s), 0.009, H, black, 114, 6)
    for j in range(39):
        a = j * tau / 39
        length = rand(0.256, 0.917)
        tube(
            lambda t: shellpoint(t * length + 0.041, a + 0.021 * sin(37 * t + j), s)
            + 0.002 * s * Y,
            lambda t: 0.0018 * (1.08 - t),
            H,
            chalk if j % 3 else violet,
            19,
            4,
        )


# Finish the return surface inside the shared acoustic chamber.
def throat(t, v):
    a = tau * v
    q = shellpoint(0, a, -1).lerp(shellpoint(0, a, 1), t)
    p = mouth(a)
    return q + 0.041 * sin(t * pi) * V((cos(a), 0, sin(a))), H, (v, t)


grid(24, 129, throat, black, True)
grid(
    5,
    131,
    lambda t, v: (
        shellpoint(1, tau * v, -1).lerp(shellpoint(1, tau * v, 1), t),
        H,
        (v, t),
    ),
    violet,
)
for j in range(4):
    tube(lambda t: throat(0.126 + 0.242 * j, t)[0], 0.003, H, violet, 97, 4)
# The front socket draws the ribs into a tighter fan below the openings
p = pin + 0.015 * Y
oval(p, 0.093 * X, 0.118 * Y, 0.104 * Z, black, H, 26, 18)
ring(pin + 0.084 * F, 0.078 * X, 0.083 * Z, 0.012, H, brass, 34, 7)
for j in range(26):
    a = -1.687 + 3.233 * j / 25
    d = X * cos(a) + Z * sin(a)
    q = shellpoint(0.813, a, -1)
    arc(
        [pin + 0.049 * F + 0.067 * d, pin + 0.176 * d + 0.022 * Y, q],
        lambda t: 0.004 * (1.11 - t),
        H,
        brass if j % 4 == 0 else shell,
        14,
        5,
    )

for i, (name, (center, rx, rz, start, end, k)) in enumerate(paths.items()):
    w = group(name)

    # Broken crescents twist across the depth of the shell.
    def curve(t):
        a = start + t * (end - start)
        return center + V(
            (rx * cos(a), k * sin(a + 0.81) + 0.089 * cos(4 * t + i), rz * sin(a))
        )

    def crescent(t, v):
        a = start + t * (end - start)
        s = tau * v
        d = V((cos(a), 0, sin(a)))
        width = (0.061 + 0.014 * sin(17 * t + i) + 0.006 * cos(14 * s + 7 * t)) * sin(
            pi * t
        ) ** 0.788
        return (
            curve(t) + width * (d * cos(s) + 1.322 * Y * sin(s)),
            w,
            uv(227 + 43 * cos(s), 151 + 76 * t),
        )

    grid(57, 15, crescent, panel)
    for u in [0.253, 0.705]:
        tube(
            lambda t: crescent(t, u)[0],
            lambda t: 0.006 * sin(pi * t) + 0.0003,
            w,
            brass,
            54,
            5,
        )
    for j in range(14):
        t = (j + 0.537) / 14
        a = start + t * (end - start)
        p = curve(t)
        d = V((cos(a), 0, sin(a)))
        for h in sides:
            p0 = crescent(t, 0.5 if h < 0 else 0)[0]
            arc(
                [p0, p0 + 0.028 * h * d, p0 + rand(0.031, 0.066) * h * d + 0.024 * Y],
                lambda u: 0.008 * (1.03 - u),
                w,
                shell,
                6,
                4,
            )
    if i in [0, 1, 3, 5, 6]:
        p = curve(0.5)
        q = V((cos((start + end) / 2), 0, sin((start + end) / 2)))
        p -= 0.034 * q
        oval(p, 0.069 * X, 0.071 * Y, 0.088 * Z, panel, w, 17, 11, uv(327, 554))
        for j in [-0.042, 0.043]:
            ring(p + j * Z, 0.064 * X, 0.064 * Y, 0.005, w, brass)
        arc([p + 0.057 * Z, p + 0.118 * Z], 0.027, w, brass)
        ring(p + 0.117 * Z, 0.036 * X, 0.036 * Y, 0.008, w, brass)
        for j in range(8):
            a = tau * j / 8
            arc(
                [p - 0.068 * Z, p + 0.069 * (X * cos(a) + Y * sin(a)), p + 0.069 * Z],
                0.0027,
                w,
                violet,
                9,
                5,
            )

w = group("Pin")
axis = (point - pin).normalized()
tube(lambda t: pin.lerp(point, t), lambda t: 0.036 * (1 - t) + 0.003, w, brass, 33, 12)
for j in range(6):

    def flute(t):
        a = j * tau / 6 + 0.617 * t
        return pin.lerp(point, t) + 0.033 * (1 - t) * (
            X * cos(a) + axis.cross(X) * sin(a)
        )

    tube(flute, lambda t: 0.007 * (1.056 - t), w, chalk, 26, 5)
for i in range(12):
    ring(
        pin + 0.061 * i * axis,
        (0.041 - 0.0025 * i) * X,
        (0.041 - 0.0025 * i) * axis.cross(X),
        0.003,
        w,
        violet,
    )
oval(point, 0.013 * X, 0.023 * Y, 0.013 * Z, ink, group("Needle"))
mesh.finish("Pitch and Echo")
counts = dict(Idle=126, Move=48, Attack=94, Hit=32, Victory=122, Yield=96)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    walk = float(name == "Move")
    hum = beat("Idle", 0.066, 0.281, 0.536, 0.903)
    fold = cue(2, 22, 26, 39)
    sing = cue(18, 34, 47, 66)
    pierce = cue(31, 45, 48, 67)
    recover = cue(51, 66, 78, 91)
    hit = beat("Hit", 0.017, 0.168, 0.262, 0.594)
    back = beat("Hit", 0.237, 0.521, 0.617, 0.948)
    anthem = beat("Victory", 0.049, 0.331, 0.611, 0.977)
    tremor = beat("Victory", 0.213, 0.419, 0.526, 0.843)
    sink = beat("Yield", 0.039, 0.675)
    drop = beat("Yield", 0.333, 0.954)
    shift = V(
        (
            0.024 * sin(p)
            + 0.048 * walk * cos(p)
            + 0.071 * fold
            - 0.086 * pierce
            - 0.131 * hit,
            0.024 * cos(p)
            + 0.104 * fold
            - 0.827 * pierce
            + 0.111 * recover
            + 0.118 * hit
            - 0.023 * sink,
            0.159
            + 0.043 * cos(2 * p)
            + 0.061 * walk * sin(2 * p)
            - 0.039 * fold
            + 0.068 * sing
            + 0.031 * pierce
            - 0.079 * hit
            + 0.192 * anthem
            + 0.029 * sink,
        )
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(
            Z,
            (
                0.069 * sin(p)
                + 0.119 * walk
                + 0.217 * hum
                - 0.233 * fold
                + 0.277 * hit
                + 0.427 * anthem
                - 0.131 * drop
            )
            * (1 - pierce),
        )
        @ Q(
            Y,
            (
                0.091 * cos(p)
                + 0.318 * fold
                - 0.261 * sing
                - 0.269 * hit
                + 0.319 * back
                + 0.681 * anthem
                + 0.663 * drop
            )
            * (1 - pierce),
        ),
    )
    key(
        "Pin",
        Q(
            Y,
            0.113 * sin(2 * p)
            - 0.126 * walk
            - 0.719 * fold
            + 0.816 * sing
            + 0.322 * hit
            + 0.644 * anthem,
        ),
        axis
        * (
            0.017 * sin(3 * p)
            - 0.133 * fold
            + 0.261 * pierce
            - 0.073 * hit
            + 0.118 * anthem
            - 0.237 * drop
        ),
    )
    key("Needle", Q())
    for i, (n, (c, rx, rz, a, b, k)) in enumerate(paths.items()):
        side = -1 if i % 2 else 1
        move = (
            0.069 * sin(p + 2 * i)
            + 0.106 * walk * cos(2 * p + i)
            - 0.164 * fold
            + 0.233 * sing
            + 0.138 * recover
            + 0.264 * hit
            - 0.174 * back
            + 0.283 * anthem
            + 0.136 * tremor * sin(4 * p)
            - 0.156 * drop
        )
        key(
            n,
            Q(Y, side * move)
            @ Q(
                Z,
                0.107 * cos(p + i)
                - 0.187 * walk
                + 0.163 * fold
                - 0.223 * sing
                + 0.193 * hit
                + 0.186 * anthem
                - 0.171 * drop,
            ),
            side
            * Y
            * (0.047 * sin(2 * p) + 0.144 * sing - 0.098 * hit + 0.169 * anthem),
        )


bake(rig, tuple(counts.values()), pose)
