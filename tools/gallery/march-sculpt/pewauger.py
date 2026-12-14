"""Pew Auger • Choirstall Carvers. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake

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
    "Pew Auger",
    bpy.data.armatures.new("Bench borer"),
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
rng = random.Random(7721)
rand = rng.uniform


def pt(x, d, z):
    return X * x + F * d + Z * z


root = pt(0, 0, 0.713)
bones["Root"].head = root
bones["Root"].tail = root + 0.179 * Z
head = pt(0, 0.695, 0.746)
joint("Head", head, head + 0.13 * Z, "Root")
nose = head + pt(0, 0.176, 0.083)
joint("Spindle", nose, nose + 0.277 * F + 0.167 * Z, "Head")
legs = {}
for s in sides:
    joint(f"Cover.{s}", root + 0.209 * Z, root + 0.209 * Z + 0.155 * s * X, "Root")
    a = head + pt(s * 0.132, 0.166, -0.064)
    joint(f"Mandible.{s}", a, a + F * 0.173, "Head")
    joint(f"Antenna.{s}", a + 0.117 * Z, a + 0.117 * Z + 0.111 * s * X, "Head")
    for j in range(3):
        n = f"Coxa.{s}.{j}"
        a = pt(s * 0.265, 0.411 - 0.386 * j, 0.564)
        k = pt(
            s * (0.706 - 0.052 * abs(j - 1)),
            0.706 - 0.706 * j,
            0.706 - 0.127 * abs(j - 1),
        )
        f = pt(s * 0.916, 0.911 - 0.958 * j, 0.064)
        legs[n] = a, k, f, s, j
        joint(n, a, k, "Root")
        joint(n + ".Shin", k, f, n)
        joint(n + ".Hook", f, f + 0.103 * s * X, n + ".Shin")

mesh.sculpt()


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


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def weight(w):
    return group(w) if isinstance(w, str) else w


def oval(p, x, y, z, m, w, *args):
    mesh.oval(p, x, y, z, m, weight(w), *args)


def tube(fn, r, w, m, *args):
    mesh.tube(fn, r, weight(w), m, *args)


H = "Head"
T = "Root"
oak = mesh.front = finish("Pew oak", (0.136, 0.046, 0.018), 0.11, 0.517)
horn = finish("Burnished horn", (0.258, 0.13, 0.057), 0.642, 0.327)
black = finish("Borer black", (0.023, 0.012, 0.009), 0.39, 0.329)
chips = finish("Pale shavings", (0.544, 0.318, 0.146), 0.033, 0.839)
grain = finish("Bench grain", (0.057, 0.021, 0.011), 0.218, 0.577)
wax = finish("Pew wax", (0.471, 0.257, 0.071), 0.583, 0.349)


def shaving(o, w, r, a):
    def curve(t, v):
        q = t * tau * 1.42
        x = X * cos(a) + Y * sin(a)
        return (
            o
            + x * (r * (1 - 0.497 * t) * sin(q))
            + Z * r * ((1 - 0.497 * t) * cos(q) - 1.18 - 0.9 * t)
            + Z.cross(x) * (v - 0.5) * r * 0.63 * (1 - 0.72 * t)
        )

    grid(31, 3, lambda t, v: (curve(t, v), group(w), (v, t)), chips)


oval(root - 0.364 * F, 0.429 * X, 0.681 * Y, 0.315 * Z, black, T, 34, 22)
oval(root + 0.294 * F, 0.396 * X, 0.351 * Y, 0.338 * Z, oak, T, 32, 25)
oval(head, 0.294 * X, 0.28 * Y, 0.229 * Z, grain, H, 29, 22)
for s in sides:
    w = f"Cover.{s}"

    def wing(t, v):
        a = 0.032 + 1.896 * v
        r = 0.501 * sin(pi * (0.089 + 0.904 * t)) ** 0.388
        return root + pt(s * r * sin(a), 0.086 - 1.168 * t, r * 0.856 * cos(a) + 0.01)

    grid(44, 32, lambda t, v: (wing(t, v), group(w), (t, v)), oak, s > 0)
    for j in range(52):
        v = (j + 0.413) / 52
        amp = rand(0.003, 0.021)
        tube(
            lambda t: wing(t, v + amp * sin(13 * t + j * 0.14) + 0.005 * cos(t * 33)),
            rand(0.0016, 0.004),
            w,
            grain if j % 6 else horn,
            36,
            4,
        )
    for v in (0.013, 0.773, 0.971):
        tube(lambda t: wing(t, v), 0.012, w, horn, 36)
    for t in (0.02, 0.092, 0.873):
        tube(lambda v: wing(t, v), 0.011, w, horn, 34)

    # Each wing carries a gilt fern and a scroll of curled leaves.
    def inlay(t, v):
        return wing(t, v) + pt(0.009 * s, 0, 0.006)

    tube(
        lambda t: inlay(0.18 + 0.581 * t, 0.517 + 0.054 * sin(t * tau)),
        0.007,
        w,
        wax,
        34,
    )
    for k in range(8):
        t = 0.202 + 0.063 * k
        v = 0.517 + 0.054 * sin((t - 0.18) / 0.581 * tau)
        for d in sides:
            tube(
                lambda u: inlay(
                    t + 0.078 * u + 0.013 * cos(4 * u),
                    v + d * (0.094 * u + 0.046 * sin(2.4 * u)),
                ),
                lambda u: 0.004 + 0.011 * sin(pi * u),
                w,
                wax,
                16,
                6,
            )
    for j in range(4):
        u = wing(0.218 + j * 0.192, 0.921)
        shaving(u, w, 0.061, 0.971 * j)
    e = head + pt(s * 0.23, 0.147, 0.024)
    oval(e, X * 0.049, Y * 0.062, Z * 0.058, black, H, 21, 14)
    for i in range(4):
        for j in range(3):
            u = e + pt(s * (0.032 + j * 0.006), 0.044 - 0.013 * j, (i - 1.5) * 0.016)
            oval(u, X * 0.007, Y * 0.009, Z * 0.008, horn, H, 6, 4)
    for j in range(23):
        a = -1.35 + 0.131 * j
        tube(
            lambda t: root
            + 0.294 * F
            + pt(
                s * 0.398 * cos(a) * sin(t * pi),
                0.353 * cos(t * pi),
                0.34 * sin(a) * sin(t * pi),
            ),
            0.003,
            T,
            grain,
            23,
            5,
        )
# Radiating flute cuts and a gilt edge around the collar.
for j in range(33):
    a = tau * j / 33

    def cut(t):
        return head + pt(
            0.295 * sin(a) * sin(t * pi),
            0.282 * cos(t * pi),
            0.231 * cos(a) * sin(t * pi),
        )

    tube(cut, 0.003, H, oak if j % 5 else horn, 21, 5)
ring(root + 0.413 * F, 0.375 * X, 0.322 * Z, 0.008, T, horn, 45, 6)
for i in range(37):
    a = i * tau / 37
    oval(
        root + pt(0.375 * cos(a), 0.414, 0.322 * sin(a)),
        X * 0.011,
        Y * 0.009,
        Z * 0.011,
        wax,
        T,
        7,
        4,
    )

for s in sides:
    a = head + pt(s * 0.132, 0.166, -0.064)
    n = f"Mandible.{s}"

    def claw(t):
        return a + pt(
            s * 0.092 * sin(pi * t), 0.336 * t, -0.101 * sin(pi * t) - 0.077 * t
        )

    tube(claw, lambda t: 0.069 * (1 - 0.994 * t * t), n, grain, 25, 11)
    for j in range(6):
        u = claw(0.29 + 0.106 * j)
        tube(
            lambda t: u - t * (0.124 * s * X + 0.032 * F),
            lambda t: 0.023 * (1 - t),
            n,
            horn,
            5,
        )
    n = f"Antenna.{s}"

    def feel(t):
        return (
            a
            + 0.117 * Z
            + pt(0.438 * s * t, 0.271 * t, 0.186 * sin(pi * t) - 0.084 * t)
        )

    tube(feel, lambda t: 0.021 - 0.017 * t, n, grain, 26)
    for j in range(12):
        p = feel(0.314 + j * 0.056)
        arc(
            [p, p + 0.041 * Z, p + 0.071 * Z + s * 0.033 * X],
            lambda t: 0.011 * (1 - t),
            n,
            horn,
        )
# A recessed groove and broad helical crest share the taper of the central horn.
axis = (0.277 * F + 0.167 * Z).normalized()
normal = axis.cross(X)


def spiral(t, a):
    return (
        nose + 0.991 * t * axis + (0.129 - 0.126 * t) * (X * cos(a) + normal * sin(a))
    )


grid(76, 29, lambda t, v: (spiral(t, v * tau), group("Spindle"), (v, t)), grain)


def thread(t, v):
    a = 7 * tau * t
    return (
        spiral(t, a)
        + (0.078 - 0.077 * t) * v * (X * cos(a) + normal * sin(a))
        - 0.049 * v * axis
    )


grid(158, 5, lambda t, v: (thread(t, v), group("Spindle"), (v, t)), horn)
tube(lambda t: thread(t, 1), lambda t: 0.009 - 0.008 * t, "Spindle", wax, 161, 5)
for n, (a, k, f, s, j) in legs.items():
    h = n + ".Shin"
    foot = n + ".Hook"
    oval(k, 0.071 * X, 0.071 * Y, 0.071 * Z, horn, h)
    arc(
        [a, (a + k) * 0.5 + 0.034 * Z, k],
        lambda t: 0.059 + 0.034 * sin(pi * t),
        n,
        oak,
        21,
        12,
    )
    for i in range(5):
        d = 0.069 * (cos(i * 1.215) * Y + sin(i * 1.215) * Z)
        shaving(k + d, h, rand(0.056, 0.087), i + 0.16 * j)

    def shin(t):
        return k.lerp(f, t) + 0.062 * X * s * sin(pi * t)

    tube(shin, lambda t: 0.057 - 0.024 * t, h, grain, 21, 11)
    for i in range(8):
        u = shin(0.071 + i * 0.115)
        arc([u, u + 0.077 * s * X + 0.036 * Z], lambda t: 0.027 * (1 - t), h, horn)
    oval(f, 0.053 * X, 0.059 * Y, 0.044 * Z, black, foot)
    for i in (-1, 0, 1):
        arc(
            [
                f,
                f + s * 0.071 * X + 0.041 * i * F,
                f + 0.098 * s * X + 0.071 * i * F - 0.056 * Z,
            ],
            lambda t: 0.018 * (1 - t),
            foot,
            horn,
        )

mesh.finish("The choir in oak")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    show = beat("Attack", 0.037, 0.227, 0.318, 0.517)
    bore = beat("Attack", 0.25, 0.5, 0.501, 0.84)
    hit = beat("Hit", 0, 0.224, 0.301, 0.839)
    win = beat("Victory", 0.101, 0.394, 0.678, 0.975)
    fall = beat("Yield", 0.068, 0.911)
    pace = float(name == "Move")
    advance = 0.347 * bore - 0.128 * show - 0.127 * hit
    shift = F * advance + Z * (
        0.021 * sin(p)
        + 0.031 * pace * cos(2 * p)
        - 0.295 * fall
        + 0.067 * win
        - 0.039 * bore
    )
    key("Root", Q(Z, 0), shift)
    key(
        "Head",
        Q(X, 0.076 * sin(p) - 0.312 * show + 0.511 * bore + 0.287 * fall - 0.181 * win)
        @ Q(Z, 0.137 * hit + 0.046 * pace * cos(p)),
    )
    key(
        "Spindle",
        Q(axis, p + tau * 4 * min(1, max(0, (t - 0.17) * 1.57)) * (name == "Attack")),
        axis * (0.249 * bore + 0.026 * sin(p)),
    )
    for s in sides:
        key(
            f"Mandible.{s}",
            Q(
                Z,
                s
                * (
                    0.08 * cos(p)
                    + 0.527 * show
                    - 0.14 * bore
                    + 0.251 * hit
                    + 0.183 * win
                ),
            ),
        )
        key(
            f"Antenna.{s}",
            Q(Z, s * (0.177 * sin(2 * p + s) + 0.412 * bore + 0.349 * fall)),
        )
        key(
            f"Cover.{s}",
            Q(
                Y,
                -s
                * (
                    0.041
                    + 0.029 * cos(p * 2)
                    + 0.307 * show
                    + 0.216 * hit
                    + 0.463 * win
                    + 0.137 * fall
                ),
            ),
        )
    for n, (a, k, f, s, j) in legs.items():
        phase = p + (pi if s * (-1) ** j < 0 else 0)
        lift = max(0, sin(phase)) ** 2
        goal = (
            f
            + F * (0.724 * advance - 0.183 * pace * cos(phase))
            + Z * (0.14 * pace * lift + 0.141 * show * (j == 0))
        )
        up, down, slip = solve(a, k, f, a + shift, goal, s * X + Z)
        key(n, up, slip)
        key(n + ".Shin", up.inverted() @ down)
        key(n + ".Hook", down.inverted() @ Q(X, lift * 0.174 * pace))


bake(rig, tuple(counts.values()), pose)
