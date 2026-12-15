"""Elsin Cresset • Keeper of the frost hearth. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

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
    "Elsin Cresset", bpy.data.armatures.new("Veil Coast Frontier")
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
rng = random.Random(81631)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.104, 2.167))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.186, 0, 1.05))
    knee = V((s * 0.226, -0.051, 0.578))
    ankle = V((s * 0.251, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.391, 0, 1.656))
    elbow = V((s * 0.591, -0.096, 1.351))
    wrist = V((-0.614, -0.371, 1.711)) if s < 0 else V((0.598, -0.291, 1.228))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.147 * X + 0.043 * Y + 0.117 * Z
    joint(f"Lock.{s}", p, p + 0.104 * s * X + 0.049 * Z, "Head")

for s in sides:
    p = arms[s][2]
    joint(f"Cuff.{s}", p, p + 0.068 * Z, f"Forearm.{s}")
    for j in range(4):
        q = p + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * j) * Z
        m = q + 0.052 * F
        joint(f"Sign.{s}.{j}", q, m, f"Hand.{s}")
        joint(f"Tip.{s}.{j}", m, m + 0.044 * F, f"Sign.{s}.{j}")
    q = p - 0.039 * s * X - 0.025 * Z
    joint(f"Thumb.{s}", q, q - 0.051 * Z + 0.031 * F, f"Hand.{s}")


def post(a, b, r, w, m, k=13, end=None):
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def at(t, v):
        u, p = profile(
            [(0, 0.001), (0, 0.934), (0.052, 1), (0.94, 1), (1, 0.94), (1, 0.001)], t
        )
        return (
            a.lerp(b, u)
            + p
            * (r if end is None else r + (end - r) * u)
            * (x * cos(v * tau) + y * sin(v * tau)),
            w,
            (t, v),
        )

    grid(5, k, at, m)


def block(q, x, y, z, w, m):
    def edge(t, v):
        l, r = profile(
            [(-1, 0.001), (-1, 0.841), (-0.88, 1), (0.88, 1), (1, 0.841), (1, 0.001)], t
        )
        u = cos(v * tau)
        a = sin(v * tau)
        square = lambda b: (1 if b > 0 else -1) * abs(b) ** 0.291
        return q + l * z + r * (x * square(u) + y * square(a)), w, (v, t)

    grid(5, 8, edge, m, x.cross(y).dot(z) < 0)


grip = arms[-1][2] + 0.043 * F - 0.083 * Z
book = arms[1][2] + 0.043 * F - 0.083 * Z
joint("Jaw", head + 0.081 * F - 0.081 * Z, head + 0.267 * F - 0.129 * Z, "Head")
joint("Rake", grip, grip + 0.247 * Z, "Hand.-1")
joint("Lantern", book, book - 0.271 * Z, "Hand.1")
joint(
    "Ring",
    root - 0.176 * X + 0.289 * F,
    root - 0.199 * X + 0.309 * F - 0.241 * Z,
    "Root",
)
for s in sides:
    p = head + 0.112 * s * X + 0.056 * F - 0.071 * Z
    joint(f"Ruff.{s}", p, p + 0.101 * s * X - 0.219 * Z, "Head")
    p = V((s * 0.026, -0.404, 1.621))
    joint(f"Chain.{s}", p, p + 0.157 * s * X + 0.084 * Z, "Chest")


mesh.sculpt()
panel = mesh.front = paint(
    "Sealskin",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/elsin_cresset.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.79
shader.inputs["Specular IOR Level"].default_value = 0.206


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Umber iris", (0.041, 0.022, 0.011), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 573, 1 - y / 860)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


skin = finish("Hands", (0.476, 0.368, 0.271))
blush = finish("Warm ochre", (0.126, 0.051, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.039, 0.028, 0.023))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Gold thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.114, 0.082, 0.061))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")

frame = finish("Whale bronze", (0.376, 0.139, 0.041), 0.774, 0.373)
ice = finish("Brine ice", (0.474, 0.497, 0.566), 0.119, 0.263)
seal = finish("Midnight blue", (0.016, 0.019, 0.046), 0.189, 0.439)
warm = finish("Frost tips", (0.669, 0.571, 0.473))
pale = finish("Guard coat", (0.591, 0.479, 0.364))
shade = finish("Winter undercoat", (0.337, 0.224, 0.161))
nose = finish("Faded nose", (0.218, 0.097, 0.071), 0.098, 0.243)
nail = finish("Claw", (0.041, 0.026, 0.017), 0.184, 0.394)
boot = finish("Boot hide", (0.064, 0.026, 0.011))
coal = finish("Hearth stones", (0.934, 0.204, 0.023), 0.107, 0.247, 2.439)
fire = finish("Hot seams", (0.971, 0.427, 0.081), 0.041, 0.284, 4.019)


# Crown, brow ridge and broad rostrum are sections of one skin.
def bear(t, v):
    u, z, r, h = profile(
        [
            (-0.211, 0.003, 0.001, 0.001),
            (-0.151, 0.002, 0.139, 0.136),
            (-0.079, 0.009, 0.187, 0.187),
            (0.017, 0.021, 0.194, 0.191),
            (0.079, 0.026, 0.183, 0.171),
            (0.131, 0.021, 0.161, 0.153),
            (0.169, 0.007, 0.131, 0.127),
            (0.196, -0.009, 0.101, 0.101),
            (0.249, -0.024, 0.089, 0.085),
            (0.303, -0.034, 0.081, 0.074),
            (0.341, -0.042, 0.059, 0.048),
            (0.352, -0.044, 0.001, 0.001),
        ],
        t,
    )
    a = tau * v
    x = r * cos(a)
    z += h * sin(a)
    u -= 0.031 * exp(
        -(
            (abs(x) - 0.084) ** 2 / 0.0011
            + (z - 0.058) ** 2 / 0.00074
            + (u - 0.156) ** 2 / 0.0043
        )
    )
    u += 0.019 * exp(
        -(
            (abs(x) - 0.086) ** 2 / 0.0026
            + (z - 0.103) ** 2 / 0.00067
            + (u - 0.141) ** 2 / 0.0038
        )
    )
    return head + V((x, -u, z)), H, uv(270 + 73 * x, 79 - 79 * z)


grid(63, 61, bear, pale)
jaw = group("Jaw")
oval(head + 0.199 * F - 0.108 * Z, 0.089 * X, 0.119 * Y, 0.034 * Z, nail, jaw, 31, 13)
oval(head + 0.183 * F - 0.127 * Z, 0.089 * X, 0.127 * Y, 0.044 * Z, pale, jaw, 31, 13)
oval(head + 0.339 * F - 0.024 * Z, 0.071 * X, 0.043 * Y, 0.049 * Z, nail, H, 33, 18)
oval(head + 0.353 * F - 0.009 * Z, 0.066 * X, 0.037 * Y, 0.036 * Z, nose, H, 33, 18)
arc(
    [
        head + 0.376 * F - 0.027 * Z,
        head + 0.364 * F - 0.068 * Z,
        head + 0.319 * F - 0.091 * Z,
    ],
    0.004,
    H,
    nail,
    16,
)
oval(head - 0.184 * Z, 0.236 * X, 0.216 * Y, 0.331 * Z, pale, torso, 29, 19)
for s in sides:
    d = s * X
    ear = group(f"Lock.{s}")
    q = head + 0.183 * d + 0.039 * Y + 0.137 * Z
    oval(q, 0.063 * X, 0.039 * Y, 0.059 * Z, warm, ear, 21, 13)
    oval(q + 0.021 * F, 0.046 * X, 0.027 * Y, 0.043 * Z, shade, ear, 19, 13)
    oval(q + 0.029 * F, 0.034 * X, 0.021 * Y, 0.031 * Z, nail, ear, 17, 11)
    for i in range(18):
        p = q + 0.051 * (cos(i * 0.349) * X + sin(i * 0.349) * Z)
        arc(
            [p, p + 0.019 * F, p + 0.027 * F + 0.017 * Z],
            lambda t: 0.006 * (1 - t * t),
            ear,
            rng.choice([shade, warm, pale]),
            7,
            4,
        )
    q = head + 0.084 * d + 0.168 * F + 0.062 * Z
    oval(q, 0.031 * X, 0.024 * Y, 0.023 * Z, nail, H, 21, 13)
    oval(q + 0.011 * F, 0.023 * X, 0.021 * Y, 0.018 * Z, tear, H, 21, 11)
    oval(q + 0.026 * F, 0.016 * X, 0.009 * Y, 0.016 * Z, amber, H, 21, 11)
    oval(q + 0.034 * F, 0.009 * X, 0.004 * Y, 0.012 * Z, tear, H, 17, 9)
    bead(q + 0.038 * F + 0.005 * Z + 0.004 * X, 0.0039, H, pearl)
    arc(
        [
            q - 0.039 * d + 0.013 * F + 0.006 * Z,
            q + 0.021 * F + 0.018 * Z,
            q + 0.036 * d + 0.033 * Z,
            q + 0.051 * d + 0.026 * Y + 0.019 * Z,
        ],
        0.007,
        H,
        shade,
        21,
    )
    arc(
        [
            q - 0.024 * d + 0.019 * F - 0.007 * Z,
            q + 0.017 * F - 0.017 * Z,
            q + 0.029 * d - 0.004 * Z,
        ],
        0.005,
        H,
        nose,
        17,
    )
    q = head + 0.033 * d + 0.381 * F - 0.021 * Z
    oval(q, 0.017 * X, 0.006 * Y, 0.011 * Z, tear, H, 17, 9)
    arc(
        [q - 0.019 * d - 0.006 * Z, q + 0.011 * Z, q + 0.019 * d + 0.009 * Z],
        0.003,
        H,
        nail,
        16,
    )
    for i in range(11):
        p = (
            head
            + (0.051 + 0.002 * i) * d
            + (0.327 - 0.009 * i) * F
            - (0.067 + 0.011 * cos(3 * i)) * Z
        )
        arc(
            [
                p,
                p + 0.041 * d + 0.029 * F,
                p + rand(0.054, 0.104) * d + 0.054 * F - 0.023 * Z,
            ],
            lambda t: 0.0014 * (1 - t * t),
            H,
            whisker,
            11,
            4,
        )
    p = head + 0.057 * d + 0.281 * F - 0.092 * Z
    post(p, p + 0.013 * Y - 0.031 * Z, 0.011, H, pearl, 11, 0.001)
    for i in range(113):
        a = rand(0.046, 2.946)
        r = rand(0.152, 0.193)
        h = rand(-0.219, 0.051)
        p = head + V((s * r * sin(a), -r * cos(a), h))
        o = d * sin(a) + F * cos(a)
        w = lambda t: mix("Head", f"Ruff.{s}", ease(0.227 + 0.961 * t))
        tip = p + rand(0.024, 0.081) * o - rand(0.087, 0.197) * Z
        arc(
            [
                p - 0.031 * o,
                p + 0.013 * o - 0.031 * Z,
                tip - 0.023 * o + 0.034 * Z,
                tip,
            ],
            lambda t: 0.021 * (1 - t * t),
            w,
            rng.choice([shade, pale, pale, warm]),
            9,
            5,
        )
for i in range(2):
    q = head + 0.073 * X + 0.154 * F + 0.119 * Z
    arc(
        [
            q - 0.039 * X + 0.054 * Y + 0.063 * Z,
            q + 0.026 * i * X,
            q + 0.046 * X + 0.023 * F - 0.051 * Z,
            q + 0.069 * X - 0.077 * Z,
        ],
        lambda t: 0.005 * sin(t * pi),
        H,
        nose,
        26,
    )
    arc(
        [
            q + 0.036 * Z - 0.016 * X,
            q + 0.013 * F,
            q + 0.077 * X + 0.041 * Y + 0.031 * Z,
        ],
        0.004,
        H,
        nose,
        18,
    )
for s in sides:
    for j in range(87):
        t = rand(0.171, 0.562)
        a = rand(0.017, 0.229)
        if s < 0:
            a = 0.5 - a
        q = bear(t, a)[0]
        if q.y < head.y - 0.146 and q.z < head.z + 0.101:
            continue
        h = (q - head).normalized()
        d = (s * 0.419 * X + Y - 0.411 * Z).normalized()
        tip = q + 0.016 * h + d * rand(0.021, 0.056)
        arc(
            [q - 0.009 * h, q + 0.009 * h, tip],
            lambda t: 0.007 * (1 - t * t),
            H,
            rng.choice([warm, pale, skin]),
            7,
            5,
        )
    p = head + s * 0.101 * X + 0.163 * F + 0.059 * Z
    arc(
        [
            p - 0.036 * s * X + 0.019 * F - 0.004 * Z,
            p + 0.009 * F - 0.021 * Z,
            p + 0.027 * s * X - 0.029 * Y - 0.017 * Z,
        ],
        0.0049,
        H,
        shade,
        17,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.319, 0.261, 0.904),
            (0.334, 0.261, 1.087),
            (0.367, 0.279, 1.279),
            (0.389, 0.314, 1.411),
            (0.427, 0.341, 1.519),
            (0.429, 0.321, 1.608),
            (0.377, 0.261, 1.683),
            (0.244, 0.209, 1.726),
        ],
        u,
    )
    fold = 0.007 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
    return V(
        (
            (x + fold) * sin(a),
            -(y + fold) * cos(a) - 0.017 - 0.018 * u,
            z + 0.044 * (1 - u) ** 7 * sin(3 * a),
        )
    )


def jw(t):
    return mix("Hem", "Chest", ease((t - 0.19) / 0.33))


grid(
    36,
    76,
    lambda u, v: (
        jerkin(u, tau * v),
        jw(u),
        uv(296 + 32 * sin(tau * v), 246 - 35 * u),
    ),
    panel,
)


def limb(start, knee, end, upper, lower, radii, patch):
    def point(u, v):
        c = path([start, knee, end], u)
        d = (
            path([start, knee, end], min(1, u + 0.001))
            - path([start, knee, end], max(0, u - 0.001))
        ).normalized()
        a = X.cross(d).normalized()
        h = a * cos(tau * v) + d.cross(a) * sin(tau * v)
        r = mesh.smooth(radii, (len(radii) - 1) * u)
        return c + h * (
            r
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


steel = finish("Scalloped silver", (0.237, 0.199, 0.166), 0.741, 0.319)
for s in sides:
    a, k, b = legs[s]
    shoe = group(f"Foot.{s}")
    shin = group(f"Shin.{s}")
    leg, lw = limb(
        a,
        k,
        b,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.168, 0.169, 0.151, 0.139, 0.132, 0.127, 0.091, 0.087, 0.077],
        lambda t, v: uv(237 + 11 * sin(v * tau), 406 + 191 * t),
    )
    oval(b + 0.073 * F - 0.047 * Z, 0.137 * X, 0.191 * Y, 0.064 * Z, pale, shoe, 21, 13)
    post(b - 0.027 * Z, k, 0.098, shin, boot, 17, 0.148)
    for i in range(5):
        q = b + 0.053 * (i - 2) * X + (0.241 - 0.009 * (i - 2) ** 2) * F - 0.053 * Z
        oval(q, 0.036 * X, 0.067 * Y, 0.047 * Z, warm, shoe, 13, 9)
        arc(
            [q + 0.031 * F, q + 0.071 * F + 0.011 * Z, q + 0.107 * F - 0.041 * Z],
            lambda t: 0.014 * (1 - t * t),
            shoe,
            nail,
            9,
        )
    for i in sides:
        tube(
            lambda t: b.lerp(k, 0.046 + 0.911 * t)
            + (0.111 + 0.049 * t) * (X * sin(t * 16) + Y * cos(t * 16) * i),
            0.016,
            shin,
            linen,
            61,
            5,
        )
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.167, 0.183, 0.172, 0.151, 0.149, 0.132, 0.117, 0.114, 0.087],
        lambda t, v: uv(424 + 14 * sin(tau * v), 247 + 41 * t),
    )
    oval(
        a - 0.027 * s * X,
        0.209 * X,
        0.187 * Y,
        0.189 * Z,
        panel,
        group(f"Arm.{s}"),
        21,
        13,
        uv(187, 178),
    )
    for i in range(3):

        def cuff(t, v):
            u = 0.217 + 0.094 * i + 0.171 * t
            p = arm(u, v)
            q = path([a, k, b], u)
            return (
                p + (p - q).normalized() * (0.069 * t + 0.016 * sin(v * 34)),
                aw(u),
                uv(410 + 26 * v, 207 + 41 * t),
            )

        grid(11, 34, cuff, panel)
        tube(lambda t: cuff(1, t)[0], 0.014, aw(0.388 + 0.094 * i), seal, 37)
    axis = (k - b).normalized()
    u = axis.cross(X).normalized()
    v = axis.cross(u)
    w = group(f"Forearm.{s}")
    post(b + 0.027 * axis, b + 0.159 * axis, 0.114, w, frame, 23, 0.147)
    for j in range(4):
        q = b + (0.031 + 0.041 * j) * axis
        r = 0.117 + 0.011 * j
        ring(q, r * u, r * v, 0.009, w, brass, 27)

    def mantle(t, v):
        a = s * (0.529 + 2.719 * v)
        r = (
            0.344
            + 0.154 * t
            + 0.021 * cos(18 * a - 6 * t)
            + 0.019 * sin(24 * a + 4 * t)
        )
        p = V(
            (
                r * sin(a),
                0.093 * t - 0.847 * r * cos(a),
                1.269 - 0.917 * t + 0.027 * t * sin(17 * a) + 0.041 * t * sin(35 * a),
            )
        )
        return (
            p,
            mix("Root", f"Tail.{s}", ease(t * 1.161)),
            uv(88 + 73 * v, 391 + 296 * t),
        )

    grid(29, 67, mantle, panel, s > 0)
    tube(lambda t: mantle(0.978, t)[0], 0.007, group(f"Tail.{s}"), ice, 93, 5)
    for i in range(31):
        q, w, _ = mantle(1, i / 31)
        post(q, q - rand(0.027, 0.079) * Z, 0.009, w, ice, 6, 0.001)

    def cowl(t, v):
        a = s * (0.569 + 2.611 * v)
        r = 0.204 + 0.364 * t + 0.031 * sin(12 * a + t * 9)
        p = V(
            (
                r * sin(a),
                -0.021 - 0.874 * r * cos(a),
                1.981 - 0.633 * t - 0.321 * v * t + 0.051 * sin(8 * a + t * 13),
            )
        )
        return p, torso, uv(133 + 84 * v, 144 + 117 * t)

    grid(29, 53, cowl, panel, s > 0)
    tube(lambda v: cowl(0.983, v)[0], 0.011, torso, seal, 69)
    for j in range(21):
        p = cowl(0.94, j / 21)[0]
        post(p, p - rand(0.047, 0.147) * Z, 0.014, torso, ice, 6, 0.001)
    # Paired whale brooches joined by articulated chains.
    q = V((0.174 * s, -0.411, 1.687))
    oval(q, 0.074 * X, 0.053 * Y, 0.038 * Z, frame, torso, 19, 11)
    bead(q + 0.047 * F - 0.041 * s * X, 0.009, torso, tear)
    arc(
        [q, q + 0.071 * s * X, q + 0.097 * s * X + 0.056 * Z],
        lambda t: 0.029 - 0.019 * t,
        torso,
        frame,
        14,
    )
    for d in sides:
        oval(
            q + 0.101 * s * X + 0.058 * Z + 0.014 * d * X,
            0.029 * X + 0.013 * s * d * Z,
            0.009 * Y,
            0.011 * Z,
            frame,
            torso,
        )
    for i in range(6):
        p = q.lerp(V((0, -0.423, 1.649)), i / 6) + 0.011 * F
        ring(
            p,
            0.023 * X,
            0.013 * (Z if i % 2 else Y),
            0.006,
            group(f"Chain.{s}"),
            frame,
            13,
            5,
        )
for j in range(3):
    for i in range(3):

        def rope(t):
            a = t * tau
            n = a * 21 + i * tau / 3
            return root + V(
                (
                    (0.379 + 0.011 * cos(n)) * sin(a),
                    -0.031 - (0.281 + 0.016 * cos(n)) * cos(a),
                    0.056 + 0.053 * j + 0.021 * sin(a) + 0.013 * sin(n),
                )
            )

        tube(rope, 0.016, waist, straw if i == 1 else leather, 136, 5)


def hauberk(t, v):
    x = 0.527 * (v - 0.5)
    z = 1.617 - 1.021 * t
    return (
        V((x, -0.371 + 0.713 * x * x + 0.166 * (1.59 - z if z > 1.199 else 0.041), z)),
        mix("Chest", "Hem", ease((t - 0.394) * 6)),
        uv(237 + 117 * v, 378 + 142 * t),
    )


grid(31, 19, hauberk, panel, True)
for j in range(11):
    for i in range(8):
        x = (i - 3.5) * 0.061 + 0.016 * (-1) ** j
        z = 1.633 - 0.066 * j if j < 6 else 1.009 - 0.066 * (j - 6)
        p = V((x, -0.396 + 0.713 * x * x + 0.166 * (1.59 - z if j < 6 else 0.041), z))
        oval(
            p,
            0.041 * X,
            0.031 * Y,
            0.059 * Z - 0.011 * Y,
            steel,
            torso if j < 6 else group("Hem"),
            9,
            7,
        )
w = group("Ring")
for i in range(3):
    p = root + V((-0.111 - 0.056 * i, -0.431, 0.016 - 0.021 * i))
    ring(p, 0.043 * X, 0.056 * Z, 0.009, w, frame, 17)
    q = p - (0.271 - 0.039 * i) * Z
    post(p - 0.052 * Z, q, 0.011, w, brass)
    block(q + 0.023 * X, 0.021 * X, 0.011 * Y, 0.019 * Z, w, frame)


w = group("Rake")
post(grip - 1.397 * Z, grip + 0.471 * Z, 0.043, w, pale, 21, 0.037)
for j in range(3):
    q = grip + (0.289 + 0.106 * j) * Z
    arc(
        [
            q - 0.047 * Z,
            q,
            q - 0.117 * X + 0.056 * Z,
            q - 0.171 * X + 0.034 * Z,
            q - 0.216 * X - 0.046 * Z,
        ],
        lambda t: 0.041 * (1 - t**3),
        w,
        warm,
        23,
        9,
    )
    for k in range(3):
        ring(q + (0.011 * k - 0.049) * Z, 0.046 * X, 0.041 * Y, 0.007, w, frame, 17)
    p = q - 0.144 * X + 0.041 * Z
    post(p, p - 0.049 * Z, 0.009, w, ice, 7, 0.001)
w = group("Lantern")
ring(book - 0.109 * Z, 0.121 * X, 0.117 * Z, 0.016, w, nail, 29)
q = book - 0.537 * Z
post(q - 0.207 * Z, q - 0.181 * Z, 0.207, w, nail, 24)
post(q + 0.194 * Z, q + 0.291 * Z, 0.203, w, nail, 23, 0.054)
post(q + 0.279 * Z, q + 0.329 * Z, 0.031, w, frame)
for i in range(4):
    a = tau * i / 4 + 0.561
    u = X * sin(a) + F * cos(a)
    v = Z.cross(u)
    for j in range(3):
        p = q + 0.113 * u + (0.117 * j - 0.107) * Z
        oval(p, 0.071 * X, 0.074 * Y, 0.059 * Z, coal, w, 13, 9)
        arc(
            [
                p - 0.039 * v + 0.061 * u,
                p + 0.031 * Z + 0.061 * u,
                p + 0.024 * v - 0.016 * Z + 0.077 * u,
            ],
            0.006,
            w,
            fire,
            11,
        )
for i in range(8):
    a = tau * i / 8 + 0.193
    u = X * sin(a) + F * cos(a)
    v = Z.cross(u)
    p = q + 0.193 * u
    post(p - 0.206 * Z, p + 0.206 * Z, 0.016, w, nail)
    for h in sides:
        arc(
            [
                p + 0.109 * Z,
                p + 0.163 * Z + 0.019 * h * v,
                p + 0.186 * Z + 0.071 * h * v - 0.009 * u,
            ],
            0.009,
            w,
            frame,
        )
        bead(p + h * 0.179 * Z + 0.014 * u, 0.014, w, brass)
    post(p - 0.201 * Z, p - rand(0.237, 0.296) * Z, 0.009, w, ice, 7, 0.001)
for i in range(4):
    ring(q + (0.126 * i - 0.184) * Z, 0.201 * X, 0.201 * Y, 0.013, w, nail, 29)


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q - 0.063 * Z, 0.078 * X, 0.063 * Y, 0.091 * Z, skin, w, 17, 11)
    oval(q, 0.087 * X, 0.083 * Y, 0.081 * Z, skin, group(f"Forearm.{s}"), 15, 9)
    for i in range(4):
        p = q + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * i) * Z
        m = p + 0.052 * F
        n = m + 0.044 * F
        sign = group(f"Sign.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        arc([p, p + 0.024 * F + 0.014 * s * X, m], 0.017, sign, skin, 9, 7)
        arc(
            [m, m + 0.021 * F + 0.009 * s * X, n],
            lambda t: 0.0171 - 0.0024 * t,
            tip,
            skin,
            9,
            7,
        )
        bead(m, 0.017, tip, skin)
        bead(n, 0.014, tip, skin)
        oval(
            n - 0.011 * F + 0.011 * s * X,
            0.0016 * X,
            0.008 * F,
            0.007 * Z,
            nail,
            tip,
            9,
            5,
        )
        arc(
            [n, n + 0.011 * s * X + 0.021 * F, n + 0.031 * F - 0.007 * Z],
            lambda t: 0.008 * (1 - t * t),
            tip,
            nail,
            8,
        )
        arc([p, q + 0.052 * s * X - 0.054 * Z, q], 0.019, w, skin)
    thumb = group(f"Thumb.{s}")
    p = q - 0.039 * s * X - 0.025 * Z
    arc(
        [
            p,
            p + 0.039 * F - 0.012 * Z,
            p + 0.082 * F - 0.034 * Z,
            p + 0.091 * F - 0.042 * Z + 0.019 * s * X,
        ],
        lambda t: 0.019 - 0.006 * t,
        thumb,
        skin,
        14,
        8,
    )
    oval(
        p + 0.084 * F - 0.041 * Z + 0.007 * s * X,
        0.013 * X,
        0.004 * Y,
        0.012 * Z,
        nail,
        thumb,
        15,
        9,
    )
    cuff = group(f"Cuff.{s}")
    axis = (arms[s][1] - q).normalized()
    normal = axis.cross(X).normalized()
    side = axis.cross(normal)
    for j in range(3):
        u = q + (0.021 + j * 0.014) * axis
        ring(u, 0.102 * normal, 0.103 * side, 0.009, cuff, brass if j else frame, 25, 6)
    for i in range(6):
        angle = i * 0.4 - 0.7
        p = q + 0.044 * axis + 0.109 * (cos(angle) * normal + sin(angle) * side)
        bead(p, 0.004, cuff, frame)


painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
painting.scale(456, 684)
painting.pack()
mesh.finish("Elsin Cresset • Keeper of the frost hearth")


counts = dict(Idle=191, Move=65, Attack=137, Hit=46, Victory=246, Yield=142)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 137, b / 137, c / 137, d / 137)

    step = float(name == "Move")
    turn = mark(0, 14, 18, 41)
    hush = mark(13, 32, 36, 57)
    lift = mark(29, 52, 58, 78)
    drive = mark(52, 76, 80, 101)
    swing = mark(58, 78, 82, 107)
    draw = mark(81, 99, 113, 136)
    hit = beat("Hit", 0, 0.187, 0.223, 0.566)
    shake = beat("Hit", 0.126, 0.389, 0.566, 0.932)
    greet = beat("Victory", 0.093, 0.291, 0.766, 0.927)
    search = beat("Victory", 0.153, 0.361, 0.396, 0.571)
    offer = beat("Victory", 0.354, 0.537, 0.587, 0.737)
    lower = beat("Victory", 0.566, 0.776, 0.856, 0.993)
    bow = beat("Yield", 0.017, 0.719)
    wait = beat("Yield", 0.364, 0.949)
    w = sin(p)
    offset = V(
        (
            0.026 * w
            + 0.047 * step * cos(p)
            + 0.059 * turn
            - 0.097 * lift
            + 0.104 * drive
            - 0.091 * hit
            + 0.079 * offer,
            -0.019 * w
            + 0.083 * lift
            - 0.481 * drive
            - 0.092 * draw
            + 0.104 * hit
            + 0.099 * bow,
            -0.024
            - 0.014 * w
            - 0.071 * step
            - 0.034 * step * cos(2 * p)
            - 0.027 * lift
            - 0.108 * drive
            - 0.089 * hit
            - 0.148 * bow
            - 0.052 * lower,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.207 * cos(phase) * F + 0.091 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.291 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.077 - 0.051 * w - 0.206 * step - 0.107 * drive - 0.121 * bow))
    body = Q(
        Z,
        0.073 * w
        + 0.104 * step * sin(p)
        - 0.344 * turn
        - 0.309 * hush
        - 0.324 * lift
        + 0.617 * drive
        - 0.069 * draw
        - 0.216 * hit
        + 0.249 * greet
        - 0.267 * offer,
    ) @ Q(
        X,
        0.074
        + 0.036 * w
        + 0.084 * step
        + 0.043 * turn
        - 0.089 * lift
        + 0.119 * drive
        - 0.216 * hit
        + 0.213 * shake
        - 0.187 * greet
        + 0.417 * lower
        + 0.293 * bow,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            -0.071
            - 0.203 * cos(p)
            - 0.959 * turn
            + 0.247 * hush
            + 0.311 * lift
            - 0.387 * drive
            + 0.167 * draw
            + 0.289 * hit
            + 0.511 * greet
            + 0.291 * search
            - 0.234 * lower,
        )
        @ Q(
            X,
            +0.057
            + 0.046 * sin(2 * p)
            - 0.161 * turn
            + 0.144 * hush
            - 0.142 * drive
            - 0.271 * hit
            + 0.207 * shake
            + 0.274 * search
            + 0.147 * offer
            + 0.171 * lower
            + 0.177 * wait,
        )
        @ Q(Y, 0.084 + 0.033 * cos(p) + 0.161 * turn - 0.091 * offer + 0.246 * hit),
    )
    key(
        "Lantern",
        Q(
            X,
            0.093 * w
            + 0.133 * step * cos(p)
            - 0.413 * turn
            + 0.311 * hush
            - 0.034 * lift
            + 0.261 * drive
            - 0.327 * draw
            + 0.353 * hit
            - 0.379 * greet
            + 0.069 * offer
            + 0.231 * lower
            - 0.127 * bow,
        )
        @ Q(
            Y,
            0.094 * cos(p)
            + 0.153 * turn
            + 0.167 * lift
            - 0.193 * drive
            + 0.217 * hit
            - 0.137 * offer,
        ),
    )
    key(
        "Ring",
        Q(
            Y,
            0.114 * w
            - 0.321 * step * cos(p)
            + 0.193 * hush
            + 0.139 * lift
            - 0.296 * drive
            + 0.153 * shake
            - 0.137 * offer,
        )
        @ Q(X, -0.207 - 0.171 * step - 0.211 * drive - 0.233 * bow),
    )
    key(
        "Jaw",
        Q(
            X,
            0.091
            + 0.079 * cos(2 * p)
            + 0.166 * step
            + 0.114 * turn
            + 0.771 * lift
            + 0.539 * drive
            + 0.381 * hit
            + 0.213 * search
            + 0.481 * offer,
        ),
    )
    for s in sides:
        key(
            f"Ruff.{s}",
            Q(
                Y,
                s
                * (
                    0.096 * sin(2 * p)
                    + 0.171 * turn
                    - 0.211 * lift
                    - 0.191 * drive
                    + 0.217 * draw
                    + 0.232 * shake
                ),
            )
            @ Q(
                X,
                -0.041
                + 0.141 * cos(p + s * 0.293)
                + 0.177 * lift
                - 0.171 * drive
                - 0.193 * bow,
            ),
        )
        key(
            f"Chain.{s}",
            Q(
                X,
                -0.164
                + 0.061 * w
                - 0.171 * turn
                - 0.263 * lift
                + 0.111 * drive
                - 0.367 * bow,
            )
            @ Q(Y, s * (0.071 * cos(p) - 0.171 * step - 0.149 * shake)),
        )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.081 * sin(2 * p + s))
            @ Q(
                X,
                0.067 * cos(p + s)
                + 0.121 * turn
                - 0.121 * drive
                - 0.191 * hit
                + 0.117 * offer,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.035
                    + 0.031 * sin(p + s)
                    + 0.077 * step
                    + 0.186 * drive
                    + 0.091 * bow
                ),
            )
            @ Q(X, 0.073 * cos(p + s) + 0.151 * step + 0.212 * drive + 0.153 * bow),
        )
        start = chest + body @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.029 * w
                    - 0.117 * turn
                    + 0.241 * hush
                    + 0.157 * lift
                    + 0.156 * drive
                    + 0.037 * draw
                    - 0.111 * hit
                    + 0.063 * greet
                    - 0.184 * offer
                    - 0.073 * bow,
                    -0.113
                    + 0.051 * step * cos(p)
                    - 0.049 * turn
                    + 0.043 * hush
                    + 0.121 * drive
                    - 0.088 * draw
                    - 0.132 * hit
                    - 0.104 * greet
                    - 0.257 * offer
                    - 0.131 * bow,
                    0.027
                    + 0.021 * w
                    + 0.047 * turn
                    + 0.132 * hush
                    + 0.041 * lift
                    + 0.106 * drive
                    + 0.037 * draw
                    + 0.066 * hit
                    + 0.391 * greet
                    + 0.124 * offer
                    - 0.037 * lower
                    + 0.141 * bow,
                )
            )
            rot = Q(
                Z,
                0.097
                + 0.081 * w
                - 0.213 * turn
                + 0.331 * hush
                - 0.097 * drive
                + 0.214 * hit
                - 0.109 * offer,
            )
        else:
            move = V(
                (
                    0.031 * w
                    - 0.116 * turn
                    + 0.061 * hush
                    - 0.079 * lift
                    + 0.412 * drive
                    - 0.162 * draw
                    + 0.126 * hit
                    - 0.086 * greet
                    + 0.109 * lower
                    + 0.084 * bow,
                    -0.087
                    - 0.071 * step * cos(p)
                    - 0.092 * turn
                    - 0.118 * hush
                    + 0.033 * lift
                    - 0.621 * drive
                    - 0.147 * draw
                    - 0.141 * hit
                    - 0.112 * greet
                    - 0.186 * lower
                    - 0.237 * bow,
                    0.048
                    + 0.039 * w
                    + 0.053 * turn
                    + 0.284 * hush
                    + 0.647 * lift
                    + 0.301 * drive
                    + 0.331 * draw
                    + 0.127 * hit
                    + 0.154 * greet
                    + 0.111 * lower
                    + 0.247 * bow,
                )
            )
            rot = (
                Q(
                    Z,
                    0.061 * w
                    - 0.224 * turn
                    - 0.349 * lift
                    + 0.164 * drive
                    - 0.194 * draw
                    - 0.247 * hit
                    + 0.136 * greet,
                )
                @ Q(
                    X,
                    -0.123
                    + 0.046 * w
                    - 0.092 * turn
                    - 0.314 * hush
                    - 0.711 * lift
                    - 1.471 * swing
                    - 0.251 * draw
                    - 0.487 * hit
                    - 0.137 * greet
                    - 0.184 * offer
                    - 0.376 * bow,
                )
                @ Q(Y, 0.056 * w + 0.497 * lift + 0.026 * drive + 0.292 * draw)
            )
        target = b + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (b - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, s * 0.641 * X + 0.087 * Y - 0.471 * Z
        )
        key(f"Arm.{s}", body.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rot, target - b)
        key(f"Cuff.{s}", Q())
        for i in range(4):
            grip = (
                0.661
                + 0.021 * cos(p + i)
                + 0.022 * i
                + 0.119 * turn
                + 0.107 * lift
                + 0.136 * drive
                + 0.091 * hit
                - 0.112 * greet
                + 0.127 * search
                + 0.051 * offer
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.814 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.089 + 0.111 * drive - 0.093 * greet + 0.157 * lower)),
        )
    key("Rake", Q())


bake(rig, tuple(counts.values()), pose)
