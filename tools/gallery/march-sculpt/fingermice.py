"""Finger-Mice Colony • Make a fist. Blender 4.3 -- model.glb."""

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
    "Finger-Mice Colony", bpy.data.armatures.new("Ossuary vermin")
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
rng = random.Random(3910)
rand = rng.uniform
root = V((0, 0, 1.34))
bones["Root"].head = root
bones["Root"].tail = root + 0.201 * Z
mice = {}


def body(i):
    return "Head" if not i else f"Mouse.{i}"


def tail(i):
    return "Tail" if not i else f"Tail.{i}"


for i in range(5):
    a = tau * i / 5 + 0.331
    axis = (X * cos(a) + Z * sin(a) + Y * (0.09 * i - 0.214)).normalized()
    v = axis.cross(Y).normalized()
    u = v.cross(axis)
    c = (
        root
        + (0.409 + 0.071 * sin(i * 7.77)) * axis
        + [-0.344, 0.219, -0.091, 0.383, -0.171][i] * Y
    )
    d = V((0.031 * cos(i), -0.035, 0.043 * sin(i)))
    length = 0.637 + 0.063 * sin(i * 2.19)
    points = [
        c
        + axis * (j * length / 5)
        + d * (j / 4) ** 2
        + 0.073 * v * sin(0.69 * j - 0.174 * i)
        for j in range(6)
    ]
    joint(body(i), c, c + 0.117 * axis, "Root")
    for j in range(1, 5):
        joint(
            f"Bone.{i}.{j}",
            points[j],
            points[j + 1],
            body(i) if j == 1 else f"Bone.{i}.{j-1}",
        )
    joint(tail(i), c - 0.077 * axis, c - 0.189 * axis, body(i))
    for j in range(3):
        q = c - 0.024 * axis + 0.071 * (cos(j * tau / 3) * u + sin(j * tau / 3) * v)
        joint(f"Claw.{i}.{j}", q, q - 0.143 * axis, body(i))
    mice[i] = c, axis, u, v, points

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


def stone(name, col, seed):
    m = finish(name, col)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.517
    bs.inputs["Metallic"].default_value = 0.219
    im = bpy.data.images.new(name, width=768, height=512)
    y, x = np.mgrid[:512, :768] / 512
    r = np.random.default_rng(seed)
    h = r.normal(size=x.shape)
    for i in [2, 4, 8, 16, 32]:
        h += 0.773 * np.repeat(
            np.repeat(r.normal(size=(512 // i, 768 // i)), i, axis=0), i, axis=1
        )
    f = (
        0.819
        + 0.113 * h
        + 0.083 * np.sin(13 * x + 71 * y + 11 * np.cos(29 * x - 4 * y))
    )
    rgba = np.ones((512, 768, 4), np.float32)
    rgba[:, :, :3] = np.clip(f[:, :, None] * col, 0.019, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = stone("Knuckle", (0.636, 0.573, 0.478), 7514)
ash = finish("Bone soot", (0.047, 0.032, 0.021), 0.14, 0.59)
ivory = finish("Old ivory", (0.389, 0.31, 0.216), 0.171, 0.51)
gold = finish("Ossuary brass", (0.26, 0.177, 0.091), 0.721, 0.266)
tarnish = finish("Tarnish", (0.108, 0.087, 0.057), 0.631, 0.47)
tooth = finish("Tooth tip", (0.551, 0.464, 0.341), 0.317, 0.341)
fur = finish("Silver down", (0.221, 0.193, 0.159), 0.132, 0.611)

for i, (c, d, u, v, pts) in mice.items():
    # Worn teeth of different heights key into a dark core beneath four sliding collars.
    for j in range(5):
        w = group(body(i) if not j else f"Bone.{i}.{j}")
        a, b = pts[j : j + 2]
        e = (b - a).normalized()
        y = e.cross(u).normalized()
        x = y.cross(e)
        r = 0.09 - 0.0081 * j
        oval((a + b) * 0.5, r * 0.831 * x, r * 0.831 * y, (b - a) * 0.661, ash, w)
        for k in range(9):
            angle = tau * (k + 0.29 * j) / 9
            h = x * cos(angle) + y * sin(angle)
            side = y * cos(angle) - x * sin(angle)
            length = rand(0.719, 0.918)
            deep = rand(0.895, 1.09)

            def tile(t, f):
                q = 0.776 + 0.197 * sin(t * pi) + 0.047 * sin(7 * t + f * 9 + k)
                return (
                    a.lerp(b, length * t)
                    + h * r * (q * deep - 0.135 * (2 * f - 1) ** 4)
                    + side * r * (0.351 * (2 * f - 1)) * (0.844 + 0.153 * sin(7 * t))
                )

            grid(
                8,
                4,
                lambda t, f: (
                    tile(t, f),
                    w,
                    (t * 0.059 + j * 0.147, f * 0.067 + k * 0.097),
                ),
                panel,
            )
            for t in [0, 1]:
                grid(2, 4, lambda q, f: (tile(t, f) - 0.024 * q * h, w, (q, f)), ivory)
            arc(
                [tile(0.221, 0.23), tile(0.417, 0.391), tile(0.621, 0.31)],
                0.0012,
                w,
                ivory,
                7,
                4,
            )
        if j < 4:
            for k in range(4):
                p = b - (0.006 * k) * e
                ring(
                    p,
                    r * 0.79 * x,
                    r * 0.79 * y,
                    0.0047,
                    w,
                    tarnish if k in [1, 2] else gold,
                    21,
                    6,
                )
        else:
            for k in [-1, 0, 1]:
                p = b + 0.025 * k * y
                arc(
                    [p - 0.041 * e, p, p + e * (0.049 - 0.013 * abs(k)) - 0.019 * x],
                    lambda t: 0.016 * (1.107 - t),
                    w,
                    tooth,
                    13,
                    7,
                )
    w = group(body(i))
    oval(c, 0.079 * u, 0.079 * v, 0.052 * d, ash, w)
    ring(c - 0.034 * d, 0.062 * u, 0.062 * v, 0.006, w, gold)
    for s in sides:
        p = c + s * 0.078 * v - 0.021 * d
        bead(p, 0.011, w, ash)
        bead(p + 0.007 * s * v, 0.004, w, tooth)

    # Three distinct jointed graspers converge toward a filament, never a single mitten.
    for j in range(3):
        w = group(f"Claw.{i}.{j}")
        h = cos(j * tau / 3) * u + sin(j * tau / 3) * v
        a = c - 0.024 * d + 0.071 * h
        b = a + 0.019 * h - 0.081 * d
        q = b - (0.039 + 0.006 * i) * h - 0.061 * d
        for start, stop in [(a, b), (b, q)]:
            arc([start, stop], lambda t: 0.019 - 0.007 * sin(pi * t), w, ivory, 8, 7)
            oval(start, 0.022 * u, 0.021 * v, 0.022 * d, tooth, w, 9, 6)
            axis = (stop - start).normalized()
            r = axis.orthogonal().normalized()
            ring(
                start + 0.016 * axis,
                0.018 * r,
                0.018 * axis.cross(r),
                0.003,
                w,
                gold,
                11,
                5,
            )
        arc(
            [q, q - 0.031 * h - 0.016 * d, q - 0.054 * h + 0.007 * d],
            lambda t: 0.012 * (1.022 - t),
            w,
            tooth,
            10,
            7,
        )
    w = group(tail(i))

    def plume(t):
        return (
            c
            - d * (0.049 + (0.303 + 0.033 * sin(i * 2.37)) * t)
            + v * (0.021 * t + 0.071 * sin(t * pi + i * 0.821) * t)
            + 0.081 * u * t * sin(5 * t + i)
        )

    tube(plume, lambda t: 0.016 * (1.03 - t), w, ivory, 29, 8)
    for j in range(95):
        t = rand(0, 0.942)
        h = tau * j * 0.618
        p = plume(t)
        q = plume(t + 0.061) + (cos(h) * u + sin(h) * v) * rand(0.013, 0.037) * (
            1.01 - t
        )
        arc(
            [p, q, q - 0.017 * d],
            lambda f: 0.0023 * (1.036 - f),
            w,
            fur if j % 3 else ivory,
            4,
            4,
        )


mesh.finish("Five trails, one fist")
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
    key(
        "Root",
        Q(),
        V((0.043 * breath, 0.067 * step * sin(p), 0.042 * breath + 0.056 * step)),
    )
    for i, (c, d, u, v, pts) in mice.items():
        form = cue(9 + i * 2, 27 + i, 33, 47)
        snap = cue(31 + i, 49, 49.01, 74 + 3 * i)
        idle = 0.122 * sin(p + 0.47 * i)
        helix = Q(
            Y,
            0.203 * breath
            + 0.171 * step * cos(p)
            + 0.519 * form
            + 0.186 * snap
            + 0.231 * hit
            + 0.412 * trace
            - 0.127 * kneel,
        )
        v0 = c - root
        flight = (
            root
            + helix @ v0
            + V(
                (
                    0.059 * cos(p + i),
                    0.147 * sin(p + 1.341 * i)
                    + 0.143 * step * cos(p + i)
                    + 0.317 * hit
                    - 0.193 * trace,
                    0.057 * sin(i + p) + 0.083 * step * sin(p + i) - 0.072 * kneel,
                )
            )
        )
        dest = root + 0.176 * d + (1.939 + 0.028 * i) * F
        target = flight.lerp(root + 0.688 * d + 0.211 * Y, form).lerp(dest, snap)
        tuck = d.rotation_difference(Y)
        q = helix @ Q(
            v,
            0.149 * breath + 0.163 * step - 0.427 * hit + 0.174 * trace + 0.221 * kneel,
        )
        key(body(i), q.slerp(tuck, snap * 0.943), target - c)
        for j in range(1, 5):
            key(
                f"Bone.{i}.{j}",
                Q(
                    v,
                    0.049 * sin(p + i - 0.71 * j)
                    + 0.086 * step * cos(p + i - 0.944 * j)
                    - 0.087 * form
                    + 0.216 * snap
                    + 0.101 * hit
                    - 0.091 * trace
                    + 0.109 * bow,
                ),
            )
        for j in range(3):
            h = cos(j * tau / 3) * u + sin(j * tau / 3) * v
            key(
                f"Claw.{i}.{j}",
                Q(
                    d.cross(h),
                    0.089 * sin(2 * p + i + j)
                    + 0.121 * step
                    - 0.273 * form
                    + 0.163 * snap
                    + 0.116 * hit
                    - 0.237 * trace
                    + 0.092 * bow,
                ),
            )
        key(
            tail(i),
            Q(
                u,
                0.324 * sin(p + i)
                + 0.183 * step
                - 0.241 * form
                + 0.348 * snap
                - 0.171 * hit
                + 0.168 * trace
                + 0.237 * kneel,
            ),
        )


bake(rig, tuple(counts.values()), pose)
