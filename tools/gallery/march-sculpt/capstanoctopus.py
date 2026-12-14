"""Capstan Octopus • Veil Coast. Blender 4.3 -- model.glb."""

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
    "Capstan Octopus", bpy.data.armatures.new("Abyssal winding")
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
rng = random.Random(508014)
rand = rng.uniform
root = V((0.159, -0.121, 0.588))
bones["Root"].head = root
bones["Root"].tail = root + 0.173 * Z
head = V((-0.247, 0.144, 1.027))
joint("Head", head, head + 0.271 * Y, "Root")
joint("Winch", root, root + 0.216 * Z, "Root")
port = root + 0.064 * Z + 0.286 * F
joint("Hawse", port, port + 0.258 * F, "Winch")
arms = {}
for i in range(8):
    a = tau * i / 8 + 0.363
    p = head - 0.134 * Z + 0.097 * (cos(a) * X + sin(a) * Y)
    joint(f"Arm.{i}", p, p - 0.246 * Z, "Root")
    arms[i] = (a, p)
target = V((0, -2.422, 0.496))
joint("Bell", target, target + 0.083 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Sounding hide",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/sounding_chains/capstan-octopus-v1.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.512
shader.inputs["Specular IOR Level"].default_value = 0.277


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
W = group("Winch")
B = group("Root")
pink = finish("Coral", (0.288, 0.129, 0.103), 0.081, 0.436)
violet = finish("Ink sac", (0.087, 0.034, 0.091), 0.147, 0.331)
salt = finish("Salt", (0.489, 0.427, 0.324), 0.184, 0.699)
bronze = finish("Oxide", (0.179, 0.083, 0.037), 0.641, 0.541)
iron = finish("Iron", (0.083, 0.077, 0.074), 0.714, 0.371)
amber = finish("Amber", (0.538, 0.196, 0.039), 0.231, 0.257)
pupil = finish("Pupil", (0.009, 0.004, 0.007), 0.047, 0.113)
shine = finish("Glint", (0.853, 0.781, 0.642), 0.031, 0.143)
shader.inputs["Roughness"].default_value = 0.421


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


def radial(a, x=X, y=Y):
    return cos(a) * x + sin(a) * y


# Deep mantle, eyebrow ridges, iridescent horizontal pupils.
c = head + 0.263 * Y + 0.127 * Z - 0.074 * X
oval(c, 0.369 * X, 0.411 * Y, 0.394 * Z, panel, H, 34, 23, uv(132, 122))
oval(head, 0.316 * X, 0.249 * Y, 0.261 * Z, panel, H, 29, 17, uv(164, 192))
oval(head - 0.146 * Z, 0.307 * X, 0.288 * Y, 0.163 * Z, panel, B, 27, 16, uv(168, 229))
for s in sides:
    D = (0.714 * s * X + F).normalized()
    A = Z.cross(D)
    o = head + 0.251 * D + 0.109 * Z
    oval(o, 0.133 * A, 0.086 * D, 0.157 * Z, violet, H, 21, 14)
    oval(o + 0.063 * D, 0.091 * A, 0.054 * D, 0.097 * Z, amber, H, 23, 16)
    oval(o + 0.092 * D, 0.074 * A, 0.036 * D, 0.024 * Z, pupil, H, 21, 11)
    for k in sides:
        p = o + 0.111 * D + 0.041 * k * A
        arc([p, p + 0.029 * k * A + 0.037 * k * Z], 0.009, H, pupil)
    bead(o + 0.119 * D + 0.021 * A + 0.032 * Z, 0.009, H, shine)
    for k in sides:
        tube(
            lambda t: o
            + 0.061 * D
            + 0.117 * cos(t * pi) * A
            + 0.128 * sin(t * pi) * k * Z,
            lambda t: 0.023 + 0.013 * sin(t * pi),
            H,
            panel,
            19,
            8,
            lambda t, v: uv(158 + 14 * v, 141 + 12 * t),
        )
    ring(o + 0.084 * D, 0.105 * A, 0.109 * Z, 0.009, H, pink, 26, 6)
for j in range(136):
    a = rand(0, tau)
    t = rand(-0.619, 1.449)
    p = (
        c
        + 0.368 * cos(a) * cos(t) * X
        + 0.413 * sin(a) * cos(t) * Y
        + 0.391 * sin(t) * Z
    )
    r = rand(0.008, 0.034)
    bead(p, r, H, salt if a < 3.17 and j % 5 == 0 else violet)
    if j % 9 == 0:
        ring(p, r * X, r * Y, 0.006, H, bronze, 9, 4)


def cable(line, w, r, n):
    for i in range(n):
        u = i / n
        v = (i + 1) / n
        a = line(u)
        b = line(v)
        d = b - a
        x = d.orthogonal().normalized()
        y = d.cross(x).normalized()
        ring(
            a.lerp(b, 0.5),
            0.713 * d,
            0.431 * d.length * (x if i % 2 else y),
            r,
            w,
            bronze if i % 5 == 0 else iron,
            11,
            5,
        )


# The drum is a spiral of salt-eaten shell rather than a cylinder.
def shell(t, v):
    z, r = profile(
        [
            (-0.521, 0.361),
            (-0.441, 0.424),
            (-0.236, 0.237),
            (-0.063, 0.176),
            (0.244, 0.211),
            (0.327, 0.283),
            (0.371, 0.227),
            (0.579, 0.017),
        ],
        t,
    )
    a = tau * v
    return (
        root
        + (r + 0.031 * sin(11 * a + 3 * t) + 0.013 * sin(31 * a)) * radial(a)
        + (z + 0.014 * t * sin(5 * a)) * Z
    )


grid(
    23,
    54,
    lambda t, v: (shell(t, v), W, uv(255 + 13 * cos(tau * v), 459 - 228 * t)),
    salt,
)
for j in range(11):
    a = tau * j / 11
    tube(
        lambda t: shell(t * 0.416, j / 11),
        lambda t: 0.047 * (1 - 0.817 * t),
        W,
        bronze,
        11,
        7,
    )
    p = root - 0.513 * Z + 0.357 * radial(a)
    oval(p, 0.037 * X, 0.037 * Y, 0.0748 * Z, salt, W, 13, 8)
for t in [0.157, 0.371, 0.743, 0.812]:
    tube(lambda v: shell(t, v), 0.022, W, bronze, 33, 7)
tube(
    lambda t: root
    + (0.286 - 0.248 * t) * radial(tau * 4 * t)
    + (0.331 + 0.226 * t) * Z,
    0.026,
    W,
    salt,
    57,
    7,
)
for j in range(18):
    a = tau * j / 18
    p = root + 0.254 * radial(a) + 0.351 * Z
    bead(p, 0.024, W, bronze)
cable(
    lambda t: root + 0.251 * radial(tau * t * 2) + (-0.126 + 0.309 * t) * Z,
    W,
    0.014,
    34,
)
# Two opposed arms wind on different levels. The other six move in alternate pairs.
for i, (a, o) in arms.items():
    w = group(f"Arm.{i}")
    d = radial(a)
    e = radial(a + pi / 2)
    if i in (0, 6):
        s = 1 if i == 0 else -1
        h = root + 0.187 * s * Z
        curve = [o, o + 0.133 * Y + 0.087 * s * X, h - 0.311 * X + 0.171 * Y] + [
            h + 0.307 * radial(pi + s * t * 0.519) + 0.036 * sin(0.499 * t) * Z
            for t in range(10)
        ]
        w = lambda t: mix(f"Arm.{i}", "Winch", ease((t - 0.031) / 0.269))
        radius = lambda t: 0.117 - 0.067 * t - 0.038 * t**8
    else:
        end = o + 0.914 * d - 0.731 * Z
        curve = [
            o,
            o + 0.217 * d + (0.017 if sin(a) < 0 else 0.127) * Z,
            o + 0.571 * d + 0.161 * e - 0.162 * Z,
            o + 0.713 * d + 0.041 * e - 0.519 * Z,
            end,
            end + 0.061 * e + 0.074 * Z,
            end - 0.161 * d + 0.174 * e + 0.121 * Z,
        ]
        radius = lambda t: 0.133 - 0.117 * t

    def arm(t):
        return path(curve, t)

    tube(arm, radius, w, panel, 44, 14, lambda t, v: uv(127 + 29 * v, 314 + 77 * t))
    r = radius(1)
    oval(
        arm(1),
        1.01 * r * X,
        1.01 * r * Y,
        1.01 * r * Z,
        panel,
        w(1) if callable(w) else w,
        11,
        8,
        uv(131, 341),
    )
    for j in range(16):
        t = 0.113 + j * 0.054
        p = arm(t)
        axis = (arm(t + 0.01) - arm(t - 0.01)).normalized()
        out = (
            (p - root).normalized()
            if i in (0, 6)
            else (d + 0.716 * F - 0.481 * Z).normalized()
        )
        side = axis.cross(out).normalized()
        out = side.cross(axis).normalized()
        for s in sides:
            r = radius(t)
            q = p + r * (0.937 * out + 0.337 * s * side)
            ring(
                q,
                0.241 * r * side,
                0.289 * r * axis,
                0.084 * r,
                w(t) if callable(w) else w,
                pink,
                9,
                4,
            )
            oval(
                q - 0.043 * r * out,
                0.164 * r * side,
                0.183 * r * axis,
                0.057 * r * out,
                violet,
                w(t) if callable(w) else w,
                7,
                4,
            )
oval(root + 0.557 * Z, 0.047 * X, 0.047 * Y, 0.034 * Z, salt, W)

p = port + 0.729 * F
cable(
    lambda t: port + t * 0.729 * F + 0.056 * sin(pi * t) * Z, group("Hawse"), 0.016, 9
)
g = group("Bell")
oval(target, 0.079 * X, 0.119 * Y, 0.084 * Z, iron, g, 17, 12)
for i in [-1, 0, 1]:
    ring(target + 0.053 * i * F, 0.079 * X, 0.082 * Z, 0.011, g, bronze, 19, 6)
mesh.finish("Abyssal winding")
counts = dict(Idle=118, Move=61, Attack=104, Hit=31, Victory=116, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 104, b / 104, c / 104, d / 104)

    walk = float(name == "Move")
    sound = beat("Idle", 0.059, 0.24, 0.491, 0.887)
    wind = cue(3, 24, 33, 55)
    toss = cue(32, 54, 58, 87)
    haul = cue(58, 77, 86, 101)
    hit = beat("Hit", 0.019, 0.211, 0.317, 0.616)
    back = beat("Hit", 0.217, 0.447, 0.568, 0.937)
    lift = beat("Victory", 0.043, 0.311, 0.597, 0.965)
    dance = beat("Victory", 0.173, 0.449, 0.561, 0.779)
    settle = beat("Yield", 0.039, 0.661)
    sink = beat("Yield", 0.283, 0.949)
    shift = V(
        (
            0.056 * sin(p) + 0.119 * walk * cos(p) - 0.087 * hit,
            0.034 * cos(p) + 0.074 * wind + 0.117 * hit,
            0,
        )
    ).lerp(V((-0.159, -0.223, 0)), toss)
    turn = Q(
        Z,
        (0.087 * sin(p) + 0.203 * walk * cos(p) - 0.174 * hit - 0.219 * settle)
        * (1 - toss),
    )
    key("Root", turn, shift)
    key(
        "Head",
        Q(
            X,
            0.147 * sin(p)
            + 0.123 * walk
            - 0.217 * wind
            + 0.213 * toss
            - 0.221 * hit
            - 0.213 * lift
            + 0.433 * sink,
        )
        @ Q(
            Z,
            0.163 * cos(p)
            + 0.213 * sound
            + 0.244 * wind
            - 0.303 * toss
            + 0.137 * hit
            + 0.172 * dance,
        ),
        Z
        * (
            0.029 * cos(2 * p)
            + 0.077 * wind
            - 0.079 * hit
            + 0.123 * lift
            - 0.173 * settle
        ),
    )
    roll = Q(
        Z,
        (
            0.097 * sin(2 * p)
            - 0.179 * walk * cos(p)
            + 0.273 * wind
            - 0.186 * haul
            - 0.156 * hit
            + 0.243 * lift
            - 0.191 * settle
        )
        * (1 - toss),
    )
    key("Winch", roll)
    for i, (a, o) in arms.items():
        sign = 1 if i % 2 == 0 else -1
        twist = (
            0.083 * sin(p - 0.881 * i)
            + 0.197 * walk * cos(p + i)
            + 0.431 * wind
            - 0.284 * toss
            + 0.116 * haul
            + 0.174 * hit
            - 0.189 * back
            + 0.391 * dance
            + 0.223 * sink
        )
        key(
            f"Arm.{i}",
            Q(Z, sign * twist)
            @ Q(
                radial(a + pi / 2),
                -(
                    0.076
                    + 0.059 * sin(p + i)
                    + 0.084 * walk
                    + 0.141 * wind
                    + 0.116 * hit
                    + 0.194 * lift
                    + 0.076 * settle
                ),
            ),
        )
    anchor = root + shift + turn @ roll @ (port - root)
    goal = anchor + turn @ roll @ (
        0.729 * F + (0.061 * sin(2 * p) + 0.107 * hit - 0.131 * wind + 0.143 * lift) * Z
    )
    goal = goal.lerp(target, toss)
    aim = (goal - anchor).normalized()
    key("Hawse", (turn @ roll).inverted() @ F.rotation_difference(aim))
    link = rig.pose.bones["Hawse"]
    link.scale = (1, (goal - anchor).length / 0.729, 1)
    link.keyframe_insert("scale", frame=round(t * counts[name]))
    key(
        "Bell",
        turn.inverted() @ F.rotation_difference(aim),
        turn.inverted() @ (goal - root - shift) - (target - root),
    )


bake(rig, tuple(counts.values()), pose)
