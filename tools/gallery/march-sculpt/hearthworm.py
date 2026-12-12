"""Hearthworm of the Ninth Hour. Blender -- model.glb, 24 fps."""

import bpy, sys, random
import numpy as np
from math import sin, cos, pi, tau, exp
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as kiln
from harbor_mesh import (
    P,
    grid,
    oval,
    tube,
    bead,
    material,
    group,
    mix,
    path,
    profile,
    joint,
    solve,
    ink,
    umber,
    bronze,
    oxide,
    iron,
    charcoal,
    seal,
    ease,
    smooth,
)

front = kiln.front = paint(
    "Banked coals",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/hearthworm.png",
)
front.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.684
rig = kiln.rig = bpy.data.objects.new(
    "Ninth Hour", bpy.data.armatures.new("Furnace grub")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = kiln.bones = rig.data.edit_bones
bones.new("Root")
turn = Q(Z, -49 * pi / 180)
R = kiln.R = turn @ X
F = kiln.F = turn @ -Y
sides = (-1, 1)
rng = random.Random(721)
pivot = P(0, 0, 0.84)
skull = P(0, 1.135, 0.832)
kiln.root_at(pivot, skull)
body = group("Root")
face = group("Head")


def uv(x, y):
    return x / 880, 1 - y / 587


def hot(name, rgb, strength):
    m = material(name, rgb)
    m.use_nodes = True
    node = m.node_tree.nodes.get("Principled BSDF")
    node.inputs["Emission Color"].default_value = (*rgb, 1)
    node.inputs["Emission Strength"].default_value = strength
    return m


lava = hot("Fever", (0.819, 0.044, 0.002), 1.659)
glint = hot("Toll", (1, 0.198, 0.021), 2.05)
flare = hot("Cinders", (0.548, 0.024, 0.005), 1.27)
black = material("Clinker", (0.021, 0.014, 0.013))
despair = material("A cold grate", (0.009, 0.003, 0.002))
steel = material("Hob", (0.057, 0.025, 0.017))
steel.metallic = 0.53
steel.roughness = 0.57
ivories = [
    material("Porcelain " + str(i), (0.471 * t, 0.391 * t, 0.32 * t))
    for i, t in enumerate((0.604, 0.666, 0.729, 0.833))
]
# Seven soft rings and the upturned tail, measured from the hearth painting.
spans = [
    (1.52, 0.81, 0.081, 0.098),
    (1.415, 0.827, 0.398, 0.487),
    (1.11, 0.839, 0.606, 0.676),
    (0.61, 0.873, 0.731, 0.81),
    (0.078, 0.863, 0.782, 0.827),
    (-0.49, 0.79, 0.726, 0.754),
    (-0.98, 0.681, 0.639, 0.647),
    (-1.464, 0.554, 0.538, 0.515),
    (-1.965, 0.457, 0.424, 0.409),
    (-2.316, 0.402, 0.352, 0.329),
    (-2.616, 0.388, 0.247, 0.235),
    (-2.887, 0.473, 0.167, 0.158),
    (-3.039, 0.648, 0.11, 0.117),
    (-3.031, 0.805, 0.066, 0.066),
    (-2.865, 0.879, 0.007, 0.007),
]


def center(t):
    d, z, _, _ = profile(spans, t)
    return P(0.32 * ease((t - 0.445) / 0.431), d, z)


def tag(i):
    return ["Head", "Root", "Flank", "Croup", "Tail", "Spine", "Tip"][i]


stations = [0.12, 0.257, 0.394, 0.528, 0.669, 0.81, 0.941]
for i in range(2, len(stations)):
    c = center(stations[i])
    joint(tag(i), c, c + F * 0.12, "Root")
for j in range(5):
    joint(f"Heat.{j}", pivot, pivot + F * 0.12, "Root")
mouth = skull + P(0, 0.389, -0.199)
joint("Maw", mouth, mouth + F * 0.128, "Head")
for s in sides:
    p = mouth + P(s * 0.153, 0.046, -0.012)
    joint(f"Hook.{s}", p, p + F * 0.138, "Maw")
legs = []
for j in range(3):
    for s in sides:
        p = P(
            s * [0.481, 0.66, 0.632][j],
            [1.016, 0.314, -0.392][j],
            [0.623, 0.601, 0.509][j],
        )
        k = p + P(s * [0.284, 0.31, 0.306][j], [0.156, 0.041, -0.101][j], -0.093)
        h = P(s * [0.88, 1.082, 1.045][j], [1.347, 0.38, -0.639][j], 0.143)
        n = f"Leg.{j}.{s}"
        joint(n, p, k, "Root")
        joint(n + ".Shin", k, h, n)
        joint(n + ".Foot", h, h + Z * 0.114, n + ".Shin")
        legs.append((n, p, k, h, j, s))
kiln.sculpt()


def weights(t):
    for i in range(6):
        if t <= stations[i + 1]:
            return mix(
                tag(i),
                tag(i + 1),
                ease((t - stations[i]) / (stations[i + 1] - stations[i])),
            )
    return group("Tip")


def surface(t, b, relief=0):
    _, _, x, z = profile(spans, t)
    c = center(t)
    ax = (center(min(1, t + 0.0001)) - center(max(0, t - 0.0001))).normalized()
    up = R.cross(ax).normalized()
    # Shallow seams between the fleshy rings. Reduce the folds beneath each tile.
    phase = t * 14 + 0.051 * cos(b * 3) + 0.087 * sin(b * 2 + t * 17)
    n = 0.973 - 0.107 * exp(-((sin(pi * (phase + 0.416)) / 0.366) ** 2))
    n += (
        0.018 * sin(13 * b + t * 80)
        + 0.017 * cos(9 * b - t * 52)
        + 0.012 * cos(t * 181 + 6 * b)
    ) * max(0.1, 1 - abs(b) / 2.3)
    return c + R * ((x * n + relief) * sin(b)) + up * ((z * n + relief) * cos(b))


def husk(t, v):
    b = (v - 0.5) * tau
    pix = (260 + 104 * sin(t * 21) + 21 * sin(5 * b), 186 + 64 * sin(b * 2.7 + t * 37))
    return surface(t, b), weights(t), uv(*pix)


grid(172, 64, husk, front)
# Smoky pustules, broken scutes and cracks scattered through the clinker.
for _ in range(216):
    t = rng.uniform(0.08, 0.797)
    b = rng.uniform(-1.24, 1.24)
    p = surface(t, b)
    r = rng.uniform(0.008, 0.042) * (1 - t * 0.59)
    oval(
        p,
        R * r,
        -F * r * 1.29,
        Z * r,
        rng.choice([black, umber, charcoal, front, front]),
        weights(t),
        6,
        3,
        uv(308, 202),
    )
for i in range(1, 11):
    for s in sides:
        b0 = rng.uniform(0.038, 0.42)

        def crease(v):
            b = s * (b0 + 0.772 * v)
            return (
                i
                + 0.574
                - 0.05 * cos(b * 3)
                - 0.087 * sin(2 * b + i)
                + 0.009 * sin(v * 47)
            ) / 14, b

        tube(
            lambda v: surface(*crease(v), 0.005),
            lambda v: 0.014 * sin(v * pi) ** 0.48,
            lambda v: weights(crease(v)[0]),
            steel,
            22,
            5,
        )
        for j in range(3):
            a = rng.uniform(0.1, 0.735)
            tube(
                lambda v: surface(*crease(a + 0.112 * v), 0.019),
                lambda v: 0.005 * sin(pi * v),
                lambda v: weights(crease(a + 0.112 * v)[0]),
                flare,
                7,
                4,
            )
# Five strips of glazed refractory tiles. A luminous second skin lifts through
# the crazed porcelain as each row heats. No animated shader state is needed.
for s in sides:
    for j in range(5):
        b0 = 1.249 + 0.371 * j
        for i in range(24):
            t0 = 0.121 + 0.0244 * i + 0.011 * (j % 2)
            if j >= 3 and t0 < 0.176:
                continue
            if t0 > 0.53 and j == 0:
                continue

            def tile(u, v, extra=0):
                t = t0 + 0.0234 * u
                b = s * (b0 + 0.355 * v + 0.025 * sin(31 * t + j))
                edge = min(1, 6 * u, 6 * v, 6 * (1 - u), 6 * (1 - v))
                return (
                    surface(t, b, 0.009 + 0.015 * edge + extra),
                    weights(t),
                    uv(357 + 20 * u, 303 + 10 * v),
                )

            grid(5, 4, tile, rng.choice(ivories + [front] * 2), s < 0)
            if 0.168 < t0 < 0.387:
                # Place moving overlays beneath the leading trunk, clear of the tail flex.
                def glass(u, v):
                    p, _, st = tile(0.107 + 0.786 * u, 0.123 + 0.754 * v, -0.012)
                    return p, group(f"Heat.{j}"), st

                grid(5, 4, glass, lava if i % 4 else glint, s < 0)
            if i < 14:
                tube(
                    lambda u: tile(u, 0.013)[0],
                    0.005,
                    lambda u: tile(u, 0.013)[1],
                    steel,
                    6,
                    4,
                )
                if i < 6 and j in [1, 2, 3]:
                    tube(
                        lambda u: tile(u, 0.002, 0.009)[0],
                        0.0045,
                        lambda u: tile(u, 0.002)[1],
                        glint,
                        7,
                        4,
                    )
            if rng.random() < 0.51:
                v0 = rng.uniform(0.234, 0.767)
                tube(
                    lambda u: tile(0.86 * u, v0 + 0.084 * sin(u * 15), 0.0004)[0],
                    0.002,
                    lambda u: tile(0.86 * u, v0)[1],
                    umber,
                    7,
                    3,
                )
# Six coal limbs. The pads have a fractured, roughly pentagonal cross section.
for n, p, k, h, j, s in legs:
    femur, shin, shoe = [group(n + q) for q in ("", ".Shin", ".Foot")]
    for a, b, w, r in [(p, k, femur, 0.134), (k, h, shin, 0.095)]:
        tube(
            lambda t: a.lerp(b, t),
            lambda t: r * (1 + 0.178 * cos(4 * pi * t) - 0.142 * t),
            w,
            front,
            12,
            11,
            lambda u, v: uv(365 + 47 * u, 386 + 17 * v),
        )
        oval(a, R * r, -F * r, Z * r, black, w, 11, 7)
        direction = (b - a).normalized()
        e = direction.cross(F).normalized()
        f = direction.cross(e)
        for jnt in [0.142, 0.694]:
            tube(
                lambda t: a.lerp(b, jnt)
                + (e * cos(tau * t) + f * sin(tau * t))
                * r
                * (1.0 + 0.072 * cos(t * 27)),
                r * 0.156,
                w,
                steel,
                17,
                6,
            )
        for u in range(6):
            angle = tau * u / 6
            axis = e * cos(angle) + f * sin(angle)
            tube(
                lambda t: a.lerp(b, t)
                + axis * r * (0.91 + 0.18 * cos(4 * pi * t) - 0.11 * t),
                lambda t: r * (0.064 + 0.043 * sin(pi * t)),
                w,
                umber,
                7,
                4,
            )
    oval(h - Z * 0.023, R * 0.176, -F * 0.149, Z * 0.114, black, shoe, 12, 6)
    for z in range(4):
        d = (z - 1.5) / 1.5
        l = 0.212 - 0.058 * d * d + 0.014 * cos(z * 2)
        q = h + P(0.091 * d, 0.032, -0.034)

        def claw(t, v):
            w = (0.075 - 0.013 * t) * (1 + 0.092 * sin(23 * v + z + t))
            return (
                q
                + P(
                    d * t * 0.086 + w * cos(tau * v),
                    l * t - w * 0.61 * sin(tau * v),
                    (0.096 + 0.025 * cos(tau * v)) * (1 - t) - 0.109 * t,
                ),
                shoe,
                uv(341 + 33 * v, 450 + 41 * t),
            )

        start = len(kiln.faces)
        grid(4, 7, claw, front, True)
        kiln.flat.update(range(start, len(kiln.faces)))
        oval(
            q + P(d * 0.054, l * 0.792, -0.052),
            R * 0.057,
            -F * 0.083,
            Z * 0.049,
            black,
            shoe,
            7,
            4,
        )
        tube(lambda t: claw(t * 0.96, 0.636)[0], 0.005, shoe, steel, 6, 4)
        # Close the fractured sole. Small embers glow between adjacent digits.
        end = claw(1, 0)[0] - R * (0.062 * (1 + 0.092 * sin(z + 1)))
        grid(1, 7, lambda t, v: (end.lerp(claw(1, v)[0], t), shoe, (v, t)), black, True)
        if z < 3:
            tube(
                lambda t: claw(0.08 + 0.6 * t, 0.987)[0],
                lambda t: 0.005 * sin(pi * t),
                shoe,
                flare,
                7,
                4,
            )
# Heat behind a bowed iron grille. The margins are sunk into a thick scar.
oval(
    skull + F * 0.061,
    R * 0.594,
    -F * 0.362,
    Z * 0.543,
    front,
    face,
    30,
    19,
    uv(235, 214),
)


def window(x, z):
    return P(
        0.378 * x,
        1.634 - 0.115 * x * x - 0.027 * z * z,
        0.902 + 0.192 * z + 0.024 * (1 - x * x),
    )


def grate(t, v):
    return window(2 * v - 1, 2 * t - 1), face, uv(153 + 141 * v, 334 - 61 * t)


grid(10, 18, grate, front)
for i in range(43):
    x = rng.uniform(-0.92, 0.92)
    z = rng.uniform(-0.963, 0.897)
    r = rng.uniform(0.006, 0.019)
    oval(
        window(x, z) + F * 0.001,
        R * r,
        -F * r * 0.38,
        Z * r * rng.uniform(0.448, 1.6),
        glint if z < -0.591 else rng.choice([flare, flare, lava]),
        face,
        7,
        4,
    )
for i in range(6):
    x = 2 * i / 5 - 1
    tube(
        lambda t: window(x, t * 2 - 1) + F * 0.019,
        lambda t: (0.038 if i in (0, 5) else 0.022) * (0.946 + 0.04 * sin(t * 36)),
        face,
        steel,
        10,
        8,
    )
for s in sides:
    tube(lambda t: window(2 * t - 1, s) + F * 0.028, 0.041, face, steel, 26, 8)
    for i in range(7):
        p = window(i / 3 - 1, s) + F * 0.067
        bead(p, 0.019, face, iron)
        tube(
            lambda t: p + F * 0.016 + P(0.013 * (t - 0.5), 0, 0.011 * (t - 0.5)),
            0.003,
            face,
            ink,
            4,
            4,
        )
    for i in range(2):
        tube(
            lambda t: window(
                s * (1.11 + 0.078 * i + 0.036 * sin(pi * t)), 2.43 * t - 1.24
            )
            - F * (0.009 + 0.026 * i),
            lambda t: 0.045 * (0.91 + 0.084 * sin(36 * t)),
            face,
            front,
            19,
            7,
            lambda t, v: uv(307 + 18 * v, 271 + 62 * t),
        )
for j in range(3):
    tube(
        lambda t: window(2 * t - 1, 1.312 + j * 0.248) - F * (0.013 + 0.042 * j),
        lambda t: 0.052 * (1 - 0.52 * abs(2 * t - 1) + 0.1 * sin(29 * t)),
        face,
        front,
        24,
        8,
        lambda t, v: uv(187 + 97 * t, 209 + 24 * v),
    )
# Funnel mouth, inner palps and two hinged tusks.
maw = group("Maw")
oval(mouth, R * 0.221, -F * 0.134, Z * 0.185, front, maw, 16, 10, uv(239, 372))
oval(mouth + F * 0.121, R * 0.166, -F * 0.046, Z * 0.139, despair, maw, 22, 11)


def rim(a):
    return mouth + P(0.161 * cos(a), 0.128 + 0.014 * sin(8 * a), 0.142 * sin(a))


tube(
    lambda t: rim(t * tau),
    lambda t: 0.045 + 0.006 * sin(t * 94),
    maw,
    front,
    56,
    9,
    lambda t, v: uv(204 + 52 * t, 367 + 19 * v),
)
for j in range(17):
    a = j * tau / 17
    p = rim(a)
    d = P(-cos(a), 0.342, -sin(a))
    tube(
        lambda t: p + 0.096 * d * t + F * 0.048 * sin(pi * t),
        lambda t: 0.029 * (1.04 - t),
        maw,
        bronze if j % 3 else umber,
        8,
        6,
    )
for s in sides:
    w = group(f"Hook.{s}")
    p = mouth + P(0.153 * s, 0.062, -0.007)

    def tusk(t):
        return p + P(
            0.043 * s * sin(pi * t) - 0.061 * s * t * t,
            0.209 * t,
            -0.196 * t + 0.03 * sin(tau * t),
        )

    tube(
        tusk,
        lambda t: 0.081 * (1.035 - t**1.8),
        w,
        front,
        18,
        11,
        lambda t, v: uv(188 + 12 * v, 376 + 59 * t),
    )
    for j in range(4):
        u = 0.173 + j * 0.138
        d = (tusk(u + 0.01) - tusk(u - 0.01)).normalized()
        norm = d.cross(R).normalized()
        tube(
            lambda t: tusk(u)
            + (norm * cos(tau * t) + d.cross(norm) * sin(tau * t))
            * 0.081
            * (1.012 - u**1.8),
            0.007,
            w,
            steel,
            14,
            5,
        )
kiln.finish("Hearthworm")
# At the apex the grate carries the weight previously borne by all six feet.
# Solve floor contact from the actual skin support for each frame of the roll.
names = [b.name for b in rig.data.bones]
rest = np.asarray([(*p, 1) for p in kiln.verts])
pairs = [list(w) + [("Root", 0.0)] for w in kiln.weights]
ids = np.asarray([[names.index(n) for n, _ in pair[:2]] for pair in pairs])
amount = np.asarray([[v for _, v in pair[:2]] for pair in pairs])


def ground():
    transforms = {}
    for bone in rig.pose.bones:
        rest_bone = bone.bone.matrix_local
        d = rest_bone @ bone.matrix_basis @ rest_bone.inverted()
        transforms[bone.name] = transforms[bone.parent.name] @ d if bone.parent else d
    planes = np.asarray([tuple(transforms[n][2]) for n in names])
    return 0.00018 - np.einsum("njk,nk,nj->n", planes[ids], rest, amount).min()


counts = dict(Idle=108, Move=40, Attack=84, Hit=20, Victory=82, Yield=68)


def pose(name, t, phase, key, beat):
    frame = round(counts[name] * t)
    walk = name == "Move"
    idle = name == "Idle"
    wind = beat("Attack", 0.0, 0.358, 0.423, 0.62)
    gather = beat("Attack", 0.321, 0.492, 0.758, 0.942)
    roll = beat("Attack", 0.429, 54 / 84, 54 / 84, 0.951)
    pitch = 1.188 * roll - 0.116 * wind
    launch = 1.497 * roll - 0.146 * wind
    quake = beat("Attack", 0.872, 0.947, 0.952, 1)
    hit = beat("Hit", 0.0, 0.193, 0.238, 0.58)
    ring = beat("Hit", 0.18, 0.537, 0.563, 1)
    win = beat("Victory", 0.02, 0.248, 0.758, 0.976)
    roar = beat("Victory", 0.157, 0.363, 0.409, 0.54) + beat(
        "Victory", 0.46, 0.643, 0.68, 0.828
    )
    fall = beat("Yield", 0.023, 0.844)
    away = beat("Yield", 0.25, 0.986)
    puff = 0.014 * idle * sin(phase) + 0.017 * walk * cos(phase * 2)
    root = Q(R, pitch - 0.074 * hit - 0.073 * win) @ Q(
        F, 0.151 * hit - 0.061 * ring + 0.791 * fall + 0.027 * walk * sin(phase)
    )
    key("Root", root, F * launch)
    # Heat runs up from the lowest course to the back before the roll starts.
    for i in range(5):
        n = f"Heat.{4-i}"
        heat = beat(
            "Attack",
            (0.023 + i * 0.072),
            (0.081 + i * 0.072),
            0.679 + i * 0.036,
            0.783 + i * 0.036,
        )
        heat += beat(
            "Victory",
            0.043 + i * 0.048,
            0.126 + i * 0.048,
            0.638 + i * 0.049,
            0.748 + i * 0.049,
        )
        heat += 0.67 * beat("Hit", 0.026 + i * 0.014, 0.203 + i * 0.013, 0.245, 0.491)
        b = rig.pose.bones[n]
        factor = 0.818 + 0.224 * heat
        b.scale = (factor, 1, factor)
        b.keyframe_insert("scale", frame=frame)
        key(n)
    head = Q(
        R,
        -0.26 * wind
        + 0.131 * gather
        - 0.221 * hit
        - 0.287 * win
        - 0.142 * roar
        + 0.314 * fall
        + 0.031 * idle * sin(phase),
    ) @ Q(Z, 0.094 * idle * sin(phase) + 0.224 * hit - 0.131 * ring + 0.285 * away)
    key(
        "Head",
        head,
        P(
            0.017 * walk * sin(phase),
            -0.108 * hit + 0.056 * ring - 0.088 * fall + 0.056 * wind,
            puff + 0.052 * win - 0.087 * fall + 0.055 * wind,
        ),
    )
    gulp = (
        0.138 * idle * sin(phase * 2)
        + 0.076 * walk * sin(phase * 2)
        + 0.642 * wind
        + 0.86 * roar
        - 0.124 * roll
        + 0.383 * hit
        - 0.139 * fall
    )
    key("Maw", Q(R, -0.201 * gulp), F * (0.034 * gulp - 0.104 * gather))
    for s in sides:
        key(f"Hook.{s}", Q(Z, s * gulp) @ Q(R, 0.207 * gulp - 0.084 * gather))
    # Concertina the taper up the back. Integrate rotations between stations
    # to preserve its length rather than lifting the tip on a straight lever.
    prev = center(stations[1])
    prevq = Q()
    shift = V((0, 0, 0))
    for i in range(2, len(stations)):
        h = (i - 1) / 5
        a = phase - i * 0.783
        bow = (
            2.416 * gather
            + 1.226 * win
            + 0.372 * hit
            + 0.285 * ring
            + 0.227 * wind
            - 0.118 * away
            + 0.138 * quake
        )
        yaw = (
            0.183 * idle * sin(a)
            + 0.282 * walk * sin(a)
            + 0.311 * roar
            + 0.266 * hit
            - 0.27 * away
        )
        q = Q(Z, h * yaw) @ Q(R, h * bow + h * 0.112 * idle * sin(a))
        c = center(stations[i])
        d = c - prev
        shift += prevq.slerp(q, 0.5) @ d - d
        key(
            tag(i),
            q,
            shift
            + P(
                0.024 * walk * sin(a),
                0.063 * walk * cos(a),
                puff + 0.034 * walk * (1 + cos(a)),
            ),
        )
        prevq = q
        prev = c
    for n, p, k, h, j, s in legs:
        swing = (t + j / 3 + 0.5 * (s > 0)) % 1
        u = ease((swing - 0.61) / 0.39)
        foot = h.copy()
        if walk:
            foot += P(
                0.021 * s * sin(pi * u),
                0.146 - 0.292 * min(1, swing / 0.61) + 0.292 * u,
                0.116 * sin(pi * u),
            )
        tuck = gather * (1 - 0.124 * j)
        foot += P(
            -s * (0.14 * tuck - 0.094 * fall),
            -0.135 * tuck * (1 - j),
            0.347 * tuck + 0.072 * fall + 0.065 * wind * (j == 0),
        )
        foot += Z * (0.164 * roar * (j == 0) + 0.074 * ring * (j == 2))
        if walk:
            foot = pivot + root.inverted() @ (foot - pivot)
        a, b, extra = solve(p, k, h, p, foot, k - p)
        key(n, a, extra)
        key(n + ".Shin", a.inverted() @ b)
        key(
            n + ".Foot",
            b.inverted()
            @ (root.inverted() if walk else Q())
            @ Q(R, 0.693 * tuck + 0.571 * away),
        )
    key("Root", root, F * launch + Z * ground())


bake(rig, tuple(counts.values()), pose)
