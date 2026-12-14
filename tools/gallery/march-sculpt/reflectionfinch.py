"""Reflection Finch • Edge migration. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Reflection Finch", bpy.data.armatures.new("Cinderward")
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
rng = random.Random(5510)
rand = rng.uniform


def spine(t):
    return V(
        (
            -1.009 + 2.082 * t,
            -0.177 * sin(t * pi),
            0.749 + 1.182 * t + 0.039 * sin(t * 7),
        )
    )


root = spine(0.554)
bones["Root"].head = root
bones["Root"].tail = root + 0.184 * Z
parts = ["Tail", "Shaft.1", "Shaft.2", "Head", "Shaft.4"]
for i, n in enumerate(parts):
    joint(n, spine(i / 5), spine((i + 1) / 5), "Root")
for s in sides:
    joint(f"Vane.{s}", root, root + s * 0.311 * Z, "Root")
for i in range(9):
    a = spine(0.216 + 0.089 * i)
    joint(f"Shine.{i}", a, a + 0.109 * F, "Root")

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


from measured import paint

panel = mesh.front = paint(
    "Vane glass",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/glasswood/reflection-finch-v3.png",
)
bs = panel.node_tree.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.321
bs.inputs["Metallic"].default_value = 0.183
gold = finish("Gilt edge", (0.559, 0.297, 0.094), 0.713, 0.313)
pen = finish("Quill", (0.114, 0.067, 0.039), 0.658, 0.329)
blue = finish("Reflected finch", (0.079, 0.041, 0.117), 0.371, 0.261)
inked = finish("Ink feather", (0.017, 0.019, 0.033), 0.643, 0.243)
spark = finish("Spark", (0.874, 0.513, 0.173), 0.171, 0.294, 0.614)
spark.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.874,
    0.513,
    0.173,
    1,
)

ranges = [
    (0, 0),
    (0, 5),
    (0, 10),
    (-3, 13),
    (-7, 19),
    (-16, 35),
    (-28, 41),
    (-43, 56),
    (-50, 66),
    (-56, 71),
    (-57, 70),
    (-56, 76),
    (-56, 77),
    (-54, 73),
    (-51, 76),
    (-49, 73),
    (-45, 68),
    (-37, 59),
    (-25, 47),
    (-15, 30),
    (0, 0),
]


def weights(t, v):
    k = max(0, min(4, t * 5 - 0.559))
    j = min(3, int(k))
    r = 0.224 * abs(v) ** 2
    return (
        (parts[j], (1 - r) * (1 - (k - j))),
        (parts[j + 1], (1 - r) * (k - j)),
        ("Vane.1" if v > 0 else "Vane.-1", r),
    )


def pane(t, v, s):
    a, b = profile(ranges, t)
    y = (b if v > 0 else -a) * v
    u = V((-0.491, 0, 0.871))
    p = (
        spine(t)
        + y * 0.00512 * u
        + Y * (0.071 * v * v + 0.013 * sin(11 * t + 9 * v)) * sin(t * pi)
        + F * s * (0.014 + 0.023 * (1 - v * v) * sin(pi * t))
    )
    uv = ((34 + 405 * t - 0.491 * y) / 460, 1 - (282 - 228 * t - 0.871 * y) / 307)
    return p, weights(t, v), uv


for s in sides:
    grid(134, 43, lambda t, v: pane(t, 2 * v - 1, s), panel, s > 0)
    for j in [1, -1]:
        tube(lambda t: pane(t, j, s)[0], 0.007, lambda t: weights(t, j), gold, 144, 6)
        tube(
            lambda t: pane(t, j * 0.983, s)[0],
            0.003,
            lambda t: weights(t, j),
            blue,
            131,
            6,
        )
    for i in range(3):

        def ridge(t):
            return pane(t, (i - 1) * 0.029, s)[0] + F * s * (0.033 - 0.019 * t)

        tube(
            ridge,
            lambda t: (0.019 - 0.016 * t) * (1 if i == 1 else 0.553),
            lambda t: weights(t, 0),
            pen if i == 1 else inked,
            94,
            8,
        )
    for j in range(19):
        t = 0.047 + j * 0.008
        p = pane(t, 0, s)[0]
        q = p + 0.063 * X + 0.016 * F * s + Z * (0.083 if j % 2 else -0.011)
        arc([p, q], lambda u: 0.004 * (1 - u), weights(t, 0), pen)
    for i in range(51):
        t = 0.197 + i * 0.0156
        p = pane(t, s, 1)[0]
        q = pane(t, s, -1)[0]
        arc([p, q], 0.003, weights(t, s), gold, 4, 4)
for s in sides:
    grid(
        113,
        3,
        lambda t, v: (
            pane(t, s, -1)[0].lerp(pane(t, s, 1)[0], v),
            weights(t, s),
            (t, v),
        ),
        gold,
    )

for i in range(9):
    t = 0.216 + 0.089 * i
    n = f"Shine.{i}"
    for s in sides:
        p = pane(t, s, 1)[0]
        arc(
            [p - 0.034 * Z, p + 0.034 * Z],
            lambda u: 0.003 * (1.012 - abs(2 * u - 1)),
            group(n),
            spark,
        )
        arc(
            [p - 0.027 * X, p + 0.027 * X],
            lambda u: 0.003 * (1.012 - abs(2 * u - 1)),
            group(n),
            spark,
        )
        bead(p, 0.011, group(n), spark)


mesh.finish("Edge migration")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    offset = V(
        (
            0.133 * breath
            + 0.183 * step * cos(p)
            - 0.149 * inhale
            - 0.546 * vent
            + 0.181 * hit,
            -0.067 * breath + 0.094 * inhale - 1.129 * vent + 0.193 * hit,
            0.144 * cos(p)
            + 0.167 * step
            + 0.131 * step * sin(2 * p)
            + 0.186 * inhale
            - 0.211 * vent
            + 0.124 * hit
            + 0.217 * trace
            - 0.396 * bow,
        )
    )
    key(
        "Root",
        Q(
            Z,
            0.147 * breath
            + 0.148 * step
            - 0.616 * inhale
            - 1.463 * vent
            + 0.491 * hit
            + 0.678 * trace,
        )
        @ Q(
            Y,
            0.074 * cos(p)
            + 0.071 * step
            - 0.277 * inhale
            + 0.511 * vent
            - 0.293 * hit
            + 0.409 * bow,
        )
        @ Q(
            X,
            0.129 * breath
            + 0.124 * step
            + 0.313 * inhale
            - 0.416 * vent
            + 0.241 * hit
            + 0.337 * trace,
        ),
        offset,
    )
    for i, n in enumerate(parts):
        key(
            n,
            Q(
                Z,
                0.066 * sin(p - i)
                + 0.086 * step * cos(2 * p - i)
                + 0.219 * inhale
                - 0.079 * vent
                + 0.14 * hit
                - 0.143 * trace,
            )
            @ Q(
                X,
                0.091 * cos(p - i)
                + 0.116 * step
                + 0.191 * inhale
                - 0.153 * vent
                + 0.131 * hit
                - 0.097 * trace,
            ),
        )
    for s in sides:
        key(
            f"Vane.{s}",
            Q(
                X,
                s
                * (
                    0.153 * cos(3 * p)
                    + 0.219 * step
                    + 0.561 * inhale
                    - 0.313 * vent
                    + 0.361 * hit
                    + 0.314 * trace
                    + 0.471 * bow
                ),
            ),
        )
    for i in range(9):
        n = f"Shine.{i}"
        frame = 9 + 5 * i
        key(
            n,
            Q(
                Y,
                0.193 * sin(3 * p + i)
                + 0.268 * step
                - 0.196 * inhale
                + 0.211 * vent
                + 0.367 * trace,
            ),
        )
        r = rig.pose.bones[n]
        r.scale = V((1, 1, 1)) * (
            0.0001 + cue(frame - 8, frame, frame + 0.01, frame + 18)
        )
        r.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
