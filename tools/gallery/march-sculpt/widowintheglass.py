"""Widow in the Glass • Widow in the Glass. Blender 4.3 -- model.glb."""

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
    "Widow in the Glass", bpy.data.armatures.new("glasswood")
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
rng = random.Random(71812)
rand = rng.uniform
hub = V((0, -0.091, 1.632))
bones["Root"].head = hub
bones["Root"].tail = hub + 0.246 * Z
joint("Head", hub, hub - 0.169 * Y, "Root")
joint("Tail", hub - 0.114 * Z, hub - 0.502 * Z, "Root")
plates = []
for s in sides:
    for i in range(4):
        a = V((s * 0.094, 0.02, 0.103 - 0.059 * i))
        q = V((s * (0.23 + i * 0.043), 0.089, 0.586 - 0.203 * i))
        k = V((s * (0.419 + i * 0.108), 0.147, 0.907 - 0.369 * i))
        h = V((s * (0.584 + i * 0.129), 0.033, 1.072 - 0.567 * i))
        n = f"Leg.{s}.{i}"
        plates.append((n, a, q, k, h, s, i))
        joint(n, hub + a, hub + k, "Root")
        joint(n + ".Knee", hub + k, hub + h, n)
    fang = hub + V((s * 0.079, -0.096, 0.097))
    joint(f"Jaw.{s}", fang, fang + 0.183 * F, "Head")
mirrors = []
for s in sides:
    for i, (x, y, z) in enumerate(
        [(0.931, 0.314, 1.063), (1.619, -0.287, 0.074), (0.873, 0.239, -0.966)]
    ):
        c = hub + V((s * x, 0.249 * s + y, z + 0.048 * s))
        n = f"Mirror.{s}" if i == 1 else f"Pane.{s}.{i}"
        mirrors.append((n, c, s, i))
        joint(n, c, c + 0.316 * Z, "Root")
        joint(n + ".Spider", c - 0.064 * Y, c - 0.064 * Y + 0.142 * Z, n)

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


noise = np.random.default_rng(72332)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.008
dust = np.cos(x * 0.124 + y * 0.019) * 0.008 + 0.011 * np.sin(
    x * 0.056 + np.cos(y * 0.093)
)
velvet = mesh.front = pigment(
    "Obsidian velvet",
    np.array((0.027, 0.021, 0.045)) + (grain + dust)[:, :, None],
    0.299,
)
black = finish("Vacancy", (0.004, 0.003, 0.009), 0.396, 0.149)
glass = finish("Mirror backing", (0.127, 0.176, 0.267), 0.391, 0.437)
fracture = finish("Fissure", (0.469, 0.671, 0.928), 0.213, 0.646, 0.169)
bronze = finish("Lead rim", (0.244, 0.147, 0.079), 0.428, 0.531)
silk = finish("Coiled web", (0.587, 0.407, 0.247), 0.212, 0.341, 0.168)
eye = finish("Wick eyes", (0.913, 0.461, 0.107), 0.219, 0.146, 1.279)
red = finish("Orange throat", (0.726, 0.219, 0.014), 0.186, 0.316, 0.418)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


# Negative body. The cut velvet shell drops into a rolled black edge with
# two ember-glints hidden under the sternum. Each leg has a flexible elbow.
w = group("Root")
oval(hub, 0.212 * X, 0.161 * Y, 0.158 * Z, velvet, w, 28, 14)
for n, a, q, k, h, s, i in plates:
    a, q, k, h = (hub + v for v in (a, q, k, h))
    g = group(n)
    b = group(n + ".Knee")

    def first(t):
        return a.lerp(k, t) + 0.71 * sin(pi * t) * (q - (k + a) * 0.5)

    def marrow(t):
        return 0.044 - 0.015 * t + 0.007 * cos(11 * t)

    def last(t):
        return k.lerp(h, t) + sin(pi * t) * (0.037 * Z - 0.039 * Y)

    tube(first, marrow, g, velvet, 19, 11)
    tube(last, lambda t: 0.033 * (1.01 - t**1.6), b, velvet, 13, 8)
    for v in [-1, 1]:
        tube(
            lambda t: first(t) - 0.811 * marrow(t) * Y + 0.016 * v * X,
            0.006,
            g,
            black if v == 1 else glass,
            19,
            4,
        )
    bead(k, 0.026, b, glass)
    for j in range(7):
        t = 0.291 + 0.063 * j
        c = first(t)
        arc(
            [c, c + 0.059 * s * X + 0.029 * Z, c + 0.091 * s * X + 0.061 * Z],
            lambda t: 0.004 * (1 - t),
            g,
            black,
            4,
            4,
        )
    for d in [1, -1]:
        c = first(0.196)
        bead(c + 0.033 * Y * d, 0.012, g, bronze)
w = group("Tail")


def abdomen(t, v):
    a = tau * v
    b = sin(t * pi) ** 0.643 * (1.321 - 0.829 * t) * (0.991 + 0.034 * cos(12 * a))
    return hub + V((0.169 * b * sin(a), 0.031 - 0.137 * b * cos(a), -0.063 - 0.628 * t))


grid(39, 48, lambda t, v: (abdomen(t, v), w, (v, t)), velvet)
for i in range(9):
    v = i / 9
    tube(
        lambda t: abdomen(t, v),
        lambda t: 0.012 * sin(t * pi),
        w,
        glass if i % 2 else black,
        24,
        5,
    )
for s in sides:
    arc(
        [
            abdomen(0.173, s * 0.061),
            abdomen(0.417, 0),
            abdomen(0.588, s * 0.047),
            abdomen(0.663, 0),
        ],
        0.007,
        w,
        red,
        19,
    )

w = group("Head")
c = hub + 0.073 * Z - 0.089 * Y
oval(c, 0.164 * X, 0.121 * Y, 0.132 * Z, velvet, w, 25, 16)
for s in sides:
    for j, (x, z, r) in enumerate(
        [
            (0.031, 0.031, 0.027),
            (0.081, 0.047, 0.018),
            (0.104, 0.011, 0.014),
            (0.049, 0.082, 0.011),
        ]
    ):
        q = c + V((s * x, -0.121 + x * 0.421, z))
        bead(q, r * 1.39, w, black)
        bead(q - r * 0.639 * Y, r, w, eye if j == 0 else red)
        ring(q - r * 0.531 * Y, 1.26 * r * X, 1.37 * r * Z, 0.003, w, bronze, 18, 4)
    d = c + 0.072 * s * X - 0.075 * Y - 0.031 * Z
    p = d - 0.168 * Y + 0.011 * s * X - 0.044 * Z
    wj = group(f"Jaw.{s}")
    oval(d, 0.059 * X, 0.067 * Y, 0.071 * Z, black, wj, 18, 9)
    arc(
        [d, d - 0.079 * Y + 0.049 * s * X, p, p - 0.061 * s * X - 0.031 * Z],
        lambda t: 0.027 * (1 - t**2),
        wj,
        glass,
        16,
        8,
    )
    tube(lambda t: d + t * (p - d) + 0.041 * s * X, 0.006, wj, bronze, 12, 5)

# Six floating plates, forged as individual slivers. A woven spider hangs
# on each face. Veins return down the cooler quicksilver on the reverse.
for ordinal, (n, c, s, i) in enumerate(mirrors):
    w = group(n)
    count = 13
    roll = s * (0.341 + 0.387 * i)
    u = cos(roll) * X + sin(roll) * Z
    v = -sin(roll) * X + cos(roll) * Z
    outline = []
    for j in range(count):
        a = tau * j / count
        f = rand(0.783, 1.146)
        outline.append(0.411 * f * cos(a) * u + 0.517 * f * sin(a) * v)
    for j, p in enumerate(outline):
        e = outline[(j + 1) % count]
        a, b = c + p, c + e

        def edge(t):
            return a.lerp(b, t) + sin(11 * t + j) * 0.009 * Z

        tube(edge, 0.018, w, bronze, 6, 6)
        for face in (1, -1):
            depth = 0.042 * face
            q = c + Y * (depth + rand(-0.011, 0.011))
            grid(
                5,
                3,
                lambda t, z: (q.lerp(edge(z) + depth * Y, t), w, (t, z)),
                glass if face > 0 else (velvet if j % 4 else black),
                face < 0,
            )
            tube(
                lambda t: edge(t) + depth * Y,
                0.011,
                w,
                glass if face > 0 else silk,
                7,
                5,
            )
            grid(
                3,
                1,
                lambda t, z: (edge(t) + z * depth * Y, w, (t, z)),
                bronze,
                face < 0,
            )
            pt = c + face * 0.053 * Y

            def thread(t):
                return pt + p * t + 0.013 * sin(t * pi) * sin(12 * t + j) * v

            tube(thread, 0.0036, w, fracture if face > 0 else silk, 13, 4)
            for f in [0.456, 0.793]:
                P = thread(f)
                arc(
                    [P, P + 0.069 * e + 0.017 * p, P + 0.137 * e - 0.021 * p],
                    0.003,
                    w,
                    fracture if face > 0 else silk,
                    6,
                    4,
                )
        if j % 3 == 0:
            bead(a, 0.022, w, silk)
            bead(a + 0.039 * Y, 0.017, w, fracture)
    for j in range(count):
        p = outline[j]
        e = outline[(j + 1) % count]
        for face in (-1, 1):
            q = c + face * 0.061 * Y
            a = rand(0.521, 0.726)
            tube(
                lambda t: q + p.lerp(e, t) * (a - 0.087 * sin(pi * t)),
                0.0028,
                w,
                silk if face < 0 else fracture,
                9,
                4,
            )
    q = c - 0.078 * Y
    w = group(n + ".Spider")
    oval(q, 0.051 * u, 0.038 * Y, 0.061 * v, bronze, w)
    oval(q - 0.092 * v, 0.049 * u, 0.023 * Y, 0.089 * v, velvet, w)
    if ordinal != 4:
        bead(q - 0.041 * Y, 0.019, w, eye)
    for sign in sides:
        for j in range(4):
            a = q + sign * 0.031 * u + (j - 1.5) * 0.019 * v
            b = q + sign * (0.161 - 0.017 * j) * u + (j - 1.389) * 0.091 * v - 0.012 * Y
            k = b.lerp(a, 0.443) + sign * 0.043 * u + 0.053 * v
            arc([a, k, b], lambda t: 0.011 - 0.008 * t, w, silk, 8, 4)

mesh.finish("The flaw in the looking glass")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    fold = cue(2, 19, 27, 47)
    draw = cue(19, 34, 39, 51)
    lunge = cue(37, 50, 50.01, 78)
    recover = cue(51, 63, 72, 93)
    hit = beat("Hit", 0.036, 0.237, 0.321, 0.731)
    whip = beat("Hit", 0.181, 0.508, 0.589, 0.967)
    crown = beat("Victory", 0.024, 0.339, 0.614, 0.936)
    spin = beat("Victory", 0.196, 0.499, 0.636, 0.969)
    fade = beat("Yield", 0.046, 0.966)
    shatter = beat("Yield", 0.299, 0.991)
    offset = V(
        (
            0.021 * cos(p)
            + 0.134 * step * sin(p)
            + 0.126 * fold
            - 0.109 * hit
            - 0.083 * shatter,
            0.024 * sin(p)
            + 0.116 * step * cos(p)
            + 0.163 * draw
            - 1.476 * lunge
            + 0.244 * hit
            + 0.163 * spin,
            0.021 * sin(p)
            + 0.061 * step * cos(2 * p)
            - 0.043 * fold
            + 0.131 * draw
            - 0.036 * lunge
            + 0.063 * hit
            + 0.196 * crown
            - 0.048 * fade,
        )
    )
    body = Q(
        Y,
        0.057 * cos(p)
        + 0.088 * step * sin(p)
        - 0.096 * fold
        + 0.127 * lunge
        - 0.119 * hit
        + 0.139 * spin
        - 0.171 * fade,
    ) @ Q(
        Z,
        0.059 * sin(p)
        + 0.093 * step * cos(p)
        + 0.191 * fold
        - 0.114 * lunge
        - 0.196 * hit
        - 0.117 * crown
        + 0.133 * shatter,
    )
    key("Root", body, offset)
    key(
        "Head",
        Q(
            X,
            0.069 * sin(p)
            + 0.081 * step
            - 0.417 * fold
            + 0.291 * lunge
            - 0.331 * hit
            + 0.273 * crown
            + 0.436 * fade,
        )
        @ Q(
            Z,
            0.123 * cos(p)
            + 0.157 * draw
            - 0.481 * whip
            + 0.694 * spin
            - 0.191 * shatter,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.119 * sin(p)
            + 0.147 * step
            - 0.317 * draw
            - 0.716 * lunge
            + 0.284 * recover
            + 0.431 * hit
            + 0.361 * crown
            - 0.278 * fade,
        ),
    )
    for s in sides:
        key(
            f"Jaw.{s}",
            Q(
                Z,
                s
                * (
                    0.077 * sin(p)
                    + 0.196 * step
                    + 0.531 * draw
                    - 0.149 * lunge
                    + 0.379 * whip
                    + 0.339 * spin
                    - 0.214 * fade
                ),
            ),
        )
    for n, a, q, k, h, s, i in plates:
        phase = p - s * i * 0.741
        reach = cue(13 + 4 * i, 27 + 4 * i, 31 + 4 * i, 59 + 4 * i)
        key(
            n,
            Q(
                X,
                0.081 * sin(phase)
                + 0.186 * step * cos(phase)
                - 0.273 * reach
                + 0.164 * hit
                + 0.336 * crown
                - 0.309 * fade,
            )
            @ Q(
                Z,
                -s
                * (
                    0.113 * cos(phase)
                    + 0.144 * step * sin(phase)
                    + 0.311 * reach
                    + 1.09 * lunge
                    - 0.326 * whip
                    + 0.541 * spin
                    + 0.612 * shatter
                ),
            ),
        )
        key(
            n + ".Knee",
            Q(
                Y,
                s
                * (
                    0.137 * cos(phase)
                    + 0.159 * step
                    - 0.327 * fold
                    + 0.199 * recover
                    + 0.214 * hit
                    + 0.283 * spin
                    - 0.681 * fade
                ),
            )
            @ Q(
                Z,
                -s
                * (
                    0.137 * step
                    - 0.373 * draw
                    + 0.496 * lunge
                    + 0.331 * crown
                    - 0.119 * fade
                ),
            ),
        )
    for j, (n, c, s, i) in enumerate(mirrors):
        phase = p + tau * j / 6
        blink = cue(3 + j * 3, 11 + j * 3, 21 + j * 3, 33 + j * 3)
        turn = Q(
            Y,
            0.061 * sin(phase)
            + 0.133 * step
            + 0.316 * blink
            + 0.341 * recover
            - 0.613 * whip
            + 1.684 * spin
            + 0.767 * shatter,
        )
        tilt = Q(
            Z,
            -s
            * (
                0.111 * cos(phase)
                + 0.169 * step
                + 0.173 * fold
                + 0.514 * draw
                - 0.116 * lunge
                - 0.381 * hit
                + 0.239 * spin
                + 0.689 * fade
            ),
        )
        key(
            n,
            tilt @ turn,
            V(
                (
                    s
                    * (
                        0.036 * sin(phase)
                        + 0.057 * step
                        + 0.076 * draw
                        - 0.123 * recover
                        - 0.069 * hit
                        + 0.121 * crown
                        - 0.237 * shatter
                    ),
                    0.077 * cos(phase)
                    + 0.081 * step
                    - 0.263 * blink
                    + 0.966 * lunge
                    + 0.261 * whip
                    - 0.127 * spin
                    + 0.193 * fade,
                    0.031 * cos(phase)
                    + 0.033 * step
                    + 0.053 * draw
                    + 0.064 * hit
                    - 0.044 * spin
                    - (-0.069 if i == 2 else 0.478) * fade,
                )
            ),
        )
        key(
            n + ".Spider",
            Q(
                Y,
                0.113 * sin(phase)
                + 0.239 * step
                + 0.346 * blink
                - 0.436 * recover
                + 0.667 * hit
                - 0.761 * crown
                + 0.291 * shatter,
            ),
            V(
                (
                    s
                    * (
                        0.016 * sin(phase)
                        + 0.053 * blink
                        - 0.049 * draw
                        + 0.061 * spin
                        - 0.033 * fade
                    ),
                    -0.016 * step
                    - 0.071 * blink
                    - 0.016 * hit
                    - 0.041 * lunge
                    - 0.036 * crown,
                    0.017 * cos(phase)
                    + 0.056 * step
                    - 0.079 * blink
                    + 0.047 * lunge
                    - 0.036 * hit
                    + 0.059 * spin
                    - 0.084 * fade,
                )
            ),
        )


bake(rig, tuple(counts.values()), pose)
