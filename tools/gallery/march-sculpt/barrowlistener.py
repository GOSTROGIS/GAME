"""Barrow Listener • Buried reply. Blender 4.3 -- model.glb."""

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
    "Barrow Listener", bpy.data.armatures.new("Graven March")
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
rng = random.Random(5410)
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
axis = (F + 0.223 * X + 0.419 * Z).normalized()
center = head + 0.081 * F - 0.069 * Z
joint("Pinna", center, center + 0.591 * axis, "Head")
for j in range(4):
    p = V((0, -1.783, 0.026))
    joint(f"Echo.{j}", p, p + 0.214 * Z, "Root")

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
    mesh.flat.update(range(start + 13 * 2, start + 13 * 5))


def glow(name, col):
    m = finish(name, col, 0.151, 0.33, 1.763)
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    return m


C = group("Chest")
R = group("Root")
H = group("Head")
J = group("Jaw")
N = group("Neck")
panel = mesh.front = shale("Barrow skin", (0.919, 0.879, 0.834))
dark = finish("Dark stone", (0.039, 0.034, 0.029), 0.189, 0.677)
ash = finish("Listening plate", (0.129, 0.126, 0.119), 0.276, 0.631)
rim = finish("Rings", (0.281, 0.233, 0.186), 0.283, 0.634)
black = finish("Nose", (0.036, 0.034, 0.029), 0.267, 0.433)
fur = finish("Bark fur", (0.063, 0.056, 0.049), 0.137, 0.627)
horn = finish("Claw", (0.136, 0.103, 0.073), 0.157, 0.644)
dust = finish("Dust", (0.431, 0.349, 0.266), 0.024, 0.869)


# Dense interlocking shoulder plates wrap below both sides of a fur undercoat.
def back(t, v, r=0):
    y, z, x, h = profile(
        [
            (-0.941, 1.137, 0.158, 0.196),
            (-0.687, 1.206, 0.338, 0.376),
            (-0.367, 1.142, 0.416, 0.483),
            (0.091, 1.137, 0.359, 0.377),
            (0.457, 1.103, 0.397, 0.407),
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
            u * rand(0.081, 0.135),
            h * rand(0.143, 0.211) + 0.043 * d,
            d * rand(0.031, 0.044),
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

oval(head, 0.278 * X, 0.263 * Y, 0.228 * Z, ash, H, 27, 16)
oval(
    head - 0.146 * X + 0.129 * F - 0.137 * Z,
    0.173 * X,
    0.097 * Y,
    0.237 * Z,
    black,
    J,
    29,
    19,
)
w = group("Pinna")
u = axis.cross(Z).normalized()
v = axis.cross(u)


def pinna(t, b, dr=0):
    p, r = profile(
        [
            (-0.027, 0.229),
            (0.223, 0.368),
            (0.463, 0.51),
            (0.501, 0.514),
            (0.527, 0.476),
            (0.51, 0.451),
            (0.351, 0.318),
            (0.249, 0.247),
            (0.197, 0.189),
            (0.141, 0.068),
            (0.097, 0.004),
        ],
        t,
    )
    angle = b * tau
    r += 0.007 * cos(t * 71 + 0.417 * sin(angle * 7)) + 0.003 * sin(41 * angle)
    k = 1 + 0.073 * cos(angle * 3 + 0.291) + 0.035 * cos(angle * 5)
    return (
        center
        + (p + 0.146 * sin(angle) * max(0, p / 0.513) ** 3) * axis
        + (r + dr) * k * (u * cos(angle) + v * sin(angle))
    )


grid(83, 91, lambda t, b: (pinna(t, b), w, (b, t)), panel)
for i in range(13):
    t = 0.312 + 0.053 * i
    tube(lambda b: pinna(t, b), 0.014 - 0.0007 * i, w, dark if i % 2 else rim, 89, 7)
for i in range(46):
    b = i / 46
    tube(
        lambda t: pinna(0.043 + t * 0.279, b + 0.014 * sin(t * 4), 0.004),
        0.008,
        w,
        ash,
        24,
        6,
    )
for j in range(44):
    p = pinna(0.321, j / 44)
    bead(p, 0.014, w, rim)
for s in sides:
    for i in range(2):
        p = V((s * (0.418 - 0.029 * i), -0.346 + 0.886 * i, 1.326 - 0.049 * i))
        for level in range(3):
            slab(
                p + 0.047 * level * s * X - 0.052 * (2 - level) * Z,
                0.381 * Y + (0.087 - 0.054 * i) * Z,
                0.292 * Z,
                0.046 * X,
                C if i == 0 else R,
                panel,
                5 + 3 * level,
            )

        def curl(t):
            h = 0.193 * t
            return (
                p
                + 0.145 * s * X * (1 - 0.117 * t * t)
                + h * (Y * sin(18 * t) + Z * cos(18 * t))
            )

        tube(curl, 0.007, C if i == 0 else R, rim, 118, 5)

for i in range(4):
    p = V((0, -1.783, 0.026))
    w = group(f"Echo.{i}")
    r = 0.641 - i * 0.143
    ring(p, r * X, r * Y, 0.008, w, dust, 63)
    for j in range(41):
        a = tau * (j + 0.3) / 41
        bead(p + r * (cos(a) * X + sin(a) * Y) + rand(0, 0.036) * Z, 0.009, w, rim)


mesh.finish("Buried reply")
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
            - 0.221 * vent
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
        + 0.324 * inhale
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
        + 0.096 * inhale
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
        - 0.193 * vent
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
    key(
        "Pinna",
        Q(
            Z,
            0.166 * sin(p)
            + 0.131 * step
            + 0.283 * inhale
            - 0.241 * vent
            + 0.221 * hit
            - 0.291 * trace,
        )
        @ Q(
            X,
            0.073 * breath
            - 0.186 * inhale
            + 0.239 * vent
            + 0.171 * hit
            - 0.351 * trace
            + 0.078 * bow,
        ),
    )
    for i in range(4):
        n = f"Echo.{i}"
        key(n, Q(), -offset)
        b = rig.pose.bones[n]
        b.scale = V((1, 1, 1)) * (
            0.0001 + cue(3 + i * 9, 22 + i * 9, 49.01, 73 + i * 3)
        )
        b.keyframe_insert("scale", frame=round(t * counts[name]))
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
