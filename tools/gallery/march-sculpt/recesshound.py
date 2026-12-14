"""Recess Hound • The blank tooth. Blender 4.3 -- model.glb."""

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
    "Recess Hound", bpy.data.armatures.new("Ash Clockmakers")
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
rng = random.Random(4183)
rand = rng.uniform
root = V((0, 0.42, 1.017))
chest = V((0, -0.124, 1.004))
neck = V((0, -0.49, 1.078))
head = V((0, -0.874, 1.343))
hook = V((0, -0.847, 1.058))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + 0.301 * F, "Neck")
joint("Jaw", head - 0.071 * Z, head + 0.287 * F - 0.149 * Z, "Head")
joint("Whistle", hook, hook - 0.231 * Z, "Neck")
joint("Ribbon", hook, hook - 0.391 * Z, "Neck")
joint("Chime", hook, hook + 0.347 * F, "Neck")
legs = {}
ears = {}
dials = {}
for s in sides:
    ears[s] = head + 0.106 * s * X + 0.049 * Y + 0.089 * Z
    dials[s] = V((s * 0.241, -0.171, 1.006))
    joint(f"Ear.{s}", ears[s], ears[s] + 0.127 * s * X, "Head")
    joint(f"Dial.{s}", dials[s], dials[s] + 0.124 * Z, "Chest")
    for e in sides:
        if e > 0:
            a = V((s * 0.118, -0.421, 1.046))
            k = V((s * 0.162, -0.287, 0.677))
            h = V((s * 0.164, -0.471 + s * 0.081, 0.179))
            p = h + 0.067 * F - 0.115 * Z
        else:
            a = V((s * 0.127, 0.461, 1.062))
            k = V((s * 0.177, 0.227, 0.728))
            h = V((s * 0.183, 0.691 + s * 0.104, 0.407))
            p = h + 0.106 * F - 0.343 * Z
        l = f"{e}.{s}"
        legs[e, s] = a, k, h, p
        joint(f"Upper.{l}", a, k, "Chest" if e > 0 else "Root")
        joint(f"Lower.{l}", k, h, f"Upper.{l}")
        joint(f"Hock.{l}", h, p, f"Lower.{l}")
        joint(f"Paw.{l}", p, p + 0.133 * F, f"Hock.{l}")
trail = [
    V(v)
    for v in [
        (0, 0.524, 1.121),
        (0.037, 0.789, 1.047),
        (0.079, 1.012, 0.813),
        (0.117, 1.239, 0.661),
        (0.047, 1.431, 0.68),
        (-0.128, 1.542, 0.798),
    ]
]
for j in range(5):
    joint(
        "Tail" if j == 0 else f"Tail.{j}",
        trail[j],
        trail[j + 1],
        "Root" if j == 0 else ("Tail" if j == 1 else f"Tail.{j-1}"),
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


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


H = group("Head")
torso = group("Chest")
waist = group("Root")
dark = finish("Dusk", (0.012, 0.007, 0.006), 0.133, 0.572)
claw = finish("Claws", (0.066, 0.042, 0.028), 0.189, 0.407)
silver = finish("Silver", (0.32, 0.271, 0.218), 0.747, 0.341)
iron = finish("Ash iron", (0.103, 0.079, 0.067), 0.858, 0.333)
red = finish("Ribbon", (0.346, 0.026, 0.009), 0.078, 0.652)
belt = finish("Harness", (0.066, 0.034, 0.018), 0.194, 0.527)
brass = finish("Clock brass", (0.401, 0.235, 0.091), 0.672, 0.379)
copper = finish("Copper", (0.198, 0.086, 0.031), 0.559, 0.399)
lip = finish("Lip", (0.026, 0.021, 0.024), 0.198, 0.372)
eye = finish("Amber", (0.618, 0.291, 0.033), 0.276, 0.172)
pupil = finish("Pupil", (0.007, 0.004, 0.003), 0.213, 0.119)
spark = finish("Spark", (0.873, 0.796, 0.651), 0.129, 0.159, 0.713)
blank = finish("Blank tooth", (0.701, 0.312, 0.019), glow=0.726)


def fur(name, color, seed):
    m = finish(name, color)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.613
    im = bpy.data.images.new(name, width=384, height=384)
    y, x = np.mgrid[:384, :384] / 384
    u = x + 0.016 * np.cos(4 * tau * y) + 0.013 * np.sin(5 * tau * x + 19 * y)
    f = (
        np.random.default_rng(seed).normal(0.786, 0.069, x.shape)
        + 0.037 * np.sin(71 * y + u * 37)
        + 0.079 * np.sin(tau * u * 142)
        + 0.056 * np.cos(tau * u * 66 + 7 * y)
        + 0.083 * np.cos(tau * u * 10 + 11 * y)
    )
    rgba = np.ones((384, 384, 4), np.float32)
    rgba[:, :, :3] = np.clip(f[:, :, None] * color, 0.018, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = fur("Breakroom fur", (0.227, 0.196, 0.187), 411)
ruff = fur("Ruff", (0.343, 0.273, 0.222), 421)


def tuft(a, b, w, m, r=0.017):
    d = b - a
    axis = d.orthogonal().normalized()
    tangent = d.normalized().cross(axis)

    def vertex(t, v):
        return (
            a.lerp(b, t)
            + axis * r * (1 - t) ** 0.69 * (2 * v - 1)
            + tangent * (r * 0.5 * sin(pi * t) + r * 0.39 * sin(pi * v) * (1 - t))
        )

    grid(6, 3, lambda t, v: (vertex(t, v), w, (v * 0.117, t * 0.481)), m)


def rivet(c, r, w):
    bead(c, r, w, brass)
    arc([c - 0.73 * r * X, c + 0.73 * r * X], 0.001, w, iron, 4, 4)


def bodyPoint(t, v, d=0):
    x, z, h = profile(
        [
            (0.059, 0.081, 1.009),
            (0.161, 0.193, 1.027),
            (0.147, 0.153, 1.073),
            (0.129, 0.142, 1.078),
            (0.114, 0.128, 1.039),
            (0.141, 0.156, 1.016),
            (0.168, 0.224, 0.983),
            (0.188, 0.269, 0.992),
            (0.163, 0.216, 1.024),
            (0.094, 0.138, 1.097),
        ],
        t,
    )
    return V(((x + d) * sin(v * tau), 0.683 - 1.284 * t, h + (z + d) * cos(tau * v)))


def tw(t):
    return mix("Root", "Chest", ease((t - 0.139) / 0.283))


grid(51, 43, lambda t, v: (bodyPoint(t, v), tw(t), (v * 1.654, t * 2.07)), panel)
for j in range(69):
    t = rand(0.121, 0.832)
    p = bodyPoint(t, rand(-0.173, 0.173))
    tuft(p, p + 0.079 * Y + rand(-0.018, 0.034) * Z, tw(t), panel if j % 5 else ruff)


def nape(t):
    return path(
        [V((0, -0.366, 1.014)), V((0, -0.587, 1.114)), V((0, -0.721, 1.256)), head], t
    )


def hidepoint(t, v, d=0):
    a = tau * v
    q = nape(min(1, t + 0.001)) - nape(max(0, t - 0.001))
    r = mesh.smooth([0.213, 0.161, 0.123, 0.108], t * 3) + d
    return nape(t) + r * (X * sin(a) + X.cross(q.normalized()) * 1.127 * cos(a))


def nw(t):
    return (
        mix("Chest", "Neck", ease(t / 0.412))
        if t < 0.5
        else mix("Neck", "Head", ease((t - 0.594) / 0.356))
    )


grid(29, 33, lambda t, v: (hidepoint(t, v), nw(t), (v, t)), panel)
for j in range(111):
    t = rand(0.026, 0.951)
    v = rand(0.041, 0.971)
    a = hidepoint(t, v)
    tuft(
        a,
        a + rand(0.036, 0.099) * Y + rand(-0.073, 0.013) * Z,
        nw(t),
        ruff if v < 0.178 else panel,
        rand(0.008, 0.021),
    )
for i in range(2):
    a = 0.374 + 0.129 * i
    grid(
        5,
        37,
        lambda t, v: (hidepoint(a + 0.093 * t, v, 0.023), group("Neck"), (v, t)),
        belt,
    )
    for j in range(2):
        tube(
            lambda v: hidepoint(a + 0.093 * j, v, 0.022),
            0.006,
            group("Neck"),
            copper,
            37,
        )
    for j in range(16):
        rivet(hidepoint(a + 0.045, j / 16, 0.026), 0.008, group("Neck"))
for t in [0.183, 0.728]:
    grid(4, 37, lambda u, v: (bodyPoint(t + 0.047 * u, v, 0.017), tw(t), (u, v)), belt)
    for j in range(2):
        tube(lambda v: bodyPoint(t + 0.047 * j, v, 0.021), 0.005, tw(t), copper, 37)
    for j in range(16):
        rivet(bodyPoint(t + 0.023, j / 16, 0.021), 0.007, tw(t))


# A sight hound's long stop and a narrow, lightly silvered muzzle.
def skull(t, v, d=0):
    x, z, h = profile(
        [
            (0.081, 0.076, -0.009),
            (0.141, 0.123, 0.006),
            (0.142, 0.126, 0.012),
            (0.121, 0.092, -0.007),
            (0.096, 0.069, -0.039),
            (0.063, 0.057, -0.069),
            (0.061, 0.042, -0.091),
            (0.031, 0.033, -0.101),
        ],
        t,
    )
    a = tau * v
    return (
        head
        + (0.459 * t - 0.109) * F
        + (h + (z + d) * cos(a)) * Z
        + (x + d) * X * sin(a)
    )


grid(47, 49, lambda t, v: (skull(t, v), H, (v, t)), panel)
for j in range(11):
    t = rand(0.073, 0.503)
    u = rand(-0.091, 0.091)
    p = skull(t, u, 0.002)
    tuft(p, p + 0.033 * Y + 0.013 * Z, H, ruff if j % 4 == 0 else panel, 0.006)
jaw = group("Jaw")
c = head + 0.171 * F - 0.114 * Z
oval(c, 0.079 * X, 0.148 * Y, 0.034 * Z, lip, jaw, 22, 14)


def chin(t, v):
    a = tau * v
    p = c + (0.247 * t - 0.094) * F
    return (
        p
        + Z * (0.027 - 0.065 * t)
        + ((0.47 + 0.53 * sin(pi * t)) * min(1, (1.001 - t) * 9))
        * (X * 0.061 * sin(a) + 0.035 * Z * cos(a))
    )


grid(25, 24, lambda t, v: (chin(t, v), jaw, (v, t)), ruff)
oval(head + 0.297 * F - 0.148 * Z, 0.037 * X, 0.022 * Y, 0.021 * Z, ruff, jaw, 21, 12)
oval(head + 0.341 * F - 0.094 * Z, 0.049 * X, 0.034 * Y, 0.036 * Z, lip, H, 23, 13)
for s in sides:
    p = head + 0.365 * F + 0.024 * s * X - 0.093 * Z
    oval(p, 0.016 * X, 0.009 * Y, 0.01 * Z, pupil, H)
    arc(
        [p - 0.016 * s * X, p + 0.011 * Z, p + 0.018 * s * X - 0.007 * Z], 0.003, H, lip
    )
    arc(
        [
            head + 0.081 * F - 0.096 * Z + 0.087 * s * X,
            c + 0.065 * s * X - 0.003 * Z,
            head + 0.311 * F - 0.131 * Z + 0.037 * s * X,
        ],
        0.004,
        H,
        lip,
        19,
    )
    for j in range(19):
        t = rand(0.691, 0.923)
        a = skull(t, rand(0.214, 0.307) * s, 0.001)
        bead(a, 0.0024, H, lip)
        if j % 4 == 0:
            arc(
                [
                    a,
                    a + 0.041 * s * X + 0.013 * Y,
                    a + 0.082 * s * X + 0.052 * Y - 0.019 * Z,
                ],
                lambda t: 0.00091 * (1.01 - t),
                H,
                ruff,
                8,
                4,
            )
    c1 = head + 0.082 * s * X + 0.086 * F + 0.017 * Z
    n = (s * X + 0.947 * F).normalized()
    u = n.cross(Z)
    oval(c1, 0.032 * n, 0.052 * u, 0.037 * Z, panel, H, 25, 16)
    b = c1 + 0.025 * n
    oval(b, 0.014 * n, 0.03 * u, 0.019 * Z, lip, H, 24, 16)
    oval(b + 0.004 * n, 0.013 * n, 0.019 * u, 0.016 * Z, eye, H, 22, 16)
    oval(b + 0.014 * n, 0.006 * n, 0.01 * u, 0.013 * Z, pupil, H)
    bead(b + 0.02 * n + 0.006 * Z, 0.0031, H, spark)
    for j in sides:
        arc(
            [
                b - 0.028 * u - 0.003 * Z,
                b + 0.011 * n + 0.014 * j * Z,
                b + 0.027 * u + 0.003 * Z,
            ],
            lambda t: 0.002 + 0.002 * sin(t * pi),
            H,
            lip,
            14,
        )
    arc(
        [
            b - 0.047 * u + 0.009 * Z - 0.017 * n,
            b + 0.019 * Z + 0.009 * n,
            b + 0.044 * u + 0.018 * Z - 0.007 * n,
        ],
        lambda t: 0.003 + 0.009 * sin(t * pi),
        H,
        panel,
        17,
    )
    for j in range(11):
        a = b + 0.021 * Z + (0.043 * j / 11 - 0.021) * u
        tuft(a, a + 0.023 * Y + 0.011 * Z, H, ruff if j % 3 else panel, 0.005)
    for j in range(18):
        t = rand(0.077, 0.353)
        p = skull(t, s * rand(0.187, 0.396), 0.004)
        tuft(
            p,
            p + 0.054 * Y + 0.012 * s * X - 0.031 * Z,
            H,
            ruff if j % 6 == 0 else panel,
            0.009,
        )
    w = group(f"Ear.{s}")

    def ear(t, v):
        p = path(
            [
                ears[s],
                ears[s] + 0.069 * s * X + 0.042 * Z,
                ears[s] + 0.124 * s * X + 0.037 * Y + 0.027 * Z,
                ears[s] + 0.167 * s * X + 0.105 * Y - 0.049 * Z,
            ],
            t,
        )
        return p + (0.011 + 0.081 * (1 - t) ** 0.787) * (
            Z * (0.347 * v - 0.239 * v * v) + Y * (v + 0.491 * (1 - v * v))
        )

    grid(22, 11, lambda t, v: (ear(t, v * 2 - 1), w, (v, t)), panel)
    grid(
        17,
        9,
        lambda t, v: (
            ear(0.04 + 0.761 * t, (v - 0.379) * 1.322) - 0.002 * Y,
            w,
            (v, t),
        ),
        belt,
    )
    for v in [-1, 1]:
        tube(lambda t: ear(t, v), lambda t: 0.011 - 0.009 * t, w, panel, 23)
    for j in range(11):
        p = ear(0.033 + j * 0.082, 1)
        tuft(p, p + 0.047 * Y + 0.019 * s * X, w, panel, 0.011)
    oval(ears[s] - 0.013 * Z, 0.064 * X, 0.061 * Y, 0.047 * Z, panel, w)

# Two faces share the same time. The escaping tooth is marked by bare metal.
for s in sides:
    n = s * X
    c = dials[s]
    for j in range(6):
        y = 0.163 + 0.055 * j
        x = 0.183 - 0.007 * j
        z = 0.225 - 0.014 * j
        b = c + y * Y
        tube(
            lambda t: b + (x * sin(pi * t) - 0.207) * n + z * cos(pi * t) * Z,
            0.017,
            torso,
            brass if j % 2 else copper,
            26,
            8,
        )
        tube(
            lambda t: b + (x * sin(pi * t) - 0.191) * n + z * cos(pi * t) * Z,
            0.004,
            torso,
            brass,
            26,
        )
        for i in range(4):
            k = i * pi / 4 + 0.257
            bead(b + (x * sin(k) - 0.186) * n + z * cos(k) * Z, 0.007, torso, brass)
    # A raised strap binds every rib around the clock.
    for j in sides:
        arc(
            [
                c + 0.233 * Y + 0.19 * j * Z - 0.036 * n,
                c + 0.167 * Y + 0.211 * j * Z,
                c + 0.199 * j * Z,
                c - 0.167 * Y + 0.116 * j * Z,
                c - 0.224 * Y,
            ],
            0.022,
            torso,
            belt,
            33,
            7,
        )
        for i in range(5):
            bead(
                c + (0.141 - 0.067 * i) * Y + 0.201 * j * Z + 0.016 * n,
                0.009,
                torso,
                brass,
            )
        arc(
            [
                c - 0.156 * Y + 0.146 * j * Z,
                c - 0.223 * Y + 0.065 * j * Z - 0.017 * n,
                c - 0.351 * Y + 0.084 * Z - 0.079 * n,
            ],
            0.021,
            torso,
            belt,
        )
    oval(c - 0.057 * n, 0.053 * n, 0.198 * Y, 0.199 * Z, iron, torso, 30, 14)
    oval(c - 0.022 * n, 0.021 * n, 0.178 * Y, 0.178 * Z, brass, torso, 36, 14)
    for j, m in [
        (0.177, brass),
        (0.169, copper),
        (0.092, copper),
        (0.074, iron),
        (0.067, brass),
    ]:
        ring(c, j * Y, j * Z, 0.006, torso, m, 38)
    for j in range(48):
        t = tau * j / 48
        v = Z * cos(t) + Y * sin(t)
        u = Y * cos(t) - Z * sin(t)
        if j % 4 == 0:
            if j == 4:
                arc([c + 0.115 * v, c + 0.161 * v], 0.007, torso, blank)
                continue
            for k in range(1 + j // 4 % 3):
                b = c + 0.009 * u * (k - 1)
                arc([b + 0.113 * v, b + 0.154 * v], 0.0029, torso, dark, 4, 5)
            for k in [0.113, 0.154]:
                arc(
                    [c + k * v - 0.012 * u, c + k * v + 0.012 * u],
                    0.002,
                    torso,
                    dark,
                    4,
                    5,
                )
        else:
            arc([c + 0.158 * v, c + 0.165 * v], 0.002, torso, iron, 4, 4)
    w = group(f"Dial.{s}")
    c = c + 0.019 * n
    arc([c - 0.059 * Z, c, c + 0.163 * Z], lambda t: 0.014 * (1.02 - t), w, copper, 14)
    arc([c + 0.011 * n, c + 0.139 * Z + 0.011 * n], 0.004, w, brass)
    for i in sides:
        arc([c + 0.123 * Z + 0.017 * Y * i, c + 0.159 * Z], 0.005, w, brass)
    bead(c, 0.029, w, copper)
    bead(c + 0.027 * n, 0.014, w, brass)


def tailname(i):
    return "Tail" if i == 0 else f"Tail.{i}"


def tailw(t):
    u = max(0, min(4, t * 5 - 0.5))
    j = min(3, int(u))
    return mix(tailname(j), tailname(j + 1), u - j)


def tail(t, v):
    u = (path(trail, min(1, t + 0.001)) - path(trail, max(0, t - 0.001))).normalized()
    n = u.cross(Z).normalized()
    r = 0.056 * (1 - t) ** 0.73 + 0.002
    return path(trail, t) + r * (n * sin(v * tau) + u.cross(n) * cos(v * tau))


grid(41, 18, lambda t, v: (tail(t, v), tailw(t), (v, t * 1.78)), panel)
for i in range(106):
    t = rand(0.018, 0.964)
    c = tail(t, rand(0, 1))
    d = path(trail, min(t + 0.073, 1)) - path(trail, t)
    tuft(
        c,
        c + d + 0.027 * Y - rand(0.011, 0.052) * Z,
        tailw(t),
        ruff if i % 7 == 0 else panel,
        rand(0.007, 0.018),
    )


def limb(start, knee, end, upper, lower, radii, patch):
    def point(u, v):
        c = path([start, knee, end], u)
        d = (
            path([start, knee, end], min(1, u + 0.001))
            - path([start, knee, end], max(0, u - 0.001))
        ).normalized()
        a = X.cross(d).normalized()
        h = a * cos(tau * v) + d.cross(a) * sin(tau * v)
        r = mesh.smooth(radii, (len(radii) - 1) * u)
        return c + h * (
            r
            + 0.0017 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.0012 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


for (e, s), (a, k, h, p) in legs.items():
    l = f"{e}.{s}"
    thigh, calf = f"Upper.{l}", f"Lower.{l}"
    radii = (
        [0.112, 0.107, 0.084, 0.067, 0.061, 0.052, 0.043, 0.033, 0.031]
        if e > 0
        else [0.133, 0.119, 0.107, 0.087, 0.079, 0.071, 0.061, 0.047, 0.033]
    )
    f, g = limb(a, k, h, thigh, calf, radii, lambda u, v: (v, u * 1.478))
    oval(a, 0.109 * X, 0.141 * Y, 0.134 * Z, panel, group(thigh), 21, 14)
    for i in range(31):
        t = rand(0.074, 0.814)
        b = f(t, rand(0.174, 0.848))
        tuft(b, b + 0.018 * Y - 0.055 * Z, g(t), ruff if i % 6 == 0 else panel, 0.009)
    w = group(f"Hock.{l}")
    oval(h, 0.038 * X, 0.052 * Y, 0.044 * Z, panel, w)
    arc(
        [h, h.lerp(p, 0.77), p], lambda t: 0.037 - 0.006 * sin(pi * t), w, panel, 19, 14
    )
    w = group(f"Paw.{l}")
    c = p + 0.044 * F - 0.024 * Z
    oval(c, 0.063 * X, 0.086 * Y, 0.0397 * Z, panel, w, 18, 11)
    oval(p, 0.046 * X, 0.049 * Y, 0.042 * Z, panel, w, 17, 9)
    for i in range(4):
        d = c + 0.031 * (i - 1.5) * X + (0.091 - 0.014 * abs(i - 1.5)) * F - 0.013 * Z
        oval(d, 0.021 * X, 0.041 * Y, 0.0267 * Z, ruff if i in [0, 3] else panel, w)
        arc(
            [d + 0.011 * F, d + 0.038 * F, d + 0.056 * F - 0.022 * Z],
            lambda t: 0.011 * (1.02 - t),
            w,
            claw,
            8,
        )

# The iron whistle hangs ahead of the legs, under the throat buckle.
w = group("Neck")
arc([hidepoint(0.466, 0.035), hook + 0.056 * Z, hook], 0.016, w, belt)
ring(hook + 0.044 * Z, 0.033 * X, 0.039 * Z, 0.007, w, brass)
ring(hook, 0.024 * Y, 0.029 * Z, 0.006, w, copper)
w = group("Whistle")
a = hook - 0.029 * Z
ring(a, 0.023 * X, 0.026 * Z, 0.005, w, brass)
c = a - 0.097 * Z


def whistle(t, v):
    return c + 0.037 * (X * sin(v * tau) - Y * cos(v * tau)) + Z * (0.086 - 0.174 * t)


for t, u in [(0, 0.447), (0.596, 1)]:
    grid(5, 26, lambda a, v: (whistle(t + a * (u - t), v), w, (a, v)), iron)
grid(
    4, 18, lambda a, v: (whistle(0.447 + 0.149 * a, 0.079 + 0.842 * v), w, (a, v)), iron
)
for t in [0.041, 0.09, 0.416, 0.631, 0.931]:
    tube(lambda v: whistle(t, v), 0.0034, w, silver, 24)
oval(c + 0.087 * Z, 0.037 * X, 0.037 * Y, 0.016 * Z, iron, w)
oval(c - 0.081 * Z, 0.036 * X, 0.036 * Y, 0.002 * Z, dark, w)
# A forked rag catches the updraft.
w = group("Ribbon")
for s in sides:

    def flag(t, v):
        u = 2 * v - 1
        return hook + V(
            (
                s * (0.032 + 0.117 * t + 0.016 * sin(10 * t))
                + 0.041 * u * (0.37 + 0.617 * t),
                -0.046 - 0.123 * t + 0.014 * cos(11 * t + v * 5),
                -(0.367 + 0.076 * s + 0.041 * cos(v * 18)) * t,
            )
        )

    grid(24, 21, lambda t, v: (flag(t, v), w, (t, v)), red)
    for i in range(9):
        v = i / 9
        arc(
            [flag(0.932, v), flag(1, v), flag(1, v) - rand(0.017, 0.061) * Z],
            lambda t: 0.003 * (1.02 - t),
            w,
            red,
            8,
        )

# Delayed sound fronts. The upper index is deliberately absent.
w = group("Chime")
for i in range(4):
    c = hook + (0.447 + 0.501 * i) * F - 0.114 * Z
    r = 0.191 + 0.063 * i
    tube(
        lambda t: c + r * (X * sin(0.639 + 5.844 * t) + Z * cos(0.639 + 5.844 * t)),
        0.008,
        w,
        brass,
        36,
    )
    for j in range(12):
        if j == 1:
            continue
        u = X * sin(j * pi / 6) + Z * cos(j * pi / 6)
        arc([c + r * u, c + (r + 0.049) * u], 0.006, w, blank, 4, 5)

mesh.finish("The whistle at the change of shift")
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
            - 0.184 * vent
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
        + 0.189 * vent
        - 0.137 * hit
        - 0.147 * trace
        + 0.144 * bow,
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
        + 0.326 * bow,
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
        + 0.207 * bow,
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
    wind = Q(
        X,
        -0.077
        + 0.131 * breath
        + 0.288 * step * cos(p)
        + 0.142 * inhale
        - 0.611 * vent
        + 0.284 * recover
        - 0.417 * trace
        - 0.198 * bow,
    )
    key("Whistle", (turn @ bend).inverted() @ wind)
    key(
        "Ribbon",
        (turn @ bend).inverted()
        @ Q(
            X,
            -0.223
            + 0.123 * breath
            + 0.225 * step * cos(p)
            + 0.114 * inhale
            - 0.617 * vent
            + 0.116 * hit
            - 0.119 * trace
            - 0.131 * bow,
        )
        @ Q(Y, 0.071 * sin(p) + 0.136 * step + 0.212 * hit),
    )
    key("Chime", (turn @ bend).inverted())
    b = rig.pose.bones["Chime"]
    b.scale = V((1, 1, 1)) * (0.0001 + cue(37, 49, 49.01, 72))
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.067 * breath
                    + 0.156 * step * cos(2 * p + s)
                    - 0.212 * inhale
                    + 0.436 * vent
                    + 0.181 * hit
                    - 0.273 * trace
                    + 0.204 * kneel
                ),
            )
            @ Q(Z, s * 0.133 * sin(p + s)),
        )
        angle = (
            0.983
            + 0.119 * sin(p)
            + 0.041 * step * cos(2 * p)
            - 0.184 * hit
            - 0.731 * trace
            + 0.522 * kneel
        )
        angle = (
            angle * (1 - cue(2, 38, 61, 92))
            - pi / 6 * cue(2, 38, 60, 94)
            - 0.891 * cue(39, 48, 61, 91)
        )
        key(f"Dial.{s}", Q(X, angle))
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
