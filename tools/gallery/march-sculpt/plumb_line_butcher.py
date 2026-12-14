"""Plumb-Line Butcher • Charnel measures. Blender 4.3 -- model.glb."""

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
    "Plumb-Line Butcher", bpy.data.armatures.new("Absolute Down")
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
rng = random.Random(309835)
rand = rng.uniform
root = V((0, 0.064, 1.388))
chest = V((0, 0, 1.614))
head = V((0, 0, 2.416))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.207 * Z, "Chest")
joint("Jaw", head + 0.119 * F - 0.081 * Z, head + 0.159 * F - 0.176 * Z, "Head")
joint("Spire", head + 0.138 * Z, head + 0.669 * Z, "Head")
joint("Spindle", chest, chest + 0.639 * Z, "Chest")
arms = {}
legs = {}
for s in sides:
    a = V((s * 0.357, s * 0.155, 2.158))
    k = V((s * 0.516, s * 0.187 - 0.141, 1.724))
    h = V((s * 0.569, s * 0.177 - 0.299, 1.31))
    if s == 1:
        k = V((0.597, 0.071, 1.896))
        h = V((0.608, -0.206, 1.49))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.096 * Z, f"Forearm.{s}")
    p = V((s * 0.112, 0.092, 2.178))
    joint(f"Meter.{s}", p, p - 0.629 * Z, "Chest")
    for i in range(3):
        p = h + 0.039 * (i - 1) * X - 0.106 * Z
        joint(f"Tine.{s}.{i}", p, p - 0.17 * Z, f"Hand.{s}")
    a = V((0.157 * s, 0.067 * s, 1.372))
    k = V((0.178 * s, 0.136 * s - 0.097, 0.842))
    h = V((0.201 * s, 0.129 * s, 0.391))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h - 0.061 * Z, f"Shin.{s}")
hook = V((0, -0.159, 1.42))
bob = V((0, -0.215, 0.426))
joint("Cord", hook, bob, "Root")
joint("Bob", bob, bob - 0.316 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Mortuary marks",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/charnel-measures/plumb-line-butcher-v2.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.512
shader.inputs["Specular IOR Level"].default_value = 0.277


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


black = finish("Missing inch", (0.003, 0.002, 0.002), 0.071, 0.494)
bone = finish("Patina", (0.471, 0.353, 0.232), 0.154, 0.61)
ivory = finish("Graduated ivory", (0.703, 0.583, 0.418), 0.184, 0.487)
gold = finish("Inspector brass", (0.318, 0.178, 0.067), 0.836, 0.364)
brass = finish("Seal bronze", (0.149, 0.081, 0.037), 0.797, 0.374)
steel = finish("Charnel iron", (0.072, 0.063, 0.056), 0.717, 0.411)
burnt = finish("Boxwood", (0.036, 0.017, 0.009), 0.231, 0.567)
glass = finish("Blue glass", (0.026, 0.043, 0.083), 0.386, 0.17)
amber = finish("Straight line", (0.973, 0.428, 0.098), 0.221, 0.294, 1.181)
amber.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.413,
    0.117,
    0.041,
    1,
)
T = group("Chest")
H = group("Head")
R = group("Root")


def uv(x, y):
    return (x / 492, 1 - y / 738)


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


def block(c, x, y, z, w, m):
    def rim(t, v):
        bevel = [0.001, 0.887, 1, 1, 0.887, 0.001][round(t * 5)]
        height = [-1, -1, -0.879, 0.879, 1, 1][round(t * 5)]
        u, d = [
            (1, 0.717),
            (0.717, 1),
            (-0.717, 1),
            (-1, 0.717),
            (-1, -0.717),
            (-0.717, -1),
            (0.717, -1),
            (1, -0.717),
        ][round(v * 8) % 8]
        return (
            c + x * (u * bevel) + y * (d * bevel) + height * z,
            w,
            uv(198 + 7 * sin(tau * v), 249 + 44 * t),
        )

    grid(5, 8, rim, m, x.cross(y).dot(z) < 0)


def studs(c, x, y, r, w, n):
    for j in range(n):
        a = tau * j / n
        bead(c + x * cos(a) + y * sin(a), r, w, ivory)


def bore(c, d, r, w, m, n=20):
    axis = d.normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)
    tube(lambda t: c + d * t, r, w, m, 4, n)
    for t in [0, 1]:
        oval(c + d * t, r * x, r * y, 0.004 * axis, m, w, n, 5)


# A bone mask cleaved by the central survey cord. The rear plate
# cradles both temples and the jaw pivots below a row of worn teeth.
oval(head + 0.014 * Y, 0.131 * X, 0.126 * Y, 0.158 * Z, steel, H, 24, 15)
for s in sides:
    c = head + 0.054 * s * X + 0.019 * F
    oval(c, 0.077 * X, 0.134 * Y, 0.14 * Z, bone, H, 21, 15)
    p = c + 0.119 * F - 0.013 * Z
    oval(p, 0.039 * X + s * 0.009 * Z, 0.032 * Y, 0.032 * Z, black, H, 19, 12)
    ring(p + 0.011 * F, 0.042 * X + s * 0.012 * Z, 0.033 * Z, 0.009, H, bone, 23)
    arc(
        [
            p - 0.049 * s * X + 0.011 * Z + 0.016 * F,
            p + 0.031 * s * X + 0.039 * Z + 0.015 * F,
            p + 0.061 * s * X + 0.026 * Z + 0.027 * Y,
        ],
        0.019,
        H,
        ivory,
        18,
        8,
    )
    oval(p + 0.031 * F, 0.013 * X + s * 0.004 * Z, 0.005 * Y, 0.004 * Z, amber, H)
    arc(
        [
            p + 0.061 * s * X,
            p + 0.058 * s * X - 0.048 * Z,
            p + 0.024 * s * X - 0.077 * Z,
        ],
        0.019,
        H,
        bone,
    )
    p = head + s * 0.014 * X + 0.133 * F - 0.06 * Z
    oval(p, 0.011 * X, 0.018 * Y, 0.027 * Z + s * 0.007 * X, black, H)
    for j in range(4):
        p = head + s * (0.016 + 0.014 * j) * X + (0.132 - 0.002 * j * j) * F
        oval(
            p - 0.096 * Z, 0.009 * X, 0.012 * Y, (0.016 - 0.001 * j) * Z, ivory, H, 9, 6
        )
        oval(p - 0.133 * Z, 0.009 * X, 0.013 * Y, 0.014 * Z, bone, group("Jaw"), 8, 5)
    arc(
        [
            head + 0.098 * s * X + 0.021 * F,
            head + 0.073 * s * X + 0.088 * F - 0.131 * Z,
            head + 0.12 * F - 0.147 * Z,
        ],
        0.017,
        group("Jaw"),
        bone,
    )
    p = head + 0.112 * s * X
    bore(p, 0.029 * s * X, 0.052, H, brass)
    ring(p + 0.027 * s * X, 0.048 * Y, 0.049 * Z, 0.007, H, gold, 21)
    arc([p - 0.027 * Z, p + 0.193 * Z, p + 0.189 * Z - 0.11 * s * X], 0.011, H, gold)
p = head + 0.146 * Z
w = group("Spire")
bore(p, 0.437 * Z, 0.016, w, brass)
for i in range(3):
    tube(
        lambda t: p
        + 0.437 * t * Z
        + 0.014 * V((sin(t * 51 + i * tau / 3), cos(t * 51 + i * tau / 3), 0)),
        0.006,
        w,
        gold,
        97,
        5,
    )
ring(p + 0.003 * Z, 0.119 * X, 0.024 * Z, 0.012, H, brass)
for z in [0.018, 0.128, 0.419]:
    p0 = p + z * Z
    oval(p0, 0.046 * X, 0.046 * Y, 0.047 * Z, brass, w)
    ring(p0, 0.046 * X, 0.046 * Y, 0.011, w, gold)
    studs(p0, 0.051 * X, 0.051 * Y, 0.008, w, 9)
# Split brow and dental arch. Brass sutures cross the back plate.
for s in sides:
    p = head + 0.054 * s * X + 0.139 * F
    tube(
        lambda t: p
        + 0.071 * s * (t - 0.5) * X
        + (0.021 + 0.026 * t) * Z
        - 0.031 * t * t * Y,
        0.006,
        H,
        bone,
        11,
    )
    arc(
        [
            p - 0.029 * s * X + 0.039 * Z,
            p - 0.019 * s * X + 0.072 * Z + 0.009 * Y,
            p + 0.003 * s * X + 0.128 * Z + 0.076 * Y,
        ],
        0.003,
        H,
        brass,
    )
    for j in range(5):
        a = 0.371 + 0.411 * j
        p = head + 0.091 * s * X + 0.011 * Y + sin(a) * 0.101 * Y + cos(a) * 0.134 * Z
        bead(p, 0.008, H, gold)
    ring(head + 0.079 * s * X + 0.023 * Y, 0.102 * Y, 0.137 * Z, 0.006, H, brass, 29)
p = head + 0.139 * Y
ring(p, 0.071 * X, 0.074 * Z, 0.012, H, gold)
oval(p, 0.064 * X, 0.009 * Y, 0.068 * Z, burnt, H)
for j in range(4):
    block(
        p + (0.032 * j - 0.048) * X + 0.009 * Y,
        0.003 * X,
        0.006 * Y,
        0.047 * Z,
        H,
        brass,
    )
tube(
    lambda t: head + 0.17 * Z * cos(t * pi * 0.42) + 0.149 * F * sin(t * pi * 0.42),
    0.006,
    H,
    gold,
    17,
)

# Each side has front, return and rear panels. The spine remains
# visible in the space between them from either end of the hall.
bore(chest - 0.319 * Z, 0.941 * Z, 0.051, T, steel)
w = group("Spindle")
for i in range(11):
    c = chest + (0.073 * i - 0.111) * Z
    bore(c, 0.041 * Z, 0.078, w, brass, 14)
    ring(c + 0.033 * Z, 0.083 * X, 0.084 * Y, 0.009, w, gold, 19)
    studs(c + 0.016 * Z, 0.079 * X, 0.079 * Y, 0.011, w, 7)
    for s in sides:
        block(c + 0.063 * s * X, 0.028 * X, 0.021 * Y, 0.031 * Z, w, brass)
for s in sides:
    p = V((s * 0.109, 0.009, 2.156))
    arc([p - 0.109 * s * X, arms[s][0]], 0.044, T, steel)
    w = group(f"Meter.{s}")
    for t in sides:
        c = V((s * 0.216, 0.183 * t, 1.886))
        block(c, 0.104 * X, 0.024 * Y, 0.297 * Z, w, burnt)
        for i in range(2):
            c0 = c + 0.029 * t * Y + 0.048 * (i - 0.5) * X * 2
            block(c0, 0.045 * X, 0.011 * Y, 0.274 * Z, w, panel if i == 0 else bone)
            for j in range(17):
                q = c0 + (0.241 - 0.03 * j) * Z + 0.011 * t * Y
                block(
                    q + 0.015 * X,
                    0.028 * X if j % 4 == 0 else 0.015 * X,
                    0.002 * Y,
                    0.002 * Z,
                    w,
                    steel,
                )
        for i in range(3):
            q = c + 0.079 * (i - 1) * X + 0.042 * t * Y
            block(q, 0.007 * X, 0.008 * Y, 0.281 * Z, w, gold)
            for j in range(8):
                bead(q + (0.276 - 0.079 * j) * Z + 0.009 * t * Y, 0.008, w, brass)
        if t == -s:
            for j in range(3):
                p = c + 0.068 * t * Y + (0.136 - 0.16 * j) * Z
                block(p, 0.069 * X, 0.029 * Y, 0.054 * Z, w, brass)
                block(p + 0.029 * t * Y, 0.058 * X, 0.009 * Y, 0.041 * Z, w, burnt)
                ring(p + 0.047 * t * Y, 0.019 * X, 0.026 * Z, 0.006, w, gold, 13)
                bead(p + 0.053 * t * Y, 0.012, w, gold)
    for i in range(2):
        c = V((0.214 * s, 0, 2.167 - 0.563 * i))
        block(c, 0.105 * X, 0.186 * Y, 0.019 * Z, w, brass)
        block(c + 0.016 * Z, 0.088 * X, 0.174 * Y, 0.01 * Z, w, bone)
    for j in range(4):
        c = V((0.274 * s, 0.103 - 0.066 * j, 1.881))
        bore(c - 0.23 * Z, 0.472 * Z, 0.029, w, glass if j % 2 else brass, 11)
        for z in [-0.217, 0, 0.219]:
            ring(c + z * Z, 0.027 * X, 0.027 * Y, 0.007, w, gold, 12)
        if j % 2:
            for i in range(9):
                bead(c + 0.025 * s * X + (0.192 - 0.048 * i) * Z, 0.007, w, ivory)
    # The plates pivot around the ruler's rear corner.
    p = V((0.112 * s, 0.092, 2.178))
    bore(p - 0.634 * Z, 0.649 * Z, 0.019, w, gold, 11)
    for z in [0.21, 0.47]:
        bore(p - z * Z, 0.117 * Z, 0.03, w, brass, 11)
bore(root - 0.205 * X, 0.41 * X, 0.044, R, brass)
bore(hook, 0.211 * Y, 0.044, R, gold)
ring(hook, 0.072 * X, 0.072 * Z, 0.017, R, brass)


def hinge(c, u, w, r):
    x = u.orthogonal().normalized()
    y = u.cross(x)
    bore(c - u * r * 0.622, u * r * 1.244, r, w, brass, 15)
    for side in sides:
        p = c + side * u * r * 0.641
        ring(p, x * r * 0.812, y * r * 0.812, r * 0.103, w, gold, 17)
        ring(p, x * r * 0.583, y * r * 0.583, r * 0.097, w, steel, 14)
        bore(p, u * side * 0.012, r * 0.214, w, gold, 7)


def ruler(a, b, w, r):
    d = b - a
    down = d.normalized()
    across = down.cross(Y).normalized()
    out = down.cross(across)
    c = a.lerp(b, 0.5)
    block(c, across * r, out * r * 0.724, d * 0.479, w, brass)
    for s in sides:
        q = c + out * r * 0.746 * s
        block(q, across * r * 0.794, out * 0.011, d * 0.433, w, ivory)
        block(q + across * r * 0.641, across * 0.003, out * 0.014, d * 0.397, w, gold)
        for j in range(15):
            r0 = q + d * (0.361 - 0.051 * j) + out * 0.012 * s
            half = r * (0.464 if j % 5 == 0 else 0.198)
            arc(
                [r0 + across * (r * 0.511), r0 + across * (r * 0.511 - half)],
                0.002,
                w,
                black,
                2,
                4,
            )
        for i in sides:
            bead(q + d * 0.357 * i + out * 0.012 * s, 0.008, w, brass)
    for i in sides:
        arc([a + i * r * 0.991 * across, b + i * r * 0.991 * across], 0.006, w, gold)


for s in sides:
    a, k, h = legs[s]
    for n, p, q, r in [("Thigh", a, k, 0.051), ("Shin", k, h, 0.043)]:
        w = group(f"{n}.{s}")
        hinge(p, X, w, r * 1.471)
        ruler(p, q, w, r)
    hinge(h, X, group(f"Foot.{s}"), 0.053)
    a, k, h = arms[s]
    fore = group(f"Forearm.{s}")
    upper = group(f"Arm.{s}")
    hinge(a, X, upper, 0.069)
    hinge(k, Y, fore, 0.06)
    ruler(k, h, fore, 0.043)
    joint_c = a.lerp(k, 0.397) + s * 0.123 * X + 0.066 * Z
    if s > 0:
        ruler(a, joint_c, upper, 0.038)
        hinge(joint_c, Y, upper, 0.051)
        ruler(joint_c, k, upper, 0.04)
    else:
        ruler(a, k, upper, 0.043)
    for i in sides:
        arc(
            [a, k + s * 0.133 * X + 0.029 * i * Y, h],
            0.005,
            lambda t: mix(f"Arm.{s}", f"Forearm.{s}", ease((t - 0.41) / 0.18)),
            brass,
            21,
            5,
        )
    p = k.lerp(h, 0.767) + F * 0.057
    bore(p + 0.086 * Z, -0.14 * Z, 0.026, fore, glass)
    for z in [-0.051, 0.073]:
        ring(p + z * Z, 0.026 * X, 0.026 * Y, 0.009, fore, gold)

    w = group(f"Hand.{s}")
    hinge(h, X, w, 0.044)
    block(h - 0.057 * Z, 0.056 * X, 0.037 * Y, 0.041 * Z, w, steel)
    for i in range(3):
        p = h + 0.039 * (i - 1) * X - 0.106 * Z
        bore(p, 0.077 * Z, 0.016, w, brass)
        finger = group(f"Tine.{s}.{i}")
        q = p + 0.028 * (i - 1) * X - 0.116 * Z
        hinge(p, Y, finger, 0.019)
        bore(p, q - p, 0.013, finger, steel, 10)
        hinge(q, Y, finger, 0.016)
        d = V((-0.018 * (i - 1), -0.047, -0.141 - 0.031 * cos(i * 3)))
        tube(lambda t: q + t * d, lambda t: 0.014 * (1 - 0.948 * t), finger, gold, 5, 7)

# The bob alone travels to the floor. The braided link stretches
# along its own axis from the plumb seat and remains attached.
w = group("Cord")
d = bob - hook
tube(lambda t: hook + t * d, 0.009, w, steel, 28)
for i in range(3):
    tube(
        lambda t: hook
        + t * d
        + 0.009 * V((sin(113 * t + i * tau / 3), cos(113 * t + i * tau / 3), 0)),
        0.005,
        w,
        gold,
        159,
        5,
    )
w = group("Bob")
bore(bob - 0.089 * Z, 0.11 * Z, 0.026, w, brass)
for z, r in [
    (0.014, 0.038),
    (-0.041, 0.039),
    (-0.067, 0.048),
    (-0.097, 0.076),
    (-0.121, 0.101),
]:
    ring(bob + z * Z, r * X, r * Y, 0.009, w, gold, 23)
    oval(bob + z * Z, r * X, r * Y, 0.024 * Z, brass, w)
tip = bob - 0.324 * Z
tube(lambda t: tip + 0.206 * t * Z, lambda t: 0.001 + 0.099 * t, w, steel, 12, 25)
for j in range(8):
    u = sin(j * tau / 8) * X + cos(j * tau / 8) * Y
    tube(
        lambda t: tip + 0.206 * t * Z + 0.099 * t * u,
        lambda t: 0.001 + 0.005 * t,
        w,
        brass,
        11,
        5,
    )
    bead(bob - 0.124 * Z + 0.099 * u, 0.008, w, ivory)
mesh.finish("Absolute Down")
counts = dict(Idle=116, Move=48, Attack=100, Hit=28, Victory=118, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 100, b / 100, c / 100, d / 100)

    step = float(name == "Move")
    weigh = cue(1, 17, 22, 38)
    lift = cue(8, 31, 42, 57)
    sweep = cue(22, 43, 46, 58)
    drop = cue(45, 58, 58, 78)
    wobble = cue(57, 69, 81, 98)
    hit = beat("Hit", 0, 0.239, 0.316, 0.749)
    recoil = beat("Hit", 0.214, 0.549, 0.616, 0.897)
    rise = beat("Victory", 0.083, 0.397, 0.731, 0.961)
    openwide = beat("Victory", 0.276, 0.553, 0.627, 0.819)
    bow = beat("Yield", 0.051, 0.757)
    slack = beat("Yield", 0.277, 0.913)
    peer = beat("Idle", 0.171, 0.386, 0.533, 0.837)
    b = sin(p)
    drift = V(
        (
            0.031 * b
            + 0.079 * step * cos(p)
            - 0.136 * weigh
            + 0.093 * lift
            + 0.084 * hit,
            0.024 * cos(p) + 0.047 * weigh - 0.236 * drop + 0.096 * hit,
            0.027 * b
            + 0.07 * step * abs(sin(p))
            + 0.161 * lift
            - 0.121 * drop
            - 0.153 * hit
            + 0.128 * rise
            - 0.221 * bow,
        )
    )
    key("Root", Q(), drift)
    frame = Q(
        Z,
        0.092 * b
        + 0.161 * step * cos(p)
        - 0.216 * weigh
        + 0.167 * sweep
        - 0.129 * drop
        + 0.261 * hit
        - 0.179 * recoil
        + 0.098 * peer,
    ) @ Q(
        X,
        0.034 * cos(p)
        + 0.123 * step
        - 0.141 * lift
        + 0.204 * drop
        - 0.239 * hit
        + 0.117 * recoil
        - 0.136 * rise
        + 0.311 * slack,
    )
    key("Chest", frame)
    key(
        "Spindle",
        Q(
            Z,
            0.723 * b
            + 0.632 * weigh
            + tau * lift
            + 2.719 * drop
            - 0.791 * hit
            + 1.513 * rise,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            -0.141 * b
            - 0.376 * peer
            + 0.173 * weigh
            - 0.146 * lift
            + 0.197 * sweep
            - 0.22 * hit
            - 0.146 * openwide,
        )
        @ Q(
            X,
            0.051 * b
            + 0.206 * weigh
            - 0.17 * lift
            + 0.243 * drop
            + 0.141 * recoil
            - 0.259 * rise
            + 0.363 * slack,
        ),
    )
    key(
        "Spire",
        Q(Z, 0.487 * b + 0.277 * weigh - 0.47 * drop + 0.389 * hit + 0.791 * rise),
    )
    key(
        "Jaw",
        Q(
            X,
            0.071
            + 0.041 * sin(3 * p)
            + 0.093 * peer
            + 0.211 * lift
            + 0.141 * drop
            + 0.207 * hit
            + 0.341 * rise,
        ),
    )
    for s in sides:
        key(
            f"Meter.{s}",
            Q(
                Z,
                s
                * (
                    0.071
                    + 0.056 * b
                    + 0.319 * weigh
                    + 0.676 * lift
                    - 0.033 * drop
                    + 0.241 * hit
                    + 0.63 * openwide
                    - 0.109 * bow
                ),
            ),
        )
        key(
            f"Arm.{s}",
            Q(
                Y,
                -s
                * (
                    0.147
                    + 0.091 * cos(p + s)
                    + 0.088 * step
                    + 0.316 * weigh
                    + 0.489 * lift
                    + 0.119 * drop
                    + 0.227 * hit
                    + 0.674 * rise
                    + 0.157 * openwide
                    - 0.119 * slack
                ),
            )
            @ Q(
                X,
                -0.013
                - 0.233 * s * step * cos(p)
                - 0.213 * sweep
                - 0.496 * drop
                + 0.268 * hit
                - 0.311 * rise
                + 0.129 * bow,
            ),
        )
        key(
            f"Forearm.{s}",
            Q(
                X,
                -0.081
                - 0.131 * sin(p + s)
                - 0.314 * lift
                - 0.157 * drop
                + 0.219 * recoil
                - 0.391 * rise
                - 0.143 * bow,
            )
            @ Q(Y, 0.137 * s + 0.279 * s * weigh + 0.416 * s * lift + 0.183 * s * hit),
        )
        key(
            f"Hand.{s}",
            Q(
                Z,
                0.131 * s * sin(p)
                + 0.224 * step
                + 0.336 * weigh
                - 0.594 * sweep
                + 0.211 * drop
                + 0.431 * hit
                - 0.366 * rise,
            ),
        )
        for i in range(3):
            key(
                f"Tine.{s}.{i}",
                Q(
                    Y,
                    (1 - i)
                    * (
                        0.117
                        + 0.041 * b
                        + 0.119 * weigh
                        + 0.257 * lift
                        + 0.133 * hit
                        + 0.164 * rise
                    ),
                )
                @ Q(
                    X,
                    0.117 * sin(2 * p + i)
                    - 0.321 * lift
                    + 0.13 * drop
                    - 0.189 * recoil
                    - 0.251 * rise,
                ),
            )
        key(
            f"Thigh.{s}",
            Q(
                X,
                0.093 * s
                + 0.112 * sin(p + s)
                + 0.267 * s * step * cos(p)
                + 0.127 * weigh
                - 0.216 * lift
                + 0.147 * drop
                + 0.196 * hit
                - 0.197 * rise
                - 0.224 * bow,
            )
            @ Q(
                Y,
                -s
                * (
                    0.074
                    + 0.056 * b
                    + 0.143 * lift
                    + 0.113 * drop
                    + 0.179 * rise
                    + 0.119 * bow
                ),
            ),
        )
        key(
            f"Shin.{s}",
            Q(
                X,
                0.116
                + 0.056 * sin(2 * p + s)
                + 0.149 * step
                + 0.374 * lift
                + 0.281 * hit
                + 0.154 * rise
                + 0.381 * slack,
            ),
        )
        key(f"Foot.{s}", Q(Z, 0.186 * b + 0.246 * lift + 0.184 * hit))
    rest = bob + V(
        (
            0.045 * b + 0.069 * step * cos(p) + 0.031 * hit,
            -0.021 - 0.076 * cos(p) - 0.136 * step + 0.029 * weigh,
            0.021 * cos(p) + 0.221 * hit + 0.269 * bow,
        )
    )
    # Carry the hanging point sideways before it finds the new down.
    wall = V((0.739, -0.816, 1.196))
    up = rest.lerp(wall, lift) + 0.171 * Z * sweep + F * 1.187 * sweep
    up.z = max(up.z, 0.387 - drift.z)
    target = up.lerp(V((0.181, -2.235, 0.325)) - drift, drop)
    key(
        "Bob",
        Q(Y, (-0.057 * b - 0.876 * lift + 0.209 * hit + 0.111 * wobble) * (1 - drop))
        @ Q(Z, 0.47 * b + 0.78 * weigh + 2.672 * drop + 0.473 * rise),
        target - bob,
    )
    key("Cord", (bob - hook).rotation_difference(target - hook))
    link = rig.pose.bones["Cord"]
    link.scale = (1, (target - hook).length / (bob - hook).length, 1)
    link.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
