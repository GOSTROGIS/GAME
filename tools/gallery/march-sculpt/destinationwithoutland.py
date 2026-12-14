"""Destination Without Land • Salt Waste Frontier. Blender 4.3 -- model.glb."""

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
    "Destination Without Land",
    bpy.data.armatures.new("The four lost tolls"),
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

hip = Z * 1.553
bones["Root"].head = hip
bones["Root"].tail = hip + 0.155 * Z
joint("Head", hip, hip + 0.37 * Z, "Root")
legs = {}


def spline(points, t):
    x = min(t, 0.9999999) * (len(points) - 1)
    i = int(x)
    a, b, c, d = [points[max(0, min(i + k, len(points) - 1))] for k in (-1, 0, 1, 2)]
    u = x - i
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * b - a - 3 * c + d))
    )


def stone(s, u):
    return spline(
        [
            hip + X * s * 0.426 + Y * s * 0.17,
            V((s * 0.41, 0.143 * s + 0.115, 1.76)),
            V((s * 0.511, 0.19 + s * 0.097, 2.009)),
            V((s * 0.663, 0.241 + s * 0.103, 2.298)),
            V((s * 0.542, 0.199 + s * 0.159, 2.562)),
            V((s * 0.437, 0.056 + s * 0.193, 2.806)),
            V((s * 0.277, -0.153 + s * 0.122, 3.018)),
            V((0, -0.292, 3.158)),
        ],
        u,
    )


for s in sides:
    a = stone(s, 0)
    b = X * 0.467 * s + Z * 1.021 + Y * (s * 0.209 - 0.149)
    h = X * 0.521 * s + Z * 0.309 + Y * (s * 0.234 + 0.082)
    n = f"Leg.{s}"
    legs[n] = (a, b, h, h + F * 0.231)
    joint(n, a, b, "Root")
    joint(n + ".Lower", b, h, n)
    joint(n + ".Foot", h, h + F * 0.231, n + ".Lower")
anchors = [stone(-1, 0.87), stone(1, 0.801), stone(-1, 0.609), stone(1, 0.434)]
tokens = [
    V((-0.119, -0.293, 2.551)),
    V((0.118, 0.135, 2.371)),
    V((-0.133, -0.038, 1.973)),
    V((0.102, 0.237, 1.775)),
]
for i, a in enumerate(anchors):
    joint(f"Token.{i}", a, tokens[i], "Head")
    joint(f"Toll.{i}", tokens[i], tokens[i] - 0.1 * Z, f"Token.{i}")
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


salt = mesh.front = finish("Salt shingles", (0.391, 0.331, 0.278), 0.189, 0.639)
dark = finish("Hollow salt", (0.147, 0.116, 0.112), 0.223, 0.561)
vein = finish("Ague veins", (0.139, 0.042, 0.193), 0.313, 0.354, 0.168)
token = finish("Sunk silver", (0.321, 0.291, 0.249), 0.718, 0.291)
toll = finish("Great toll", (0.734, 0.597, 0.456), 0.589, 0.329)
H = group("Head")


# Folded scales with a broken lower point. Each course curls around the core.
def shard(c, axis, normal, r, h, w, m):
    d = axis.normalized()
    a = normal.cross(d).normalized()
    b = d.cross(a)

    def point(u, v):
        taper = (0.789 + 0.211 * sin(u * pi)) * (1 - u**3)
        return (
            c
            + d * h * u
            + a * (2 * v - 1) * r * taper
            + b * r * (0.333 * sin(v * pi) + 0.525 * u**2),
            w,
            (u, v),
        )

    grid(3, 2, point, m)


def crust(line, radius, w, rows, count):
    tube(line, radius, w, dark, rows, 12)
    for i in range(rows):
        u = i / rows
        a = line(u)
        d = (line(u + 0.001) - a).normalized()
        normal = d.cross(Y).normalized()
        y = d.cross(normal)
        for j in range(count):
            t = (j + 0.5 * (i % 2) + rand(-0.083, 0.083)) * tau / count
            b = y * cos(t) + normal * sin(t)
            r = radius(u)
            scale = rand(0.76, 1.24)
            shard(
                a + b * r * 0.89,
                d + b * 0.221,
                b,
                r * 4.34 / count * scale,
                (line(u + 1 / rows) - a).length
                * min(rows - i - 0.29, rand(1.61, 2.62)),
                w,
                dark if rand(0, 1) < 0.091 else salt,
            )
    for j in range(4):
        tube(
            lambda t: line(t)
            + radius(t)
            * 0.963
            * (X * sin(t * 6 + j * 1.571) + Y * cos(t * 6 + j * 1.571)),
            0.009,
            w,
            vein if j == 0 else token,
            24,
            5,
        )


for s in sides:
    n = f"Leg.{s}"
    a, b, h, g = legs[n]

    def span(t):
        return stone(s, 1 - t)

    def width(t):
        return (
            0.091
            + 0.043 * sin(t * pi * 3) ** 2
            + 0.014 * cos(51 * t)
            + 0.042 * sin(t * pi)
        )

    crust(span, width, H, 31, 13)
    for j in range(9):
        u = 0.086 + j * 0.074
        c = span(u) - s * X * width(u) * 0.58
        tube(
            lambda v: c - v * Z * (0.457 - u * 0.324) - s * X * 0.061 * v,
            lambda v: 0.051 * (1 - v) ** 1.376 + 0.001,
            H,
            salt,
            7,
            7,
        )
    for j in range(15):
        u = j * 0.049 + 0.066
        c = span(u) + width(u) * F * 0.961
        rod(
            c - X * 0.061 * s - Z * 0.04,
            c + X * 0.066 * s + Z * 0.047,
            0.012,
            H,
            toll,
            6,
        )
    crust(
        lambda t: a.lerp(b, t) + X * s * 0.073 * sin(t * pi),
        lambda t: 0.105 + 0.059 * t**3,
        group(n),
        12,
        11,
    )
    crust(
        lambda t: b.lerp(h, t) + X * s * 0.047 * sin(t * pi),
        lambda t: 0.064 + 0.074 * (1 - t) ** 5 + 0.029 * t**4,
        group(n + ".Lower"),
        17,
        10,
    )
    w = group(n + ".Foot")
    oval(b, 0.123 * X, 0.126 * Y, 0.123 * Z, dark, group(n), 12, 7)
    oval(h, 0.077 * X, 0.082 * Y, 0.074 * Z, vein, group(n + ".Lower"), 12, 6)
    for j in range(13):
        q = j * tau / 13
        normal = X * cos(q) + Y * sin(q)
        shard(
            b + 0.129 * normal + 0.104 * Z,
            -Z + normal * 0.067,
            normal,
            0.061,
            0.186 + 0.032 * sin(9 * q),
            group(n),
            salt,
        )
        shard(
            h + 0.076 * normal + 0.086 * Z,
            -Z + normal * 0.281,
            normal,
            0.027,
            0.116 + 0.016 * sin(5 * q),
            group(n + ".Lower"),
            salt,
        )
    for j in range(3):
        tip = h + X * (j - 1) * 0.131 + F * (0.306 - 0.039 * abs(j - 1)) - Z * 0.288
        crust(
            lambda t: h.lerp(tip, t) + Z * 0.035 * sin(t * pi),
            lambda t: 0.059 * (1 - t) + 0.009,
            w,
            8,
            6,
        )
        oval(tip, 0.036 * X, 0.048 * Y, 0.021 * Z, token, w, 8, 6)
# Silver tolls are cut through, including the fine lining in the keyholes.
for i, (a, c) in enumerate(zip(anchors, tokens)):
    w = group(f"Token.{i}")
    p = group(f"Toll.{i}")
    for s in sides:
        tube(
            lambda u: a.lerp(c + 0.069 * Z, u)
            + 0.006 * s * (X * cos(19 * u) + Y * sin(19 * u)),
            0.003,
            w,
            token,
            24,
            5,
        )
    rim(c + 0.077 * Z, 0.019 * X, 0.029 * Z, 0.006, p, toll, 12)
    outline = [
        X * 0.062 + Z * 0.056,
        Z * 0.106,
        -X * 0.062 + Z * 0.056,
        -X * 0.062 - Z * 0.056,
        -Z * 0.106,
        X * 0.062 - Z * 0.056,
    ]

    def edge(v):
        j = int(6 * v) % 6
        return outline[j].lerp(outline[(j + 1) % 6], (6 * v) % 1)

    for s in sides:
        grid(
            1,
            6,
            lambda u, v: (c + edge(v) * (0.376 + 0.624 * u) + s * F * 0.021, p, (u, v)),
            toll,
            s > 0,
        )
        for k in (0.431, 0.919):
            tube(lambda v: c + edge(v) * k + F * s * 0.021, 0.005, p, token, 18, 5)
    for k in (0.376, 1):
        grid(
            1,
            6,
            lambda u, v: (c + edge(v) * k + F * 0.021 * (2 * u - 1), p, (u, v)),
            token,
            k == 1,
        )
mesh.finish("The four lost tolls")


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    draw = beat("Attack", 0.045, 0.329, 0.343, 0.5)
    cast = beat("Attack", 0.315, 0.5, 0.5, 0.768)
    after = beat("Attack", 0.513, 0.698, 0.72, 0.993)
    hit = beat("Hit", 0.001, 0.227, 0.26, 0.847)
    win = beat("Victory", 0.044, 0.38, 0.631, 0.964)
    fall = beat("Yield", 0.103, 0.904)
    delta = V(
        (
            0.039 * sin(p) * (1 - cast) + 0.063 * walk * sin(p),
            0.105 * draw - 0.196 * cast + 0.124 * hit,
            -0.037
            + 0.026 * cos(p)
            - 0.141 * walk
            - 0.106 * draw
            - 0.134 * cast
            - 0.392 * fall,
        )
    )
    key("Root", Q(), delta)
    bend = Q(
        Z,
        0.083 * sin(p) * (1 - cast)
        + 0.211 * walk * sin(p)
        + 0.287 * draw
        - 0.071 * cast
        + 0.105 * hit,
    ) @ Q(
        X,
        0.061 * sin(p) * (1 - cast)
        - 0.233 * draw
        + 0.688 * cast
        - 0.159 * after
        - 0.267 * hit
        - 0.124 * win
        + 1.117 * fall,
    )
    key("Head", bend)
    for s in sides:
        n = f"Leg.{s}"
        plant(
            legs,
            key,
            n,
            (0.173 * s * cos(p) * F + Z * 0.136 * max(0, s * sin(p)) ** 2) * walk
            - delta,
        )
    for j in range(4):
        s = (-1) ** j
        q = Q(
            Y,
            s
            * (
                0.076 * cos(p + j) * (1 - cast)
                + 0.181 * draw
                - 0.237 * win
                + 0.261 * fall
            ),
        ) @ Q(
            X,
            0.177 * sin(p - j * 0.741) * (1 - cast)
            + 0.16 * walk * sin(2 * p + j)
            + 0.41 * draw
            - 0.801 * cast
            + 0.253 * after
            + 0.357 * hit
            - 0.29 * win
            + 0.342 * fall,
        )
        key(f"Token.{j}", q)
        key(
            f"Toll.{j}",
            (bend @ q).inverted()
            @ Q(
                Z,
                0.219 * sin(p + j)
                + s * (0.41 * hit + tau * cast + pi * win + 0.74 * fall),
            ),
        )


bake(rig, (122, 56, 108, 34, 128, 98), pose)
