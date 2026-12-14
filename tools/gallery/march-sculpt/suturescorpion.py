"""Suture Scorpion. The last bedside round in Hollow Abbey.
Blender 4.3.2 -- suturescorpion.py -- suture_scorpion/model.glb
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
rng = random.Random(398235)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Suture Scorpion", bpy.data.armatures.new("Two stitches")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0.133, 0.464))
chest = V((0, -0.303, 0.441))
head = V((0, -0.619, 0.429))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.142 * F, "Chest")
tail = [
    V(p)
    for p in [
        (0, 0.651, 0.659),
        (0.047, 0.925, 0.772),
        (0.112, 1.011, 1.037),
        (0.126, 0.861, 1.381),
        (0.085, 0.518, 1.567),
        (0.034, 0.162, 1.602),
        (0, -0.157, 1.567),
        (0.012, -0.461, 1.471),
    ]
]
for j in range(7):
    joint(f"Tail.{j}", tail[j], tail[j + 1], "Root" if not j else f"Tail.{j-1}")
sides = (-1, 1)
arms = {}
legs = []
needles = {}
for s in sides:
    for j in range(4):
        a = V((0.273 * s, -0.318 + 0.246 * j, 0.434))
        k = V(
            (
                s * (0.699 + 0.133 * sin(pi * j / 3)),
                -0.542 + 0.411 * j,
                0.606 + 0.036 * cos(j * 2.55),
            )
        )
        h = V((s * (0.966 + 0.101 * sin(pi * j / 3)), -0.779 + 0.558 * j, 0.054))
        i = len(legs)
        legs.append((a, k, h))
        joint(f"Leg.{i}", a, k, "Root")
        joint(f"Shin.{i}", k, h, f"Leg.{i}")
        joint(f"Foot.{i}", h, h + X * 0.076 * s, f"Shin.{i}")
    a = V((s * 0.197, -0.467, 0.432))
    k = V((s * 0.691, -0.716, 0.502))
    h = V((s * 0.627, -0.976, 0.338))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Claw.{s}", h, h + 0.251 * F, f"Forearm.{s}")
    joint(
        f"Pincer.{s}",
        h + 0.211 * F - X * s * 0.104,
        h + 0.489 * F - X * s * 0.203,
        f"Claw.{s}",
    )
    joint(
        f"Fang.{s}",
        head + 0.085 * F + X * 0.073 * s,
        head + 0.178 * F + X * 0.042 * s,
        f"Head",
    )
    start = tail[-1] + X * s * 0.089
    d = V((0.049 * s, -0.754, -0.653)).normalized()
    needles[s] = start, d
    joint(f"Needle.{s}", start, start + d * 0.442, "Tail.6")
    joint(f"Silk.{s}", start + d * 0.411, start + d * 0.411 - Z * 0.319, f"Needle.{s}")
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
            if cloth == "oak":
                d += 0.19 * np.sin(
                    x * 0.66 + 1.131 * octave(7) + 0.82 * octave(3)
                ) + 0.112 * np.sin(x * 1.72 + 0.35 * octave(6))
            if cloth == "mantle":
                fleck = octave(12) + 0.42 * octave(47) + 0.238 * octave(171)
                d += np.where(
                    fleck > 0.682, 0.943, np.where(fleck < -0.5, -0.437, -0.061)
                ) + 0.088 * octave(171)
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


shell = mesh.front = surface(
    "Pearl carapace", (0.422, 0.342, 0.288), 0.274, 0.294, cloth="iron"
)
under = surface("Damson skin", (0.173, 0.049, 0.049), 0.177, 0.467, cloth="oak")
shell2 = surface("Pale chitin", (0.473, 0.342, 0.265), 0.247, 0.368, cloth="linen")
pearl = surface("Pearls", (0.727, 0.644, 0.558), 0.343, 0.219)
gold = surface("Orel gold", (0.589, 0.302, 0.097), 0.721, 0.34)
brocade = surface("Bedside silk", (0.749, 0.515, 0.294), 0.319, 0.428)
iron = surface("Linen silver", (0.441, 0.346, 0.294), 0.77, 0.308)
black = surface("Candle eyes", (0.021, 0.006, 0.002), 0.144, 0.166)
bronze = surface("Ferrule", (0.316, 0.139, 0.048), 0.628, 0.385)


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
    loop(c, u * r, v * r, gauge, w, m, n, 6)


# A stitched pearl shield follows the hump from the face to the tail.
def back(t, v):
    y, width, height, z = profile(
        [
            (-0.832, 0.038, 0.02, 0.391),
            (-0.743, 0.194, 0.146, 0.416),
            (-0.544, 0.331, 0.187, 0.441),
            (-0.156, 0.379, 0.216, 0.472),
            (0.239, 0.364, 0.218, 0.503),
            (0.561, 0.246, 0.219, 0.542),
            (0.714, 0.109, 0.123, 0.58),
        ],
        t,
    )
    return V((width * cos(tau * v), y, z + height * sin(tau * v)))


def torso(t):
    if t < 0.31:
        return mix("Head", "Chest", ease((t - 0.124) / 0.186))
    return mix("Chest", "Root", ease((t - 0.31) / 0.288))


grid(52, 47, lambda t, v: (back(t, v), torso(t), (v, t)), under, True)
for j in range(10):
    start = 0.036 + 0.095 * j

    def shield(t, v):
        z = (v - 0.5) * 2
        p = back(start + t * 0.101, 0.5 * v)
        return p + V(
            (
                0.008 * cos(v * pi),
                0.036 * abs(z) ** 2 + 0.026 * sin(v * 6.28 * 3) * t**4,
                0.016 + 0.011 * sin(t * pi),
            )
        )

    w = lambda t: torso(start + t * 0.101)
    grid(
        14,
        29,
        lambda t, v: (shield(t, v), w(t), (v, t)),
        shell if j % 3 else shell2,
        True,
    )
    for t in (0.047, 0.928):
        line(lambda v: shield(t, v), 0.0051, w(t), gold, 28, 4)
    for i in range(2):
        s = 2 * i - 1
        x = 0.497 + 0.037 * s
        p0 = shield(0.121, x)
        p1 = shield(0.878, 0.497 - 0.037 * s)
        stud(p0, 0.008, w(0.121), bronze)
        stud(p1, 0.008, w(0.878), bronze)
        line(
            lambda t: p0.lerp(p1, t) + Z * 0.023 * sin(t * pi), 0.004, w, brocade, 9, 4
        )
        for k in range(4):
            v = 0.5 + s * (0.119 + 0.109 * k)
            stud(shield(0.879, v), 0.0064, w(0.879), gold)
            arc(
                [shield(0.711, v - 0.013), shield(0.976, v), shield(0.681, v + 0.01)],
                0.0024,
                w(0.801),
                bronze,
                7,
                4,
            )


# A narrow stitched joint, overlapping outer shell and threads over
# the ventral gaps link successive pieces of each appendage.
def band(a, b, r0, r1, w, plate=True):
    d = (b - a).normalized()
    x, y = axes(d)

    def at(t, v):
        r = r0 * (1 - t) + r1 * t
        theta = tau * v
        width = r * (0.91 + 0.19 * sin(pi * t) + 0.027 * cos(11 * theta))
        return (
            a.lerp(b, t)
            + width * (x * cos(theta) + y * sin(theta))
            + d * 0.016 * sin(4 * theta) * t * t
        )

    line(
        lambda t: a.lerp(b, t),
        lambda t: 0.84 * (r0 * (1 - t) + r1 * t),
        w,
        under,
        13,
        13,
    )
    grid(
        13,
        18,
        lambda t, v: (at(0.097 + t * 0.784, v), w, (v, t)),
        shell if plate else shell2,
    )
    for t in (0.119, 0.873):
        line(lambda v: at(t, v), 0.0054, w, gold, 19, 4)
    for j in range(4):
        v = (j + 0.5) / 4
        line(
            lambda t: at(0.117 + t * 0.741, v + 0.017 * cos(t * 3 * pi)),
            0.0028,
            w,
            bronze,
            13,
            4,
        )
        stud(at(0.791, v), 0.0062, w, gold)
    stud(a, r0 * 0.973, w, under, 13)
    stud(b, r1 * 0.937, w, under, 13)


for i, (a, k, h) in enumerate(legs):
    s = -1 if i < 4 else 1
    w = group(f"Leg.{i}")
    q = group(f"Shin.{i}")
    foot = group(f"Foot.{i}")
    band(a, k, 0.079, 0.063, w, i % 2 == 0)
    middle = k.lerp(h, 0.527) + X * 0.058 * s
    band(k, middle, 0.073, 0.042, q)
    band(middle, h, 0.043, 0.015, q, False)
    oval(k, X * 0.076, Y * 0.062, Z * 0.057, bronze, q, 13, 8)
    ring(k, X, 0.057, q, gold, 0.006)
    stud(k + X * 0.071 * s, 0.022, q, pearl)
    # Hard points and a low articulated pad. The lifted toes fold in pairs.
    oval(h - Z * 0.027, X * 0.031, Y * 0.026, Z * 0.0268, under, foot, 11, 8)
    for j in (-1, 1):
        arc(
            [
                h,
                h + V((0.036 * s, 0.012 * j, -0.031)),
                h + V((0.079 * s, 0.023 * j, -0.0537)),
            ],
            lambda t: 0.015 * (1 - t * 0.997),
            foot,
            bronze,
            9,
            6,
        )
face = group("Head")
oval(
    head + F * 0.118 + Z * 0.073, X * 0.194, Y * 0.099, Z * 0.096, shell2, face, 22, 12
)
oval(tail[0] - Z * 0.041, X * 0.17, Y * 0.16, Z * 0.143, under, group("Root"), 19, 11)
for s in sides:
    c = V((s * 0.106, -0.746, 0.548))
    normal = V((0.613 * s, -0.686, 0.391)).normalized()
    x, y = axes(normal)
    for j in range(3):
        p = c + V((s * 0.057 * j, 0.053 * j, 0.004 * j))
        r = 0.039 - 0.006 * j
        oval(p, x * r * 1.41, y * r * 1.32, normal * r, bronze, face, 12, 8)
        p += normal * r * 0.839
        oval(p, x * r, y * r, normal * r, black, face, 16, 9)
        loop(p, x * r, y * r, 0.004, face, gold)
        stud(p + normal * r * 0.783 + Z * r * 0.43, 0.18 * r, face, pearl)
    for j in range(3):
        arc(
            [
                V((s * (0.027 + 0.018 * j), -0.788, 0.416)),
                c + X * 0.031 * s * j + Z * 0.033,
                V((s * (0.116 + 0.033 * j), -0.481, 0.633)),
            ],
            0.0047,
            face,
            gold,
            13,
            5,
        )
    w = group(f"Fang.{s}")
    c = head + F * 0.154 + X * s * 0.083 - Z * 0.036
    oval(c, X * 0.046, Y * 0.077, Z * 0.047, under, w, 15, 9)
    arc(
        [
            c,
            c + V((s * 0.063, -0.082, -0.028)),
            c + V((s * 0.026, -0.161, -0.078)),
            c + V((-0.028 * s, -0.196, -0.039)),
        ],
        lambda t: 0.035 * (1 - 0.994 * t),
        w,
        bronze,
        14,
        9,
    )
for j in (-1, 0, 1):
    c = head + F * 0.192 + X * 0.041 * j
    arc(
        [c + Z * 0.046, c + F * 0.079, c + F * 0.091 - Z * 0.093],
        lambda t: 0.021 * (1 - 0.991 * t),
        face,
        shell,
        9,
        7,
    )
# The first gold cuff is Orel Thorn's broken-wrist halo. Its open ends
# curl in opposite directions around a single pearl.
for s, (a, k, h) in arms.items():
    w = group(f"Claw.{s}")
    band(a, k, 0.071, 0.081, group(f"Arm.{s}"))
    band(k, h, 0.079, 0.094, group(f"Forearm.{s}"), False)
    if s == 1:
        line(
            lambda t: h + (X * cos(5.47 * t) + Z * sin(5.47 * t)) * 0.117,
            0.009,
            w,
            gold,
            33,
            6,
        )
        stud(h + X * 0.106 - Z * 0.051, 0.023, w, pearl)
    else:
        ring(h, Y, 0.102, w, bronze, 0.011)
    pts = [
        h,
        h + V((0.014 * s, -0.128, -0.019)),
        h + V((-0.048 * s, -0.244, -0.039)),
        h + V((-0.096 * s, -0.354, -0.006)),
    ]
    line(
        lambda t: path(pts, t), lambda t: 0.092 + 0.037 * sin(pi * t), w, under, 21, 19
    )
    oval(path(pts, 0.832), X * 0.137, Y * 0.114, Z * 0.117, shell2, w, 17, 11)
    studs(
        lambda t: path(pts, 0.791)
        + V((s * 0.104 * cos(pi * t), -0.087, 0.088 * sin(pi * t))),
        w,
        9,
        0.008,
        gold,
    )
    for j in range(3):
        q = j * 0.262

        def plate(t, v):
            z = tau * v
            r = 0.117 + 0.044 * sin((q + 0.24 * t) * pi) + 0.009 * cos(7 * z)
            return path(pts, q + 0.312 * t) + V(
                (r * cos(z), -0.037 * cos(z * 4) * t * t, 0.847 * r * sin(z))
            )

        grid(13, 21, lambda t, v: (plate(t, v), w, (v, t)), shell)
        for t in (0.079, 0.964):
            line(lambda v: plate(t, v), 0.0058, w, gold, 21, 4)
        for i in range(7):
            v = (i + 0.317) / 7
            stud(plate(0.759, v), 0.008, w, gold)
            line(lambda t: plate(t, v + 0.029 * sin(t * 5)), 0.0028, w, brocade, 9, 4)
    for j in (-1, 1):
        moving = j == -1
        claw = group(f"Pincer.{s}") if moving else w
        base = h + V((s * (0.081 * j - 0.097), -0.264, -0.016))
        pts2 = [
            base,
            base + V((s * (j * 0.056 - 0.051), -0.092, -0.011)),
            base + V((s * (j * 0.041 - 0.144), -0.181, -0.061)),
            base + V((-s * (0.211 + 0.048 * j), -0.322, -0.111)),
        ]
        line(
            lambda t: path(pts2, t),
            lambda t: 0.066 * (1 - 0.992 * t),
            claw,
            under,
            18,
            12,
        )
        line(
            lambda t: path(pts2, t) + X * (s * j * 0.052 * (1 - t)),
            lambda t: 0.024 * (1 - 0.997 * t),
            claw,
            bronze,
            13,
            8,
        )
        for u in range(8):
            t = 0.223 + 0.078 * u
            c = path(pts2, t)
            arc(
                [
                    c,
                    c - X * j * s * 0.034,
                    c - X * j * s * (0.066 - 0.046 * t) - Y * 0.021,
                ],
                lambda v: 0.014 * (1 - 0.99 * v),
                claw,
                pearl,
                6,
                4,
            )
# A seam with a loose running end crosses every piece of the arch.
for j in range(7):
    a, b = tail[j : j + 2]
    w = group(f"Tail.{j}")
    r = 0.141 - 0.0072 * j
    band(a, b, r, r - 0.008, w, True)
    d = (b - a).normalized()
    x = X - d * d.x
    y = x.cross(d).normalized()
    for s in sides:

        def seam(t):
            t1 = 0.141 + t * 0.68
            return (
                a.lerp(b, t1)
                + (r + 0.006 - 0.009 * t) * (0.733 * s * x + 0.746 * y)
                + 0.018 * sin(t * pi) * y
            )

        line(seam, 0.006, w, gold, 17)
        studs(seam, w, 6, 0.008, pearl)
        arc(
            [
                seam(0.66),
                seam(0.831) + x * 0.03 * s - Z * 0.045,
                seam(0.5) - Z * 0.122,
                seam(0.022),
            ],
            0.003,
            w,
            brocade,
        )
        for k in range(2):
            line(
                lambda t: seam(0.114 + k * 0.424 + 0.306 * t)
                - 1.466 * s * x * r * t
                + 0.069 * y * sin(t * pi),
                0.0042,
                w,
                brocade,
                11,
            )
w = group("Tail.6")
line(lambda t: tail[-1] + X * (t - 0.5) * 0.179, 0.059, w, bronze, 10, 11)
for s, (start, d) in needles.items():
    w = group(f"Needle.{s}")
    u, v = axes(d)

    def pin(t):
        return start + d * t

    stud(start, 0.058, w, bronze, 11)
    oval(pin(0.104), u * 0.045, v * 0.046, d * 0.091, pearl, w, 17, 11)
    for j in range(6):

        def fillet(t):
            angle = tau * (j + 0.297 * t) / 6
            return pin(0.044 + t * 0.129) + (u * cos(angle) + v * sin(angle)) * (
                0.034 + 0.015 * sin(t * pi)
            )

        line(fillet, 0.0043, w, gold)
        stud(fillet(0.306), 0.007, w, gold)
    line(
        lambda t: pin(0.141 + 0.263 * t),
        lambda t: 0.024 * (1 - 0.766 * t) ** 1.71,
        w,
        iron,
        15,
        10,
    )
    for t, r in [
        (0, 0.054),
        (0.047, 0.043),
        (0.159, 0.039),
        (0.192, 0.028),
        (0.207, 0.023),
    ]:
        ring(pin(t), d, r, w, gold, 0.008)
    loop(pin(0.405), u * 0.0093, d * 0.0193, 0.0049, w, gold)
    line(
        lambda t: pin(0.422 + 0.02 * t),
        lambda t: 0.0072 * (1 - 0.996 * t),
        w,
        iron,
        6,
        8,
    )
    # The moving loop passes through the small eye, throwing a fine loose end.
    w = group(f"Silk.{s}")
    p = pin(0.411)
    points = [
        p + v * 0.022,
        p,
        p - v * 0.032 - Z * 0.051,
        p + X * s * 0.061 - Z * 0.209,
        p + X * s * 0.148 + Y * 0.062 - Z * 0.317,
        p + X * s * 0.202 + Y * 0.073 - Z * 0.28,
    ]
    arc(points, lambda t: 0.0047 * (1 - 0.58 * t), w, brocade, 34, 5)
    stud(points[-1], 0.007, w, pearl)
mesh.finish("Orel's last round")


def pose(name, t, p, key, beat):
    def stitch(a, b, c, d):
        return beat("Attack", a / 89, b / 89, c / 89, d / 89)

    walk = float(name == "Move")
    part = stitch(2, 26, 47, 75)
    coil = stitch(7, 29, 33, 47)
    lance = stitch(34, 47, 47, 64)
    tug = stitch(48, 59, 61, 78)
    hurt = beat("Hit", 0.013, 0.163, 0.296, 0.861)
    rebound = beat("Hit", 0.235, 0.488, 0.56, 0.977)
    sew = beat("Victory", 0.09, 0.277, 0.754, 0.942)
    draw = beat("Victory", 0.32, 0.607, 0.732, 0.95)
    fall = beat("Yield", 0.033, 0.518)
    slump = beat("Yield", 0.313, 0.983)
    off = V(
        (
            0.017 * sin(p)
            + 0.033 * walk * cos(p)
            - 0.059 * coil
            + 0.093 * tug
            - 0.139 * hurt
            + 0.044 * rebound
            - 0.068 * draw
            + 0.088 * slump,
            0.018 * cos(p)
            + 0.073 * coil
            - 0.198 * lance
            + 0.026 * tug
            + 0.124 * hurt
            - 0.047 * rebound
            - 0.056 * sew
            + 0.067 * slump,
            0.012 * sin(p * 2)
            + 0.038 * walk * cos(p * 2)
            - 0.079 * coil
            - 0.048 * lance
            + 0.042 * tug
            - 0.084 * hurt
            - 0.037 * rebound
            + 0.051 * sew
            - 0.127 * fall
            - 0.019 * slump,
        )
    )
    key("Root", Q(), off)
    for i, (a, k, h) in enumerate(legs):
        phase = p + pi * ((i + i // 4) % 2) + 0.253 * (i % 4)
        goal = h + walk * (0.194 * F * cos(phase) + 0.13 * Z * max(0, sin(phase)) ** 2)
        top, low, slide = solve(a, k, h, a + off, goal, (k - a).normalized())
        key(f"Leg.{i}", top, slide)
        key(f"Shin.{i}", top.inverted() @ low)
        key(f"Foot.{i}", low.inverted())
    turn = Q(
        X,
        0.023 * cos(p)
        - 0.042 * walk
        - 0.122 * coil
        + 0.126 * lance
        - 0.093 * hurt
        + 0.124 * rebound
        - 0.118 * sew
        + 0.087 * fall,
    ) @ Q(
        Z,
        0.041 * sin(p)
        + 0.044 * walk * cos(p)
        - 0.114 * coil
        + 0.123 * tug
        - 0.12 * hurt
        + 0.119 * draw
        + 0.084 * slump,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            X,
            -0.034
            + 0.067 * cos(p)
            + 0.059 * walk
            - 0.189 * coil
            + 0.20 * lance
            - 0.244 * hurt
            + 0.186 * rebound
            - 0.19 * sew
            + 0.219 * slump,
        )
        @ Q(
            Z,
            -0.09 * sin(p)
            - 0.091 * walk * cos(p)
            + 0.156 * coil
            - 0.117 * tug
            + 0.191 * hurt
            - 0.211 * draw
            - 0.121 * slump,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Fang.{s}",
            Q(
                Z,
                s
                * (
                    0.087 * sin(3 * p + s)
                    + 0.17 * walk
                    + 0.219 * coil
                    - 0.167 * lance
                    + 0.23 * hurt
                    + 0.197 * sew * sin(6 * p)
                    - 0.144 * slump
                ),
            ),
        )
        flare = 0.26 * part + 0.17 * hurt + 0.181 * sew - 0.104 * draw + 0.25 * fall
        key(
            f"Arm.{s}",
            Q(
                Y,
                s
                * (
                    -0.041 * sin(p + s)
                    - 0.154 * walk
                    - 0.234 * coil
                    - 0.201 * lance
                    - 0.166 * hurt
                    - 0.461 * sew
                    - 0.248 * fall
                ),
            )
            @ Q(Z, flare * s * 0.435),
        )
        key(
            f"Forearm.{s}",
            Q(Z, s * flare)
            @ Q(
                X,
                0.047 * cos(p + s)
                - 0.151 * coil
                + 0.189 * tug
                - 0.186 * hurt
                - 0.319 * draw
                - 0.197 * fall,
            ),
        )
        key(
            f"Claw.{s}",
            Q(
                X,
                -0.114
                + 0.062 * sin(p + s)
                - 0.081 * walk
                - 0.226 * coil
                + 0.155 * tug
                + 0.074 * hurt
                - 0.298 * sew
                + 0.157 * draw
                + 0.056 * fall,
            )
            @ Q(
                Z,
                s
                * (
                    -0.021
                    + 0.056 * cos(p + s)
                    - 0.226 * part
                    + 0.163 * rebound
                    - 0.217 * draw
                    - 0.204 * fall
                ),
            ),
        )
        key(
            f"Pincer.{s}",
            Q(
                Z,
                s
                * (
                    -0.183
                    + 0.073 * sin(2 * p + s)
                    - 0.157 * walk
                    - 0.294 * coil
                    + 0.136 * lance
                    - 0.231 * hurt
                    + 0.157 * rebound
                    - 0.273 * sew * (1 + cos(6 * p))
                    + 0.105 * slump
                ),
            ),
        )
    # Transport the paired tips along the uncurling tail, compensating
    # for each preceding joint at the instant the needles arrive.
    parent = Q()
    for j in range(7):
        bend = Q(
            X,
            0.029 * sin(p - 0.43 * j)
            + 0.026 * walk * cos(2 * p - 0.422 * j)
            - 0.106 * coil
            + 0.081 * tug
            + 0.089 * hurt
            - 0.097 * rebound
            + 0.103 * sew * cos(0.447 * j)
            + 0.067 * draw * sin(2 * p - 0.63 * j)
            - 0.145 * fall * cos(0.54 * j),
        ) @ Q(
            Y,
            0.039 * cos(p - 0.46 * j)
            + 0.039 * walk * sin(p - 0.417 * j)
            - 0.041 * coil
            + 0.127 * tug
            + 0.113 * hurt
            - 0.077 * rebound
            + 0.143 * sew * sin(p * 2 - 0.21 * j)
            + 0.156 * slump,
        )
        direction = V((0, -1, (1.87, 0.91, 0.507, 0.178, -0.134, -0.48, -0.748)[j]))
        rest = tail[j + 1] - tail[j]
        goal = rest.rotation_difference(direction)
        local = bend.slerp(parent.inverted() @ goal, lance)
        key(f"Tail.{j}", local)
        parent = parent @ local
    for s, (start, d) in needles.items():
        aim = d.rotation_difference(V((-0.131 * s, -1, -0.493)))
        q = Q(
            Z,
            s
            * (
                0.079
                + 0.042 * sin(2 * p + s)
                + 0.066 * walk
                + 0.279 * coil
                - 0.114 * tug
                + 0.227 * hurt
                + 0.236 * sew * cos(4 * p)
                + 0.177 * slump
            ),
        ) @ Q(
            X,
            0.074 * cos(p + 0.339 * s)
            - 0.094 * walk
            - 0.269 * coil
            + 0.224 * tug
            + 0.216 * hurt
            - 0.217 * sew
            + 0.144 * draw
            - 0.282 * slump,
        )
        pin = q.slerp(parent.inverted() @ aim, lance)
        key(f"Needle.{s}", pin)
        key(
            f"Silk.{s}",
            (parent @ pin).inverted()
            @ Q(
                X,
                0.168 * sin(2 * p + s)
                + 0.296 * walk
                + 0.227 * coil
                + 0.671 * lance
                + 0.491 * tug
                - 0.442 * hurt
                + 0.57 * sew * sin(p * 2 + s)
                + 0.277 * slump,
            )
            @ Q(
                Y,
                s
                * (
                    0.267 * cos(p)
                    + 0.21 * sew
                    - 0.312 * tug
                    + 0.238 * hurt
                    - 0.146 * slump
                ),
            ),
        )


bake(rig, (108, 46, 89, 23, 101, 85), pose)
