"""Lintel Sow • Ribdoor Tenants. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake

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
    "Lintel Sow",
    bpy.data.armatures.new("Door warden"),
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
rng = random.Random(7721)
rand = rng.uniform


def pt(x, d, h):
    return x * X + d * F + h * Z


root = pt(0, 0, 0.839)
bones["Root"].head = root
bones["Root"].tail = root + 0.172 * Z
head = pt(0, 0.664, 0.964)
joint("Head", head, head + 0.151 * Z, "Root")
chin = head + 0.133 * F - 0.215 * Z
joint("Jaw", chin, chin + 0.164 * F, "Head")
joint("Tail", pt(0, -0.759, 0.986), pt(0, -0.987, 0.849), "Root")
legs = {}
for s in sides:
    c = pt(0.361 * s, 0.466, 0.9)
    joint(f"Hinge.{s}", c, c + 0.103 * Z, "Root")
    d = head + pt(s * 0.157, 0.111, 0.079)
    joint(f"Ear.{s}", d, d + 0.126 * Z, "Head")
    for j in sides:
        n = ("Fore" if j > 0 else "Hind") + f".{s}"
        a = pt(0.211 * s, 0.557 * j, 0.85)
        k = pt(0.237 * s, 0.6 if j > 0 else -0.739, 0.397)
        f = pt(0.243 * s, 0.578 * j, 0.096)
        legs[n] = (a, k, f, j, s)
        joint(n, a, k, "Root")
        joint(n + ".Calf", k, f, n)
        joint(n + ".Toe", f, f + 0.081 * F, n + ".Calf")
for i in range(3):
    c = pt((i - 1) * 0.242, -0.039, 0.191)
    joint(f"Piglet.{i}", c, c + 0.081 * Z, "Root")
    for s in sides:
        for k in sides:
            a = c + pt(0.047 * s, 0.097 * k, 0)
            joint(f"Trot.{i}.{s}.{k}", a, a - 0.173 * Z, f"Piglet.{i}")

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


def weight(w):
    return group(w) if isinstance(w, str) else w


def oval(p, x, y, z, m, w, *args):
    mesh.oval(p, x, y, z, m, weight(w), *args)


def tube(fn, r, w, m, *args):
    mesh.tube(fn, r, weight(w), m, *args)


H = "Head"
T = "Root"
pelt = mesh.front = finish("Sow bristle", (0.081, 0.049, 0.034), 0.018, 0.879)
bone = finish("Tusk ivory", (0.411, 0.296, 0.181), 0.137, 0.518)
iron = finish("Gate iron", (0.092, 0.073, 0.049), 0.663, 0.449)
coal = finish("Coal hoof", (0.023, 0.016, 0.013), 0.278, 0.433)
down = finish("Piglet down", (0.197, 0.103, 0.064), 0.011, 0.773)
eye = finish("Sow eye", (0.004, 0.003, 0.002), 0.323, 0.212)
gold = finish("Pin brass", (0.452, 0.264, 0.079), 0.712, 0.368)


def brush(o, e, w, m, r=0.006):
    tube(
        lambda t: o + t * e + 0.014 * Z * sin(pi * t),
        lambda t: r * (1 - 0.996 * t),
        w,
        m,
        5,
        4,
    )


def body(t, a):
    r = sin(t * pi) ** 0.369
    return pt(
        (0.362 + 0.024 * cos(t * tau)) * cos(a) * r,
        1.655 * t - 0.847,
        0.862 + 0.038 * t + (0.412 + 0.032 * cos(t * tau)) * r * sin(a),
    )


grid(53, 45, lambda t, v: (body(t, tau * v), group(T), (t, v)), pelt)
for i in range(1251):
    t = rand(0.024, 0.977)
    a = rand(-pi, pi)
    e = pt(0.044 * cos(a), -rand(0.067, 0.161), rand(0.006, 0.137) * sin(a) - 0.041)
    brush(body(t, a), e, T, [pelt, coal, pelt, down][i % 4])
for j in range(6):
    t = 0.123 + j * 0.124

    def rib(u):
        a = -0.341 + u * (pi + 0.682)
        return body(t, a) + pt(
            0.048 * cos(a), -0.16 * abs(cos(a)) + 0.032 * sin(7 * a), 0.063 * sin(a)
        )

    tube(rib, lambda u: 0.022 + 0.029 * sin(u * pi), T, bone, 39, 10)
    tube(lambda u: rib(u) + 0.034 * F, 0.006, T, down, 41, 5)
    for k in range(7):
        u = rand(0.121, 0.879)
        v = rib(u)
        oval(v, 0.044 * X, 0.045 * Y, 0.051 * Z, bone, T, 10, 8)
for s in sides:
    c = pt(0.361 * s, 0.466, 0.9)
    w = f"Hinge.{s}"
    for k in sides:
        arc(
            [
                c + 0.176 * k * Z,
                c + 0.162 * k * Z + 0.12 * Y,
                c + 0.081 * k * Z + 0.181 * Y,
            ],
            0.044,
            T,
            iron,
            7,
            4,
        )
        for j in range(3):
            oval(
                c + 0.034 * s * X + 0.159 * k * Z + j * 0.048 * Y,
                0.016 * X,
                0.018 * Y,
                0.018 * Z,
                gold,
                T,
                8,
                5,
            )
    arc([c - 0.204 * Z, c + 0.252 * Z], 0.031, w, gold)
    for j in range(4):
        q = c + (0.104 * j - 0.161) * Z
        arc([q, q + 0.097 * Z], 0.054, T, iron, 4, 10)
        ring(q, X * 0.054, Y * 0.054, 0.006, T, gold, 15)
    oval(c + 0.262 * Z, 0.048 * X, 0.048 * Y, 0.031 * Z, iron, w)
    for j in range(5):
        oval(
            pt(0.17 * s, -0.37 + j * 0.189, 0.508),
            X * 0.031,
            Y * 0.033,
            Z * 0.061,
            down,
            T,
            9,
            7,
        )
for n, (a, k, f, j, s) in legs.items():
    oval(a, 0.161 * X, 0.229 * Y, 0.287 * Z, pelt, n, 19, 14)

    def leg(t):
        if t < 0.5:
            return a.lerp(k, t * 2) - j * 0.084 * sin(2 * pi * t) * F
        return k.lerp(f, t * 2 - 1) + 0.021 * sin(2 * pi * t) * Y

    mesh.tube(
        leg,
        lambda t: 0.064 + 0.099 * (1 - t) ** 2,
        lambda t: mix(n, n + ".Calf", ease((t - 0.394) * 5)),
        pelt,
        25,
        16,
    )
    for r in sides:
        oval(
            f + pt(r * 0.04, 0.039, -0.045),
            0.041 * X,
            0.101 * Y,
            0.049 * Z,
            coal,
            n + ".Toe",
        )
    for i in range(67):
        t = rand(0.02, 0.599)
        z = rand(-pi, pi)
        v = pt(cos(z), sin(z), 0)
        brush(
            leg(t) + (0.064 + 0.099 * (1 - t) ** 2) * v,
            v * 0.029 - 0.102 * Z,
            n,
            down if i % 6 == 1 else pelt,
        )


def cheek(t, a):
    r = (0.274 - 0.179 * t) * sin(pi * t) ** 0.266
    return head + pt(
        r * cos(a), 0.707 * t - 0.153, 0.001 - 0.312 * t + 1.228 * r * sin(a)
    )


grid(38, 41, lambda t, v: (cheek(t, tau * v), group(H), (t, v)), pelt)
for i in range(989):
    t = rand(0.061, 0.879)
    a = rand(-pi, pi)
    brush(
        cheek(t, a),
        pt(0.042 * cos(a), -rand(0.074, 0.158), 0.058 * sin(a)),
        H,
        [coal, down, pelt, pelt][i % 4],
        0.0035,
    )
nose = head + pt(0, 0.532, -0.299)
oval(nose, 0.124 * X, 0.071 * Y, 0.093 * Z, down, H, 26, 16)
oval(chin + 0.186 * F - 0.103 * Z, 0.125 * X, 0.197 * Y, 0.072 * Z, pelt, "Jaw")
for s in sides:
    p = nose + pt(s * 0.051, 0.064, 0.004)
    oval(p, 0.023 * X, 0.011 * Y, 0.036 * Z, eye, H)
    ring(p, 0.026 * X, 0.039 * Z, 0.005, H, pelt)
    e = head + pt(s * 0.189, 0.167, -0.072)
    oval(e, 0.039 * X, 0.058 * Y, 0.038 * Z, coal, H)
    oval(e + pt(0.029 * s, 0.021, 0), 0.019 * X, 0.029 * Y, 0.023 * Z, gold, H)
    oval(e + pt(0.041 * s, 0.033, 0), 0.011 * X, 0.022 * Y, 0.017 * Z, eye, H)
    oval(e + pt(0.05 * s, 0.042, 0.006), 0.004 * X, 0.005 * Y, 0.005 * Z, bone, H, 7, 5)
    arc(
        [
            e + pt(0.034 * s, -0.059, 0.065),
            e + pt(0.041 * s, 0.031, 0.034),
            e + pt(-0.012 * s, 0.107, 0.012),
        ],
        0.016,
        H,
        pelt,
    )
    a = head + pt(s * 0.157, 0.111, 0.079)
    w = f"Ear.{s}"

    def ear(t, v):
        return a + pt(
            s * (0.181 * t + 0.123 * (v - 0.5) * sin(pi * t)),
            -0.073 * t + 0.044 * (2 * v - 1) ** 2,
            0.26 * t - 0.033 * v,
        )

    grid(18, 14, lambda t, v: (ear(t, v), group(w), (v, t)), down, s < 0)
    for k in (0, 1):
        tube(lambda t: ear(t, k), lambda t: 0.024 * (1 - 0.91 * t), w, pelt, 16)
    u = nose + pt(0.094 * s, -0.113, -0.064)
    arc(
        [
            u,
            u + pt(0.07 * s, 0.041, 0.06),
            u + pt(0.104 * s, 0.053, 0.163),
            u + pt(0.071 * s, 0.021, 0.226),
        ],
        lambda t: 0.045 * (1 - t**1.43),
        "Jaw",
        bone,
        27,
        11,
    )
    arc([u, u + 0.094 * Y + 0.039 * Z, u + 0.162 * Y + 0.099 * Z], 0.009, H, coal)
for i in range(3):
    w = f"Piglet.{i}"
    o = pt((i - 1) * 0.242, -0.039, 0.191)
    oval(o, 0.091 * X, 0.178 * Y, 0.087 * Z, down, w)
    oval(o + 0.141 * F, 0.072 * X, 0.077 * Y, 0.077 * Z, pelt, w)
    oval(o + 0.206 * F, 0.035 * X, 0.023 * Y, 0.026 * Z, down, w)
    for s in sides:
        oval(
            o + pt(0.048 * s, 0.193, 0.016),
            0.012 * X,
            0.009 * Y,
            0.009 * Z,
            eye,
            w,
            8,
            6,
        )
        oval(o + pt(0.047 * s, 0.143, 0.066), 0.023 * X, 0.011 * Y, 0.039 * Z, down, w)
        for k in sides:
            arc(
                [o + pt(0.047 * s, 0.097 * k, 0), o + pt(0.059 * s, 0.131 * k, -0.173)],
                0.016,
                f"Trot.{i}.{s}.{k}",
                pelt,
            )
tail = pt(0, -0.759, 0.986)
tube(
    lambda t: tail
    + pt(0.071 * sin(t * tau), -0.288 * t, -0.291 * t + 0.071 * sin(pi * t)),
    0.024,
    "Tail",
    pelt,
    22,
)
for s in sides:
    for i in range(147):
        t = rand(-1.14, 1.31)
        y = rand(0.101, 0.933)
        u = pt(0.211 * s, 0.557, 0.85) + pt(
            s * 0.161 * sin(y * pi) * cos(t),
            0.229 * cos(y * pi),
            0.287 * sin(y * pi) * sin(t),
        )
        brush(
            u,
            pt(0.038 * s, -0.051, -0.104),
            f"Fore.{s}",
            coal if i % 5 else down,
            0.005,
        )
    for i in range(17):
        u = nose + pt(s * 0.092, -rand(0.024, 0.142), rand(-0.041, 0.029))
        brush(u, pt(s * 0.113, -0.046, -0.036), H, bone, 0.0017)

mesh.finish("The empty arch")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    rear = beat("Attack", 0.021, 0.214, 0.261, 0.478)
    charge = beat("Attack", 0.283, 0.5, 0.501, 0.862)
    hit = beat("Hit", 0, 0.219, 0.33, 0.816)
    win = beat("Victory", 0.088, 0.478, 0.731, 0.954)
    fall = beat("Yield", 0.053, 0.946)
    pace = float(name == "Move")
    advance = 0.423 * charge - 0.138 * rear - 0.096 * hit
    shift = F * advance + Z * (
        0.016 * cos(p)
        + 0.029 * pace * cos(2 * p)
        - 0.107 * fall
        + 0.058 * rear
        - 0.054 * charge
    )
    key("Root", Q(Z, 0), shift)
    key(
        "Head",
        Q(
            X,
            0.062 * sin(p) - 0.369 * rear + 0.198 * charge + 0.496 * fall - 0.288 * win,
        )
        @ Q(Z, 0.084 * cos(p) + 0.184 * hit),
    )
    key(
        "Jaw",
        Q(X, 0.043 + 0.041 * sin(2 * p) + 0.341 * rear + 0.221 * win + 0.117 * charge),
    )
    key("Tail", Q(Z, 0.282 * sin(3 * p) + 0.33 * charge + 0.412 * hit))
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Z,
                s
                * (0.118 * sin(2 * p + s) + 0.43 * charge + 0.37 * hit + 0.281 * fall),
            ),
        )
        key(
            f"Hinge.{s}",
            Q(Z, s * 0.239 * cos(p)),
            Z * (0.011 * sin(p) + 0.166 * rear + 0.126 * win + 0.061 * hit),
        )
    for i in range(3):
        run = beat("Attack", 0.132 + i * 0.019, 0.481, 0.52, 0.866)
        q = sin(6 * p + i)
        key(
            f"Piglet.{i}",
            Q(Z, (i - 1) * (0.051 * sin(p) + 0.386 * run)),
            (i - 1) * X * 0.346 * min(1, run * 2.7)
            + F * (1.214 * run + 0.048 * sin(p + i))
            + Z * (-0.012 + 0.031 * (run + pace) * abs(q) - shift.z),
        )
        for s in sides:
            for k in sides:
                key(
                    f"Trot.{i}.{s}.{k}",
                    Q(X, s * k * q * (0.03 + 0.591 * run + 0.487 * pace)),
                )
    for n, (a, k, f, j, s) in legs.items():
        phase = p + (pi if s * j < 0 else 0)
        lift = max(0, sin(phase)) ** 2
        goal = (
            f
            + F * (advance * (0.92 if j > 0 else 0.497) - 0.194 * pace * cos(phase))
            + Z * (0.135 * pace * lift + 0.119 * rear * (j == 1))
        )
        up, down, slip = solve(a, k, f, a + shift, goal, j * F)
        key(n, up, slip)
        key(n + ".Calf", up.inverted() @ down)
        key(n + ".Toe", down.inverted() @ Q(X, 0.171 * pace * lift))


bake(rig, tuple(counts.values()), pose)
