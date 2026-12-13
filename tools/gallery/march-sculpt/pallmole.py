"""Pall Mole · The shroud beneath the floor.
blender -b -t 1 -P pallmole.py -- /tmp/pall_mole/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos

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
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(1601)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/pall_mole.png"
h.front = scale = paint("Tunnel fur", art)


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


tar = ink("Bitumen", (0.017, 0.011, 0.006), 0.315)
black = ink("Maw", (0.008, 0.003, 0.001))
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 600, 1 - v / 900


arm = bpy.data.armatures.new("Stolen span")
rig = h.rig = bpy.data.objects.new("Pall Mole", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
from harbor_mesh import solve


def P(x, d, z):
    return X * x + F * d + Z * z


velvet = layer("Velvet gloves", 0.82, 0.018)
horn = layer("Digging claws", 0.38, 0.108)
shroud = layer("Funeral linen", 0.865, 0)
script = layer("Coffin lettering", 0.532, 0.036)
skin = layer("Muzzle skin", 0.469, 0.038)
rootfur = ink("Warm undercoat", (0.169, 0.114, 0.081), 0.881)
tipfur = ink("Pale guard hairs", (0.413, 0.334, 0.269), 0.858)
guard = ink("Dark guard hairs", (0.039, 0.022, 0.018), 0.766)
pink = ink("Nose rays", (0.329, 0.137, 0.079), 0.354)
rose = ink("Sensitive ridges", (0.573, 0.286, 0.197), 0.271)
ear = ink("Eye fold", (0.146, 0.077, 0.049), 0.584)
pale = ink("Linen weft", (0.494, 0.371, 0.239), 0.804)
rim = ink("Horn lamellae", (0.321, 0.179, 0.107), 0.463)
pearl = ink("Worn ivory", (0.769, 0.566, 0.354), 0.341)
axis = P(0, -0.417, 0.534)
chest = P(0, 0.196, 0.632)
face = P(0, 0.361, 0.789)
nose = P(0, 1.297, 0.452)
root.head = axis
root.tail = axis + Z * 0.241
joint("Chest", chest, face, "Root")
joint("Head", face, nose, "Chest")
joint("Snout", nose, nose + F * 0.083, "Head")
joint("Chin", face - Z * 0.157, nose - Z * 0.119, "Head")
joint("Tail", P(0, -0.883, 0.434), P(0, -1.18, 0.273), "Root")
rays = {}
for i in range(11):
    v = tau * i / 11
    r = X * sin(v) + Z * cos(v)
    p = nose + F * 0.022 + r * 0.029
    rays[i] = (p, r)
    joint("Ray." + str(i), p, p + r * 0.082, "Snout")
limbs = {}
hands = {}
rows = {}
for s in sides:
    for fore in (True, False):
        n = ("Arm" if fore else "Leg") + f".{s}"
        if fore:
            a, b, c = (
                P(s * 0.314, 0.205, 0.572),
                P(s * 0.683, 0.231, 0.318),
                P(s * 0.672, 0.796, 0.184),
            )
        else:
            a, b, c = (
                P(s * 0.269, -0.557, 0.507),
                P(s * 0.508, -0.762, 0.257),
                P(s * 0.429, -0.593, 0.082),
            )
        limbs[n] = (a, b, c, s, fore)
        joint(n, a, b, "Chest" if fore else "Root")
        joint(n + ".Lower", b, c, n)
        joint(n + ".Foot", c, c + F * 0.151, n + ".Lower")
        if fore:
            for i in range(-2, 3):
                p = c + P(s * i * 0.091, 0.218 - 0.019 * i * i, 0.011 - 0.009 * i * i)
                hands[s, i] = p
                joint(f"Digit.{s}.{i}", p, p + F * 0.174, n + ".Foot")
    joint(
        f"Lid.{s}",
        face + P(s * 0.301, 0.541, -0.103),
        face + P(s * 0.321, 0.552, -0.137),
        "Head",
    )
    # The halves of the winding sheet part along a frayed central seam.
    for i in range(6):
        label = f"Selvedge.{s}.{i}"
        p = P(s * 0.069, 0.282 + 0.239 * i, 0.035)
        rows[label] = p, s, i
        joint(label, p, p + F * 0.111, "Root")
h.sculpt()
root_w = group("Root")
head_w = group("Head")


def lock(p, d, w, r, m):
    a = d.orthogonal().normalized()
    b = d.normalized().cross(a)
    k = rf(0, tau)

    def shape(t, v):
        base = p + d * t + a * r * (0.22 * sin(t * 5 + k) + 0.55 * sin(t * 3))
        p1 = base + r * (1 - 0.984 * t) * (a * cos(v * tau) + b * 0.58 * sin(v * tau))
        return p1, w, uv(137 + 14 * cos(tau * v), 191 + t * 42)

    grid(4, 4, shape, m)


# Humped back with a paler saddle. A layer of fine locks breaks into
# larger tufts over the rump, where the wool changes direction.
spine = [
    (-1.01, 0.51, 0.004, 0.024),
    (-0.913, 0.511, 0.278, 0.286),
    (-0.681, 0.526, 0.422, 0.407),
    (-0.317, 0.541, 0.481, 0.498),
    (0.033, 0.587, 0.483, 0.513),
    (0.233, 0.658, 0.397, 0.458),
    (0.414, 0.744, 0.301, 0.343),
    (0.547, 0.77, 0.044, 0.087),
]


def back(t, v):
    d, z, r, b = profile(spine, t)
    return P(
        r * sin(v), d, z + b * cos(v) + 0.116 * ease((-cos(v) - 0.464) / 0.471)
    ), h.mix("Root", "Chest", ease((d + 0.481) / 0.702))


def pelt(t, v):
    p, w = back(t, tau * v)
    return p, w, uv(98 + 60 * t + 24 * cos(v * tau), 258 - 109 * t + 27 * sin(v * tau))


grid(68, 44, pelt, scale, True)
for i in range(1541):
    t, v = rf(0.077, 0.945), rf(-2.119, 2.119)
    p, w = back(t, v)
    n = X * sin(v) + Z * cos(v)
    d = P(0.037 * sin(v), -rf(0.086, 0.179), 0.026 * cos(v) - 0.063 * abs(sin(v)))
    lock(
        p - n * 0.016,
        d + n * 0.027,
        w,
        rf(0.009, 0.037),
        tipfur if i % 21 == 0 else rootfur if i % 7 == 0 else scale,
    )


def stump(t):
    return P(0.141 * t * t, -0.876 - 0.308 * t, 0.454 - 0.247 * t + 0.043 * sin(t * 5))


tube(
    stump,
    lambda t: 0.067 * (1 - 0.819 * t),
    group("Tail"),
    skin,
    31,
    12,
    lambda t, v: uv(409 + 26 * v, 476 + 32 * t),
)
for i in range(17):
    t = i / 18
    q = stump(t)
    r = 0.066 * (1 - 0.819 * t)
    ring(q, X * r, Z * r, 0.003, group("Tail"), ear, 9, 4)
# The upper half of the flattened skull is projected from the painted
# inscription. Each station follows the local baseline and paper width.
skull = [
    (0.282, 0.797, 0.187, 0.209, 239, 158, 46),
    (0.426, 0.813, 0.328, 0.297, 261, 187, 68),
    (0.587, 0.797, 0.381, 0.306, 284, 231, 87),
    (0.769, 0.739, 0.383, 0.289, 315, 279, 103),
    (0.924, 0.648, 0.337, 0.247, 344, 342, 92),
    (1.061, 0.546, 0.268, 0.209, 372, 399, 71),
    (1.191, 0.487, 0.174, 0.147, 396, 451, 45),
    (1.268, 0.465, 0.111, 0.091, 414, 489, 27),
    (1.312, 0.454, 0.041, 0.048, 419, 517, 17),
]


def mask(t, v):
    d, z, r, b, cx, cy, width = profile(skull, t)
    a = v * 1.21
    f = sin(a)
    p = P(r * f, d, z + b * cos(a))
    u = cx + f * width
    return p, head_w, uv(u, cy - f * width * 0.186 + v * v * 11)


grid(102, 74, lambda t, v: mask(t, 2 * v - 1), script, True)


def cheek(t, v):
    d, z, r, b, *_ = profile(skull, t)
    a = 1.21 + v * (tau - 2.42)
    p = P(r * sin(a), d, z + b * cos(a))
    return p, head_w, uv(311 + 85 * t + 8 * sin(a), 451 + 53 * t - 18 * cos(a))


grid(58, 52, cheek, skin, True)
for s in sides:
    for j in range(132):
        t = rf(0.013, 0.758)
        p = mask(t, s * rf(0.929, 1))[0]
        lock(
            p,
            P(0.014 * s, -rf(0.024, 0.091), rf(-0.033, 0.033)),
            head_w,
            0.009,
            rootfur if j % 4 else tipfur,
        )
    q = face + P(s * 0.305, 0.557, -0.143)
    n = (X * s + F * 0.437 + Z * 0.089).normalized()
    e = Z.cross(n)
    oval(q, e * 0.071, n * 0.041, Z * 0.053, skin, head_w, 20, 12, uv(302, 442))
    oval(q + n * 0.021, e * 0.044, n * 0.031, Z * 0.036, ear, head_w, 17, 11)
    oval(q + n * 0.042, e * 0.028, n * 0.019, Z * 0.026, black, head_w, 21, 13)
    bead(q + n * 0.061 + Z * 0.007 + e * 0.009, 0.0048, head_w, sun)
    for j in sides:
        tube(
            lambda t: q
            + n * 0.045
            + e * 0.037 * cos(pi * t)
            + Z * j * 0.027 * sin(pi * t),
            lambda t: 0.004 + 0.005 * sin(pi * t),
            group(f"Lid.{s}") if j > 0 else head_w,
            ear,
            19,
            6,
        )
    # Fine sensory hairs fan out from the cheeks.
    for j in range(31):
        t = rf(0.731, 0.967)
        p = cheek(t, (0.077 if s > 0 else 0.923) + rf(-0.084, 0.098))[0]
        d = P(s * rf(0.135, 0.353), rf(0.072, 0.244), rf(-0.081, 0.077))
        tube(
            lambda t: p + t * d + Z * 0.081 * sin(t * pi),
            lambda t: 0.0021 * (1 - 0.961 * t),
            head_w,
            tipfur,
            11,
            3,
        )
        bead(p, 0.005, head_w, ear, 5)
oval(P(0, 1.079, 0.418), X * 0.199, Y * 0.168, Z * 0.076, black, head_w)
w = group("Chin")
oval(P(0, 1.056, 0.388), X * 0.211, Y * 0.181, Z * 0.082, skin, w, 26, 15, uv(386, 512))
arc(
    [P(-0.165, 1.118, 0.398), P(0, 1.239, 0.402), P(0.165, 1.118, 0.398)],
    0.011,
    w,
    ear,
    21,
)
w = group("Snout")
oval(nose, X * 0.098, Y * 0.051, Z * 0.081, pink, w, 24, 15)
for s in sides:
    p = nose + P(0.013 * s, 0.051, 0)
    oval(p, X * 0.008, Y * 0.007, Z * 0.014, black, w)
for i, (p, r) in rays.items():
    w = group(f"Ray.{i}")
    k = 0.098 if i % 2 else 0.073

    def ray(t):
        return p + r * k * t + F * (0.049 * t + 0.014 * sin(pi * t))

    tube(
        ray,
        lambda t: (0.018 + 0.005 * sin(5 * t)) * (1 - 0.9 * t**1.87),
        w,
        pink,
        14,
        9,
    )
    tube(
        lambda t: ray(t) + F * 0.017 * (1 - 0.966 * t * t),
        lambda t: 0.004 * (1 - 0.981 * t),
        w,
        rose,
        11,
        4,
    )
# A digging paw has five separately flexing, long curved nail sheaths.
for n, (a, b, c, s, fore) in limbs.items():
    upper, lower, foot = map(group, (n, n + ".Lower", n + ".Foot"))
    radius = 0.225 if fore else 0.171
    tube(
        lambda t: a.lerp(b, t),
        lambda t: radius * (0.842 + 0.219 * sin(pi * t)),
        upper,
        scale,
        22,
        22,
        lambda t, v: uv(112 + 35 * cos(tau * v), 283 + 68 * t),
    )
    oval(a, X * radius, Y * radius, Z * radius, scale, upper, 21, 17, uv(119, 259))
    oval(
        b,
        X * radius * 0.947,
        Y * radius,
        Z * radius * 0.963,
        velvet if fore else scale,
        lower,
        22,
        17,
        uv(149, 481 if fore else 302),
    )

    def cuff(t):
        return b.lerp(c, t) + Z * 0.046 * sin(pi * t)

    def girth(t):
        return (0.189 if fore else 0.119) * (1 - 0.29 * t + 0.12 * sin(8 * t))

    tube(
        cuff,
        girth,
        lower,
        velvet if fore else scale,
        37,
        23,
        lambda t, v: uv(
            149 + 39 * cos(tau * v), 432 + 117 * t if fore else 279 + 39 * t
        ),
    )
    for i in range(206 if fore else 117):
        v = rf(-2.343, 2.343)
        t = rf(0, 1)
        normal = X * sin(v) + Z * cos(v)
        q = cuff(t) + normal * (girth(t) - 0.013)
        lock(
            q,
            normal * 0.039 + F * rf(0.037, 0.112),
            lower,
            rf(0.006, 0.018),
            guard if fore else rootfur,
        )
    # A dark cuff spills up the back of the elbow, interleaved with the pale shoulder coat.
    if fore:
        for i in range(157):
            t, v = rf(0.683, 0.981), rf(0, tau)
            normal = Y * sin(v) + Z * cos(v)
            q = a.lerp(b, t) + normal * rf(0.161, 0.201)
            lock(
                q,
                P(s * 0.093, 0.047, -0.046) + normal * 0.056,
                upper,
                rf(0.011, 0.029),
                guard if i % 7 else rootfur,
            )
    for i in range(156):
        t, v = rf(0.029, 0.996), rf(0, tau)
        normal = Y * sin(v) + Z * cos(v)
        lock(
            a.lerp(b, t) + normal * (0.184 if fore else 0.131),
            P(s * 0.093, -0.013, -0.039 if fore else -0.014)
            + normal * (0.056 if fore else 0.022),
            upper,
            rf(0.007, 0.023),
            scale if i % 5 else tipfur,
        )
    if not fore:
        oval(
            c + F * 0.077,
            X * 0.124,
            Y * 0.139,
            Z * 0.0816,
            skin,
            foot,
            20,
            14,
            uv(383, 494),
        )
        for j in range(-2, 3):
            p = c + P(0.044 * j, 0.156 - 0.012 * j * j, -0.022)
            oval(p, X * 0.028, Y * 0.069, Z * 0.039, skin, foot, 11, 8, uv(393, 482))
            tube(
                lambda t: p + P(0.006 * j * t, 0.102 * t, -0.052 * t * t),
                lambda t: 0.017 * (1 - 0.961 * t),
                foot,
                horn,
                11,
                7,
                lambda t, v: uv(191 + 8 * v, 699 + 39 * t),
            )
        continue
    oval(
        c + F * 0.097,
        X * 0.221,
        Y * 0.213,
        Z * 0.151,
        velvet,
        foot,
        27,
        17,
        uv(186, 607),
    )
    for i in range(-2, 3):
        p = hands[s, i]
        w = group(f"Digit.{s}.{i}")
        oval(p, X * 0.063, Y * 0.146, Z * 0.086, velvet, w, 17, 13, uv(193, 649))

        def nail(t):
            return p + P(
                i * s * 0.037 * t,
                0.072 + (0.309 - 0.014 * i * i) * t,
                0.014 + 0.032 * sin(t * pi) - (0.19 - 0.009 * i * i) * t * t,
            )

        def width(t):
            return 0.049 * (1 - 0.964 * t**1.49) * (1 + 0.048 * sin(t * 37))

        tube(
            nail,
            width,
            w,
            horn,
            27,
            13,
            lambda t, v: uv(214 + 19 * t + 8 * sin(v * tau), 685 + 65 * t),
        )
        for j in range(4):
            t = 0.087 + j * 0.061
            ring(nail(t), X * width(t), Z * width(t), 0.002, w, rim, 13, 4)
        tube(
            lambda t: nail(t) + Z * width(t) * 0.971,
            lambda t: 0.0032 * (1 - 0.891 * t),
            w,
            pearl,
            14,
            3,
        )
        for j in range(14):
            q = p + P(rf(-0.035, 0.035), rf(-0.058, 0.048), 0.063)
            lock(q, F * 0.042 + Z * 0.024, w, 0.011, guard)
# Two continuous lengths of burial linen. Each hem is picked apart into
# single warp ends. The wave travels down the cloth and tears the seam.
for s in sides:

    def weave(t, v):
        q = 5 * t
        i = min(4, int(q))
        w = h.mix(f"Selvedge.{s}.{i}", f"Selvedge.{s}.{i+1}", q - i)
        x = s * (0.009 + v * 0.306 + 0.017 * sin(21 * t) + 0.009 * cos(57 * t) * v)
        d = 0.282 + 1.195 * t + 0.068 * sin(39 * v) * t**12
        z = (
            0.038
            + 0.012 * sin(29 * v + 6 * t)
            + 0.009 * cos(19 * t + 13 * v)
            + 0.007 * cos(31 * t)
        )
        return P(x, d, z), w, uv(123 + 19 * v + 7 * sin(7 * t), 231 + 77 * t)

    grid(46, 38, weave, shroud, s > 0)
    for j in range(13):
        v = rf(0, 1)
        tube(
            lambda t: weave(t, v)[0] + Z * 0.003,
            0.0017,
            lambda t: weave(t, v)[1],
            pale,
            39,
            3,
        )
        t = rf(0.17, 0.92)
        v = 0 if j % 2 else 1
        p, w, _ = weave(t, v)
        arc(
            [p, p + P(s * 0.039, 0.028, 0.01), p + P(s * 0.027, 0.103, 0.005)],
            0.0021,
            w,
            pale,
            11,
            3,
        )
    for j in range(32):
        p, w, _ = weave(1, j / 32)
        arc(
            [p, p + P(0.012 * sin(j), 0.043, 0.011), p + F * rf(0.068, 0.186)],
            0.0018,
            w,
            pale,
            8,
            3,
        )
h.finish("The borrowed handspan")
counts = (96, 38, 84, 24, 78, 68)


def pose(name, t, p, key, beat):
    def at(*a):
        return beat("Attack", *(i / 84 for i in a))

    step = sin(p) * (name == "Move")
    breath = sin(p) * (name == "Idle")
    bob = sin(p * 2) * (name == "Move")
    scent = beat("Idle", 0.163, 0.309, 0.593, 0.867)
    blink = beat("Idle", 0.317, 0.348, 0.371, 0.409) + beat(
        "Idle", 0.846, 0.876, 0.889, 0.921
    )
    dig = at(1, 17, 34, 43)
    launch = at(34, 44, 45, 71)
    thrust = at(35, 44, 48, 61)
    drop = at(47, 58, 62, 80)
    shake = beat("Hit", 0.014, 0.238, 0.291, 0.761)
    recoil = beat("Hit", 0.271, 0.533, 0.607, 0.951)
    rear = beat("Victory", 0.039, 0.364, 0.659, 0.94)
    cry = beat("Victory", 0.209, 0.41, 0.586, 0.829)
    sleep = beat("Yield", 0.087, 0.636)
    settle = beat("Yield", 0.41, 0.943)
    drift = P(
        0.031 * step - 0.021 * breath + 0.043 * shake,
        0.109 * launch - 0.033 * dig - 0.071 * shake,
        0.014 * breath + 0.017 * bob - 0.045 * sleep,
    )
    key("Root", shift=drift)
    slide = P(
        0.031 * step - 0.063 * scent - 0.064 * shake + 0.047 * settle,
        0.713 * launch - 0.062 * dig - 0.046 * rear - 0.089 * shake,
        0.018 * breath
        - 0.127 * dig
        + 0.097 * thrust
        - 0.094 * drop
        + 0.177 * rear
        - 0.096 * sleep,
    )
    key("Chest", shift=slide)
    pitch = (
        0.046 * breath
        + 0.037 * bob
        + 0.131 * dig
        - 0.388 * thrust
        + 0.096 * drop
        - 0.333 * rear
        + 0.27 * shake
        - 0.107 * recoil
        + 0.114 * sleep
    )
    head = (
        Q(
            Z,
            -0.291 * scent
            + 0.081 * step
            + 0.176 * shake
            - 0.153 * recoil
            + 0.287 * settle
            + 0.047 * cry * sin(5 * p),
        )
        @ Q(Y, 0.098 * scent + 0.067 * step + 0.156 * sleep)
        @ Q(X, pitch)
    )
    key("Head", head)
    key(
        "Snout",
        Q(
            X,
            0.104 * breath
            - 0.171 * scent
            - 0.222 * thrust
            + 0.117 * dig
            + 0.114 * cry
            + 0.093 * shake,
        )
        @ Q(Z, 0.173 * sin(3 * p) * (1 - sleep)),
    )
    key(
        "Chin",
        Q(
            X,
            0.037 * breath
            + 0.039 * step
            + 0.243 * thrust
            + 0.153 * shake
            + 0.369 * cry
            - 0.031 * sleep,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.27 * breath
            - 0.417 * step
            - 0.25 * dig
            + 0.45 * launch
            - 0.294 * shake
            + 0.51 * rear
            - 0.371 * sleep,
        ),
    )
    for i in rays:
        pulse = sin(4 * p + i * tau / 11)
        key(
            f"Ray.{i}",
            Q(
                F.cross(rays[i][1]),
                0.241 * pulse * (1 - sleep)
                + 0.363 * dig
                - 0.317 * thrust
                + 0.294 * sleep
                + 0.162 * scent
                - 0.204 * cry,
            ),
        )
    for s in sides:
        key(f"Lid.{s}", shift=-Z * 0.032 * (blink + shake + sleep))
    delta = drift + slide
    for n, (a, b, c, s, fore) in limbs.items():
        g = (t + (s > 0) * 0.5 + fore * 0.5) % 1
        stride = (0.127 if fore else 0.087) * (name == "Move")
        stride *= 1 - 2 * ease(g / 0.411) if g < 0.411 else 2 * (g - 0.411) / 0.589 - 1
        lift = 0.112 * sin(pi * min(1, g / 0.411)) * (name == "Move")
        if fore:
            scoop = at(1, 9, 10, 19) if s < 0 else at(10, 18, 20, 29)
            rake = at(29, 37, 41, 53)
            plant = at(47, 54, 61, 73)
            furl = 0.151 * rear * (1 + 0.53 * s * cos(p * 3))
            lift += 0.137 * scoop + 0.179 * rake + 0.051 * shake + furl
            offset = P(
                s * (0.088 * dig + 0.204 * rake + 0.072 * settle + 0.041 * rear),
                stride
                + 0.698 * launch
                - 0.127 * dig
                + 0.102 * scoop
                + 0.072 * plant
                - 0.114 * rear,
                lift,
            )
            normal = P(s, 0.013, 0.123)
            shift = delta
        else:
            offset = P(s * 0.037 * settle, stride, lift * 0.566)
            normal = P(s * 0.67, -1, -0.041)
            shift = drift
        u, v, d = solve(a, b, c, a + shift, c + offset, normal)
        key(n, u, d)
        key(n + ".Lower", u.inverted() @ v)
        hand = Q(
            Z,
            s
            * (
                0.088 * step + 0.117 * shake + 0.192 * sleep + 0.173 * rake
                if fore
                else 0.062 * step
            ),
        ) @ Q(X, -0.624 * lift)
        key(n + ".Foot", v.inverted() @ hand)
        if fore:
            for i in range(-2, 3):
                key(
                    f"Digit.{s}.{i}",
                    Q(
                        Z,
                        s
                        * i
                        * (0.035 * dig + 0.071 * rake + 0.051 * cry + 0.024 * breath),
                    )
                    @ Q(
                        X,
                        -0.117 * scoop
                        - 0.109 * furl
                        - 0.027 * (1 + cos(i + 3 * p)) * scent
                        - 0.067 * settle,
                    ),
                )
    for label, (q, s, i) in rows.items():
        wave = (
            at(2 + 3 * i, 11 + 3 * i, 14 + 3 * i, 24 + 3 * i)
            if i < 4
            else at(14 + 3 * (i - 4), 25 + 5 * (i - 4), 36, 49)
        )
        gather = at(4, 30, 38, 67)
        split = at(36, 45, 51, 74)
        flutter = split * sin(i * 1.47 + t * 33)
        delta = P(
            s * (0.019 * scent + 0.371 * split * (i / 5) + 0.036 * flutter),
            0.466 * gather * (i / 5) + 0.034 * flutter,
            0.012 * (1 + sin(2 * p + i)) * (name == "Move")
            + 0.756 * wave * (0.26 + 0.74 * i / 5)
            + split * (0.134 + 0.074 * sin(i * 1.78 + p * 4)),
        )
        key(label, shift=delta - drift)


bake(rig, counts, pose)
