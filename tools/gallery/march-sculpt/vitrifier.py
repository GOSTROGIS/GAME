"""Vitrifier • Unclasp the Brood. Blender 4.3 -- vitrifier/model.glb."""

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
rng = random.Random(669312)
rf = rng.uniform
rig = harbor.rig = bpy.data.objects.new(
    "Vitrifier", bpy.data.armatures.new("Cinderward")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = harbor.bones = rig.data.edit_bones
root = V((0, 0.076, 1.193))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.176 * Z
joint("Thorax", root, root + 0.314 * Z, "Root")
head = root + 0.373 * F + 0.36 * Z
joint("Head", head, head + 0.203 * F, "Thorax")
joint("Tongue", head + 0.117 * F, head + 0.229 * F, "Head")
anchor = root + 0.159 * F - 0.129 * Z
joint("Cradle", anchor, anchor - 0.573 * Z, "Root")
legs = {}
arms = {}
for s in sides:
    a = head + 0.114 * s * X + 0.091 * Z
    joint(f"Comb.{s}", a, a + 0.391 * Z, "Head")
    a = root + 0.101 * s * X + 0.217 * Z
    joint(f"Wing.{s}", a, a + 0.536 * s * X, "Thorax")
    joint(f"Train.{s}", a - 0.143 * Z, a + 0.481 * s * X - 0.143 * Z, "Thorax")
    for j in sides:
        a = root + 0.109 * s * X + 0.169 * j * Y + 0.073 * Z
        k = V((0.541 * s, 0.631 * j, 0.813))
        b = V((0.689 * s, 0.797 * j, 0.113))
        n = f"Leg.{s}.{j}"
        legs[n] = a, k, b, s, j
        joint(n, a, k, "Root")
        joint(n + ".Shin", k, b, n)
        joint(n + ".Foot", b, b + 0.144 * s * X - 0.069 * Z, n + ".Shin")
    a = root + 0.153 * s * X + 0.243 * F + 0.207 * Z
    k = a + 0.194 * s * X + 0.251 * F - 0.091 * Z
    b = k + 0.107 * F - 0.291 * Z
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Thorax")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hook.{s}", b, b - 0.163 * Z, f"Forearm.{s}")
    for j in range(2):
        p = anchor + 0.173 * s * X + 0.159 * (1 - 2 * j) * Y
        joint(f"Latch.{s}.{j}", p, p - 0.331 * Z, "Root")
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


harbor.front = pane = patina("Kiln panes", (0.21, 0.107, 0.056), 0.571, 0.143, 0.263)
fur = patina("Silk mantle", (0.226, 0.139, 0.077), 0.814, 0.093, 0.201)
eye = patina("Hot eye", (0.823, 0.163, 0.026), 0.212, 0.227, 0.091, 0.549)
glass = patina("Brood glass", (0.436, 0.173, 0.051), 0.209, 0.326, 0.186)
glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.431
glass.surface_render_method = "BLENDED"
heart = patina("Brood core", (0.639, 0.093, 0.012), 0.326, 0.067, 0.103, 0.411)
iron = patina("Clasp iron", (0.052, 0.031, 0.022), 0.418, 0.742, 0.113)
burnt = patina("Black silk", (0.036, 0.023, 0.018), 0.771, 0.179, 0.043)
ivory = patina("Pupa scale", (0.493, 0.369, 0.27), 0.687, 0.137, 0.217)
red = patina("Ochre ridge", (0.276, 0.049, 0.014), 0.654, 0.194, 0.169)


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


# Two pairs of kiln-stained lacy wings. Vein fans end in torn
# scallops, and the silk hanging between them is woven in loops.
for s in sides:
    for j in range(2):
        w = group(f"{'Train' if j else 'Wing'}.{s}")

        def wing(t, v):
            x = (1.093 - 0.174 * j) * t + (0.13 - 0.269 * v) * sin(pi * t)
            h = sin(pi * t) ** 0.719
            y = 0.159 + t * (0.791 + 0.271 * j) + v * h * 0.226
            z = (
                0.217
                - 0.176 * j
                + (0.593 - 0.527 * j) * t
                + h * (0.301 - 0.141 * j - 0.682 * v)
                + 0.036 * sin(v * 33 + 6 * t) * h
            )
            z += 0.047 * h * sin(t * 51) * v**4
            return root + (0.101 + x) * s * X + y * Y + z * Z

        grid(43, 23, lambda t, v: (wing(t, v), w, (v, t)), pane, s < 0)
        for v in [0.009, 0.056, 0.239, 0.437, 0.864]:
            tube(
                lambda t: wing(t, v),
                lambda t: 0.015 - 0.009 * t,
                w,
                red if v == 0.239 else burnt,
                36,
                5,
            )
        for i in range(13):
            a = 0.13 + i * 0.057
            arc(
                [
                    wing(a - 0.069, 0.136),
                    wing(a, 0.511),
                    wing(a + 0.076, 0.947),
                    wing(a + 0.094, 0.986),
                ],
                0.005,
                w,
                fur,
                11,
                4,
            )
            p = wing(a + 0.064, 0.903)
            end = wing(a + 0.141, 1) - Z * rf(0.071, 0.161)
            arc(
                [p, p + 0.047 * Y - 0.056 * Z, end],
                lambda t: 0.008 - 0.007 * t,
                w,
                burnt,
                9,
                5,
            )
            for k in range(7):
                q = wing(a + 0.016 * k, 0.981)
                r = wing(a + 0.016 * k + 0.022, 0.973)
                b = q + rf(0.012, 0.078) * Y - rf(0.027, 0.119) * Z
                arc([q, b, b + 0.013 * s * X, r], 0.0016, w, fur, 8, 4)
        # Eye-shaped scorch spreading across two panels.
        for u in [0.124, 0.197, 0.248]:
            tube(
                lambda v: wing(
                    0.628 + u * 0.47 * cos(v * tau), 0.369 + u * sin(v * tau)
                )
                - 0.007 * Y,
                0.011,
                w,
                red if u != 0.197 else burnt,
                27,
                5,
            )
w = group("Thorax")
arc(
    [root + 0.447 * Y - 0.283 * Z, root, root + 0.196 * Z, head],
    lambda t: 0.191 + 0.057 * sin(5 * t),
    w,
    burnt,
    27,
    19,
)


def tuft(p, v, n, w, m, r):
    u = v.cross(n).normalized()

    def skin(t, b):
        return (
            p
            + t * v
            + n * r * (0.63 * sin(pi * t) + 0.41 * t - 0.191 * b * b)
            + u * r * (b * 2 - 1) * (0.861 - t * 0.77),
            w,
            (t, b),
        )

    grid(5, 3, skin, m)


for i in range(19):
    q = V((0, 0.499 - 0.041 * i, 0.936 + 0.028 * i))
    for k in range(14):
        a = (k + 0.291 * (i % 2)) * tau / 14
        n = X * cos(a) + (0.673 * Y + Z) * sin(a)
        p = q + n * (0.159 + 0.06 * sin(i * 0.169))
        d = Y * rf(0.054, 0.151) - Z * rf(0.049, 0.116)
        tuft(p, d, n, w, rng.choice([burnt, fur, fur, ivory, red]), rf(0.027, 0.063))
for i in range(12):
    p = root + Y * (i * 0.052 - 0.241) + Z * (0.296 - i * 0.046)
    for s in sides:
        for j in range(14):
            a = rf(-0.811, 0.916)
            n = X * s * cos(a) + (0.647 * Y + Z) * sin(a)
            v = Y * rf(0.077, 0.191) - Z * rf(0.059, 0.219)
            tuft(
                p + 0.209 * n,
                v,
                n,
                w,
                rng.choice([burnt, fur, ivory, red, fur]),
                rf(0.016, 0.039),
            )
w = group("Head")
oval(head, 0.213 * X, 0.184 * Y, 0.168 * Z, fur, w, 19, 13)
for i in range(16):
    for j in range(18):
        a = (i + rf(-0.4, 0.4)) * tau / 16
        n = X * cos(a) + Z * sin(a)
        q = head + n * (0.168 + 0.019 * cos(a)) + 0.039 * Y * sin(j) + 0.044 * Y
        v = Y * rf(0.112, 0.242) - Z * rf(0.036, 0.093) + n * rf(0.012, 0.047)
        tuft(q, v, n, w, rng.choice([fur, ivory, ivory, red, burnt]), rf(0.011, 0.031))
        arc(
            [q, q + 0.52 * v + 0.018 * n, q + v],
            lambda t: 0.003 * (1.07 - t),
            w,
            ivory if j % 4 == 1 else fur,
            5,
            3,
        )
for s in sides:
    q = head + 0.154 * s * X + 0.116 * F + 0.044 * Z
    oval(q, 0.077 * X, 0.067 * Y, 0.079 * Z, iron, w, 14, 11)
    oval(q + 0.017 * s * X + 0.016 * F, 0.067 * X, 0.067 * F, 0.066 * Z, eye, w, 16, 11)
    bead(q + 0.047 * s * X + 0.067 * F + 0.031 * Z, 0.014, w, ivory)
    for j in range(21):
        n = X * s * cos(j * 0.17) + Z * sin(j * 0.17)
        p = q + 0.076 * n
        tuft(
            p,
            0.091 * Y + rf(-0.077, 0.03) * Z + 0.054 * s * X,
            n,
            w,
            ivory if j % 2 else fur,
            0.026,
        )
    c = group(f"Comb.{s}")

    def comb(t):
        return (
            head
            + 0.114 * s * X
            + 0.091 * Z
            + t * (0.396 * s * X + 0.134 * F + 0.411 * Z)
            + 0.089 * Z * sin(pi * t)
        )

    tube(comb, lambda t: 0.016 - 0.013 * t, c, burnt, 27, 6)
    for k in range(34):
        t = k / 34
        p = comb(t)
        for sign in sides:
            n = sign * (0.079 * s * X - 0.116 * Z)
            r = p + n * sin(pi * t) ** 0.683 + 0.051 * s * X + 0.077 * Z
            arc(
                [p, p + n * 0.511 + 0.029 * Z, r],
                lambda u: 0.005 - 0.004 * u,
                c,
                red if k % 4 == 0 else fur,
                7,
                4,
            )
w = group("Tongue")
arc(
    [
        head + 0.176 * F,
        head + 0.316 * F - 0.124 * Z,
        head + 0.279 * F - 0.289 * Z,
        head + 0.192 * F - 0.269 * Z,
        head + 0.196 * F - 0.211 * Z,
        head + 0.239 * F - 0.207 * Z,
        head + 0.221 * F - 0.246 * Z,
    ],
    lambda t: 0.014 - 0.012 * t,
    w,
    fur,
    33,
    7,
)


def limb(a, k, b, w, c):
    arc([a, a.lerp(k, 0.622), k], lambda t: 0.051 - 0.026 * t, w, burnt, 11, 8)
    bead(k, 0.046, c, iron)
    arc([k, k.lerp(b, 0.339), b], lambda t: 0.041 - 0.029 * t, c, burnt, 13, 8)
    for x, y, g in [(a, k, w), (k, b, c)]:
        for j in range(7):
            p = x.lerp(y, j / 8)
            r = 0.044 - 0.004 * j
            v = y - x
            n = v.normalized().cross(X).normalized()
            d = n.cross(v).normalized()
            ring(p, r * d, r * n, 0.006, g, fur if j % 2 else iron, 9, 4)
            if j < 5:
                for l in [1, -1]:
                    tuft(
                        p + 0.027 * l * d,
                        0.114 * v - 0.041 * Z,
                        l * d,
                        g,
                        ivory if j % 3 else red,
                        0.017,
                    )


for n, (a, k, b, s, j) in legs.items():
    limb(a, k, b, group(n), group(n + ".Shin"))
    arc(
        [a, k],
        lambda t: 0.063 - 0.044 * t,
        lambda t: mix("Root", n, ease(t / 0.723)),
        burnt,
        13,
        8,
    )
    for i in range(37):
        t = rf(0.067, 0.713)
        q = k.lerp(b, t)
        d = s * X * cos(i * 0.832) + Y * sin(i * 0.832)
        v = d * rf(0.023, 0.053) - Z * rf(0.071, 0.127)
        tuft(
            q + 0.026 * d,
            v,
            d,
            group(n + ".Shin"),
            rng.choice([fur, fur, burnt, ivory]),
            rf(0.013, 0.031),
        )
    w = group(n + ".Foot")
    d = X * s + 0.294 * Y * j
    arc(
        [b, b + 0.037 * d - 0.071 * Z, b + 0.103 * d - 0.091 * Z],
        lambda t: 0.021 - 0.011 * t,
        w,
        iron,
    )
    for k in sides:
        q = b + 0.093 * d - 0.096 * Z
        r = q + 0.074 * d + 0.046 * k * Y
        arc([q, q + 0.039 * d + 0.027 * Z, r], lambda t: 0.011 - 0.009 * t, w, burnt)
        oval(q, 0.039 * d, 0.021 * Y, 0.017 * Z, iron, w, 9, 6)
for s, (a, k, b) in arms.items():
    limb(a, k, b, group(f"Arm.{s}"), group(f"Forearm.{s}"))
    for l in sides:
        p = b + 0.017 * l * X
        arc(
            [
                p,
                p + 0.044 * F - 0.082 * Z,
                p + 0.016 * F - 0.136 * Z,
                p - 0.077 * F - 0.191 * Z,
            ],
            lambda t: 0.019 - 0.018 * t,
            group(f"Hook.{s}"),
            iron,
            15,
            6,
        )
# Iron clasp and load-bearing cradle. Translucent cocoons surround
# bright, segmented cores, each with a slightly different lean.
w = group("Cradle")
q = anchor - 0.419 * Z
for i in range(6):
    a = tau * i / 6
    d = cos(a) * X + sin(a) * Y
    p = q + 0.127 * d
    v = Z + 0.137 * d
    oval(p, 0.086 * X, 0.094 * Y, 0.184 * v, glass, w, 17, 13)
    oval(p, 0.059 * X, 0.061 * Y, 0.13 * v, heart, w, 11, 9)
    for j in range(5):
        ring(p + 0.041 * (j - 2) * v, 0.059 * X, 0.063 * Y, 0.003, w, eye, 11, 4)
    arc(
        [p + 0.187 * Z, p + 0.103 * d, p - 0.177 * Z, q - 0.236 * Z],
        0.009,
        w,
        iron,
        11,
        5,
    )
for j in sides:
    ring(q + 0.151 * j * Z, 0.176 * X, 0.176 * Y, 0.013, w, iron, 24, 5)
    for k in sides:
        p = anchor + 0.173 * j * X + 0.159 * (1 - 2 * (k > 0)) * Y
        w1 = group(f"Latch.{j}.{int(k>0)}")
        arc(
            [
                p,
                p + 0.021 * j * X - 0.191 * Z,
                p - 0.311 * Z,
                p - 0.051 * j * X - 0.341 * Z,
            ],
            0.011,
            w1,
            iron,
            13,
            6,
        )
        bead(p - 0.261 * Z, 0.027, w1, fur)
post(q - 0.211 * Z, q - 0.321 * Z, 0.031, w, iron, 7, 0.001)
for k in sides:
    tube(
        lambda t: anchor - 0.119 * k * X - 0.33 * t * Z + 0.139 * k * Y * t,
        0.008,
        lambda t: mix("Root", "Cradle", t),
        iron,
        12,
        5,
    )
harbor.finish("Vitrifier • Unclasp the Brood")
counts = dict(Idle=128, Move=42, Attack=117, Hit=34, Victory=129, Yield=106)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 117, b / 117, c / 117, d / 117)

    step = float(name == "Move")
    draw = cue(0, 23, 31, 52)
    lift = cue(23, 42, 48, 67)
    strike = cue(49, 64, 66, 96)
    rise = cue(66, 81, 87, 111)
    hit = beat("Hit", 0, 0.231, 0.263, 0.682)
    echo = beat("Hit", 0.226, 0.548, 0.584, 0.971)
    parade = beat("Victory", 0.031, 0.353, 0.58, 0.957)
    bow = beat("Victory", 0.323, 0.602, 0.719, 0.969)
    fall = beat("Yield", 0.038, 0.853)
    rest = beat("Yield", 0.366, 0.998)
    wing = sin(p * 3)
    wave = sin(p)
    shift = V(
        (
            0.029 * wave
            + 0.074 * step * cos(p)
            - 0.123 * draw
            + 0.083 * lift
            - 0.049 * strike
            - 0.167 * hit,
            0.026 * wave + 0.062 * lift - 0.766 * strike + 0.168 * hit,
            0.021 * wave
            + 0.037 * step * cos(p * 2)
            - 0.076 * draw
            + 0.156 * lift
            - 0.067 * strike
            + 0.052 * rise
            - 0.121 * hit
            + 0.132 * parade
            - 0.136 * fall,
        )
    )
    key("Root", Q(), shift)
    for n, (a, k, b, s, j) in legs.items():
        phase = p + (pi if s * j < 0 else 0)
        stride = cue(41, 54, 67, 84) if s * j < 0 else cue(54, 64, 84, 102)
        target = (
            b
            + step * (0.204 * F * cos(phase) + 0.142 * Z * max(0, sin(phase)) ** 2)
            + 0.631 * F * stride
            + 0.164 * Z * sin(pi * stride)
        )
        top, bottom, slide = solve(
            a, k, b, a + shift, target, F * j + 0.521 * s * X + 0.341 * Z
        )
        key(n, top, slide)
        key(n + ".Shin", top.inverted() @ bottom)
        key(n + ".Foot", bottom.inverted())
    key(
        "Thorax",
        Q(
            Z,
            0.043 * wave
            + 0.091 * step * cos(p)
            + 0.229 * draw
            - 0.339 * lift
            + 0.247 * strike
            - 0.327 * hit
            + 0.463 * parade
            - 0.39 * bow,
        )
        @ Q(
            X,
            0.071 * wave
            + 0.093 * step
            - 0.216 * lift
            + 0.296 * strike
            - 0.218 * hit
            + 0.183 * echo
            + 0.322 * fall,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.157 * wave
            + 0.134 * step
            - 0.317 * draw
            + 0.439 * lift
            - 0.237 * strike
            + 0.216 * hit
            - 0.447 * bow
            - 0.197 * rest,
        )
        @ Q(
            X,
            0.068 * wave
            - 0.117 * lift
            + 0.071 * strike
            + 0.164 * echo
            - 0.237 * parade
            + 0.31 * fall,
        ),
    )
    key(
        "Tongue",
        Q(
            X,
            0.117 * wave
            + 0.216 * step
            - 0.143 * draw
            - 0.526 * strike
            + 0.237 * rise
            + 0.293 * hit
            - 0.287 * bow
            + 0.251 * rest,
        ),
    )
    key(
        "Cradle",
        Q(
            X,
            0.097 * wave
            + 0.134 * step
            - 0.271 * draw
            + 0.193 * lift
            - 0.714 * strike
            + 0.334 * rise
            + 0.236 * hit
            - 0.233 * parade
            + 0.127 * fall,
        ),
        0.059 * lift * Z - 0.136 * strike * Z + 0.214 * strike * F,
    )
    for s in sides:
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.183 * wing
                    + 0.459 * step * wing
                    - 0.391 * draw
                    + 0.619 * lift
                    - 0.376 * strike
                    + 0.471 * rise
                    + 0.521 * hit
                    + 0.631 * parade
                    - 0.771 * fall
                ),
            ),
        )
        key(
            f"Train.{s}",
            Q(
                Y,
                -s
                * (
                    0.126 * sin(p * 3 + 0.511)
                    + 0.286 * step * wing
                    - 0.256 * draw
                    + 0.341 * lift
                    - 0.287 * strike
                    + 0.229 * rise
                    + 0.246 * hit
                    + 0.279 * parade
                    - 0.511 * fall
                ),
            ),
        )
        key(
            f"Comb.{s}",
            Q(
                X,
                0.139 * wave
                + 0.104 * step
                + 0.211 * draw
                - 0.229 * lift
                + 0.316 * strike
                - 0.417 * echo
                + 0.439 * bow
                + 0.583 * rest,
            ),
        )
        key(
            f"Arm.{s}",
            Q(
                X,
                0.093 * wave
                + 0.216 * step * s * sin(p)
                - 0.386 * draw
                - 0.591 * strike
                + 0.316 * rise
                + 0.291 * hit
                - 0.416 * parade
                + 0.216 * rest,
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                X,
                0.127 * wave
                - 0.291 * draw
                - 0.417 * lift
                - 0.284 * strike
                + 0.331 * hit
                - 0.391 * bow
                + 0.297 * fall,
            ),
        )
        key(
            f"Hook.{s}",
            Q(
                Y,
                s
                * (
                    0.174 * wave
                    + 0.126 * step
                    + 0.219 * lift
                    - 0.451 * strike
                    + 0.287 * hit
                    - 0.34 * parade
                    + 0.29 * fall
                ),
            ),
        )
        for j in range(2):
            i = j * 2 + (s > 0)
            release = cue(4 + 11 * i, 21 + 11 * i, 61 + 4 * i, 84 + 6 * i)
            key(
                f"Latch.{s}.{j}",
                Q(
                    Y,
                    -s
                    * (
                        0.039 * wave
                        + 0.124 * step
                        + 0.718 * release
                        + 0.173 * hit
                        + 0.261 * parade
                        - 0.116 * rest
                    ),
                ),
            )


bake(rig, tuple(counts.values()), pose)
