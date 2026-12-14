"""Sleeve Crawler • Visible Breath. Blender 4.3 -- model.glb."""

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
    "Sleeve Crawler", bpy.data.armatures.new("Cinderward")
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
rng = random.Random(4510)
rand = rng.uniform
root = V((0, 0, 0.911))
head = root + 0.195 * F
axis = (Z + 0.282 * F - 0.531 * X).normalized()
cross = axis.cross(F).normalized()
normal = axis.cross(cross)
bones["Root"].head = root
bones["Root"].tail = root + 0.13 * Z
joint("Head", head, head + axis * 0.209, "Root")
mist = head + 0.128 * axis + 0.176 * F
for i in range(3):
    joint(f"Breath.{i}", mist, mist + 0.564 * F, "Head")
legs = {}
for s in sides:
    for j in range(2):
        a = V((s * 0.446, (j - 0.5) * 0.313, 0.681))
        k = V((s * (0.931 - 0.307 * j), -0.207 + 0.941 * j, 0.938 - 0.193 * j))
        p = V((s * (1.101 - 0.399 * j), -0.747 + 1.608 * j, 0.1474))
        legs[s, j] = a, k, p
        joint(f"Fold.{s}.{j}", a, k, "Root")
        joint(f"Hem.{s}.{j}", k, p, f"Fold.{s}.{j}")
        joint(f"Lip.{s}.{j}", p, p + 0.236 * F, f"Hem.{s}.{j}")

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


def wool():
    m = finish("Foundry wool", (0.036, 0.024, 0.021))
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.71
    im = bpy.data.images.new("Cut on the bias", width=512, height=1024)
    y, x = np.mgrid[:1024, :512]
    line = x % 32
    warp = np.sin(1.571 * (y + np.abs(16 - line)))
    seed = np.random.default_rng(152)
    h = (
        0.112
        + 0.056 * warp
        + 0.024 * np.cos(x * pi * 0.5)
        + 0.022 * seed.normal(size=x.shape)
    )
    h += 0.051 * (line < 2) + 0.079 * (seed.random(x.shape) < 0.039)
    rgba = np.ones((1024, 512, 4), np.float32)
    rgba[:, :, :3] = np.clip(h[:, :, None] * (1, 0.901, 0.867), 0.038, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = wool()
thread = finish("Sedge stitch", (0.341, 0.213, 0.106), 0.267, 0.589)
lining = finish("Seam", (0.014, 0.011, 0.009), 0.121, 0.752)
red = finish("Worn copper", (0.261, 0.094, 0.043), 0.712, 0.463)
copper = finish("Etched copper", (0.46, 0.195, 0.089), 0.716, 0.388)
patina = finish("Rust inlay", (0.079, 0.031, 0.019), 0.659, 0.501)
misty = finish("Condensation", (0.109, 0.196, 0.243), 0.164, 0.44)
pale = finish("Vapour", (0.27, 0.416, 0.537), 0.19, 0.41)
W = group("Root")
H = group("Head")


def twist(points, weights, radius, n=76):
    curve = lambda t: path(points, t)
    frames = []
    for j in range(n + 1):
        t = j / n
        d = (curve(min(1, t + 0.002)) - curve(max(0, t - 0.002))).normalized()
        if j == 0:
            u = d.orthogonal().normalized()
        v = d.cross(u).normalized()
        u = v.cross(d)
        frames.append((u, v))

    def at(t, s, dx=0):
        u, v = frames[round(n * t)]
        a = tau * s + 0.219 * sin(6 * t) + 0.101 * cos(9 * t)
        r = (
            radius(t)
            + 0.012 * sin(a * 8 + 0.348 * cos(23 * t))
            + 0.007 * sin(16 * a + 1.018 * sin(t * 31))
            + 0.006 * cos(t * 71 + 2 * sin(a * 3))
            + dx
        )
        return curve(t) + r * (u * cos(a) + v * sin(a))

    grid(n, 48, lambda t, s: (at(t, s), weights(t), (s, t)), panel)
    for j in range(4):
        s = (j + 0.254) / 4
        tube(lambda t: at(t, s, 0.003), 0.0037, weights, lining, n, 5)
        for i in range(23):
            t = (i + 0.41) / 24
            arc(
                [
                    at(t, s - 0.007, 0.006),
                    at(t + 0.011, s + 0.004, 0.004),
                    at(t + 0.02, s - 0.007, 0.005),
                ],
                0.0029,
                weights(t),
                thread,
                3,
                4,
            )
    return at


for s in sides:
    a = legs[s, 0][0]
    b = legs[-s, 1][0]
    twist(
        [
            a,
            a - s * 0.115 * X + 0.036 * Z,
            head - 0.107 * s * axis,
            head + 0.244 * s * axis,
            root + 0.089 * s * X + 0.177 * Z,
            root - 0.173 * s * X + 0.081 * Z,
            b,
        ],
        lambda t: mix("Root", "Head", ease((t - 0.13) * 5) * ease((0.817 - t) * 5)),
        lambda t: 0.162 + 0.023 * sin(11 * t),
        96,
    )

# Pierced and chased copper breather.
for j in range(7):
    p = head + axis * (j - 3) * 0.042
    r = 0.241 + 0.009 * abs(j - 3)
    ring(p, r * cross, r * normal, 0.023, H, red if j % 2 else patina, 59, 8)
    ring(
        p + 0.017 * axis,
        (r + 0.017) * cross,
        (r + 0.017) * normal,
        0.005,
        H,
        copper,
        59,
        6,
    )
    for i in range(34):
        a = (i + 0.5 * (j % 2)) * tau / 34
        h = cos(a) * cross + sin(a) * normal
        d = h.cross(axis)
        q = p + h * (r + 0.021)
        if j % 2:
            oval(q, 0.009 * d, 0.009 * axis, 0.007 * h, patina, H, 7, 5)
            ring(q + 0.004 * h, 0.011 * d, 0.011 * axis, 0.002, H, copper, 9, 4)
        else:
            arc(
                [
                    q - 0.016 * axis - 0.011 * d,
                    q + 0.011 * d,
                    q + 0.016 * axis - 0.011 * d,
                ],
                0.003,
                H,
                copper,
                4,
                4,
            )

for i in range(3):
    w = group(f"Breath.{i}")
    for j in range(8):
        a = tau * i / 3 + 0.21 * j

        def wind(t):
            return (
                mist
                + t * (1.61 * F + 0.132 * cos(a) * X)
                + (0.056 + 0.043 * sin(7 * t + a))
                * (X * cos(t * 11 + a) + Z * sin(t * 11 + a))
                + 0.026 * X * sin(t * 30 + j)
                + 0.031 * Z * cos(t * 26 + a)
            )

        tube(
            wind,
            lambda t: (0.003 + 0.003 * sin(t * 13 + a) ** 2) * (1.02 - t**4),
            w,
            pale if j == 6 else misty,
            83,
            5,
        )
        if j % 2:
            for k in range(7):
                t = (0.416 + k) / 7.497
                bead(
                    wind(t) + rand(-0.067, 0.067) * X + rand(-0.053, 0.053) * Z,
                    0.005,
                    w,
                    pale,
                )

for (s, j), (a, k, p) in legs.items():
    u = f"Fold.{s}.{j}"
    v = f"Hem.{s}.{j}"
    f = f"Lip.{s}.{j}"
    w = group(f)

    def cover(t):
        if t < 0.333:
            return mix("Root", u, ease(t / 0.119))
        if t < 0.611:
            return mix(u, v, ease((t - 0.407) / 0.186))
        return mix(v, f, ease((t - 0.797) / 0.193))

    twist(
        [
            a,
            a + 0.171 * s * X + 0.123 * j * Y,
            k,
            k - 0.181 * s * X - 0.218 * Z - 0.22 * F + 0.27 * j * F,
            p,
        ],
        cover,
        lambda t: 0.128 + 0.036 * sin(pi * t) - 0.03 * t,
    )
    if j:
        oval(p, 0.129 * X, 0.193 * Y, 0.147 * Z, panel, w, 32, 24)
        ring(p, 0.112 * X, 0.171 * Y, 0.019, w, red, 29)
        continue
    d = (F + s * 0.438 * X).normalized()
    e = d.cross(Z)

    def at(t, r):
        return p + d * (0.291 * t) + (0.103 + 0.039 * t) * r

    for sign in [0, 1]:
        grid(
            18,
            48,
            lambda t, b: (
                at(t, (1 - 0.103 * sign) * (Z * cos(tau * b) + e * sin(tau * b))),
                w,
                (b, t),
            ),
            lining if sign else panel,
            sign == 1,
        )
    for t in [0.063, 0.136, 1]:
        r = 0.103 + 0.039 * t
        ring(
            p + 0.291 * t * d, r * Z, r * e, 0.005, w, thread if t == 1 else red, 48, 8
        )
    for i in range(44):
        a = i * tau / 44
        r = Z * cos(a) + e * sin(a)
        arc(
            [at(0.942, r), at(1, r * 0.974) + d * 0.006, at(0.963, r * 0.89)],
            0.002,
            w,
            thread,
            5,
            4,
        )
        if i % 4 == 0:
            tube(lambda t: at(t, r), 0.002, w, thread, 15, 4)

mesh.finish("Gather breath")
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
            0.023 * breath + 0.059 * step * cos(p) + 0.087 * hit,
            -0.017 * breath
            + 0.164 * inhale
            - 0.431 * vent
            + 0.261 * recover
            + 0.138 * hit,
            0.034 * cos(p)
            - 0.036 * step
            - 0.111 * inhale
            + 0.014 * vent
            - 0.092 * back
            + 0.057 * trace
            - 0.216 * kneel,
        )
    )
    key("Root", Q(), offset)
    key(
        "Head",
        Q(
            Z,
            0.037 * sin(p)
            - 0.138 * inhale
            + 0.129 * vent
            - 0.194 * hit
            + 0.271 * trace,
        )
        @ Q(
            X,
            -0.064 * breath
            - 0.148 * inhale
            + 0.122 * vent
            - 0.191 * recover
            - 0.181 * hit
            - 0.219 * trace
            + 0.054 * bow,
        ),
    )
    for i in range(3):
        n = f"Breath.{i}"
        b = rig.pose.bones[n]
        key(
            n,
            Q(
                Z,
                (-0.542 + 0.08 * sin(p + i) + 0.197 * step - 0.219 * inhale)
                * (1 - vent)
                - 0.129 * vent
                + 0.316 * hit
                + 0.164 * trace,
            )
            @ Q(
                X,
                (-0.791 + 0.082 * cos(p + i) + 0.091 * step - 0.218 * inhale)
                * (1 - vent)
                - 0.123 * vent
                + 0.171 * hit
                - 0.267 * trace
                + 0.371 * bow,
            ),
        )
        b.scale = V((1, 1, 1)) * (
            0.692
            + 0.039 * sin(2 * p + i)
            + 0.119 * step
            - 0.273 * inhale
            + 0.467 * vent
            - 0.193 * hit
            + 0.113 * trace
            - 0.414 * bow
        )
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for (s, j), (a, k, pad) in legs.items():
        phase = 2 * p + j * pi + pi * (s < 0)
        lift = max(0, sin(phase)) ** 2
        to = pad + step * (0.176 * cos(phase) * F + 0.151 * lift * Z)
        if not j:
            to += trace * (0.123 * F + 0.183 * Z)
        u, v, shift = solve(a, k, pad, a + offset, to, k - a)
        key(f"Fold.{s}.{j}", u, shift)
        key(f"Hem.{s}.{j}", u.inverted() @ v)
        key(f"Lip.{s}.{j}", v.inverted())


bake(rig, tuple(counts.values()), pose)
