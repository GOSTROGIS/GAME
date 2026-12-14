"""Urn Whisper • Missing Note. Blender 4.3 -- model.glb."""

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
    "Urn Whisper", bpy.data.armatures.new("Echo Choir")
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
rng = random.Random(7154)
rand = rng.uniform
root = V((0, 0, 1.314))
head = V((0, 0, 1.592))
lip = V((0, -0.073, 0.639))
bones["Root"].head = root
bones["Root"].tail = head
joint("Head", head, head + 0.471 * Z, "Root")
joint("Lid", head + 0.409 * Z, head + 0.659 * Z, "Head")
joint("Lips", lip, lip + 0.124 * Z, "Root")
joint("Jaw", lip, lip - 0.132 * Z, "Lips")
moons = [
    V(v)
    for v in [
        (-0.472, 0.053, 2.338),
        (-0.741, -0.284, 1.588),
        (-0.534, 0.236, 0.594),
        (0.532, -0.213, 0.491),
    ]
]
for i, p in enumerate(moons):
    joint(f"Orbit.{i}", p, p + 0.157 * Z, "Root")
    q = V((0, -0.789 - 0.667 * i, 1.092))
    joint(f"Note.{i}", q, q + 0.193 * F, "Root")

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
    bs.inputs["Roughness"].default_value = 0.517
    bs.inputs["Metallic"].default_value = 0.473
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
        + 0.113 * h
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


panel = mesh.front = stone("Funeral glaze", (0.343, 0.301, 0.279), 7514)
gold = finish("Abbey brass", (0.381, 0.219, 0.116), 0.812, 0.297)
thread = finish("Gilt seam", (0.171, 0.085, 0.042), 0.781, 0.461)
plum = finish("Violet coal", (0.062, 0.035, 0.083), 0.617, 0.367)
rim = finish("Aubergine", (0.024, 0.012, 0.026), 0.461, 0.47)
web = finish("Echo web", (0.119, 0.068, 0.146), 0.577, 0.496)
coal = finish("Black reliquary", (0.008, 0.005, 0.011), 0.25, 0.614)
cut = finish("Broken edge", (0.164, 0.106, 0.069), 0.43, 0.516)
copper = finish("Lip patina", (0.176, 0.074, 0.033), 0.678, 0.327)
glow = finish("Overtone", (0.433, 0.119, 0.643), glow=0.643)
glow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.187,
    0.037,
    0.356,
    1,
)
H = group("Head")
L = group("Lid")


# Voronoi slabs plotted on the vessel wall, bevelled separately around a broken socket.
def radius(t):
    return mesh.smooth(
        [
            0.246,
            0.233,
            0.287,
            0.337,
            0.376,
            0.399,
            0.406,
            0.383,
            0.341,
            0.262,
            0.247,
            0.269,
        ],
        t * 11,
    )


def wall(t, a, d=0):
    r = radius(t) + d
    return V((r * sin(a), -r * cos(a), 0.997 + 1.039 * t))


sites = [(rand(-1.037, 1.037), rand(0.026, 0.978)) for j in range(181)]


def clips(polygon, p, q):
    def side(a):
        return (a[0] - (p[0] + q[0]) / 2) * (q[0] - p[0]) + (
            a[1] - (p[1] + q[1]) / 2
        ) * (q[1] - p[1])

    out = []
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        u, v = side(a), side(b)
        if u <= 0:
            out.append(a)
        if u * v < 0:
            out.append(tuple(x + (y - x) * u / (u - v) for x, y in zip(a, b)))
    return out


for p in sites:
    poly = [(-1.037, 0), (1.037, 0), (1.037, 1), (-1.037, 1)]
    for q in sites:
        if q != p:
            poly = clips(poly, p, q)
    if (p[0] / 0.124) ** 2 + ((p[1] - 0.493) / 0.279) ** 2 < 1:
        continue
    height = rand(0.0001, 0.004)
    for a, b in zip(poly, poly[1:] + poly[:1]):

        def patch(u, v):
            x, z = [o + u * (m - o + (n - m) * v) for m, n, o in zip(a, b, p)]
            return x, z

        def site(t, v, d):
            x, z = patch(t, v)
            return wall(z, x * pi / 1.037, d), H, (0.5 + x / 2.074, z)

        grid(4, 5, lambda t, v: site(0.958 * t, v, height + 0.002 * (1 - t)), panel)
        grid(2, 5, lambda t, v: site(0.958 + t * 0.026, v, height - 0.006 * t), cut)
        grid(
            1,
            5,
            lambda t, v: site(0.984, v, height - 0.006 - 0.033 * t),
            thread if rand(0, 1) > 0.6 else cut,
        )
        if rand(0, 1) > 0.53:
            tube(
                lambda v: site(0.976, v, height - 0.002)[0],
                rand(0.00063, 0.0028),
                H,
                gold,
                6,
                4,
            )
grid(27, 63, lambda t, v: (wall(t, tau * v, -0.041), H, (t, v)), rim)
# A narrow echo aperture recessed inside the larger missing pieces.
for j in range(4):
    r = 0.103 - 0.019 * j

    def fissure(v):
        a = tau * v
        t = 0.492 + (1.311 * r + 0.034) * cos(a)
        return wall(
            t, r * 2.471 * sin(a) * (1 + 0.143 * sin(a * 7)), -0.037 + 0.0006 * j
        )

    tube(fissure, 0.004, H, plum if j < 3 else web, 51)
oval(V((0, -0.367, 1.537)), 0.057 * X, 0.011 * Y, 0.126 * Z, coal, H, 29, 17)
for j in range(11):
    p = V((0.034 * sin(j * 1.97), -0.382, 1.495 + 0.013 * j))
    bead(p, 0.004, H, glow)
for z, r, w in [
    (0.996, 0.243, H),
    (1.034, 0.251, H),
    (1.929, 0.254, H),
    (2.035, 0.263, L),
]:
    ring(z * Z, r * X, r * Y, 0.018, w, copper, 59, 11)
    for s in sides:
        ring((z + 0.013 * s) * Z, (r + 0.011) * X, (r + 0.011) * Y, 0.004, w, gold, 58)
    for k in range(58):
        a = k * tau / 58
        p = z * Z + (r + 0.017) * (X * sin(a) + F * cos(a))
        d = 0.008 * (X * cos(a) + Y * sin(a)) + 0.011 * Z
        arc([p - d, p, p + d], 0.002, w, thread, 4, 5)
oval(0.993 * Z, 0.238 * X, 0.238 * Y, 0.023 * Z, panel, H, 43, 11)


def cap(t, v):
    a = tau * v
    return V(
        (
            0.249 * cos(a) * cos(t * pi / 2),
            0.249 * sin(a) * cos(t * pi / 2),
            2.034 + 0.167 * sin(t * pi / 2),
        )
    )


grid(29, 61, lambda t, v: (cap(t, v), L, (t, v)), panel)
for j in range(21):
    v = j / 21
    tube(
        lambda t: cap(t * 0.841, v + 0.019 * cos(9 * t + j) + 0.009 * sin(23 * t)),
        0.002,
        L,
        thread,
        27,
        5,
    )
    arc([cap(0.186, v), cap(0.249, v + 0.024), cap(0.331, v + 0.043)], 0.002, L, thread)
ring(2.196 * Z, 0.071 * X, 0.071 * Y, 0.009, L, gold, 41)
oval(2.227 * Z, 0.077 * X, 0.077 * Y, 0.047 * Z, panel, L, 39, 18)
ring(2.232 * Z, 0.077 * X, 0.077 * Y, 0.004, L, copper, 41)

# Bronze lips continue the voice after the clay shell has stopped ringing.
for s in sides:
    w = group("Lips" if s > 0 else "Jaw")

    def mouth(t):
        k = 2 * t - 1
        z = 0.137 * s * (1 - k * k) ** 1.27 - 0.026 * exp(-k * k * 44) * (s > 0)
        return lip + V((k * 0.198, 0.073 * k * k, z))

    def edge(t, v):
        a = v * tau
        r = 0.043 * (0.31 + 0.69 * sin(pi * t))
        return mouth(t) + r * (Z * sin(a) + 0.893 * F * cos(a))

    grid(45, 19, lambda t, v: (edge(t, v), w, (t, v)), copper)
    for v in [0.111, 0.241, 0.453, 0.718, 0.866]:
        tube(
            lambda t: edge(t, v),
            0.0031,
            w,
            gold if v in [0.111, 0.866] else thread,
            39,
            5,
        )
    for i in range(14):
        t = (i + 0.163) / 14
        tube(lambda v: edge(t + 0.008 * sin(v * 11 + i), v), 0.0016, w, thread, 24, 4)
    tube(
        lambda t: mouth(t) - s * 0.034 * sin(pi * t) * Z,
        lambda t: 0.017 * (0.2 + sin(pi * t)),
        w,
        plum,
        39,
        8,
    )
oval(lip + 0.041 * Y, 0.137 * X, 0.014 * Y, 0.099 * Z, coal, group("Lips"), 33, 19)

for i, c in enumerate(moons):
    w = group(f"Orbit.{i}")
    k = [0.099, 0.266, 0.821, 1.307][i]
    a = Q(Y, -k) @ X
    b = Q(Y, -k) @ Z

    def moon(t, v):
        f = 2.33 * (t - 0.5)
        d = 0.301 * (1 - cos(f)) - 0.081
        return (
            c
            + a * (d + 0.083 * v * (sin(t * pi) ** 0.771))
            + 0.318 * b * sin(f)
            + 0.043 * Y * sin(7 * t + i)
        )

    for v in [0, 0.14, 0.374, 0.703]:
        tube(
            lambda t: moon(t, v),
            lambda t: 0.0009 + 0.009 * (1 - v) * sin(t * pi),
            w,
            panel if v < 0.3 else plum,
            49,
            6,
        )
    for j in range(11):
        t = (j + 0.023) / 11
        h = t + 0.083
        p = moon(t, 0.291)
        q = moon(h, 0.291)
        d = moon((t + h) / 2, 1) + a * 0.031
        grid(5, 4, lambda u, v: (p.lerp(q, v).lerp(d, u), w, (u, v)), plum)
        arc([p, d, q], 0.0023, w, web, 11)
        bead(d, 0.006, w, web)
        arc(
            [d, d + 0.026 * a + 0.014 * b, d + 0.061 * a + 0.009 * Y],
            lambda u: 0.0024 * (1.01 - u),
            w,
            web,
            9,
            5,
        )
        if j % 2:
            arc([moon(t, 0), d], 0.0018, w, gold, 7)
    q = moon(0.538, 0.174)
    oval(q, 0.029 * a, 0.046 * Y, 0.061 * b, panel, w, 12, 8)
    ring(q, 0.031 * a, 0.044 * Y, 0.003, w, gold, 17)
    for v in sides:
        bead(q + 0.042 * v * Y, 0.008, w, gold)


for j in range(4):
    w = group(f"Note.{j}")
    p = V((0, -0.789 - 0.667 * j, 1.092))
    u = X * (0.267 + 0.026 * j)
    v = Z * (0.229 + 0.023 * j)
    ring(p, u, v, 0.008, w, glow, 31)
    ring(p + 0.049 * Y, 0.791 * u, 0.791 * v, 0.004, w, gold, 31)
    for i in range(8):
        a = tau * i / 8

        def d(f):
            return u * cos(a + f) + v * sin(a + f)

        arc(
            [p + d(0), p + 0.096 * F + 0.714 * d(0.13), p + 0.046 * F + d(0.53)],
            0.004,
            w,
            web,
            12,
            5,
        )
        bead(p + d(0), 0.013, w, gold)
mesh.finish("Missing Note")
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
            0.061 * breath
            + 0.079 * step * cos(p)
            - 0.163 * inhale
            + 0.111 * vent
            + 0.096 * hit,
            -0.049 * breath + 0.14 * inhale - 0.311 * vent + 0.194 * hit,
            0.058 * breath
            + 0.161 * step
            + 0.106 * step * cos(2 * p)
            + 0.149 * inhale
            + 0.04 * vent
            + 0.067 * back
            + 0.19 * trace
            + 0.027 * kneel,
        )
    )
    key("Root", Q(), offset)
    key(
        "Head",
        Q(
            Z,
            0.112 * breath
            - 0.231 * inhale
            + 0.129 * vent
            - 0.141 * hit
            + 0.153 * trace
            + 0.197 * kneel,
        )
        @ Q(
            X,
            0.056 * cos(p)
            + 0.112 * step
            - 0.171 * inhale
            + 0.166 * vent
            - 0.212 * hit
            + 0.151 * back
            + 0.474 * kneel,
        ),
    )
    tolls = [13, 22, 31, 49]
    song = sum(cue(f - 6, f, f + 0.01, f + 8) for f in tolls)
    key(
        "Lid",
        Q(
            Z,
            0.324 * breath
            + 0.268 * step
            + 0.794 * inhale
            - 0.622 * vent
            + 0.358 * hit
            + 0.277 * trace,
        ),
        (0.007 + 0.006 * breath + 0.114 * song + 0.061 * hit + 0.053 * listen) * Z,
    )
    key(
        "Lips",
        Q(
            Z,
            0.216 * breath
            - 0.173 * step
            + 0.135 * inhale
            + 0.254 * hit
            - 0.211 * trace,
        )
        @ Q(
            X,
            -0.078 * cos(p)
            + 0.093 * step
            + 0.172 * song
            - 0.154 * back
            + 0.133 * kneel,
        ),
        V(
            (
                0.067 * breath,
                -0.072 - 0.036 * cos(p) - 0.307 * vent + 0.086 * trace,
                -0.027 * breath
                - 0.069 * inhale
                + 0.063 * vent
                - 0.081 * hit
                + 0.066 * trace
                + 0.013 * kneel,
            )
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.054 * breath + 0.123 * step + 0.411 * song - 0.284 * hit + 0.281 * trace,
        ),
        (
            0.029
            - 0.028 * breath
            - 0.076 * song
            + 0.014 * step
            - 0.026 * listen
            + 0.111 * kneel
        )
        * Z,
    )
    for i, f in enumerate(tolls):
        b = moons[i]
        n = f"Note.{i}"
        size = cue(f - 6, f, f + 0.01, 69 + i * 3)
        angle = (
            0.391 * sin(p + i * 0.776)
            + 0.426 * step * cos(p + i)
            - 0.359 * inhale
            + 0.49 * vent
            + 0.113 * hit
            - 0.611 * trace
            + 0.217 * bow
        )
        v = b - head
        pos = (
            Q(Z, angle) @ v
            - v
            + V(
                (
                    0.014 * breath,
                    0.074 * sin(p + i * 0.13) + 0.167 * inhale - 0.071 * vent,
                    0.054 * sin(p + i) + 0.092 * inhale - 0.038 * vent + 0.097 * trace,
                )
            )
        )
        key(
            f"Orbit.{i}",
            Q(Z, angle + 0.183 * i)
            @ Q(
                Y,
                0.237 * breath
                + 0.181 * cos(i + p)
                + 0.209 * song
                - 0.38 * hit
                + 0.326 * trace,
            ),
            pos,
        )
        dest = V((0, -0.789 - 0.667 * i, 1.092))
        key(n, Q(), (dest - b) * (size - 1) - offset)
        a = rig.pose.bones[n]
        a.scale = V((1, 1, 1)) * (0.0001 + size)
        a.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
