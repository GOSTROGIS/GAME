"""Warehouse of One Body • Graven March. Blender 4.3 -- model.glb."""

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
    "Warehouse of One Body",
    bpy.data.armatures.new("Nine locked vaults"),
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

pelvis = 1.784 * Z
bones["Root"].head = pelvis
bones["Root"].tail = pelvis + 0.17 * Z
joint("Spine", pelvis, 2.99 * Z, "Root")
joint("Head", 2.993 * Z, 3.48 * Z, "Spine")
legs = {}
arms = {}
for s in sides:
    hip = pelvis + X * 0.245 * s
    knee = X * s * 0.32 + Z * 0.981 + F * 0.216
    foot = X * s * 0.348 + Z * 0.227 + Y * 0.038
    n = f"Leg.{s}"
    legs[n] = (hip, knee, foot, foot + F * 0.34)
    joint(n, hip, knee, "Root")
    joint(n + ".Lower", knee, foot, n)
    joint(n + ".Foot", foot, foot + F * 0.34, n + ".Lower")
    a = Z * 2.914 + X * s * 0.505
    b = Z * 2.236 + X * s * 0.659 + F * 0.033
    g = Z * 1.975 + X * s * 0.961 + F * 0.437
    arms[s] = (a, b, g)
    joint(f"Arm.{s}", a, b, "Spine")
    joint(f"Forearm.{s}", b, g, f"Arm.{s}")
    joint(f"Grip.{s}", g, g + Z * 0.135, f"Forearm.{s}")
pin = arms[-1][2] - 0.091 * Z
joint("Lamp", pin, pin - 0.67 * Z, "Grip.-1")
joint("Prism", pin - 0.462 * Z, pin - 0.591 * Z, "Lamp")
for i in range(5):
    c = Z * (1.68 + i * 0.134) + F * 0.272
    joint(f"Drawer.{i}", c, c + 0.135 * F, "Spine")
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


bone = mesh.front = finish("Drawer ivory", (0.486, 0.377, 0.257), 0.24, 0.47)
wood = finish("Ironwood", (0.079, 0.046, 0.031), 0.45, 0.54)
trim = finish("Tarnished fittings", (0.361, 0.184, 0.059), 0.78, 0.34)
shade = finish("Drawer depths", (0.018, 0.012, 0.009), 0.36, 0.53)
glass = finish("Cobalt prisms", (0.021, 0.058, 0.204), 0.43, 0.19, 0.32)
light = finish("Witchlight", (0.211, 0.561, 0.938), 0.32, 0.18, 1.83)


def stud(c, r, w, m=trim):
    oval(c, X * r, Y * r, Z * r, m, w, 7, 4)


def block(c, x, y, z, w, m):
    for a, b, d in ((x, y, z), (y, z, x), (z, x, y)):
        for s in sides:
            grid(
                1,
                1,
                lambda u, v: (c + a * (2 * v - 1) + b * (2 * u - 1) + s * d, w, (u, v)),
                m,
                a.cross(b).dot(d) * s < 0,
            )


def spire(c, h, r, w):
    for k in (0, 0.19, 0.26, 0.66):
        rim(c + Z * k * h, X * r * (1 - k), Y * r * (1 - k), 0.007, w, trim, 10)
    tube(lambda u: c + u * Z * h, lambda u: r * (1 - u) ** 1.37 + 0.001, w, wood, 8, 8)
    stud(c + 0.23 * h * Z, r * 0.84, w)


def chest(c, x, y, z, w, m=wood):
    block(c, X * x, Y * y, Z * z, w, m)
    for s in sides:
        for j in sides:
            a = c + X * s * x + Y * j * y
            rod(a - z * Z, a + z * Z, 0.012, w, trim, 6)


def drawer(c, w, x, z, f=F, depth=0.058):
    block(c - f * depth, x * X, depth * f, z * Z, w, wood)
    block(c + 0.004 * f, 0.897 * x * X, 0.007 * f, z * 0.768 * Z, w, shade)
    block(c + 0.013 * f, 0.79 * x * X, 0.006 * f, z * 0.61 * Z, w, wood)
    for s in sides:
        a = c + f * 0.016 + s * x * 0.811 * X
        stud(a, 0.009, w)
    rim(c + 0.023 * f, 0.246 * x * X, 0.384 * z * Z, 0.008, w, trim, 10)
    rod(c, c + 0.021 * f, 0.011, w, trim, 6)


def arch(c, x, z, w, f):
    for s in sides:
        a = c + s * x * X
        block(a + z * 0.5 * Z, X * 0.029, f * 0.034, Z * z * 0.51, w, bone)
        for i in range(6):
            stud(a + Z * (0.034 + i * z * 0.18) + 0.036 * f, 0.01, w)
    for i in range(11):
        t = (i + 0.5) * pi / 11
        r = cos(t) * X + sin(t) * Z
        b = c + z * Z + r * x
        block(b, r * 0.034, r.cross(f) * (0.146 * x), f * 0.034, w, bone)
        stud(b + f * 0.034, 0.009, w)


S = group("Spine")
H = group("Head")
chest(Z * 2.344, 0.368, 0.229, 0.586, S, shade)
chest(Z * 1.788, 0.319, 0.239, 0.203, S)
chest(Z * 3.266, 0.166, 0.171, 0.267, H, shade)
for s in sides:
    f = s * F
    arch(Z * 2.114 + f * 0.299, 0.169, 0.542, S, f)
    arch(Z * 3.069 + f * 0.221, 0.134, 0.279, H, f)
    for i in range(4):
        drawer(Z * (3.113 + i * 0.085) + f * 0.199, H, 0.102, 0.039, f)
    for j in sides:
        for i in range(8):
            drawer(
                Z * (1.879 + i * 0.134) + f * 0.287 + j * X * 0.279, S, 0.069, 0.061, f
            )
        a = Z * 2.912 + X * j * 0.369 + f * 0.218
        spire(a, 0.172, 0.043, S)
        rod(a, a - 1.13 * Z, 0.021, S, trim)
        spire(3.511 * Z + X * 0.129 * j + f * 0.13, 0.145, 0.039, H)
        for i in range(5):
            stud(a - Z * (0.124 + 0.231 * i) + f * 0.023, 0.012, S)
    for i in range(5):
        drawer(Z * (2.31 + i * 0.093) + f * 0.254, S, 0.121, 0.044, f)
    for i in range(5):
        drawer(
            Z * (1.68 + i * 0.134) + f * 0.307,
            group(f"Drawer.{i}") if s == 1 else S,
            0.142,
            0.061,
            f,
            0.123,
        )
    for i in range(3):
        chest(Z * (2.025 + i * 0.397) + X * s * 0.376, 0.018, 0.177, 0.181, S)
        block(
            Z * (2.025 + i * 0.397) + X * s * 0.399,
            X * 0.019,
            Y * 0.09,
            Z * 0.143,
            S,
            bone,
        )
spire(3.493 * Z, 0.237, 0.081, H)


def hinge(c, w, r, axis=F):
    u = axis.orthogonal().normalized()
    v = axis.cross(u).normalized()
    stud(c, r, w, wood)
    for s in sides:
        b = c + axis * r * 0.79 * s
        rim(b, u * r * 0.728, v * r * 0.728, 0.014, w, trim, 12)
        rod(c, b + axis * s * r * 0.25, r * 0.36, w, trim)
        for i in range(6):
            t = tau * i / 6
            stud(b + r * 0.535 * (u * cos(t) + v * sin(t)), 0.012, w)


def spar(a, b, w, r):
    axis = (b - a).normalized()
    d = axis.cross(F).normalized()
    e = axis.cross(d)
    h = (b - a) * 0.353
    c = (a + b) * 0.5
    block(c, d * r, e * r * 0.799, h, w, wood)
    for s in sides:
        block(c + s * e * r * 0.813, d * r * 0.666, e * r * 0.114, h * 0.921, w, bone)
        for j in sides:
            base = c + r * (s * e * 0.799 + d * j)
            rod(base + h, base - h, 0.015, w, trim, 7)
        for k in range(5):
            stud(c + s * e * r * 0.936 + h * (k - 2) * 0.386, 0.012, w)
    rod(a, b, 0.68 * r, w, shade)
    for u in (0.132, 0.198, 0.808, 0.877):
        rim(a.lerp(b, u), d * r * 1.08, e * r * 1.08, 0.018, w, trim, 10)


def lantern(c, h, w, p):
    r = h * 0.244
    oval(c, X * r * 0.651, Y * r * 0.651, Z * 0.396 * h, glass, p, 12, 7)
    for s in sides:
        a = c + Z * s * h * 0.406
        rod(a, a + Z * s * h * 0.079, r * 0.824, w, wood)
        for k in (0.306, 0.406, 0.463):
            rim(c + s * Z * h * k, X * r * 0.885, Y * r * 0.885, 0.012, w, trim, 14)
    for j in range(8):
        d = X * cos(j * pi / 4) + Y * sin(j * pi / 4)
        a = c + d * r * 0.825
        rod(a - Z * h * 0.427, a + Z * h * 0.427, 0.01, w, trim, 6)
        if j % 2 == 0:
            rod(
                c + d * r * 0.645 - Z * 0.189 * h,
                c + d * r * 0.645 + Z * 0.189 * h,
                0.009,
                p,
                light,
                6,
            )
    spire(c + Z * h * 0.451, 0.139, r * 0.71, w)


for s in sides:
    n = f"Leg.{s}"
    a, b, g, t = legs[n]
    spar(a, b, group(n), 0.142)
    spar(b, g, group(n + ".Lower"), 0.113)
    for i in range(5):
        drawer(a.lerp(b, 0.208 + i * 0.133) + F * 0.149, group(n), 0.088, 0.047)
    for i in range(4):
        drawer(
            b.lerp(g, 0.207 + i * 0.167) + F * 0.124, group(n + ".Lower"), 0.074, 0.051
        )
    hinge(a, group(n), 0.16, s * X)
    hinge(b, group(n + ".Lower"), 0.15, s * X)
    w = group(n + ".Foot")
    hinge(g, w, 0.119, s * X)
    chest(g + 0.106 * F - Z * 0.106, 0.152, 0.249, 0.103, w)
    for j in range(-1, 2):
        a = g + 0.235 * F + X * j * 0.093 - 0.088 * Z
        block(a, 0.04 * X, 0.179 * F, 0.043 * Z, w, bone)
        block(a + F * 0.117 - Z * 0.099, X * 0.041, F * 0.097, Z * 0.04, w, wood)
        rod(a + 0.095 * F, a + 0.185 * F - 0.103 * Z, 0.043, w, trim, 7)
    lantern(g + 0.175 * F + 0.079 * Z, 0.196, w, w)
    a, b, g = arms[s]
    w = group(f"Arm.{s}")
    hinge(a, w, 0.153)
    spire(a + 0.118 * Z, 0.162, 0.061, w)
    spar(a, b, w, 0.104)
    w = group(f"Forearm.{s}")
    hinge(b, w, 0.122)
    spar(b, g, w, 0.093)
    w = group(f"Grip.{s}")
    hinge(g - F * 0.108, w, 0.112, X)
    for k in range(4):
        j = g + Z * (k - 1.5) * 0.053
        for f in range(4):
            t = pi * (0.13 + 0.343 * f)
            q = t + 0.343 * pi
            m = j + 0.078 * (s * X * sin(t) + Y * cos(t))
            rod(m, j + 0.078 * (s * X * sin(q) + Y * cos(q)), 0.024, w, wood)
            stud(m, 0.029, w)
    rod(g + Y * 0.127 - X * s * 0.055, g + F * 0.061 - X * s * 0.057, 0.032, w, trim)
    if s == 1:
        rod(g - Z * 1.681, g + Z * 0.771, 0.046, w, wood)
        for i in range(12):
            rim(g + Z * (i * 0.189 - 1.596), X * 0.047, Y * 0.047, 0.014, w, trim, 12)
        lantern(g + Z * 0.963, 0.456, w, w)
        spire(g + 1.21 * Z, 0.19, 0.062, w)
    else:
        rod(g + 0.086 * Z, pin, 0.042, w, wood)
        rim(g + 0.165 * Z, X * 0.064, Z * 0.083, 0.019, w, trim)
L = group("Lamp")
for i in range(6):
    rim(pin - i * Z * 0.041, (X if i % 2 else F) * 0.021, 0.034 * Z, 0.008, L, trim, 10)
lantern(pin - Z * 0.462, 0.509, L, group("Prism"))
tube(
    lambda t: pin - Z * (0.682 + 0.188 * t),
    lambda t: 0.078 * (1 - t) ** 1.5 + 0.001,
    L,
    trim,
    10,
    9,
)
# The swivel runs through both casings so the neck stays seated under tilt.
hinge(2.975 * Z, S, 0.124, Z)
for j in range(4):
    rim(
        Z * (2.921 + j * 0.031),
        X * (0.151 - j * 0.008),
        Y * (0.151 - j * 0.008),
        0.014,
        S,
        trim,
        15,
    )
for s in sides:
    rod(X * s * 0.295 + Z * 2.914, X * s * 0.495 + Z * 2.914, 0.073, S, wood)
    for j in range(3):
        tube(
            lambda u: X * s * (0.108 + 0.237 * u)
            + Z * (3.144 - 0.207 * u - 0.085 * sin(pi * u))
            + Y * (0.089 - 0.076 * j),
            0.015,
            lambda u: mix("Head", "Spine", u),
            trim if j == 1 else wood,
            16,
            7,
        )
    for j in range(3):
        a = Z * (1.712 + j * 0.108) + X * s * 0.229
        drawer(a + 0.257 * F, S, 0.064, 0.041)
        drawer(a - 0.257 * F, S, 0.064, 0.041, Y)
mesh.finish("Nine locked vaults")


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    load = beat("Attack", 0.028, 0.32, 0.351, 0.5)
    cast = beat("Attack", 0.326, 0.5, 0.5, 0.791)
    settle = beat("Attack", 0.524, 0.713, 0.728, 0.973)
    hit = beat("Hit", 0, 0.164, 0.217, 0.834)
    win = beat("Victory", 0.033, 0.338, 0.697, 0.98)
    fall = beat("Yield", 0.132, 0.945)
    sway = 0.026 * sin(p) * (1 - cast) + 0.089 * walk * sin(p)
    shift = V(
        (
            sway,
            0.042 * load - 0.211 * cast + 0.098 * hit + 0.116 * fall,
            -0.028
            + 0.016 * cos(p)
            - 0.12 * walk
            - 0.113 * load
            - 0.094 * cast
            - 0.287 * fall,
        )
    )
    key("Root", Q(), shift)
    lean = Q(
        Z,
        0.046 * sin(p) * (1 - cast)
        - 0.302 * load
        + 0.529 * cast
        + 0.176 * hit
        + 0.121 * walk * sin(p),
    ) @ Q(
        X,
        0.027 * sin(p) * (1 - cast)
        - 0.081 * load
        + 0.314 * cast
        - 0.178 * hit
        - 0.113 * win
        + 0.464 * fall,
    )
    key("Spine", lean)
    key(
        "Head",
        Q(Z, -0.16 * sin(p) + 0.297 * cast - 0.185 * hit + 0.209 * walk)
        @ Q(
            X, 0.07 * cos(p) - 0.151 * cast + 0.214 * load + 0.259 * fall - 0.279 * win
        ),
    )
    for i in range(5):
        slide = beat(
            "Attack",
            0.036 + i * 0.049,
            0.259 + i * 0.054,
            0.572 + i * 0.034,
            0.787 + i * 0.037,
        )
        key(
            f"Drawer.{i}",
            Q(),
            F
            * (
                0.025
                + 0.019 * sin(p - i)
                + (0.082 + i * 0.022) * slide
                + 0.038 * walk
                + 0.083 * hit
                + 0.138 * win
                + 0.112 * fall
            ),
        )
    for s in sides:
        n = f"Leg.{s}"
        reach = F * 0.241 * s * cos(p) + Z * 0.136 * max(0, s * sin(p)) ** 2
        plant(legs, key, n, reach * walk - shift)
        pitch = (
            0.082 * sin(p + s) * (1 - cast)
            + s * 0.313 * walk * sin(p)
            + 0.246 * hit
            - 0.377 * win
            - 0.219 * fall
        )
        pitch += (
            0.52 * load - 1.239 * cast + 0.311 * settle
            if s < 0
            else -0.132 * load + 0.431 * cast
        )
        a = Q(X, pitch) @ Q(Y, -s * (0.056 + 0.044 * sin(p) * (1 - cast) + 0.417 * win))
        b = Q(
            X,
            -0.103
            + 0.091 * cos(p) * (1 - cast)
            - 0.119 * walk
            - 0.264 * win
            + (0.494 * cast if s < 0 else 0.181 * cast),
        )
        key(f"Arm.{s}", a)
        key(f"Forearm.{s}", b)
        wrist = Q(
            X, 0.084 * sin(p) * (1 - cast) + 0.224 * cast + 0.195 * win + 0.981 * fall
        )
        key(f"Grip.{s}", (lean @ a @ b).inverted() @ wrist)
    swing = (
        0.199 * sin(p) * (1 - cast)
        + 0.348 * walk * sin(p)
        - 0.523 * load
        - 1.327 * cast
        + 0.715 * settle
        + 0.437 * hit
        - 0.312 * win
        + 0.221 * fall
    )
    key("Lamp", wrist.inverted() @ Q(X, swing))
    key(
        "Prism",
        Q(Z, 0.27 * sin(2 * p) + pi * cast + 0.76 * win + 0.28 * hit + 0.42 * fall),
    )


bake(rig, (144, 64, 112, 42, 132, 106), pose)
