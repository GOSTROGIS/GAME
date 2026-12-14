"""Master Cubit • Living measure. Blender 4.3 -- model.glb."""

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
    "Master Cubit", bpy.data.armatures.new("Living measure")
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
rng = random.Random(774144)
rand = rng.uniform
root = V((0, 0, 1.616))
chest = V((0, 0, 1.773))
head = V((0, -0.011, 2.793))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.327, 0, 1.612))
    knee = V((s * 0.628, 0.204, 0.851))
    ankle = V((s * 0.694, 0.041 + s * 0.291, 0.142))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.523, 0, 2.475))
    elbow = V((-0.824, -0.107, 2.103)) if s < 0 else V((0.797, -0.154, 2.142))
    wrist = V((-0.973, -0.167, 1.567)) if s < 0 else V((1.129, -0.265, 2.192))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

tap = arms[1][2]
joint("Plumb", tap, tap - 0.831 * Z, "Hand.1")
pivot = V((0, -0.44, 2.594))
wrist = pivot - 1.789 * Z
edge = pivot - 2.234 * Z
joint("Rule", pivot, wrist, "Chest")
joint("Palm", wrist, edge, "Rule")
joint("End", edge, edge - 0.086 * Z, "Palm")
for j in range(5):
    q = wrist + X * (j - 2) * 0.079 - 0.218 * Z
    joint(f"Digit.{j}", q, q - 0.137 * Z, "Palm")
unit = V((0, -2.413, 0.014))
joint("Unit", unit, unit + 0.162 * F, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Scribed ulna",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/charnel-measures/master-cubit-v1.png",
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


def lit(name, col, amount):
    m = finish(name, col, 0.14, 0.381, amount)
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    return m


steel = finish("Old bronze", (0.198, 0.132, 0.066), 0.782, 0.317)
iron = finish("Corroded brass", (0.072, 0.064, 0.046), 0.741, 0.459)
green = finish("Verdigris", (0.081, 0.159, 0.147), 0.62, 0.482)
rivet = finish("Worn rim", (0.387, 0.259, 0.126), 0.726, 0.35)
black = finish("Black iron", (0.012, 0.009, 0.007), 0.482, 0.521)
ember = lit("Cavity", (0.693, 0.236, 0.014), 0.826)
hot = lit("Chime", (0.977, 0.567, 0.074), 1.817)
shader.inputs["Metallic"].default_value = 0.441
vial = finish("Surveyor blue", (0.013, 0.026, 0.079), 0.516, 0.164)
ivory = finish("Bone", (0.542, 0.364, 0.184), 0.183, 0.427)
white = lit("Chalk", (0.762, 0.593, 0.397), 0.614)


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


def block(p, x, y, z, w, m):
    for a, b, d in [(x, y, z), (y, z, x), (z, x, y)]:
        for s in sides:
            grid(
                1,
                1,
                lambda u, v: (
                    p + s * d + (2 * v - 1) * a + (2 * u - 1) * b,
                    w,
                    uv(219 + 8 * v, 221 + 14 * u),
                ),
                m,
                (a.cross(b).dot(d) * s) < 0,
            )


def drum(p, x, y, z, w, m, n=24):
    tube(
        lambda t: p + (2 * t - 1) * z,
        x.length,
        w,
        m,
        3,
        n,
        lambda t, v: uv(197 + 14 * sin(v * tau), 181 + 34 * t),
    )
    for s in sides:
        grid(
            2,
            n,
            lambda t, v: (
                p + s * z + t * (x * cos(v * tau) + y * sin(v * tau)),
                w,
                uv(222 + 9 * sin(tau * v), 192 + 17 * t),
            ),
            m,
            s * x.cross(y).dot(z) > 0,
        )


def radial(a, x=X, y=Y):
    return x * cos(a) + y * sin(a)


def post(a, b, r, w):
    d = b - a
    x = d.orthogonal().normalized() * r
    y = d.cross(x).normalized() * r
    block(a.lerp(b, 0.5), x, y, 0.5 * d, w, panel)
    for j in range(4):
        u = radial(pi / 4 + j * pi / 2, x, y) * 1.449
        arc([a + u, b + u], 0.011, w, iron)
    for i in range(8):
        p = a + d * (i + 0.5) / 8
        block(p + x * 1.041, 0.004 * x, 0.392 * y, 0.005 * d, w, iron)


def tower(p, r, h, w):
    oval(p + 0.48 * h * Z, 0.831 * r * X, 0.831 * r * Y, 0.467 * h * Z, vial, w, 18, 11)
    for t in [0, 0.159, 0.863, 1]:
        ring(p + t * h * Z, r * X, r * Y, 0.014, w, steel)
        drum(p + t * h * Z, 0.912 * r * X, 0.912 * r * Y, 0.017 * Z, w, iron)
    for j in range(8):
        d = r * radial(tau * j / 8)
        arc([p + d, p + d + 0.843 * h * Z, p + 1.291 * h * Z], 0.009, w, steel, 9, 6)
        for t in [0.169, 0.864]:
            bead(p + d + t * h * Z, 0.012, w, rivet)
    tube(
        lambda t: p + h * (1 + 0.699 * t) * Z,
        lambda t: r * 0.48 * (1 - 0.983 * t),
        w,
        rivet,
        11,
        10,
    )


tower(head, 0.132, 0.403, H)
for s in sides:
    p = head + 0.214 * s * X - 0.103 * Z
    tower(p, 0.056, 0.294, H)
    drum(p - 0.064 * Z, 0.058 * X, 0.058 * Y, 0.066 * Z, H, steel)
drum(head - 0.149 * Z, 0.192 * X, 0.192 * Y, 0.153 * Z, H, iron)
for i in range(4):
    ring(head - 0.079 * i * Z, 0.192 * X, 0.192 * Y, 0.019, H, steel)

# Caliper frame. A pair of diagonal braces ties the front scales to the middle of the ladder.
for s in sides:
    p = root + s * 0.286 * X
    block(p, 0.179 * X, 0.196 * Y, 0.109 * Z, B, iron)
    block(p + 0.087 * Z, 0.177 * X, 0.211 * Y, 0.021 * Z, B, steel)
    for d in sides:
        a = p + 0.087 * d * X + 0.091 * Z
        post(a, a + 0.811 * Z, 0.034, C)
        for t in [0.12, 0.53, 0.92]:
            tower(a + 0.821 * t * Z, 0.041, 0.068, C)
    q = p + 0.231 * Y
    post(q, q + 0.846 * Z, 0.051, C)
    post(q, p - 0.153 * Y + 0.781 * Z, 0.032, C)
    tower(q + 0.326 * Z, 0.071, 0.321, C)
    post(Z * 2.47, arms[s][0], 0.069, C)
    arc([arms[s][0], head + 0.18 * s * X], 0.007, C, rivet)
    for j in range(11):
        bead(arms[s][0].lerp(head + 0.18 * s * X, j / 10), 0.011, C, steel)
    post(q, q - 0.418 * s * X, 0.042, C)
    post(arms[s][0], pivot, 0.038, C)
for j in range(7):
    post(
        root + 0.297 * X + 0.233 * Y + 0.119 * j * Z,
        root - 0.297 * X + 0.233 * Y + 0.119 * j * Z,
        0.023,
        C,
    )
drum(pivot, 0.191 * X, 0.191 * Z, 0.111 * Y, C, iron)
ring(pivot + 0.094 * F, 0.193 * X, 0.193 * Z, 0.024, C, steel)
# The index runs from knuckle to elbow. Each long notch divides a hand into fourths.
R = group("Rule")
P = group("Palm")


def column(t):
    return pivot.lerp(wrist, t) + (0.217 * sin(pi * t) + 0.031 * sin(t * tau)) * F


def radius(t):
    return 0.121 + 0.073 * exp(-(((t - 0.064) / 0.091) ** 2)) + 0.027 * cos(4 * t * pi)


tube(
    column,
    radius,
    R,
    panel,
    47,
    22,
    lambda t, v: uv(184 + 15 * sin(tau * v), 193 + 44 * t),
)
for s in sides:
    tube(
        lambda t: column(t) + 0.769 * radius(t) * X * s + 0.522 * radius(t) * F,
        0.014,
        R,
        ivory,
        26,
        8,
    )
for t in [0, 0.216, 0.489, 0.633, 0.941]:
    q = column(t)
    r = radius(t) + 0.019
    ring(q, r * X, r * Y, 0.021, R, steel)
    for j in range(13):
        bead(q + r * radial(j * tau / 13), 0.021, R, rivet)
for j in range(37):
    t = (j + 1) / 39
    q = column(t) + radius(t) * F
    block(q, 0.009 * F, (0.046 if j % 4 == 0 else 0.017) * X, 0.004 * Z, R, iron)
oval(wrist - 0.108 * Z, 0.178 * X, 0.111 * Y, 0.198 * Z, panel, P, 21, 14, uv(181, 578))
for j in range(5):
    q = wrist + X * (j - 2) * 0.079 - 0.218 * Z
    v = group(f"Digit.{j}")
    arc(
        [wrist - 0.083 * Z, q],
        0.049,
        P,
        panel,
        9,
        9,
        lambda t, u: uv(149 + u * 8, 553 + 41 * t),
    )
    h = q - 0.107 * Z + 0.029 * F
    k = q - (0.227 - 0.009 * (2 - j) ** 2) * Z
    arc([q, h, k], 0.037, v, panel, 11, 10, lambda t, u: uv(148 + u * 9, 607 + 39 * t))
    for p in [q, h]:
        ring(p, 0.042 * X, 0.042 * Y, 0.007, v, iron)
    bead(k, 0.036, v, ivory)
    oval(k + 0.031 * F + 0.019 * Z, 0.026 * X, 0.009 * Y, 0.034 * Z, steel, v, 11, 6)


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


def pivot_point(p, r, w):
    drum(p, r * F, r * Z, 0.102 * X, w, iron)
    for s in sides:
        q = p + 0.103 * s * X
        ring(q, r * F, r * Z, 0.011, w, steel)
        bead(q, 0.039, w, rivet)
        for i in range(8):
            bead(q + 0.74 * r * radial(i * tau / 8, F, Z), 0.011, w, steel)


for s in sides:
    a, k, h = legs[s]
    u = group(f"Thigh.{s}")
    v = group(f"Shin.{s}")
    w = group(f"Foot.{s}")
    pivot_point(a, 0.129, u)
    pivot_point(k, 0.117, v)
    pivot_point(h, 0.131, w)
    for j in sides:
        d = j * 0.069 * Y
        post(a + d, k + d, 0.048, u)
        post(k + d, h + d, 0.041, v)
    for r in [0.279, 0.61]:
        post(a.lerp(k, r) + 0.107 * F, a.lerp(k, r) - 0.107 * F, 0.026, u)
        post(k.lerp(h, r) + 0.107 * F, k.lerp(h, r) - 0.107 * F, 0.027, v)
    tube(
        lambda t: a.lerp(k, t) - 0.196 * sin(t * pi) * s * X - 0.17 * Y,
        0.019,
        u,
        steel,
        18,
        6,
    )
    post(h + 0.176 * F, h - 0.194 * F, 0.083, w)
    for j in sides:
        q = h + 0.166 * j * Y - 0.053 * Z
        drum(q, 0.0887 * F, 0.0887 * Z, 0.092 * X, w, steel)
        for side in sides:
            bead(q + 0.091 * side * X, 0.036, w, iron)
    a, k, h = arms[s]
    u = group(f"Arm.{s}")
    v = group(f"Forearm.{s}")
    w = group(f"Hand.{s}")
    pivot_point(a, 0.111, u)
    pivot_point(k, 0.088, v)
    pivot_point(h, 0.066, w)
    post(a, k, 0.064, u)
    post(k, h, 0.064, v)
    if s < 0:
        ring(h - 0.091 * Z, 0.073 * X, 0.077 * Z, 0.016, w, steel)
        for j in sides:
            p = h - 0.176 * Z
            q = p + 0.061 * j * X - 0.113 * Z
            post(p, q, 0.027, w)
            bead(q, 0.041, w, iron)
            tube(
                lambda t: q - (0.051 * j * X + 0.183 * Z) * t,
                lambda t: 0.029 * (1 - 0.971 * t),
                w,
                steel,
                11,
                9,
            )
    else:
        tower(tap, 0.039, 0.086, w)
        arc([tap, tap + 0.169 * X], 0.044, w, iron)
        tube(
            lambda t: tap + 0.164 * X + 0.16 * t * X,
            lambda t: 0.043 * (1 - 0.963 * t),
            w,
            rivet,
            13,
            10,
        )
        g = group("Plumb")
        arc([tap, tap - 0.621 * Z], 0.006, g, steel)
        ring(tap - 0.636 * Z, 0.028 * X, 0.028 * Z, 0.006, g, rivet)
        tube(
            lambda t: tap - (0.662 + 0.181 * t) * Z,
            lambda t: 0.061 * (1 - 0.98 * t),
            g,
            rivet,
            8,
            9,
        )

# A calibrated ghost image appears on the floor one fraction ahead of the descending finger.
g = group("Unit")
for n in range(5):
    q = unit + 0.432 * n * Y
    block(q, 0.318 * X, 0.011 * Z, 0.011 * Y, g, white)
    if n:
        for j in range(4):
            h = q - 0.108 * j * Y
            block(h, 0.013 * X, 0.054 * Y, 0.011 * Z, g, white)
            block(h, 0.093 * X, 0.006 * Y, 0.006 * Z, g, white)
mesh.finish("Living Measure")
counts = dict(Idle=116, Move=56, Attack=106, Hit=37, Victory=115, Yield=93)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 106, b / 106, c / 106, d / 106)

    walk = float(name == "Move")
    peer = beat("Idle", 0.087, 0.321, 0.532, 0.857)
    level = cue(3, 24, 34, 55)
    hover = cue(18, 34, 43, 55)
    slam = cue(39, 55, 58, 83)
    recoil = cue(57, 78, 86, 102)
    hit = beat("Hit", 0.017, 0.177, 0.298, 0.617)
    back = beat("Hit", 0.231, 0.477, 0.612, 0.977)
    cheer = beat("Victory", 0.049, 0.371, 0.602, 0.977)
    dip = beat("Victory", 0.163, 0.329, 0.416, 0.631)
    sink = beat("Yield", 0.039, 0.675)
    drop = beat("Yield", 0.333, 0.954)
    shift = V(
        (
            0.033 * sin(p) + 0.079 * walk * cos(p) + 0.079 * level - 0.108 * hit,
            0.021 * cos(p) + 0.087 * hover + 0.087 * hit - 0.097 * sink,
            -0.019
            + 0.015 * sin(p)
            - 0.094 * walk
            - 0.056 * walk * cos(2 * p)
            - 0.073 * level
            - 0.091 * hit
            - 0.207 * sink,
        )
    ).lerp(V((0, -0.276, -0.121)), slam)
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.302 * cos(phase) * Y + 0.171 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, delta = solve(a, k, h, a + shift, target, Y + 0.783 * s * X)
        key(f"Thigh.{s}", uq, delta)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
    turn = Q(
        Z,
        0.051 * sin(p)
        + 0.134 * walk * cos(p)
        - 0.183 * level
        - 0.181 * recoil
        - 0.179 * hit
        + 0.094 * peer,
    ) @ Q(
        X,
        0.033 * cos(p)
        + 0.143 * walk
        - 0.116 * level
        - 0.113 * recoil
        - 0.182 * hit
        + 0.113 * back
        + 0.179 * sink
        - 0.134 * cheer,
    )
    turn = turn.slerp(Q(), slam)
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.214 * sin(p)
            + 0.247 * peer
            + 0.309 * level
            - 0.239 * slam
            + 0.235 * cheer,
        )
        @ Q(
            X,
            0.031
            + 0.037 * cos(2 * p)
            + 0.128 * level
            - 0.124 * slam
            + 0.163 * hit
            - 0.151 * cheer
            + 0.244 * drop,
        ),
    )
    for s, (a, k, h) in arms.items():
        pos = (
            h
            + V((0.086 * s, 0.112, 0.131)) * hit
            + V((0.031 * s, 0.317 * cos(p) * s, 0.082)) * walk
            + V((0.126 * s, -0.257, 0.369)) * level
            + V((0.111 * s, 0.077, 0.177)) * slam
            + V((0.037 * s, -0.188, 0.387)) * cheer
            + V((-0.091 * s, -0.193, -0.267)) * sink
        )
        rot = Q(X, -0.106 - 0.476 * level - 0.661 * cheer + 0.157 * hit - 0.217 * sink)
        start = chest + turn @ (a - chest)
        uq, lq, delta = solve(a, k, h, start, pos, X * s * 0.579 + Y * 0.43 - Z * 0.61)
        key(f"Arm.{s}", turn.inverted() @ uq, turn.inverted() @ delta)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
    key(
        "Plumb",
        Q(Y, 0.201 * cos(2 * p) - 0.311 * level + 0.388 * slam + 0.263 * hit)
        @ Q(X, 0.117 * sin(3 * p) + 0.437 * level - 0.311 * slam + 0.316 * cheer),
    )
    rise = Q(
        X,
        -0.121
        + 0.079 * cos(p)
        - 0.266 * walk
        - 0.791 * level
        - 1.319 * hover
        - 0.388 * recoil
        - 0.196 * hit
        - 1.146 * cheer
        - 0.615 * drop,
    ) @ Q(Y, 0.047 * sin(p) + 0.146 * level - 0.133 * hit + 0.114 * back)
    strike = (-Z).rotation_difference(V((0, -1.697, -sqrt(2.234**2 - 1.697**2))))
    key("Rule", turn.inverted() @ rise.slerp(strike, slam))
    key("Palm", Q(X, (0.074 * sin(2 * p) - 0.193 * hover + 0.114 * hit) * (1 - slam)))
    key("End", Q())
    for j in range(5):
        key(
            f"Digit.{j}",
            Q(
                X,
                (
                    0.216
                    + 0.117 * cos(2 * p + 0.793 * j)
                    + 0.466 * level
                    + 0.214 * hit
                    - 0.191 * cheer
                    + 0.159 * sink
                )
                * (1 - slam),
            ),
        )
    key("Unit", Q(), -shift)
    line = rig.pose.bones["Unit"]
    line.scale = (0.002 + 0.998 * cue(2, 31, 57, 79),) * 3
    line.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
