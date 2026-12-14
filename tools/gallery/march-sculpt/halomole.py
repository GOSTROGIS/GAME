"""Halo Mole. The Open Side.
Blender 4.3.2 -- halomole.py -- halo_mole/model.glb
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
rng = random.Random(499278)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Halo Mole", bpy.data.armatures.new("Dawn tunneler")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.453))
head = V((0, -0.484, 0.534))
halo = V((0, -0.653, 1.034))
nose = head + V((0, -0.583, 0.127))
b = bones.new("Root")
b.head = root
b.tail = root + Y * 0.301
joint("Head", head, head + F * 0.338, "Root")
joint("Halo", halo, halo + Z * 0.119, "Head")
joint("Nose", nose, nose + F * 0.06, "Head")
joint("Tail", V((0, 0.69, 0.364)), V((0, 1.02, 0.218)), "Root")
sides = (-1, 1)
legs = []
for s in sides:
    joint(f"Feeler.{s}", nose + X * 0.057 * s, nose + X * 0.29 * s, "Head")
    for j in range(2):
        a = V((s * (0.231 - 0.026 * j), -0.253 + 0.701 * j, 0.438))
        k = V((s * (0.541 - 0.104 * j), -0.439 + 0.973 * j, 0.311))
        h = V((s * (0.589 - 0.13 * j), -0.712 + 1.116 * j, 0.141 - 0.053 * j))
        i = len(legs)
        legs.append((a, k, h))
        joint(f"Shoulder.{i}", a, k, "Root")
        joint(f"Elbow.{i}", k, h, f"Shoulder.{i}")
        joint(f"Palm.{i}", h, h + F * 0.141, f"Elbow.{i}")
joint("Light", halo + F * 0.364, halo + F * 0.451, "Halo")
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


coat = mesh.front = surface(
    "Velvet coat", (0.017, 0.012, 0.012), 0.156, 0.763, cloth="linen"
)
ink = surface("Ink", (0.009, 0.006, 0.006), 0.201, 0.636, cloth="iron")
soft = surface("Marten", (0.032, 0.019, 0.017), 0.177, 0.616, cloth="linen")
claw = surface("Claw", (0.269, 0.189, 0.129), 0.197, 0.413, cloth="iron")
snout = surface("Snout", (0.264, 0.096, 0.069), 0.178, 0.458, cloth="linen")
palm = surface("Mittens", (0.156, 0.082, 0.059), 0.143, 0.531, cloth="iron")
dawn = surface("Dawn", (0.517, 0.295, 0.071), 0.838, 0.343, cloth="iron")
star = surface("Star", (0.977, 0.534, 0.114), 0.326, 0.271, 1.271)
shadow = surface("Old brass", (0.147, 0.078, 0.016), 0.624, 0.384, cloth="iron")


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=dawn):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def axes(d):
    u = d.orthogonal().normalized()
    return u, d.normalized().cross(u)


def ring(c, d, r, w, m=dawn, gauge=0.006, n=22):
    u, v = axes(d)
    loop(c, r * u, r * v, gauge, w, m, n, 5)


body = group("Root")
face = group("Head")


def fur(c, a, b, r, w, n):
    oval(c, a, b, r, coat, w, 28, 18)
    for j in range(n):
        theta = rand(0, tau)
        h = rand(-0.79, 1)
        d = (a * sin(theta) + b * cos(theta)) * sqrt(1 - h * h) + r * h
        p = c + d * 0.954
        q = c + d * 1.019
        v = Y * rand(0.043, 0.087) + X * rand(-0.014, 0.014) - Z * rand(0.003, 0.012)
        arc(
            [p, q + v * 0.443, q + v],
            lambda t: 0.006 * (1 - t) + 0.0004,
            w,
            rng.choice((soft, coat, ink, coat)),
            3,
            4,
        )


fur(root + Y * 0.084, X * 0.418, Y * 0.743, Z * 0.352, body, 901)
fur(root + Y * 0.408, Z * 0.368, Y * 0.468, -X * 0.451, body, 616)
tail = group("Tail")
arc(
    [
        V((0, 0.684, 0.356)),
        V((0, 0.827, 0.277)),
        V((-0.12, 1.052, 0.228)),
        V((-0.19, 1.183, 0.169)),
        V((-0.184, 1.318, 0.197)),
    ],
    lambda t: 0.049 - 0.044 * t,
    tail,
    palm,
    23,
    9,
)


def profile_head(t, v):
    y, z, r, h = profile(
        [
            (-0.586, 0.127, 0.037, 0.036),
            (-0.446, 0.091, 0.101, 0.096),
            (-0.273, 0.064, 0.211, 0.172),
            (-0.103, 0.047, 0.286, 0.228),
            (0.041, 0.022, 0.294, 0.254),
            (0.208, -0.037, 0.226, 0.195),
        ],
        t,
    )
    return head + V((r * sin(v * tau), y, z + h * cos(v * tau)))


grid(24, 39, lambda t, v: (profile_head(t, v), face, (v, t)), coat)
for i in range(489):
    t = rand(0.071, 0.911)
    v = rand(-0.416, 0.416)
    a = profile_head(t, v)
    n = V((sin(v * tau), -0.34, cos(v * tau)))
    arc(
        [
            a - n * 0.007,
            a + n * 0.008 + Y * 0.028,
            a + n * 0.011 + Y * 0.052 - Z * 0.016,
        ],
        lambda t: 0.0041 - 0.0039 * t,
        face,
        rng.choice((coat, soft, ink)),
        4,
        4,
    )
w = group("Nose")
oval(nose, X * 0.071, Y * 0.044, Z * 0.057, snout, w, 24, 14)
for j in range(17):
    a = tau * j / 17
    n = X * sin(a) + Z * cos(a)
    arc(
        [
            nose + n * 0.018 + F * 0.047,
            nose + n * 0.045 + F * 0.039,
            nose + n * 0.071 + F * 0.047,
            nose + n * 0.082 + F * 0.032,
        ],
        lambda t: 0.009 - 0.006 * t,
        w,
        snout,
        7,
        5,
    )
for s in sides:
    oval(
        nose + X * 0.021 * s + F * 0.041, X * 0.009, Y * 0.005, Z * 0.017, ink, w, 13, 6
    )
    eye = head + V((s * 0.219, -0.236, 0.113))
    oval(eye, X * 0.023, Y * 0.026, Z * 0.024, ink, face, 13, 8)
    stud(eye + V((s * 0.018, -0.011, 0.009)), 0.005, face, dawn)
    for j in range(19):
        a = nose + V((s * rand(0.049, 0.069), rand(0.008, 0.131), rand(-0.054, 0.051)))
        v = V((s * rand(0.146, 0.292), rand(-0.169, 0.091), rand(-0.213, 0.192)))
        arc(
            [a, a + v * 0.436 + Z * 0.033, a + v],
            lambda t: 0.0027 - 0.0024 * t,
            group(f"Feeler.{s}"),
            claw,
            11,
            4,
        )
# Each claw rises from a separate callused digit and curves all the way into the soil.
for i, (a, k, h) in enumerate(legs):
    s = 1 if a.x > 0 else -1
    front = i % 2 == 0
    scale = 1 if front else 0.634
    upper = group(f"Shoulder.{i}")
    lower = group(f"Elbow.{i}")
    foot = group(f"Palm.{i}")
    fur(a.lerp(k, 0.39), X * 0.223, Y * 0.227, Z * 0.191, upper, 121)
    line(lambda t: a.lerp(k, t), lambda t: 0.173 - 0.059 * t, upper, coat, 8, 14)
    # Seal the outside of the bend even at full reach.
    oval(k, X * 0.154, Y * 0.152, Z * 0.151, coat, upper, 25, 14)
    fur(k.lerp(h, 0.303), X * 0.155 * scale, Y * 0.199, Z * 0.146 * scale, lower, 151)
    line(
        lambda t: k.lerp(h, t),
        lambda t: (0.132 - 0.061 * t) * scale,
        lower,
        soft,
        8,
        15,
    )
    oval(h, X * 0.197 * scale, Y * 0.149 * scale, Z * 0.089 * scale, palm, foot, 21, 11)
    oval(
        V((h.x, h.y, h.z * 0.5 + 0.00019)),
        X * 0.126 * scale,
        Y * 0.086 * scale,
        Z * (h.z * 0.5 - 0.00019),
        palm,
        foot,
        17,
        8,
    )
    for j in range(-2, 3):
        d = Q(Z, j * 0.261) @ F
        c = (
            h
            + (
                X * 0.066 * j
                + F * (0.09 - 0.016 * abs(j))
                + Z * (0.016 - 0.014 * abs(j))
            )
            * scale
        )
        oval(
            c,
            d * 0.091 * scale,
            Z * 0.061 * scale,
            d.cross(Z) * 0.044 * scale,
            palm,
            foot,
            12,
            9,
        )
        for k0 in range(3):
            ring(
                c + d * (0.031 + 0.014 * k0) * scale,
                d,
                0.043 * scale,
                foot,
                soft,
                0.004 * scale,
                11,
            )
        tip = c + d * (0.212 - 0.021 * abs(j)) * scale
        tip.z = 0.004

        def clawspine(t):
            return path(
                [
                    c + d * 0.056 * scale,
                    c + d * 0.134 * scale + Z * 0.016 * scale,
                    tip - d * 0.016 * scale + Z * 0.054 * scale,
                    tip,
                ],
                t,
            )

        line(
            clawspine,
            lambda t: 0.041 * scale * (1 - t**1.47) + 0.001,
            foot,
            claw,
            14,
            10,
        )
        for h0 in (-1, 1):
            line(
                lambda t: clawspine(t)
                + d.cross(Z) * 0.029 * h0 * scale * (1 - t**1.47),
                lambda t: 0.004 * scale * (1 - t) + 0.0005,
                foot,
                palm,
                9,
                4,
            )
# Dawn worn thin. Broken ends taper unevenly at the front.
w = group("Halo")


def band(t, v):
    a = 0.202 + t * (tau - 0.431) + 0.048 * sin(7 * v) * abs(2 * t - 1) ** 26
    return halo + V(
        (
            0.411 * sin(a),
            -0.364 * cos(a),
            0.047 * (v * 2 - 1) + 0.073 * sin(a) + 0.013 * cos(3 * a),
        )
    )


grid(106, 9, lambda t, v: (band(t, v), w, (t, v)), dawn)
for n in (0, 1):
    line(lambda t: band(t, n), 0.008, w, dawn, 113, 6)
for j in range(17):
    t = 0.036 + j * 0.058
    n = (band(t, 0.5) - halo).normalized()
    u = Z.cross(n).normalized()
    p = band(t, 0.5) + n * 0.004
    ring(p, n, 0.029, w, shadow, 0.004, 13)
    for k in range(8):
        d = Q(n, k * pi / 4) @ u
        line(lambda t: p + d * 0.041 * t, 0.003, w, shadow, 2, 4)
    stud(p, 0.012, w, star if j % 3 == 0 else dawn)
for j in range(3):
    t = 0.126 + j * 0.374
    a = profile_head(0.567, (1 - j) * 0.106)
    b = band(t, 0)
    line(
        lambda t: a.lerp(b, t) - F * 0.019 * sin(t * pi),
        0.006,
        lambda t: mix("Head", "Halo", t),
        dawn,
        13,
        6,
    )
    stud(a, 0.019, face, dawn)
    stud(b, 0.014, w, dawn)
w = group("Light")
c = halo + F * 0.364
for j in range(12):
    d = Q(Y, tau * j / 12) @ X
    line(
        lambda t: c + d * t * (0.083 if j % 2 else 0.119),
        lambda t: 0.014 - 0.013 * t,
        w,
        star,
        5,
        6,
    )
ring(c, Y, 0.051, w, dawn, 0.011, 22)
mesh.finish("The Open Side")


def pose(name, t, p, key, beat):
    def open_(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    dig = open_(1, 12, 17, 32)
    rake = open_(12, 25, 31, 44)
    tip = open_(23, 37, 44, 57)
    shine = open_(35, 48, 48, 64)
    back = open_(46, 59, 66, 84)
    hit = beat("Hit", 0.014, 0.149, 0.239, 0.574)
    recoil = beat("Hit", 0.22, 0.527, 0.697, 0.924)
    search = beat("Victory", 0.023, 0.198, 0.323, 0.552)
    rise = beat("Victory", 0.281, 0.543, 0.72, 0.964)
    rest = beat("Yield", 0.019, 0.468)
    fall = beat("Yield", 0.302, 0.949)
    off = V(
        (
            0.018 * sin(p)
            + 0.053 * walk * cos(p)
            - 0.086 * dig
            + 0.079 * rake
            - 0.071 * tip
            + 0.073 * back
            + 0.104 * hit
            - 0.063 * recoil
            + 0.089 * search
            - 0.063 * rise
            + 0.109 * rest,
            0.016 * cos(p)
            + 0.041 * dig
            - 0.079 * rake
            + 0.091 * tip
            - 0.139 * shine
            + 0.111 * back
            + 0.137 * hit
            - 0.076 * recoil
            + 0.091 * search
            - 0.084 * rise
            + 0.093 * fall,
            0.013 * sin(p)
            + 0.048 * walk * cos(p * 2) ** 2
            + 0.047 * dig
            - 0.029 * rake
            + 0.094 * tip
            - 0.047 * shine
            + 0.044 * back
            - 0.041 * hit
            + 0.059 * recoil
            + 0.073 * search
            + 0.093 * rise
            - 0.011 * rest
            - 0.008 * fall,
        )
    )
    key("Root", Q(), off)
    for i, (a, k, h) in enumerate(legs):
        phase = p + pi * (i in (1, 2)) + 0.194 * (i % 2)
        goal = h + walk * (0.173 * F * cos(phase) + 0.083 * Z * max(0, sin(phase)) ** 2)
        if i in (0, 2):
            paw = dig if i == 0 else rake
            goal += F * (0.146 * paw - 0.071 * back) + Z * (
                0.143 * paw + 0.056 * search + 0.059 * rise
            )
        top, lo, slide = solve(a, k, h, a + off, goal, (k - a).normalized() + Z * 0.377)
        key(f"Shoulder.{i}", top, slide)
        key(f"Elbow.{i}", top.inverted() @ lo)
        key(f"Palm.{i}", lo.inverted())
    neck = Q(
        Z,
        0.104 * sin(p)
        + 0.151 * walk * cos(p)
        - 0.264 * dig
        + 0.314 * rake
        - 0.166 * tip
        + 0.166 * back
        + 0.34 * hit
        - 0.223 * recoil
        + 0.311 * search
        - 0.311 * rise
        + 0.301 * fall,
    ) @ Q(
        X,
        0.074 * cos(p)
        + 0.096 * walk
        + 0.117 * dig
        + 0.163 * rake
        - 0.313 * tip
        + 0.228 * shine
        - 0.184 * back
        - 0.221 * hit
        + 0.137 * recoil
        - 0.141 * search
        - 0.197 * rise
        + 0.214 * rest,
    )
    key("Head", neck)
    turn = Q(
        Y,
        0.126 * cos(p)
        + 0.193 * walk * sin(p)
        - 0.389 * dig
        + 0.398 * rake
        - 0.694 * tip
        + 0.34 * shine
        - 0.237 * back
        + 0.417 * hit
        - 0.179 * recoil
        + 0.423 * search
        - 0.361 * rise
        + 0.803 * fall,
    ) @ Q(
        Z,
        0.087 * sin(p)
        - 0.136 * walk
        + 0.128 * dig
        - 0.214 * rake
        + 0.273 * tip
        - 0.171 * back
        - 0.257 * hit
        + 0.171 * recoil
        - 0.248 * search
        + 0.392 * rise
        - 0.31 * rest,
    )
    key("Halo", turn)
    key(
        "Nose",
        Q(
            X,
            0.134 * sin(3 * p)
            - 0.171 * walk
            + 0.211 * dig
            - 0.143 * rake
            + 0.123 * tip
            - 0.146 * back
            - 0.19 * hit
            + 0.137 * recoil
            + 0.188 * search
            - 0.186 * rise
            + 0.218 * fall,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.259 * sin(p)
            + 0.342 * walk * cos(p)
            + 0.277 * dig
            - 0.417 * rake
            + 0.348 * tip
            - 0.298 * back
            - 0.47 * hit
            + 0.276 * recoil
            - 0.356 * search
            + 0.409 * rise
            + 0.626 * rest,
        ),
    )
    for s in sides:
        key(
            f"Feeler.{s}",
            Q(
                Y,
                s
                * (
                    0.136 * sin(2 * p + s)
                    + 0.147 * walk
                    - 0.227 * dig
                    + 0.19 * rake
                    - 0.173 * tip
                    + 0.284 * shine
                    + 0.172 * back
                    - 0.299 * hit
                    + 0.23 * recoil
                    + 0.228 * search
                    - 0.314 * rise
                    - 0.271 * rest
                ),
            ),
        )
    c = head + off + neck @ (halo - head)
    orientation = neck @ turn
    key(
        "Light",
        Q(
            Y,
            0.183 * sin(p)
            + 0.331 * walk
            - 0.261 * dig
            + 0.414 * rake
            - 0.67 * tip
            + 1.474 * shine
            - 0.388 * back
            + 0.343 * hit
            - 0.213 * recoil
            + 0.388 * search
            - 0.571 * rise
            - 0.381 * fall,
        ),
        (orientation.inverted() @ (V((0, -2.071, 0.697)) - c) - F * 0.364) * shine,
    )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
