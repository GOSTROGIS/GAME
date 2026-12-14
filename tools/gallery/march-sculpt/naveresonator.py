"""Nave Resonator • Hollow Abbey. Blender 4.3 -- model.glb."""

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
    "Nave Resonator",
    bpy.data.armatures.new("Eight open stops"),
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
c = V((0, 0, 1.51))
bones["Root"].head = c
bones["Root"].tail = c + 0.18 * Z
joint("Head", c, c + 0.2 * Z, "Root")
bell = c + 0.41 * F
joint("Bell", bell, bell + 0.17 * Z, "Head")
for s in sides:
    h = bell + 0.62 * X * s
    joint(f"Arm.{s}", h, h + 0.18 * Z, "Bell")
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


rock = mesh.front = finish("Fluted slate", (0.067, 0.054, 0.052), 0.32, 0.43)
liner = finish("Deep liner", (0.014, 0.009, 0.018), 0.43, 0.6)
wire = finish("Bronze threads", (0.394, 0.193, 0.062), 0.78, 0.29)
arc = finish("Amethyst arc", (0.119, 0.012, 0.368), 0.28, 0.38, 0.58)
live = finish("Live filaments", (0.568, 0.238, 0.953), 0.32, 0.18, 1.28)


def spoke(a):
    return X * cos(a) + Z * sin(a)


def wheel(a):
    return X * 0.624 * cos(a) + Z * 0.798 * sin(a)


H = group("Head")
B = group("Bell")
for i in range(8):
    a = i * pi / 4
    d = spoke(a)
    j = spoke(a + pi / 2)
    e = bell + wheel(a)

    # Cast each passage around a hollow, lozenge shaped throat.
    def mouth(t):
        return (0.902 + 0.133 * cos(4 * t)) * (
            d * cos(t) + j * (1.06 + 0.25 * abs(sin(a))) * sin(t)
        )

    rings = [
        (-0.29, 0.062),
        (-0.14, 0.113),
        (0.031, 0.138),
        (0.096, 0.168),
        (0.121, 0.185),
        (0.096, 0.22),
        (0.012, 0.264),
        (-0.122, 0.291),
        (-0.274, 0.229),
        (-0.316, 0.154),
        (-0.29, 0.062),
    ]
    for k, ((f, r), (g, l)) in enumerate(zip(rings, rings[1:])):

        def stone(u, v):
            t = v * tau
            return (
                e
                + F * (f + (g - f) * u)
                + mouth(t) * (r + u * (l - r) + 0.004 * sin(11 * t + a)),
                B,
                (u, v),
            )

        grid(
            1,
            40,
            stone,
            [liner, liner, rock, wire, liner, rock, rock, rock, rock, liner][k],
            True,
        )
    for k in range(12):
        t = k * tau / 12
        u = mouth(t)
        tube(
            lambda v: e + u * (0.221 + 0.07 * v**0.68) + F * (0.096 - 0.207 * v),
            lambda v: 0.006 * sin(v * pi) ** 0.6,
            B,
            liner if k % 3 else wire,
            9,
            5,
        )
        if k % 3 == 0:
            oval(
                e + u * 0.215 + F * 0.105,
                X * 0.015,
                Y * 0.011,
                Z * 0.015,
                wire,
                B,
                7,
                4,
            )
    for f, r, m in (
        (0.113, 0.197, wire),
        (0.059, 0.151, wire),
        (-0.077, 0.118, rock),
        (-0.192, 0.089, wire),
    ):
        tube(lambda u: e + f * F + mouth(tau * u) * r, 0.008, B, m, 40, 6)
    for s in sides:
        tube(
            lambda u: e
            + j * s * (0.213 + 0.038 * sin(pi * u))
            - 0.19 * Y * (1 - 2 * u)
            + d * (0.148 * u),
            0.014,
            B,
            wire,
        )

    # Oscillating bell rides inside the cage on eight pleated conduits.
    def rib(t):
        return c + wheel(a) * (1 + 0.457 * sin(pi * t)) + F * (0.251 - 0.788 * t)

    tube(rib, lambda t: 0.046 + 0.046 * cos(pi * t) ** 4, H, rock, 22, 9)
    for s in sides:
        tube(lambda t: rib(t) + s * j * 0.043, 0.007, H, wire, 22)
    for b in (0.21, -0.495, -0.222):
        factor = 1.43 if b == -0.222 else 1

        def rail(t):
            q = a + t * pi / 4
            return (
                c
                + wheel(q) * (factor + 0.138 * sin(pi * t))
                + F * (b - 0.045 * sin(pi * t))
            )

        tube(rail, lambda t: 0.041 + 0.031 * cos(t * pi) ** 4, H, rock, 18, 8)
        tube(lambda t: rail(t) + F * 0.041, 0.007, H, wire, 18)
        oval(rail(0), 0.091 * X, 0.074 * Y, 0.102 * Z, wire, H, 10, 6)
    start = c + wheel(a) - 0.32 * F
    tube(
        lambda u: start + 0.52 * F * u,
        lambda u: 0.116 + 0.021 * cos(u * tau * 12),
        lambda u: mix("Head", "Bell", u),
        liner,
        48,
        12,
    )
    for k in range(7):
        rim(
            start + (0.031 + k * 0.077) * F,
            0.13 * X,
            0.13 * Z,
            0.009,
            mix("Head", "Bell", k / 6),
            wire,
            14,
        )
    rim(start - 0.018 * F, 0.084 * X, 0.084 * Z, 0.011, H, arc, 16)
    oval(start, 0.105 * X, 0.029 * Y, 0.101 * Z, liner, H, 12, 6)
    for v in range(3):
        b = rand(-0.88, 0.88)
        tube(
            lambda t: rib(0.2 + t * 0.52)
            + 0.047 * (cos(b + t * 2) * d + sin(b + t * 2) * j),
            lambda t: 0.003 * sin(pi * t),
            H,
            liner,
            14,
            4,
        )
# Two suspended crowns, and a pair of swinging tuning forks.
for s in sides:

    def plasma(curve, w):
        tube(curve, lambda t: 0.042 * sin(t * pi) ** 0.64 + 0.001, w, arc, 40, 9)
        for k in range(6):

            def flick(t):
                q = t * tau * (1.3 + k * 0.34) + k * 1.72
                return curve(t) + (0.048 + 0.011 * sin(31 * t + k)) * sin(
                    t * pi
                ) ** 0.55 * (F * cos(q) + spoke(t * pi) * sin(q))

            tube(
                flick, 0.003 if k % 3 else 0.005, w, live if k in (1, 4) else arc, 45, 5
            )
        for k in range(29):
            t = rand(0.06, 0.94)
            r = rand(0.003, 0.011)
            oval(
                curve(t)
                + F * rand(-0.055, 0.059)
                + spoke(tau * k / 29) * rand(0.036, 0.065),
                X * r,
                Y * r,
                Z * r * 1.7,
                arc if k % 3 else live,
                w,
                5,
                3,
            )

    plasma(
        lambda t: bell
        + 0.179 * F
        + X * 0.446 * cos(pi * t)
        + s * Z * (0.611 + 0.399 * sin(t * pi)),
        B,
    )
    w = group(f"Arm.{s}")
    plasma(
        lambda t: bell
        + 0.132 * F
        + X * s * (0.626 + 0.362 * sin(pi * t))
        + Z * 0.362 * cos(pi * t),
        w,
    )
mesh.finish("Eight open stops")


def pose(name, t, p, key, beat):
    step = float(name == "Move")
    draw = beat("Attack", 0.02, 0.349, 0.372, 0.51)
    cast = beat("Attack", 0.36, 0.52, 0.52, 0.79)
    hit = beat("Hit", 0, 0.223, 0.236, 0.88)
    win = beat("Victory", 0.036, 0.511, 0.648, 0.989)
    end = beat("Yield", 0.11, 0.976)
    key(
        "Root",
        Q(X, 0.054 * cos(p) * (1 - cast) + 0.161 * step - 0.22 * hit + 1.28 * end)
        @ Q(Z, 0.084 * sin(p) * (1 - cast) + 0.239 * draw + 0.33 * win),
        V(
            (
                0.066 * sin(p) * (1 - cast),
                0.187 * draw - 0.889 * cast + 0.18 * hit,
                0.062 * cos(2 * p)
                + 0.11 * step
                - 0.096 * cast
                + 0.159 * win
                - 0.387 * end**3,
            )
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.081 * sin(p)
            + 0.162 * step * sin(2 * p)
            - 0.592 * draw
            + 0.771 * cast
            + 0.29 * hit
            + tau * win
            - 0.67 * end,
        ),
    )
    key(
        "Bell",
        Q(Y, -0.049 * sin(p) + 0.177 * draw - 0.771 * cast - 0.19 * hit - 0.85 * win),
        F
        * (
            0.026 * sin(p) * (1 - cast)
            + 0.087 * step
            + 0.489 * cast
            - 0.062 * draw
            + 0.203 * win
            - 0.11 * end
        ),
    )
    for s in sides:
        key(
            f"Arm.{s}",
            Q(
                Z,
                -s
                * (
                    0.379
                    + 0.264 * sin(2 * p + s)
                    + 0.367 * step
                    - 0.583 * draw
                    + 1.12 * cast
                    - 0.32 * hit
                    + 0.621 * win
                    - 0.453 * end
                ),
            ),
        )


bake(rig, (118, 50, 100, 32, 118, 94), pose)
