"""Pikeflower • Graven March. Blender 4.3 -- model.glb."""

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
    "Pikeflower",
    bpy.data.armatures.new("Thorns at muster"),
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


def ray(a):
    return F * cos(a) + X * sin(a)


def crown(a):
    return ray(a) * (0.798 + 0.057 * sin(3 * a)) + Z * (
        1.506 + 0.079 * sin(4 * a) + 0.065 * cos(3 * a)
    )


c = Z * 1.517
bones["Root"].head = c
bones["Root"].tail = c + Z * 0.183
joint("Head", c, c + 0.147 * Z, "Root")
legs = {}
for i in range(3):
    a = pi / 3 + i * tau / 3
    u = ray(a)
    v = ray(a + pi / 2)
    h = crown(a)
    k = u * 0.56 + Z * 0.903 + v * 0.146
    b = u * 0.982 + Z * 0.197 - v * 0.036
    n = f"Leg.{i}"
    legs[n] = (h, k, b, b + 0.173 * u)
    joint(n, h, k, "Root")
    joint(n + ".Lower", k, b, n)
    joint(n + ".Foot", b, b + 0.173 * u, n + ".Lower")


def capitulum(i):
    return crown(i * tau / 5) + ray(i * tau / 5) * 0.064 - 0.037 * Z


for i in range(5):
    b = capitulum(i)
    joint(f"Bloom.{i}", b, b - Z * 0.181, "Head")
    for j in range(8):
        d = ray(i * tau / 5 + j * tau / 8)
        joint(f"Petal.{i}.{j}", b + d * 0.042, b + d * 0.121 - Z * 0.197, f"Bloom.{i}")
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


bark = mesh.front = finish("Thistle bark", (0.159, 0.086, 0.044), 0.061, 0.754)
heart = finish("Heartwood", (0.059, 0.032, 0.018), 0.033, 0.71)
red = finish("Pike red", (0.297, 0.031, 0.012), 0.074, 0.519)
shadow = finish("Petal shadow", (0.116, 0.008, 0.007), 0.08, 0.63)
golden = finish("Muster pollen", (0.796, 0.309, 0.027), 0.13, 0.436, 0.911)
horn = finish("Briar thorn", (0.299, 0.163, 0.072), 0.17, 0.49)
H = group("Head")


def thorn(a, d, v, w):
    tube(
        lambda t: a + d * t + v * t * t,
        lambda t: 0.044 * (1 - t) ** 1.628 + 0.001,
        w,
        horn,
        10,
        6,
    )


for j in range(7):

    def braid(t):
        a = t * tau
        q = 5 * a + j * tau / 7
        return (
            crown(a)
            + ray(a) * (0.081 * cos(q) + 0.035 * sin(11 * a + j))
            + Z * (0.105 * sin(q) + 0.018 * cos(7 * a))
        )

    tube(
        braid,
        lambda t: 0.024 + 0.009 * sin(41 * t + j) + 0.003 * cos(191 * t + j),
        H,
        bark if j % 2 else heart,
        143,
        6,
    )
    for i in range(5):
        t = (i + rand(0.02, 0.96)) / 5
        b = braid(t)
        d = Z * rand(0.078, 0.231) + ray(t * tau) * rand(0.042, 0.181)
        thorn(b, d, ray(t * tau + 1.24) * 0.109, H)
for i in range(3):
    n = f"Leg.{i}"
    a, k, b, g = legs[n]
    u = (g - b).normalized()
    v = Z.cross(u)
    for q, r, w, scale in ((a, k, group(n), 1), (k, b, group(n + ".Lower"), -0.73)):

        def root(t):
            return (
                q.lerp(r, t)
                + u * scale * 0.109 * sin(t * pi * 2)
                + v * 0.061 * sin(t * pi)
            )

        tube(root, lambda t: 0.044 + 0.026 * cos(t * pi) ** 4, w, heart, 24, 8)
        for j in range(7):

            def fibre(t):
                phase = 8 * t + j * tau / 7
                return root(t) + (0.056 + 0.022 * sin(5 * t + j)) * (
                    v * cos(phase) + u * sin(phase)
                )

            tube(
                fibre,
                lambda t: 0.019 + 0.007 * cos(t * pi * 4),
                w,
                bark if j % 3 else horn,
                22,
                6,
            )
            z = fibre(rand(0.263, 0.796))
            tube(
                lambda t: z
                + u * 0.046 * sin(t * 4 + j)
                + v * 0.037 * cos(j + t * 6)
                - Z * t * 0.186,
                lambda t: 0.011 * (1 - t) + 0.001,
                w,
                heart,
                11,
                5,
            )
        oval(r, X * 0.077, Y * 0.079, Z * 0.077, bark, w, 9, 6)
    w = group(n + ".Foot")
    for j in range(5):
        d = ray(pi / 3 + i * tau / 3 + (j - 2) * 0.841)
        tip = b - Z * 0.179 + d * rand(0.203, 0.317)

        def claw(t):
            return (
                b.lerp(tip, t) + Z * 0.029 * sin(t * 2 * pi) + v * 0.022 * sin(pi * t)
            )

        tube(claw, lambda t: 0.05 * (1 - t) + 0.011, w, bark, 13, 7)
        oval(tip, X * 0.024, Y * 0.029, Z * 0.018, heart, w, 7, 6)
        tube(
            lambda t: claw(0.52 + 0.48 * t) + v * 0.083 * t,
            lambda t: 0.017 * (1 - t) + 0.004,
            w,
            horn,
        )
for i in range(5):
    b = capitulum(i)
    d = ray(i * tau / 5)
    w = group(f"Bloom.{i}")
    scale = 1 if not i else 0.714 + 0.073 * sin(i)
    oval(b, X * 0.124 * scale, Y * 0.124 * scale, Z * 0.118 * scale, heart, w, 12, 7)
    for j in range(8):
        a = i * tau / 5 + j * tau / 8
        u = ray(a)
        v = ray(a + pi / 2)
        r = group(f"Petal.{i}.{j}")
        length = (0.682 if j == 0 else 0.431 + 0.097 * sin(j * 4.1)) * scale

        def leaf(t, y):
            m = y * 2 - 1
            radius = (
                0.091
                + 0.186 * sin(2.15 * t)
                + 0.071 * t**5
                + 0.02 * sin(t * 11 + j)
                + 0.044 * m * m * sin(t * pi)
            ) * scale
            width = (
                (0.028 * (1 - t) + 0.085 * sin(t * pi) ** 0.81)
                * (1 + 0.127 * cos(34 * t))
                * scale
            )
            return (
                b
                + u * radius
                + v * (width * m + 0.034 * sin(t * 8 + j) * t)
                - Z * length * t
            )

        for l in range(2):
            grid(
                16,
                6,
                lambda t, y: (leaf(t, y) - u * 0.005 * l, r, (t, y)),
                shadow if l else red,
                l == 0,
            )
        tube(
            lambda t: leaf(t, 0.5) + u * 0.005,
            lambda t: 0.011 * (1 - t) + 0.001,
            r,
            red if j % 2 else horn,
            18,
            5,
        )
        for side in (0, 1):
            tube(lambda t: leaf(t, side), 0.004, r, shadow, 19, 4)
        # Leaf veins travel with the hinged petal.
        for s in sides:
            for k in range(3):
                t = 0.16 + 0.17 * k
                tube(
                    lambda z: leaf(t + z * 0.211, 0.5 + s * 0.448 * z**0.823)
                    + u * 0.006,
                    lambda z: 0.0041 * (1 - z) + 0.0007,
                    r,
                    shadow,
                    6,
                    4,
                )
        thorn(b + u * 0.053, u * 0.118 + Z * 0.058, u * 0.031 - Z * 0.141, w)
    for j in range(23):
        u = ray(j * 2.39)
        tip = b + (u * rand(0.019, 0.113) + d * 0.057 - Z * rand(0.179, 0.364)) * scale
        tube(lambda t: b.lerp(tip, t) - u * 0.041 * sin(t * pi), 0.005, w, golden, 6, 4)
        oval(tip, X * 0.013, Y * 0.011, Z * 0.022, golden, w, 6, 4)
mesh.finish("Thorns at muster")


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    warn = beat("Attack", 0.019, 0.213, 0.292, 0.479)
    thrust = beat("Attack", 0.301, 0.5, 0.5, 0.749)
    back = beat("Attack", 0.515, 0.702, 0.752, 0.968)
    hit = beat("Hit", 0, 0.193, 0.236, 0.882)
    win = beat("Victory", 0.008, 0.422, 0.732, 0.992)
    fall = beat("Yield", 0.07, 0.952)
    delta = V(
        (
            0.031 * sin(p) * (1 - thrust) + 0.061 * walk * cos(p * 3),
            0.109 * warn - 0.284 * thrust + 0.088 * hit,
            -0.048
            + 0.028 * cos(p)
            - 0.127 * walk
            - 0.057 * warn
            - 0.177 * thrust
            - 0.122 * hit
            - 0.529 * fall,
        )
    )
    key("Root", Q(), delta)
    key(
        "Head",
        Q(
            X,
            0.018 * sin(p) * (1 - thrust)
            - 0.073 * warn
            + 0.112 * thrust
            - 0.042 * hit
            + 0.046 * fall,
        )
        @ Q(Z, 0.026 * sin(p) + 0.061 * walk * cos(3 * p) + 0.038 * win),
    )
    for i in range(3):
        phase = (t + i / 3) % 1
        step = sin(pi * phase * 3) ** 2 if phase < 1 / 3 else 0
        target = (
            F * 0.292 * (phase * 3 - 0.5 if phase < 1 / 3 else 1 - 1.5 * phase)
            + Z * 0.116 * step
        )
        plant(legs, key, f"Leg.{i}", target * walk - delta)
    for i in range(5):
        d = ray(i * tau / 5 + pi / 2)
        key(
            f"Bloom.{i}",
            Q(
                d,
                -0.36
                + 0.081 * sin(2 * p - i)
                + 0.137 * walk
                - 0.121 * warn
                - (1.017 if i == 0 else 0.216) * thrust
                + 0.278 * back
                + 0.276 * hit
                - 0.445 * win
                + 0.327 * fall,
            ),
        )
        for j in range(8):
            open_first = (
                beat("Attack", 0.012, 0.183, 0.293, 0.491)
                if j == 0 and i == 0
                else beat("Attack", 0.221, 0.405, 0.497, 0.716)
            )
            key(
                f"Petal.{i}.{j}",
                Q(
                    ray(i * tau / 5 + j * tau / 8 + pi / 2),
                    -0.142
                    - 0.066 * sin(p + i + j)
                    - 0.178 * walk
                    - 0.996 * open_first
                    + 0.134 * thrust
                    + 0.186 * hit
                    - 0.895 * win
                    + 0.229 * fall,
                ),
            )


bake(rig, (108, 54, 92, 32, 114, 86), pose)
