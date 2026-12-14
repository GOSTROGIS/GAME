"""Voice Assessor. The tithe of the last breath in Cinderward.
Blender 4.3.2 -- voiceassessor.py -- voice_assessor/model.glb
"""

import bpy, sys
from math import atan2, sin, cos, pi, tau, sqrt
from pathlib import Path
import random
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    tube,
    path,
    oval,
    joint,
    solve,
    profile,
    ease,
    material,
)

F = -Y
rng = random.Random(770085)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Voice Assessor", bpy.data.armatures.new("Brass on breath")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.003))
chest = V((0, 0.004, 1.267))
head = V((0, -0.037, 1.829))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((s * 0.134, 0.015, 1.055))
    k = V((s * 0.226, -0.119 - s * 0.117, 0.559))
    h = V((s * 0.317, 0.021 - s * 0.188, 0.176))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.167 * F, f"Shin.{s}")
    a = V((0.253 * s, 0.001, 1.648))
    k = V((0.425 * s, -0.075, 1.349))
    h = V((0.541 * s, -0.366, 1.102))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.15 * F, f"Forearm.{s}")
    joint(f"Fringe.{s}", h, h - 0.209 * Z, f"Hand.{s}")
    joint(f"Panel.{s}", legs[s][0], legs[s][0] - 0.692 * Z, "Root")
    joint(
        f"Toll.{s}",
        V((0.128 * s, -0.251, 1.049)),
        V((0.128 * s, -0.179, 0.527)),
        "Root",
    )
# Six resonators leave the collar at different depths. The third has a
# forward bend and a glazed opening. Each segment follows its neighbour.
pipes = [
    [
        (-0.116, 0.031, 0.013),
        (-0.154, 0.105, 0.182),
        (-0.225, 0.221, 0.311),
        (-0.407, 0.237, 0.219),
        (-0.466, 0.163, 0.107),
    ],
    [
        (-0.071, -0.05, 0.011),
        (-0.124, -0.103, 0.151),
        (-0.157, -0.172, 0.318),
        (-0.278, -0.239, 0.276),
        (-0.344, -0.251, 0.153),
    ],
    [
        (-0.037, 0.026, 0.004),
        (-0.043, 0.021, 0.208),
        (-0.069, -0.012, 0.431),
        (-0.242, -0.107, 0.569),
        (-0.388, -0.161, 0.513),
    ],
    [
        (0.011, -0.017, 0.002),
        (0.03, -0.082, 0.196),
        (0.049, -0.047, 0.399),
        (0.131, 0.053, 0.601),
        (0.236, 0.119, 0.551),
    ],
    [
        (0.058, 0.047, 0.01),
        (0.096, 0.133, 0.174),
        (0.152, 0.149, 0.369),
        (0.281, 0.207, 0.446),
        (0.379, 0.233, 0.319),
    ],
    [
        (0.093, -0.033, 0.015),
        (0.113, -0.074, 0.131),
        (0.214, -0.125, 0.278),
        (0.331, -0.177, 0.267),
        (0.357, -0.219, 0.131),
    ],
]
for i, row in enumerate(pipes):
    pts = pipes[i] = [head + V(v) for v in row]
    for j in range(4):
        joint(
            f"Pipe.{i}.{j}", pts[j], pts[j + 1], "Head" if not j else f"Pipe.{i}.{j-1}"
        )
joint("Blue", pipes[2][-1], pipes[2][-1] + F * 0.091, "Pipe.2.3")
mesh.sculpt()


def surface(label, c, metal=0.0, rough=0.57, light=0, cloth=False):
    m = material(label, c)
    m.metallic = metal
    m.roughness = rough
    if light or cloth:
        m.use_nodes = True
        tree = m.node_tree
        bs = tree.nodes["Principled BSDF"]
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        if light:
            bs.inputs["Base Color"].default_value = (*c, 1)
            bs.inputs["Emission Color"].default_value = (*c, 1)
            bs.inputs["Emission Strength"].default_value = light
        if cloth:
            n = 512
            y, x = np.mgrid[:n, :n]

            def octave(size):
                val = np.random.default_rng(751 + size).normal(size=(size, size))
                i = x * size / n
                j = y * size / n
                a = i.astype(int)
                b = j.astype(int)
                u = i - a
                v = j - b
                return (1 - u) * (
                    (1 - v) * val[a, b] + v * val[a, (b + 1) % size]
                ) + u * (
                    (1 - v) * val[(a + 1) % size, b]
                    + v * val[(a + 1) % size, (b + 1) % size]
                )

            d = (
                octave(6) * 0.101
                + octave(24) * 0.133
                + octave(91) * 0.109
                + octave(512) * 0.083
            )
            if cloth == "iron":
                d += (
                    np.maximum(octave(126) - 1, 0) * 0.25
                    + np.maximum(octave(173) - 1.96, 0) * 0.68
                )
            else:
                d += np.cos((x + y) * tau / 5) * 0.046 + np.sin(x * tau / 4) * 0.041
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


ash = mesh.front = surface(
    "Cracked cinder hide", (0.057, 0.044, 0.038), 0.087, 0.67, cloth="iron"
)
soot = surface("Soot damask", (0.044, 0.051, 0.067), 0.174, 0.625, cloth="linen")
leather = surface("Blackened mantle", (0.089, 0.073, 0.064), 0.191, 0.57, cloth="iron")
iron = surface("Scored iron", (0.143, 0.138, 0.135), 0.726, 0.381, cloth="iron")
dark = surface("Cast shadow", (0.013, 0.009, 0.008), 0.088, 0.878)
gold = surface("Furnace bronze", (0.386, 0.205, 0.094), 0.751, 0.422)
rim = surface("Pale brazing", (0.592, 0.428, 0.274), 0.751, 0.369)
wire = surface("Red copper", (0.281, 0.098, 0.046), 0.595, 0.419)
pale = surface("Worn nap", (0.195, 0.168, 0.157), 0.097, 0.688)
blue = surface("Blue faience", (0.041, 0.493, 0.979), 0.478, 0.292, 2.39)
gas = surface("Stolen breath", (0.079, 0.384, 0.741), 0.127, 0.21, 1.06)


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=gold):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def axes(d):
    u = d.orthogonal().normalized()
    return u, d.normalized().cross(u)


def ring(c, d, r, w, m=gold, gauge=0.006, n=22):
    u, v = axes(d)
    loop(c, r * u, r * v, gauge, w, m, n, 5)


def brass(c, d, r, w):
    u, v = axes(d)
    ring(c, d, r, w, iron, 0.012)
    for i in (-1, 1):
        ring(c + d * 0.011 * i, d, r + 0.006, w, gold, 0.0037)
    studs(
        lambda t: c + (r + 0.012) * (u * cos(t * tau) + v * sin(t * tau)),
        w,
        11,
        0.005,
        rim,
    )


def border(fn, w, m=leather, n=21, k=13, fray=0):
    grid(n, k, lambda t, v: (fn(t, v), w(t) if callable(w) else w, (v * 0.39, t)), m)
    for i in (0, 1):
        line(lambda t: fn(t, i), lambda t: 0.0041 - 0.0023 * t, w, pale, n, 4)
    for j in range(fray):
        p = fn(1, (j + 0.5) / fray)
        d = (p - fn(0.95, (j + 0.5) / fray)).normalized()
        q = p + d * rand(0.009, 0.057)
        arc(
            [p, p.lerp(q, 0.5) + X * rand(-0.007, 0.007), q],
            lambda t: 0.0027 - 0.0026 * t,
            w(1) if callable(w) else w,
            pale if j % 3 else ash,
            5,
            4,
        )


def vine(fn, w, num):
    for v in (0.149, 0.851):
        line(lambda t: fn(t, v), 0.003, w, gold, 21, 5)
    for i in range(num):
        a = (i + 0.168) / num
        for s in sides:
            line(
                lambda q: fn(a + 0.721 * q / num, 0.5 + s * 0.232 * sin(q * pi)),
                0.0022,
                (lambda q: w(a + 0.721 * q / num)) if callable(w) else w,
                gold,
                9,
                4,
            )
        stud(fn(a, 0.5), 0.0042, w(a) if callable(w) else w, rim, 6)


# A ribbed heel and pointed foot make separate contact with the paving.
for s in sides:
    a, k, h = legs[s]
    foot = group(f"Foot.{s}")
    ahead = (F + 0.257 * s * X).normalized()
    across = Z.cross(ahead)

    def boot(t, v):
        length, width, mid, r = profile(
            [
                (-0.082, 0.001, 0.176, 0.001),
                (-0.043, 0.053, 0.174, 0.068),
                (0.009, 0.061, 0.146, 0.064),
                (0.053, 0.053, 0.102, 0.051),
                (0.108, 0.056, 0.071, 0.047),
                (0.159, 0.057, 0.05, 0.052),
                (0.229, 0.032, 0.037, 0.029),
                (0.276, 0.001, 0.031, 0.002),
            ],
            t,
        )
        return (
            h
            + ahead * length
            + across * width * cos(v * tau)
            + Z * (max(0.00012, mid + r * sin(v * tau)) - 0.176)
        )

    grid(28, 21, lambda t, v: (boot(t, v), foot, (v, t)), iron)
    for i in range(5):
        t = 0.223 + 0.118 * i
        line(lambda v: boot(t, v) + Z * 0.0071, 0.0067, foot, gold, 24)
        line(lambda v: boot(t + 0.025, v) + Z * 0.0034, 0.003, foot, rim, 23, 4)
    for v in (0.123, 0.244, 0.386):
        line(lambda t: boot(t * 0.524 + 0.331, v), 0.0027, foot, wire, 16)
    heel = h - ahead * 0.049
    line(
        lambda t: heel - Z * 0.169 * t,
        lambda t: 0.009 + 0.031 * (1 - t) ** 3,
        foot,
        iron,
        10,
        9,
    )
    ring(heel - 0.159 * Z, Z, 0.009, foot, gold, 0.003)
    for b, c, r0, r1, n in (
        (a, k, 0.123, 0.076, "Thigh"),
        (k, h, 0.087, 0.053, "Shin"),
    ):
        w = group(f"{n}.{s}")
        line(
            lambda t: b.lerp(c, t),
            lambda t: r0 * (1 - t) + r1 * t + 0.007 * sin(9 * t),
            w,
            ash,
            17,
            15,
        )
        stud(b, r0, w, ash, 14)
        for j in range(7):
            t = 0.164 + 0.129 * j
            r = r0 * (1 - t) + r1 * t + 0.007 * sin(9 * t)
            ring(b.lerp(c, t), c - b, r, w, iron, 0.007)
        brass(c.lerp(b, 0.091), (b - c).normalized(), r1 + 0.014, w)
    # Long plates descend independently from the hip. Shorter strips fray over them.
    panel = group(f"Panel.{s}")
    for j in range(7):
        a0 = 0.087 + j * 0.478
        length = 0.891 - 0.086 * sin(j * 3) - 0.113 * (j == 0)

        def skirt(t, v):
            q = s * (a0 + (v - 0.5) * 0.569 + 0.117 * t + 0.056 * sin(6 * t + j))
            r = (
                0.243
                + 0.339 * t
                + 0.019 * sin(7 * v + 2 * t)
                + 0.018 * cos(j * 3 + t * 7)
            )
            return V(
                (
                    r * sin(q),
                    -0.723 * r * cos(q) + 0.141 * t * t - 0.071 * t,
                    1.204
                    - t
                    * (length - 0.226 * abs(v - 0.45) + 0.046 * sin(v * 22 + j) * t**6),
                )
            )

        border(
            skirt,
            lambda t: mix("Root", f"Panel.{s}", ease(t * 2.13)),
            ash if j % 2 else soot,
            21,
            14,
            8,
        )
        line(
            lambda t: skirt(t, 0.221),
            0.0025,
            lambda t: mix("Root", f"Panel.{s}", ease(t * 2.13)),
            gold,
            18,
            4,
        )

        def leaf(t, v):
            return skirt(t * 0.713, v) + V(
                (0.029 * s * sin(a0), -0.042 * cos(a0), 0.035 * sin(11 * v + j) * t**6)
            )

        border(
            leaf,
            lambda t: mix("Root", f"Panel.{s}", ease(t * 1.51)),
            leather,
            18,
            12,
            5,
        )

    def stole(t, v):
        return V(
            (
                s * (0.066 + 0.138 * (v - 0.5) + 0.061 * t + 0.036 * sin(6 * t)),
                -0.289 - 0.171 * t - 0.013 * sin(9 * v + t),
                1.191 - t * (0.796 - 0.097 * abs(v - 0.5) + 0.034 * cos(12 * v)),
            )
        )

    blend = lambda t: mix("Root", f"Panel.{s}", ease(t * 2.1))
    border(stole, blend, soot, 26, 13, 6)
    vine(stole, blend, 9)
    # Linked bell on a bronze tongue.
    tw = group(f"Toll.{s}")
    c = V((0.128 * s, -0.251, 1.049))
    tail = c + V((0.133 * s, -0.188, -0.446 + 0.074 * s))
    d = (tail - c).normalized()
    for j in range(15):
        p = c.lerp(tail, (j + 0.5) / 15)
        loop(
            p,
            d * (tail - c).length * 0.049,
            X * 0.011 if j % 2 else Y * 0.011,
            0.0036,
            tw,
            gold,
            10,
            4,
        )
    grid(
        13,
        17,
        lambda t, v: (
            tail
            + Z * (0.018 - 0.061 * t)
            + (X * cos(tau * v) + Y * sin(tau * v)) * (0.011 + 0.023 * t**3),
            tw,
            (v, t),
        ),
        iron,
        True,
    )
    ring(tail - 0.043 * Z, Z, 0.034, tw, gold, 0.004)
    stud(tail - 0.047 * Z, 0.012, tw, rim)


# The torso narrows into a wasp waist inside six layers of crossed hide.
def body(t, v):
    width, depth, z = profile(
        [
            (0.133, 0.117, 0.961),
            (0.236, 0.173, 1.063),
            (0.195, 0.164, 1.223),
            (0.221, 0.174, 1.378),
            (0.293, 0.214, 1.547),
            (0.259, 0.178, 1.68),
            (0.129, 0.119, 1.775),
        ],
        t,
    )
    a = tau * v
    r = 0.009 * sin(a * 17 + 4 * t)
    return V(((width + r) * sin(a), -(depth + r) * cos(a), z))


grid(
    32,
    53,
    lambda t, v: (body(t, v), mix("Root", "Chest", ease((t - 0.218) * 2.4)), (v, t)),
    ash,
)
cw = group("Chest")
# The pelvic girdle overlaps both the skirt wings and the lower mantle.
for j in range(4):
    c = V((0, 0, 1.171 + j * 0.032))
    loop(c, X * 0.284, Y * 0.259, 0.023, group("Root"), iron, 45, 7)
    loop(c, X * 0.307, Y * 0.282, 0.004, group("Root"), gold, 42)
    for i in range(29):
        a = tau * (i + 0.5) / 29
        stud(c + X * 0.307 * cos(a) + Y * 0.282 * sin(a), 0.006, group("Root"), rim)
for s in sides:
    arc(
        [
            V((0.04 * s, -0.295, 1.186)),
            V((s * 0.106, -0.311, 1.099)),
            V((0.277 * s, -0.164, 1.188)),
        ],
        0.013,
        group("Root"),
        gold,
        21,
    )
for j in range(2):
    loop(
        V((0, -0.331, 1.155)),
        X * (0.038 + j * 0.014),
        Z * (0.055 + j * 0.021),
        0.005,
        group("Root"),
        gold,
    )
stud(V((0, -0.329, 1.155)), 0.027, group("Root"), iron)

for i in range(6):

    def mantle(t, v):
        a = v * tau
        r = 0.239 + 0.015 * i + 0.018 * sin(13 * a + t * 4) + 0.02 * t
        return V(
            (
                r * sin(a),
                -0.741 * r * cos(a),
                1.367
                + i * 0.083
                - 0.209 * t
                - 0.081 * cos(2 * a)
                + 0.042 * sin(a + 0.911 * i)
                + 0.012 * cos(a * 21) * t**4,
            )
        )

    grid(13, 83, lambda t, v: (mantle(t, v), cw, (v, t)), leather if i % 2 else soot)
    line(lambda v: mantle(0.981, v), 0.0052, cw, gold, 81, 5)
    studs(lambda v: mantle(0.895, v), cw, 41, 0.0045, rim)
for s in sides:

    def vest(t, v):
        return V(
            (
                s * (0.213 * (1 - t) + 0.048 + 0.096 * (v - 0.5)),
                -0.216 - 0.046 * sin(pi * t) - 0.019 * sin(v * pi) + 0.04 * (t - 0.5),
                1.754 - 0.553 * t - 0.062 * s * (v - 0.5),
            )
        )

    border(vest, cw, iron, 25, 16)
    vine(vest, cw, 7)
    # Loops from the throat are visible over and under the mantle.
    for j in range(2):

        def hose(t):
            return path(
                [
                    V((0.18 * s, -0.138, 1.754)),
                    V((s * (0.266 - 0.036 * j), -0.215, 1.527 + 0.033 * j)),
                    V((0.162 * s, -0.286, 1.372 + 0.051 * j)),
                    V((0.082 * s, -0.269, 1.487)),
                    V((0.12 * s, -0.161, 1.548)),
                ],
                t,
            )

        line(hose, 0.019, cw, iron, 24, 9)
        for i in range(17):
            t = i / 17
            ring(
                hose(t),
                hose(t + 0.01) - hose(t),
                0.019,
                cw,
                gold if i % 3 == 0 else iron,
                0.003,
                11,
            )
for j in range(5):
    c = V((0, -0.289 + 0.011 * j, 1.645 - j * 0.093))
    oval(c, X * 0.028, Y * 0.02, Z * 0.034, iron, cw, 10, 7)
    loop(c + F * 0.015, X * 0.027, Z * 0.036, 0.0037, cw, gold, 16)
    stud(c + F * 0.023, 0.009, cw, rim)
for s in sides:
    a, k, h = arms[s]
    u = group(f"Arm.{s}")
    w = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    d = (k - a).normalized()
    x, y = axes(d)
    line(
        lambda t: a.lerp(k, t),
        lambda t: 0.109 - 0.038 * t + 0.007 * sin(t * 45),
        u,
        ash,
        26,
        17,
    )
    oval(a, X * 0.138, Y * 0.159, Z * 0.114, leather, u, 19, 12)
    for j in range(3):
        brass(a + d * (0.145 - 0.068 * j), d, 0.115 + 0.013 * j, u)
    for j in range(11):

        def epaulet(t, v):
            theta = (j + v * 1.23) * tau / 11
            return (
                a
                + d * (-0.069 + 0.211 * t - 0.039 * abs(v - 0.5))
                + (0.104 + 0.051 * sin(pi * t) + 0.012 * sin(v * pi))
                * (x * cos(theta) + y * sin(theta))
            )

        border(epaulet, u, iron if j % 2 else leather, 10, 6)
        stud(epaulet(0.714, 0.51), 0.008, u, gold)
    stud(k, 0.085, w, ash, 15)
    d = (h - k).normalized()
    x = Y.cross(d).normalized()
    y = d.cross(x)

    # Two complete conical surfaces leave a deep, unfilled opening.
    def cuff(t, v, lift=0):
        b = tau * v + 0.172 * t
        r = 0.081 + 0.058 * t**1.41 + 0.009 * sin(11 * b) * sin(pi * t) + lift
        return (
            k.lerp(h, t)
            + r * (x * cos(b) + y * sin(b))
            + d * (0.017 * cos(6 * b) * t**4 + 0.109 * t**3)
        )

    grid(27, 44, lambda t, v: (cuff(t, v), w, (t, v)), soot)
    grid(21, 37, lambda t, v: (cuff(t, v, -0.012), w, (v, t)), dark, True)
    grid(3, 43, lambda t, v: (cuff(1, v, -0.012 * t), hand, (t, v)), gold)
    for t in (0.038, 0.147, 0.902, 0.966):
        line(lambda v: cuff(t, v, 0.004), 0.005, w, gold, 37)
    for j in range(8):

        def seam(t, v):
            return cuff(0.158 + 0.746 * t, (j + 0.291 * v) / 8, 0.006)

        border(seam, w, leather, 11, 4)
        for i in range(6):
            stud(seam(0.052 + i * 0.172, 0.5), 0.004, w, rim)
    ring(h + 0.107 * d, d, 0.139, hand, gold, 0.005)
    studs(lambda v: cuff(0.932, v, 0.003), hand, 29, 0.0044, rim)
    # Ragged cloth droops only from the lower half of the rim.
    for j in range(7):

        def hanging(t, v):
            q = (atan2(-y.z, -x.z) - 0.172) / tau + (j + 0.946 * v - 3.5) / 16
            c = cuff(1, q)
            return c + V(
                (
                    0.051 * t * s + 0.027 * sin(t * 9 + v) * t,
                    0.034 * t + 0.018 * sin(4 * v) * t,
                    -t
                    * (
                        0.184
                        + 0.073 * cos(j * 2.963)
                        + 0.089 * sin(pi * v)
                        + 0.022 * sin(v * 18)
                    ),
                )
            )

        border(
            hanging,
            lambda t: mix(f"Hand.{s}", f"Fringe.{s}", ease(t * 3)),
            leather if j % 3 else soot,
            14,
            9,
            5,
        )
mask = group("Head")


# A flared socket appears under the branching tubes.
def throat(t, v):
    a = v * tau
    return head + V(
        (
            (0.128 + 0.042 * t) * cos(a),
            (0.127 + 0.037 * t) * sin(a),
            -0.138 + 0.184 * t + 0.026 * sin(a),
        )
    )


grid(18, 39, lambda t, v: (throat(t, v), mask, (v, t)), iron)
oval(head, X * 0.151, Y * 0.15, Z * 0.029, dark, mask, 24, 7)
for t in (0.029, 0.468, 0.914):
    line(lambda v: throat(t, v), 0.013, mask, gold, 37)
    studs(lambda v: throat(t, v) + Z * 0.013, mask, 27, 0.005, rim)
for i, pts in enumerate(pipes):

    def bend(t):
        return path(pts, t)

    def weight(t):
        q = max(0, min(t * 4 - 0.5, 3))
        j = min(2, int(q))
        return mix(f"Pipe.{i}.{j}", f"Pipe.{i}.{j+1}", ease(q - j))

    def radius(t):
        return 0.037 - 0.023 * t + 0.004 * sin(5 * t * pi) + 0.0018 * cos(36 * t * tau)

    line(bend, radius, weight, iron, 86, 13)
    for j in range(32):
        t = (j + 1) / 33
        d = (bend(t + 0.004) - bend(t - 0.004)).normalized()
        r = radius(t) + 0.001
        ring(
            bend(t),
            d,
            r,
            weight(t),
            gold if j % 4 == 0 else rim if j % 4 == 1 else iron,
            0.0032,
            13,
        )
        if j % 8 == 0:
            brass(bend(t), d, r, weight(t))
    d = (bend(1) - bend(0.985)).normalized()
    c = bend(1)
    w = group(f"Pipe.{i}.3")
    ring(c, d, 0.016, w, gold, 0.004)
    x, y = axes(d)
    oval(c, x * 0.015, y * 0.015, d * 0.003, blue if i == 2 else dark, w, 14, 6)
    if i == 2:
        line(
            lambda t: bend(0.893 + 0.107 * t),
            lambda t: radius(0.893 + 0.107 * t) + 0.002,
            weight(1),
            blue,
            11,
            10,
        )
# The stolen syllable leaves the blue pipe as a tight double coil.
c = pipes[2][-1]
d = (c - pipes[2][-2]).normalized()
x, y = axes(d)
w = group("Blue")
for j in range(2):

    def breath(t):
        a = t * tau * 1.237 + j * pi
        return c + d * 0.147 * t + (0.008 + 0.034 * t) * (x * cos(a) + y * sin(a))

    line(breath, lambda t: 0.0049 - 0.003 * t, w, gas if j else blue, 21, 5)
    for i in range(4):
        stud(breath(rand(0.47, 0.96)) + x * rand(-0.012, 0.012), 0.004, w, blue)
mesh.finish("Tithe of the last breath")


def pose(name, t, p, key, beat):
    def breath(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    step = float(name == "Move")
    fill = breath(4, 23, 31, 44)
    aim = breath(19, 44, 51, 76)
    puff = breath(36, 48, 48, 60)
    cough = breath(51, 68, 71, 91)
    recoil = beat("Hit", 0.023, 0.251, 0.303, 0.688)
    check = beat("Hit", 0.331, 0.625, 0.727, 0.936)
    sing = beat("Victory", 0.034, 0.443, 0.569, 0.809)
    hush = beat("Victory", 0.542, 0.749, 0.793, 0.98)
    drain = beat("Yield", 0.034, 0.759)
    fall = beat("Yield", 0.329, 0.984)
    off = V(
        (
            0.018 * sin(p)
            + 0.049 * step * cos(p)
            + 0.071 * fill
            - 0.021 * aim
            - 0.106 * cough
            - 0.069 * recoil
            + 0.054 * hush
            - 0.074 * drain,
            0.011 * cos(p)
            + 0.091 * fill
            - 0.148 * aim
            + 0.079 * cough
            + 0.106 * recoil
            - 0.056 * check
            + 0.048 * sing
            - 0.056 * fall,
            -0.041
            - 0.023 * cos(p)
            - 0.084 * step
            - 0.034 * step * cos(p * 2)
            - 0.084 * fill
            - 0.137 * aim
            - 0.044 * cough
            - 0.083 * recoil
            - 0.112 * check
            + 0.012 * sing
            - 0.103 * hush
            - 0.186 * drain
            - 0.103 * fall,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        lift = max(0, sin(phase))
        target = h + step * (0.218 * F * cos(phase) + 0.114 * Z * lift**2)
        top, low, slide = solve(a, k, h, a + off, target, F + 0.37 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Panel.{s}",
            Q(
                X,
                0.036 * sin(p + s)
                - 0.278 * step * cos(phase)
                + 0.079 * fill
                - 0.134 * aim
                + 0.208 * cough
                - 0.086 * recoil
                - 0.176 * sing
                + 0.133 * hush
                - 0.161 * fall,
            )
            @ Q(
                Y,
                -s
                * (
                    0.134
                    + 0.021 * cos(p)
                    + 0.114 * aim
                    + 0.073 * recoil
                    + 0.18 * sing
                    + 0.551 * drain
                ),
            ),
            Z * (0.096 * step + 0.046 * aim + 0.143 * drain + 0.13 * fall),
        )
        key(
            f"Toll.{s}",
            Q(
                X,
                0.023
                + 0.114 * cos(phase)
                - 0.313 * step * cos(phase - 0.6)
                + 0.331 * fill
                - 0.232 * aim
                + 0.25 * cough
                + 0.296 * recoil
                - 0.327 * sing
                + 0.17 * fall,
            )
            @ Q(
                Y,
                -s
                * (0.043 + 0.117 * step + 0.186 * fill + 0.28 * sing + 0.178 * drain),
            ),
        )
    turn = Q(
        Z,
        -0.119
        + 0.116 * sin(p)
        + 0.192 * step * cos(p)
        + 0.397 * fill
        + 0.15 * aim
        - 0.491 * cough
        - 0.561 * recoil
        + 0.217 * check
        + 0.389 * sing
        - 0.307 * hush
        - 0.238 * drain,
    ) @ Q(
        X,
        0.051
        + 0.033 * cos(p)
        + 0.158 * step
        - 0.261 * fill
        + 0.409 * aim
        - 0.283 * cough
        - 0.446 * recoil
        + 0.312 * check
        - 0.198 * sing
        + 0.348 * hush
        + 0.614 * fall,
    )
    key("Chest", turn)
    nod = Q(
        Z,
        0.131
        + 0.153 * cos(p)
        - 0.378 * fill
        - 0.177 * aim
        + 0.413 * cough
        + 0.39 * recoil
        - 0.319 * sing
        + 0.381 * drain,
    ) @ Q(
        X,
        0.091
        + 0.047 * sin(p)
        - 0.117 * step
        + 0.241 * fill
        - 0.13 * aim
        + 0.236 * cough
        + 0.186 * recoil
        - 0.223 * sing
        + 0.313 * hush
        + 0.62 * fall,
    )
    key("Head", nod)
    for s, (a, k, h) in arms.items():
        upper = Q(
            Y,
            -s
            * (
                0.069
                + 0.086 * sin(p + s)
                + 0.037 * step
                + 0.651 * fill
                + 0.359 * aim
                - 0.071 * cough
                + 0.387 * recoil
                + 0.924 * sing
                - 0.156 * hush
                + 0.061 * drain
            ),
        ) @ Q(
            X,
            -0.016
            + 0.104 * cos(p + s)
            + 0.384 * s * step * cos(p)
            - 0.221 * fill
            - 0.674 * aim
            + 0.279 * cough
            + 0.149 * recoil
            - 0.386 * sing
            - 0.411 * hush
            + 0.27 * fall,
        )
        low = Q(
            X,
            -0.372
            + 0.148 * sin(p + s)
            + 0.104 * step
            - 0.472 * fill
            - 0.336 * aim
            + 0.291 * cough
            + 0.337 * recoil
            - 0.55 * sing
            - 0.564 * hush
            + 0.275 * drain,
        ) @ Q(
            Z,
            -s
            * (
                0.112
                + 0.132 * cos(p + s)
                + 0.196 * step
                + 0.289 * fill
                + 0.354 * aim
                + 0.363 * recoil
                - 0.412 * sing
                + 0.326 * hush
            ),
        )
        key(f"Arm.{s}", upper)
        key(f"Forearm.{s}", low)
        key(
            f"Hand.{s}",
            Q(
                (h - k).normalized(),
                0.063 * sin(p + s)
                + 0.104 * fill
                - 0.113 * aim
                + 0.173 * sing
                - 0.132 * drain,
            ),
        )
        key(
            f"Fringe.{s}",
            (turn @ upper @ low).inverted().slerp(Q(), 0.62)
            @ Q(
                X,
                0.109 * cos(p + s)
                + 0.18 * step
                - 0.229 * fill
                + 0.273 * aim
                + 0.211 * cough
                - 0.24 * sing
                - 0.47 * fall,
            ),
        )
    for i, pts in enumerate(pipes):
        parent = turn @ nod
        for j in range(4):
            phase = p + i * 1.11 - j * 0.421
            rot = Q(
                X,
                0.082 * sin(phase)
                + 0.078 * step * cos(2 * phase)
                + 0.109 * fill
                - 0.217 * cough
                + 0.207 * recoil
                - 0.144 * sing
                + 0.206 * fall,
            ) @ Q(
                Y,
                0.083 * cos(phase)
                + 0.076 * step
                + 0.146 * fill * cos(i)
                + 0.084 * aim
                + 0.169 * check
                + 0.205 * sing * cos(i * 2.4)
                - 0.171 * hush
                + 0.111 * drain,
            )
            if i == 2:
                d = pts[j + 1] - pts[j]
                desired = V((0.01, -1, -0.166 + 0.054 * sin(j))).normalized()
                q = d.rotation_difference(desired)
                rot = rot.slerp(parent.inverted() @ q, aim)
            key(f"Pipe.{i}.{j}", rot)
            parent = parent @ rot
        if i == 2:
            d = (pts[-1] - pts[-2]).normalized()
            key(
                "Blue",
                Q(
                    d,
                    0.653 * sin(p)
                    + 0.47 * step
                    + 1.411 * fill
                    + 2.498 * puff
                    + 0.76 * recoil
                    + 1.839 * sing
                    + 0.97 * drain,
                ),
                d * (0.018 + 0.008 * sin(p) + 0.982 * puff),
            )


bake(rig, (118, 42, 96, 29, 107, 92), pose)
