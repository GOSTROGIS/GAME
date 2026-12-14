"""Counterpoise Frog. Measure of Water.
Blender 4.3.2 -- counterpoisefrog.py -- counterpoise_frog/model.glb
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
rng = random.Random(509824)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Counterpoise Frog", bpy.data.armatures.new("Wellward")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.479))
head = V((0, -0.412, 0.651))
jaw = head + V((0, -0.139, -0.034))
stone = V((0, 0.243, 1.117))
b = bones.new("Root")
b.head = root
b.tail = root + Y * 0.287
joint("Head", head, head + F * 0.274, "Root")
joint("Stone", stone, stone + Z * 0.231, "Root")
joint("Jaw", jaw, jaw + F * 0.233, "Head")
joint("Throat", jaw, jaw - Z * 0.157, "Jaw")
sides = (-1, 1)
legs = []
for s in sides:
    joint(
        f"Eye.{s}",
        head + V((s * 0.249, -0.198, 0.203)),
        head + V((s * 0.249, -0.318, 0.203)),
        "Head",
    )
    joint(
        f"Lid.{s}",
        head + V((s * 0.249, -0.198, 0.203)),
        head + V((s * 0.249, -0.198, 0.277)),
        "Head",
    )
    for j in range(2):
        a = V((s * (0.335 + 0.058 * j), -0.207 + 0.529 * j, 0.468))
        k = V((s * (0.659 + 0.104 * j), -0.408 + 0.498 * j, 0.31 + 0.113 * j))
        h = V((s * (0.727 - 0.132 * j), -0.632 + 1.266 * j, 0.087))
        i = len(legs)
        legs.append((a, k, h))
        joint(f"Thigh.{i}", a, k, "Root")
        joint(f"Shin.{i}", k, h, f"Thigh.{i}")
        joint(f"Palm.{i}", h, h + F * 0.116, f"Shin.{i}")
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


hide = mesh.front = surface(
    "Sump hide", (0.07, 0.052, 0.041), 0.347, 0.363, cloth="iron"
)
lichen = surface("Lichen", (0.421, 0.094, 0.026), 0.266, 0.62, cloth="iron")
silt = surface("Shell lime", (0.237, 0.185, 0.119), 0.192, 0.433, cloth="linen")
palm = surface("Bog peat", (0.112, 0.086, 0.058), 0.276, 0.443, cloth="iron")
water = surface("Bitterroot", (0.143, 0.061, 0.036), 0.133, 0.523, cloth="iron")
pupil = surface("Black slit", (0.008, 0.005, 0.004), 0.219, 0.209)
iris = surface("Iris", (0.503, 0.191, 0.036), 0.406, 0.217, 0.277)
glint = surface("White fleck", (0.759, 0.692, 0.52), 0.294, 0.249, 0.633)
rock = surface("Spotted granite", (0.123, 0.119, 0.103), 0.227, 0.641, cloth="iron")
rope = surface("Wet hemp", (0.194, 0.127, 0.073), 0.207, 0.494, cloth="linen")
iron = surface("Buckle", (0.089, 0.076, 0.067), 0.662, 0.451, cloth="iron")


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=rope):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def axes(d):
    u = d.orthogonal().normalized()
    return u, d.normalized().cross(u)


def ring(c, d, r, w, m=rope, gauge=0.006, n=22):
    u, v = axes(d)
    loop(c, r * u, r * v, gauge, w, m, n, 5)


body = group("Root")
face = group("Head")
chin = group("Jaw")


def flank(t, v):
    y, z, r, h = profile(
        [
            (-0.563, 0.617, 0.279, 0.196),
            (-0.313, 0.534, 0.451, 0.337),
            (-0.042, 0.483, 0.574, 0.358),
            (0.331, 0.472, 0.581, 0.333),
            (0.562, 0.461, 0.446, 0.224),
            (0.714, 0.451, 0.031, 0.044),
        ],
        t,
    )
    return V((r * sin(v * tau), y, z + h * cos(v * tau)))


for i in range(4):
    grid(
        31,
        14,
        lambda t, v: (flank(t, (v + i) / 4), body, (v, t)),
        hide if i in (0, 3) else palm,
    )
for i in range(315):
    t = rand(0.074, 0.883)
    v = rand(-0.314, 0.314)
    p = flank(t, v)
    r = rand(0.006, 0.026)
    oval(
        p,
        X * r,
        Y * r * 1.241,
        Z * r,
        rng.choice([palm, hide, hide, silt, rock]),
        body,
        7,
        4,
    )
# Dorsal loops are individually raised, with the hemp threaded beneath.
for s in sides:
    for i in range(5):
        c = flank(0.203 + 0.116 * i, s * 0.082)
        arc(
            [
                c - Y * 0.072 - Z * 0.041,
                c - Y * 0.033 + Z * 0.084,
                c + Y * 0.013 + Z * 0.104,
                c + Y * 0.068 + Z * 0.013,
                c + Y * 0.099 - Z * 0.071,
            ],
            lambda t: 0.019 + 0.029 * abs(2 * t - 1),
            body,
            hide,
            15,
            8,
        )
    for j in range(3):
        line(
            lambda t: flank(0.09 + 0.725 * t, s * (0.077 + 0.004 * j)) + Z * 0.052,
            0.018,
            body,
            rope if j % 2 else palm,
            26,
            5,
        )
        line(
            lambda t: flank(0.169 + 0.106 * t + 0.013 * j, s * (0.083 + 0.334 * t))
            + X * 0.018 * s,
            0.016,
            body,
            rope if j % 2 else palm,
            19,
            6,
        )
    stud(flank(0.192, s * 0.183), 0.051, body, rope)


def snout(t, v):
    y, z, r, h = profile(
        [
            (-0.497, 0.074, 0.069, 0.019),
            (-0.461, 0.086, 0.213, 0.056),
            (-0.321, 0.117, 0.337, 0.137),
            (-0.181, 0.138, 0.401, 0.163),
            (0.024, 0.083, 0.431, 0.186),
            (0.193, 0.051, 0.339, 0.151),
        ],
        t,
    )
    return head + V((r * sin(v * tau), y, z + h * cos(v * tau)))


grid(29, 43, lambda t, v: (snout(t, v), face, (v, t)), hide)
for i in range(114):
    t = rand(0.263, 0.884)
    v = rand(-0.262, 0.262)
    stud(snout(t, v), rand(0.004, 0.014), face, rng.choice([palm, hide, hide, silt]))
oval(
    head + V((0, -0.194, -0.009)), X * 0.393, Y * 0.296, Z * 0.109, pupil, face, 28, 12
)
oval(head + V((0, -0.174, -0.061)), X * 0.369, Y * 0.297, Z * 0.143, silt, chin, 28, 14)
pouch = group("Throat")
oval(
    head + V((0, -0.099, -0.167)), X * 0.318, Y * 0.232, Z * 0.157, silt, pouch, 34, 17
)
for j in range(-6, 7):
    a = j * 0.191
    arc(
        [
            head + V((j * 0.041, -0.372 + 0.014 * abs(j), -0.087)),
            head + V((0.322 * sin(a), -0.099 - 0.232 * cos(a), -0.173)),
            head + V((0.177 * sin(a), -0.131, -0.297)),
        ],
        0.006,
        pouch,
        water,
        15,
        5,
    )


def crease(t):
    x = t * 2 - 1
    return head + V(
        (x * 0.403, -0.483 + 0.404 * abs(x) ** 2.337, 0.041 - 0.141 * x * x)
    )


line(crease, 0.018, face, pupil, 43, 8)
line(lambda t: crease(t) + Z * 0.03, 0.026, face, palm, 43, 9)
line(lambda t: crease(t) - Z * 0.029, 0.024, chin, silt, 43, 9)
for j in range(37):
    stud(
        crease((j + 1) / 38) + Z * 0.029 + F * 0.021,
        0.011,
        face,
        rng.choice((silt, hide, palm)),
    )
for s in sides:
    p = head + V((s * 0.249, -0.198, 0.203))
    n = V((s * 0.547, -0.824, 0.143)).normalized()
    u = Z.cross(n).normalized()
    v = n.cross(u)
    oval(p + Y * 0.019, X * 0.146, Y * 0.159, Z * 0.127, palm, face, 25, 13)
    w = group(f"Eye.{s}")
    c = p + n * 0.091
    oval(c, u * 0.098, v * 0.097, n * 0.066, pupil, w, 29, 13)
    oval(c + n * 0.043, u * 0.081, v * 0.082, n * 0.033, iris, w, 27, 12)
    for j in range(29):
        d = u * cos(j * tau / 29) + v * sin(j * tau / 29)
        line(
            lambda t: c + n * (0.073 - 0.014 * t) + d * (0.033 + 0.036 * t),
            0.0029,
            w,
            water,
            4,
            4,
        )
    ring(c + n * 0.049, n, 0.079, w, rope, 0.004, 24)

    def slit(t, a):
        x = 0.074 * cos(a * tau) * t
        y = 0.017 * sin(a * tau) * t
        return (
            c
            + n * (0.0447 + 0.033 * sqrt(1 - (x / 0.081) ** 2 - (y / 0.082) ** 2))
            + u * x
            + v * y
        )

    grid(10, 32, lambda t, a: (slit(t, a), w, (t, a)), pupil, True)
    stud(c + n * 0.073 + v * 0.031 - u * 0.021, 0.008, w, glint)
    w = group(f"Lid.{s}")
    arc(
        [
            p - u * 0.113,
            p - u * 0.094 + n * 0.087 + v * 0.081,
            p + n * 0.096 + v * 0.11,
            p + u * 0.093 + n * 0.079 + v * 0.075,
            p + u * 0.129,
        ],
        0.03,
        w,
        hide,
        19,
        8,
    )
    nostril = head + V((s * 0.11, -0.398, 0.173))
    oval(nostril, X * 0.032, Y * 0.041, Z * 0.028, palm, face, 14, 8)
    stud(nostril + F * 0.024 + Z * 0.018, 0.016, face, pupil)
for i, (a, k, h) in enumerate(legs):
    s = 1 if a.x > 0 else -1
    hind = i % 2
    w = group(f"Thigh.{i}")
    oval(
        a.lerp(k, 0.384),
        X * (0.223 + 0.08 * hind),
        Y * (0.187 + 0.051 * hind),
        Z * (0.149 + 0.061 * hind),
        hide,
        w,
        23,
        13,
    )
    line(lambda t: a.lerp(k, t), lambda t: 0.107 + 0.077 * sin(t * pi), w, hide, 7, 14)
    for j in range(39):
        x = rand(0.041, 0.93)
        c = (
            a.lerp(k, x)
            + (X * s * 0.071 + Z * 0.129) * sin(x * pi)
            + Y * rand(-0.065, 0.065)
        )
        stud(c, 0.022, w, rng.choice((hide, palm, silt)))
    w = group(f"Shin.{i}")
    oval(k, X * 0.127, Y * 0.141, Z * 0.133, palm, w, 18, 11)
    line(
        lambda t: k.lerp(h, t),
        lambda t: 0.109 - 0.048 * t + 0.046 * sin(t * pi),
        w,
        hide,
        9,
        14,
    )
    for j in range(4):
        ring(h.lerp(k, 0.089 + j * 0.046), k - h, 0.076 + j * 0.008, w, palm, 0.009, 15)
    w = group(f"Palm.{i}")
    oval(h - Z * 0.031, X * 0.097, Y * 0.122, Z * 0.0556, palm, w, 17, 10)

    def toe(j, t):
        d = Q(Z, (j - 1.5) * 0.611 + s * 0.274) @ F
        return (
            h
            + d * (0.033 + t * (0.22 + 0.042 * cos(j)))
            + Z * (-0.033 - 0.038 * t + 0.024 * sin(t * pi))
        )

    for j in range(4):
        line(lambda t: toe(j, t), lambda t: 0.026 - 0.015 * t, w, palm, 14, 7)
        oval(toe(j, 1), X * 0.027, Y * 0.031, Z * 0.014, palm, w, 11, 7)
        if j < 3:
            grid(
                12,
                7,
                lambda t, v: (
                    toe(j, t * 0.736).lerp(toe(j + 1, t * 0.736), v)
                    - Z * 0.023 * sin(pi * v) * sin(pi * t),
                    w,
                    (v, t),
                ),
                water,
            )
# A worn stone and iron crown on a bridle woven around the dorsal ridges.
w = group("Stone")


def block(t, v):
    def soft(x):
        return (1 if x >= 0 else -1) * abs(x) ** 0.48

    h = soft(cos(pi * t))
    r = abs(sin(pi * t)) ** 0.48
    grain = 0.008 * sin(v * 127 + t * 39) * cos(77 * t + v * 61)
    return stone + V(
        (
            (0.283 + grain) * soft(cos(v * tau)) * r,
            (0.264 + grain) * soft(sin(v * tau)) * r,
            0.218 * h + grain,
        )
    )


grid(25, 43, lambda t, v: (block(t, v), w, (v, t)), rock)
for j in range(144):
    t = rand(0.229, 0.849)
    v = rand(0.396, 0.666)
    stud(block(t, v), rand(0.006, 0.021), w, rng.choice([lichen, lichen, silt, rock]))
loop(stone + Z * 0.251, X * 0.083, Z * 0.083, 0.024, w, iron, 22, 7)
for s in sides:
    for j in range(3):
        offset = Y * (0.017 * j - 0.014)
        line(
            lambda t: block(t, 0.25 + 0.25 * s) + offset + X * 0.011 * s,
            0.015,
            w,
            rope if j % 2 else palm,
            23,
            6,
        )
        q = flank(0.283, s * 0.078) + Z * 0.063 + offset
        r = stone + V((s * 0.221, -0.183, 0.147)) + offset
        line(
            lambda t: q.lerp(r, t) + Z * 0.076 * sin(t * pi),
            0.014,
            lambda t: mix("Root", "Stone", t),
            rope if j % 2 else palm,
            21,
            6,
        )
        line(
            lambda t: block(t, 0.25 * s) + X * (0.017 * j - 0.014),
            0.015,
            w,
            rope if j % 2 else palm,
            23,
            6,
        )
    stud(stone + V((s * 0.213, -0.183, 0.147)), 0.049, w, rope)
mesh.finish("Measure of Water")


def pose(name, t, p, key, beat):
    def well(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    pull = well(1, 17, 24, 38)
    crouch = well(11, 28, 34, 44)
    leap = well(29, 41, 51, 63)
    cast = well(18, 48, 48, 78)
    settle = well(52, 68, 71, 86)
    hit = beat("Hit", 0.016, 0.144, 0.24, 0.573)
    splash = beat("Hit", 0.218, 0.518, 0.713, 0.941)
    croak = beat("Victory", 0.024, 0.177, 0.322, 0.532)
    raise_ = beat("Victory", 0.273, 0.563, 0.71, 0.966)
    fold = beat("Yield", 0.034, 0.551)
    lay = beat("Yield", 0.344, 0.931)
    off = V(
        (
            0.019 * sin(p)
            + 0.042 * walk * cos(p)
            - 0.057 * pull
            + 0.073 * crouch
            - 0.027 * leap
            + 0.073 * settle
            + 0.079 * hit
            - 0.061 * splash
            + 0.073 * croak
            - 0.054 * raise_
            + 0.084 * fold,
            0.016 * cos(p)
            + 0.069 * pull
            + 0.082 * crouch
            - 0.113 * leap
            + 0.07 * settle
            + 0.117 * hit
            - 0.074 * splash
            + 0.093 * croak
            - 0.087 * raise_
            + 0.091 * lay,
            0.017 * sin(p)
            + 0.069 * walk * cos(p) ** 2
            + 0.023 * pull
            - 0.073 * crouch
            + 0.106 * leap
            - 0.041 * settle
            - 0.061 * hit
            + 0.063 * splash
            - 0.052 * croak
            + 0.11 * raise_
            - 0.052 * fold
            - 0.024 * lay,
        )
    )
    key("Root", Q(), off)
    for i, (a, k, h) in enumerate(legs):
        phase = p + pi * (i in (1, 2)) + 0.231 * (i % 2)
        goal = h + walk * (0.133 * F * cos(phase) + 0.117 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, (k - a).normalized() + Z * 0.422)
        key(f"Thigh.{i}", top, slide)
        key(f"Shin.{i}", top.inverted() @ lo)
        key(f"Palm.{i}", lo.inverted())
    key(
        "Head",
        Q(
            Z,
            0.071 * sin(p)
            + 0.123 * walk * cos(p)
            - 0.137 * pull
            + 0.173 * crouch
            - 0.139 * leap
            + 0.147 * settle
            + 0.194 * hit
            - 0.177 * splash
            + 0.167 * croak
            - 0.251 * raise_
            + 0.213 * fold,
        )
        @ Q(
            X,
            0.05 * cos(p)
            + 0.096 * walk
            - 0.16 * pull
            + 0.217 * crouch
            - 0.116 * leap
            + 0.13 * settle
            - 0.208 * hit
            + 0.147 * splash
            - 0.266 * croak
            - 0.239 * raise_
            + 0.242 * lay,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.034
            + 0.029 * cos(p * 2)
            + 0.076 * walk
            + 0.139 * pull
            - 0.016 * crouch
            + 0.183 * leap
            + 0.056 * settle
            + 0.194 * hit
            + 0.036 * splash
            + 0.317 * croak
            + 0.226 * raise_
            + 0.147 * fold,
        ),
    )
    key(
        "Throat",
        Q(
            Y,
            0.077 * sin(p)
            + 0.124 * walk
            + 0.144 * pull
            - 0.231 * crouch
            + 0.271 * leap
            - 0.143 * settle
            + 0.231 * hit
            - 0.192 * splash
            + 0.238 * croak
            - 0.217 * raise_
            + 0.217 * lay,
        ),
        F * (0.027 + 0.024 * cos(p) + 0.069 * pull + 0.132 * croak + 0.077 * raise_),
    )
    for s in sides:
        key(
            f"Eye.{s}",
            Q(
                Z,
                0.13 * sin(p + s)
                + 0.121 * walk
                + 0.239 * pull
                - 0.216 * crouch
                + 0.174 * leap
                - 0.123 * settle
                + 0.306 * hit
                - 0.19 * splash
                - 0.159 * croak
                + 0.27 * raise_
                + 0.146 * lay,
            ),
        )
        key(
            f"Lid.{s}",
            Q(
                X,
                0.076 * cos(p + s)
                + 0.153 * walk
                + 0.114 * pull
                + 0.536 * crouch
                - 0.163 * leap
                + 0.274 * settle
                + 0.741 * hit
                - 0.119 * splash
                + 0.331 * croak
                - 0.101 * raise_
                + 0.844 * lay,
            ),
        )
    # The bridle extends to a high crest, falls steeply, then rewinds.
    drift = V(
        (
            0.021 * sin(p)
            + 0.093 * walk * sin(p)
            + 0.137 * pull
            - 0.163 * crouch
            + 0.114 * settle
            + 0.116 * hit
            - 0.089 * splash
            + 0.092 * croak
            - 0.141 * raise_
            + 0.227 * fold,
            0.028 * cos(p)
            + 0.098 * pull
            - 0.093 * hit
            + 0.114 * croak
            - 0.067 * raise_
            + 0.097 * lay,
            0.033 * (1 + sin(p))
            + 0.081 * walk * (1 + cos(p))
            + 0.271 * pull
            + 0.117 * hit
            + 0.137 * splash
            + 0.148 * croak
            + 0.232 * raise_,
        )
    )
    target = (stone + off + drift).lerp(V((0, -2.161, 0.363)), cast) + Z * 1.179 * sin(
        pi * cast
    )
    key(
        "Stone",
        Q(
            Y,
            0.118 * sin(p)
            + 0.197 * walk * cos(p)
            - 0.326 * pull
            + 0.473 * crouch
            - 0.277 * leap
            + 0.239 * settle
            + 0.414 * hit
            - 0.217 * splash
            + 0.177 * croak
            - 0.294 * raise_
            + 0.587 * fold,
        )
        @ Q(
            X,
            0.117 * cos(p)
            + 0.174 * walk
            - 0.226 * pull
            - 0.237 * crouch
            + 0.419 * leap
            - 0.241 * settle
            + 0.279 * hit
            - 0.194 * splash
            + 0.267 * croak
            - 0.204 * raise_
            + 0.449 * lay,
        ),
        target - stone - off,
    )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
