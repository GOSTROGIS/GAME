"""Warp Shrew • Spindle Crossing. Blender 4.3 -- warp_shrew/model.glb."""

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
rng = random.Random(672314)
rf = rng.uniform
rig = harbor.rig = bpy.data.objects.new(
    "Warp Shrew", bpy.data.armatures.new("Salt Waste Frontier")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = harbor.bones = rig.data.edit_bones
root = V((0, 0.053, 0.453))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = root + 0.126 * Z
chest = V((0, -0.234, 0.457))
head = V((0, -0.483, 0.529))
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.34 * F, "Chest")
joint("Snout", head + 0.273 * F, head + 0.432 * F, "Head")
legs = {}
ears = {}
posts = {}
for s in sides:
    ears[s] = p = head + 0.127 * s * X + 0.067 * Z
    joint(f"Ear.{s}", p, p + 0.117 * s * X + 0.117 * Z, "Head")
    posts[s] = p = chest + 0.157 * s * X + 0.056 * Z
    joint(f"Spindle.{s}", p, p + 0.791 * Z + 0.171 * s * X, "Chest")
    for j in sides:
        a = V((0.141 * s, 0.363 * j, 0.454))
        k = a + 0.086 * s * X - 0.118 * j * Y - 0.177 * Z
        b = V((0.198 * s, 0.482 * j + 0.079 * s * j, 0.071))
        n = f"Leg.{s}.{j}"
        legs[n] = a, k, b, s, j
        joint(n, a, k, "Root")
        joint(n + ".Calf", k, b, n)
        joint(n + ".Foot", b, b + 0.169 * F - 0.047 * Z, n + ".Calf")
tail = [
    V(p)
    for p in [
        (0, 0.574, 0.509),
        (0.037, 0.79, 0.347),
        (0.056, 0.993, 0.229),
        (0.117, 1.217, 0.27),
        (0.133, 1.437, 0.381),
        (0.117, 1.649, 0.361),
        (0.062, 1.819, 0.194),
    ]
]
for j, (a, b) in enumerate(zip(tail, tail[1:])):
    joint(f"Tail.{j}", a, b, f"Tail.{j-1}" if j else "Root")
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


harbor.front = coat = patina("Salt shrew", (0.396, 0.286, 0.213), 0.859, 0.034, 0.211)
down = patina("Loom down", (0.621, 0.497, 0.378), 0.93, 0.016, 0.246)
fur = patina("Rough fibre", (0.172, 0.121, 0.087), 0.849, 0.021, 0.188)
paw = patina("Pale pads", (0.269, 0.123, 0.086), 0.613, 0.046, 0.096)
rim = patina("Eye socket", (0.069, 0.028, 0.018), 0.479, 0.147, 0.087)
eye = patina("Rat eye", (0.013, 0.006, 0.003), 0.143, 0.073)
shine = patina("Corneal reflection", (0.693, 0.627, 0.467), 0.276, 0.316, 0, 0.214)
wood = patina("Spindle", (0.302, 0.141, 0.064), 0.589, 0.338, 0.201)
wool = patina("Red warp", (0.381, 0.043, 0.023), 0.81, 0.089, 0.107)
flake = patina("Halite", (0.642, 0.546, 0.443), 0.447, 0.176, 0.277)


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


# Cheek, flank, arch of loin and nose are continuous cross-sections.
# Each tuft follows the same tangent and pair of joint weights as
# the hair immediately under it, even at the turning neck.
def shape(t, a):
    y, z, x, h = profile(
        [
            (-0.943, 0.451, 0.019, 0.017),
            (-0.831, 0.469, 0.054, 0.047),
            (-0.739, 0.51, 0.114, 0.09),
            (-0.621, 0.531, 0.156, 0.135),
            (-0.479, 0.504, 0.161, 0.156),
            (-0.356, 0.471, 0.174, 0.164),
            (-0.239, 0.463, 0.21, 0.206),
            (-0.117, 0.473, 0.212, 0.216),
            (0.071, 0.501, 0.203, 0.174),
            (0.239, 0.561, 0.233, 0.185),
            (0.387, 0.554, 0.256, 0.214),
            (0.507, 0.511, 0.209, 0.189),
            (0.619, 0.457, 0.136, 0.138),
            (0.664, 0.421, 0.011, 0.013),
        ],
        t,
    )
    return V((x * sin(a), y, z + h * cos(a)))


def coat_w(t):
    if t < 0.176:
        return mix("Snout", "Head", ease((t - 0.042) * 7.817))
    if t < 0.43:
        return mix("Head", "Chest", ease((t - 0.237) * 5.397))
    return mix("Chest", "Root", ease((t - 0.441) * 5.312))


grid(67, 51, lambda t, v: (shape(t, tau * v), coat_w(t), (v, t)), coat)


def strand(p, d, n, r, w, m):
    b = d.cross(n).normalized()

    def tip(t, v):
        return (
            p
            + t * d
            + r * (2 * v - 1) * (1 - t * 0.984) * b
            + r * n * (0.631 * sin(pi * t) + t * 0.646),
            w,
            (t, v),
        )

    grid(2, 2, tip, m)


for i in range(54):
    for j in range(61):
        t = (i + rf(0.083, 0.911)) / 55
        a = tau * (j + rf(0.023, 0.914)) / 61
        n = X * sin(a) + Z * cos(a)
        p = shape(t, a)
        length = rf(0.018, 0.051) if t < 0.256 else rf(0.041, 0.099)
        d = (shape(t + 0.011, a + 0.024) - p).normalized() * length
        m = rng.choice(
            [coat, coat, coat, down, down, fur]
            if cos(a) > 0.037
            else [coat, down, down, coat]
        )
        strand(
            p - 0.003 * n, d + n * rf(0.004, 0.031), n, rf(0.004, 0.013), coat_w(t), m
        )
# A narrow mobile snout, small glossy eyes protected by real lids,
# rounded ears with a raised rim and separate concha.
w = group("Snout")
p = shape(0, 0) - 0.013 * Z
nose = p
oval(p, 0.034 * X, 0.024 * Y, 0.027 * Z, paw, w, 16, 11)
for s in sides:
    w = group("Snout")
    p = nose
    q = p + 0.021 * s * X + 0.013 * F
    oval(q, 0.007 * X, 0.006 * Y, 0.004 * Z, rim, w, 11, 6)
    for i in range(15):
        p1 = p + 0.039 * s * X + rf(0.064, 0.131) * Y + rf(-0.021, 0.009) * Z
        d = s * rf(0.133, 0.231) * X + rf(0.011, 0.166) * F + rf(-0.131, 0.131) * Z
        arc(
            [p1, p1 + 0.316 * d + 0.036 * Z, p1 + 0.786 * d + 0.023 * Z, p1 + d],
            lambda t: 0.0018 - 0.0014 * t,
            w,
            down,
            13,
            4,
        )
    w = group("Head")
    q = V((0.132 * s, -0.674, 0.57))
    n = V((0.867 * s, -0.493, 0.101))
    b = V((0.493, 0.867 * s, 0))
    oval(q, 0.047 * b, 0.027 * n, 0.039 * Z, rim, w, 19, 12)
    oval(q + 0.019 * n, 0.026 * b, 0.023 * n, 0.024 * Z, eye, w, 19, 12)
    ring(q + 0.021 * n, 0.034 * b, 0.027 * Z, 0.005, w, paw, 19, 5)
    bead(q + 0.038 * n + 0.009 * b + 0.008 * Z, 0.004, w, shine)
    arc(
        [
            q - 0.061 * b,
            q - 0.016 * b + 0.037 * Z + 0.009 * n,
            q + 0.053 * b + 0.031 * Z,
        ],
        0.011,
        w,
        down,
        11,
    )
    oval(q - 0.021 * b - 0.071 * Z, 0.067 * b, 0.031 * n, 0.051 * Z, coat, w, 12, 8)
    for i in range(8):
        h = q - 0.061 * Z + rf(-0.071, -0.016) * b + 0.021 * n
        bead(h, 0.003, w, fur)
    w = group(f"Ear.{s}")
    c = ears[s] + s * 0.053 * X + 0.049 * Z
    u = V((0.818 * s, 0.574, 0.126)) * 0.072
    z = Z * 0.081

    def cup(t, v):
        a = v * tau
        return (
            c + t * (u * sin(a) + z * cos(a)) + (0.053 * t * t - 0.018) * F,
            w,
            (v, t),
        )

    grid(14, 22, cup, paw)
    tube(lambda t: cup(1, t)[0], 0.009, w, coat, 29, 6)
    tube(lambda t: cup(0.641, 0.117 + 0.581 * t)[0], 0.006, w, fur, 15, 5)
    oval(c - 0.029 * Z, 0.021 * X, 0.023 * F, 0.017 * Z, rim, w, 11, 7)
    for i in range(28):
        q = cup(0.937, i / 28)[0]
        strand(q, 0.021 * Y + 0.219 * (q - c), F, 0.005, w, down)
# Curled toes spread under the ball of each foot. Roots continue
# up the calf through the ankle, giving the four stance points depth.
for n, (a, k, b, s, j) in legs.items():
    w = group(n)
    arc(
        [a, a.lerp(k, 0.531) + 0.016 * s * X, k],
        lambda t: (0.114 if j > 0 else 0.081) - 0.049 * t,
        lambda t: mix("Root", n, ease(t / 0.827)),
        coat,
        14,
        11,
    )
    if j > 0:
        oval(
            a.lerp(k, 0.46),
            0.114 * X,
            0.136 * Y,
            0.162 * Z,
            coat,
            mix("Root", n, 0.642),
            16,
            12,
        )
    for i in range(12):
        for l in range(8):
            p = a.lerp(k, i / 11)
            d = V((s * cos((l - 3.5) * 0.446), sin((l - 3.5) * 0.446), 0))
            r = (0.111 if j > 0 else 0.081) - 0.0041 * i
            strand(
                p + r * d,
                0.047 * Y - 0.039 * Z + 0.031 * d,
                d,
                0.012,
                mix("Root", n, ease(i / 9)),
                rng.choice([down, coat, fur]),
            )
    w = group(n + ".Calf")
    oval(k, 0.052 * X, 0.053 * Y, 0.057 * Z, coat, w, 13, 9)
    arc([k, k.lerp(b, 0.439), b], lambda t: 0.046 - 0.024 * t, w, paw, 13, 10)
    for l in range(9):
        d = V((s * cos(l * 0.76), sin(l * 0.76), 0))
        arc(
            [k + 0.041 * d, k.lerp(b, 0.329) + 0.033 * d, k.lerp(b, 0.753) + 0.021 * d],
            lambda t: 0.011 - 0.009 * t,
            w,
            coat,
            8,
            5,
        )
    w = group(n + ".Foot")
    oval(b - 0.024 * Z, 0.043 * X, 0.074 * Y, 0.047 * Z, paw, w, 14, 10)
    for i in range(5):
        v = (i - 2) * 0.37
        d = X * s * sin(v) + F * cos(v)
        q = b + 0.021 * d - 0.031 * Z
        k0 = q + 0.057 * d - 0.009 * Z
        p = b + d * (0.119 - 0.006 * abs(i - 2)) - 0.058 * Z
        arc([q, k0, p], lambda t: 0.014 - 0.006 * t, w, paw, 12, 5)
        bead(k0, 0.014, w, paw)
        arc(
            [p, p + 0.016 * d + 0.012 * Z, p + 0.031 * d - 0.008 * Z],
            lambda t: 0.009 - 0.008 * t,
            w,
            down,
            7,
            4,
        )


def tail_w(t):
    u = t * 6
    i = min(4, int(u))
    return mix(f"Tail.{i}", f"Tail.{i+1}", ease((u - i - 0.51) * 1.841))


arc(tail, lambda t: 0.036 * (1 - t) + 0.003, tail_w, paw, 44, 11)
for j in range(37):
    t = j / 39
    d = (path(tail, t + 0.013) - path(tail, t)).normalized()
    v = d.cross(X).normalized()
    r = 0.039 * (1 - t) + 0.002
    p = path(tail, t)
    ring(p, r * v, r * d.cross(v), r * 0.091, tail_w(t), fur, 11, 4)
    for k in range(4):
        n = v * cos(k * 1.57) + d.cross(v) * sin(k * 1.57)
        arc(
            [p + r * n, p + r * n * 1.216 + 0.021 * d, p + 0.044 * d + r * n],
            0.0012,
            tail_w(t),
            down,
            5,
            4,
        )
# Each upright has different turned shoulders and a translucent
# cluster of salt deposits holding a worn red cord in place.
tips = []
for s, p in posts.items():
    n = f"Spindle.{s}"
    w = group(n)
    tip = p + 0.137 * s * X + (0.83 + 0.076 * s) * Z - 0.026 * Y
    d = (tip - p).normalized()
    x = d.cross(Y).normalized()
    y = d.cross(x)

    def spindle(t, v):
        z, r = profile(
            [
                (0, 0.119),
                (0.157, 0.091),
                (0.279, 0.041),
                (0.379, 0.067),
                (0.414, 0.091),
                (0.473, 0.061),
                (0.629, 0.057),
                (0.724, 0.086),
                (0.766, 0.067),
                (0.807, 0.044),
                (0.913, 0.026),
                (1, 0.002),
            ],
            t,
        )
        return p.lerp(tip, z) + r * (x * cos(v * tau) + y * sin(v * tau)), w, (v, t)

    grid(37, 15, spindle, wood)
    for t in [0.301, 0.359, 0.437, 0.561, 0.663, 0.724, 0.807]:
        tube(lambda v: spindle(t, v)[0], 0.011, w, down, 15, 5)
    for i in range(64):
        t = rf(0.038, 0.271) if i < 37 else rf(0.566, 0.712)
        q = spindle(t, rf(0, 1))[0]
        r = rf(0.011, 0.027)
        oval(q, x * r, y * r, d * r * 1.133, flake, w, 5, 4)
    tube(lambda t: spindle(0.726 + 0.164 * t, 6 * t)[0], 0.007, w, wool, 71, 5)
    tube(lambda t: spindle(0.203 + 0.107 * t, 4 * t)[0], 0.008, w, wool, 54, 5)
    for i in range(9):
        a = spindle(0.231, i / 9)[0]
        b = a + 0.087 * s * X - 0.316 * Z + 0.089 * Y
        arc(
            [a, a + 0.104 * s * X - 0.106 * Z, b, b - 0.091 * Z + 0.021 * s * X],
            lambda t: 0.0041 - 0.003 * t,
            w,
            wool,
            16,
            4,
        )
    tips.append(spindle(0.799, 0)[0])
for i in range(3):

    def yarn(t):
        return (
            tips[0].lerp(tips[1], t)
            - (0.091 + 0.057 * i) * sin(pi * t) * Z
            + 0.019 * F * sin(13 * t + i)
        )

    tube(yarn, 0.004, lambda t: mix("Spindle.-1", "Spindle.1", t), wool, 29, 5)
    for k in range(17):
        t = k / 17
        p = yarn(t)
        arc(
            [p, p + 0.017 * Y - 0.011 * Z, p - 0.029 * Z],
            lambda u: 0.002 - 0.0016 * u,
            mix("Spindle.-1", "Spindle.1", t),
            wool,
            5,
            4,
        )
harbor.finish("Warp Shrew • Spindle Crossing")
counts = dict(Idle=99, Move=26, Attack=87, Hit=24, Victory=109, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 87, b / 87, c / 87, d / 87)

    step = float(name == "Move")
    sniff = cue(0, 13, 16, 28)
    turn = cue(11, 27, 32, 42)
    creep = cue(19, 34, 36, 45)
    jump = cue(34, 46, 49, 71)
    tuck = cue(48, 61, 69, 84)
    hit = beat("Hit", 0, 0.191, 0.234, 0.631)
    echo = beat("Hit", 0.217, 0.559, 0.641, 0.986)
    perch = beat("Victory", 0.041, 0.348, 0.611, 0.931)
    listen = beat("Victory", 0.281, 0.593, 0.709, 0.977)
    fall = beat("Yield", 0.028, 0.828)
    close = beat("Yield", 0.414, 0.971)
    wave = sin(p)
    shift = V(
        (
            0.013 * wave
            + 0.049 * step * cos(p)
            - 0.114 * sniff
            + 0.131 * turn
            - 0.093 * jump
            - 0.081 * hit,
            -0.016 * wave + 0.039 * creep - 0.533 * jump + 0.137 * hit,
            0.009 * wave
            + 0.037 * step * cos(p * 2)
            - 0.061 * creep
            + 0.034 * jump
            + 0.044 * tuck
            - 0.071 * hit
            + 0.099 * perch
            - 0.112 * fall,
        )
    )
    key("Root", Q(), shift)
    for n, (a, k, b, s, j) in legs.items():
        phase = p + (pi if s * j < 0 else 0)
        stride = cue(31, 40, 49, 60) if s * j < 0 else cue(40, 46, 60, 72)
        target = (
            b
            + step * (0.163 * F * cos(phase) + 0.109 * Z * max(0, sin(phase)) ** 2)
            + 0.496 * F * stride
            + 0.162 * Z * sin(pi * stride)
        )
        top, bottom, slide = solve(
            a, k, b, a + shift, target, -j * Y + 0.411 * s * X + 0.243 * Z
        )
        key(n, top, slide)
        key(n + ".Calf", top.inverted() @ bottom)
        key(n + ".Foot", bottom.inverted())
    key(
        "Chest",
        Q(
            Z,
            0.049 * wave
            + 0.119 * step * cos(p)
            + 0.29 * sniff
            - 0.443 * turn
            + 0.173 * jump
            - 0.329 * hit
            + 0.317 * perch
            - 0.219 * listen,
        )
        @ Q(
            X,
            0.061 * wave
            + 0.043 * step
            - 0.174 * sniff
            + 0.148 * creep
            + 0.069 * jump
            - 0.133 * tuck
            - 0.179 * hit
            - 0.373 * perch
            + 0.121 * fall,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.163 * wave
            - 0.044 * step
            - 0.391 * sniff
            + 0.572 * turn
            - 0.241 * jump
            + 0.381 * hit
            - 0.591 * listen,
        )
        @ Q(
            X,
            0.079 * sin(2 * p)
            + 0.121 * step
            - 0.167 * sniff
            + 0.139 * creep
            - 0.149 * jump
            + 0.171 * echo
            - 0.196 * perch
            + 0.127 * close,
        ),
    )
    key(
        "Snout",
        Q(
            X,
            0.094 * sin(4 * p)
            + 0.111 * step
            + 0.264 * sniff
            - 0.163 * jump
            - 0.209 * hit
            + 0.241 * listen
            + 0.126 * fall,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                X,
                0.181 * sin(3 * p + s)
                + 0.319 * step
                + 0.48 * sniff
                - 0.418 * turn
                + 0.437 * jump
                - 0.612 * hit
                + 0.384 * listen
                + 0.613 * close,
            ),
        )
        key(
            f"Spindle.{s}",
            Q(
                Y,
                s
                * (
                    0.039 * wave
                    + 0.077 * step
                    + 0.153 * sniff
                    - 0.149 * creep
                    + 0.287 * jump
                    - 0.181 * hit
                    + 0.251 * listen
                    - 0.18 * close
                ),
            )
            @ Q(
                X,
                0.079 * wave
                + 0.138 * step
                - 0.274 * turn
                + 0.184 * jump
                - 0.223 * echo
                - 0.317 * perch
                + 0.239 * fall,
            ),
        )
    for j in range(6):
        key(
            f"Tail.{j}",
            Q(
                Z,
                0.133 * sin(p - j * 0.747)
                + 0.237 * step * sin(p - j * 0.939)
                - 0.126 * sniff
                + 0.231 * turn
                - 0.211 * jump
                + 0.141 * hit
                + 0.213 * listen
                + 0.196 * close,
            )
            @ Q(
                X,
                0.036 * wave
                + 0.037 * step
                + 0.071 * turn
                + 0.093 * creep
                + 0.037 * jump
                + 0.086 * hit
                + 0.094 * perch
                + 0.149 * fall,
            ),
        )


bake(rig, tuple(counts.values()), pose)
