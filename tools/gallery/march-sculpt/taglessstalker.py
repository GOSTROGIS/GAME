"""Tagless Stalker • Smoke mantle. Blender 4.3 -- model.glb."""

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
    "Tagless Stalker", bpy.data.armatures.new("Smoke mantle")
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
rng = random.Random(774136)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.928))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.101, 0, 1.05))
    knee = V((s * 0.132, -0.019, 0.578))
    ankle = V((s * 0.166, 0.045 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.191, 0, 1.651))
    elbow = V((s * 0.253, 0.013, 1.306))
    wrist = V((-0.321, -0.137, 0.972)) if s < 0 else V((0.351, -0.066, 1.021))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Fold.{s}", chest + 0.132 * s * X, chest + 0.26 * s * X - 0.69 * Z, "Root")
    for j in range(4):
        p = wrist - 0.108 * Z + 0.019 * s * X + (0.037 - 0.024 * j) * F
        joint(f"Finger.{s}.{j}", p, p - 0.121 * Z, f"Hand.{s}")
wake = V((0.113, 0.163, 0.781))
mist = V((0.581, 0.536, 1.384))
tip = V((0.881, 0.746, 2.173))
joint("Wake", wake, mist, "Root")
joint("Billow", mist, tip, "Wake")
joint("Tip", tip, tip + 0.154 * Z, "Billow")
joint("Scarf", V((-0.209, 0.106, 1.604)), V((-0.317, 0.204, 1.027)), "Chest")
joint("Belt", V((-0.133, -0.158, 1.176)), V((-0.144, -0.186, 0.575)), "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Sootcloth",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/ashbound/tagless-stalker-v1.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.720
shader.inputs["Specular IOR Level"].default_value = 0.145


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


H = group("Head")
B = group("Root")
C = group("Chest")
flint = finish("Flint", (0.058, 0.053, 0.049), 0.226, 0.684)
ember = finish("Banked fire", (0.531, 0.098, 0.023), 0.131, 0.309, 0.794)
ember.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.571,
    0.117,
    0.024,
    1,
)
ash = finish("Embers under ash", (0.164, 0.129, 0.099), 0.083, 0.771)
rag = finish("Black linen", (0.042, 0.031, 0.023), rough=0.859)
crack = finish("Crevice", (0.009, 0.007, 0.006), rough=0.839)
smoke = []
for j in range(3):
    m = finish(
        "Plume " + str(j),
        (0.021 + 0.014 * j, 0.018 + 0.011 * j, 0.018 + 0.01 * j),
        rough=0.939,
    )
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (
        0.021 + 0.014 * j,
        0.018 + 0.011 * j,
        0.018 + 0.01 * j,
        1,
    )
    bs.inputs["Alpha"].default_value = [0.394, 0.223, 0.129][j]
    smoke.append(m)


def uv(x, y):
    return (x / 480, 1 - y / 720)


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


# A featureless burnished face tapers to a narrow, flattened chin
def mask(t, v):
    a = tau * v
    x, y, z, d = profile(
        [
            (0.001, -0.059, -0.149, 0.003),
            (0.056, -0.04, -0.122, 0.068),
            (0.087, -0.012, -0.058, 0.103),
            (0.098, 0.004, 0.013, 0.118),
            (0.091, 0.013, 0.072, 0.114),
            (0.066, 0.012, 0.111, 0.086),
            (0.003, 0.011, 0.133, 0.003),
        ],
        t,
    )
    return (
        head + V((x * sin(a), y - d * cos(a) - 0.007 * cos(a) ** 7, z)),
        H,
        uv(142 + 17 * sin(a), 181 - 55 * t),
    )


grid(49, 74, mask, panel)
for s in sides:
    p = head + 0.093 * s * X - 0.018 * Z
    oval(p, 0.012 * X, 0.027 * Y, 0.046 * Z, flint, H)
    for j in range(5):
        v = s * (0.174 + 0.014 * j)
        tube(
            lambda t: mask(0.206 + 0.368 * t, v + 0.009 * cos(19 * t + j))[0],
            lambda t: 0.0023 * sin(t * pi) + 0.0001,
            H,
            crack,
            13,
            4,
        )
oval(head - 0.181 * Z, 0.072 * X, 0.079 * Y, 0.158 * Z, flint, C, 23, 14)


def torso(t, v):
    a = tau * v
    x, y, z = profile(
        [
            (0.161, 0.117, 1.004),
            (0.157, 0.123, 1.138),
            (0.131, 0.117, 1.256),
            (0.156, 0.131, 1.398),
            (0.211, 0.159, 1.532),
            (0.201, 0.116, 1.656),
            (0.072, 0.078, 1.736),
        ],
        t,
    )
    return (
        V((x * sin(a), -y * cos(a), z)),
        mix("Root", "Chest", ease((t - 0.177) / 0.221)),
        uv(141 + 17 * sin(a), 323 - 89 * t),
    )


grid(38, 53, torso, panel)
for s in sides:
    for i in range(6):
        tube(
            lambda t: torso(0.424 + 0.051 * i + 0.077 * t, s * (0.006 + 0.249 * t))[0],
            lambda t: 0.009 * sin(pi * t) + 0.001,
            C,
            flint,
            21,
            7,
        )

    def cap(t, v):
        a = tau * v
        return (
            V(
                (
                    s * (0.143 + 0.092 * t) + (0.109 + 0.018 * t) * sin(a),
                    -(0.138 + 0.007 * t) * cos(a),
                    1.692 - 0.163 * t + 0.022 * sin(7 * a) * t + 0.047 * s * sin(a),
                )
            ),
            mix("Chest", f"Arm.{s}", ease((0.161 + t) / 1.147)),
            uv(174 + 8 * sin(a), 211 + 25 * t),
        )

    grid(21, 44, cap, panel, True)
    for j in [0.366, 0.584, 0.862]:
        tube(lambda t: cap(j, t)[0], 0.008, cap(j, 0)[1], rag, 47, 6)

    def skirt(t, v):
        a = s * (0.063 + 3.064 * v)
        d = 0.016 * sin(39 * v + 4 * t)
        return (
            V(
                (
                    (0.169 + 0.179 * t + d) * sin(a),
                    -(0.145 + 0.157 * t + d) * cos(a),
                    1.149 - t * (0.499 + 0.117 * v + 0.093 * sin(17 * v + s)),
                )
            ),
            mix("Root", f"Fold.{s}", ease(t / 0.51)),
            uv(127 + 11 * sin(9 * v), 375 + 118 * t),
        )

    grid(22, 62, skirt, panel, s > 0)
    for j in range(14):
        a = s * (0.086 + 0.218 * j)
        h = rand(0.517, 0.843)

        def pleat(t, v):
            q = a + s * (v - 0.5) * (0.277 + 0.067 * t) + 0.061 * sin(4 * t + j)
            r = 0.191 + 0.221 * t + 0.017 * sin(7 * v + 5 * t) + 0.037 * (j % 2)
            return (
                V(
                    (
                        r * sin(q),
                        -0.904 * r * cos(q),
                        1.157 - t * (h + 0.06 * sin(4 * v + j)),
                    )
                ),
                mix("Root", f"Fold.{s}", ease(t / 0.381)),
                uv(114 + 18 * v, 384 + 123 * t),
            )

        grid(19, 13, pleat, panel, s > 0)
        tube(lambda t: pleat(t, 0)[0], 0.004, lambda t: pleat(t, 0)[1], rag, 21, 5)
        for k in range(7):
            p = pleat(1, k / 7)[0]
            arc(
                [p, p - 0.017 * Z, p - rand(0.027, 0.087) * Z + 0.006 * X],
                lambda t: 0.0023 * (1.04 - t),
                group(f"Fold.{s}"),
                rag,
                5,
                4,
            )
for j in range(8):

    def neck(t):
        a = t * tau
        return V(
            (
                (0.106 + 0.019 * j) * sin(a),
                -(0.13 + 0.006 * j) * cos(a),
                1.784
                - 0.026 * j
                - (0.019 + 0.018 * j) * max(0, cos(a)) ** 2
                + 0.009 * sin(5 * a + j)
                + 0.018 * j * sin(a),
            )
        )

    tube(
        neck,
        0.023,
        C,
        panel,
        68,
        9,
        lambda t, v: uv(135 + 8 * cos(tau * t + j * 0.49), 215 + 10 * v),
    )
    tube(lambda t: neck(t) + 0.02 * Z, 0.004, C, ash, 65, 5)
for j in range(5):
    tube(
        lambda t: V(
            (
                0.187 * sin(tau * t),
                -0.166 * cos(tau * t),
                1.074 + 0.027 * j + 0.034 * sin(tau * t + j * 1.741),
            )
        ),
        0.018,
        B,
        rag,
        42,
        9,
    )
for name, p in [
    ("Belt", V((-0.133, -0.158, 1.176))),
    ("Scarf", V((-0.209, 0.106, 1.604))),
]:
    grid(
        24,
        14,
        lambda t, v: (
            p
            + 0.148 * (v - 0.5) * X
            + t * (0.181 * Y if name == "Scarf" else 0.189 * F)
            - t * (0.674 + 0.067 * v) * Z
            + 0.021 * cos(v * 13 + t * 3) * Y,
            group(name),
            uv(128 + 11 * v, 382 + 108 * t),
        ),
        panel,
        True,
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


for s in sides:
    a, k, h = legs[s]
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.084, 0.092, 0.087, 0.076, 0.068, 0.067, 0.058, 0.042, 0.046],
        lambda t, v: uv(172 + 7 * sin(tau * v), 428 + 163 * t),
    )
    for j in range(13):
        i = 0.61 + 0.029 * j
        tube(
            lambda t: leg(i + 0.021 * sin(tau * t + j * 1.811), t),
            0.007,
            lw(i),
            rag,
            24,
            5,
        )
    shoe = group(f"Foot.{s}")
    oval(
        h - 0.046 * F - 0.041 * Z, 0.061 * X, 0.116 * Y, 0.0697 * Z, flint, shoe, 21, 14
    )
    oval(
        h + 0.071 * F - 0.059 * Z,
        0.078 * X,
        0.129 * Y,
        0.0514 * Z,
        panel,
        shoe,
        22,
        14,
        uv(191, 639),
    )
    for j in range(5):
        p = h + 0.151 * F + (j - 2) * 0.029 * s * X - 0.081 * Z
        q = p + (0.091 - 0.008 * j) * F
        arc(
            [p, p + 0.034 * F + 0.013 * Z, q],
            lambda t: 0.018 + 0.006 * cos(10 * t),
            shoe,
            flint,
            11,
            7,
        )
        oval(q + 0.008 * Z, 0.013 * X, 0.019 * Y, 0.007 * Z, ash, shoe, 9, 6)
    a, k, h = arms[s]
    arm, sw = limb(
        a,
        k,
        h,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.082, 0.077, 0.068, 0.058, 0.051, 0.052, 0.047, 0.039, 0.033],
        lambda t, v: uv(191 + 36 * t + 6 * sin(tau * v), 238 + 122 * t),
    )
    for i in range(4):
        tube(
            lambda t: arm(t, (0.712 * t + 0.25 * i) % 1),
            0.005,
            lambda t: sw(t),
            rag,
            42,
            6,
        )
    hand = group(f"Hand.{s}")
    oval(h - 0.058 * Z, 0.034 * X, 0.057 * Y, 0.085 * Z, flint, hand, 17, 12)
    arc(
        [
            h,
            h - 0.034 * s * X + 0.056 * F - 0.047 * Z,
            h - 0.062 * s * X + 0.077 * F - 0.126 * Z,
        ],
        lambda t: 0.021 - 0.016 * t,
        hand,
        flint,
        13,
        8,
    )
    for i in range(4):
        p = h - 0.108 * Z + 0.019 * s * X + (0.037 - 0.024 * i) * F
        w = group(f"Finger.{s}.{i}")
        d = [0.117, 0.138, 0.124, 0.103][i]
        arc(
            [
                p,
                p - 0.061 * Z + 0.009 * s * X,
                p - d * Z - 0.014 * s * X,
                p - (d + 0.027) * Z - 0.043 * s * X,
            ],
            lambda t: 0.014 - 0.009 * t * t,
            w,
            flint,
            16,
            8,
        )
        oval(p - d * Z - 0.013 * s * X, 0.01 * X, 0.008 * Y, 0.019 * Z, ash, w, 9, 6)

# Model independent curls through a twisting volume, with a denser core
# fixed to the scarf. Their second joint flings the wake past the hand.
for i in range(126):
    a = rand(0, tau)
    b = rand(0.7, 1.0)
    r = rand(0.026, 0.298)
    d = rand(0.017, 0.051)
    phase = rand(0, tau)

    def curl(t):
        u = t * b
        p = path([wake, mist, tip], u)
        angle = a + 3 * u + 0.411 * sin(17 * t + phase)
        s = r * sin(pi * u) ** 0.614
        return (
            p
            + s * V((cos(angle), sin(angle), -0.219 * sin(13 * t + a)))
            + 0.024 * V((sin(24 * t + phase), cos(18 * t + a), sin(21 * t + phase)))
        )

    def weight(t):
        return mix("Wake", "Billow", ease((t * b - 0.319) / 0.336))

    tube(
        curl,
        lambda t: d
        * (0.014 + sin(t * pi) ** 0.716)
        * (0.976 + 0.177 * cos(21 * t + phase)),
        weight,
        smoke[i % 3],
        26,
        5,
    )
for i in range(44):
    q = V((0.149, 0.113, rand(0.514, 1.692)))
    v = wake + V((rand(0.125, 0.344), rand(0.157, 0.303), rand(0.107, 0.311)))
    arc(
        [q, (q + wake) / 2 + 0.129 * Y, wake, v],
        lambda t: 0.034 * (0.027 + sin(t * pi)),
        lambda t: mix("Root", "Wake", ease((t - 0.379) / 0.316)),
        smoke[i % 3],
        16,
        5,
    )
for i in range(40):
    c = path([wake, mist, tip], i / 40)
    w = mix("Wake", "Billow", ease((i / 40 - 0.319) / 0.336))
    bead(
        c + V((0.102 * sin(i), 0.091 * cos(i), 0.072 * cos(2 * i))),
        rand(0.004, 0.011),
        w,
        ember,
    )
# Flyaway filaments turn out of the dense spine into the air.
for j in range(43):
    a = j * 2.39
    d = V((cos(a), sin(a), 0.314))
    start = rand(0.194, 0.516)
    stop = rand(0.72, 0.981)

    def fly(t):
        q = start + t * (stop - start)
        return (
            path([wake, mist, tip], q)
            + (0.152 + 0.349 * t) * d
            + V((0.114 * sin(t * 8 + a), 0.094 * cos(t * 9 + a), 0.08 * cos(8 * t - a)))
        )

    tube(
        fly,
        lambda t: 0.017 * (1.029 - t),
        lambda t: mix("Wake", "Billow", ease((t - 0.142) / 0.617)),
        smoke[j % 3],
        17,
        4,
    )
mesh.finish("Smoke mantle")
counts = dict(Idle=126, Move=48, Attack=96, Hit=26, Victory=118, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    walk = float(name == "Move")
    gather = cue(2, 21, 26, 39)
    pour = cue(24, 46, 49, 72)
    recoil = cue(51, 63, 69, 87)
    hit = beat("Hit", 0, 0.174, 0.263, 0.649)
    back = beat("Hit", 0.251, 0.521, 0.66, 0.913)
    look = beat("Idle", 0.101, 0.358, 0.614, 0.861)
    cry = beat("Victory", 0.061, 0.384, 0.642, 0.934)
    kneel = beat("Yield", 0.049, 0.804)
    drop = beat("Yield", 0.359, 0.978)
    b = sin(p)
    shift = V(
        (
            0.016 * b
            + 0.044 * walk * sin(p)
            - 0.041 * gather
            - 0.071 * pour
            - 0.072 * hit,
            0.017 * cos(p) + 0.138 * gather - 0.29 * pour + 0.09 * hit - 0.06 * kneel,
            -0.013
            + 0.009 * b
            - 0.045 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.061 * gather
            - 0.083 * pour
            - 0.081 * hit
            - 0.154 * kneel,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.229 * cos(phase) * Y + 0.149 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, delta = solve(a, k, h, a + shift, target, F + 0.211 * s * X)
        key(f"Thigh.{s}", uq, delta)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
        key(
            f"Fold.{s}",
            Q(
                X,
                -0.041
                - 0.094 * walk
                + 0.111 * walk * cos(phase)
                - 0.164 * pour
                + 0.117 * gather
                - 0.214 * kneel,
            )
            @ Q(
                Y,
                -s
                * (
                    0.058
                    + 0.026 * sin(2 * p)
                    + 0.156 * walk
                    + 0.137 * hit
                    + 0.14 * kneel
                ),
            ),
            (0.168 * kneel + 0.063 * pour) * Z,
        )
    turn = Q(
        Z,
        0.043 * b
        + 0.106 * walk * cos(p)
        - 0.331 * gather
        + 0.383 * pour
        - 0.143 * recoil
        - 0.259 * hit
        + 0.151 * look,
    ) @ Q(
        X,
        0.022 * cos(p)
        + 0.067 * walk
        - 0.107 * gather
        + 0.247 * pour
        - 0.164 * hit
        + 0.128 * back
        + 0.334 * kneel
        - 0.151 * cry,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.064
            + 0.131 * b
            + 0.304 * look
            + 0.214 * gather
            - 0.362 * pour
            - 0.184 * back
            + 0.235 * cry,
        )
        @ Q(
            X,
            0.109
            + 0.087 * cos(2 * p)
            + 0.158 * look
            + 0.117 * gather
            + 0.036 * pour
            + 0.168 * hit
            - 0.191 * cry
            + 0.393 * drop,
        ),
    )
    key(
        "Belt",
        Q(
            X,
            -0.081
            + 0.079 * b
            - 0.118 * walk
            - 0.172 * gather
            - 0.234 * pour
            - 0.176 * kneel,
        ),
    )
    key(
        "Scarf",
        Q(
            X,
            0.063 * b
            + 0.189 * walk
            - 0.141 * gather
            + 0.191 * pour
            - 0.136 * recoil
            + 0.229 * hit
            - 0.143 * drop,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + pi * (s > 0)
        if s > 0:
            pos = (
                h
                + V((0.081, 0.114, 0.186)) * hit
                + V((0.026, 0.229 * cos(phase), 0.062)) * walk
                + V((0.17, 0.223, 0.519)) * gather
                + V((-0.291, -0.663, 0.527)) * pour
                + V((-0.091, -0.224, 0.689)) * cry
                + V((0.078, -0.18, 0.111)) * kneel
            )
            rot = Q(
                X,
                -0.117
                + 1.096 * gather
                - 1.618 * pour
                - 1.416 * cry
                + 0.236 * hit
                - 0.494 * kneel,
            )
        else:
            pos = (
                h
                + V((-0.107, 0.129, 0.183)) * hit
                + V((-0.06, 0.216 * cos(phase), 0.061)) * walk
                + V((0.084, -0.219, 0.312)) * gather
                + V((-0.183, 0.266, 0.211)) * pour
                + V((-0.247, -0.155, 0.671)) * cry
                + V((-0.114, -0.211, 0.128)) * kneel
            )
            rot = Q(
                X,
                -0.086
                - 0.824 * gather
                + 0.717 * pour
                - 1.51 * cry
                + 0.203 * hit
                - 0.379 * kneel,
            )
        start = chest + turn @ (a - chest)
        uq, lq, delta = solve(a, k, h, start, pos, X * s * 0.46 + Y * 0.34 - Z * 0.78)
        key(f"Arm.{s}", turn.inverted() @ uq, turn.inverted() @ delta)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
        for i in range(4):
            key(
                f"Finger.{s}.{i}",
                Q(
                    Y,
                    s
                    * (
                        0.17
                        + 0.056 * i
                        + 0.084 * cos(2 * p + i)
                        + 0.634 * gather
                        + 0.316 * hit
                        + 0.277 * kneel
                        - 0.166 * pour
                    ),
                ),
            )
    roll = Q(
        Z, 0.047 * b - 0.243 * gather - 0.506 * pour + 0.212 * recoil + 0.214 * hit
    ) @ Q(
        X,
        0.073 * b
        - 0.144 * walk
        - 0.343 * gather
        + 1.799 * pour
        + 0.374 * recoil
        - 0.214 * hit
        - 0.314 * cry
        + 0.106 * drop,
    )
    key("Wake", roll)
    key(
        "Billow",
        Q(
            Y,
            (
                0.121 * sin(2 * p)
                + 0.196 * walk
                + 0.123 * gather
                - 0.331 * cry
                + 0.136 * hit
                - 0.212 * drop
            )
            * (1 - pour),
        )
        @ Q(X, 0.193 * b * (1 - pour)),
    )
    key("Tip", Q())


bake(rig, tuple(counts.values()), pose)
