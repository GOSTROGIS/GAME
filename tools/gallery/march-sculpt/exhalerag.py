"""Exhale Rag • The Lender. Blender 4.3 -- exhale_rag/model.glb."""

import bpy, sys, random, numpy as np
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import V, Q, X, Y, Z, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as harbor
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
)

F = -Y
sides = (-1, 1)
rng = random.Random(892626)
rf = rng.uniform
rig = harbor.rig = bpy.data.objects.new(
    "Exhale Rag", bpy.data.armatures.new("Cinderward")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = harbor.bones = rig.data.edit_bones
root = V((0, 0.117, 1.406))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.219 * Z
head = V((0, -0.216, 1.012))
mouth = V((0, -0.467, 0.784))
upper = V((0, 0.141, 1.913))
tip = V((0, -0.464, 2.173))
joint("Head", head, mouth, "Root")
joint("Crest", upper, tip, "Root")
joint("Wisp", tip, tip + 0.428 * Z, "Crest")
joint("Vapor", mouth, mouth + 0.326 * F, "Head")
p = mouth + 0.104 * Y - 0.114 * Z
joint("Chain", p, p - 0.193 * Z, "Head")
joint("Weight", p - 0.193 * Z, p - 0.38 * Z, "Chain")
for s in sides:
    p = root + 0.269 * s * X
    joint(f"Eddy.{s}", p, p - 0.349 * Z, "Root")
harbor.sculpt()


def patina(name, color, rough=0.53, metal=0, wear=0, glow=0):
    m = material(name, color)
    m.roughness = rough
    m.metallic = metal
    if not wear and not glow:
        return m
    m.use_nodes = True
    tree = m.node_tree
    b = tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.224 if not metal else 0.392
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    if wear:
        # Tileable pigment blooms, oxide pits, and isolated hot edge chips.
        sz = 384
        j, i = np.mgrid[:sz, :sz] * tau / sz
        color = np.array(color, dtype=float)
        gridnoise = np.random.default_rng(int(1881 * wear + 7333 * rough))
        f = np.sin(7 * i + 3 * np.sin(5 * j)) + np.cos(9 * j + 4 * np.sin(6 * i))
        for k in [11, 21, 43, 71, 97]:
            f += (
                np.sin(k * i + 5 * np.sin(j * (k - 4)))
                * np.cos((k - 2) * j + np.cos(i * 11))
                * 1.134
            )
        f += gridnoise.normal(0, 0.624, (sz, sz))
        mixin = np.clip((f - 1.29) * 0.621, 0, 1)[:, :, None]
        rgba = np.ones((sz, sz, 4), np.float32)
        c = (
            np.array([0.497, 0.287, 0.121])
            if rough > 0.5
            else np.array([0.613, 0.736, 0.851])
        )
        rgba[:, :, :3] = np.clip(
            ((1 - mixin * wear) * color + mixin * wear * c)
            * (1 + 0.164 * f[:, :, None])
            * 1.082,
            0,
            1,
        ) ** (1 / 2.2)
        im = bpy.data.images.new(name + " bloom", width=sz, height=sz)
        im.pixels.foreach_set(rgba.ravel())
        im.pack()
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = im
        tree.links.new(node.outputs[0], b.inputs["Base Color"])
    return m


harbor.front = cloth = patina("Rag linen", (0.021, 0.023, 0.028), 0.638, 0.178, 0.066)
stitch = patina("Rag edge", (0.16, 0.091, 0.043), 0.661, 0.171, 0.163)
brass = patina("Plummet brass", (0.126, 0.069, 0.036), 0.397, 0.673, 0.159)
coal = patina("Unlit weave", (0.006, 0.007, 0.011), 0.871)
fog = patina("Exhalation", (0.039, 0.216, 0.391), 0.433, 0.107, 0, 0.852)
mist = patina("Cold smoke", (0.049, 0.278, 0.481), 0.137, 0.039, 0, 0.62)
mist.use_nodes = True
mist.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.223
mist.surface_render_method = "BLENDED"


def arc(points, r, w, m, n=10, k=5):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def post(p, q, r, w, m, k=16, end=None):
    axis = (q - p).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)

    def station(t, v):
        u, b = profile(
            [(0, 0.001), (0, 0.946), (0.026, 1), (0.968, 1), (1, 0.931), (1, 0.001)], t
        )
        pt = p.lerp(q, u) + b * (r if end is None else r + u * (end - r)) * (
            x * cos(v * tau) + y * sin(v * tau)
        )
        return pt, w, (t, v)

    grid(5, k, station, m)


def timber(q, x, y, z, w, m):
    # Flat boards with grain in the longest direction.
    for s in sides:
        for u, v, n in [(x, y, z * s), (x, z, -y * s), (y, z, x * s)]:
            grid(
                1,
                1,
                lambda a, b: (q + n + u * (2 * a - 1) + v * (2 * b - 1), w, (a, b)),
                m,
                u.cross(v).dot(n) > 0,
            )


# The crescent is stitched from eight bias-cut gores. Use the local
# tangent to turn every hoop smoothly from the neck into the crest.
def loft(t):
    y, z, r = profile(
        [
            (-0.467, 0.784, 0.179),
            (-0.411, 0.831, 0.157),
            (-0.236, 1.011, 0.146),
            (-0.129, 1.139, 0.226),
            (0.136, 1.289, 0.391),
            (0.223, 1.566, 0.439),
            (0.119, 1.873, 0.373),
            (-0.061, 2.094, 0.246),
            (-0.261, 2.193, 0.141),
            (-0.399, 2.201, 0.063),
            (-0.464, 2.173, 0.007),
        ],
        t,
    )
    return V((0, y, z)), r


def tangent(t):
    return (loft(min(1, t + 0.002))[0] - loft(max(0, t - 0.002))[0]).normalized()


def weight(t):
    if t < 0.414:
        return mix("Head", "Root", ease((t - 0.192) / 0.221))
    return mix("Root", "Crest", ease((t - 0.517) / 0.182))


def panel(t, v, delta=0):
    p, r = loft(t)
    a = tau * v + 0.817 * t
    n = tangent(t).cross(X)
    k = sin(24 * a + 55 * t) + 0.82 * cos(47 * a - 12 * t) + 0.71 * cos(17 * a - 21 * t)
    r *= 1 + 0.019 * k - 0.047 * (0.5 + 0.5 * cos(a * 8)) ** 6
    return p + (r + delta) * (X * cos(a) + n * sin(a))


grid(94, 117, lambda t, v: (panel(t, v), weight(t), (t, v)), cloth)
grid(
    37,
    56,
    lambda t, v: (panel(t * 0.42, v, -0.011), weight(t * 0.42), (t, v)),
    coal,
    True,
)
for j in range(8):
    v = j / 8
    tube(lambda t: panel(t, v, 0.004), 0.004, weight, stitch, 71, 5)
    for i in range(49):
        u = (i + 0.731) / 50
        arc(
            [
                panel(u - 0.005, v - 0.007),
                panel(u, v, 0.012),
                panel(u + 0.003, v + 0.006),
            ],
            0.0026,
            weight(u),
            stitch,
            4,
            4,
        )
    for t in [0.103, 0.397, 0.731]:
        p = panel(t, v, 0.006)
        bead(p, 0.019 if t == 0.397 else 0.008, weight(t), brass)
    if j in [0, 1, 4, 5]:
        tube(
            lambda t: panel(0.59 + t * 0.239, v + 0.007, 0.001),
            lambda t: 0.008 * sin(pi * t) + 0.001,
            weight(0.774),
            fog,
            24,
            5,
        )
for t in [0.007, 0.081, 0.399, 0.733]:
    tube(
        lambda v: panel(t, v, 0.013),
        0.016 if t <= 0.4 else 0.006,
        weight(t),
        brass,
        61,
        6,
    )
for j in range(26):
    a = j / 26
    p = panel(0.046, a, 0.007)
    bead(p, 0.007, group("Head"), stitch)
H = group("Head")
post(mouth + 0.177 * tangent(0), mouth + 0.187 * tangent(0), 0.151, H, coal, 28)
p = mouth + 0.104 * Y - 0.114 * Z
for i in range(7):
    ring(
        p - 0.029 * i * Z,
        0.017 * (X if i % 2 else Y),
        0.026 * Z,
        0.005,
        group("Chain"),
        brass,
        14,
        6,
    )
p -= 0.193 * Z
B = group("Weight")


def pendulum(t, v):
    z, r = profile(
        [
            (0, 0.004),
            (0.015, 0.024),
            (0.022, 0.013),
            (0.058, 0.027),
            (0.069, 0.027),
            (0.103, 0.042),
            (0.108, 0.044),
            (0.113, 0.033),
            (0.226, 0.004),
            (0.237, 0.001),
        ],
        t,
    )
    return p - z * Z + r * (X * cos(v * tau) + Y * sin(v * tau)), B, (t, v)


grid(36, 18, pendulum, brass, True)
for z, r in [(0.047, 0.023), (0.059, 0.024), (0.104, 0.044), (0.121, 0.032)]:
    ring(p - z * Z, r * X, r * Y, 0.006, B, stitch, 16)


# Catmull-Rom centre lines and helically wound, translucent sheaths
# preserve the vortices through the upper hairpin and the bottom eddy.
def plume(controls, w, r):
    def at(t):
        return path(controls, t)

    def radius(t):
        return r * (1 - t**1.541) * (0.857 + 0.143 * sin(28 * t))

    tube(at, lambda t: 0.006 * radius(t) / r + 0.0003, w, fog, 94, 6)
    for j in range(5):

        def wisp(t):
            c = at(t)
            v = (at(min(1, t + 0.002)) - at(max(0, t - 0.002))).normalized()
            n = v.cross(X).normalized()
            a = t * 23 + j * tau / 5
            return c + radius(t) * (n * cos(a) + v.cross(n) * sin(a))

        tube(wisp, lambda t: radius(t) * 0.627 + 0.0003, w, mist, 89, 6)


plume(
    [
        tip,
        tip + 0.082 * F + 0.061 * Z,
        tip + 0.067 * Y + 0.146 * Z,
        tip + 0.219 * Y + 0.147 * Z,
        tip + 0.203 * Y + 0.214 * Z,
        tip + 0.334 * Y + 0.259 * Z,
        tip + 0.336 * Y + 0.342 * Z,
        tip + 0.278 * Y + 0.373 * Z,
        tip + 0.299 * Y + 0.439 * Z,
        tip + 0.427 * Y + 0.487 * Z,
    ],
    group("Wisp"),
    0.036,
)
plume(
    [
        mouth + 0.133 * Y + 0.059 * Z,
        mouth,
        mouth + 0.127 * F - 0.073 * Z,
        mouth + 0.154 * F - 0.149 * Z,
        mouth + 0.093 * F - 0.186 * Z,
        mouth + 0.096 * F - 0.247 * Z,
        mouth + 0.047 * F - 0.281 * Z,
        mouth + 0.032 * F - 0.341 * Z,
    ],
    group("Vapor"),
    0.049,
)
for s in sides:
    plume(
        [
            root + s * 0.167 * X + 0.376 * Y + 0.163 * Z,
            root + s * 0.326 * X + 0.311 * Y,
            root + s * 0.367 * X + 0.229 * Y - 0.092 * Z,
            root + s * 0.344 * X + 0.129 * Y - 0.161 * Z,
            root + s * 0.398 * X + 0.061 * Y - 0.232 * Z,
            root + s * 0.251 * X + 0.036 * F - 0.241 * Z,
            root + s * 0.211 * X + 0.176 * F - 0.281 * Z,
            root + s * 0.109 * X + 0.231 * F - 0.327 * Z,
        ],
        group(f"Eddy.{s}"),
        0.033,
    )
harbor.finish("Exhale Rag • The Lender")
counts = dict(Idle=147, Move=48, Attack=109, Hit=35, Victory=156, Yield=111)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 109, b / 109, c / 109, d / 109)

    gait = float(name == "Move")
    draw = cue(0, 19, 27, 43)
    swing = cue(17, 38, 41, 57)
    drive = cue(39, 57, 62, 81)
    wane = cue(62, 81, 88, 107)
    strike = beat("Hit", 0, 0.178, 0.224, 0.618)
    check = beat("Hit", 0.17, 0.467, 0.594, 0.974)
    coil = beat("Victory", 0.021, 0.292, 0.539, 0.922)
    shed = beat("Victory", 0.401, 0.671, 0.756, 0.986)
    fade = beat("Yield", 0.049, 0.901)
    hang = beat("Yield", 0.371, 0.982)
    w = sin(p)
    shift = V(
        (
            0.068 * w
            + 0.158 * gait * cos(p)
            + 0.142 * draw
            - 0.153 * swing
            + 0.184 * strike,
            0.046 * cos(p)
            + 0.267 * swing
            - 0.867 * drive
            + 0.163 * strike
            - 0.261 * coil,
            0.077 * w
            + 0.116 * gait * sin(2 * p)
            + 0.233 * draw
            + 0.126 * swing
            + 0.096 * drive
            + 0.129 * strike
            + 0.118 * coil
            - 0.061 * fade,
        )
    )
    key(
        "Root",
        Q(
            Z,
            0.107 * w
            + 0.231 * gait * cos(p)
            + 0.296 * draw
            - 0.419 * swing
            + 0.137 * drive
            - 0.331 * strike
            + 0.239 * coil
            - 0.119 * hang,
        )
        @ Q(
            X,
            0.077 * cos(p)
            - 0.143 * gait
            + 0.263 * draw
            - 0.177 * swing
            - 0.278 * drive
            + 0.193 * wane
            + 0.31 * strike
            - 0.114 * check
            - 0.287 * coil
            + 0.129 * fade,
        ),
        shift,
    )
    key(
        "Head",
        Q(
            X,
            0.104 * w
            - 0.129 * gait
            + 0.152 * draw
            - 0.397 * swing
            - 0.213 * drive
            + 0.157 * wane
            + 0.267 * strike
            - 0.289 * coil
            + 0.171 * hang,
        ),
    )
    key(
        "Crest",
        Q(
            X,
            0.173 * w
            + 0.168 * gait
            - 0.27 * draw
            + 0.401 * swing
            + 0.314 * drive
            - 0.157 * wane
            - 0.288 * strike
            + 0.284 * coil
            + 0.736 * hang,
        ),
    )
    key(
        "Vapor",
        Q(
            Y,
            0.13 * w
            + 0.227 * gait
            + 0.343 * draw
            - 0.294 * swing
            - 0.177 * drive
            - 0.246 * strike
            + 0.349 * shed,
        ),
        (0.041 * w - 0.168 * draw + 0.21 * drive + 0.114 * wane - 0.111 * fade) * F,
    )
    key(
        "Wisp",
        Q(
            Y,
            -0.219 * w
            - 0.251 * gait
            + 0.212 * draw
            - 0.482 * swing
            + 0.517 * drive
            - 0.267 * strike
            - 0.581 * coil
            + 0.327 * hang,
        ),
    )
    key(
        "Chain",
        Q(
            X,
            0.294 * sin(p + 0.14)
            + 0.251 * gait * cos(p)
            + 0.223 * draw
            - 0.716 * swing
            + 0.38 * drive
            - 0.374 * wane
            + 0.334 * strike
            - 0.641 * coil
            + 0.483 * shed,
        )
        @ Q(Y, 0.227 * draw - 0.297 * strike + 0.271 * hang),
    )
    key(
        "Weight",
        Q(
            X,
            0.219 * sin(p - 0.629)
            + 0.322 * gait
            + 0.316 * draw
            - 0.341 * swing
            - 0.129 * drive
            + 0.671 * wane
            - 0.213 * strike
            + 0.274 * coil
            - 0.491 * shed,
        ),
    )
    for s in sides:
        key(
            f"Eddy.{s}",
            Q(
                X,
                0.174 * sin(p + s)
                + 0.223 * gait
                - 0.192 * draw
                + 0.317 * swing
                - 0.417 * drive
                + 0.334 * strike
                - 0.319 * coil
                + 0.391 * fade,
            ),
        )


bake(rig, tuple(counts.values()), pose)
