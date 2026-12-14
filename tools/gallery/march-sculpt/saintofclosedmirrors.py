"""Saint of Closed Mirrors • An unreflected sky. Blender 4.3 -- model.glb."""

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
    "Saint of Closed Mirrors",
    bpy.data.armatures.new("Salt Waste Frontier"),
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
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.779))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
for s in sides:
    hip = V((s * 0.315, 0, 1.05))
    knee = V((s * 0.376, -0.051, 0.578))
    ankle = V((s * 0.432, 0.021 + s * 0.122, 0.154))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
center = head
chin = center + F * 0.272 - Z * 0.566
joint("Jaw", chin - 0.128 * X, chin + 0.076 * X, "Head")
joint("Halo", center, center + 0.145 * Z, "Head")
for s in sides:
    p = center + F * 0.236 + X * 0.593 * s + Z * (0.114 * s)
    joint(f"Mirror.{s}", p, p + s * X * 0.227, "Head")
    joint(f"Ray.{s}", p, p + F * 0.103, "Head")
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


def rod(a, b, r, w, m, k=10):
    tube(lambda t: a.lerp(b, t), r, w, m, 2, k)


def rim(c, x, y, r, w, m, k=22):
    tube(lambda t: c + x * cos(t * tau) + y * sin(t * tau), r, w, m, k, 6)


salt = mesh.front = finish("Salt crust", (0.43, 0.364, 0.274), 0.19, 0.65)
glass = finish("Smoked glass", (0.062, 0.108, 0.144), 0.729, 0.224)
metal = finish("Tarnished mounts", (0.207, 0.123, 0.059), 0.76, 0.422)
silver = finish("White glint", (0.615, 0.711, 0.787), 0.58, 0.282)
shadow = finish("Dark backing", (0.022, 0.023, 0.026), 0.56, 0.357)
haze = finish("Lost horizon", (0.127, 0.541, 0.974), 0.29, 0.31, 2.271)
chip = finish("Gypsum", (0.641, 0.589, 0.523), 0.147, 0.529)
rock = finish("Concretion", (0.126, 0.111, 0.101), 0.27, 0.732)


def nugget(c, r, w, m):
    oval(c, X * r, Y * r, Z * r, m, w, 7, 4)


def spike(c, n, w, len_, width):
    d = n.normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)
    a = rand(-0.37, 0.37)

    def cut(u, v):
        return (
            c
            + len_ * d * u
            + width * (x * cos(tau * v + a) + y * sin(tau * v + a)) * (1 - u**3)
        )

    start = len(mesh.faces)
    grid(3, 5, lambda u, v: (cut(u, v), w, (u, v)), chip if rand(0, 1) > 0.64 else salt)
    mesh.flat.update(range(start, len(mesh.faces)))


def crust(fn, w, uplift):
    for i in range(25):
        t = i / 24
        b = fn(t)
        nugget(b, rand(0.009, 0.026), w, rock if i % 4 == 0 else salt)
        if i % 2 == 0:
            spike(
                b,
                uplift + V((rand(-0.4, 0.4), rand(-0.31, 0.31), rand(-0.093, 0.163))),
                w,
                rand(0.021, 0.072),
                rand(0.013, 0.026),
            )


def pane(fn, w, m):
    grid(4, 4, lambda u, v: (fn(u, v), w, (u, v)), m)
    for t in (0, 1):
        tube(lambda u: fn(u, t), 0.005, w, metal, 5, 5)
        tube(lambda v: fn(t, v), 0.005, w, metal, 5, 5)
        nugget(fn(t, 1), 0.009, w, salt)
    if m == glass:
        rod(fn(0.11, 0.19), fn(0.31, 0.457), 0.002, w, silver, 4)


for s, (a, k, h) in legs.items():
    for start, end, segment in ((a, k, "Thigh"), (k, h, "Shin")):
        w = group(f"{segment}.{s}")
        z = (end - start).normalized()
        x = F.cross(z).normalized()
        y = z.cross(x)
        oval(start, X * 0.159, Y * 0.161, Z * 0.163, rock, w)

        def leg(u, v):
            r = 0.155 + 0.022 * cos(6 * u) + 0.022 * sin(5 * u + 21 * v)
            return start.lerp(end, u) + r * (x * cos(tau * v) + y * sin(tau * v))

        grid(28, 30, lambda u, v: (leg(u, v), w, (u, v)), rock)
        for j in range(4):
            for i in range(9):
                pane(
                    lambda u, v: leg((j + u) / 4, (i + v) / 9),
                    w,
                    glass if (i + j) % 3 else shadow,
                )
            crust(lambda v: leg((j + 0.39) / 4, v), w, -Z)
        for i in range(4):
            tube(lambda u: leg(u, i * 0.25), 0.01, w, salt, 17)
    w = group(f"Foot.{s}")

    def base(u, v):
        a = tau * v
        r = 1 - 0.47 * u
        return (
            h
            + F * (0.119 + r * 0.332 * sin(a) - 0.083 * u)
            + X * 0.208 * cos(a) * r
            + Z * (0.00037 + 0.247 * u - h.z)
        )

    grid(14, 32, lambda u, v: (base(u, v), w, (u, v)), rock, True)
    for j in range(3):
        for i in range(11):
            pane(
                lambda u, v: base((j + u * 0.806 + 0.132) / 3, (i + v) / 11),
                w,
                glass if j == 1 else shadow,
            )
        crust(lambda v: base((j + 0.36) / 3, v), w, Z)
    oval(h, X * 0.158, Y * 0.186, Z * 0.141, rock, w)
# Three concentric rows on each face overlap a continuous toroidal foundation.
w = group("Head")


def arch(t, v):
    a, b = t * tau, v * tau
    d = 0.204 + 0.013 * cos(17 * a) + 0.014 * sin(31 * a + 4 * b)
    return (
        center
        + X * (0.542 + d * cos(b)) * sin(a)
        + Z * (0.587 + d * cos(b)) * cos(a)
        + F * (0.214 + 0.013 * cos(a * 18)) * sin(b)
    )


grid(80, 30, lambda u, v: (arch(u, v), w, (u, v)), rock)
for i in range(30):
    for j in range(10):
        pane(
            lambda u, v: arch((i + u) / 30, (j + v) / 10),
            w,
            glass if (j + i) % 6 or j == 0 else shadow,
        )
    for j in range(2):
        p = arch(i / 30, 0.048 * j)
        n = (p - center).normalized()
        spike(p - n * 0.018, n, w, rand(0.054, 0.185), rand(0.034, 0.074))
    for j in (0, 5, 10):
        for k in range(5):
            p = arch((i + k / 5) / 30, (j + rand(-0.44, 0.44)) / 10)
            nugget(p, rand(0.009, 0.041), w, chip if k == 2 else salt)
for j in range(8):
    a = j / 8
    tube(lambda u: arch(a, u), 0.014, w, salt, 32)
for i in range(14):
    a = i / 14
    p = arch(a, 0.508)
    spike(p, (center - p), group("Halo"), 0.076 if not i else 0.133, 0.032)
    nugget(p, 0.026, group("Halo"), metal)
# The central aperture is hollow even at impact. Only the shutters show a horizon.
for j in (-1, 0, 1):
    s = j or 1
    p = center + F * 0.236 + X * 0.593 * s + Z * (0.114 * s) if j else chin - 0.128 * X
    w = group(f"Mirror.{s}" if j else "Jaw")
    c = p + s * X * 0.132
    anchor = group("Head")
    rod(p - Z * 0.126, p + Z * 0.126, 0.021, anchor, metal)
    rod(p - Y * 0.015, p + Y * 0.165, 0.026, anchor, metal)
    for k in range(7):
        rim(
            p + Z * (k - 3) * 0.037,
            X * 0.024,
            Y * 0.024,
            0.006,
            w if k % 2 else anchor,
            metal,
        )
    oval(c, X * 0.138, Y * 0.018, Z * 0.173, glass, w, 28, 12)
    for scale, m in [(1, metal), (0.914, salt), (0.864, metal)]:
        rim(c, X * 0.138 * scale, Z * 0.173 * scale, 0.009, w, m, 32)
    for k in range(12):
        a = k * tau / 12
        nugget(c + X * 0.134 * sin(a) + Z * 0.167 * cos(a) + F * 0.011, 0.01, w, metal)
    rim(c + s * X * 0.154, X * 0.036, Z * 0.047, 0.007, w, metal)
    for k in range(4):
        rod(
            c + F * 0.017 + X * (0.019 * k - 0.102) + Z * 0.016,
            c + F * 0.017 + X * (0.019 * k - 0.033) + Z * 0.112,
            0.002,
            w,
            silver,
        )
    for k in range(9):
        x = 0.021 * (k - 4)
        rod(
            c + Y * 0.018 + X * x,
            c + Y * 0.018 + X * x + Z * rand(0.016, 0.094),
            0.007,
            w,
            haze,
        )
    if j:
        q = group(f"Ray.{s}")
        for k in range(4):
            rod(
                p + Z * (k - 2) * 0.029,
                p + Z * (k - 2) * 0.029 + F * (0.081 + 0.023 * k),
                0.004,
                q,
                haze,
            )
mesh.finish("The shut gates")
counts = dict(Idle=126, Move=68, Attack=100, Hit=32, Victory=124, Yield=96)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 100, b / 100, c / 100, d / 100)

    step = float(name == "Move")
    brace = cue(1, 21, 32, 52)
    lift = cue(4, 31, 40, 54)
    show = cue(39, 54, 60, 88)
    settle = cue(57, 70, 83, 98)
    hit = beat("Hit", 0, 0.264, 0.281, 0.814)
    back = beat("Hit", 0.291, 0.619, 0.64, 1)
    salute = beat("Victory", 0.035, 0.387, 0.623, 0.943)
    search = beat("Victory", 0.303, 0.523, 0.725, 0.98)
    kneel = beat("Yield", 0.038, 0.894)
    bow = beat("Yield", 0.31, 0.96)
    breath = sin(p)
    offset = V(
        (
            0.01 * breath
            + 0.044 * step * cos(p)
            - 0.073 * brace
            + 0.047 * show
            - 0.083 * hit,
            -0.012 * breath + 0.053 * brace - 0.128 * show + 0.071 * hit,
            -0.018
            - 0.011 * breath
            - 0.056 * step
            - 0.021 * step * cos(p * 2)
            - 0.061 * brace
            - 0.052 * show
            - 0.081 * hit
            - 0.159 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.141 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    turn = Q(
        Z,
        0.049 * breath
        + 0.167 * step * sin(p)
        + -0.081 * brace
        + 0.002 * show
        + 0.227 * hit
        - 0.213 * search,
    ) @ Q(
        X,
        0.023 * breath
        + 0.103 * step
        - 0.101 * lift
        + 0.174 * show
        - 0.221 * hit
        + 0.163 * back
        + 0.181 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Y,
            0.067 * breath
            + 0.122 * step * sin(p)
            + 0.244 * brace
            + 0.156 * hit
            - 0.235 * search
            + 0.338 * bow,
        )
        @ Q(
            Z,
            -0.098 * breath
            - 0.141 * step
            + 0.095 * lift
            - 0.341 * salute
            + 0.214 * hit,
        ),
    )
    key(
        "Halo",
        Q(
            Y,
            0.191 * sin(p)
            + 0.292 * step * cos(p)
            + 1.69 * lift
            + tau * show
            + 2.02 * salute
            - 0.78 * hit
            - 0.889 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            Z,
            -0.288
            - 0.149 * breath
            - 0.233 * step
            - 0.584 * brace
            - 2.248 * show
            - 0.88 * salute
            - 0.341 * hit
            + 0.119 * bow,
        ),
    )
    for s in sides:
        key(
            f"Mirror.{s}",
            Q(
                Z,
                -s
                * (
                    0.284
                    + 0.201 * cos(p + s)
                    + 0.196 * step
                    + 0.654 * lift
                    + 2.424 * show
                    + 0.421 * hit
                    + 1.826 * salute
                    - 0.168 * bow
                ),
            ),
        )
        key(
            f"Ray.{s}",
            Q(
                Z,
                s
                * (
                    0.193 * breath
                    + 0.251 * step
                    - 0.93 * brace
                    - 1.146 * show
                    + 0.244 * hit
                    + 0.883 * search
                    + 0.62 * bow
                ),
            ),
        )


bake(rig, tuple(counts.values()), pose)
