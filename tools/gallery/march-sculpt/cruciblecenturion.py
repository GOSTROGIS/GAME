"""Crucible Centurion • White Heat. Blender 4.3 -- crucible_centurion/model.glb."""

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
rng = random.Random(892029)
rf = rng.uniform
rig = harbor.rig = bpy.data.objects.new(
    "Crucible Centurion", bpy.data.armatures.new("Cinderward")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = harbor.bones = rig.data.edit_bones
root = V((0, 0, 1.397))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.173 * Z
joint("Head", root, root + 0.472 * Z, "Root")
joint("Slag", root + 0.329 * Z, root + 0.531 * Z, "Head")
legs = {}
for i in range(4):
    s = (-1) ** i
    j = (-1) ** (i // 2)
    d = (s * X + 0.987 * j * F).normalized()
    n = f"Column.{i}"
    a = root + 0.632 * d - 0.127 * Z
    k = 1.173 * d + (1.126 - 0.086 * j) * Z
    b = 1.476 * d + 0.194 * Z
    legs[n] = (a, k, b, d, i, s, j)
    joint(n, a, k, "Root")
    joint(n + ".Pin", k, b, n)
    joint(n + ".Foot", b, b + 0.237 * F, n + ".Pin")
    joint(n + ".Chain", k, k + 0.13 * d - 0.07 * Z, n)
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


harbor.front = forge = patina("Forge plate", (0.043, 0.027, 0.017), 0.521, 0.629, 0.262)
coal = patina("Ash iron", (0.029, 0.022, 0.021), 0.572, 0.537, 0.183)
hinge = patina("Tarnished hinge", (0.106, 0.065, 0.037), 0.427, 0.677, 0.173)
melt = patina("Melt", (0.912, 0.071, 0.003), 0.303, 0.134, 0, 1.236)
sun = patina("Sun rim", (1, 0.284, 0.018), 0.271, 0.297, 0, 2.286)
wire = patina("Copper seam", (0.671, 0.103, 0.009), 0.514, 0.617, 0, 0.496)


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


def block(p, x, y, z, w, m):
    def edge(t, v):
        l, r = profile(
            [(-1, 0.001), (-1, 0.846), (-0.877, 1), (0.877, 1), (1, 0.846), (1, 0.001)],
            t,
        )
        smooth = lambda b: (1 if b > 0 else -1) * abs(b) ** 0.219
        return (
            p + l * z + r * (x * smooth(cos(v * tau)) + y * smooth(sin(v * tau))),
            w,
            (t, v),
        )

    grid(10, 16, edge, m, x.cross(y).dot(z) < 0)


def chain(pts, w, n, a):
    for i in range(n):
        t = (i + 0.5) / n
        b = (path(pts, t + 0.029) - path(pts, t - 0.029)).normalized()
        c = a.cross(b).normalized()
        ring(
            path(pts, t),
            0.054 * b,
            0.029 * (c if i % 2 else c.cross(b)),
            0.009,
            w,
            coal,
            13,
            5,
        )


H = group("Head")
L = group("Slag")


def circle(a):
    return X * sin(a) + F * cos(a)


# Rolled mouth, deep refractory lining, stepped iron staves and hoops.
def cup(t, v):
    r, z = profile(
        [
            (0.001, -0.532),
            (0.397, -0.54),
            (0.55, -0.478),
            (0.631, -0.264),
            (0.749, 0.353),
            (0.772, 0.526),
            (0.799, 0.559),
            (0.783, 0.624),
            (0.668, 0.623),
            (0.652, 0.568),
            (0.611, 0.339),
            (0.537, 0.081),
            (0.002, 0.079),
        ],
        t,
    )
    return root + circle(v * tau) * r + z * Z, H, (t, v)


grid(48, 63, cup, forge)
for z, r in [
    (-0.467, 0.553),
    (-0.393, 0.598),
    (-0.276, 0.64),
    (0.369, 0.759),
    (0.471, 0.786),
    (0.596, 0.789),
]:
    p = root + z * Z
    ring(p, r * X, r * Y, 0.029, H, hinge, 53)
    for i in range(27):
        bead(p + circle(i * tau / 27) * (r + 0.022), 0.015, H, forge)
for a in [tau * i / 16 for i in range(16)]:
    n = circle(a)
    u = Z.cross(n)
    block(
        root + 0.699 * n + 0.039 * Z,
        0.016 * u,
        0.038 * n,
        0.363 * Z + 0.067 * n,
        H,
        coal,
    )
    for j in range(5):
        p = root + (0.659 + 0.029 * j) * n + (-0.197 + 0.123 * j) * Z
        bead(p + 0.02 * n, 0.018, H, hinge)
    for i in range(6):
        b = a + pi / 16
        d = circle(b)
        v = Z.cross(d)
        q = root + d * (0.659 + 0.019 * i) + (-0.217 + 0.102 * i) * Z
        block(q, 0.121 * v, 0.017 * d, 0.049 * Z + 0.008 * d, H, forge)
        if (i + int(a * 7)) % 3 == 0:
            arc(
                [
                    q - 0.096 * v + 0.019 * d,
                    q - 0.026 * v + 0.019 * d + 0.021 * Z,
                    q + 0.074 * v + 0.019 * d - 0.027 * Z,
                ],
                0.003,
                H,
                wire,
                5,
                4,
            )
for i in range(3):
    r = 0.606 + 0.018 * i
    p = root + (0.363 + 0.072 * i) * Z
    ring(p, r * X, r * Y, 0.009, H, wire, 46)
post(root + 0.152 * Z, root + 0.343 * Z, 0.598, L, melt, 49)
ring(root + 0.344 * Z, 0.593 * X, 0.593 * Y, 0.014, L, sun, 54)
for i in range(27):
    a = tau * i / 27
    d = circle(a)
    u = Z.cross(d)
    q = root + 0.351 * Z + rf(0.113, 0.486) * d
    oval(q, rf(0.034, 0.137) * d, rf(0.038, 0.146) * u, 0.012 * Z, forge, L, 12, 7)
    arc(
        [q - 0.132 * d, q + 0.023 * u + 0.011 * Z, q + 0.017 * d + 0.087 * u],
        rf(0.003, 0.009),
        L,
        sun,
        7,
        4,
    )
for j in range(4):
    a = j * pi * 0.5 + 0.785
    p = root + 0.611 * circle(a)
    for s in sides:
        v = Z.cross(circle(a))
        chain(
            [
                p + 0.448 * Z + 0.181 * circle(a) + 0.046 * s * v,
                p + 0.381 * circle(a) + 0.098 * Z + 0.038 * s * v,
                p + 0.507 * circle(a) - 0.166 * Z,
            ],
            H,
            10,
            v,
        )
for n, (a, k, b, d, i, s, j) in legs.items():
    w = group(n)
    arc(
        [a - 0.161 * d, a, a + 0.211 * d],
        0.141,
        lambda t: mix("Head", n, ease(t / 0.697)),
        coal,
        16,
        12,
    )
    u = d.cross(Z).normalized()
    oval(a, 0.226 * X, 0.208 * Y, 0.214 * Z, coal, w, 18, 12)
    post(a, k, 0.163, w, forge, 24, 0.181)
    for t in [0.17, 0.29, 0.68, 0.89]:
        p = a.lerp(k, t)
        ring(p, 0.189 * u, 0.188 * (k - a).normalized().cross(u), 0.023, w, hinge, 21)
    oval(k, 0.216 * X, 0.217 * Y, 0.219 * Z, forge, w, 22, 14)
    post(k - 0.233 * u, k + 0.233 * u, 0.131, w, hinge, 22)
    for v in sides:
        post(k + 0.213 * v * u, k + 0.246 * v * u, 0.085, w, coal, 13)
        for m in range(6):
            bead(
                k
                + 0.235 * v * u
                + 0.108 * (d * cos(tau * m / 6) + Z * sin(tau * m / 6)),
                0.015,
                w,
                forge,
            )
        chain(
            [
                k + 0.124 * v * u + 0.079 * Z,
                k + 0.152 * v * u + 0.212 * d - 0.116 * Z,
                k + 0.171 * v * u + 0.271 * d - 0.429 * Z,
            ],
            group(n + ".Chain"),
            9,
            u,
        )
    shin = group(n + ".Pin")
    axis = (b - k).normalized()
    x = u
    y = axis.cross(x)
    hot = i == 1
    post(k, b, 0.139, shin, melt if hot else forge, 26, 0.198)
    for m in range(12):
        e = x * cos(tau * m / 12) + y * sin(tau * m / 12)
        cross = axis.cross(e)
        p = k.lerp(b, 0.573) + 0.167 * e
        block(p, 0.042 * cross, 0.019 * e, 0.338 * axis + 0.021 * e, shin, forge)
        if hot or m % 4 == 0:
            points = [
                p
                + (0.044 - 0.006 * o) * e
                + (0.042 * rf(-0.781, 0.781)) * cross
                + (0.232 - 0.076 * o) * axis
                for o in range(7)
            ]
            arc(
                points,
                0.006 if hot else 0.004,
                shin,
                sun if hot and m % 2 else wire,
                9,
                4,
            )
    for t in [0.237, 0.317, 0.593, 0.858]:
        p = k.lerp(b, t)
        r = 0.161 + 0.059 * t
        ring(p, r * x, r * y, 0.024, shin, hinge, 19, 6)
        ring(p + 0.042 * axis, r * x, r * y, 0.015, shin, forge, 19, 5)
        for m in range(9):
            bead(
                p + (r + 0.021) * (x * cos(tau * m / 9) + y * sin(tau * m / 9)),
                0.011,
                shin,
                coal,
            )
    foot = group(n + ".Foot")
    e = (d + 0.533 * F).normalized()
    cross = Z.cross(e)
    block(b - 0.097 * Z, 0.216 * cross, 0.194 * e, 0.083 * Z, foot, forge)
    block(b + 0.034 * Z, 0.191 * cross, 0.176 * e, 0.071 * Z, foot, hinge)
    for v in [-1, 0, 1]:
        p = b + 0.237 * e + 0.149 * v * cross - 0.123776 * Z
        block(p, 0.069 * cross, 0.18 * e, 0.067 * Z, foot, forge)
        block(
            p + 0.065 * Z - 0.034 * e,
            0.061 * cross,
            0.123 * e - 0.063 * Z,
            0.034 * Z,
            foot,
            hinge,
        )
        for l in sides:
            bead(p + 0.173 * e + 0.041 * l * cross, 0.012, foot, coal)
harbor.finish("Crucible Centurion • White Heat")
counts = dict(Idle=148, Move=54, Attack=126, Hit=39, Victory=128, Yield=106)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 126, b / 126, c / 126, d / 126)

    gait = float(name == "Move")
    bank = cue(3, 24, 29, 48)
    lift = cue(22, 44, 49, 66)
    stamp = cue(45, 66, 69, 97)
    splash = cue(62, 79, 87, 112)
    hit = beat("Hit", 0, 0.18, 0.307, 0.743)
    sway = beat("Hit", 0.273, 0.58, 0.693, 0.99)
    parade = beat("Victory", 0.061, 0.346, 0.728, 0.98)
    roll = beat("Victory", 0.371, 0.616, 0.748, 0.912)
    spill = beat("Yield", 0.034, 0.831)
    down = beat("Yield", 0.289, 0.961)
    w = sin(p)
    shift = V(
        (
            0.029 * w
            + 0.087 * gait * cos(p)
            + 0.149 * bank
            + 0.249 * lift
            - 0.336 * stamp
            + 0.111 * hit,
            0.039 * w + 0.11 * lift - 0.582 * stamp + 0.183 * hit + 0.117 * spill,
            0.048 * w
            + 0.068 * gait * cos(2 * p)
            - 0.182 * bank
            + 0.113 * lift
            - 0.424 * stamp
            + 0.033 * splash
            - 0.131 * hit
            + 0.182 * parade
            - 0.543 * spill,
        )
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(
            Z,
            0.066 * w
            + 0.179 * gait * cos(p)
            + 0.171 * bank
            - 0.169 * lift
            + 0.103 * stamp
            - 0.169 * hit
            + 0.219 * parade,
        )
        @ Q(
            Y,
            -0.21
            + 0.066 * cos(p)
            + 0.212 * bank
            + 0.173 * lift
            - 0.226 * stamp
            + 0.117 * splash
            + 0.273 * hit
            - 0.231 * roll
            + 0.451 * spill,
        )
        @ Q(
            X,
            0.224
            + 0.051 * w
            + 0.087 * gait
            - 0.316 * lift
            + 0.287 * stamp
            - 0.128 * splash
            - 0.271 * hit
            + 0.181 * sway
            - 0.133 * parade
            + 0.376 * down,
        ),
    )
    key(
        "Slag",
        Q(
            Z,
            0.211 * w
            + 0.367 * gait
            + 0.531 * bank
            - 0.96 * lift
            + 1.233 * stamp
            - 0.412 * splash
            + 0.721 * hit
            - 0.397 * sway
            + 0.739 * parade
            - 0.267 * roll
            + 0.61 * down,
        ),
        (
            0.023 * w
            - 0.047 * bank
            + 0.071 * lift
            - 0.039 * stamp
            + 0.113 * splash
            + 0.076 * hit
            + 0.059 * parade
            - 0.091 * spill
        )
        * Z,
    )
    for n, (a, k, b, d, i, s, j) in legs.items():
        phase = p + pi * (s * j < 0)
        target = (
            b
            + gait * (0.216 * cos(phase) * F + 0.192 * max(0, sin(phase)) ** 2 * Z)
            + 0.121 * d * spill
        )
        stride = cue(29, 66, 73, 107) if i == 1 else 0
        if i == 1:
            target += stride * (0.989 * X + 0.753 * F) + 0.697 * sin(pi * stride) * Z
        if i == 2:
            target += 0.227 * roll * Z
        top, bottom, slide = solve(a, k, b, a + shift, target, d + 0.787 * Z)
        key(n, top, slide)
        key(n + ".Pin", top.inverted() @ bottom)
        key(n + ".Foot", bottom.inverted())
        key(
            n + ".Chain",
            Q(
                Y,
                s
                * (
                    0.067 * cos(p + i)
                    + 0.114 * gait * sin(p)
                    + 0.164 * bank
                    - 0.224 * lift
                    + 0.318 * stamp
                    - 0.171 * splash
                    + 0.253 * hit
                    - 0.237 * parade
                    + 0.223 * spill
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
