"""Last Outrider • The last pest cart. Blender 4.3 -- model.glb."""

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
    "Last Outrider", bpy.data.armatures.new("Isochrone")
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
rng = random.Random(38903)
rand = rng.uniform
base = V((0, 0, 0))
body = V((0, 0.007, 1.243))
bones["Root"].head = base
bones["Root"].tail = Z
joint("Barrel", body, body + 0.441 * F, "Root")
joint("Saddle", body + 0.127 * Z, body + 0.594 * Z, "Barrel")
joint("Neck", body + 0.591 * F + 0.348 * Z, body + 0.761 * F + 0.441 * Z, "Saddle")
poll = body + 0.761 * F + 0.441 * Z
joint("Head", poll, poll + 0.366 * F, "Neck")
joint("Bell", poll + 0.121 * F, poll + 0.121 * F - 0.215 * Z, "Head")
croup = body + 0.625 * Y + 0.212 * Z
joint("Tail", croup, croup + 0.451 * Y, "Saddle")
legs = {}
for s in sides:
    for side in ("Fore", "Hind"):
        n = f"{side}.{s}"
        front = side == "Fore"
        a = V((s * 0.244, -0.517 if front else 0.546, 1.213))
        k = V((s * (0.256 if front else 0.362), -0.318 if front else 0.892, 0.623))
        h = V(
            (
                s * (0.209 if front else 0.421),
                (-0.804 if front else 0.598) + s * (0.224 if front else 0.197),
                0.146,
            )
        )
        legs[n] = a, k, h
        joint(n + ".Thigh", a, k, "Barrel")
        joint(n + ".Shin", k, h, n + ".Thigh")
        joint(n + ".Foot", h, h + 0.121 * F, n + ".Shin")
    p = body + V((s * 0.291, 0, 0.398))
    joint(f"Veil.{s}", p, p - Z * 0.581, "Saddle")
    joint(f"Stirrup.{s}", p + 0.153 * F, p + 0.153 * F - Z * 0.864, "Saddle")
for j in range(4):
    p = V((0, 0, 0.081 + 0.008 * j))
    joint(f"Clock.{j}", p, p + 0.148 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


# Bake dye, seams and patina into portable textures so the exported
# player keeps them in the Yard without any procedural shaders.
hide = mesh.front = finish("Pest hide", (0.037, 0.032, 0.034), 0.071, 0.474)
shadow = finish("Night coat", (0.018, 0.021, 0.032), 0.196, 0.619)
smoke = finish("Cannon smoke", (0.031, 0.044, 0.068), 0.072, 0.517)
smoke.use_nodes = True
smoke.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.191
smoke.blend_method = "BLEND"
hoof = finish("Spent hoof", (0.027, 0.029, 0.033), 0.352, 0.447)
brass = finish("Chime brass", (0.302, 0.195, 0.095), 0.709, 0.37)
wire = finish("Bell wire", (0.433, 0.309, 0.161), 0.663, 0.419)
hour = finish("Time scale", (0.681, 0.436, 0.211), 0.636, 0.312, 0.309)
dark = finish("Seat cord", (0.024, 0.016, 0.013), 0.139, 0.634)
brown = finish("Wrapped rein", (0.083, 0.051, 0.031), 0.124, 0.478)
patch = finish("Saddle stain", (0.104, 0.089, 0.078), 0.202, 0.681)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def skin(fn, w, m, n=17, k=25, rev=False):
    grid(n, k, lambda t, v: (fn(t, v), w, (t, v)), m, rev)


def rivets(fn, w, n=11, r=0.009):
    for i in range(n):
        bead(fn((i + 0.5) / n), r, w, brass)


def seam(fn, w, r=0.009, m=dark):
    tube(fn, r, w, m, 37, 7)


def patina(fn, w, n):
    for i in range(n):
        u, v = rand(0.023, 0.977), rand(0.031, 0.969)
        c = fn(u, v)
        a = fn(u + rand(0.004, 0.013), v) - c
        b = fn(u, v + rand(0.003, 0.008)) - c
        if a.length * b.length > 0.000009:
            oval(
                c,
                a,
                b,
                a.cross(b).normalized() * 0.0018,
                patch if i % 4 else dark,
                w,
                6,
                4,
            )


def chime(c, w, r):
    def cast(u, v):
        q = r * (1.17 - 0.75 * u + 0.23 * cos(u * 7))
        return c + V((q * cos(tau * v), q * sin(tau * v), r * (u * 2.03 - 1)))

    skin(cast, w, brass, 15, 23)
    for u in [0.052, 0.25, 0.697]:
        seam(lambda v: cast(u, v), w, r * 0.078, wire)
    ring(c + Z * r, X * r * 0.336, Z * r * 0.394, r * 0.08, w, brass, 16)
    bead(c - Z * r, r * 0.351, w, wire)


seat = group("Saddle")


# Hollow tree. Separate cantle and pommel with a deep, dished channel.
def tree(t, v):
    y = (t - 0.5) * 1.416
    x = (2 * v - 1) * (0.327 + 0.078 * cos(t * tau))
    z = (
        1.631
        + 0.33 * (2 * t - 1) ** 4
        + 0.136 * t**8
        - 1.243 * x * x
        - 0.079 * sin(v * pi) * sin(t * pi)
    )
    return V((x, y, z))


skin(tree, seat, hide, 51, 39)
skin(lambda t, v: tree(t, v) - Z * 0.119, seat, dark, 28, 27, True)
patina(tree, seat, 217)
for edge in (0, 1):
    for fn in (lambda t: tree(t, edge), lambda t: tree(edge, t)):
        skin(lambda t, v: fn(t) - Z * 0.119 * v, seat, brown, 34, 8)
        seam(fn, seat, 0.021, hide)
        seam(lambda t: fn(t) - Z * 0.063, seat, 0.007, brass)
        seam(lambda t: fn(t) - Z * 0.118, seat, 0.018, dark)
        rivets(lambda t: fn(t) - Z * 0.037, seat, 17)


# Cantle hoop is deliberately empty, so the horizon reads through the seat.
def hoop(t):
    a = pi * t
    return V((0.347 * cos(a), 0.685 + 0.068 * sin(a), 1.946 + 0.489 * sin(a)))


for i in [-1, 1]:
    seam(lambda t: hoop(t) + Y * i * 0.022, seat, 0.029, hide)
    seam(lambda t: hoop(t) + Y * i * 0.045, seat, 0.005, wire)
    rivets(lambda t: hoop(t) + Y * i * 0.047, seat, 23)
ring(hoop(0.5) + Z * 0.071, 0.051 * X, 0.069 * Z, 0.011, seat, brass)
arc([hoop(0.102), hoop(0.5) - Z * 0.14, hoop(0.898)], 0.021, seat, brown, 27)
bead(hoop(0.5) - Z * 0.141, 0.033, seat, wire)
for s in sides:
    w = group(f"Veil.{s}")

    def flap(t, v):
        y = (v - 0.5) * (1.431 - 0.236 * t)
        p = tree(y / 1.416 + 0.5, 1 if s > 0 else 0)
        x = s * (0.108 * sin(t * 2.151) + 0.024 * sin(31 * v + t * 3) * t)
        z = (
            -t * (0.61 + 0.283 * (1 - sin(pi * v)) + 0.042 * sin(v * 32))
            - 0.027 * sin(v * 137) * t**8
        )
        return p + V((x, 0.084 * t, z))

    skin(flap, w, hide, 25, 71, s < 0)
    patina(flap, w, 285)
    for v in (0.048, 0.247, 0.738, 0.946):
        seam(lambda t: flap(t, v), w, 0.024, brown)
        rivets(lambda t: flap(t, v) + 0.018 * s * X, w, 13)
    for t in [0.11, 0.168, 0.911, 0.958]:
        seam(lambda v: flap(t, v), w, 0.008, brass if t == 0.911 else dark)
    rivets(lambda v: flap(0.146, v), w, 21)
    for j in range(21):
        v = rand(0.061, 0.934)
        c = flap(0.966, v)
        r = rand(0.088, 0.283)
        arc(
            [c, c - r * 0.433 * Z + 0.027 * Y, c - r * Z - 0.015 * Y],
            lambda t: 0.019 * (1 - t * 0.89),
            w,
            brown if j % 4 == 0 else hide,
            13,
        )
        if j % 5 == 0:
            bead(c - r * Z - 0.015 * Y, 0.014, w, brass)
    w = group(f"Stirrup.{s}")
    o = V((0.518 * s, -0.15, 0.727))

    def leather(t):
        return tree(0.358, (s + 1) / 2).lerp(o + 0.112 * Z, t) + s * 0.081 * X * sin(
            pi * t
        )

    for dy in [-0.033, 0.033]:
        seam(lambda t: leather(t) + dy * Y, w, 0.024, brown)
        seam(lambda t: leather(t) + dy * Y + 0.022 * s * X, w, 0.005, wire)
        rivets(lambda t: leather(t) + dy * Y + 0.025 * s * X, w, 9, 0.007)
    ring(o + 0.151 * Z, 0.039 * Y, 0.047 * Z, 0.011, w, brass)
    arc(
        [
            o + V((0, y, z))
            for y, z in [
                (-0.118, -0.107),
                (-0.103, 0.028),
                (0, 0.131),
                (0.103, 0.028),
                (0.118, -0.107),
            ]
        ],
        0.019,
        w,
        brass,
        29,
    )
    arc([o - 0.118 * Y - 0.107 * Z, o + 0.118 * Y - 0.107 * Z], 0.031, w, dark)
    chime(
        tree(0.712, (s + 1) / 2) + 0.124 * s * X - 0.373 * Z, group(f"Veil.{s}"), 0.053
    )
# Two hollow, wrapped scrolls at the front and back of the tree.
for d, w in [(-1, group("Head")), (1, group("Tail"))]:

    def scroll(t, v):
        z = (1.835 if d == -1 else 1.557) - 0.201 * t + 0.072 * sin(t * pi)
        r = 0.213 - 0.119 * t + 0.043 * t**12
        return V(
            (r * sin(tau * v), d * (0.564 + 0.624 * t), z + r * 0.779 * cos(tau * v))
        )

    skin(scroll, w, hide, 29, 41, d < 0)
    for i in range(12):
        seam(lambda t: scroll(t, i / 12), w, 0.007, brown)
    for t in (0.102, 0.399, 0.426, 0.73, 0.94, 0.99):
        seam(lambda v: scroll(t, v), w, 0.012, brass if t != 0.426 else dark)
        rivets(lambda v: scroll(t, v), w, 12, 0.008)
    patina(scroll, w, 128)
    for j in range(7):
        c = scroll(1, (j + 2) / 12)
        arc(
            [c, c - Z * 0.121, c - Z * rand(0.238, 0.397) + Y * 0.052],
            lambda t: 0.013 - 0.009 * t,
            w,
            brown,
            11,
        )
for s in sides:

    def rein(t):
        return V(
            (
                s * (0.099 + 0.249 * t + 0.139 * sin(t * pi)),
                -1.057 + 0.811 * t,
                1.642 - 0.191 * t - 0.682 * sin(pi * t),
            )
        )

    for j in (-1, 1):

        def at(t):
            return rein(t) + j * 0.019 * Y

        tube(at, 0.012, lambda t: mix("Head", "Saddle", t), brown, 41)
    for i in range(13):
        t = i / 12
        bead(rein(t), 0.013, mix("Head", "Saddle", t), wire)
    c = poll + 0.233 * s * X + 0.049 * F
    arc([c, c - 0.296 * Z], 0.013, group("Bell"), dark)
    chime(c - 0.305 * Z, group("Bell"), 0.066)
# Punchwork on the saddle flaps, set in concentric guilloche.
for s in sides:
    w = group(f"Veil.{s}")
    p = V((s * 0.404, 0.183, 1.268))
    oval(p - 0.043 * s * X, 0.046 * X, 0.142 * Y, 0.152 * Z, hide, w, 29, 19)
    for r in [0.073, 0.097, 0.111]:
        ring(p, r * Y, r * Z, 0.0046, w, brass if r != 0.111 else brown, 29)
    for j in range(10):
        u = j * tau / 10
        axis = Z * cos(u) + Y * sin(u)
        lateral = Y * cos(u) - Z * sin(u)
        arc(
            [
                p + 0.009 * axis,
                p + 0.036 * axis + 0.016 * lateral,
                p + 0.062 * axis,
                p + 0.036 * axis - 0.016 * lateral,
                p + 0.009 * axis,
            ],
            0.0036,
            w,
            brass,
            13,
        )
        bead(p + 0.085 * axis, 0.007, w, wire)
    bead(p, 0.017, w, wire)
# Ferrules connect the cantle hoop to the tree.
for s in sides:
    anchor = hoop(0 if s > 0 else 1)
    c = anchor - Z * 0.041
    oval(c, 0.048 * X, 0.066 * Y, 0.103 * Z, brown, seat, 22, 15)
    for t in [-0.047, 0.047]:
        ring(c + t * Z, 0.046 * X, 0.063 * Y, 0.007, seat, brass)
    bead(c + s * 0.049 * X, 0.011, seat, wire)

# The horse ends at the top of the shadow. Ribs and leg muscles evaporate below the skirts.
barrel = group("Barrel")
oval(body - Z * 0.047, 0.307 * X, 0.753 * Y, 0.334 * Z, shadow, barrel, 31, 19)
for i in range(9):
    c = body + Y * (i - 4) * 0.135 - 0.071 * Z
    oval(
        c, 0.364 * X, 0.147 * Y, (0.372 - 0.009 * abs(i - 4)) * Z, smoke, barrel, 18, 12
    )
for name, (a, k, h) in legs.items():
    front = name.startswith("Fore")
    w = group(name + ".Thigh")
    d = (k - a).normalized()
    oval(a + 0.143 * d, 0.161 * X, 0.191 * Y, 0.312 * Z, shadow, w, 23, 18)
    pts = [
        a,
        a.lerp(k, 0.331) + (-0.079 if front else -0.137) * Y,
        a.lerp(k, 0.716) + 0.041 * Y,
        k,
        k.lerp(h, 0.317),
        k.lerp(h, 0.771) + 0.062 * Y,
        h,
    ]

    def weight(t):
        return mix(name + ".Thigh", name + ".Shin", ease((t - 0.402) / 0.196))

    def radius(t):
        return mesh.smooth([0.122, 0.146, 0.089, 0.071, 0.048, 0.051, 0.062], 6 * t)

    tube(lambda t: path(pts, t), radius, weight, shadow, 36, 19)
    for i in range(7):
        u = tau * i / 7

        def thread(t):
            q = u + 0.611 * sin(t * 16 + i)
            return path(pts, t) + (
                radius(t) + (0.013 + 0.024 * sin(t * 13 + i)) * sin(pi * t)
            ) * V((cos(q), sin(q), 0))

        tube(thread, lambda t: 0.002 + 0.018 * sin(pi * t), weight, smoke, 28, 7)
    oval(k, 0.076 * X, 0.079 * Y, 0.085 * Z, shadow, weight(0.5), 19, 11)
    w = group(name + ".Foot")
    oval(h, 0.063 * X, 0.078 * Y, 0.073 * Z, shadow, w, 17, 12)

    def shoe(t, v):
        a = tau * v
        r = 1 - 0.352 * t
        return h + V(
            (
                0.087 * r * sin(a),
                -0.125 * r * cos(a) - 0.061 + 0.043 * t,
                0.141 * t - 0.14511,
            )
        )

    skin(shoe, w, hoof, 12, 27)
    oval(h - 0.061 * Y - 0.13734 * Z, 0.086 * X, 0.123 * Y, 0.0078 * Z, hoof, w, 19, 8)
    for u in [0.087, 0.71]:
        seam(lambda v: shoe(u, v), w, 0.006, shadow)
    for i in range(7):
        tube(lambda t: shoe(0.06 + 0.922 * t, i / 7), 0.0028, w, smoke, 9)

# Four floating dials stay parallel to the road, even as the saddle rears.
for j in range(4):
    c = Z * (0.081 + 0.008 * j)
    r = 1.013 + j * 0.208
    w = group(f"Clock.{j}")
    ring(c, r * X, r * Y, 0.005, w, hour, 91, 6)
    for i in range(16):
        q = i * tau / 16
        d = V((cos(q), sin(q), 0))
        p = c + r * d
        size = 0.057 if i % 4 == 0 else 0.029
        oval(p, size * d, 0.011 * d.cross(Z), 0.012 * Z, hour, w, 7, 5)
        if i % 4 == 0:
            ring(p, 0.034 * d, 0.034 * d.cross(Z), 0.005, w, wire, 14, 5)

mesh.finish("Before the warning")

counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(2, 22, 29, 49)
    rise = cue(14, 32, 37, 49)
    cast = cue(37, 50, 50.01, 72)
    land = cue(52, 63, 67, 91)
    shimmer = cue(12, 49, 58, 83)
    hit = beat("Hit", 0.01, 0.214, 0.307, 0.793)
    recoil = beat("Hit", 0.251, 0.533, 0.579, 1)
    salute = beat("Victory", 0.039, 0.293, 0.514, 0.924)
    toss = beat("Victory", 0.287, 0.59, 0.662, 1)
    kneel = beat("Yield", 0.051, 0.888)
    bow = beat("Yield", 0.274, 0.989)
    breath = sin(p)
    # Four-beat collected canter. A loaded hoof has constant ground speed.
    shift = V(
        (
            0.017 * breath + 0.061 * step * cos(p) - 0.039 * gather + 0.064 * hit,
            0.013 * sin(p)
            - 0.091 * step
            + 0.152 * gather
            + 0.091 * rise
            - 0.444 * cast
            + 0.051 * land
            + 0.167 * hit
            + 0.122 * salute,
            -0.039
            + 0.018 * cos(p)
            - step * (0.057 + 0.044 * cos(2 * p))
            - 0.117 * gather
            + 0.263 * rise
            - 0.116 * cast
            - 0.134 * land
            - 0.137 * hit
            + 0.219 * salute
            - 0.301 * kneel,
        )
    )
    barrelQ = Q(
        Z,
        0.012 * breath
        + 0.071 * step * cos(p)
        - 0.117 * gather
        + 0.211 * hit
        - 0.114 * toss,
    ) @ Q(
        X,
        0.022 * cos(p)
        + 0.091 * step * sin(p)
        + 0.164 * gather
        - 0.459 * rise
        + 0.115 * cast
        + 0.111 * land
        - 0.138 * hit
        - 0.38 * salute
        + 0.214 * kneel,
    )
    key("Barrel", barrelQ, shift)
    key(
        "Saddle",
        Q(
            Y,
            0.026 * sin(p)
            - 0.068 * step * cos(p)
            + 0.094 * gather
            - 0.153 * hit
            - 0.171 * toss
            + 0.193 * kneel,
        )
        @ Q(
            X, 0.021 * breath + 0.066 * rise + 0.074 * cast - 0.114 * hit + 0.047 * bow
        ),
    )
    for i, (n, (a, k, h)) in enumerate(legs.items()):
        front = n.startswith("Fore")
        phase = (t + [0.042, 0.343, 0.61, 0.884][i]) % 1
        swing = max(0, (phase - 0.52) / 0.48)
        stride = 1 - phase / 0.26 if phase < 0.52 else -1 + 2 * ease(swing)
        dest = h + step * (F * 0.278 * stride + 0.271 * sin(pi * swing) ** 2 * Z)
        if front:
            left = i == 0
            dest += Z * (
                (0.497 if left else 0.746) * rise
                + (0.748 if left else 0.419) * salute
                + 0.067 * hit
            )
            dest += F * (
                (0.18 if left else -0.119) * rise + (0.197 if left else -0.122) * salute
            )
            dest += (
                V(
                    (
                        0.168 if left else -0.172,
                        -1.129 if left else -0.574,
                        0.739 if left else 0.437,
                    )
                )
                * cast
            )
        start = body + shift + barrelQ @ (a - body)
        upper, lower, slide = solve(
            a, k, h, start, dest, Y + X * (0.26 if i > 1 else -0.26)
        )
        key(n + ".Thigh", barrelQ.inverted() @ upper, barrelQ.inverted() @ slide)
        key(n + ".Shin", upper.inverted() @ lower)
        key(
            n + ".Foot",
            lower.inverted()
            @ Q(
                X,
                0.127 * step * sin(pi * swing) ** 2
                + (0.44 * rise - 0.598 * cast + 0.341 * salute if front else 0),
            ),
        )
    key(
        "Neck",
        Q(
            X,
            0.044 * breath
            + 0.177 * gather
            - 0.139 * rise
            + 0.123 * cast
            + 0.186 * hit
            - 0.132 * salute
            + 0.277 * bow,
        ),
    )
    key(
        "Head",
        Q(Z, 0.071 * sin(p) + 0.166 * gather - 0.151 * hit + 0.142 * toss)
        @ Q(
            X,
            0.043 * cos(p)
            + 0.087 * step * sin(p)
            - 0.144 * gather
            - 0.117 * cast
            + 0.099 * land
            + 0.189 * recoil
            - 0.171 * toss
            + 0.153 * bow,
        ),
    )
    key(
        "Bell",
        Q(
            X,
            0.088 * sin(2 * p)
            + 0.353 * step * sin(p)
            + 0.322 * rise
            - 0.533 * cast
            + 0.298 * land
            + 0.477 * hit
            - 0.333 * salute
            - 0.461 * bow,
        ),
    )
    key(
        "Tail",
        Q(Z, 0.147 * sin(p) + 0.217 * step * cos(p) + 0.162 * hit - 0.227 * salute)
        @ Q(
            X,
            0.063 * sin(2 * p)
            + 0.299 * cast
            - 0.148 * gather
            + 0.19 * hit
            + 0.169 * bow,
        ),
    )
    for s in sides:
        key(
            f"Veil.{s}",
            Q(
                Y,
                -s
                * (
                    0.077
                    + 0.043 * sin(p + s)
                    + 0.12 * step
                    + 0.161 * cast
                    + 0.184 * hit
                    + 0.21 * salute
                    + 0.181 * kneel
                ),
            )
            @ Q(X, 0.041 * cos(p) + 0.044 * gather + 0.147 * cast - 0.099 * land),
        )
        key(
            f"Stirrup.{s}",
            Q(
                Y,
                -s
                * (
                    0.068
                    + 0.044 * cos(p + s)
                    + 0.097 * step
                    + 0.064 * hit
                    + 0.149 * salute
                    + 0.212 * kneel
                ),
            )
            @ Q(
                X,
                0.061 * breath
                + 0.219 * step * sin(p)
                + 0.147 * rise
                + 0.363 * cast
                - 0.266 * land
                - 0.269 * hit
                + 0.193 * toss
                - 0.197 * bow,
            ),
        )
    for j in range(4):
        n = f"Clock.{j}"
        key(
            n,
            Q(
                Z,
                (-1) ** j
                * (p + 0.418 * gather - 0.384 * cast + 0.23 * hit + 0.394 * toss),
            ),
        )
        dial = rig.pose.bones[n]
        radius = (
            1
            + 0.019 * sin(p + j)
            - 0.324 * shimmer
            - 0.074 * hit
            + 0.124 * salute
            - 0.126 * bow
        )
        dial.scale = (radius, 1, radius)
        dial.keyframe_insert("scale", frame=round(counts[name] * t))


bake(rig, tuple(counts.values()), pose)
