"""Slag Foreman • The tenth mould. Blender 4.3 -- model.glb."""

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
    "Slag Foreman",
    bpy.data.armatures.new("Cinderward"),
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
head = V((0, -0.011, 1.921))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.194, 0, 1.05))
    knee = V((s * 0.242, -0.051, 0.578))
    ankle = V((s * 0.273, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.353, 0, 1.656))
    elbow = V((s * 0.444, -0.041, 1.285))
    wrist = V((-0.47, -0.226, 1.08)) if s < 0 else V((0.495, -0.203, 1.08))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")
    joint(f"Clamp.{s}", wrist, wrist - 0.211 * Z, f"Hand.{s}")
    joint(f"Tongs.{s}", arms[-1][2] - 0.257 * Z, arms[-1][2] - 0.49 * Z, "Clamp.-1")
center = V((0, 0.323, 1.511))
joint("Dial", center, center + 0.27 * Z, "Chest")


def radial(a):
    return Z * cos(a) + X * sin(a)


for j in range(12):
    n = radial((j - 1) * tau / 12)
    joint(f"Tile.{j}", center + 0.789 * n, center + 0.938 * n, "Dial")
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


def chain(fn, n, w, width=0.012):
    for i in range(n):
        t = (i + 0.5) / n
        dp = fn(t + 0.5 / n) - fn(t - 0.5 / n)
        ortho = dp.cross(Y if i % 2 else X + 0.27 * F).normalized()
        rim(fn(t), dp * 0.748, width * ortho, 0.0037, w, steel if i % 4 else bronze, 10)


import numpy as np


def scale(name, hot):
    # Two nearest grains in a tileable jittered field determine the crack width.
    dim = 256
    u, v = np.mgrid[:dim, :dim] / dim
    gen = np.random.default_rng(711 + hot)
    d0 = d1 = np.full_like(u, 2)
    for a, b in gen.random((86, 2)):
        du, dv = (u - a + 0.5) % 1 - 0.5, (v - b + 0.5) % 1 - 0.5
        d = du**2 + dv**2
        d1 = np.minimum(np.maximum(d0, d), d1)
        d0 = np.minimum(d0, d)
    grain = gen.random(u.shape)
    crack = np.exp(-357 * np.sqrt(np.maximum(d1, 0)) + 357 * np.sqrt(d0))
    fleck = np.clip(
        0.83 * grain**7 + 0.32 * np.sin(21 * u + 14 * v) + crack * 2.1, 0, 1
    )
    base = (
        np.array([0.209, 0.166, 0.141])
        * (0.49 + grain * 0.42 + fleck * 0.94)[..., None]
    )
    heat = (crack * 0.96 + fleck**4 * 0.45 + 0.029 * grain) * hot
    rgb = np.clip(base + heat[..., None] * [1, 0.266, 0.023], 0, 1)
    m = finish(name, (0.113, 0.097, 0.072), 0.64, 0.394)
    m.use_nodes = True
    tree = m.node_tree
    bs = tree.nodes["Principled BSDF"]
    for pin, data in [
        ("Base Color", rgb),
        ("Emission Color", np.clip(heat[..., None] * [1, 0.354, 0.027], 0, 1)),
    ]:
        if pin.startswith("Emission"):
            if hot == 0:
                continue
            bs.inputs["Emission Strength"].default_value = 2.1
        texture = tree.nodes.new("ShaderNodeTexImage")
        pic = bpy.data.images.new(name + pin, width=dim, height=dim)
        pic.pixels.foreach_set(
            np.dstack((data, np.ones_like(u))).astype("float32").ravel()
        )
        pic.pack()
        texture.image = pic
        tree.links.new(texture.outputs["Color"], bs.inputs[pin])
    return m


iron = mesh.front = scale("Flaking clinker", 0)
heat = scale("Cherry scale", 1)
fire = scale("White fracture", 2)
steel = finish("Oxidised rim", (0.196, 0.148, 0.117), 0.79, 0.382)
ember = finish("Peephole", (1, 0.198, 0.006), 0.26, 0.4, 4)


def rivet(c, w):
    oval(c, X * 0.012, Y * 0.012, Z * 0.012, bronze, w, 7, 4)


def collar(a, b, r, t, w, m=iron, ribs=10):
    z = (b - a).normalized()
    x = F.cross(z).normalized()
    y = z.cross(x)

    def shell(u, v):
        return a.lerp(b, u) + (x * cos(tau * v) + y * sin(tau * v)) * (
            (r * (1 - u) + t * u)
            * (0.969 + 0.044 * sin(pi * u) + 0.008 * cos(13 * tau * v))
        )

    grid(12, 28, lambda u, v: (shell(u, v), w, (u, v * 3)), m)
    for u in (0, 1):
        tube(lambda v: shell(u, v), 0.009, w, steel, 28)
        oval(
            a.lerp(b, u),
            x * (t if u else r),
            y * (t if u else r),
            z * 0.012,
            iron,
            w,
            20,
            5,
        )
    for i in range(ribs):
        v = i / ribs
        tube(lambda u: shell(u, v), 0.006, w, steel, 7)
        for u in (0.12, 0.88):
            rivet(shell(u, v), w)


def plate(at, w, m, n=12):
    grid(n, n, lambda u, v: (at(u, v), w, (u, v)), m)
    grid(n, n, lambda u, v: (at(u, v) - 0.017 * F, w, (u, v)), iron, True)
    for t in (0, 1):
        for fn in (lambda u: at(t, u), lambda u: at(u, t)):
            tube(fn, 0.009, w, steel, n)
            tube(lambda u: fn(u) - F * 0.014, 0.01, w, iron, n)
    for u in (0.088, 0.912):
        for v in (0.091, 0.909):
            rivet(at(u, v), w)


w = group("Chest")
collar(chest - Z * 0.129, chest + Z * 0.483, 0.202, 0.284, w, heat, 15)
collar(chest + 0.441 * Z, head + 0.032 * Z, 0.396, 0.15, w, iron, 26)
for j in range(6):
    z = chest + Z * (0.454 + j * 0.038)
    r = 0.385 - j * 0.033
    rim(z, X * r, Y * r, 0.014, w, steel, 32)
for d in (0.012, 0.225, 0.431):
    r = 0.238 + d * 0.121
    collar(chest + Z * (d - 0.032), chest + Z * (d + 0.03), r, r, w, iron, 18)
collar(root - 0.113 * Z, root + 0.139 * Z, 0.253, 0.25, group("Root"), heat, 14)
for s in sides:
    for j in range(2):
        chain(
            lambda t: arms[s][0].lerp(legs[s][0], t)
            + X * s * 0.114 * sin(pi * t)
            + F * (j - 0.5) * 0.289,
            22,
            w,
            0.02,
        )
    for parts, names, r in [
        (arms, ["Arm", "Forearm"], 0.089),
        (legs, ["Thigh", "Shin"], 0.145),
    ]:
        a, k, h = parts[s]
        for i, (a0, b0) in enumerate(((a, k), (k, h))):
            wt = group(f"{names[i]}.{s}")
            collar(a0, b0, r, r * 0.87, wt, heat, 10)
            for j in range(3):
                p = j / 3
                collar(
                    a0.lerp(b0, p),
                    a0.lerp(b0, p + 0.262),
                    r * 1.11,
                    r * 1.07,
                    wt,
                    iron,
                    7,
                )
            oval(a0, X * r * 1.1, Y * r * 1.1, Z * r * 1.12, iron, wt)
        rim(k, X * r * 1.13, Y * r * 1.13, 0.014, wt, steel)
    h = legs[s][-1]
    wt = group(f"Foot.{s}")
    for j in range(3):
        for i in range(5):
            c = h + F * (0.084 * i - 0.049) + X * 0.088 * (j - 1)
            ht = 0.102 + 0.071 * exp(-0.29 * i * i)

            def foot(u, v):
                a = v * tau
                return (
                    c
                    + (2 * u - 1) * 0.05 * F
                    + X * 0.047 * np.sign(cos(a)) * abs(cos(a)) ** 0.26
                    + Z
                    * (ht * (1 + np.sign(sin(a)) * abs(sin(a)) ** 0.26) - c.z + 0.00031)
                )

            grid(4, 24, lambda u, v: (foot(u, v), wt, (u, v)), iron)
            oval(c + F * 0.051 + Z * (ht - c.z), X * 0.046, Y * 0.008, Z * ht, iron, wt)
            tube(lambda v: foot(0.81, v) + Z * 0.006, 0.006, wt, steel, 24)
    wt = group(f"Clamp.{s}")
    c = arms[s][-1]
    collar(c - 0.216 * Z, c + 0.048 * Z, 0.087, 0.092, wt)
    oval(c - 0.248 * Z, X * 0.098, Y * 0.073, Z * 0.1, iron, wt)
    rim(c - 0.248 * Z + 0.069 * F, X * 0.066, Z * 0.066, 0.012, wt, steel)
    if s < 0:
        for side in sides:
            q = group(f"Tongs.{side}")
            for k in (0, 1):
                tube(
                    lambda t: c
                    + side * X * (0.021 + 0.069 * sin(0.9 * pi * t))
                    - (0.269 + 0.301 * t) * Z
                    + F * (0.02 * k + 0.084 * t * t),
                    lambda u: 0.032 - 0.023 * u,
                    q,
                    iron,
                    18,
                    8,
                )
    else:
        rod(c - 0.32 * Z - X * 0.146, c - 0.32 * Z + X * 0.146, 0.043, wt, iron)
        for k in range(-1, 2):
            tube(
                lambda t: c
                - 0.321 * Z
                + X * 0.116 * k
                - 0.229 * t * Z
                + 0.091 * t * t * F,
                lambda u: 0.039 - 0.014 * u,
                wt,
                iron,
                12,
                6,
            )
w = group("Head")
c = head + Z * 0.084
collar(c - Z * 0.144, c - 0.039 * Z, 0.162, 0.153, w, iron, 14)
collar(c + 0.034 * Z, c + 0.151 * Z, 0.151, 0.137, w, iron, 16)
collar(c - 0.051 * Z, c + 0.045 * Z, 0.149, 0.146, w, fire, 9)
for i in range(20):
    n = X * sin(tau * i / 20) + F * cos(tau * i / 20)
    rod(c + n * 0.149 - Z * 0.047, c + n * 0.146 + Z * 0.047, 0.005, w, iron)
    rivet(c + n * 0.154 + 0.059 * Z, w)
for s in sides:
    oval(c + F * 0.126 + X * 0.057 * s, X * 0.032, Y * 0.019, Z * 0.014, ember, w)
for j in range(4):
    rim(
        c + 0.166 * Z, X * (0.035 + j * 0.032), Y * (0.035 + j * 0.032), 0.008, w, steel
    )
for j in range(12):
    angle = (j - 1) * tau / 12
    w = group(f"Tile.{j}")

    def tile(u, v):
        a = angle + 0.395 * (v - 0.5)
        return center + radial(a) * (0.705 + 0.171 * u) + F * 0.024 * sin(pi * u)

    plate(tile, w, iron if j == 2 else fire)
    for t in (0.071, 0.929):
        tube(lambda u: tile(t, u), 0.004, w, bronze, 12)
    chain(
        lambda t: center + radial(angle + 0.1975 + t * (tau / 12 - 0.395)) * 0.789,
        5,
        group("Dial"),
        0.015,
    )
    for k in range(4):
        v = k / 5 + 0.17
        tube(
            lambda u: tile(u, v + 0.015 * sin(u * 17 + j)) + 0.004 * F,
            0.002,
            w,
            iron if j == 2 else ember,
            14,
            5,
        )
mesh.finish("Shift change")
counts = dict(Idle=128, Move=58, Attack=100, Hit=32, Victory=122, Yield=94)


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
        to = h + step * 0.141 * cos(phase) * F + 0.091 * swing**2 * Z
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
        + 0.018 * show
        + 0.227 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.113 * show
        - 0.334 * hit
        + 0.163 * back
        + 0.26 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(Y, -0.148 + 0.148 * show + 0.172 * search)
        @ Q(Z, -0.112 * breath + 0.359 * salute - 0.092 * step - 0.246 * hit)
        @ Q(X, 0.079 + 0.04 * cos(2 * p) - 0.226 * lift - 0.287 * hit + 0.39 * bow),
    )
    # The cool tile indexes over the visor as the two clamps separate.
    key(
        "Dial",
        Q(
            Y,
            0.108 * breath * (1 - show)
            + 0.38 * brace
            - pi / 6 * show
            + 0.16 * step * sin(p)
            + tau * salute
            - 0.43 * hit
            - 0.56 * bow,
        ),
    )
    for j in range(12):
        phase = p * 2 - j * tau / 12
        key(
            f"Tile.{j}",
            Q(
                radial((j - 1) * tau / 12),
                0.119 * sin(phase)
                + 0.143 * step
                + 0.253 * hit
                + 0.51 * bow
                + (0.071 if j == 2 else 0.46) * lift,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + offset + turn @ (a - chest)
        target = (
            h
            + offset
            + X * s * (0.083 + 0.128 * lift + 0.033 * show + 0.143 * salute)
            + F
            * (
                0.112
                + 0.048 * breath
                - s * 0.171 * step * sin(p)
                + 0.442 * show
                + 0.071 * bow
                - 0.15 * hit
            )
            + Z
            * (
                0.161
                + 0.04 * sin(p + s)
                + 0.764 * lift
                + 0.518 * show
                + 0.332 * salute
                - 0.177 * bow
            )
        )
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.004
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.774 + Y * 0.42 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        rot = Q(Y, s * (-0.09 - 0.226 * brace + 0.051 * show + 0.082 * hit)) @ Q(
            X,
            -0.119
            - 0.072 * cos(p)
            - 0.19 * step
            - 2.123 * lift
            - 1.332 * show
            - 0.732 * salute
            + 0.218 * hit
            - 0.241 * bow,
        )
        key(f"Hand.{s}", rot, target - h - offset)
        key(
            f"Clamp.{s}",
            Q(
                Z,
                s
                * (
                    0.073 * cos(p)
                    + 0.204 * brace
                    - 0.33 * show
                    + 0.144 * hit
                    - 0.264 * salute
                ),
            ),
        )
        key(
            f"Tongs.{s}",
            Q(
                Y,
                -s
                * (
                    0.093 + 0.056 * sin(p) + 0.503 * lift + 0.117 * hit + 0.226 * salute
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
