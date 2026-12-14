"""Wicker Child • Ninth Skip. Blender 4.3 -- wicker_child/model.glb."""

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
rng = random.Random(605187)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new("Wicker Child", bpy.data.armatures.new("Dunmire"))
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.016, 1.123))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.161 * Z
joint("Basket", root, root + 0.312 * Z, "Root")
head = root + 0.231 * Z
joint("Head", head, head + 0.311 * Z, "Basket")
finial = head + 0.391 * X + 0.266 * Z
joint("Plumb", finial, finial - 0.366 * Z, "Head")
seed = V((0.851, -0.283, 0.939))
joint("Seed", seed, seed + 0.123 * Z, "Root")
arms = {}
legs = {}
for s in sides:
    a = root + 0.211 * s * X + 0.136 * Z
    k = V((0.43 * s, 0.071 * s, 1.084))
    b = V((-0.487, -0.139, 1.259)) if s < 0 else V((0.624, -0.053, 1.252))
    arms[s] = a, k, b
    joint(f"Arm.{s}", a, k, "Basket")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b + 0.124 * s * X, f"Forearm.{s}")
    a = root + 0.117 * s * X - 0.311 * Z
    k = V((-0.101, -0.248, 0.617)) if s < 0 else V((0.161, 0.042, 0.543))
    b = V((-0.353, -0.027, 0.481)) if s < 0 else V((-0.038, 0.241, 0.264))
    legs[s] = a, k, b
    joint(f"Thigh.{s}", a, k, "Basket")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.011 * F - 0.139 * Z, f"Shin.{s}")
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


h.front = reed = patina("Mire willow", (0.156, 0.093, 0.042), 0.843, 0.019, 0.151)
ribbon = patina("Reed twist", (0.206, 0.132, 0.064), 0.632, 0.174, 0.199)
seedlight = patina("Seed light", (0.139, 0.169, 0.027), 0.67, 0.026, 0.077, 0.209)
string = patina("Drawstrings", (0.039, 0.028, 0.021), 0.464, 0.371, 0.047)
iron = patina("Seed iron", (0.194, 0.094, 0.043), 0.298, 0.736, 0.091)
moss = patina("Moss thread", (0.073, 0.068, 0.026), 0.861, 0.069, 0.091)
bark = patina("Reed core", (0.053, 0.041, 0.019), 0.798, 0.012, 0.036)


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


# A woven pear is open at the front. The lining begins on the inner
# lip, narrows through the cavity and finishes at the far pole.
w = group("Basket")


def chamber(t, v, more=0):
    x, y, z = profile(
        [
            (0.009, 0.289, 0.019),
            (0.154, 0.252, 0.197),
            (0.224, 0.171, 0.317),
            (0.253, 0.021, 0.391),
            (0.228, -0.137, 0.341),
            (0.174, -0.214, 0.291),
            (0.151, -0.183, 0.266),
            (0.169, -0.091, 0.243),
            (0.142, 0.034, 0.217),
            (0.078, 0.116, 0.132),
            (0.004, 0.154, 0.007),
        ],
        t,
    )
    a = tau * v
    return (
        root
        + (x + more) * X * sin(a)
        + Y * y
        + (z + more) * Z * cos(a)
        - 0.017 * X * sin(a) * cos(a)
    )


grid(45, 63, lambda t, v: (chamber(t, v), w, (v, t)), bark)
grid(
    24,
    47,
    lambda t, v: (chamber(0.578 + 0.422 * t, v, -0.009) - 0.004 * Y, w, (v, t)),
    seedlight,
)
for i in range(37):

    def warp(t):
        a = i / 37 + 0.011 * sin(t * pi)
        return chamber(0.601 * t, a, 0.011 + 0.007 * cos(24 * pi * t))

    tube(warp, 0.008, w, ribbon if i % 4 else reed, 30, 6)
for j in range(24):

    def weft(t):
        return chamber(
            0.019 + j * 0.0229, t, 0.014 - 0.006 * cos(tau * 37 * t + pi * j)
        )

    tube(weft, 0.009, w, reed if j % 3 else moss, 89, 5)
for i in range(5):
    tube(
        lambda t: chamber(
            0.488 + 0.009 * cos(27 * tau * t + i * 1.257),
            t,
            0.012 + 0.011 * sin(27 * tau * t + i * 1.257),
        ),
        0.009,
        w,
        ribbon,
        118,
        5,
    )
for i in range(11):
    tube(
        lambda t: chamber(0.621 + i * 0.029, t, -0.014 + 0.006 * sin(11 * tau * t)),
        0.006,
        w,
        moss,
        32,
        5,
    )
# Broken ends and ash-coloured ligatures catching on the weave.
for i in range(127):
    t = rf(0.083, 0.49)
    a = rf(0, 1)
    p = chamber(t, a, 0.014)
    d = (p - root).normalized()
    arc(
        [p, p + d * 0.018, p + rf(0.018, 0.041) * d - rf(0.012, 0.059) * Z],
        lambda t: 0.006 - 0.005 * t,
        w,
        rng.choice([reed, moss, ribbon]),
        6,
        4,
    )
for j in range(61):
    q = chamber(rf(0.638, 0.969), rf(0, 1), -0.008)
    bead(q, rf(0.002, 0.007), w, seedlight)
# The head is the hollow basket handle; the sounding weight hangs
# clear on the right and has its own pivot.
w = group("Head")


def handle(t):
    a = -0.193 + (pi + 0.386) * t
    return head + 0.187 * cos(a) * X + 0.042 * Y + 0.339 * sin(a) * Z


for j in range(8):

    def twisted(t):
        a = 7 * tau * t + j * 0.7854
        cross = (handle(t + 0.0001) - handle(t)).normalized().cross(Y)
        return handle(t) + 0.0173 * (cross * sin(a) + Y * cos(a))

    tube(twisted, 0.0075, w, ribbon if j % 3 else reed, 59, 6)
for j in range(13):
    t = (j + 0.5) / 13
    cross = (handle(t + 0.0001) - handle(t)).normalized().cross(Y)
    for i in sides:
        ring(handle(t + i * 0.004), 0.024 * cross, 0.024 * Y, 0.004, w, moss, 13, 5)
arc([handle(0.123), finial - 0.077 * X - 0.136 * Z, finial], 0.004, w, string, 14)
w = group("Plumb")
post(finial, finial - 0.183 * Z, 0.004, w, string, 5)
for j in range(3):
    p = finial - (0.109 + j * 0.044) * Z
    oval(p, 0.021 * X, 0.024 * Y, 0.028 * Z, iron, w, 9, 7)
post(finial - 0.207 * Z, finial - 0.354 * Z, 0.019, w, iron, 9, 0.002)


# Tied, flexible bundles of sticks radiate from the woven shell.
def bundle(a, b, w, r):
    axis = (b - a).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)
    post(a, b, r * 0.73, w, bark, 9)
    for k in range(8):

        def stick(t):
            u = k * 0.7854 + t * 0.982
            return a.lerp(b, t) + r * (0.86 + 0.149 * sin(t * 12 + k)) * (
                x * cos(u) + y * sin(u)
            )

        tube(stick, 0.273 * r, w, rng.choice([reed, ribbon, bark]), 12, 6)
        for j in range(2):
            q = stick(rf(0.057, 0.862))
            post(
                q,
                q + rf(0.016, 0.043) * axis + 0.026 * x * cos(k) + 0.026 * y * sin(k),
                0.004,
                w,
                reed,
                5,
                0.001,
            )
    for j in [0, 0.033, 0.939, 0.973]:
        ring(
            a.lerp(b, j),
            r * 1.18 * x,
            r * 1.18 * y,
            0.005,
            w,
            moss if j < 0.51 else reed,
            13,
            5,
        )


for s in sides:
    for ankle in (False, True):
        a, k, b = (legs if ankle else arms)[s]
        u, v, end = ("Thigh", "Shin", "Foot") if ankle else ("Arm", "Forearm", "Hand")
        bundle(a, k, group(f"{u}.{s}"), 0.049 if ankle else 0.036)
        bundle(k, b, group(f"{v}.{s}"), 0.034 if ankle else 0.029)
        oval(k, 0.041 * X, 0.043 * Y, 0.048 * Z, reed, group(f"{v}.{s}"), 12, 7)
        w = group(f"{end}.{s}")
        n = (
            -Z + 0.263 * F
            if ankle
            else 0.396 * X + (0.817 * Z if s < 0 else -0.217 * Z) + 0.551 * F
        )
        n.normalize()
        y = n.cross(X).normalized()
        x = y.cross(n)
        bundle(b, b + 0.059 * n, w, 0.027)
        for i in range(5):
            f = b + 0.054 * n + x * 0.011 * (i - 2)
            g = f + 0.057 * n + x * 0.021 * (i - 2)
            h1 = g + (0.056 - 0.009 * abs(i - 2)) * n + x * 0.015 * (i - 2) + 0.014 * y
            arc(
                [f, g, h1, h1 + 0.016 * y + 0.017 * n],
                lambda t: 0.008 - 0.004 * t,
                w,
                reed if i % 2 else ribbon,
                11,
                6,
            )
            ring(g, x * 0.008, y * 0.008, 0.003, w, moss, 8, 4)
            bead(h1, 0.006, w, iron)
w = group("Seed")
oval(seed, 0.084 * X, 0.073 * Y, 0.087 * Z, bark, w, 16, 11)
for i in range(11):
    a = i * 0.5712
    n = cos(a) * X + sin(a) * Y
    ring(seed, 0.074 * Z, 0.084 * n, 0.009, w, iron if i % 4 else reed, 21, 5)
    p = seed + 0.074 * n
    post(p, p + 0.031 * n - 0.027 * Z, 0.014, w, iron, 6, 0.001)
for i in range(7):
    p = seed + 0.059 * X * cos(i * tau / 7) + 0.052 * Y * sin(i * tau / 7)
    arc(
        [p, p - 0.093 * Z, p + rf(-0.034, 0.031) * X - rf(0.161, 0.292) * Z],
        lambda t: 0.007 - 0.006 * t,
        w,
        moss,
        11,
        5,
    )
# The eight visible shadows are literal drawstrings. Each endpoint
# follows its own limb, the opposite end the same suspended seed.
anchors = [
    ("Hand.1", arms[1][2]),
    ("Forearm.1", arms[1][1]),
    ("Basket", chamber(0.456, 0.217)),
    ("Basket", chamber(0.489, 0.326)),
    ("Basket", chamber(0.472, 0.416)),
    ("Thigh.1", legs[1][0]),
    ("Shin.1", legs[1][1]),
    ("Foot.1", legs[1][2]),
]
for i, (bone, a) in enumerate(anchors):
    end = seed + V((-0.052, -0.011, 0.057 - 0.014 * i))

    def silk(t):
        return (
            a.lerp(end, t)
            - Z * sin(pi * t) * (0.067 + 0.016 * i)
            + 0.021 * F * sin(tau * t + i) * sin(pi * t)
        )

    tube(silk, 0.004, lambda t: mix(bone, "Seed", t), string, 29, 5)
    ring(a, 0.017 * X, 0.029 * Z, 0.005, group(bone), iron, 12, 5)
anchors_low = {
    n: np.array(
        [list(v) for v, w in zip(h.verts, h.weights) if v.z < 0.791 and w == group(n)]
    )
    for n in [f"Foot.{k}" for k in sides] + [f"Shin.{k}" for k in sides]
}
h.finish("Wicker Child • Ninth Skip")
counts = dict(Idle=119, Move=36, Attack=116, Hit=32, Victory=127, Yield=98)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 116, b / 116, c / 116, d / 116)

    gait = float(name == "Move")
    # Eight beats shorten the strings. On the ninth the iron seed
    # crosses the opening and skips out beyond the spread toes.
    count = sum(cue(i * 6, i * 6 + 3, i * 6 + 3, i * 6 + 6) for i in range(8))
    collect = cue(3, 44, 49, 64)
    leap = cue(41, 56, 61, 75)
    throw = cue(55, 69, 72, 102)
    recoil = cue(70, 86, 91, 115)
    hit = beat("Hit", 0, 0.172, 0.219, 0.651)
    echo = beat("Hit", 0.176, 0.574, 0.639, 0.999)
    climb = beat("Victory", 0.031, 0.321, 0.485, 0.864)
    bow = beat("Victory", 0.297, 0.626, 0.703, 0.988)
    fall = beat("Yield", 0.044, 0.822)
    close = beat("Yield", 0.42, 0.972)
    wave = sin(p)
    drift = V(
        (
            0.037 * wave
            + 0.087 * gait * cos(p)
            - 0.123 * collect
            + 0.119 * leap
            - 0.063 * throw
            + 0.074 * hit,
            0.039 * wave - 0.071 * gait + 0.233 * leap - 0.479 * throw + 0.151 * hit,
            0,
        )
    )
    swivel = (
        Q(
            Z,
            0.127 * wave
            + 0.281 * gait * cos(p)
            + 0.559 * collect
            - 0.324 * leap
            - 0.438 * throw
            + 0.288 * hit
            - 0.611 * climb
            + 0.319 * bow,
        )
        @ Q(
            X,
            0.039 * wave
            + 0.107 * gait
            + 0.043 * count
            - 0.189 * leap
            + 0.234 * throw
            - 0.184 * hit
            + 0.103 * echo
            - 0.106 * climb
            + 0.314 * fall,
        )
        @ Q(
            Y,
            0.066 * wave
            + 0.116 * gait * sin(p)
            - 0.179 * collect
            + 0.17 * throw
            + 0.113 * echo
            + 0.241 * climb
            - 0.318 * close,
        )
    )
    key("Basket", swivel)
    key(
        "Head",
        Q(
            X,
            0.061 * wave
            + 0.063 * count
            - 0.121 * leap
            + 0.136 * throw
            - 0.118 * hit
            - 0.161 * climb
            + 0.142 * fall,
        )
        @ Q(
            Y,
            0.079 * cos(p)
            + 0.094 * gait
            - 0.113 * collect
            + 0.115 * echo
            - 0.131 * bow,
        ),
    )
    key(
        "Plumb",
        Q(
            X,
            0.211 * wave
            + 0.437 * gait * sin(2 * p)
            + 0.393 * collect
            - 0.617 * throw
            + 0.46 * recoil
            - 0.446 * hit
            - 0.547 * climb
            + 0.222 * fall,
        )
        @ Q(
            Y,
            0.139 * cos(p) + 0.174 * count + 0.517 * leap - 0.443 * echo - 0.227 * bow,
        ),
    )
    low = 100
    for s, (a, k, b) in legs.items():
        swing = s * wave * gait
        hip = Q(
            X,
            0.097 * sin(p + s)
            + 0.628 * swing
            + 0.147 * count
            - 0.313 * s * collect
            - 0.581 * s * leap
            + 0.37 * s * throw
            - 0.327 * hit
            - 0.519 * s * climb
            + 0.467 * fall,
        ) @ Q(
            Y,
            -s
            * (
                0.147 * wave
                + 0.117 * gait
                + 0.261 * leap
                - 0.184 * throw
                + 0.24 * echo
                + 0.418 * close
            ),
        )
        shin = Q(
            X,
            0.117 * cos(p + s)
            - 0.566 * swing
            - 0.114 * count
            - 0.163 * collect
            + 0.513 * s * leap
            - 0.371 * s * throw
            + 0.221 * echo
            + 0.336 * s * climb
            - 0.52 * close,
        )
        foot = Q(
            Y,
            0.173 * wave
            + 0.159 * swing
            - 0.311 * leap
            + 0.222 * throw
            - 0.174 * hit
            + 0.312 * climb
            + 0.381 * fall,
        )
        key(f"Thigh.{s}", hip)
        key(f"Shin.{s}", shin)
        key(f"Foot.{s}", foot)
        # The lower contact varies between the forked salvaged sticks.
        # Bake a clearance for the entire lowest bundle, not one ankle.
        thighq = swivel @ hip
        kneep = root + swivel @ (a - root) + thighq @ (k - a)
        shinq = thighq @ shin
        footp = kneep + shinq @ (b - k)
        for n, o, now, q in [
            (f"Shin.{s}", k, kneep, shinq),
            (f"Foot.{s}", b, footp, shinq @ foot),
        ]:
            hgt = (anchors_low[n] - np.array(o)) @ np.array(q.to_matrix())[2] + now.z
            low = min(low, hgt.min())
        arm = Q(
            Y,
            -s
            * (
                0.122 * wave
                + 0.216 * gait
                + 0.093 * count
                - 0.257 * collect
                + 0.39 * leap
                + 0.147 * throw
                + 0.511 * hit
                + 0.29 * climb
                - 0.437 * fall
            ),
        ) @ Q(
            X,
            0.224 * swing
            - 0.162 * collect
            - 0.612 * throw
            + 0.311 * echo
            - 0.297 * bow,
        )
        fore = Q(
            Z,
            0.192 * wave
            + 0.153 * swing
            + 0.136 * s * collect
            - 0.512 * s * throw
            + 0.44 * s * echo
            + 0.292 * climb
            - 0.187 * close,
        )
        key(f"Arm.{s}", arm)
        key(f"Forearm.{s}", fore)
        key(
            f"Hand.{s}",
            Q(
                X,
                0.174 * wave
                + 0.339 * swing
                - 0.411 * count
                - 0.331 * leap
                - 0.463 * throw
                + 0.381 * echo
                + 0.434 * bow
                - 0.641 * fall,
            ),
        )
    lift = (
        0.066
        + 0.021 * wave
        + 0.181 * gait * sin(p) ** 2
        + 0.033 * count
        + 0.281 * leap
        + 0.037 * recoil
        + 0.059 * hit
        + 0.216 * climb
        - 0.027 * fall
    )
    drift.z = lift - low
    key("Root", Q(), drift)
    key(
        "Seed",
        Q(
            Z,
            0.317 * wave
            + 0.407 * gait
            - 0.691 * collect
            + 1.427 * throw
            - 0.634 * hit
            - 0.719 * climb
            + 0.321 * close,
        ),
        V(
            (
                0.061 * wave
                + 0.069 * gait
                - 0.279 * collect
                - 0.061 * leap
                - 0.853 * throw
                + 0.047 * hit
                - 0.223 * climb
                - 0.279 * fall,
                0.041 * wave
                + 0.114 * gait
                + 0.051 * count
                - 0.281 * collect
                + 0.139 * leap
                - 1.017 * throw
                + 0.11 * hit
                - 0.393 * climb,
                0.041 * sin(2 * p)
                + 0.119 * gait
                - 0.041 * count
                + 0.281 * collect
                + 0.162 * leap
                - 0.136 * throw
                + 0.147 * hit
                + 0.361 * bow
                - 0.216 * close,
            )
        ),
    )


bake(rig, tuple(counts.values()), pose)
