"""Graveheat Matron • Nursery heat. Blender 4.3 -- model.glb."""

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
    "Graveheat Matron", bpy.data.armatures.new("Graven March")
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
rng = random.Random(5210)
rand = rng.uniform
root = V((0, 0.47, 1.127))
chest = V((0, -0.136, 1.243))
neck = V((0, -0.539, 1.264))
head = V((0, -0.956, 1.103))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + 0.341 * F, "Neck")
joint("Jaw", head + 0.034 * F - 0.109 * Z, head + 0.416 * F - 0.271 * Z, "Head")
legs = {}
for s in sides:
    for e in sides:
        if e > 0:
            a = V((s * 0.262, -0.457, 1.129))
            k = V((s * 0.312, -0.189, 0.711))
            h = V((s * 0.363, -0.595 + s * 0.059, 0.241))
            p = h + 0.089 * F - 0.162 * Z
        else:
            a = V((s * 0.271, 0.483, 1.061))
            k = V((s * 0.341, 0.182, 0.729))
            h = V((s * 0.352, 0.729 + s * 0.079, 0.411))
            p = h + 0.111 * F - 0.332 * Z
        l = f"{e}.{s}"
        legs[e, s] = a, k, h, p
        joint(f"Upper.{l}", a, k, "Chest" if e > 0 else "Root")
        joint(f"Lower.{l}", k, h, f"Upper.{l}")
        joint(f"Hock.{l}", h, p, f"Lower.{l}")
        joint(f"Paw.{l}", p, p + 0.133 * F, f"Hock.{l}")
trail = [
    V(v)
    for v in [
        (0, 0.691, 1.083),
        (0.041, 0.898, 1.021),
        (0.066, 1.096, 0.911),
        (0.041, 1.287, 0.789),
        (0.024, 1.429, 0.691),
        (-0.091, 1.523, 0.643),
    ]
]


def tailname(j):
    return "Tail" if j == 0 else f"Tail.{j}"


for j in range(5):
    joint(tailname(j), trail[j], trail[j + 1], "Root" if not j else tailname(j - 1))
nursery = []
for i in range(5):
    p = V((0, -0.308 + 0.209 * i, 1.884 - 0.071 * i + 0.021 * sin(i * 2)))
    nursery.append(p)
    joint(f"Lid.{i}", p, p + 0.351 * X, "Chest")
    joint(f"Pup.{i}", p, p + 0.247 * X, "Chest")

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


def shale(name, base):
    m = finish(name, base)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.694
    im = bpy.data.images.new("Granite", width=768, height=512)
    y, x = np.mgrid[:512, :768] / 512
    seed = np.random.default_rng(7144)
    h = seed.normal(size=x.shape) * 0.081
    for i in [2, 4, 8, 16, 32, 64]:
        h += (
            seed.normal(size=(512 // i, 768 // i)).repeat(i, axis=0).repeat(i, axis=1)
            * 0.031
        )
    h += (
        0.294
        + 0.061 * np.sin(37 * y + 4 * np.sin(11 * x + 13 * y) + 7 * x)
        + 0.027 * np.cos(184 * y + 7 * x)
    )
    h -= 0.21 * (
        np.abs(np.sin(17 * x + 31 * y + 2 * np.sin(61 * x + 61 * y) + 0.3 * h)) < 0.053
    )
    rgba = np.ones((512, 768, 4), np.float32)
    rgba[:, :, :3] = np.clip(h[:, :, None] * base, 0.067, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


def slab(p, u, v, d, w, m, seed=None):
    a = rand(1, 19) if seed is None else seed

    def stone(t, b):
        h = b * tau + 0.036 * sin(t * 8 + a)
        k = sin(pi * t) ** 0.176 * (
            0.873 + 0.073 * cos(7 * h + a) + 0.062 * sin(4 * h - 5 * t)
        )
        return (
            p
            + k * (u * cos(h) + v * sin(h))
            + d * (-cos(pi * t) + 0.179 * sin(4 * h + a) * k + 0.021 * cos(21 * t)),
            w,
            (b, t),
        )

    start = len(mesh.faces)
    grid(7, 13, stone, m, u.cross(v).dot(d) < 0)
    mesh.flat.update(range(start, len(mesh.faces)))


def glow(name, col):
    m = finish(name, col, 0.151, 0.33, 1.763)
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    return m


C = group("Chest")
R = group("Root")
H = group("Head")
J = group("Jaw")
N = group("Neck")
panel = mesh.front = shale("Cairn mantle", (0.887, 0.821, 0.721))
dark = finish("Bedrock", (0.037, 0.032, 0.031), 0.164, 0.664)
ash = finish("Cinder", (0.117, 0.093, 0.074), 0.271, 0.645)
dusk = finish("Nursery", (0.059, 0.041, 0.024), 0.271, 0.647)
horn = finish("Claw", (0.154, 0.117, 0.061), 0.116, 0.577)
fur = finish("Umber fur", (0.061, 0.043, 0.026), 0.121, 0.717)
flame = glow("Ember eye", (0.974, 0.197, 0.024))
black = finish("Snout", (0.013, 0.011, 0.013), 0.116, 0.414)


# Dense interlocking shoulder plates wrap below both sides of a fur undercoat.
def back(t, v, r=0):
    y, z, x, h = profile(
        [
            (-0.941, 1.137, 0.158, 0.196),
            (-0.687, 1.238, 0.386, 0.413),
            (-0.367, 1.194, 0.48, 0.529),
            (0.091, 1.131, 0.453, 0.453),
            (0.457, 1.092, 0.439, 0.421),
            (0.717, 1.068, 0.32, 0.292),
            (0.844, 1.047, 0.047, 0.098),
        ],
        t,
    )
    a = tau * v
    return V(((x + r) * sin(a), y, z + (h + r) * cos(a)))


def weight(t):
    if t < 0.357:
        return mix("Neck", "Chest", ease((t - 0.037) / 0.247))
    return mix("Chest", "Root", ease((t - 0.41) / 0.292))


grid(61, 44, lambda t, v: (back(t, v), weight(t), (v, t)), fur)
for i in range(9):
    t = 0.109 + 0.103 * i
    for j in range(-9, 10):
        v = (j + 0.319 * (i % 2)) * 0.031
        p = back(t, v, 0.014)
        u = (back(t, v + 0.01) - back(t, v - 0.01)).normalized()
        d = (back(t, v, 0.11) - back(t, v)).normalized()
        h = d.cross(u)
        slab(
            p,
            u * rand(0.098, 0.167),
            h * rand(0.143, 0.211) + 0.043 * d,
            d * rand(0.041, 0.071),
            weight(t),
            panel if (i + j) % 4 else ash,
        )
    for j in range(21):
        v = rand(0.267, 0.735)
        p = back(t, v)
        q = p + 0.089 * Y - rand(0.081, 0.274) * Z
        arc(
            [p, q - 0.044 * Y + 0.063 * Z, q],
            lambda t: 0.033 * (1.022 - t),
            weight(t),
            dark if i % 3 else fur,
            8,
            5,
        )
for (e, s), (a, k, h, p) in legs.items():
    l = f"{e}.{s}"
    for n, q, b, r in [
        (f"Upper.{l}", a, k, 0.197),
        (f"Lower.{l}", k, h, 0.117),
        (f"Hock.{l}", h, p, 0.091),
    ]:
        w = group(n)
        d = (b - q).normalized()
        u = d.cross(X).normalized()
        v = d.cross(u)
        arc([q, b], lambda t: r * (1 - 0.324 * t), w, fur, 19, 13)
        oval(q, r * X, r * Y, r * Z, fur, w)
        for i in range(14):
            t = rand(0.0, 0.866)
            c = tau * i * 0.611
            normal = u * cos(c) + v * sin(c)
            part = q.lerp(b, t) + normal * r * (0.893 - 0.306 * t)
            slab(
                part,
                d * r * 0.851,
                normal.cross(d) * r * 0.578,
                normal * r * 0.316,
                w,
                panel,
            )
    w = group(f"Paw.{l}")
    oval(p, 0.139 * X, 0.183 * Y, 0.079 * Z, dark, w, 23, 16)
    for i in range(4):
        q = p + (i - 1.5) * 0.067 * X + (0.184 - 0.031 * abs(i - 1.5)) * F - 0.011 * Z
        oval(q, 0.043 * X, 0.093 * Y, 0.063 * Z, ash, w, 15, 11)
        arc(
            [q + 0.034 * Z, q + 0.067 * F, q + 0.114 * F - 0.064 * Z],
            lambda t: 0.029 * (1.013 - t),
            w,
            horn,
            11,
            8,
        )
for j in range(5):
    p = trail[j]
    q = trail[j + 1]
    r = 0.129 - 0.019 * j
    w = group(tailname(j))
    arc([p, q], lambda t: r * (1 - 0.193 * t), w, dark)
    for i in range(9):
        n = X * sin(i * 2.416) + Z * cos(i * 2.416)
        h = p + r * 0.861 * n
        arc(
            [h, h.lerp(q, 0.5) + 0.5 * r * n, q + 0.096 * Y],
            lambda t: r * 0.431 * (1.032 - t),
            w,
            fur if i % 3 else panel,
            11,
            7,
        )

oval(head, 0.291 * X, 0.381 * Y, 0.249 * Z, fur, H, 29, 17)
oval(head + 0.286 * F - 0.081 * Z, 0.194 * X, 0.263 * Y, 0.131 * Z, ash, H, 23, 17)
oval(head + 0.286 * F - 0.216 * Z, 0.137 * X, 0.196 * Y, 0.081 * Z, dark, J, 19, 11)
oval(head + 0.517 * F - 0.109 * Z, 0.133 * X, 0.077 * Y, 0.097 * Z, black, H, 23, 14)
for s in sides:
    eye = head + s * 0.183 * X + 0.288 * F + 0.013 * Z
    oval(eye, 0.094 * X, 0.071 * F, 0.06 * Z, black, H, 21, 11)
    oval(
        eye + 0.051 * F + 0.057 * s * X,
        0.028 * X,
        0.021 * F,
        0.017 * Z,
        flame,
        H,
        18,
        9,
    )
    oval(eye + 0.074 * F + 0.066 * s * X, 0.005 * X, 0.005 * Y, 0.012 * Z, black, H)
    oval(
        head + 0.589 * F + 0.067 * s * X - 0.097 * Z,
        0.027 * X,
        0.011 * F,
        0.023 * Z,
        dark,
        H,
    )
    for j in range(4):
        p = head + 0.152 * s * X + (0.111 + 0.071 * j) * F - 0.167 * Z
        arc([p, p - 0.083 * Z], lambda t: 0.031 * (1.018 - t), H, horn)
    for j in range(7):
        p = (
            head
            + s * (0.241 - 0.011 * j) * X
            + (-0.269 + 0.109 * j) * Y
            + (0.097 + 0.044 * j) * Z
        )
        slab(p, 0.101 * X, 0.193 * Y + 0.064 * Z, 0.043 * Z, H if j < 3 else N, panel)
    for j in range(4):
        p = head + s * 0.251 * X + (0.043 - 0.087 * j) * F - 0.073 * Z
        slab(p, 0.069 * X, 0.114 * Y, 0.089 * Z, H, panel)
for i in range(11):
    t = i / 11
    p = head + (0.484 - 0.801 * t) * F + (0.031 + 0.412 * t) * Z
    slab(
        p,
        (0.127 + 0.111 * t) * X,
        0.167 * Y + 0.054 * Z,
        0.037 * Z,
        H if i < 7 else N,
        panel,
    )

for i, p in enumerate(nursery):
    w = group(f"Lid.{i}")
    e = group(f"Pup.{i}")
    b = 0.481 - 0.027 * i
    slab(p, b * X, 0.197 * Y, 0.082 * Z, w, panel)
    for s in sides:
        q = p + s * 0.327 * X - 0.062 * Z
        oval(q, 0.126 * X, 0.101 * Y, 0.076 * Z, dusk, C)
        for j in [-1, 1]:
            oval(
                q + 0.117 * s * X + 0.043 * j * Y,
                0.026 * X,
                0.022 * Y,
                0.011 * Z,
                flame,
                e,
            )
        a = q + s * 0.061 * X - 0.076 * Z
        slab(a, 0.146 * X, 0.181 * Y, 0.091 * Z, C, panel)
for i in range(5):
    p = nursery[1] + (0.091 + 0.081 * i) * Z + 0.049 * i * Y + 0.047 * sin(i * 2.2) * X
    slab(p, (0.296 - 0.044 * i) * X, (0.344 - 0.053 * i) * Y, 0.064 * Z, C, panel)


mesh.finish("Wake the litter")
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
            0.017 * breath
            + 0.022 * step * cos(p)
            + 0.041 * inhale
            - 0.039 * vent
            + 0.083 * hit,
            -0.009 * breath
            + 0.079 * inhale
            - 0.364 * vent
            + 0.028 * recover
            + 0.099 * hit,
            -0.012
            + 0.011 * breath
            - 0.031 * step * cos(2 * p)
            - 0.113 * inhale
            - 0.083 * vent
            - 0.123 * back
            - 0.299 * kneel,
        )
    )
    key("Root", Q(), offset)
    turn = Q(
        Z,
        0.051 * breath
        + 0.066 * step * cos(p)
        + 0.171 * inhale
        - 0.091 * vent
        - 0.129 * hit
        - 0.186 * trace,
    ) @ Q(
        X,
        0.021 * cos(p)
        + 0.036 * step * sin(2 * p)
        - 0.097 * inhale
        + 0.073 * vent
        - 0.137 * hit
        - 0.147 * trace
        + 0.029 * bow,
    )
    key("Chest", turn)
    bend = Q(
        Z, 0.073 * breath - 0.229 * inhale + 0.187 * vent - 0.307 * hit + 0.281 * trace
    ) @ Q(
        X,
        0.031 * cos(p)
        - 0.037 * step
        + 0.337 * inhale
        + 0.104 * vent
        - 0.281 * hit
        - 0.353 * trace
        + 0.101 * bow,
    )
    tilt = Q(
        Z,
        0.168 * breath
        + 0.036 * step
        - 0.379 * inhale
        + 0.131 * vent
        - 0.233 * hit
        - 0.316 * trace,
    ) @ Q(
        X,
        -0.063
        + 0.036 * cos(p)
        - 0.226 * inhale
        - 0.401 * vent
        + 0.192 * hit
        - 0.292 * trace
        + 0.041 * bow,
    )
    key("Neck", bend)
    key("Head", tilt)
    key(
        "Jaw",
        Q(
            X,
            0.031
            + 0.032 * breath
            + 0.354 * vent
            + 0.168 * hit
            + 0.272 * trace
            + 0.061 * step,
        ),
    )
    for i in range(5):
        wake = cue(1 + 6 * i, 18 + 6 * i, 54 + 2 * i, 77 + 3 * i)
        key(
            f"Lid.{i}",
            Q(
                X,
                0.026 * sin(p + i)
                + 0.037 * step
                + 0.216 * wake
                - 0.11 * hit
                + 0.174 * listen
                + 0.041 * bow,
            ),
            Z * (0.011 * cos(2 * p - i) + 0.119 * wake + 0.028 * hit + 0.047 * trace),
        )
        key(
            f"Pup.{i}",
            Q(X, 0.026 * cos(p - i) + 0.041 * step - 0.074 * hit + 0.051 * listen),
            Z * (0.006 * sin(p + i) + 0.031 * wake),
        )
    for (e, s), (a, k, h, foot) in legs.items():
        phase = p + pi * (s * e < 0)
        lift = step * max(0, sin(phase)) ** 2
        to = foot + 0.203 * step * cos(phase) * F + 0.12 * lift * Z
        hock = Q(
            X,
            e
            * (
                0.316 * lift
                + 0.182 * kneel
                + 0.123 * inhale
                - 0.134 * vent
                + 0.041 * back
            ),
        )
        target = to - hock @ (foot - h)
        origin = chest + turn @ (a - chest) if e > 0 else a
        upper, lower, slide = solve(
            a, k, h, origin + offset, target, e * Y + 0.154 * s * X
        )
        base = turn if e > 0 else Q()
        key(f"Upper.{e}.{s}", base.inverted() @ upper, base.inverted() @ slide)
        key(f"Lower.{e}.{s}", upper.inverted() @ lower)
        key(f"Hock.{e}.{s}", lower.inverted() @ hock)
        key(f"Paw.{e}.{s}", hock.inverted())
    for j in range(5):
        key(
            tailname(j),
            Q(
                Z,
                0.181 * sin(p - 0.472 * j)
                + 0.141 * step * cos(p - j * 0.34)
                + 0.176 * inhale
                - 0.312 * vent
                + 0.117 * hit
                + 0.208 * trace * sin(3 * p - 0.43 * j),
            )
            @ Q(
                X,
                0.045 * sin(p - j * 0.423)
                + 0.027 * step
                + 0.084 * vent
                - 0.137 * kneel * (j == 0)
                + 0.144 * trace,
            ),
        )


bake(rig, tuple(counts.values()), pose)
