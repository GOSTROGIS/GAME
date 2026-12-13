"""Jamb Lizard. Each brass registration plate is seated on the moving skin."""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    paint,
    material,
    group,
    mix,
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(2159)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/jamb_lizard.png"
h.front = scale = paint("Ochre skin", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.641


def ink(label, col, r=0.48, m=0.0, glow=0.0, alpha=1):
    a = material(label, col)
    a.metallic = m
    a.roughness = r
    if glow or alpha < 1:
        a.use_nodes = True
        b = a.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = m
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = glow
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            a.surface_render_method = "BLENDED"
    return a


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


arm = bpy.data.armatures.new("The threshold")
rig = h.rig = bpy.data.objects.new("Jamb Lizard", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
from harbor_mesh import solve

plates = layer("Engraved addresses", 0.41, 0.57)
brass = ink("Brass hinges", (0.48, 0.255, 0.067), 0.34, 0.73)
gold = ink("Gilt pin", (0.79, 0.477, 0.143), 0.29, 0.62)
bronze = ink("Dark seams", (0.136, 0.072, 0.016), 0.54, 0.38)
pale = ink("Throat", (0.371, 0.202, 0.082))
hide = ink("Hide", (0.254, 0.102, 0.032))
crease = ink("Umber", (0.082, 0.028, 0.008))
pupil = ink("Jet", (0.009, 0.003, 0.001), 0.17)
iris = ink("Topaz", (0.79, 0.232, 0.011), 0.26, 0.11, 0.16)
glint = ink("Catchlight", (0.97, 0.87, 0.64), 0.15, 0.03, 0.52)
patina = ink("Patina", (0.043, 0.104, 0.087), 0.63, 0.25)
neck = V((0, -0.475, 0.239))
joint("Head", neck, neck + F * 0.37, "Root")
joint("Jaw", neck - Z * 0.016, neck - Z * 0.063 + F * 0.34, "Head")
legs = {}
for s in sides:
    for front in (False, True):
        label = ("Front" if front else "Rear") + f".{s}"
        u = 1 if front else -1
        a = V((s * 0.192, -u * 0.286, 0.222))
        k = V((s * 0.51, -u * 0.124, 0.299))
        ankle = V((s * 0.634, -u * 0.421, 0.048))
        legs[label] = (a, k, ankle, s, u)
        joint(label, a, k, "Root")
        joint(label + ".Shin", k, ankle, label)
        joint(label + ".Palm", ankle, ankle + F * 0.08, label + ".Shin")
        for i in range(4):
            joint(label + f".Toe.{i}", ankle, ankle + F * 0.16, label + ".Palm")
for s in sides:
    e = neck + V((s * 0.161, -0.217, 0.063))
    joint("Lid." + str(s), e, e + F * 0.052, "Head")
N = 22
step = 0.171


def tail(i):
    return V((0, 0.43 + i * step, 0.232))


for i in range(N):
    joint(f"Tail.{i}", tail(i), tail(i + 1), f"Tail.{i-1}" if i else "Root")
h.sculpt()
body = group("Root")
skull = group("Head")


def patch(x, y):
    return x / 1024, 1 - y / 1536


# Coordinates run from nose towards the tip. Each row seats its rivets
# against the same transverse section, including on the flexing tail.
def section(y):
    if y < -0.49:
        r, q, z = profile(
            [
                (0.005, 0.008, 0.213),
                (0.096, 0.052, 0.215),
                (0.151, 0.079, 0.224),
                (0.195, 0.094, 0.246),
                (0.185, 0.102, 0.256),
                (0.136, 0.089, 0.243),
            ],
            max(0, (y + 1.032) / 0.542),
        )
    elif y < 0.43:
        r, q, z = profile(
            [
                (0.136, 0.089, 0.243),
                (0.221, 0.095, 0.235),
                (0.25, 0.112, 0.227),
                (0.291, 0.116, 0.222),
                (0.29, 0.108, 0.224),
                (0.224, 0.102, 0.23),
                (0.153, 0.09, 0.232),
            ],
            (y + 0.49) / 0.92,
        )
    else:
        t = min(1, (y - 0.43) / (N * step))
        r = 0.151 * (1 - t) ** 1.42 + 0.002
        q = 0.088 * (1 - t) ** 1.06 + 0.002
        z = 0.232
    return r, q, z


def skin(y, a, lift=0):
    r, q, z = section(y)
    return V(((r + lift) * sin(a), y, z + (q + lift) * cos(a)))


def bind(y):
    if y < -0.43:
        return mix("Head", "Root", ease((y + 0.56) / 0.13))
    if y < 0.385:
        return body
    t = max(-1, min(N - 1, (y - 0.43) / step))
    i = int(t // 1)
    return mix(f"Tail.{i}" if i >= 0 else "Root", f"Tail.{min(i+1,N-1)}", ease(t - i))


def wrap(t, v):
    y = -1.032 + (1.462 + N * step) * t
    return (
        skin(y, v * tau),
        bind(y),
        patch(301 + 58 * sin(v * tau), 729 + 87 * cos(t * 65)),
    )


grid(244, 48, wrap, scale)


def tile(y, dy, a, da, kind):
    size = min(dy, section(y)[0] * da)
    if size < 0.003:
        return
    color = brass if kind % 3 else gold
    # Four quadrants from the crest of the painted back.
    tx, ty = [(536, 834), (457, 784), (499, 892), (552, 935)][kind % 4]

    def point(u, v, level):
        d = y + (u - 0.5) * dy
        theta = a + (v - 0.5) * da
        return skin(d, theta, level * size), bind(d)

    def face(u, v):
        bevel = min(1, 8 * min(u, 1 - u, v, 1 - v))
        p, w = point(u, v, 0.017 + 0.071 * bevel)
        return (
            p,
            w,
            patch(
                tx + (v - 0.5) * 58 + (u - 0.5) * 36,
                ty - (u - 0.5) * 48 + (v - 0.5) * 34,
            ),
        )

    grid(6, 6, face, plates)
    for side in range(4):

        def edge(t):
            u, v = [(t, 0.06), (t, 0.94), (0.06, t), (0.94, t)][side]
            return point(0.058 + 0.884 * u, 0.058 + 0.884 * v, 0.089)

        tube(lambda t: edge(t)[0], size * 0.016, lambda t: edge(t)[1], color, 6, 4)
    if size > 0.028:
        for u in (0.12, 0.88):
            for v in (0.12, 0.88):
                p, w = point(u, v, 0.091)
                bead(p, size * 0.032, w, gold, 6)


for j in range(13):
    y = -0.847 + j * 0.098
    n = 3 if j < 4 else 5 if j in (4, 5, 11, 12) else 7
    for k in range(n):
        tile(
            y,
            0.095,
            (k - (n - 1) / 2) * (1.42 if j < 4 else 2.73) / n,
            (1.34 if j < 4 else 2.59) / n,
            j * 7 + k,
        )
for j in range(N):
    y = 0.43 + (j + 0.5) * step
    n = 5 if j < 3 else 3 if j < 11 else 1
    for k in range(n):
        tile(y, step * 0.977, (k - (n - 1) / 2) * 2.7 / n, 2.56 / n, j + k)
for s in sides:
    e = neck + V((s * 0.161, -0.217, 0.063))
    D = V((s * 0.81, -0.53, 0.266)).normalized()
    A = V((s * 0.53, 0.81, 0)).normalized()
    B = D.cross(A) * s
    oval(e - D * 0.013, A * 0.081, B * 0.075, D * 0.055, crease, skull, 28, 19)
    oval(e, A * 0.066, B * 0.059, D * 0.052, iris, skull, 34, 22)
    for j in range(56):
        a = j * tau / 56

        def spoke(t):
            r = 0.015 + t * 0.034
            return (
                e
                + A * cos(a) * r
                + B * sin(a) * r
                + D * (0.053 * sqrt(1 - (r / 0.062) ** 2))
            )

        tube(spoke, rf(0.0006, 0.00143), skull, rng.choice([gold, bronze, hide]), 7, 4)
    oval(e + D * 0.046, A * 0.009, B * 0.038, D * 0.009, pupil, skull, 19, 14)
    bead(e + D * 0.054 + B * 0.018 - A * 0.013, 0.006, skull, glint)
    bead(e + D * 0.054 + B * 0.013 - A * 0.022, 0.0029, skull, glint)
    for side in (-1, 1):

        def rim(t):
            return (
                e
                + A * 0.075 * cos(pi * t)
                + side * B * 0.051 * sin(pi * t)
                + D * (0.013 + 0.016 * sin(pi * t))
            )

        tube(rim, lambda t: 0.008 + 0.005 * sin(pi * t), skull, hide, 24, 9)
        for j in range(23):
            p = rim((j + 0.4) / 23) + D * 0.015
            oval(p, A * 0.0048, B * 0.004, D * 0.003, pale, skull, 7, 5)

    def lid(t, v):
        a = pi * t
        b = 1.43 - 0.64 * v
        return (
            e + A * 0.068 * cos(a) + sin(a) * (D * 0.059 * cos(b) + B * 0.061 * sin(b)),
            group(f"Lid.{s}"),
            (0, 0),
        )

    grid(22, 9, lid, hide, s > 0)
    nostril = skin(-0.964, s * 0.83)
    oval(nostril, X * 0.013, Y * 0.019, Z * 0.012, crease, skull, 17, 10)
    oval(nostril + Z * 0.008, X * 0.009, Y * 0.013, Z * 0.007, pupil, skull)
    tube(
        lambda t: skin(-1.028 + 0.446 * t, s * (1.69 + 0.197 * sin(t * pi)), 0.001),
        0.004,
        skull,
        crease,
        22,
        6,
    )
    for j in range(102):
        y = rf(-0.937, -0.57)
        a = s * rf(0.8, 1.63)
        p = skin(y, a)
        if (p - e).length < 0.09:
            continue
        r = rf(0.003, 0.011)
        oval(
            p,
            X * r * 0.55,
            Y * r,
            Z * r * 0.71,
            rng.choice([hide, pale, bronze]),
            skull,
            6,
            4,
        )


# Taper the lower mandible to the same cross sections as the upper lip.
def chin(u, v):
    y = -1.032 + 0.49 * u
    r, q, z = section(y)
    a = v * tau
    f = sin(pi * u) ** 0.42
    return (
        V((r * 0.976 * sin(a), y, z - q * (0.552 - 0.29 * cos(a)) - 0.019 * f)),
        group("Jaw"),
        (0, 0),
    )


grid(36, 40, chin, pale)
for s in sides:

    def lips(t):
        y = -1.026 + 0.461 * t
        r, q, z = section(y)
        return V((s * 0.96 * r, y, z - 0.36 * q))

    tube(lips, lambda t: 0.005 * sin(pi * t) + 0.0006, group("Jaw"), bronze, 29, 6)
    for j in range(24):
        p = lips((j + 0.5) / 24)
        oval(p - Z * 0.006, X * 0.004, Y * 0.008, Z * 0.005, pale, group("Jaw"), 8, 4)


# Wet lining visible as the lower jaw opens.
def palate(t, v):
    y = -1.025 + t * 0.48
    r, q, z = section(y)
    return (
        V((r * (v - 0.5) * 1.82, y, z - q * 0.391 - 0.006 * sin(v * pi))),
        group("Jaw"),
        (0, 0),
    )


grid(24, 15, palate, crease)
tube(
    lambda t: neck + V((0.008 * sin(t * pi), -0.11 - 0.32 * t, -0.042 + 0.014 * t)),
    lambda t: 0.021 - 0.015 * t,
    group("Jaw"),
    hide,
    21,
    9,
)
for label, (a, k, b, s, u) in legs.items():
    upper = group(label)
    shin = group(label + ".Shin")
    palm = group(label + ".Palm")
    for i, (start, end, w) in enumerate(((a, k, upper), (k, b, shin))):

        def limb(t):
            return start.lerp(end, t) + Z * 0.019 * sin(t * pi)

        tube(
            limb,
            lambda t: (0.061 - 0.026 * t + 0.017 * sin(t * pi)) * (1 - 0.18 * i),
            w,
            scale,
            22,
            15,
            lambda t, v: patch(232 + 45 * sin(tau * v), 920 + 81 * t),
        )
        # Flat keeled scales follow the changing cross-section of the legs.
        axis = (end - start).normalized()
        side = axis.cross(Z).normalized()
        ridge = side.cross(axis)

        def thickness(t):
            return (0.061 - 0.026 * t + 0.017 * sin(t * pi)) * (1 - 0.18 * i)

        for j in range(17):
            x = 0.041 + 0.054 * j
            tangent = (limb(x + 0.002) - limb(x - 0.002)).normalized()
            outward = side.cross(tangent)
            for hrow in range(6):
                theta = (hrow - 2.5 + 0.5 * (j % 2)) * 0.42
                n = outward * cos(theta) + side * sin(theta)
                p = limb(x) + n * (thickness(x) - 0.001)
                oval(
                    p,
                    tangent * 0.011,
                    n.cross(tangent) * thickness(x) * 0.222,
                    n * 0.0038,
                    rng.choice([hide, hide, pale, bronze]),
                    w,
                    7,
                    4,
                )
        # Shallow transverse folds above the hinges break up the cylinder.
        for j in range(4):
            t = 0.81 + 0.037 * j
            c = limb(t)
            r = thickness(t)
            tube(
                lambda v: c
                + r * (side * cos(v * tau) + ridge * sin(v * tau))
                + axis * (0.004 * sin(v * 12)),
                0.0024,
                w,
                hide,
                20,
                5,
            )
    bead(k, 0.054, shin, hide, 17)
    oval(b, X * 0.068, Y * 0.066, Z * 0.036, hide, palm, 16, 10)
    tips = []
    for i in range(4):
        w = group(label + f".Toe.{i}")
        angle = 0.446 + (i - 1.5) * 0.56 + (1 - u) * 0.41
        d = V((s * sin(angle), -cos(angle), 0))
        side = Z.cross(d)
        end = b + d * (0.201 + 0.043 * sin(i * pi / 3)) - Z * 0.0325
        tips.append((end, w))
        tube(
            lambda t: b.lerp(end, t) + Z * 0.008 * sin(t * pi),
            lambda t: 0.022 - 0.011 * t,
            w,
            hide,
            12,
            8,
        )
        for q in (0.31, 0.68, 0.86):
            p = b.lerp(end, q) + Z * 0.008 * sin(q * pi)
            tube(
                lambda t: p + d * (t - 0.5) * 0.028,
                lambda t: 0.018 + 0.002 * cos(t * tau),
                w,
                brass,
                7,
                10,
            )
            bead(p + Z * 0.018, 0.0046, w, gold)
        oval(end, d * 0.039, side * 0.023, Z * 0.015, bronze, w, 14, 9)
        oval(end + Z * 0.009, d * 0.036, side * 0.019, Z * 0.009, brass, w, 14, 8)
        ring(end + Z * 0.012, d * 0.032, side * 0.017, 0.002, w, gold, 15, 4)
    for (l, lw), (r, rw) in zip(tips, tips[1:]):

        def web(t, v):
            p = b.lerp(l.lerp(r, v), t * (0.83 - 0.17 * sin(pi * v)))
            return (
                p + Z * 0.01 * sin(pi * t),
                mix(lw[0][0], rw[0][0], v),
                patch(183 + 45 * v, 1134 + 32 * t),
            )

        grid(10, 12, web, scale, s > 0)
h.finish("Every address")


def pose(name, t, p, key, beat):
    def at(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    walk = name == "Move"
    air = sin(p) * (name == "Idle")
    dart = at(19, 37, 43, 61)
    lift = at(7, 32, 46, 63)
    dodge = beat("Hit", 0, 0.21, 0.27, 1)
    sniff = beat("Idle", 0.23, 0.39, 0.51, 0.77)
    call = beat("Victory", 0.08, 0.29, 0.55, 0.89)
    fade = beat("Yield", 0.13, 0.63)
    shift = V(
        (
            0.027 * sin(p) * walk + 0.043 * dodge,
            0,
            0.009 * air + 0.016 * sin(2 * p) * walk + 0.027 * call - 0.067 * fade,
        )
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(
            Z,
            0.13 * sniff
            - 0.11 * dodge
            + 0.19 * lift
            - 0.25 * fade
            + 0.07 * sin(p) * walk,
        )
        @ Q(X, 0.115 * lift - 0.172 * call + 0.105 * fade - 0.038 * air),
    )
    key("Jaw", Q(X, 0.08 * sniff + 0.19 * dodge + 0.27 * call + 0.13 * dart))
    for s in sides:
        blink = (
            beat("Idle", 0.672, 0.69, 0.703, 0.726) + fade + dodge + at(40, 42, 44, 47)
        )
        key(f"Lid.{s}", Q(Y * 0.81 + X * s * 0.53, s * 1.55 * blink))
    for label, (a, k, b, s, u) in legs.items():
        phase = p + (pi if u * s < 0 else 0)
        dy = walk * 0.112 * cos(phase)
        up = 0.085 * walk * max(0, sin(phase)) ** 2
        target = b + V((s * (0.018 * lift + 0.053 * fade), dy, up))
        ro, lo, slide = solve(a, k, b, a + shift, target, k - a)
        key(label, ro, slide)
        key(label + ".Shin", ro.inverted() @ lo)
        key(label + ".Palm", lo.inverted() @ Q(Z, s * (0.053 * lift + 0.118 * fade)))
        for i in range(4):
            turn = at(4 + i * 4, 12 + i * 4, 46 + i, 66 + i)
            key(label + f".Toe.{i}", Q(Z, s * (0.27 * turn + 0.11 * up * 10)))
    prior = Q()
    for i in range(N):
        v = i / (N - 1)
        snap = at(15 + v * 15, 33 + 8 * v, 43 + 3 * v, 68 + 6 * v)
        spare = at(10, 24, 25, 39)
        rest = (
            1.47 * sin(v * 6.2)
            + 0.29
            + 0.113 * sin(p - v * 6.8) * air
            + 0.41 * sin(p - v * 5.3) * walk
        )
        rest += (
            0.26 * dodge * sin(v * 4.5)
            + 0.44 * sin(2 * p - v * 7) * call
            - 0.67 * fade * sin(v * 4)
        )
        bearing = 0.22 + 0.43 * i if i < 7 else pi + 0.316484
        yaw = rest * (1 - snap) + bearing * snap - 0.51 * spare * v
        pitch = (0.108 * cos(7 * v) + 0.092 * call * sin(p - v * 4)) * (
            1 - snap
        ) + snap * (0.24 if i < 5 else 0.013)
        overall = Q(Z, -yaw) @ Q(X, pitch)
        key(f"Tail.{i}", prior.inverted() @ overall)
        prior = overall


bake(rig, (99, 32, 76, 19, 81, 69), pose)
