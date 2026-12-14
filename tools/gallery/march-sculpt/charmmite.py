"""Charm Mite • Charm Mite. Blender 4.3 -- model.glb."""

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
    "Charm Mite", bpy.data.armatures.new("reed-coven")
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
rng = random.Random(74574)
rand = rng.uniform
hub = V((0, 0, 1.196))
root = hub
mask = hub + V((0, -0.029, 0.117))
bones["Root"].head = hub
bones["Root"].tail = hub + 0.137 * Y
joint("Head", mask, mask + 0.713 * Z, "Root")
joint("Seed", hub, hub - 0.149 * Y, "Root")
legs = []
bars = []
for i in range(3):
    a = tau * i / 3 + pi
    radial = V((sin(a), cos(a), 0))
    q = hub + 0.091 * radial - 0.069 * Z
    k = 0.256 * radial + 0.777 * Z
    h = 0.441 * radial + 0.033 * Z
    n = f"Leg.{i}"
    legs.append((n, q, k, h, radial))
    joint(n, q, k, "Root")
    joint(n + ".Shin", k, h, n)
    joint(n + ".Foot", h, h + 0.063 * Y, n + ".Shin")
for s in sides:
    n = f"Yoke.{s}"
    q = hub + 0.133 * s * X + 0.029 * Z
    joint(n, q, q + s * 0.591 * X, "Root")
    for i in range(3):
        d = (
            q
            + s * X * (0.311 + 0.147 * i)
            + Y * (0.061 * cos(i * pi) + s * 0.023)
            - Z * (0.037 + 0.036 * i)
        )
        p = f"Charm.{s}.{i}"
        h = d - Z * (0.281 + 0.057 * (2 - i))
        bars.append((p, n, d, h, s, i))
        joint(p, d, h, n)

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


# Bake dye, seams and patina into portable textures so the exported
# player keeps them in the Yard without any procedural shaders.
def pigment(name, pixels, rough=0.76):
    image = bpy.data.images.new(
        name, width=pixels.shape[1], height=pixels.shape[0], alpha=False
    )
    image.colorspace_settings.name = "sRGB"
    rgba = np.ones((*pixels.shape[:2], 4), dtype="float32")
    rgba[:, :, :3] = np.clip(pixels, 0, 1)
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    mat = finish(name, (0.18, 0.1, 0.07), rough=rough)
    mat.use_nodes = True
    bs = mat.node_tree
    tex = bs.nodes.new("ShaderNodeTexImage")
    tex.image = image
    bs.links.new(tex.outputs["Color"], bs.nodes["Principled BSDF"].inputs["Base Color"])
    bs.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.197
    return mat


noise = np.random.default_rng(75114)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.024
oxide = 0.027 * np.sin(x * 0.213 + y * 0.127) + 0.023 * np.sin(x * 0.173 - y * 0.072)
shell = mesh.front = pigment(
    "Tarnished seed",
    np.array((0.269, 0.184, 0.106)) + (grain + oxide)[:, :, None],
    0.394,
)
straw = finish("Reed", (0.394, 0.256, 0.134), 0.137, 0.641)
loose = finish("Frayed tip", (0.591, 0.419, 0.239), 0.081, 0.709)
hemp = finish("Hemp cord", (0.107, 0.063, 0.033), 0.093, 0.721)
face = finish("Charm face", (0.093, 0.074, 0.052), 0.346, 0.316)
edge = finish("Charm edge", (0.521, 0.309, 0.101), 0.634, 0.271)
eye = finish("Pinhole", (0.916, 0.521, 0.129), 0.211, 0.163, 0.771)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


w = group("Root")
oval(hub, 0.161 * X, 0.136 * Y, 0.186 * Z, shell, w, 29, 14)
for i in range(13):
    a = tau * i / 13
    tube(
        lambda t: hub
        + V(
            (
                0.166 * sin(a) * sin(t * pi),
                0.138 * cos(a) * sin(t * pi),
                -0.184 * cos(t * pi),
            )
        ),
        0.005,
        w,
        edge,
        17,
        5,
    )
for n, q, k, h, r in legs:
    w = group(n)
    d = (k - q).normalized()
    side = r.cross(Z)
    other = side.cross(d)
    tube(
        lambda t: q.lerp(k, t),
        lambda t: 0.039 + 0.023 * sin(2 * pi * t) + 0.009 * sin(t * pi),
        w,
        shell,
        26,
        11,
    )
    for p in [q, k]:
        bead(p, 0.057, w, shell)
        ring(p + 0.023 * r, 0.057 * X, 0.061 * Y, 0.007, w, edge)
        bead(p + 0.059 * r, 0.013, w, hemp)
    for i in range(5):
        t = 0.677 + 0.061 * i
        ring(q.lerp(k, t), 0.034 * side, 0.034 * other, 0.007, w, hemp, 16, 5)
    w = group(n + ".Shin")
    tube(
        lambda t: k.lerp(h, t),
        lambda t: 0.026 - 0.013 * t + 0.003 * cos(t * 21),
        w,
        shell,
        27,
        12,
    )
    for s in sides:
        tube(
            lambda t: k.lerp(h, t) + 0.019 * s * side + 0.026 * sin(t * pi) * r,
            0.007,
            w,
            straw,
            17,
            5,
        )
        ring(k.lerp(h, 0.194 + s * 0.021), 0.031 * X, 0.031 * Y, 0.006, w, edge)
    w = group(n + ".Foot")
    oval(h, 0.017 * X, 0.017 * Y, 0.03212 * Z, edge, w, 15, 10)
for s in sides:
    w = group(f"Yoke.{s}")
    a = hub + 0.128 * s * X + 0.031 * Z
    end = a + 0.617 * s * X - 0.114 * Z
    tube(lambda t: a.lerp(end, t), lambda t: 0.023 - 0.011 * t, w, shell, 24, 10)
    for i in range(4):
        t = 0.113 + 0.244 * i
        ring(a.lerp(end, t), 0.021 * Z, 0.022 * Y, 0.009, w, hemp)
    bead(end, 0.021, w, edge)

# Open reed basket. Fine crossed spiral stakes alternate over and under
# every returning course and finish in isolated, split ends.
w = group("Head")


def basket(t, a, layer=0):
    radius = sin(pi * t) ** 0.689 * (0.157 + 0.113 * t) + layer
    return mask + V(
        (radius * sin(a), -0.084 * t * t - radius * 0.811 * cos(a), 0.817 * t)
    )


for j in range(27):
    seed = j * tau / 27
    skew = 0.487 if j % 2 else -0.471
    shift = rand(-0.113, 0.113)

    def stake(t):
        return basket(
            t, seed + skew * sin(t * pi) + shift * t, 0.006 * cos(21 * pi * t + j * pi)
        )

    tube(
        stake,
        lambda t: 0.005 + 0.003 * cos(t * pi * 0.711),
        w,
        loose if j % 4 == 0 else straw,
        41,
        6,
    )
    if j % 3:
        t = rand(0.641, 0.923)
        a = seed + skew * sin(t * pi)
        away = V((sin(a), -cos(a), 0))
        q = stake(t)
        arc(
            [
                q,
                q + 0.041 * Z + 0.036 * away,
                q + 0.066 * away,
                q + 0.083 * away - 0.089 * Z,
            ],
            lambda t: 0.006 * (1 - t),
            w,
            straw,
            12,
            5,
        )
for i in range(19):
    t = 0.051 + 0.049 * i
    tube(
        lambda v: basket(
            t + 0.007 * sin(v * tau * 6), tau * v + 0.016 * i, 0.004 * sin(v * tau * 13)
        ),
        0.006,
        w,
        hemp if i % 6 == 0 else straw,
        51,
        5,
    )
for s in sides:
    tube(lambda t: basket(t, s * 0.241, 0.011), 0.011, w, loose, 31, 6)
    p = basket(0.489, s * 0.131)
    bead(p, 0.017, w, hemp)
    bead(p - 0.013 * Y, 0.009, w, eye)
w = group("Seed")
p = hub - 0.111 * Y
oval(p, 0.106 * X, 0.079 * Y, 0.117 * Z, shell, w, 29, 16)
ring(p - 0.064 * Y, 0.061 * X, 0.069 * Z, 0.007, w, edge)
for i in range(17):
    a = i * tau / 17
    bead(p - 0.039 * Y + 0.091 * sin(a) * X + 0.097 * cos(a) * Z, 0.009, w, hemp)

for n, parent, d, h, s, i in bars:
    w = group(n)
    g = group(parent)
    arc([d, d - Y * d.y], 0.009, g, edge)
    ring(d, 0.019 * X, 0.021 * Z, 0.005, g, edge, 17)
    for j in sides:
        tube(lambda t: d.lerp(h + 0.073 * Z, t) + 0.003 * j * X, 0.003, w, straw, 6, 5)
    oval(h, 0.059 * X, 0.008 * Y, 0.112 * Z, face, w, 24, 12)
    ring(h, 0.059 * X, 0.112 * Z, 0.005, w, edge, 31)
    for j in sides:
        ring(h + j * 0.006 * Y, 0.047 * X, 0.094 * Z, 0.0024, w, hemp, 23)
        arc(
            [
                h + 0.063 * Z + j * 0.008 * Y,
                h + j * 0.009 * Y + s * 0.009 * X,
                h - 0.044 * Z + j * 0.01 * Y,
            ],
            0.002,
            w,
            edge,
        )
        bead(h + 0.019 * Z + j * 0.011 * Y, 0.004, w, eye)

mesh.finish("Mask burden")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    fan = cue(1, 18, 29, 49)
    rise = cue(11, 33, 37, 53)
    fall = cue(37, 50, 50.01, 71)
    rock = cue(54, 67, 73, 94)
    hit = beat("Hit", 0.026, 0.172, 0.319, 0.731)
    tilt = beat("Hit", 0.189, 0.477, 0.586, 0.981)
    up = beat("Victory", 0.036, 0.274, 0.613, 0.917)
    crown = beat("Victory", 0.226, 0.553, 0.641, 0.973)
    sink = beat("Yield", 0.043, 0.939)
    drop = beat("Yield", 0.314, 0.967)
    offset = V(
        (
            0.019 * sin(p)
            + 0.054 * step * cos(p)
            - 0.076 * fan
            + 0.113 * hit
            - 0.066 * sink,
            0.021 * cos(p)
            - 0.031 * step
            + 0.079 * rise
            - 0.516 * fall
            + 0.139 * hit
            - 0.074 * up,
            -0.026
            + 0.021 * sin(p)
            - 0.049 * step
            + 0.023 * step * sin(3 * p)
            - 0.116 * fan
            + 0.021 * rise
            - 0.217 * fall
            - 0.094 * hit
            - 0.059 * up
            - 0.306 * sink,
        )
    )
    body = Q(
        Z,
        0.054 * cos(p)
        + 0.131 * step * sin(p)
        - 0.123 * fan
        + 0.216 * rise
        - 0.131 * fall
        + 0.281 * hit
        - 0.343 * crown
        + 0.513 * sink,
    ) @ Q(
        X,
        0.023 * sin(p)
        + 0.043 * step
        - 0.127 * rise
        + 0.191 * fall
        - 0.184 * hit
        + 0.077 * up
        + 0.126 * drop,
    )
    key("Root", body, offset)
    key(
        "Head",
        Q(
            X,
            0.029 * cos(p)
            + 0.059 * step
            - 0.191 * rise
            + 1.391 * fall
            - 0.334 * hit
            + 0.271 * tilt
            - 0.074 * up
            + 0.947 * drop,
        )
        @ Q(
            Y,
            0.076 * sin(p)
            + 0.119 * step * cos(p)
            + 0.176 * fan
            - 0.163 * rock
            + 0.214 * hit
            + 0.411 * crown
            - 0.674 * sink,
        ),
        Z
        * (
            0.013 * sin(p)
            + 0.031 * step
            + 0.097 * rise
            + 0.063 * tilt
            + 0.081 * up
            - 0.089 * sink
        ),
    )
    key(
        "Seed",
        Q(
            Z,
            0.091 * cos(p)
            + 0.136 * step
            - 0.141 * fan
            + 0.241 * fall
            - 0.187 * hit
            + 0.361 * crown
            - 0.267 * drop,
        )
        @ Q(
            X,
            0.081 * sin(p)
            + 0.073 * step
            + 0.233 * rise
            - 0.214 * fall
            - 0.176 * hit
            - 0.246 * up
            + 0.363 * sink,
        ),
    )
    for i, (n, q, k, h, r) in enumerate(legs):
        phase = p + tau * i / 3
        swing = step * max(0, sin(phase) - 0.5) ** 2
        target = h - 0.146 * step * cos(phase) * Y + 0.464 * swing * Z
        a = hub + offset + body @ (q - hub)
        top, low, slide = solve(q, k, h, a, target, r + Z * 0.147)
        key(n, body.inverted() @ top, body.inverted() @ slide)
        key(n + ".Shin", top.inverted() @ low)
        key(n + ".Foot", low.inverted())
    for s in sides:
        key(
            f"Yoke.{s}",
            Q(
                Y,
                -s
                * (
                    0.037 * cos(p)
                    + 0.096 * step
                    + 0.296 * fan
                    + 0.246 * rise
                    - 0.073 * fall
                    + 0.286 * hit
                    + 0.641 * up
                    - 0.146 * sink
                ),
            )
            @ Q(
                Z,
                -s
                * (
                    0.071 * sin(p)
                    + 0.089 * step
                    + 0.217 * rise
                    + 0.443 * fall
                    - 0.131 * hit
                    + 0.314 * crown
                    - 0.121 * drop
                ),
            ),
        )
    for n, parent, d, h, s, i in bars:
        phase = p + 0.679 * i
        flip = cue(2 + 4 * i, 9 + 4 * i, 26 + 4 * i, 54 + 4 * i)
        key(
            n,
            Q(
                Z,
                -s
                * (
                    0.257
                    + 0.146 * i
                    + 0.158 * sin(phase)
                    + 0.723 * step
                    + 1.387 * flip
                    - 0.173 * rock
                    + 0.497 * hit
                    - 0.961 * crown
                    - 0.464 * drop
                ),
            )
            @ Q(
                X,
                0.137 * cos(phase)
                + 0.217 * step
                - 0.238 * rise
                - 0.476 * fall
                + 0.481 * rock
                + 0.397 * tilt
                - 0.287 * up
                + 0.241 * drop,
            ),
        )


bake(rig, tuple(counts.values()), pose)
