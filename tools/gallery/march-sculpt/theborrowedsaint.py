"""The Borrowed Saint • Eight names and no tongue. Blender 4.3 -- model.glb."""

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
    "The Borrowed Saint",
    bpy.data.armatures.new("Hollow Abbey"),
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
root = V((0, 0, 1.003))
head = V((0, -0.075, 2.217))
bones["Root"].head = root
bones["Root"].tail = root + 0.177 * Z
joint("Spine", root, head, "Root")
joint("Head", head, head + Z * 0.126, "Spine")
joint("Jaw", head, head + F * 0.204, "Head")
rows = {}
for i in range(4):
    for s in sides:
        j = s * (i + 1)
        base = V((s * 0.093, 0.046, 1.967 - i * 0.468))
        knuckle = base + V((s * (0.603 - 0.043 * i), -0.126, 0.106 - 0.037 * i))
        grip = knuckle + V((s * 0.157, -0.045, 0.011))
        rows[j] = base, knuckle, grip
        joint(f"Arm.{j}", base, knuckle, "Spine")
        joint(f"Mandible.{j}", knuckle, knuckle - 0.296 * Z, f"Arm.{j}")
        joint(f"Tablet.{j}", grip, grip - 0.247 * Z, f"Arm.{j}")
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


bone = mesh.front = finish("Ossuary ivory", (0.364, 0.244, 0.137), 0.29, 0.47)
scar = finish("Old marrow", (0.107, 0.061, 0.032), 0.28, 0.61)
ridge = finish("Split bone", (0.576, 0.449, 0.293), 0.12, 0.56)
dark = finish("Hollow socket", (0.009, 0.005, 0.003), 0.28)
rimmed = finish("Flecks of brass", (0.448, 0.269, 0.129), 0.71, 0.35)
label = finish("Missing names", (0.519, 0.342, 0.187), 0.21, 0.53)
cord = finish("Mourning cord", (0.056, 0.043, 0.035), 0.11, 0.72)
light = finish("Candlelight", (0.964, 0.416, 0.064), 0.19, 0.27, 1.21)


def pebble(c, r, w, m):
    oval(c, X * r, Y * r, Z * r, m, w, 8, 5)


def shaft(fn, r, w, n=12, hues=(bone, ridge, scar)):
    tube(fn, r, w, hues[0], n, 12)
    for j in range(6):

        def crack(t):
            axis = (fn(t + 0.001) - fn(t - 0.001)).normalized()
            x = axis.cross(Y + 0.01 * X).normalized()
            y = axis.cross(x)
            a = tau * j / 6 + 0.21 * sin(t * 9 + j) + 0.33 * t
            return fn(t) + r(t) * (cos(a) * x + sin(a) * y)

        tube(
            crack,
            lambda t: 0.003 + 0.0015 * sin(t * 14),
            w,
            hues[1 if j % 2 else 2],
            n,
            5,
        )
    for _ in range(n):
        t = rand(0.02, 0.94)
        d = V((rand(-1, 1), rand(-1, 1), rand(-1, 1))).normalized()
        pebble(
            fn(t) + r(t) * d, rand(0.003, 0.009), w, rand(0, 1) > 0.5 and scar or ridge
        )


w = group("Spine")


def vertebra(t):
    return root + Z * (t * 2.12 - 0.849) + Y * (0.082 * sin(t * 5.6))


shaft(vertebra, lambda t: 0.012 + 0.059 * sin(pi * t) ** 0.54, w, 44)
for i in range(29):
    t = 0.042 + i * 0.032
    c = vertebra(t)
    r = 0.021 + 0.073 * sin(pi * t)
    oval(c, X * r, Y * r, Z * 0.051, bone, w)
    rim(c, X * r, Y * r, 0.008, w, scar)
    rod(c, c + Y * r * 1.93 + Z * 0.038, lambda u: 0.031 * (1 - u) + 0.004, w, ridge)
for s in sides:
    for i in range(14):
        t = 0.274 + 0.049 * i
        c = vertebra(t)
        span = 0.071 + 0.142 * t + 0.104 * exp(-(((t - 0.85) / 0.111) ** 2))

        def rib(u):
            return (
                c
                + X * s * span * sin(2.67 * u)
                - F * 0.022
                + F * 0.228 * u
                + Z * (0.105 * sin(pi * u) - 0.261 * u)
            )

        shaft(rib, lambda u: 0.009 + 0.018 * (1 - u * u), w, 12)
        if i > 8:
            rod(
                rib(0.39),
                rib(0.39) + X * s * 0.088 + Z * 0.115,
                lambda u: 0.018 * (1 - u) + 0.001,
                w,
                bone,
            )
        pebble(rib(0.12), 0.034, w, scar)
c = V((0, -0.191, 1.888))
oval(c, X * 0.083, Y * 0.071, Z * 0.119, dark, w)
rim(c + F * 0.051, X * 0.078, Z * 0.107, 0.024, w, bone)
rim(c + F * 0.067, X * 0.065, Z * 0.091, 0.006, w, rimmed)
for i in range(14):
    a = i * tau / 14
    pebble(c + F * 0.076 + X * 0.076 * sin(a) + Z * 0.106 * cos(a), 0.009, w, ridge)
# A beaked reliquary above eight empty mortises.
w = group("Head")
c = head + 0.079 * Z
for j in range(7):
    a = (j - 3) * 0.311

    def seam(t):
        return (
            c
            + (Y * 0.155 * cos(a) + X * 0.124 * sin(a)) * sin(t * 2.43)
            + Z * 0.142 * cos(t * 2.43)
        )

    tube(seam, 0.005, w, scar, 22)
    for k in range(6):
        pebble(seam(0.13 + k * 0.137), 0.008, w, rimmed if j % 3 == 0 else ridge)
rim(c + Y * 0.153, X * 0.043, Z * 0.044, 0.007, w, rimmed)
pebble(c + Y * 0.156, 0.024, w, scar)
oval(c, X * 0.124, Y * 0.155, Z * 0.142, bone, w, 28, 20)
for s in sides:
    q = c + 0.116 * F + 0.064 * s * X
    oval(q, X * 0.053, Y * 0.065, Z * 0.058, dark, w, 18)
    rim(q + 0.034 * F, X * 0.054, Z * 0.059, 0.009, w, ridge)
    pebble(q + 0.065 * F, 0.009, w, light)
    shaft(
        lambda t: q
        + X * s * (0.15 * t - 0.056)
        + Z * (0.036 + 0.042 * sin(t * 3))
        + F * 0.047,
        lambda t: 0.009 + 0.015 * sin(pi * t),
        w,
    )
    shaft(
        lambda t: q
        + X * s * (0.073 * t + 0.025)
        + Z * (0.248 * t * t - 0.067)
        - F * 0.21 * t,
        lambda t: 0.004 + 0.031 * (1 - t),
        w,
    )
    shaft(
        lambda t: q - 0.063 * Z - X * s * 0.066 * t + 0.171 * F * t - 0.131 * Z * t**2,
        lambda t: 0.003 + 0.035 * (1 - t),
        w,
    )
    for j in range(9):
        t = j / 9
        rod(
            q - 0.072 * Z - X * s * 0.066 * t + 0.169 * F * t - 0.132 * Z * t**2,
            q - 0.107 * Z - X * s * 0.066 * t + 0.169 * F * t - 0.132 * Z * t**2,
            lambda u: 0.007 * (1 - u) + 0.001,
            w,
            ridge,
            6,
        )
    shaft(
        lambda t: head
        + s * X * 0.087 * (1 - t)
        + F * (0.042 + 0.231 * t)
        - Z * (0.026 + 0.142 * t),
        lambda t: 0.011 + 0.011 * (1 - t),
        group("Jaw"),
    )
for i in range(47):
    v = rand(-1.24, 1.24)
    t = rand(0.28, 1.21)
    pebble(
        c
        + X * 0.123 * sin(v) * cos(t)
        + F * 0.156 * cos(v) * cos(t)
        + Z * 0.141 * sin(t),
        rand(0.002, 0.009),
        w,
        scar,
    )
for j, (a, b, g) in rows.items():
    s = 1 if j > 0 else -1
    w = group(f"Arm.{j}")
    q = group(f"Mandible.{j}")
    for side in sides:
        shaft(
            lambda t: a.lerp(b, t)
            + Y * side * 0.032 * sin(pi * t)
            + Z * 0.027 * sin(4 * t),
            lambda t: 0.029 + 0.032 * cos(t * pi) ** 4,
            w,
            16,
        )
    for t in (0, 0.116, 0.805, 0.906):
        c = a.lerp(b, t)
        oval(c, X * 0.046, Y * 0.077, Z * 0.073, bone, w)
        rim(c, Y * 0.077, Z * 0.074, 0.009, w, scar)
        rim(c + 0.017 * X, Y * 0.071, Z * 0.068, 0.005, w, rimmed)
    oval(b, X * 0.091, Y * 0.081, Z * 0.104, dark, w)
    rim(b + F * 0.049, X * 0.089, Z * 0.114, 0.019, w, bone)
    rim(b + 0.059 * F, X * 0.077, Z * 0.103, 0.006, w, rimmed)

    def jaw(t):
        return (
            b
            - Z * (0.089 + 0.244 * sin(t * 1.96))
            - X * s * (0.266 * t * t)
            + F * 0.043 * sin(5 * t)
        )

    shaft(jaw, lambda t: 0.016 + 0.028 * sin(pi * (0.19 + 0.81 * t)), q, 18)
    for i in range(13):
        t = 0.16 + 0.82 * i / 13
        p = jaw(t)
        rod(
            p,
            p - s * X * (0.062 - 0.043 * t) + Z * (0.012 + 0.073 * t * t),
            lambda u: 0.011 * (1 - u) + 0.001,
            q,
            ridge,
            6,
        )
    rod(b + 0.075 * Z, g, 0.026, w, bone)
    rim(g, X * 0.028, Z * 0.046, 0.009, w, rimmed)
    w = group(f"Tablet.{j}")

    # Eight distinctive edges, all left unwritten.
    def tag(u, v):
        scales = (
            sin(pi * (0.06 + 0.88 * u)) ** 0.48,
            1 - u**2 * 0.81,
            0.74 + 0.28 * u,
            1 - 0.42 * max(0, abs(2 * u - 1) - 0.54) * 2,
            1 + 0.232 * cos(2 * pi * u),
            1 - 0.53 * u,
            1 - 0.24 * sin(pi * u),
            1 - 0.42 * sin(pi * u),
        )
        r = scales[abs(j) - 1 + (4 if s > 0 else 0)]
        return (
            g
            - Z * (0.04 + u * 0.265)
            + X * (v - 0.5) * 0.209 * r
            + F * 0.013 * sin(pi * v)
        )

    grid(18, 12, lambda u, v: (tag(u, v), w, (u, v)), label)
    grid(18, 12, lambda u, v: (tag(u, v) - F * 0.012, w, (u, v)), label, True)
    for i in (0, 1):
        tube(lambda u: tag(u, i), 0.008, w, rimmed, 16)
        tube(lambda v: tag(i, v), 0.008, w, rimmed, 12)
        tube(lambda u: tag(0.061 + 0.878 * u, 0.076 + 0.848 * i), 0.002, w, cord, 18)
    pebble(tag(0.063, 0.5), 0.013, w, scar)
    for i in range(abs(j)):
        pebble(tag(0.894, 0.5 + (i - (abs(j) - 1) / 2) * 0.157), 0.007, w, rimmed)
    for v in (0.087, 0.913):
        tube(lambda u: tag(v, u), 0.002, w, cord, 12)
mesh.finish("The eight absent names")


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    hurt = beat("Hit", 0, 0.24, 0.28, 0.82)
    call = beat("Victory", 0.071, 0.361, 0.642, 0.964)
    fall = beat("Yield", 0.01, 0.891)
    warn = beat("Attack", 0, 0.287, 0.323, 0.545)
    lunge = beat("Attack", 0.332, 0.53, 0.541, 0.873)
    release = beat("Attack", 0.545, 0.703, 0.724, 0.989)
    key(
        "Root",
        Q(
            Z,
            0.041 * sin(p)
            + 0.183 * walk * sin(p)
            + 0.31 * warn
            - 0.29 * hurt
            + 0.32 * call
            - 0.253 * fall,
        )
        @ Q(
            X,
            0.024 * cos(p)
            + 0.083 * walk
            - 0.089 * warn
            + 0.112 * lunge
            - 0.165 * hurt
            + 0.127 * fall,
        ),
        V(
            (
                0.042 * sin(p) * (1 - lunge),
                -0.082 * cos(p) - 1.12 * lunge + 0.215 * warn + 0.141 * hurt,
                0.051 * sin(p)
                + 0.037 * walk * cos(2 * p)
                + 0.171 * warn
                - 0.054 * lunge
                + 0.106 * call
                + 0.057 * fall,
            )
        ),
    )
    key(
        "Spine",
        Q(
            X,
            0.058 * sin(p) + 0.119 * walk - 0.148 * call + 0.169 * lunge + 0.381 * fall,
        )
        @ Q(Y, 0.046 * cos(p) * (1 - lunge) + 0.213 * hurt),
    )
    key(
        "Head",
        Q(Z, 0.296 * sin(p) + 0.194 * walk - 0.382 * warn - 0.41 * call)
        @ Q(
            X,
            0.044 * cos(2 * p)
            - 0.14 * walk
            + 0.223 * warn
            - 0.252 * lunge
            - 0.247 * hurt
            + 0.35 * fall,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.077
            + 0.063 * cos(2 * p)
            + 0.277 * walk
            + 0.42 * hurt
            + 0.654 * warn
            + 0.372 * lunge
            + 0.387 * call
            + 0.188 * fall,
        ),
    )
    for j in rows:
        s = 1 if j > 0 else -1
        k = abs(j) - 1
        a = p - k * 0.71 + s * 0.253
        raise_arm = (
            0.087 * sin(a)
            + 0.142 * walk * cos(a)
            + (0.25 - 0.054 * k) * warn
            + 0.417 * call
            - (0.474 - 0.144 * k) * fall
            - 0.174 * hurt
        )
        key(
            f"Arm.{j}",
            Q(
                Z,
                -s
                * (
                    0.107
                    + 0.069 * cos(a)
                    + 0.108 * walk
                    + 0.97 * lunge
                    - 0.287 * warn
                    + 0.145 * hurt
                    + 0.366 * fall
                ),
            )
            @ Q(Y, -s * raise_arm),
        )
        key(
            f"Mandible.{j}",
            Q(
                Y,
                s
                * (
                    0.085 * sin(a)
                    + 0.124 * walk
                    - 0.489 * warn
                    + 0.247 * lunge
                    + 0.186 * hurt
                    - 0.188 * call
                    - 0.237 * fall
                ),
            ),
        )
        key(
            f"Tablet.{j}",
            Q(Y, s * (raise_arm + 0.14 * sin(a - 0.7) + 0.154 * release))
            @ Q(
                X,
                0.115 * cos(a)
                + 0.325 * walk * sin(a)
                - 0.684 * warn
                + 0.54 * lunge
                + 0.3 * hurt
                + 0.35 * fall,
            )
            @ Q(Z, s * (0.132 * sin(a) + pi * lunge + 0.37 * call)),
        )


bake(rig, (118, 54, 100, 32, 120, 96), pose)
