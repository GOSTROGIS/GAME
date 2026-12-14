"""Ribcage Screecher • The Air It Took. Blender 4.3 -- ribcage_screecher/model.glb."""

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
rng = random.Random(890835)
rf = rng.uniform
rig = harbor.rig = bpy.data.objects.new(
    "Ribcage Screecher", bpy.data.armatures.new("Graven March")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = harbor.bones = rig.data.edit_bones
root = V((0, 0, 1.087))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.171 * Z
joint("Ribs", root, root + 0.414 * F, "Root")
joint("Bird", root - 0.156 * Y, root - 0.407 * Y, "Ribs")
head = root + 0.408 * F + 0.168 * Z
joint("Head", head, head + 0.164 * F, "Bird")
joint("Beak", head + 0.039 * F, head + 0.206 * F - 0.043 * Z, "Head")
joint("Resonance", head + 0.184 * F, head + 0.481 * F, "Head")
for s in sides:
    p = root + 0.144 * s * X + 0.191 * F
    joint(f"Wing.{s}", p, p + 0.488 * F, "Bird")
    joint(f"Fan.{s}", p + 0.373 * F, p + 0.717 * F, f"Wing.{s}")
legs = {}
for i in range(3):
    for s in sides:
        n = f"Hook.{i}.{s}"
        a = (
            root
            + (0.326 + 0.038 * i) * s * X
            + 0.41 * (1 - i) * Y
            + (0.101 - 0.166 * (i % 2)) * Z
        )
        k = V(
            ((0.824 - 0.159 * i) * s, 0.666 - 0.549 * i, 0.931 - 0.181 * i + 0.044 * s)
        )
        b = V(
            ((0.934 - 0.272 * i + 0.036 * s) * s, 0.621 - 0.596 * i + 0.036 * s, 0.144)
        )
        legs[n] = (a, k, b, i, s)
        joint(n, a, k, "Root")
        joint(n + ".Ankle", k, b, n)
        joint(n + ".Toe", b, b + 0.197 * F, n + ".Ankle")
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


harbor.front = bone = patina("Ossuary nacre", (0.361, 0.29, 0.198), 0.613, 0.091, 0.19)
ivory = patina("Ossuary hook", (0.495, 0.409, 0.287), 0.451, 0.308, 0.119)
moss = patina("Grave moss", (0.111, 0.13, 0.047), 0.857, 0, 0.03)
plume = patina("Carrion plume", (0.019, 0.022, 0.029), 0.529, 0.194, 0.023)
eye = patina("Carrion eyes", (0.313, 0.078, 0.008), 0.224, 0.423, 0, 0.67)
beak = patina("Carrion beak", (0.036, 0.034, 0.033), 0.386, 0.449, 0.031)
bell = patina("Screech arc", (0.788, 0.549, 0.228), 0.219, 0.475, 0, 0.369)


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


# The ribs taper into vertebrae at the rear. Small ligament clusters
# tangle around the lateral bars, leaving the breast aperture clear.
cage = group("Ribs")


def rib(i, a):
    r = 0.439 + 0.027 * i - 0.0079 * i * i
    return (
        root
        + X * (r * sin(a))
        + Z * (1.203 * r * cos(a))
        + Y * (-0.513 + 0.161 * i + 0.019 * sin(5 * a + i))
    )


for i in range(7):
    tube(
        lambda t: rib(i, tau * t),
        lambda t: 0.034
        + 0.009 * cos(7 * tau * t + 2 * i)
        + 0.005 * cos(18 * tau * t - i),
        cage,
        bone,
        77,
        9,
    )
    for j in range(9):
        a = tau * (j + 0.514) / 9
        q = rib(i, a)
        ring(q, 0.036 * Y, 0.036 * (X * sin(a) + Z * cos(a)), 0.004, cage, ivory, 12, 4)
    for s in sides:
        q = rib(i, s * pi * 0.5)
        oval(q, 0.047 * X, 0.044 * Y, 0.054 * Z, moss, cage, 13, 8)
        for j in range(11):
            bead(
                q + V((rf(-0.043, 0.043), rf(-0.03, 0.03), rf(-0.056, 0.056))),
                rf(0.005, 0.023),
                cage,
                rng.choice([ivory, bone, moss]),
            )
    for v in (0, pi):
        q = rib(i, v)
        oval(q, 0.073 * X, 0.091 * Y, 0.057 * Z, bone, cage, 16, 10)
        if v == 0:
            arc(
                [q, q + 0.057 * Z, q + (0.096 + 0.013 * i) * Z + 0.058 * Y],
                lambda t: 0.041 * (1 - 0.959 * t),
                cage,
                ivory,
                7,
                8,
            )
for a in (0, pi / 2, pi, -pi / 2):
    arc([rib(i, a) for i in range(7)], 0.028, cage, bone, 32, 7)
for j in range(7):
    a = j * 0.328
    q = root + 0.442 * Y + 0.34 * (sin(a) * Y + cos(a) * Z)
    oval(q, 0.064 * X, 0.086 * Y, 0.075 * Z, bone, cage, 13, 8)
    v = cos(a) * Z + sin(a) * Y
    arc(
        [q, q + 0.091 * v, q + 0.143 * v + 0.064 * Y],
        lambda t: 0.039 * (1 - 0.956 * t),
        cage,
        ivory,
        8,
        7,
    )
bird = group("Bird")
oval(root, 0.238 * X, 0.468 * Y, 0.266 * Z, plume, bird, 24, 18)
oval(root + 0.319 * F + 0.096 * Z, 0.151 * X, 0.139 * Y, 0.171 * Z, plume, bird, 22, 15)
H = group("Head")
oval(head, 0.138 * X, 0.141 * Y, 0.126 * Z, plume, H, 24, 16)
for s in sides:
    p = head + 0.099 * s * X + 0.085 * F + 0.029 * Z
    oval(p, 0.022 * X, 0.024 * Y, 0.023 * Z, beak, H, 15, 8)
    bead(p + 0.012 * s * X + 0.014 * F, 0.013, H, eye)
    bead(p + 0.019 * s * X + 0.022 * F, 0.007, H, beak)
    arc(
        [
            p + 0.041 * Y + 0.036 * Z,
            p + 0.019 * Z + 0.015 * F,
            p + 0.035 * F + 0.011 * Z,
        ],
        0.013,
        H,
        plume,
        9,
    )
for j in range(2):

    def mandible(t, v):
        r, z = profile(
            [
                (0.063, 0.016),
                (0.054, 0.029),
                (0.038, 0.041),
                (0.024, 0.034),
                (0.011, 0.021),
                (0.002, -0.019),
            ],
            t,
        )
        p = head + (0.076 + 0.174 * t) * F + Z * (z if not j else -0.024 - 0.007 * t)
        return (
            p + r * (cos(tau * v) * X + sin(tau * v) * Z * (0.347 if j else 0.671)),
            group("Beak") if j else H,
            (t, v),
        )

    grid(25, 16, mandible, beak)
for s in sides:
    wing = group(f"Wing.{s}")
    fan = group(f"Fan.{s}")
    p = root + 0.144 * s * X + 0.191 * F
    oval(p, 0.071 * X, 0.226 * Y, 0.127 * Z, plume, wing, 19, 12)
    arc(
        [p, p + 0.114 * s * X + 0.201 * F, p + 0.374 * F - 0.032 * Z],
        0.043,
        wing,
        plume,
        16,
        8,
    )
    oval(
        p + 0.283 * F - 0.014 * Z, 0.092 * X, 0.193 * Y, 0.073 * Z, plume, wing, 19, 11
    )
    for k in range(3):
        for j in range(12):
            u = j / 11
            a = -0.083 + 0.924 * u
            b = p + (0.344 + 0.037 * k) * F + 0.017 * k * Z + 0.049 * u * s * X
            d = (s * sin(a) * X + cos(a) * F) * (0.323 + 0.151 * k - 0.063 * u) - Z * (
                0.054 + 0.076 * u
            )
            x = cos(a) * s * X - sin(a) * F

            def at(t):
                return b + t * d + Z * (0.059 * sin(pi * t) - 0.042 * t * t)

            def vane(t, v):
                w = 0.058 * (0.213 + 0.941 * sin(pi * t) ** 0.55) * (1 - t**11)
                f = 2 * v - 1
                return (
                    at(t)
                    + w * f * x
                    + 0.011 * Z * (1 - abs(f))
                    + 0.005 * F * cos(43 * t - f * 6),
                    mix(
                        f"Wing.{s}",
                        f"Fan.{s}",
                        ease((t * (0.35 + 0.21 * k) + 0.091 * k - 0.254) * 4.759),
                    ),
                    (t, v),
                )

            grid(19, 6, vane, plume, s > 0)
            tube(
                lambda t: vane(t, 0.5)[0],
                lambda t: 0.0049 * (1.1 - t),
                lambda t: vane(t, 0.5)[1],
                beak,
                15,
                4,
            )
for j in range(3):
    for i in range(13):
        a = (i - 6) * 0.129
        p = (
            head
            + (0.756 + 0.179 * j - 0.139 * a * a) * F
            + Z * ((0.338 + 0.038 * j) * sin(a) - 0.093)
        )
        bead(p, 0.013 + 0.003 * j, group("Resonance"), bell)
# Three different offsets in plan and elevation separate the six
# curved hooks in the view down the cone, including the inner pair.
for n, (a, k, b, i, s) in legs.items():
    w = group(n)
    socket = rib([6, 3, 1][i], s * pi * 0.5)
    arc(
        [socket, socket.lerp(a, 0.73), a, a.lerp(k, 0.316)],
        lambda t: 0.047 - 0.014 * t,
        lambda t: mix("Ribs", n, ease(t)),
        bone,
        15,
        8,
    )
    oval(a, 0.063 * X, 0.063 * Y, 0.061 * Z, bone, w, 12, 8)
    for u, v, bonegroup in [(a, k, n), (k, b, n + ".Ankle")]:
        w = group(bonegroup)
        arc(
            [u, u.lerp(v, 0.3) + 0.017 * s * X, u.lerp(v, 0.66) - 0.011 * s * X, v],
            lambda t: 0.029 + 0.01 * cos(9 * pi * t) + 0.008 * cos(16 * pi * t),
            w,
            bone,
            27,
            8,
        )
        for j in range(5):
            q = u.lerp(v, (j + 0.48) / 5)
            oval(q, 0.044 * X, 0.038 * Y, 0.042 * Z, bone, w, 9, 6)
            for m in range(5):
                r = q + V((rf(-0.04, 0.04), rf(-0.04, 0.04), rf(-0.026, 0.027)))
                bead(r, rf(0.009, 0.017), w, rng.choice([bone, ivory, moss]))
    t = group(n + ".Toe")
    oval(b, 0.041 * X, 0.051 * Y, 0.048 * Z, ivory, t, 14, 8)
    p = b - 0.109 * Z + 0.107 * F
    oval(p, 0.032 * X, 0.044 * Y, 0.035 * Z, bone, t, 16, 10)
    arc(
        [
            b,
            b + 0.026 * F - 0.076 * Z,
            p,
            p + 0.102 * F + 0.021 * Z,
            p + 0.162 * F + 0.131 * Z,
        ],
        lambda u: 0.034 * (1 - 0.972 * u**3),
        t,
        ivory,
        19,
        9,
    )
    for j in range(6):
        q = p + (0.029 * j - 0.041) * F + (0.003 * j * j - 0.006 * j + 0.013) * Z
        arc(
            [q, q + 0.013 * Y + 0.034 * Z, q + 0.012 * Y + 0.063 * Z],
            lambda t: 0.014 * (1 - 0.97 * t),
            t,
            bone,
            4,
            5,
        )
harbor.finish("Ribcage Screecher • The Air It Took")
counts = dict(Idle=132, Move=38, Attack=103, Hit=29, Victory=124, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 103, b / 103, c / 103, d / 103)

    gait = float(name == "Move")
    listen = cue(0, 14, 19, 31)
    brace = cue(13, 34, 39, 53)
    scream = cue(36, 53, 55, 73)
    recover = cue(54, 71, 86, 102)
    hit = beat("Hit", 0, 0.198, 0.274, 0.61)
    rebound = beat("Hit", 0.281, 0.587, 0.67, 0.987)
    rise = beat("Victory", 0.043, 0.38, 0.764, 0.959)
    song = beat("Victory", 0.271, 0.449, 0.691, 0.873)
    fall = beat("Yield", 0.073, 0.866)
    fold = beat("Yield", 0.286, 0.978)
    wave = sin(p)
    shift = V(
        (
            0.028 * wave
            + 0.087 * gait * cos(p)
            + 0.136 * listen
            - 0.099 * brace
            + 0.123 * hit,
            0.032 * wave + 0.191 * brace - 0.451 * scream + 0.171 * hit,
            0.026 * wave
            + 0.067 * gait * cos(2 * p)
            - 0.113 * brace
            + 0.097 * scream
            - 0.063 * recover
            - 0.134 * hit
            + 0.143 * rise
            - 0.319 * fall,
        )
    )
    key("Root", Q(), shift)
    for n, (a, k, b, i, s) in legs.items():
        phase = p + pi * ((i + (s < 0)) % 2)
        target = (
            b + (0.182 * cos(phase) * F + 0.172 * max(0, sin(phase)) ** 2 * Z) * gait
        )
        target += 0.175 * fall * s * X
        top, bottom, slide = solve(
            a, k, b, a + shift, target, 0.738 * s * X + 0.559 * Z + 0.227 * Y
        )
        key(n, top, slide)
        key(n + ".Ankle", top.inverted() @ bottom)
        key(n + ".Toe", bottom.inverted())
    key(
        "Ribs",
        Q(
            Z,
            0.049 * cos(p)
            + 0.157 * gait * sin(p)
            + 0.267 * listen
            - 0.147 * brace
            + 0.062 * scream
            - 0.257 * hit
            + 0.212 * rebound
            - 0.191 * song,
        )
        @ Q(
            X,
            0.058 * wave
            + 0.064 * gait
            - 0.176 * brace
            + 0.142 * scream
            - 0.194 * hit
            - 0.269 * rise
            + 0.153 * fall,
        ),
    )
    key(
        "Bird",
        Q(
            Y,
            0.117 * wave
            + 0.326 * listen
            - 0.259 * brace
            + 0.117 * scream
            - 0.251 * hit
            + 0.117 * rise
            - 0.419 * fall,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.159 * cos(2 * p)
            - 0.377 * listen
            + 0.134 * brace
            - 0.147 * scream
            + 0.439 * recover
            + 0.324 * hit
            - 0.241 * song,
        )
        @ Q(
            X,
            0.076 * wave - 0.164 * brace + 0.064 * scream - 0.211 * song + 0.263 * fold,
        ),
    )
    key(
        "Beak",
        Q(
            X,
            0.16
            + 0.063 * wave
            + 0.187 * listen
            + 0.617 * scream
            + 0.171 * hit
            + 0.545 * song
            - 0.084 * fold,
        ),
    )
    key(
        "Resonance",
        Q(
            Y,
            0.09 * wave
            + 0.197 * gait
            - 0.377 * listen
            + 0.258 * brace
            - 0.198 * scream
            + 0.171 * hit
            + 0.519 * song,
        ),
        (
            0.069 * sin(2 * p)
            - 0.293 * brace
            + 0.359 * scream
            + 0.221 * rise
            - 0.437 * fold
        )
        * F,
    )
    for s in sides:
        key(
            f"Wing.{s}",
            Q(
                X,
                0.041 * wave
                + 0.072 * gait
                + 0.174 * brace
                - 0.187 * scream
                + 0.211 * hit
                - 0.216 * rise
                + 0.216 * fall,
            )
            @ Q(
                Z,
                s
                * (
                    0.025 * wave
                    - 0.156 * brace
                    + 0.087 * scream
                    + 0.093 * hit
                    + 0.112 * song
                    - 0.221 * fold
                ),
            ),
        )
        key(
            f"Fan.{s}",
            Q(
                Z,
                s
                * (
                    0.079 * wave
                    - 0.183 * listen
                    + 0.446 * scream
                    - 0.314 * recover
                    + 0.206 * hit
                    + 0.346 * song
                    - 0.207 * fold
                ),
            )
            @ Q(
                Y,
                0.148 * wave
                - 0.191 * brace
                + 0.217 * scream
                + 0.213 * rebound
                - 0.296 * song,
            ),
        )


bake(rig, tuple(counts.values()), pose)
