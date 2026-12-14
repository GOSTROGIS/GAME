"""Keelseed • Keel Orchard. Blender 4.3 -- model.glb."""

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
    "Keelseed",
    bpy.data.armatures.new("Hull sprout"),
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


def pt(x, d, h):
    return x * X + d * F + h * Z


root = pt(0, 0, 0.766)
bones["Root"].head = root
bones["Root"].tail = root + 0.17 * Z
bud = pt(0, 0.347, 0.926)
joint("Head", bud, bud + 0.181 * Z, "Root")
legs = {}
for s in sides:
    a = pt(0, -0.847, 0.872)
    joint(f"Valve.{s}", a, a + 0.154 * Z, "Root")
    joint(f"Leaf.{s}", bud, bud + 0.112 * s * X, "Head")
    for i in range(3):
        w = f"Rootlet.{s}.{i}"
        a = pt(s * 0.239, 0.452 - 0.43 * i, 0.587)
        k = pt(s * 0.52, 0.617 - 0.613 * i, 0.369)
        f = pt(s * 0.637, 0.766 - 0.773 * i, 0.116)
        legs[w] = a, k, f, s, i
        joint(w, a, k, "Root")
        joint(w + ".Root", k, f, w)
        joint(w + ".Fan", f, f + 0.09 * s * X, w + ".Root")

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
cedar = mesh.front = finish("Clinker pine", (0.172, 0.117, 0.062), 0.122, 0.738)
seam = finish("Hull seam", (0.364, 0.219, 0.094), 0.24, 0.621)
oak = finish("Tarred oak", (0.041, 0.032, 0.024), 0.098, 0.738)
nail = finish("Ship nail", (0.183, 0.206, 0.169), 0.613, 0.491)
milk = finish("Silk root", (0.556, 0.441, 0.287), 0.047, 0.634)
seed = finish("Pearl seed", (0.493, 0.038, 0.024), 0.218, 0.293)


# The two clinker shells close along a sprung sheer. Each strake overlaps its neighbour.
def hull(t, v, s):
    a = pi * (v - 0.5)
    r = sin(pi * t) ** 0.739
    return pt(
        0.466 * sin(a) * r,
        1.948 * t - 0.942,
        0.891 + 0.139 * t**4 + s * 0.424 * r * cos(a),
    )


for s in sides:
    w = f"Valve.{s}"
    for j in range(12):

        def plank(t, v):
            a = (v * 1.083 + j) / 12
            return hull(t, a, s) + (0.018 * v) * pt(
                sin(pi * (a - 0.5)), 0, s * cos(pi * (a - 0.5))
            )

        grid(
            38,
            5,
            lambda t, v: (plank(t, v), group(w), (t, v)),
            cedar if j % 3 else seam,
            s > 0,
        )
        tube(lambda t: plank(t, 0.997), 0.008, w, oak, 38, 5)
        for k in range(5):
            a = rand(0.051, 0.91)
            tube(
                lambda t: plank(t, a + 0.037 * sin(23 * t + k)),
                0.003,
                w,
                oak if k % 2 else seam,
                31,
                4,
            )
        for k in range(8):
            o = plank(0.104 + 0.111 * k, 0.747)
            oval(o, 0.013 * X, 0.013 * Y, 0.013 * Z, nail, w, 7, 4)
    for v in (0, 0.5, 1):
        tube(lambda t: hull(t, v, s), 0.026, w, oak, 39, 8)
    for k in range(6):
        tube(lambda v: hull(0.131 + 0.147 * k, v, s), 0.018, w, oak, 24, 7)
    arc(
        [
            hull(0.866, 0.5, s),
            hull(1, 0.5, s),
            hull(1, 0.5, s) + 0.084 * s * Z + 0.036 * F,
        ],
        0.026,
        w,
        seam,
    )
    for d in sides:
        o = hull(0.219, 0.5 + 0.26 * d, s)
        for j in range(3):
            ring(o, 0.065 * X, 0.063 * Y, 0.009, w, nail)
            o += Z * 0.014 * s
        for j in range(29):
            p = hull(rand(0.041, 0.293), 0.5 + d * rand(0.078, 0.486), s)
            e = pt(d * rand(0.026, 0.131), -rand(0.087, 0.31), -rand(0.08, 0.281))
            tube(
                lambda t: p + t * e + 0.021 * sin(t * 7) * X,
                lambda t: 0.009 * (1 - 0.957 * t),
                w,
                oak if j % 3 else seam,
                12,
                5,
            )
    for j in range(4):
        tube(
            lambda t: hull(0.363 + 0.018 * cos(t * 11 + j), t, s)
            + 0.021 * s * Z
            + 0.009 * j * Y,
            0.007,
            w,
            seam,
            33,
            6,
        )

oval(root, 0.338 * X, 0.496 * Y, 0.238 * Z, oak, T, 21, 18)
arc([root - 0.116 * F, root + 0.189 * F, bud], 0.036, H, milk)
for s in sides:
    w = f"Leaf.{s}"

    def lamina(t, v):
        return bud + pt(
            s * t * 0.237,
            0.297 * t + 0.066 * (2 * v - 1) * sin(pi * t),
            0.078 * sin(t * pi) + 0.064 * t + 0.023 * cos(v * pi) * sin(t * pi),
        )

    grid(23, 12, lambda t, v: (lamina(t, v), group(w), (t, v)), seam, s > 0)
    tube(lambda t: lamina(t, 0.5) + 0.014 * Z, 0.007, w, milk)
    for j in range(7):
        for d in sides:
            tube(
                lambda t: lamina(0.079 * j + 0.154 + 0.116 * t, 0.5 + 0.473 * d * t),
                0.003,
                w,
                milk,
            )
oval(bud + 0.173 * Z, 0.098 * X, 0.087 * Y, 0.165 * Z, seed, H, 20, 16)
for i in range(12):
    a = tau * i / 12
    tube(
        lambda t: bud
        + (0.174 - 0.167 * cos(pi * t)) * Z
        + (0.098 * X * cos(a) + 0.086 * Y * sin(a)) * sin(pi * t),
        0.003,
        H,
        seam,
        20,
    )
for w, (a, k, f, s, i) in legs.items():
    calf = w + ".Root"
    foot = w + ".Fan"

    def curl(t):
        return (
            (a.lerp(k, t * 2) if t < 0.5 else k.lerp(f, t * 2 - 1))
            + 0.036 * sin(t * tau) * Y
            - 0.026 * sin(t * 11) * X
        )

    def blend(t):
        return mix(w, calf, ease(7 * (t - 0.439)))

    mesh.tube(curl, lambda t: 0.054 - 0.036 * t, blend, seam, 21, 10)
    for j in range(13):
        ang = rand(0, tau)

        def cord(t):
            return curl(t) + (0.055 - 0.033 * t) * pt(
                cos(ang + t * 8), sin(ang + t * 8), 0.16
            )

        mesh.tube(cord, lambda t: 0.009 - 0.006 * t, blend, milk, 21, 5)
        u = cord(1)
        v = u + pt(s * rand(0.024, 0.191), rand(-0.15, 0.15), -0.105)
        arc(
            [u, u.lerp(v, 0.42) - 0.029 * Z, v],
            lambda t: 0.007 - 0.006 * t,
            foot,
            milk,
            8,
            5,
        )
        arc([u.lerp(v, 0.41) - 0.028 * Z, v + 0.071 * Y], 0.002, foot, seam, 4, 4)

mesh.finish("Clinker valves")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    openwide = beat("Attack", 0.017, 0.221, 0.298, 0.476)
    snap = beat("Attack", 0.312, 0.5, 0.501, 0.839)
    hit = beat("Hit", 0, 0.217, 0.34, 0.784)
    win = beat("Victory", 0.093, 0.446, 0.66, 0.963)
    fall = beat("Yield", 0.057, 0.908)
    pace = float(name == "Move")
    shift = F * (0.336 * snap - 0.091 * hit) + Z * (
        0.021 * sin(p) + 0.048 * pace * sin(2 * p) - 0.152 * fall + 0.043 * win
    )
    key("Root", Q(Z, 0), shift)
    key(
        "Head",
        Q(X, 0.074 * cos(p) + 0.174 * openwide + 0.312 * snap - 0.31 * win),
        -Z * (0.146 * snap + 0.108 * fall),
    )
    for s in sides:
        key(
            f"Valve.{s}",
            Q(
                X,
                (-1 if s > 0 else 0.189)
                * (
                    0.271
                    + 0.041 * cos(p)
                    + 0.23 * openwide
                    - 0.253 * snap
                    - 0.176 * fall
                    + 0.243 * win
                    + 0.166 * hit
                ),
            ),
        )
        key(
            f"Leaf.{s}",
            Q(Z, s * (0.127 * cos(p) + 0.419 * openwide + 0.722 * snap + 0.312 * win)),
        )
    for n, (a, k, f, s, j) in legs.items():
        phase = p + (pi if s * (-1) ** j < 0 else 0)
        lift = max(0, sin(phase)) ** 2
        goal = (
            f
            + F * (shift.dot(F) * 0.941 - 0.171 * pace * cos(phase))
            + Z * (0.127 * pace * lift + 0.114 * openwide * (j == 0))
        )
        up, down, slip = solve(a, k, f, a + shift, goal, s * X + Z)
        key(n, up, slip)
        key(n + ".Root", up.inverted() @ down)
        key(n + ".Fan", down.inverted() @ Q(X, lift * 0.139 * pace))


bake(rig, tuple(counts.values()), pose)
