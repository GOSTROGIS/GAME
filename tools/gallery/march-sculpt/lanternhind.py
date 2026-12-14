"""Lanternhind • Rushlight Browsers. Blender 4.3 -- model.glb."""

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
    "Lanternhind",
    bpy.data.armatures.new("Wicker coronet"),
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


root = pt(0, 0, 1.127)
bones["Root"].head = root
bones["Root"].tail = root + 0.17 * Z
neck = pt(0, 0.478, 1.297)
head = pt(0, 0.776, 1.994)
joint("Neck", neck, head, "Root")
joint("Head", head, head + 0.13 * Z, "Neck")
joint("Tail", pt(0, -0.676, 1.325), pt(0, -0.905, 1.164), "Root")
joint("Jaw", head - 0.041 * Z, head + 0.282 * F - 0.137 * Z, "Head")
legs = {}
lamps = {}
for s in sides:
    ear = head + pt(0.078 * s, -0.051, 0.066)
    joint(f"Ear.{s}", ear, ear + pt(s * 0.158, -0.089, 0.183), "Head")
    for j in range(3):
        o = head + pt(s * (0.344 + 0.214 * j), 0.344 - 0.361 * j, 0.546 - 0.158 * j)
        n = f"Lamp.{s}.{j}"
        lamps[n] = o
        joint(n, o, o - 0.214 * Z, "Head")
        joint(n + ".Light", o - 0.223 * Z, o - 0.121 * Z, n)
    for j in sides:
        n = ("Fore" if j > 0 else "Hind") + f".{s}"
        a = pt(s * 0.14, j * 0.456, 1.154)
        k = pt(s * 0.156, 0.513 if j > 0 else -0.687, 0.584)
        f = pt(s * 0.151, 0.481 if j > 0 else -0.544, 0.109)
        legs[n] = (a, k, f, j, s)
        joint(n, a, k, "Root")
        joint(n + ".Shin", k, f, n)
        joint(n + ".Hoof", f, f + 0.102 * F - 0.069 * Z, n + ".Shin")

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
winter = mesh.front = finish("Rushlight hide", (0.356, 0.286, 0.207), 0.048, 0.818)
milk = finish("Throat white", (0.661, 0.534, 0.396), 0.035, 0.713)
umber = finish("Deer velvet", (0.184, 0.104, 0.058), 0.057, 0.712)
hoof = finish("Cleft horn", (0.054, 0.034, 0.026), 0.14, 0.421)
amber = finish("Wet iris", (0.222, 0.077, 0.018), 0.36, 0.231)
eye = finish("Deep lashes", (0.011, 0.006, 0.004), 0.17, 0.237)
rose = finish("Inner shell", (0.353, 0.151, 0.084))
wire = finish("Bound rush", (0.19, 0.087, 0.027), 0.243, 0.537)
brass = finish("Tarnish", (0.494, 0.277, 0.078), 0.68, 0.332)
wick = finish("Tallow flame", (0.996, 0.31, 0.022), 0.035, 0.241, 5)


def flock(fn, d, count, r, m, w):
    for i in range(count):
        p = fn()
        e = d * rand(0.33, 1.09) + pt(
            rand(-0.017, 0.017), rand(-0.021, 0.021), rand(-0.013, 0.013)
        )
        tube(
            lambda t: p + t * e + 0.024 * Z * sin(pi * t),
            lambda t: r * (1 - 0.98 * t),
            w,
            m,
            5,
            4,
        )


# Rib cage, tuck and haunch run into a long, narrow throat.
def torso(t, a):
    h = 1.155 + 0.061 * cos(t * pi) + 0.025 * sin(2 * t * pi)
    r = sin(pi * t) ** 0.38
    return pt(
        (0.254 + 0.025 * cos(2 * pi * t)) * cos(a) * r,
        -0.765 + 1.452 * t,
        h
        + (0.305 + 0.049 * cos(2 * pi * t) + 0.052 * exp(-(((t - 0.733) / 0.142) ** 2)))
        * sin(a)
        * r,
    )


grid(48, 48, lambda t, v: (torso(t, tau * v), group(T), (t, v)), winter)
flock(
    lambda: torso(rand(0.08, 0.919), rand(-pi, pi)),
    0.091 * Y - 0.072 * Z,
    559,
    0.009,
    milk,
    T,
)


def throat(t, a):
    r = 0.207 - 0.119 * t + 0.013 * cos(t * 6)
    return (
        neck.lerp(head, t)
        + r * (cos(a) * X + 1.192 * sin(a) * F)
        - 0.041 * sin(t * pi) * F
    )


grid(24, 38, lambda t, v: (throat(t, tau * v), group("Neck"), (t, v)), winter)
flock(
    lambda: throat(rand(0.04, 0.948), rand(0.42, 2.68)),
    0.037 * F - 0.136 * Z,
    418,
    0.005,
    milk,
    "Neck",
)
flock(
    lambda: throat(rand(0.019, 0.945), rand(-2.146, -0.938)),
    0.052 * Y - 0.173 * Z,
    237,
    0.008,
    umber,
    "Neck",
)
tip = pt(0, -0.683, 1.312)
tube(
    lambda t: tip + t * pt(0, -0.26, -0.193) + 0.04 * sin(t * pi) * Z,
    lambda t: 0.064 * (1 - t * t),
    "Tail",
    milk,
)
flock(
    lambda: tip + pt(rand(-0.063, 0.063), -0.12, -0.065),
    pt(0, -0.21, -0.151),
    87,
    0.009,
    winter,
    "Tail",
)
for n, (a, k, f, j, s) in legs.items():
    h = n + ".Shin"
    foot = n + ".Hoof"
    oval(a - 0.023 * Z, 0.111 * X, 0.214 * Y, 0.294 * Z, winter, n, 20, 16)

    def leg(t):
        if t < 0.5:
            return a.lerp(k, 2 * t) + (0.031 if j > 0 else 0.128) * sin(t * tau) * F * (
                -j
            )
        return k.lerp(f, t * 2 - 1) + 0.028 * sin(t * tau) * F

    def width(t):
        return (
            0.029
            + 0.129 * (1 - t) ** 3
            + 0.018 * exp(-(((t - 0.5) / 0.061) ** 2))
            + 0.011 * exp(-(((t - 0.984) / 0.063) ** 2))
        )

    mesh.tube(leg, width, lambda t: mix(n, h, ease((t - 0.396) * 5.27)), winter, 40, 15)
    tube(
        lambda t: leg(0.493 + 0.507 * t),
        lambda t: width(0.493 + 0.507 * t) + 0.002,
        h,
        hoof,
        24,
        14,
    )
    for r in sides:
        tube(
            lambda t: leg(0.4 + 0.532 * t)
            + s * X * width(0.4 + 0.532 * t)
            + 0.015 * r * Y,
            0.005,
            h,
            umber,
            18,
        )
        oval(
            f + pt(r * 0.024, 0.036, -0.055),
            0.023 * X,
            0.082 * Y,
            0.053 * Z,
            hoof,
            foot,
        )
        arc(
            [f + pt(r * 0.012, 0.086, -0.022), f + pt(r * 0.012, 0.11, -0.083)],
            0.003,
            foot,
            eye,
        )
    for i in range(9):
        d = cos(i * tau / 9) * X + sin(i * tau / 9) * Y
        length = rand(0.063, 0.216)

        def drip(t):
            u = 0.512 + t * length
            return leg(u) + d * (width(u) + 0.0021)

        tube(drip, 0.006, h, milk)
        oval(drip(1), 0.009 * X, 0.009 * Y, 0.013 * Z, milk, h, 7, 6)


# A long tapered nasal bridge, pale eye rings and the dark tear ducts of a hind.
def muzzle(t, a):
    r = (0.152 - 0.072 * t) * sin(pi * t) ** 0.288
    return head + pt(
        r * cos(a), -0.119 + 0.519 * t, 0.027 - 0.182 * t + 1.13 * r * sin(a)
    )


grid(44, 42, lambda t, v: (muzzle(t, tau * v), group(H), (t, v)), winter)
nose = head + pt(0, 0.365, -0.117)
oval(nose, 0.067 * X, 0.046 * Y, 0.038 * Z, hoof, H, 28, 13)
oval(head + pt(0, 0.206, -0.151), 0.073 * X, 0.173 * F, 0.047 * Z, milk, "Jaw", 22, 14)
for s in sides:
    e = head + pt(0.112 * s, 0.084, 0.002)
    oval(e, X * 0.031, Y * 0.059, Z * 0.039, milk, H)
    oval(e + 0.021 * s * X, X * 0.018, Y * 0.032, Z * 0.021, eye, H)
    oval(e + pt(s * 0.035, 0.009, 0.002), X * 0.005, Y * 0.013, Z * 0.013, amber, H)
    oval(e + pt(s * 0.038, 0.012, 0.002), X * 0.004, Y * 0.011, Z * 0.005, eye, H)
    oval(
        e + pt(s * 0.041, 0.008, 0.007), X * 0.003, Y * 0.003, Z * 0.003, milk, H, 8, 5
    )
    for j in sides:
        tube(
            lambda t: e
            + pt(
                s * (0.021 + 0.019 * sin(pi * t)),
                0.049 - 0.089 * t,
                j * 0.022 * sin(pi * t) - 0.009 + 0.019 * t,
            ),
            lambda t: 0.002 + 0.004 * sin(pi * t),
            H,
            hoof,
            18,
        )
    for i in range(8):
        u = e + pt(0.032 * s, -i * 0.004, 0.02)
        bar = lambda t: u + t * pt(0.009 * s, -0.012, 0.012)
        tube(bar, lambda t: 0.0014 * (1 - t), H, eye, 4, 4)
    oval(nose + pt(0.042 * s, 0.031, 0.004), 0.014 * X, 0.011 * Y, 0.012 * Z, eye, H)
    arc(
        [
            nose + pt(0.039 * s, 0.017, -0.043),
            head + pt(0.087 * s, 0.254, -0.148),
            head + pt(0.102 * s, 0.168, -0.138),
        ],
        0.003,
        H,
        hoof,
    )
    ear = head + pt(0.078 * s, -0.051, 0.066)
    w = f"Ear.{s}"
    vec = pt(0.189 * s, -0.111, 0.212)
    b = pt(0.691 * s, 0, -0.649)

    def shell(t, v):
        return (
            ear
            + t * vec
            + 0.068
            * sin(pi * t) ** 0.754
            * ((v * 2 - 1) * b + F * (0.63 * (2 * v - 1) ** 2 - 0.163))
        )

    grid(24, 16, lambda t, v: (shell(t, v), group(w), (t, v)), rose, s < 0)
    for j in (0, 1):
        tube(lambda t: shell(t, j), lambda t: 0.011 - 0.009 * t, w, milk, 23)
    tube(
        lambda t: shell(t, 0.5) - 0.014 * F, lambda t: 0.041 * sin(pi * t), w, umber, 19
    )
# Woven headband rises into six independent lantern hooks.
for i in range(4):
    tube(
        lambda t: head
        + pt(
            0.138 * cos(tau * t),
            0.139 * sin(tau * t),
            0.068 + i * 0.014 + 0.009 * cos(12 * pi * t + i * pi),
        ),
        0.009,
        H,
        wire,
        78,
    )
for w, o in lamps.items():
    s = 1 if o.x > 0 else -1
    start = head + pt(0.113 * s, 0.011, 0.094)

    def bough(t):
        return start.lerp(o, t) + 0.236 * sin(pi * t) * Z

    for i in range(3):
        tube(
            lambda t: bough(t)
            + 0.009 * (X * cos(38 * t + 2.1 * i) + Y * sin(38 * t + 2.1 * i)),
            lambda t: 0.011 - 0.006 * t,
            H,
            wire if i else brass,
            57,
            5,
        )
    for t in (0.24, 0.393, 0.523):
        u = bough(t)
        arc(
            [u, u + 0.067 * Z + 0.042 * s * X, u + 0.118 * Z + 0.026 * s * X],
            lambda t: 0.011 - 0.01 * t,
            H,
            wire,
        )
    ring(o - 0.036 * Z, 0.032 * X, 0.041 * Z, 0.007, w, brass)
    for j in range(9):
        a = j * tau / 9
        d = cos(a) * X + sin(a) * Y
        tube(
            lambda t: o
            - (0.057 + 0.211 * t) * Z
            + d * (0.012 + 0.045 * sin(0.814 * pi * t)),
            0.004,
            w,
            wire,
            14,
            5,
        )
        arc(
            [
                o - 0.238 * Z + 0.051 * d,
                o - 0.306 * Z + 0.047 * d,
                o - rand(0.331, 0.407) * Z + 0.084 * d,
            ],
            0.004,
            w,
            brass,
            5,
            5,
        )
    for z, r in ((0.107, 0.042), (0.227, 0.054), (0.252, 0.043)):
        ring(o - z * Z, r * X, r * Y, 0.007, w, brass, 18)
    oval(o - 0.229 * Z, 0.045 * X, 0.045 * Y, 0.017 * Z, wire, w)
    tube(
        lambda t: o - (0.227 - 0.137 * t) * Z + 0.013 * sin(t * 6) * X,
        lambda t: 0.034 * (1 - t**1.721),
        w + ".Light",
        wick,
        16,
        10,
    )
for s in sides:
    e = head + pt(s * 0.112, 0.084, 0.002)
    arc(
        [
            e + pt(0.025 * s, 0.029, -0.009),
            e + pt(0.005 * s, 0.061, -0.018),
            e + pt(-0.024 * s, 0.153, -0.051),
        ],
        lambda t: 0.008 * (1 - t),
        H,
        umber,
        19,
    )
    for k in range(15):
        u = e + pt(s * rand(0.009, 0.031), rand(-0.041, 0.031), rand(0.023, 0.039))
        arc([u, u + pt(s * 0.003, -0.037, 0.022)], 0.0019, H, umber)
    for j in range(6):
        u = nose + pt(0.047 * s, -j * 0.009, -0.023)
        arc(
            [
                u,
                u + pt(s * 0.048, 0.019, -0.021),
                u + pt(s * rand(0.065, 0.11), 0.026, -0.047),
            ],
            0.00042,
            H,
            milk,
        )
    oval(nose + pt(s * 0.041, 0.033, 0.006), 0.014 * X, 0.012 * Y, 0.017 * Z, eye, H)
    arc(
        [
            head + pt(s * 0.108, -0.068, 0.094),
            head + pt(s * 0.138, -0.071, -0.071),
            head + pt(s * 0.108, -0.109, -0.182),
            head + pt(s * 0.092, -0.236, -0.501),
        ],
        0.014,
        "Neck",
        wire,
    )

mesh.finish("Six rushlights")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    scan = beat("Attack", 0.031, 0.187, 0.228, 0.487)
    swing = beat("Attack", 0.193, 0.349, 0.372, 0.51)
    rush = beat("Attack", 0.317, 0.51, 0.511, 0.876)
    hit = beat("Hit", 0, 0.226, 0.331, 0.807)
    proud = beat("Victory", 0.081, 0.412, 0.688, 0.985)
    fall = beat("Yield", 0.069, 0.895)
    pace = float(name == "Move")
    step = 0.268 * rush - 0.071 * hit
    shift = F * step + Z * (
        0.016 * cos(p)
        + 0.037 * pace * cos(2 * p)
        - 0.083 * rush
        - 0.447 * fall
        + 0.037 * proud
    )
    key("Root", Q(Z, 0), shift)
    key(
        "Neck",
        Q(X, 0.054 * sin(p) + 0.457 * rush - 0.156 * proud - 0.116 * hit + 0.663 * fall)
        @ Q(Z, 0.188 * scan + 0.141 * proud),
    )
    key(
        "Head",
        Q(Z, 0.068 * cos(p) + 0.293 * scan - 0.107 * hit)
        @ Q(X, -0.062 * sin(p) + 0.211 * rush + 0.262 * fall),
    )
    key(
        "Jaw",
        Q(X, 0.024 + 0.014 * cos(p * 2) + 0.194 * rush + 0.099 * proud + 0.127 * hit),
    )
    key(
        "Tail",
        Q(X, 0.136 * cos(p * 2) + 0.517 * hit + 0.192 * pace)
        @ Q(Z, 0.19 * sin(p) + 0.336 * proud),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Z,
                s * (0.106 * cos(2 * p + s) + 0.681 * scan + 0.38 * hit + 0.42 * fall),
            ),
        )
    for i, (n, o) in enumerate(lamps.items()):
        key(
            n,
            Q(
                X,
                0.126 * sin(2 * p + i)
                + 0.43 * swing
                - 0.703 * rush
                - 0.673 * fall
                + 0.116 * pace * sin(3 * p + i),
            )
            @ Q(Y, 0.143 * sin(p + i) + 0.466 * scan + 0.303 * hit),
        )
        key(n + ".Light", Q(Y, 0.188 * cos(5 * p + i)))
        b = rig.pose.bones[n + ".Light"]
        b.scale = V((1, 1, 1)) * (
            1 + 0.117 * cos(4 * p + i) + 1.261 * rush - 0.799 * fall
        )
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for n, (a, k, f, j, s) in legs.items():
        phase = p + (pi if s * j < 0 else 0)
        lift = max(0, sin(phase))
        goal = (
            f
            + F
            * (
                step * (1 if j > 0 else 0.229)
                - 0.237 * pace * cos(phase)
                + 0.196 * j * fall
            )
            + Z * (0.159 * pace * lift**2 + 0.093 * scan * (s == j == 1))
        )
        up, down, slip = solve(a, k, f, a + shift, goal, j * F)
        key(n, up, slip)
        key(n + ".Shin", up.inverted() @ down)
        key(n + ".Hoof", down.inverted() @ Q(X, 0.312 * pace * lift**2))


bake(rig, tuple(counts.values()), pose)
