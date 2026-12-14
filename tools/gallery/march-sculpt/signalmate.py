"""Signal Mate • Shadow Semaphore. Blender 4.3 -- model.glb."""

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
    "Signal Mate", bpy.data.armatures.new("Anchored Quarantine")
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
rng = random.Random(4137)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0.044, 1.248))
head = V((0, -0.086, 2.189))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
chains = []
for s in sides:
    hip = V((s * 0.116, 0.034, 1.196))
    knee = V((s * 0.164, -0.114 + s * 0.043, 0.685))
    ankle = V((s * 0.213, 0.011 + s * 0.113, 0.201))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle + 0.117 * F, f"Shin.{s}")
    shoulder = V((s * 0.226, -0.023, 1.941 + 0.034 * s))
    elbow = V((s * 0.346, -0.109 + s * 0.139, 1.577))
    wrist = V((s * 0.437, -0.247 + s * 0.12, 1.164))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.117 * Z, "Root")
    joint(f"Semaphore.{s}", shoulder, shoulder + 0.532 * s * X, "Chest")
    joint(f"Thumb.{s}", wrist, wrist - 0.171 * Z, f"Hand.{s}")
for i in range(7):
    p = V(((i - 3) * 0.053, -0.204 + 0.011 * abs(i - 3), 1.31 + 0.077 * sin(i)))
    chains.append(p)
    joint(f"Chain.{i}", p, p - 0.132 * Z, "Root")
joint("Jaw", head - 0.067 * Z, head - 0.13 * F, "Head")
joint("Shadow", V((0, -0.341, 0.277)), V((0, -0.719, 0.277)), "Root")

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
tar = finish("Tar", (0.014, 0.009, 0.007), 0.11, 0.557)
panel = mesh.front = finish("Tarnished plate", (0.069, 0.066, 0.061), 0.801, 0.316)
iron = finish("Chain", (0.086, 0.074, 0.054), 0.671, 0.337)
brass = finish("Wreckage", (0.267, 0.169, 0.094), 0.756, 0.39)
gold = finish("Eyelets", (0.461, 0.327, 0.164), 0.816, 0.315)
steel = finish("Worn silver", (0.271, 0.268, 0.256), 0.851, 0.282)
rope = finish("Oiled hemp", (0.145, 0.093, 0.054), 0.291, 0.468)
tooth = finish("Weathered bone", (0.539, 0.437, 0.321), 0.294, 0.47)
bone = finish("Flag bone", (0.361, 0.279, 0.176), 0.369, 0.446)
red = finish("Refusal", (0.683, 0.018, 0.01), 0.519, 0.287, 0.519)
ember = finish("Red lamp", (0.819, 0.041, 0.013), glow=1.862)
shade = finish("Shadow steel", (0.009, 0.016, 0.018), 0.419, 0.527)


def rim(c, u, v, r, w, m, n=26):
    ring(c, u, v, r, w, m, n)
    for i in range(12):
        t = i * tau / 12
        bead(c + u * cos(t) + v * sin(t), r * 1.261, w, brass)


def cable(a, b, w, r=0.005, k=13):
    v = (b - a).normalized()
    x = v.orthogonal().normalized()
    y = x.cross(v)
    for i in range(k):
        c = a.lerp(b, i / (k - 1))
        ring(
            c,
            (x if i % 2 else y) * r,
            v * ((a - b).length / k * 0.719),
            r * 0.319,
            w,
            iron,
            9,
            4,
        )


def brace(a, b, w, r, m=iron, n=3):
    v = (b - a).normalized()
    x = v.orthogonal().normalized()
    y = x.cross(v)
    arc([a, b], r, w, m, 5, 12)
    for i in range(n):
        c = a.lerp(b, (i + 0.447) / n)
        ring(c, x * r, y * r, 0.004, w, brass, 14, 5)


def braid(f, w, r=0.007, k=42):
    for j in range(2):

        def line(t):
            d = f(min(1, t + 0.001)) - f(max(0, t - 0.001))
            v = d.normalized()
            x = v.cross(Z if abs(v.z) < 0.98 else X).normalized()
            y = x.cross(v)
            u = t * tau * 11 + j * pi
            return f(t) + r * (x * sin(u) + y * cos(u))

        tube(line, r * 0.921, w, rope if j else brass, k, 5)


for material, color in [(red, (0.366, 0.007, 0.004)), (ember, (0.43, 0.008, 0.004))]:
    bs = material.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = 0.42
    bs.inputs["Roughness"].default_value = 0.317


# The sternum is an open port. A crimson pilot light hangs inside.
def cage(t, v, d=0):
    x, y, s = profile(
        [
            (0.137, 0.117, 0.019),
            (0.177, 0.126, 0.048),
            (0.117, 0.083, 0.028),
            (0.094, 0.071, 0.023),
            (0.124, 0.091, -0.013),
            (0.179, 0.128, -0.013),
            (0.208, 0.153, -0.041),
            (0.211, 0.153, -0.051),
            (0.117, 0.087, -0.056),
        ],
        t,
    )
    return V(((x + d) * sin(v * tau), s - (y + d) * cos(v * tau), 1.127 + 0.922 * t))


def cw(t):
    return mix("Root", "Chest", ease((t - 0.143) / 0.229))


grid(18, 31, lambda t, v: (cage(t * 0.461, v), cw(t * 0.461), (v, t)), panel)
for i in range(15):
    v = i / 15
    tube(
        lambda t: cage(t, v, 0.012),
        lambda t: 0.009 + 0.007 * sin(pi * t),
        cw,
        iron,
        31,
        7,
    )
    tube(lambda t: cage(t, v, 0.022), 0.0043, cw, steel, 23)
for t in [0.076, 0.147, 0.307, 0.421, 0.536, 0.811, 0.983]:
    tube(lambda v: cage(t, v, 0.019), 0.012, cw(t), panel, 28)
    tube(lambda v: cage(t + 0.006, v, 0.028), 0.0034, cw(t), steel, 28)
    for i in range(15):
        bead(cage(t, i / 15, 0.031), 0.011, cw(t), brass)
for s in sides:
    c = V((s * 0.059, -0.031, 1.784))
    oval(c, 0.052 * X, 0.067 * Y, 0.119 * Z, red if s == 1 else iron, torso)
    for i in range(6):
        ring(c + (0.027 * i - 0.071) * Z, 0.057 * X, 0.067 * Y, 0.007, torso, iron)
    cable(cage(0.864, s * 0.294), cage(0.124, s * 0.19), torso, 0.012, 22)
brace(V((0, 0.038, 1.483)), V((0, 0.013, 1.956)), torso, 0.033, iron, 9)
oval(V((0, 0.022, 1.166)), 0.143 * X, 0.117 * Y, 0.109 * Z, tar, waist)
for i, p in enumerate(chains):
    c = p - (0.231 + 0.103 * (i % 3) + 0.182 * (i % 2)) * Z
    arc([cage(0.173, (i - 3) * 0.053), p], 0.008, waist, iron)
    w = group(f"Chain.{i}")
    cable(p, c, w, 0.008, 23)
    oval(c, 0.029 * X, 0.031 * Y, 0.036 * Z, panel, w)
    ring(c, 0.032 * X, 0.034 * Y, 0.005, w, brass)
    ring(c, 0.031 * X, 0.036 * Z, 0.003, w, steel)
    bead(c - 0.039 * Z, 0.011, w, gold)
w = group("Hem")
p = V((0, -0.161, 1.254))
rim(p, 0.054 * X, 0.051 * Z, 0.009, w, brass)
arc([p + 0.042 * Z, p - 0.042 * Z], 0.007, w, steel)
arc(
    [p - 0.031 * X - 0.006 * Z, p - 0.042 * Z, p + 0.031 * X - 0.006 * Z],
    0.007,
    w,
    steel,
)

# Fitted cranium and moving mandible. The socket rims nest inside the face cage.
c = head + 0.039 * Z
oval(c, 0.098 * X, 0.112 * Y, 0.102 * Z, bone, H, 27, 19)
oval(head + 0.037 * F - 0.032 * Z, 0.079 * X, 0.063 * Y, 0.056 * Z, bone, H)
jaw = group("Jaw")
oval(head + 0.046 * F - 0.107 * Z, 0.061 * X, 0.053 * Y, 0.018 * Z, bone, jaw)
for s in sides:
    u = head + 0.044 * s * X + 0.096 * F + 0.009 * Z
    oval(u, 0.036 * X, 0.022 * Y, 0.033 * Z, tar, H, 18, 10)
    oval(u + 0.021 * F, 0.008 * X, 0.003 * Y, 0.011 * Z, ember, H)
    ring(u + 0.007 * F, 0.037 * X, 0.035 * Z, 0.005, H, bone)
    arc(
        [
            u - 0.033 * s * X + 0.016 * Z,
            u + 0.016 * F + 0.029 * Z,
            u + 0.042 * s * X + 0.032 * Z,
        ],
        lambda t: 0.012 - 0.008 * t,
        H,
        tooth,
    )
    arc(
        [
            u + 0.033 * s * X - 0.027 * Z,
            u + 0.021 * s * X - 0.043 * Z,
            u - 0.006 * s * X - 0.067 * Z,
        ],
        0.012,
        H,
        tooth,
    )
    arc(
        [
            head + 0.068 * s * X - 0.041 * Z,
            head + 0.064 * s * X + 0.026 * F - 0.086 * Z,
            head + 0.039 * s * X + 0.078 * F - 0.114 * Z,
        ],
        0.009,
        jaw,
        tooth,
    )
    b = head + 0.099 * F - 0.032 * Z
    arc([b + 0.003 * s * X, b + 0.008 * s * X - 0.016 * Z], 0.006, H, tar)
    for j in range(5):
        p = head + (0.005 + 0.010 * j) * s * X + (0.102 - 0.001 * j * j) * F
        oval(p - 0.072 * Z, 0.0056 * X, 0.009 * Y, 0.011 * Z, tooth, H, 10, 6)
        oval(p - 0.093 * Z, 0.0053 * X, 0.007 * Y, 0.011 * Z, tooth, jaw, 10, 6)
# Lobed helm with negative-space windows cut into every panel.
d = head + 0.081 * Z


def dome(t, v, r=0):
    a = v * tau
    k = (0.133 + r) * cos(pi * t * 0.5)
    return d + X * k * sin(a) - Y * k * cos(a) + Z * (0.151 + r) * sin(pi * t * 0.5)


for i in range(11):

    def patch(t, v):
        a = v * tau
        k = max(abs(cos(a)), abs(sin(a)))
        return dome(
            0.381 + 0.369 * cos(a) * (0.294 * (1 - t) + t / k),
            (i + 0.414 * sin(a) * (0.394 * (1 - t) + t / k)) / 11,
        )

    grid(5, 24, lambda t, v: (patch(t, v), H, (t, v)), panel)
    tube(lambda v: patch(0, v), 0.003, H, brass, 22, 5)
    tube(lambda t: dome(t, (i + 0.5) / 11, 0.007), 0.006, H, steel, 22, 5)
    a = dome(0.014, (i + 0.5) / 11)
    b = (
        head
        + Z * (-0.146)
        + V((0.177 * sin(tau * (i + 0.5) / 11), -0.177 * cos(tau * (i + 0.5) / 11), 0))
    )
    arc([a, b], 0.006, H, iron)
    arc([a + 0.004 * F, b + 0.004 * F], 0.002, H, steel)
    bead(a, 0.009, H, brass)
for j in range(5):
    c = d + (0.008 + 0.009 * j) * Z
    ring(c, 0.139 * X, 0.139 * Y, 0.007, H, steel if j in [0, 4] else iron)
    ring(
        head - (0.152 + 0.008 * j) * Z,
        0.182 * X,
        0.182 * Y,
        0.007,
        H,
        steel if j in [0, 4] else iron,
    )
for j in range(12):
    e = X * sin(tau * j / 12) + Y * cos(tau * j / 12)
    bead(d + 0.149 * e + 0.026 * Z, 0.012, H, brass)
    bead(head + 0.187 * e - 0.166 * Z, 0.013, H, brass)
ring(d + 0.176 * Z, 0.024 * X, 0.031 * Z, 0.006, H, brass)
oval(d + 0.139 * Z, 0.051 * X, 0.051 * Y, 0.019 * Z, iron, H)


def neck(t):
    return V((0, -0.061, 1.914)).lerp(head - 0.061 * Z, t)


tube(neck, 0.052, lambda t: mix("Chest", "Head", ease(t)), tar, 13, 12)
for i in range(7):
    ring(
        neck(i / 7),
        0.059 * X,
        0.059 * Y,
        0.009,
        mix("Chest", "Head", ease(i / 7)),
        iron,
    )


# Framed signal vanes. Facing bars carry the red refusal.
def flag(s, a, w, m=1, ghost=False):
    A = a + m * (V((0.194 * s, 0.012, 0.349)))
    B = A + m * V((0.439 * s, 0.007, 0.047 * s))
    C = B + m * V((0.011 * s, 0, -0.442))
    D = A + m * V((0.027 * s, 0, -0.392))
    if not ghost:
        brace(a, A, w, 0.016, iron)
        cable(a, D, w, 0.008, 16)
        cable(a + 0.073 * Z, A, w, 0.007, 21)
    for i, (p, q) in enumerate([(A, B), (B, C), (C, D), (D, A), (D, B)]):
        v = (p - q).normalized()
        u = v.cross(Y)
        k = shade if ghost else red if i in [2, 4] else tooth
        arc([p, q], m * 0.014, w, k, 9, 8)
        arc(
            [p + 0.012 * m * F, q + 0.012 * m * F],
            0.004,
            w,
            ember if i in [2, 4] else k,
        )
        if not ghost:
            for j in range(3):
                ring(
                    p - v * (0.014 + 0.009 * j),
                    0.017 * u,
                    0.017 * Y,
                    0.005,
                    w,
                    rope,
                    12,
                )
            bead(p, 0.024, w, bone)
            bead(p + 0.017 * F, 0.011, w, brass)


for s in sides:
    a = arms[s][0]
    w = group(f"Semaphore.{s}")
    flag(s, a, w)
    brace(a, a + 0.058 * X * s, w, 0.081, iron)
    rim(a + 0.059 * X * s, 0.057 * Y, 0.057 * Z, 0.009, w, brass)
    bead(a + 0.063 * X * s, 0.033, w, steel)
    for j in range(5):
        u = Y * sin(j * tau / 5) + Z * cos(j * tau / 5)
        arc([a + 0.067 * X * s, a + 0.067 * X * s + 0.053 * u], 0.007, w, panel)

# Stern windlass and dangling mooring lines.
for s in sides:
    p = cage(0.813, 0.481 + s * 0.027, 0.029)
    q = p + 0.102 * Y
    brace(p, q, torso, 0.047, panel)
    ring(q, 0.054 * X, 0.054 * Z, 0.009, torso, brass)
    for i in range(3):
        a = q + 0.044 * i * s * X
        b = cage(0.134, 0.461 + 0.022 * i, 0.028)
        arc(
            [a, a + 0.068 * Y - 0.248 * Z, b + 0.133 * Y - 0.171 * Z, b],
            0.007,
            torso,
            rope,
            18,
            6,
        )
    c = arms[s][0]
    cable(c + 0.041 * Y, cage(0.511, 0.391 * s, 0.039), torso, 0.009, 15)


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


def plating(a, k, h, j, l, r):
    f, g = limb(a, k, h, j, l, r, lambda t, v: (v, t))
    for t in [0.074, 0.215, 0.451, 0.552, 0.739, 0.873, 0.937]:
        tube(lambda v: f(t, v), 0.009, g(t), steel, 23)
        tube(lambda v: f(t + 0.009, v), 0.006, g(t), iron, 23)
        for j in range(8):
            bead(f(t, j / 8), 0.008, g(t), brass)
    for t in [0.261, 0.678, 0.828]:
        braid(lambda v: f(t + 0.046 * v, v), g(t))
    for v in [0.011, 0.213, 0.536, 0.81]:
        tube(lambda t: f(t, v), 0.004, g, steel, 21)
    w = group(l)
    oval(k, 0.064 * X, 0.071 * Y, 0.068 * Z, tar, w)
    rim(k + 0.055 * F, 0.057 * X, 0.057 * Z, 0.008, w, iron)
    bead(k + 0.069 * F, 0.027, w, steel)


for s in sides:
    a, k, h = legs[s]
    plating(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.091, 0.083, 0.073, 0.061, 0.062, 0.064, 0.057, 0.053, 0.046],
    )
    w = group(f"Foot.{s}")
    p = h + 0.034 * F - 0.132 * Z
    brace(h + 0.056 * Z, p, w, 0.053)
    braid(lambda v: h + 0.019 * Z + 0.053 * (sin(v * tau) * X + cos(v * tau) * Y), w)
    oval(p - 0.033 * Z, 0.054 * X, 0.071 * Y, 0.0357 * Z, panel, w)
    for i in sides:
        u = (0.896 * X + s * 0.445 * Y) * i
        q = p + 0.161 * u + 0.154 * Z
        arc(
            [p, p + 0.111 * u + 0.033 * Z, q],
            lambda t: 0.039 - 0.021 * t,
            w,
            iron,
            19,
            9,
        )
        arc(
            [p + 0.029 * F, p + 0.111 * u + 0.027 * F + 0.033 * Z, q + 0.013 * F],
            0.005,
            w,
            steel,
            15,
        )
        arc(
            [q - 0.038 * Z, q + 0.066 * Z + 0.014 * u],
            lambda t: 0.038 * (1.002 - t),
            w,
            steel,
            9,
            5,
        )
        cable(h + 0.111 * Z, q - 0.043 * Z, w, 0.009, 9)
    arc([p, p + 0.111 * F - 0.056 * Z], lambda t: 0.033 * (1.01 - t), w, steel)
    a, k, h = arms[s]
    plating(
        a,
        k,
        h,
        f"Arm.{s}",
        f"Forearm.{s}",
        [0.082, 0.068, 0.061, 0.049, 0.046, 0.053, 0.053, 0.043, 0.036],
    )
    cable(a, a.lerp(k, 0.911), group(f"Arm.{s}"), 0.012, 15)

for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h - 0.039 * Z, 0.067 * X, 0.049 * Y, 0.089 * Z, iron, w)
    for i in range(4):
        p = h + (i - 1.5) * 0.028 * s * X + 0.031 * F
        q = p - 0.101 * Z
        brace(p, q, w, 0.014, panel, 2)
        b = q - 0.097 * Z + 0.019 * F
        brace(q, b, w, 0.011, steel, 2)
        bead(q, 0.021, w, iron)
        bead(b, 0.014, w, brass)
        arc(
            [b, b - 0.066 * Z + 0.027 * Y, b - 0.089 * Z + 0.076 * Y],
            lambda t: 0.014 * (1.011 - t),
            w,
            iron,
        )
    w = group(f"Thumb.{s}")
    a = h - 0.091 * s * X - 0.082 * Z
    brace(h, a, w, 0.018)
    arc(
        [a, a - 0.074 * Z + 0.021 * F, a - 0.108 * Z + 0.027 * s * X],
        lambda t: 0.019 * (1.01 - t),
        w,
        iron,
    )

# The shadow crew answer in a chain of identical angles.
w = group("Shadow")
for i in range(3):
    c = V((0, -0.986 - 0.934 * i, 0.356 + 0.153 * i))
    for s in sides:
        a = c + s * 0.117 * X
        brace(c, a, w, 0.027, shade)
        flag(s, a, w, 0.677, True)
    oval(c + 0.079 * Z, 0.082 * X, 0.081 * Y, 0.106 * Z, shade, w)
    oval(c - 0.097 * Z, 0.092 * X, 0.079 * Y, 0.12 * Z, shade, w)
    ring(c + 0.169 * Z, 0.064 * X, 0.057 * Y, 0.005, w, red)
    for j in range(4):
        arc(
            [c, c + (j - 1.5) * 0.097 * X - 0.243 * Z],
            lambda t: 0.039 * (1.01 - t),
            w,
            shade,
        )

mesh.finish("Refusal from shore")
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
            + 0.041 * step * cos(p)
            - 0.055 * inhale
            + 0.037 * vent
            + 0.041 * hit,
            -0.008 * breath
            + 0.089 * inhale
            - 0.171 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.093 * vent
            - 0.054 * back
            - 0.057 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.206 * step * cos(phase) * F + 0.12 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    key("Hem", Q(X, -max(0, clearance - 0.095) * 1.58))
    turn = Q(
        Z,
        0.051
        + 0.039 * breath
        + 0.109 * step * cos(p)
        - 0.301 * inhale
        + 0.141 * vent
        - 0.214 * hit
        - 0.248 * trace,
    ) @ Q(
        X,
        0.051
        + 0.03 * cos(p)
        + 0.055 * step
        - 0.114 * inhale
        + 0.326 * vent
        - 0.214 * hit
        + 0.195 * back
        - 0.133 * trace
        + 0.393 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.134
            + 0.189 * breath
            - 0.368 * inhale
            - 0.219 * vent
            + 0.173 * hit
            - 0.393 * trace,
        )
        @ Q(
            X,
            -0.069
            + 0.053 * cos(p)
            - 0.217 * inhale
            + 0.119 * vent
            - 0.227 * trace
            + 0.278 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.083 * breath
            + 0.392 * inhale
            + 0.278 * hit
            + 0.443 * trace
            - 0.121 * vent
            + 0.096 * bow,
        ),
    )
    key("Shadow", Q(), -offset.z * Z)
    b = rig.pose.bones["Shadow"]
    b.scale = V((1, 1, 1)) * (0.0001 + cue(29, 49, 49.01, 78))
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    for j in range(7):
        key(
            f"Chain.{j}",
            Q(
                X,
                0.093 * sin(p + 0.34 * j)
                + 0.223 * step * cos(p + 0.1 * j)
                + 0.157 * inhale
                - 0.286 * vent
                + 0.129 * recover
                + 0.077 * trace,
            )
            @ Q(Y, 0.041 * sin(p + 0.421 * j) + 0.118 * hit + 0.057 * vent),
        )
    for s, (a, k, h) in arms.items():
        raiseFlag = cue(8 + 6 * s, 22 + 6 * s, 31 + 4 * s, 49)
        key(
            f"Semaphore.{s}",
            Q(
                Z,
                s
                * (
                    0.069 * breath
                    + 0.133 * step
                    + 0.174 * raiseFlag
                    - 0.184 * vent
                    + 0.272 * hit
                ),
            )
            @ Q(
                Y,
                0.128
                + 0.093 * breath
                + s
                * (
                    0.089 * step * cos(p)
                    - 0.579 * raiseFlag
                    + 0.528 * vent
                    + 0.136 * back
                    - 0.307 * trace
                    + 0.466 * bow
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        hand = Q(
            Y,
            -s
            * (
                0.073
                + 0.047 * breath
                + 0.137 * raiseFlag
                + 0.214 * vent
                + 0.271 * trace
            ),
        ) @ Q(
            X,
            -0.109
            + 0.046 * breath
            - 0.139 * step * sin(p)
            - 1.483 * raiseFlag
            - 0.596 * vent
            - 0.226 * hit
            - 0.312 * kneel
            - 1.362 * trace,
        )
        disp = V(
            (
                s
                * (
                    0.034 * breath
                    + 0.096 * step
                    - 0.119 * raiseFlag
                    + 0.238 * vent
                    + 0.134 * hit
                    - 0.137 * trace
                ),
                -0.044 * breath
                + 0.161 * step * cos(p) * s
                - 0.371 * raiseFlag
                - 0.311 * vent
                + 0.109 * hit
                - 0.306 * kneel,
                0.033 * breath
                + 0.059 * step
                + 0.561 * raiseFlag
                + 0.233 * vent
                + 0.221 * hit
                - 0.111 * back
                + 0.676 * trace
                - 0.041 * kneel,
            )
        )
        d = h + disp - start
        target = (
            h
            + disp
            - d.normalized()
            * max(0, d.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.824 * X + 0.57 * Y - 0.558 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.194 * sin(p)
                + 0.242 * step * cos(p)
                - 0.416 * raiseFlag
                + 0.189 * vent
                + 0.297 * hit
                - 0.302 * trace,
            ),
        )


bake(rig, tuple(counts.values()), pose)
