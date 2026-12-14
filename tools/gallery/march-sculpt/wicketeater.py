"""Wicket Eater • Next in Line. Blender 4.3 -- wicket_eater/model.glb."""

import bpy, sys, random, numpy as np
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import V, Q, X, Y, Z, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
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
)

F = -Y
sides = (-1, 1)
rng = random.Random(597199)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new("Wicket Eater", bpy.data.armatures.new("Hearthmere"))
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.06, 1.117))
chest = V((0, 0.048, 1.546))
head = V((0, -0.119, 2.135))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.229 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    a = V((s * 0.159, 0.029, 1.112))
    k = V((s * 0.189, -0.107 + 0.087 * s, 0.561))
    b = V((s * 0.234, 0.163 * s, 0.128))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b - 0.231 * Y, f"Shin.{s}")
    a = V((s * 0.261, 0.011, 1.886))
    k = V((s * 0.448, 0.003, 1.497))
    b = V((-0.304, -0.358, 1.559)) if s < 0 else V((0.494, -0.114, 1.061))
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Cuff.{s}", b, b - 0.226 * Z, f"Forearm.{s}")
    joint(
        f"Fold.{s}", V((s * 0.184, 0.034, 1.317)), V((s * 0.217, 0.051, 0.429)), "Root"
    )
joint("Book", arms[-1][2], arms[-1][2] + 0.238 * Z, "Cuff.-1")
joint("Leaf", arms[-1][2] - 0.117 * X, arms[-1][2] - 0.077 * X, "Book")
joint("Wicket", head, head - 0.129 * Z, "Head")
joint("Number", head + 0.213 * F, head + 0.311 * F, "Head")
h.sculpt()


def patina(name, color, rough=0.53, metal=0, wear=0, glow=0):
    m = material(name, color)
    m.roughness = rough
    m.metallic = metal
    if not wear and not glow:
        return m
    m.use_nodes = True
    tree = m.node_tree
    b = tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.224 if not metal else 0.392
    if glow:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = glow
    if wear:
        # Tileable pigment blooms, oxide pits, and isolated hot edge chips.
        sz = 384
        j, i = np.mgrid[:sz, :sz] * tau / sz
        color = np.array(color, dtype=float)
        gridnoise = np.random.default_rng(int(1881 * wear + 7333 * rough))
        f = np.sin(7 * i + 3 * np.sin(5 * j)) + np.cos(9 * j + 4 * np.sin(6 * i))
        for k in [11, 21, 43, 71, 97]:
            f += (
                np.sin(k * i + 5 * np.sin(j * (k - 4)))
                * np.cos((k - 2) * j + np.cos(i * 11))
                * 1.134
            )
        f += gridnoise.normal(0, 0.624, (sz, sz))
        mixin = np.clip((f - 1.29) * 0.621, 0, 1)[:, :, None]
        rgba = np.ones((sz, sz, 4), np.float32)
        c = (
            np.array([0.497, 0.287, 0.121])
            if rough > 0.5
            else np.array([0.613, 0.736, 0.851])
        )
        rgba[:, :, :3] = np.clip(
            ((1 - mixin * wear) * color + mixin * wear * c)
            * (1 + 0.164 * f[:, :, None])
            * 1.082,
            0,
            1,
        ) ** (1 / 2.2)
        im = bpy.data.images.new(name + " bloom", width=sz, height=sz)
        im.pixels.foreach_set(rgba.ravel())
        im.pack()
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = im
        tree.links.new(node.outputs[0], b.inputs["Base Color"])
    return m


h.front = cloth = patina("Clerk broadcloth", (0.051, 0.043, 0.038), 0.914, 0.03, 0.057)
ash = patina("Tobacco serge", (0.084, 0.058, 0.047), 0.897, 0.064, 0.079)
inner = patina("Sack lining", (0.022, 0.018, 0.016), 0.823, 0.02, 0.021)
gilt = patina("Stamp brass", (0.273, 0.139, 0.064), 0.433, 0.716, 0.099)
iron = patina("Boiled iron", (0.061, 0.053, 0.046), 0.351, 0.582, 0.132)
hide = patina("Binding hide", (0.076, 0.047, 0.033), 0.596, 0.137, 0.066)
carbon = patina("Carbon paper", (0.016, 0.009, 0.014), 0.51, 0.041)
slip = patina("Clay ticket", (0.341, 0.276, 0.224), 0.763, 0.079, 0.223)
body = group("Chest")


def arc(points, r, w, m, n=10, k=5):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def post(p, q, r, w, m, k=16, end=None):
    axis = (q - p).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)

    def station(t, v):
        u, b = profile(
            [(0, 0.001), (0, 0.946), (0.026, 1), (0.968, 1), (1, 0.931), (1, 0.001)], t
        )
        pt = p.lerp(q, u) + b * (r if end is None else r + u * (end - r)) * (
            x * cos(v * tau) + y * sin(v * tau)
        )
        return pt, w, (t, v)

    grid(5, k, station, m)


def block(q, x, y, z, w, m):
    def edge(t, v):
        l, r = profile(
            [(-1, 0.001), (-1, 0.873), (-0.899, 1), (0.899, 1), (1, 0.873), (1, 0.001)],
            t,
        )
        u = cos(v * tau)
        a = sin(v * tau)
        square = lambda b: (1 if b > 0 else -1) * abs(b) ** 0.218
        return (
            q + max(-1, min(1, l)) * z + r * (x * square(u) + y * square(a)),
            w,
            (v, t),
        )

    grid(10, 24, edge, m, x.cross(y).dot(z) < 0)


def sleeve(a, b, r, q, w, empty=False):
    axis = (b - a).normalized()
    side = axis.orthogonal().normalized()
    up = axis.cross(side)

    def cloth_at(t, v, d=0):
        u = v * tau
        rho = (
            r * (1 - t)
            + q * t
            + 0.008 * sin(t * 39 + u * 3)
            + 0.005 * sin(u * 11 + 3 * t)
            + d
        )
        return (
            a.lerp(b, t)
            + rho * (side * cos(u) + up * sin(u))
            + 0.019 * axis * t * t * cos(u * 3)
        )

    grid(22, 28, lambda t, v: (cloth_at(t, v), w, (v, t)), cloth)
    for j in range(5):
        tube(lambda v: cloth_at((j + v) / 5, v, 0.001), 0.005, w, ash, 21, 5)
    if empty:
        grid(
            8,
            28,
            lambda t, v: (cloth_at(0.646 + 0.354 * t, v, -0.009), w, (v, t)),
            inner,
            True,
        )
        post(a.lerp(b, 0.626), a.lerp(b, 0.697), q * 0.922, w, inner)
        grid(2, 28, lambda t, v: (cloth_at(1, v, -0.009 * t), w, (v, t)), ash)
        for t in [0.831, 0.957]:
            tube(lambda v: cloth_at(t, v, 0.004), 0.009, w, gilt, 24, 6)
    return cloth_at


for s in sides:
    a, k, b = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    post(a, k, 0.149, thigh, cloth, 16, 0.137)
    sleeve(k, b, 0.086, 0.068, shin)
    oval(k, 0.127 * X, 0.113 * Y, 0.124 * Z, cloth, shin, 16, 11)
    d = V((s * 0.196, -0.982, 0))
    x = V((0.982, s * 0.196, 0))
    oval(
        b + d * 0.069 - 0.058 * Z, 0.092 * x, 0.187 * d, 0.069 * Z, cloth, foot, 21, 13
    )
    oval(b + d * 0.083 - 0.111 * Z, 0.09 * x, 0.196 * d, 0.0168 * Z, iron, foot, 22, 11)
    oval(b + d * 0.194 - 0.073 * Z, 0.087 * x, 0.099 * d, 0.052 * Z, iron, foot)
    for j in range(6):
        p = b + 0.033 * j * d - (0.021 + 0.009 * j) * Z
        ring(
            p,
            x * (0.092 - 0.001 * j),
            Z * (0.073 - 0.006 * j),
            0.006,
            foot,
            ash if j % 3 else gilt,
            21,
        )
        bead(p + 0.091 * x * s, 0.008, foot, gilt)
    a, k, b = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    sleeve(a, k, 0.119, 0.106, upper)
    oval(k, 0.082 * X, 0.079 * Y, 0.086 * Z, cloth, lower)
    cuff = sleeve(k, b, 0.097, 0.109, lower, True)
# Bound leg wraps and patched knee breeches behind the skirt.
for s in sides:
    a, k, b = legs[s]
    w = group(f"Thigh.{s}")
    sleeve(a, k, 0.143, 0.126, w)
    for j in range(4):
        ring(
            k + Z * (0.016 - 0.016 * j),
            X * (0.123 - 0.007 * j),
            Y * (0.109 - 0.007 * j),
            0.013,
            w,
            ash,
            16,
        )


def coat(t, a, d=0):
    x, y, z = profile(
        [
            (0.179, 0.166, 2.079),
            (0.338, 0.213, 1.909),
            (0.342, 0.249, 1.664),
            (0.272, 0.194, 1.323),
            (0.374, 0.286, 1.054),
            (0.463, 0.396, 0.771),
            (0.499, 0.441, 0.514),
        ],
        t,
    )
    pleat = (
        0.014 * sin(11 * a + 1.732 * t)
        + 0.006 * sin(39 * a - 9 * t)
        + 0.006 * sin(17 * a + 9 * t)
    )
    return (
        (d + x + pleat) * X * sin(a)
        + (0.019 - (d + pleat + y) * cos(a) - 0.087 * (1 - t) ** 4 - 0.016 * t * t) * Y
        + Z * (z + 0.069 * cos(a * 3 + 0.166) * t**4 + 0.009 * sin(41 * a) * t**5)
    )


def tailored(t, s):
    if t <= 0.571:
        return mix("Chest", "Root", ease((t - 0.227) * 3.14))
    return mix("Root", f"Fold.{s}", ease((t - 0.552) * 2.187))


grid(
    49,
    102,
    lambda t, v: (
        coat(0.881 * t, tau * v, -0.009),
        tailored(0.881 * t, 1 if v < 0.5 else -1),
        (v, t),
    ),
    inner,
    True,
)
for s in sides:
    for j in range(2):

        def panel(t, v):
            a = (0.019 + 0.231 * j + 0.062 * t * t) + (pi - 0.231 * j) * v
            return coat(
                t * (0.901 + 0.099 * j),
                s * a,
                0.017 + 0.033 * j + 0.009 * sin(14 * v + 7 * t),
            )

        def fit(t):
            return tailored(t * (0.901 + 0.099 * j), s)

        grid(
            43,
            51,
            lambda t, v: (panel(t, v), fit(t), (v, t)),
            cloth if j else ash,
            s > 0,
        )
        for a in [0.004, 0.023, 0.981]:
            tube(lambda t: panel(t, a), 0.007, fit, hide, 42, 5)
        for a in [0.968, 0.992]:
            tube(lambda t: panel(a, t), 0.005, fit(a), hide, 36, 5)
        for i in range(61):
            v = i / 61
            p = panel(1, v)
            arc(
                [p, p + 0.003 * X - 0.008 * Z, p + 0.011 * X - Z * rf(0.008, 0.031)],
                0.003,
                fit(1),
                ash,
                4,
                4,
            )
    if s == 1:
        for t in [0.157, 0.231, 0.311, 0.394, 0.488]:
            p = coat(t, 0, 0.047)
            post(p, p + 0.017 * F, 0.024, tailored(t, 1), iron, 13)
            ring(p + 0.019 * F, 0.02 * X, 0.02 * Z, 0.004, tailored(t, 1), gilt, 13)
            for b in sides:
                bead(p + 0.02 * F + 0.006 * b * X, 0.004, tailored(t, 1), ash)
    # Stitched shoulder mantle. A separate yoke crosses the rear seam.
    for j in range(7):
        v0 = 0.276 + j * 0.419

        def flap(t, v):
            a = v0 + 0.451 * v
            return (
                coat(
                    t * (0.249 + 0.043 * cos(2 * a)),
                    a * s,
                    0.041 + t * 0.086 + 0.011 * sin(7 * v + 3 * t),
                )
                - 0.023 * sin(v * 3) * t**4 * Z
            )

        grid(18, 14, lambda t, v: (flap(t, v), body, (v, t)), cloth, s > 0)
        for v in [0.012, 0.954]:
            tube(lambda t: flap(t, v), 0.005, body, hide, 16, 4)
        tube(lambda t: flap(0.968, t), 0.007, body, hide, 15, 4)
        for k in range(13):
            a = flap(1, k / 13)
            post(a, a - Z * rf(0.009, 0.027), 0.003, body, ash, 5, 0.001)
    for i in range(2):
        start = V((0.257 * s, -0.181, 1.821))

        def strap(t):
            return path(
                [
                    start,
                    V((0.201 * s, -0.136, 1.982)),
                    V((0.207 * s, 0.071, 2.012)),
                    V((0.217 * s, 0.232, 1.858)),
                    V((0.142 * s, 0.343, 1.672)),
                    V((-0.228 * s, 0.279, 1.331)),
                ],
                t,
            )

        def w(t):
            return mix("Chest", "Root", ease((t - 0.621) * 2.639))

        tube(lambda t: strap(t) + i * 0.023 * X, 0.018, w, hide, 33, 7)
        tube(lambda t: strap(t) + i * 0.023 * X + 0.017 * Y, 0.003, w, ash, 31, 4)
    for j in [0.589, 0.713, 0.944]:
        q = strap(j) + 0.011 * X + 0.014 * Y
        block(q, 0.034 * X, 0.011 * Y, 0.019 * Z, w(j), iron)
        bead(q + 0.015 * Y, 0.008, w(j), gilt)
# The folded collar and broad sash close the visible seam.
for i in range(5):
    a = V((0, -0.066, 1.951 + 0.037 * i))
    oval(a, 0.208 * X, 0.197 * Y, 0.061 * Z, cloth, body, 22, 11)
    ring(a, 0.21 * X, 0.201 * Y, 0.009, body, ash, 27)
for i in range(3):
    tube(
        lambda t: coat(0.471 + 0.026 * i, t * tau, 0.081) + 0.016 * sin(11 * t + i) * Z,
        0.031,
        group("Root"),
        hide,
        62,
        8,
    )
tube(
    lambda t: coat(t * 0.509, pi, 0.077),
    0.009,
    lambda t: tailored(t * 0.509, 1),
    hide,
    26,
)
# Blackened round wicket. The visor has a real inset aperture,
# overlapping folded seams and two articulated rows of carbon teeth.
q = head + 0.083 * Z


def shell(t, v):
    z, x, y = profile(
        [
            (-0.201, 0.034, 0.051),
            (-0.156, 0.131, 0.144),
            (-0.07, 0.189, 0.198),
            (0.016, 0.207, 0.213),
            (0.117, 0.184, 0.192),
            (0.174, 0.121, 0.133),
            (0.196, 0.082, 0.091),
            (0.208, 0.001, 0.001),
        ],
        t,
    )
    a = tau * v
    r = 0.002 * sin(19 * a + t * 4) + 0.001 * cos(46 * a - 21 * t)
    return q + Z * z + (x + r) * sin(a) * X + (y + r) * cos(a) * F


w = group("Head")
grid(41, 66, lambda t, v: (shell(t, v), w, (v, t)), iron, True)
for j in range(7):
    t = 0.143 + j * 0.089
    tube(lambda v: shell(t, v), 0.004, w, ash, 32, 5)
for s in sides:
    a = q + s * 0.183 * X
    post(a - 0.019 * s * X, a + 0.021 * s * X, 0.069, w, iron, 17)
    ring(a + 0.021 * s * X, 0.061 * Z, 0.061 * Y, 0.008, w, hide, 16)
    for j in range(7):
        t = tau * j / 7
        bead(
            a + 0.028 * s * X + 0.051 * Z * cos(t) + 0.051 * Y * sin(t), 0.008, w, gilt
        )
    for i in range(11):
        t = (i + 0.5) / 12
        arc(
            [
                shell(t, 0.164 * s),
                shell(t + 0.037, 0.211 * s),
                shell(t + 0.072, 0.226 * s),
            ],
            0.002,
            w,
            ash,
            7,
            4,
        )
p = q + 0.206 * F
grid(
    11,
    37,
    lambda t, v: (
        p
        + (2 * v - 1) * 0.158 * X
        + (0.013 - 0.049 * (2 * v - 1) ** 4) * F
        + (0.139 * t - 0.077) * Z,
        w,
        (t, v),
    ),
    carbon,
    True,
)
for s in sides:
    q0 = p + s * 0.148 * X - 0.014 * F
    arc([q0 - 0.064 * Z, q0, q0 + 0.081 * Z], 0.013, w, iron, 11, 7)
    ring(q0, 0.013 * X, 0.042 * Z, 0.003, w, gilt, 12)
for s in sides:
    w = group("Head" if s == 1 else "Wicket")
    for j in range(3 if s == 1 else 5):
        z = s * (0.029 + j * 0.026)
        width = 0.164 - 0.003 * j**2

        def jaw(t, v):
            x = 2 * v - 1
            return (
                p
                + width * x * X
                + 0.056 * F
                - 0.116 * x**4 * F
                - 0.017 * j * F
                + (z + s * 0.027 * t - 0.007 * x**2 + 0.0017 * sin(31 * v + 11 * t)) * Z
            )

        grid(6, 29, lambda t, v: (jaw(t, v), w, (v, t)), iron, s > 0)
        tube(lambda v: jaw(0.939, v), 0.005, w, ash, 28, 5)
        for k in sides:
            arc(
                [
                    jaw(0.379, 0.5 + 0.477 * k),
                    q + k * 0.203 * X + 0.063 * F + Z * z,
                    q + 0.197 * k * X,
                ],
                0.009,
                w,
                iron,
                9,
            )
            bead(jaw(0.421, 0.5 + 0.416 * k) + 0.011 * F, 0.006, w, gilt)
    for k in range(15):
        t = (k + 0.5) / 15
        x = t * 2 - 1
        v = p + X * x * 0.151 + F * (0.042 - 0.024 * x * x) + s * 0.034 * Z
        post(v, v - s * Z * rf(0.008, 0.022), 0.008, w, carbon, 4, 0.002)
# A called number comes out of the slit as the lower plates open.
p = q + 0.123 * F
w = group("Number")
block(p, 0.053 * X, 0.111 * Y, 0.002 * Z, w, slip)
for x in [-0.017, 0.017]:
    for a in [0, 0.026, -0.026]:
        block(
            p + x * X + (0.062 + a) * F + 0.003 * Z,
            0.011 * X,
            0.002 * Y,
            0.001 * Z,
            w,
            carbon,
        )
    block(
        p + (x + 0.012) * X + 0.063 * F + 0.003 * Z,
        0.002 * X,
        0.026 * Y,
        0.001 * Z,
        w,
        carbon,
    )
block(p - 0.029 * X + 0.051 * F + 0.003 * Z, 0.002 * X, 0.016 * Y, 0.001 * Z, w, carbon)
# The set of petitions is thick enough to carry the palm at the rear
# and four individual fingertips plus thumb over the front board.
p = arms[-1][2]
w = group("Book")
for j in range(12):
    d = p + 0.092 * Z + (0.021 + j * 0.007) * F - 0.043 * X
    block(
        d,
        (0.134 + rf(-0.011, 0.012)) * X,
        0.003 * Y,
        (0.236 + rf(-0.011, 0.013)) * Z,
        w,
        slip if j % 4 else ash,
    )
for j in [0, 1]:
    d = p + 0.092 * Z - 0.043 * X + (0.011 + 0.108 * j) * F
    block(d, 0.154 * X, 0.011 * Y, 0.257 * Z, w, hide)
    for k in sides:
        post(
            d + 0.147 * k * X - 0.244 * Z,
            d + 0.147 * k * X + 0.244 * Z,
            0.007,
            w,
            ash,
            7,
        )
block(p + 0.092 * Z + 0.067 * F - 0.196 * X, 0.012 * X, 0.069 * Y, 0.251 * Z, w, ash)
for j in [-1, 0, 1]:
    block(
        p + 0.084 * Z + 0.181 * j * Z + 0.067 * F - 0.196 * X,
        0.016 * X,
        0.072 * Y,
        0.012 * Z,
        w,
        gilt,
    )
w = group("Leaf")
block(p + 0.301 * Z - 0.042 * X + 0.039 * F, 0.118 * X, 0.004 * Y, 0.068 * Z, w, slip)
for j in range(4):
    block(
        p + (0.306 + 0.014 * j) * Z - 0.047 * X + 0.044 * F,
        0.084 * X,
        0.002 * Y,
        0.002 * Z,
        w,
        ash,
    )
w = group("Cuff.-1")
oval(p, 0.081 * X, 0.051 * Y, 0.099 * Z, hide, w, 18, 11)
for j in range(4):
    d = p + 0.057 * X + (0.058 - 0.028 * j) * Z
    arc(
        [
            d - 0.071 * X,
            d + 0.092 * X + 0.031 * F,
            d + 0.096 * X + 0.111 * F,
            d + 0.066 * X + 0.151 * F,
            d - 0.046 * X + 0.146 * F - 0.014 * Z,
        ],
        lambda t: 0.024 - 0.011 * t,
        w,
        hide,
        19,
        8,
    )
arc(
    [
        p - 0.046 * X,
        p - 0.067 * X + 0.086 * Z,
        p + 0.051 * X + 0.119 * Z,
        p + 0.14 * X + 0.107 * Z + 0.089 * F,
        p + 0.091 * X + 0.131 * Z + 0.139 * F,
    ],
    0.027,
    w,
    hide,
    13,
    8,
)
p = arms[1][2]
w = group("Cuff.1")
oval(p - 0.062 * Z, 0.057 * X, 0.076 * Y, 0.114 * Z, hide, w, 19, 13)
for j in range(4):
    d = p + (j - 1.5) * 0.031 * Y - 0.139 * Z
    arc(
        [
            d + 0.031 * Z,
            d + 0.014 * X - 0.056 * Z,
            d - 0.046 * X - 0.111 * Z,
            d - 0.084 * X - 0.084 * Z,
        ],
        lambda t: 0.021 - 0.009 * t,
        w,
        hide,
        15,
        8,
    )
    ring(d, 0.019 * X, 0.016 * Y, 0.003, w, ash, 9, 4)
arc(
    [
        p - 0.027 * X - 0.027 * Z,
        p - 0.067 * F - 0.043 * Z,
        p - 0.064 * X + 0.078 * F - 0.122 * Z,
        p - 0.094 * X + 0.033 * F - 0.134 * Z,
    ],
    0.023,
    w,
    hide,
    14,
)
h.finish("Wicket Eater • Next in Line")
counts = dict(Idle=131, Move=42, Attack=97, Hit=34, Victory=128, Yield=103)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    read = cue(1, 16, 22, 36)
    ticket = cue(14, 31, 41, 53)
    rear = cue(26, 39, 41, 57)
    grab = cue(41, 54, 57, 83)
    retire = cue(57, 72, 78, 96)
    hit = beat("Hit", 0, 0.187, 0.239, 0.741)
    echo = beat("Hit", 0.229, 0.632, 0.641, 0.991)
    salute = beat("Victory", 0.028, 0.337, 0.583, 0.926)
    file = beat("Victory", 0.24, 0.592, 0.631, 0.964)
    knee = beat("Yield", 0.036, 0.842)
    bow = beat("Yield", 0.381, 0.964)
    breath = sin(p)
    offset = V(
        (
            0.021 * breath
            + 0.061 * step * cos(p)
            - 0.074 * read
            + 0.082 * rear
            - 0.08 * grab
            + 0.123 * hit,
            -0.024 * breath - 0.063 * step + 0.121 * rear - 0.441 * grab + 0.193 * hit,
            -0.026
            - 0.014 * breath
            - 0.066 * step
            - 0.034 * step * cos(2 * p)
            - 0.074 * read
            - 0.081 * rear
            - 0.144 * grab
            - 0.091 * hit
            - 0.316 * knee,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, b) in legs.items():
        phase = p + pi * (s < 0)
        # A diagonal sidle with the wicket kept facing the queue.
        target = b + step * (
            0.183 * F * cos(phase)
            + 0.074 * X * cos(phase)
            + 0.097 * Z * max(0, sin(phase)) ** 2
        )
        top, bottom, shift = solve(a, k, b, a + offset, target, F + 0.269 * s * X)
        key(f"Thigh.{s}", top, shift)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Fold.{s}",
            Q(
                X,
                0.036 * breath
                + 0.123 * step
                + 0.134 * grab
                + 0.173 * knee
                + 0.119 * hit,
            )
            @ Q(Y, -s * (0.031 + 0.028 * step + 0.087 * ticket + 0.098 * bow)),
        )
    turn = Q(
        Z,
        0.051 * breath
        + 0.083 * step * cos(p)
        + 0.103 * read
        + 0.481 * rear
        - 0.438 * grab
        - 0.221 * hit
        - 0.267 * salute,
    ) @ Q(
        X,
        0.027 * breath
        + 0.074 * step
        + 0.063 * read
        - 0.161 * rear
        + 0.219 * grab
        - 0.161 * hit
        + 0.161 * echo
        + 0.278 * bow,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.041 * breath
            - 0.079 * step * cos(p)
            - 0.516 * read
            - 0.493 * rear
            + 0.397 * grab
            + 0.372 * hit
            - 0.213 * salute,
        )
        @ Q(
            X,
            0.071
            + 0.029 * sin(2 * p)
            + 0.304 * read
            - 0.148 * ticket
            + 0.146 * rear
            - 0.231 * grab
            - 0.214 * hit
            + 0.091 * echo
            - 0.281 * salute
            + 0.277 * bow,
        ),
    )
    key(
        "Number",
        Q(X, 0.084 * breath - 0.119 * ticket - 0.061 * echo - 0.124 * file),
        F * (0.014 * breath + 0.184 * ticket + 0.141 * file + 0.066 * echo),
    )
    key(
        "Wicket",
        Q(
            X,
            0.062
            + 0.041 * breath
            + 0.061 * step
            + 0.319 * ticket
            + 0.277 * grab
            + 0.291 * hit
            + 0.231 * file
            - 0.013 * bow,
        ),
    )
    for s in sides:
        if s < 0:
            upper = Q(
                Y,
                0.079
                + 0.031 * breath
                + 0.084 * step
                + 0.241 * read
                + 0.168 * grab
                + 0.241 * hit
                + 0.239 * salute,
            ) @ Q(
                X,
                -0.093
                + 0.062 * breath
                - 0.292 * read
                - 0.211 * rear
                + 0.111 * grab
                - 0.143 * hit
                - 0.477 * salute
                + 0.111 * bow,
            )
            lower = Q(
                X,
                0.074 * breath
                - 0.142 * read
                + 0.192 * grab
                - 0.137 * salute
                - 0.091 * hit
                + 0.197 * bow,
            )
            hand = Q(
                X, -0.136 - 0.139 * read - 0.169 * grab - 0.136 * hit - 0.334 * salute
            ) @ Q(Y, 0.081 * breath + 0.162 * read - 0.259 * retire)
        else:
            upper = Q(
                X,
                0.044 * breath
                + 0.357 * step * cos(p)
                - 0.217 * read
                - 0.43 * ticket
                + 0.293 * rear
                - 1.163 * grab
                + 0.077 * retire
                + 0.273 * hit
                - 0.431 * salute
                - 0.153 * bow,
            ) @ Q(
                Y,
                -0.213
                - 0.039 * breath
                - 0.411 * rear
                + 0.236 * grab
                - 0.194 * hit
                - 0.269 * salute,
            )
            lower = Q(
                X,
                0.063 * breath
                - 0.289 * step
                - 0.457 * ticket
                - 0.462 * rear
                + 0.073 * grab
                - 0.391 * retire
                + 0.161 * hit
                - 0.436 * salute
                + 0.176 * bow,
            )
            hand = Q(
                X,
                0.096 * breath
                - 0.173 * step
                - 0.191 * read
                - 0.361 * ticket
                - 1.63 * grab
                + 0.192 * hit
                - 0.761 * salute
                + 0.244 * bow,
            ) @ Q(Y, 0.17 * breath - 0.111 * rear + 0.236 * grab)
        key(f"Arm.{s}", upper)
        key(f"Forearm.{s}", lower)
        key(f"Cuff.{s}", (turn @ upper @ lower).inverted() @ hand)
    key("Book", Q())
    key(
        "Leaf",
        Q(
            Y,
            0.123 * breath
            + 0.172 * step
            + 0.217 * read
            - 0.278 * grab
            + 0.27 * echo
            - 0.533 * file
            + 0.141 * knee,
        ),
        0.051 * (read + ticket + file) * Z,
    )


bake(rig, tuple(counts.values()), pose)
