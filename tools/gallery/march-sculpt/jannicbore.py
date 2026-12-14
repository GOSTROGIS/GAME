"""Jannic Bore • Well share broker. Blender 4.3 -- model.glb."""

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
    "Jannic Bore", bpy.data.armatures.new("Salt Watch")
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
rng = random.Random(27024)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.089, 2.142))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.177, -0.051, 0.578))
    ankle = V((s * 0.211, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.276, 0, 1.656))
    elbow = V((s * 0.474, -0.091, 1.301))
    wrist = V((-0.552, -0.375, 1.649)) if s < 0 else V((0.458, -0.461, 1.609))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
    p = head + s * 0.119 * X + 0.062 * Y + 0.074 * Z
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
joint("Well", grip, grip + 0.264 * Z, "Hand.-1")
joint("Token", book, book + 0.167 * Z, "Hand.1")
joint("Jaw", head + 0.11 * F - 0.113 * Z, head + 0.348 * F - 0.169 * Z, "Head")
knot = head + 0.293 * F - 0.176 * Z
joint("Beard", knot, knot - 0.224 * Z, "Jaw")
joint(
    "Pouch",
    root + 0.239 * F - 0.195 * X + 0.094 * Z,
    root + 0.239 * F - 0.195 * X - 0.147 * Z,
    "Root",
)
joint(
    "Flask",
    root + 0.177 * F + 0.232 * X + 0.091 * Z,
    root + 0.183 * F + 0.211 * X - 0.123 * Z,
    "Root",
)


mesh.sculpt()
panel = mesh.front = paint(
    "Well damask",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/jannic_bore.png",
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


skin = finish("Hands", (0.071, 0.029, 0.014))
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

frame = finish("Well bronze", (0.462, 0.192, 0.046), 0.724, 0.319)
nail = finish("Rubbed pigskin", (0.129, 0.061, 0.039), 0.119, 0.412)
boot = finish("Claret", (0.201, 0.029, 0.011), 0.076, 0.537)
fawn = finish("Dune tips", (0.428, 0.222, 0.083))
sienna = finish("Caravan", (0.273, 0.118, 0.041))
honey = finish("Muzzle", (0.351, 0.177, 0.077))


# One longitudinal skin, with a double bulge flanking the upper cleft.
def face(t, v):
    u, z, x, r = profile(
        [
            (-0.151, 0.003, 0.001, 0.001),
            (-0.119, 0.018, 0.104, 0.094),
            (-0.023, 0.018, 0.151, 0.147),
            (0.061, 0.014, 0.162, 0.153),
            (0.127, -0.011, 0.151, 0.133),
            (0.191, -0.018, 0.113, 0.099),
            (0.257, -0.031, 0.108, 0.097),
            (0.331, -0.056, 0.122, 0.103),
            (0.384, -0.091, 0.118, 0.103),
            (0.431, -0.123, 0.089, 0.077),
            (0.462, -0.143, 0.051, 0.048),
            (0.472, -0.148, 0.001, 0.001),
        ],
        t,
    )
    a = tau * v
    x *= cos(a)
    z += r * sin(a)
    u += 0.009 * cos(8 * a) * sin(t * 31) * sin(pi * t) ** 2 - 0.027 * exp(
        -((x / 0.013) ** 2 + ((u - 0.466) / 0.067) ** 2)
    )
    return head + V((x, -u, z)), H, uv(309 + 12 * sin(a), 71 + 12 * cos(a) + 12 * t)


grid(69, 67, face, panel)
chin = group("Jaw")
oval(
    head + 0.217 * F - 0.133 * Z,
    0.102 * X,
    0.193 * Y + 0.047 * Z,
    0.062 * Z,
    sienna,
    chin,
    26,
    13,
)
for s in sides:
    e = s * X
    ear = group(f"Lock.{s}")
    q = head + 0.145 * e + 0.061 * Y + 0.079 * Z
    oval(
        q + 0.031 * e,
        0.082 * e + 0.051 * Z,
        0.041 * Y,
        0.039 * Z - 0.011 * e,
        sienna,
        ear,
        19,
        12,
    )
    oval(
        q + 0.038 * e + 0.031 * F,
        0.063 * e + 0.041 * Z,
        0.014 * Y,
        0.023 * Z - 0.009 * e,
        fold,
        ear,
        16,
        9,
    )
    q = head + 0.133 * e + 0.116 * F + 0.028 * Z
    u = (e + 0.791 * F).normalized()
    v = (F - 0.791 * e).normalized()
    oval(q, 0.047 * v, 0.016 * u, 0.034 * Z, fold, H, 18, 13)
    oval(q + 0.009 * u, 0.036 * v, 0.012 * u, 0.018 * Z, tear, H, 23, 11)
    oval(q + 0.021 * u, 0.017 * v, 0.003 * u, 0.015 * Z, eye, H, 19, 9)
    oval(q + 0.0234 * u, 0.014 * v, 0.002 * u, 0.010 * Z, sable, H, 17, 8)
    bead(q + 0.025 * u + 0.008 * Z + 0.004 * v, 0.0027, H, pearl)
    for j in sides:

        def lid(t):
            return (
                q
                + 0.021 * u
                + 0.042 * (2 * t - 1) * v
                + (0.016 * j * sin(t * pi) + 0.007 * cos(t * pi)) * Z
            )

        tube(lid, 0.0046, H, fold, 23)
        tube(
            lambda t: lid(t) + j * 0.011 * Z - 0.014 * u,
            lambda t: 0.013 * sin(t * pi) ** 0.49,
            H,
            sienna,
            17,
        )
        for i in range(15):
            p = lid(0.05 + i * 0.063)
            arc(
                [
                    p,
                    p + 0.008 * u - 0.002 * v,
                    p + 0.018 * u - 0.009 * v + 0.012 * j * Z,
                ],
                lambda t: 0.0014 * (1 - 0.981 * t),
                H,
                sable,
                6,
                4,
            )
    q = head + 0.094 * e + 0.421 * F - 0.081 * Z
    oval(q, 0.042 * F - 0.028 * Z, 0.021 * e, 0.014 * Z, sable, H, 18, 9)
    arc(
        [
            q - 0.043 * F + 0.029 * Z,
            q + 0.014 * Z + 0.009 * e,
            q + 0.041 * F - 0.023 * Z,
        ],
        0.006,
        H,
        sienna,
        19,
    )
    arc(
        [
            head + 0.079 * e + 0.197 * F - 0.136 * Z,
            head + 0.103 * e + 0.349 * F - 0.133 * Z,
            head + 0.079 * e + 0.413 * F - 0.176 * Z,
            head + 0.041 * e + 0.434 * F - 0.219 * Z,
        ],
        0.009,
        H,
        fold,
        22,
    )
    oval(
        head + 0.049 * e + 0.401 * F - 0.161 * Z,
        0.051 * X,
        0.064 * F - 0.029 * Z,
        0.057 * Z,
        honey,
        H,
        21,
        11,
    )
    for j in range(25):
        q = (
            head
            + rand(0.069, 0.093) * e
            + rand(0.381, 0.437) * F
            - rand(0.133, 0.184) * Z
        )
        tube(
            lambda t: q + 0.057 * t * e + 0.049 * t * F - 0.042 * t * t * Z,
            lambda t: 0.0012 * (1 - 0.95 * t),
            H,
            floss,
            5,
            4,
        )
    for i in range(41):
        q = head + rand(0.001, 0.081) * e + rand(-0.093, 0.074) * F + 0.114 * Z
        q += 0.011 * Z
        d = rand(-0.036, 0.023) * e + rand(-0.052, 0.042) * Y
        arc(
            [
                q - 0.034 * Z,
                q + d * 0.32 + rand(0.019, 0.057) * Z,
                q + d * 0.66 + rand(0.009, 0.034) * Z + 0.046 * F,
                q + d + 0.071 * F - rand(0.011, 0.041) * Z,
            ],
            lambda t: 0.012 * (1 - 0.976 * t * t),
            H,
            rng.choice([sienna, honey, fawn, straw]),
            11,
            5,
        )
beard = group("Beard")
for i in range(61):
    a = i * 2.4

    def lock(t):
        r = 0.031 + 0.017 * cos(t * tau) - 0.019 * t
        return (
            knot
            + (0.011 * sin(13 * t) + r * cos(a + 5 * t)) * X
            + (0.041 * t + r * sin(a + 5 * t)) * F
            - 0.304 * t * Z
        )

    tube(
        lock,
        lambda t: 0.009 * (1 - t**6),
        beard,
        rng.choice([floss, honey, sienna, fawn]),
        19,
        5,
    )
for i in range(3):
    p = knot + (0.125 + i * 0.047) * (0.146 * F - Z)
    bead(p, 0.029, beard, frame)
    ring(p, 0.031 * X, 0.031 * Y, 0.004, beard, thread, 15)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.249, 0.197, 1.087),
            (0.212, 0.158, 1.279),
            (0.228, 0.172, 1.411),
            (0.249, 0.193, 1.519),
            (0.288, 0.176, 1.608),
            (0.255, 0.146, 1.683),
            (0.143, 0.163, 1.726),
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
        uv(304 + 41 * sin(tau * v), 312 - 101 * u),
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


# Long neck with nape tufts feeding the leading edge of a single hump.
q = V((0, 0.292, 1.721))
oval(
    q,
    0.317 * X,
    0.317 * Y - 0.072 * Z,
    0.499 * Z + 0.011 * Y,
    panel,
    torso,
    47,
    36,
    uv(208, 92),
)
for i in range(402):
    a = i * 2.399
    b = rand(0.067, 1.56)
    d = sin(a) * X + cos(a) * Y
    p = q + 0.304 * sin(b) * d + (0.487 * cos(b) - 0.072 * cos(a) * sin(b)) * Z
    drift = rand(-0.022, 0.019) * X + rand(0.019, 0.059) * Y
    lift = rand(0.003, 0.026)
    curve = [
        p - 0.023 * d,
        p + 0.018 * d + lift * Z,
        p + 0.021 * d + 0.59 * drift + 0.007 * Z,
        p + 0.017 * d + drift - rand(0.019, 0.079) * Z,
    ]
    arc(
        curve,
        lambda t: 0.011 * (1 - t * t),
        torso,
        rng.choice([sienna, straw, honey, floss]),
        7,
        4,
    )


def neck(t, v):
    a = tau * v
    p = V((0, -0.021, 1.526)).lerp(head, t)
    r = 0.183 - 0.057 * t + 0.009 * cos(23 * a + 5 * t)
    return (
        p + r * (X * sin(a) - Y * cos(a)),
        mix("Chest", "Head", ease((t - 0.624) * 3.28)),
        uv(292 + 8 * sin(a), 133 - 27 * t),
    )


grid(29, 47, neck, panel)
for i in range(139):
    u = rand(0.296, 0.897)
    v = rand(-0.23, 0.23)
    p, w, _ = neck(u, v)
    arc(
        [
            p,
            p + 0.047 * F - 0.027 * Z,
            p + 0.041 * F - 0.072 * Z,
            p + 0.069 * F - 0.117 * Z,
        ],
        lambda t: 0.011 * (1 - 0.989 * t),
        w,
        rng.choice([sienna, honey, fawn]),
        9,
        4,
    )


def share(q, r, w, shade):
    post(q - 0.004 * F, q + 0.004 * F, r, w, shade, 16)
    ring(q + 0.004 * F, r * X, r * Z, 0.002, w, thread, 17, 4)
    bead(q + 0.79 * r * Z + 0.004 * F, 0.005, w, sable)


def paneling(t, v):
    a = tau * v
    radius = 0.254 + 0.152 * t + 0.017 * sin(17 * a + 4 * t)
    p = V(
        (
            radius * sin(a),
            -0.021 - (radius - 0.049) * cos(a),
            1.126 - 0.853 * t + 0.016 * cos(a * 11) * t,
        )
    )
    return p, mix("Root", "Hem", ease(t)), uv(309 + 53 * sin(a * 2), 391 + 311 * t)


grid(42, 89, paneling, panel, True)
for s in sides:
    a, k, b = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        b,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.093, 0.114, 0.119, 0.111, 0.086, 0.084, 0.074, 0.069, 0.067],
        lambda t, v: uv(218 + 15 * sin(tau * v), 625 + 156 * t),
    )
    oval(
        b + 0.027 * F - 0.013 * Z, 0.086 * X, 0.129 * Y, 0.087 * Z, sienna, shoe, 19, 11
    )
    for j in sides:
        p = b + 0.048 * j * X + 0.121 * F - 0.056 * Z
        oval(p, 0.057 * X, 0.117 * Y, 0.055 * Z, honey, shoe, 21, 12)
        oval(
            p + 0.087 * F - 0.012 * Z,
            0.047 * X,
            0.038 * Y,
            0.039 * Z,
            nail,
            shoe,
            15,
            9,
        )
    a, k, b = arms[s]
    arm, aw = limb(
        a,
        k,
        b,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.118, 0.132, 0.137, 0.124, 0.142, 0.157, 0.099, 0.067, 0.054],
        lambda t, v: uv(188 + 14 * sin(v * tau), 166 + 173 * t),
    )
    for j in range(4):
        tube(
            lambda t: arm(0.641 + j * 0.022 + 0.016 * cos(t * 11), t),
            0.009,
            aw(0.641 + j * 0.022),
            thread if j % 3 == 0 else frame,
            23,
        )
    for j in range(12):
        tube(
            lambda t: arm(0.724 + 0.276 * t, j / 12 + 0.031 * t),
            lambda t: 0.004 + 0.005 * (1 - t),
            lambda t: aw(0.724 + 0.276 * t),
            boot,
            9,
        )

    def cape(t, v):
        a = s * (0.792 + 2.428 * v)
        r = 0.302 + 0.208 * t + 0.029 * sin(16 * a + 3 * t) + 0.027 * cos(7 * a - 5 * t)
        z = 1.709 - 0.117 * max(0, cos(a)) - 1.396 * t + 0.024 * t * sin(a * 13)
        p = V((r * sin(a), -(r + 0.196 * max(0, -cos(a))) * cos(a) + 0.009, z))
        return (
            p,
            mix("Chest", f"Tail.{s}", ease((t - 0.202) * 1.691)),
            uv(188 + 32 * v, 181 + 569 * t),
        )

    grid(41, 49, cape, panel, s > 0)
    for j in range(2):
        tube(
            lambda t: cape(t, j * 0.043)[0],
            0.005,
            lambda t: cape(t, j * 0.043)[1],
            thread,
            47,
        )
    for j in range(38):
        u = j / 38
        tube(
            lambda t: cape(u + 0.023 * t, 0.022 + 0.013 * sin(tau * t))[0] + 0.004 * F,
            0.0024,
            cape(u, 0.022)[1],
            frame,
            8,
            4,
        )
    for k in range(2):
        a = s * (0.213 + 0.429 * k)
        cord = [jerkin(u, a, 0.018) for u in (0.887, 0.744, 0.601, 0.492, 0.396, 0.281)]
        arc(cord, 0.004, torso, leather, 23, 5)
        for j in range(5):
            u = 0.362 + 0.109 * j
            share(jerkin(u, a, 0.027), 0.023, jw(u), frame)
        for j in range(7):
            u = 0.087 + 0.117 * j
            p, w, _ = paneling(u, a / tau)
            share(p + 0.016 * F, 0.023, w, brass)
            arc(
                [p + 0.034 * Z + 0.016 * F, p + 0.061 * Z + 0.013 * F],
                0.002,
                w,
                wood,
                5,
            )
# Worn leather belt, hanging purse, unstoppered measure.
for j in range(7):
    ring(
        root + 0.023 * F + (0.049 + j * 0.015) * Z,
        0.266 * X,
        0.239 * Y,
        0.013,
        waist,
        leather,
        36,
    )
ring(root + 0.274 * F + 0.101 * Z, 0.063 * X, 0.056 * Z, 0.009, waist, frame, 13)
p = root + 0.237 * F - 0.196 * X - 0.026 * Z
block(p, 0.108 * X, 0.061 * Y, 0.129 * Z, group("Pouch"), leather)
block(p + 0.067 * F + 0.059 * Z, 0.098 * X, 0.008 * Y, 0.063 * Z, group("Pouch"), wood)
bead(p + 0.081 * F, 0.016, group("Pouch"), frame)
p = root + 0.187 * F + 0.239 * X - 0.084 * Z
post(p, p + 0.171 * Z, 0.046, group("Flask"), frame, 16)
for j in range(3):
    ring(
        p + (0.017 + 0.069 * j) * Z, 0.046 * X, 0.046 * Y, 0.006, group("Flask"), thread
    )
# Cap each shoulder beneath the mantle. The sleeve bends independently
# so the cap needs to follow the shoulder joint past the cloak edge.
for s in sides:
    p = arms[s][0]
    w = group(f"Arm.{s}")
    oval(
        p - 0.018 * s * X,
        0.144 * X,
        0.139 * Y,
        0.131 * Z,
        panel,
        w,
        23,
        14,
        uv(181, 207),
    )
    arc(
        [
            p - 0.086 * s * X + 0.076 * Y,
            p - 0.053 * s * X + 0.118 * Z,
            p - 0.082 * s * X + 0.116 * F,
        ],
        0.005,
        w,
        frame,
        23,
    )


w = group("Well")
post(grip - 1.364 * Z, grip + 0.517 * Z, 0.024, w, wood, 17, 0.021)
for j in range(21):
    q = grip + (0.487 - j * 0.089) * Z
    ring(q, 0.024 * X, 0.024 * Y, 0.003, w, frame, 13, 5)
    block(q + 0.024 * F, 0.017 * X, 0.004 * Y, 0.008 * Z, w, brass)
p = grip + 0.511 * Z
post(p - 0.087 * Z, p, 0.043, w, brass, 16, 0.029)


def cup(t, v):
    r, z = profile(
        [
            (0.001, 0),
            (0.037, 0.019),
            (0.084, 0.033),
            (0.107, 0.069),
            (0.122, 0.114),
            (0.126, 0.121),
            (0.113, 0.118),
            (0.104, 0.083),
            (0.079, 0.047),
            (0.034, 0.034),
            (0.001, 0.032),
        ],
        t,
    )
    return p + r * (X * cos(tau * v) + Y * sin(tau * v)) + z * Z, w, (t, v)


grid(24, 43, cup, brass)
for j in range(15):
    a = tau * j / 15
    u = X * cos(a) + Y * sin(a)
    bead(p + 0.105 * u + 0.073 * Z, 0.009, w, frame)
ring(p + 0.121 * Z, 0.12 * X, 0.12 * Y, 0.006, w, thread, 38)
q = book + 0.044 * F + 0.089 * Z
w = group("Token")
share(q, 0.069, w, brass)
for j in range(8):
    a = tau * j / 8
    u = q + 0.046 * (X * cos(a) + Z * sin(a))
    post(u - 0.006 * F, u + 0.006 * F, 0.009, w, dark, 12)
    ring(u + 0.006 * F, 0.01 * X, 0.01 * Z, 0.0016, w, thread, 13, 5)
post(q - 0.006 * F, q + 0.006 * F, 0.011, w, dark, 12)


# Curl each pair of phalanges about a separate knuckle. The thumb
# crosses the palm last, releasing the fist in reverse order.
for s in sides:
    q = arms[s][2]
    w = group(f"Hand.{s}")
    oval(q - 0.063 * Z, 0.059 * X, 0.038 * Y, 0.068 * Z, skin, w, 17, 11)
    oval(q, 0.058 * X, 0.056 * Y, 0.058 * Z, skin, group(f"Forearm.{s}"), 15, 9)
    for i in range(4):
        p = q + 0.036 * s * X + 0.036 * F - (0.035 + 0.024 * i) * Z
        m = p + 0.052 * F
        n = m + 0.044 * F
        sign = group(f"Sign.{s}.{i}")
        tip = group(f"Tip.{s}.{i}")
        arc([p, p + 0.024 * F + 0.014 * s * X, m], 0.0134, sign, skin, 9, 7)
        arc(
            [m, m + 0.021 * F + 0.009 * s * X, n],
            lambda t: 0.0131 - 0.0024 * t,
            tip,
            skin,
            9,
            7,
        )
        bead(m, 0.014, tip, skin)
        bead(n, 0.011, tip, skin)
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
        arc([p, q + 0.052 * s * X - 0.054 * Z, q], 0.014, w, skin)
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
    cuff = group(f"Cuff.{s}")
    axis = (arms[s][1] - q).normalized()
    normal = axis.cross(X).normalized()
    side = axis.cross(normal)
    for j in range(3):
        u = q + (0.021 + j * 0.014) * axis
        ring(u, 0.067 * normal, 0.067 * side, 0.009, cuff, linen if j else boot, 25, 6)
    for i in range(6):
        angle = i * 0.4 - 0.7
        p = q + 0.044 * axis + 0.071 * (cos(angle) * normal + sin(angle) * side)
        bead(p, 0.004, cuff, frame)


painting = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
painting.scale(536, 804)
painting.pack()
mesh.finish("Jannic Bore • Well share broker")


counts = dict(Idle=187, Move=60, Attack=152, Hit=44, Victory=197, Yield=131)


def pose(name, t, p, key, beat):
    def mark(a, b, c, d):
        return beat("Attack", a / 152, b / 152, c / 152, d / 152)

    step = float(name == "Move")
    count = mark(1, 13, 19, 36)
    show = mark(14, 31, 43, 57)
    lift = mark(32, 54, 63, 78)
    strike = mark(63, 83, 88, 122)
    swing = mark(67, 84, 89, 107)
    draw = mark(89, 116, 127, 151)
    hit = beat("Hit", 0, 0.218, 0.259, 0.708)
    shake = beat("Hit", 0.221, 0.511, 0.616, 0.979)
    bargain = beat("Victory", 0.051, 0.212, 0.769, 0.956)
    offer = beat("Victory", 0.083, 0.178, 0.211, 0.369)
    retract = beat("Victory", 0.318, 0.413, 0.516, 0.621)
    bellow = beat("Victory", 0.481, 0.651, 0.767, 0.912)
    kneel = beat("Yield", 0.071, 0.816)
    bargainlow = beat("Yield", 0.291, 0.963)
    w = sin(p)
    offset = V(
        (
            0.034 * w
            + 0.047 * step * cos(p)
            + 0.067 * count
            - 0.061 * lift
            + 0.106 * strike
            - 0.142 * hit
            - 0.056 * bargain,
            -0.023 * w
            + 0.097 * lift
            - 0.407 * strike
            - 0.104 * draw
            + 0.139 * hit
            + 0.121 * kneel,
            -0.024
            - 0.013 * w
            - 0.062 * step
            - 0.036 * step * cos(2 * p)
            - 0.043 * lift
            - 0.099 * strike
            - 0.069 * hit
            - 0.127 * kneel
            - 0.021 * bellow,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        to = b + step * (0.238 * cos(phase) * F + 0.096 * max(0, sin(phase)) ** 2 * Z)
        top, bottom, slide = solve(a, k, b, a + offset, to, F + 0.247 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -0.047 - 0.027 * w - 0.243 * step - 0.137 * strike - 0.147 * kneel))
    body = Q(
        Z,
        0.054 * w
        + 0.132 * step * sin(p)
        - 0.283 * count
        + 0.144 * show
        - 0.476 * lift
        + 0.597 * strike
        - 0.177 * draw
        - 0.276 * hit
        - 0.211 * bargain
        + 0.167 * bellow,
    ) @ Q(
        X,
        0.046
        + 0.031 * w
        + 0.011 * step
        + 0.073 * count
        - 0.291 * lift
        + 0.133 * strike
        - 0.223 * hit
        + 0.147 * shake
        + 0.092 * bargain
        - 0.221 * bellow
        + 0.318 * kneel,
    )
    key("Chest", body)
    key(
        "Head",
        Q(
            Z,
            0.442
            - 0.106 * cos(p)
            + 0.429 * count
            - 0.218 * show
            + 0.257 * lift
            - 0.497 * strike
            + 0.174 * draw
            + 0.399 * hit
            + 0.496 * bargain
            - 0.312 * bellow,
        )
        @ Q(
            X,
            -0.081
            + 0.064 * sin(2 * p)
            + 0.086 * count
            - 0.287 * lift
            - 0.139 * strike
            - 0.223 * hit
            + 0.132 * shake
            - 0.139 * bargain
            - 0.283 * bellow
            + 0.371 * bargainlow,
        )
        @ Q(Y, 0.069 + 0.031 * cos(p) + 0.124 * count - 0.137 * retract + 0.223 * hit),
    )
    key(
        "Jaw",
        Q(
            X,
            0.042
            + 0.032 * sin(3 * p)
            + 0.066 * count
            + 0.187 * lift
            + 0.096 * hit
            + 0.121 * bargain * (0.471 + 0.43 * sin(12 * p))
            + 0.238 * bellow,
        ),
    )
    key(
        "Beard",
        Q(Y, 0.129 * cos(p) + 0.143 * offer - 0.164 * retract + 0.421 * hit)
        @ Q(
            X,
            -0.176
            + 0.063 * w
            + 0.214 * step
            + 0.234 * strike
            - 0.264 * draw
            - 0.163 * bargain
            + 0.263 * bellow,
        ),
    )
    key(
        "Pouch",
        Q(
            Y,
            0.153 * w
            + 0.237 * show
            - 0.191 * lift
            + 0.316 * strike
            - 0.213 * draw
            + 0.263 * hit
            - 0.174 * bargain
            + 0.231 * bellow,
        ),
    )
    key(
        "Flask",
        Q(
            X,
            0.136 * cos(2 * p)
            + 0.231 * step
            + 0.373 * lift
            - 0.461 * strike
            + 0.294 * draw
            - 0.224 * hit
            + 0.238 * offer
            - 0.161 * retract,
        ),
    )
    for s, (a, k, b) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, s * 0.063 * sin(2 * p + s))
            @ Q(
                X,
                0.047 * cos(p + s)
                + 0.172 * count
                - 0.136 * strike
                - 0.166 * hit
                + 0.561 * bellow,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.021
                    + 0.014 * sin(p + s)
                    + 0.091 * step
                    + 0.153 * strike
                    + 0.116 * kneel
                ),
            )
            @ Q(X, 0.057 * cos(p + s) + 0.194 * step + 0.193 * strike + 0.196 * kneel),
        )
        start = chest + body @ (a - chest)
        if s > 0:
            move = V(
                (
                    0.031 * w
                    - 0.077 * count
                    - 0.214 * show
                    + 0.188 * lift
                    + 0.133 * strike
                    + 0.117 * draw
                    - 0.163 * hit
                    - 0.187 * bargain
                    + 0.311 * offer
                    + 0.204 * bellow
                    - 0.153 * kneel,
                    -0.073
                    + 0.083 * step * cos(p)
                    - 0.089 * count
                    - 0.224 * show
                    - 0.191 * lift
                    + 0.218 * strike
                    - 0.137 * draw
                    - 0.168 * hit
                    - 0.157 * bargain
                    - 0.067 * retract
                    - 0.091 * kneel,
                    0.077
                    + 0.043 * w
                    + 0.091 * count
                    + 0.221 * show
                    + 0.169 * lift
                    - 0.124 * strike
                    + 0.084 * draw
                    + 0.099 * hit
                    + 0.138 * bargain
                    - 0.083 * retract
                    + 0.244 * bellow
                    - 0.264 * kneel,
                )
            )
            rot = Q(
                Z,
                0.237
                + 0.059 * w
                + 0.183 * count
                - 0.373 * show
                - 0.221 * strike
                + 0.541 * hit
                + 0.284 * bargain
                - 0.377 * bellow,
            ) @ Q(
                X,
                -0.417
                - 0.137 * w
                - 0.013 * count
                + 0.118 * show
                + 0.349 * strike
                - 0.296 * hit
                - 0.232 * bargain
                + 0.441 * offer
                - 0.392 * retract
                + 0.147 * bellow
                - 0.521 * kneel,
            )
        else:
            move = V(
                (
                    0.047 * w
                    - 0.176 * count
                    + 0.237 * show
                    - 0.231 * lift
                    + 0.374 * strike
                    - 0.057 * draw
                    + 0.093 * hit
                    - 0.083 * bargain
                    + 0.117 * bellow
                    + 0.081 * kneel,
                    -0.068
                    - 0.077 * step * cos(p)
                    - 0.094 * count
                    - 0.164 * show
                    + 0.188 * lift
                    - 0.541 * strike
                    - 0.087 * draw
                    - 0.116 * hit
                    - 0.119 * bargain
                    - 0.079 * bellow
                    - 0.094 * kneel,
                    0.046
                    + 0.041 * w
                    + 0.081 * count
                    + 0.124 * show
                    + 0.291 * lift
                    - 0.133 * strike
                    + 0.119 * draw
                    + 0.129 * hit
                    + 0.079 * bargain
                    + 0.181 * bellow
                    + 0.143 * kneel,
                )
            )
            rot = Q(
                Z,
                0.067 * w
                - 0.121 * count
                - 0.319 * lift
                + 0.171 * strike
                - 0.209 * draw
                - 0.141 * hit
                + 0.142 * bargain,
            ) @ Q(
                X,
                -0.096
                + 0.049 * w
                - 0.041 * count
                - 0.201 * show
                + 0.287 * lift
                - 1.408 * swing
                - 0.371 * draw
                - 0.421 * hit
                + 0.081 * bargain
                - 0.233 * bellow
                - 0.196 * kneel,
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
                + 0.119 * count
                + 0.107 * lift
                + 0.136 * strike
                + 0.091 * hit
                - 0.112 * bargain
                + 0.127 * offer
                + 0.051 * bellow
            )
            key(f"Sign.{s}.{i}", Q(Z, -s * grip))
            key(f"Tip.{s}.{i}", Q(Z, -s * 1.814 * grip))
        key(
            f"Thumb.{s}",
            Q(Y, -s * (0.089 + 0.111 * strike - 0.093 * bargain + 0.157 * retract)),
        )
    key("Well", Q())
    key("Token", Q())


bake(rig, tuple(counts.values()), pose)
