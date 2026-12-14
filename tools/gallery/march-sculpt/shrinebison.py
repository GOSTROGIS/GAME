"""Shrine Bison • Hollow Abbey. Blender 4.3 -- model.glb."""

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
    "Shrine Bison",
    bpy.data.armatures.new("Petition under the pearl"),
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
from stride import plant

c = Z * 1.063
bones["Root"].head = c
bones["Root"].tail = c + Z * 0.209
h = F * 1.002 + Z * 1.294
m = h + F * 0.546 - Z * 0.334
hump = F * 0.217 + Z * 1.799
tail = Y * 0.932 + Z * 1.409
joint("Breast", c, c + 0.19 * Z, "Root")
joint("Head", h, h + 0.269 * F, "Breast")
joint("Jaw", m, m + 0.174 * F, "Head")
joint("Tail", tail, tail - 0.235 * Z, "Breast")
joint("Hump", hump, hump + 0.297 * Z, "Breast")
legs = {}
for s in sides:
    for n in ("Fore", "Hind"):
        side = n == "Fore"
        a = V((s * 0.299, (-0.57 if side else 0.594), 1.174))
        b = V((s * 0.331, (-0.476 if side else 0.833) + s * 0.05, 0.638))
        g = V((s * 0.353, (-0.679 if side else 0.591) + s * 0.137, 0.189))
        name = f"{n}.{s}"
        legs[name] = (a, b, g, g + 0.124 * F)
        joint(name, a, b, "Root")
        joint(name + ".Lower", b, g, name)
        joint(name + ".Foot", g, g + 0.124 * F, name + ".Lower")
    hook = hump + X * s * 0.546 + Z * 0.193 + F * 0.138
    joint(f"Note.{s}", hook, hook - 0.461 * Z, "Hump")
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


def rod(a, b, r, w, m, k=10):
    tube(lambda t: a.lerp(b, t), r, w, m, 2, k)


def rim(c, x, y, r, w, m, k=22):
    tube(lambda t: c + x * cos(t * tau) + y * sin(t * tau), r, w, m, k, 6)


wool = mesh.front = finish("Prayer wool", (0.294, 0.183, 0.104), 0.088, 0.762)
pearl = finish("Amber pearl", (0.762, 0.571, 0.369), 0.347, 0.214)
red = finish("Ritual red", (0.217, 0.019, 0.011), 0.291, 0.639)
paper = finish("Faded note", (0.573, 0.391, 0.227), 0.158, 0.69)
mud = finish("Rain stain", (0.064, 0.032, 0.019), 0.069, 0.733)
gilt = finish("Petition gold", (0.564, 0.282, 0.091), 0.789, 0.359)
horn = finish("Ox horn", (0.591, 0.438, 0.283), 0.238, 0.379)
H, B, A = map(group, ("Head", "Breast", "Hump"))


def bead(c, r, w, m=gilt):
    oval(c, r * X, r * Y, r * Z, m, w, 8, 5)


def lock(a, d, w, m, r=0.061):
    q = rand(-1, 1)
    tube(
        lambda t: a + d * t + X * q * 0.033 * sin(t * 7) + Y * 0.048 * sin(pi * t),
        lambda t: r * (1 - t) ** 0.743 * (1 + 0.21 * sin(11 * t + q)) + 0.001,
        w,
        m,
        9,
        6,
    )


def shag(a, x, y, z, w, rows, cols, length):
    for i in range(rows):
        phi = -0.682 + 1.43 * i / rows
        for j in range(cols):
            q = (j + rand(-0.28, 0.28)) * tau / cols
            d = X * cos(q) + Y * sin(q)
            p = a + cos(phi) * (X * cos(q) * x + Y * sin(q) * y) + Z * z * sin(phi)
            lock(
                p,
                d * 0.058 - Z * length * rand(0.851, 1.349),
                w,
                wool if rand(0, 1) > 0.158 else mud,
                0.058,
            )


back = c + 0.251 * Z
oval(back, X * 0.576, Y * 1.071, Z * 0.661, wool, B, 24, 14)
oval(hump, X * 0.642, Y * 0.801, Z * 0.646, pearl, A, 32, 18)
shag(back, 0.562, 1.052, 0.641, B, 5, 41, 0.352)
oval(h, X * 0.443, Y * 0.463, Z * 0.549, wool, H, 20, 14)
oval(h + 0.247 * F - 0.202 * Z, X * 0.294, Y * 0.366, Z * 0.308, wool, H, 19, 12)
shag(h, 0.413, 0.457, 0.506, H, 4, 26, 0.333)
# Crown
# Part the long forelock around the two eye sockets, then comb short hair over the nose.
for j in range(31):
    t = (j - 15) / 15
    for i in range(3):
        x = 0.283 * t
        z = 0.51 - 0.128 * i - 0.102 * t * t
        front = 0.463 * sqrt(max(0.026, 1 - (z / 0.549) ** 2 - (x / 0.443) ** 2))
        a = h + X * x + Z * z + F * (front + 0.026)
        lock(
            a,
            F * (0.193 - 0.049 * i)
            + X * 0.038 * t
            - Z * (0.227 - 0.102 * t * t + 0.019 * cos(j)),
            H,
            wool if j % 6 else mud,
            0.038,
        )
for j in range(23):
    t = (j - 11) / 11
    x = 0.163 * t
    p = h + X * x + Z * 0.062 + F * (0.514 - 0.052 * t * t)
    lock(p, F * 0.122 - Z * 0.21, H, wool, 0.028)
oval(m, X * 0.233, Y * 0.143, Z * 0.129, mud, H, 19, 10)
oval(m - 0.087 * Z, X * 0.193, Y * 0.119, Z * 0.079, wool, group("Jaw"), 13, 8)
for j in range(21):
    a = m + X * rand(-0.163, 0.163) + Y * rand(0.036, 0.193) - Z * 0.101
    lock(a, -Z * rand(0.216, 0.426) + Y * 0.057, group("Jaw"), wool, 0.046)
for s in sides:
    e = h + s * X * 0.247 + F * 0.396 - Z * 0.071
    oval(e, X * 0.065, Y * 0.046, Z * 0.05, mud, H, 14, 8)
    oval(e + 0.041 * F, X * 0.032, Y * 0.022, Z * 0.033, gilt, H, 12, 7)
    bead(e + 0.061 * F, 0.018, H, mud)
    bead(e + 0.078 * F + 0.011 * Z, 0.007, H, pearl)
    tube(
        lambda t: e + X * s * (t - 0.44) * 0.183 + Z * (0.024 + 0.052 * t) + F * 0.016,
        lambda t: 0.026 + 0.024 * sin(pi * t),
        H,
        wool,
        9,
        6,
    )
    p = m + F * 0.133 + s * X * 0.091
    oval(p, X * 0.046, Y * 0.033, Z * 0.036, mud, H, 12, 6)
    rim(p, X * 0.051, Z * 0.033, 0.009, H, wool)

    def tine(t):
        return (
            h
            + X * s * (0.304 + 0.451 * sin(t * 2.246))
            + Z * (0.116 + 0.513 * t * t)
            + F * (0.193 + 0.086 * sin(6 * t))
        )

    tube(tine, lambda t: 0.134 * (1 - t) ** 0.733 + 0.002, H, horn, 28, 12)
    for j in range(10):
        u = 0.069 + j * 0.082
        a = tine(u)
        d = (tine(u + 0.001) - a).normalized()
        y = d.cross(Y).normalized()
        z = d.cross(y)
        r = 0.134 * (1 - u) ** 0.733 + 0.003
        rim(a, r * y, r * z, 0.008 if j % 3 else 0.013, H, gilt, 14)
    a = tine(0.538)
    rod(a, a - 0.306 * Z, 0.006, H, gilt)
    oval(a - 0.328 * Z, X * 0.024, Y * 0.024, Z * 0.043, pearl, H, 8, 5)
    for j in range(12):
        p = h + X * s * (0.052 + 0.021 * j) + F * 0.292 + Z * 0.371
        lock(p, F * 0.149 - Z * (0.251 + 0.088 * cos(j)), H, wool, 0.062)
    for j in range(5):
        p = h + X * s * 0.064 + F * (0.016 + 0.061 * j) + Z * (0.55 - 0.037 * j)
        tube(lambda t: p + X * s * 0.104 * t - Z * 0.082 * t, 0.01, H, red, 5, 5)
for n, (a, b, g, f) in legs.items():
    w = group(n)
    tube(lambda t: a.lerp(b, t), lambda t: 0.216 - 0.094 * t, w, wool, 13, 11)
    shag(a.lerp(b, 0.439), 0.169, 0.161, 0.273, w, 3, 10, 0.209)
    w = group(n + ".Lower")
    oval(b, X * 0.129, Y * 0.131, Z * 0.132, wool, w, 11, 7)
    tube(
        lambda t: b.lerp(g, t),
        lambda t: 0.099 + 0.023 * cos(t * pi) ** 4,
        w,
        wool,
        12,
        9,
    )
    for k in range(10):
        d = X * cos(k * tau / 10) + Y * sin(k * tau / 10)
        lock(b + d * 0.089, d * 0.037 - Z * 0.211, w, wool, 0.046)
    rim(g + 0.047 * Z, 0.127 * X, 0.137 * Y, 0.023, w, gilt, 16)
    w = group(n + ".Foot")
    for s in sides:
        a = g + s * 0.069 * X + F * 0.059 - 0.091 * Z
        oval(a, X * 0.068, Y * 0.162, Z * 0.098, horn, w, 12, 8)
        tube(lambda t: a + 0.149 * F * t + 0.061 * Z * (1 - t), 0.009, w, gilt)


def mantle(a):
    return (
        hump
        + 0.557 * X * cos(a)
        + 0.709 * Y * sin(a)
        + Z * (0.301 + 0.077 * sin(5 * a))
    )


for j in range(36):
    a = j * tau / 36
    p = mantle(a)
    d = X * cos(a) + Y * sin(a)
    v = Z.cross(d)
    tube(lambda t: mantle(a + t * tau / 36), 0.021, A, gilt, 7, 5)
    bead(p, 0.043, A)
    for k in range(2):

        def ribbon(u, y):
            return (
                p
                + (0.5 - y) * v * (0.086 + 0.01 * cos(11 * u))
                + d * (0.176 * sin(pi * u) + 0.123 * u + 0.028 * k)
                + v * (0.087 * sin(6 * u + a + k))
                + Z
                * (-u * (0.689 + 0.144 * cos(5 * a) + 0.159 * k) + 0.017 * sin(y * 8))
            )

        r = paper if (j + k) % 7 else red
        for side in sides:
            grid(
                14,
                4,
                lambda u, y: (ribbon(u, y) + side * d * 0.001, A, (u, y)),
                r,
                side == 1,
            )
        for l in range(4):
            tube(
                lambda t: ribbon(0.19 + 0.071 * l, 0.094 + 0.767 * t) + d * 0.004,
                0.003,
                A,
                mud,
                6,
                4,
            )
    rim(p + v * 0.058 + Z * 0.031, v * 0.076, Z * 0.031, 0.013, A, horn, 12)
for s in sides:
    p = hump + X * s * 0.546 + Z * 0.193 + F * 0.138
    w = group(f"Note.{s}")
    for v in sides:
        rim(p + Y * 0.091 * v, Y * 0.091, Z * 0.048, 0.016, w, red, 18)
    bead(p, 0.04, w, red)

    def petition(u, v):
        return (
            p
            + X * s * (0.309 * sin(2.33 * u) + 0.078 * u + 0.031 * sin(v * 4 + u * 13))
            + Y * 0.197 * (v - 0.5)
            - Z * 0.932 * u
        )

    for side in sides:
        grid(
            31,
            6,
            lambda u, v: (petition(u, v) + 0.002 * X * side, w, (u, v)),
            paper,
            side > 0,
        )
    for j in range(17):
        tube(
            lambda t: petition(
                0.214 + 0.032 * j + 0.005 * sin(t * 37 + j), 0.128 + 0.718 * t
            )
            + X * s * 0.006,
            0.003,
            w,
            mud,
            15,
            4,
        )
    seal = petition(0.811, 0.5)
    bead(seal, 0.044, w, red)
    rod(seal, seal - Z * 0.218, 0.006, w, gilt)
    bead(seal - Z * 0.226, 0.024, w, pearl)
for i in range(11):
    lock(
        tail + X * rand(-0.049, 0.049) + Y * 0.097,
        Y * 0.137 - Z * 0.869,
        group("Tail"),
        mud,
        0.046,
    )
mesh.finish("Petition under the pearl")


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    low = beat("Attack", 0.021, 0.288, 0.319, 0.493)
    dash = beat("Attack", 0.296, 0.5, 0.5, 0.873)
    shake = beat("Attack", 0.508, 0.654, 0.675, 0.99)
    hit = beat("Hit", 0, 0.214, 0.261, 0.843)
    win = beat("Victory", 0.038, 0.371, 0.683, 0.97)
    fall = beat("Yield", 0.071, 0.933)
    delta = V(
        (
            0.018 * sin(p) * (1 - dash) + 0.059 * walk * sin(p),
            0.097 * low - 0.356 * dash + 0.081 * hit,
            -0.052
            + 0.017 * cos(p)
            - 0.137 * walk
            - 0.117 * low
            - 0.176 * dash
            - 0.063 * hit
            - 0.257 * fall,
        )
    )
    key("Root", Q(), delta)
    key(
        "Breast",
        Q(
            X,
            0.018 * cos(p) * (1 - dash)
            + 0.039 * walk * sin(p)
            + 0.041 * low
            + 0.055 * dash
            - 0.067 * hit
            - 0.109 * win
            + 0.045 * fall,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.049 * sin(p) * (1 - dash)
            + 0.091 * walk * sin(p)
            + 0.166 * low
            - 0.146 * hit
            + 0.203 * fall,
        )
        @ Q(
            X,
            0.031 * cos(p) * (1 - dash)
            + 0.081 * walk
            + 0.174 * low
            - 0.359 * dash
            + 0.093 * shake
            - 0.056 * hit
            - 0.217 * win
            + 0.063 * fall,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.06
            + 0.052 * sin(p * 2)
            + 0.076 * walk
            + 0.168 * dash
            + 0.31 * win
            + 0.164 * hit,
        ),
    )
    key(
        "Tail",
        Q(
            Y,
            0.29 * sin(2 * p) + 0.426 * walk + 0.211 * hit + 0.479 * win + 0.279 * fall,
        ),
    )
    key(
        "Hump",
        Q(Y, 0.027 * sin(p) + 0.081 * walk * sin(p) + 0.068 * hit + 0.131 * fall),
    )
    for s in sides:
        key(
            f"Note.{s}",
            Q(
                X,
                0.139 * sin(p + s)
                + 0.186 * walk * sin(2 * p)
                + 0.163 * low
                - 0.396 * dash
                + 0.243 * shake
                + 0.219 * hit
                + 0.184 * win
                + 0.114 * fall,
            ),
        )
        for part in ("Fore", "Hind"):
            phase = p if part == "Fore" else p + pi
            target = (
                F * 0.185 * s * cos(phase) + Z * 0.124 * max(0, s * sin(phase)) ** 2
            )
            plant(legs, key, f"{part}.{s}", target * walk - delta)


bake(rig, (126, 56, 102, 36, 128, 98), pose)
