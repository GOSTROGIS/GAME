"""Tooth Rook • Borrow Bite. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Tooth Rook", bpy.data.armatures.new("Ossuary vermin")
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
rng = random.Random(4110)
rand = rng.uniform
root = V((0, 0.081, 0.743))
chest = V((0, 0.016, 1.072))
neck = V((0, -0.136, 1.426))
head = V((0, -0.207, 1.714))
jaw = head + 0.124 * F - 0.062 * Z
keel = V((0, -0.379, 1.042))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + 0.221 * F, "Neck")
joint("Jaw", jaw, jaw + 0.231 * F - 0.033 * Z, "Head")
joint("Bite", keel, keel - 0.173 * Z, "Chest")
tail = root + 0.207 * Y + 0.117 * Z
joint("Tail", tail, tail + 0.344 * Y - 0.317 * Z, "Root")
legs = {}
wings = {}
for s in sides:
    a = V((s * 0.147, 0.101, 0.784))
    h = V((s * 0.203, 0.223, 0.372))
    p = V((s * 0.273, -0.119 + s * 0.141, 0.103))
    legs[s] = a, h, p
    joint(f"Leg.{s}", a, h, "Root")
    joint(f"Shin.{s}", h, p, f"Leg.{s}")
    joint(f"Foot.{s}", p, p + 0.113 * F, f"Shin.{s}")
    a = V((s * 0.264, 0.071, 1.336))
    b = V((s * 0.474, 0.223, 1.066))
    wings[s] = a, b
    joint(f"Wing.{s}", a, b, "Chest")
    joint(f"Quill.{s}", b, b + 0.438 * Y - 0.497 * Z, f"Wing.{s}")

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


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stone(name, col, seed):
    m = finish(name, col)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.386
    bs.inputs["Metallic"].default_value = 0.159
    im = bpy.data.images.new(name, width=768, height=512)
    y, x = np.mgrid[:512, :768] / 512
    r = np.random.default_rng(seed)
    h = r.normal(size=x.shape)
    for i in [2, 4, 8, 16, 32]:
        h += 0.773 * np.repeat(
            np.repeat(r.normal(size=(512 // i, 768 // i)), i, axis=0), i, axis=1
        )
    f = (
        0.819
        + 0.059 * h
        + 0.083 * np.sin(13 * x + 71 * y + 11 * np.cos(29 * x - 4 * y))
    )
    rgba = np.ones((512, 768, 4), np.float32)
    rgba[:, :, :3] = np.clip(f[:, :, None] * col, 0.019, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = stone("Carrion enamel", (0.864, 0.759, 0.621), 7514)
bone = finish("Root dentin", (0.477, 0.349, 0.213), 0.094, 0.381)
iron = finish("Tarnished band", (0.097, 0.072, 0.039), 0.647, 0.523)
seam = finish("Suture", (0.089, 0.037, 0.009), 0.117, 0.446)
pulp = finish("Black pulp", (0.014, 0.009, 0.006), 0.171, 0.541)
stain = finish("Crown stain", (0.198, 0.121, 0.066), 0.137, 0.479)
glint = finish("Glint", (0.949, 0.812, 0.662), 0.371, 0.163)
H = group("Head")
W = group("Chest")
B = group("Root")
N = group("Neck")


def fang(p, d, r, w, tip=0.059, m=panel, detail=False):
    u = d.normalized().orthogonal().normalized()
    v = d.normalized().cross(u)
    v *= 0.836
    phase = rand(0, tau)

    def curve(t):
        return p + t * d + min(0.064, d.length * 0.11) * sin(pi * t) * v

    def surface(t, k):
        a = k * tau
        f = mesh.smooth([0.446, 0.941, 1, 0.911, 0.763, tip], t * 5)
        return curve(t) + r * f * (1 + 0.061 * sin(4 * a + phase)) * (
            u * sin(a) + v * cos(a)
        )

    grid(
        10, 9, lambda t, k: (surface(t, k), w, (0.219 * t + 0.17, 0.157 * k + 0.14)), m
    )
    for k in range(2 if detail else 1):
        q = (phase / tau + k * 0.5) % 1
        tube(
            lambda t: surface(t * 0.43 + 0.039, q + 0.012 * sin(4 * t)),
            lambda t: 0.00186 * (1.011 - t),
            w,
            stain,
            8,
            4,
        )
    ring(curve(0.066), r * 0.691 * u, r * 0.701 * v, 0.003, w, iron, 13, 4)
    if detail:
        for a in [0, 0.25, 0.5, 0.75]:
            bead(surface(0.173, a), r * 0.107, w, bone)
        tube(lambda k: surface(0.219 + 0.011 * cos(9 * k), k), 0.0016, w, stain, 16, 4)


def molar(c, x, y, z, w, m=panel):
    def form(t, k):
        a = k * tau
        r = mesh.smooth([0.09, 0.917, 1, 0.969, 0.836, 0.007], 5 * t)
        return (
            c
            + (2 * t - 1) * z
            + r * (x * cos(a) + y * sin(a)) * (1 - 0.093 * cos(a * 4))
        )

    grid(13, 16, lambda t, k: (form(t, k), w, (0.071 + t * 0.113, k * 0.174)), m)
    for j in range(4):
        tube(
            lambda t: form(1 - 0.323 * t, j * 0.25 + 0.016 * sin(11 * t + j)),
            lambda t: 0.0018 * (1.019 - t),
            w,
            seam,
            11,
            4,
        )
    tube(lambda k: form(0.219 + 0.027 * sin(k * 19), k), 0.002, w, stain, 19, 4)


# Deep teardrop sternum. Leave a socket for two parallel dental arches in the breast.
def breast(t, v):
    x, y, h, z = profile(
        [
            (0.109, 0.141, 0.174, 0.636),
            (0.221, 0.329, 0.107, 0.776),
            (0.272, 0.407, 0.041, 0.978),
            (0.291, 0.392, 0.003, 1.138),
            (0.246, 0.273, -0.026, 1.299),
            (0.157, 0.177, -0.091, 1.437),
            (0.117, 0.107, -0.116, 1.526),
        ],
        t,
    )
    return V((x * sin(tau * v), h - y * cos(tau * v), z))


def rib(t):
    return mix("Root", "Chest", ease((t - 0.081) / 0.327))


grid(25, 53, lambda t, v: (breast(t, v), rib(t), (t, v)), pulp)
for j in range(10):
    t = 0.074 + 0.093 * j
    n = round(13 + 11 * sin(t * pi))
    for i in range(n):
        v = (i + 0.43 * (j % 2)) / n
        p = breast(t, v)
        if p.y < -0.264 and abs(p.x) < 0.169 and 0.944 < p.z < 1.169:
            continue
        r = 0.039 + 0.009 * sin(t * pi)
        d = V((0.051 * sin(tau * v), -0.061 * cos(tau * v) + 0.021, -rand(0.11, 0.158)))
        fang(p, d, r, rib(t), 0.152)
for j in range(2):
    w = W if j == 0 else group("Bite")
    for k in range(-4, 5):
        c = keel + 0.038 * k * X + 0.063 * (k / 4) ** 2 * Y + (0.051 - 0.113 * j) * Z
        molar(c, 0.021 * X, 0.027 * Y, 0.051 * (1 - j * 2) * Z, w)
    arc(
        [
            keel + 0.164 * f * X + (0.093 * f * f + 0.027) * Y + (0.061 - 0.113 * j) * Z
            for f in [-1, -0.5, 0, 0.5, 1]
        ],
        0.041,
        w,
        pulp,
        21,
    )
oval((neck + head) * 0.5, 0.127 * X, 0.139 * Y, 0.216 * Z, pulp, N)
for j in range(2):
    for i in range(12):
        a = tau * (i + 0.5 * j) / 12
        u = 0.123 * (X * sin(a) + F * cos(a))
        fang(neck + 0.104 * (1 + j) * Z + u, 0.36 * u - 0.139 * Z, 0.034, N)

oval(head, 0.201 * X, 0.247 * Y, 0.171 * Z, pulp, H, 29, 16)
for j in range(4):
    t = 0.944 - 0.289 * j
    for i in range(15):
        a = tau * (i + 0.5 * j) / 15
        v = 0.164 * sin(a) * X + 0.21 * cos(a) * F
        fang(
            head + v * sin(t * 1.531) + (0.151 * cos(t * 1.531) - 0.017) * Z,
            v * 0.316 + 0.066 * Y - 0.076 * Z,
            0.041,
            H,
            0.089,
        )
for s in sides:
    c = head + 0.197 * s * X + 0.047 * F + 0.027 * Z
    ring(c, 0.089 * Y, 0.084 * Z, 0.015, H, iron)
    molar(c + 0.017 * s * X, 0.077 * Y, 0.073 * Z, 0.049 * s * X, H)
    for i in range(7):
        t = i * pi / 7
        fang(
            c + 0.088 * cos(t) * F + 0.083 * sin(t) * Z, 0.102 * Y + 0.011 * Z, 0.028, H
        )
    for j in range(3):
        p = head + s * (0.114 - 0.026 * j) * X + 0.104 * F + (0.056 - 0.046 * j) * Z
        for i in range(4):
            fang(
                p + 0.063 * i * F - 0.009 * i * Z - 0.017 * s * i * X,
                0.095 * F - 0.036 * Z,
                0.029,
                H,
                0.183,
            )
    a = jaw + 0.086 * F + 0.043 * s * X
    fang(a, 0.207 * F - 0.126 * Z, 0.033, group("Jaw"), 0.071, bone, True)
for i in range(-2, 3):
    c = head + 0.027 * i * X + 0.181 * F + 0.061 * Z
    d = 0.291 - 0.022 * abs(i)
    arc(
        [
            c,
            c + d * 0.49 * F - 0.053 * Z,
            c + d * 0.822 * F - 0.148 * Z,
            c + d * F - 0.27 * Z,
        ],
        lambda t: 0.031 * (1.011 - t * t),
        H,
        panel,
        23,
        8,
        lambda t, v: (t, v),
    )
    arc(
        [
            c + 0.031 * Z,
            c + d * 0.49 * F - 0.023 * Z,
            c + d * 0.832 * F - 0.124 * Z,
            c + d * F - 0.268 * Z,
        ],
        0.0022,
        H,
        stain,
        21,
        5,
    )
# Interlocking cusp rows over the crown, then two lateral sweeps over the cheeks.
for j in range(4):
    ang = 0.127 + 0.336 * j
    n = 4 + j * 5
    for i in range(n):
        f = (i + 0.367 * j) / n * tau
        unit = X * cos(f) + Y * sin(f)
        normal = sin(ang) * unit + Z * cos(ang)
        p = head + V(
            (0.194 * cos(f) * sin(ang), 0.236 * sin(f) * sin(ang), 0.168 * cos(ang))
        )
        if abs(p.x) > 0.154 and abs(p.y) < 0.103 and p.z < head.z + 0.096:
            continue
        v = unit.cross(Z)
        molar(p, 0.037 * v, 0.039 * normal.cross(v), 0.034 * normal, H)
for s in sides:
    for i in range(5):
        p = head + 0.181 * s * X - 0.061 * Z + 0.036 * (i - 2) * Y
        fang(p, 0.021 * s * X + 0.103 * Y - 0.014 * Z, 0.031, H, 0.097)
    for i in range(3):
        p = head + 0.129 * s * X + 0.173 * F - 0.044 * i * Z
        fang(p, 0.079 * s * X + 0.134 * Y - 0.034 * Z, 0.027, H, 0.13)

for s, (a, b) in wings.items():
    w = group(f"Wing.{s}")
    q = group(f"Quill.{s}")
    oval(a, 0.103 * X, 0.157 * Y, 0.091 * Z, pulp, w)
    arc([a, a.lerp(b, 0.47) + 0.051 * Z, b], 0.079, w, iron, 17, 9)
    for i in range(12):
        v = tau * i / 12
        molar(
            a + 0.116 * Y * sin(v) + 0.071 * Z * cos(v),
            0.035 * Y,
            0.035 * Z,
            0.082 * s * X,
            w,
        )
    # A second fan turns out of the shoulder plane, breaking the folded side silhouette.
    for row in range(2):
        for i in range(7):
            k = i / 6
            p = (
                a.lerp(b, 0.147 + 0.436 * row)
                + 0.147 * (k - 0.5) * Y
                + 0.047 * Z
                + 0.031 * row * s * X
            )
            d = V(
                (
                    s * (0.218 - 0.116 * k + 0.031 * row),
                    -0.119 + 0.519 * k,
                    -0.46 + 0.198 * k,
                )
            )
            fang(p, d, 0.049 - 0.013 * row, w, 0.051, panel, True)
    for i in range(11):
        k = i / 10
        p = b + 0.147 * (k - 0.5) * Y + s * (0.039 - 0.041 * k) * X
        d = V((s * (0.211 - 0.146 * k), 0.051 + 0.632 * k, -0.633 + 0.269 * k))
        fang(p, d, 0.042, q, 0.037, panel, True)
        fang(p + 0.026 * s * X + 0.013 * F, d * 0.521, 0.044, q, 0.082)
w = group("Tail")
for i in range(9):
    k = i - 4
    p = tail + 0.032 * k * X
    fang(
        p,
        V((k * 0.039, 0.547 - 0.028 * abs(k), -0.391 + 0.015 * abs(k))),
        0.052,
        w,
        0.052,
        panel,
        True,
    )
for s, (a, b) in wings.items():
    w = group(f"Wing.{s}")
    for i in range(8):
        c = a.lerp(b, 0.111 + 0.117 * i) + 0.041 * Z + 0.061 * s * X
        fang(c, 0.114 * s * X + 0.093 * Y - 0.084 * Z, 0.046, w, 0.091)
        fang(
            c + 0.043 * F - 0.014 * Z,
            0.089 * s * X - 0.029 * Y - 0.091 * Z,
            0.039,
            w,
            0.11,
        )

for s, (a, h, p) in legs.items():
    for b, c, n in [(a, h, "Leg"), (h, p, "Shin")]:
        w = group(f"{n}.{s}")
        d = (c - b).normalized()
        u = d.cross(X)
        arc([b, c], 0.046, w, iron, 12)
        for i in range(3):
            for j in range(6):
                q = X * sin(tau * j / 6) + u * cos(tau * j / 6)
                fang(
                    b.lerp(c, i / 3) + 0.031 * q,
                    (c - b) * 0.373 + 0.014 * q,
                    0.023,
                    w,
                    0.333,
                )
    w = group(f"Foot.{s}")
    oval(p, 0.068 * X, 0.071 * Y, 0.061 * Z, pulp, w)
    for i in range(3):
        q = p + 0.079 * (i - 1) * X + (0.116 - 0.041 * abs(i - 1)) * F
        arc([p, q], 0.031, w, bone)
        molar(q - 0.037 * Z, 0.044 * X, 0.063 * Y, -0.0656 * Z, w)
        fang(p + 0.021 * Z, q - p + 0.017 * Z, 0.031, w)

mesh.finish("The borrowed bite")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    offset = V(
        (
            0.018 * breath + 0.041 * step * cos(p) + 0.063 * hit - 0.037 * inhale,
            -0.031 * breath + 0.073 * inhale - 0.177 * vent + 0.098 * hit,
            -0.027
            + 0.022 * breath
            + 0.043 * step * sin(p * 2)
            - 0.039 * step
            - 0.081 * inhale
            - 0.134 * vent
            - 0.069 * back
            - 0.206 * kneel,
        )
    )
    key("Root", Q(), offset)
    key(
        "Chest",
        Q(
            X,
            0.037 * cos(p)
            + 0.078 * step
            - 0.184 * inhale
            + 0.681 * vent
            - 0.189 * hit
            - 0.106 * trace
            + 0.402 * bow,
        )
        @ Q(Z, 0.049 * breath - 0.214 * inhale + 0.119 * vent + 0.141 * hit),
    )
    key(
        "Neck",
        Q(
            X,
            0.058 * breath
            + 0.097 * step
            - 0.264 * inhale
            + 0.314 * vent
            - 0.182 * hit
            + 0.117 * trace
            + 0.183 * kneel,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.186 * sin(p)
            + 0.074 * step
            - 0.319 * inhale
            - 0.073 * vent
            + 0.211 * hit
            + 0.411 * trace,
        )
        @ Q(
            X,
            0.117 * cos(p)
            + 0.095 * step
            + 0.212 * inhale
            - 0.687 * vent
            - 0.146 * hit
            - 0.211 * listen
            + 0.097 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.057
            + 0.047 * breath
            + 0.111 * step
            + 0.227 * inhale
            + 0.316 * cue(23, 39, 39.2, 49)
            + 0.171 * hit
            + 0.283 * listen,
        ),
    )
    gape = cue(1, 21, 42, 49)
    key(
        "Bite",
        Q(
            X,
            0.021 * breath + 0.071 * step + 0.216 * gape + 0.094 * hit + 0.121 * trace,
        ),
        -(0.013 + 0.011 * breath + 0.084 * gape + 0.032 * listen) * Z,
    )
    key(
        "Tail",
        Q(
            X,
            0.061 * cos(p)
            + 0.111 * step
            + 0.139 * inhale
            + 0.218 * vent
            + 0.083 * trace
            + 0.171 * kneel,
        )
        @ Q(Z, 0.091 * breath - 0.116 * step - 0.093 * hit),
    )
    for s in sides:
        fan = cue(5 + 3 * s, 26 + s * 2, 38 + s * 3, 66)
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.114
                    + 0.079 * breath
                    + 0.177 * step * cos(p)
                    + 0.92 * fan
                    + 0.206 * vent
                    + 0.316 * hit
                    + 0.791 * trace
                    + 0.083 * bow
                ),
            )
            @ Q(X, 0.071 * breath - 0.131 * step + 0.117 * fan + 0.168 * trace),
        )
        key(
            f"Quill.{s}",
            Q(
                Y,
                -s
                * (
                    0.067 * cos(p + s)
                    + 0.119 * step
                    + 0.58 * fan
                    + 0.197 * hit
                    + 0.319 * trace
                ),
            )
            @ Q(X, 0.057 * breath - 0.236 * fan + 0.169 * vent + 0.217 * bow),
        )
        a, h, pad = legs[s]
        f = p + pi * (s < 0)
        to = pad + 0.206 * step * cos(f) * F + 0.147 * step * max(0, sin(f)) ** 2 * Z
        u, v, shift = solve(a, h, pad, a + offset, to, Y + s * 0.17 * X)
        key(f"Leg.{s}", u, shift)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())


bake(rig, tuple(counts.values()), pose)
