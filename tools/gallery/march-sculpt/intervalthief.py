"""Interval Thief. Stolen Rest.
Blender 4.3.2 -- intervalthief.py -- interval_thief/model.glb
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
rng = random.Random(585197)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Interval Thief", bpy.data.armatures.new("The discarded interval")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.115))
b = bones.new("Root")
b.head = root
b.tail = root + Z * 0.161
joint("Head", root, root + F * 0.179, "Root")
joint("Bridge", root, root + X * 0.121, "Head")
joint("Rest", root, root + Z * 0.113, "Bridge")
sides = (-1, 1)
pupils = {}
for s in sides:
    c = root + X * 0.687 * s
    pupils[s] = c
    joint(f"Orbit.{s}", c, c + F * 0.219, "Head")
    joint(f"Iris.{s}", c, c + F * 0.141, f"Orbit.{s}")
    for h in sides:
        joint(f"Lip.{s}.{h}", c + X * 0.339 * s, c + X * 0.063 * s, f"Orbit.{s}")
        joint(f"Arc.{s}.{h}", c + Z * 0.447 * h, c + Z * 0.593 * h, "Head")
        joint(
            f"Tip.{s}.{h}",
            c + X * 0.431 * s + Z * 0.183 * h,
            c + X * 0.549 * s + Z * 0.241 * h,
            "Head",
        )
        joint(
            f"Echo.{s}.{h}",
            root + X * 0.074 * s + Z * 0.023 * h,
            root + X * 0.139 * s + Z * 0.033 * h,
            "Bridge",
        )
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
            if label == "Quayside bronze":
                d *= 0.276
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


veil = mesh.front = surface(
    "Veil weave", (0.082, 0.051, 0.106), 0.237, 0.563, cloth="linen"
)
shadow = surface("Cloister violet", (0.031, 0.019, 0.042), 0.324, 0.462, cloth="iron")
ink = surface("Ink", (0.006, 0.004, 0.009), 0.135, 0.388)
silence = surface("Silence", (0.136, 0.077, 0.174), 0.341, 0.293, 0.663)
flare = surface("Afterimage", (0.607, 0.336, 0.831), 0.173, 0.211, 1.47)
bronze = surface("Bronze lid", (0.204, 0.116, 0.068), 0.664, 0.431, cloth="iron")
gold = surface("Old gold", (0.337, 0.244, 0.161), 0.619, 0.407, cloth="iron")
lead = surface("Funerary lead", (0.108, 0.087, 0.094), 0.487, 0.363, cloth="iron")
ivory = surface("Inlay", (0.348, 0.306, 0.281), 0.346, 0.447, cloth="iron")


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


# A silver-ended bridge runs between the two mouths. Each lip tapers
# from a rounded brass roll to an inset corner of taut black lattice.
w = group("Bridge")
for j in range(13):
    a = tau * j / 13

    def stitch(t):
        return root + V(
            (
                0.841 * (t - 0.5),
                0.059 * sin(a + 6 * t) * (0.361 + abs(t - 0.5)),
                0.094 * cos(a + 6 * t) * (0.317 + abs(t - 0.5)),
            )
        )

    line(stitch, 0.0074, w, shadow if j % 4 else veil, 29, 6)
for s, c in pupils.items():
    w = group("Head")
    p = root + X * 0.169 * s
    oval(p, X * 0.077, Y * 0.097, Z * 0.151, lead, w, 23, 15)
    for i in range(9):
        a = tau * i / 9
        q = p + V((0, 0.083 * cos(a), 0.127 * sin(a)))
        oval(q, X * 0.059, Y * 0.03, Z * 0.039, ivory if i % 3 else gold, w, 12, 8)
    for i in sides:
        loop(p + X * 0.037 * i, Y * 0.093, Z * 0.129, 0.007, w, bronze, 33)
    w = group(f"Orbit.{s}")
    oval(c, X * 0.364, Y * 0.204, Z * 0.236, shadow, w, 34, 19)
    for j in range(29):
        a = tau * j / 29

        def spoke(t):
            d = V((0.336 * cos(a), 0, 0.199 * sin(a)))
            return (
                c
                + d * (0.329 + 0.719 * t)
                + Y * (-0.166 + 0.102 * t + 0.061 * sin(13 * t + a) * t)
            )

        line(spoke, lambda t: 0.007 * (1 - 0.881 * t), w, veil if j % 3 else ink, 16, 5)
    w = group(f"Iris.{s}")
    p = c + V((s * 0.029, -0.172, -0.033))
    oval(p, X * 0.148, Y * 0.089, Z * 0.109, ink, w, 31, 21)
    for j in range(4):

        def margin(t):
            a = tau * t
            return p + V(
                (
                    0.131 * cos(a),
                    -0.041 + 0.007 * sin(16 * a + j * 1.57),
                    0.093 * sin(a) + 0.007 * sin(3 * a),
                )
            )

        line(margin, 0.009, w, lead if j % 2 else veil, 49, 6)
    loop(p + F * 0.077, X * 0.073, Z * 0.052, 0.004, w, silence)
    stud(p + V((0.028, -0.091, 0.028)), 0.009, w, flare)
    for h in sides:
        w = group(f"Lip.{s}.{h}")

        def lip(t):
            return c + V(
                (
                    s * (0.391 - 0.816 * t),
                    -0.046 - 0.113 * sin(pi * t),
                    h
                    * (
                        0.269 * sin(pi * t) ** 0.93
                        + 0.041 * sin(3 * pi * t - 0.47) * sin(pi * t)
                        + 0.019
                    ),
                )
            )

        line(lip, lambda t: 0.021 + 0.051 * sin(pi * t) ** 0.724, w, bronze, 39, 11)
        line(
            lambda t: lip(t) + Z * h * (0.019 + 0.051 * sin(pi * t)),
            0.012,
            w,
            gold,
            37,
            7,
        )
        line(
            lambda t: lip(t) + F * (0.019 + 0.051 * sin(pi * t)), 0.008, w, lead, 37, 6
        )
        for i in range(17):
            t = 0.153 + 0.041 * i
            q = lip(t) - Z * h * 0.051 + F * 0.031
            oval(q, X * 0.019, Y * 0.039, Z * 0.031, ivory if i % 6 else gold, w, 11, 7)
        # Split reverse curls with several parallel fibres and marble saddles.
        for outer in (0, 1):
            w = group(f"Tip.{s}.{h}" if outer else f"Arc.{s}.{h}")

            def crescent(t):
                a = pi * (t - 0.5)
                if outer:
                    return c + V(
                        (
                            s * (0.389 + 0.164 * cos(a)),
                            0.291 * sin(a) + 0.071,
                            h * (0.249 + 0.204 * sin(a)),
                        )
                    )
                return c + V(
                    (
                        s * (0.319 * sin(a) - 0.198),
                        0.317 * sin(2 * a + 0.781 * s * h),
                        h * (0.418 + 0.233 * cos(a)),
                    )
                )

            for j in range(9):
                a = tau * j / 9

                def filament(t):
                    return crescent(t) + V(
                        (sin(a + 11 * t), cos(a + 17 * t), sin(a + 8 * t))
                    ) * 0.036 * sin(pi * t)

                line(
                    filament,
                    lambda t: 0.011 * sin(pi * t) ** 0.597 + 0.00031,
                    w,
                    veil if j % 3 else shadow,
                    34,
                    5,
                )
            for j in range(6):
                t = 0.323 + 0.056 * j
                p0 = crescent(t)
                ring(
                    p0,
                    crescent(t + 0.01) - p0,
                    0.043,
                    w,
                    bronze if j % 3 else lead,
                    0.007,
                    15,
                )
                stud(p0 + F * 0.037, 0.013, w, ivory)
            for j in range(15):
                t = rand(0.021, 0.939)
                p0 = crescent(t)
                arc(
                    [p0, p0 + F * 0.057, p0 + Z * 0.066 * h + F * 0.067],
                    lambda t: 0.006 * (1 - 0.961 * t),
                    w,
                    veil,
                    8,
                    4,
                )
        w = group(f"Echo.{s}.{h}")
        q = root + X * 0.074 * s + Z * 0.023 * h
        arc(
            [q, q + X * 0.037 * s + Z * 0.026 * h, q + X * 0.049 * s + Z * 0.091 * h],
            lambda t: 0.011 * (1 - 0.973 * t),
            w,
            silence,
            13,
            7,
        )
w = group("Rest")
loop(root, X * 0.048, Z * 0.069, 0.006, w, flare)
stud(root, 0.013, w, silence)
mesh.finish("Stolen Rest")


def pose(name, t, p, key, beat):
    def steal(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    blink = steal(3, 13, 16, 29)
    close = steal(14, 29, 34, 47)
    burst = steal(29, 42, 49, 68)
    beam = steal(38, 48, 48, 63)
    hum = steal(51, 66, 71, 85)
    hit = beat("Hit", 0.026, 0.162, 0.258, 0.637)
    gasp = beat("Hit", 0.199, 0.583, 0.672, 0.949)
    cry = beat("Victory", 0.028, 0.239, 0.366, 0.59)
    sing = beat("Victory", 0.293, 0.587, 0.739, 0.962)
    fade = beat("Yield", 0.043, 0.551)
    end = beat("Yield", 0.349, 0.977)
    off = V(
        (
            0.029 * sin(p)
            + 0.167 * walk * cos(p)
            + 0.138 * blink
            - 0.129 * close
            + 0.11 * hum
            + 0.233 * hit
            - 0.143 * gasp
            + 0.154 * cry
            - 0.173 * sing
            - 0.11 * fade,
            0.028 * cos(p)
            + 0.112 * close
            - 0.191 * burst
            + 0.073 * hum
            + 0.188 * hit
            - 0.141 * gasp
            + 0.083 * cry
            - 0.057 * sing
            + 0.114 * fade,
            0.097 * sin(p)
            + 0.087 * walk * sin(2 * p)
            - 0.118 * blink
            + 0.137 * close
            - 0.046 * burst
            + 0.091 * hum
            - 0.129 * hit
            + 0.077 * gasp
            + 0.139 * cry
            + 0.251 * sing
            + 0.094 * fade
            - 0.137 * end,
        )
    )
    key("Root", Q(), off)
    tilt = Q(
        Y,
        0.093 * cos(p)
        + 0.147 * walk * cos(p)
        + 0.196 * blink
        - 0.211 * close
        + 0.078 * burst
        - 0.146 * hum
        + 0.29 * hit
        - 0.239 * gasp
        + 0.164 * cry
        - 0.183 * sing
        + 0.127 * fade,
    ) @ Q(
        Z,
        0.12 * sin(p)
        + 0.239 * walk * sin(p)
        - 0.361 * blink
        + 0.583 * close
        - 0.187 * burst
        + 0.227 * hum
        - 0.629 * hit
        + 0.47 * gasp
        - 0.441 * cry
        + 0.593 * sing
        - 0.327 * end,
    )
    key("Head", tilt)
    twist = Q(
        X,
        0.173 * sin(p)
        + 0.239 * walk
        - 0.711 * blink
        + 0.623 * close
        - 0.561 * burst
        + 0.287 * hum
        + 0.784 * hit
        - 0.597 * gasp
        + 0.817 * cry
        - 0.661 * sing
        + 0.992 * end,
    )
    key("Bridge", twist)
    d = tilt @ twist
    for s in sides:
        q = p + s * pi * 0.5
        key(
            f"Orbit.{s}",
            Q(
                X,
                0.051 * sin(q)
                + 0.094 * walk
                + 0.073 * blink
                - 0.23 * close
                + 0.211 * burst
                - 0.138 * hum
                + 0.237 * hit
                + 0.139 * cry
                - 0.19 * sing
                + 0.263 * end,
            ),
        )
        key(
            f"Iris.{s}",
            Q(
                Z,
                0.166 * sin(p)
                + 0.226 * walk * cos(p)
                + s
                * (
                    0.214 * blink
                    - 0.397 * close
                    + 0.241 * burst
                    - 0.181 * hum
                    - 0.478 * hit
                    + 0.398 * gasp
                    + 0.233 * cry
                    - 0.431 * sing
                    + 0.317 * end
                ),
            ),
        )
        for h in sides:
            key(
                f"Lip.{s}.{h}",
                Q(
                    Y,
                    s
                    * h
                    * (
                        0.083 * sin(q)
                        + 0.114 * walk
                        - 0.342 * blink
                        - 0.193 * close
                        + 0.319 * burst
                        - 0.173 * hum
                        - 0.293 * hit
                        + 0.176 * gasp
                        + 0.176 * cry
                        + 0.351 * sing
                        - 0.117 * fade
                        - 0.281 * end
                    ),
                ),
            )
            key(
                f"Arc.{s}.{h}",
                Q(
                    X,
                    h
                    * (
                        0.241 * sin(p + s)
                        + 0.369 * walk
                        + 0.571 * blink
                        - 0.786 * close
                        + 0.721 * burst
                        - 0.461 * hum
                        + 0.723 * hit
                        - 0.324 * gasp
                        - 0.621 * cry
                        + 0.837 * sing
                        - 0.559 * fade
                    ),
                )
                @ Q(
                    Z,
                    0.116 * cos(p + h)
                    + 0.247 * walk
                    + 0.294 * close
                    - 0.349 * burst
                    + 0.44 * hit
                    + 0.39 * sing
                    + 0.294 * end,
                ),
            )
            key(
                f"Tip.{s}.{h}",
                Q(
                    Z,
                    h
                    * (
                        0.263 * sin(q)
                        + 0.363 * walk
                        - 0.492 * blink
                        + 0.527 * close
                        - 0.641 * burst
                        + 0.427 * hum
                        + 0.541 * hit
                        - 0.369 * gasp
                        + 0.823 * cry
                        - 0.674 * sing
                        + 0.619 * end
                    ),
                ),
            )
            local = X * 0.074 * s + Z * 0.023 * h
            goal = V((s * (0.261 * (1 - beam) + 0.091), -2.144, h * 0.148 + 1.046))
            key(
                f"Echo.{s}.{h}",
                d.inverted().slerp(Q(), 1 - beam)
                @ Q(
                    Y,
                    0.186 * sin(q)
                    + 0.211 * walk
                    + 0.317 * close
                    - 0.446 * burst
                    + 0.295 * hit
                    + 0.23 * sing
                    + 0.317 * end,
                ),
                d.inverted() @ ((goal - root - off - d @ local) * beam),
            )
    key(
        "Rest",
        d.inverted().slerp(Q(), 1 - beam),
        d.inverted() @ ((V((0, -2.197, 1.046)) - root - off) * beam),
    )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
