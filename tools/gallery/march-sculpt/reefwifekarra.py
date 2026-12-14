"""Reefwife Karra • Light beneath the coral. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake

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
    "Reefwife Karra",
    bpy.data.armatures.new("Veil Coast Frontier"),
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
rng = random.Random(7721)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.108, 1.947))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.209, 0, 1.05))
    knee = V((s * 0.317, -0.051, 0.578))
    ankle = V((s * 0.408, 0.021 + s * 0.132, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.298, 0, 1.656))
    elbow = V((s * 0.519, -0.041, 1.285))
    wrist = V((-0.47, -0.226, 1.054)) if s < 0 else V((0.495, -0.203, 1.054))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")
    joint(f"Palm.{s}", wrist, wrist - 0.148 * Z, f"Hand.{s}")
    for j in range(5):
        q = wrist + X * (j - 2) * s * 0.031 - 0.106 * Z
        joint(f"Finger.{s}.{j}", q, q - Z * 0.146, f"Palm.{s}")
    joint(f"Reef.{s}", shoulder, shoulder + Z * 0.292, "Chest")
    joint(f"Fin.{s}", elbow, elbow + Y * 0.221, f"Forearm.{s}")
    joint(f"Train.{s}", hip, hip - Z * 0.375, "Root")
joint("Jaw", head, head + F * 0.213, "Head")
joint("Heart", chest + 0.179 * F, chest + 0.179 * F + 0.192 * Z, "Chest")
mesh.sculpt()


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


def rod(a, b, r, w, m, k=10):
    tube(lambda t: a.lerp(b, t), r, w, m, 2, k)


def rim(c, x, y, r, w, m, k=22):
    tube(lambda t: c + x * cos(t * tau) + y * sin(t * tau), r, w, m, k, 6)


skin = mesh.front = finish("Black tide", (0.027, 0.058, 0.088), 0.21, 0.42)
plate = finish("Sea scales", (0.071, 0.116, 0.153), 0.48, 0.317)
silk = finish("Webbed teal", (0.063, 0.151, 0.151), 0.39, 0.439)
rust = finish("Antler coral", (0.284, 0.067, 0.039), 0.231, 0.544)
rock = finish("Iron reef", (0.146, 0.096, 0.066), 0.488, 0.472)
light = finish("Moon water", (0.114, 0.449, 0.571), 0.227, 0.309, 0.611)
pearl = finish("Reef pearls", (0.524, 0.452, 0.365), 0.415, 0.422)
star = finish("Old glow", (0.039, 0.221, 0.291), 0.336, 0.276, 0.35)


def gem(p, r, w, m):
    oval(p, X * r, Y * r, Z * r, m, w, 7, 4)


def pod(c, n, r, w):
    x = n.cross(Z).normalized()
    z = x.cross(n)
    oval(c, x * r, n * r * 0.884, z * r * 1.22, star, w, 12, 8)
    oval(c + n * r * 0.752, x * r * 0.41, n * r * 0.211, z * r * 0.694, light, w, 10, 8)
    for j in range(7):
        a = j * tau / 7
        tube(
            lambda u: c
            + z * r * 1.301 * cos(pi * u)
            + (x * cos(a) + n * sin(a)) * r * (0.241 + 0.768 * sin(pi * u)),
            r * 0.086,
            w,
            rock,
            12,
            5,
        )
        gem(
            c + z * r * 1.241 + x * 0.211 * r * cos(a) + n * 0.211 * r * sin(a),
            r * 0.12,
            w,
            bronze,
        )
    rim(c, x * r, n * r, 0.007, w, bronze, 14)
    gem(c + z * r * 1.378, r * 0.202, w, pearl)


def tine(a, b, r, w, m=rock):
    rod(a, b, lambda t: (1 - t) * r + 0.0008, w, m, 7)


def spine(a, b, u, w, thick):
    tube(
        lambda t: a.lerp(b, t) + u * sin(pi * t),
        lambda t: thick * (1 - t**1.7) + 0.001,
        w,
        plate,
        14,
        7,
    )
    tube(
        lambda t: a.lerp(b, t) + u * sin(pi * t) + X * thick * 0.731 * (1 - t),
        0.003,
        w,
        rock,
        14,
    )


def branch(c, d, w, depth):
    end = c + d
    tube(
        lambda t: c + d * t + F * 0.011 * sin(t * 6.283),
        0.003 + 0.003 * depth,
        w,
        rust,
        7,
    )
    gem(end, 0.005 + 0.002 * depth, w, pearl if depth == 0 else rust)
    if depth:
        branch(end, Q(Y, rand(0.182, 0.498)) @ (d * 0.792), w, depth - 1)
        branch(
            c + d * 0.67,
            Q(Y, rand(-0.996, -0.528)) @ (d * 0.677) + Y * rand(-0.026, 0.019),
            w,
            depth - 1,
        )


def limb(a, b, r, w):
    axis = (b - a).normalized()
    x = axis.cross(F).normalized()
    y = axis.cross(x)

    def curve(u, v):
        return a.lerp(b, u) + (x * cos(tau * v) + y * sin(tau * v)) * r * (
            0.774 + 0.277 * sin(pi * u) + 0.052 * cos(32 * u + 11 * v)
        )

    grid(36, 26, lambda u, v: (curve(u, v), w, (u, v)), skin)
    for i in range(7):
        tube(lambda u: curve(u, i / 7 + 0.091 * u), 0.004, w, rock, 22)
        for j in range(9):
            c = curve((j + 0.52) / 9, i / 7 + 0.012 * j)
            oval(
                c, x * 0.016, y * 0.016, axis * 0.031, plate if j % 4 else rock, w, 6, 4
            )
    for t in (0.042, 0.88):
        tube(lambda v: curve(t, v), 0.008, w, rock, 23)


w = group("Chest")


def shell(u, v):
    r = 0.198 + 0.095 * sin(u * 2.92) + 0.011 * sin(15 * u + 3 * v)
    return (
        chest
        + Z * (u * 0.907 - 0.196)
        + X * r * sin(v * tau)
        + F * (0.72 * r * cos(v * tau) + u * 0.041)
    )


grid(32, 48, lambda u, v: (shell(u, v), w, (u, v)), skin)
for side in sides:
    for j in range(6):
        u = 0.286 + 0.111 * j
        c = shell(u, 0.5 + side * 0.078)
        spine(
            c,
            c + Y * (0.117 + 0.031 * j) + X * side * 0.104 - Z * 0.06,
            Y * 0.023,
            w,
            0.034,
        )
        if j % 2:
            pod(c + Y * 0.029, (Y + side * X * 0.548).normalized(), 0.041, w)
        for l in range(5):
            gem(shell(u + 0.017 * l, 0.5 + side * 0.058), 0.009, w, rock)
    branch(
        shell(0.744, 0.5 + side * 0.073), Y * 0.117 + Z * 0.109 + X * 0.079 * side, w, 3
    )
oval(chest + 0.441 * Z, X * 0.301, Y * 0.208, Z * 0.316, skin, w)
for i in range(7):
    tube(
        lambda t: shell(0.189 + 0.104 * i + 0.03 * cos(t * tau), t), 0.015, w, rock, 32
    )
for j in range(4):
    u = 0.303 + j * 0.163
    for k in range(7):
        a = (k - 3) * 0.477 + 0.116 * sin(3 * j + k)
        n = F * cos(a) + X * sin(a)
        c = shell(u + 0.028 * cos(a * 3 + j * 0.58), a / tau) + 0.028 * n
        pod(c, n, 0.048 + 0.012 * cos(k * 1.96 + j), w)
        tine(c - 0.04 * Z, c - 0.113 * Z + 0.012 * n, 0.019, w)
for s in sides:
    for j in range(3):
        branch(
            arms[s][0] + Y * 0.043 + Z * 0.067 + X * s * (j - 1) * 0.069,
            X * s * (0.061 + 0.023 * j) + Z * (0.173 - 0.035 * j) + Y * 0.048,
            group(f"Reef.{s}"),
            3,
        )
    for i in range(6):
        t = i / 6
        spine(
            shell(0.819 - 0.5 * t, 0.5),
            shell(0.819 - 0.5 * t, 0.5) + Y * 0.173 - Z * 0.137 + X * s * 0.102,
            Y * 0.041,
            w,
            0.042,
        )
    for j in range(3):
        n = X * s * cos(j * 0.76) + F * sin(j * 0.76)
        pod(arms[s][0] + n * 0.112, n, 0.061, group(f"Reef.{s}"))
    a, k, h = arms[s]
    for points, segments, r in [
        (arms[s], ["Arm", "Forearm"], 0.068),
        (legs[s], ["Thigh", "Shin"], 0.091),
    ]:
        for i in range(2):
            wt = group(f"{segments[i]}.{s}")
            limb(points[i], points[i + 1], r, wt)
            oval(points[i], X * r * 1.17, Y * r * 1.27, Z * r * 1.51, rock, wt)
            for j in range(7):
                a0 = tau * j / 7
                c = points[i] + r * (X * cos(a0) + F * sin(a0))
                tine(
                    c,
                    c + r * (X * cos(a0) + F * sin(a0)) * 0.541 - Z * r * 2.039,
                    0.022,
                    wt,
                )
    wt = group(f"Fin.{s}")

    def fin(u, v):
        return (
            k
            + Z * (0.031 - 0.167 * u)
            + Y * (0.271 - 0.041 * u + 0.021 * sin(19 * u)) * v
            + X * s * (0.039 + 0.087 * v)
            - Z * (0.103 + 0.249 * u) * v
        )

    grid(19, 9, lambda u, v: (fin(u, v), wt, (u, v)), silk, s > 0)
    for i in range(5):
        tine(fin(i / 4, 0), fin(i / 4, 1) - Z * 0.041, 0.014, wt)
    wt = group(f"Palm.{s}")
    oval(h - 0.066 * Z, X * 0.079, Y * 0.047, Z * 0.098, skin, wt)
    for j in range(5):
        q = h + X * (j - 2) * s * 0.031 - 0.106 * Z
        wd = group(f"Finger.{s}.{j}")

        def digit(t):
            return (
                q
                + X * s * (j - 2) * 0.031 * t
                - Z * t * (0.266 - 0.023 * (j - 2) ** 2)
                + F * 0.081 * t * t
            )

        tube(digit, lambda t: 0.017 - 0.012 * t, wd, skin, 10, 7)
        for t in (0.082, 0.459, 0.723):
            gem(digit(t), 0.017 - 0.008 * t, wd, plate)
        tine(digit(0.813), digit(1) + F * 0.029, 0.012, wd, pearl)
    foot = legs[s][-1]
    wt = group(f"Foot.{s}")
    oval(foot - 0.032 * Z, X * 0.092, Y * 0.115, Z * 0.078, skin, wt)

    def toe(u, t):
        return (
            foot
            + X * s * (u - 0.5) * (0.105 + 0.341 * t)
            + F * (0.323 - 0.089 * (u - 0.5) ** 2) * t
            - Z * (0.059 + 0.031 * t)
            + Z * 0.018 * sin(5 * u * pi) * t * t
        )

    grid(30, 16, lambda u, t: (toe(u, t), wt, (u, t)), silk, s > 0)
    for j in range(6):
        tube(lambda t: toe(j / 5, t), lambda t: 0.023 - 0.009 * t, wt, plate, 16, 7)
        tine(toe(j / 5, 0.908), toe(j / 5, 1) + F * 0.053, 0.013, wt, rock)
    oval(foot - 0.076 * Z + F * 0.069, X * 0.098, Y * 0.139, Z * 0.0347, skin, wt)
    wt = group(f"Train.{s}")
    for j in range(8):
        a = 0.421 + j * 0.317
        c = root + X * s * 0.222 * sin(a) + F * 0.185 * cos(a)
        spine(
            c,
            c + X * s * 0.051 + Y * 0.144 - Z * rand(0.319, 0.483),
            F * 0.036,
            wt,
            0.052,
        )
        pod(c, X * s * sin(a) + F * cos(a), 0.061, wt)
w = group("Heart")
for j in range(-1, 2):
    pod(chest + X * j * 0.128 + F * 0.231 - Z * (0.114 - 0.066 * abs(j)), F, 0.079, w)
w = group("Head")
c = head + Z * 0.063
oval(c, X * 0.127, Y * 0.153, Z * 0.177, plate, w, 24, 19)
for j in range(5):
    x = (j - 2) * 0.042
    spine(
        c + X * x + Z * 0.061,
        c + X * x * 1.43 + Y * 0.187 + Z * (0.403 - abs(x) * 1.31),
        F * 0.057,
        w,
        0.044,
    )
    spine(
        c + X * x + F * 0.079,
        c + X * x * 0.531 + F * 0.264 - Z * 0.113,
        Y * 0.022,
        w,
        0.036,
    )
for s in sides:
    q = c + X * s * 0.087 + F * 0.096
    oval(q, X * 0.049, Y * 0.043, Z * 0.041, ink, w)
    oval(q + F * 0.042, X * 0.029 + s * Z * 0.016, Y * 0.012, Z * 0.008, star, w)
    oval(q + F * 0.053, X * 0.004, Y * 0.004, Z * 0.012, light, w)

    def lid(t):
        return (
            q
            + F * (0.046 - 0.032 * t * t)
            + X * s * (0.132 * t - 0.049)
            + Z * (0.005 + 0.064 * t + 0.056 * t**3)
        )

    tube(lid, lambda t: 0.031 - 0.021 * t, w, skin, 14, 9)
    tube(lambda t: lid(t) + F * (0.031 - 0.021 * t), 0.004, w, rock, 16)
    for j in range(8):
        t = j / 9
        gem(lid(t) + F * (0.033 - 0.021 * t), 0.0035, w, bronze)

    def cheek(t):
        return q + 0.043 * F + X * s * (0.09 * t - 0.034) + Z * (-0.042 + 0.044 * t)

    tube(cheek, lambda t: 0.018 - 0.011 * t, w, skin, 12)
    for j in range(5):
        yy = Y * 0.038 * j
        spine(
            c + X * s * 0.042 + F * 0.131 + Z * (0.059 + 0.016 * j),
            c + X * s * (0.126 + 0.015 * j) + yy + Z * (0.114 + 0.025 * j),
            F * 0.027,
            w,
            0.021,
        )
        tube(
            lambda t: c
            + X * s * (0.027 + 0.017 * j) * cos(t * 2)
            + F * 0.157 * cos(t * 1.93)
            + Z * 0.174 * sin(t * 1.93),
            0.004,
            w,
            rock,
            22,
        )
    for j in range(3):
        tine(
            q + F * 0.052 + Z * 0.011 + X * s * (j - 0.5) * 0.013,
            q + F * 0.063 - Z * (0.022 + j * 0.006) + X * s * (j - 0.5) * 0.013,
            0.004,
            w,
            skin,
        )
    spine(
        q - X * s * 0.073 + Z * 0.038,
        q + X * s * 0.091 + Z * 0.141 + Y * 0.083,
        F * 0.046,
        w,
        0.028,
    )
    for j in range(4):
        spine(
            q - 0.052 * Z + Y * 0.046 * j,
            q + X * s * 0.106 - Z * 0.142 + Y * (0.089 + 0.051 * j),
            X * s * 0.019,
            w,
            0.023,
        )
    for j in range(11):
        t = j / 11
        p = q - 0.077 * Z + F * 0.124 * t - X * s * 0.058 * t
        tine(p, p - Z * 0.038, 0.008, w, pearl)
    spine(
        head + X * s * 0.087,
        head + F * 0.268 - 0.128 * Z,
        -Z * 0.062,
        group("Jaw"),
        0.039,
    )
mesh.finish("The nursery at low tide")
counts = dict(Idle=112, Move=52, Attack=100, Hit=30, Victory=118, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 100, b / 100, c / 100, d / 100)

    step = float(name == "Move")
    brace = cue(1, 21, 32, 52)
    lift = cue(4, 31, 40, 54)
    show = cue(39, 54, 60, 88)
    settle = cue(57, 70, 83, 98)
    hit = beat("Hit", 0, 0.264, 0.281, 0.814)
    back = beat("Hit", 0.291, 0.619, 0.64, 1)
    salute = beat("Victory", 0.035, 0.387, 0.623, 0.943)
    search = beat("Victory", 0.303, 0.523, 0.725, 0.98)
    kneel = beat("Yield", 0.038, 0.894)
    bow = beat("Yield", 0.31, 0.96)
    breath = sin(p)
    offset = V(
        (
            0.01 * breath
            + 0.044 * step * cos(p)
            - 0.073 * brace
            + 0.047 * show
            - 0.083 * hit,
            -0.012 * breath + 0.053 * brace - 0.128 * show + 0.071 * hit,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.052 * show
            - 0.081 * hit
            - 0.159 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.171 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    turn = Q(
        Z,
        0.049 * breath
        + 0.126 * step * sin(p)
        + -0.081 * brace
        + 0.148 * show
        + 0.227 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.189 * show
        - 0.263 * hit
        + 0.163 * back
        + 0.334 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(Y, -0.168 + 0.152 * show + 0.179 * search)
        @ Q(
            Z,
            -0.191 * breath + 0.193 * salute - 0.114 * step - 0.19 * hit - 0.251 * lift,
        )
        @ Q(X, 0.051 + 0.087 * cos(2 * p) - 0.235 * lift - 0.269 * hit + 0.29 * bow),
    )
    key(
        "Jaw",
        Q(
            X,
            0.115
            + 0.092 * sin(p)
            + 0.731 * lift
            + 0.223 * show
            + 0.221 * step
            + 0.143 * hit
            + 0.486 * search,
        ),
    )
    key(
        "Heart",
        Q(
            Y,
            0.067 * sin(3 * p)
            + 0.183 * step
            - 0.26 * brace
            + 0.18 * hit
            - 0.317 * salute
            + 0.218 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = chest + offset + turn @ (a - chest)
        target = (
            h
            + offset
            + X * s * (0.123 + 0.221 * lift - 0.381 * show + 0.146 * salute)
            + F
            * (
                0.089
                + 0.071 * breath
                - s * 0.173 * step * sin(p)
                + 0.465 * show
                + 0.049 * bow
                - 0.129 * hit
            )
            + Z
            * (
                0.114
                + 0.051 * sin(p + s)
                + 0.773 * lift
                + (0.499 + 0.083 * s) * show
                + 0.433 * salute
                - 0.091 * bow
            )
        )
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.004
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.914 + Y * 0.41 - Z * 0.536
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        rot = Q(Y, s * (-0.194 - 0.244 * brace + 0.114 * show + 0.082 * hit)) @ Q(
            X,
            -0.112
            - 0.129 * cos(p)
            - 0.281 * step
            - 2.089 * lift
            - 1.519 * show
            - 1.05 * salute
            + 0.162 * hit
            - 0.219 * bow,
        )
        key(f"Hand.{s}", rot, target - h - offset)
        key(
            f"Palm.{s}",
            Q(
                Z,
                s
                * (
                    0.109 * cos(p)
                    + 0.471 * brace
                    - 0.251 * show
                    + 0.183 * hit
                    - 0.272 * salute
                ),
            ),
        )
        key(
            f"Reef.{s}",
            Q(
                Y,
                s
                * (
                    0.069 * cos(p)
                    + 0.122 * step
                    - 0.224 * brace
                    + 0.194 * show
                    + 0.168 * hit
                    + 0.226 * salute
                ),
            ),
        )
        key(
            f"Fin.{s}",
            Q(
                X,
                0.096 * cos(2 * p)
                + 0.133 * step
                - 0.328 * lift
                + 0.186 * show
                + 0.211 * hit
                - 0.28 * search,
            ),
        )
        key(
            f"Train.{s}",
            Q(
                X,
                -0.224
                + 0.093 * sin(p + s)
                - 0.163 * step
                - 0.138 * show
                - 0.38 * bow
                + 0.118 * hit
                + 0.114 * search,
            ),
        )
        for j in range(5):
            key(
                f"Finger.{s}.{j}",
                Q(
                    X,
                    -0.214
                    - 0.112 * sin(p + 0.76 * j)
                    - 0.104 * step
                    - 0.46 * brace
                    + 0.254 * show
                    - 0.948 * settle
                    - 0.231 * hit
                    - 0.042 * j * salute
                    - 0.128 * bow,
                )
                @ Q(Y, -(j - 2) * s * (0.039 + 0.119 * lift - 0.082 * settle)),
            )


bake(rig, tuple(counts.values()), pose)
