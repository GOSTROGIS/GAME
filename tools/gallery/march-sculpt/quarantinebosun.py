"""Quarantine Bosun • Human Capstan. Blender 4.3 -- quarantine_bosun/model.glb."""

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
rng = random.Random(925915)
rf = rng.uniform
rig = h.rig = bpy.data.objects.new(
    "Quarantine Bosun", bpy.data.armatures.new("Veil Coast Frontier")
)
bpy.context.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = V((0, 0.069, 1.317))
chest = V((0, 0.081, 1.652))
head = V((-0.014, -0.041, 2.376))
bones.new("Root")
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.287 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    a = V((s * 0.133, 0.049, 1.293))
    k = V((s * 0.115, -0.089 + 0.19 * s, 0.741))
    b = V((s * 0.176, 0.327 * s, 0.176))
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b - 0.231 * Y, f"Shin.{s}")
    a = V((s * 0.309, 0.052, 2.161))
    k = V((s * 0.518, 0.013, 1.779))
    b = V((-0.673, -0.432, 1.846)) if s < 0 else V((0.673, -0.207, 1.381))
    arms[s] = (a, k, b)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, b, f"Arm.{s}")
    joint(f"Hand.{s}", b, b - 0.106 * Z, "Root")
    a = V((s * 0.223, 0.026, 1.336))
    joint(f"Rags.{s}", a, a - 0.477 * Z, "Root")
center = V((0, -0.348, 1.593))
joint("Capstan", center, center + 0.181 * F, "Chest")
joint("Rope", V((0, 0.671, 1.146)), V((0, 0.781, 1.146)), "Root")
grip = arms[-1][2] + 0.067 * F
axis = (Z - 0.241 * X - 0.072 * Y).normalized()
joint("Fluke", grip, grip + axis * 0.561, "Hand.-1")
for i in range(5):
    a = -0.31416 + tau * i / 5
    p = center + 0.54 * (X * cos(a) + Z * sin(a))
    joint(f"Bar.{i}", p, p - 0.121 * Z, "Capstan")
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
            np.array([0.305, 0.076, 0.017])
            if metal
            else (
                np.array([0.169, 0.069, 0.035])
                if rough > 0.7
                else np.array([0.262, 0.121, 0.068])
            )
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


h.front = iron = patina("Pitted iron", (0.059, 0.051, 0.048), 0.448, 0.697, 0.73)
pewter = patina("Salt pitting", (0.142, 0.133, 0.119), 0.348, 0.707, 0.401)
brass = patina("Tarnished studs", (0.279, 0.156, 0.074), 0.353, 0.634, 0.349)
steel = patina("Edge scratches", (0.411, 0.366, 0.307), 0.274, 0.709)
hide = patina("Fouled cord", (0.077, 0.031, 0.018), 0.662, 0, 0.269)
pitch = patina("Undercoat", (0.012, 0.008, 0.006), 0.691)
bone = patina("Barnacle white", (0.511, 0.402, 0.292), 0.601, 0, 0.237)
silk = patina("Tar-green rags", (0.024, 0.061, 0.054), 0.832, 0, 0.379)
ash = patina("Dry sea wrack", (0.307, 0.262, 0.226), 0.721, 0, 0.182, 0.067)
dust = patina("Yellow quarantine thread", (0.488, 0.441, 0.391), 0.772, 0, 0.154, 0.163)
body = group("Chest")
waist = group("Root")
mask = group("Head")


def arc(points, r, w, m, n=12, k=6):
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


def stud(p, d, r, w, m=brass):
    post(p, p + d * r * 0.636, r, w, m, 6)
    bead(p + d * r * 0.69, r * 0.311, w, steel)


def flange(p, d, r, height, w, m=iron):
    a = d.orthogonal().normalized()
    b = d.cross(a)
    post(p, p + d * height, r, w, m, 30)
    for i in range(10):
        v = i * tau / 10
        stud(p + d * height + 0.835 * r * (a * cos(v) + b * sin(v)), d, r * 0.081, w)


skin = patina("Foundered hands", (0.094, 0.073, 0.071), 0.541, 0.059, 0.329)
red = patina("Old signal red", (0.184, 0.023, 0.012), 0.627, 0.043, 0.339)
net = patina("Wet warp", (0.083, 0.116, 0.109), 0.311, 0.492, 0.318)
deep = patina("Cork", (0.073, 0.059, 0.036), 0.641, 0.229, 0.489)


def chain(points, w, n=15, r=0.016):
    for i in range(n):
        a = path(points, i / n)
        b = path(points, (i + 1) / n)
        v = (b - a).normalized()
        side = v.orthogonal().normalized()
        if i % 2:
            side = v.cross(side)
        ring(
            (a + b) * 0.5,
            (b - a) * 0.814,
            side * r,
            r * 0.295,
            w((i + 0.5) / n) if callable(w) else w,
            iron if i % 4 else pewter,
            9,
            4,
        )


def hawser(points, r, w, n=50):
    arc(points, r * 0.811, w, deep, n, 8)
    for i in range(3):

        def twisted(t):
            d = (
                path(points, min(1, t + 0.001)) - path(points, max(0, t - 0.001))
            ).normalized()
            side = d.cross(Y).normalized()
            a = tau * (i / 3 + n * t / 11)
            return path(points, t) + r * 0.614 * (
                side * cos(a) + d.cross(side) * sin(a)
            )

        tube(twisted, 0.413 * r, w, hide if i % 2 else deep, n, 5)


# The deep green coat fits around a full bell-shaped chest; the lower
# panels hang independently either side of a bare, wrapped knee.
def coat(t, v):
    z, r, d = profile(
        [
            (1.222, 0.195, 0.139),
            (1.427, 0.255, 0.18),
            (1.734, 0.244, 0.173),
            (2.031, 0.31, 0.209),
            (2.158, 0.336, 0.188),
            (2.238, 0.269, 0.157),
            (2.319, 0.126, 0.119),
        ],
        t,
    )
    a = tau * v
    flap = (
        0.017 * sin(19 * a + 3 * t)
        + 0.009 * sin(30 * a - 4 * t)
        + 0.016 * sin(3 * a + 8 * t)
    )
    return V(((r + flap) * cos(a), 0.042 + (d + flap) * sin(a), z)), body, (v, t)


grid(30, 71, coat, silk)
oval(root, 0.246 * X, 0.189 * Y, 0.241 * Z, pitch, waist, 22, 13)
for i in range(24):
    pts = [
        coat(j / 14, i / 24)[0]
        + 0.012 * (X * cos(i * tau / 24) + Y * sin(i * tau / 24))
        for j in range(15)
    ]
    arc(pts, 0.009 if i % 3 else 0.016, body, net if i % 4 else deep, 21, 5)
for i in range(18):
    a = tau * i / 18
    length = rf(0.53, 0.826) if sin(a) > -0.6 else rf(0.184, 0.439)
    s = 1 if cos(a) > 0 else -1

    def patch(t, v):
        u = a + 0.598 * (v - 0.5) + 0.119 * t + 0.052 * sin(6 * t + i)
        z = 1.471 - t * length + t**4 * (0.064 * sin(v * 18 + i) + 0.051 * sin(v * 7))
        r = (
            0.262
            + 0.166 * t
            + 0.027 * sin(4 * pi * v + t * 2)
            + 0.009 * sin(v * 27 + i)
        )
        p = V(
            (cos(u) * r, 0.047 + sin(u) * (0.194 + 0.212 * t + 0.018 * sin(v * 13)), z)
        )
        return p, mix("Root", f"Rags.{s}", ease(1.76 * t)), (v, t)

    grid(13, 16, patch, silk if i % 3 else net)
    for v in [0.043, 0.821]:
        tube(lambda t: patch(t, v)[0], 0.006, lambda t: patch(t, v)[1], deep, 15, 4)
for i in range(4):
    p = V((0, 0.049, 1.328 + 0.026 * i))
    ring(p, 0.261 * X, 0.215 * Y, 0.019, waist, hide if i % 2 else deep, 37)


def limb(a, b, r, w, m, n=16):
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def at(t, v):
        u, k = profile(
            [
                (-0.07, 0.132),
                (-0.013, 0.842),
                (0.14, 1),
                (0.331, 1.107),
                (0.588, 0.989),
                (0.874, 0.733),
                (0.989, 0.717),
                (1.049, 0.271),
            ],
            t,
        )
        f = sin(39 * u + 3 * sin(11 * v)) * 0.047 + 0.061 * cos(7 * tau * v + u * 3)
        return (
            a.lerp(b, u) + r * (k + f) * (x * cos(tau * v) + y * sin(tau * v)),
            w,
            (u, v),
        )

    grid(n, 21, at, m)
    for j in range(4):
        u = 0.231 + j * 0.15
        tube(
            lambda v: at(u + 0.052 * sin(v * tau * 2 + j), v)[0],
            0.008,
            w,
            hide if j % 2 else iron,
            26,
            4,
        )


for s in sides:
    a, k, b = legs[s]
    thigh = group(f"Thigh.{s}")
    lower = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    limb(a, k, 0.127, thigh, iron)
    limb(k, b, 0.097, lower, skin)
    oval(k, 0.098 * X, 0.106 * Y, 0.125 * Z, pewter, lower, 17, 11)
    for i in range(7):
        p = k.lerp(b, 0.17 + i * 0.111)
        ring(
            p,
            (0.108 - 0.006 * i) * X,
            (0.111 - 0.007 * i) * Y,
            0.017,
            lower,
            deep if i % 2 else iron,
            16,
            5,
        )
    oval(b + 0.048 * F - 0.068 * Z, 0.086 * X, 0.157 * Y, 0.103 * Z, skin, foot, 19, 12)
    oval(b + 0.093 * F - 0.143 * Z, 0.106 * X, 0.186 * Y, 0.033 * Z, iron, foot, 20, 10)
    for i in range(5):
        p = b + (0.038 * (i - 2)) * X + 0.209 * F - 0.117 * Z
        oval(p, 0.024 * X, (0.074 + 0.011 * cos(i)) * Y, 0.036 * Z, skin, foot, 10, 7)
        oval(
            p + 0.048 * F + 0.019 * Z,
            0.017 * X,
            0.023 * Y,
            0.009 * Z,
            pewter,
            foot,
            8,
            5,
        )
    for i in range(6):
        p = b + F * (0.036 * i - 0.035) - 0.089 * Z
        ring(p, 0.093 * X, 0.074 * Z, 0.012, foot, deep if i % 2 else iron, 15, 4)
    a, k, b = arms[s]
    upper = group(f"Arm.{s}")
    lower = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    limb(a, k, 0.119, upper, silk)
    limb(k, b, 0.089, lower, skin)
    oval(k, 0.084 * X, 0.087 * Y, 0.093 * Z, iron, lower, 13, 8)
    oval(a, 0.17 * X, 0.163 * Y, 0.144 * Z, pewter, upper, 20, 11)
    for i in range(3):
        p = a.lerp(k, i * 0.164)
        ring(
            p,
            0.174 * X + 0.068 * s * Z,
            0.17 * Y,
            0.021,
            upper,
            iron if i % 2 else deep,
        )
        for j in range(6):
            v = j * tau / 6
            bead(
                p + 0.173 * X * cos(v) + 0.172 * Y * sin(v) + 0.068 * s * Z * cos(v),
                0.016,
                upper,
                brass,
            )
    for j in range(5):
        p = b.lerp(k, 0.04 * j)
        d = (b - k).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)
        ring(p, x * 0.078, y * 0.078, 0.013, lower, red if j in [1, 3] else deep, 16, 5)
    oval(b, 0.066 * X, 0.078 * Y, 0.093 * Z, skin, hand)
    if s < 0:
        for i in range(4):
            p = grip + axis * (i - 1.5) * 0.038
            arc(
                [
                    p - 0.053 * F - 0.023 * X,
                    p - 0.068 * X + 0.034 * F,
                    p + 0.056 * F + 0.024 * X,
                    p + 0.042 * X,
                ],
                lambda t: 0.024 - 0.009 * t,
                hand,
                skin,
                13,
                8,
            )
            oval(
                p + 0.057 * F + 0.024 * X,
                0.016 * X,
                0.009 * Y,
                0.011 * Z,
                pewter,
                hand,
                7,
                4,
            )
        arc(
            [
                b + 0.056 * Z,
                b + 0.066 * X + 0.078 * F + 0.061 * Z,
                grip + 0.043 * X + 0.034 * F,
            ],
            0.024,
            hand,
            skin,
        )
    else:
        for i in range(5):
            p = b - 0.048 * Z + 0.028 * (i - 2) * X
            arc(
                [
                    p,
                    p - 0.067 * Z + 0.029 * F,
                    p - 0.124 * Z + 0.046 * F,
                    p - 0.131 * Z - 0.022 * X,
                ],
                lambda t: 0.019 - 0.01 * t,
                hand,
                skin,
                13,
                6,
            )
# The watch bell sits upside down, covering the brow. Beneath the lip a
# drowned face splits into individual strands of rigging.
post(head - 0.224 * Z, head + 0.114 * Z, 0.103, mask, pitch)
oval(head + 0.032 * Z, 0.136 * X, 0.135 * Y, 0.166 * Z, skin, mask, 17, 12)
p = head + 0.056 * Z
post(p, p + 0.217 * Z, 0.174, mask, pewter, 32, 0.104)
for i in range(3):
    z = i * 0.104
    r = 0.174 - i * 0.034
    ring(p + z * Z, r * X, r * Y, 0.014, mask, iron, 31)
for i in range(11):
    d = X * cos(i * tau / 11) + Y * sin(i * tau / 11)
    q = p + 0.174 * d
    arc([q, q + 0.116 * Z - 0.037 * d, q + 0.221 * Z - 0.067 * d], 0.008, mask, iron)
    for j in [0, 2]:
        stud(q + j * 0.104 * Z - j * 0.033 * d, d, 0.015, mask)
    if d.y < 0.12:
        ring(q - 0.023 * Z, d.cross(Z) * 0.015, Z * 0.021, 0.005, mask, brass, 13, 5)
        chain(
            [q - 0.041 * Z, q - 0.091 * Z + 0.014 * d, q - 0.171 * Z + 0.024 * d],
            mask,
            6,
            0.009,
        )
ring(p + 0.284 * Z, 0.039 * X, 0.066 * Z, 0.013, mask, iron)
for i in range(11):
    d = V((sin((i - 5) * 0.337), -cos((i - 5) * 0.337), 0))
    q = p + 0.131 * d
    e = q + d * 0.077 - Z * rf(0.244, 0.376)
    points = [
        q,
        q + 0.04 * d - 0.108 * Z,
        q + 0.048 * d - 0.183 * Z + 0.026 * sin(i * 3) * X,
        e,
        e + 0.028 * F + 0.017 * Z,
    ]
    arc(points, lambda t: 0.024 - 0.011 * t, mask, deep if i % 2 else pitch, 21, 7)
    for j in range(4):
        a = path(points, 0.16 + j * 0.177)
        ring(a, X * 0.021, Y * 0.02, 0.005, mask, pewter if j % 2 else hide, 9, 4)
for s in sides:
    a = head + s * 0.147 * X + 0.067 * Y
    arc(
        [
            a,
            a + 0.03 * X * s - 0.168 * Z,
            a + 0.146 * X * s - 0.241 * Z + 0.034 * F,
            a + 0.168 * X * s - 0.463 * Z + 0.217 * F,
        ],
        lambda t: 0.041 - 0.037 * t,
        body,
        silk,
        24,
        7,
    )
    a = V((s * 0.269, -0.041, 2.203))
    chain([a, V((0.198 * s, -0.137, 2.046)), V((0, -0.182, 1.99))], body, 16, 0.018)
    chain([a, V((0.197 * s, 0.229, 2.053)), V((0, 0.263, 1.783))], body, 19, 0.019)
    for j in range(2):
        a = V((s * (0.147 + j * 0.082), -0.119, 1.37))
        chain(
            [a, a - 0.284 * Z + 0.094 * F, a - 0.204 * Z - 0.096 * X * s],
            waist,
            13,
            0.014,
        )
ring(V((0, -0.181, 1.969)), 0.043 * X, 0.051 * Z, 0.012, body, brass)
# Abdominal bearing and a tread worn dark at five stations. The hands
# can rotate independently when the capstan stops.
wheel = group("Capstan")
post(center + 0.59 * Y, center + 0.207 * F, 0.104, body, iron, 32)
flange(center + 0.578 * Y, Y, 0.154, 0.061, body)
flange(center, F, 0.118, 0.169, wheel, net)
post(center + 0.166 * F, center + 0.215 * F, 0.097, wheel, iron, 24, 0.076)
ring(center + 0.213 * F, 0.074 * X, 0.074 * Z, 0.011, wheel, brass)
post(center + 0.214 * F, center + 0.239 * F, 0.042, wheel, pitch, 12)
ring(center, 0.322 * X, 0.322 * Z, 0.036, wheel, iron, 60, 9)
for j in [1, -1]:
    ring(center + 0.03 * j * F, 0.32 * X, 0.32 * Z, 0.013, wheel, pewter, 56, 5)
for i in range(10):
    a = -0.31416 + tau * i / 10
    d = X * cos(a) + Z * sin(a)
    r = d.cross(F)
    p = center + 0.322 * d
    post(center + 0.098 * d, p + 0.108 * d, 0.022, wheel, iron, 12)
    for j in [0.124, 0.25, 0.364]:
        post(center + j * d, center + (j + 0.026) * d, 0.033, wheel, pewter, 10)
    stud(p + 0.038 * F, F, 0.016, wheel)
    if i % 2:
        continue
    b = center + 0.54 * d
    hand = group(f"Bar.{i//2}")
    limb(center + 0.354 * d, b, 0.046, wheel, skin, 11)
    for z in [0.381, 0.409, 0.433]:
        ring(center + z * d, r * 0.051, F * 0.051, 0.011, wheel, red, 13, 5)
    oval(b + 0.031 * d, 0.049 * r, 0.032 * Y, 0.073 * d, skin, hand, 11, 8)
    for j in range(5):
        q = b + 0.064 * d + 0.018 * (j - 2) * r
        end = q + d * (0.101 - 0.009 * abs(j - 2))
        arc(
            [
                q,
                q + 0.061 * d + 0.009 * (j - 2) * r + 0.017 * F,
                end + 0.051 * F,
                end + 0.06 * F - 0.017 * d,
            ],
            lambda t: 0.011 - 0.005 * t,
            hand,
            skin,
            9,
            6,
        )
# Patches of riveted links over the shoulder cap, ragged boot
# bindings, and salt damage on the helmet.
for s in sides:
    a, k, b = arms[s]
    w = group(f"Arm.{s}")
    for j in range(5):
        for i in range(8):
            vx = (i - 3.5) * 0.023 + 0.011 * (j % 2)
            q = (
                a.lerp(k, 0.271 + 0.061 * j)
                + vx * X
                + (0.134 - 0.027 * (vx / 0.094) ** 2) * F
            )
            ring(
                q, 0.014 * X, 0.019 * Z, 0.0045, w, iron if (j + i) % 3 else brass, 8, 4
            )
    for i in range(5):
        q = a.lerp(k, 0.178 + i * 0.104) + 0.108 * F - 0.095 * s * X
        arc(
            [q, q + 0.037 * F - 0.066 * Z, q + 0.046 * F - 0.153 * Z + 0.027 * s * X],
            lambda t: 0.009 - 0.008 * t,
            w,
            deep,
            7,
            5,
        )
    q = legs[s][1]
    w = group(f"Shin.{s}")
    for j in range(3):
        p = q + 0.103 * F - 0.137 * Z * j
        arc(
            [
                p + s * 0.056 * X,
                p + 0.046 * F - 0.066 * Z,
                p + 0.012 * F - 0.129 * Z - s * 0.081 * X,
            ],
            0.009,
            w,
            deep,
            11,
            5,
        )
    for j in range(4):
        p = head + s * 0.106 * X + 0.046 * Z + 0.112 * F
        arc(
            [
                p,
                p + 0.081 * X * s + 0.063 * F - 0.115 * Z,
                p + 0.083 * s * X + 0.096 * F - Z * (0.246 + 0.034 * j),
            ],
            lambda t: 0.009 - 0.008 * t,
            mask,
            silk if j % 2 else deep,
            11,
            5,
        )
for i in range(130):
    a = rf(0, tau)
    z = rf(0, 0.217)
    p = head + (0.056 + z) * Z + (0.176 - z * 0.322) * (X * cos(a) + Y * sin(a))
    bead(p, rf(0.002, 0.008), mask, rng.choice([deep, iron, iron, pewter, ash]))
# The remote anchor circle is trussed behind the shoulders. The
# arc stays in its own plane clear of both leg plants.
w = group("Rope")
c = V((0, 0.671, 1.146))
loop = [c + 0.939 * (X * cos(i * tau / 34) + Z * sin(i * tau / 34)) for i in range(35)]
hawser(loop, 0.038, w, 229)
chain([p + 0.042 * F for p in loop], w, 111, 0.026)
for i in range(9):
    u = tau * i / 9
    d = X * cos(u) + Z * sin(u)
    tangent = d.cross(Y)
    p = c + 0.939 * d
    ring(p + 0.039 * d, d * 0.106, Y * 0.063, 0.016, w, pewter, 17, 6)
    for j in range(3):
        ring(p + 0.019 * (j - 1) * tangent, d * 0.05, Y * 0.081, 0.013, w, deep, 11, 5)
for s in sides:
    p = c + s * 0.867 * X + 0.342 * Z
    q = V((s * 0.389, 0.147, 2.11))
    chain(
        [q, (q + p) * 0.5 - 0.063 * Z, p], lambda t: mix("Chest", "Rope", t), 23, 0.022
    )
    chain(
        [
            V((s * 0.175, 0.149, 1.267)),
            c + 0.314 * s * X - 0.266 * Z,
            c + 0.752 * s * X - 0.573 * Z,
        ],
        w,
        29,
        0.019,
    )


def fluke(p, d, w, width):
    right = d.cross(F).normalized()
    arc(
        [
            p - width * right - width * 0.88 * d,
            p - width * 0.73 * right - width * 0.294 * d,
            p,
            p + width * 0.73 * right - width * 0.294 * d,
            p + width * right - width * 0.88 * d,
        ],
        width * 0.119,
        w,
        pewter,
        28,
        8,
    )
    ring(
        p + 0.193 * width * d,
        width * 0.131 * right,
        width * 0.213 * d,
        width * 0.04,
        w,
        iron,
        14,
        5,
    )
    for s in sides:
        a = p + width * (right * s - d * 0.81)
        post(
            a + 0.251 * width * d,
            a - 0.344 * width * d - 0.16 * width * s * right,
            width * 0.207,
            w,
            iron,
            5,
            0.001,
        )
        arc(
            [
                a - 0.318 * d * width - 0.156 * width * s * right,
                a + 0.044 * width * d + 0.124 * width * s * right,
                p + 0.72 * width * s * right - 0.196 * width * d,
                p + 0.184 * width * right * s,
            ],
            width * 0.031,
            w,
            steel,
            12,
            4,
        )


staff = group("Fluke")
top = grip + 0.762 * axis
post(grip - 1.582 * axis, top, 0.026, staff, iron, 16)
for j in range(13):
    q = grip + axis * (0.691 - 0.177 * j)
    post(q, q + axis * 0.039, 0.036, staff, brass if j % 4 == 0 else deep, 12)
post(top - 0.287 * axis, top + 0.026 * axis, 0.031, staff, pewter, 14, 0.054)
fluke(top, axis, staff, 0.194)
chain([top, top - 0.243 * X - 0.082 * Z, top - 0.226 * X - 0.516 * Z], staff, 23, 0.014)
fluke(c - 0.928 * Z, -Z, w, 0.08)
h.finish("Quarantine Bosun • Human Capstan")
counts = dict(Idle=111, Move=58, Attack=96, Hit=28, Victory=107, Yield=83)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    gait = float(name == "Move")
    haul = cue(0, 21, 32, 55)
    lock = cue(16, 33, 44, 57)
    draw = cue(28, 46, 48, 59)
    cast = cue(47, 59, 61, 86)
    spill = cue(61, 73, 76, 95)
    hit = beat("Hit", 0, 0.193, 0.219, 0.721)
    splay = beat("Hit", 0.222, 0.531, 0.573, 0.963)
    salute = beat("Victory", 0.04, 0.346, 0.633, 0.934)
    reel = beat("Victory", 0.246, 0.487, 0.576, 0.902)
    fall = beat("Yield", 0.056, 0.791)
    kneel = beat("Yield", 0.217, 0.93)
    pulse = sin(p)
    shift = V(
        (
            0.029 * pulse
            + 0.103 * gait * sin(p)
            - 0.063 * haul
            + 0.116 * draw
            - 0.109 * cast
            + 0.082 * hit
            - 0.064 * fall,
            -0.014 * pulse
            - 0.096 * gait
            + 0.053 * haul
            - 0.037 * draw
            - 0.264 * cast
            - 0.101 * spill
            + 0.161 * hit
            + 0.057 * reel
            + 0.074 * kneel,
            -0.041
            + 0.02 * pulse
            - 0.076 * gait
            - 0.041 * gait * cos(2 * p)
            - 0.042 * haul
            - 0.097 * draw
            - 0.141 * cast
            - 0.088 * spill
            - 0.064 * hit
            - 0.201 * fall,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, b) in legs.items():
        u = p + pi * (s < 0)
        target = b + gait * (
            0.214 * cos(u) * F
            + 0.101 * s * X * sin(u)
            + 0.127 * Z * max(0, sin(u)) ** 2
        )
        top, bottom, delta = solve(a, k, b, a + shift, target, F + 0.449 * s * X)
        key(f"Thigh.{s}", top, delta)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Rags.{s}",
            Q(
                X,
                0.061 * sin(p + s)
                + 0.231 * gait * sin(u)
                + 0.19 * cast
                - 0.116 * hit
                + 0.209 * kneel,
            )
            @ Q(
                Y,
                s
                * (
                    -0.051
                    + 0.046 * pulse
                    - 0.166 * draw
                    - 0.118 * salute
                    - 0.218 * fall
                ),
            ),
        )
    turn = Q(
        Z,
        0.072 * pulse
        + 0.198 * gait * cos(p)
        + 0.189 * haul
        - 0.523 * draw
        + 0.517 * cast
        - 0.217 * spill
        - 0.312 * hit
        + 0.219 * salute,
    ) @ Q(
        X,
        0.034 * pulse
        + 0.101 * gait
        + 0.084 * haul
        - 0.11 * draw
        + 0.216 * cast
        + 0.127 * spill
        - 0.27 * hit
        + 0.087 * splay
        - 0.124 * reel
        + 0.246 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.139 * pulse
            - 0.283 * haul
            + 0.488 * draw
            - 0.427 * cast
            + 0.146 * hit
            - 0.369 * salute,
        )
        @ Q(
            X,
            0.048 * sin(2 * p)
            + 0.391 * haul
            - 0.114 * draw
            - 0.157 * cast
            - 0.217 * hit
            + 0.121 * splay
            - 0.361 * reel
            + 0.347 * kneel,
        ),
    )
    # Winding ratchet. The dead hands clench in order, leaving the last
    # one slack, then the whole wheel returns a fraction at a time.
    travel = (
        beat("Attack", 0, 32 / 96)
        + 0.5 * beat("Attack", 49 / 96, 59 / 96)
        - 0.5 * beat("Attack", 61 / 96, 91 / 96)
    )
    theta = (
        0.144 * pulse
        + 0.193 * gait * sin(2 * p)
        + p * (gait + float(name == "Victory"))
        + tau * travel
        - 0.358 * hit
        + 0.451 * splay
        + 0.881 * salute
        - 0.64 * kneel
    )
    key("Capstan", Q(Y, theta))
    for i in range(5):
        grasp = cue(3 + 4 * i, 13 + 4 * i, 52, 71 + 4 * i)
        key(
            f"Bar.{i}",
            Q(
                X,
                0.113 * sin(p + i)
                + 0.417 * hit
                + 0.713 * reel
                + (0.814 * grasp if i != 3 else -0.373 * lock)
                - 0.347 * fall,
            )
            @ Q(Z, -0.17 * pulse + 0.381 * cast + 0.311 * salute),
        )
    key(
        "Rope",
        Q(
            Y,
            -0.093 * pulse
            - 0.137 * gait * sin(p)
            - 0.361 * haul
            + 0.226 * draw
            + 0.517 * cast
            - 0.181 * hit
            - 0.471 * salute
            - 0.273 * kneel,
        )
        @ Q(
            X,
            -0.037 * sin(2 * p)
            + 0.077 * lock
            - 0.221 * cast
            + 0.137 * hit
            + 0.124 * reel
            - 0.328 * kneel,
        ),
        -shift
        + Y
        * (
            0.067 * pulse
            + 0.097 * gait
            + 0.151 * haul
            - 0.334 * cast
            + 0.215 * hit
            - 0.131 * salute
            + 0.138 * fall
        )
        + Z
        * (
            0.034
            + 0.029 * pulse
            + 0.117 * haul
            + 0.096 * draw
            + 0.161 * cast
            + 0.099 * hit
            + 0.266 * reel
        ),
    )
    for s, (a, k, b) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            delta = V(
                (
                    0.021 * pulse
                    - 0.016 * haul
                    - 0.134 * draw
                    + 0.521 * cast
                    - 0.057 * spill
                    + 0.119 * salute
                    + 0.197 * kneel,
                    0.074 * pulse
                    - 0.143 * gait * cos(p)
                    + 0.049 * draw
                    - 0.576 * cast
                    + 0.159 * hit
                    - 0.178 * reel,
                    0.035 * sin(2 * p)
                    + 0.066 * gait
                    + 0.117 * haul
                    + 0.384 * draw
                    - 0.023 * cast
                    + 0.431 * salute
                    + 0.123 * kneel,
                )
            )
            orient = (
                Q(Z, 0.161 * draw + 0.218 * cast)
                @ Q(
                    X,
                    0.149
                    + 0.053 * pulse
                    + 0.113 * gait
                    + 0.17 * haul
                    - 0.319 * draw
                    + 1.512 * cast
                    + 0.221 * spill
                    - 0.211 * hit
                    + 0.331 * reel
                    + 0.637 * fall,
                )
                @ Q(
                    Y,
                    -0.034 + 0.081 * draw + 0.227 * cast - 0.147 * hit - 0.121 * salute,
                )
            )
        else:
            delta = V(
                (
                    0.061 * pulse
                    - 0.29 * haul
                    + 0.114 * draw
                    + 0.139 * cast
                    + 0.221 * hit
                    - 0.149 * salute
                    - 0.203 * kneel,
                    0.036 * pulse
                    + 0.131 * gait * cos(p)
                    - 0.269 * haul
                    - 0.336 * draw
                    + 0.247 * cast
                    - 0.121 * hit
                    - 0.241 * salute
                    + 0.094 * kneel,
                    0.057 * sin(2 * p)
                    + 0.12 * gait
                    + 0.327 * haul
                    + 0.199 * draw
                    + 0.117 * cast
                    + 0.166 * hit
                    + 0.739 * salute
                    + 0.096 * fall,
                )
            )
            orient = Q(
                X,
                0.104 * pulse
                - 0.756 * haul
                - 0.271 * draw
                + 0.141 * cast
                - 0.391 * hit
                - 1.417 * salute
                + 0.331 * kneel,
            )
        target = b + delta
        v = target - start
        target -= v.normalized() * max(
            0, v.length - (a - k).length - (k - b).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, b, start, target, 0.46 * s * X - 0.311 * Z + 0.781 * Y
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", orient, target - b)
    key("Fluke")


bake(rig, tuple(counts.values()), pose)
