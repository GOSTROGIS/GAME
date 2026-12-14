"""The Orchard Below • Cemetery canopy. Blender 4.3 -- model.glb."""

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
    "The Orchard Below", bpy.data.armatures.new("pallid-root-communion")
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
rng = random.Random(63526)
rand = rng.uniform
hub = V((0, 0, 0.814))
bones["Root"].head = hub
bones["Root"].tail = hub + 0.213 * Z
heart = V((0, -0.494, 1.431))
joint("Head", heart, heart + 0.377 * Z, "Root")
trees = []
for i, (x, y, z, dx, dy) in enumerate(
    [
        (1.111, -0.157, 2.271, 0.274, 0.019),
        (-1.109, -0.143, 2.364, -0.192, -0.113),
        (0.021, 0.407, 2.533, -0.046, -0.181),
        (0.587, -0.212, 2.419, 0.147, 0.137),
        (-0.596, -0.231, 2.457, -0.046, -0.116),
        (0.896, 0.557, 2.281, 0.227, 0.213),
        (-0.846, 0.493, 2.296, -0.174, 0.014),
    ]
):
    q = V((x, y, 0.917))
    top = V((x + dx, y + dy, z))
    n = "Arbor.1" if i == 0 else "Arbor.-1" if i == 1 else f"Tree.{i}"
    joint(n, q, top, "Root")
    trees.append((n, q, top))
graves = []
for i in range(4):
    q = V(((i - 1.5) * 0.523, 0.177 if i % 2 else -0.133, 0.939))
    goal = V(
        ((i - 1.5) * 0.61, 0.057 if i % 2 else -0.019, 1.963 + 0.107 * sin(i * 1.437))
    )
    joint(f"Branch.{i}", q, goal, "Root")
    joint(f"Plot.{i}", goal, goal + 0.194 * Z, f"Branch.{i}")
    graves.append((q, goal))
roots = []
for i in range(12):
    a = tau * i / 12
    q = hub + V((1.294 * sin(a), -0.747 * cos(a), 0.004))
    n = f"Bundle.{i}"
    joint(n, q, q - 0.319 * Z, "Root")
    roots.append((n, q, a))
for i in range(3):
    q = hub + V(((i - 1) * 0.421, -0.611, 0.033))
    joint(f"Graft.{i}", q, q - 0.513 * Y, "Root")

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


noise = np.random.default_rng(63986)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.043
striations = (
    0.057 * np.sin(0.591 * x + np.cos(y * 0.134) * 0.946)
    + 0.044 * np.cos(0.211 * x + 0.022 * y)
    + 0.029 * np.sin(0.581 * y + 0.916 * x)
)
wood = mesh.front = pigment(
    "Twisted willow", np.array((0.336, 0.259, 0.177)) + (grain + striations)[:, :, None]
)
dark = finish("Silt", (0.029, 0.021, 0.014))
stone = finish("Tombstone", (0.194, 0.179, 0.139), 0.134, 0.693)
pale = finish("Names", (0.443, 0.417, 0.286), 0.216, 0.431)
leaf = finish("Falling leaf", (0.324, 0.179, 0.021), 0.223, 0.414)
vein = finish("Saffron vein", (0.491, 0.308, 0.087), 0.386, 0.319)
gold = finish("Keeper light", (0.961, 0.664, 0.216), 0.177, 0.296, 1.471)
bark = finish("Grey bark", (0.157, 0.119, 0.077))
moss = finish("Parasite", (0.111, 0.103, 0.046))


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


# Underground canopy. The lower bole splits into twelve separate, crooked
# destinations and the lateral roots cross over both neighbouring bundles.
w = group("Root")
oval(hub, 1.387 * X, 0.813 * Y, 0.161 * Z, dark, w, 37, 18)
for i in range(127):
    a = i * 2.431
    r = sqrt((i + 0.53) / 127)
    along = X * sin(a) - Y * cos(a)
    q = hub + V(
        (1.361 * sin(a) * r, -0.807 * cos(a) * r, 0.131 - 0.036 * r + 0.033 * sin(i))
    )
    oval(
        q,
        0.169 * along,
        0.093 * along.cross(Z),
        0.057 * Z,
        moss if i % 3 else wood,
        w,
        9,
        5,
    )
for n, q, a in roots:
    w = group(n)
    axis = V((sin(a), -cos(a), 0))
    perpendicular = axis.cross(Z)
    end = hub + 0.344 * axis + 0.179 * perpendicular - 0.516 * Z

    def stem(t):
        return (
            q.lerp(end, t)
            + 0.237 * axis * sin(pi * t)
            + 0.117 * perpendicular * sin(t * tau)
            + 0.061 * Z * sin(5 * t)
        )

    def anchor(t):
        return mix("Root", n, ease(min(1, t * 4)))

    tube(stem, lambda t: 0.106 - 0.076 * t, anchor, wood, 22, 10)
    for j in range(4):

        def strand(t):
            b = 0.5 * pi * j + 7 * t
            return stem(t) + (0.097 - 0.049 * t) * (perpendicular * cos(b) + sin(b) * Z)

        tube(
            strand, lambda t: 0.023 - 0.018 * t, anchor, bark if j % 2 else wood, 19, 6
        )
        if j == 2:
            arc(
                [
                    strand(0.373),
                    strand(0.433) + perpendicular * 0.193,
                    strand(0.632) + perpendicular * 0.326,
                    strand(0.83) + perpendicular * 0.377,
                ],
                lambda t: 0.032 - 0.023 * t,
                anchor(0.613),
                wood,
                17,
            )
    for j in range(6):
        t = 0.119 + 0.109 * j
        c = stem(t) + axis * 0.084
        r = rand(0.096, 0.253)
        arc(
            [
                c,
                c + 0.031 * axis - 0.041 * Z,
                c + perpendicular * 0.039 - 0.071 * Z,
                c - 0.042 * axis - r * Z,
            ],
            lambda x: 0.011 * (1 - x),
            anchor(t),
            wood,
            11,
            5,
        )
    for j in range(21):
        b = rand(-0.044, 0.424)
        c = q + 0.111 * axis + b * perpendicular + Z * rand(-0.051, 0.076)
        size = rand(0.061, 0.127)
        oval(
            c,
            size * axis,
            size * 0.541 * perpendicular,
            0.019 * Z,
            leaf if j % 4 == 1 else moss,
            w,
            7,
            4,
        )


# Grooved bark. Each seam corkscrews at its own pitch and terminates in a fork.
def bough(q, k, w, r, index):
    d = (k - q).normalized()
    orth = d.cross(Y).normalized()
    other = d.cross(orth)

    def heartwood(t):
        return q.lerp(k, t) + sin(pi * t) * (
            orth * (0.059 * sin(8 * t + index)) + 0.061 * other * cos(5 * t + index)
        )

    def radius(t):
        return r * (1.29 - 0.736 * t + 0.116 * sin(16 * t + index))

    tube(heartwood, radius, w, wood, 31, 11)
    for j in range(7):

        def groove(t):
            a = j * tau / 7 + 2.9 * t + 0.281 * sin(t * 8 + j)
            return heartwood(t) + 0.936 * radius(t) * (orth * cos(a) + other * sin(a))

        tube(
            groove, lambda t: r * (0.194 - 0.071 * t), w, wood if j % 3 else bark, 27, 5
        )
        if j == 1:
            tube(lambda t: groove(t) - 0.014 * Y, 0.004, w, vein, 28, 4)
        if j in (1, 4):
            c = groove(0.533)
            for h in range(5):
                oval(
                    c + V((0.091 * r * h, -0.021, h * 0.041)),
                    0.051 * X,
                    0.041 * Y,
                    0.011 * Z,
                    leaf if h % 2 else moss,
                    w,
                    11,
                    4,
                )


for i, (n, q, k) in enumerate(trees):
    w = group(n)
    bough(q, k, w, 0.079, i)
    for j in range(6):
        a = tau * j / 6
        axis = V((sin(a), cos(a), 0))
        c = q + 0.336 * Z
        d = q + 0.283 * axis - 0.083 * Z
        arc(
            [c, q + 0.074 * axis + 0.171 * Z, q + 0.136 * axis, d],
            lambda t: 0.038 - 0.021 * t,
            lambda t: mix(n, "Root", t),
            wood,
            15,
        )
        tip = k + axis * rand(0.121, 0.273) + Z * rand(0.061, 0.207)
        arc(
            [k - 0.166 * Z, k + 0.021 * axis, k + 0.111 * axis + 0.097 * Z, tip],
            lambda t: 0.029 - 0.019 * t,
            w,
            wood,
            13,
        )
        for h in sides:
            twig = tip + 0.091 * axis + h * axis.cross(Z) * 0.053 + 0.027 * Z
            arc(
                [tip, tip + 0.041 * axis + 0.043 * Z, twig],
                lambda t: 0.012 - 0.011 * t,
                w,
                bark,
                8,
                5,
            )
            for m in range(2):
                oval(
                    twig + 0.023 * m * axis,
                    0.041 * axis,
                    0.021 * axis.cross(Z),
                    0.009 * Z,
                    leaf if m else moss,
                    w,
                    7,
                    4,
                )


# Grave slabs have a real underside, a rolled bevel and an inscribed rail.
def slab(q, a, b, c, ext, w):
    def bevel(t, v):
        points = [(-a, -b), (a, -b), (a, b), (-a, b), (-a, -b)]
        i = min(3, int(t * 4))
        s = t * 4 - i
        x = points[i][0] * (1 - s) + points[i + 1][0] * s
        y = points[i][1] * (1 - s) + points[i + 1][1] * s
        r, z = [
            (0.001, -c),
            (0.916, -c),
            (1, -c * 0.713),
            (1, c * 0.661),
            (0.916, c),
            (0.001, c),
        ][round(v * 5)]
        return q + ext @ V((x * r, y * r, z))

    grid(32, 5, lambda t, v: (bevel(t, v), w, (t, v)), stone)
    for t in [0.214, 0.599, 0.773]:
        tube(lambda v: bevel(v, t), 0.009, w, pale if t == 0.773 else dark, 32, 5)
    for i in range(14):
        x = rand(-0.69, 0.69) * a
        y = rand(-0.79, 0.79) * b
        p = q + ext @ V((x, y, c + 0.003))
        tube(lambda t: p + t * (ext @ V((0.011, 0.024, 0))), 0.0026, w, pale, 2, 4)


w = group("Head")
slab(heart, 0.191, 0.262, 0.086, Q(X, pi / 2), w)
for i in range(3):
    ring(
        heart - 0.089 * Y,
        0.113 * X * (1 - i * 0.211),
        0.163 * Z * (1 - i * 0.211),
        0.007,
        w,
        pale if i == 1 else vein,
        26,
    )
for i in range(11):
    a = i * tau / 11
    bead(
        heart - 0.096 * Y + 0.131 * sin(a) * X + 0.204 * cos(a) * Z,
        0.011,
        w,
        gold if i % 3 == 0 else vein,
    )
for s in sides:
    arc(
        [
            heart + s * 0.083 * X - 0.514 * Z,
            heart + s * 0.214 * X - 0.133 * Z,
            heart + s * 0.158 * X + 0.219 * Z,
            heart + s * 0.093 * X + 0.406 * Z,
        ],
        lambda t: 0.051 - 0.034 * t,
        w,
        wood,
        22,
    )
    arc(
        [
            heart + s * 0.199 * X,
            heart + s * 0.136 * X - 0.117 * Y + 0.071 * Z,
            heart - 0.135 * Y + 0.081 * Z,
        ],
        0.023,
        w,
        wood,
        14,
    )
for i, (q, d) in enumerate(graves):
    n = f"Branch.{i}"
    bough(q, d, group(n), 0.051, 3 * i + 1)
    w = group(f"Plot.{i}")
    ext = (
        Q(Z, rand(-0.351, 0.351))
        @ Q(X, rand(-0.156, 0.106))
        @ Q(Y, rand(-0.196, 0.196))
    )
    slab(d, 0.187, 0.256, 0.063, ext, w)
    for j in range(7):
        a = tau * j / 7
        p = d + ext @ V((0.176 * sin(a), 0.246 * cos(a), -0.036))
        arc(
            [p, p - 0.081 * Z, p - 0.163 * Z - 0.061 * Y],
            lambda t: 0.006 * (1 - t),
            w,
            wood,
            9,
            4,
        )
        bead(p, 0.011, w, leaf)
# Root jail around the cenotaph. Thread the hanging boughs back through the
# orchard; each strand keeps a root end when its grave slab is lifted.
w = group("Head")
for s in sides:
    for j in range(4):

        def vault(t):
            a = pi * t
            return heart + V(
                (
                    s * ((0.231 + 0.013 * j) * sin(a) + 0.022 * sin(17 * t + j)),
                    0.024 * cos(21 * t + j) - 0.069,
                    -0.537 * cos(a),
                )
            )

        tube(vault, lambda t: 0.013 + 0.006 * sin(t * pi), w, wood, 26, 6)
    for j in range(3):

        def bind(t):
            return heart + V(
                (
                    s * 0.204 * cos(pi * t),
                    -0.091 - 0.034 * sin(t * pi),
                    0.149 * (j - 1) + 0.014 * sin(11 * t + s),
                )
            )

        tube(bind, 0.012, w, wood, 18, 6)
for i, (q, d) in enumerate(graves):
    n = f"Plot.{i}"
    trunk, low, top = trees[[1, 4, 3, 0][i]]
    for j in range(4):
        a = tau * j / 4 + 0.276
        start = d + V((0.167 * cos(a), 0.219 * sin(a), -0.014))
        c = low.lerp(top, 0.284 + 0.087 * j)

        def cord(t):
            return start.lerp(c, t) + sin(t * pi) * V(
                (0.032 * sin(12 * t + j), 0.019 * cos(16 * t + j), -0.143 - 0.049 * j)
            )

        tube(
            cord,
            lambda t: 0.014 + 0.005 * sin(17 * t + j),
            lambda t: mix(n, trunk, ease(t)),
            wood,
            23,
            6,
        )

for i in range(3):
    n = f"Graft.{i}"
    q = hub + V(((i - 1) * 0.421, -0.611, 0.033))

    def graft(t):
        return q + V(
            (0.049 * sin(t * 8 + i) * t, -0.161 * t, 0.043 * cos(t * 10 + i) * t)
        )

    w = group(n)
    tube(graft, lambda t: 0.061 - 0.044 * t, w, wood, 19, 11)
    for j in range(5):
        a = tau * j / 5
        direction = X * sin(a) + Z * cos(a)
        arc(
            [
                q,
                graft(0.391) + 0.044 * direction,
                graft(0.781) + 0.027 * direction,
                graft(1),
            ],
            0.008,
            w,
            vein,
            13,
        )
        arc(
            [
                graft(0.717),
                graft(1) + 0.057 * direction,
                graft(1) + 0.071 * direction - 0.071 * Y,
            ],
            lambda t: 0.013 * (1 - t),
            w,
            wood,
            8,
            5,
        )
    bead(graft(1), 0.019, w, gold)

mesh.finish("The grave orchard")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    drag = cue(4, 21, 31, 51)
    heave = cue(13, 34, 43, 54)
    burst = cue(37, 50, 50.01, 74)
    sap = cue(51, 63, 76, 93)
    hit = beat("Hit", 0.014, 0.211, 0.341, 0.789)
    bow = beat("Hit", 0.226, 0.514, 0.691, 0.993)
    rise = beat("Victory", 0.023, 0.371, 0.581, 0.847)
    reach = beat("Victory", 0.216, 0.566, 0.629, 0.973)
    sink = beat("Yield", 0.019, 0.961)
    rot = beat("Yield", 0.241, 0.981)
    offset = V(
        (
            0.017 * sin(p)
            + 0.117 * step * cos(p)
            - 0.061 * drag
            + 0.121 * hit
            + 0.071 * reach,
            0.041 * cos(p)
            + 0.133 * step * sin(p)
            + 0.139 * drag
            - 0.319 * burst
            + 0.163 * hit
            - 0.071 * rise,
            0.034 * sin(p)
            + 0.114 * step
            + 0.019 * step * cos(2 * p)
            + 0.139 * heave
            + 0.096 * burst
            + 0.149 * hit
            + 0.216 * rise
            + 0.047 * sink,
        )
    )
    body = Q(
        Z,
        0.031 * sin(p)
        + 0.083 * step * cos(p)
        + 0.191 * drag
        - 0.141 * burst
        - 0.157 * hit
        + 0.419 * reach
        - 0.294 * rot,
    ) @ Q(
        Y,
        0.019 * cos(p)
        + 0.069 * step * sin(p)
        - 0.043 * drag
        + 0.041 * burst
        - 0.099 * hit
        + 0.049 * rise
        - 0.026 * sink,
    )
    key("Root", body, offset)
    key(
        "Head",
        Q(
            Z,
            0.049 * cos(p)
            + 0.074 * step
            - 0.236 * drag
            + 0.163 * burst
            - 0.327 * hit
            + 0.367 * rise
            + 0.214 * sink,
        )
        @ Q(
            X,
            0.063 * sin(p)
            + 0.153 * step
            - 0.317 * heave
            + 0.316 * burst
            - 0.263 * hit
            - 0.244 * reach
            + 0.467 * rot,
        ),
    )
    for i, (n, q, k) in enumerate(trees):
        phase = p - 0.713 * i
        s = 1 if q.x > 0 else -1
        key(
            n,
            Q(
                X,
                0.047 * sin(phase)
                + 0.091 * step
                - 0.156 * drag
                + 0.274 * burst
                - 0.194 * hit
                + 0.187 * bow
                - 0.211 * rise
                + 0.341 * rot,
            )
            @ Q(
                Y,
                s
                * (
                    0.061 * cos(phase)
                    - 0.133 * step
                    + 0.187 * heave
                    - 0.291 * burst
                    + 0.249 * hit
                    + 0.311 * rise
                    - 0.423 * sink
                ),
            ),
        )
    for i, (q, k) in enumerate(graves):
        phase = p - i * 1.137
        lift = cue(4 + i * 5, 16 + i * 5, 38 + i * 2, 57 + i * 3)
        key(
            f"Branch.{i}",
            Q(
                X,
                0.097 * sin(phase)
                + 0.144 * step
                - 0.203 * drag
                + 0.241 * burst
                - 0.316 * hit
                - 0.177 * rise
                - 0.414 * rot,
            ),
        )
        key(
            f"Plot.{i}",
            Q(
                Y,
                0.114 * sin(phase)
                + 0.174 * step
                + 0.261 * lift
                - 0.314 * burst
                + 0.417 * hit
                - 0.521 * reach
                + 0.331 * rot,
            )
            @ Q(
                X,
                0.049 * cos(phase)
                + 0.281 * heave
                - 0.344 * burst
                + 0.371 * bow
                - 0.371 * rise
                + 0.811 * sink,
            ),
            Z
            * (
                0.041 * cos(phase)
                + 0.109 * step
                + 0.363 * lift
                + 0.171 * hit
                + 0.361 * reach
                - 0.117 * sink
            ),
        )
    for i, (n, q, a) in enumerate(roots):
        phase = p - a * 3
        key(
            n,
            Q(
                Z,
                0.081 * sin(phase)
                + 0.187 * step * cos(phase)
                + 0.181 * drag
                - 0.236 * burst
                + 0.177 * hit
                + 0.191 * reach
                - 0.166 * rot,
            ),
            Z
            * (
                0.016 * sin(phase)
                + 0.171 * step * max(0, sin(phase))
                + 0.091 * heave
                + 0.076 * hit
                + 0.119 * rise
                + 0.141 * sink
            ),
        )
    for i in range(3):
        n = f"Graft.{i}"
        phase = p - 0.613 * i
        streak = cue(37 + 2 * abs(i - 1), 50, 50.01, 69 + i * 3)
        key(
            n,
            body.inverted()
            @ Q(
                X,
                0.063 * sin(phase)
                + 0.069 * step
                + 0.229 * heave
                + 0.103 * burst
                - 0.116 * hit
                - 0.171 * reach
                + 0.179 * rot,
            )
            @ Q(
                Z,
                0.157 * cos(phase)
                + 0.174 * step
                + 0.317 * drag
                - 0.132 * hit
                + 0.337 * reach
                - 0.213 * rot
                + 0.231 * (i - 1) * burst,
            ),
        )
        b = rig.pose.bones[n]
        b.scale = (1, 1 + 6.133 * streak + 0.147 * sin(phase), 1)
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
