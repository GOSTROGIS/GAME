"""Marrow Mouse • Changing Burrows. Blender 4.3 -- marrow_mouse/model.glb."""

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
rng = random.Random(679427)
rf = rng.uniform
rig = harbor.rig = bpy.data.objects.new(
    "Marrow Mouse", bpy.data.armatures.new("Graven March")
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
head = V((0, -0.437, 0.583))
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.34 * F, "Chest")
joint("Snout", head + 0.216 * F, head + 0.399 * F, "Head")
legs = {}
ears = {}
posts = {}
for s in sides:
    ears[s] = p = head + 0.128 * s * X + 0.071 * Z
    joint(f"Ear.{s}", p, p + 0.117 * s * X + 0.117 * Z, "Head")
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
        (0, 0.552, 0.514),
        (0.067, 0.789, 0.329),
        (0.249, 0.85, 0.153),
        (0.452, 0.661, 0.162),
        (0.533, 0.464, 0.161),
        (0.596, 0.262, 0.173),
        (0.692, 0.112, 0.211),
    ]
]
for j, (a, b) in enumerate(zip(tail, tail[1:])):
    joint(f"Tail.{j}", a, b, f"Tail.{j-1}" if j else "Root")
rootkey = V((0.187, 0.053, 0.611))
joint("Key", rootkey, rootkey + 0.269 * F, "Root")
joint("Bow", rootkey + 0.257 * F - 0.161 * Z, rootkey + 0.257 * F - 0.311 * Z, "Key")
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


harbor.front = coat = patina("Hearth down", (0.089, 0.069, 0.051), 0.859, 0.034, 0.211)
down = patina("Burrow coat", (0.184, 0.157, 0.133), 0.93, 0.016, 0.246)
fur = patina("Rough fibre", (0.041, 0.029, 0.021), 0.849, 0.021, 0.188)
paw = patina("Pale pads", (0.273, 0.133, 0.114), 0.613, 0.046, 0.096)
rim = patina("Eye socket", (0.069, 0.028, 0.018), 0.479, 0.147, 0.087)
eye = patina("Rat eye", (0.013, 0.006, 0.003), 0.143, 0.073)
shine = patina("Corneal reflection", (0.693, 0.627, 0.467), 0.276, 0.316, 0, 0.214)
wood = patina("Bone key", (0.524, 0.384, 0.241), 0.589, 0.338, 0.201)
wool = patina("Paper rose", (0.196, 0.044, 0.023), 0.81, 0.089, 0.107)
flake = patina("Wallpaper", (0.411, 0.281, 0.148), 0.447, 0.176, 0.277)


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
            (-0.814, 0.527, 0.021, 0.018),
            (-0.746, 0.543, 0.093, 0.061),
            (-0.651, 0.617, 0.144, 0.109),
            (-0.531, 0.626, 0.178, 0.168),
            (-0.449, 0.551, 0.189, 0.184),
            (-0.356, 0.471, 0.174, 0.164),
            (-0.239, 0.463, 0.21, 0.206),
            (-0.117, 0.473, 0.212, 0.216),
            (0.071, 0.502, 0.233, 0.201),
            (0.239, 0.519, 0.261, 0.264),
            (0.387, 0.501, 0.249, 0.256),
            (0.507, 0.493, 0.221, 0.214),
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
        length = rf(0.018, 0.051) if t < 0.256 else rf(0.036, 0.093)
        d = (shape(t + 0.011, a + 0.024) - p).normalized() * length
        m = rng.choice(
            [coat, coat, coat, down, down, fur]
            if cos(a) > 0.037
            else [coat, down, down, coat]
        )
        strand(
            p - 0.003 * n, d + n * rf(0.004, 0.019), n, rf(0.004, 0.013), coat_w(t), m
        )
# A narrow mobile snout, small glossy eyes protected by real lids,
# rounded ears with a raised rim and separate concha.
w = group("Snout")
p = shape(0, 0) - 0.013 * Z
nose = p
oval(p, 0.041 * X, 0.037 * Y, 0.031 * Z, paw, w, 16, 11)
for s in sides:
    w = group("Snout")
    p = nose
    q = p + 0.031 * s * X + 0.024 * F
    oval(q, 0.007 * X, 0.006 * Y, 0.004 * Z, rim, w, 11, 6)
    for i in range(15):
        p1 = p + 0.088 * s * X + rf(0.062, 0.142) * Y + rf(-0.021, 0.009) * Z
        d = s * rf(0.194, 0.294) * X + rf(0.011, 0.166) * F + rf(-0.131, 0.131) * Z
        arc(
            [p1, p1 + 0.316 * d + 0.036 * Z, p1 + 0.786 * d + 0.023 * Z, p1 + d],
            lambda t: 0.0018 - 0.0014 * t,
            w,
            down,
            13,
            4,
        )
    w = group("Head")
    q = V((0.133 * s, -0.671, 0.659))
    n = V((0.867 * s, -0.493, 0.101))
    b = V((0.493, 0.867 * s, 0))
    oval(q, 0.065 * b, 0.036 * n, 0.052 * Z, rim, w, 19, 12)
    oval(q + 0.027 * n, 0.042 * b, 0.041 * n, 0.04 * Z, eye, w, 19, 12)
    ring(q + 0.027 * n, 0.051 * b, 0.044 * Z, 0.005, w, paw, 19, 5)
    bead(q + 0.061 * n + 0.013 * b + 0.014 * Z, 0.007, w, shine)
    arc(
        [
            q - 0.071 * b,
            q - 0.016 * b + 0.053 * Z + 0.009 * n,
            q + 0.053 * b + 0.031 * Z,
        ],
        0.011,
        w,
        down,
        11,
    )
    oval(q - 0.021 * b - 0.071 * Z, 0.067 * b, 0.034 * n, 0.057 * Z, coat, w, 12, 8)
    for i in range(8):
        h = q - 0.061 * Z + rf(-0.071, -0.016) * b + 0.021 * n
        bead(h, 0.003, w, rim)
    # The two scraps are independently curled around the outer ear.
    # One carries a faded rose, the other a thorn spray in ochre.
    w = group(f"Ear.{s}")
    c = ears[s] + s * 0.107 * X + 0.126 * Z
    u = V((0.839 * s, 0.487, 0.081)) * 0.151
    z = Z * 0.179

    def bowl(t, v, pad=0):
        a = v * tau
        torn = t**7 * (
            0.051 * cos(17 * a) + 0.031 * sin(27 * a) - 0.287 * max(0, sin(6 * a)) ** 21
        )
        d = t + torn
        return (
            c
            + d * (u * sin(a) + z * cos(a))
            + (0.137 * t * t - 0.061 + 0.014 * t * sin(13 * a) + pad) * F
        )

    grid(22, 53, lambda t, v: (bowl(t, v), w, (v, t)), paw)
    grid(
        18,
        53,
        lambda t, v: (bowl(0.059 + 0.893 * t, v, 0.006), w, (v, t)),
        wool if s > 0 else flake,
    )
    tube(lambda t: bowl(0.991, t, 0.003), 0.007, w, down, 57, 5)

    def on(x, y):
        return bowl(min(0.917, sqrt(x * x + y * y)), np.arctan2(x, y) / tau, 0.013)

    m = flake if s > 0 else fur
    for j in range(3):
        h = -0.541 + j * 0.361
        for k in sides:
            arc(
                [
                    on(0, h),
                    on(0.24 * k, h + 0.13),
                    on(0.27 * k, h + 0.278),
                    on(0.147 * k, h + 0.193),
                ],
                0.006,
                w,
                m,
                9,
                5,
            )
            arc(
                [on(0, h + 0.097), on(0.073 * k, h + 0.191), on(0.031 * k, h + 0.291)],
                0.004,
                w,
                m,
                7,
                5,
            )
    tube(lambda t: on(0, -0.661 + 1.337 * t), 0.004, w, m, 19, 5)
    for i in range(19):
        p = bowl(0.986, i / 19)
        strand(p, 0.023 * Y + 0.097 * (p - c), F, 0.005, w, coat)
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
# Three exposed ribs sweep forward. The larger fourth one grows
# into a trefoil bow with a stepped bit made of worn ivory.
w = group("Root")
for i in range(3):
    q = rootkey + 0.069 * Y * (i + 1)
    arc(
        [
            q - 0.052 * X + 0.076 * Z,
            q + 0.058 * X,
            q + 0.091 * X - 0.096 * Z + 0.051 * F,
            q + 0.061 * X - 0.196 * Z + 0.117 * F,
        ],
        lambda t: 0.021 - 0.008 * t,
        w,
        wood,
        14,
        8,
    )
w = group("Key")
p = rootkey + 0.257 * F - 0.161 * Z
arc(
    [
        rootkey - 0.037 * X + 0.046 * Z,
        rootkey + 0.056 * X + 0.04 * F,
        rootkey + 0.119 * X + 0.126 * F - 0.136 * Z,
        p + 0.143 * X,
    ],
    lambda t: 0.031 - 0.013 * t,
    w,
    wood,
    22,
    11,
)
w = group("Bow")
x = V((0.347, -0.934, 0.017))
d = V((0.934, 0.347, 0))
p += 0.143 * X
p -= 0.036 * Z
for j in range(3):
    u = j * tau / 3
    q = p + 0.038 * (x * sin(u) + Z * cos(u))
    ring(q, 0.029 * x, 0.029 * Z, 0.01, w, wood, 14, 6)
post(p - 0.047 * Z, p - 0.241 * Z + 0.061 * x, 0.013, w, wood, 11)
for j in range(3):
    ring(
        p - (0.067 + j * 0.017) * Z + 0.013 * x,
        0.022 * x,
        0.022 * d,
        0.006,
        w,
        wood,
        12,
        5,
    )
for j in range(4):
    q = p - (0.159 + j * 0.022) * Z + (0.034 + 0.006 * j) * x
    post(q, q + x * (0.041 + 0.023 * (j % 2)), 0.012, w, wood, 7)
harbor.finish("Marrow Mouse • Changing Burrows")
counts = dict(Idle=113, Move=30, Attack=98, Hit=27, Victory=118, Yield=87)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    step = float(name == "Move")
    sniff = cue(0, 16, 21, 39)
    turn = cue(14, 31, 38, 49)
    creep = cue(26, 43, 46, 54)
    jump = cue(43, 55, 57, 82)
    tuck = cue(56, 71, 78, 95)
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
            - 0.066 * turn
            - 0.093 * jump
            - 0.081 * hit,
            -0.016 * wave + 0.039 * creep - 0.569 * jump + 0.137 * hit,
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
        stride = cue(39, 49, 58, 70) if s * j < 0 else cue(49, 55, 70, 83)
        target = (
            b
            + step * (0.163 * F * cos(phase) + 0.109 * Z * max(0, sin(phase)) ** 2)
            + 0.531 * F * stride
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
            0.119 * wave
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
                + 0.189 * step
                + (s < 0) * 0.961 * sniff
                - (s > 0) * 0.391 * turn
                + 0.437 * jump
                - 0.612 * hit
                + 0.384 * listen
                + 0.613 * close,
            ),
        )
    key(
        "Key",
        Q(
            X,
            0.031 * wave
            + 0.071 * step
            + 0.161 * sniff
            - 0.141 * turn
            - 0.09 * jump
            + 0.071 * hit
            + 0.137 * perch
            - 0.204 * fall,
        ),
    )
    key(
        "Bow",
        Q(
            Y,
            0.127 * wave
            + 0.226 * step
            + 0.437 * sniff
            - 1.417 * turn
            - 0.239 * jump
            + 0.261 * tuck
            + 0.481 * hit
            + 0.761 * perch
            - 0.393 * listen
            + 0.817 * fall,
        ),
    )
    for j in range(6):
        key(
            f"Tail.{j}",
            Q(
                Z,
                0.081 * sin(p - j * 0.716)
                + 0.173 * step * sin(p - j * 0.939)
                - 0.126 * sniff
                + 0.231 * turn
                - 0.211 * jump
                + 0.141 * hit
                + 0.213 * listen
                + 0.196 * close,
            )
            @ Q(
                X,
                (1 if j < 2 else -1.21)
                * (
                    0.012 * wave
                    + 0.032 * step
                    + 0.021 * turn
                    + 0.072 * creep
                    + 0.026 * jump
                    + 0.059 * hit
                    - 0.031 * perch
                    + 0.167 * fall
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
