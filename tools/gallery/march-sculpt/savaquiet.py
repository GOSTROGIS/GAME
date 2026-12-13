"""Sava Quiet • Auditor of the Thirteenth Rest. Blender 4.3 -- model.glb."""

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
    "Sava Quiet", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(71313)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.952))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.191, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.234, 0, 1.656))
    elbow = V((s * 0.346, -0.062, 1.296))
    wrist = V((-0.353, -0.334, 1.539)) if s < 0 else V((0.422, -0.194, 1.016))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
joint("Dissent", V((0, -0.192, 1.18)), V((0, -0.275, 0.54)), "Root")
# Local palm coordinates. Every finger hinges at a knuckle.
palms = {}
for s in sides:
    h = arms[s][2]
    long = V((0.182, -0.15, 0.972) if s < 0 else (0.598, -0.555, -0.579)).normalized()
    wide = (X - long * X.dot(long)).normalized()
    palm = wide.cross(long)
    if s > 0:
        palm.negate()
    palms[s] = wide, long, palm
    for i in range(5):
        base = (
            h
            + long * (0.039 if i == 4 else 0.096 - 0.008 * max(i - 1, 0))
            + wide * ((i - 1.5) * 0.024 if i < 4 else s * 0.035)
        )
        joint(f"Sign{s}_{i}", base, base + long * 0.056, f"Hand.{s}")
# Seven high petitions and six lower ballots, each with its own joint.
ballots = []
a, k, h = arms[1]
for tier, (start, end, n) in enumerate([(a, k, 7), (k, h, 6)]):
    down = (end - start).normalized()
    front = (F - down * F.dot(down)).normalized()
    side = down.cross(front)
    for j in range(n):
        theta = (-1.79 if tier else -1.596) + (0.62 if tier else 0.546) * j
        radial = front * cos(theta) + side * sin(theta)
        tangent = down.cross(radial)
        anchor = start.lerp(end, 0.415 if not tier else 0.403) + radial * (
            0.117 if not tier else 0.098
        )
        i = len(ballots)
        joint(
            f"Ballot{i}", anchor, anchor + 0.08 * down, "Forearm.1" if tier else "Arm.1"
        )
        ballots.append((anchor, down, radial, tangent, tier))

mesh.sculpt()
panel = mesh.front = paint(
    "The unspoken vote",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-sava_quiet_thirteenth_auditor.webp",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.79
shader.inputs["Specular IOR Level"].default_value = 0.206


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


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Harbour ice", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 656, 1 - y / 1000)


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


skin = finish("Soot shadow", (0.312, 0.154, 0.102))
blush = finish("Warm ochre", (0.213, 0.093, 0.067))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Charcoal", (0.034, 0.027, 0.024))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000491


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 2, -136, 1),
    (-272, 63, -113, 97),
    (-244, 104, -68, 161),
    (-204, 135, -42, 178),
    (-172, 147, -22, 187),
    (-127, 154, -8, 199),
    (-64, 174, -2, 208),
    (-34, 178, 3, 215),
    (0, 173, 13, 211),
    (73, 174, 15, 210),
    (127, 169, 19, 212),
    (177, 155, 22, 196),
    (225, 136, 24, 163),
    (262, 89, 28, 103),
    (283, 1, 28, 1),
]


def section(z):
    for i in range(len(profiles) - 1):
        if z <= profiles[i + 1][0]:
            u = (z - profiles[i][0]) / (profiles[i + 1][0] - profiles[i][0])
            return [
                spline(values, (i + u) / (len(profiles) - 1))
                for values in zip(*profiles)
            ][1:]
    return profiles[-1][1:]


def g(x, z, w, h):
    return exp(-((x / w) ** 2 + (z / h) ** 2))


def feature(x, z):
    side = x / 174
    x = abs(x)
    # Ridge of the nose and two wings framing a dark septum
    nose = (
        32 * g(x, z - 8, 20, 74) + 46 * g(x, z + 42, 21, 44) + 43 * g(x, z + 69, 28, 21)
    )
    nose += 22 * g(x - 26, z + 77, 15, 16) + 12 * g(x, z + 87, 12, 17)
    cheek = 25 * g(x - 113, z + 45, 54, 42) - 17 * g(x - 114, z + 128, 29, 47)
    socket = (
        -19 * g(x - 87, z, 41, 27)
        + 19 * g(x - 91, z - 46, 55, 22)
        + 7 * g(x - 21, z - 14, 21, 29)
    )
    socket += 10 * g(x - 92, z, 24, 13) - 2 * g(
        x - 84, z + 22 + 0.002 * (x - 81) ** 2, 36, 5
    )
    lips = (
        19 * g(x, z + 149, 67, 48)
        + 11 * g(x - 19, z + 134, 29, 11)
        + 13 * g(x, z + 164, 39, 9)
    )
    lips += 3 * g(x - 11, z + 112, 6, 18) - 4 * g(
        x - 63 + 0.44 * (z + 137), z + 133, 8, 43
    )
    chin = 14 * g(x, z + 234, 62, 34) + 6 * g(x - 126, z + 206, 36, 21)
    return -(nose + socket + cheek + lips + chin) + 2 * side * sin(z * 0.07)


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


def skull(u, v):
    z = u * 564 - 281
    a = tau * v - 0.68 * sin(tau * v)
    w, y, d = section(z)
    x = w * sin(a)
    return pt(
        x,
        y
        - d * cos(a) * max(0.00001, abs(cos(a))) ** (-0.214)
        + feature(x, z) * ease((cos(a) - 0.18) / 0.58),
        z,
    )


# Correct for the cheek turning away from camera in the painting.
def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    q = 307 + 0.197 * abs(x) + 0.095 * y + 2 * g(x, z + 134, 23, 68)
    return p, H, uv(min(354, q), max(13, min(119, 60 - 0.219 * z - 0.021 * abs(x))))


grid(138, 146, portrait, panel)
for s in sides:
    ear = pt(s * 178, 6, -72)
    oval(ear, 0.014 * X, 0.013 * Y, 0.037 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.029, 0.0041, H, skin)
    oval(ear + s * 0.016 * X - Y * 0.007, 0.004 * X, 0.006 * Y, 0.013 * Z, fold, H)

    # Recess opaque eyelids into the brow, sample highlight separately.
    def lid(u, k):
        return facepos(
            s * (44 + 82 * u), -3 + 10 * u + k * (14 if k > 0 else 8) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.377, 0.277, 0.218)), s > 0)
    for k in [-1, 1]:
        tube(
            lambda u: lid(u, k),
            lambda u: (0.0016 if k > 0 else 0.00091) * sin(pi * u) ** 0.55,
            H,
            sable if k > 0 else blush,
            25,
            6,
        )
        arc(
            [lid(t, k) + k * Z * 0.003 - Y * 0.0007 for t in [0, 0.25, 0.55, 0.81, 1]],
            lambda u: 0.0015 * sin(pi * u),
            H,
            skin if k > 0 else blush,
            23,
            6,
        )
    center = cornea(0.494, 0.628)[0] + F * 0.00045
    oval(center, X * 0.00622, Y * 0.0025, Z * 0.00612, eye, H, 21, 9)
    oval(center + F * 0.0019, X * 0.00401, Y * 0.0014, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00078, H, pearl)
    for i in range(22):
        x = 31 + 4.24 * i
        z = 46 + 14 * sin(pi * i / 22) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00041 * (1 - u),
            H,
            hair,
            6,
            4,
        )
    arc(
        [facepos(s * x, z, 1) for x, z in [(11, -84), (21, -78), (32, -81)]],
        lambda t: 0.00127 * sin(pi * t),
        H,
        fold,
        13,
        6,
    )
tube(
    lambda u: facepos(123 * u - 61.5, -145 + 3 * sin(3 * pi * u), 1.52),
    lambda u: 0.00153 * sin(pi * u),
    H,
    fold,
    37,
    6,
)

ash = finish("Pewter hair", (0.127, 0.113, 0.104))
steel = finish("Silver wire", (0.269, 0.246, 0.219))


def wave(t, v):
    a = tau * v
    phi = (0.939 + 1.497 * (1 - cos(a)) * 0.5 + 0.031 * sin(5 * a)) * (1 - t)
    return (
        head
        + V(
            (
                0.099 * sin(a) * sin(phi),
                0.022 - 0.129 * cos(a) * sin(phi),
                0.149 * cos(phi),
            )
        )
        + Z * 0.0028 * sin(27 * a + 5 * t)
    )


grid(33, 86, lambda t, v: (wave(t, v), H, (t, v)), hair)
bun = head + V((0.003, 0.126, 0.014))
oval(bun, 0.086 * X, 0.083 * Y, 0.092 * Z, hair, H, 26, 18)
for s in sides:
    for i in range(114):
        v = (0.0001 + i / 244) * s
        a = wave(0.008, v)
        h = 0.004 * sin(i * 0.19) + rand(0.001, 0.007)
        d = wave(0.243, v + s * 0.074)
        mid = wave(0.491, v + s * 0.209)
        end = wave(0.18, v + s * 0.27)
        points = [
            a,
            d + h * Z,
            mid + X * s * h,
            end,
            bun + V((s * 0.058, 0.041, 0.061 - 0.0012 * i)),
        ]
        m = rng.choice([hair, hair, hair, ash, ash, steel])
        arc(
            points,
            lambda u: min(0.0037, 0.00038 + 0.0032 * sin(pi * u))
            * (0.281 if m != hair else 1),
            H,
            m,
            21,
            5,
        )
for i in range(57):
    a = i * tau / 57
    tube(
        lambda u: bun
        + (0.081 + 0.014 * sin(u * 9 + i * 0.37))
        * (X * cos(a + u * 2.72) + Z * sin(a + u * 2.72))
        * sin(pi * u)
        + Y * (0.088 * cos(pi * u)),
        0.0036 if i % 3 else 0.0058,
        H,
        hair if i % 3 else ash,
        24,
        5,
    )
# Hairline flyaways travel from the widow's peak past the temples.
for s in sides:
    for i in range(72):
        v = s * (0.0049 * i + 0.007)
        color = rng.choice([ash, hair, hair, hair, ash, steel])
        radius = rand(0.00038, 0.00113)
        start = wave(0, v) - Z * rand(0.001, 0.016)
        p = wave(0.133, v + s * 0.069) + Z * rand(0.011, 0.017)
        q = wave(0.262, v + s * 0.166) + Z * 0.012 + s * X * rand(0.003, 0.012)
        r = wave(0.174, v + s * 0.274) + Z * 0.007
        arc(
            [start, p, q, r, bun],
            lambda t: radius * (sin(pi * t) ** 0.467),
            H,
            color,
            18,
            4,
        )
for i in range(38):
    phi = tau * i / 38
    tube(
        lambda u: bun
        + (0.086 + 0.011 * sin(u * 9 + i))
        * (X * cos(phi + u * 2.47) + Z * sin(phi + u * 2.47))
        * sin(pi * u)
        + Y * (0.094 * cos(pi * u)),
        0.0029,
        H,
        ash if i % 4 else steel,
        21,
        4,
    )
for s in sides:
    for i in range(63):
        v = s * (0.0031 * i + 0.005)
        radius = rand(0.00041, 0.00119)
        tube(
            lambda u: wave(0.13 + 0.864 * u, v + s * 0.297 * u) + Z * 0.0015,
            lambda t: radius * sin(pi * t) ** 0.377,
            H,
            rng.choice([ash, hair, hair, ash]),
            22,
            5,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.259, 0.208, 0.999),
            (0.249, 0.197, 1.087),
            (0.193, 0.149, 1.279),
            (0.228, 0.172, 1.411),
            (0.247, 0.182, 1.519),
            (0.249, 0.145, 1.608),
            (0.196, 0.121, 1.683),
            (0.097, 0.098, 1.726),
        ],
        u,
    )
    fold = 0.007 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
    return V(
        (
            (x + fold) * sin(a),
            -(y + fold) * cos(a) - 0.017 - 0.018 * u,
            z + 0.044 * (1 - u) ** 7 * sin(3 * a),
        )
    )


def jw(t):
    return mix("Hem", "Chest", ease((t - 0.19) / 0.33))


grid(
    36,
    76,
    lambda u, v: (
        jerkin(u, tau * v),
        jw(u),
        uv(250 + 16 * sin(tau * v), 325 - 88 * u),
    ),
    panel,
)
tar = finish("Waxed calf", (0.034, 0.021, 0.017))
welt = finish("Buffed seam", (0.107, 0.072, 0.046), rough=0.754)
staple = finish("Blackened brass", (0.224, 0.119, 0.044), 0.64, 0.371)
china = finish("Unmarked porcelain", (0.794, 0.694, 0.551), 0.127, 0.285)


def neck(t, v):
    a = tau * v
    r = 0.072 + 0.016 * (1 - t) ** 2 + 0.005 * cos(5 * a)
    return head + V((r * sin(a), -r * cos(a) + 0.005, 0.211 * t - 0.306)), torso, (t, v)


grid(23, 48, neck, skin)


def seal(t, v):
    a = tau * v
    r = 0.079 + 0.007 * cos(pi * t) + 0.008 * t**5
    return V((r * sin(a), -0.014 - r * cos(a), 1.692 + 0.137 * t - 0.016 * cos(a) * t))


grid(14, 56, lambda t, v: (seal(t, v), torso, (t, v)), china)
for z in [0, 0.981]:
    tube(lambda v: seal(z, v), 0.0041, torso, china, 46)
    tube(lambda v: seal(z, v), 0.0023, torso, staple, 46)


# Piped funnel collar and two lapels over a folded linen throat.
def roll(t, v):
    a = 0.485 + (tau - 0.97) * v
    r = 0.13 - 0.051 * t + 0.021 * t**4
    return V(
        (r * sin(a), -0.023 - r * 0.819 * cos(a), 1.616 + t * (0.172 - 0.04 * cos(a)))
    )


grid(
    13,
    64,
    lambda u, v: (roll(u, v), torso, uv(248 + 11 * sin(v * tau), 284 - 64 * u)),
    panel,
)
for i in [0, 1]:
    tube(lambda v: roll(i, v), 0.005, torso, welt, 54)
    tube(lambda t: roll(t, i), 0.005, torso, welt, 14)
for s in sides:

    def lapel(t, v):
        return path(
            [
                jerkin(0.494, 0.039 * s, 0.016),
                jerkin(0.615, s * (0.151 + 0.422 * v), 0.021),
                jerkin(0.803, s * (0.313 + 0.684 * v), 0.022),
                roll(0.791, 0 if s > 0 else 1) + 0.066 * s * v * X,
            ],
            t,
        )

    grid(
        25, 9, lambda t, v: (lapel(t, v), torso, uv(242 + 21 * v, 288 - 44 * t)), panel
    )
    for v in [0.012, 0.995]:
        tube(lambda t: lapel(t, v), 0.0034, torso, welt, 23)
    stitch(lambda t: lapel(t, 0.896) - 0.002 * Y, torso, welt, 26, 0.0013)

    def wrap(t, v):
        return jerkin(
            0.461 + t * 0.509,
            s * (-0.092 + 0.536 * t + 0.286 * (v - 0.5)),
            0.009 + 0.007 * sin(v * 4 * pi),
        )

    grid(
        28, 19, lambda t, v: (wrap(t, v), torso, uv(277 + 27 * v, 556 - 80 * t)), panel
    )
    tube(lambda t: wrap(t, 0), 0.0029, torso, welt, 26)
    for a in [0.222, 0.924, 1.992, 2.782]:
        tube(lambda t: jerkin(t, s * a, 0.001), 0.0032, jw, welt, 41)
for i in range(3):
    t = 0.302 + 0.126 * i
    w = jw(t)
    anchor = jerkin(t, 0, 0.034)
    for s in sides:
        c = anchor + 0.047 * X * s
        oval(c, 0.038 * X, 0.011 * Y, 0.027 * Z, staple, w, 8, 8)
        ring(c + F * 0.01, 0.023 * X, 0.022 * Z, 0.0023, w, brass)
        oval(c + F * 0.011, 0.014 * X, 0.007 * Y, 0.014 * Z, staple, w, 12, 6)
        arc([c, anchor + F * 0.007], 0.009, w, staple)
    bead(anchor + F * 0.007, 0.012, w, brass)
for t in [0.228, 0.246, 0.264]:
    tube(lambda v: jerkin(t, v * tau, 0.014), 0.009, jw(t), tar, 64)
# Split coat: bias the front opening to each passing knee.
for s in sides:

    def skirt(t, v):
        a = s * (0.188 + 0.337 * t + (pi - 0.188 - 0.337 * t) * v)
        corrugation = t**1.2 * (0.02 * sin(a * 13 + 2 * t) + 0.012 * sin(8 * a - 3 * t))
        r = 0.204 + 0.245 * t + 0.024 * sin(pi * t) + corrugation
        return V(
            (
                r * sin(a),
                -(r * 1.02 + 0.034) * cos(a) - 0.004 + 0.083 * t * t,
                1.207 - 0.956 * t + 0.035 * t * t * cos(3 * a) + 0.013 * sin(8 * a),
            )
        )

    def hemweight(t, v):
        return mix("Root", f"Tail.{s}", ease(t * 1.9) * ease((1 - v) * 4.3))

    grid(
        54,
        67,
        lambda t, v: (
            skirt(t, v),
            hemweight(t, v),
            uv(222 - 65 * t + 11 * sin(tau * v * 2), 401 + 427 * t),
        ),
        panel,
        s > 0,
    )
    for v in [0, 0.039, 0.219, 0.452, 0.826, 1]:
        tube(
            lambda t: skirt(t, v),
            0.0044 if not v else 0.0029,
            lambda t: hemweight(t, v),
            welt,
            46,
            6,
        )
    tube(lambda v: skirt(1, v), 0.006, lambda v: hemweight(1, v), tar, 75)
    stitch(lambda t: skirt(t, 0.009), lambda t: hemweight(t, 0.009), welt, 72, 0.0012)
for i in [-1, 0, 1]:

    def stole(t, v):
        width = 0.041 if not i else 0.065
        x = i * (0.029 + 0.104 * t) + (v - 0.5) * 2 * width
        return V(
            (
                x,
                -0.211
                - 0.062 * sin(0.8 * pi * t)
                - 0.006 * cos(tau * 3 * v)
                + 0.024 * abs(i),
                1.155
                - t * (0.681 - 0.226 * abs(i) + 0.054 * v + 0.004 * sin(15 * pi * v)),
            )
        )

    w = group("Dissent")
    grid(34, 21, lambda t, v: (stole(t, v), w, uv(270 + 29 * v, 461 + 123 * t)), panel)
    for v in [0, 1]:
        tube(lambda t: stole(t, v), 0.0032, w, welt, 31)
c = V((0, -0.238, 1.134))
ring(c, 0.027 * X, 0.032 * Z, 0.006, w, staple)
for s in sides:
    d = c + X * s * 0.013 + Z * 0.008 * s
    arc(
        [
            d,
            d - 0.091 * Z - 0.024 * Y,
            d - 0.217 * Z - 0.056 * Y,
            d - (0.274 + 0.069 * s) * Z - 0.056 * Y,
        ],
        0.014,
        w,
        tar,
        24,
    )


# Double welt across the kidney seam keeps the train gathered in the back.
def sash(t, v):
    a = tau * v
    return V(
        (
            (0.223 + 0.035 * t) * sin(a),
            -0.018 - (0.208 + 0.018 * t) * cos(a),
            1.236 - 0.126 * t,
        )
    )


grid(
    10,
    66,
    lambda t, v: (sash(t, v), waist, uv(237 + 15 * sin(tau * v), 270 + 41 * t)),
    panel,
)
for i in [-1, 1]:
    tube(lambda v: sash(0.67 + i * 0.16, v), 0.007, waist, tar, 63, 6)
for j in range(5):
    t = 0.505 + j * 0.112
    p = jerkin(t, pi, 0.002)
    oval(p, 0.008 * X, 0.006 * Y, 0.008 * Z, staple, jw(t), 12, 6)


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


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(226 + 17 * sin(tau * v), 672 + 181 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.006, lw(i), tar, 32)
    for i in [0.712, 0.877]:
        ring(leg(i, 0.5), X * 0.021, Z * 0.013, 0.004, lw(i), brass, 16, 5)

    def boot(t, v):
        a = tau * v
        q = 1 - 0.55 * t * t
        return h + V(
            (
                0.081 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(216 + 21 * sin(tau * v), 907 + 63 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (216, 907))
    for i in range(3):
        arc(
            [
                h
                + V(
                    (
                        0.059 * k,
                        -0.116 + 0.019 * i,
                        0.025 - 0.011 * i + 0.028 * (1 - k * k),
                    )
                )
                for k in [-1, 0, 1]
            ],
            0.005,
            shoe,
            tar,
            9,
        )
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.098, 0.093, 0.087, 0.094, 0.094, 0.078, 0.067, 0.055, 0.043],
        lambda u, v: uv(
            207 + 13 * sin(tau * v),
            295 + 50 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (249, 275))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(202, 291 if i < 0.55 else 313, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    across, up, out = palms[s]

    # Continuous wrist into the palm, two thenar masses and flexion lines.
    def pad(t, v):
        a = tau * v
        x = mesh.smooth([0.035, 0.042, 0.052, 0.054, 0.047, 0.009], t * 5)
        r = mesh.smooth([0.035, 0.033, 0.026, 0.023, 0.019, 0.006], t * 5)
        return h + up * (0.141 * t - 0.032) + x * sin(a) * across + r * cos(a) * out

    grid(24, 27, lambda t, v: (pad(t, v), w, (t, v)), skin, s > 0)
    for d in [-1, 1]:
        oval(
            h + up * 0.051 + d * across * 0.025 + out * 0.009,
            across * 0.025,
            out * 0.021,
            up * 0.043,
            skin,
            w,
            16,
            11,
        )
    for t in [0.557, 0.687, 0.735]:
        arc(
            [
                h
                + up * (t * 0.108 + 0.005 * sin(pi * v))
                + across * (v - 0.5) * 0.089
                + out * 0.027
                for v in [0, 0.3, 0.6, 1]
            ],
            0.00069,
            w,
            blush,
            12,
            5,
        )
    for i in range(5):
        name = f"Sign{s}_{i}"
        base = rig.data.bones[name].head_local.copy()
        if i == 4:
            points = [
                base - up * 0.016,
                base + across * s * 0.017 + up * 0.022 + out * 0.014,
                base + across * s * 0.042 + up * 0.048 + out * 0.026,
                base + across * s * 0.047 + up * 0.065 + out * 0.029,
            ]
        else:
            length = [0.098, 0.105, 0.097, 0.077][i]
            points = [base - up * 0.014]
            for t in [0.329, 0.683, 1]:
                bend = (0.061 if i >= 2 else 0.014) if s < 0 else 0.018
                spread = (
                    (0.026 if i >= 2 else -0.019 + 0.027 * i)
                    if s < 0
                    else 0.006 * (i - 1.6)
                )
                points.append(
                    base
                    + up * (length * t - (0.05 if i >= 2 and s < 0 else 0.005) * t * t)
                    + across * spread * t**1.6
                    + out * bend * t**1.67
                )
        g = group(name)
        radius = 0.016 if i == 4 else 0.0128 - 0.00061 * i
        arc(
            points,
            lambda t: radius * (1 - 0.237 * t + 0.041 * sin(5 * pi * t)),
            g,
            skin,
            23,
            9,
        )
        bead(points[-1], radius * 0.754, g, skin)
        for point in points[1:3]:
            bead(point, radius * 0.954, g, skin)
            arc(
                [
                    point + out * 0.009 - across * 0.006,
                    point + out * 0.011,
                    point + out * 0.009 + across * 0.006,
                ],
                0.00073,
                g,
                blush,
                7,
                5,
            )
        tangent = (points[-1] - points[-2]).normalized()
        oval(
            points[-1] - out * radius * 0.653 - tangent * 0.004,
            across * 0.0061,
            out * 0.0028,
            tangent * 0.0081,
            finish("Opal nail", (0.517, 0.278, 0.197)) if i == 0 and s < 0 else skin,
            g,
            9,
            6,
        )
    # Flat, folded shoulder seams on a graded sleeve head, with an
    # underarm gusset instead of a separate pauldron.
    a, k, h = arms[s]

    # Shape the seam around the upper arm; leave the elbow free to bend.
    def shoulder_cap(u, v):
        a, k, h = arms[s]
        phi = tau * v
        angle = 0.093 + u * 1.914
        return a + V(
            (
                s * 0.108 * sin(angle) * cos(phi) - s * 0.059 * (1 - u) + s * 0.046 * u,
                0.109 * sin(angle) * sin(phi),
                0.113 * cos(angle) - 0.043 * u,
            )
        )

    grid(
        16,
        38,
        lambda u, v: (
            shoulder_cap(u, v),
            group(upper),
            uv(242 + 11 * sin(tau * v), 255 + 35 * u),
        ),
        panel,
        s > 0,
    )
    tube(lambda v: shoulder_cap(0.813, v), 0.0033, group(upper), welt, 44, 6)
    tube(
        lambda t: shoulder_cap(t, 0.711 if s > 0 else 0.287),
        0.0036,
        group(upper),
        welt,
        17,
        6,
    )

# Thirteen independent leather envelopes. Folded corners and hinges
# are fixed to the very same local frames as the flaps.
for n, (a, d, b, t, tier) in enumerate(ballots):
    w = group(f"Ballot{n}")
    depth = 0.126 if tier else 0.146

    def pocket(u, v):
        theta = tau * v

        def edge(x):
            return (-1 if x < 0 else 1) * abs(x) ** 0.329

        width = 0.0245 * (1 - 0.213 * u**11)
        return (
            a
            + t * width * edge(sin(theta))
            + b * 0.014 * edge(cos(theta))
            + d * (depth * u - 0.009)
        )

    grid(
        11,
        28,
        lambda u, v: (pocket(u, v), w, uv(220 + 17 * sin(v * tau), 782 + 57 * u)),
        panel,
    )
    for v in [-0.149, 0.149]:
        tube(lambda u: pocket(u, v), 0.0018, w, welt, 12, 5)
    for u in [0.007, 0.994]:
        tube(lambda v: pocket(u, v), 0.0025, w, tar, 25, 5)
    oval(a + d * (depth - 0.008), t * 0.023, d * 0.007, b * 0.014, tar, w, 10, 7)
    seal = a + b * 0.014 + d * 0.023
    oval(seal, 0.012 * t, 0.007 * b, 0.012 * d, staple, w, 14, 7)
    bead(seal + b * 0.006, 0.005, w, brass)

    def slip(u, v):
        return (
            a
            + t * (v - 0.5) * 0.041
            + b * (0.013 + 0.003 * sin(v * pi) + u * u * 0.012)
            - d * (u * (0.047 + 0.008 * sin(n * 8) + 0.013 * (v - 0.5)) + 0.002)
        )

    grid(8, 9, lambda u, v: (slip(u, v), w, uv(271 + 28 * v, 473 + 61 * u)), china)
    tube(lambda v: slip(1, v), 0.0025, w, china, 11)
    arc([slip(0.346, 0.011), slip(0.987, 0.801)], 0.0015, w, linen)
for tier, (start, end, r) in enumerate(
    [(arms[1][0], arms[1][1], 0.11), (arms[1][1], arms[1][2], 0.085)]
):
    axis = (end - start).normalized()
    a = X.cross(axis).normalized()
    b = a.cross(axis)
    w = group("Forearm.1" if tier else "Arm.1")
    for t in [0.225, 0.457, 0.764]:
        center = start.lerp(end, t)
        radius = r - 0.018 * t
        ring(center, a * radius, b * radius, 0.015, w, tar, 47)
        for side in [-1, 1]:
            ring(
                center + axis * side * 0.012,
                a * radius,
                b * radius,
                0.0036,
                w,
                welt,
                42,
            )
        for i in range(13):
            bead(
                center
                + (a * cos(tau * i / 13) + b * sin(tau * i / 13)) * (radius + 0.014),
                0.0062,
                w,
                staple,
            )

mesh.finish("The thirteenth rest")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 90, b / 90, c / 90, d / 90)

    step = float(name == "Move")
    gather = cue(3, 20, 28, 48)
    focus = cue(11, 29, 37, 51)
    cast = cue(32, 48, 48, 78)
    settle = cue(47, 61, 69, 88)
    gleam = cue(38, 48, 48, 58)
    hit = beat("Hit", 0.012, 0.232, 0.291, 0.833)
    return_to_stance = beat("Hit", 0.223, 0.441, 0.57, 1)
    examine = beat("Victory", 0.031, 0.33, 0.716, 0.991)
    exchange = beat("Victory", 0.302, 0.537, 0.612, 0.859)
    kneel = beat("Yield", 0.012, 0.936)
    bow = beat("Yield", 0.391, 0.961)
    breath = sin(p)
    offset = V(
        (
            0.013 * breath
            + 0.052 * step * cos(p)
            - 0.053 * gather
            + 0.039 * cast
            + 0.072 * hit,
            -0.01 * breath + 0.061 * gather - 0.169 * cast + 0.063 * hit,
            -0.019
            - 0.011 * breath
            - 0.063 * step
            - 0.023 * step * cos(p * 2)
            - 0.046 * gather
            - 0.061 * cast
            - 0.093 * hit
            - 0.091 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.185 * cos(phase) * F + 0.083 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.211 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 1.947)))
    turn = Q(
        Z,
        0.054 * breath
        + 0.118 * step * sin(p)
        + 0.257 * gather
        - 0.378 * cast
        - 0.314 * hit
        + 0.185 * exchange,
    ) @ Q(
        X,
        0.026 * sin(p)
        - 0.118 * focus
        + 0.227 * cast
        + 0.082 * step
        - 0.277 * hit
        + 0.061 * return_to_stance
        + 0.231 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.267
            - 0.056 * breath
            - 0.27 * gather
            + 0.594 * cast
            - 0.258 * hit
            + 0.238 * examine
            - 0.496 * exchange,
        )
        @ Q(
            X,
            -0.136
            + 0.035 * sin(2 * p)
            + 0.037 * gather
            - 0.085 * cast
            + 0.17 * settle
            - 0.163 * hit
            + 0.172 * return_to_stance
            + 0.073 * examine
            + 0.558 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.512 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.027
                    + 0.014 * sin(phase)
                    + 0.096 * step
                    + 0.033 * kneel
                    + 0.083 * hit
                ),
            )
            @ Q(X, -0.017 + 0.013 * cos(phase) - max(0, clearance - 0.121) * 1.33),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            delta = V(
                (
                    -0.018 * breath
                    + 0.052 * gather
                    + 0.104 * focus
                    - 0.191 * cast
                    + 0.083 * hit
                    + 0.253 * examine
                    - 0.169 * exchange
                    - 0.114 * bow,
                    0.054 * step * cos(p)
                    - 0.074 * gather
                    - 0.133 * focus
                    + 0.066 * cast
                    - 0.106 * hit
                    - 0.172 * examine
                    - 0.142 * bow,
                    0.019 * cos(p)
                    - 0.113 * step
                    + 0.114 * gather
                    + 0.017 * focus
                    + 0.114 * cast
                    + 0.069 * hit
                    + 0.137 * examine
                    - 0.061 * exchange
                    - 0.382 * bow,
                )
            )
            rotation = (
                Q(
                    Y,
                    0.042 * breath
                    + 0.517 * focus
                    - 0.54 * cast
                    - 0.258 * hit
                    + 0.377 * examine
                    - 0.37 * exchange,
                )
                @ Q(Z, 0.063 * breath + 0.321 * focus - 0.418 * cast + 0.31 * exchange)
                @ Q(X, 0.056 * cos(p) + 0.157 * focus - 0.171 * hit + 1.247 * bow)
            )
        else:
            delta = V(
                (
                    0.018 * breath
                    + 0.119 * focus
                    - 0.477 * cast
                    + 0.09 * hit
                    - 0.211 * examine
                    + 0.226 * exchange
                    + 0.032 * kneel,
                    -0.123 * step * cos(p)
                    - 0.188 * focus
                    - 0.638 * cast
                    - 0.068 * hit
                    - 0.117 * settle
                    - 0.236 * examine
                    - 0.102 * bow,
                    0.013 * sin(p)
                    + 0.052 * step
                    + 0.126 * gather
                    + 0.229 * focus
                    + 0.536 * cast
                    + 0.102 * settle
                    + 0.162 * hit
                    + 0.234 * examine
                    + 0.187 * exchange
                    - 0.087 * bow,
                )
            )
            rotation = (
                Q(Z, -0.393 * cast)
                @ Q(
                    Y,
                    0.071 * breath
                    - 0.239 * focus
                    - 0.079 * cast
                    + 0.319 * hit
                    - 0.242 * examine
                    + 0.121 * exchange,
                )
                @ Q(
                    X,
                    -0.021
                    + 0.044 * sin(phase)
                    - 0.619 * focus
                    - 1.776 * cast
                    + 0.416 * hit
                    - 0.334 * settle
                    - 0.421 * examine
                    - 0.289 * exchange
                    + 0.509 * bow,
                )
            )
        target = h + delta
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.328 + Y * 0.264 - Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        across, up, out = palms[s]
        for i in range(5):
            flex = (
                0.046 * sin(phase - i * 0.66) + 0.066 * step + 0.283 * hit + 0.31 * bow
            )
            if s < 0:
                flex += (
                    (0.634 if i == 1 else 0.083) * focus
                    - (0.589 if i in [2, 3] else 0.046) * cast
                    + 0.17 * examine
                    - (0.648 if i in [2, 3] else 0.11) * exchange
                )
            else:
                flex += (
                    (0.275 + 0.082 * i) * gather
                    + 0.276 * focus
                    - 0.221 * cast
                    - 0.164 * exchange
                )
            key(
                f"Sign{s}_{i}",
                Q(across, -s * flex)
                @ Q(
                    out, (i - 1.5) * (0.018 * sin(p) + 0.051 * cast + 0.074 * exchange)
                ),
            )
    key(
        "Dissent",
        Q(
            X,
            -max(0, (clearance - 0.083) * 1.733)
            - 0.021 * sin(p)
            - 0.035 * cast
            - 0.06 * hit,
        )
        @ Q(Y, 0.044 * sin(p) + 0.126 * hit),
    )
    for i, (c, d, b, axis, tier) in enumerate(ballots):
        r = cue(17 + i, 39 + i * 0.74, 49 + i * 0.26, 66 + i)
        key(
            f"Ballot{i}",
            Q(
                axis,
                0.032
                + 0.023 * sin(p - 0.41 * i)
                + 0.057 * step
                + 0.169 * r
                + 0.116 * examine
                + 0.072 * hit,
            ),
        )


counts = dict(Idle=108, Move=46, Attack=90, Hit=26, Victory=100, Yield=78)
bake(rig, tuple(counts.values()), pose)
