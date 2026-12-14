"""Gloam Cricket • Dusk sower. Blender 4.3 -- model.glb."""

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
    "Gloam Cricket", bpy.data.armatures.new("sunseed_keepers")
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
rng = random.Random(67669)
rand = rng.uniform
hub = V((0, 0, 0.754))
poll = V((0, -0.579, 0.827))
seed = V((-0.319, 0.141, 0.742))
bones["Root"].head = hub
bones["Root"].tail = hub - 0.313 * Y
joint("Head", poll, poll - 0.216 * Y, "Root")
joint("Seed", seed, seed + 0.121 * Z, "Root")
joint("Tail", hub + 0.174 * Y, hub + 0.819 * Y, "Root")
legs = {}
for s in sides:
    for i, (y, side, f, z) in enumerate(
        [
            (-0.447, 0.547, -0.917, 0.531),
            (-0.101, 0.754, -0.319, 0.349),
            (0.177, 0.714, 1.014, 0.946),
        ]
    ):
        q = V((s * 0.19, y, 0.636))
        k = V((s * (side - 0.137), f * 0.711, z))
        h = V((s * side, f + s * 0.054, 0.047))
        n = f"Leg.{s}.{i}"
        legs[n] = q, k, h, s, i
        joint(n, q, k, "Root")
        joint(n + ".Shin", k, h, n)
        joint(n + ".Foot", h, h - 0.109 * Y, n + ".Shin")
    p = poll + V((s * 0.089, -0.147, 0.069))
    joint(f"Feeler.{s}", p, p + 0.173 * Z, "Head")
    p = poll + V((s * 0.064, -0.179, -0.107))
    joint(f"Jaw.{s}", p, p - 0.107 * Y, "Head")
    p = V((s * 0.19, -0.262, 0.934))
    joint(f"Wing.{s}", p, p + 0.764 * Y, "Root")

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


noise = np.random.default_rng(68159)
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.029
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


grain = noise.normal(size=x.shape) * 0.019
dust = np.cos(x * 0.213 + y * 0.037) * 0.019 + 0.029 * np.sin(
    x * 0.047 + np.cos(y * 0.06)
)
shell = mesh.front = pigment(
    "Charcoal shell",
    np.array((0.163, 0.126, 0.094)) + (grain + dust)[:, :, None],
    0.427,
)
black = finish("Obsidian", (0.009, 0.006, 0.006), 0.319, 0.191)
horn = finish("Spurs", (0.213, 0.116, 0.061), 0.294, 0.287)
veil = finish("Veined glass", (0.169, 0.127, 0.094), 0.292, 0.213)
glow = finish("Glow", (0.724, 0.293, 0.056), 0.211, 0.223, 0.446)
light = finish("Seed", (0.993, 0.449, 0.071), 0.326, 0.281, 1.369)
pearl = finish("Eye", (0.319, 0.203, 0.107), 0.151, 0.261)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


w = group("Root")
oval(hub, 0.317 * X, 0.619 * Y, 0.251 * Z, shell, w, 38, 21)
oval(hub - 0.369 * Y + 0.094 * Z, 0.286 * X, 0.199 * Y, 0.211 * Z, shell, w, 34, 19)
for j in range(11):
    a = tau * j / 11
    tube(
        lambda t: hub
        + V((0.271 * sin(a), -0.579 + 0.363 * t, 0.089 + 0.183 * cos(a)))
        * sin(pi * (0.094 + 0.817 * t)) ** 0.39,
        0.009,
        w,
        horn,
        21,
    )
w = group("Tail")
for i in range(7):
    q = hub + Y * (0.189 + 0.099 * i) + 0.014 * i * Z
    r = 0.251 - 0.026 * i
    oval(q, r * X, 0.151 * Y, r * 0.911 * Z, shell, w, 21, 12)
    ring(q + 0.051 * Y, r * 0.947 * X, r * 0.857 * Z, 0.009, w, black, 24)
    for s in sides:
        arc(
            [
                q + s * 0.853 * r * X - r * 0.37 * Z,
                q + s * 0.707 * r * X - r * 0.581 * Z,
                q - r * 0.886 * Z,
            ],
            0.004,
            w,
            glow,
            8,
        )
for s in sides:
    q = hub + 0.733 * Y + 0.079 * Z + s * 0.071 * X
    arc(
        [q, q + 0.164 * Y, q + V((s * 0.097, 0.463, 0.203))],
        lambda t: 0.027 * (1 - t),
        w,
        shell,
        21,
        7,
    )
for n, (q, k, h, s, i) in legs.items():
    w = group(n)
    thickness = 0.104 if i == 2 else 0.051
    tube(
        lambda t: q.lerp(k, t),
        lambda t: 0.029 + thickness * sin(pi * t) ** 0.77,
        w,
        shell,
        24,
        13,
    )
    for j in range(7):
        d = (q - k).normalized()
        a = d.cross(X).normalized()
        t = (j + 0.7) / 8
        ring(
            q.lerp(k, t),
            a * (0.029 + thickness * sin(pi * t) ** 0.77),
            d.cross(a) * (0.029 + thickness * sin(pi * t) ** 0.77),
            0.004,
            w,
            horn,
            13,
            4,
        )
    w = group(n + ".Shin")
    bead(k, 0.049, w, horn)
    tube(lambda t: k.lerp(h, t), lambda t: 0.039 - 0.018 * t, w, shell, 18, 11)
    for j in range(13):
        p = k.lerp(h, (j + 0.51) / 16)
        tube(
            lambda t: p + V((s * 0.071, 0.054, 0.048)) * t,
            lambda t: 0.011 * (1 - t),
            w,
            horn,
            5,
            4,
        )
    w = group(n + ".Foot")
    oval(h, 0.041 * X, 0.047 * Y, 0.04646 * Z, shell, w, 11, 8)
    for j in sides:
        arc(
            [
                h,
                h + X * 0.039 * j - Y * 0.077 - Z * 0.024,
                h + X * 0.074 * j - Y * 0.146 - Z * 0.027,
            ],
            lambda t: 0.018 - 0.011 * t,
            w,
            horn,
            8,
            5,
        )

w = group("Head")
oval(poll, 0.226 * X, 0.224 * Y, 0.191 * Z, shell, w, 31, 23)
for s in sides:
    c = poll + V((s * 0.149, -0.131, 0.023))
    oval(c, 0.084 * X, 0.096 * Y, 0.103 * Z, black, w, 21, 14)
    for j in range(46):
        a = rand(0, pi / 2)
        b = rand(-0.927, 0.997)
        bead(
            c
            + V(
                (s * 0.083 * sin(a) * cos(b), -0.094 * cos(a) * cos(b), 0.101 * sin(b))
            ),
            0.007,
            w,
            pearl if j % 9 else glow,
        )
    p = poll + V((s * 0.089, -0.147, 0.069))
    w1 = group(f"Feeler.{s}")

    def feel(t):
        return p + V(
            (s * (0.611 * t - 0.117 * t**3), -0.631 * t, 0.731 * sin(2.163 * t))
        )

    tube(feel, lambda t: 0.012 - 0.009 * t, w1, shell, 44, 7)
    for i in range(19):
        t = i / 19
        bead(feel(t), 0.014 - 0.011 * t, w1, horn)
    p = poll + V((s * 0.064, -0.179, -0.107))
    arc(
        [p, p + V((s * 0.069, -0.093, -0.046)), p + V((-s * 0.036, -0.123, -0.106))],
        lambda t: 0.049 * (1 - t),
        group(f"Jaw.{s}"),
        horn,
        16,
        8,
    )

for s in sides:
    w = group(f"Wing.{s}")
    p = V((s * 0.19, -0.262, 0.934))

    def wing(t, v):
        a = tau * v
        r = sin(t * pi) ** 0.681
        return p + V(
            (
                s * r * (0.159 + 0.149 * cos(a)),
                1.113 * t,
                0.029 * sin(t * pi)
                - 0.039 * t
                + 0.076 * r * cos(a)
                + 0.009 * r * sin(a),
            )
        )

    grid(47, 26, lambda t, v: (wing(t, v), w, (v, t)), shell)
    for i in range(9):
        tube(
            lambda t: wing(t, 0.047 * i) + 0.007 * Z,
            0.004,
            w,
            horn if i % 3 else veil,
            29,
            5,
        )
    for j in range(11):
        t = 0.041 + 0.081 * j
        tube(lambda v: wing(t + 0.047 * v, 0.5 * v) + 0.006 * Z, 0.0021, w, veil, 13, 4)
w = group("Seed")
oval(seed, 0.101 * X, 0.161 * Y, 0.12 * Z, light, w, 31, 19)
for i in range(9):
    ring(
        seed,
        X * 0.103 * cos(i * 0.349) + Z * 0.122 * sin(i * 0.349),
        Y * 0.164,
        0.004,
        w,
        glow,
        23,
    )
w = group("Root")
for j in range(13):
    a = j / 12
    arc(
        [
            seed + V((0.027, -0.331, 0.169)),
            seed + V((-0.134 * a, -0.139, -0.161 + 0.121 * a)),
            seed + V((-0.146 * a, 0.186, -0.186 + 0.136 * a)),
            seed + V((0.036, 0.331, 0.159)),
        ],
        0.005,
        w,
        veil,
        28,
        5,
    )
# The flax pocket hangs clear of the moving seed and follows the lifted
# wing. Individual filaments part at the shoulder.
sleeve = finish("Flax pocket", (0.557, 0.266, 0.081), 0.113, 0.276)
sleeve.use_nodes = True
bs = sleeve.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.557, 0.266, 0.081, 1)
bs.inputs["Alpha"].default_value = 0.283
if hasattr(sleeve, "blend_method"):
    sleeve.blend_method = "BLEND"


def flax(t, v):
    return seed + V(
        (
            -0.157 * sin(pi * t) * sin(pi * v) - 0.016,
            -0.323 + 0.587 * t,
            0.154 - 0.316 * v - 0.031 * sin(pi * t),
        )
    )


grid(17, 11, lambda t, v: (flax(t, v), mix("Wing.-1", "Root", ease(v)), (t, v)), sleeve)
for i in range(9):
    tube(
        lambda t: flax(t, i / 9),
        0.003,
        mix("Wing.-1", "Root", ease(i / 9)),
        horn,
        17,
        5,
    )

mesh.finish("The dusk sower")
counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    crouch = cue(1, 13, 19, 31)
    roll = cue(7, 22, 37, 64)
    jump = cue(24, 35, 39, 50)
    bite = cue(27, 50, 50.01, 86)
    hit = beat("Hit", 0.01, 0.243, 0.349, 0.787)
    lift = beat("Hit", 0.261, 0.547, 0.673, 0.983)
    show = beat("Victory", 0.029, 0.291, 0.576, 0.907)
    twist = beat("Victory", 0.231, 0.581, 0.696, 0.989)
    fold = beat("Yield", 0.041, 0.984)
    settle = beat("Yield", 0.29, 0.961)
    offset = V(
        (
            0.016 * sin(p) + 0.047 * step * cos(p) - 0.094 * crouch + 0.114 * hit,
            -0.024 * cos(p)
            + 0.071 * crouch
            - 0.593 * bite
            + 0.073 * hit
            - 0.081 * show,
            0.021 * cos(p)
            + 0.033 * step
            - 0.169 * crouch
            + 0.429 * jump
            - 0.081 * bite
            - 0.116 * hit
            + 0.137 * show
            - 0.216 * fold,
        )
    )
    body = Q(
        Z,
        0.033 * sin(p)
        + 0.104 * step * cos(p)
        - 0.146 * crouch
        + 0.114 * jump
        - 0.193 * hit
        + 0.287 * twist
        - 0.213 * fold,
    ) @ Q(
        X,
        0.024 * cos(p)
        + 0.069 * step
        - 0.169 * jump
        + 0.131 * bite
        - 0.141 * hit
        - 0.221 * show
        + 0.167 * settle,
    )
    key("Root", body, offset)
    key(
        "Head",
        Q(
            Z,
            0.073 * sin(p)
            + 0.163 * step
            - 0.233 * crouch
            + 0.191 * bite
            - 0.267 * hit
            + 0.471 * twist
            - 0.174 * fold,
        )
        @ Q(
            X,
            0.066 * cos(p)
            - 0.139 * jump
            + 0.181 * bite
            - 0.163 * hit
            - 0.283 * show
            + 0.193 * settle,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.073 * sin(p)
            + 0.118 * step
            - 0.176 * crouch
            + 0.289 * jump
            - 0.187 * hit
            + 0.311 * show
            - 0.273 * fold,
        ),
    )
    key(
        "Seed",
        Q(
            X,
            0.116 * cos(p)
            + 0.114 * step
            + 1.483 * roll
            - 0.331 * hit
            + 0.413 * twist
            + 0.211 * settle,
        ),
        V(
            (
                -0.019 * step,
                -0.024 * sin(p) - 0.139 * roll + 0.037 * hit + 0.071 * twist,
                0.021 * cos(p) + 0.039 * jump - 0.011 * fold,
            )
        ),
    )
    for s in sides:
        phase = p + s * 0.911
        key(
            f"Wing.{s}",
            Q(
                X,
                0.063 * sin(phase)
                + 0.093 * step
                + (0.344 if s < 0 else 0.077) * roll
                + 0.213 * jump
                + 0.186 * hit
                + 0.513 * show
                - 0.116 * fold,
            )
            @ Q(
                Z,
                -s
                * (
                    0.044 * cos(p)
                    + 0.061 * step
                    + 0.411 * jump
                    + 0.313 * lift
                    + 0.516 * twist
                    - 0.113 * settle
                ),
            ),
        )
        key(
            f"Jaw.{s}",
            Q(
                Z,
                s
                * (
                    0.117 * cos(p)
                    + 0.133 * step
                    + 0.481 * jump
                    - 0.219 * bite
                    + 0.173 * hit
                    + 0.374 * show
                    - 0.173 * settle
                ),
            ),
        )
        key(
            f"Feeler.{s}",
            Q(
                X,
                0.093 * sin(phase)
                - 0.147 * step
                + 0.211 * crouch
                - 0.419 * jump
                + 0.218 * bite
                - 0.163 * hit
                + 0.311 * twist
                + 0.547 * fold,
            ),
        )
    for n, (q, k, h, s, i) in legs.items():
        phase = p + pi * ((s < 0) ^ (i == 1))
        swing = step * max(0, sin(phase)) ** 2
        group_one = (s < 0) ^ (i == 1)
        return_step = cue(
            50 if group_one else 72,
            60 if group_one else 82,
            60 if group_one else 82,
            71 if group_one else 93,
        )
        first, last = (50, 71) if group_one else (72, 93)
        placement = cue(26, 50, first, last)
        target = (
            h
            + F * (0.137 * step * cos(phase) + 0.593 * placement)
            + Z * (0.117 * swing + 0.514 * jump + 0.126 * return_step)
        )
        start = hub + offset + body @ (q - hub)
        top, low, slide = solve(q, k, h, start, target, s * X + 0.341 * Y + 1.26 * Z)
        key(n, body.inverted() @ top, body.inverted() @ slide)
        key(n + ".Shin", top.inverted() @ low)
        key(n + ".Foot", low.inverted())


bake(rig, tuple(counts.values()), pose)
