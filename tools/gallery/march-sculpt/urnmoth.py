"""Urn Moth • Ash and echo. Blender 4.3 -- model.glb."""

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
    "Urn Moth",
    bpy.data.armatures.new("Echo Choir"),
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
center = V((0, 0.02, 1.434))
bones["Root"].head = center
bones["Root"].tail = center + 0.136 * Z
h = center + 0.124 * Z + F * 0.066
joint("Head", h, h + 0.086 * Z, "Root")
joint("Jaw", h, h + 0.128 * F, "Head")
for s in sides:
    b = center + 0.083 * X * s
    e = b + X * 0.967 * s
    joint(f"Wing.{s}", b, e, "Root")
    joint(f"Wake.{s}", e, e + X * s * 0.251, f"Wing.{s}")
    joint(f"Whisker.{s}", h, h + 0.163 * X * s, "Head")
    for j in range(3):
        a = center - 0.069 * j * Z + X * 0.057 * s
        joint(f"Limb.{s}.{j}", a, a + X * s * 0.251, "Root")


def tail(t):
    return center - Z * (0.132 + 0.81 * t) + X * (0.729 * t * t) + Y * (0.179 * t)


for i in range(8):
    joint(
        f"Trail.{i}",
        tail(i / 8),
        tail((i + 1) / 8),
        "Root" if i == 0 else f"Trail.{i-1}",
    )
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


ware = mesh.front = finish("Violet stoneware", (0.068, 0.042, 0.086), 0.521, 0.362)
wire = finish("Bronze wire", (0.419, 0.223, 0.119), 0.713, 0.348)
void = finish("Soot depth", (0.009, 0.006, 0.013), 0.21, 0.41)
pearl = finish("Milk glass", (0.569, 0.474, 0.446), 0.417, 0.409)
dust = finish("Trail light", (0.221, 0.118, 0.274), 0.177, 0.439, 0.641)
husk = finish("Coarse down", (0.128, 0.101, 0.143), 0.19, 0.651)
flock = finish("Blown ash", (0.319, 0.242, 0.338), 0.207, 0.55)


def bit(c, r, w, m):
    oval(c, X * r, Y * r, Z * r, m, w, 6, 4)


def fringe(fn, w, d, n=28):
    for i in range(n):
        t = i / n
        p = fn(t)
        rod(
            p,
            p
            + d * rand(0.4, 1.37)
            + V((rand(-0.018, 0.018), rand(-0.019, 0.019), rand(-0.023, 0.023))),
            lambda u: 0.004 * (1 - u) + 0.0003,
            w,
            flock if i % 3 else pearl,
            4,
        )


def tendril(fn, w, n):
    for j in range(n):
        a = tau * j / n

        def edge(t):
            return fn(t) + (0.011 + 0.024 * t) * (
                X * sin(11 * t + a) + Z * cos(13 * t + a)
            )

        tube(
            edge,
            lambda t: 0.004 * (1 - t) + 0.0006,
            w,
            dust if j % 3 == 0 else flock,
            26,
            4,
        )
        for i in range(11):
            p = (i + 0.44) / 12
            bit(edge(p), 0.009 * (1 - p) + 0.002, w, pearl if j % 2 else dust)


for s in sides:
    w = group(f"Wing.{s}")
    b = center + 0.083 * X * s
    axis = (X * s + Y * 0.138 - Z * 0.026).normalized()
    z = Z.cross(axis).cross(axis) * -1
    y = z.cross(axis)
    c = b + 0.237 * axis + 0.066 * Z + F * 0.041

    def edge(u, v):
        a = tau * v
        r = (0.125 + 0.152 * cos(u * 2.703) + 0.052 * sin(tau * u)) * (
            1 + 0.011 * cos(16 * a)
        )
        return (
            c
            + axis * (0.704 * u)
            + F * 0.109 * (1 - u) ** 4
            + Z * (0.068 - 0.176 * u * u)
            + r * (z * sin(a) + y * cos(a))
        )

    grid(36, 50, lambda u, v: (edge(u, v), w, (u, v)), ware)
    # Return lip and recessed soot-black throat, visible from both obliques.
    for t in (0, 1):
        mid = (
            c
            + axis * (0.704 * t)
            + F * 0.109 * (1 - t) ** 4
            + Z * (0.068 - 0.176 * t * t)
        )
        grid(
            7,
            50,
            lambda u, v: (
                edge(t, v).lerp(mid + axis * (0.127 if not t else -0.012), u),
                w,
                (u, v),
            ),
            void,
        )
        for r in (0.113, 0.192, 0.259) if not t else (0.031, 0.044):
            rim(
                mid + axis * (0.127 * (1 - r / 0.277) if not t else -0.002),
                y * r,
                z * r,
                0.005,
                w,
                wire,
            )
    for t in (0, 0.039, 0.101, 0.437, 0.751, 0.927, 0.969, 1):
        tube(lambda v: edge(t, v), 0.007 if t else 0.014, w, wire, 44)
    for i in range(13):
        v = i / 13
        for sign in sides:
            tube(
                lambda t: edge(t, v + sign * 0.035 * sin(t * 9)), 0.0025, w, wire, 23, 5
            )
        for u in (0.097, 0.436, 0.749):
            bit(edge(u, v), 0.012, w, pearl if i % 4 == 0 else wire)
        for j in range(11):
            u = rand(0.14, 0.904)
            bit(edge(u, v + rand(-0.031, 0.031)), rand(0.002, 0.006), w, flock)
    for k in range(3):

        def stay(t):
            return b.lerp(edge(0.17, 0.337 + k * 0.143), t) + Y * 0.133 * sin(pi * t)

        tube(stay, lambda t: 0.026 + 0.013 * sin(t * pi), w, husk, 14, 9)
        tube(
            lambda t: stay(t) + 0.034 * (Z * cos(t * tau * 7) + X * sin(t * tau * 7)),
            0.004,
            w,
            wire,
            52,
            4,
        )
        fringe(stay, w, -Z * 0.068)
    # Both ends remain rooted in the mouth of the vessel.
    tendril(
        lambda t: edge(0.982, 0.371)
        + s * X * 0.254 * sin(2.87 * t)
        + Z * (0.246 * t - 0.267 * sin(1.56 * pi * t))
        + Y * 0.163 * t,
        group(f"Wake.{s}"),
        7,
    )
    for k in range(3):
        start = center - 0.069 * k * Z + X * 0.057 * s
        wl = group(f"Limb.{s}.{k}")

        def limb(t):
            return (
                start
                + s * X * (0.309 - 0.021 * k) * t
                - Z * (0.248 - 0.024 * k) * sin(1.945 * t)
                + F * (0.141 + 0.037 * k) * t
            )

        tube(limb, lambda t: 0.016 * (1 - t) + 0.004, wl, wire, 15)
        fringe(limb, wl, X * s * 0.049 - Z * 0.041)
    wh = group(f"Whisker.{s}")

    def feeler(t):
        return h + s * X * 0.306 * t + Z * (0.067 + 0.19 * t) + F * 0.037 * sin(4 * t)

    tube(feeler, lambda u: 0.012 - 0.01 * u, wh, wire, 18)
    fringe(feeler, wh, Z * 0.057, 36)
    bit(feeler(1), 0.013, wh, dust)
w = group("Root")
oval(center, X * 0.129, Y * 0.133, Z * 0.242, husk, w, 20, 16)
for i in range(7):
    p = center + Z * (0.106 - i * 0.047)
    rim(p, X * 0.131, Y * 0.136, 0.012, w, wire if i % 2 else flock)
    fringe(
        lambda t: p + X * 0.129 * sin(t * tau) + Y * 0.131 * cos(t * tau),
        w,
        -Z * 0.058,
        47,
    )
w = group("Head")
oval(h, X * 0.106, Y * 0.108, Z * 0.125, ware, w, 18, 14)
oval(h + 0.081 * F, X * 0.071, Y * 0.049, Z * 0.081, void, w)
for i in range(4):
    rim(
        h + F * (0.136 - i * 0.007),
        X * (0.034 + 0.016 * i),
        Z * (0.041 + 0.016 * i),
        0.006,
        w,
        pearl if i == 2 else wire,
    )
for s in sides:
    tube(
        lambda u: h
        + F * (0.079 + 0.098 * u)
        + s * X * 0.067 * (1 - u)
        - Z * (0.041 + 0.085 * u),
        lambda u: 0.014 - 0.012 * u,
        group("Jaw"),
        wire,
    )
    bit(h + X * 0.083 * s + F * 0.069, 0.013, w, dust)


def drift(t):
    x = min(t * 8, 7.999)
    i = int(x)
    return mix(f"Trail.{i}", f"Trail.{min(7,i+1)}", x - i)


tube(tail, lambda t: 0.087 * (1 - t) ** 2 + 0.002, drift, husk, 32, 12)
for j in range(17):

    def curl(t):
        a = j * tau / 17 + t * 8
        r = 0.009 + 0.055 * (1 - t) ** 2 + 0.057 * t * t
        return tail(t) + r * (X * sin(a) + Y * cos(a) + Z * 0.391 * sin(3 * a))

    tube(
        curl, lambda u: 0.009 * (1 - u) + 0.0008, drift, dust if j % 3 else pearl, 40, 5
    )
    for i in range(27):
        t = (i + 0.73) / 28
        bit(
            curl(t),
            rand(0.003, 0.012) * (1 - 0.52 * t),
            drift(t),
            dust if i % 2 else flock,
        )
mesh.finish("Ash falls in two arcs")


def pose(name, t, p, key, beat):
    step = float(name == "Move")
    gather = beat("Attack", 0.017, 0.291, 0.349, 0.51)
    burst = beat("Attack", 0.369, 0.51, 0.519, 0.864)
    recoil = beat("Attack", 0.529, 0.674, 0.701, 0.934)
    hit = beat("Hit", 0, 0.232, 0.29, 0.795)
    dance = beat("Victory", 0.084, 0.337, 0.694, 0.96)
    sink = beat("Yield", 0.066, 0.971)
    key(
        "Root",
        Q(
            Z,
            0.051 * sin(p) * (1 - burst)
            + 0.09 * step * sin(2 * p)
            + 0.121 * hit
            + tau * dance,
        )
        @ Q(
            X,
            0.04 * cos(p)
            + 0.121 * step
            - 0.139 * gather
            + 0.102 * burst
            - 0.24 * hit
            + 0.174 * sink,
        ),
        V(
            (
                0.048 * sin(p) * (1 - burst),
                0.05 * sin(p)
                + 0.211 * gather
                - 1.02 * burst
                + 0.084 * recoil
                + 0.117 * hit,
                0.073 * cos(2 * p)
                + 0.082 * step
                + 0.211 * gather
                - 0.11 * burst
                + 0.126 * dance
                - 0.285 * sink,
            )
        ),
    )
    key(
        "Head",
        Q(Z, 0.237 * sin(p) * (1 - burst) + 0.181 * step - 0.218 * gather + 0.164 * hit)
        @ Q(X, -0.041 + 0.13 * cos(2 * p) - 0.12 * step + 0.187 * sink),
    )
    key(
        "Jaw",
        Q(
            X,
            0.191 * sin(2 * p)
            + 0.091 * step
            + 0.47 * gather
            + 0.14 * hit
            + 0.261 * dance
            - 0.189 * sink,
        ),
    )
    for s in sides:
        key(
            f"Wing.{s}",
            Q(
                Z,
                -s
                * (
                    -0.442
                    + 0.087 * cos(p)
                    + 0.174 * step
                    - 0.361 * gather
                    + 1.481 * burst
                    - 0.197 * hit
                    + 0.099 * sink
                ),
            )
            @ Q(
                Y,
                -s
                * (
                    0.134 * sin(2 * p)
                    + 0.296 * step * sin(3 * p)
                    + 0.337 * gather
                    - 0.141 * burst
                    + 0.182 * hit
                    + 0.21 * dance
                    - 0.673 * sink
                ),
            ),
        )
        key(
            f"Wake.{s}",
            Q(
                X,
                0.181 * sin(2 * p + s)
                + 0.291 * step
                - 0.29 * gather
                + 0.192 * burst
                + 0.388 * hit
                - 0.241 * sink,
            ),
        )
        key(
            f"Whisker.{s}",
            Q(
                Y,
                s
                * (
                    0.141 * cos(2 * p)
                    + 0.149 * step
                    - 0.487 * gather
                    + 0.181 * hit
                    + 0.35 * sink
                ),
            ),
        )
        for j in range(3):
            key(
                f"Limb.{s}.{j}",
                Q(
                    Y,
                    s
                    * (
                        0.194 * cos(2 * p - j * 0.83)
                        + 0.131 * step
                        - 0.33 * gather
                        + 0.361 * burst
                        + 0.27 * hit
                        - 0.27 * dance
                        + 0.441 * sink
                    ),
                ),
            )
    for i in range(8):
        key(
            f"Trail.{i}",
            Q(
                Y,
                0.084 * sin(2 * p - 0.541 * i)
                + 0.051 * step * cos(3 * p - 0.72 * i)
                + 0.037 * hit
                - 0.037 * sink,
            )
            @ Q(
                X,
                -0.038 * cos(2 * p - 0.511 * i)
                - 0.049 * step
                - 0.068 * gather
                - 0.061 * burst
                + 0.083 * hit
                + 0.054 * sink,
            ),
        )


bake(rig, (106, 38, 100, 26, 112, 80), pose)
