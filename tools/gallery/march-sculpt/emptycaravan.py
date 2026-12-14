"""The Empty Caravan • Manifested Passenger. Blender 4.3 -- empty_caravan/model.glb."""

import bpy, sys, random, numpy as np
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import V, Q, X, Y, Z, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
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
rng = random.Random(631427)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "The Empty Caravan", bpy.data.armatures.new("Dunmire")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0, 0.473))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.169 * Z
head = V((0, -1.674, 0.631))
joint("Head", head, head + 0.329 * F, "Root")
lamp = head + 0.373 * F + 0.441 * Z
joint("Lamp", lamp, lamp - 0.516 * Z, "Head")
axle = V((0, -1.674, 0.279))
joint("Guide", axle, axle + 0.391 * X, "Head")
carts = []
for i in range(6):
    a = (i + 0.997) * tau / 7
    d = cos(a) * F + sin(a) * X
    x = X * cos(a) + Y * sin(a)
    p = 1.484 * d + 0.279 * Z
    carts.append((p, d, x))
    n = f"Cart.{i}"
    joint(n, p, p + 0.483 * Z, "Root")
    joint(f"Hub.{i}", p, p + 0.381 * d, n)
    joint(f"Bow.{i}", p + 0.562 * Z, p + 0.817 * Z, n)
k, d, x = carts[3]
paper = k - 0.327 * d + 0.451 * Z
joint("Manifest", paper, paper - 0.283 * Z, "Cart.3")
h.sculpt()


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


h.front = tarp = patina("Mortuary tarp", (0.044, 0.039, 0.036), 0.786, 0.111, 0.073)
oak = patina("Cart timber", (0.086, 0.044, 0.027), 0.759, 0.036, 0.119)
slip = patina("Manifest", (0.526, 0.374, 0.213), 0.858, 0.012, 0.221)
red = patina("Cancelled", (0.386, 0.018, 0.011), 0.759, 0.021, 0.031)
gold = patina("Cart brass", (0.284, 0.163, 0.079), 0.368, 0.714, 0.116)
fire = patina("Lamp oil", (0.547, 0.237, 0.051), 0.267, 0.178, 0, 0.688)
iron = patina("Axle iron", (0.069, 0.056, 0.044), 0.384, 0.628, 0.123)
black = patina("Seat shadow", (0.011, 0.009, 0.007), 0.929)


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


# Twelve passenger wheels and one smaller steerage wheel. The iron
# crown circles 0.256 m from the shaft. The tire adds 0.023 m.
def wheel(q, x, d, w):
    ring(q, 0.256 * x, 0.256 * Z, 0.023, w, iron, 57, 8)
    for j in sides:
        ring(q + j * 0.019 * d, 0.244 * x, 0.244 * Z, 0.009, w, oak, 29, 5)
    post(q - 0.046 * d, q + 0.046 * d, 0.067, w, oak, 12)
    for j in sides:
        post(q + 0.037 * j * d, q + 0.069 * j * d, 0.034, w, gold, 10)
    for i in range(10):
        v = tau * i / 10
        e = x * cos(v) + Z * sin(v)
        post(q + 0.021 * e, q + 0.248 * e, 0.015, w, oak, 6, 0.011)
        bead(q + 0.226 * e + 0.016 * d, 0.008, w, gold)


for i, (p, d, x) in enumerate(carts):
    n = f"Cart.{i}"
    w = group(n)
    q = p + 0.219 * Z
    timber(q, 0.513 * x, 0.326 * d, 0.037 * Z, w, oak)
    timber(p + 0.077 * Z, 0.127 * x, 0.261 * d, 0.107 * Z, w, iron)
    post(p - 0.517 * d, p + 0.517 * d, 0.034, w, iron, 11)
    for s in sides:
        b = p + s * 0.407 * d
        wheel(b, x, d * s, group(f"Hub.{i}"))
        for j in range(3):
            timber(
                q + 0.284 * s * d + (0.063 + j * 0.079) * Z,
                0.493 * x,
                0.027 * d,
                0.034 * Z,
                w,
                oak,
            )
        for j in range(6):
            timber(
                q + (0.171 * j - 0.423) * x + s * 0.31 * d + 0.167 * Z,
                0.019 * x,
                0.023 * d,
                0.179 * Z,
                w,
                iron,
            )
            bead(
                q + (0.171 * j - 0.423) * x + s * 0.347 * d + 0.143 * Z, 0.016, w, gold
            )
        timber(q + 0.36 * s * x + 0.136 * Z, 0.063 * x, 0.281 * d, 0.019 * Z, w, oak)
        for j in range(4):
            e = q + 0.469 * s * x + (0.149 * j - 0.219) * d
            post(e, e + 0.28 * Z, 0.017, w, oak, 6)
        # Every doorway has its own hanging charm and visible iron hook.
        e = q + 0.44 * s * x + 0.341 * d
        for j in range(8):
            ring(
                e - 0.024 * j * Z,
                0.011 * (d if j % 2 else x),
                0.021 * Z,
                0.004,
                w,
                gold,
                8,
                4,
            )
        post(e - 0.202 * Z, e - 0.273 * Z, 0.023, w, gold, 7, 0.002)

    # The seam at the top rises while both side rails remain pinned.
    def canvas(t, v):
        a = pi * v
        z = 0.319 + 0.342 * sin(a)
        y = 0.361 * cos(a)
        z += 0.013 * sin(43 * t + v * 4) * sin(pi * v)
        offset = y * d + x * (1.112 * t - 0.556) + Z * z
        return q + offset, mix(n, f"Bow.{i}", sin(pi * v) ** 2), (t, v)

    grid(29, 22, canvas, tarp)
    for j in range(6):
        u = j / 5
        tube(lambda t: canvas(u, t)[0], 0.012, lambda t: canvas(u, t)[1], iron, 17, 5)
        for k in range(8):
            v = (k + 0.5) / 8
            b, bw, _ = canvas(u, v)
            bead(b, 0.012, bw, gold)
    for j in [0, 1]:
        tube(lambda t: canvas(t, j)[0], 0.017, w, oak, 22, 5)
    for j in [0, 1]:
        # A close-woven end screen, open on the side with the manifest.
        if j == 0:
            continue
        grid(
            8,
            16,
            lambda t, v: (
                q
                + 0.532 * x
                + d * 0.354 * cos(v * pi)
                + Z * (0.291 + 0.342 * t * sin(pi * v)),
                mix(n, f"Bow.{i}", t * sin(pi * v)),
                (t, v),
            ),
            tarp,
        )
        for t in [0.14, 0.47, 0.811]:
            post(
                q + 0.562 * x + 0.319 * Z + d * 0.349 * cos(pi * t),
                q
                + 0.562 * x
                + 0.319 * Z
                + d * 0.349 * cos(pi * t)
                + Z * 0.351 * sin(pi * t),
                0.011,
                w,
                iron,
                6,
            )
# A clay slip is reeled out over the third bench during the charge.
p, d, x = carts[3]
w = group("Manifest")


def page(t, v):
    return (
        paper
        - 0.414 * t * Z
        - (0.041 + 0.173 * t * t) * d
        + 0.121 * x * (2 * v - 1)
        + 0.014 * sin(16 * t + v) * d,
        w,
        (v, t),
    )


grid(22, 8, page, slip)
for j in range(6):
    tube(
        lambda t: page(0.24 + j * 0.097, 0.093 + 0.814 * t)[0] - 0.004 * d,
        0.009 if j == 3 else 0.002,
        w,
        red if j == 3 else iron,
        11,
        5,
    )
# Every cart has a visible drawbar and a through-pin. The lead
# wheel is captured by a fork that closes over a brass saddle.
for i, (p, d, x) in enumerate(carts):
    n = f"Cart.{i}"
    w = group(n)
    if i < 5:
        q, e, y = carts[i + 1]
        left = p + 0.451 * x + 0.187 * Z
        right = q - 0.451 * y + 0.187 * Z
        for dy in sides:
            l = left + 0.039 * dy * d
            r = right + 0.039 * dy * e
            tube(
                lambda t: l.lerp(r, t),
                0.021,
                lambda t: mix(n, f"Cart.{i+1}", t),
                iron,
                8,
                7,
            )
        post(left - 0.091 * Z, left + 0.121 * Z, 0.033, w, gold, 8)
for i, s in [(0, 1), (5, -1)]:
    p, d, x = carts[i]
    base = p - x * 0.413 * s + 0.216 * Z

    def bar(t):
        return path(
            [
                base,
                base - 0.239 * s * x + 0.097 * Z,
                base.lerp(head, 0.6) + 0.061 * F + 0.091 * Z,
                head + s * 0.203 * X + 0.042 * Z,
                head,
            ],
            t,
        )

    def weight(t):
        return mix(f"Cart.{i}", "Head", t)

    tube(bar, 0.069, weight, oak, 26, 12)
    for j in range(12):
        t = (j + 0.5) / 12
        b = bar(t)
        u = (bar(t + 0.001) - bar(t)).normalized()
        v = u.cross(Z).normalized()
        ring(
            b,
            0.071 * v,
            0.071 * u.cross(v),
            0.011,
            weight(t),
            iron if j % 3 else gold,
            11,
            5,
        )
        if j in (1, 3, 7):
            for k in range(6):
                ring(
                    b - (0.081 + k * 0.022) * Z,
                    0.013 * (X if k % 2 else Y),
                    0.017 * Z,
                    0.004,
                    weight(t),
                    gold,
                    7,
                    4,
                )
            post(b - 0.196 * Z, b - 0.312 * Z, 0.024, weight(t), gold, 7, 0.001)
w = group("Head")
wheel(axle, F, X, group("Guide"))
post(axle - 0.137 * X, axle + 0.137 * X, 0.032, w, iron, 11)
for s in sides:
    pin = axle + s * 0.091 * X
    post(pin, head + 0.091 * s * X, 0.027, w, oak, 9)
    post(pin, head + 0.367 * s * X + 0.073 * Z, 0.019, w, iron, 8)
    bead(pin + s * 0.033 * X, 0.034, w, gold)
    ring(pin + 0.024 * s * X, 0.047 * Y, 0.047 * Z, 0.007, w, gold, 12)
arc([head, head + 0.189 * Z, head + 0.314 * Z + 0.141 * F, lamp], 0.043, w, oak, 17, 8)
for i in range(3):
    ring(head + 0.076 * i * Z, 0.059 * X, 0.059 * Y, 0.008, w, gold, 11)
w = group("Lamp")
for j in range(8):
    ring(
        lamp - 0.021 * j * Z,
        0.011 * (X if j % 2 else Y),
        0.016 * Z,
        0.004,
        w,
        gold,
        8,
        5,
    )
q = lamp - 0.321 * Z
for s in sides:
    ring(q + s * 0.154 * Z, 0.126 * X, 0.126 * Y, 0.013, w, gold, 17, 5)
    post(q + s * 0.15 * Z, q + s * 0.196 * Z, 0.118, w, iron, 13, 0.044)
oval(q, 0.053 * X, 0.056 * Y, 0.116 * Z, fire, w, 15, 9)
for j in range(7):
    e = (cos(j * tau / 7) * X + sin(j * tau / 7) * Y) * 0.115
    post(q + e - 0.148 * Z, q + e + 0.148 * Z, 0.009, w, gold, 6)
h.finish("The Empty Caravan • Manifested Passenger")
counts = dict(Idle=154, Move=52, Attack=128, Hit=43, Victory=143, Yield=122)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 128, b / 128, c / 128, d / 128)

    travel = float(name == "Move")
    choose = cue(0, 17, 24, 42)
    breathe = cue(13, 34, 41, 56)
    sign = cue(26, 49, 54, 76)
    rush = cue(49, 69, 72, 109)
    stop = cue(73, 93, 101, 124)
    hit = beat("Hit", 0, 0.193, 0.247, 0.728)
    echo = beat("Hit", 0.246, 0.576, 0.649, 0.984)
    circle = beat("Victory", 0.026, 0.436, 0.671, 0.992)
    file = beat("Victory", 0.207, 0.671, 0.787, 0.986)
    collapse = beat("Yield", 0.031, 0.813)
    hush = beat("Yield", 0.319, 0.988)
    wave = sin(p)
    yaw = (
        0.031 * wave
        + 0.069 * travel * cos(p)
        - 0.279 * choose
        + 0.121 * breathe
        + 0.396 * sign
        - 0.093 * rush
        + 0.073 * stop
        - 0.172 * hit
        + 0.084 * echo
        + 0.397 * circle
        - 0.136 * collapse
    )
    move = (
        0.031 * wave
        + 0.031 * travel * sin(2 * p)
        - 0.177 * sign
        + 0.727 * rush
        + 0.091 * stop
        - 0.191 * hit
        + 0.127 * echo
        + 0.076 * circle
        - 0.056 * collapse
    )
    key(
        "Root",
        Q(Z, yaw),
        V(
            (
                0.047 * wave
                + 0.068 * travel * cos(p)
                + 0.097 * choose
                + 0.184 * rush
                - 0.136 * hit,
                -move,
                0,
            )
        ),
    )
    key(
        "Head",
        Q(
            Z,
            -0.053 * wave
            + 0.132 * travel * cos(p)
            - 0.141 * choose
            + 0.281 * sign
            + 0.176 * rush
            + 0.217 * hit
            - 0.271 * circle
            + 0.437 * hush,
        ),
        V(
            (
                0.033 * wave - 0.069 * choose + 0.113 * rush,
                -0.041 * wave
                - 0.061 * travel
                + 0.144 * sign
                - 0.219 * rush
                + 0.112 * hit
                - 0.147 * circle,
                0,
            )
        ),
    )
    key(
        "Guide",
        Q(
            X,
            travel * p
            + move / 0.279
            + 0.166 * wave
            - 0.537 * sign
            + 0.776 * rush
            - 0.419 * hit
            + 0.364 * circle,
        ),
    )
    key(
        "Lamp",
        Q(
            X,
            0.167 * wave
            + 0.239 * travel * sin(2 * p)
            - 0.376 * choose
            + 0.354 * sign
            - 0.691 * rush
            + 0.561 * stop
            + 0.572 * hit
            - 0.428 * circle
            + 0.414 * hush,
        ),
    )
    key(
        "Manifest",
        Q(
            X,
            0.077 * wave
            + 0.13 * travel
            - 0.153 * breathe
            + 0.338 * sign
            - 0.213 * rush
            + 0.36 * hit
            - 0.521 * file
            + 0.89 * hush,
        ),
        (
            0.021 * wave
            + 0.147
            - 0.141 * sign
            + 0.119 * rush
            + 0.071 * hit
            - 0.093 * file
            + 0.101 * hush
        )
        * Z,
    )
    for i, (a, d, x) in enumerate(carts):
        lag = cue(48 + i * 2, 67 + i, 76 + i * 2, 105 + i * 3)
        u = p - 0.613 * i
        breathe1 = breathe if i == 3 else 0.18 * choose
        key(
            f"Cart.{i}",
            Q(
                Z,
                0.039 * sin(u)
                + 0.067 * travel * cos(u)
                - 0.051 * choose
                + 0.104 * lag
                - 0.118 * hit
                + 0.091 * circle
                - 0.174 * collapse,
            ),
            d
            * (
                0.033 * cos(u)
                + 0.044 * travel * sin(u)
                + 0.091 * breathe1
                + 0.063 * lag
                - 0.084 * hit
                + 0.039 * file
                - 0.089 * collapse
            ),
        )
        # The two passenger wheels share one through-axle.
        key(
            f"Hub.{i}",
            Q(
                d,
                travel * p
                + 1.484 * yaw / 0.279
                + move * d.x / 0.279
                + 0.163 * lag
                + 0.111 * echo,
            ),
        )
        key(
            f"Bow.{i}",
            Q(
                X,
                0.027 * wave
                + 0.047 * travel
                + 0.086 * breathe1
                - 0.074 * lag
                + 0.067 * echo
                - 0.179 * hush,
            ),
            Z
            * (
                0.029 * sin(u)
                + 0.048 * travel
                + 0.211 * breathe1
                + 0.111 * sign
                - 0.041 * lag
                - 0.084 * hit
                + 0.091 * circle
                - 0.131 * hush
            ),
        )


bake(rig, tuple(counts.values()), pose)
