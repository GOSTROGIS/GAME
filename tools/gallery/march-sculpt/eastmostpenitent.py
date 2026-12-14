"""Eastmost Penitent • Landscape Penance. Blender 4.3 -- eastmost_penitent/model.glb."""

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
rng = random.Random(638153)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Eastmost Penitent", bpy.data.armatures.new("Salt Waste Frontier")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.119, 0.417))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.193 * Z
chest = V((0, 0.154, 0.831))
head = V((0, -0.263, 1.093))
collar = V((0, -0.802, 1.078))
joint("Back", root, chest, "Root")
joint("Chest", chest, head, "Back")
joint("Head", head, collar, "Chest")
joint("Point", collar, collar + 0.74 * F, "Head")
joint("Last", collar + 0.74 * F, collar + 1.387 * F, "Point")
legs = {}
for s in sides:
    a = V((0.163 * s, 0.091, 0.374))
    k = V((0.311 * s, -0.317 + 0.094 * s, 0.126))
    b = V((0.341 * s, 0.288 + 0.119 * s, 0.113))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + 0.263 * Y - 0.077 * Z, f"Shin.{s}")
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


h.front = salt = patina("Salt scale", (0.331, 0.296, 0.237), 0.731, 0.156, 0.241)
flake = patina("Pale ague", (0.493, 0.453, 0.382), 0.634, 0.084, 0.323)
sand = patina("Grey sand", (0.174, 0.154, 0.137), 0.741, 0.179, 0.223)
gold = patina("Rim alloy", (0.274, 0.146, 0.057), 0.371, 0.677, 0.153)
violet = patina("Violet seam", (0.161, 0.029, 0.182), 0.327, 0.416, 0, 0.179)
dry = patina("Parched tendon", (0.117, 0.081, 0.055), 0.693, 0.116, 0.071)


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


def flake_at(q, d, n, size, w, m):
    # A curled, chipped scale with a broad base and a jagged free edge.
    b = d.cross(n).normalized()
    tangent = n.cross(b).normalized()

    def plate(t, v):
        u = v * 2 - 1
        span = (0.72 + 0.271 * sin(t * pi) - 0.547 * t**4) * size
        return (
            q
            + tangent * size * (1.79 * t + 0.216 * sin(8 * v) * t**3)
            + span * u * b
            + n * size * (0.117 - 0.179 * u * u + 0.49 * t * t),
            w,
            (t, v),
        )

    grid(3, 4, plate, m)


def mantle(line, width, weight, count, side):
    def point(t, a):
        q = path(line, t)
        v = (path(line, min(1, t + 0.001)) - path(line, max(0, t - 0.001))).normalized()
        b = v.cross(X).normalized()
        n = b * cos(a) + b.cross(v) * sin(a)
        r = profile([(d,) for d in width], t)[0]
        return (
            q
            + (0.971 + 0.047 * sin(9 * a + t * 21) + 0.031 * cos(17 * a + t * 11))
            * r
            * n,
            n,
            v,
            r,
        )

    grid(count * 2, 29, lambda t, u: (point(t, tau * u)[0], weight(t), (t, u)), salt)
    for i in range(count):
        t = i / count
        size = rf(0.019, 0.032)
        n = max(4, int(side * min(1, profile([(r,) for r in width], t)[0] / 0.14)))
        for k in range(n):
            a = tau * (k + rf(-0.39, 0.39)) / n
            p, e, d, r = point(min(0.997, t + rf(0, 0.76 / count)), a)
            m = rng.choice([salt, flake, flake, sand])
            flake_at(
                p - 0.003 * e, -d, e, min(r * 0.31, size * rf(0.81, 1.19)), weight(t), m
            )
            if k % 9 == 3:
                bead(p + 0.008 * e, 0.005, weight(t), gold)


# The shoulders have separate planes and are neither hands nor
# sleeves. Their plates overlap the upper curve of the pilgrim.
def body(t):
    if t < 0.32:
        return mix("Root", "Back", ease(t / 0.317))
    if t < 0.671:
        return mix("Back", "Chest", ease((t - 0.32) / 0.346))
    return mix("Chest", "Head", ease((t - 0.68) / 0.279))


mantle(
    [
        root,
        root + 0.186 * Z,
        chest,
        V((0, 0.033, 1.049)),
        head,
        V((0, -0.528, 1.077)),
        collar + 0.026 * Y,
    ],
    [0.186, 0.203, 0.216, 0.244, 0.183, 0.156, 0.147],
    body,
    43,
    24,
)
w = group("Chest")
for s in sides:
    p = V((s * 0.186, 0.019, 1.051))
    line = [
        p - 0.139 * Z,
        p + 0.064 * Y,
        p + 0.011 * F + 0.124 * Z,
        p + 0.269 * F + 0.053 * Z,
        p + 0.356 * F + 0.026 * Z,
    ]
    mantle(
        line,
        [0.069, 0.113, 0.108, 0.073, 0.017],
        lambda t: mix("Chest", "Head", ease((t - 0.533) * 2.391)),
        15,
        14,
    )
    for i in range(11):
        b = p + 0.083 * s * X + 0.021 * Y + 0.094 * Z
        e = p + (0.189 + 0.011 * i) * F + 0.019 * Z
        arc([b, b + F * 0.08 - Z * 0.136, e - 0.112 * Z, e], 0.002, w, dry, 13, 4)
w = group("Head")
for i in range(12):
    a = tau * i / 12
    n = cos(a) * X + sin(a) * Z
    b = n.cross(Y)
    q = collar + 0.159 * n
    p = q - 0.021 * F
    oval(p, 0.057 * b, 0.071 * F, 0.021 * n, salt, w, 5, 4)
    post(p + 0.019 * n, p + 0.034 * n, 0.008, w, gold, 6)
    ring(p + 0.016 * n, 0.031 * b, 0.031 * F, 0.003, w, flake, 9, 4)
ring(collar + 0.039 * F, 0.152 * X, 0.152 * Z, 0.028, w, violet, 33, 7)
for t in [0.003, 0.061]:
    ring(collar + t * F, 0.151 * X, 0.151 * Z, 0.009, w, gold, 33, 6)


# Increasingly thin strata taper without a flat cut at the far end.
def marking(t):
    return mix("Point", "Last", ease((t - 0.317) * 4.113))


mantle(
    [
        collar + 0.061 * F,
        collar + 0.341 * F,
        collar + 0.712 * F,
        collar + 1.041 * F,
        collar + 1.36 * F,
        collar + 1.787 * F,
        collar + 2.157 * F,
    ],
    [0.171, 0.137, 0.099, 0.063, 0.046, 0.019, 0.001],
    marking,
    53,
    17,
)
for i in range(5):
    z = [0.197, 0.441, 0.759, 1.007, 1.327][i]
    r = [0.164, 0.133, 0.107, 0.073, 0.051][i]
    w = marking(z / 2.16)
    for j in [0, 0.023]:
        ring(
            collar + (z + j) * F, r * X, r * Z, 0.007, w, sand if not j else dry, 23, 5
        )
    for k in range(9):
        q = collar + z * F + Z * r * cos(k * 0.69) + X * r * sin(k * 0.69)
        post(q, q - 0.067 * Z, 0.006, w, salt, 5, 0.001)
# The knees never leave the original shore. The ash around them
# folds back to reveal the two lower legs at different depths.
for s, (a, k, b) in legs.items():
    w = group(f"Shin.{s}")
    mantle(
        [a, a.lerp(k, 0.41) + 0.016 * Z, k],
        [0.147, 0.148, 0.091],
        lambda t: mix(f"Thigh.{s}", f"Shin.{s}", ease((t - 0.64) * 2.812)),
        12,
        16,
    )
    oval(k, 0.113 * X, 0.137 * Y, 0.126 * Z, sand, w, 15, 12)
    mantle(
        [k, k.lerp(b, 0.593) + 0.006 * Z, b], [0.081, 0.059, 0.046], lambda t: w, 12, 11
    )
    w = group(f"Foot.{s}")
    p = b + 0.283 * Y - 0.086 * Z + 0.077 * s * X
    arc(
        [b, b + 0.061 * Y + 0.039 * Z, p - 0.051 * Y + 0.013 * Z, p],
        lambda t: 0.069 - 0.058 * t,
        w,
        sand,
        16,
        9,
    )
    for i in range(7):
        d = V((0.041 * sin(i * 0.898), 0, 0.039 * cos(i * 0.898)))
        arc(
            [b + d, b + 0.081 * Y + 0.044 * Z + d, p + 0.216 * d],
            lambda t: 0.013 - 0.011 * t,
            w,
            flake,
            9,
            5,
        )
h.finish("Eastmost Penitent • Landscape Penance")
counts = dict(Idle=146, Move=48, Attack=112, Hit=38, Victory=127, Yield=119)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 112, b / 112, c / 112, d / 112)

    creep = float(name == "Move")
    sight = cue(0, 16, 21, 33)
    aim = cue(14, 36, 42, 56)
    mark = cue(39, 58, 61, 84)
    recoil = cue(57, 74, 81, 104)
    hit = beat("Hit", 0, 0.232, 0.267, 0.641)
    echo = beat("Hit", 0.216, 0.538, 0.607, 0.973)
    show = beat("Victory", 0.027, 0.317, 0.564, 0.917)
    burn = beat("Victory", 0.304, 0.673, 0.726, 0.986)
    bow = beat("Yield", 0.061, 0.84)
    settle = beat("Yield", 0.417, 0.987)
    wind = sin(p)
    shift = V(
        (
            0.017 * wind
            + 0.072 * creep * cos(p)
            - 0.046 * sight
            + 0.071 * aim
            - 0.06 * mark
            - 0.107 * hit,
            0.029 * wind
            + 0.116 * creep * sin(p)
            + 0.139 * aim
            - 0.223 * mark
            + 0.091 * hit,
            0.014 * wind
            + 0.044 * creep * cos(2 * p)
            + 0.036 * sight
            + 0.079 * aim
            - 0.059 * mark
            - 0.056 * hit
            + 0.103 * show
            - 0.097 * bow,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, b) in legs.items():
        # Shift the pilgrim over fixed knees and keep both feet planted.
        rot = (k - a).rotation_difference(k - a - shift)
        slide = k - a - shift - rot @ (k - a)
        key(f"Thigh.{s}", rot, slide)
        key(f"Shin.{s}", rot.inverted())
        key(f"Foot.{s}", Q())
    key(
        "Back",
        Q(
            Z,
            0.031 * wind
            + 0.133 * creep * cos(p)
            - 0.217 * sight
            + 0.179 * aim
            - 0.11 * mark
            + 0.187 * hit
            + 0.237 * show
            - 0.219 * bow,
        )
        @ Q(
            X,
            0.026 * wind
            + 0.081 * creep
            - 0.226 * aim
            + 0.131 * mark
            - 0.226 * hit
            + 0.113 * echo
            - 0.237 * show
            + 0.167 * bow,
        ),
    )
    key(
        "Chest",
        Q(
            Y,
            0.039 * wind
            + 0.109 * creep * sin(p)
            - 0.211 * sight
            + 0.187 * aim
            + 0.129 * mark
            - 0.343 * hit
            + 0.161 * echo
            - 0.218 * show
            + 0.244 * settle,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            -0.041 * wind
            - 0.073 * creep * cos(p)
            + 0.097 * sight
            - 0.147 * aim
            + 0.133 * mark
            + 0.153 * recoil
            - 0.218 * hit
            + 0.24 * show
            - 0.318 * burn,
        )
        @ Q(
            X,
            0.029 * cos(p)
            - 0.063 * creep
            - 0.106 * aim
            + 0.027 * mark
            + 0.141 * recoil
            - 0.071 * hit
            - 0.091 * show
            + 0.033 * bow,
        ),
    )
    key(
        "Point",
        Q(
            Z,
            0.033 * sin(2 * p)
            + 0.094 * creep * cos(p)
            + 0.254 * sight
            - 0.189 * aim
            + 0.071 * mark
            - 0.213 * hit
            + 0.137 * echo
            - 0.334 * burn
            + 0.231 * settle,
        )
        @ Q(
            X,
            0.023 * wind
            + 0.043 * creep
            + 0.14 * aim
            - 0.041 * mark
            - 0.179 * recoil
            + 0.147 * hit
            + 0.139 * show
            + 0.051 * bow,
        ),
    )
    key(
        "Last",
        Q(
            Z,
            0.022 * sin(3 * p)
            + 0.073 * creep
            - 0.119 * sight
            + 0.212 * aim
            - 0.081 * mark
            - 0.137 * recoil
            + 0.21 * hit
            + 0.337 * burn
            - 0.209 * bow,
        ),
    )


bake(rig, tuple(counts.values()), pose)
