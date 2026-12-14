"""Marshal Vesk • The Unreported. Blender 4.3 -- model.glb."""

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
    "Marshal Vesk",
    bpy.data.armatures.new("March Deserters"),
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
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.191, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.218, 0, 1.656))
    elbow = V((s * 0.296, -0.041, 1.285))
    wrist = V((-0.346, -0.226, 1.122)) if s < 0 else V((0.375, -0.203, 1.112))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")
    post = V((s * 0.121, 0.14, 1.75))
    joint(f"Banner.{s}", post, post + 0.46 * Z, "Chest")
    joint(f"Rags.{s}", post + 0.4 * Z, post + 0.4 * Z + 0.32 * Y, f"Banner.{s}")
    joint(f"Wake.{s}", post, post + 0.28 * s * X, "Chest")
pole = arms[-1][2] + F * 0.08
shield = arms[1][2] + F * 0.121
joint("Seal", shield, shield - Z * 0.38, "Hand.1")
joint("Writ", pole, pole + Z * 0.45, "Hand.-1")
joint("Chain", chest, chest - 0.23 * Z, "Root")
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


vellum = mesh.front = finish("Vacant rolls", (0.69, 0.564, 0.446), 0.06, 0.79)
worn = finish("Torn selvage", (0.348, 0.251, 0.19), 0.11)
iron = finish("Blued iron", (0.067, 0.057, 0.058), 0.78, 0.37)
steel = finish("Chafed edges", (0.255, 0.212, 0.18), 0.71, 0.35)
wax = finish("Unbroken seal", (0.211, 0.029, 0.017), 0.32)
light = finish("Last ember", (0.965, 0.172, 0.041), 0.17, 0.29, 3.1)


def rod(a, b, r, w, m, k=10):
    tube(lambda t: a.lerp(b, t), r, w, m, 2, k)


def rim(c, x, y, r, w, m, k=22):
    tube(lambda t: c + x * cos(t * tau) + y * sin(t * tau), r, w, m, k, 6)


def suit(a, b, r, w, m, flare=0.15):
    d = (b - a).normalized()
    x = d.cross(F).normalized()
    y = d.cross(x)

    def pos(u, v):
        return a.lerp(b, u) + (x * cos(v * tau) + y * sin(v * tau)) * r * (
            1
            + flare * cos(pi * u)
            + 0.025 * sin(17 * u + v * 7)
            + 0.028 * cos(14 * pi * v)
        )

    grid(15, 20, lambda u, v: (pos(u, v), w, (u, v)), m)
    for t in (0.025, 0.966):
        tube(lambda v: pos(t, v), 0.006, w, bronze, 24)
        tube(lambda v: pos(abs(t - 0.064), v), 0.0026, w, steel, 24)
        for j in range(6):
            bead(pos(t, j / 6), 0.007, w, wax)
    for j in range(3):
        tube(lambda u: pos(u, 0.25 + j * 0.327), 0.004, w, iron, 18)
        for i in range(6):
            bead(pos((i + 0.5) / 6, 0.25 + j * 0.327), 0.0036, w, gold)
    if m == vellum:
        for j in range(28):
            u, v = rand(0.02, 0.93), rand(0, 1)
            rod(
                pos(u, v),
                pos(u + rand(0.01, 0.07), v + 0.005),
                rand(0.0006, 0.0022),
                w,
                worn,
                4,
            )


def seal(c, w, r):
    oval(c, X * r, Y * r * 0.47, Z * r, wax, w)
    rim(c + F * r * 0.412, X * r * 0.74, Z * r * 0.74, r * 0.086, w, bronze)
    rod(
        c + F * r * 0.51 - Z * r * 0.49,
        c + F * r * 0.51 + Z * r * 0.49,
        r * 0.098,
        w,
        gold,
    )


def chain(fn, n, w, width=0.012):
    for i in range(n):
        t = (i + 0.5) / n
        dp = fn(t + 0.5 / n) - fn(t - 0.5 / n)
        ortho = dp.cross(Y if i % 2 else X + 0.27 * F).normalized()
        rim(fn(t), dp * 0.748, width * ortho, 0.0037, w, steel if i % 4 else bronze, 10)


for s in sides:
    for joints, top, bot, r in [
        (legs, "Thigh", "Shin", 0.052),
        (arms, "Arm", "Forearm", 0.036),
    ]:
        a, k, h = joints[s]
        for start, end, label in [(a, k, top), (k, h, bot)]:
            w = group(f"{label}.{s}")
            rod(start, end, r * 0.664, w, iron)
            mid = start.lerp(end, 0.51)
            for j, (x, y) in enumerate(((start, mid), (mid, end))):
                suit(
                    x.lerp(y, 0.045),
                    x.lerp(y, 0.94),
                    r * (1 - 0.14 * j),
                    w,
                    iron if label == "Shin" and not j else vellum,
                )
                seal(x.lerp(y, 0.09) + F * r, w, r * 0.31)
        w = group(f"{bot}.{s}")
        oval(k, X * r * 1.21, Y * r * 1.26, Z * r * 1.6, iron, w)
        for i in range(3):
            rim(k + (i - 1) * Z * r * 0.48, X * r * 1.23, Y * r * 1.29, 0.004, w, steel)
        seal(k + F * r * 1.26, w, r * 0.55)
    w = group(f"Foot.{s}")
    h = legs[s][-1]
    for i in range(7):
        t = i / 6
        c = h + F * (0.04 * i - 0.014) + Z * (-0.02 - 0.036 * sin(t * 2.41))
        oval(
            c,
            X * (0.062 - 0.028 * t * t),
            Y * 0.061,
            Z * (c.z - 0.0023 - 0.016 * t**4),
            iron,
            w,
        )
        rim(
            c,
            X * (0.063 - 0.028 * t * t),
            Z * (c.z - 0.0023 - 0.016 * t**4),
            0.003,
            w,
            steel,
        )
    w = group(f"Hand.{s}")
    c = arms[s][-1]
    oval(c + F * 0.046, X * 0.042, Y * 0.071, Z * 0.047, iron, w)
    for i in range(4):
        q = c + F * 0.078 + Z * (i - 1.5) * 0.021
        for j in range(4):
            a, b = (
                q + s * X * 0.045 * cos(jj * 0.903) + F * 0.045 * sin(jj * 0.903)
                for jj in (j, j + 1)
            )
            rod(a, b, 0.011, w, iron)
            oval(a, X * 0.012, Y * 0.013, Z * 0.012, steel, w, 8, 5)
    rod(c - s * 0.032 * X + 0.021 * Z, c + F * 0.104 + 0.026 * Z, 0.016, w, steel)
    w = group("Chest")
    a = arms[s][0]
    oval(a, X * 0.092, Y * 0.106, Z * 0.11, iron, w)
    for i in range(3):
        rim(
            a + Z * (0.023 * i - 0.02),
            X * 0.094,
            Y * 0.107,
            0.006,
            w,
            steel if i != 1 else bronze,
        )
    for j in range(6):
        v = tau * j / 6
        tube(
            lambda t: a
            + (X * 0.093 * cos(v) + Y * 0.107 * sin(v)) * cos(1.5 * t)
            + Z * 0.111 * sin(1.5 * t),
            0.004,
            w,
            steel,
            10,
        )
    seal(a + F * 0.108, w, 0.022)
    # Hollow waist, two written rails hang over the void.
    rail = legs[s][0]
    suit(rail, a, 0.044, w, vellum)
    suit(a, head - 0.065 * Z, 0.059, w, vellum)
    rod(rail, root, 0.039, group("Root"), iron)
    chain(
        lambda t: rail.lerp(a, t) + F * (0.063 + 0.014 * sin(t * 9)) - s * X * 0.049,
        22,
        w,
    )
    chain(lambda t: rail.lerp(head, t) + F * 0.072 + X * s * 0.035 * cos(8 * t), 26, w)
    chain(
        lambda t: rail.lerp(root, t) + F * 0.079 - Z * 0.188 * sin(t * pi),
        14,
        group("Chain"),
    )
rod(head - 0.234 * Z, head + 0.057 * Z, 0.047, group("Chest"), jet)
suit(head - 0.256 * Z, head - 0.11 * Z, 0.055, group("Chest"), vellum)
seal(head - 0.247 * Z + F * 0.058, group("Chest"), 0.032)
w = group("Head")
c = head + Z * 0.096 + F * 0.049
oval(c + Z * 0.037, X * 0.108, Y * 0.12, Z * 0.141, iron, w, 32, 18)


def visor(u, v):
    a = v * tau
    return (
        c
        + (X * 0.108 * sin(a) + F * 0.123 * cos(a))
        * (1 - 0.18 * u * u + 0.012 * cos(16 * a))
        + Z * (0.089 - 0.204 * u - 0.032 * u * cos(a))
    )


grid(24, 48, lambda u, v: (visor(u, v), w, (u, v)), iron, True)
for u in (0.038, 0.085, 0.36, 0.52, 0.947, 1):
    tube(lambda v: visor(u, v), 0.0052, w, steel if u != 0.947 else bronze, 48)
for j in range(16):
    v = j / 16
    tube(lambda u: visor(u, v), 0.0035, w, steel, 16)
    for t in (0.122, 0.89):
        bead(visor(t, v), 0.0062, w, bronze)
    if j % 2 == 0:
        tube(
            lambda t: c
            + 0.04 * Z
            + (X * 0.109 * sin(v * tau) + F * 0.122 * cos(v * tau)) * cos(1.56 * t)
            + Z * 0.143 * sin(1.56 * t),
            0.005,
            w,
            steel,
            15,
        )
for j in range(-4, 5):
    v = j * 0.036
    tube(lambda u: visor(0.385 + u * 0.113, v), 0.009, w, jet)
    if abs(j) in (1, 2):
        tube(lambda u: visor(0.407 + u * 0.068, v) + 0.008 * F, 0.0046, w, light)
for s in sides:
    a = V((s * 0.121, 0.14, 1.75))
    p = a + Z * 0.588
    w = group(f"Banner.{s}")
    rod(a - Z * 0.41, p, 0.015, w, iron)
    for j in range(11):
        rim(a + Z * (j * 0.088 - 0.328), X * 0.017, Y * 0.017, 0.003, w, bronze)
    oval(p, 0.034 * X, 0.034 * Y, 0.039 * Z, bronze, w)
    rod(p, p + Z * 0.142, lambda u: 0.036 * (1 - u) + 0.001, w, steel, 6)

    def rag(u, v):
        return (
            p
            + Y * (u * (0.42 - 0.107 * v + 0.049 * sin(16 * v) + 0.018 * cos(53 * v)))
            + s * X * (0.035 * sin(8 * u + 3 * v) + u * (0.252 + 0.171 * v + 0.083 * s))
            + Z
            * (-0.037 - v * 0.394 - (0.29 + 0.148 * s) * u * u + 0.034 * sin(8 * u + v))
        )

    rw = group(f"Rags.{s}")
    grid(
        34,
        55,
        lambda u, v: (rag(u, v), mix(f"Banner.{s}", f"Rags.{s}", ease(u * 3)), (u, v)),
        vellum,
        s < 0,
    )
    for t in (0, 0.51, 1):
        tube(
            lambda u: rag(u, t),
            0.006,
            lambda u: mix(f"Banner.{s}", f"Rags.{s}", ease(3 * u)),
            iron,
            44,
        )
    tube(lambda v: rag(1, v), 0.005, rw, worn, 72)
    for j in range(17):
        t = rand(0, 1)
        rod(
            rag(0.96, t),
            rag(1, t) + Y * rand(0.007, 0.09) - Z * 0.046,
            0.0017,
            rw,
            worn,
            4,
        )
    # Twin trains of fetters echo the circular vacancy behind the standard.
    for j in range(3):
        chain(
            lambda t: p
            + Y * (0.12 * sin(pi * t) + 0.086 * j)
            + X * s * ((0.56 + j * 0.097 - 0.073 * s) * sin(pi * t) - 0.08 * t)
            - Z * (1.15 * t + 0.134 * j * t - 0.115 * s * t - 0.083 * sin(2 * pi * t)),
            51,
            group(f"Wake.{s}"),
            0.014,
        )
    rod(a, arms[s][0], 0.03, group("Chest"), iron)
chain(
    lambda t: V((0.242 * t - 0.121, 0.14, 2.323 - 0.08 * sin(pi * t))),
    12,
    group("Chest"),
)
w = group("Writ")
rod(pole - 0.184 * Z, pole + 0.296 * Z, 0.018, w, iron)
for j in range(12):
    rim(pole + Z * (j * 0.036 - 0.166), X * 0.02, Y * 0.02, 0.003, w, bronze)
for s in sides:
    rod(pole + Z * 0.218, pole + Z * 0.292 + s * 0.056 * X, 0.009, w, steel)
    rod(
        pole + Z * 0.292 + s * 0.056 * X,
        pole + 0.489 * Z,
        lambda u: 0.017 * (1 - u) + 0.001,
        w,
        iron,
    )
rod(pole + 0.201 * Z, pole + 0.489 * Z, lambda u: 0.026 * (1 - u) + 0.001, w, steel, 6)
seal(pole + 0.258 * Z + 0.02 * F, w, 0.022)
w = group("Seal")


def kite(u, v):
    return (
        shield
        + X * (v - 0.5) * 0.449 * (1 - u**1.54)
        + Z * (0.27 - 0.787 * u - 0.121 * (2 * v - 1) ** 2 * (1 - u))
        + F * (0.045 + 0.095 * sin(pi * v) * (1 - u**2))
    )


grid(42, 36, lambda u, v: (kite(u, v), w, (u, v)), iron)
for v in (0, 0.042, 0.5, 0.958, 1):
    tube(lambda u: kite(u, v), 0.008, w, steel, 36)
    for i in range(19):
        bead(kite(i / 19, v), 0.006, w, bronze)
for t in (0, 0.042, 0.312):
    tube(lambda v: kite(t, v), 0.008, w, steel, 36)
for s in sides:
    tube(lambda u: kite(u, 0.5 + 0.409 * sin(tau * u) * s), 0.003, w, bronze, 46)
seal(kite(0.313, 0.5), w, 0.062)
rod(shield, kite(0.312, 0.5), 0.029, w, iron)
mesh.finish("An empty return")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 100, b / 100, c / 100, d / 100)

    step = float(name == "Move")
    brace = cue(3, 19, 24, 53)
    lift = cue(9, 26, 34, 56)
    show = cue(33, 52, 55, 84)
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
            - 0.179 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.174 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    turn = Q(
        Z,
        0.049 * breath
        + 0.126 * step * sin(p)
        + -0.447 * brace
        + 0.492 * show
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
        Q(Y, -0.278 - 0.23 * brace + 0.285 * show + 0.17 * search)
        @ Q(Z, -0.18 * breath - 0.411 * salute - 0.086 * step + 0.13 * hit)
        @ Q(X, 0.054 + 0.08 * cos(p) - 0.17 * show - 0.29 * hit + 0.417 * bow),
    )
    key(
        "Chain",
        Q(X, -0.114 - 0.15 * breath - 0.521 * step - 0.247 * show + 0.154 * hit)
        @ Q(Y, 0.121 * sin(2 * p)),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Banner.{s}",
            Q(
                Y,
                s
                * (
                    0.018 + 0.033 * breath + 0.132 * brace - 0.028 * show + 0.057 * step
                ),
            ),
        )
        key(
            f"Rags.{s}",
            Q(
                X,
                0.19 * sin(2 * p + s)
                + 0.205 * step
                + 0.313 * brace
                - 0.351 * show
                + 0.444 * hit,
            )
            @ Q(Z, s * 0.145 * cos(p)),
        )
        key(
            f"Wake.{s}",
            Q(
                X,
                -0.06 + 0.049 * sin(p + s) + 0.167 * brace - 0.161 * show + 0.13 * step,
            )
            @ Q(
                Y,
                -s * (0.027 * cos(2 * p) + 0.12 * brace - 0.048 * show + 0.11 * salute),
            ),
        )
        start = chest + offset + turn @ (a - chest)
        if s < 0:
            target = (
                h
                + offset
                + F
                * (
                    0.061
                    + 0.062 * breath
                    + 0.129 * step * sin(p)
                    - 0.173 * brace
                    + 0.52 * show
                    - 0.085 * hit
                )
                + X * (-0.076 * brace + 0.351 * show - 0.166 * salute)
                + Z
                * (
                    0.081
                    + 0.032 * cos(p)
                    + 0.497 * brace
                    + 0.566 * show
                    + 0.867 * salute
                    - 0.205 * bow
                )
            )
            rotation = Q(
                Y,
                -0.129 - 0.596 * brace + 0.321 * show - 0.454 * salute + 0.073 * breath,
            ) @ Q(
                X,
                0.21
                + 0.158 * step
                + 1.317 * show
                - 0.375 * brace
                + 0.299 * hit
                + 0.173 * bow,
            )
        else:
            target = (
                h
                + offset
                + F
                * (
                    0.109
                    - 0.03 * breath
                    - 0.118 * step * sin(p)
                    + 0.331 * brace
                    - 0.247 * show
                    + 0.17 * hit
                )
                + X * (-0.163 * brace + 0.182 * show - 0.171 * salute)
                + Z
                * (
                    0.111
                    + 0.026 * breath
                    + 0.237 * brace
                    + 0.047 * show
                    + 0.136 * salute
                    - 0.11 * bow
                )
            )
            rotation = Q(Z, 0.463 + 0.103 * breath + 0.74 * show - 0.297 * brace) @ Q(
                X, 0.087 * step + 0.212 * hit - 0.229 * bow
            )
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.611 + Y * 0.34 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h - offset)
    key(
        "Writ",
        Q(
            X,
            0.089 * sin(p) + 0.091 * show - 0.171 * brace + 0.152 * step + 0.119 * bow,
        ),
    )
    key(
        "Seal",
        Q(
            Y,
            0.095 * cos(p) + 0.181 * step + 0.318 * show - 0.254 * brace + 0.181 * hit,
        ),
    )


bake(rig, tuple(counts.values()), pose)
