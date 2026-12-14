"""Prior Cord. Vow Unbound.
Blender 4.3.2 -- priorcord.py -- prior_cord/model.glb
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
rng = random.Random(527101)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Prior Cord", bpy.data.armatures.new("Thirteen knots")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.141))
head = V((0, -0.014, 1.816))
b = bones.new("Root")
b.head = root
b.tail = root + Z * 0.257
joint("Head", head, head + Z * 0.197, "Root")
joint("Keystone", V((0, 0.014, 0.176)), V((0, 0.011, 0.258)), "Root")
sides = (-1, 1)
limbs = {}
for s in sides:
    a = V((0.208 * s, 0.081 * s, 1.631 + 0.034 * s))
    k = V((0.349 * s, 0.077 * s, 1.362))
    h = V((0.441 * s, 0.113 * s - 0.037, 1.061))
    t = V((0.391 * s, 0.074 * s, 0.771))
    u = V((0.337 * s, 0.086 * s, 0.459))
    p = V((0.223 * s, 0.157 * s, 0.169))
    limbs[s] = a, k, h, t, u, p
    for j, name in enumerate(("Arm", "Forearm", "Hand", "Thigh", "Shin", "Foot")):
        c = limbs[s][j]
        joint(f"{name}.{s}", c, c - Z * 0.111, "Root")
    for j in range(5):
        c = h + Y * (j - 2) * 0.021 - Z * 0.107
        joint(f"Finger.{s}.{j}", c, c - Z * 0.073, f"Hand.{s}")
    joint(f"Fray.{s}", head + X * 0.104 * s, head + X * 0.112 * s - Z * 0.141, "Head")
stamp = limbs[1][0]
joint("Echo", stamp, stamp + F * 0.092, "Root")
for j in range(3):
    joint(f"Vow.{j}", stamp, stamp + Z * 0.067, "Arm.1")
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


hemp = mesh.front = surface(
    "Old hemp", (0.108, 0.079, 0.049), 0.246, 0.688, cloth="linen"
)
fibre = surface("Straw", (0.176, 0.134, 0.091), 0.239, 0.643, cloth="linen")
tar = surface("Pitch", (0.038, 0.031, 0.023), 0.182, 0.591, cloth="iron")
shade = surface("Deep shadow", (0.008, 0.007, 0.005), 0.041, 0.861)
cloth = surface("Ash linen", (0.269, 0.223, 0.168), 0.146, 0.681, cloth="linen")
pale = surface("Bone", (0.374, 0.308, 0.231), 0.093, 0.498, cloth="iron")
flesh = surface("Old wound", (0.18, 0.104, 0.071), 0.13, 0.628, cloth="iron")
gold = surface("Penitent gold", (0.291, 0.161, 0.056), 0.649, 0.419, cloth="iron")
glow = surface("Oath", (0.801, 0.49, 0.216), 0.184, 0.256, 1.147)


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


def braid(a, b, n, m, r):
    axis = (b - a).normalized()
    u, v = axes(axis)

    def weight(t):
        return mix(n, m, ease(t))

    line(lambda t: a.lerp(b, t), r * 0.819, weight, tar, 7, 8)
    for j in range(4):

        def cord(t):
            q = t * tau * 2.63 + j * pi / 2
            return a.lerp(b, t) + (u * cos(q) + v * sin(q)) * r * 0.592

        line(cord, r * 0.479, weight, hemp if j % 2 else fibre, 32, 7)
        for k in range(3):

            def strand(t):
                q = t * tau * 13.611 + k * tau / 3
                return cord(t) + (u * cos(q) + v * sin(q)) * r * 0.469

            line(strand, 0.0018, weight, tar if k == 0 else hemp, 51, 4)
        for k in range(5):
            t = (k + 0.41) / 5
            q = t * tau * 2.63 + j * pi / 2
            d = u * cos(q) + v * sin(q)
            p = cord(t) + d * r * 0.369
            arc(
                [p, p + d * 0.007 + axis * 0.009, p + d * 0.014 + axis * 0.031],
                lambda t: 0.0017 - 0.0016 * t,
                weight(t),
                fibre,
                5,
                4,
            )


def knot(c, d, n, r, bright=False):
    u, v = axes(d)
    d = d.normalized()
    for j in range(3):
        w = group(f"Vow.{j}" if bright else n)

        def twist(t):
            a = t * tau + j * tau / 3
            b = t * tau * 2 + j * tau / 3
            return (
                c
                + (u * cos(a) + v * sin(a)) * (r + 0.012 * sin(b))
                + d * (0.034 * cos(b) + 0.012 * (j - 1))
            )

        line(twist, 0.016, w, cloth if bright else hemp, 32, 7)
        for k in range(3):
            line(
                lambda t: twist(t)
                + (
                    d * cos(11 * tau * t + k * tau / 3)
                    + u * sin(11 * tau * t + k * tau / 3)
                )
                * 0.016,
                0.003,
                w,
                pale if bright else fibre,
                58,
                5,
            )


knot(V((0, 0.014, 0.176)), X, "Keystone", 0.023)
for s, (a, k, h, t, u, p) in limbs.items():
    chain = [
        (head, "Head"),
        (a, f"Arm.{s}"),
        (k, f"Forearm.{s}"),
        (h, f"Hand.{s}"),
        (t, f"Thigh.{s}"),
        (u, f"Shin.{s}"),
        (p, f"Foot.{s}"),
        (V((0, 0.014, 0.176)), "Keystone"),
    ]
    for i, ((c, n), (q, m)) in enumerate(zip(chain, chain[1:])):
        braid(c, q, n, m, 0.031 if i else 0.026)
        if i:
            knot(c, q - c, n, 0.036 if i == 1 else 0.031, i == 1 and s == 1)
    w = group(f"Foot.{s}")

    def foot(t, v):
        z, x, y, f = profile(
            [
                (0.0003, 0.071, 0.105, 0.049),
                (0.014, 0.066, 0.101, 0.047),
                (0.051, 0.056, 0.084, 0.024),
                (0.094, 0.041, 0.049, 0.001),
                (0.137, 0.031, 0.036, 0),
                (0.182, 0.028, 0.031, 0),
            ],
            t,
        )
        return V((p.x + x * sin(v * tau) + s * f, p.y - f - y * cos(v * tau), z))

    grid(18, 19, lambda t, v: (foot(t, v), w, (v, t)), cloth)
    for i in range(5):
        q = V((p.x + s * (0.049 + 0.029 * (i - 2)), p.y - 0.137 + 0.011 * i, 0.021))
        oval(q, X * 0.017, Y * (0.044 - 0.004 * i), Z * 0.019, cloth, w, 13, 8)
        oval(q + Z * 0.013 + F * 0.018, X * 0.012, Y * 0.017, Z * 0.006, pale, w, 9, 5)
        arc([q + Z * 0.017, q + Z * 0.033 + Y * 0.068, p], 0.005, w, pale, 11, 5)
    w = group(f"Hand.{s}")
    c = h + X * s * 0.048 - Z * 0.089
    oval(c, X * 0.034, Y * 0.061, Z * 0.064, cloth, w, 19, 13)
    line(lambda t: h.lerp(c, t), 0.031, w, cloth, 5, 11)
    for j in range(5):
        b = c + Y * 0.021 * (j - 2) - Z * (0.019 if j else 0.0)
        d = V(
            (s * (0.044 if j else 0.034), 0.013 * (j - 2), -0.113 + 0.012 * abs(j - 2))
        )
        w = group(f"Finger.{s}.{j}")
        arc(
            [b, b + d * 0.492 + X * s * 0.009, b + d * 0.836, b + d - X * s * 0.024],
            lambda t: 0.014 - 0.007 * t,
            w,
            cloth,
            15,
            8,
        )
        stud(b + d * 0.491 + X * s * 0.009, 0.013, w, pale)
        stud(b + d - X * s * 0.021, 0.008, w, pale)
        line(
            lambda t: c.lerp(b, t) + X * s * 0.021,
            0.005,
            group(f"Hand.{s}"),
            pale,
            7,
            5,
        )
# Empty arch. Lining returns from the crown to the two upper strands.
face = group("Head")


def mantle(t, v):
    a = (v - 0.5) * 1.693 * pi
    h = 0.176 - 0.314 * t + 0.013 * cos(a) * (1 - t) ** 2
    r = 0.003 + 0.121 * sin(pi * t * 0.867) ** 0.645 + 0.036 * t * t
    return head + V(
        (
            sin(a) * r,
            0.014 + cos(a) * r * 0.784 + 0.011 * cos(19 * a) - 0.047 * t * t,
            h,
        )
    )


grid(29, 48, lambda t, v: (mantle(t, v), face, (v, t)), cloth)
for j in range(34):
    line(
        lambda t: mantle(t, j / 33),
        0.0047 if j in (0, 33) else 0.0029,
        face,
        pale if j % 4 == 0 else hemp,
        23,
        5,
    )
for s in sides:
    for j in range(9):
        c = mantle(0.663, 0.015 * j if s < 0 else 1 - 0.015 * j)
        arc(
            [
                c,
                c + V((s * 0.031, -0.007, -0.043)),
                head + V((s * 0.149, -0.139, -0.084)),
                head + V((s * (0.132 + 0.004 * j), -0.104, -0.189 + 0.011 * sin(j))),
            ],
            lambda t: 0.0061 - 0.0057 * t,
            group(f"Fray.{s}"),
            cloth if j % 2 else fibre,
            17,
        )
oval(head + Y * 0.021 + Z * 0.041, X * 0.086, Y * 0.036, Z * 0.117, shade, face, 18, 12)
w = group("Echo")
for j in range(3):
    line(
        lambda t: stamp
        + V(
            (
                0.049 * sin(t * tau + j),
                -0.049 * cos(2 * t * tau + j),
                0.058 * cos(t * tau + j),
            )
        ),
        0.007,
        w,
        glow,
        31,
        5,
    )
mesh.finish("Vow Unbound")


def pose(name, t, p, key, beat):
    def unbind(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    fold = unbind(2, 14, 18, 31)
    name_ = unbind(11, 27, 34, 47)
    open_ = unbind(26, 43, 53, 66)
    whisper = unbind(32, 48, 48, 65)
    shut = unbind(47, 64, 69, 85)
    hit = beat("Hit", 0.015, 0.193, 0.251, 0.578)
    gasp = beat("Hit", 0.269, 0.554, 0.684, 0.937)
    knot_ = beat("Victory", 0.029, 0.18, 0.361, 0.552)
    pray = beat("Victory", 0.274, 0.552, 0.711, 0.936)
    faint = beat("Yield", 0.031, 0.52)
    sink = beat("Yield", 0.315, 0.963)
    off = V(
        (
            0.023 * sin(p)
            + 0.081 * walk * cos(p)
            - 0.112 * fold
            + 0.166 * name_
            - 0.091 * open_
            + 0.131 * shut
            + 0.127 * hit
            - 0.096 * gasp
            + 0.107 * knot_
            - 0.112 * pray
            + 0.147 * faint,
            0.021 * cos(p)
            + 0.071 * fold
            + 0.042 * name_
            - 0.183 * open_
            + 0.11 * shut
            + 0.127 * hit
            - 0.098 * gasp
            + 0.106 * knot_
            - 0.119 * pray
            + 0.127 * sink,
            0.028 * sin(p)
            + 0.081 * walk * cos(2 * p)
            - 0.176 * fold
            + 0.098 * name_
            - 0.133 * open_
            + 0.084 * shut
            - 0.139 * hit
            + 0.074 * gasp
            + 0.117 * knot_
            - 0.221 * pray
            - 0.19 * faint
            - 0.232 * sink,
        )
    )
    key("Root", Q(), off)
    key(
        "Head",
        Q(
            Z,
            0.161 * sin(p)
            + 0.307 * walk * cos(p)
            - 0.417 * fold
            + 0.616 * name_
            - 0.279 * open_
            + 0.316 * shut
            - 0.441 * hit
            + 0.38 * gasp
            + 0.397 * knot_
            - 0.513 * pray
            + 0.724 * faint,
        )
        @ Q(
            X,
            0.073 * cos(p)
            + 0.142 * walk
            + 0.398 * fold
            - 0.171 * name_
            + 0.257 * open_
            - 0.164 * shut
            - 0.364 * hit
            + 0.19 * gasp
            - 0.342 * knot_
            + 0.496 * pray
            + 0.619 * sink,
        ),
    )
    key(
        "Keystone",
        Q(
            Y,
            0.19 * sin(p)
            + 0.34 * walk * cos(p)
            + 0.329 * fold
            - 0.27 * name_
            + 0.341 * open_
            - 0.213 * shut
            + 0.38 * hit
            - 0.315 * gasp
            + 0.24 * knot_
            - 0.41 * pray
            + 0.437 * faint,
        ),
        -off + Z * (0.024 * sin(p) + 0.114 * walk + 0.044 * knot_ + 0.053 * name_),
    )
    for s, (a, k, h, t0, u, f) in limbs.items():
        phase = p + pi * (s < 0)
        step = walk * (F * 0.218 * cos(phase) + Z * 0.126 * max(0, sin(phase)) ** 2)
        key(f"Foot.{s}", Q(), step - off)
        sway = (
            0.029 * sin(phase)
            + 0.126 * walk * cos(phase)
            + 0.137 * fold
            - 0.071 * name_
            + 0.113 * open_
            - 0.091 * shut
            + 0.143 * hit
            - 0.077 * gasp
            - 0.071 * knot_
            + 0.193 * pray
            + 0.143 * faint
            + 0.101 * sink
        )
        key(
            f"Shin.{s}",
            Q(X, sway),
            0.747 * (step - off) + X * s * 0.53 * sway + F * 0.436 * sway,
        )
        key(
            f"Thigh.{s}",
            Q(Y, -s * sway),
            0.441 * (step - off) + X * s * 0.64 * sway + F * 0.667 * sway,
        )
        reach = (
            0.043 * sin(phase)
            + 0.146 * walk * cos(phase)
            + 0.226 * fold
            - 0.134 * name_
            + 0.194 * open_
            - 0.173 * shut
            + 0.161 * hit
            - 0.203 * gasp
            + 0.231 * knot_
            - 0.344 * pray
            + 0.193 * faint
        )
        key(f"Arm.{s}", Q(Z, s * reach), X * s * 0.416 * reach + Y * 0.351 * reach)
        key(f"Forearm.{s}", Q(X, reach), X * s * 0.83 * reach + F * 0.571 * reach)
        key(
            f"Hand.{s}",
            Q(
                Z,
                s
                * (
                    0.521
                    + 0.156 * cos(p)
                    + 0.216 * walk
                    + 0.431 * fold
                    - 0.571 * name_
                    + 0.497 * open_
                    - 0.397 * shut
                    + 0.661 * hit
                    - 0.293 * gasp
                    + 0.546 * knot_
                    - 0.362 * pray
                    + 0.376 * sink
                ),
            )
            @ Q(X, -0.214 - 1.261 * reach),
            X * s * 0.716 * reach
            + F
            * (
                0.12
                + 0.149 * walk * sin(phase)
                + 0.176 * fold
                + 0.221 * name_
                + 0.173 * open_
                + 0.091 * hit
                + 0.278 * pray
            )
            + Z
            * (
                0.096 * cos(phase)
                + 0.099 * walk
                + 0.114 * fold
                + 0.213 * name_
                + 0.111 * open_
                + 0.172 * shut
                + 0.14 * hit
                + 0.2 * knot_
                + 0.216 * pray
            ),
        )
        for j in range(5):
            key(
                f"Finger.{s}.{j}",
                Q(
                    Y,
                    s
                    * (
                        0.196 * sin(phase + 0.29 * j)
                        + 0.196 * walk
                        + 0.39 * fold
                        - 0.327 * name_
                        + 0.224 * open_
                        - 0.258 * shut
                        + 0.461 * hit
                        - 0.278 * gasp
                        + 0.346 * knot_
                        - 0.289 * pray
                        + 0.337 * faint
                    ),
                ),
            )
        key(
            f"Fray.{s}",
            Q(
                Y,
                s
                * (
                    0.126 * sin(phase)
                    + 0.181 * walk
                    - 0.244 * fold
                    + 0.162 * name_
                    - 0.188 * open_
                    + 0.214 * shut
                    + 0.31 * hit
                    - 0.19 * gasp
                    + 0.281 * knot_
                    - 0.311 * pray
                    + 0.241 * sink
                ),
            ),
        )
    for j in range(3):
        angle = j * tau / 3
        key(
            f"Vow.{j}",
            Q(
                Z,
                0.212 * cos(p + angle)
                + 0.261 * walk
                + 0.42 * fold
                - 1.17 * name_
                + 1.436 * open_
                - 0.684 * shut
                + 0.544 * hit
                - 0.419 * gasp
                + 0.496 * knot_
                - 0.729 * pray
                + 0.739 * faint,
            ),
            V((cos(angle), 0, sin(angle))) * (0.027 * name_ + 0.048 * open_),
        )
    key(
        "Echo",
        Q(
            Y,
            0.12 * sin(p)
            + 0.183 * walk
            - 0.438 * fold
            + 0.871 * name_
            - 1.076 * open_
            + 0.564 * shut
            + 0.326 * hit
            - 0.207 * gasp
            + 0.336 * knot_
            - 0.411 * pray
            + 0.49 * sink,
        ),
        (X * 0.416 * reach + Y * 0.351 * reach).lerp(
            V((0, -2.091, 1.297)) - stamp - off, whisper
        ),
    )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
