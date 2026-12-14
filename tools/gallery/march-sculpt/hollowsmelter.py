"""Hollow Smelter • Pressure body. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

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
    "Hollow Smelter", bpy.data.armatures.new("Pressure body")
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
rng = random.Random(774145)
rand = rng.uniform
root = V((0, 0, 1.397))
chest = V((0, 0, 1.478))
head = V((0, -0.011, 2.461))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.194, 0, 1.364))
    knee = V((s * 0.268, -0.123, 0.821))
    ankle = V((s * 0.403, 0.026 + s * 0.131, 0.194))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.354, 0, 2.313))
    elbow = V((-0.553, -0.119, 1.979)) if s < 0 else V((0.538, -0.114, 1.973))
    wrist = V((-0.619, -0.444, 1.727)) if s < 0 else V((0.619, -0.429, 1.706))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

for j in range(14):
    a = tau * j / 14
    q = root + 0.239 * (cos(a) * X + sin(a) * Y)
    joint(f"Tail.{j}", q, q - 0.501 * Z, "Root")
flare = V((0.331, -0.853, 0.989))
joint("Flare", flare, flare + 0.197 * F, "Root")
jet = V((0, -2.374, 1.124))
joint("Jet", jet, jet + 0.174 * F, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Scorched leather",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/breath-tithe/hollow-smelter-v2.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.720
shader.inputs["Specular IOR Level"].default_value = 0.145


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


H = group("Head")
B = group("Root")
C = group("Chest")


def lit(name, col, amount):
    m = finish(name, col, 0.14, 0.381, amount)
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    return m


steel = finish("Old bronze", (0.198, 0.132, 0.066), 0.782, 0.317)
iron = finish("Corroded brass", (0.072, 0.064, 0.046), 0.741, 0.459)
green = finish("Verdigris", (0.081, 0.159, 0.147), 0.62, 0.482)
rivet = finish("Worn rim", (0.387, 0.259, 0.126), 0.726, 0.35)
black = finish("Black iron", (0.012, 0.009, 0.007), 0.482, 0.521)
coal = finish("Cinders", (0.043, 0.033, 0.026), 0.234, 0.753)
blue = lit("Draught", (0.038, 0.184, 0.389), 0.429)
azure = lit("Pressure", (0.119, 0.411, 0.819), 0.936)
spark = lit("Stolen breath", (0.466, 0.743, 0.966), 1.521)
shader.inputs["Metallic"].default_value = 0.174


def uv(x, y):
    return (x / 480, 1 - y / 720)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


def block(p, x, y, z, w, m):
    for a, b, d in [(x, y, z), (y, z, x), (z, x, y)]:
        for s in sides:
            grid(
                1,
                1,
                lambda u, v: (
                    p + s * d + (2 * v - 1) * a + (2 * u - 1) * b,
                    w,
                    uv(219 + 8 * v, 221 + 14 * u),
                ),
                m,
                (a.cross(b).dot(d) * s) < 0,
            )


def drum(p, x, y, z, w, m, n=24):
    tube(
        lambda t: p + (2 * t - 1) * z,
        x.length,
        w,
        m,
        3,
        n,
        lambda t, v: uv(224 + 14 * sin(v * tau), 189 + 34 * t),
    )
    for s in sides:
        grid(
            2,
            n,
            lambda t, v: (
                p + s * z + t * (x * cos(v * tau) + y * sin(v * tau)),
                w,
                uv(222 + 9 * sin(tau * v), 192 + 17 * t),
            ),
            m,
            s * x.cross(y).dot(z) > 0,
        )


def radial(a, x=X, y=Y):
    return x * cos(a) + y * sin(a)


# No face hides behind the hood. A single opening runs from the very tip to a deep oval waist.
def mantle(t, v, d=0):
    z, rx, ry, slit, h = profile(
        [
            (1.338, 0.266, 0.224, 0.01, 0),
            (1.493, 0.294, 0.221, 0.724, 0),
            (1.794, 0.242, 0.213, 0.683, 0.021),
            (2.156, 0.314, 0.234, 0.744, 0.017),
            (2.356, 0.324, 0.237, 0.606, -0.014),
            (2.499, 0.268, 0.261, 0.617, -0.032),
            (2.747, 0.201, 0.182, 0.331, -0.061),
            (2.866, 0.091, 0.116, 0.119, -0.093),
            (2.907, 0.007, 0.006, 0.033, -0.128),
        ],
        t,
    )
    a = -pi / 2 + slit + (tau - 2 * slit) * v
    fold = 0.014 * cos(22 * a + t * 4) + 0.006 * cos(34 * a - 7 * t)
    return radial(a, (rx + fold + d) * X, (ry + fold + d) * Y) + h * Y + z * Z


def seam(t):
    return (
        mix("Root", "Chest", ease(t / 0.291))
        if t < 0.29
        else mix("Chest", "Head", ease((t - 0.511) / 0.251))
    )


for s in sides:
    grid(
        44,
        72,
        lambda t, v: (
            mantle(t, v, s * 0.009),
            seam(t),
            uv(177 + 29 * cos(4 * pi * v), 478 - 333 * t),
        ),
        panel if s > 0 else black,
        s < 0,
    )
    i = (s + 1) / 2
    tube(lambda t: mantle(t, i), 0.019, seam, steel, 51, 7)
    tube(lambda t: mantle(t, i, 0.021), 0.006, seam, rivet, 51, 5)
    tube(lambda t: mantle(t, 0.5 + 0.013 * s, 0.013), 0.013, seam, iron, 47, 7)
    for j in range(35):
        t = (j + 0.334) / 35
        p = mantle(t, i)
        o = mantle(t, i - 0.022 * s, 0.019)
        arc([p + 0.019 * F, o], 0.006, seam(t), rivet, 4, 5)
        bead(o, 0.008, seam(t), steel)
for j in range(33):
    t = (j + 0.267) / 33
    arc([mantle(t, 0.479, 0.029), mantle(t, 0.521, 0.029)], 0.006, seam(t), steel, 4, 5)
for t in [0.021, 0.096, 0.557, 0.612]:
    tube(lambda v: mantle(t, v, 0.019), 0.011, seam(t), iron, 47, 6)
# Double swag.
for j in range(2):

    def chain(v):
        return (
            Z * (2.353 - 0.133 * sin(pi * v) - j * 0.074)
            + X * (0.672 * v - 0.336)
            + F * (0.077 + 0.192 * sin(v * pi))
        )

    for k in range(23):
        v = (k + 0.5) / 23
        d = chain(v + 0.0217) - chain(v - 0.0217)
        ring(chain(v), 0.681 * d, 0.009 * (F if k % 2 else Z), 0.005, C, steel, 9, 4)
    bead(chain(0.5), 0.026, C, rivet)

for j in range(14):
    g = group(f"Tail.{j}")
    a = tau * j / 14
    length = rand(0.517, 0.918)

    def edge(t, v, layer):
        theta = a + 0.299 * (2 * v - 1) + layer * 0.141
        d = radial(theta)
        q = t * length * (1 - 0.247 * layer)
        return (
            root
            + (0.266 + 0.176 * t + 0.021 * cos(9 * v + t) + 0.029 * layer) * d
            + Y * (0.127 * t)
            - Z * (q * (1 - 0.207 * abs(2 * v - 1) ** 3 - 0.079 * cos(17 * v) * t**6))
        )

    for layer in [0, 1]:
        for s in sides:
            grid(
                11,
                13,
                lambda t, v: (
                    edge(t, v, layer) + 0.004 * s * radial(a),
                    g,
                    uv(232 + 27 * v, 402 + 72 * t),
                ),
                panel if s > 0 else coal,
                s > 0,
            )
        tube(lambda v: edge(1, v, layer), 0.006, g, coal, 18, 4)
        tube(lambda t: edge(t, 0, layer), 0.006, g, iron, 12, 4)
        for b in range(4):
            p = edge(0.103 + 0.169 * b, 0.036, layer)
            bead(p, 0.008, g, steel)
ring(root, 0.294 * X, 0.279 * Y, 0.029, B, steel)
for s in sides:
    p = root + 0.297 * s * X
    drum(p, 0.112 * F, 0.112 * Z, 0.071 * X, B, iron)
    ring(p + 0.074 * s * X, 0.104 * F, 0.104 * Z, 0.012, B, steel)
    for j in range(7):
        d = radial(tau * j / 7, F, Z)
        arc([p + 0.074 * s * X, p + 0.074 * s * X + 0.089 * d], 0.013, B, steel)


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
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


def pipes(a, b, r, w):
    d = b - a
    x = d.orthogonal().normalized() * r
    y = d.cross(x).normalized() * r
    tube(
        lambda t: a + d * t,
        lambda t: r * (0.851 + 0.116 * cos(11 * t)),
        w,
        panel,
        14,
        17,
        lambda t, v: uv(144 + 12 * v, 217 + 51 * t),
    )
    for i in range(6):
        t = 0.071 + 0.167 * i
        ring(a + d * t, x, y, 0.009, w, steel if i % 2 else iron)
    for j in range(5):
        q = radial(tau * j / 5, x, y)
        arc([a + 0.866 * q, a + d + 0.866 * q], 0.008, w, iron)


def skirt(a, b, w):
    d = b - a
    x = d.orthogonal().normalized()
    y = d.cross(x).normalized()

    def at(t, v):
        r = 0.127 + 0.024 * t + 0.011 * sin(11 * t) + 0.012 * cos(13 * v * pi + 3 * t)
        return (
            a
            + (t + (0.149 + 0.099 * sin(17 * v * pi)) * t**8) * d
            + r * radial(tau * v, x, y)
        )

    for s in sides:
        grid(
            17,
            35,
            lambda t, v: (
                at(t, v) + 0.004 * s * radial(tau * v, x, y),
                w,
                uv(105 + 21 * v, 248 + 67 * t),
            ),
            panel if s > 0 else black,
            s < 0,
        )
    tube(lambda v: at(1, v), 0.006, w, coal, 38, 5)


for s in sides:
    a, k, h = legs[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    pipes(a, k, 0.081, thigh)
    pipes(k, h, 0.059, shin)
    bead(k, 0.089, shin, iron)
    bead(h, 0.054, foot, iron)
    tip = h + 0.133 * s * X + 0.211 * F - 0.194 * Z
    tube(
        lambda t: h.lerp(tip, t), lambda t: 0.061 * (1 - 0.997 * t), foot, steel, 9, 13
    )
    for t in [0.137, 0.389, 0.627]:
        d = tip - h
        x = d.orthogonal().normalized()
        r = 0.064 * (1 - t)
        ring(h + d * t, r * x, r * d.cross(x).normalized(), 0.007, foot, iron)
    a, k, h = arms[s]
    u = group(f"Arm.{s}")
    v = group(f"Forearm.{s}")
    w = group(f"Hand.{s}")
    skirt(a, k, u)
    skirt(k, h, v)
    drum(a, 0.151 * F, 0.151 * Z, 0.169 * X, u, iron)
    for t in [0.017, 0.061, 0.102, 0.146]:
        ring(a + t * s * X, 0.161 * F, 0.161 * Z, 0.013, u, steel)
    drum(a + 0.164 * s * X, 0.114 * F, 0.114 * Z, 0.076 * X, u, black)
    for t in [0.177, 0.209, 0.231]:
        ring(a + t * s * X, 0.113 * F, 0.113 * Z, 0.009, u, iron)
    arc(
        [
            a + 0.161 * Y,
            a + 0.186 * s * X + 0.173 * Y,
            a + 0.231 * s * X + 0.146 * Z,
            a + 0.166 * s * X + 0.179 * F,
            a + 0.166 * F,
        ],
        0.024,
        u,
        steel,
        19,
        7,
    )
    drum(h, 0.078 * X, 0.078 * Z, 0.105 * F, w, iron)
    ring(h + 0.099 * F, 0.078 * X, 0.078 * Z, 0.011, w, steel)
    bead(h + 0.09 * F, 0.059, w, black)
    for j in range(5):
        p = h + 0.084 * F - 0.104 * Z + (0.043 * j - 0.088) * X
        arc(
            [p + 0.091 * Z, p, p - 0.121 * Z - 0.059 * F, p - 0.213 * Z],
            lambda t: 0.011 * (1.172 - t),
            w,
            coal,
            11,
            6,
        )

# Ten twisting ribbons of cool fire pass through the empty apron and enter the pipe.
for j in range(13):
    a = tau * j / 13

    def smoke(t):
        c = path(
            [
                chest + 0.721 * Z + 0.116 * Y,
                chest + 0.412 * Z + 0.04 * Y,
                chest + 0.164 * Z + 0.173 * F,
                chest + 0.041 * X + 0.361 * F + 0.059 * Z,
                flare - 0.111 * X + 0.139 * Z + 0.154 * Y,
                flare,
            ],
            t,
        )
        r = (0.099 - 0.064 * t) * (0.76 + 0.18 * sin(17 * t + j))
        return c + r * (sin(a + 11 * t) * X + cos(a + 11 * t) * ((1 - t) * Y + t * Z))

    def stream(t):
        return (
            mix("Chest", "Root", ease(t / 0.499))
            if t < 0.499
            else mix("Root", "Flare", ease((t - 0.499) / 0.501))
        )

    tube(
        smoke,
        lambda t: (0.013 + 0.004 * sin(j + 11 * t)) * (0.061 + 0.971 * ease(6 * t)),
        stream,
        azure if j % 3 == 0 else blue,
        31,
        6,
    )
w = group("Flare")
drum(flare, 0.106 * X, 0.106 * Z, 0.119 * F, w, iron)
for t in [-0.101, -0.067, 0.061, 0.107]:
    ring(flare + t * F, 0.109 * X, 0.109 * Z, 0.013, w, steel)
drum(flare + 0.121 * F, 0.086 * X, 0.086 * Z, 0.006 * F, w, black)
ring(flare + 0.131 * F, 0.061 * X, 0.061 * Z, 0.009, w, blue)
g = group("Jet")
for j in range(14):
    a = tau * j / 14

    def burning(t):
        return (
            jet + 1.35 * t * Y + (0.044 + 0.116 * sin(pi * t)) * radial(a + 8 * t, X, Z)
        )

    tube(
        burning,
        lambda t: 0.017 + 0.007 * sin(7 * t + j),
        g,
        spark if j % 3 == 0 else azure,
        18,
        5,
    )
mesh.finish("Pressure body")
counts = dict(Idle=122, Move=48, Attack=92, Hit=32, Victory=114, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    walk = float(name == "Move")
    peer = beat("Idle", 0.061, 0.271, 0.519, 0.831)
    draw = cue(4, 23, 29, 46)
    slam = cue(27, 46, 54, 72)
    rake = cue(52, 68, 73, 87)
    hit = beat("Hit", 0.011, 0.193, 0.304, 0.636)
    back = beat("Hit", 0.237, 0.521, 0.617, 0.948)
    cheer = beat("Victory", 0.049, 0.371, 0.602, 0.977)
    dip = beat("Victory", 0.163, 0.329, 0.416, 0.631)
    sink = beat("Yield", 0.039, 0.675)
    drop = beat("Yield", 0.333, 0.954)
    shift = V(
        (
            0.018 * sin(p)
            + 0.084 * walk * cos(p)
            + 0.064 * draw
            - 0.049 * slam
            - 0.096 * hit,
            0.012 * cos(p) + 0.069 * draw - 0.197 * slam + 0.079 * hit - 0.14 * sink,
            -0.019
            + 0.011 * sin(p)
            - 0.081 * walk
            - 0.039 * walk * cos(2 * p)
            - 0.066 * draw
            - 0.109 * slam
            - 0.078 * hit
            - 0.196 * sink,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.224 * cos(phase) * Y + 0.137 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, delta = solve(a, k, h, a + shift, target, F + 0.286 * s * X)
        key(f"Thigh.{s}", uq, delta)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
    turn = Q(
        Z,
        0.054 * sin(p)
        + 0.107 * walk * cos(p)
        - 0.232 * draw
        + 0.151 * slam
        - 0.093 * rake
        - 0.163 * hit
        + 0.112 * peer,
    ) @ Q(
        X,
        0.052 * cos(p)
        + 0.104 * walk
        - 0.152 * draw
        + 0.216 * slam
        - 0.148 * rake
        - 0.152 * hit
        + 0.139 * back
        + 0.378 * sink
        - 0.211 * cheer,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.113 * sin(p)
            + 0.182 * peer
            + 0.142 * draw
            - 0.187 * slam
            - 0.111 * back
            + 0.154 * cheer,
        )
        @ Q(
            X,
            0.051 * cos(2 * p)
            + 0.104 * draw
            - 0.131 * slam
            + 0.134 * hit
            - 0.104 * cheer
            + 0.129 * drop,
        ),
    )
    for j in range(14):
        a = tau * j / 14
        key(
            f"Tail.{j}",
            Q(
                radial(a + pi / 2),
                -0.117 + 0.067 * cos(p + j) - 0.331 * slam - 0.137 * hit - 0.146 * sink,
            )
            @ Q(X, 0.117 * sin(p + 0.309 * j) + 0.194 * walk * cos(p + j)),
        )
    for s, (a, k, h) in arms.items():
        pos = (
            h
            + V((0.086 * s, 0.112, 0.113)) * hit
            + V((0.051 * s, 0.174 * cos(p) * s, 0.114)) * walk
            + V((-0.218 * s, -0.139, 0.264)) * draw
            + V((0.146 * s, 0.182, 0.147)) * slam
            + V((0.032 * s, 0.006, 0.669)) * cheer
            + V((-0.086 * s, -0.091, -0.191)) * sink
        )
        rot = Q(X, -0.11 - 0.37 * draw - 0.87 * cheer + 0.213 * hit - 0.281 * sink)
        start = chest + turn @ (a - chest)
        uq, lq, delta = solve(a, k, h, start, pos, X * s * 0.726 + Y * 0.469 - Z * 0.54)
        key(f"Arm.{s}", turn.inverted() @ uq, turn.inverted() @ delta)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
    key(
        "Flare",
        Q(Z, (0.131 * sin(p) + 0.417 * draw + 0.313 * hit - 0.133 * drop) * (1 - slam))
        @ Q(
            X, (0.254 + 0.141 * cos(2 * p) - 0.331 * draw - 0.419 * cheer) * (1 - slam)
        ),
        V(
            (
                0.121 * sin(p),
                0.314 * draw + 0.117 * hit,
                0.073 * cos(2 * p) + 0.413 * draw + 0.101 * hit + 0.677 * cheer,
            )
        ).lerp(V((0, -0.926, 1.124)) - flare - shift, slam),
    )
    key("Jet", Q(), -shift)
    jetbone = rig.pose.bones["Jet"]
    jetbone.scale = (0.002 + 0.998 * cue(41, 46, 53, 63),) * 3
    jetbone.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
